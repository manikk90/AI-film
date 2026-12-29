# Skill map

Read [film-production](../skills/film-production/SKILL.md) to coordinate the whole workflow. It routes to these specialist skills. Phase 0 runs only when the owner has not supplied a screenplay, and its approval gate must pass before any later phase starts:

| Phase | Skill | Persistent output |
|---|---|---|
| 0 | [ai-writer](../skills/ai-writer/SKILL.md) | Approved script packet (`04-script/SCRIPT_vN.md`) and `04-script/dialogue-lock.md` |
| 1 | [screenplay-breakdown](../skills/screenplay-breakdown/SKILL.md) | Source-linked beats and asset requirements |
| 2 | [creative-direction](../skills/creative-direction/SKILL.md) | Treatment and labelled decisions |
| 2a | [ai-art-direction](../skills/ai-art-direction/SKILL.md) | Story-led visual concept, world/material rules, local shot design and art-direction review; 40 techniques and worked examples |
| 3 | [character-costume-design](../skills/character-costume-design/SKILL.md) | Canonical identity/look images and scene mapping |
| 4 | [location-prop-design](../skills/location-prop-design/SKILL.md) | Spatial/prop references and state notes |
| 5 | [shot-continuity](../skills/shot-continuity/SKILL.md) | Ordered shots, timing, dependencies and boundaries |
| 6 | [storyboard-keyframes](../skills/storyboard-keyframes/SKILL.md) | Reviewed panels and clean frame assets |
| 7 | [video-tool-handoff](../skills/video-tool-handoff/SKILL.md) | Tool-adapted bundle and actual imported takes |
| 8 | [coverage-quality-audit](../skills/coverage-quality-audit/SKILL.md) | Breakdown/clip review evidence and completion report |

These files add domain instructions; they do not supply model subscriptions, image generation, video playback or provider APIs. Use the capabilities of the host assistant, preserve user authorization and report missing capabilities accurately. Reading a skill does not install it globally. Keep this repository available so linked contracts resolve.

For shot/composition work, the Director and phases 2, 5-8 share [Director rules](DIRECTOR_RULES.md): blocking, exploration, lighting, detailed panels, cut connections, exact local tags and individual-shot prompt scope. Its [lighting library](director/lighting.md) and [art-direction research](director/art-direction-research.md) are loaded only when needed. This is instruction-level behaviour; the CLI does not automatically infer or validate cinematic meaning.

## Film crew desks

`/film-crew` ([skill](../skills/film-crew/SKILL.md)) gives each craft its own working page: motion director, storyboard, camera and light, 3D motion, kinetic type, edit, sound. One frame-exact cut sheet joins them, checked by `python3 studio/cut_sheet.py`; the sound plan by `python3 studio/sound_sheet.py`. It works inside the gates of `studio/WORKFLOW.md`.

## Viral studio

For a 10–15 minute YouTube documentary in Blender, `/3d-documentary` ([pipeline](../.claude/skills/3d-documentary/SKILL.md)) runs the same gates chapter by chapter, from the owner-shared Kreelux workflow; `studio/longdoc.py` gives the word budget, the render budget and the no-overshoot camera curve.

For trend-led films, `/viral-studio` ([pipeline](../.claude/skills/viral-studio/SKILL.md)) coordinates four project agents in `.claude/agents/`: **social** (trends, virality, publishing kit), **researcher** (unique angle, verified detail), **writer** (hooks, retention, the script packet for [ai-writer](../skills/ai-writer/SKILL.md)'s approval gate) and **director** (style, format, duration, production, QC). The owner's feedback is recorded by `/studio-learn` in [studio/LEARNINGS.md](../studio/LEARNINGS.md). An overview is in [studio/README.md](../studio/README.md).

## Mann: AI video editor

For the owner's own raw footage, the **mann** agent ([definition](../.claude/agents/mann.md)) edits with FFmpeg, Whisper, yt-dlp and Hyperframes. `/mann-edit` ([skill](../.claude/skills/mann-edit/SKILL.md)) runs ingest → cut plan → **storyboard approval** → render → QC → delivery as 2 files (`studio/deliver.py`); there is no separate final-cut approval round. `/mann-style-lab` ([skill](../.claude/skills/mann-style-lab/SKILL.md)) turns reference videos into style sheets in [editor/styles/](../editor/styles/README.md). Corrections are recorded by `/studio-learn` in the Editor section of the ledger and, when measurable, in [editor/rules.json](../editor/rules.json). Commands and the EDL format: [editor/README.md](../editor/README.md).

## Shared knowledge engine
Use the [Daksh Filmmaking Knowledge Engine](FILMMAKING_KNOWLEDGE_ENGINE.md) for idea-to-release knowledge, role routing, creative decision intelligence, editorial and anti-slop checks, cross-department handoffs and evidence-backed learning. Existing specialists retain ownership; uncovered functions are roles, not installed agents.

## Daksh master-agent execution

The [portable Daksh controller](../skills/daksh/SKILL.md) adds task-scoped dynamic capability discovery, the 23-route [registry](../skills/daksh/assets/agent-registry.json), and an optional [independent text execution runtime](../skills/daksh/references/independent-execution.md) with no-network dry runs, parallel API workers and hosted mode. Native `/daksh` continues to route copy/replicate tasks to Marich; it routes other coordination tasks to the portable controller. The [verification receipt](../skills/daksh/references/repository-sync-verification.md) distinguishes local tests from live API execution. No credentials or private Brain state are included.

## In Claude Code

Claude Code discovers `.claude/skills/` only. Each skill in `skills/` therefore has a small entry point there that links back to the real file, so `/film-production`, `/ai-writer` and the rest can be called directly. `python3 studio/claude_setup.py sync` writes them, `check` verifies them, and the `SessionStart` hook prints its `context` brief (skill routing, learning files, the owner's Global rules).
