#!/usr/bin/env python3
"""Every theme and look in the repo, in one place (the /theme skill).

    python3 studio/themes.py list [--group NAME] [--md]   all themes, grouped (--md: a Markdown page for the owner)
    python3 studio/themes.py find <words...>              search names (English or Hindi), looks and uses
    python3 studio/themes.py show <name>                  one theme: look, status, spec file and how to use it

Read-only. It reads the libraries' own catalogues, so a theme added there appears here by itself.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PAINT = ".claude/skills/living-painting"
GROUPS = {  # key: (title, status the owner should know before picking)
    "library": ("Film styles with a coded demo", "ready: engine code in the repo; 16:9, Hindi text and 9:16 need adapting"),
    "painting": ("Living-painting looks", "ready recipe: the look is written down and the scene is painted in code each time, as a loop"),
    "format": ("Ready format skills", "ready to run as its own command; most have not been rendered in this repo yet"),
    "edit": ("Edit styles for real footage (Mann)", "ready: `autocut` drafts the cut in this style"),
    "draft": ("Draft film styles", "draft: written spec only, the engine is built first"),
    "prompt": ("Claude video format prompts", "prompt: one line, not tested in this repo"),
    "cartoon": ("Higgsfield cartoon references", "reference: image and animation prompts for an outside tool, animation untested"),
    "colour": ("Colour themes", "ready: palette for an edit's graphics and grade"),
}


def load(rel):
    return json.loads((REPO / rel).read_text(encoding="utf-8"))


def menu_rows():
    """{(section, slug): row} from the tables in STYLE_MENU.md that have a Slug column."""
    out, section, head = {}, "", []
    for line in (REPO / "studio/STYLE_MENU.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            section = line[3:].split(" ")[0].lower()  # library, draft, ready, format
        if not line.startswith("|"):
            head = []
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if not head:
            head = cells
        elif "Slug" in head and not set(cells[0]) <= {"-"}:
            row = dict(zip(head, cells))
            out[section, row["Slug"].strip("`")] = row
    return out


NO_STILL = {  # still modes studio/lemo.py refuses
    "excluded-rights": "NOT ready: needs third-party files that are not in the repo, so no still or preview",
    "render-only": "no single test still; preview it with `python3 studio/lemo.py render`",
}


def lemo_note(s):
    """What sets this library style apart from the group's status."""
    notes = [NO_STILL[s["still_mode"]]] if s["still_mode"] in NO_STILL else []
    if s["rights_flags"]:
        kinds = ", ".join(f.replace("3rd-", "").replace("-", " ") for f in s["rights_flags"])
        notes.append(f"rights to clear, replace or credit first: {kinds}")
    return "; ".join(notes)


def themes():
    menu, out = menu_rows(), []

    def add(group, slug, name, look="", uses="", hi="", spec="", use="", cat="", note=""):
        out.append(dict(group=group, slug=slug, name=name, hi=hi, look=look, uses=uses, spec=spec, use=use, cat=cat, note=note))

    for s in load("studio/lemo_specs.json"):
        r = menu.get(("library", s["slug"]), {})
        add("library", s["slug"], s["name"], r.get("Look", s["motion"]), r.get("Good for", ""), cat=s["category"],
            spec="studio/lemo_specs.json", note=lemo_note(s),
            use=f"/lemo {s['slug']}" + ("" if s["still_mode"] in NO_STILL else f"  (test still: python3 studio/lemo.py still {s['slug']})"))
    for slug, v in {**load(f"{PAINT}/styles.json"), **load(f"{PAINT}/presets.json")}.items():  # a preset is also a look
        if not slug.startswith("_"):
            add("painting", slug, v["name"], v["medium"], spec=f"{PAINT}/SKILL.md",
                use=f"/living-painting with style {slug}; or several looks in one reel: /style-montage <scene> {slug},...")
    for s in load("studio/IMPORTED_SKILLS.json"):
        add("format", s["name"], s["title"], "Owner gives: " + s["input"], cat=s["group"],
            spec=f".claude/skills/{s['name']}/SKILL.md", use=f"/{s['name']}")
    edit = load("editor/styles/catalog.json")
    for s in edit["styles"]:
        add("edit", s["slug"], s["name"], s["hook"], s["best_for"], cat=edit["families"][s["family"]],
            spec=f"editor/styles/{s['slug']}/STYLE_SHEET.md", use=f"/mann-edit, then name the style {s['slug']}")
    for s in load("styles/catalog.json"):
        r = menu.get(("draft", s["slug"]), {})
        add("draft", s["slug"], s["en"], r.get("Look", ""), r.get("Good for", ""), s["hi"], cat=s["category_en"],
            spec=f"styles/{s['slug']}/STYLE.md", use="/viral-studio with this style; read the spec, build its engine (section 10), show a frame first")
    for s in load("studio/formats/claude-video-formats.json")["formats"]:
        add("prompt", s["slug"], s["name"], s["look"], ", ".join(s["good_for"]), s["hi"], spec="studio/formats/README.md",
            use=f"last line `Format: {s['typed']}.` in studio/templates/format-prompt.md; nearest: {', '.join(s['nearest'])}")
    for p in sorted((REPO / "docs/animation-styles/higgsfield").glob("[0-9]*.md")):
        md = p.read_text(encoding="utf-8")
        built = re.search(r"^## How the style is built.*?\n+(.+)", md, re.M)
        add("cartoon", p.stem[3:], re.search(r"^# \d+\. (.+)", md, re.M)[1], built[1] if built else "",
            spec=p.relative_to(REPO).as_posix(), use="copy its prompts into the image/video tool; or use the spec as the look for a coded film")
    for s in load("editor/craft/craft.json")["colour_themes"]:
        add("colour", s["id"], s["name"], " ".join(s["colours"]), s["use"], spec="editor/craft/CRAFT.md#colour-themes",
            use='Mann: "typography": {"theme": "%s"} in edl.json; elsewhere use the hex values' % s["id"])
    return out


def norm(s):
    return re.sub(r"[\s_/-]+", " ", s.lower()).strip()


def find(words, rows):
    """Themes containing every word: whole words before parts of words, then name matches."""
    ws, hits = norm(" ".join(words)).split(), []
    for t in rows:
        name = norm(f"{t['slug']} {t['name']} {t['hi']}")
        full = norm(" ".join([name, t["look"], t["uses"], t["cat"]]))
        if ws and all(w in full for w in ws):
            whole = set(re.findall(r"[^\s,.;:()]+", full))
            hits.append((-sum(w in whole for w in ws), -sum(w in name for w in ws), list(GROUPS).index(t["group"]), t))
    return [h[-1] for h in sorted(hits, key=lambda h: h[:3])]


def line(t):
    hi = f" ({t['hi']})" if t["hi"] else ""
    return f"{t['group']:<9}{t['slug']:<30} {t['name']}{hi}: {(t['uses'] or t['look'])[:90]}".rstrip(": ") + (f" [{t['note'].split(':')[0]}]" if t["note"] else "")


def card(t):
    title, status = GROUPS[t["group"]]
    rows = [("Theme", t["name"] + (f" / {t['hi']}" if t["hi"] else "")), ("Group", f"{title}" + (f", {t['cat']}" if t["cat"] else "")),
            ("Status", t["note"] if t["note"].startswith("NOT ready") else status), ("Note", "" if t["note"].startswith("NOT ready") else t["note"]), ("Look", t["look"]), ("Good for", t["uses"]), ("Spec", t["spec"]), ("Use", t["use"])]
    return "\n".join(f"{k}: {v}" for k, v in rows if v)


def markdown(rows):
    out = [f"# All themes ({len(rows)})", ""]
    for g, (title, status) in GROUPS.items():
        mine = [t for t in rows if t["group"] == g]
        if mine:
            out += [f"## {title} ({len(mine)})", "", status[0].upper() + status[1:] + ".", "", "| Theme | Name to use | Good for / look |", "|---|---|---|"]
            out += ["| {} | `{}` | {} |".format(t["name"] + (f" ({t['hi']})" if t["hi"] else ""), ("/" if g == "format" else "") + t["slug"],
                                                 ((t["uses"] or t["look"]) + (f". **{t['note']}**" if t["note"] else "")).replace("|", "/")) for t in mine] + [""]
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("list")
    p.add_argument("--group", choices=GROUPS)
    p.add_argument("--md", action="store_true")
    sub.add_parser("find").add_argument("words", nargs="+")
    sub.add_parser("show").add_argument("name", nargs="+")
    a = ap.parse_args(argv)
    rows = themes()
    if a.cmd == "list":
        rows = [t for t in rows if a.group in (None, t["group"])]
        print(markdown(rows) if a.md else "\n".join(map(line, rows)) + f"\n{len(rows)} themes")
        return 0
    if a.cmd == "show":
        key = norm(" ".join(a.name).lstrip("/"))
        hits = [t for t in rows if key in (norm(t["slug"]), norm(t["name"]), norm(t["hi"]) or None)]
        if hits:
            print("\n\n".join(map(card, hits)))
            return 0
        near = find(a.name, rows)
        print(f"no theme is named {' '.join(a.name)!r}" + ("; closest:\n" + "\n".join(map(line, near[:8])) if near else ""), file=sys.stderr)
        return 1
    hits = find(a.words, rows)
    print("\n".join(map(line, hits[:25])) or "no theme matches; try fewer or English words")
    if len(hits) > 25:
        print(f"... {len(hits) - 25} more; add a word")
    return 0 if hits else 1


if __name__ == "__main__":
    sys.exit(main())
