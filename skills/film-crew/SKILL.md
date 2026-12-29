---
name: film-crew
description: "Seven film desks with one handoff between them: motion director, storyboard artist, cinematographer, 3D motion designer, kinetic type designer, film editor, sound designer. Use when a film needs a sound plan, sounds that feel random fixed, a frame-exact shot plan, readable boards, a lens and light sheet, a mechanical 3D move, a title locked to a movement, a match cut or a cut sheet, or when the owner says film crew."
---

# Film crew: seven desks, one cut sheet

Method taken from the owner's six "Film Crew" cards (independent prompts by @4rblaber, no licence stated), rewritten in the studio's words. The sound desk is the studio's own. It adds working steps to the studio's process and never replaces a gate.

## Who sits at which desk
Load only the desk you are working at.

| Desk | File | Decides (Opus) | Executes (Sonnet) | When |
|---|---|---|---|---|
| Motion director | [director](references/director.md) | AI Director | – | after G1, before boards |
| Storyboard | [storyboard](references/storyboard.md) | `director` agent | `crew` draws | before G3 |
| Camera and light | [camera](references/camera.md) | `director` agent | `crew` tests | before G3, then production |
| 3D motion | [motion-3d](references/motion-3d.md) | `director` agent | `crew` builds | production |
| Kinetic type | [type](references/type.md) | `director` agent | `crew` builds | production |
| Edit | [edit](references/edit.md) | `director`; Mann for the owner's footage | `crew` / Mann | animatic, then production |
| Sound | [sound](references/sound.md) | `director` agent | `crew` builds | spotted on the animatic, built in production |

An executing desk works from a work order (`studio/templates/WORK_ORDER.md`) and asks with a `QUESTION`; it never settles a creative choice.

## What holds every desk together: the cut sheet
`projects/<slug>/cuts.csv`, one row per shot, in story order:

```csv
shot,start,end,cut_reason,out_x,out_y,out_d,in_x,in_y,in_d,size,move,look,feel,hear
SH_001,0,60,film opens on the reaching hand,,,,,,,CU,locked,the hand,want,a hand on metal
SH_002,60,120,the lever gives way,0.58,0.42,0.12,,,,INSERT,push: into the opening hole,the hole,surprise,a stone sliding
SH_003,120,216,light fills the hole,,,,0.58,0.42,0.12,WS,locked,the first ray of sun,relief,silence
```

(Illustrative rows.)
- **Frames, not seconds.** `start` is in, `end` is out and not shown: `[0,60)` is 60 frames, 0 to 59. The next shot starts on the same number. Frame = `round(seconds × fps)` from the real VO.
- **Match cut:** `out_*` is the shape on this shot's last frame, `in_*` on the next shot's first frame. `x`, `d` (diameter) are fractions of the width, `y` of the height. Leave them empty when there is no match.
- **Direction:** `look`, `feel` and `hear` name one thing each. `size` is EWS, WS, MWS, MS, MCU, CU, ECU or INSERT. `move` is `locked` or `move: why it moves`.
- The shot IDs are the `SH_` IDs of `AI_SCRIPT.md`. One film, one numbering.

```bash
python3 studio/cut_sheet.py projects/<slug>/cuts.csv --fps 24 --seconds 15 --size 1080x1920 --direction
```
It fails on a gap, an overlap, a wrong total, a missing cut reason or a match that is more than 5 px off at 1080 wide. With `--direction` it also fails on an empty or default choice, two things to look at, a repeated cut reason, three shots of one size in a row, a camera move with no reason, a feeling that never changes, and shots all of one length. It checks the plan, never the picture: overlay the two rendered frames as well.

## Handoff between desks
Every handoff has four things and nothing else: **one still to match, the shot ID and its frames, the pose coming in and going out, and the one decision the next desk may change.** Say what was opened and watched, and what was not.

## What stays in force
- Gates and modes: `studio/WORKFLOW.md`. The storyboard (G3) is the owner's in every mode, shown as numbered frames in the film's style. Rough boards and contact sheets are internal.
- Words are locked. A title that does not fit goes back to the writer, never trimmed.
- Blocking and prompts: `docs/DIRECTOR_RULES.md`. Taste: `studio/CREATIVE_DIRECTION.md`. 3D scenes: its §10. Cuts: `editor/craft/CRAFT.md`.
- Numbers marked "example" are examples. The film's own numbers go in its project folder.
