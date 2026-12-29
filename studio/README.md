# Viral studio

A team of four agents (plus Mann, the editor) that finds what people want to watch, researches it, writes a script built to hold attention, and makes the film. Each agent is defined in `.claude/agents/`; the pipeline and the gates are in `.claude/skills/viral-studio/SKILL.md`.

| Agent | Kaam (job) | Writes |
|---|---|---|
| **social** | Trending topics dhoondhna (with dated sources), virality score, competition gap, hook critique, publishing kit, performance review | `01-trend-board.md`, `07-publish-kit.md` |
| **researcher** | Unique angle aur detailing: verified facts, wow details, era-accurate visual and sound details, myth vs record | `02-research.md`, `FACTS.md` |
| **writer** | Viral script: hooks, holds, open loops, suspense, cliffhangers, loop endings, A/B hooks, retention map | `04-script/SCRIPT_vN.md`, `dialogue-lock.md` |
| **director** | Style, aspect, duration, flow; then production from style frame to edit, mix, QC and final files | `03-format.md`, the film, `06-qc.md`, `final/` |
| **mann** | Editor for the owner's raw footage: storyboard first, then cut, motion graphics, sound design, colour, VFX, QC; style lab and learned rules (`/mann-edit`, `/mann-style-lab`) | `edit/edl.json`, `edit/storyboard/`, `edit/renders/`, `editor/styles/` |

The orchestrator (the main session, running `/viral-studio`) runs the agents, passes the files between them and stops at the owner's gates.

## Flow (v2, owner rule 2026-12-05: full rules in `studio/WORKFLOW.md`)

```
owner's ask ─► intake A: researcher + social bring 5 viral ideas ─► [Gate 0: pick, or "khud chuno"]
               intake B: owner's topic ────────────────────────────┐
                                                                    │
   researcher: research + FACTS + detail bank (+ social competition scan)
                         │
   writer: topic lock ─► human script (clear, spoken words alone in one box) ─► AI Director + social critique ─► vN+1
   AI Director: style (top 3 of 245 + experiment) + engine (code | Blender, time + cost)
                         │
   [Gate 1: owner approves story + style + engine]  ◄── always the owner, even in auto; words locked
                         │
   writer: ElevenLabs box (v3 tags)  +  writer/desk: AI script (full character, location, prop + shot specs)
   crew: look pack from the AI script descriptors (characters, locations, 3 frames at 3 timecodes)
                         │
   [Gate 2: VO script + look pack]                 ◄── bible locked; auto: AI Director
                         │
   crew: voice + word timing ─► AI script shots retimed ─► crew: storyboard (frame per shot) + animatic + music sketch
                         │
   [Gate 3: storyboard + animatic]                 ◄── always the owner: correct or final; shot list locked
                         │
   crew (work orders): render → animation → VFX → music → SFX → edit → mix → QC per shot
                         │
   [Gate 4: owner approves the final cut] ─► social: publishing kit ─► studio-learn
```
The AI Director (main session, Opus) is supreme: it plans and decides, and the `director` agent is its planning desk. The crew (Sonnet) builds only from work orders.

## Use it

- `/viral-studio`: scan what is trending and pitch three ideas.
- `/viral-studio <topic>`: skip the scan and make a film on the topic.
- `/viral-studio khud chuno`: the team picks the top pitch and goes as far as the script gate.
- Call one agent directly when you need only that job ("social se trending topics nikalo", "director se is script ka flow check karao").
- Feedback of any kind ("ye hook weak hai", "aisa SFX mat lagana") is recorded by `/studio-learn` in `studio/LEARNINGS.md`, and every agent reads it before it works.
- Ask the studio's knowledge instead of reading whole files: `python3 studio/rag.py query "kitne frames preview bhejne"` returns cited passages (`path:lines › heading`) plus the rules that never bend; `rag.py context <role> <step> --film <slug>` is an agent's standard pack. Ask it in English (measured: 15/20 found in English, 6/20 in Hinglish). Design, numbers and the opt-in dense mode: `docs/RAG_DESIGN.md`.

## Editor package (NLE corrections)

Every finished film comes with `final/editor/`, a timeline the owner opens in **Premiere Pro or DaVinci Resolve** (Final Cut Pro 7 XML) to make small corrections: a trim, the shot order, a level, a line's timing, a subtitle.

- V1: the picture cut at the shot boundaries, textless when the film burns in subtitles.
- One stereo track per stem: each VO line as its own clip, each music stem, SFX/foley and ambience. The stems are post-fader and pre-master, so at 0 dB they play the final mix before the loudness step.
- A marker on every VO line (with its words) and on every sync point; `timeline.csv` lists every timecode; the subtitles come as `.srt`.
- The director builds it with `python3 studio/editor_package.py <film>/editor.json projects/<slug>/final/editor`. The manifest format is in the script's docstring, and there is a template in `studio/templates/editor.json`.
  - `--codec prores` gives ProRes 422 HQ instead of H.264.
  - `--crf 18` (instead of the default 16) is still visually lossless and about a third smaller. Use it when the package must fit a 400 MB upload.
  - `--media-root <folder>` writes the owner's own media path, so nothing needs relinking.
- **Delivery is always 2 files** (owner rule): the final video, and one zip with everything else. `python3 studio/deliver.py projects/<slug>/final --video <final video>` makes them and refuses a file over 400 MiB.
- Limits:
  - there are no handles beyond the shot edges
  - the animation is baked into the picture
  - the music ducking is baked into the stems
  - new words go back through the writer

## Ready formats (imported skills)

The studio has 93 format skills: 47 from the owner's Ai-Animation repo, 44 from the owner's specs (2026-11-08) and 2 from the owner's upload (2026-12-07: `/map-story-animation`, `/gta-vi-thumbnails`), listed in `studio/IMPORTED_SKILLS.json` and under "Ready formats" in `STYLE_MENU.md`. They include `/madhubani-kahani`, `/katha-video`, `/lyric-video`, `/hindi-lyric-video`, `/anime-reel`, `/talking-head-edit`, many reel edits, lyric videos, effects and looks, and `daksh-ai` with its own engine.

- **Calling them:** call one directly ("`/madhubani-kahani kahani.mp3`"), or let the director pick one as the format.
- **Running them:** every one runs inside [`SKILL_HARNESS.md`](SKILL_HARNESS.md):
  - where the words come from, and the script gate when the skill writes them
  - 3 preview frames and the music sketch before the render
  - rights checks for songs and other people's recordings
  - no real logos
  - sourced facts
  - the 2-file delivery
- **Before a production:** `python3 studio/check_env.py` shows what works in the session.
- **Cinematic film (code-built documentaries):** `/cinematic-film` makes a narrated film in which one camera glides over a board of archive photos, documents, clippings, maps with routes, cards and big numbers, each landing on the narrator's word. Real photos come from Wikimedia Commons with their licences, or from your own files. Run it with `--project projects/<slug>/film`. Typed text is Latin only: Hindi captions come from Mann. See `third_party/cinematic-skill/STUDIO_IMPORT.md`.
- **Blender MCP (Claude drives Blender):** the `blender` server in `.mcp.json` ([rust-blender-mcp](https://github.com/EL4CTEO/rust-blender-mcp), Apache-2.0) gives Claude 21 typed Blender tools: create and edit objects, materials and nodes, UVs and bakes, Poly Haven / Sketchfab / Poly Pizza assets, animation, `stage` (camera, light, ground), and render. Use it for `3d-documentary`, `3d-explainer` and `blender-video` shots. `python3 studio/blender_mcp.py check` checks the install and `smoke` does a headless test render. Python stays `guarded`. Asset keys go only in env vars, and every model is credited. See `third_party/rust-blender-mcp/STUDIO_IMPORT.md`.
- **Video tools (18 open-source repos):** `/video-tools` picks the tool per job (download, cuts, silences, captions, reframe, tracking, cut-outs, cleanup, upscale, slow-mo, stems, denoise, local VO, render). `python3 studio/video_tools.py doctor|install|where|can-use`; registry with licences and dated checks in [`video_tools.json`](video_tools.json). ProPainter and CodeFormer are non-commercial: only with your recorded words per project.
- **Copy and replicate (Daksh + Marich):** `/daksh <target>` runs the structure: request, Marich's breakdown and `REPLICA_SPEC.md`, your approval, the rebuild through the studio agents, Marich's comparison, your approval. Marich follows REA's guide (`third_party/rea/`) and copies the method, never someone else's assets.
- **Colour (60-30-10):** every visual uses a main colour (~60 %), a second (~30 %) and one loud accent (~10 %) on what the story wants seen; see [`COLOR.md`](COLOR.md). `python3 studio/palette.py frame.png` (or a video with `--every 2`) measures the split.
- **Scripts:** [`SCRIPT_FORMAT.md`](SCRIPT_FORMAT.md) defines the topic lock, the human script (spoken words alone in one box, every term explained), the ElevenLabs box and the AI script (full character, location, prop and shot specs, nothing left for a model to guess). `python3 studio/script_check.py topic|human|lock|vo|ai <file>` checks them; templates and a synthetic worked example are in `templates/`.
- **Skills and learnings in Claude:** all skills, including the 18 in `skills/` (`/ai-writer`, `/bob`, `/ai-poster`, `/ai-sound-director`...), show up in Claude Code, and each session starts with a brief of your Global rules and the learning files. `python3 studio/claude_setup.py check` says if something is missing; `sync` fixes the skill entries.
- **Themes:** `/theme` finds, shows and applies any look in the repo (`/theme madhubani`, `/theme shaadi ka reel`). `python3 studio/themes.py list --md` prints the whole list with what is ready and what is still a draft.
- **Film crew:** `/film-crew` opens one desk at a time (director, storyboard, camera, 3D motion, type, edit, sound). `python3 studio/cut_sheet.py projects/<slug>/cuts.csv --fps 24 --seconds 15` checks that the shots add up to the exact runtime and that match cuts line up; `--direction` checks one look, one feeling and one sound per shot. `python3 studio/sound_sheet.py check|listen|build` plans the sounds, has a listening model check them, and lands each on its frame.
- **3D scene steps:** every Blender/three.js scene is built in one order: frame, procedural shapes, PBR materials, instancing, shadows, water, emissive lamps, particles, bloom + grade, with a still checked after each. Table and fill-in template in [`CREATIVE_DIRECTION.md`](CREATIVE_DIRECTION.md) §10.
- **Taste / anti-slop:** [`CREATIVE_DIRECTION.md`](CREATIVE_DIRECTION.md) is the AI Director's craft book (Treatment at G1, specificity test per shot, slop audit at G2/G3/G4). `python3 studio/slop_audit.py <frames-dir | video>` scores the measurable items (centring/symmetry, framing runs, flat values, filler repeats, shared overlay + vignette, push-in drift, shot-length rhythm); exit 1 when one scores 0.
- **Token diet (caveman mode):** every run follows [`CAVEMAN.md`](CAVEMAN.md). `python3 studio/caveman.py check projects/<slug>` flags files over their size budget, `rules <role>` prints only an agent's learnings, `index` and `section` read big files by section, and `usage` shows the tokens each agent run used.
- **Rendering:** `node studio/render_canvas.cjs` renders any canvas page locally, and its `--stills` option makes the Gate 3 preview frames. `daksh-ai`'s template rendered end to end with it on 2026-11-02.
- **Word timing:** `studio/word_timing.py` aligns known words (a script, lyrics, the locked dialogue) offline. On Kokoro speech, line starts were within 20 ms and 90 % of word starts within 17 ms (2026-11-02). Transcribing unknown speech still needs the owner to allow the Whisper or alignment hosts (see the harness).

## Format prompts

The 12 looks from the "12 Claude Video Formats" guide are saved in `studio/formats/` and listed under "Format prompts" in `STYLE_MENU.md`. They include kinetic typography, claymation, pixel art game, whiteboard sketch, 80s VHS, anime opening, comic book and liquid motion.

Each is one prompt line (`Format: <name>.`) for `studio/templates/format-prompt.md`, which writes a page that `studio/render_canvas.cjs` renders frame by frame. They have a first-try result in the guide, not in this repo.

## Auto mode (skip waiting at gates)

By default every gate above is **mandatory**: the pipeline stops, shows the packet, and waits for an explicit "approved". Silence or a vague reply is not approval.

**Trigger:** the owner says "auto", "auto mode", "auto chalao" or "end to end auto kr do" — at the start of a request, or mid-film.
**Scope:** that one film or job only. Say "hamesha auto" to make it the standing default across films; say "manual" or "gate pe pucho" any time to turn it off again (for one run or for good).
**Covers:** `/viral-studio`'s Gate 0, 2 and 4 (never Gate 1, the story, or Gate 3, the storyboard; owner rule 2026-12-07) and `/daksh`'s Gate R1–R2 — the gates the orchestrator itself holds by choosing to stop and wait. **Not Mann.** Mann's `approve`, `approve-style` and `lock-script` commands are enforced in code (`aifilm/editor/edl.py`) and refuse to run without the owner's own quoted words; auto mode cannot and does not fabricate those, so a Mann edit always waits for the owner's three decisions regardless of auto mode.

While auto mode is on, the orchestrator does not stop and wait at Gate 0, 2, 4 or R1–R2 (Gate 1, the story, and Gate 3, the storyboard, always wait for the owner). In auto mode, the orchestrator's own recorded choice **is** the gate's approval — it satisfies "only after the owner approves" wherever that appears in `viral-studio/SKILL.md`, `writer.md` or `director.md`, so production goes ahead on that choice, never on silence. At each gate:
- **Workflow v2 (owner rule, 2026-12-05; `studio/WORKFLOW.md`):** in auto the owner still approves **the story at Gate 1** (story + style + engine). Auto covers only Gate 0 (when the owner said "khud chuno") and Gate 2 (VO script + look pack). **Gate 3 (storyboard) is the owner's in every mode** (owner rule 2026-12-07: "storyboard dikhao, correct krao ya final krao").
- **Gate 0 (pick):** take the top-ranked idea, as already happens when the owner says "khud chuno".
- **Gate 2 (VO script + look pack):** take it once the VO script changes no locked word and every bible sheet renders in the chosen style.
- **Gate 3 (storyboard + animatic):** never auto. Show the owner the numbered frames; the owner corrects or finalises (`studio/SCRIPT_FORMAT.md` §5).
- **Gate 4 (final cut):** take the delivered cut as approved only if `06-qc.md` shows no open QC issue (an open issue is a FAIL; "could not be checked" notes are not); a FAIL is not auto-approved, and the film goes back to the director's fix list instead. The two `deliver.py` files are still sent to the owner at Gate 4.
- **Gate R1 (replica spec):** take Marich's spec as approved only if it names no blocking risk or rights gap.
- **Gate R2 (replica report):** take `REPLICA_REPORT.md` as approved only if every acceptance check reads pass (or a not-measurable one is explained and accepted by a passing majority); a report with a real fail is never auto-approved — route it back to rebuild per the spec's fixes (Daksh's existing 2-iteration cap still applies), and if it still fails, stop and tell the owner instead of calling it done.

At each gate it then, instead of waiting:
- records to `STATUS.md` a single line — `auto-approved: <gate> · <what was chosen> · <one-line reason>` — never the full packet (the packet stays in its own file, which already has its own budget; copying it into `STATUS.md` blows that file's 8 KB caveman budget)
- gives the owner one line in chat about what it decided and moved on to

Auto mode never skips:
- the rights, facts, real-people and publishing rules under "Rules that never bend" below (rights and licences, real logos and likenesses, sourced facts, copying someone else's assets, posting or publishing); the Gate 2 and Gate 3 rule there is met by a logged auto-approval of a clean result
- stopping for a message the owner actually sends mid-run — that is new direction, not noise, even while auto is on
- a risk or rights gap Marich or the director flags as blocking (Daksh's and Marich's own limits still apply)
- Mann's gate (see "Covers" above) — it is never in scope for auto mode

## Model tiers (decide on Opus, act on Sonnet)

Owner rule, 2026-11-24: decisions go to the stronger model, actions to the cheaper one.

| Role | Model | Why |
|---|---|---|
| Orchestrator (main session) | Opus | gates, picks, reads critiques, decides fixes, answers the crew's questions, talks to the owner. The owner keeps the session on Opus with `/model` |
| `writer` | Opus | the script is the core creative decision |
| `director` | Opus | format, critique, shot list, cue map, voice and music direction, QC verdict |
| `marich` | Opus | reverse-engineering analysis and the replica spec |
| `researcher`, `social` | Sonnet | search, gather and summarise with sources |
| `mann` | Sonnet | runs the edit; the owner's three decisions stay code-enforced |
| `crew` | Sonnet | executes work orders: code, renders, ElevenLabs calls, SFX, edit, mix, QC runs, packaging |

The tier is the `model:` line in each `.claude/agents/<name>.md`; `tests/test_studio.py` checks it.

**Work orders.** Every build job reaches the crew as `projects/<slug>/work/WO-NN-<task>.md` (template: `studio/templates/WORK_ORDER.md`), written by the director or the orchestrator. It lists the inputs, every decision already made, concrete steps, the output and acceptance checks the reviewer can re-run. The crew hands back `WO-NN-<task>.done.md` with each check as PASS / FAIL / NOT RUN and the evidence.

**Escalation.** The crew never decides words, story, style, look, voice, music direction, cuts or whether a check may be skipped. When the order does not settle one of these, it writes `QUESTION (crew, WO-NN)` under "Requests between agents" in `STATUS.md`, finishes what does not depend on it and hands back. The orchestrator answers it or sends it to the director; it reaches the owner only when it is a real owner decision (a gate, a lock, a rights call).

**Review.** A crew handback is not done until the director or the orchestrator has checked it against its acceptance checks (frames looked at, numbers re-run when they matter). A failed check goes back to the crew with a fix list; it is not passed on to the owner.

## Rules that never bend
- No production before the script is approved (Gate 2), and none before 3 timecode frames and the music sketch are approved (Gate 3). Approved means the owner's explicit words, or, only in auto mode, the orchestrator's logged `auto-approved` line for a clean result.
- Rights, licences, real people's likenesses and sourced facts are checked by a person's rules, never auto-approved: a rights gap or an unverified sound (`studio/openverse_audio.py verify`) blocks delivery.
- Music gets special attention at every stage.
- Out-of-the-box experiments are allowed: every brief and script carries one bold option labelled `experiment`.
- Every night about 10:40 PM IST a scheduled task suggests 10 trending topics with a style for each (`studio/NIGHTLY.md`).
- No posting, scheduling or messaging on any platform. The owner publishes.
- No invented facts, trend numbers or sources.
- At most 3 agents run in parallel.

Project work lives in `projects/<slug>/` (git-ignored); the templates are in `studio/templates/`.
