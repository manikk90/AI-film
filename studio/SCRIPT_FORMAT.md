# Script format: one topic lock, two scripts, one storyboard

Owner rule, 2026-12-07: "abhi writer agent vague scripts deta h jisme vo chije proper explain nhi krta h. or script ko alag box m rkhana hota h ... 2 version honge ek humans ko samjhne ke liye or ek ai ko samjhne ke liye ... ai ko normal info mat do. vo hallucinate krta h ... make sure ki enough inform feed ho for storyboarding the whole strorboard."

This file defines every script file the studio makes, for every film. `studio/script_check.py` checks the parts a machine can check; the AI Director checks the rest before any gate.

| Order | File | Who | For | Gate |
|---|---|---|---|---|
| 1 | `04-script/TOPIC_LOCK.md` | writer, from the research | the writer and the Director | checked before the story is written |
| 2 | `04-script/STORY_vN.md` | writer | **humans**: the owner reads and approves it | **G1** (owner, always) |
| 3 | `04-script/dialogue-lock.md` | AI Director, by `script_check.py lock` | everyone: the approved words | written at G1 |
| 4 | `05-vo/VO_SCRIPT.md` | writer | **ElevenLabs**: the approved words + v3 tags | G2 |
| 5 | `04-script/AI_SCRIPT.md` | writer (story layer) + `director` desk (shot layer) | **AI tools**: image, video and storyboard models | checked before the storyboard |
| 6 | storyboard: one frame per `SH_` shot | crew renders, Director reviews | the owner | **G3** (owner, always) |
| 7 | the film, synced to the real VO and the music | crew, Director reviews | the owner | G4 |

## 1. Topic lock (before any script)
The researched topic is locked before a word is written, so the script cannot drift or stay vague. `TOPIC_LOCK.md` has exactly these sections, none empty, nothing marked `ASK` or `TBD`:
- `## Topic`: one line.
- `## Angle`: the one way in, from `02-research.md`.
- `## Core question`: the question the viewer carries through the film.
- `## Answer`: the payoff, in one or two lines.
- `## Story spine`: who we follow, what they want, what stands in the way, the turn, the end.
- `## Locked facts`: the fact IDs from `FACTS.md` the film uses (`F3, F7 …`). Nothing else is stated as fact. A story that states no facts starts this section with `None. Pure fiction`; a real person, place, event or belief is never "pure fiction".
- `## Must explain`: one row per name, term, place or idea the viewer may not know: `term | plain explanation`. Write the term exactly as it will appear in the script. Each one is explained in the narration at its first mention.
- `## Viewer starts knowing`: what the target viewer already knows. Assume little.
- `## Out of scope`: what the film does not cover, so the script does not wander.

## 2. The human script (`STORY_vN.md`): clear, explained, in a box
**The box.** The narration, every spoken word and nothing else, sits in **one** fenced `text` box under `## Script`. It is copy-ready:
- one spoken line per box line, in order. Box line k is `Lk`. Blank lines are ignored.
- inside the box: no tags `[...]`, no stage directions `(...)`, no tables, no headings, no bullets, no `L1:` numbering, no em dashes.
- everything else (beats, timings, delivery, music cues, on-screen text, hooks, retention map, facts used, the `experiment`) goes **outside** the box, in the sections below.

**Clear, never vague.** A viewer who starts with only `## Viewer starts knowing` must be able to retell the story after one watch.
- Every `Must explain` term is explained in plain spoken words at its first mention: what it is, with a concrete comparison or number ("सौ योजन, यानी लगभग बारह सौ किलोमीटर").
- Every beat says what happened, why it mattered and what it led to (cause → effect, linked with "lekin / isliye").
- Name the person, the place, the year and the number. Never "kuch log", "ek baar", "bahut saal" where the research has the specific.
- One idea per line. A line that needs a second listen gets split or rewritten.
- The story rules of `.claude/agents/writer.md` still apply: a character, a want, a turn, an earned ending, hooks and loops.

**The packet** (sections in this order): `## Logline`, `## Story in 5 lines` (plain words, for the owner), `## Script` (the box), `## Line notes` (table: L, time, delivery/emotion, music and sound cue, on-screen text), `## Hooks`, `## Retention map`, `## Facts used` (L → F IDs), `## experiment`, `## Changes` (for vN > 1).

At G1 the AI Director shows the owner the logline, the 5-line story and **the box exactly as written**, in a code block in chat.

## 3. The ElevenLabs script (`05-vo/VO_SCRIPT.md`), after G1
- `## ElevenLabs` holds **one** fenced `text` box: the locked lines, in the same order, one per box line, with ElevenLabs v3 audio tags added (`[whispers]`, `[excited]`, `[pause]` …). This box is pasted into ElevenLabs as it is.
- Tags only. With the tags removed, every line must equal `dialogue-lock.md` word for word. A word change goes back to G1.
- Outside the box: `## Voice` (voice, model, stability/similarity/style), `## Pronunciation` (word | how to say it), `## Pace` (per line where it differs).

## 4. The AI script (`AI_SCRIPT.md`): nothing left for a model to guess
AI image and video models invent whatever the prompt leaves open, so the AI script leaves nothing open. **Never give a model normal, loose information.** Each entity is written once, in full, with a canonical `descriptor` that is repeated **word for word** in every shot prompt that shows it.

Format: `### ID · name` headings, then `- key: value` lines. IDs: `CHAR_01`, `LOC_01`, `PROP_01`, `SH_001`. Unknown → `ASK` (the Director resolves it through the researcher before the storyboard; the checker fails while any `ASK` is left).

`## Global`: `aspect`, `style`, `era`, `palette` (hex), `negative` (what no frame may show).

**Characters** (`### CHAR_NN · name`), every key required:
`role`, `age`, `gender`, `height_build`, `face` (shape, eyes, nose, brows, facial hair), `skin` (named tone + hex), `hair` (length, style, colour hex), `costume` (each garment: item, material, colour hex, wear), `accessories`, `marks` (scars, tilak, wrinkles; "none" if none), `posture_gesture`, `voice`, `personality`, `never` (what this character must never show: anachronisms, wrong colours, other people's features), `descriptor` (≥ 25 words, the exact prompt text).

**Locations** (`### LOC_NN · name`), every key required:
`place_era`, `layout` (what is where, seen from the key angle: left, right, back, foreground), `architecture_materials`, `set_dressing`, `time_weather`, `light_sources` (each source, its direction and colour temperature in K), `palette` (hex), `sound`, `never`, `descriptor` (≥ 25 words).

**Props** (`### PROP_NN · name`): `what`, `size_material_colour`, `owner`, `never`, `descriptor`.

**Shots** (`### SH_NNN`), every key required, and enough that a storyboard artist draws the frame without asking:
- `line` (`L3`, or `none` for a silent shot) and `vo` (the exact words this shot carries, from the lock)
- `time` (`12.4-15.0`, from the real VO once it exists), `beat`
- `refs`: every `CHAR_`, `LOC_`, `PROP_` in the frame. An entity not in `refs` is not in the frame.
- `shot_size`, `lens` (mm), `camera` (height, angle, move with start and end)
- `composition`: where the subject sits (thirds), foreground / midground / background, negative space, leading lines
- `blocking`: who stands where, facing which way, eyelines, the movement path from start to end
- `action` (start state → end state), `expression_gesture`
- `lighting`: key, fill and rim, each with source, direction and colour K; the contrast; the mood. It follows the location's `light_sources`.
- `colour`, `fx`, `on_screen_text`, `sfx`, `music`, `transition` (cut type + reason), `continuity` (what must match the shot before)
- `specificity`: change | POV | only-us detail | why this framing | cut reason (`studio/CREATIVE_DIRECTION.md` §3)
- `prompt`: the image prompt, assembled from the style line, the `descriptor` of every ref word for word, and this shot's fields. It adds no new fact and names nothing outside `refs`.

**Banned in an AI script** (vague words a model fills with defaults): beautiful, stunning, epic, cinematic, majestic, gorgeous, amazing, awesome, nice, magical, mysterious-looking, various, random, generic, typical, normal, simple, some kind of, something like, etc., and so on. Write the thing itself: the material, the colour hex, the number, the direction.

## 5. Storyboard (G3, the owner, in every mode)
- One frame per `SH_` shot, drawn from its `prompt` in the chosen style and engine, at the final aspect.
- Show the owner **numbered frames** (never one dense sheet), each with the shot ID, the timecode and its VO words, plus the animatic cut to the real VO.
- The owner corrects or finalises. A correction changes only the shots it names: edit those `SH_` rows, re-render those frames, and show them again. Approved shots stay untouched.
- Only "final" (or another explicit approval) locks the shot list. Then production builds the film synced to the real VO word timings and the music cues, and G4 delivers it.

## 6. The checker
```
python3 studio/script_check.py topic 04-script/TOPIC_LOCK.md
python3 studio/script_check.py human 04-script/STORY_v2.md --topic 04-script/TOPIC_LOCK.md [--seconds 150]
python3 studio/script_check.py lock 04-script/STORY_v2.md > 04-script/dialogue-lock.md      # at G1
python3 studio/script_check.py vo 05-vo/VO_SCRIPT.md --lock 04-script/dialogue-lock.md
python3 studio/script_check.py ai 04-script/AI_SCRIPT.md --lock 04-script/dialogue-lock.md
```
Exit 0 = pass, 1 = problems (listed one per line), 2 = bad input. A failing check blocks the gate in every mode. What it cannot see (is the explanation actually clear, is the shot good) stays with the AI Director.
