# Notice: Lemo-Opuscar code in this folder

Credit line (copy it into the credits file of any film that uses this code):
**Lemo-Opuscar by Lemomo (LemoLab), MIT — https://github.com/lemomo-ai/lemo-opuscar**

Source and commit: `SOURCE`. Licence of the vendored code: `LICENSE` (MIT). Written by us; not an upstream file.

## What was taken
Only files whose final licence in upstream `REUSE.toml` is exactly MIT (the last matching table wins), from `core/`,
`tools/`, each `styles/<slug>/style.json` and `styles/<slug>/demo/`, plus `package.json`, `package-lock.json` and
`REUSE.toml`. The upstream layout is kept so the render scripts and the demo pages work unchanged.
`studio/import_lemo.py` does the copying; run it again to sync. It does not delete.

Contributed styles inside the set: Memphis Diorama by EianLu, Crayon World 3D by 2nd1st (MIT, their own copyright lines
in the upstream REUSE table).

## What was left out, and why
- Markdown docs (STYLE, DEMO, TECHNIQUE and the rest): CC BY-NC 4.0, not for redistribution in this public repo.
- Image-generation prompts and the two prompt-config files: same licence as the docs.
- Subtitles, posters, stills and README or site pictures: CC BY 4.0 films; for comparison only, never in our films.
- Fonts (`*.woff*`, `*.ttf`, `*.otf`): OFL, not part of this import; the studio keeps its own Devanagari fonts.
- Audio and video files, and any image over 200 KB: media, fetched or supplied per film.
- Clawd mascot and Claude UI files of the living-screencast style (`clawd.js`, `ui.js`, `index.html`): third-party marks.
- Map Explainer `index.html`: carries an ODbL data array.
- `core/tts/tts_zh.py`: calls voices that carry no licence. `core/image/gen_image.py`: calls an image service we do not use.
- Poly Haven assets and `docs/`, `styleboard/img/`: other licences; not code.
- Anything whose REUSE result is not exactly MIT (for example files shared with Clawd or third-party marks).

A demo that needs one of these files is listed under `missing` in its entry of `studio/lemo_specs.json`.
