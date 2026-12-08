#!/usr/bin/env python3
"""Long-form 3D documentary helpers (the `3d-documentary` skill). Pure Python, no Blender needed.

    python3 studio/longdoc.py words <minutes> [--wps 2.3]        word budget for a runtime
    python3 studio/longdoc.py budget <budget.json> [--night-hours 8]   render budget -> BUDGET.md table

budget.json: {"fps": 24, "chapters": [{"id": "ch00", "seconds": 45, "spf": 6.2}, ...]}
(spf = measured seconds per frame from the approval stills, never a guess).

`monotone_cubic(keys)` is the camera curve (Fritsch-Carlson): it passes through every storyboard key
and never overshoots between them, so a long move cannot push the subject out of frame. Blender
scripts import it: `from longdoc import monotone_cubic`.
"""
import argparse
import json
import math
import sys


def monotone_cubic(keys):
    """keys: [(t, value), ...] with strictly increasing t. Returns f(t), clamped to the end keys."""
    if len(keys) < 2:
        raise ValueError("need at least 2 keys")
    xs = [float(k[0]) for k in keys]
    ys = [float(k[1]) for k in keys]
    if any(b <= a for a, b in zip(xs, xs[1:])):
        raise ValueError("key times must strictly increase")
    n = len(xs)
    h = [xs[i + 1] - xs[i] for i in range(n - 1)]
    d = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]
    m = [0.0] * n
    m[0], m[-1] = d[0], d[-1]
    for i in range(1, n - 1):
        m[i] = 0.0 if d[i - 1] * d[i] <= 0 else (d[i - 1] + d[i]) / 2
    for i in range(n - 1):
        if d[i] == 0:
            m[i] = m[i + 1] = 0.0
            continue
        a, b = m[i] / d[i], m[i + 1] / d[i]
        s = a * a + b * b
        if s > 9:
            tau = 3 / math.sqrt(s)
            m[i], m[i + 1] = tau * a * d[i], tau * b * d[i]

    def f(t):
        if t <= xs[0]:
            return ys[0]
        if t >= xs[-1]:
            return ys[-1]
        i = max(j for j in range(n - 1) if xs[j] <= t)
        u = (t - xs[i]) / h[i]
        h00 = (1 + 2 * u) * (1 - u) ** 2
        h10 = u * (1 - u) ** 2
        h01 = u * u * (3 - 2 * u)
        h11 = u * u * (u - 1)
        return h00 * ys[i] + h10 * h[i] * m[i] + h01 * ys[i + 1] + h11 * h[i] * m[i + 1]

    return f


def word_budget(minutes, wps):
    return int(round(minutes * 60 * wps))


def render_budget(spec, night_hours=8.0):
    fps = spec.get("fps", 24)
    rows, total_frames, total_s = [], 0, 0.0
    for ch in spec["chapters"]:
        if ch.get("spf") is None:
            raise ValueError(f"{ch['id']}: spf missing (measure it on the approval stills)")
        frames = int(math.ceil(ch["seconds"] * fps))
        secs = frames * ch["spf"]
        rows.append((ch["id"], frames, ch["spf"], secs / 3600))
        total_frames += frames
        total_s += secs
    hours = total_s / 3600
    return {"fps": fps, "rows": rows, "frames": total_frames, "hours": hours,
            "nights": hours / night_hours if night_hours else None}


def budget_md(b, night_hours):
    out = [f"| Chapter | Frames @{b['fps']} fps | s/frame | Hours |", "| --- | --- | --- | --- |"]
    for cid, frames, spf, hrs in b["rows"]:
        out.append(f"| {cid} | {frames} | {spf:g} | {hrs:.1f} |")
    out.append(f"| **Total** | **{b['frames']}** | | **{b['hours']:.1f}** |")
    out.append(f"\nAt {night_hours:g} h a night: **{b['nights']:.1f} nights**.")
    return "\n".join(out)


def main(argv=None):
    p = argparse.ArgumentParser(prog="longdoc")
    sub = p.add_subparsers(dest="cmd", required=True)
    w = sub.add_parser("words")
    w.add_argument("minutes", type=float)
    w.add_argument("--wps", type=float, default=2.3,
                   help="spoken words per second; measure it on the chosen voice (writer cap 2.5)")
    bp = sub.add_parser("budget")
    bp.add_argument("spec")
    bp.add_argument("--night-hours", type=float, default=8.0)
    a = p.parse_args(argv)
    try:
        if a.cmd == "words":
            print(word_budget(a.minutes, a.wps))
        else:
            with open(a.spec, encoding="utf-8") as fh:
                b = render_budget(json.load(fh), a.night_hours)
            print(budget_md(b, a.night_hours))
    except (ValueError, KeyError, OSError, json.JSONDecodeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
