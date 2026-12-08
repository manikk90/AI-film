# cinematic-skill (vendored)

Source: [Moh4696/cinematic-skill](https://github.com/Moh4696/cinematic-skill) at commit `bf43556`, MIT © 2026 exploraX (`LICENSE`). Imported at the owner's request on 2026-12-08 ("install this skills").

- The skill the studio loads is `.claude/skills/cinematic-film/`: upstream `skills/cinematic-film/` (`SKILL.md`, `references/`, `scripts/`, `assets/`) copied unchanged, plus one "Studio notes" block at the top of `SKILL.md`.
- Kept here: `LICENSE`, `README.md`, `CHANGELOG.md` and `requirements.txt`, unchanged.
- Left out to keep the repo small and single-agent: `.git`, `.github`, `tests/`, `examples/` (three demo images; the README still points to them on GitHub), `install.sh`, the Codex, Cursor, Gemini and plugin manifests, and `agents/openai.yaml`.
- **Checked on import:** every script was read before import. They use local files, FFmpeg and Skia, plus these downloads: Wikimedia Commons (`fetch_commons.py`), Google Fonts on raw.githubusercontent.com (`get_fonts.py`), and map boundaries from cdn.jsdelivr.net (`make_map.py`). `tts_say.py --cmd` runs the TTS command it is given through the shell; pass only commands you wrote. `render.py` imports the project's own `scene.py`.
- **Verified on 2026-12-08** (Python 3.13, skia-python 144.1, FFmpeg 6.1, espeak-ng): the shipped template ran through every step from `new_project` to `mix_soundtrack` (`new_project`, `get_fonts`, `tts_say`, `split_takes`, `build_narration`, `make_beats`, `prep_assets`, `render --probe`, the full render, `render --cues`, `build_sfx`, `mix_soundtrack`). It gave a 24.9 s 1280x720 draft with voice, effects and mix. `make_map.py` built the US map. `fetch_commons.py get` got HTTP 429 from Wikimedia here, so the documentary example was not rendered.
- **Known limits, found on 2026-12-08:**
  - **No Devanagari.** The engine draws type one character at a time with no shaping, so Hindi breaks (क्रिकेट comes out as क्रकिेट, even with a Devanagari font).
  - **Layouts are 16:9.** `--size 1080x1920` renders, but the template's layout is cut off at the sides.
  - **Render can hang.** If `prep_assets.py` has not run, `render.py` waits forever instead of failing.
- To update, re-clone at a newer commit, copy the same files over, re-apply the Studio notes block, and re-check the limits above.
