import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "studio"))
import longdoc  # noqa: E402


class MonotoneCubicTest(unittest.TestCase):
    def test_passes_through_keys(self):
        keys = [(0, 0), (10, 5), (20, 5), (30, 12)]
        f = longdoc.monotone_cubic(keys)
        for t, v in keys:
            self.assertAlmostEqual(f(t), v)

    def test_never_overshoots(self):
        # a long move then a hold: Catmull-Rom would overshoot past 10 here
        keys = [(0, 0), (100, 10), (110, 10), (200, 10.5)]
        f = longdoc.monotone_cubic(keys)
        vals = [f(t / 10) for t in range(0, 2001)]
        self.assertLessEqual(max(vals[:1101]), 10 + 1e-9)
        for a, b in zip(vals, vals[1:]):
            self.assertGreaterEqual(b, a - 1e-9)

    def test_clamps_and_validates(self):
        f = longdoc.monotone_cubic([(1, 2), (3, 4)])
        self.assertEqual(f(-5), 2)
        self.assertEqual(f(99), 4)
        with self.assertRaises(ValueError):
            longdoc.monotone_cubic([(1, 2), (1, 3)])


class BudgetTest(unittest.TestCase):
    def test_guide_table_numbers(self):
        # 15 min at 24 fps = 21,600 frames; 10 s/frame = 60 h
        b = longdoc.render_budget({"fps": 24, "chapters": [{"id": "all", "seconds": 900, "spf": 10}]}, 8)
        self.assertEqual(b["frames"], 21600)
        self.assertAlmostEqual(b["hours"], 60)
        self.assertAlmostEqual(b["nights"], 7.5)

    def test_missing_spf_is_an_error(self):
        with self.assertRaises(ValueError):
            longdoc.render_budget({"chapters": [{"id": "ch01", "seconds": 60}]})

    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "b.json")
            with open(p, "w") as fh:
                json.dump({"chapters": [{"id": "ch00", "seconds": 45, "spf": 4}]}, fh)
            self.assertEqual(longdoc.main(["budget", p]), 0)
            self.assertEqual(longdoc.main(["budget", os.path.join(d, "none.json")]), 2)
        self.assertEqual(longdoc.word_budget(15, 2.3), 2070)


if __name__ == "__main__":
    unittest.main()
