"""Synthetic Bob manifest/build regression; no media or production data."""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "assets" / "example_scene.json"
BUILDER = ROOT / "scripts" / "build_scene.py"


class TestBobBuilder(unittest.TestCase):
    def test_build_and_embedded_scene(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "scene.html"
            subprocess.run([sys.executable, str(BUILDER), str(FIXTURE), "--out", str(output)], check=True)
            html = output.read_text()
            self.assertIn("/*BOB_SCENE*/{", html)
            self.assertNotIn("/*BOB_SCENE*/null", html)
            self.assertIn("Synthetic blocking regression", html)

    def test_invalid_scale_and_shot_gap(self):
        base = json.loads(FIXTURE.read_text())
        for mutation in ("scale", "shot"):
            data = copy.deepcopy(base)
            if mutation == "scale":
                data["entities"][1]["scale"][1] = 0
            else:
                data["shots"][1]["start"] = 2.5
            with tempfile.TemporaryDirectory() as tmp:
                src = Path(tmp) / "bad.json"
                src.write_text(json.dumps(data))
                result = subprocess.run([sys.executable, str(BUILDER), str(src), "--out", str(Path(tmp) / "bad.html")], capture_output=True)
                self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
