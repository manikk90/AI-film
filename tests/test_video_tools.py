"""Checks for the studio's video toolbox (studio/video_tools.json + studio/video_tools.py). No tool is installed or
downloaded here: install plans are dry runs into a temporary cache, and the media check uses a SYNTHETIC tone."""
import contextlib
import io
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "studio"))
import video_tools as V  # noqa: E402

DATA, TOOLS = V.load()
ASKED = {"yt-dlp", "pyscenedetect", "auto-editor", "ai-shorts-generator", "whisperx", "faster-whisper", "mediapipe",
         "yolo", "sam2", "propainter", "codeformer", "real-esrgan", "rife", "demucs", "deepfilternet", "chatterbox",
         "opencut", "ffmpeg"}   # the owner's list of 18 repos, 2026-12-07


def run_cli(*args, env=None):
    return subprocess.run([sys.executable, str(REPO / "studio/video_tools.py"), *args], capture_output=True, text=True,
                          env=env)


class RegistryTest(unittest.TestCase):
    def test_all_18_tools_with_licence_use_and_a_dated_check(self):
        ids = [t["id"] for t in DATA["tools"]]
        self.assertEqual(len(ids), 18)
        self.assertEqual(set(ids), ASKED)
        for t in DATA["tools"]:
            with self.subTest(tool=t["id"]):
                for key in ("repo", "licence", "use", "stage", "job", "install", "check", "verified"):
                    self.assertTrue(t.get(key), key)
                self.assertIn(t["use"], V.USES)
                self.assertRegex(t["verified"], r"^20\d\d-\d\d-\d\d: ")
                self.assertIn(t["install"]["kind"], {"pip", "venv", "repo", "system", "app"})

    def test_licence_gates_match_the_licences(self):
        nc = {t["id"] for t in DATA["tools"] if t["use"] == "nc"}
        self.assertEqual(nc, {"propainter", "codeformer"})
        for tid in nc:
            self.assertIn("non-commercial", TOOLS[tid]["licence"])
        self.assertEqual(TOOLS["yolo"]["use"], "agpl")
        self.assertIn("AGPL", TOOLS["yolo"]["licence"])

    def test_opencv_and_torch_clashes_are_kept_out_of_the_studio_python(self):
        for tid in ("pyscenedetect", "yolo"):   # would pull opencv-python over MediaPipe's opencv-contrib
            self.assertIn(TOOLS[tid]["install"]["spec"][0], TOOLS[tid]["install"]["no_deps"])
        for tid in ("whisperx", "deepfilternet", "chatterbox"):   # pinned torch / numpy
            self.assertEqual(TOOLS[tid]["install"]["kind"], "venv")


class PlanTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)
        self.env = mock.patch.dict(os.environ, {"AIFILM_CACHE": self.tmp})
        self.env.start()
        self.addCleanup(self.env.stop)

    def cmds(self, tid):
        return [s.get("cmd") for s in V.plan(DATA, TOOLS[tid]) if "cmd" in s]

    def test_no_deps_and_cpu_wheels(self):
        with mock.patch.object(V, "cpu_torch_index", return_value=True):
            cmds = self.cmds("yolo")
        self.assertIn("--no-deps", next(c for c in cmds if c[-1] == "ultralytics"))
        self.assertIn("https://download.pytorch.org/whl/cpu", next(c for c in cmds if c[-1] == "torchvision"))
        with mock.patch.object(V, "cpu_torch_index", return_value=False):
            self.assertNotIn("--index-url", next(c for c in self.cmds("yolo") if c[-1] == "torchvision"))

    def test_venv_plan_is_isolated_and_reusable(self):
        cmds = self.cmds("whisperx")
        self.assertTrue(any(self.tmp in " ".join(c) and "venvs/whisperx" in " ".join(c) for c in cmds))
        self.assertTrue(any("triton" in c for c in cmds))
        py = pathlib.Path(self.tmp, "venvs", "whisperx", "bin", "python")
        py.parent.mkdir(parents=True)
        py.write_text("")
        self.assertFalse(any(c[:2] == ["uv", "venv"] or c[-2:] == ["venv", str(py.parent.parent)] for c in self.cmds("whisperx")))

    def test_system_packages_are_never_run(self):
        with mock.patch.object(V.shutil, "which", return_value=None):
            steps = V.plan(DATA, TOOLS["ffmpeg"])
        self.assertEqual(len(steps), 1)
        self.assertIn("note", steps[0])

    def test_weights_land_where_the_tool_looks(self):
        steps = [s for s in V.plan(DATA, TOOLS["codeformer"]) if "download" in s]
        self.assertTrue(steps[0]["to"].endswith("repos/codeformer/weights/CodeFormer/codeformer.pth"))
        rife = [s for s in V.plan(DATA, TOOLS["rife"]) if "download" in s][0]
        self.assertTrue(rife["unzip"])
        self.assertIn("repos/rife", rife["to"])

    def test_old_repos_get_their_torch_before_the_requirements(self):
        for tid in ("propainter", "codeformer"):   # torch 2.16 removed what CodeFormer imports
            pip = [" ".join(c) for c in self.cmds(tid) if "pip" in c]
            self.assertIn("torch==2.6.0", pip[0])
            self.assertIn("requirements.txt", pip[1])
            for uv in ("/usr/bin/uv", None):   # never the host's own Python: torch 2.6 has no wheels for 3.14
                with mock.patch.object(V.shutil, "which", lambda name, uv=uv: uv if name == "uv" else None):
                    venv = [" ".join(c) for c in self.cmds(tid) if "venv" in c]
                self.assertEqual(len(venv), 1)
                self.assertIn("3.12", venv[0])
        made = [s for s in V.plan(DATA, TOOLS["codeformer"]) if "write" in s]
        self.assertTrue(made[0]["write"].endswith("codeformer/basicsr/version.py"))
        (pathlib.Path(self.tmp) / "x").mkdir()
        step = dict(made[0], write=str(pathlib.Path(self.tmp) / "x" / "version.py"))
        with contextlib.redirect_stdout(io.StringIO()):
            V.run_step(step, True)
            self.assertFalse(pathlib.Path(step["write"]).exists())
            V.run_step(step, False)
        self.assertIn("__version__", pathlib.Path(step["write"]).read_text())

    def test_dry_run_installs_nothing(self):
        out = run_cli("install", "sam2", "rife", "--dry-run", env=dict(os.environ, AIFILM_CACHE=self.tmp))
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("download https://dl.fbaipublicfiles.com", out.stdout)
        self.assertEqual(list(pathlib.Path(self.tmp).iterdir()), [])


class RightsTest(unittest.TestCase):
    def test_nc_tool_needs_the_owners_words_per_project(self):
        with tempfile.TemporaryDirectory() as proj:
            ok, why = V.can_use(TOOLS["propainter"], proj)
            self.assertFalse(ok)
            self.assertIn("allow propainter", why)
            with self.assertRaises(V.Bad):
                V.allow(TOOLS["propainter"], proj, "   ")
            path = V.allow(TOOLS["propainter"], proj, "haan propainter use karo")
            self.assertTrue(V.can_use(TOOLS["propainter"], proj)[0])
            self.assertFalse(V.can_use(TOOLS["codeformer"], proj)[0])   # per tool, not a blanket yes
            rec = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(rec["propainter"]["words"], "haan propainter use karo")
        self.assertFalse(V.can_use(TOOLS["codeformer"])[0])   # no project, no use

    def test_commercial_tools_need_no_permission(self):
        self.assertTrue(V.can_use(TOOLS["sam2"])[0])
        self.assertTrue(V.can_use(TOOLS["yolo"])[0])
        with tempfile.TemporaryDirectory() as proj, self.assertRaises(V.Bad):
            V.allow(TOOLS["sam2"], proj, "yes")

    def test_cli_exit_codes(self):
        self.assertEqual(run_cli("list").returncode, 0)
        self.assertEqual(run_cli("doctor", "--json").returncode, 0)
        self.assertEqual(run_cli("can-use", "codeformer").returncode, 1)
        self.assertEqual(run_cli("can-use", "real-esrgan").returncode, 0)
        self.assertEqual(run_cli("where", "nope").returncode, 2)
        self.assertEqual(run_cli("install").returncode, 2)


class WiringTest(unittest.TestCase):
    def test_skill_names_every_tool_and_the_agents_point_to_it(self):
        skill = (REPO / ".claude/skills/video-tools/SKILL.md").read_text(encoding="utf-8")
        for tid in ASKED:
            self.assertIn("`{}`".format(tid), skill)
        for rel in (".claude/agents/mann.md", ".claude/agents/crew.md", "AGENTS.md", "studio/README.md"):
            with self.subTest(file=rel):
                self.assertIn("video_tools.py", (REPO / rel).read_text(encoding="utf-8"))


@unittest.skipUnless(shutil.which("ffmpeg"), "needs FFmpeg")
class DecodeTest(unittest.TestCase):
    def test_pcm16k_decodes_without_pyav(self):
        sys.path.insert(0, str(REPO))
        from aifilm.editor import tools
        with tempfile.TemporaryDirectory() as d:
            wav = pathlib.Path(d, "tone.wav")   # synthetic 1.5 s tone at 44.1 kHz stereo
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=f=440:d=1.5", "-ac", "2", "-ar", "44100",
                            str(wav)], check=True)
            pcm = tools.pcm16k(wav)
        self.assertEqual(str(pcm.dtype), "float32")
        self.assertAlmostEqual(len(pcm) / 16000, 1.5, delta=0.02)


if __name__ == "__main__":
    unittest.main()
