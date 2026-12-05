import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "batch_manifest.py"


class BatchManifestTest(unittest.TestCase):
    def test_overwrite_preserves_inputs_and_keeps_outputs_unique(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp).resolve()
            original = source / "plot.png"
            original.write_bytes(b"original input")
            (source / "plot.jpg").touch()
            command = [sys.executable, str(SCRIPT), tmp, "--overwrite", "--write"]

            subprocess.run(command, check=True, capture_output=True)
            manifest = json.loads((source / "drawio_batch_manifest.json").read_text(encoding="utf-8"))
            previews = {Path(entry["preview"]) for entry in manifest["entries"]}
            self.assertEqual(len(previews), 2)
            self.assertNotIn(original, previews)

            rejected = subprocess.run(command + ["--manifest", str(original)], capture_output=True)
            self.assertNotEqual(rejected.returncode, 0)
            self.assertEqual(original.read_bytes(), b"original input")
