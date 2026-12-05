"""Checks for the vendored Lemo-Opuscar MIT code, its 99 own-words specs and the /lemo CLI.
Runs from the vendored tree alone: no upstream clone, no network, no media. node_modules and the git-ignored OFL font
cache (fetched by `lemo.py fonts`) are not part of the vendored files and are skipped."""

import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "studio"))
import import_lemo as IL  # noqa: E402

VENDOR = REPO / "third_party" / "lemo-opuscar"
SPECS = REPO / "studio" / "lemo_specs.json"
SKILL = REPO / ".claude" / "skills" / "lemo" / "SKILL.md"
KEYS = {"slug", "num", "name", "category", "engine", "fps", "res", "dur", "palette", "fonts", "motion", "sound",
        "third_party", "missing", "overlap_skill", "rights_flags", "entry"}


def vendored_files():
    for p in sorted(VENDOR.rglob("*")):
        rel = p.relative_to(VENDOR).as_posix()
        if not p.is_file() or rel.startswith("node_modules/") or rel in IL.OWN:
            continue
        if p.suffix.lower() in IL.FONT or (p.name.startswith("OFL-") and "/fonts/" in rel):
            continue  # git-ignored cache from `lemo.py fonts`
        yield rel, p


class VendoredLicenceTest(unittest.TestCase):
    def test_a1_every_vendored_file_is_mit_and_none_hard_excluded(self):
        rules = IL.load_reuse(VENDOR / "REUSE.toml")
        files = list(vendored_files())
        self.assertGreater(len(files), 1000)
        bad = [(r, IL.licence_of(rules, r), IL.hard_reason(r, p.stat().st_size))
               for r, p in files if IL.licence_of(rules, r) != "MIT" or IL.hard_reason(r, p.stat().st_size)]
        self.assertEqual(bad[:5], [])

    def test_own_files_exist_with_credit(self):
        for name in IL.OWN:
            self.assertTrue((VENDOR / name).exists(), name)
        self.assertIn("Lemo-Opuscar by Lemomo (LemoLab), MIT", (VENDOR / "NOTICE.md").read_text(encoding="utf-8"))
        self.assertIn("MIT License", (VENDOR / "LICENSE").read_text(encoding="utf-8"))

    def test_a7_no_8_word_run_shared_with_upstream_docs(self):
        known = IL.unpack_keys((VENDOR / "md_ngrams.sha1").read_bytes())
        self.assertGreater(len(known), 10000)
        for path in (SKILL, SPECS):
            w = IL.words_of(path.read_text(encoding="utf-8"))
            hits = [i for i in range(len(w) - 7) if IL.gram_key(w[i:i + 8]) in known]
            self.assertEqual(hits, [], f"{path.name}: {len(hits)} shared 8-word runs, first at word {hits[:1]}")


class SpecsAndCliTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.specs = json.loads(SPECS.read_text(encoding="utf-8"))

    def test_99_specs_with_schema_and_entries(self):
        self.assertEqual(len(self.specs), 99)
        self.assertEqual(len({s["slug"] for s in self.specs}), 99)
        for s in self.specs:
            self.assertTrue(KEYS <= set(s), (s["slug"], KEYS - set(s)))
            self.assertTrue((REPO / s["entry"]).exists() or s["missing"], s["slug"])

    def test_skill_size_and_registry(self):
        self.assertLessEqual(SKILL.stat().st_size, 6 * 1024)
        reg = json.loads((REPO / "studio" / "LEMO_SKILLS.json").read_text(encoding="utf-8"))
        self.assertEqual(len(reg), 1)

    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(REPO / "studio" / "lemo.py"), *args], capture_output=True, text=True)

    def test_cli_list_and_show(self):
        r = self.run_cli("list")
        self.assertEqual(r.returncode, 0)
        self.assertTrue(r.stdout.strip().endswith("99 styles"), r.stdout[-80:])
        r = self.run_cli("show", "blueprint")
        self.assertEqual(r.returncode, 0)
        self.assertEqual(json.loads(r.stdout)["slug"], "blueprint")
        self.assertEqual(self.run_cli("show", "no-such-style").returncode, 1)


class FetchTest(unittest.TestCase):
    def test_manifest_pins_the_vendored_commit(self):
        man = json.loads((REPO / "studio" / "lemo_fetch.json").read_text(encoding="utf-8"))
        self.assertIn(man["sha"], (VENDOR / "SOURCE").read_text(encoding="utf-8"))
        self.assertGreater(len(man["styles"]), 40)

    def test_never_fetch_rules(self):
        nf = IL.never_fetch
        for rel in ("styles/x/README.md", "styles/x/demo/a.srt", "styles/x/demo/clawd.js", "styles/x/demo/voice/a.json",
                    "styles/x/demo/a.wav", "styles/x/demo/a.mp4"):
            self.assertTrue(nf(rel, IL.hard_reason(rel) or "", []), rel)
        self.assertFalse(nf("styles/x/demo/data/a.json", "", []))
        self.assertTrue(nf("styles/x/demo/a.png", "", ["AI-images"]))

    def test_fetch_offline_writes_credits(self):
        import tempfile
        man = json.loads((REPO / "studio" / "lemo_fetch.json").read_text(encoding="utf-8"))
        slug = "caption-news"
        with tempfile.TemporaryDirectory() as tmp:
            up, out = Path(tmp) / "up", Path(tmp) / "out"
            for rel in man["styles"][slug]:
                f = up / rel
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_text("{}", encoding="utf-8")
            env = dict(os.environ, LEMO_FETCH_BASE=up.as_uri(), LEMO_CACHE=str(Path(tmp) / "cache"))
            r = subprocess.run([sys.executable, str(REPO / "studio" / "lemo.py"), "fetch", slug, "--credits-dir", str(out)],
                               capture_output=True, text=True, env=env)
            self.assertEqual(r.returncode, 0, r.stderr[-300:])
            credits = (out / "CREDITS.lemo.txt").read_text(encoding="utf-8")
            self.assertIn("INTERNAL TEST STILLS ONLY", credits)
            self.assertIn("LicenseRef-PublicDomain", credits)


class A2CoverageTest(unittest.TestCase):
    """Synthetic inputs only: no media, no upstream data."""

    @classmethod
    def setUpClass(cls):
        import lemo_a2 as A2
        cls.A2 = A2
        cls.specs = json.loads(SPECS.read_text(encoding="utf-8"))

    def test_scored_styles_have_poster_t(self):
        for s in self.specs:
            if s.get("still_mode", "browser") in ("browser", "python"):
                self.assertIsInstance(s.get("poster_t"), (int, float), s["slug"])

    def test_result_enum(self):
        A2 = self.A2
        self.assertEqual(set(A2.RESULTS), {"pass", "pass-palette", "fail", "needs_owner_input", "excluded-rights",
                                            "render-only", "error"})
        for s in self.specs:
            for ssim, de, err in ((0.99, 1.0, ""), (0.92, 2.0, ""), (0.5, 20.0, ""), (None, None, "boom")):
                self.assertIn(A2.classify(s, ssim, de, err)[0], A2.RESULTS)

    def test_classify_rules(self):
        c = self.A2.classify
        plain = {"slug": "x", "rights_flags": [], "engine": "canvas2d", "motion": ""}
        self.assertEqual(c(plain, 0.96, None)[0], "pass")
        self.assertEqual(c(plain, 0.92, 1.0)[0], "fail")                      # 2D: no palette route
        self.assertEqual(c(dict(plain, engine="three.js"), 0.92, 1.0)[0], "pass-palette")
        self.assertEqual(c(dict(plain, engine="three.js"), 0.92, 9.0)[0], "fail")
        self.assertEqual(c(dict(plain, still_mode="excluded-rights"), None, None)[0], "excluded-rights")
        self.assertEqual(c(dict(plain, still_mode="render-only"), None, None)[0], "render-only")
        third = dict(plain, rights_flags=["3rd-photos-scans"])
        err = "[page] optional file missing: http://h/styles/x/demo/assets/a.jpg (404, requested by image)"
        self.assertEqual(c(third, None, None, err)[0], "needs_owner_input")
        self.assertEqual(c(plain, None, None, err)[0], "error")
        self.assertEqual(c(dict(plain, owner_input="why"), None, None, "boom"), ("needs_owner_input", "why"))


if __name__ == "__main__":
    unittest.main()
