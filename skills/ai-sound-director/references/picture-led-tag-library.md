# Picture-led music tags and section direction

Review: 2026-12-15. Scope: scene score and musical performance only. The preceding user discussion of Burak Tuyan's X workflow suggested timed scoring and dialogue protection; the original post could not be reopened during this review. The vocabulary below is original proposed musical direction, not a transcription of his tags or a provider-supported keyword dictionary. API syntax is separately verified in the official sources below. No audio generated or heard.

## Compile a cue, not a tag pile

1. Spot against the current picture version: cue in/out, dialogue spans, beat changes, protected silence, reveal, tail. Label inferred timings. Choose a stable motif, ensemble, pulse and perspective.
2. Select 1-2 tags per relevant dimension; prefer audible instructions to vague emotion. Map each to a concrete change in rhythm, register, harmony, articulation, dynamics, texture or absence. Keep the core identity unless a story beat motivates change.
3. For Eleven Music v2/v2.5 structured mode, use `chunks` with `duration_ms`, `positive_styles`, `negative_styles`, `context_adherence`. Establish ~6-7 specific baseline styles in the opening chunk; use English styles. Put a section label in square brackets in `text`, short inline events in braces, and actual lyrics on plain lines. Broad vocal direction belongs in styles, not parenthesized speech cues. Parentheses describe phonetic sounds, not directions. Select high adherence for a continuing motif; lower only for deliberate transition and audition the result. Use prompt mode OR composition plan, not both. Do not add prompt-only `force_instrumental` to plans.
4. For strict instrumental plans, omit lyrics and positive vocal cues; exclude voices, singing, lyrics, spoken word, choir and humming in every chunk. For Suno compile a single natural-language Styles prompt (normally <=800 characters); do not paste Eleven JSON or claim precise section hits. Songs retain approved lyrics and separate vocal direction. Never transfer Eleven speech model tags/settings into Music API fields.
5. For precise silence/hits or dialogue masking, mark editor actions, then align/trim/mute/automate after rendering. A requested rest or exact chunk length is not proof of an exact acoustic accent. Avoid scoring every beat and prevent reveal leakage.
6. When supported and authorized, repair a failed section rather than discard approved sections. Verify actual untouched audio and boundary joins after inpainting or editing; do not promise unchanged sound across every UI/API workflow. Preserve approved motifs and source takes.

## Selectable descriptive vocabulary (creative hypotheses, AUDIO_PENDING)

| Dimension | Candidate tags | Audible implementation |
| --- | --- | --- |
| Emotional arc | restrained grief; delayed emotional release; fragile hope; uneasy affection; quiet resolve; deceptive calm; contained rage; devotional wonder | Change phrase length, register and harmonic resolution rather than merely stacking adjectives. |
| Pulse and groove | suspended pulse; heartbeat ostinato; elastic rubato; half-time tension; uneven breath-like phrasing; sparse downbeat; accelerating subdivision; steady processional pulse | Maintain or remove subdivision; avoid implied exact tempo changes without measurement. |
| String articulation | sul ponticello tremolo; con sordino legato; muted pizzicato; measured bow pressure; soft portamento; flautando shimmer; low cello pedal; detached spiccato | Choose one lead articulation and a complementary texture. |
| Indian melodic phrasing | breath-spaced bansuri; gentle meend; restrained gamak; soft kan swar; tanpura-led stillness; sparse santoor resonance; delicate veena plucks; unhurried alap-like instrumental phrasing | Treat ornament and phrase grammar as direction, not verified raga identity; no vocal alap for instrumental-only. |
| Harmonic motion | suspended dominant tension; pedal-point unease; open fifths; slow modal drift; withheld tonic; bittersweet modal mixture; gentle plagal release; unresolved cadence | Match actual story turn; avoid revealing an outcome early. |
| Texture and mix | sparse midrange; dialogue-safe arrangement; dry intimate lead; distant reverberant texture; restrained low-end; thin spectral bed; spacious stereo ambience; narrow intimate soundstage | Preserve speech intelligibility; verify actual mix in timeline. |
| Dynamics and transitions | gradual layer entry; motif fragmentation; motif dissolution; reverse swell; orchestral dropout; delayed crescendo; decaying resonance; restrained brass bloom | Specify a start/trigger/end; editorially enforce exact cuts. |
| Singing performance | breath-led onset; intimate near-whisper; controlled vibrato; straight-tone opening; softened consonants; clear syllabic phrasing; legato release; restrained melisma | Vocal-only; preserve words and natural stress, do not claim these are exact singing controls. |
| Silence and space | exposed room tone; breath-sized rests; unscored reaction; clean stop; lingering instrumental tail; phrase-end gap | Mark editorial silence explicitly rather than relying on a generated silent chunk. |
| Exclusions | no busy percussion; no premature climax; no sharp high-register lead; no dense midrange; no sudden key jump; no vocalise; no synthetic riser; no heroic fanfare | Compile into negative styles only if consistent with positive directions and scene. |

## Example: 30-second dialogue-led romantic suspense (fictional timings)

Baseline: restrained rural drama, sparse instrumental ensemble, 72 BPM target, warm plucked strings, soft bansuri, low drone, intimate dynamic range. 0-9 s playful invitation; 9-21 s sincere persuasive dialogue; 21-27 s her silence/reaction; 27-30 s ambiguous end. Leave spoken words untouched. Proposed positive/negative tags are tested structurally only.

- 0-9 s: gentle plucked motif, soft syncopation; avoid busy percussion and excessive brightness.
- 9-21 s: same motif, breath-spaced bansuri, reduced density, withheld tonic; avoid new lead melody and climax.
- 21-27 s: exposed reaction, reduced drone; manually mute 21-23 s if true silence required; avoid risers and sentimental swell.
- 27-30 s: brief unresolved plucked cadence, short tail; avoid heroic resolution.

## Evaluation and acceptance

Compare A = existing one-paragraph music brief vs B = timed tag plan, same 30-second picture, music model, access, motif/ensemble, no vocals, and approximate loudness. Three matched takes per arm only under explicit generation authority. Blind score 1-5: story fit, dialogue space, motif coherence, natural transitions, unwanted sound and editability. Hard fail: added voices, premature reveal, dialogue masking after matched mix, or unrepairable boundary artifacts. Record accepted takes, attempts, credits and edit seconds. Adopt a performance rule only after listened improvement on the target brief and a contrasting cue; no universal claim. Boundary: free-time ambience, intentionally silent reaction, and vocal song preserve their own contracts.

## Sources checked 2026-12-15

- https://elevenlabs.io/docs/eleven-api/guides/how-to/music/composition-plans (v2/v2.5 chunk syntax, early chunk styles, inline cues)
- https://elevenlabs.io/docs/api-reference/music/compose (mutually exclusive modes, instrumental flag, duration semantics)
- https://elevenlabs.io/docs/help-center/product/core-capabilities/music/how-can-i-edit-my-track-add-or-remove-sections-or-change-the-style-of-a-specific-part-in-eleven-music (UI editing and style include/exclude)
- https://elevenlabs.io/docs/eleven-creative/products/music (model IDs, editing/reference capabilities)
- https://x.com/buraktuyan/status/2131856934546420213 (user-supplied inspiration; unavailable at recheck, exact creator tags not verified)
