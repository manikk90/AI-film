"""The vendored animation libraries in third_party/anim-libs/ stay intact and load offline in Chromium."""
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
LIBS = REPO / "third_party" / "anim-libs"
README = (LIBS / "README.md").read_text(encoding="utf-8")
# file -> global the build defines
GLOBALS = {
    "p5/p5.min.js": "p5", "rough/rough.js": "rough", "perfect-freehand/perfect-freehand.min.js": "PerfectFreehand",
    "zdog/zdog.dist.min.js": "Zdog", "vivus/vivus.min.js": "Vivus", "bezier-easing/bezier-easing.js": "BezierEasing",
    "mojs/mo.umd.js": "mojs", "chroma/chroma.min.js": "chroma", "tone/Tone.js": "Tone", "vfx-js/vfx.min.js": "VFXJS",
    "ccapture/ccapture.umd.min.js": "CCapture",
}


def has_playwright() -> bool:
    if not shutil.which("node"):
        return False
    return subprocess.run(["node", "-e", "require('playwright')"], capture_output=True).returncode == 0


class AnimLibsTest(unittest.TestCase):
    def test_every_build_has_a_licence_and_its_readme_hash(self):
        rows = dict(re.findall(r"^\| `([^`]+)` \|.*\| `([0-9a-f]{64})` \|$", README, re.M))
        self.assertEqual(set(rows), set(GLOBALS))
        for rel, sha in rows.items():
            f = LIBS / rel
            self.assertTrue((f.parent / "LICENSE").is_file(), rel)
            self.assertEqual(hashlib.sha256(f.read_bytes()).hexdigest(), sha, rel)

    def test_skill_names_every_build(self):
        skill = (REPO / ".claude" / "skills" / "animation-stack" / "SKILL.md").read_text(encoding="utf-8")
        for rel in GLOBALS:
            self.assertIn(f"third_party/anim-libs/{rel}", skill)
        self.assertIn('<meta charset="utf-8">', skill)

    def test_vendored_guides_stay_reference_only(self):
        skills = REPO / "third_party" / "anim-skills"
        guides = sorted(f for f in skills.rglob("*.md") if f.parent != skills)  # our own README names what was cut
        self.assertTrue(guides)
        self.assertFalse(list(skills.rglob("SKILL.md")), "guides must not auto-load as skills")
        for d in ("motion-design", "choreograph"):
            self.assertTrue((skills / d / "LICENSE").is_file(), d)
        for f in guides:
            text = f.read_text(encoding="utf-8").lower()
            for bad in ("claude mcp add", "settings.json", "hooks.json", "creator mcp", "api_key", "initial response"):
                self.assertNotIn(bad, text, f"{f.relative_to(REPO)} contains {bad!r}")

    @unittest.skipUnless(has_playwright(), "needs Node and Playwright")
    def test_all_builds_load_together_offline(self):
        with tempfile.TemporaryDirectory() as d:
            page = Path(d) / "libs.html"
            page.write_text('<meta charset="utf-8"><body><canvas></canvas>' + "".join(
                f'<script src="{(LIBS / rel).as_uri()}"></script>' for rel in GLOBALS), encoding="utf-8")
            js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();"
                  "const p=await b.newPage();const e=[];p.on('pageerror',x=>e.push(x.message));"
                  f"await p.goto({json.dumps(page.as_uri())});await p.waitForTimeout(300);"
                  f"const g={json.dumps(sorted(set(GLOBALS.values())))};"
                  "const t=await p.evaluate(g=>Object.fromEntries(g.map(k=>[k,typeof window[k]])),g);"
                  "console.log(JSON.stringify({t,e}));await b.close();})();")
            r = subprocess.run(["node", "-e", js], capture_output=True, text=True, timeout=120)
            self.assertEqual(r.returncode, 0, r.stderr)
            out = json.loads(r.stdout.strip().splitlines()[-1])
            self.assertEqual(out["e"], [])
            for name, kind in out["t"].items():
                self.assertIn(kind, ("object", "function"), name)


if __name__ == "__main__":
    unittest.main()
