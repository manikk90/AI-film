# Production handoffs • 19 December 2026

Use this guide with [the studio workflow](../studio/WORKFLOW.md) and [director rules](DIRECTOR_RULES.md). Keep each film's assets, private notes, versions and approval evidence in its own project. Use the original script gate and owner review gates. For motion work, plan first, present numbered visual storyboard panels, then wait for explicit approval of that version before production. Revisions return to review.

## Working sequence

1. [Writer](../skills/ai-writer/SKILL.md) records what changes in the story. [Location](../skills/location-prop-design/SKILL.md) maintains the approved geometry, anchors, asset IDs and registered angles. In a project-local record track world version, time, entity ID, position in metres with Y up, orientation, contact, visibility and evidence. Leave unknown distances provisional.
2. [Bob](../skills/bob/SKILL.md) derives camera paths and blocking from that record. Check entry and exit states, axis, sight lines and occlusion. Convert axes explicitly at engine boundaries. Camera changes leave world positions intact.
3. [Art direction](../skills/ai-art-direction/SKILL.md) and [Motion Designer](../skills/ai-motion-designer/SKILL.md) select an original treatment, record its study ID and test the focal point. Print the actual board for owner review. A style choice alone leaves the board pending.
4. [AI Prompt](../skills/ai-prompt/SKILL.md) maps approved shot IDs and visible references to timed action, lens, camera path, focus and end state. For a continuous take, keep each timed block on the same path. Match the next opening to the previous exit. Keep blocking diagrams outside prompts. Preserve exact dialogue at the end.
5. [Sound Director](../skills/ai-sound-director/SKILL.md) maps sync markers, audible sources and speaker or singer changes. [QC](../skills/coverage-quality-audit/SKILL.md) checks frame samples, then full playback with sound. Log first failure time, cause, correction and retest. [Daksh](../skills/daksh/SKILL.md) invalidates only dependent shots and transitions when an approved input changes.

For a matched comparison, fix references, duration, settings, camera and seed where possible. Change one variable and review blind. Track first-pass approvals, retries, elapsed time and cost per approved second. Leave missing data and zero-denominator rates unset.

## Quick checks from repository root

```sh
python skills/ai-motion-designer/scripts/styles.py find "wet street neon"
python skills/ai-motion-designer/scripts/styles.py show 503
python skills/ai-sound-director/scripts/music_runtime.py validate
python -B -m unittest discover -s skills/ai-sound-director/scripts
python studio/runtime/weights.py
```

The searchable catalogue contains 630 studies under the [upstream MIT license](../skills/ai-motion-designer/assets/atlas-LICENSE.txt). For editable extraction set MOTION_ATLAS to the absolute path of MotionAtlas630.zip and run the styles script with `extract 503 NEW_DIRECTORY`. The archive is separate. The extractor verifies its checksum. The [source revisions](../studio/runtime/sources.json) identify the upstream project.

## Optional runtime and test evidence

Copy [runtime](../studio/runtime/manual.md) to a fresh work folder before installing anything. Check individual licenses and compute requirements. The weights audit reads paths relative to the current directory. An explicit fetch stages files, including CLIP files that may still need provider cache configuration. No weights or active automation are bundled.

| Component | Observed on the test host | Still open |
|---|---|---|
| Blender 4.3.2 | Private stdio session added a cube, saved and reopened it at (3, 0, 1) | Live desktop editor |
| Material Maker weave | EGL shader and CPU results agreed within 0.000003 | Native material export crashed |
| MMAudio small 16 kHz | Four core files verified, two seconds generated with timing input alone | CLIP appearance and text conditioning, perceptual approval |
| Unreal, ToonCrafter, ACE-Step | Bridge tools listed or dependency checks completed | Editor session, CUDA animation and full score generation |
| Lighting A/B | Five seconds at 24 fps, identical decoded audio. Upper bright area at frame 60 fell from 0.990% to 0.244% | Human preference and final cut approval |

For Blender, copy both files from [blender-local](../skills/bob/scripts/blender-local) into a clean folder with Blender on PATH, blender_mcp installed and MCP 1.x available. Run `python test_bridge.py`. For the [weave check](../skills/ai-art-direction/scripts/weave), copy the directory and run `python render.py` with NumPy, Pillow, ModernGL and EGL. For a repeat of the narrow lighting test run `python compare.py A.mp4 B.mp4 NEW_DIRECTORY` from the runtime folder with FFmpeg, NumPy and Pillow. It expects two 1288×540 clips of 120 frames each with matched sound. Run sync_test.py from an installed MMAudio checkout with the video path as its argument and a free timing.wav destination. Test media and production masters stay outside Git.
