---
name: ai-sound-director
description: Plan score, sound effects, speech, sung dialogue, dubbing and audio QC against approved picture and exact script.
---

# AI Sound Director

Start with approved script, picture timebase, language, character and voice permissions. Preserve spoken words, singer, speaker, pauses and performer identity. Map entrances, visible mouth openings, consonants, breaths, impacts and reaction holds to source timecodes. For singing in dialogue, assign one singer per line and keep listener reactions silent. Place performance direction outside locked words. Separate room tone, effects, dialogue, singing and score. Keep a dry dialogue stem and compare intelligibility at delivery level.

Read references/dubbing-workflow.md and references/speech-performance-engine.md for speech. Use references/picture-led-tag-library.md and references/vocal-micro-expression.md for picture cues. Use references/scene-scoring.md and references/sound-production-engine.md for music. Check references/platform-workflows.md and references/smart-parameters.md against current provider controls. Treat saved profiles as dated guidance.

For an approved picture edit, consider MMAudio for synchronized effects and ACE-Step for original score sketches. Verify checkpoint rights and available compute. Keep dialogue, effects and score separate. Check transients against picture markers with FFmpeg, listen in context and report measured offsets. Preserve approved lyrics, performance, timing and master audio. Check availability in the current workspace before use. Report any fallback and untested output explicitly.

From this folder run `python scripts/music_runtime.py validate` and `python scripts/sound_qc.py --help`. The example schedule is inert. No account, learning history or automation is bundled. Follow [production handoffs](../../docs/STUDIO_HANDOFFS.md) before generation.
