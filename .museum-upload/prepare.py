"""Local-only conversion from Museum Notes' upload-manifest.json to a public batch."""
import argparse
import hashlib
import json
from pathlib import Path
import uuid

import publish


def prepare(manifest, include_originals=False):
    root = manifest.resolve().parent
    rows = json.loads(manifest.read_text(encoding="utf-8"))
    entries = []
    for row in rows:
        if "/originals/" in row["key"].lower() and not include_originals:
            continue
        path = Path(row["source"])
        if not path.is_absolute():
            path = root / path
        path = path.resolve(strict=True)
        publish.check(path.is_relative_to(root), "Source outside the staging folder")
        publish.check(path.stat().st_size <= publish.MAX_SIZE, "Image too large")
        raw = path.read_bytes()
        publish.verify(row, raw)
        entry = {key: row[key] for key in ("key", "size", "sha256", "content_type")}
        entry["blob"] = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
        entries.append(entry)
    data = {"mode":"verify", "batch_id":uuid.uuid4().hex, "images":entries}
    publish.validate_batch(data)
    return data


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("manifest", type=Path)
    cli.add_argument("--include-originals", action="store_true",
                     help="Include only originals explicitly approved for public hosting")
    args = cli.parse_args()
    print(json.dumps(prepare(args.manifest, args.include_originals), indent=2))
