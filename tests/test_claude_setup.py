"""Every skill in skills/ and every learning file is reachable from Claude Code (studio/claude_setup.py)."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "studio"))
import claude_setup as C  # noqa: E402


class ClaudeSetupTest(unittest.TestCase):
    def test_repo_is_in_sync(self):
        self.assertEqual(C.problems(), [])

    def test_entry_points_link_to_the_real_skill(self):
        for path, _, _ in C.plan():
            text = path.read_text(encoding="utf-8")
            self.assertIn(f"skills/{path.parent.name}/SKILL.md", text)  # hand-written ones may name it without a link
            if C.MARK in text:
                self.assertIn(f"](../../../skills/{path.parent.name}/SKILL.md)", text)

    def test_hook_command_prints_the_brief_from_any_folder(self):
        hooks = json.loads((ROOT / ".claude/settings.json").read_text(encoding="utf-8"))["hooks"]["SessionStart"]
        with tempfile.TemporaryDirectory() as td:
            out = subprocess.run(["bash", "-c", hooks[0]["hooks"][0]["command"]], cwd=td, capture_output=True,
                                 text=True, env=dict(os.environ, CLAUDE_PROJECT_DIR=str(ROOT)), timeout=60)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertLess(len(out.stdout), 10000)
        for rel in C.LEDGERS:
            self.assertIn(rel, out.stdout)

    def test_brief_names_only_real_skills(self):
        import re
        routes = C.ROUTES.replace("`studio/STYLE_MENU.md`", "")
        for name in re.findall(r"`([\w-]+)`", routes):
            self.assertTrue((ROOT / ".claude/skills" / name / "SKILL.md").is_file(), name)

    def test_brief_keeps_every_live_owner_rule_and_fits(self):
        ledger = "## Global\n" + "".join(
            f"- 2026-01-{d:02d} · owner · Rule {d} {'word ' * 200} Why: because. Source: \"x\" (p)\n" for d in range(1, 29))
        ledger += "- ~~superseded 2026-02-01~~ 2026-01-01 · owner · Dead rule.\n- 2026-01-02 · observed · Seen.\n## Social\n"
        with tempfile.TemporaryDirectory() as td:
            (Path(td) / "studio").mkdir()
            (Path(td) / "studio/LEARNINGS.md").write_text(ledger, encoding="utf-8")
            text = C.context(Path(td))
        self.assertLessEqual(len(text), C.LIMIT)
        for d in range(1, 29):
            self.assertIn(f"Rule {d} ", text)
        self.assertLess(text.index("Rule 28 "), text.index("Rule 1 "))
        for gone in ("Dead rule", "Seen.", "because"):
            self.assertNotIn(gone, text)

    def test_unsynced_skill_and_unlisted_ledger_are_reported(self):
        with tempfile.TemporaryDirectory() as td:
            s = Path(td) / "skills/new-skill"
            s.mkdir(parents=True)
            (s / "SKILL.md").write_text("---\nname: new-skill\ndescription: Does a thing: well.\n---\n", encoding="utf-8")
            (s / "LEARNINGS.md").write_text("x", encoding="utf-8")
            found = "\n".join(C.problems(Path(td)))
        self.assertIn("new-skill/SKILL.md: missing", found)
        self.assertIn("skills/new-skill/LEARNINGS.md: learning file is not in LEDGERS", found)


if __name__ == "__main__":
    unittest.main()
