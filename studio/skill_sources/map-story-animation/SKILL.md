---
name: map-story-animation
description: Turn a voiceover into a 1920x1080 collage-style map explainer drawn fully in code - one engraved paper map, a camera that flies between places, halftone cut-outs, yellow paint, felt-marker ink and ransom-note letters. Use for any map story video (a war, a voyage, a trade route, how a country was made).
---

# Map story animation

The whole video lives on ONE engraved paper map. A keyframed camera flies across it as the story moves, and collage pieces are pinned to real places. Everything is drawn in code: no image model, no stock footage, no outside assets. `scripts/` holds a complete working example ("how the US was made", 32 s), so adapt it rather than starting from zero.

## 1. Inputs

- Ask for the voiceover (mp3/wav) and its exact script pasted as text. One short sentence per beat, 25-35 s total works best.
- No voiceover yet? Pitch 3 map stories, each with one surprising TRUE fact, write a 25-35 s script for the chosen one and have the user record it.
- Ask if they have an SFX pack to upload. If not, sounds are synthesized.
- Before rendering anything, show the beat list and the camera plan in a short table and wait for an OK.

## 2. Setup

Copy `scripts/` into the working folder, put the voiceover there as `vo.mp3`, then fetch the fonts:

```bash
mkdir -p fonts && cd fonts && B=https://raw.githubusercontent.com/google/fonts/main
curl -sfL -o caslon.ttf "$B/ofl/librecaslontext/LibreCaslonText%5Bwght%5D.ttf"
curl -sfL -o caslon_i.ttf "$B/ofl/librecaslontext/LibreCaslonText-Italic%5Bwght%5D.ttf"
curl -sfL -o marker.ttf "$B/apache/permanentmarker/PermanentMarker-Regular.ttf"
curl -sfL -o elite.ttf "$B/apache/specialelite/SpecialElite-Regular.ttf"
curl -sfL -o anton.ttf "$B/ofl/anton/Anton-Regular.ttf"
```

Needs Python 3 with numpy, opencv-python, Pillow, plus ffmpeg. Install anything missing.

## 3. Files

| File | What it does | What to change for a new story |
|---|---|---|
| `timing.py` | speech spans -> word frames (`timing.json`) | `SPANS` (from silencedetect) and `BEATS` |
| `atlas.py` | draws the engraved map once, caches it with 4 mip levels | lon/lat window, coastline lists, borders, cities, labels, the yellow region |
| `figures.py` | code-drawn cut-outs: king (smug/sad), fish, tea chest, teacup, quill, drum, documents | add the characters and props the new story needs |
| `lib.py` | paper texture, halftone cut-outs, paint, ink, type, ransom letters | normally nothing |
| `scene.py` | timing loader, `cue()`, card/tag helpers | normally nothing |
| `mapscene.py` | camera keyframes + every element of every beat | the story itself |
| `render.py` | 2 workers -> ffmpeg segments, SFX mix, mux to `out/map-story.mp4` | nothing |

## 4. Timing

1. Try faster-whisper word timestamps first.
2. If the model download is blocked (common in sandboxes), run `ffmpeg -i vo.mp3 -af silencedetect=n=-35dB:d=0.15 -f null -`, map each speech span to its words from the pasted script, and let `timing.py` spread the words inside each span by syllables.
3. The voice starts at frame 4. Every cue is `cue(beat, "word", ±frames)`, and repeated words use `nth=`. A beat starts 6 frames before its first word.

## 5. The look (keep exactly)

- Palette: board #EFEBE3, ink #1D1C20, ONE accent yellow #EDBD2E, beige sheets #F1EDE4. Nothing else. Never a dark background.
- Map: sea = 4 coast-parallel lines (8/19/32/48 px) + wavy lines every 22 px; land = hatch every 22 px; the featured region = cross-hatch every 13 px; coast 6 px; dashed borders; dotted 10° graticule; a compass rose; engraved Caslon labels. Coastlines are hand-plotted lon/lat vertices smoothed with 3 Chaikin passes.
- The featured region paints yellow (multiplied at 90%) with a south->north sweep on the word that names it.
- Animate on twos. Every piece boils ±1.5 px / ±0.4° every 8 frames and arrives with a slap (1.1 -> 0.98 -> 1.0), never a fade.
- Title card top left (560 px beige sheet, `FIG. 0N` tag, Caslon 68 px typed 1 letter/frame, optional marker note). Yellow paper tags in Special Elite. Marker notes in Permanent Marker. Ransom letters every 3-4 frames.
- Ink is drawn in screen space from projected points every frame (constant 5-6 px weight), revealed along its path over 8-15 frames, 3 jitter variants cycled every 8 frames.
- Cut-outs: grayscale shapes -> 5 px 45° halftone at 34% -> 7 px white scissor edge -> soft shadow. Pinned to lon/lat + pixel offset at constant screen size. Movers ride their arrow's spline.
- Banned: other colours, real people's likenesses or photos, brand logos, burned-in subtitles, invented facts, any frame where nothing moves.

## 6. Story shape

Hook on the home region (zoom ~0.6, paints yellow, ransom number) -> pull out WIDE (~0.32) to show the far side + a dashed distance arc -> causes as arrows across the map with dated tags, a prop riding the last one -> zoom into the event city (~1.35): pieces drop in with splash marks, the big true number in ransom letters -> the reaction/joke beat -> next city (~1.15), a document that flies across the map on its verb -> consequences as ink X marks with "PLACE YEAR" tags -> final WIDE: payoff name in ransom letters, the loser's sad cut-out, a bottom-centre sheet with a ransom payoff word. Hold 1.3 s after the last word.

## 7. Build loop

1. Edit `timing.py`, run it.
2. Edit `atlas.py` / `figures.py` / `mapscene.py`. Delete `atlas_cache/` whenever the map changes.
3. Render 10-12 stills (`mapscene.setup()` then `mapscene.frame(f)`) into one contact sheet and LOOK at it. Fix overlaps, text off-frame, empty stretches and blank map edges.
4. `python3 render.py` (about 2 min for 32 s). Make a final contact sheet from the mp4 and check it.
5. Sound: the user's SFX pack if uploaded, otherwise synthesized slap / marker / type / scribble / whoosh at ~0.32 x the voice peak.
6. Send the MP4 and the contact sheet.

## 8. Gotchas

- Smoothing a closed land polygon rounds its corners into a fake coastline: push closing corners off the canvas.
- A zoomed shot past the map's edge shows blank board: draw the map at least 25° beyond any shot.
- At city zoom 0.2° is only ~16 px: space pieces with pixel offsets, not degrees.
- Give every element an `until`, or last beat's tags collide with the next.
- Check every pinned note at both of its camera positions.
- The crayon pass must merge with `max()`, or ink and paint go see-through.
- Size the title card from its line count.
- Say that coastlines are approximations. Every date, number and place on screen must be real.
