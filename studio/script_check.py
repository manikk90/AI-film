#!/usr/bin/env python3
"""Script checks: topic lock, human script box, dialogue lock, ElevenLabs box, AI script (studio/SCRIPT_FORMAT.md).

    python3 studio/script_check.py topic TOPIC_LOCK.md
    python3 studio/script_check.py human STORY_vN.md [--topic TOPIC_LOCK.md] [--seconds N]
    python3 studio/script_check.py lock STORY_vN.md            # prints dialogue-lock.md
    python3 studio/script_check.py vo VO_SCRIPT.md --lock dialogue-lock.md
    python3 studio/script_check.py ai AI_SCRIPT.md [--lock dialogue-lock.md]

Exit 0 = pass, 1 = problems (one per line), 2 = bad input. Standard library only.
"""
import argparse
import pathlib
import re
import sys

TOPIC_SECTIONS = ["Topic", "Angle", "Core question", "Answer", "Story spine", "Locked facts",
                  "Must explain", "Viewer starts knowing", "Out of scope"]
PLACEHOLDER = re.compile(r"\b(ASK|TBD|TODO|FIXME)\b|^\s*(\?+|\.\.\.|…|-)\s*$")
# Owner's banned openers/fillers (CREATIVE_DIRECTION.md §4 Words, writer.md)
BANNED_PHRASES = ["kya aap jaante hain", "kya aap jante hain", "क्या आप जानते हैं", "ye kahani hai ek aise",
                  "यह कहानी है एक ऐसे", "ये कहानी है एक ऐसे", "socho zara", "सोचो ज़रा", "in a world where",
                  "lekin kahani yahin khatam nahi hui", "लेकिन कहानी यहीं ख़त्म नहीं हुई", "लेकिन कहानी यहीं खत्म नहीं हुई",
                  "aur phir jo hua", "और फिर जो हुआ", "little did they know", "duniya hil gayi", "दुनिया हिल गई",
                  "aaj hum baat karenge", "आज हम बात करेंगे"]
VAGUE = ["beautiful", "stunning", "epic", "cinematic", "majestic", "gorgeous", "amazing", "awesome", "nice",
         "magical", "mysterious-looking", "various", "random", "generic", "typical", "normal", "simple",
         "some kind of", "something like", "etc", "and so on"]
VAGUE_RE = re.compile(r"(?<![\w-])(" + "|".join(re.escape(v) for v in VAGUE) + r")(?![\w-])", re.I)
HEX = re.compile(r"#[0-9a-fA-F]{6}\b")
KELVIN = re.compile(r"\b\d{4,5}\s?K\b")
REQ = {
    "CHAR": ["role", "age", "gender", "height_build", "face", "skin", "hair", "costume", "accessories", "marks",
             "posture_gesture", "voice", "personality", "never", "descriptor"],
    "LOC": ["place_era", "layout", "architecture_materials", "set_dressing", "time_weather", "light_sources",
            "palette", "sound", "never", "descriptor"],
    "PROP": ["what", "size_material_colour", "owner", "never", "descriptor"],
    "SH": ["line", "vo", "time", "beat", "refs", "shot_size", "lens", "camera", "composition", "blocking", "action",
           "expression_gesture", "lighting", "colour", "fx", "on_screen_text", "sfx", "music", "transition",
           "continuity", "specificity", "prompt"],
}
GLOBAL_REQ = ["aspect", "style", "era", "palette", "negative"]
NEED_HEX = {"CHAR": ["skin", "costume"], "LOC": ["palette"]}
MIN_WORDS = {"descriptor": 25, "composition": 8, "blocking": 6, "lighting": 8, "camera": 3, "action": 4, "layout": 8}
NO_VAGUE = {"descriptor", "face", "costume", "hair", "layout", "architecture_materials", "set_dressing",
            "composition", "blocking", "lighting", "action", "expression_gesture", "prompt", "light_sources"}


class Bad(Exception):
    pass


def read(path):
    p = pathlib.Path(path)
    if not p.is_file():
        raise Bad(f"missing file {path}")
    return p.read_text(encoding="utf-8")


def sections(text):
    """{heading title: body} for '## ' headings, fenced code kept inside its section."""
    out, cur, buf, fence = {}, None, [], False
    for line in text.splitlines():
        if line.strip().startswith("```"):
            fence = not fence
        if not fence and line.startswith("## "):
            if cur is not None:
                out[cur] = "\n".join(buf).strip()
            cur, buf = line[3:].strip(), []
        elif cur is not None:
            buf.append(line)
    if cur is not None:
        out[cur] = "\n".join(buf).strip()
    return out


def boxes(text):
    """Every ```text fenced block: [(start line no, [lines])]."""
    res, cur, start = [], None, 0
    for i, line in enumerate(text.splitlines(), 1):
        s = line.strip()
        if cur is None and s.startswith("```"):
            if s[3:].strip().lower() == "text":
                cur, start = [], i
            else:
                cur, start = False, i          # some other fence: skip its body
        elif cur is not None and s.startswith("```"):
            if cur is not False:
                res.append((start, cur))
            cur = None
        elif cur not in (None, False):
            cur.append(line)
    if cur not in (None, False):
        raise Bad(f"unclosed ```text box at line {start}")
    return res


def norm(s):
    return " ".join(s.replace("​", "").split())


def spoken(lines):
    return [norm(x) for x in lines if norm(x)]


def the_box(text, heading, what):
    """The single ```text box that must sit under `## heading`."""
    bx = boxes(text)
    if len(bx) != 1:
        raise Bad(f"{what}: need exactly one ```text box, found {len(bx)}")
    sec = sections(text)
    if heading not in sec or "```text" not in sec[heading]:
        raise Bad(f"{what}: the ```text box must sit under '## {heading}'")
    lines = spoken(bx[0][1])
    if not lines:
        raise Bad(f"{what}: the box is empty")
    return lines


# ---------- topic ----------
def check_topic(text):
    probs = []
    sec = sections(text)
    for s in TOPIC_SECTIONS:
        if s not in sec:
            probs.append(f"topic: missing section '## {s}'")
        elif not sec[s].strip():
            probs.append(f"topic: '## {s}' is empty")
    for i, line in enumerate(text.splitlines(), 1):
        if PLACEHOLDER.search(line) and line.strip():
            probs.append(f"topic: line {i} still open: {line.strip()[:60]}")
    fiction = re.match(r"\s*None\. Pure fiction\b", sec.get("Locked facts", ""))   # said outright, never by silence
    if "Locked facts" in sec and sec["Locked facts"] and not fiction and not re.search(r"\bF\d+\b", sec["Locked facts"]):
        probs.append("topic: '## Locked facts' names no fact ID (F1, F2 …) from FACTS.md")
    return probs


def must_explain_terms(text):
    body = sections(text).get("Must explain", "")
    terms = []
    for line in body.splitlines():
        line = line.strip().lstrip("-*").strip()
        if "|" in line and not set(line) <= set("|-: "):
            t = line.strip("|").split("|")[0].strip()
            if t and t.lower() not in ("term", "शब्द"):
                terms.append(t)
    return terms


# ---------- human script ----------
def check_human(text, topic_text=None, seconds=None):
    probs = []
    lines = the_box(text, "Script", "human script")
    for k, ln in enumerate(lines, 1):
        tag = f"script L{k}"
        if re.match(r"^(\||#|-\s|\*|•|L\d+\s*[:.|)])", ln):
            probs.append(f"{tag}: not a spoken line (table, heading, bullet or numbering inside the box): {ln[:50]}")
        if re.search(r"\[[^\]]+\]", ln):
            probs.append(f"{tag}: audio tag inside the human box (tags go in 05-vo/VO_SCRIPT.md): {ln[:50]}")
        if re.search(r"^\(.*\)$|\((pause|music|beat|silence|sfx|cut)[^)]*\)", ln, re.I):
            probs.append(f"{tag}: stage direction inside the box (move it to '## Line notes'): {ln[:50]}")
        if "—" in ln:
            probs.append(f"{tag}: em dash (owner voice rule)")
        low = ln.lower()
        for ph in BANNED_PHRASES:
            if ph in low:
                probs.append(f"{tag}: banned phrase '{ph}'")
    for s in ("Logline", "Story in 5 lines", "Line notes", "Facts used"):
        if s not in sections(text):
            probs.append(f"human script: missing section '## {s}'")
    if topic_text is not None:
        probs += check_topic(topic_text)
        box = " ".join(lines).lower()
        for t in must_explain_terms(topic_text):
            if t.lower() not in box:
                probs.append(f"human script: 'Must explain' term '{t}' never appears in the box")
    if seconds:
        words = sum(len(ln.split()) for ln in lines)
        rate = words / seconds
        if rate > 2.5:
            probs.append(f"human script: {words} words in {seconds:g} s = {rate:.2f} w/s, over 2.5 (cut beats, not words)")
    return probs


def lock_text(text):
    lines = the_box(text, "Script", "human script")
    return "\n".join(f"L{k}: {ln}" for k, ln in enumerate(lines, 1)) + "\n"


def read_lock(text):
    lock = {}
    for line in text.splitlines():
        m = re.match(r"^\s*L(\d+)\s*[:.]\s*(.+?)\s*$", line)
        if m:
            lock[int(m.group(1))] = norm(m.group(2))
    if not lock:
        raise Bad("lock: no 'L1: …' lines found")
    return lock


# ---------- ElevenLabs ----------
def check_vo(text, lock):
    probs = []
    lines = the_box(text, "ElevenLabs", "VO script")
    clean = [norm(re.sub(r"\[[^\]]*\]", " ", ln)) for ln in lines]
    clean = [c for c in clean if c]
    if len(clean) != len(lock):
        probs.append(f"VO: {len(clean)} spoken lines in the box, the lock has {len(lock)}")
    for k in sorted(lock):
        if k - 1 < len(clean) and clean[k - 1] != lock[k]:
            probs.append(f"VO L{k}: words differ from the lock (tags only; a word change goes back to G1): "
                         f"'{clean[k - 1][:40]}' vs '{lock[k][:40]}'")
    for s in ("Voice", "Pronunciation"):
        if s not in sections(text):
            probs.append(f"VO: missing section '## {s}'")
    return probs


# ---------- AI script ----------
def parse_entities(text):
    """{id: {key: value}} from '### ID · name' headings and '- key: value' lines; plus the Global block."""
    ents, glob, cur, in_global = {}, {}, None, False
    for line in text.splitlines():
        h = re.match(r"^###\s+((CHAR|LOC|PROP)_\d+|SH_\d+)\b", line)
        if h:
            cur, in_global = h.group(1), False
            if cur in ents:
                raise Bad(f"AI script: {cur} defined twice")
            ents[cur] = {}
            continue
        if line.startswith("## "):
            cur, in_global = None, line[3:].strip().lower() == "global"
            continue
        if line.startswith("### "):
            cur = None
            continue
        m = re.match(r"^\s*-\s*([a-z_]+)\s*:\s*(.*?)\s*$", line)
        if m:
            if cur:
                ents[cur][m.group(1)] = m.group(2)
            elif in_global:
                glob[m.group(1)] = m.group(2)
    return glob, ents


def kind(eid):
    return eid.split("_")[0]


def check_ai(text, lock=None):
    probs = []
    glob, ents = parse_entities(text)
    for k in GLOBAL_REQ:
        if not glob.get(k):
            probs.append(f"Global: missing '{k}'")
    if glob.get("palette") and not HEX.search(glob["palette"]):
        probs.append("Global palette: no hex colour")
    shots = sorted(e for e in ents if kind(e) == "SH")
    if not shots:
        probs.append("AI script: no SH_ shots")
    for eid, f in ents.items():
        kd = kind(eid)
        for key in REQ[kd]:
            v = f.get(key, "")
            if not v:
                probs.append(f"{eid}: missing '{key}'")
                continue
            if PLACEHOLDER.search(v):
                probs.append(f"{eid}.{key}: still open ({v[:40]})")
            if key in NO_VAGUE:
                for m in VAGUE_RE.finditer(v):
                    probs.append(f"{eid}.{key}: vague word '{m.group(1)}' (write the material, colour, number)")
            need = 12 if (kd == "PROP" and key == "descriptor") else MIN_WORDS.get(key, 0)
            if len(v.split()) < need:
                probs.append(f"{eid}.{key}: {len(v.split())} words, need {need}+")
        for key in NEED_HEX.get(kd, []):
            if f.get(key) and not HEX.search(f[key]):
                probs.append(f"{eid}.{key}: no hex colour")
        if kd == "LOC" and f.get("light_sources") and not KELVIN.search(f["light_sources"]):
            probs.append(f"{eid}.light_sources: no colour temperature in K")
    prev_end = None
    covered = set()
    for sid in shots:
        f = ents[sid]
        refs = set(re.findall(r"\b(?:CHAR|LOC|PROP)_\d+\b", f.get("refs", "")))
        for r in sorted(refs):
            if r not in ents:
                probs.append(f"{sid}: ref {r} is not defined")
        mentioned = set()
        for key, v in f.items():
            if key != "refs":
                mentioned |= set(re.findall(r"\b(?:CHAR|LOC|PROP)_\d+\b", v))
        for r in sorted(mentioned - refs):
            probs.append(f"{sid}: {r} is mentioned but not in refs (an entity outside refs is not in the frame)")
        if not any(kind(r) == "LOC" for r in refs) and f.get("refs"):
            probs.append(f"{sid}: refs name no LOC_ (every frame is somewhere)")
        prompt = norm(f.get("prompt", ""))
        for r in sorted(refs):
            d = norm(ents.get(r, {}).get("descriptor", ""))
            if d and d not in prompt:
                probs.append(f"{sid}.prompt: the {r} descriptor is not repeated word for word")
        if f.get("lens") and not re.search(r"\d+\s?mm", f["lens"]):
            probs.append(f"{sid}.lens: no focal length in mm")
        if f.get("specificity") and f["specificity"].count("|") < 4:
            probs.append(f"{sid}.specificity: need 5 answers separated by '|'")
        t = re.match(r"^\s*(\d+(?:\.\d+)?)\s*[-–]\s*(\d+(?:\.\d+)?)\s*$", f.get("time", ""))
        if f.get("time") and not t:
            probs.append(f"{sid}.time: write it as 'start-end' in seconds")
        elif t:
            a, b = float(t.group(1)), float(t.group(2))
            if b <= a:
                probs.append(f"{sid}.time: end is not after start")
            if prev_end is not None and a < prev_end - 0.05:
                probs.append(f"{sid}.time: starts at {a} before the previous shot ends ({prev_end})")
            prev_end = b
        ln = f.get("line", "").strip()
        if lock is not None and ln and ln.lower() != "none":
            m = re.match(r"^L(\d+)$", ln)
            if not m or int(m.group(1)) not in lock:
                probs.append(f"{sid}.line: '{ln}' is not a line in the lock")
            else:
                covered.add(int(m.group(1)))
                vo = norm(f.get("vo", "").strip().strip('"“”'))
                if vo and vo not in lock[int(m.group(1))]:
                    probs.append(f"{sid}.vo: not the locked words of {ln}")
    if lock is not None:
        for k in sorted(set(lock) - covered):
            probs.append(f"lock L{k}: no shot carries this line")
    return probs


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("what", choices=["topic", "human", "lock", "vo", "ai"])
    ap.add_argument("file")
    ap.add_argument("--topic")
    ap.add_argument("--lock")
    ap.add_argument("--seconds", type=float)
    a = ap.parse_args(argv)
    try:
        text = read(a.file)
        if a.what == "lock":
            sys.stdout.write(lock_text(text))
            return 0
        lock = read_lock(read(a.lock)) if a.lock else None
        if a.what == "topic":
            probs = check_topic(text)
        elif a.what == "human":
            probs = check_human(text, read(a.topic) if a.topic else None, a.seconds)
        elif a.what == "vo":
            if lock is None:
                raise Bad("vo needs --lock dialogue-lock.md")
            probs = check_vo(text, lock)
        else:
            probs = check_ai(text, lock)
    except Bad as e:
        print(f"script_check: {e}", file=sys.stderr)
        return 2
    for p in probs:
        print(p)
    print(f"{a.what}: {'PASS' if not probs else f'{len(probs)} problem(s)'}")
    return 1 if probs else 0


if __name__ == "__main__":
    sys.exit(main())
