# Animation libraries (vendored browser builds)

Owner request, 2026-12-08: the 20-repo "animations nobody can tell came from AI" stack. These are the browser
libraries from that list, vendored as single classic `<script>` files so `studio/render_canvas.cjs` can render
pages offline from `file://` (no CDN, no ES-module import), like `third_party/three/`. Each folder holds the build
and the project's own licence file, unmodified. How and when to use them: `.claude/skills/animation-stack/SKILL.md`.

**Every page that loads them needs `<meta charset="utf-8">`**: `p5.min.js` contains Unicode regular expressions and
fails to parse as Latin-1.

| Folder / file | Source (npm) | Licence | Global | SHA-256 |
|---|---|---|---|---|
| `p5/p5.min.js` | `p5@2.4.0` `lib/p5.min.js` | LGPL-2.1 (`LICENSE`) | `p5` | `52f7ebada940f4dfdaf5aef0026e42ed15681d5c41d4f2cb819ba38b119fd9f2` |
| `rough/rough.js` | `roughjs@4.6.6` `bundled/rough.js` | MIT | `rough` (`canvas`, `svg`, `generator`) | `6853af8619532f3939b156cd16824d2e14f31e71d3df306ad5558eeafacab194` |
| `perfect-freehand/perfect-freehand.min.js` | `perfect-freehand@1.2.3`, bundled to IIFE with esbuild 0.24.0 | MIT | `PerfectFreehand` (`getStroke`, …) | `2123b8879dea893b9031a6b17db9a7c2451644eb62b31ac30eb8b79708e2287f` |
| `zdog/zdog.dist.min.js` | `zdog@1.1.3` `dist/zdog.dist.min.js` | MIT (text from the project README / package.json) | `Zdog` | `2baede641561fa7f00490809a3357ce66a70a47c4c46385b078b8e10027c14f0` |
| `vivus/vivus.min.js` | `vivus@0.4.6` `dist/vivus.min.js` | MIT | `Vivus` | `0d23c3bfead2e4f01444773a993687f7f9018a792afc303e291b9781a9dac29e` |
| `bezier-easing/bezier-easing.js` | `bezier-easing@3.2.0` `dist/bezier-easing.js` | MIT | `BezierEasing.default(x1, y1, x2, y2)` | `9282126cdcaecbe1b7f599fbbbc8a8e3906c3c720d85af2961c90dfc4e8401eb` |
| `mojs/mo.umd.js` | `@mojs/core@1.7.1` `dist/mo.umd.js` | MIT | `mojs` | `363d5349e8ecf9395294e50d72e379dad5bfd7c061e2880ceeb6cb65bfa0a852` |
| `chroma/chroma.min.js` | `chroma-js@3.3.0` `dist/chroma.min.cjs` (UMD) | BSD-3-Clause + Apache-2.0 (`LICENSE`) | `chroma` | `23028742319461481e60e51cd29600ef04c9017d643cf51c143e35d0332e28f3` |
| `tone/Tone.js` | `tone@15.1.22` `build/Tone.js` | MIT | `Tone` | `e290952fa43d9a7a780182a83c6fccf44d79cb7ae2cba102ef1f2b9d98124e22` |
| `vfx-js/vfx.min.js` | `@vfx-js/core@1.7.0`, bundled to IIFE with esbuild 0.24.0 | MIT | `VFXJS` (`VFX`, `shaders`, …) | `0fe0f2992e0827a1261492c67805b38515b3d5aee9520e4394b41c402217939c` |
| `ccapture/ccapture.umd.min.js` | `ccapture.js@2.0.0` `build/ccapture.umd.min.js` | MIT | `CCapture` | `10335bf0c71eec1ef35fedf7a6ac4be7b932973a5ce455deded19bc8a89b8e28` |

Checked 2026-12-08: all 11 load together in Playwright Chromium from `file://` with no page errors
(`tests/test_anim_libs.py`).

## Not vendored here, and why
- **canvas-sketch** (`mattdesl/canvas-sketch`, MIT): a Node CLI and bundler for sketches. The studio already has the
  same frame loop and export in `studio/canvas_kit.js` + `studio/render_canvas.cjs`; its ideas (fixed fps, frame-exact
  time, `--stream` export) are what those already do.
- **Playwright** (`microsoft/playwright`, Apache-2.0): pre-installed in the environment; it is what
  `studio/render_canvas.cjs` and `studio/frame_check.py` use.
- **Remotion** (`remotion-dev/remotion`, Remotion licence: free for individuals and small companies, a company licence
  above that): run through `npx` with a pinned version (owner rule 2026-11-23), never vendored.
- **Chrome DevTools MCP** (`ChromeDevTools/chrome-devtools-mcp`, Apache-2.0): an MCP server, not a library. Adding it
  changes the session's tool setup, so it is the owner's choice; see the skill for the config line.
- **Skill repos** (taste-skill, hallmark, motion-design-skill, Emil Kowalski's skills, impeccable): text skills, not
  code; see `third_party/anim-skills/`.
