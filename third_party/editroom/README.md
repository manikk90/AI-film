# Editroom (methods credited, no code vendored)

- Source: https://github.com/robbietilton/Editroom @220360a (read 2026-11-30), MIT licence (`LICENSE`), © 2026 Wonder Assembly LLC.
- What Mann took: methods and numbers only, re-implemented in Python/FFmpeg and credited in the docstrings:
  loudness presets and the measure-correct loop (`aifilm/editor/render.py`), the labelled contact sheet
  (`render.contact_sheet`), eased zoom moves (`edl.zoom_points/zoom_expr`), caption phrasing (`engine.phrase_cues`),
  and the `.room` project format for the exporter (`aifilm/editor/editroom.py`).
- Not taken: any Swift source, the bundled FFmpeg binary (LGPL, `Vendor/ffmpeg`), Sparkle, app assets and icons.
- Spec and evidence (file:line): `third_party/editroom/SPEC.md`.
