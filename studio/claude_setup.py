#!/usr/bin/env python3
"""Make every studio skill and learning file visible to Claude Code.

    python3 studio/claude_setup.py sync      write an entry point in .claude/skills/ for each skill in skills/
    python3 studio/claude_setup.py check     exit 1 when an entry point, the hook or a learning file is missing or stale
    python3 studio/claude_setup.py context   the short brief the SessionStart hook (.claude/settings.json) prints

Claude Code only discovers `.claude/skills/<name>/SKILL.md`. The portable skills live in `skills/`, so each one gets a
small entry point that points at the real file; the instructions are never copied. Entry points written by hand (no
MARK line) are left alone. Run `sync` after adding a skill to `skills/` or changing its description.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
MARK = "<!-- entry point written by studio/claude_setup.py sync; edit skills/ instead -->"
HOOK = "studio/claude_setup.py"
LIMIT = 9500  # characters: Claude Code cuts a hook's context at 10,000
# Every ledger Claude should know about, and who it is for. `check` fails when one is missing or a new one is unlisted.
LEDGERS = {
    "studio/LEARNINGS.md": "all studio agents; your part: `python3 studio/caveman.py rules <role>`",
    "studio/PROFILE.md": "the owner's taste profile",
    "editor/rules.json": "Mann's measured edit rules (QC enforces them)",
    "skills/ai-writer/LEARNINGS.md": "`ai-writer` and the writer agent only",
    "skills/ai-poster/references/learnings.md": "`ai-poster` only",
    "skills/ai-sound-director/assets/learning-ledger.json": "`ai-sound-director` only",
    "skills/bob/assets/learning-ledger.json": "`bob` only",
}
ROUTES = """\
- New film or trend idea: `viral-studio`. Long YouTube 3D documentary: `3d-documentary`. Archive-photo documentary: `cinematic-film`.
- Owner's own footage: `mann-edit`; learn an edit style: `mann-style-lab`. Copy or replicate something: `daksh`.
- Script: `ai-writer`. Owner's screenplay to shots: `film-production`, which routes to `screenplay-breakdown`, `creative-direction`, `character-costume-design`, `location-prop-design`, `shot-continuity`, `storyboard-keyframes`, `video-tool-handoff`, `coverage-quality-audit`.
- Look: `ai-art-direction`. 3D previs HTML: `bob`. Motion graphics: `ai-motion-designer`, `animation-stack`. AI video prompts: `ai-prompt`. Poster: `ai-poster`; thumbnail: `thumbnail-cover`. Score, SFX, dubbing plan: `ai-sound-director`. Tools for a job: `video-tools`. Frame-exact shot plan, boards, lens sheet, title, cut or sound sheet: `film-crew`.
- Any theme or look, by name or topic: `theme`. Ready formats (lyrics, reels, comics, katha...): `studio/STYLE_MENU.md` under "Ready formats". Owner feedback of any kind: `studio-learn`, same turn."""


def front(path: Path) -> dict:
    m = re.match(r"\A---\r?\n(.*?)\r?\n---", path.read_text(encoding="utf-8"), re.S)
    if not m:
        raise ValueError(f"{path}: no frontmatter")
    out = {}
    for line in m.group(1).splitlines():
        k, sep, v = line.partition(":")
        if sep and re.fullmatch(r"[\w-]+", k):
            v = v.strip()
            out[k] = json.loads(v) if v.startswith('"') else v
    return out


def entry(src: Path) -> str:
    f = front(src)
    name = src.parent.name
    if f.get("name") != name or not f.get("description"):
        raise ValueError(f"{src}: needs name: {name} and a one-line description")
    return f"""---
name: {name}
description: {json.dumps(f['description'], ensure_ascii=False)}
---

{MARK}

# {name}

Read the full skill at [`skills/{name}/SKILL.md`](../../../skills/{name}/SKILL.md) and follow it, then open only the references it names for this task. Its relative paths start at `skills/{name}/`; run commands from the repository root.

The studio's rules stay in force over it: the gates in `studio/WORKFLOW.md`, the owner's rules in `studio/LEARNINGS.md` (the newest wins) and `AGENTS.md`. This entry point gives instructions only; it runs nothing by itself.
"""


def plan(repo: Path = REPO):
    """[(path, wanted text, state)] for each skill in skills/; state is ok, missing, stale or by-hand."""
    out = []
    for src in sorted((repo / "skills").glob("*/SKILL.md")):
        dst = repo / ".claude" / "skills" / src.parent.name / "SKILL.md"
        want = entry(src)
        have = dst.read_text(encoding="utf-8") if dst.exists() else None
        state = ("missing" if have is None else "by-hand" if MARK not in have else "ok" if have == want else "stale")
        out.append((dst, want, state))
    return out


def orphans(repo: Path = REPO):
    """Entry points we wrote whose skill has left skills/."""
    return [p for p in sorted((repo / ".claude" / "skills").glob("*/SKILL.md"))
            if MARK in p.read_text(encoding="utf-8") and not (repo / "skills" / p.parent.name / "SKILL.md").exists()]


def ledgers_found(repo: Path = REPO) -> set:
    return {p.relative_to(repo).as_posix() for p in (repo / "skills").rglob("*")
            if p.is_file() and re.fullmatch(r"learnings\.md|learning-ledger\.json", p.name, re.I)}


def problems(repo: Path = REPO) -> list:
    out = [f"{p.relative_to(repo)}: {state}; run `python3 studio/claude_setup.py sync`"
           for p, _, state in plan(repo) if state in ("missing", "stale")]
    out += [f"{p.relative_to(repo)}: its skill is gone from skills/; delete the entry point" for p in orphans(repo)]
    out += [f"{rel}: learning file is missing" for rel in LEDGERS if not (repo / rel).is_file()]
    out += [f"{rel}: learning file is not in LEDGERS" for rel in sorted(ledgers_found(repo) - set(LEDGERS))]
    try:
        hooks = json.loads((repo / ".claude/settings.json").read_text(encoding="utf-8"))["hooks"]["SessionStart"]
        if not any(HOOK in h.get("command", "") for g in hooks for h in g["hooks"]):
            raise KeyError
    except (OSError, ValueError, KeyError):
        out.append(".claude/settings.json: no SessionStart hook runs studio/claude_setup.py context")
    return out


def owner_rules(text: str) -> list:
    """The live owner rules under ## Global, without their Why and Source tails."""
    body = re.search(r"^## Global\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    out = []
    for item in re.split(r"^(?=- )", body.group(1) if body else "", flags=re.M):
        m = re.match(r"- (\d{4}-\d\d-\d\d) · owner · (.*)", item, re.S)
        if m:
            rule = re.split(r"\s*(?:Why|Source): ", m.group(2))[0]
            out.append((m.group(1), re.sub(r"\s+", " ", rule).strip()))
    return out


def context(repo: Path = REPO) -> str:
    rules = owner_rules((repo / "studio/LEARNINGS.md").read_text(encoding="utf-8"))
    head = ("# AI-film studio brief (loaded at session start)\n"
            "Skills are in `.claude/skills/`, agents in `.claude/agents/`. Pick by job:\n" + ROUTES + "\n\n"
            "Learning files (read the one for your job before working):\n"
            + "\n".join(f"- `{rel}`: {who}" for rel, who in LEDGERS.items()) + "\n\n"
            "Owner's Global rules, newest first; the newest wins. Shortened: before a production read the full text with "
            "`python3 studio/caveman.py rules director`.\n")
    rules = [r for _, r in sorted(enumerate(rules), key=lambda x: (x[1][0], x[0]), reverse=True)]
    for cap in range(700, 60, -20):  # shorten the longest rules until everything fits; never drop one
        lines = [f"- {d}: {t if len(t) <= cap else t[:cap].rsplit(' ', 1)[0] + ' …'}" for d, t in rules]
        text = head + "\n".join(lines)
        if len(text) <= LIMIT:
            break
    return text


def main(argv=None) -> int:
    cmd = (sys.argv[1:] if argv is None else argv) or ["check"]
    if cmd == ["sync"]:
        for dst, want, state in plan():
            if state in ("missing", "stale"):
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_text(want, encoding="utf-8")
            print(f"{state:8} {dst.parent.name}")
        return 0
    if cmd == ["check"]:
        bad = problems()
        print("\n".join(bad) or f"ok: {len(plan())} skills from skills/, {len(LEDGERS)} learning files, hook on")
        return 1 if bad else 0
    if cmd == ["context"]:
        try:
            print(context())
        except Exception as e:  # a broken ledger must never stop a session from starting
            print(f"Studio brief unavailable ({e}). Read studio/LEARNINGS.md and AGENTS.md before working.")
        return 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
