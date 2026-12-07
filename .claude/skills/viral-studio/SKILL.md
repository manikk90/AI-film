---
name: viral-studio
argument-hint: "[topic | khud chuno]"
description: Run the viral video studio end to end - find what is trending, research it, decide style/format/duration, get the script written and approved, then make the film and its publishing kit - by coordinating the social, researcher, writer and director agents. Use when the owner asks for a viral video, a trending-topic film, "viral chije dhundo", a new short or episode, or names a topic to turn into a video.
---

# Viral studio: the coordinated pipeline

You are the orchestrator, the producer, and the **AI Director** (workflow v2, `studio/WORKFLOW.md`). The specialists are subagents in `.claude/agents/`: **social**, **researcher**, **writer** and **director**, plus the **crew**, which only executes work orders. By design the studio has one coordinator: the specialists do not start each other (the writer, social and researcher agents have no Agent tool, and the director disallows it), so **you** run them, pass their files to each other, keep `STATUS.md` current and stop at the owner's gates. You do not write the script yourself.

## Start every run
1. Read `studio/LEARNINGS.md` (all sections; the newest rule wins) and `studio/PROFILE.md`. Follow caveman mode (below); open `studio/README.md` only for a tool you need.
2. Create `projects/<slug>/` (git-ignored). Copy in `studio/templates/STATUS.md` and `studio/templates/00-brief.md`, then fill in the brief from the owner's request. Infer whatever the request implies; leave the rest at the profile defaults.
3. Talk to the owner in Hinglish. Do not ask about routine choices. The gates below are the owner's explicit rules, not optional permission questions.
4. **Pick intake and mode (Step 0 of `studio/WORKFLOW.md`).** Intake A (research: 5 viral ideas, the owner picks at Gate 0) or B (the owner's topic). Mode manual (every gate) or auto (the owner approves **the story at Gate 1 and the storyboard at Gate 3**; you take the recommended option at Gate 0, Gate 2 and Gate 4, log one `auto-approved` line each, and keep going). Infer both from the request and the newest standing rule in `LEARNINGS.md`. "Hamesha auto" and "manual" are standing rules: record them with `studio-learn` (Global) in the same turn. A message the owner sends mid-run still overrides auto.

## The flow (v2, owner rule 2026-12-05)
**Follow `studio/WORKFLOW.md`: it is the process.** You are the **AI Director**, supreme over every agent. You plan on Opus, and the crew executes on Sonnet from your work orders. In short:

| # | Stage | Who | Gate |
|---|---|---|---|
| 0 | Intake A: 5 viral ideas | researcher + social | **Gate 0: pick** (A only; "khud chuno" = top-ranked) |
| 1 | Research + detail bank | researcher | – |
| 2 | Topic lock + human script (clear, every term explained, spoken words alone in one box; `studio/SCRIPT_FORMAT.md`) + one critique round | writer; you + social critique | – |
| 3 | Style (top 3 from the 245 + `experiment`) + engine (code or Blender, with time and cost) | you (+ `director` desk) | – |
| **G1** | **Story + style + engine** | **owner, even in auto** | `script_check.py lock` → `dialogue-lock.md` |
| 4 | VO script: the ElevenLabs box with v3 tags, pronunciation, voice (tags only, no word changes) | writer | – |
| 4b | AI script: full character, location, prop specs + each shot's story layer (writer), shot design + prompts (desk) | writer + desk | – |
| 5 | Look pack from the AI script descriptors: character + location sheets, palette, **3 frames at 3 timecodes** | you decide, crew builds | – |
| **G2** | **VO script + look pack** | owner (auto: you) | bible locked |
| 6 | Voice + word timing | crew | – |
| 7 | AI script shots retimed to the real VO, a storyboard frame per shot, animatic on the real VO, **music sketch** | you plan, desk writes, crew draws | – |
| **G3** | **Storyboard + animatic**: numbered frames; the owner corrects (only those shots change) or says final | **owner, even in auto** | shot list locked |
| 8 | Production: render, animation, VFX, music, SFX, edit, mix, subtitles, cover | crew, you review each shot | – |
| 9 | QC with full-clip evidence per shot | you | – |
| **G4** | **Final cut**: send the two `deliver.py` files | owner | mandatory |
| 10 | Publishing kit + learn | social, you | – |

Before each gate run `studio/script_check.py` on that stage's files (`topic`, `human`, `vo`, `ai`; `studio/SCRIPT_FORMAT.md` §6). A failing check goes back to the writer or the desk, never to the owner. At each gate show one compact packet (≤ 30 lines in chat; the full packet stays in its file), then **stop**. Silence or a question is not approval. At G1 the packet holds:
- the topic and why now
- the angle and the top 5 details
- the logline, the 5-line story, and **the script box exactly as written, in a code block**
- 3 hooks
- the style options with frames from `projects/*/frames` where they exist
- the Director's Treatment (`studio/CREATIVE_DIRECTION.md` §2): visual thesis, 3 references, motif, colour script, 5 refusals
- the engine options with time and cost
- the risks

The G2, G3 and G4 packets carry the slop audit score (`studio/CREATIVE_DIRECTION.md` §7); auto mode never approves a gate that fails it. On approval write `dialogue-lock.md` and `DIGEST.md` (≤ 4 KB). On notes, send them to the writer or the desk, make version N+1 with a change list, and show it again.

## Caveman mode (owner rule, 2026-11-07: minimum tokens)
Full rules and measured numbers: `studio/CAVEMAN.md`. For you:
- **One session per film.** Start each new film in a fresh session, but never move a film in progress: `projects/` is git-ignored, and a new cloud session is a new container without it. To shrink the context mid-film, the owner runs `/compact`. Your own context was the biggest cost on 2026-11-07: 274 requests sent 118M tokens, with the context peaking at 900k.
- **Effort:** `/effort high` is enough to coordinate; the agents carry their own `effort` in their frontmatter.
- **Agents:** resume one (SendMessage) only for a small follow-up. For a new job, start a fresh agent with paths: a resumed agent re-sends its whole old context.
- **Critique:** one round, then one revision.
- **Status:** one line per phase to the owner, and no recaps.
- **After the film:** run `python3 studio/caveman.py usage` and put the totals in `STATUS.md` (stage 10).

## The owner's standing rules for every run
- **Music gets special attention** at every stage:
  - social notes the sound trends
  - the researcher finds authentic instruments and forms
  - the writer writes the music cues
  - the director writes a music brief, makes a music sketch for Gate 3, and checks every sync point in the final score
- **Out-of-the-box experiments are allowed.** Every format brief and script packet carries one bold option labelled `experiment` beside the safe recommendation; the owner decides.
- **Ready formats.** The 93 format skills (47 from the owner's Ai-Animation repo, 44 from the owner's specs, 2 from the owner's 2026-12-07 upload; `studio/IMPORTED_SKILLS.json`, listed under "Ready formats" in `studio/STYLE_MENU.md`) are formats like any style. Examples are `/madhubani-kahani`, `/katha-video`, `/lyric-video` and `/talking-head-edit`.
  - When the director or the social agent picks one, it runs inside `studio/SKILL_HARNESS.md`, with every gate above.
  - The owner can also call one directly; it still runs inside the harness.
- **The nightly scan** (`studio/NIGHTLY.md`) runs automatically every night and suggests 10 topics with a style for each. When the owner replies with a pick ("/viral-studio #N"), the nightly report is not in this session: ask the owner to paste that pitch (or quote it from their message), write it as the chosen pitch in `01-trend-board.md`, have social run the competition scan for it, then start at stage 2.

## How to run each agent
- **Model tiers (owner rule, 2026-11-24): decisions on the stronger model, actions on the cheaper one.** You (the main session) are the orchestrator and must run on Opus; tell the owner once if the session is on a smaller model. `writer`, `director` and `marich` carry `model: opus` (they decide); `researcher`, `social`, `mann` and `crew` carry `model: sonnet` (they gather or execute). Every build job goes to the crew as a work order (`studio/templates/WORK_ORDER.md`) that the director or you wrote; you review the crew's `.done.md` against its acceptance checks, answer its `QUESTION` lines yourself or route them to the director, and never forward one to the owner unless it is a real owner decision (a gate, a lock, a rights call). Do not pass a `model` override on the Agent call unless the owner asks for one.
- Use the Agent tool with `subagent_type` set to the agent's name. If a session does not list the project agents yet, use `general-purpose` with the prompt "Read `.claude/agents/<name>.md` and act as that agent".
- Brief each one in at most 15 lines: the project folder path, the exact task (for example "Job 2: hook critique on SCRIPT_v1.md"), the files and sections to read, the file to write, its budget and a 10-line handback. Never paste file contents. Each agent reads `studio/LEARNINGS.md` itself.
- Name the agent's context step (`python3 studio/rag.py context <role> <step> --film <slug>`, steps in `studio/rag_recipes.json`), which it runs first instead of reading whole files. The researcher has no Bash: run its pack yourself (`python3 studio/rag.py context researcher research --film <slug> > projects/<slug>/.rag/researcher.txt`) and name that file in its brief. Run `python3 studio/rag.py index --film <slug>` after each stage writes its file.
- **Run at most 3 agents at a time.** Seven in parallel exhausted the owner's 5-hour usage limit on 2026-11-01. Run in parallel only the stages marked as parallel above.
- After each stage, read the handback, run `python3 studio/caveman.py check projects/<slug>` (add `--scale 2` for a 2–3 min film, `--scale 4` for long form, from the duration in `03-format.md`), and open only the sections of the output file you need. Check it against the agent's checklist, update `STATUS.md` (stage, version, gate state, open issues), and send it back once if it misses the brief.

## Coordination rules
- **Files are the handoff.** Each stage reads the earlier files. Nobody relies on another agent's chat summary.
- Use the owner's handoff fields where they apply: project, request, source revision, approved locks, visible characters, visible props, offscreen audio, target language, output format, duration, owner, acceptance checks, unresolved dependencies, artifact paths, QC result.
- **Locks win.** Approved words (`dialogue-lock.md`), the approved style and format, and the owner's explicit rules in `LEARNINGS.md` are changed only by the owner.
- **Facts flow one way:** researcher → `FACTS.md` → writer. If the writer or director needs a new fact, it goes back to the researcher.
- **Never publish, schedule, post or message on any platform.** The owner publishes.

## Learn as you go (self-learning)
- Whenever the owner corrects, praises, rejects or states a preference, run the `studio-learn` skill in the same turn, before continuing the task.
- At the end of a run, collect the agents' proposed learnings. Record only the ones the owner's words or real results support. Mark the rest as proposals in `STATUS.md`.
- When the owner shares performance numbers, run social Job 4, then `studio-learn`.

## Deliver (at the end of a run)
Tell the owner, in Hinglish:
- where the final files are
- the editor package (`final/editor/`) for small corrections in Premiere Pro or DaVinci Resolve
- what was checked and what could not be checked
- the publishing kit
- the learnings that were recorded

The 2 files (owner rule, 2026-11-02) were already sent at Gate 4: the ones `studio/deliver.py` printed (the final video, and one zip with the editor package, subtitles, cover, credits and the QC note). Do not send them again; send a new pair only for a new version.
