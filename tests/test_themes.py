"""Every theme in the repo is reachable through /theme (studio/themes.py)."""
import contextlib
import io
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "studio"))
import themes as T  # noqa: E402


def slugs(group):
    return {t["slug"] for t in T.themes() if t["group"] == group}


def folders(rel, name):
    return {p.parent.name for p in (ROOT / rel).glob(f"*/{name}")}


class ThemesTest(unittest.TestCase):
    def test_every_library_is_complete(self):
        """Counted from the folders and scripts themselves, not from the catalogues the tool reads."""
        self.assertEqual(slugs("draft"), folders("styles", "STYLE.md"))
        self.assertEqual(slugs("edit"), folders("editor/styles", "STYLE_SHEET.md"))
        self.assertEqual(slugs("library"),
                         {p.name for p in (ROOT / "third_party/lemo-opuscar/styles").iterdir() if p.is_dir()})
        self.assertEqual(len(slugs("cartoon")), len(list((ROOT / "docs/animation-styles/higgsfield").glob("[0-9]*.md"))))
        out = subprocess.run([sys.executable, str(ROOT / T.PAINT / "scripts/new_painting.py"), "--list-styles"],
                             capture_output=True, text=True, check=True).stdout
        self.assertEqual(slugs("painting"), {x.split()[0] for x in out.splitlines()})

    def test_every_theme_has_a_real_spec_and_a_real_command(self):
        seen = set()
        for t in T.themes():
            with self.subTest(theme=f"{t['group']}:{t['slug']}"):
                self.assertNotIn((t["group"], t["slug"]), seen)
                seen.add((t["group"], t["slug"]))
                self.assertIn(t["group"], T.GROUPS)
                self.assertTrue(t["name"] and t["use"] and (t["look"] or t["uses"]))
                self.assertTrue((ROOT / t["spec"].split("#")[0]).is_file(), t["spec"])
                cmd = re.match(r"/([\w-]+)", t["use"])
                if cmd:
                    self.assertTrue((ROOT / ".claude/skills" / cmd[1] / "SKILL.md").is_file(), t["use"])

    def test_library_status_follows_each_style(self):
        """A style whose still studio/lemo.py refuses is never offered a still, and outside material is flagged."""
        by = {t["slug"]: t for t in T.themes() if t["group"] == "library"}
        for s in T.load("studio/lemo_specs.json"):
            with self.subTest(style=s["slug"]):
                t = by[s["slug"]]
                refused = s["still_mode"] in ("excluded-rights", "render-only")
                self.assertEqual("lemo.py still" in t["use"], not refused)
                self.assertEqual(bool(t["note"]), refused or bool(s["rights_flags"]))
        self.assertIn("Status: NOT ready", T.card(by["living-screencast"]))
        self.assertNotIn("Status: ready", T.card(by["living-screencast"]))

    def test_find_and_show(self):
        rows = T.themes()
        self.assertEqual({t["slug"] for t in T.find(["मधुबनी"], rows)}, {"madhubani"})
        self.assertIn("wedding-cinematic", [t["slug"] for t in T.find(["wedding"], rows)])
        self.assertEqual(T.find(["chai"], rows)[0]["slug"], "liquid-motion")  # before "supply chains"
        self.assertEqual(T.find(["zzzz"], rows), [])
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(T.main(["show", "brick", "toy"]), 0)
            self.assertEqual(T.main(["show", "/3d-explainer"]), 0)
            self.assertEqual(T.main(["show", "no-such-theme"]), 1)

    def test_skill_counts_match(self):
        text = (ROOT / ".claude/skills/theme/SKILL.md").read_text(encoding="utf-8").split("---")[1]
        for group, words in (("library", "coded film styles"), ("painting", "living-painting looks"),
                             ("edit", "edit styles"), ("draft", "draft styles"), ("prompt", "format prompts"),
                             ("cartoon", "cartoon references"), ("colour", "colour themes")):
            self.assertIn(f"{len(slugs(group))} {words}", text)

    def test_markdown_list_names_every_theme(self):
        page = T.markdown(T.themes())
        for t in T.themes():
            self.assertRegex(page, rf"`/?{re.escape(t['slug'])}`")


if __name__ == "__main__":
    unittest.main()
