#!/usr/bin/env python3
"""Blender video pipeline CLI (stickman kit). Orchestrates Blender (bpy) and system Python (Pillow/ffmpeg).

    python3 studio/blender_video.py check
    python3 studio/blender_video.py new <slug>
    python3 studio/blender_video.py validate <slug>
    python3 studio/blender_video.py faces <slug> [--set muzzle] [--muzzle-colour #hex] [--tilak #hex]
    python3 studio/blender_video.py lineup <slug> [--cast file]
    python3 studio/blender_video.py tighten <slug> [--keep "a-b,..."] [--tempo 1.08]
    python3 studio/blender_video.py align <slug>          # voice_tight.wav + script.txt -> words_final.json
    python3 studio/blender_video.py stills <slug>         # test stills + contact sheet from story.blend
    python3 studio/blender_video.py preview <slug> [--frame N]
    python3 studio/blender_video.py render <slug>         # blender -b story.blend -a  (frames/)
    python3 studio/blender_video.py compose <slug>
    python3 studio/blender_video.py mix <slug>
    python3 studio/blender_video.py pack-addon [--out file.zip]

Project folder: projects/<slug>/ with script.txt, voice.wav, story.blend, cuts.json, overlays.json, sfx/, assets/faces/.
Errors exit with code 2. Mutating commands hold the project lock.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "studio"))
sys.path.insert(0, str(ROOT / "studio" / "blender"))

from aifilm.core import ProductionError, project_lock, write_json  # noqa: E402

BLENDER = os.environ.get("BLENDER", "blender")
BDIR = ROOT / "studio" / "blender"
DIRS = ("assets/faces", "stills", "frames", "out", "sfx", "work")


def proj(slug):
    if not slug or "/" in slug or slug.startswith("."):
        raise ProductionError(f"bad slug {slug!r}")
    return ROOT / "projects" / slug


def need_project(slug):
    p = proj(slug)
    if not p.is_dir():
        raise ProductionError(f"project {slug} does not exist; run: blender_video.py new {slug}")
    return p


def run(cmd, **kw):
    r = subprocess.run([str(c) for c in cmd], **kw)
    if r.returncode != 0:
        raise ProductionError(f"command failed ({r.returncode}): {' '.join(str(c) for c in cmd[:4])} ...")
    return r


def blender_py(args_before, script, args_after=()):
    return [BLENDER, "-b", *args_before, "-P", script, "--", *args_after]


def cmd_check(a):
    def ver(cmd):
        try:
            return subprocess.run(cmd, capture_output=True, text=True, timeout=30).stdout.strip().splitlines()[0]
        except Exception:
            return None
    print("blender:", shutil.which(BLENDER), ver([BLENDER, "--version"]))
    print("ffmpeg :", shutil.which("ffmpeg"), ver(["ffmpeg", "-version"]))
    for mod in ("PIL", "numpy", "torch", "torchaudio"):
        try:
            m = __import__(mod)
            print(f"{mod:7}: {getattr(m, '__version__', 'ok')}")
        except ImportError:
            print(f"{mod:7}: missing" + (" (needed for align)" if mod.startswith("torch") else ""))
    return 0


def cmd_new(a):
    p = proj(a.slug)
    if p.exists() and any(p.iterdir()):
        raise ProductionError(f"{p} already exists")
    p.mkdir(parents=True, exist_ok=True)
    with project_lock(p):
        for d in DIRS:
            (p / d).mkdir(parents=True, exist_ok=True)
        write_json(p / "project.json", {"slug": a.slug, "fps": 30, "size": [1080, 1920], "created": time.strftime("%Y-%m-%d")})
        write_json(p / "cuts.json", {"fps": 30, "cuts": []})
        write_json(p / "overlays.json", [])
    print(f"created {p}")
    return 0


def cmd_validate(a):
    import compose  # noqa
    p = need_project(a.slug)
    problems = []
    for f in ("script.txt", "voice.wav", "story.blend"):
        if not (p / f).exists():
            problems.append(f"missing {f}")
    try:
        frames = sorted((p / "frames").glob("*.png"))
        cuts, _ = compose.load_cuts(p / "cuts.json", len(frames) or None)
        ov = json.loads((p / "overlays.json").read_text(encoding="utf-8")) if (p / "overlays.json").exists() else []
        compose.validate_overlays(ov, len(frames) / 30 if frames else None)
    except (compose.ComposeError, OSError, ValueError) as e:
        problems.append(str(e))
    if problems:
        raise ProductionError("validate: " + "; ".join(problems))
    print("validate ok")
    return 0


def cmd_faces(a):
    import faces
    p = need_project(a.slug)
    with project_lock(p):
        paths = faces.generate(p / "assets" / "faces", a.set, muzzle=a.muzzle_colour, tilak=a.tilak,
                               eye_style=a.eye_style)
    print(f"{len(paths)} faces -> {p / 'assets' / 'faces' / a.set}")
    return 0


def cmd_lineup(a):
    import faces
    p = need_project(a.slug)
    with project_lock(p):
        root = p / "assets" / "faces"
        for s in ("base", "muzzle", "tilak"):
            if not (root / s / "smile.png").exists():
                faces.generate(root, s)
        args = ["--out", p / "stills" / "lineup.png", "--faces", root]
        if a.cast:
            args += ["--cast", a.cast]
        run(blender_py([], BDIR / "lineup.py", args), env={**os.environ, "AIFILM_FACES_ROOT": str(root)},
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(p / "stills" / "lineup.png")
    return 0


def cmd_tighten(a):
    import vo_tighten
    p = need_project(a.slug)
    src = p / "voice.wav"
    if not src.exists():
        raise ProductionError(f"missing {src}")
    with project_lock(p):
        info = vo_tighten.tighten(src, p / "voice_tight.wav", a.tempo, vo_tighten.parse_keep(a.keep),
                                  p / "tighten_map.json")
    print(f"old {info['old_len']:.2f}s -> new {info['new_len']:.2f}s; {len(info['removed'])} shortened, "
          f"{len(info['kept_pauses'])} kept")
    return 0


def cmd_align(a):
    p = need_project(a.slug)
    audio = p / "voice_tight.wav"
    text = p / "script.txt"
    for f in (audio, text):
        if not f.exists():
            raise ProductionError(f"missing {f}")
    try:
        import torchaudio  # noqa: F401
    except ImportError:
        raise ProductionError("align needs torch + torchaudio (pip) and the MMS_FA model host; run "
                              "`python3 studio/check_env.py`. Offline fallback: studio/word_timing.py, "
                              "or give a transcript. Never guess timings.")
    with project_lock(p):
        run([sys.executable, ROOT / "studio" / "mms_align.py", audio, text, p / "words_final.json"])
    print(p / "words_final.json")
    return 0


def _bl_expr(code, blend):
    return [BLENDER, "-b", blend, "--python-expr", code]


def cmd_stills(a):
    p = need_project(a.slug)
    blend = p / "story.blend"
    if not blend.exists():
        raise ProductionError(f"missing {blend}")
    code = (f"import sys; sys.path.insert(0, {str(BDIR)!r}); import story; "
            f"r = story.test_stills(per_shot=3, scale={a.scale}, out_dir={str(p / 'stills')!r}); print('SHEET', r['sheet'])")
    with project_lock(p):
        r = run(_bl_expr(code, blend), capture_output=True, text=True)
    print([l for l in r.stdout.splitlines() if l.startswith("SHEET")][-1:] or "done")
    return 0


def cmd_preview(a):
    p = need_project(a.slug)
    blend = p / "story.blend"
    if not blend.exists():
        raise ProductionError(f"missing {blend}")
    out = p / "stills" / "preview_"
    with project_lock(p):
        run([BLENDER, "-b", blend, "-o", str(out) + "####", "-F", "PNG", "-f", a.frame], stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL)
    print(f"preview frame {a.frame} -> {p / 'stills'}")
    return 0


def cmd_render(a):
    p = need_project(a.slug)
    blend = p / "story.blend"
    if not blend.exists():
        raise ProductionError(f"missing {blend}")
    t = time.time()
    with project_lock(p):
        run([BLENDER, "-b", blend, "-o", str(p / "frames" / "f_####"), "-F", "PNG", "-a"], stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL)
    n = len(list((p / "frames").glob("f_*.png")))
    print(f"{n} frames in {time.time() - t:.0f}s ({(time.time() - t) / max(n, 1):.1f} s/frame)")
    return 0


def cmd_compose(a):
    import compose
    p = need_project(a.slug)
    frames = compose.list_frames(p / "frames")
    cuts, fps = compose.load_cuts(p / "cuts.json", len(frames))
    ov = json.loads((p / "overlays.json").read_text(encoding="utf-8")) if (p / "overlays.json").exists() else []
    audio = p / "voice_tight.wav" if (p / "voice_tight.wav").exists() else p / "voice.wav"
    with project_lock(p):
        compose.compose(frames, cuts, ov, audio if audio.exists() else None, p / "out" / f"{a.slug}.mp4", fps)
    return 0


def cmd_mix(a):
    import sfx_mix
    p = need_project(a.slug)
    video = p / "out" / f"{a.slug}.mp4"
    if not video.exists():
        raise ProductionError(f"missing {video}; run compose first")
    def load(n, d):
        f = p / n
        return json.loads(f.read_text(encoding="utf-8")) if f.exists() else d
    cuts = load("cuts.json", {"fps": 30, "cuts": []})
    fps = cuts.get("fps", 30) if isinstance(cuts, dict) else 30
    cl = cuts.get("cuts", []) if isinstance(cuts, dict) else cuts
    amb = next(iter(sorted((p / "sfx").glob("ambience.*"))), None)
    with project_lock(p):
        try:
            sfx_mix.run(video, p / "sfx", p / "out" / f"{a.slug}_final.mp4", load("sfx_events.json", []),
                        [(c - 1) / fps for c in cl], load("landings.json", []), load("ticks.json", []), amb)
        except sfx_mix.MixError as e:
            raise ProductionError(str(e))
    return 0


def cmd_pack_addon(a):
    src = BDIR / "addon" / "ai_film_studio"
    if not src.is_dir():
        raise ProductionError(f"missing {src}")
    out = Path(a.out) if a.out else ROOT / "projects" / "blender-video" / "out" / "ai_film_studio.zip"
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(src.rglob("*")):
            if f.is_file() and "__pycache__" not in f.parts and f.suffix != ".pyc":
                z.write(f, Path("ai_film_studio") / f.relative_to(src))
        for name in ("kit.py", "story.py"):
            z.write(BDIR / name, Path("ai_film_studio") / name)
        z.write(BDIR / "faces.py", Path("ai_film_studio") / "faces.py")
        # bundle the built-in face sets (Blender's Python has no Pillow, so the add-on cannot draw them itself)
        import tempfile
        sys.path.insert(0, str(BDIR))
        import faces as _faces
        with tempfile.TemporaryDirectory() as td:
            for fs in _faces.SET_PRESETS:
                for pth in _faces.generate(td, fs):
                    z.write(pth, Path("ai_film_studio") / "faces" / fs / pth.name)
    print(out)
    return 0


def build_parser():
    ap = argparse.ArgumentParser(prog="blender_video", description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check").set_defaults(fn=cmd_check)
    for name, fn in (("new", cmd_new), ("validate", cmd_validate), ("align", cmd_align), ("render", cmd_render),
                     ("compose", cmd_compose), ("mix", cmd_mix)):
        sub.add_parser(name).add_argument("slug")
        sub.choices[name].set_defaults(fn=fn)
    s = sub.add_parser("faces")
    s.add_argument("slug"); s.add_argument("--set", default="base"); s.add_argument("--muzzle-colour")
    s.add_argument("--tilak"); s.add_argument("--eye-style", choices=("dot", "ring")); s.set_defaults(fn=cmd_faces)
    s = sub.add_parser("lineup")
    s.add_argument("slug"); s.add_argument("--cast"); s.set_defaults(fn=cmd_lineup)
    s = sub.add_parser("tighten")
    s.add_argument("slug"); s.add_argument("--keep", default=""); s.add_argument("--tempo", type=float, default=1.08)
    s.set_defaults(fn=cmd_tighten)
    s = sub.add_parser("stills")
    s.add_argument("slug"); s.add_argument("--scale", type=float, default=0.4); s.set_defaults(fn=cmd_stills)
    s = sub.add_parser("preview")
    s.add_argument("slug"); s.add_argument("--frame", default="1"); s.set_defaults(fn=cmd_preview)
    s = sub.add_parser("pack-addon")
    s.add_argument("--out"); s.set_defaults(fn=cmd_pack_addon)
    return ap


def main(argv=None):
    a = build_parser().parse_args(argv)
    try:
        return a.fn(a)
    except (ProductionError, ValueError) as e:
        print(f"blender_video: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
