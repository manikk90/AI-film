"""Checks for the vendored cinematic-film skill (.claude/skills/cinematic-film, MIT, third_party/cinematic-skill).
The render check builds the skill's own shipped template in a temporary folder with a SYNTHETIC espeak-ng voice."""
import json
import pathlib
import py_compile
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = pathlib.Path(__file__).resolve().parents[1]
SKILL = REPO / ".claude/skills/cinematic-film"
VENDOR = REPO / "third_party/cinematic-skill"
SCRIPTS = SKILL / "scripts"


def has_skia():
    try:
        import skia  # noqa: F401
        return True
    except Exception:
        return False


class VendoredTest(unittest.TestCase):
    def test_licence_and_source_are_kept(self):
        self.assertIn("MIT License", (VENDOR / "LICENSE").read_text(encoding="utf-8"))
        note = (VENDOR / "STUDIO_IMPORT.md").read_text(encoding="utf-8")
        md = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        for text in (note, md):
            self.assertIn("Moh4696/cinematic-skill", text)
            self.assertIn("bf43556", text)

    def test_skill_files_are_complete(self):
        md = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(md.startswith("---\nname: cinematic-film\n"))
        for script in ("check_setup", "new_project", "tts_say", "split_takes", "build_narration", "make_beats",
                       "fetch_commons", "make_map", "prep_assets", "engine", "render", "build_sfx", "mix_soundtrack",
                       "burn_captions"):
            with self.subTest(script=script):
                self.assertIn("scripts/{}.py".format(script), md)
                py_compile.compile(str(SCRIPTS / (script + ".py")), doraise=True)
        for ref in ("story", "film", "archive", "voice", "sound", "performance"):
            self.assertTrue((SKILL / "references" / (ref + ".md")).is_file(), ref)
        for proj in ("template", "wright-flyer"):
            for name in ("script.json", "photos.json", "scene.py"):
                self.assertTrue((SKILL / "assets" / proj / name).is_file(), proj + "/" + name)

    def test_studio_notes_keep_the_studio_rules(self):
        md = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        notes = md.split("# Cinematic film", 1)[0]
        for must in ("studio/WORKFLOW.md", "studio/script_check.py", "G3", "always the owner", "ElevenLabs",
                     "Devanagari", "1080x1920", "mann footage add", "recreation", "prep_assets.py", "Never post",
                     "recorded", "projects/<slug>/film"):
            with self.subTest(rule=must):
                self.assertIn(must, notes)

    def test_wired_into_the_studio(self):
        for rel in ("AGENTS.md", "studio/README.md", "studio/LEARNINGS.md"):
            with self.subTest(file=rel):
                self.assertIn("cinematic-film", (REPO / rel).read_text(encoding="utf-8"))
        self.assertIn("third_party/cinematic-skill/requirements.txt", (REPO / "studio/setup_env.sh").read_text())


@unittest.skipUnless(has_skia() and shutil.which("ffmpeg") and shutil.which("espeak-ng"),
                     "needs skia-python, FFmpeg and espeak-ng")
class TemplateRenderTest(unittest.TestCase):
    def run_script(self, name, *args, cwd):
        out = subprocess.run([sys.executable, "-I", str(SCRIPTS / name), *args], cwd=cwd, capture_output=True,
                             text=True, timeout=300)
        self.assertEqual(out.returncode, 0, name + ": " + (out.stderr or out.stdout)[-800:])
        return out.stdout

    def test_template_times_to_a_voice_and_renders_a_still(self):
        with tempfile.TemporaryDirectory() as d:
            self.run_script("new_project.py", "film", cwd=d)
            proj = pathlib.Path(d, "film")
            for step in ("tts_say.py", "split_takes.py", "build_narration.py", "make_beats.py", "prep_assets.py"):
                self.run_script(step, "--project", "film", cwd=d)
            timing = json.loads((proj / "audio/timing.json").read_text(encoding="utf-8"))
            self.assertTrue(timing)
            self.run_script("render.py", "--project", "film", "--probe", "2.0", "--size", "640x360", cwd=d)
            stills = list((proj / "out/probe").glob("*.png"))
            self.assertEqual(len(stills), 1)
            from PIL import Image
            with Image.open(stills[0]) as im:
                self.assertEqual(im.size, (640, 360))
                self.assertGreater(len(set(im.convert("L").tobytes())), 20)   # a drawn frame, not a blank one


if __name__ == "__main__":
    unittest.main()
