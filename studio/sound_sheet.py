#!/usr/bin/env python3
"""A film's sound plan: check that every sound is chosen, then build it (skills/film-crew/references/sound.md).

    python3 studio/sound_sheet.py check sound.csv --cuts cuts.csv --fps 24 [--graphic]
    python3 studio/sound_sheet.py build sound.csv --cuts cuts.csv --fps 24 --out mix/ [--graphic] [--scratch]
    python3 studio/sound_sheet.py listen sound.csv --cuts cuts.csv --fps 24

sound.csv, one row per sound: id,shot,frame,end,role,thing,source,cause,pan,dist,space
  role    hero (the one sound of the shot) | action | detail | bed (ambience, frame to end) | score (whoosh, riser,
          sting: not from the world) | silence (frame to end: everything stops, the music too)
  frame   where the sound LANDS (its hit), in film frames; for bed and silence, where the range starts
  thing   what makes the sound (door, anklet). One thing keeps one source for the whole film.
  source  file:sfx/x.mp3 (relative to the sheet) | want:words for earshot | sound:earshot id | code:name in sfx.py
  cause   what in the picture makes it, or what an off-screen sound tells the viewer
  pan     -1 left .. 1 right    dist  near | mid | far    space  see studio/sfx.py (one per shot)
--graphic: a film with no place (type, charts): beds are optional. --scratch: allow code sounds for real things.
build writes bg.wav, fx.wav, score.wav and sfx.wav (their sum), 48 kHz, all from 0:00, and report.json with where each
hit really landed. Roles are set against each other and the
whole peaks at -3 dBFS: set it under the voice in the mix. The checker reads the plan and the
numbers; it does not hear. listen plays each sound once to earshot's listening model and says what it takes it for: a
machine's opinion that finds wrong files, not a judgement of quality. It needs the listen venv (studio/setup_env.sh,
about 2.2 GB with its model). Exit 0 = pass, 1 = problems, 2 = bad input.
"""
import argparse
import csv
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402

import cut_sheet  # noqa: E402
import sfx  # noqa: E402

NEED = ["id", "shot", "frame", "end", "role", "thing", "source", "cause", "pan", "dist", "space"]
LEVEL = {"hero": -14.0, "action": -20.0, "detail": -27.0, "score": -20.0, "bed": -36.0}  # dB to each other: loudest 50 ms, bed RMS
RANGES = ("bed", "silence")
KINDS = ("file", "want", "sound", "code")
APART_S = 0.12   # two different events closer than this blur into one
SR = sfx.SR


def number(text, whole=False):
    v = float((text or "").strip() or "nan")
    if not math.isfinite(v) or (whole and v != int(v)):
        raise ValueError
    return int(v) if whole else v


def parse(rows, cuts):
    """(clean rows, problems). A row that cannot be read is left out of the later checks."""
    probs, good, ids = [], [], set()
    for i, r in enumerate(rows, 1):
        r = {k: (r.get(k) or "").strip() for k in NEED}
        rid = r["id"] or f"row {i}"
        bad = []
        if not r["id"] or rid in ids:
            bad.append("needs its own id")
        ids.add(rid)
        if r["shot"] not in cuts:
            bad.append(f"shot {r['shot'] or '(empty)'} is not in the cut sheet")
        if r["role"] not in LEVEL and r["role"] != "silence":
            bad.append(f"role must be one of {', '.join(LEVEL)}, silence")
        try:
            r["frame"] = number(r["frame"], True)
            r["end"] = number(r["end"], True) if r["role"] in RANGES else None
            r["pan"] = number(r["pan"] or "0")
            if not -1 <= r["pan"] <= 1:
                raise ValueError
        except ValueError:
            bad.append("frame (and end for bed and silence) must be whole numbers, pan -1 to 1")
        if r["role"] != "silence":
            kind, _, what = r["source"].partition(":")
            if kind not in KINDS or not what.strip():
                bad.append("source is file:, want:, sound: or code: and a name")
            elif kind == "code" and what.strip() not in sfx.SOUNDS:
                bad.append(f"no code sound '{what.strip()}'")
            if not r["thing"]:
                bad.append("name the thing that sounds")
            r["dist"], r["space"] = r["dist"] or "near", r["space"] or ("dry" if r["role"] == "score" else "")
            if r["dist"] not in sfx.DIST or r["space"] not in sfx.SPACES:
                bad.append(f"dist: {', '.join(sfx.DIST)}; space: {', '.join(sfx.SPACES)}")
        if not r["cause"] or cut_sheet.vague(r["cause"]):
            bad.append("cause is empty or a default: say what in the picture makes it, or what it tells the viewer")
        r["id"] = rid
        probs += [f"{rid}: {b}" for b in bad]
        if not bad:
            good.append(r)
    return good, probs


def check(rows, cut_rows, fps, graphic=False, scratch=False):
    cuts = {c["shot"].strip(): (int(c["start"]), int(c["end"])) for c in cut_rows}
    total = max(b for _, b in cuts.values())
    rows, probs = parse(rows, cuts)
    hits = sorted((r for r in rows if r["role"] not in RANGES), key=lambda r: r["frame"])
    beds, quiet = [r for r in rows if r["role"] == "bed"], [r for r in rows if r["role"] == "silence"]
    for r in beds + quiet:
        if not 0 <= r["frame"] < r["end"] <= total:
            probs.append(f"{r['id']}: range {r['frame']}-{r['end']} is outside the film (0-{total}) or empty")
    for r in hits:
        a, b = cuts[r["shot"]]
        if not a <= r["frame"] < b and not (r["role"] == "score" and r["frame"] == b and b < total):
            probs.append(f"{r['id']}: lands on {r['frame']}, outside {r['shot']} ({a}-{b})")
        if any(q["frame"] <= r["frame"] < q["end"] for q in quiet):
            probs.append(f"{r['id']}: lands inside a silence")
    source = {}
    for r in hits + beds:
        if r["source"].startswith("code:") and r["role"] != "score" and not (graphic or scratch):
            probs.append(f"{r['id']}: a code sound for a real thing; use a recording or earshot words")
        first = source.setdefault(r["thing"].lower(), r)
        if first["source"] != r["source"]:
            probs.append(f"{r['id']}: '{r['thing']}' had another source in {first['id']}; one thing, one sound")
    shots = list(cuts)
    for s in shots:
        mine = [r for r in hits if r["shot"] == s]
        if len({r["cause"].lower() for r in mine if r["role"] == "hero"}) > 1:
            probs.append(f"{s}: two hero sounds; choose one")
        spaces = {r["space"] for r in rows if r["role"] not in ("score", "silence") and
                  (r["shot"] == s if r["role"] != "bed" else r["frame"] < cuts[s][1] and r["end"] > cuts[s][0])}
        if len(spaces) > 1:
            probs.append(f"{s}: sounds from different spaces ({', '.join(sorted(spaces))}); one shot, one place")
    heroes = {(r["shot"], r["cause"].lower()) for r in hits if r["role"] == "hero"}
    if len(heroes) > max(1, math.ceil(len(shots) / 3)):
        probs.append(f"{len(heroes)} hero sounds in {len(shots)} shots: when all are loud, none is (limit a third)")
    moments, before = 0, None   # layers within APART_S of the one before are the same moment
    for r in hits:
        if r["role"] == "score":
            moments += before is None or (r["frame"] - before) / fps >= APART_S - 1e-9
            before = r["frame"]
    if moments > max(1, len(shots) // 4):
        probs.append(f"{moments} whoosh, riser or sting moments in {len(shots)} shots (limit a quarter)")
    for a, b in zip(hits, hits[1:]):
        if a["cause"].lower() != b["cause"].lower() and (b["frame"] - a["frame"]) / fps < APART_S - 1e-9:
            probs.append(f"{a['id']} and {b['id']}: two events within {APART_S} s; move one or drop one")
    if not graphic:
        need = np.full(total, 2)
        for r in beds:
            need[max(r["frame"], 0):r["end"]] -= 1
        for r in quiet:
            need[max(r["frame"], 0):r["end"]] = 0
        for s, (a, b) in cuts.items():
            if (need[a:b] > 0).any():
                probs.append(f"{s}: fewer than 2 ambience beds and no silence at frame {a + int((need[a:b] > 0).argmax())}")
    want = 2 if total / fps >= 30 else 1
    if len(quiet) < want:
        probs.append(f"{len(quiet)} silence(s), the film needs {want}")
    if len(shots) >= 8 and not any(len({r["shot"] for r in hits if r["thing"].lower() == t and r["role"] != "score"}) >= 3
                                   for t in source):
        probs.append("no sound returns in 3 shots: choose the sound motif")
    for c in cut_rows:
        s, hear = c["shot"].strip(), (c.get("hear") or "").strip().lower()
        a, b = cuts[s]
        there = {r["thing"].lower() for r in hits if r["shot"] == s} | \
                {r["thing"].lower() for r in beds if r["frame"] < b and r["end"] > a} | \
                ({"silence"} if any(q["frame"] < b and q["end"] > a for q in quiet) else set())
        if hear and hear not in there and hear not in ("voice", "music"):
            probs.append(f"{s}: the cut sheet says hear '{hear}', the sound sheet has {', '.join(sorted(there)) or 'nothing'}")
    return probs


def one_cue(r, take, folder, i, engine, length=0.0):
    """Render a row's own sound, dry, at full level."""
    kind, _, what = (p.strip() for p in r["source"].partition(":"))
    cue = {"t": 0, "gain": 0, "seed": take, {"code": "sfx"}.get(kind, kind): str(folder / what) if kind == "file" else what}
    if length and kind in ("want", "sound"):
        cue["len"] = min(length, 20)
    return sfx.render_cue(cue, i, engine)


def listener():
    own = Path(os.environ.get("AIFILM_CACHE", Path.home() / ".cache/aifilm")) / "venvs/earshot-listen/bin/earshot"
    return str(own) if own.exists() else None


def listen(rows, folder, engine="auto", tool=None):
    """[(thing, verdict, what the model takes it for)], one per thing. verdict: strong, plausible, weak or no match."""
    tool = tool or listener()
    if not tool:
        raise SystemExit("the listening model is not installed: bash studio/setup_env.sh")
    heard = {}
    with tempfile.TemporaryDirectory() as tmp:
        for i, r in enumerate(rows):
            if r["role"] in ("silence", "score") or r["thing"].lower() in heard:
                continue
            x, _ = one_cue(r, 1, folder, i, engine, 6 if r["role"] == "bed" else 0)
            wav = Path(tmp) / f"{i}.wav"
            sfx.write(wav, x[:20 * SR] * 0.8)
            p = subprocess.run([tool, "match", "--json", str(wav), r["thing"]], capture_output=True, text=True, timeout=900)
            try:
                res = json.loads(p.stdout)
                heard[r["thing"].lower()] = (r["thing"], res["verdict"], [c["term"] for c in res["closest_vocab"][:2]])
            except (ValueError, KeyError, TypeError):
                raise SystemExit(f"earshot could not judge {r['thing']}: {(p.stderr or p.stdout).strip()[-300:]}") from None
    return list(heard.values())


def loudest(x, win=0.05):
    w = max(1, int(win * SR))
    p = np.concatenate([[0.0], np.cumsum((x ** 2).mean(axis=1))])
    if len(p) <= w:
        return math.sqrt(p[-1] / w)
    return math.sqrt(max(float((p[w:] - p[:-w]).max()), 0) / w)


def loop_to(x, n):
    """Repeat an ambience to n samples with an equal-power crossfade, so no seam is heard as a pulse."""
    if len(x) >= n:
        return x[:n].copy()
    f = min(SR, len(x) // 3)
    if f < 2:
        raise SystemExit("this ambience is too short to loop")
    up = np.sqrt(np.linspace(0, 1, f))[:, None]
    out = x.copy()
    while len(out) < n:
        out = np.concatenate([out[:-f], out[-f:] * up[::-1] + x[:f] * up, x[f:]])
    return out[:n]


def build(rows, cut_rows, fps, folder, engine="auto"):
    """(stems, report rows). Every hit is levelled by loudness, placed in its scene and landed on its frame."""
    cuts = {c["shot"].strip(): (int(c["start"]), int(c["end"])) for c in cut_rows}
    total = max(b for _, b in cuts.values())
    rows, probs = parse(rows, cuts)
    if probs:
        raise SystemExit("\n".join(probs))
    n = int(round(total / fps * SR))
    stems = {k: np.zeros((n, 2)) for k in ("bg", "fx", "score")}
    report, takes = [], {}
    for i, r in enumerate(rows):
        if r["role"] == "silence":
            continue
        bed = r["role"] == "bed"
        at = int(round(r["frame"] / fps * SR))
        length = int(round((r["end"] - r["frame"]) / fps * SR)) if bed else 0
        # one thing, one source: repeats differ only by the take (seed), like the same shoe on the same floor
        takes[r["thing"].lower()] = take = takes.get(r["thing"].lower(), 0) + 1
        x, info = one_cue(r, take, folder, i, engine, length / SR if bed else 0)
        if bed:
            x = loop_to(x, length)
            now = math.sqrt(float((x ** 2).mean()))
            fade = min(int(0.4 * SR), length // 3)
            if fade:
                x[:fade] *= np.linspace(0, 1, fade)[:, None]
                x[-fade:] *= np.linspace(1, 0, fade)[:, None]
        else:
            now = loudest(x)
        x = x * 10 ** (LEVEL[r["role"]] / 20) / (now or 1.0)
        lead = 0 if bed else int(round(sfx.landing(x) * SR))
        x = sfx.treat(x, r["pan"], r["dist"], r["space"])
        if bed:
            x = x[:length]
        else:
            late = sfx.landing(x) - lead / SR   # measured after the room and the distance filter
        start = at - lead
        cut = max(0, -start)
        part = x[cut:max(cut, n - start)]
        stems["bg" if bed else "score" if r["role"] == "score" else "fx"][start + cut:start + cut + len(part)] += part
        report.append({"id": r["id"], "role": r["role"], "thing": r["thing"], "frame": r["frame"], "from": info,
                       **({} if bed else {"starts_s": round(start / SR, 3), "lands_s": round(at / SR + late, 3),
                                          "off_ms": round(late * 1000, 1)})})
    quiet = [(r["frame"] / fps, r["end"] / fps) for r in rows if r["role"] == "silence"]
    gate, ramp = np.ones(n), int(0.06 * SR)
    for a, b in quiet:
        a, b = int(a * SR), min(int(b * SR), n)
        gate[a:b] = 0
        lo = max(0, a - ramp)
        gate[lo:a] = np.minimum(gate[lo:a], np.linspace(1, 0, a - lo))
        hi = min(n, b + ramp // 6)
        gate[b:hi] = np.minimum(gate[b:hi], np.linspace(0, 1, hi - b))
    for k in stems:
        stems[k] *= gate[:, None]
    peak = np.abs(sum(stems.values())).max()
    gain = 0.7 / peak if peak else 1.0   # one gain for all: roles keep their distance and the stems sum to sfx.wav
    for k in stems:
        stems[k] *= gain
    return stems, {"fps": fps, "silences_s": [[round(a, 3), round(b, 3)] for a, b in quiet], "sounds": report}


def read(path, need):
    try:
        with open(path, encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            missing = [k for k in need if k not in (reader.fieldnames or [])]
            rows = list(reader)
    except (OSError, UnicodeDecodeError, csv.Error) as e:
        raise ValueError(f"cannot read {path}: {e}") from None
    if missing or not rows:
        raise ValueError(f"{path}: " + (f"missing column(s): {', '.join(missing)}" if missing else "no rows"))
    return rows


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["check", "listen", "build"])
    ap.add_argument("sheet", type=Path)
    ap.add_argument("--cuts", required=True, type=Path)
    ap.add_argument("--fps", required=True, type=float)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--graphic", action="store_true")
    ap.add_argument("--scratch", action="store_true")
    ap.add_argument("--engine", choices=["auto", "code", "earshot"], default="auto")
    a = ap.parse_args(argv)
    if not (math.isfinite(a.fps) and a.fps > 0) or (a.cmd == "build" and not a.out):
        ap.error("--fps must be above 0, and build needs --out")
    try:
        cut_rows, rows = read(a.cuts, cut_sheet.NEED), read(a.sheet, NEED)
        frames = max(int(c["end"]) for c in cut_rows)
    except (ValueError, TypeError) as e:
        print(e, file=sys.stderr)
        return 2
    broken = cut_sheet.check(cut_rows, frames)
    if broken:
        print("fix the cut sheet first:\n" + "\n".join(broken), file=sys.stderr)
        return 2
    probs = check(rows, cut_rows, a.fps, a.graphic, a.scratch)
    if probs:
        print("\n".join(probs))
        return 1
    if a.cmd == "check":
        print(f"ok: {len(rows)} sounds over {len(cut_rows)} shots")
        return 0
    if a.cmd == "listen":
        heard = listen(parse(rows, {c["shot"].strip() for c in cut_rows})[0], a.sheet.resolve().parent, a.engine)
        for thing, verdict, like in heard:
            print(f"{verdict:10s} {thing}  (sounds most like: {', '.join(like)})")
        wrong = [t for t, v, _ in heard if v not in ("strong", "plausible")]
        print("replace or check by ear: " + ", ".join(wrong) if wrong else "ok: every sound is recognised")
        return 1 if wrong else 0
    stems, report = build(rows, cut_rows, a.fps, a.sheet.resolve().parent, a.engine)
    for name, x in {**stems, "sfx": sum(stems.values())}.items():
        sfx.write(a.out / f"{name}.wav", x)
    (a.out / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    off = [s for s in report["sounds"] if abs(s.get("off_ms", 0)) > 1000 / a.fps]
    print(f"{a.out}: {len(report['sounds'])} sounds; " +
          ("late or early: " + ", ".join(f"{s['id']} {s['off_ms']} ms" for s in off) if off else "every hit within 1 frame"))
    return 1 if off else 0


if __name__ == "__main__":
    sys.exit(main())
