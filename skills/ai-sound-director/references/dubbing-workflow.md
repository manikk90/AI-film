# Dubbing, voice direction and sound handoff

## Route and lock

Choose speech synthesis, speech-to-speech/ADR, translation dubbing, audio-first video, or combined sound plan based on the requested outcome. Establish picture/script version, exact dialogue, speaker tags, authorized voice reference, language/dialect, addressee, scene emotion, time window, and reference audio. Distinguish literal translation from adapted dialogue; preserve approved words unless rewriting is explicitly authorized. Do not clone or impersonate a voice without appropriate permission. Never invent model support or account access. For current provider claims inspect official documentation for the exact model/interface; maintain speech controls separately from music controls.

## Dialogue performance

Use `assets/speech-tag-library.json` as semantic direction, not executable syntax. For each line choose a dramatic objective, beginning and turn, pace, emphasis, breath/pause, projection, and an ending. Select 1–3 useful cues rather than adjective piles. Keep direction outside spoken dialogue unless the chosen interface explicitly supports inline tags. Do not allow the engine to read directions aloud. Write approved Hindi/regional dialogue verbatim; record pronunciation alternatives in a separate lexicon, and use native review when uncertain. Do not fabricate phonetics or use accents as stereotypes. Maintain voice ID, accent, vocal age, energy and mic perspective across takes; adapt emotion without drifting identity.

## Workflow

1. Lock source and line/timecode IDs. Spot dialogue, breaths, reactions, room tone and interruptions. Mark proposed timing versus actual measured duration.
2. Cast or reuse authorized voice IDs. Select a documented model/control route. Record settings, reference permissions and version; never reuse secret credentials in saved notes.
3. Compile each speaker's copy-ready direction and exact dialogue, using tags only if model-compatible. Generate only on explicit authorized scope and credit budget. Keep dry speech and room tone separate. If audio unavailable return prompt and plan, not a claimed take.
4. Listen for exact words, pronunciation, timing, natural breathing, identity, emotion, clipped syllables and noise. Compare to locked source and dialogue gaps; repair a line or phrase instead of replacing approved surrounding takes. Avoid aggressive time-stretch that breaks articulation.
5. ADR/post-dub: align against picture, inspect visible mouth closures and syllable timing, reactions and overlaps. Use editorial trimming, room matching and crossfades when justified. A text estimate cannot prove lip-sync.
6. Audio-first video: lock approved voice track, retain silence/action gaps and provide the actual measured duration. If model accepts video references, optionally wrap audio in black MP4 and test against native dialogue and plain audio reference. Keep resolution, prompt, character, location and duration matched. This is an unverified experimental technique, not a universal model capability. Never claim black MP4 preserves speech or lip-sync without listening/viewing results. Coordinate with AI Native Director and Performance QC, preserving their visual continuity and approval gates.
7. Final soundtrack: deliver dialogue, music, Foley/SFX and ambience stems or separate plans, with consistent time origin, version and format. Preserve story-world sound perspective; match room acoustics and background continuity, manage overlapping lines, leave pauses and use level automation to protect intelligibility. Verify target loudness/peak specs for the actual destination; don't invent a universal delivery target. Check clips for audible distortion, abrupt joins and music masking. No final mix claim without audio inspection.

## QC and selective repair

Record line ID, speaker, script version, source time range, target/measured duration, language, voice ID, model/interface, supported controls, tags, take ID, review evidence, verdict and repair scope. Review word accuracy, natural dialect, voice consistency, emotional intent, timing, mouth sync when visible, breath/noise/artifacts, room perspective and mix clarity. Use PASS/REVISE/PENDING per criterion with concrete evidence; never award PASS from text alone. Approve only after actual review and required human signoff. Preserve accepted lines. Compare matched takes blind at similar listening loudness where possible. Track attempts, first-pass approval, turnaround and cost per approved minute in the existing QC tracker when authorized, not a duplicate dashboard.

## Examples (semantic directions; not universal syntax)

- Quiet persuasion: hesitant onset, short breath after address, gentle emphasis on reassurance, soften the final phrase. Dialogue: "अरे बुरी, मेरी बात तो सुन।" Keep words exact.
- Restrained shock: brief frozen pause, shallow inhale, low disbelieving question. No added shouting or extra words.
- Dreamy happiness: light breath, warm smile in the voice, playful rise, spaced calls, gentle trailing release. Preserve the intended gaps for on-screen action.
- Boundary: instrumental-only score must never receive spoken or humming directions. A sung line follows the music branch, not speech-specific controls.

## Learning

Keep existing daily/Sunday coordinator, research actual model documentation when needed and capture only scoped accepted corrections or clearly pending test candidates. Log new speech control evidence separately from creative tags. No claim of successful generation, voice clone, sync, installed skill migration or schedule execution without evidence.

## Advanced production routing — 15 December 2026
Use `speech-performance-engine.md` for Voice DNA, regional lexicons, action-driven speech, song-as-dialogue, multi-speaker alignment and phrase repair. Use `sound-production-engine.md` for acoustic continuity, restoration, mix, DAW handoff, licensing and benchmarks. See `../assets/speech-package-example.json` for a fictional structured contract and run `python scripts/sound_qc.py audit package.json` from the skill root. Do not pass the contract as an API payload.
