"""Slop audit on SYNTHETIC fixtures (generated in the test, not film assets)."""
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "studio"))

try:
    import numpy as np
    from PIL import Image
    import slop_audit as S
except ImportError:  # media extra not installed
    S = None


def frame(cx, cy, bg, r=14, w=192, h=108, seed=0):
    ys, xs = np.mgrid[0:h, 0:w]
    a = np.empty((h, w, 3), np.float32)
    a[:] = np.linspace(bg[0], bg[1], w, dtype=np.float32)[None, :, None]
    a[(xs - cx) ** 2 + (ys - cy) ** 2 < r * r] = (0.95, 0.9, 0.8)
    a[: h // 2, : w // 5] *= 0.6 + 0.1 * seed  # a side block so shots differ
    return np.clip(a, 0, 1)


def shots(frames):
    return [{"frame": f} for f in frames]


@unittest.skipIf(S is None, "needs numpy + Pillow (pip install .[media])")
class SlopAuditTest(unittest.TestCase):
    def test_centred_symmetric_film_fails_placement(self):
        fr = []
        for i in range(6):
            a = frame(96, 54, (0.2 + 0.05 * i, 0.2 + 0.05 * i))
            fr.append(np.clip(a, 0, 1))
        items = S.audit(shots(fr))
        self.assertEqual(items["6 subject placement varied"]["score"], 0)

    def test_off_centre_varied_film_passes_placement(self):
        spots = [(40, 30), (150, 70), (60, 80), (140, 25), (30, 60), (165, 50)]
        fr = [frame(x, y, (0.1 + 0.1 * i, 0.6), seed=i % 3) for i, (x, y) in enumerate(spots)]
        items = S.audit(shots(fr))
        self.assertEqual(items["6 subject placement varied"]["score"], 2)

    def test_filler_repeat_is_flagged(self):
        a, b, c = frame(40, 30, (0.1, 0.7)), frame(150, 70, (0.7, 0.1)), frame(60, 80, (0.3, 0.9))
        items = S.audit(shots([a, b, c, a.copy()]))
        self.assertIn("1 near-duplicate", items["16 no filler repeats"]["value"])
        self.assertEqual(items["16 no filler repeats"]["score"], 1)

    def test_shared_overlay_is_flagged_but_fresh_grain_is_not(self):
        rng = np.random.default_rng(7)
        grain = rng.normal(0, 0.06, (108, 192, 1)).astype(np.float32)
        base = [frame(x, y, (0.2 + 0.1 * i, 0.5), seed=i) for i, (x, y) in enumerate([(40, 30), (150, 70), (60, 80), (140, 25)])]
        shared = S.overlay_corr([np.clip(b + grain, 0, 1) for b in base])
        fresh = S.overlay_corr([np.clip(b + rng.normal(0, 0.06, (108, 192, 1)), 0, 1) for b in base])
        self.assertGreater(shared, S.OVERLAY_R)
        self.assertLess(fresh, S.OVERLAY_R)

    def test_vignette_everywhere_is_flagged(self):
        ys, xs = np.mgrid[0:108, 0:192]
        v = 1 - 0.9 * np.clip(np.hypot((xs - 96) / 96, (ys - 54) / 54), 0, 1)
        fr = [np.clip(frame(x, 54, (0.7, 0.8)) * v[..., None], 0, 1) for x in (50, 100, 150)]
        self.assertTrue(all(S.frame_stats(f)["vignette"] < S.VIGNETTE for f in fr))
        self.assertEqual(S.audit(shots(fr))["12 no global overlay"]["score"], 0)

    def test_portrait_frames_keep_aspect(self):
        self.assertEqual(S.dims(1080, 1920), (108, 192))
        self.assertEqual(S.dims(1920, 1080), (192, 108))

    def test_cli_on_frames_dir_and_exit_codes(self):
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d)
            for i in range(4):
                Image.fromarray((frame(96, 54, (0.3, 0.3)) * 255).astype("uint8")).save(d / f"s{i}.png")
            r = subprocess.run([sys.executable, str(REPO / "studio/slop_audit.py"), str(d), "--json", str(d / "o.json")],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertTrue((d / "o.json").exists())
            r = subprocess.run([sys.executable, str(REPO / "studio/slop_audit.py"), str(d / "missing")],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 2)

    @unittest.skipIf(shutil.which("ffmpeg") is None, "needs ffmpeg")
    def test_video_shots_lengths_and_push_in(self):
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d) / "v.mp4"
            fps, w, h = 8, 192, 108
            frames = []
            plans = [((40, 30), (0.1, 0.8), 8, False), ((150, 70), (0.8, 0.1), 16, True), ((60, 80), (0.4, 0.9), 4, False)]
            for (x, y), bg, n, push in plans:
                base = Image.fromarray((frame(x, y, bg, r=20) * 255).astype("uint8"))
                for k in range(n):
                    z = 1 + (0.15 * k / (n - 1) if push else 0)
                    cw, ch = int(w / z), int(h / z)
                    im = base.crop(((w - cw) // 2, (h - ch) // 2, (w - cw) // 2 + cw, (h - ch) // 2 + ch)).resize((w, h))
                    frames.append(np.asarray(im, np.uint8))
            p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
                                "-r", str(fps), "-i", "-", "-pix_fmt", "yuv420p", "-c:v", "libx264", "-crf", "12", str(out)],
                               input=np.stack(frames).tobytes(), capture_output=True)
            self.assertEqual(p.returncode, 0, p.stderr)
            sh = S.shots_from_video(out, fps)
            self.assertEqual([s["dur"] for s in sh], [1.0, 2.0, 0.5])
            self.assertEqual([s["zoom"] > 1.0 for s in sh], [False, True, False])
            items = S.audit(sh)
            self.assertIn("33% shots push in", items["14 camera drift <= 30 %"]["value"])
            self.assertEqual(items["15 shot-length rhythm"]["score"], 2)


if __name__ == "__main__":
    unittest.main()
