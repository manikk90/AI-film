#!/usr/bin/env python3
"""Tighten a voice track: shorten every pause > 0.3 s to ~0.15 s, then speed up with atempo.

    python3 studio/vo_tighten.py voice.wav [--out voice_tight.wav] [--tempo 1.08] [--keep "28.4-29.0,40-41"]

--keep: windows in ORIGINAL seconds; a pause overlapping one is left untouched.
Never overwrites the input. Writes <out> and tighten_map.json (old->new time mapping) beside it; prints old/new length.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

PAUSE_MIN = 0.3
PAUSE_TO = 0.15
NOISE_DB = -35


def parse_keep(s):
    out = []
    for part in filter(None, (p.strip() for p in (s or "").split(","))):
        m = re.fullmatch(r"(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)", part)
        if not m or float(m.group(2)) <= float(m.group(1)):
            raise ValueError(f"bad --keep window {part!r}; use start-end seconds, e.g. 28.4-29.0")
        out.append((float(m.group(1)), float(m.group(2))))
    return out


def detect_pauses(path, noise_db=NOISE_DB, min_dur=PAUSE_MIN):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af",
                        f"silencedetect=noise={noise_db}dB:d={min_dur}", "-f", "null", "-"],
                       capture_output=True, text=True)
    starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", r.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    return [(max(s, 0.0), e) for s, e in zip(starts, ends)]


def plan(pauses, total, keep=(), tempo=1.08):
    """Return segments [{old:[a,b], new:[c,d]}] of audio kept (new times include tempo), and info lists."""
    cuts, kept = [], []
    for s, e in pauses:
        if e - s <= PAUSE_MIN:
            continue
        if any(s < kb and e > ka for ka, kb in keep):
            kept.append([s, e])
            continue
        trim = (e - s) - PAUSE_TO
        cuts.append((s + PAUSE_TO / 2, s + PAUSE_TO / 2 + trim))
    segs, pos, acc = [], 0.0, 0.0
    for a, b in cuts + [(total, total)]:
        if a > pos:
            segs.append({"old": [pos, a], "new": [acc / tempo, (acc + a - pos) / tempo]})
            acc += a - pos
        pos = b
    return segs, [list(c) for c in cuts], kept


def map_time(t, segs):
    """Old time -> new time. Times inside a removed span snap to the cut point."""
    for i, sg in enumerate(segs):
        a, b = sg["old"]
        if t <= b:
            if t >= a:
                return sg["new"][0] + (t - a) * (sg["new"][1] - sg["new"][0]) / (b - a)
            return segs[i - 1]["new"][1] if i else 0.0
    return segs[-1]["new"][1] if segs else 0.0


def tighten(src, out=None, tempo=1.08, keep=(), map_path=None):
    src = Path(src)
    out = Path(out) if out else src.with_name("voice_tight.wav")
    if out.resolve() == src.resolve():
        raise ValueError("refusing to overwrite the original; choose another --out")
    map_path = Path(map_path) if map_path else out.with_name("tighten_map.json")
    with tempfile.TemporaryDirectory() as td:
        pcm = Path(td) / "in.wav"
        subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(src), "-c:a", "pcm_s16le", str(pcm)],
                       check=True)
        with wave.open(str(pcm)) as w:
            sr, ch, sw = w.getframerate(), w.getnchannels(), w.getsampwidth()
            data = w.readframes(w.getnframes())
        total = len(data) / (sr * ch * sw)
        pauses = detect_pauses(pcm)
        segs, cuts, kept = plan(pauses, total, keep, tempo)
        fs = sr * ch * sw
        buf = b"".join(data[int(round(s["old"][0] * sr)) * ch * sw:int(round(s["old"][1] * sr)) * ch * sw] for s in segs)
        cut = Path(td) / "cut.wav"
        with wave.open(str(cut), "wb") as w:
            w.setnchannels(ch)
            w.setsampwidth(sw)
            w.setframerate(sr)
            w.writeframes(buf)
        out.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(cut), "-filter:a",
                        f"atempo={tempo}", str(out)], check=True)
    new_len = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(out)],
                                   capture_output=True, text=True).stdout.strip())
    for sg in segs:
        sg["new"] = [round(x, 4) for x in sg["new"]]
        sg["old"] = [round(x, 4) for x in sg["old"]]
    info = {"source": str(src), "output": str(out), "tempo": tempo, "old_len": round(total, 3), "new_len": round(new_len, 3),
            "segments": segs, "removed": [[round(a, 3), round(b, 3)] for a, b in cuts],
            "kept_pauses": [[round(a, 3), round(b, 3)] for a, b in kept],
            "keep_windows": [list(k) for k in keep]}
    map_path.write_text(json.dumps(info, indent=1), encoding="utf-8")
    return info


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("audio")
    ap.add_argument("--out")
    ap.add_argument("--tempo", type=float, default=1.08)
    ap.add_argument("--keep", default="")
    a = ap.parse_args(argv)
    try:
        info = tighten(a.audio, a.out, a.tempo, parse_keep(a.keep))
    except (ValueError, subprocess.CalledProcessError, FileNotFoundError) as e:
        print(f"vo_tighten: {e}", file=sys.stderr)
        return 2
    print(f"old {info['old_len']:.2f}s -> new {info['new_len']:.2f}s; {len(info['removed'])} pauses shortened, "
          f"{len(info['kept_pauses'])} kept; map {Path(info['output']).with_name('tighten_map.json')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
