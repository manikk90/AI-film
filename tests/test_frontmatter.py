"""Strict-YAML check of every skill and agent frontmatter block.

Claude Code reads frontmatter leniently, but other loaders (the claude.ai plugin upload among them) use a strict
YAML parser and reject the whole bundle over one bad file. An unquoted description that contains ": " is the usual
cause. This parses each block with yaml.safe_load and checks the fields loaders rely on."""

import re
import unittest
from pathlib import Path

try:
    import yaml
except ImportError:  # CI installs PyYAML (.github/workflows/python-package.yml)
    yaml = None

REPO = Path(__file__).resolve().parents[1]
FRONT = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n", re.S)
MAX_DESCRIPTION = 1024


def _files():
    skills = sorted((REPO / ".claude" / "skills").glob("*/SKILL.md"))
    agents = sorted((REPO / ".claude" / "agents").glob("*.md"))
    return [(p, p.parent.name) for p in skills] + [(p, p.stem) for p in agents]


@unittest.skipUnless(yaml, "PyYAML is not installed")
class FrontmatterTest(unittest.TestCase):
    def test_there_are_skills_and_agents(self):
        files = _files()
        self.assertTrue(any(p.name == "SKILL.md" for p, _ in files))
        self.assertTrue(any(p.parent.name == "agents" for p, _ in files))

    def test_frontmatter_is_strict_yaml_with_valid_name_and_description(self):
        for path, expected in _files():
            rel = path.relative_to(REPO)
            with self.subTest(file=str(rel)):
                m = FRONT.match(path.read_text(encoding="utf-8"))
                self.assertIsNotNone(m, f"{rel}: no --- frontmatter block at the top")
                try:
                    front = yaml.safe_load(m.group(1))
                except yaml.YAMLError as e:
                    self.fail(f"{rel}: frontmatter is not valid YAML (quote values that contain ': '): {e}")
                self.assertIsInstance(front, dict, f"{rel}: frontmatter is not a mapping")
                self.assertEqual(front.get("name"), expected, f"{rel}: name must match the file/folder name")
                desc = front.get("description")
                self.assertIsInstance(desc, str, f"{rel}: description must be a string")
                self.assertTrue(desc.strip(), f"{rel}: description is empty")
                self.assertLessEqual(len(desc), MAX_DESCRIPTION, f"{rel}: description is {len(desc)} chars")


if __name__ == "__main__":
    unittest.main()
