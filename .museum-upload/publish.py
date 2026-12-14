"""Upload pre-approved, public museum images. Never update or delete an object."""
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

def check(ok, message):
    if not ok:
        raise ValueError(message)

def batch():
    data = json.loads((ROOT / "batch.json").read_text())
    validate_batch(data)
    return data

def validate_batch(data):
    entries = data["images"]
    check(data["mode"] in ("verify", "publish"), "Invalid batch mode")
    check(1 <= len(entries) <= 200, "Invalid image count")
    seen = set()
    for row in entries:
        key = row["key"]
        m = KEY.fullmatch(key)
        check(key.startswith("museum-notes/") and m and ".." not in key, "Invalid key")
        check(key.casefold() not in seen, "Duplicate key")
        seen.add(key.casefold())
        check(MIME[m[1].lower()] == row["content_type"], "Invalid media type")
        check(type(row["size"]) is int and 0 < row["size"] <= MAX_SIZE, "Invalid size")
        check(re.fullmatch(r"[0-9a-f]{40}", row["blob"]), "Invalid blob")
        check(re.fullmatch(r"[0-9a-f]{64}", row["sha256"]), "Invalid digest")
    check(sum(x["size"] for x in entries) <= 300 * 1024 * 1024, "Batch too large")
    return data

def verify(row, raw):
    check(len(raw) == row["size"] and hashlib.sha256(raw).hexdigest() == row["sha256"], "Size or SHA-256 mismatch")
    signatures = {
        "image/webp": raw[:4] == b"RIFF" and raw[8:12] == b"WEBP",
        "image/png": raw.startswith(b"\x89PNG\r\n\x1a\n"),
        "image/jpeg": raw.startswith(b"\xff\xd8\xff"),
    }
    check(signatures[row["content_type"]], "File signature mismatch")

def stage(row, path):
    req = Request(API + row["blob"], headers={
        "Accept": "application/vnd.github.raw+json", "Authorization": "Bearer " + os.environ["GH_TOKEN"]})
    with urlopen(req, timeout=60) as response:
        raw = response.read(row["size"] + 1)
    verify(row, raw)
    path.write_bytes(raw)
    print("Validated", row["key"], len(raw), "bytes")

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
        print("Already present, checking without replacing", key)
    obj = s3.get_object(Bucket=bucket, Key=key)
    with obj["Body"] as stream:
        verify(row, stream.read(row["size"] + 1))
    check(obj["ContentType"] == row["content_type"], "Stored Content-Type mismatch")
    print("Verified R2 object", key, row["sha256"], flush=True)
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
            print("Verified", DOMAIN + key, row["sha256"])
            return
        except (HTTPError, URLError, TimeoutError):
            if delay == 12:
                raise

def main(step):
    data = batch()
    work = Path(os.environ["RUNNER_TEMP"]) / "validated-images"
    if step == "stage":
        work.mkdir(exist_ok=True)
        for r in data["images"]:
            stage(r, work / r["sha256"])
        with open(os.environ["GITHUB_OUTPUT"], "a") as out:
            print("publish=" + ("yes" if data["mode"] == "publish" else "no"), file=out)
    elif step == "publish" and data["mode"] == "publish":
        s3, bucket = client()
        for r in data["images"]:
            publish(r, (work / r["sha256"]).read_bytes(), s3, bucket)
    else:
        raise ValueError("Invalid step")

if __name__ == "__main__":
    main(sys.argv[1])
