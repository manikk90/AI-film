"""The sound plan: studio/sound_sheet.py and the placement in studio/sfx.py. Synthetic code sounds only, no network."""
import contextlib
import csv
import io
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "studio"))
import sfx  # noqa: E402
import sound_sheet as S  # noqa: E402

FPS = 24


def cut(shot, a, b, hear=""):
    return {"shot": shot, "start": str(a), "end": str(b), "cut_reason": "r", "hear": hear}


def snd(id, shot, frame, role="action", thing="door", source="want:a door", cause=None, end="", pan="0", dist="near",
        space="room"):
    return dict(id=id, shot=shot, frame=str(frame), end=str(end), role=role, thing=thing, source=source,
                cause=cause or f"contact {id}", pan=pan, dist=dist, space=space)


CUTS = [cut("A", 0, 48, "door"), cut("B", 48, 96, "silence"), cut("C", 96, 144)]


def plan():
    return [snd("b1", "A", 0, "bed", "wind", "want:wind", end=144), snd("b2", "A", 0, "bed", "board", "want:board", end=144),
            snd("h1", "A", 24, "hero"), snd("q", "B", 60, "silence", "", "", end=90, space=""), snd("h2", "C", 120)]


class Check(unittest.TestCase):
    def found(self, change=None, cuts=CUTS, **kw):
        rows = plan()
        if change:
            change(rows)
        return " | ".join(S.check(rows, cuts, FPS, **kw))

    def test_a_chosen_plan_passes(self):
        self.assertEqual(self.found(), "")

    def test_each_random_choice_is_named(self):
        cases = [
            (lambda r: r[2].update(cause="impact"), "cause is empty or a default"),
            (lambda r: r[2].update(shot="Z"), "not in the cut sheet"),
            (lambda r: r[2].update(role="loud"), "role must be"),
            (lambda r: r[2].update(source="door.mp3"), "source is file:"),
            (lambda r: r[2].update(source="code:nope"), "no code sound"),
            (lambda r: r[2].update(pan="2"), "pan -1 to 1"),
            (lambda r: r[2].update(id="b1"), "needs its own id"),
            (lambda r: r[2].update(frame="60"), "outside A"),
            (lambda r: r[4].update(source="want:another door"), "one thing, one sound"),
            (lambda r: r[4].update(space="hall"), "different spaces"),
            (lambda r: r[2].update(source="code:impact"), "a code sound for a real thing"),
            (lambda r: r[0].update(source="code:typing"), "b1: a code sound for a real thing"),
            (lambda r: r.extend(snd(f"w{i}", "A", 4 + 8 * i, "score", "whoosh", "code:whoosh", "the title lands")
                                for i in range(2)), "2 whoosh, riser or sting"),
            (lambda r: r.append(snd("h3", "A", 40, "hero")), "two hero sounds"),
            (lambda r: r.append(snd("h3", "C", 110, "hero")), "when all are loud"),
            (lambda r: r.append(snd("h3", "A", 25)), "two events within"),
            (lambda r: r.append(snd("h3", "B", 70)), "inside a silence"),
            (lambda r: r.pop(3), "0 silence(s)"),
            (lambda r: r.pop(0), "fewer than 2 ambience beds"),
            (lambda r: r[0].update(end="200"), "outside the film"),
            (lambda r: r[2].update(thing="bell"), "says hear 'door'"),
            (lambda r: r.extend(snd(f"w{i}", "A", 4 + 8 * i, "score", "whoosh", "code:whoosh") for i in range(2)),
             "whoosh, riser or sting"),
        ]
        for change, want in cases:
            self.assertIn(want, self.found(change), want)

    def test_layers_of_one_event_are_fine(self):
        self.assertEqual(self.found(lambda r: r.extend(snd(f"w{i}", "A", 8 + i, "score", f"air{i}", "code:whoosh", "the title lands")
                                                       for i in range(2))), "")
        self.assertEqual(self.found(lambda r: r.append(snd("l", "A", 24, "detail", "latch", "want:latch", "contact h1"))), "")

    def test_graphic_films_need_no_place_and_may_use_code_sounds(self):
        def change(r):
            del r[:2]
            for x in (r[0], r[2]):
                x["source"] = "code:pop"
        self.assertEqual(self.found(change, graphic=True), "")

    def test_a_long_film_needs_a_motif_and_two_silences(self):
        cuts = [cut(f"S{i}", i * 90, i * 90 + 90) for i in range(8)]
        text = " ".join(S.check([snd("q", "S0", 10, "silence", "", "", end=20, space="")], cuts, FPS, graphic=True))
        self.assertIn("the film needs 2", text)
        self.assertIn("choose the sound motif", text)


class Placement(unittest.TestCase):
    def test_the_hit_lands_not_the_file_start(self):
        for name in sfx.SOUNDS:
            bed = sfx.place([{"hit": 3.0, "sfx": name}], 6, "code")
            self.assertAlmostEqual(sfx.landing(bed), 3.0, delta=0.006, msg=name)
        self.assertGreater(sfx.landing(sfx.place([{"t": 3.0, "sfx": "riser"}], 6, "code")), 4.5)
        for bad in ({"sfx": "pop"}, {"sfx": "pop", "t": 1, "hit": 1}):
            with self.assertRaises(SystemExit):
                sfx.place([bad], 2, "code")

    def test_treat(self):
        x = sfx.make("pop")
        self.assertTrue(np.array_equal(sfx.treat(x), x))
        left, right = np.abs(sfx.treat(x, pan=-1)).max(axis=0)
        self.assertGreater(left, 100 * right)
        self.assertLess(np.abs(sfx.treat(x, dist="far")).max(), 0.5 * np.abs(x).max())
        self.assertGreater(len(sfx.treat(x, space="hall")), len(x) + 2 * sfx.SR)
        with self.assertRaises(SystemExit):
            sfx.treat(x, space="moon")

    def test_loop_has_no_hole(self):
        x = np.random.default_rng(1).standard_normal((sfx.SR * 2, 2))
        y = S.loop_to(x, sfx.SR * 9)
        self.assertEqual(len(y), sfx.SR * 9)
        rms = [np.sqrt((y[i:i + 4800] ** 2).mean()) for i in range(0, len(y), 4800)]
        self.assertLess(max(rms) / min(rms), 1.2)


class Build(unittest.TestCase):
    def test_stems_land_level_and_go_silent(self):
        rows = [snd("b1", "A", 0, "bed", "air", "code:swoosh_up", end=144, dist="mid"),
                snd("b2", "A", 0, "bed", "drum", "code:typing", end=144), snd("h1", "A", 24, "hero", "slam", "code:boom"),
                snd("q", "B", 60, "silence", "", "", end=90, space=""), snd("h2", "C", 120, "action", "tap", "code:impact"),
                snd("w", "C", 100, "score", "air2", "code:whoosh", space="")]
        cuts = [cut("A", 0, 48), cut("B", 48, 96), cut("C", 96, 144)]
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            for name, data in (("sound.csv", rows), ("cuts.csv", cuts)):
                with open(td / name, "w", newline="", encoding="utf-8") as f:
                    w = csv.DictWriter(f, list(data[0]))
                    w.writeheader()
                    w.writerows(data)
            base = [str(td / "sound.csv"), "--cuts", str(td / "cuts.csv"), "--fps", "24"]
            out = io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                self.assertEqual(S.main(["check", *base]), 1)   # code sounds need --scratch
                code = S.main(["build", *base, "--scratch", "--engine", "code", "--out", str(td / "mix")])
            self.assertEqual(code, 0, out.getvalue())
            x = {k: sfx._read_any(str(td / "mix" / f"{k}.wav")) for k in ("bg", "fx", "score", "sfx")}
            rep = json.loads((td / "mix/report.json").read_text())
        self.assertLess(np.abs(x["bg"] + x["fx"] + x["score"] - x["sfx"]).max(), 2e-4)
        self.assertEqual(len(x["sfx"]), 6 * sfx.SR)
        self.assertEqual(np.abs(x["sfx"][int(2.52 * sfx.SR):int(3.74 * sfx.SR)]).max(), 0)
        self.assertEqual(rep["silences_s"], [[2.5, 3.75]])
        self.assertEqual([s["id"] for s in rep["sounds"]], ["b1", "b2", "h1", "h2", "w"])
        self.assertAlmostEqual(sfx.landing(x["fx"][:2 * sfx.SR]), 1.0, delta=0.02)
        hero, action = S.loudest(x["fx"][:2 * sfx.SR]), S.loudest(x["fx"][4 * sfx.SR:])
        self.assertAlmostEqual(20 * np.log10(hero / action), 6, delta=1.5)

    def test_the_desk_example_is_valid(self):
        text = (ROOT / "skills/film-crew/references/sound.md").read_text(encoding="utf-8")
        rows = list(csv.DictReader(io.StringIO(re.search(r"```csv\n(.*?)```", text, re.S).group(1))))
        self.assertEqual(S.parse(rows, {f"SH_00{i}": (0, 999) for i in (1, 2, 3)})[1], [])

    def test_bad_input_is_exit_2(self):
        with tempfile.TemporaryDirectory() as td, contextlib.redirect_stderr(io.StringIO()):
            a, b = Path(td) / "s.csv", Path(td) / "c.csv"
            a.write_text("id\nx\n")
            b.write_text("shot,start,end,cut_reason\nA,0,9,x\n")
            self.assertEqual(S.main(["check", str(a), "--cuts", str(b), "--fps", "24"]), 2)
            self.assertEqual(S.main(["check", str(a), "--cuts", str(Path(td) / "no.csv"), "--fps", "24"]), 2)


class Listen(unittest.TestCase):
    def test_one_verdict_per_thing_and_no_silent_failure(self):
        rows = [snd("a", "A", 1, thing="tap", source="code:pop"), snd("b", "A", 9, thing="tap", source="code:pop"),
                snd("w", "A", 9, "score", "air", "code:whoosh")]
        with tempfile.TemporaryDirectory() as td:
            tool = Path(td) / "earshot"   # SYNTHETIC FIXTURE: a listener with one fixed answer
            tool.write_text("#!/usr/bin/env python3\nprint('{\"verdict\": \"weak\", \"closest_vocab\": [{\"term\": \"a lid\"}]}')\n")
            tool.chmod(0o755)
            self.assertEqual(S.listen(rows, Path(td), "code", str(tool)), [("tap", "weak", ["a lid"])])
            sheet, cuts = Path(td) / "s.csv", Path(td) / "c.csv"
            loose = plan()
            loose[3]["role"] = " silence "   # check and build strip the cells, so listen must too
            for r in loose[:3] + loose[4:]:
                r["source"] = {"door": "code:pop", "wind": "code:typing", "board": "code:boom"}[r["thing"]]
            for path, data in ((sheet, loose), (cuts, CUTS)):
                with open(path, "w", newline="", encoding="utf-8") as f:
                    w = csv.DictWriter(f, list(data[0]))
                    w.writeheader()
                    w.writerows(data)
            out = io.StringIO()
            with mock.patch.object(S, "listener", lambda: str(tool)), contextlib.redirect_stdout(out):
                code = S.main(["listen", str(sheet), "--cuts", str(cuts), "--fps", "24", "--scratch", "--engine", "code"])
            self.assertEqual(code, 1)
            self.assertIn("replace or check by ear: wind, board, door", out.getvalue())
            tool.write_text("#!/usr/bin/env python3\nprint('oops')\n")
            with self.assertRaises(SystemExit):
                S.listen(rows, Path(td), "code", str(tool))


if __name__ == "__main__":
    unittest.main()
