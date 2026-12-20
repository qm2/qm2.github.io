"""Run with python3 -m unittest discover -s .museum-upload. No network or credentials."""
from contextlib import redirect_stdout
from copy import deepcopy
import hashlib
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import prepare
import publish


class TransferTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.source = self.root / "manifest.json"
        self.folder = self.root / "packs"
        self.work = self.root / "staged"
        self.work.mkdir()
        self.rows = []
        self.add("first/images/one.webp", b"RIFF1234WEBP" + b"a" * 125)
        self.add("second/details/dir/two.jpg", b"\xff\xd8\xff" + b"b" * 700000)
        self.add("first/images/three.png", b"\x89PNG\r\n\x1a\n" + b"c" * 27)
        self.add("third/four.webp", b"RIFF1234WEBP" + b"d" * 11)
        self.add("second/originals/private.jpg", b"\xff\xd8\xffunpublished")
        output = redirect_stdout(io.StringIO())
        output.__enter__()
        self.addCleanup(output.__exit__, None, None, None)

    def add(self, key, data):
        name = str(len(self.rows)) + ".local"
        (self.root / name).write_bytes(data)
        self.rows.append(dict(source=name, key="museum-notes/" + key,
                              size=len(data), sha256=hashlib.sha256(data).hexdigest(),
                              content_type=publish.MIME[key.split(".")[-1]], ignored="not public"))
        self.source.write_text(json.dumps(self.rows))

    def packed(self):
        batches = prepare.prepare_packs(self.source, self.folder, pack_kib=512)
        return [json.loads((self.folder / b["file"]).read_text()) for b in batches]

    def retrieve(self, data):
        def get(req, timeout):
            return io.BytesIO(data[req.full_url.split("/")[-1]])
        return patch.object(publish, "urlopen", side_effect=get)

    def blobs(self):
        return {p.name: p.read_bytes() for p in (self.folder / "blobs").iterdir()}

    def verify_files(self, count):
        for row in self.rows[:count]:
            self.assertEqual((self.work / row["sha256"]).read_bytes(),
                             (self.root / row["source"]).read_bytes())

    @patch.dict(os.environ, GH_TOKEN="mock")
    def test_multi_topic_and_spanning_image(self):
        batch, = self.packed()
        self.assertEqual(len(batch["images"]), 4)
        self.assertEqual(batch["mode"], "verify")
        self.assertEqual(len(batch["packs"]), 3)
        for secret in ("not public", ".local", "private", "source"):
            self.assertNotIn(secret, json.dumps(batch))
        with self.retrieve(self.blobs()):
            publish.stage_batch(batch, self.work)
        self.verify_files(4)

    @patch.dict(os.environ, GH_TOKEN="mock")
    def test_legacy(self):
        batch = prepare.prepare(self.source, include_originals=True)
        self.assertNotIn("packs", batch)
        payloads = {item["blob"]: (self.root / r["source"]).read_bytes()
                    for item, r in zip(batch["images"], self.rows)}
        with self.retrieve(payloads):
            publish.stage_batch(batch, self.work)
        self.verify_files(5)

    def test_batch_boundaries(self):
        with patch.object(publish, "MAX_IMAGES", 2):
            first, second = self.packed()
        self.assertEqual([len(b["images"]) for b in [first, second]], [2, 2])
        self.assertNotEqual(first["batch_id"], second["batch_id"])
        self.folder = self.root / "smaller"
        with patch.object(publish, "MAX_BATCH", self.rows[1]["size"]):
            self.assertEqual([len(b["images"]) for b in self.packed()], [1, 1, 2])

    def test_duplicates_across_batches(self):
        self.add("FIRST/images/ONE.webp", b"RIFF1234WEBP")
        with patch.object(publish, "MAX_IMAGES", 2), self.assertRaisesRegex(ValueError, "Duplicate"):
            self.packed()
        self.assertFalse((self.folder / "plan.json").exists())

    def test_path_and_size(self):
        self.rows[0]["source"] = str(Path(__file__).resolve())
        self.source.write_text(json.dumps(self.rows))
        with self.assertRaisesRegex(ValueError, "outside"):
            self.packed()
        with self.assertRaises(ValueError):
            prepare.prepare_packs(self.source, self.root / "huge", pack_kib=4097)

    def test_invalid_metadata(self):
        batch, = self.packed()
        for field, val in [("format", "v999"), ("mode", "bad"), ("packs", [])]:
            with self.assertRaises(ValueError):
                publish.validate_batch(dict(batch, **{field: val}))
        for group, field, val in [("images", "key", "museum-notes/one/images/../x.webp"),
                                  ("images", "size", True), ("images", "content_type", "image/jpeg"),
                                  ("images", "source", "local"), ("packs", "size", 1),
                                  ("packs", "size", publish.MAX_PACK + 1),
                                  ("packs", "blob", "invalid"), ("packs", "sha256", "invalid")]:
            bad = deepcopy(batch)
            bad[group][0][field] = val
            with self.assertRaises(ValueError):
                publish.validate_batch(bad)

    @patch.dict(os.environ, GH_TOKEN="mock")
    def test_bad_bytes_and_wrong_order(self):
        batch, = self.packed()
        parts = self.blobs()
        key = batch["packs"][0]["blob"]
        for damaged in (parts[key][:-1], parts[key] + b"x", b"x" + parts[key][1:]):
            with self.retrieve({**parts, key: damaged}), self.assertRaises(ValueError):
                publish.stage_batch(batch, self.work)
        with self.retrieve(parts), self.assertRaises(ValueError):
            publish.stage_batch(dict(batch, packs=list(reversed(batch["packs"]))), self.work)
        # Valid pack with a bad image digest must still fail.
        batch["images"][0]["sha256"] = "0" * 64
        with self.retrieve(parts), self.assertRaises(ValueError):
            publish.stage_batch(batch, self.work)

    @patch.dict(os.environ, GH_TOKEN="mock")
    def test_verify_cannot_publish(self):
        batch, = self.packed()
        out = self.root / "output"
        with patch.dict(os.environ, RUNNER_TEMP=str(self.root), GITHUB_OUTPUT=str(out)), \
                patch.object(publish, "batch", return_value=batch), self.retrieve(self.blobs()), \
                patch.object(publish, "client") as client:
            publish.main("stage")
            self.assertEqual(out.read_text(), "publish=no\n")
            with self.assertRaises(ValueError):
                publish.main("publish")
            client.assert_not_called()


if __name__ == "__main__":
    unittest.main()
