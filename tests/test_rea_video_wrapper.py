"""studio/rea_video.py: project lock, link download, model-limit gate. Synthetic fixtures only (fake CLIs)."""
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "studio"))
import rea_video  # noqa: E402
from aifilm.core import ProductionError  # noqa: E402


def script(path, body):
    path.write_text("#!/bin/sh\n" + body)
    path.chmod(path.stat().st_mode | stat.S_IEXEC)
    return str(path)


class ReaVideoWrapperTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.project = self.tmp / "proj"
        self.project.mkdir()
        self.log = self.tmp / "calls.txt"
        self.env = {
            "REA_VIDEO_BIN": script(self.tmp / "rea", f'echo "$@" >> {self.log}\n'
                                    f'[ -e {self.project}/.production.lock ] || exit 9\n'),
            "REA_VIDEO_YTDLP": script(self.tmp / "ytdlp",
                                      'out=""; while [ $# -gt 0 ]; do [ "$1" = -o ] && out="$2"; shift; done\n'
                                      'f=$(echo "$out" | sed "s/%(ext)s/mp4/"); echo x > "$f"; echo "$f"\n'),
        }
        self.old = {k: os.environ.get(k) for k in self.env}
        os.environ.update(self.env)
        self.home = self.tmp / "home"
        rea_video.USER_MODELS = self.home / "capabilities" / "models"

    def tearDown(self):
        for k, v in self.old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    def calls(self):
        return self.log.read_text().splitlines() if self.log.exists() else []

    def test_runs_under_project_lock_and_releases_it(self):
        self.assertEqual(rea_video.run(self.project, ["summary", "x/breakdown.json"]), 0)
        self.assertEqual(self.calls(), ["summary x/breakdown.json"])
        self.assertFalse((self.project / ".production.lock").exists())

    def test_busy_project_is_refused(self):
        (self.project / ".production.lock").write_text("1")
        with self.assertRaises(ProductionError):
            rea_video.run(self.project, ["review", "out"])
        self.assertEqual(self.calls(), [])

    def test_link_is_downloaded_before_decompose(self):
        out = str(self.project / "re" / "rea")
        rea_video.run(self.project, ["decompose", "https://example.com/v/1", "-o", out, "--lang", "en"])
        local = self.project / "re" / "evidence" / "source.mp4"
        self.assertTrue(local.is_file())
        self.assertEqual(self.calls(), [f"decompose {local} -o {out} --lang en"])

    def test_plan_refuses_third_party_limits(self):
        with self.assertRaises(ProductionError) as err:
            rea_video.run(self.project, ["plan", "out", "--model", "runway-gen-4.5"])
        self.assertIn("third-party", str(err.exception))
        self.assertEqual(self.calls(), [])

    def test_plan_needs_a_named_model(self):
        with self.assertRaises(ProductionError):
            rea_video.run(self.project, ["remake-run", str(self.project / "re" / "rea")])

    def test_dated_vendor_override_unlocks_plan(self):
        rea_video.USER_MODELS.mkdir(parents=True)
        (rea_video.USER_MODELS / "runway-gen-4.5.yaml").write_text(
            "models:\n  - id: runway-gen-4.5\n    name: Runway Gen-4.5\n"
            "    verified: {date: 2026-12-03, basis: vendor}\n")
        out = self.project / "re" / "rea"
        (out / "remake").mkdir(parents=True)
        (out / "remake" / "intent.yaml").write_text("model: runway-gen-4.5\n")
        self.assertEqual(rea_video.run(self.project, ["plan", str(out)]), 0)
        self.assertEqual(self.calls(), [f"plan {out}"])

    def test_cli_reports_errors_without_traceback(self):
        res = subprocess.run([sys.executable, str(REPO / "studio" / "rea_video.py"), str(self.tmp / "missing"), "summary"],
                             capture_output=True, text=True, env={**os.environ})
        self.assertEqual(res.returncode, 2)
        self.assertIn("project folder not found", res.stderr)


if __name__ == "__main__":
    unittest.main()
