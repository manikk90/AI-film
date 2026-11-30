"""Methods ported from Editroom (MIT, (c) 2026 Wonder Assembly LLC) into Mann, and Mann's `.room` export.

Every medium here is a SYNTHETIC FIXTURE made with FFmpeg (test patterns, sine tones); the word timings are
made-up numbers. They prove the maths, the loudness loop and the file shape, not taste. Opening a `.room` in
Editroom needs the owner's Mac and is not checked here."""

import json
import shutil
import tempfile
import unittest
from pathlib import Path

from aifilm.core import ProductionError, write_json
from aifilm.editor import edl as E
from aifilm.editor import editroom as ER
from aifilm.editor import engine as G
from aifilm.editor import media
from aifilm.editor import render as R
from aifilm.editor import tools as T

HAS_FFMPEG = shutil.which("ffmpeg") is not None and shutil.which("ffprobe") is not None


def ff(*args):
    import subprocess
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + [str(a) for a in args], check=True, timeout=120)


class ZoomMathTests(unittest.TestCase):
    def test_move_length_follows_the_clip(self):
        for length, m in ((1.0, 0.5), (4.0, 1.0), (10.0, 2.0)):
            self.assertAlmostEqual(E.zoom_points("in", length)[1], m)
        self.assertEqual(E.zoom_points("out", 4.0), (0.0, 0.0, 3.0, 4.0))
        self.assertEqual(E.zoom_points("inout", 4.0), (0.0, 1.0, 3.0, 4.0))
        self.assertAlmostEqual(E.zoom_points("in", 4.0, seconds=9)[1], 2.0)  # never longer than half the clip

    def test_smoothstep_values(self):
        self.assertAlmostEqual(E.zoom_scale("in", 1.4, 4.0, 0.5), 1.2)  # half way through the push: half the zoom
        self.assertAlmostEqual(E.zoom_scale("in", 1.4, 4.0, 3.0), 1.4)   # then it holds
        self.assertAlmostEqual(E.zoom_scale("out", 1.4, 4.0, 0.0), 1.4)
        self.assertAlmostEqual(E.zoom_scale("out", 1.4, 4.0, 4.0), 1.0)
        self.assertAlmostEqual(E.zoom_scale("inout", 1.4, 4.0, 2.0), 1.4)
        self.assertLess(E.zoom_scale("in", 1.4, 4.0, 0.1) - 1.0, 0.4 * 0.1)  # eased: slow start, not linear

    def test_ffmpeg_expression_matches_python(self):
        expr = E.zoom_expr("inout", 1.3, 4.0)
        for t in (0.0, 0.3, 0.5, 1.0, 2.0, 3.2, 3.5, 4.0):
            value = eval(expr, {"clip": lambda x, a, b: min(max(x, a), b), "gte": lambda a, b: float(a >= b), "t": t})
            self.assertAlmostEqual(value, E.zoom_scale("inout", 1.3, 4.0, t), places=3)


class PhraseTests(unittest.TestCase):
    @staticmethod
    def words(text, start=0.0, step=0.3):
        out = []
        for w in text.split():
            out.append({"word": w, "start": round(start, 3), "end": round(start + step - 0.05, 3)})
            start += step
        return out

    def test_lines_stay_short_and_break_on_pauses(self):
        ws = self.words("this is a fairly long sentence that keeps going and going without stopping at all")
        ws += self.words("new thought", start=ws[-1]["end"] + 0.8)
        cues = G.phrase_cues(ws)
        self.assertTrue(all(len(t) <= 26 for _, _, t in cues), cues)
        self.assertTrue(all(b - a <= 2.6 + 0.25 for a, b, _ in cues), cues)
        self.assertEqual(cues[-1][2], "new thought")  # the 0.8 s pause starts a new phrase
        for (a0, b0, _), (a1, _, _) in zip(cues, cues[1:]):
            self.assertLessEqual(b0, a1 + 1e-6)  # a line never runs over the next one

    def test_hold_and_minimum(self):
        cues = G.phrase_cues([{"word": "Hi.", "start": 1.0, "end": 1.1}])
        self.assertEqual(cues, [(1.0, 1.6, "Hi.")])  # held to the 0.6 s minimum
        cues = G.phrase_cues([{"word": "Hello", "start": 1.0, "end": 1.8}], clip_end=1.9)
        self.assertEqual(cues[0][1], 1.9)  # +0.25 s hold, cut at the clip's end

    def test_phrase_limits_hold_on_the_timeline_after_speed(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        words = self.words("one two three four five six seven eight nine ten", step=0.5)  # 5 s of source
        edl = {"clips": [{"id": "C1", "source": "S", "in": 0.0, "out": 6.0, "speed": 0.5}]}
        G.write_captions(tmp.name, edl, {"S": words}, {"phrase": True})
        srt = Path(tmp.name, "captions.srt").read_text(encoding="utf-8")
        spans = []
        for line in srt.splitlines():
            if "-->" in line:
                a, b = [sum(float(x) * m for x, m in zip(t.replace(",", ".").split(":"), (3600, 60, 1))) for t in line.split(" --> ")]
                spans.append(b - a)
        self.assertTrue(spans and all(d <= 2.6 + 0.25 + 1e-3 for d in spans), spans)  # half speed: limits still hold

    def test_comma_is_a_preferred_break(self):
        ws = self.words("we went to the market, and then we came home again")
        cues = G.phrase_cues(ws)
        self.assertTrue(cues[0][2].endswith("market,"), cues)


class PresetTests(unittest.TestCase):
    def test_presets_and_overrides(self):
        self.assertEqual(R.master_target({"master": {"preset": "podcast"}}), (-16.0, -1.0))
        self.assertEqual(R.master_target({"master": {"preset": "broadcast"}}), (-23.0, -1.0))
        self.assertEqual(R.master_target({"master": {"preset": "podcast", "lufs": -18}}), (-18.0, -1.0))
        self.assertEqual(R.master_target({}, {"loudness_lufs": -14, "true_peak_max_db": -1}), (-14.0, -1.0))
        with self.assertRaisesRegex(ProductionError, "preset"):
            R.master_target({"master": {"preset": "loud"}})
        with self.assertRaisesRegex(ProductionError, "between"):
            R.master_target({"master": {"lufs": -2}})
        self.assertIn("attack=5:release=80", R.limiter_chain(3.0, -1.0))
        self.assertIn("limit=0.8318", R.limiter_chain(0.0, -1.0, margin=0.6))  # a peak-only retry limits lower


@unittest.skipUnless(HAS_FFMPEG, "FFmpeg is required for media tests")
class EditroomMediaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fx = Path(tempfile.mkdtemp(prefix="mann-editroom-fixtures-"))
        f = cls.fx
        for name, src, freq in (("a.mp4", "testsrc2", 300), ("b.mp4", "smptebars", 500)):
            ff("-f", "lavfi", "-i", "{}=size=320x180:rate=30:d=4".format(src), "-f", "lavfi", "-i",
               "sine=frequency={}:duration=4".format(freq), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", f / name)
        ff("-f", "lavfi", "-i", "sine=frequency=220:duration=3", f / "bed.wav")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.fx, ignore_errors=True)

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.edit = Path(tmp.name) / "edit"
        T.ingest(self.edit, [self.fx / n for n in ("a.mp4", "b.mp4", "bed.wav")])

    def edl(self, **extra):
        edl = {"version": 1, "title": "Synthetic Editroom fixture", "format": {"width": 320, "height": 180, "fps": 30},
               "sources": {"A": "raw/a.mp4", "B": "raw/b.mp4"},
               "clips": [{"id": "C01", "source": "A", "in": 0.5, "out": 3.0, "zoom": {"mode": "in", "scale": 1.25},
                          "text": [{"value": "Hello", "position": "top"}]},
                         {"id": "C02", "source": "B", "in": 0.0, "out": 3.0, "transition_in": {"type": "fade", "duration": 0.5},
                          "grade": "warm-film", "zoom": {"from": 1.0, "to": 1.2}},
                         {"id": "C03", "source": "A", "in": 1.0, "out": 2.0, "speed": 2.0,
                          "transition_in": {"type": "pixelize", "duration": 0.2}}],
               "audio": {"music": {"file": "raw/bed.wav", "gain_db": -18, "fade_out": 1.0}},
               "master": {"preset": "social"}}
        edl.update(extra)
        return edl

    def test_room_keeps_mann_timing_and_passes_the_checks(self):
        edl = self.edl()
        write_json(self.edit / "edl.json", edl)
        result = ER.export(self.edit)
        self.assertFalse(result["approved"])  # a preview only until the owner approves the storyboard
        doc = json.loads(Path(result["file"]).read_text(encoding="utf-8"))
        self.assertTrue(ER.check(doc))
        p = doc["project"]
        v1 = p["videoTracks"][0]["id"]
        shots = sorted((c for c in p["clips"] if c["trackID"] == v1), key=lambda c: c["start"])
        rows, total = E.timeline(edl)
        self.assertEqual(len(shots), 3)
        self.assertAlmostEqual(shots[0]["start"], 0.0)
        self.assertAlmostEqual(shots[1]["start"], rows[1]["start"] + 0.25, places=3)  # cut in the middle of the dissolve
        self.assertAlmostEqual(shots[1]["sourceStart"], 0.25, places=3)
        self.assertAlmostEqual(shots[-1]["start"] + shots[-1]["duration"], total, places=3)  # same total length
        self.assertEqual(shots[1]["transitionIn"], {"kind": "dissolve", "duration": 0.5})
        self.assertEqual(shots[0]["transform"]["zoom"]["mode"], "in")
        self.assertEqual(shots[1]["grade"]["look"], "Warm film")
        self.assertEqual(shots[2]["speed"], 2.0)
        self.assertTrue(any("pixelize" in d for d in result["dropped"]))
        music_track = p["audioTracks"][1]
        self.assertEqual((music_track["duckUnder"], music_track["duckDB"]), (p["audioTracks"][0]["id"], -12.0))
        music = [c for c in p["clips"] if c["trackID"] == music_track["id"]]
        self.assertAlmostEqual(sum(c["duration"] for c in music), total, places=3)  # the 3 s bed loops to fill the cut
        self.assertGreater(len(music), 1)
        self.assertTrue(all(len(c["id"]) == 36 and c["id"] == c["id"].upper() for c in p["clips"]))
        texts = [c for c in p["clips"] if c["kind"] == "text"]
        self.assertEqual(texts[0]["text"]["string"], "Hello")
        linked = [c for c in p["clips"] if c.get("linkID") == shots[0]["linkID"]]
        self.assertEqual(len(linked), 2)  # the picture and its own sound
        for a in p["assets"]:
            self.assertTrue((Path(result["file"]).parent / a["relativePath"]).resolve().is_file(), a)
        again = ER.export(self.edit)
        self.assertEqual(json.loads(Path(again["file"]).read_text())["project"]["clips"][0]["id"], p["clips"][0]["id"])  # stable ids

    def test_review_fixes_freeze_mutes_lanes_and_grade(self):
        ff("-f", "lavfi", "-i", "sine=frequency=900:duration=1.5", self.edit / "raw" / "hit.wav")
        edl = self.edl()
        edl["clips"][0].update(freeze=0.6, audio=False)
        edl["clips"][1]["text"] = [{"value": "Second"}]  # overlaps C01's title during the dissolve
        edl["audio"]["sfx"] = [{"file": "raw/hit.wav", "at": 1.0}, {"file": "raw/hit.wav", "at": 1.5}]  # play at once
        edl["grade"] = {"preset": "neutral", "contrast": 1.3, "saturation": 1.2, "exposure": 0.05, "temperature": 5600}
        write_json(self.edit / "edl.json", edl)
        doc, dropped = ER.build(self.edit, E.load(self.edit))
        p = doc["project"]
        v1 = p["videoTracks"][0]["id"]
        shots = sorted((c for c in p["clips"] if c["trackID"] == v1), key=lambda c: c["start"])
        rows, total = E.timeline(edl)
        held = [c for c in shots if c.get("freeze")]
        self.assertEqual(len(held), 1)
        self.assertAlmostEqual(held[0]["start"] + held[0]["duration"], rows[1]["start"] + 0.25, places=3)  # freeze kept
        self.assertAlmostEqual(shots[-1]["start"] + shots[-1]["duration"], total, places=3)
        self.assertFalse(any(c.get("linkID") == shots[0]["linkID"] and c["kind"] == "audio" for c in p["clips"]))  # muted
        self.assertEqual(len(p["videoTracks"]), 3)  # V1 + two stacked title tracks
        self.assertEqual(len(p["audioTracks"]), 4)  # A1, music, two stacked SFX tracks
        self.assertEqual(shots[0]["grade"], {"contrast": 25.0, "saturation": 20.0, "exposure": 0.152})
        self.assertTrue(any("temperature" in d for d in dropped) and any("untested" in d for d in dropped))
        self.assertTrue(ER.check(doc))

    def test_storyboard_reports_the_preset_level(self):
        edl = self.edl(master={"preset": "podcast"})
        write_json(self.edit / "edl.json", edl)
        E.storyboard(self.edit)
        text = (self.edit / "storyboard" / "STORYBOARD.md").read_text(encoding="utf-8")
        self.assertIn("Master loudness -16 LUFS", text)

    def test_check_rejects_broken_files(self):
        write_json(self.edit / "edl.json", self.edl())
        doc, _ = ER.build(self.edit, E.load(self.edit))
        bad = json.loads(json.dumps(doc))
        del bad["project"]["clips"][0]["text"]
        with self.assertRaisesRegex(ProductionError, "missing"):
            ER.check(bad)
        bad = json.loads(json.dumps(doc))
        bad["project"]["clips"][1]["start"] = 0.1
        with self.assertRaisesRegex(ProductionError, "overlap"):
            ER.check(bad)

    def test_eased_zoom_renders_and_loudness_loop_hits_the_preset(self):
        edl = self.edl(master={"preset": "podcast"})
        del edl["audio"]["music"]
        write_json(self.edit / "edl.json", edl)
        E.storyboard(self.edit)
        E.approve(self.edit, "synthetic fixture approval")
        made = R.render(self.edit, preview=False)
        room = self.edit / "renders" / "editroom" / "edit.room"  # fixed step: every approved render packages the .room
        self.assertEqual(made["editroom"]["file"], str(room.resolve()))
        doc = json.loads(room.read_text(encoding="utf-8"))
        self.assertTrue(ER.check(doc))
        self.assertTrue(made["editroom"]["media_included"])
        for a in doc["project"]["assets"]:  # everything the project needs sits inside the delivered folder
            self.assertTrue(a["relativePath"].startswith("media/"), a)
            self.assertTrue((room.parent / a["relativePath"]).is_file(), a)
        small = ER.package(self.edit, E.load(self.edit), self.edit / "renders" / "editroom", budget=1)
        self.assertFalse(small["media_included"])
        listing = (self.edit / "renders" / "editroom" / "media" / "MEDIA.txt").read_text(encoding="utf-8")
        self.assertIn("a.mp4", listing)
        self.assertFalse((self.edit / "renders" / "editroom" / "media" / "a.mp4").exists())  # rebuilt from scratch
        loud = media.loudness(self.edit / "renders" / "master.mp4")
        self.assertLessEqual(abs(loud["lufs"] + 16), 0.5, loud)
        self.assertLessEqual(loud["true_peak"], -0.8, loud)
        sheet = R.contact_sheet(self.edit, count=6)
        self.assertEqual(len(sheet["times"]), 6)
        info = media.probe(sheet["file"])
        self.assertEqual(info["width"], 4 + 3 * 360 + 2 * 4 + 4)  # 3 columns of 360 px, 4 px gaps and margins


if __name__ == "__main__":
    unittest.main()
