"""The film-crew skill and its cut-sheet checker (studio/cut_sheet.py). Synthetic rows only."""
import contextlib
import csv
import io
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "studio"))
import cut_sheet as C  # noqa: E402

SKILL = ROOT / "skills/film-crew/SKILL.md"
DESKS = ["director", "storyboard", "camera", "motion-3d", "type", "edit", "sound"]


def row(shot, start, end, out=(), into=(), reason="r"):
    r = {"shot": shot, "start": str(start), "end": str(end), "cut_reason": reason}
    r.update(zip(C.OUT, map(str, out)))
    r.update(zip(C.IN, map(str, into)))
    return r


class CutSheet(unittest.TestCase):
    def good(self):
        return [row("SH_001", 0, 60), row("SH_002", 60, 120, out=(.58, .42, .12)),
                row("SH_003", 120, 216, into=(.58, .42, .12))]

    def test_clean_sheet_passes(self):
        self.assertEqual(C.check(self.good(), 216), [])

    def test_ranges(self):
        for start, word in ((61, "gap of 1"), (59, "overlap of 1")):
            rows = self.good()
            rows[1]["start"] = str(start)
            self.assertIn(word, " ".join(C.check(rows, 216)))
        self.assertIn("the film has 240 frames", " ".join(C.check(self.good(), 240)))
        self.assertIn("not after start", " ".join(C.check([row("A", 0, 0)], 1)))
        self.assertIn("expected 0", " ".join(C.check([row("A", 5, 10)], 10)))
        self.assertIn("whole frame", " ".join(C.check([row("A", 0, "2.5")], 10)))
        self.assertEqual(C.check([], 10), ["no shots"])

    def test_ids_and_reasons(self):
        found = " ".join(C.check([row("A", 0, 5), row("A", 5, 10, reason=" "), row("", 10, 12)], 12))
        for want in ("used twice", "no cut reason", "row 3: no shot ID"):
            self.assertIn(want, found)

    def test_match_limit_scales_with_width(self):
        def shifted(px, w):
            rows = self.good()
            rows[2]["in_x"] = str(.58 + px / w)
            return C.check(rows, 216, (w, 1920))
        self.assertEqual(shifted(5, 1080), [])
        self.assertIn("centre is 6.0 px off", " ".join(shifted(6, 1080)))
        self.assertEqual(shifted(9, 2160), [])
        self.assertTrue(shifted(11, 2160))

    def test_match_height_and_diameter(self):
        rows = self.good()
        rows[2]["in_y"] = str(.42 + 6 / 1920)
        self.assertIn("6.0 px off", " ".join(C.check(rows, 216)))
        rows = self.good()
        rows[2]["in_d"] = "0.2"
        self.assertIn("diameter differs", " ".join(C.check(rows, 216)))

    def test_bad_match_values(self):
        for key, value, want in (("in_x", "", "all three or none"), ("in_x", "58", "fractions"),
                                 ("in_x", "nan", "fractions"), ("in_x", "left", "not a number")):
            rows = self.good()
            rows[2][key] = value
            self.assertIn(want, " ".join(C.check(rows, 216)))
        rows = self.good()
        rows[2] = row("SH_003", 120, 216)
        self.assertIn("only one side", " ".join(C.check(rows, 216)))
        rows = self.good()[:2]
        self.assertIn("no next shot", " ".join(C.check(rows, 120)))

    def run_main(self, text, *args):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "cuts.csv"
            p.write_text(text, encoding="utf-8")
            out = io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                try:
                    code = C.main([str(p), *args])
                except SystemExit as e:
                    code = e.code
            return code, out.getvalue()

    def test_the_example_in_the_skill_passes(self):
        text = re.search(r"```csv\n(.*?)```", SKILL.read_text(encoding="utf-8"), re.S).group(1)
        self.assertEqual(len(list(csv.DictReader(io.StringIO(text)))), 3)
        self.assertEqual(self.run_main(text, "--fps", "24", "--seconds", "9")[0], 0)
        self.assertEqual(self.run_main(text, "--frames", "215")[0], 1)

    def test_bad_input_is_exit_2(self):
        self.assertEqual(self.run_main("shot,start\nA,0\n", "--frames", "5")[0], 2)
        for args in ((), ("--seconds", "9"), ("--frames", "0"), ("--frames", "9", "--size", "big"),
                     ("--seconds", "inf", "--fps", "24")):
            self.assertEqual(self.run_main("shot,start,end,cut_reason\nA,0,9,x\n", *args)[0], 2, args)

    def test_direction_finds_defaults(self):
        def shots(n=3, **over):
            rows = []
            for i in range(n):
                r = row(f"S{i}", i * 10, i * 10 + 10, reason=f"reason {i}")
                r.update(size=("WS", "CU")[i % 2], move="locked", look=f"thing {i}", feel=f"feel {i}", hear="door")
                rows.append(r)
            rows[1].update(over)
            return " ".join(C.direction(rows))
        self.assertEqual(shots(), "")
        self.assertEqual(shots(hear="music"), "")
        self.assertIn("is a default", shots(look="music"))
        for over, want in (({"look": ""}, "look is empty"), ({"feel": "epic"}, "is a default"),
                           ({"look": "his hand and the door"}, "more than one thing"), ({"size": "wide"}, "size must be"),
                           ({"cut_reason": "Reason 0"}, "same cut reason as S0"), ({"move": "push"}, "why it moves"),
                           ({"move": "push: cinematic"}, "why it moves"), ({"size": "WS"}, "three WS shots in a row")):
            self.assertIn(want, shots(**over), over)
        self.assertIn("nearly the same length", shots(5))
        same = [dict(row(f"S{i}", 0, 9, reason=str(i)), size="WS", move="locked", look="a", feel="fear", hear="b") for i in range(3)]
        self.assertIn("feeling never changes", " ".join(C.direction(same)))

    def test_direction_needs_its_columns(self):
        plain = "shot,start,end,cut_reason\nA,0,9,he turns\n"
        self.assertEqual(self.run_main(plain, "--frames", "9")[0], 0)
        self.assertEqual(self.run_main(plain, "--frames", "9", "--direction")[0], 2)
        text = re.search(r"```csv\n(.*?)```", SKILL.read_text(encoding="utf-8"), re.S).group(1)
        self.assertEqual(self.run_main(text, "--frames", "216", "--direction"), (0, "ok: 3 shots, 216 frames\n"))


class Skill(unittest.TestCase):
    def test_every_desk_exists_and_is_linked(self):
        text = SKILL.read_text(encoding="utf-8")
        for d in DESKS:
            self.assertIn(f"](references/{d}.md)", text)
            self.assertIn("**Check:**", (SKILL.parent / "references" / f"{d}.md").read_text(encoding="utf-8"), d)
        self.assertEqual(sorted(p.stem for p in (SKILL.parent / "references").glob("*.md")), sorted(DESKS))

    def test_the_gate_stays_the_owners(self):
        self.assertIn("The storyboard (G3) is the owner's in every mode", SKILL.read_text(encoding="utf-8"))

    def test_the_studio_points_at_it(self):
        for rel in ("studio/WORKFLOW.md", "studio/templates/WORK_ORDER.md", "docs/SKILLS.md", "AGENTS.md",
                    ".claude/agents/director.md", ".claude/agents/mann.md", "skills/storyboard-keyframes/SKILL.md"):
            self.assertIn("film-crew", (ROOT / rel).read_text(encoding="utf-8"), rel)


if __name__ == "__main__":
    unittest.main()
