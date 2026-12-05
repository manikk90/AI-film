#!/usr/bin/env python3
"""Place SFX under the voice and export the final MP4 (video copied, AAC 256k, loudnorm -14 LUFS). No bpy.

    python3 studio/blender/sfx_mix.py --video out/slug.mp4 --sfx-dir <project>/sfx --out out/slug_final.mp4 \
        [--events events.json] [--cuts cuts.json] [--landings landings.json] [--ticks ticks.json] [--ambience bed.wav]

events.json: [{"file": "whoosh.wav", "time": 1.2, "gain_db": 0}]   (file relative to --sfx-dir)
Rules (all optional): whoosh on every cut (cuts.json frames -> seconds), splash on every block landing
(landings.json: seconds list), tick on every counter step (ticks.json: seconds list).
SFX peaks sit SFX_BELOW_DB (12 dB) under the voice peak, plus the event's gain_db. A missing file is reported and skipped.
Ambience bed (optional) loops under everything with fades, at AMB_BELOW_DB under the voice peak.
Sounds are the owner's: generate them (see the blender-video skill list); nothing is synthesised here.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

SR = 48000
SFX_BELOW_DB = 12.0
AMB_BELOW_DB = 24.0
EXTS = (".wav", ".mp3", ".ogg", ".flac", ".m4a")
RULES = {"cut": "whoosh", "landing": "splash", "tick": "tick"}


class MixError(ValueError):
    pass


def find_sfx(sfx_dir, name):
    p = Path(name)
    if p.suffix and (Path(sfx_dir) / p).exists():
        return Path(sfx_dir) / p
    for e in EXTS:
        q = Path(sfx_dir) / (p.stem + e)
        if q.exists():
            return q
    return None


def place_events(events=(), cuts_s=(), landings=(), ticks=(), sfx_dir=".", rules=None):
    """Return (cues, missing). cue = {file (Path), time, gain_db, why}. Sorted by time."""
    rules = {**RULES, **(rules or {})}
    raw = []
    for i, e in enumerate(events):
        if not isinstance(e, dict) or "file" not in e or not isinstance(e.get("time"), (int, float)) or e["time"] < 0:
            raise MixError(f"event {i}: needs file and time >= 0")
        raw.append((e["file"], float(e["time"]), float(e.get("gain_db", 0.0)), "event"))
    for key, times in (("cut", cuts_s), ("landing", landings), ("tick", ticks)):
        for t in times:
            raw.append((rules[key], float(t), 0.0, key))
    cues, missing = [], []
    for f, t, g, why in raw:
        p = find_sfx(sfx_dir, f)
        if p is None:
            if f not in missing:
                missing.append(f)
            continue
        cues.append({"file": p, "time": t, "gain_db": g, "why": why})
    cues.sort(key=lambda c: c["time"])
    return cues, missing


def read_audio(path):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                       capture_output=True)
    if r.returncode != 0 or not r.stdout:
        raise MixError(f"cannot read audio from {path}")
    return np.frombuffer(r.stdout, dtype=np.float32).reshape(-1, 2).copy()


def peak(a):
    return float(np.abs(a).max()) if a.size else 0.0


def db(x):
    return 10 ** (x / 20)


def mix(voice, cues, ambience=None, ambience_gain=None):
    vp = peak(voice) or 0.5
    out = voice.copy()
    n = len(out)
    cache = {}
    for c in cues:
        s = cache.get(c["file"])
        if s is None:
            s = cache[c["file"]] = read_audio(c["file"])
        p = peak(s)
        if p == 0:
            continue
        g = vp * db(-SFX_BELOW_DB + c["gain_db"]) / p
        i = int(c["time"] * SR)
        if i >= n:
            continue
        seg = s[:n - i] * g
        out[i:i + len(seg)] += seg
    if ambience is not None and len(ambience):
        reps = int(np.ceil(n / len(ambience)))
        bed = np.tile(ambience, (reps, 1))[:n]
        fade = min(SR, n // 4)
        env = np.ones(n, dtype=np.float32)
        env[:fade] = np.linspace(0, 1, fade)
        env[-fade:] = np.linspace(1, 0, fade)
        p = peak(bed) or 1.0
        out += bed * env[:, None] * (vp * db(-AMB_BELOW_DB if ambience_gain is None else ambience_gain) / p)
    return out


def export(video, mixed, out):
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    pcm = np.clip(mixed, -1, 1).astype(np.float32).tobytes()
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(video), "-f", "f32le", "-ac", "2", "-ar", str(SR),
           "-i", "-", "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
           "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", "-shortest", str(out)]
    r = subprocess.run(cmd, input=pcm, capture_output=True)
    if r.returncode != 0:
        raise MixError("ffmpeg export failed: " + r.stderr.decode(errors="replace")[-300:])
    return out


def run(video, sfx_dir, out, events=(), cuts_s=(), landings=(), ticks=(), ambience=None, log=print):
    voice = read_audio(video)
    cues, missing = place_events(events, cuts_s, landings, ticks, sfx_dir)
    amb = read_audio(ambience) if ambience else None
    mixed = mix(voice, cues, amb)
    export(video, mixed, out)
    log(f"mixed {len(cues)} sfx cues" + (f"; MISSING files skipped: {', '.join(missing)}" if missing else "") + f" -> {out}")
    return cues, missing


def _load(p, default):
    return json.loads(Path(p).read_text(encoding="utf-8")) if p else default


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--video", required=True)
    ap.add_argument("--sfx-dir", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--events")
    ap.add_argument("--cuts")
    ap.add_argument("--landings")
    ap.add_argument("--ticks")
    ap.add_argument("--ambience")
    a = ap.parse_args(argv)
    try:
        cuts = _load(a.cuts, [])
        fps = 30
        if isinstance(cuts, dict):
            fps = cuts.get("fps", 30)
            cuts = cuts.get("cuts", [])
        cuts_s = [(c - 1) / fps for c in cuts]
        run(a.video, a.sfx_dir, a.out, _load(a.events, []), cuts_s, _load(a.landings, []), _load(a.ticks, []), a.ambience)
    except (MixError, OSError, json.JSONDecodeError) as e:
        print(f"sfx_mix: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
