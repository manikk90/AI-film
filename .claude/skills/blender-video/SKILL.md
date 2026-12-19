---
name: blender-video
description: "Make a vertical 1080x1920 short with a Blender noodle-limb stickman cast (faces swap from PNG sets), whip transitions, text overlays and SFX. Use when a video needs 3D stickman characters, lipflap, quick poses and a fast-cut Shorts/Reels look. General: no film data lives here, a film's specifics live in projects/<slug>/."
argument-hint: "[slug or what to make]"
---

# blender-video: stickman kit pipeline

Code: `studio/blender_video.py` (CLI), `studio/blender/{kit,faces,lineup,story,compose,sfx_mix}.py`, `studio/vo_tighten.py`, add-on `studio/blender/addon/ai_film_studio/`. Blender 4.5 headless (EEVEE Next, AgX), Pillow and ffmpeg in system Python. Errors exit 2; mutating commands hold the project lock. Check tools: `python3 studio/blender_video.py check`.

Design as built (WO-02): UV-sphere body and head with a Solidify black outline, a face plane shrinkwrapped on the head that switches between 8 PNG expressions (CONSTANT keys), NURBS noodle limbs, extras (hair, crown, halo, garland, armbands, tail, ears, pagdi, bow, quiver). The armature stickman and `sets.py` from the earlier plan were dropped. Face sets (base, muzzle, tilak, or your own options) live in `projects/<slug>/assets/faces/<set>/<expr>.png`; they are options, not film data.

## Stages and gates

1. **Script.** Owner text or writer-agent script. Gate 2: owner approves the words (or logged `auto-approved`). Words are locked after that.
2. **Voice.** Generate/record `voice.wav` (owner's voice engine; never swap provider). Then `blender_video.py tighten <slug> [--keep "28.4-29.0,..."]`: pauses over 0.3 s become 0.15 s, atempo 1.08, original untouched, writes `voice_tight.wav` and `tighten_map.json` (old to new time, kept pauses). `--keep` windows are seconds of the ORIGINAL audio and are left alone.
3. **Align.** `blender_video.py align <slug>` -> `words_final.json` (MMS forced aligner via `studio/mms_align.py`; needs torch+torchaudio and the model host). Never guess timings; cut frames come from word starts: `story.cut_frames_from_words(words, ["cue", ...], fps=30, lead=2)`.
4. **Cast.** `blender_video.py faces <slug> --set base` (and muzzle, tilak or options), then `blender_video.py lineup <slug> [--cast cast.json]` -> `stills/lineup.png`. **Gate 3: owner approves lineup and the test stills.** Check: distinct characters, black outlines, readable faces, noodle limbs.
5. **Scene.** Write the project's story script with `story.py` helpers (scene_setup, gradient_world, rig_lights, camera moves, drop_in, bob, lipflap, `kit.pose`, `kit.face_key`) into `story.blend`, plus `cuts.json` (`{"fps":30,"cuts":[frame,...]}`), `overlays.json` (text, start, end, y 300-700, optional progress bars) and `landings.json` / `ticks.json` for SFX. `validate <slug>` checks them. A SYNTHETIC worked example: `studio/blender/demo_scene.py`.
6. **Test stills.** `blender_video.py stills <slug>` makes stills at key frames and a contact sheet. **Show one frame from every shot before calling it done**, then fix. `preview <slug> --frame N` for one frame.
7. **Render, compose, mix.** `render <slug>` (blender -a, PNG frames), `compose <slug>` (whip out on the last 5 frames and whip in on the first 6 of each cut, grade, overlays, loudnorm -14 LUFS, h264 crf 18, AAC 256k), `mix <slug>` (SFX under the voice, final loudnorm). **Gate 4: owner approves the final.**

Cuts closer than 11 frames are rejected (whips would overlap). Overlays must sit in y 300-700 (clear of the Shorts UI).

## Fix list (look for these in every still)

- **Dark faces:** face plane is shaded from its texture; if it reads dark, add light on the front (rig_lights key/fill) or check the PNG path (missing texture shows magenta). kit packs the images into the .blend and resolves the faces root to an absolute path (`faces_root=`, `AIFILM_FACES_ROOT`, or scene['aifilm_faces_root']).
- **Character blocking the camera:** park the other character (`park()` in the demo hides it during the other's shot) and keep camera at least 3 units off.
- **Text hidden behind objects:** overlays are drawn in compose over the frame, not in 3D; if a 3D label is used, keep it on its own layer in front.
- Spiky hair can read as a flat cap at low samples: use a bun or more tufts, or more samples.

## SFX template (11 files in `projects/<slug>/sfx/`, wav/mp3/ogg/flac/m4a)

whoosh, splash, tick, pop, thud, ding, boing, swipe, camera-click, cheer, ambience-bed (loops, 24 dB under the voice). Rules in `sfx_mix.py`: whoosh per cut, splash per landing, tick per counter step; SFX peaks 12 dB under the voice peak; a missing file is reported and skipped; `events.json` entries `{"file","time","gain_db"}` add more. Nothing is synthesised: generate the sounds with the owner's chosen tool.

## Add-on (Blender UI)

`blender_video.py pack-addon` writes `projects/blender-video/out/ai_film_studio.zip` (kit, story, faces, pre-made face sets for base/muzzle/tilak). Install via Preferences > Add-ons > Install, enable "AI Film Studio", then N panel > AI Film: Add character (name, colours, face set, extras), Set face, Set pose. Verified headless on Blender 4.5.15 (install, enable, Add character FINISHED).

## Measured render time (2026-12-05)

4 CPUs, no GPU, EEVEE Next on software GL, honest wall time: demo 1080x1920, 10 samples, no motion blur, 2 characters, 90 frames: 1013 s total = 11.3 s/frame (partly contended by unit tests running at the same time; expect about 9-10 s/frame alone). 90 frames, compose 22 s, mix few s. Re-measure on other hardware, a GPU is much faster. Lineup 1600x768 at 32 samples, 6 characters: 45-48 s per frame. Use few samples (8-12) and no motion blur for full-frame renders (compose adds the whip blur), keep shots short.

## Rules

Original words never change after Gate 2. Do not put a film's names, colours or story in `studio/`. Demos and fixtures are labelled synthetic. Keys stay in the environment.
