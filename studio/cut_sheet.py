#!/usr/bin/env python3
"""Check a film's cut sheet: frame ranges and match cuts (skills/film-crew/SKILL.md).

    python3 studio/cut_sheet.py cuts.csv --fps 24 --seconds 15 [--size 1080x1920]
    python3 studio/cut_sheet.py cuts.csv --frames 360

Ranges are half-open, [start, end): the end frame belongs to the next shot. A match cut gives the shape's centre and
diameter on both sides (x and diameter as fractions of the width, y of the height). This reads the plan only; it does
not look at rendered frames. Exit 0 = pass, 1 = problems (one per line), 2 = bad input. Standard library only.
"""
import argparse
import csv
import math
import sys

NEED = ["shot", "start", "end", "cut_reason"]
OUT, IN = ["out_x", "out_y", "out_d"], ["in_x", "in_y", "in_d"]
LIMIT_PX, LIMIT_AT = 5.0, 1080  # 5 px at 1080 wide, scaled with the width


def shape(row, keys):
    """The three fractions, None when all are empty. ValueError when incomplete, not a number or outside 0-1."""
    raw = [(row.get(k) or "").strip() for k in keys]
    if not any(raw):
        return None
    if not all(raw):
        raise ValueError(f"{', '.join(keys)}: fill all three or none")
    try:
        vals = [float(v) for v in raw]
    except ValueError:
        raise ValueError(f"{', '.join(keys)}: not a number") from None
    if not all(0 <= v <= 1 for v in vals) or vals[2] == 0:
        raise ValueError(f"{', '.join(keys)}: write fractions of the frame, 0 to 1, diameter above 0")
    return vals


def check(rows, total, size=(1080, 1920)):
    w, h = size
    limit = LIMIT_PX * w / LIMIT_AT
    probs, seen, at, prev = [], set(), 0, None
    if not rows:
        return ["no shots"]
    for i, row in enumerate(rows, 1):
        sid = (row.get("shot") or "").strip() or f"row {i}"
        if sid == f"row {i}":
            probs.append(f"{sid}: no shot ID")
        if sid in seen:
            probs.append(f"{sid}: shot ID used twice")
        seen.add(sid)
        if not (row.get("cut_reason") or "").strip():
            probs.append(f"{sid}: no cut reason")
        try:
            a, b = int((row.get("start") or "").strip()), int((row.get("end") or "").strip())
        except ValueError:
            probs.append(f"{sid}: start and end must be whole frame numbers")
            at = None
        else:
            if b <= a:
                probs.append(f"{sid}: end {b} is not after start {a}")
            if at is not None and a != at:
                probs.append(f"{sid}: starts at {a}, expected {at} ({'gap' if a > at else 'overlap'} of {abs(a - at)})")
            at = b
        sides = []
        for keys in (IN, OUT):
            try:
                sides.append(shape(row, keys))
            except ValueError as e:
                probs.append(f"{sid}: {e}")
                sides.append("bad")
        came, went = sides
        if "bad" not in (came, prev and prev[1]):
            if prev and prev[1] and came:
                (x1, y1, d1), (x2, y2, d2) = prev[1], came
                off, grow = math.hypot((x2 - x1) * w, (y2 - y1) * h), abs(d2 - d1) * w
                if off > limit + 1e-6:
                    probs.append(f"{prev[0]} -> {sid}: match centre is {off:.1f} px off (limit {limit:.1f})")
                if grow > limit + 1e-6:
                    probs.append(f"{prev[0]} -> {sid}: match diameter differs by {grow:.1f} px (limit {limit:.1f})")
            elif came or (prev and prev[1]):
                probs.append(f"{prev[0] if prev else 'start'} -> {sid}: match cut has only one side")
        prev = (sid, went)
    if prev[1]:
        probs.append(f"{prev[0]}: match cut out of the last shot has no next shot")
    if at is not None and at != total:
        probs.append(f"last shot ends at {at}, the film has {total} frames")
    return probs


def size_arg(text):
    try:
        w, h = (int(v) for v in text.lower().split("x"))
    except ValueError:
        w = h = 0
    if w <= 0 or h <= 0:
        raise argparse.ArgumentTypeError("write it as WIDTHxHEIGHT, for example 1080x1920")
    return w, h


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sheet")
    ap.add_argument("--frames", type=int, help="total frames of the film")
    ap.add_argument("--seconds", type=float, help="runtime; needs --fps")
    ap.add_argument("--fps", type=float)
    ap.add_argument("--size", type=size_arg, default=(1080, 1920))
    a = ap.parse_args(argv)
    if a.frames is not None and a.seconds is None:
        total = a.frames
    elif a.frames is None and a.seconds is not None and a.fps:
        if not (math.isfinite(a.seconds) and math.isfinite(a.fps)):
            ap.error("--seconds and --fps must be finite")
        total = round(a.seconds * a.fps)
    else:
        ap.error("give --frames, or --seconds with --fps")
    if total <= 0:
        ap.error("the film needs at least one frame")
    try:
        with open(a.sheet, encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            missing = [k for k in NEED if k not in (reader.fieldnames or [])]
            rows = list(reader)
    except (OSError, UnicodeDecodeError, csv.Error) as e:
        print(f"cannot read {a.sheet}: {e}", file=sys.stderr)
        return 2
    if missing:
        print(f"{a.sheet}: missing column(s): {', '.join(missing)}", file=sys.stderr)
        return 2
    probs = check(rows, total, a.size)
    print("\n".join(probs) or f"ok: {len(rows)} shots, {total} frames")
    return 1 if probs else 0


if __name__ == "__main__":
    sys.exit(main())
