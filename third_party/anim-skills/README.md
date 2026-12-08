# third_party/anim-skills

Motion-craft guides vendored on 2026-12-08 from repos in the owner's "20 repos" list. They are reference for the
`animation-stack` skill (`.claude/skills/animation-stack/SKILL.md`), not skills of their own: each `SKILL.md` was renamed
`GUIDE.md` so Claude Code never auto-loads it. Every file was read in full before it was copied.

| Folder | Source | Commit | Licence | Studio edits |
|---|---|---|---|---|
| `motion-design/` | github.com/LottieFiles/motion-design-skill, `skills/motion-design/` | `d77a9fc8cb371cab1ba5420df5bfd232cd14c9bb` | MIT (`LICENSE`) | `SKILL.md` → `GUIDE.md`; removed the "Rendered File Exports (Creator MCP)" section and its link (it offers to install a vendor MCP server whenever an MP4 is asked for). Not copied: `reference/export-and-render.md` (install commands) and `patterns/state-feedback.md` (UI buttons and toasts). |
| `choreograph/` | github.com/emilkowalski/skills, `skills/choreograph/SKILL.md` | `f2a50de0df80919bea4a498af1c7d2b38bce5ebf` | MIT (`LICENSE`) | `SKILL.md` → `GUIDE.md`; removed the scripted opening-reply block; re-pointed links to skills not vendored here. `RECIPES.md` (React/CSS) not copied. |

Reviewed and deliberately **not** vendored:

| Repo | Why |
|---|---|
| Leonxlnx/taste-skill | Website builder. Its `SKILL.md` registers a Stop hook that runs a script, and `references/gate.md` tells the agent to write hooks into `.claude/settings.json`; it also fetches photos and icons over the network. |
| Nutlope/hallmark | Website builder. Reads `TOGETHER_API_KEY` for an outside image API and runs the user's dev server for screenshots. |
| pbakaus/impeccable | Web/app UI. Its launcher downloads and runs a binary on first use and can switch on a detector hook. |
| emilkowalski/skills (`animate`, `review-animations`, `animation-vocabulary`) | UI-scale (sub-300 ms) rules that are wrong for film; the useful parts (verdict table, strip review) are in the animation-stack digest. |

The 22-rule digest and the strip-review checklist in `animation-stack/SKILL.md` cite these guides; house rules
(`studio/CREATIVE_DIRECTION.md`, `studio/LEARNINGS.md`) win where they disagree.
