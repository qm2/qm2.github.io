"""Build a local transfer plan or a legacy single-image batch from an upload manifest."""
import argparse
import hashlib
import json
from pathlib import Path
import uuid

import publish


def describe(raw):
    return {
        "size": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "blob": publish.blob_id(raw),
    }


def entries(manifest, include_originals):
    root = manifest.resolve().parent
    rows = json.loads(manifest.read_text(encoding="utf-8"))
    seen = set()
    for row in rows:
        if "/originals/" in row["key"].lower() and not include_originals:
            continue
        entry = {key: row[key] for key in ("key", "size", "sha256", "content_type")}
        publish.validate_image(entry, seen)
        path = (root / row["source"]).resolve(strict=True)
        publish.check(path.is_relative_to(root), "Source outside the staging folder")
        publish.check(path.is_file() and path.stat().st_size == entry["size"], "Source size mismatch")
        raw = path.read_bytes()
        publish.verify(entry, raw)
        yield entry, raw


def make_batch(images, packs=None):
    data = {"mode": "verify", "batch_id": uuid.uuid4().hex, "images": images}
    if packs is not None:
        data.update(format=publish.PACK_FORMAT, packs=packs)
    return publish.validate_batch(data)


def prepare(manifest, include_originals=False):
    """Retain the original API and stdout format for callers without --pack-dir."""
    images = [dict(entry, blob=publish.blob_id(raw))
              for entry, raw in entries(manifest, include_originals)]
    return make_batch(images)


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def prepare_packs(manifest, folder, pack_kib=2048, include_originals=False):
    """Write content-addressed packs. Only batch-NNN.json is suitable for publishing."""
    limit = pack_kib * 1024
    publish.check(512 * 1024 <= limit <= publish.MAX_PACK, "Use 512 to 4096 KiB")
    folder.mkdir(parents=True, exist_ok=False)
    blobs = folder / "blobs"
    blobs.mkdir()
    plan = []
    images, packs, buf = [], [], bytearray()
    size = 0

    def flush():
        if not buf:
            return
        pack = describe(buf)
        (blobs / pack["blob"]).write_bytes(buf)
        packs.append(pack)
        buf.clear()

    def finish():
        flush()
        batch = make_batch(images, packs)
        filename = f"batch-{len(plan) + 1:03d}.json"
        write_json(folder / filename, batch)
        plan.append({"file": filename, "images": len(images), "bytes": size,
                     "blobs": [pack["blob"] for pack in packs]})
        images.clear()
        packs.clear()

    for entry, raw in entries(manifest, include_originals):
        if len(images) == publish.MAX_IMAGES or size + len(raw) > publish.MAX_BATCH:
            finish()
            size = 0
        # Prefer image boundaries. A single large file may span several packs.
        if len(buf) + len(raw) > limit:
            flush()
        for offset in range(0, len(raw), limit):
            buf.extend(raw[offset:offset + limit])
            if len(buf) == limit:
                flush()
        images.append(entry)
        size += len(raw)
    publish.check(images, "No eligible images")
    finish()
    # The plan appears only after the entire manifest has passed validation.
    write_json(folder / "plan.json", plan)
    return plan


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("manifest", type=Path)
    cli.add_argument("--include-originals", action="store_true",
                     help="Include only originals explicitly approved for public hosting")
    cli.add_argument("--pack-dir", type=Path, help="Create a new local folder with packs and batches")
    cli.add_argument("--pack-kib", type=int, help="Target pack size in KiB (512–4096, default 2048)")
    args = cli.parse_args()
    if args.pack_dir:
        plan = prepare_packs(args.manifest, args.pack_dir,
                             2048 if args.pack_kib is None else args.pack_kib, args.include_originals)
        print(f"{sum(b['images'] for b in plan)} images, "
              f"{len({h for b in plan for h in b['blobs']})} distinct blobs, {len(plan)} batches")
    elif args.pack_kib is not None:
        cli.error("--pack-kib requires --pack-dir")
    else:
        print(json.dumps(prepare(args.manifest, args.include_originals), indent=2))
