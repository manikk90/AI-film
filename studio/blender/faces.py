#!/usr/bin/env python3
"""Face PNGs for the stickman kit (Pillow, normal Python, no bpy).

    python3 studio/blender/faces.py <project>/assets/faces --set base
    python3 studio/blender/faces.py <project>/assets/faces --set muzzle --muzzle-colour "#d9a066"
    python3 studio/blender/faces.py <project>/assets/faces --set mine --tilak "#d62f1f" --eye-style ring

Writes <out>/<set>/<expr>.png for 8 expressions: smile talk laugh shock smirk grin neutral cheer.
1024 x 1024, transparent, black strokes, big cute eyes. The face plane in kit.py is wrapped on the front of the head,
so the face lives in the middle of the square: eyes near y=0.46, mouth near y=0.66.
Sets are options, not film data. Built-in names: base, muzzle (tan muzzle under the eyes), tilak (forehead mark).
A project makes its own set by passing options (muzzle colour, tilak colour, eye style, blush).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

EXPRESSIONS = ("smile", "talk", "laugh", "shock", "smirk", "grin", "neutral", "cheer")
SET_PRESETS = {
    "base": {},
    "muzzle": {"muzzle": "#d8a76a"},
    "tilak": {"tilak": "#d4301f"},
}
INK = (12, 12, 14, 255)
SS = 2  # supersampling


def _rgba(c, a=255):
    if c is None:
        return None
    if isinstance(c, str):
        c = c.lstrip("#")
        return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) + (a,)
    return tuple(c) + (a,) if len(c) == 3 else tuple(c)


def draw_face(expr, size=1024, muzzle=None, tilak=None, eye_style="dot", blush="#ff8f9c"):
    """Return a Pillow RGBA image of one expression. muzzle/tilak/blush: hex colour or None."""
    from PIL import Image, ImageDraw
    if expr not in EXPRESSIONS:
        raise ValueError(f"unknown expression {expr!r}; valid: {', '.join(EXPRESSIONS)}")
    n = size * SS
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    U = n / 1024.0

    def P(x, y):
        return (x * U, y * U)

    def ell(cx, cy, rx, ry, fill=None, outline=None, w=0):
        d.ellipse([(cx - rx) * U, (cy - ry) * U, (cx + rx) * U, (cy + ry) * U], fill=fill, outline=outline,
                  width=int(w * U))

    def arc(cx, cy, rx, ry, a0, a1, w):
        d.arc([(cx - rx) * U, (cy - ry) * U, (cx + rx) * U, (cy + ry) * U], a0, a1, fill=INK, width=int(w * U))
        # round caps
        import math
        for a in (a0, a1):
            x = cx + rx * math.cos(math.radians(a))
            y = cy + ry * math.sin(math.radians(a))
            ell(x, y, w / 2, w / 2, fill=INK)

    def bez(p0, p1, p2, w):
        pts = []
        for k in range(41):
            t = k / 40
            pts.append(P((1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * p1[0] + t * t * p2[0],
                         (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * p1[1] + t * t * p2[1]))
        d.line(pts, fill=INK, width=int(w * U), joint="curve")
        for q in (p0, p2):
            ell(q[0], q[1], w / 2, w / 2, fill=INK)

    EX = (352, 672)
    EY = 470
    mz, tk, bl = _rgba(muzzle), _rgba(tilak), _rgba(blush, 150)

    if mz:  # muzzle drawn first, under everything
        ell(512, 640, 190, 150, fill=mz)
        ell(512, 590, 120, 80, fill=mz)
    if tk:  # tilak: red drop on the forehead with two soft side strokes
        ell(512, 205, 22, 62, fill=tk)
        d.line([P(458, 170), P(466, 250)], fill=(250, 240, 220, 255), width=int(10 * U))
        d.line([P(566, 170), P(558, 250)], fill=(250, 240, 220, 255), width=int(10 * U))
    if bl and expr in ("smile", "laugh", "grin", "cheer"):
        ell(262, 565, 52, 30, fill=bl)
        ell(762, 565, 52, 30, fill=bl)

    closed = expr in ("laugh", "cheer")
    for i, ex in enumerate(EX):
        if closed:  # happy ^ ^ arcs
            arc(ex, EY + 20, 62, 52, 200, 340, 22)
        elif expr == "shock":
            ell(ex, EY, 78, 92, fill=(255, 255, 255, 255), outline=INK, w=14)
            ell(ex, EY, 22, 26, fill=INK)
        elif eye_style == "ring":
            ell(ex, EY, 66, 84, fill=(255, 255, 255, 255), outline=INK, w=16)
            ell(ex + (6 if i == 0 else -6), EY + 6, 36, 48, fill=INK)
            ell(ex + 14, EY - 14, 11, 11, fill=(255, 255, 255, 255))
        else:  # big glossy dot eyes
            ell(ex, EY, 56, 76, fill=INK)
            ell(ex + 18, EY - 28, 18, 18, fill=(255, 255, 255, 255))
            ell(ex - 14, EY + 26, 8, 8, fill=(255, 255, 255, 255))
        if expr == "smirk" and i == 1:  # one raised brow
            d.line([P(ex - 60, EY - 120), P(ex + 50, EY - 150)], fill=INK, width=int(18 * U))
        if expr == "shock":
            d.line([P(ex - 60, EY - 135), P(ex + 60, EY - 135)], fill=INK, width=int(16 * U))
    cx, my = 512, 668
    red = (205, 70, 85, 255)
    white = (255, 255, 255, 255)
    if expr == "neutral":
        d.line([P(462, my + 18), P(562, my + 18)], fill=INK, width=int(18 * U))
        ell(462, my + 18, 9, 9, fill=INK)
        ell(562, my + 18, 9, 9, fill=INK)
    elif expr == "smile":
        bez((cx - 120, my - 20), (cx, my + 90), (cx + 120, my - 20), 22)
    elif expr == "talk":
        ell(cx, my + 24, 62, 52, fill=INK)
        ell(cx, my + 48, 38, 22, fill=red)
    elif expr == "laugh":
        d.pieslice([(cx - 120) * U, (my - 70) * U, (cx + 120) * U, (my + 130) * U], 0, 180, fill=INK)
        d.pieslice([(cx - 70) * U, (my + 20) * U, (cx + 70) * U, (my + 130) * U], 0, 180, fill=red)
    elif expr == "shock":
        ell(cx, my + 40, 40, 56, fill=INK)
        ell(cx, my + 66, 24, 20, fill=red)
    elif expr == "smirk":
        bez((cx - 90, my + 30), (cx + 20, my + 40), (cx + 110, my - 25), 22)
    elif expr == "grin":
        d.pieslice([(cx - 150) * U, (my - 90) * U, (cx + 150) * U, (my + 90) * U], 0, 180, fill=white, outline=INK,
                   width=int(16 * U))
        d.line([P(cx, my), P(cx, my + 86)], fill=INK, width=int(8 * U))
        d.line([P(cx - 150, my), P(cx + 150, my)], fill=INK, width=int(14 * U))
    elif expr == "cheer":
        d.pieslice([(cx - 130) * U, (my - 80) * U, (cx + 130) * U, (my + 150) * U], 0, 180, fill=INK)
        ell(cx, my + 100, 62, 34, fill=red)
    out = img.resize((size, size), Image.LANCZOS)
    return out


def generate(out_dir, face_set="base", **opts):
    """Write the 8 PNGs to <out_dir>/<face_set>/. Options override the named preset. Returns the list of paths."""
    base = dict(SET_PRESETS.get(face_set, {}))
    base.update({k: v for k, v in opts.items() if v is not None})
    folder = Path(out_dir) / face_set
    folder.mkdir(parents=True, exist_ok=True)
    paths = []
    for e in EXPRESSIONS:
        p = folder / f"{e}.png"
        draw_face(e, **base).save(p)
        paths.append(p)
    return paths


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("out", help="faces folder, normally <project>/assets/faces")
    ap.add_argument("--set", default="base", dest="face_set")
    ap.add_argument("--muzzle-colour", dest="muzzle")
    ap.add_argument("--tilak", help="tilak colour (hex)")
    ap.add_argument("--eye-style", choices=("dot", "ring"))
    ap.add_argument("--blush")
    a = ap.parse_args(argv)
    try:
        import PIL  # noqa: F401
    except ImportError:
        sys.exit("Pillow is required for faces: pip install pillow")
    paths = generate(a.out, a.face_set, muzzle=a.muzzle, tilak=a.tilak, eye_style=a.eye_style, blush=a.blush)
    print(f"{len(paths)} faces -> {Path(a.out) / a.face_set}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
