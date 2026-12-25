"""The 3D scene build order (studio/CREATIVE_DIRECTION.md §10) stays complete, in order and wired in."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STEPS = ["Frame first", "Procedural modeling", "PBR materials", "Instancing", "Shadows", "Water shader",
         "Emissive lighting", "Particle systems", "Bloom + colour grading"]


class SceneStepsTest(unittest.TestCase):
    def test_steps_in_order(self):
        section = (ROOT / "studio/CREATIVE_DIRECTION.md").read_text(encoding="utf-8").split("## 10. ")[1]
        rows = [line.split("|")[2].strip() for line in section.splitlines()
                if line.startswith("| ") and line.split("|")[1].strip().isdigit()]
        self.assertEqual(len(rows), len(STEPS))
        for row, step in zip(rows, STEPS):
            self.assertTrue(row.startswith(step), f"{row!r} is not {step!r}")

    def test_wired_where_scenes_are_ordered_and_built(self):
        for path in ("AGENTS.md", ".claude/agents/director.md", ".claude/skills/3d-documentary/SKILL.md",
                     "studio/templates/WORK_ORDER.md", "studio/SKILL_HARNESS.md", "studio/WORKFLOW.md",
                     "studio/README.md", "studio/LEARNINGS.md"):
            self.assertIn("§10", (ROOT / path).read_text(encoding="utf-8"), path)


if __name__ == "__main__":
    unittest.main()
