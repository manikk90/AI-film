# rea-video (vendored)

Source: [JuneYaooo/rea-video](https://github.com/JuneYaooo/rea-video) at commit `601e82b`, Apache License 2.0, © 2026 JuneYaooo (`LICENSE`, `NOTICE`). Imported at the owner's request on 2026-12-03 ("clone this repo and save it as skill").

- The code, skill, scripts and docs are copied unchanged.
- Left out to keep the repo small: `.git`, `.github`, and every demo video, GIF and image (`docs/cases/` and the brand images; the two plugin icons are kept because the plugin manifests reference them). They are on GitHub.
- The skill the studio loads is `.claude/skills/rea-video/`: upstream `SKILL.md` plus one "Studio notes" block (install, where it fits, studio rules), and `references/` unchanged.
- The studio runs it through `studio/rea_video.py` (project lock, link download, model-limit gate); see the skill's Studio notes.
- Install: `python3 -m pip install ./third_party/rea-video` (also in `studio/setup_env.sh`). Verified on 2026-12-03 with Python 3.13 and FFmpeg: `rea-video --help`, `probe` and `tiles` run on a synthetic test clip. A full `decompose` downloads separation, OCR and ASR models on first use and was not run here.
- To update, re-clone at a newer commit, copy over the same files, and re-apply the studio block.
