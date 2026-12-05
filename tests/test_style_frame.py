"""Tests for studio/style_frame.py. All scenes here are SYNTHETIC FIXTURES (a tiny labelled scene), not film assets.

projects/ is git-ignored, so the fixture scene is built inline. No skips: every test runs in CI.
"""
import glob
import hashlib
import json
import sys
import unittest
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "studio"))

import style_frame as sf  # noqa: E402

W, H = 64, 36


def _poly(pts):
    return {"kind": "poly", "pts": [list(p) for p in pts]}


# SYNTHETIC FIXTURE: sky, far, two mid peaks, mist, a winged creature blob, near ledge, a centred figure (x 960).
FIXTURE = {
    "name": "synthetic-fixture", "size": [1920, 1080], "seed": 3,
    "light": {"dir": [-0.55, -0.7], "rim": "#FFD9A0"},
    "sun": {"x": 1100, "y": 520, "r": 70, "color": "#FFE7B8", "glow": 520},
    "layers": [
        {"id": "sky", "z": 0.0, "role": "sky", "base": ["#F2A65A", "#3B4A7A"], "horizon_y": 620, "paths": []},
        {"id": "far", "z": 0.15, "role": "far", "base": "#8C93B8",
         "paths": [_poly([(0, 1080), (0, 450), (400, 380), (900, 560), (1500, 420), (1920, 440), (1920, 1080)])]},
        {"id": "mid", "z": 0.55, "role": "mid", "base": "#5F6690",
         "paths": [_poly([(0, 1080), (0, 640), (520, 300), (1000, 602), (1480, 330), (1920, 610), (1920, 1080)])]},
        {"id": "mist", "z": 0.56, "role": "mist", "base": "#E8D9C8", "alpha": 0.35, "feather": 40,
         "paths": [_poly([(430, 668), (1500, 668), (1500, 722), (430, 722)])]},
        {"id": "dragon", "z": 0.57, "role": "creature", "base": "#2E1218",
         "paths": [_poly([(450, 210), (1000, 520), (1580, 210), (1100, 640), (900, 640)]),
                   {"kind": "circle", "c": [1010, 340], "r": 50}]},
        {"id": "dragon_bones", "z": 0.575, "role": "creature_detail", "base": "#6A2E28",
         "paths": [{"kind": "ribbon", "pts": [[700, 300], [900, 420], [1010, 500]], "w": [14, 4]}]},
        {"id": "near", "z": 0.8, "role": "near", "base": "#2B2A33",
         "paths": [_poly([(0, 1080), (560, 900), (1360, 880), (1920, 1080)])]},
        {"id": "hero", "z": 1.0, "role": "figure", "base": "#15151C",
         "paths": [{"kind": "circle", "c": [958, 666], "r": 16},
                   _poly([(908, 690), (1010, 690), (1030, 860), (900, 860)])]},
    ],
}

SOURCE_COUNTS = {"lemo": 99, "skill": 91, "mann": 50, "own": 3}


def _scn(seed=None):
    sc = json.loads(json.dumps(FIXTURE))
    if seed is not None:
        sc["seed"] = seed
    return sf.build_layers(sc, (W, H))


def _rec(family, seed=1, **kw):
    return {"family": family, "params": kw.get("params", {}), "palette": kw.get("palette", []), "seed": seed, "rule": "test"}


def _sources_count():
    lemo = len(json.loads((REPO / "studio/lemo_specs.json").read_text()))
    skills = len(json.loads((REPO / "studio/IMPORTED_SKILLS.json").read_text()))
    mann = len(glob.glob(str(REPO / "editor/styles/*/style.json")))
    return {"lemo": lemo, "skill": skills, "mann": mann, "own": 3}


def _norm_lum(img, ref):
    """Luminance of img with its histogram matched to ref (palette normalisation), both uint8 HxWx3."""
    def lum(a):
        return (a[..., :3].astype(np.float64) @ np.array([.2126, .7152, .0722]))
    a, b = lum(img), lum(ref)
    order = np.argsort(a.ravel())
    out = np.empty(a.size)
    out[order] = np.sort(b.ravel())
    return out.reshape(a.shape), b


class RecipeTests(unittest.TestCase):
    def test_recipe_count_matches_sources(self):
        recs, unmatched = sf.build_recipes()
        self.assertEqual(_sources_count(), SOURCE_COUNTS)
        self.assertEqual(len(recs), 243)
        per = {}
        for r in recs:
            per[r["source"]] = per.get(r["source"], 0) + 1
        self.assertEqual(per, SOURCE_COUNTS)
        self.assertEqual(len({(r["source"], r["slug"]) for r in recs}), 243)

    def test_every_recipe_has_known_family_and_mann_is_grade_only(self):
        recs, _ = sf.build_recipes()
        for r in recs:
            self.assertIn(r["family"], sf.FAMILIES, r["slug"])
            if r["source"] == "mann":
                self.assertEqual(r["family"], "grade-only", r["slug"])

    def test_committed_recipes_file_is_current(self):
        recs, unmatched = sf.build_recipes()
        doc = json.loads((REPO / "studio/style_recipes.json").read_text())
        self.assertEqual(doc["count"], 243)
        self.assertEqual([(r["source"], r["slug"], r["family"]) for r in doc["styles"]],
                         [(r["source"], r["slug"], r["family"]) for r in recs])
        self.assertEqual(doc["unmatched"], unmatched)

    def test_skill_palettes_non_empty_and_from_hex_when_skill_has_hex(self):
        import re
        recs, _ = sf.build_recipes()
        for r in recs:
            if r["source"] in ("skill", "own"):
                self.assertTrue(r["palette"], r["slug"])
                self.assertTrue(r.get("palette_src"), r["slug"])
                hexes = {h.lower() for h in re.findall(r"#[0-9a-fA-F]{6}\b", sf._skill_text(r["slug"]))}
                if hexes:
                    self.assertEqual(r["palette_src"], "hex", r["slug"])
                    self.assertTrue(hexes & {h.lower() for h in r["palette"]}, r["slug"])
            elif r["source"] == "mann":
                self.assertEqual(len(r["palette"]), 3, r["slug"])

    def test_families_all_in_table(self):
        self.assertEqual(len(sf.FAMILIES), 24)
        self.assertEqual(sorted(sf.FAMILY_FN), sorted(sf.FAMILIES))


class RenderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.G = sf.GBuf(_scn())
        cls.flat = sf.render_frame(cls.G, _rec("flat-vector"))[0]

    def test_every_family_renders_synthetic_scene(self):
        for fam in sf.FAMILIES:
            img, shift, look, secs = sf.render_frame(self.G, _rec(fam))
            self.assertEqual(img.shape, (H, W, 3), fam)
            self.assertEqual(img.dtype, np.uint8, fam)
            self.assertTrue(np.isfinite(img.astype(float)).all(), fam)

    def test_deterministic_for_same_seed(self):
        for fam in sf.FAMILIES:
            a = sf.render_frame(sf.GBuf(_scn()), _rec(fam, seed=11))[0]
            b = sf.render_frame(sf.GBuf(_scn()), _rec(fam, seed=11))[0]
            self.assertEqual(hashlib.sha1(a.tobytes()).hexdigest(), hashlib.sha1(b.tobytes()).hexdigest(), fam)

    def test_seed_changes_textured_family(self):
        a = sf.render_frame(self.G, _rec("riso-screenprint", seed=1))[0]
        b = sf.render_frame(self.G, _rec("riso-screenprint", seed=2))[0]
        self.assertNotEqual(a.tobytes(), b.tobytes())

    def test_each_family_differs_from_flat_vector(self):
        """Mean abs luminance diff >= 8 (of 255) vs flat-vector after histogram matching. grade-only is exempt:
        it is the flat-vector render plus a colour grade, so its look is carried by the grade (see the next test)."""
        bad = {}
        for fam in sf.FAMILIES:
            if fam in ("flat-vector", "grade-only"):
                continue
            img = sf.render_frame(self.G, _rec(fam))[0]
            a, b = _norm_lum(img, self.flat)
            d = float(np.abs(a - b).mean())
            if d < 8:
                bad[fam] = round(d, 2)
        self.assertEqual(bad, {})

    def test_grade_only_changes_colour(self):
        img = sf.render_frame(self.G, _rec("grade-only", params={"grade": "teal-orange", "grain": 0.2, "fx_all": []}))[0]
        self.assertGreater(float(np.abs(img.astype(float) - self.flat.astype(float)).mean()), 1.0)

    def test_hero_centred_and_creature_visible(self):
        G = sf.GBuf(sf.build_layers(json.loads(json.dumps(FIXTURE)), (320, 180)))
        img, shift, _, _ = sf.render_frame(G, _rec("flat-vector"))
        q = sf.qc(G, img, shift)
        self.assertTrue(q["hero_centred"], q)
        self.assertTrue(q["dragon_visible"], q)
        self.assertTrue(q["shift_ok"], q)

    def test_layers_roundtrip(self):
        import tempfile
        scn = _scn()
        with tempfile.TemporaryDirectory() as d:
            sf.save_layers(scn, d)
            back = sf.load_layers(d)
        self.assertEqual([l["id"] for l in back.layers], [l["id"] for l in scn.layers])
        self.assertEqual((back.W, back.H), (W, H))


if __name__ == "__main__":
    unittest.main()
