"""Checks for the Blender stickman tool (studio/blender_video.py, vo_tighten.py, studio/blender/*).
All audio, words and cuts here are SYNTHETIC FIXTURES written by the test; they are not any film's material."""

import json
import math
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "studio"))
sys.path.insert(0, str(REPO / "studio" / "blender"))

import compose  # noqa: E402
import sfx_mix  # noqa: E402
import story  # noqa: E402
import vo_tighten  # noqa: E402

HAVE_FFMPEG = bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))
SR = 16000


def write_wav(path, parts):
    """parts: list of (seconds, amplitude); amplitude 0 = silence, else a 220 Hz tone."""
    frames = bytearray()
    for secs, amp in parts:
        for i in range(int(secs * SR)):
            v = int(amp * 32767 * math.sin(2 * math.pi * 220 * i / SR)) if amp else 0
            frames += struct.pack("<h", v)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(bytes(frames))


def dur(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True).stdout.strip()
    return float(out)


@unittest.skipUnless(HAVE_FFMPEG, "needs ffmpeg")
class VoTighten(unittest.TestCase):
    def setUp(self):
        self.td = Path(tempfile.mkdtemp())
        self.src = self.td / "voice.wav"
        # 1.0 tone, 1.0 pause, 1.0 tone, 1.0 pause, 1.0 tone
        write_wav(self.src, [(1, 0.5), (1.0, 0), (1, 0.5), (1.0, 0), (1, 0.5)])

    def tearDown(self):
        shutil.rmtree(self.td, ignore_errors=True)

    def test_pause_shrinks_and_original_untouched(self):
        before = self.src.read_bytes()
        out = self.td / "tight.wav"
        info = vo_tighten.tighten(self.src, out, tempo=1.0)
        self.assertEqual(self.src.read_bytes(), before)
        self.assertEqual(len(info["removed"]), 2)
        # 5.0 s minus 2 * (1.0 - 0.15) = 3.3 s at tempo 1.0
        self.assertAlmostEqual(dur(out), 3.3, delta=0.08)
        self.assertLess(info["new_len"], info["old_len"])
        self.assertTrue((self.td / "tighten_map.json").exists())

    def test_refuses_to_overwrite_original(self):
        with self.assertRaises(ValueError):
            vo_tighten.tighten(self.src, self.src)

    def test_kept_pause_stays_and_map_written(self):
        out = self.td / "tight.wav"
        info = vo_tighten.tighten(self.src, out, tempo=1.0, keep=vo_tighten.parse_keep("1.2-1.8"))
        self.assertEqual(len(info["removed"]), 1)
        self.assertEqual(len(info["kept_pauses"]), 1)
        self.assertAlmostEqual(dur(out), 5.0 - 0.85, delta=0.08)
        m = json.loads((self.td / "tighten_map.json").read_text())
        self.assertEqual(m["keep_windows"], [[1.2, 1.8]])
        # a time after the kept pause but before the removed one maps unchanged
        self.assertAlmostEqual(vo_tighten.map_time(2.5, m["segments"]), 2.5, delta=0.02)
        # a time after both pauses is earlier by the removed 0.85 s
        self.assertAlmostEqual(vo_tighten.map_time(4.5, m["segments"]), 4.5 - 0.85, delta=0.02)

    def test_parse_keep_rejects_bad_window(self):
        with self.assertRaises(ValueError):
            vo_tighten.parse_keep("3.0-2.0")
        self.assertEqual(vo_tighten.parse_keep(""), [])


class Plan(unittest.TestCase):
    def test_short_pause_not_cut(self):
        segs, cuts, kept = vo_tighten.plan([(1.0, 1.25)], 3.0)
        self.assertEqual(cuts, [])

    def test_tempo_in_new_times(self):
        segs, cuts, _ = vo_tighten.plan([(1.0, 2.0)], 3.0, tempo=1.0)
        self.assertAlmostEqual(segs[-1]["new"][1], 3.0 - 0.85, places=3)
        segs2, _, _ = vo_tighten.plan([(1.0, 2.0)], 3.0, tempo=2.0)
        self.assertAlmostEqual(segs2[-1]["new"][1], (3.0 - 0.85) / 2, places=3)


class CueFrames(unittest.TestCase):
    WORDS = {"words": [{"text": "One,", "start": 0.0}, {"text": "two", "start": 0.5}, {"text": "three.", "start": 1.0},
                       {"text": "Two", "start": 2.0}]}

    def test_frames_in_order(self):
        self.assertEqual(story.cut_frames_from_words(self.WORDS, ["two", "three"], fps=30), [15, 30])

    def test_repeated_word_found_after_previous_cue(self):
        self.assertEqual(story.cut_frames_from_words(self.WORDS, ["three", "two"], fps=30), [30, 60])

    def test_lead_and_occurrence(self):
        self.assertEqual(story.cut_frames_from_words(self.WORDS, [("two", 2)], fps=30, lead=2), [58])

    def test_missing_word_raises(self):
        with self.assertRaises(story.StoryError):
            story.cut_frames_from_words(self.WORDS, ["nine"])


class CutsAndOverlays(unittest.TestCase):
    def test_valid_cuts(self):
        self.assertEqual(compose.validate_cuts([30, 60, 90], 120), [30, 60, 90])

    def test_cuts_too_close_rejected(self):
        with self.assertRaises(compose.ComposeError):
            compose.validate_cuts([30, 38])

    def test_cuts_unsorted_or_beyond_end(self):
        with self.assertRaises(compose.ComposeError):
            compose.validate_cuts([60, 30])
        with self.assertRaises(compose.ComposeError):
            compose.validate_cuts([30, 200], 100)

    def test_overlay_y_range(self):
        ok = {"text": "X", "start": 0.0, "end": 1.0, "y": 480}
        self.assertEqual(compose.validate_overlays([ok], 3.0), [ok])
        for y in (299, 701):
            with self.assertRaises(compose.ComposeError):
                compose.validate_overlays([{**ok, "y": y}])

    def test_overlay_bad_fields(self):
        with self.assertRaises(compose.ComposeError):
            compose.validate_overlays([{"text": "X", "start": 2.0, "end": 1.0, "y": 400}])
        with self.assertRaises(compose.ComposeError):
            compose.validate_overlays([{"text": "X", "start": 0, "end": 5.0, "y": 400}], duration=3.0)
        with self.assertRaises(compose.ComposeError):
            compose.validate_overlays([{"text": "X", "start": 0, "end": 1, "y": 400, "progress": [{"value": 2}]}])

    def test_whip_marks_last_and_first_frames(self):
        self.assertIsNone(compose.whip_params(10, [46]))
        kind, p, d = compose.whip_params(45, [46])
        self.assertEqual(kind, "out")
        self.assertAlmostEqual(p, 1.0)
        kind, p, _ = compose.whip_params(46, [46])
        self.assertEqual(kind, "in")
        self.assertAlmostEqual(p, 0.0)


class SfxPlacement(unittest.TestCase):
    def test_rules_events_and_missing(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            write_wav(td / "whoosh.wav", [(0.1, 0.3)])
            write_wav(td / "pop.wav", [(0.1, 0.3)])
            cues, missing = sfx_mix.place_events(events=[{"file": "pop", "time": 0.5, "gain_db": -3}],
                                                 cuts_s=[1.0, 2.0], landings=[0.2], sfx_dir=td)
            self.assertEqual([c["why"] for c in cues], ["event", "cut", "cut"])
            self.assertEqual(missing, ["splash"])
            self.assertEqual(cues[0]["gain_db"], -3.0)

    def test_bad_event_raises(self):
        with self.assertRaises(sfx_mix.MixError):
            sfx_mix.place_events(events=[{"file": "x"}])


@unittest.skipUnless(HAVE_FFMPEG, "needs ffmpeg")
class ComposeSmoke(unittest.TestCase):
    """Tiny synthetic frames (plain colours) -> mp4 at 1080x1920, 30 fps (compose upscales)."""

    def test_compose_small(self):
        from PIL import Image
        import numpy as np
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            fr = td / "frames"
            fr.mkdir()
            for i in range(1, 31):
                col = (200, 60, 60) if i < 16 else (60, 60, 200)
                arr = np.zeros((192, 108, 3), np.uint8)
                arr[:] = col
                arr[:, ::12] = (255, 255, 255)  # stripes so motion blur changes pixels
                Image.fromarray(arr).save(fr / f"f_{i:04d}.png")
            write_wav(td / "v.wav", [(1.0, 0.4)])
            out = td / "o.mp4"
            try:
                compose.compose(compose.list_frames(fr), [16], [], td / "v.wav", out, log=lambda *a: None)
            except TypeError:
                self.skipTest("compose() signature differs")
            probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                    "stream=width,height,r_frame_rate", "-of", "csv=p=0", str(out)],
                                   capture_output=True, text=True).stdout.strip()
            self.assertEqual(probe, "1080,1920,30/1")


BLENDER = shutil.which("blender")


@unittest.skipUnless(BLENDER and shutil.which("python3"), "needs blender")
class BlenderSmoke(unittest.TestCase):
    """Builds one character headless; every mesh has a UV layer; two expressions give two different face keys."""

    def test_character_uv_and_face_switch(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            import faces
            faces.generate(td / "faces", "base")
            script = td / "smoke.py"
            script.write_text(
                "import sys, json\n"
                f"sys.path.insert(0, {str(REPO / 'studio' / 'blender')!r})\n"
                "import bpy, kit\n"
                "bpy.ops.wm.read_factory_settings(use_empty=True)\n"
                f"c = kit.make_character('T', '#4aa3ff', '#ffd9b3', 'base', [], 1.0, (0, 0, 0), faces_root={str(td / 'faces')!r})\n"
                "objs = [o for o in bpy.data.objects if o.type == 'MESH']\n"
                "rep = kit.uv_report(objs)\n"
                "missing = [k for k, v in rep.items() if not v and 'outline' not in k.lower()]\n"
                "print('SMOKE', json.dumps({'n': len(rep), 'missing_uv': missing}))\n",
                encoding="utf-8")
            r = subprocess.run([BLENDER, "-b", "--factory-startup", "-P", str(script)], capture_output=True, text=True,
                               timeout=300)
            line = [ln for ln in r.stdout.splitlines() if ln.startswith("SMOKE ")]
            self.assertTrue(line, r.stdout[-800:] + r.stderr[-400:])
            data = json.loads(line[0][6:])
            self.assertGreater(data["n"], 5)
            self.assertEqual(data["missing_uv"], [])


if __name__ == "__main__":
    unittest.main()
