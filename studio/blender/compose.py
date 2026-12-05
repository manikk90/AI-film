#!/usr/bin/env python3
"""Compose rendered frames into the final vertical video (Pillow + numpy, streamed to ffmpeg; no bpy).

    python3 studio/blender/compose.py --frames <dir> --cuts cuts.json --overlays overlays.json \
        --audio voice.wav --out out/<slug>.mp4

- Grade: soft bloom on highlights, saturation +12%, light vignette.
- Whip on every cut (alternating L/R): last 5 frames of the old shot accelerate sideways with horizontal motion blur
  and ~4% punch-in; first 6 frames of the new shot slide in and ease out.
- Text: stat overlays only (no captions), from JSON. y must be 300-700 (1080x1920 pixels).
- Audio: voice muxed with loudnorm I=-14. H.264 High yuv420p CRF 18 +faststart, 1080x1920, 30 fps.

cuts.json:     {"fps": 30, "cuts": [first frame index of each new shot, ...]}  (or a bare list)
overlays.json: [{"text": "92%", "start": 1.0, "end": 2.5, "y": 480, "progress": [{"label": "A", "value": 0.7}]}]
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np

W, H, FPS = 1080, 1920, 30
Y_MIN, Y_MAX = 300, 700
WHIP_OUT, WHIP_IN = 5, 6
FONT_DIR = Path(__file__).resolve().parent.parent / "fonts"


class ComposeError(ValueError):
    pass


def load_cuts(src, n_frames=None):
    data = json.loads(Path(src).read_text(encoding="utf-8")) if not isinstance(src, (dict, list)) else src
    fps = FPS
    if isinstance(data, dict):
        fps = int(data.get("fps", FPS))
        data = data.get("cuts", [])
    return validate_cuts(data, n_frames), fps


def validate_cuts(cuts, n_frames=None):
    if not isinstance(cuts, list):
        raise ComposeError("cuts must be a list of frame numbers")
    out = []
    for i, c in enumerate(cuts):
        if isinstance(c, bool) or not isinstance(c, int) or c < 1:
            raise ComposeError(f"cut {i}: frame must be an integer >= 1, got {c!r}")
        out.append(c)
    if out != sorted(set(out)):
        raise ComposeError("cuts must be strictly increasing, no duplicates")
    for a, b in zip(out, out[1:]):
        if b - a < WHIP_OUT + WHIP_IN:
            raise ComposeError(f"cuts {a} and {b} are closer than {WHIP_OUT + WHIP_IN} frames; whips would overlap")
    if n_frames is not None and out and out[-1] > n_frames:
        raise ComposeError(f"cut {out[-1]} is beyond the last frame {n_frames}")
    return out


def validate_overlays(items, duration=None):
    if not isinstance(items, list):
        raise ComposeError("overlays must be a list")
    problems = []
    for i, o in enumerate(items):
        if not isinstance(o, dict):
            problems.append(f"overlay {i}: not an object")
            continue
        unknown = set(o) - {"text", "start", "end", "y", "progress", "size"}
        if unknown:
            problems.append(f"overlay {i}: unknown keys {sorted(unknown)}")
        for k in ("text", "start", "end", "y"):
            if k not in o:
                problems.append(f"overlay {i}: missing {k!r}")
        if problems and problems[-1].startswith(f"overlay {i}: missing"):
            continue
        if not isinstance(o["text"], str) or not o["text"].strip():
            problems.append(f"overlay {i}: text must be a non-empty string")
        if not all(isinstance(o[k], (int, float)) for k in ("start", "end", "y")):
            problems.append(f"overlay {i}: start/end/y must be numbers")
            continue
        if o["end"] <= o["start"] or o["start"] < 0:
            problems.append(f"overlay {i}: need 0 <= start < end")
        if duration is not None and o["end"] > duration + 0.05:
            problems.append(f"overlay {i}: end {o['end']} is after the video ends ({duration:.2f}s)")
        if not Y_MIN <= o["y"] <= Y_MAX:
            problems.append(f"overlay {i}: y={o['y']} outside {Y_MIN}-{Y_MAX}")
        for j, p in enumerate(o.get("progress", []) or []):
            v = p.get("value") if isinstance(p, dict) else None
            if not isinstance(v, (int, float)) or not 0 <= v <= 1:
                problems.append(f"overlay {i} progress {j}: value must be 0..1")
    if problems:
        raise ComposeError("; ".join(problems))
    return items


def whip_params(frame, cuts):
    """Return (kind, progress 0..1, direction +1/-1) for a frame, or None. direction alternates per cut."""
    for n, c in enumerate(cuts):
        d = 1 if n % 2 == 0 else -1
        if c - WHIP_OUT <= frame < c:
            return "out", (frame - (c - WHIP_OUT) + 1) / WHIP_OUT, d
        if c <= frame < c + WHIP_IN:
            return "in", (frame - c) / WHIP_IN, d
    return None


def _shift(a, dx):
    dx = int(round(dx))
    if dx == 0:
        return a
    out = np.empty_like(a)
    if dx > 0:
        out[:, dx:] = a[:, :-dx]
        out[:, :dx] = a[:, :1]
    else:
        out[:, :dx] = a[:, -dx:]
        out[:, dx:] = a[:, -1:]
    return out


def apply_whip(arr, kind, p, d):
    """arr: float32 HxWx3. Slide + horizontal motion blur (+ punch-in on the outgoing side)."""
    if kind == "out":
        e = p * p                      # accelerate
        off = d * e * W * 0.42
        zoom = 1 + 0.04 * p
        blur = int(6 + 70 * e)
    else:
        e = (1 - p) ** 3               # ease out
        off = -d * e * W * 0.42
        zoom = 1.0
        blur = int(4 + 70 * e)
    if zoom > 1:
        from PIL import Image
        im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
        cw, ch = W / zoom, H / zoom
        l, t = (W - cw) / 2, (H - ch) / 2
        arr = np.asarray(im.resize((W, H), Image.BICUBIC, box=(l, t, l + cw, t + ch)), dtype=np.float32)
    base = _shift(arr, off)
    n = max(1, min(9, blur // 8 + 1))
    if n == 1:
        return base
    acc = np.zeros_like(base)
    for k in range(n):
        acc += _shift(base, (k / (n - 1) - 0.5) * blur * (1 if off >= 0 else -1))
    return acc / n


def make_grade():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    vig = 1 - 0.16 * np.clip(r - 0.55, 0, 1) ** 1.5
    return vig[..., None].astype(np.float32)


def grade(im, vig):
    from PIL import Image, ImageEnhance, ImageFilter
    a = np.asarray(im, dtype=np.float32)
    lum = a.mean(axis=2, keepdims=True)
    hi = np.clip((lum - 190) / 65, 0, 1) * a
    bloom = Image.fromarray(hi.astype(np.uint8)).filter(ImageFilter.GaussianBlur(18))
    a = np.clip(a + 0.35 * np.asarray(bloom, dtype=np.float32), 0, 255)
    im = ImageEnhance.Color(Image.fromarray(a.astype(np.uint8))).enhance(1.12)
    return Image.fromarray(np.clip(np.asarray(im, dtype=np.float32) * vig, 0, 255).astype(np.uint8))


def _font(size):
    from PIL import ImageFont
    for n in ("Bangers-Regular.ttf", "Inter-VF.ttf"):
        p = FONT_DIR / n
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def draw_overlay(im, o, t):
    from PIL import ImageDraw
    fade = min(1.0, (t - o["start"]) / 0.15, (o["end"] - t) / 0.15)
    fade = max(0.0, fade)
    layer = im.convert("RGBA")
    from PIL import Image
    ov = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    f = _font(int(o.get("size", 150)))
    a = int(255 * fade)
    d.text((W // 2, int(o["y"])), o["text"], font=f, fill=(255, 255, 255, a), anchor="mm", stroke_width=8,
           stroke_fill=(15, 15, 20, a))
    y = int(o["y"]) + 110
    lf = _font(48)
    for p in o.get("progress", []) or []:
        bw, bh, x0 = 760, 34, (W - 760) // 2
        d.rounded_rectangle([x0, y, x0 + bw, y + bh], 17, fill=(0, 0, 0, int(120 * fade)))
        grow = min(1.0, max(0.0, (t - o["start"]) / 0.6))
        if p["value"] > 0:
            d.rounded_rectangle([x0, y, x0 + max(bh, int(bw * p["value"] * grow)), y + bh], 17, fill=(255, 200, 40, a))
        if p.get("label"):
            d.text((x0, y - 8), str(p["label"]), font=lf, fill=(255, 255, 255, a), anchor="ls", stroke_width=4,
                   stroke_fill=(15, 15, 20, a))
        y += 100
    return Image.alpha_composite(layer, ov).convert("RGB")


def list_frames(folder):
    fr = sorted(p for p in Path(folder).iterdir() if p.suffix.lower() in (".png", ".jpg", ".jpeg"))
    if not fr:
        raise ComposeError(f"no frames in {folder}")
    return fr


def compose(frames, cuts, overlays, audio, out, fps=FPS, log=print):
    from PIL import Image
    frames = list_frames(frames) if not isinstance(frames, list) else frames
    n = len(frames)
    cuts = validate_cuts(cuts, n)
    dur = n / fps
    overlays = validate_overlays(overlays, dur)
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    vig = make_grade()
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(fps), "-i", "-"]
    if audio:
        cmd += ["-i", str(audio), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000", "-c:a", "aac", "-b:a", "256k",
                "-shortest"]
    cmd += ["-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p", "-crf", "18", "-r", str(fps),
            "-movflags", "+faststart", str(out)]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        for i, fp in enumerate(frames):
            fno = i + 1
            im = Image.open(fp).convert("RGB")
            if im.size != (W, H):
                im = im.resize((W, H), Image.LANCZOS)
            wp = whip_params(fno, cuts)
            if wp:
                arr = apply_whip(np.asarray(im, dtype=np.float32), *wp)
                im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
            im = grade(im, vig)
            t = i / fps
            for o in overlays:
                if o["start"] <= t < o["end"]:
                    im = draw_overlay(im, o, t)
            pr.stdin.write(im.tobytes())
        pr.stdin.close()
    except BrokenPipeError:
        pass
    if pr.wait() != 0:
        raise ComposeError("ffmpeg failed")
    log(f"composed {n} frames, {len(cuts)} whips, {len(overlays)} overlays -> {out}")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--frames", required=True)
    ap.add_argument("--cuts", required=True)
    ap.add_argument("--overlays")
    ap.add_argument("--audio")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    try:
        frames = list_frames(a.frames)
        cuts, fps = load_cuts(a.cuts, len(frames))
        ov = json.loads(Path(a.overlays).read_text(encoding="utf-8")) if a.overlays else []
        compose(frames, cuts, ov, a.audio, a.out, fps)
    except (ComposeError, OSError, json.JSONDecodeError) as e:
        print(f"compose: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
