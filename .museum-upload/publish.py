"""Upload pre-approved, public museum images. Never update or delete an object."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import time
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

ROOT = Path(__file__).resolve().parent
DOMAIN = "https://images.mertonmuseum.com/"
API = "https://api.github.com/repos/qm2/qm2.github.io/git/blobs/"
MIME = {"webp": "image/webp", "jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png"}
KEY = re.compile(r"museum-notes/[a-z0-9][a-z0-9-]{0,70}/(?:(?:images|originals|details)/(?:[A-Za-z0-9_-]+/){0,3}|(?=[^/]+\.webp$))[A-Za-z0-9_-][A-Za-z0-9_.-]{0,140}\.(webp|jpe?g|png)", re.I)
MAX_SIZE = 20 * 1024 * 1024
MAX_BATCH = 300 * 1024 * 1024
MAX_IMAGES = 200
MAX_PACK = 4 * 1024 * 1024
PACK_FORMAT = "packed-v1"
WORKERS = 4


def blob_id(raw):
    return hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()


def check(ok, message):
    if not ok:
        raise ValueError(message)


def batch():
    data = json.loads((ROOT / "batch.json").read_text())
    validate_batch(data)
    return data


def validate_image(row, seen):
    key = row["key"]
    m = KEY.fullmatch(key)
    check(key.startswith("museum-notes/") and m and ".." not in key, "Invalid key")
    check(key.casefold() not in seen, "Duplicate key")
    seen.add(key.casefold())
    check(MIME[m[1].lower()] == row["content_type"], "Invalid media type")
    check(type(row["size"]) is int and 0 < row["size"] <= MAX_SIZE, "Invalid size")
    check(re.fullmatch(r"[0-9a-f]{64}", row["sha256"]), "Invalid digest")


def validate_batch(data):
    images = data["images"]
    check(data["mode"] in ("verify", "publish"), "Invalid batch mode")
    check(isinstance(images, list) and 1 <= len(images) <= MAX_IMAGES, "Invalid image count")
    seen = set()
    for row in images:
        validate_image(row, seen)
    total = sum(x["size"] for x in images)
    check(total <= MAX_BATCH, "Batch too large")
    if "format" in data or "packs" in data:
        check(data.get("format") == PACK_FORMAT, "Unknown pack format")
        packs = data.get("packs")
        check(isinstance(packs, list) and 1 <= len(packs) <= 1024, "Invalid pack count")
        for pack in packs:
            check(set(pack) == {"blob", "size", "sha256"}, "Unexpected pack fields")
            check(type(pack["size"]) is int and 0 < pack["size"] <= MAX_PACK, "Invalid pack size")
            check(re.fullmatch(r"[0-9a-f]{64}", pack["sha256"]), "Invalid pack digest")
        check(sum(p["size"] for p in packs) == total, "Pack/image length mismatch")
        check(all(set(r) == {"key", "size", "content_type", "sha256"} for r in images),
              "Unexpected packed image fields")
    for item in data.get("packs", images):
        check(re.fullmatch(r"[0-9a-f]{40}", item["blob"]), "Invalid blob")
    return data


def verify_bytes(row, raw):
    check(len(raw) == row["size"] and hashlib.sha256(raw).hexdigest() == row["sha256"],
          "Size or SHA-256 mismatch")


def verify(row, raw):
    verify_bytes(row, raw)
    signatures = {
        "image/webp": raw[:4] == b"RIFF" and raw[8:12] == b"WEBP",
        "image/png": raw.startswith(b"\x89PNG\r\n\x1a\n"),
        "image/jpeg": raw.startswith(b"\xff\xd8\xff"),
    }
    check(signatures[row["content_type"]], "File signature mismatch")


def download(row):
    req = Request(API + row["blob"], headers={
        "Accept": "application/vnd.github.raw+json", "Authorization": "Bearer " + os.environ["GH_TOKEN"]})
    for delay in (0, 2, 5):
        time.sleep(delay)
        try:
            with urlopen(req, timeout=60) as response:
                raw = response.read(row["size"] + 1)
            verify_bytes(row, raw)
            check(blob_id(raw) == row["blob"], "Git blob mismatch")
            return raw
        except (HTTPError, URLError, TimeoutError) as exc:
            if delay == 5 or (isinstance(exc, HTTPError) and exc.code < 500 and exc.code != 429):
                raise


def parallel(func, items):
    # Bound memory even on older Python versions where map eagerly submits all tasks.
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        for start in range(0, len(items), WORKERS):
            yield from pool.map(func, items[start:start + WORKERS])


def stage_batch(data, work):
    # Both formats form one ordered byte stream. No archive names or extraction paths.
    validate_batch(data)
    images = data["images"]
    parts = data.get("packs", images)
    print(f"Staging {len(images)} images from {len(parts)} blobs", flush=True)
    pending = bytearray()
    i = 0
    for raw in parallel(download, parts):
        pending.extend(raw)
        offset = 0
        while i < len(images) and len(pending) - offset >= images[i]["size"]:
            row = images[i]
            end = offset + row["size"]
            image = pending[offset:end]
            verify(row, image)
            (work / row["sha256"]).write_bytes(image)
            print(f"Validated {row['key']} {len(image)} bytes")
            offset = end
            i += 1
        del pending[:offset]
    check(i == len(images) and not pending, "Incomplete image stream")


def client():
    import boto3
    from botocore.config import Config
    account, bucket, access, secret = (os.environ.get("R2_" + name, "").strip()
        for name in ("ACCOUNT_ID", "BUCKET", "ACCESS_KEY_ID", "SECRET_ACCESS_KEY"))
    check(re.fullmatch("[a-f0-9]{32}", account) and re.fullmatch("[a-z0-9-]{3,63}", bucket)
          and access and secret, "Configure the four museum-r2 environment secrets first.")
    s3 = boto3.client("s3", region_name="auto", endpoint_url=f"https://{account}.r2.cloudflarestorage.com",
        aws_access_key_id=access, aws_secret_access_key=secret,
        config=Config(signature_version="s3v4", s3={"addressing_style":"path"},
                      request_checksum_calculation="when_required", retries={"max_attempts":3}))
    return s3, bucket


def publish(row, raw, s3, bucket):
    from botocore.exceptions import ClientError
    verify(row, raw)
    key = row["key"]
    try:
        s3.put_object(Bucket=bucket, Key=key, Body=raw, ContentType=row["content_type"],
                      IfNoneMatch="*", Metadata={"sha256": row["sha256"]})
    except ClientError as e:
        if e.response["ResponseMetadata"]["HTTPStatusCode"] != 412:
            raise
        print(f"Already present, checking without replacing {key}")
    obj = s3.get_object(Bucket=bucket, Key=key)
    with obj["Body"] as stream:
        verify(row, stream.read(row["size"] + 1))
    check(obj["ContentType"] == row["content_type"], "Stored Content-Type mismatch")
    print(f"Verified R2 object {key} {row['sha256']}", flush=True)
    public_request = Request(DOMAIN + key, headers={
        "User-Agent": "MuseumNotes-ImageCheck/1.0 (+https://qm2.github.io/museum-notes/)",
        "Accept": row["content_type"],
    })
    for delay in (0, 2, 5, 12):
        time.sleep(delay)
        try:
            with urlopen(public_request, timeout=35) as resp:
                check(resp.headers.get_content_type() == row["content_type"], "Public Content-Type mismatch")
                verify(row, resp.read(row["size"] + 1))
            print(f"Verified {DOMAIN}{key} {row['sha256']}", flush=True)
            return
        except (HTTPError, URLError, TimeoutError):
            if delay == 12:
                raise


def main(step):
    data = batch()
    work = Path(os.environ["RUNNER_TEMP"]) / "validated-images"
    if step == "stage":
        work.mkdir(exist_ok=True)
        stage_batch(data, work)
        with open(os.environ["GITHUB_OUTPUT"], "a") as out:
            print("publish=" + ("yes" if data["mode"] == "publish" else "no"), file=out)
    elif step == "publish" and data["mode"] == "publish":
        s3, bucket = client()

        def upload(row):
            publish(row, (work / row["sha256"]).read_bytes(), s3, bucket)

        list(parallel(upload, data["images"]))
    else:
        raise ValueError("Invalid step")

if __name__ == "__main__":
    main(sys.argv[1])
