---
name: animation-stack
description: "The studio's vendored browser animation libraries (p5.js, Rough.js, perfect-freehand, Zdog, Vivus, BezierEasing, mo.js, chroma.js, Tone.js, VFX-JS, CCapture) and the motion-craft rules that go with them, for code-drawn canvas films rendered by studio/render_canvas.cjs. Use when a canvas or three.js page needs a hand-drawn line, a pressure ink stroke, a flat pseudo-3D toy shape, an SVG line draw-on, a custom easing curve, burst or confetti effects, a picked palette, a synthesised sound sting or a WebGL post effect, or when motion feels robotic, cheap or busy and needs a choreography / timing pass."
---

# Animation stack

Eleven small browser libraries, vendored offline under `third_party/anim-libs/`, plus two reviewed motion-craft guides
under `third_party/anim-skills/`. They plug into the studio's normal canvas page: `window.FILM = {DUR, init(),
render(ctx, t), setSize(w, h)}`, picture = pure function of `t`, rendered by `node studio/render_canvas.cjs`.
A working page that uses five of them is in `template.html` next to this file (copy it, replace `__STUDIO__`).

## Loading

Every page starts with `<meta charset="utf-8">` (p5 and Tone fail to parse without it). Load only what the film uses,
with `__STUDIO__` paths exactly like `canvas_kit.js` and three.js, placed after the `<canvas>` (mo.js writes to
`document.body` while it loads and throws if the scripts sit in `<head>`):

```html
<meta charset="utf-8">
<script src="__STUDIO__/../third_party/anim-libs/rough/rough.js"></script>
```

| Path under `third_party/anim-libs/` | Global | Reach for it when |
|---|---|---|
| `third_party/anim-libs/rough/rough.js` | `rough` | sketchy, hand-drawn lines and hachure fills (explainers, diagrams, maps). Re-seed on twos (`seed: 1 + floor(t*12) % 3`) for a pencil boil; a fixed seed for a still line. |
| `third_party/anim-libs/perfect-freehand/perfect-freehand.min.js` | `PerfectFreehand` | an ink or brush stroke with pressure that writes itself on: slice the points by eased progress, `getStroke(pts, {...})`, fill the outline. |
| `third_party/anim-libs/zdog/zdog.dist.min.js` | `Zdog` | flat, round, toy-like 3D (mascot props, icons, globes) without three.js. Draw to an offscreen canvas (`resize: false`), set `rotate` from `t`, call `updateRenderGraph()`, then `drawImage`. |
| `third_party/anim-libs/vivus/vivus.min.js` | `Vivus` | SVG line art drawing on (signatures, maps, logos). Create with `start: 'manual'` and call `setFrameProgress(p)` from `t` each frame; then rasterise the SVG to the canvas. |
| `third_party/anim-libs/bezier-easing/bezier-easing.js` | `BezierEasing` | the film's signature curve. `const ease = BezierEasing.default(x1, y1, x2, y2)`; one curve for ~80 % of moves. |
| `third_party/anim-libs/mojs/mo.umd.js` | `mojs` | bursts, shape morphs, confetti, impact rings. It is clock-driven: build the `Timeline`/`Burst` in `init()` and call `.setProgress(t / dur)` in `render`, never `.play()`. |
| `third_party/anim-libs/chroma/chroma.min.js` | `chroma` | palettes that look picked: `chroma.mix(a, b, k, 'oklch')`, `chroma.scale([...]).mode('oklch')`, contrast checks (`chroma.contrast`). |
| `third_party/anim-libs/p5/p5.min.js` | `p5` | generative sketches written p5-style. Instance mode only: `new p5(s => {...}, holder)`, `noLoop()` in setup, and in `FILM.render` set the sketch's time from `t`, call `redraw()`, then `drawImage(sketch.canvas, …)`. Licence is LGPL-2.1 (shipping it unmodified is fine). |
| `third_party/anim-libs/tone/Tone.js` | `Tone` | a synthesised sting, riser or UI blip designed in code. Render it offline (`Tone.Offline`) to a WAV and mix it with FFmpeg; the canvas renderer itself is silent. Check the WAV by ear before it ships. |
| `third_party/anim-libs/vfx-js/vfx.min.js` | `VFXJS` | WebGL post effects (glitch, RGB shift, pixelate, custom shaders) over an element. It runs its own rAF loop, so use it only for live previews or look exploration; for the final render, port the shader into the film's own WebGL pass driven by `t`. |
| `third_party/anim-libs/ccapture/ccapture.umd.min.js` | `CCapture` | capturing a page that cannot be made time-pure (a third-party clock-driven widget). Last resort: `render_canvas.cjs` is the default and is frame-exact. |

Rules that hold for all of them:

- **Time-pure or it doesn't ship.** Nothing may advance by itself: no `requestAnimationFrame`, `play()`, `setInterval`
  or `Date.now()` driving the picture. Every library above has a progress/seed/redraw call; use it from `t`. The
  renderer seeks `t` out of order for stills, so a clock-driven page shows wrong frames.
- **Build once, draw every frame.** Objects, generators, paths and offscreen canvases go in `init()`; `render(ctx, t)`
  only sets state from `t` and draws.
- **One library per job.** Rough + perfect-freehand + Zdog in the same frame is fine; two easing systems are not.
- Nothing here replaces the studio's own pieces: `canvas_kit.js` (grain, vignette, text), three.js for real 3D,
  `palette.py` / `COLOR.md` for the palette's roles.

## Motion craft

Before the first key, read `third_party/anim-skills/motion-design/GUIDE.md` (LottieFiles, timing / easing / Disney /
choreography, with `director/`, `reference/` and `patterns/` pages) and `third_party/anim-skills/choreograph/GUIDE.md`
(Emil Kowalski, casting and overlap). Both are UI-born: their millisecond tables are lower bounds; plan in frames
(30 fps: 100 ms ≈ 3 f). The digest the director and critic apply:

**Timing and easing**
1. No linear on spatial moves; linear is for constant spin, drift and progress bars.
2. Arrivals decelerate, off-frame exits accelerate, on-screen A→B eases both ends, loops are sine.
3. Time scales with distance and mass: 2× distance ≈ 1.3× time; rigid = slower, no overshoot; elastic = faster with overshoot.
4. One signature curve (BezierEasing) plus a 3-step duration palette per film. Exits run 65–75 % of the entrance.
5. Overshoot budget: 0 for solemn or rigid, 10–20 % for playful, never past ~25 %. Settle with a damped spring.
6. Nothing pops from nothing: no scale-from-0. Start at 0.9–0.97 with a fade, from off-frame, or from behind something.
7. Every resolution gets a held beat (≥ 6–12 f) before the next action.

**Choreography**
8. Cast every mover: Lead, Support, Decoration (fade only) or Static. Two leads is a staging problem.
9. One hero action per beat; at most a third of the elements moving at once (ambient motion excluded).
10. Pair relations are together, overlap, sequence or carry. Sequence only for cause → effect, and start the next move
    just before the last ends: a wave, not a queue. No uniform stagger; vary delay, distance and duration by importance.
11. Hook secondary motion to a moment of the lead (start, impact, settle), not to a guessed delay.
12. Depth by speed: foreground 1.0×, mid 0.5×, background 0.2×, deep 0.1×. Never parallax titles.

**Principles on canvas and three.js**
13. Three layers: primary 100 %, secondary 30–50 % amplitude 2–5 f late on its own ease, ambient 10–20 %. A flat shot is missing one.
14. Anticipation is a 10–20 % counter-move before a big action. Squash and stretch keep volume (sx·sy ≈ 1), never on rigid things.
15. Follow-through: hair, cloth, tails and props trail the parent by 2–5 f and settle at staggered times.
16. Organic moves travel on arcs; straight paths are for machines. No move crosses a third of the frame without an arc, a speed change or a new key.
17. The path carries the emotion: calm = slow sine arcs, urgency = straight and fast, sorrow = slow and drooping, joy = rising arcs.
18. Desync ambient loops (e.g. 4 / 5.5 / 3.5 s periods, different phases) and make each loop seamless.

**Against the generic AI look**
19. Name each motion's purpose in a few words; cut motion with none. The focal moment comes from this story.
20. Ban reflex defaults: violet-to-blue gradients, random twinkle, bounce by habit, the same entrance in every shot.
21. Mirror test: if a neighbouring prompt would get the same combination, change one decision.
22. Texture is by material (CREATIVE_DIRECTION §2.7), budgeted, and never animated noise.

## Build → critique → fix loop

1. Brief: what moves, its cast role, its purpose and the signature curve, written into the shot list.
2. Build the page from `template.html`.
3. Render a strip, not one still: `node studio/render_canvas.cjs page.html out/strip --stills 0.2,0.6,1.0,1.6,2.4,3.9`
   (before, first moving, evenly spaced middle, settled). Gate 3 uses `--stills hook,mid,end`.
4. Critique the strip against this checklist and report it as a Before | After | Why table that ends in **Block** or **Approve**
   (default to flagging):
   - each still has one readable focal subject at thumbnail size, at most a third of elements mid-move;
   - position deltas follow the ease (big mid-move, small at the ends); equal steps mean linear, jumps mean a missing key;
   - children visibly lag their parent mid-move; settles show overshoot within budget, no jitter, and a real hold;
   - nothing pops in on its first frame, nothing clips the frame edge by accident, exits finish fully off-frame.
5. Fix, re-render the strip, repeat until Approve. Then the full render: `node studio/render_canvas.cjs page.html out.mp4`
   and `python3 studio/frame_check.py out.mp4` before delivery.

## Not vendored, and why

- **Playwright** is already the renderer (`render_canvas.cjs`); Chromium is pre-installed.
- **Remotion** runs through a pinned `npx` when a film needs React composition; it is not copied into the repo.
- **canvas-sketch** duplicates the studio's own page contract and renderer.
- **Chrome DevTools MCP** is an owner opt-in connector, not something a skill installs.
- **taste-skill, hallmark, impeccable** are website-design skills that install hooks, run downloaded binaries or need API
  keys; only their motion ideas are folded into the digest above. See `third_party/anim-skills/README.md`.
