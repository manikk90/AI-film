#!/usr/bin/env python3
"""Slop audit: measure the AI-slop tells a machine can see (studio/CREATIVE_DIRECTION.md §7).

    python3 studio/slop_audit.py <frames-dir | image... | video> [--fps 4] [--json out.json]

Frames (a folder or images, in name order) are treated as one shot each.
A video is sampled at --fps, cut into shots by frame difference, and the
middle frame of each shot is audited; shot lengths and push-in drift are
measured too. Scores 0/1/2 per measured item. Exit 0 = no measured item at 0,
1 = at least one fails, 2 = bad input. The by-eye items stay with the AI Director.
Needs numpy + Pillow (+ ffmpeg for video).
"""
import argparse
import json
import pathlib
import subprocess
import sys

import numpy as np
from PIL import Image, ImageFilter

IMG_EXT = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}
LONG = 192             # analysis size: long side in px, aspect kept
CUT_DIFF = 0.12        # mean abs grey diff (0-1) between samples = a cut
DUP_DIFF = 6 / 255     # same threshold as style_distinct.py
CENTRE_R = 0.08        # subject centroid within 8 % of the frame centre = centred
SYM_DIFF = 0.035       # mirror diff below this = mirror-symmetric frame
FLAT_SPREAD = 0.35     # p90-p10 luminance below this = flat values (fails notan)
OVERLAY_R = 0.15       # shared fine-texture correlation between shots above this = one overlay on all
SAME_FRAMING = 0.92    # cosine of 6x6 saliency layouts above this = the same framing again
VIGNETTE = 0.72        # corner/centre luminance below this = vignette


def dims(w, h):
    return (LONG, max(8, round(LONG * h / w))) if w >= h else (max(8, round(LONG * w / h)), LONG)


def load(img, size=None):
    im = img.convert("RGB")
    im = im.resize(size or dims(*im.size), Image.BILINEAR)
    return np.asarray(im, dtype=np.float32) / 255.0


def grey(a):
    return a @ np.array([0.299, 0.587, 0.114], dtype=np.float32)


def saliency(g):
    """Value contrast against the frame's mean, plus edges: where the eye lands."""
    gy, gx = np.gradient(g)
    s = np.abs(g - np.median(g)) + 2.0 * np.hypot(gx, gy)
    s = s - np.percentile(s, 70)
    return np.clip(s, 0, None)


def grid(s, rows=6, cols=6):
    H, W = s.shape
    g = s[: H - H % rows, : W - W % cols].reshape(rows, H // rows, cols, W // cols).mean(axis=(1, 3)).ravel()
    n = np.linalg.norm(g)
    return g / n if n else g


def highpass(g):
    blur = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5)),
                      dtype=np.float32) / 255.0
    return g - blur


def frame_stats(a):
    g = grey(a)
    H, W = g.shape
    s = saliency(g)
    tot = s.sum() or 1.0
    ys, xs = np.mgrid[0:H, 0:W]
    cx, cy = (s * xs).sum() / tot / W, (s * ys).sum() / tot / H
    off = float(np.hypot((cx - 0.5) * W / max(W, H), (cy - 0.5) * H / max(W, H)))
    sym = float(np.abs(g - g[:, ::-1]).mean())
    p10, p90 = np.percentile(g, [10, 90])
    k = max(2, min(H, W) // 6)
    c = g[H // 3: 2 * H // 3, W // 3: 2 * W // 3].mean()
    corners = np.mean([g[:k, :k].mean(), g[:k, -k:].mean(), g[-k:, :k].mean(), g[-k:, -k:].mean()])
    return {"off_centre": round(off, 3), "sym": round(sym, 4), "spread": round(float(p90 - p10), 3),
            "vignette": round(float(corners / (c or 1e-6)), 3)}


def overlay_corr(frames):
    """Median correlation of fine texture between shots, over flat areas only.
    Different shots share no fine texture unless one grain/paper/brush overlay sits on all of them."""
    res = []
    for a in frames:
        g = grey(a)
        hp = highpass(g)
        gy, gx = np.gradient(np.asarray(Image.fromarray((g * 255).astype(np.uint8)).filter(
            ImageFilter.GaussianBlur(3)), dtype=np.float32) / 255.0)
        res.append((hp, np.hypot(gx, gy) < 0.01))
    cs = []
    for i in range(len(res)):
        for j in range(i + 1, len(res)):
            (a, ma), (b, mb) = res[i], res[j]
            if a.shape != b.shape:
                continue
            m = ma & mb
            if m.sum() < 200:
                continue
            x, y = a[m] - a[m].mean(), b[m] - b[m].mean()
            d = np.sqrt((x * x).sum() * (y * y).sum())
            if d > 0:
                cs.append(float((x * y).sum() / d))
    return round(float(np.median(cs)), 3) if cs else 0.0


def best_zoom(a, b):
    """Scale (1.00-1.20) at which a centre crop of a best matches b: >1 means the camera pushed in."""
    ga, gb = grey(a), grey(b)
    H, W = ga.shape
    best, err = 1.0, np.abs(ga - gb).mean()
    for z in np.arange(1.02, 1.21, 0.02):
        cw, ch = int(W / z), int(H / z)
        x0, y0 = (W - cw) // 2, (H - ch) // 2
        crop = Image.fromarray((ga[y0:y0 + ch, x0:x0 + cw] * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
        e = np.abs(np.asarray(crop, dtype=np.float32) / 255.0 - gb).mean()
        if e < err - 0.002:
            best, err = float(z), e
    return round(best, 2)


def video_samples(path, fps):
    pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                         "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    try:
        W, H = dims(*[int(v) for v in pr.stdout.strip().split(",")[:2]])
    except ValueError:
        raise SystemExit(f"slop_audit: cannot read video size of {path}")
    proc = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vf", f"fps={fps},scale={W}:{H}",
                           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    if proc.returncode != 0:
        raise SystemExit(f"slop_audit: ffmpeg failed: {proc.stderr.decode()[-300:]}")
    raw = np.frombuffer(proc.stdout, dtype=np.uint8)
    n = raw.size // (W * H * 3)
    return raw[: n * W * H * 3].reshape(n, H, W, 3).astype(np.float32) / 255.0


def shots_from_video(path, fps):
    fr = video_samples(path, fps)
    if len(fr) == 0:
        raise SystemExit("slop_audit: no frames decoded")
    cuts = [0] + [i for i in range(1, len(fr)) if np.abs(grey(fr[i]) - grey(fr[i - 1])).mean() > CUT_DIFF] + [len(fr)]
    shots = []
    for s, e in zip(cuts, cuts[1:]):
        if e <= s:
            continue
        shots.append({"start": round(s / fps, 2), "dur": round((e - s) / fps, 2), "frame": fr[(s + e - 1) // 2],
                      "zoom": best_zoom(fr[s], fr[e - 1]) if e - s >= 2 else 1.0})
    return shots


def score(ok_ratio, good, fair):
    """2 if ratio <= good, 1 if <= fair, else 0 (lower ratio = less slop)."""
    return 2 if ok_ratio <= good else (1 if ok_ratio <= fair else 0)


def audit(shots):
    n = len(shots)
    st = [frame_stats(s["frame"]) for s in shots]
    for s, d in zip(shots, st):
        s.update(d)
    items = {}
    centred = sum(d["off_centre"] < CENTRE_R for d in st) / n
    symmetric = sum(d["sym"] < SYM_DIFF for d in st) / n
    items["6 subject placement varied"] = {"value": f"{centred:.0%} centred, {symmetric:.0%} mirror-symmetric",
                                         "score": min(score(centred, 0.25, 0.5), score(symmetric, 0.15, 0.3))}
    same = [float(grid(saliency(grey(a["frame"]))) @ grid(saliency(grey(b["frame"])))) for a, b in zip(shots, shots[1:])]
    run, worst = 1, 1
    for c in same:
        run = run + 1 if c > SAME_FRAMING else 1
        worst = max(worst, run)
    items["7 framing varies shot to shot"] = {
        "value": f"longest run of same-layout shots {worst}",
        "score": 2 if worst <= 2 else (1 if worst == 3 else 0)}
    flat = sum(d["spread"] < FLAT_SPREAD for d in st) / n
    items["5 notan (value proxy)"] = {"value": f"{flat:.0%} flat-value frames", "score": score(flat, 0.1, 0.3)}
    dups = [(i, j) for i in range(n) for j in range(i + 1, n)
            if np.abs(shots[i]["frame"] - shots[j]["frame"]).mean() < DUP_DIFF]
    items["16 no filler repeats"] = {"value": f"{len(dups)} near-duplicate pairs {dups[:5]}",
                                     "score": 2 if not dups else (1 if len(dups) == 1 else 0)}
    oc = overlay_corr([s["frame"] for s in shots]) if n > 1 else 0.0
    vig = sum(d["vignette"] < VIGNETTE for d in st) / n
    items["12 no global overlay"] = {"value": f"shared fine texture r={oc}, {vig:.0%} vignetted",
                                     "score": min(2 if oc < OVERLAY_R else (1 if oc < 2 * OVERLAY_R else 0),
                                                  score(vig, 0.3, 0.6))}
    if all("zoom" in s for s in shots):
        drift = sum(s["zoom"] > 1.0 for s in shots) / n
        items["14 camera drift <= 30 %"] = {"value": f"{drift:.0%} shots push in", "score": score(drift, 0.3, 0.5)}
        d = np.array([s["dur"] for s in shots])
        cv = float(d.std() / d.mean()) if n > 1 else 0.0
        items["15 shot-length rhythm"] = {"value": f"{n} shots, mean {d.mean():.1f}s, CV {cv:.2f}",
                                          "score": 2 if cv >= 0.35 else (1 if cv >= 0.2 else 0)}
    return items


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("inputs", nargs="+", type=pathlib.Path)
    ap.add_argument("--fps", type=float, default=4.0)
    ap.add_argument("--json", type=pathlib.Path)
    a = ap.parse_args(argv)
    paths = []
    for p in a.inputs:
        if p.is_dir():
            paths += sorted(q for q in p.iterdir() if q.suffix.lower() in IMG_EXT)
        elif p.exists():
            paths.append(p)
        else:
            print(f"slop_audit: missing {p}", file=sys.stderr)
            return 2
    if not paths:
        print("slop_audit: no frames", file=sys.stderr)
        return 2
    if len(paths) == 1 and paths[0].suffix.lower() not in IMG_EXT:
        shots = shots_from_video(paths[0], a.fps)
    else:
        shots = [{"name": p.name, "frame": load(Image.open(p))} for p in paths]
    items = audit(shots)
    for k, v in items.items():
        print(f"{v['score']}  {k:38s} {v['value']}")
    total = sum(v["score"] for v in items.values())
    print(f"measured {total}/{2 * len(items)}; the by-eye items of CREATIVE_DIRECTION.md §7 are scored by the Director")
    if a.json:
        rows = [{k: v for k, v in s.items() if k != "frame"} for s in shots]
        a.json.write_text(json.dumps({"items": items, "shots": rows}, indent=1))
    return 1 if any(v["score"] == 0 for v in items.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
