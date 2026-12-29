# Studio workflow v2: one process, rich films

Owner rule, 2026-12-05. **Goal: a rich film, the best we can make.** This file is the single process for every film and video made through `/viral-studio`. Where an older rule disagrees, this file and the newest `studio/LEARNINGS.md` entry win.

## Who runs it: the AI Director is supreme
- **The AI Director** is the main session. It runs on Opus, owns the film end to end, and talks to the owner. It decides the following, and every other agent works to its orders:
  - story direction
  - style and engine
  - shot plan
  - visual guide
  - look, pace and sound
  - per-shot detail
- **Plan on the stronger model, execute on the cheaper one:**

  | Who | Model | Job |
  |---|---|---|
  | AI Director (main session) | Opus | gates, picks, every creative decision, the shot plan, reviewing each output |
  | `director` agent (the Director's desk) | Opus | long planning documents written to the Director's brief: `03-format.md`, the visual guide, shot list and storyboard sheets |
  | `writer` (story agent) | Opus | the story, as final narration words |
  | `researcher`, `social` | Sonnet | facts, trends, competition, the publishing kit |
  | `crew` | Sonnet | builds everything, only from work orders (`studio/templates/WORK_ORDER.md`) that settle every creative choice. Asks with a `QUESTION`, never decides |

- Subagents never start each other. The Director starts every agent, passes files between them and keeps `STATUS.md` current.

## Step 0: two choices at the start

**1. Intake.** Infer from the owner's message; ask only if it is unclear.
- **A, research pitch:** researcher and social bring **5 viral ideas**. Each idea has:
  - why now, with dated sources
  - the unique angle
  - a 1–2 s hook
  - an emotional core
  - the recommended style and engine
  - a virality score

  The owner picks one at **Gate 0**. If the owner says "khud chuno", the Director takes the top-ranked idea and says so.
- **B, owner topic:** the owner gives the topic. Research runs on it directly, with no Gate 0.

**2. Mode.** Use the newest standing rule in `LEARNINGS.md`; a word in the request overrides it for that run.
- **Manual:** the owner approves at every gate below.
- **Auto:** the owner approves **the story (Gate 1) and the storyboard (Gate 3)** (owner rule 2026-12-07). The Director decides everything else itself, logs one `auto-approved` line per gate in `STATUS.md`, and keeps going. Gate 4 still sends the two `deliver.py` files, and owner notes then come back as a revision.

## The flow

| # | Stage | Who | Output | Gate |
|---|---|---|---|---|
| 1 | Research | researcher (+ social competition scan) | `02-research.md`, `FACTS.md`, detail bank (era, place, sounds, textures, human moments) | Gate 0 first if intake A |
| 2 | Topic lock + human script | writer, then critique by the Director (flow, visual feasibility, clarity) + social (hook, share) | `04-script/TOPIC_LOCK.md`, then `04-script/STORY_vN.md` (`studio/SCRIPT_FORMAT.md` §1–2): the logline, a 5-line plain story, and **the full narration in its final words, alone in one `text` box**. Clear: every term the viewer may not know is explained at first mention; every beat says what, why and what it led to. Rich: specific images, sensory detail, character want/fear, rising stakes, a turn, a payoff, and a loop or cliffhanger. `script_check.py topic` + `human` pass | – |
| 3 | Style + engine proposal | AI Director (+ desk) | `03-format.md`. **Style:** the top 3 from `studio/STYLE_MENU.md` and the 245 rendered styles, plus one `experiment`. **Engine:** code (canvas/three.js) or Blender, with time and cost for each. **Also:** aspect, duration, pace and voice. **Treatment** (`studio/CREATIVE_DIRECTION.md` §2): visual thesis, 3 references, motif, colour script, shot grammar, light, texture, 5 refusals | – |
| **G1** | **Story + style + engine** | **owner, always, even in auto** | an explicit "approved"; `script_check.py lock` writes the box to `04-script/dialogue-lock.md` | mandatory |
| 4 | VO script (ElevenLabs) | writer | `05-vo/VO_SCRIPT.md`: the locked words in one `text` box, ready to paste, with ElevenLabs v3 emotion/delivery tags (`[whispers]`, `[excited]`, `[pause]` …); outside the box a pronunciation list, the voice choice and per-line pacing. **Tags only: a word change goes back to G1** (`script_check.py vo`) | – |
| 4b | AI script | writer (story layer: characters, locations, props, each shot's line, action, refs) + `director` desk (shot layer) | `04-script/AI_SCRIPT.md` (`studio/SCRIPT_FORMAT.md` §4): nothing left for a model to guess. The look pack (5) is built from its descriptors; the storyboard (7) from its shots | – |
| 5 | Look pack | Director decides, crew builds | `bible/`: character sheets (front, side, back, expressions, scale chart), location sheets (wide, key angle, light at the scene's time), a palette and texture card, and **3 frames at 3 timecodes** (hook, turn, climax) in the chosen style and engine at the final aspect, each picked from 6 grey-value thumbnails. Slop audit score in the G2 packet | – |
| **G2** | **VO script + look pack** | owner (auto: Director) | approval; the bible is locked and versioned | mandatory in manual |
| 6 | Voice | crew | ElevenLabs VO from `VO_SCRIPT.md`, word timings (`word_timing`/`mms_align`), a tightened edit | – |
| 7 | Shot plan + storyboard | Director plans, desk writes the sheets, crew draws the boards | The `SH_` shots of `AI_SCRIPT.md`, retimed to the real VO (`script_check.py ai --lock` passes; `06-shots.md` may be its table view): one per shot. Each row has: time from the real VO, beat, framing, lens, camera move, blocking, light, action, VFX, SFX, music cue, and the bible refs it uses, plus the 5 specificity answers (`studio/CREATIVE_DIRECTION.md` §3). Plus the boards, an **animatic** (boards cut to the real VO) and a 20–30 s **music sketch** | – |
| **G3** | **Storyboard + animatic** | **owner, always, even in auto** (owner rule 2026-12-07) | numbered frames, each with shot ID, timecode and VO words; the owner corrects (only the named shots change and are shown again) or says final; then the shot list is locked | mandatory |
| 8 | Production | Director reviews every shot, crew builds | the film synced to the real VO word timings and the music cues. Per shot: render in the chosen engine → animation → VFX. Then music score synced to the cues, SFX, edit, mix to −14 LUFS with true peak ≤ −1 dBTP, subtitles, cover | – |
| 9 | QC | Director | `07-qc.md`. **Full-clip review evidence for every shot** against its row in `06-shots.md`. A prompt, an upload or a provider status never counts. `frame_check.py`, loudness, licences, and the **slop audit** (`slop_audit.py` + §7 by eye, pass ≥ 32/40, no ★ zero) | – |
| **G4** | **Final cut** | owner | the two `deliver.py` files are sent, then approval or notes | mandatory |
| 10 | Publishing kit + learn | social, Director | `08-publish-kit.md` (titles, caption, hashtags, cover text, slot, pinned comment, A/B); `studio-learn` entries | – |

## Long-form 3D documentary (10-15 min)
A long YouTube documentary runs the same gates through `/3d-documentary` (`.claude/skills/3d-documentary/SKILL.md`): G1 = facts + chapter outline + cold-open script, G2 = reference study + 3 style frames matched to their reference frames, G3 = one long-take animatic per chapter (the cold open first, as a pilot), G4 = the assembled film. Craft rules: `studio/CREATIVE_DIRECTION.md` §9, and the scene build order in §10.

## Rules for the whole flow
- **Locks and versions.** Approved words, the bible and the shot list change only through their gate. A changed bible asset invalidates every shot that refers to it: re-render those shots, and never keep a stale reference to make a model fit.
- **Consistency.** Every shot names the bible sheets it uses. The crew renders from those sheets only, never from memory or a new look.
- **Engine choice:**
  - **Code** (canvas2d/three.js, `studio/canvas_kit.js`, `/lemo`, `style_frame.py`) is fast (≈0.1–1 s per frame) and best for 2D, graphic, painterly and type-led styles.
  - **Blender** (`/blender-video`, the department toolkit) is for 3D, rigs, cinematic light and camera moves. With no GPU, use Workbench playblasts for previews here; finals take ~10 s per frame here, so render them on the owner's Mac.
  - The Director recommends one at G1, with time per frame and total render time. The owner picks.
- **Taste, not defaults** (owner rule, 2026-12-07). `studio/CREATIVE_DIRECTION.md` is the Director's craft book. The slop audit gates G2, G3 and G4 in every mode: auto never approves a failing score.
- **Film crew desks** (`/film-crew`, cards the owner shared, 2026-12-27). Seven working pages: motion director, storyboard, camera and light, 3D motion, kinetic type, edit, sound. The shot plan is counted in frames in `cuts.csv`; `python3 studio/cut_sheet.py --direction` passes before G3 (ranges, runtime, cut reasons, match cuts, and one look, one feeling and one sound per shot). The sounds are planned in `sound.csv`; `python3 studio/sound_sheet.py check` passes before G3, `listen` and `build` before G4. Rough boards are internal; the owner still sees the numbered frames at G3.
- **Rich detail.** Every shot carries:
  - a foreground, midground and background layer
  - motivated light
  - one specific prop or texture from the detail bank
  - a sound bed of at least 2 layers
  - a reason to cut

  Retention:
  - the hook lands within 2 s
  - a pattern interrupt every 5–8 s in shorts
  - no dead air over 0.6 s unless it is a choice
- **Music and sound get special attention** at every stage. Every format brief and story packet also carries one `experiment` option.
- **Cost and time** for ElevenLabs credits, render hours and any paid provider are shown at G1. A paid AI provider is used only once the owner has chosen it.
- **Run at most 3 agents at a time.** One critique round, then one revision. Caveman budgets apply (`studio/CAVEMAN.md`).
- **Never post or publish.** Rights, facts and real-people rules never bend, in any mode.
