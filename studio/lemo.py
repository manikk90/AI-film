#!/usr/bin/env python3
"""Lemo styles CLI: list, show, still, render, using the vendored MIT engine in third_party/lemo-opuscar.

    python3 studio/lemo.py list [--category X]
    python3 studio/lemo.py show <slug>
    python3 studio/lemo.py still <slug> [--t SEC] [--q QUERY] [--out PATH]
    python3 studio/lemo.py fonts <slug>      # fetch the demo's OFL fonts (still/render also do this)
    python3 studio/lemo.py fetch <slug> [--credits-dir DIR]   # pull the files the licence filter left out (pinned commit)
    python3 studio/lemo.py render <slug> --out DIR [--fps N]

`still` and `render` need Node 20+ and Playwright (the vendored package.json). The first run installs it into the
vendored folder (git-ignored node_modules). PLAYWRIGHT_CHROME picks the browser; when unset a known headless shell is
used if present. Exit 2 with a message when node or Playwright is missing. Standard library only.

`still` and `render` work in a staged copy of the vendored tree (cache: $LEMO_CACHE or ~/.cache/aifilm/lemo/<sha>/),
so fetched third-party files (data, images, OFL fonts) never land in the repo. They come from the pinned upstream
commit (raw.githubusercontent.com, or $LEMO_FETCH_BASE for a mirror), with the licence and credit of each file taken
from the vendored REUSE.toml, and are listed in CREDITS.lemo.txt next to the output. Fetched third-party data and
footage are for internal test stills only: replace them with your own for a film.
"""
from __future__ import annotations

import argparse
import contextlib
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
VENDOR = REPO / "third_party" / "lemo-opuscar"
SPECS = REPO / "studio" / "lemo_specs.json"
CHROME_GLOBS = ("/opt/pw-browsers/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell",)
GLOBAL_PW = "/opt/node-tools/node_modules/playwright-core"
FETCH = REPO / "studio" / "lemo_fetch.json"
RAW = "https://raw.githubusercontent.com/lemomo-ai/lemo-opuscar"
PY_DEPS = {"numpy": "numpy", "scipy": "scipy", "PIL": "pillow", "manim": "manim", "manimpango": "manimpango",
           "soundfile": "soundfile", "soxr": "soxr"}
sys.path.insert(0, str(Path(__file__).resolve().parent))
import import_lemo as IL  # noqa: E402  (the REUSE logic and the never-fetch list, one copy)


def load_specs() -> list[dict]:
    return json.loads(SPECS.read_text(encoding="utf-8"))


def find(slug: str) -> dict:
    for s in load_specs():
        if s["slug"] == slug:
            return s
    close = [s["slug"] for s in load_specs() if slug in s["slug"]][:5]
    die(f"unknown style '{slug}'" + (f"; similar: {', '.join(close)}" if close else ""), 1)


def die(msg: str, code: int = 2):
    print(f"lemo: {msg}", file=sys.stderr)
    sys.exit(code)


def is_3d(spec: dict) -> bool:
    return any(k in spec["engine"] for k in ("three", "webgl"))


def cmd_list(a) -> int:
    rows = [s for s in load_specs() if not a.category or a.category.lower() in s["category"].lower()]
    for s in rows:
        print(f"{s['num']:>3}  {s['slug']:<22} {s['category']:<22} {s['engine']:<24} {s['res']} {s['fps']}fps "
              f"{s['dur']}s{'  [3D slow]' if is_3d(s) else ''}")
    print(f"{len(rows)} styles")
    return 0


def cmd_show(a) -> int:
    print(json.dumps(find(a.slug), indent=1, ensure_ascii=False))
    return 0


def engine_env() -> dict:
    """Check node and Playwright, install if needed, return the environment for the vendored scripts."""
    if not shutil.which("node"):
        die("node is not installed (Node 20+ needed for the vendored render scripts)")
    env = dict(os.environ)
    if not (VENDOR / "node_modules" / "playwright-core").exists():
        if shutil.which("npm"):
            print("lemo: installing playwright-core and three into the vendored folder ...", file=sys.stderr)
            subprocess.run(["npm", "install", "--no-audit", "--no-fund", "--silent"], cwd=VENDOR)
        if not (VENDOR / "node_modules" / "playwright-core").exists() and Path(GLOBAL_PW).exists():
            (VENDOR / "node_modules").mkdir(exist_ok=True)
            os.symlink(GLOBAL_PW, VENDOR / "node_modules" / "playwright-core")
        if not (VENDOR / "node_modules" / "playwright-core").exists():
            die("playwright-core is missing and npm install failed; run `npm install` in third_party/lemo-opuscar")
    if not (VENDOR / "node_modules" / "three").exists():
        die("three is missing; run `npm install` in third_party/lemo-opuscar")
    if not env.get("PLAYWRIGHT_CHROME"):
        for pattern in CHROME_GLOBS:
            hits = sorted(glob.glob(pattern))
            if hits:
                env["PLAYWRIGHT_CHROME"] = hits[-1]
                break
    return env


def demo_dir(spec: dict, root: Path = VENDOR) -> str:
    d = root / "styles" / spec["slug"] / "demo"
    if not (d / "index.html").exists():
        die(f"{spec['slug']}: demo/index.html is not available (excluded by the licence filter and not fetchable); "
            f"missing: {'; '.join(spec['missing']) or 'see NOTICE.md'}")
    return str(d.relative_to(root))


@contextlib.contextmanager
def maybe_lock(out: Path):
    """Use the project lock when the output goes into a project folder that has a project.json."""
    root = None
    for p in [out, *out.parents]:
        if (p / "project.json").exists() and p.parent.name == "projects":
            root = p
            break
    if root is None:
        yield
        return
    sys.path.insert(0, str(REPO))
    from aifilm.core import project_lock, ProductionError
    try:
        with project_lock(root):
            yield
    except ProductionError as exc:
        die(str(exc), 1)


def cache_root() -> Path:
    sha = FETCH_MANIFEST()["sha"]
    return Path(os.environ.get("LEMO_CACHE") or Path.home() / ".cache" / "aifilm" / "lemo") / sha


def FETCH_MANIFEST() -> dict:
    return json.loads(FETCH.read_text(encoding="utf-8"))


def stage() -> Path:
    """Copy the vendored tree into the cache (only what changed) and link node_modules; run engines from there."""
    tree = cache_root() / "tree"
    for p in VENDOR.rglob("*"):
        rel = p.relative_to(VENDOR)
        if "node_modules" in rel.parts or not p.is_file():
            continue
        dst = tree / rel
        st = p.stat()
        if p.suffix in (".py", ".sh", ".mjs") and "styles" in rel.parts:
            body = rewrite_hosts(p.read_text(encoding="utf-8", errors="ignore"))
            if not dst.exists() or dst.read_text(encoding="utf-8", errors="ignore") != body:
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_text(body, encoding="utf-8")
            continue
        if rel.name == "still.mjs" and "render" in rel.parts:
            # SwiftShader WebGL needs ~20 s a frame; Playwright's 30 s screenshot default is too tight (cache copy only).
            body = p.read_text(encoding="utf-8").replace("quality: 92 })", "quality: 92, timeout: 300000 })")
            if not dst.exists() or dst.read_text(encoding="utf-8") != body:
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_text(body, encoding="utf-8")
            continue
        if dst.exists() and dst.stat().st_size == st.st_size and dst.stat().st_mtime >= st.st_mtime:
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, dst)
    nm = tree / "node_modules"
    if not nm.exists() and (VENDOR / "node_modules").exists():
        os.symlink(VENDOR / "node_modules", nm)
    return tree


def fetch_style(spec: dict, tree: Path, quiet: bool = False) -> tuple[list, list]:
    """Download the style's excluded runtime files into the cache and the staged tree. Returns (done, errors)."""
    man = FETCH_MANIFEST()
    pinned = (VENDOR / "SOURCE").read_text(encoding="utf-8")
    if man["sha"] not in pinned:
        die("studio/lemo_fetch.json and third_party/lemo-opuscar/SOURCE name different commits; re-run import_lemo.py", 1)
    rules = IL.load_reuse(VENDOR / "REUSE.toml")
    credits = IL.load_credits(VENDOR / "REUSE.toml")
    base = (os.environ.get("LEMO_FETCH_BASE") or f"{RAW}/{man['sha']}").rstrip("/")
    files = cache_root() / "files"
    done, errors = [], []
    for rel in man["styles"].get(spec["slug"], []):
        if IL.never_fetch(rel, IL.hard_reason(rel) or "", spec["rights_flags"]):
            errors.append((rel, "never fetched"))
            continue
        lic = IL.licence_of(rules, rel) or "unknown"
        who = next((w for rx, w in reversed(credits) if rx.match(rel)), [])
        cached = files / rel
        if not cached.exists():
            try:
                req = urllib.request.Request(f"{base}/{urllib.parse.quote(rel)}", headers={"User-Agent": "aifilm-lemo"})
                with urllib.request.urlopen(req, timeout=60) as r:
                    data = r.read()
                cached.parent.mkdir(parents=True, exist_ok=True)
                cached.write_bytes(data)
            except Exception as exc:  # noqa: BLE001 (report any network or file failure per file)
                errors.append((rel, str(exc)[:80]))
                continue
        dst = tree / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        if not dst.exists() or dst.stat().st_size != cached.stat().st_size:
            shutil.copy2(cached, dst)
        done.append((rel, lic, who))
    if errors and not quiet:
        print(f"lemo: {spec['slug']}: {len(errors)} file(s) not fetched, e.g. {errors[0][0]}: {errors[0][1]}", file=sys.stderr)
    return done, errors


def write_credits(out_dir: Path, spec: dict, done: list):
    lines = [f"Credits for the Lemo style '{spec['slug']}' (generated by studio/lemo.py)", "",
             "Code: Lemo-Opuscar by Lemomo (LemoLab), MIT, https://github.com/lemomo-ai/lemo-opuscar", "",
             "INTERNAL TEST STILLS ONLY. The files below were fetched from the pinned upstream commit and are not MIT.",
             "Third-party data and footage are for test stills: replace them with your own for a film.", ""]
    for rel, lic, who in done:
        lines.append(f"{rel}\n    licence: {lic}\n    credit: {'; '.join(who) or 'see upstream REUSE.toml'}")
    if not done:
        lines.append("(no extra files were needed)")
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "CREDITS.lemo.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def font_cmd(demo: Path):
    """The demo's own OFL font downloader, whatever it is called: fonts.sh, fetch_fonts.sh, fonts.py, fetch_fonts.py."""
    for name in ("fonts.sh", "fetch_fonts.sh", "fonts.py", "fetch_fonts.py"):
        f = demo / "tools" / name
        if f.exists():
            return ["sh" if name.endswith(".sh") else sys.executable, str(f)]
    mjs = demo / "fetch_fonts.mjs"
    if mjs.exists():
        return ["node", str(mjs)]
    return None


FONT_KEEP = re.compile(r"curl|wget|pyftsubset|font|subset|skeleton|glyph|\.venv|^get\s|fetch_data|fetch\.sh\s+hdri|polyhaven|\.(ttf|otf|woff2?)\b", re.I | re.M)
FONT_DROP = re.compile(r"tts|asr_check|ffmpeg|ffprobe|voice|edge|mix\.py|events\.mjs|video\.mjs|sampler|\bnode\b|srt|timeline|readcheck|loudnorm|fetch_gibs|fetch_landsat|plates\.py|bmng|mapfield|growth\.py|vectors\.py|foley|\.wav|\.ogg|poster_|mux\.sh|\bzsh\b", re.I)
GH_RAW = re.compile(r"https://github\.com/([^/\s\"']+)/([^/\s\"']+)/raw/([^/\s\"']+)")


def shell_statements(text: str) -> list[str]:
    """build.sh as whole shell statements: continued lines, for/if/while blocks and { } groups stay in one piece."""
    out, cur, depth, in_q = [], [], 0, False
    for line in text.splitlines():
        s = line.strip()
        if not cur and (not s or s.startswith("#")):
            continue
        cur.append(line)
        if in_q or line.count("'") % 2:         # inside a multi-line '...' (e.g. python -c): not shell syntax
            if line.count("'") % 2:
                in_q = not in_q
                if in_q:
                    continue
            else:
                continue
        code = re.sub(r"#.*$", "", s) if not re.search(r"['\"].*#.*['\"]", s) else s
        if re.match(r"(for|while|until|if|case)\b", code):
            depth += 1
        if re.match(r"(done|fi|esac)\b", code) or re.search(r";\s*(done|fi|esac)\s*$", code):
            depth -= 1
        if depth <= 0 and not re.search(r"(\\|&&|\|\||\|)\s*$", code) and code.count("{") <= code.count("}"):
            out.append("\n".join(cur))
            cur, depth = [], 0
    if cur:
        out.append("\n".join(cur))
    return out


def font_script(text: str) -> str:
    """The font part of a demo's build.sh: variable setup, cd, mkdir and every statement that fetches or cuts fonts.
    Voice, picture and mix steps are left out. Run by `run_font_steps` in the staged tree."""
    keep = []
    for st in shell_statements(text):
        head = st.strip()
        if re.match(r"(HERE|FILM|LIB|PY|NAME|GF|G|EMS|[A-Z_]+)=", head) and "\n" not in head:
            if not FONT_DROP.search(head.split("=", 1)[1].replace("$(cd", "")):
                keep.append(st)
        elif re.match(r"(cd|mkdir|export)\b", head) and not FONT_DROP.search(head):
            keep.append(st)
        elif FONT_KEEP.search(st) and not FONT_DROP.search(re.sub(r"(node\s+)?\S*fonts?\.(sh|py|mjs)|fetch_fonts", "", st)):
            keep.append(st)
    return "\n".join(keep)


def rewrite_hosts(text: str) -> str:
    """github.com/<o>/<r>/raw/<ref>/<path> is the same file as raw.githubusercontent.com/<o>/<r>/<ref>/<path>, a host the
    egress policy allows; the demo's own scripts use either spelling, so staged copies use the second."""
    return GH_RAW.sub(r"https://raw.githubusercontent.com/\1/\2/\3", text)


def missing_fonts(demo: Path) -> list[str]:
    """Font files the demo's page, scripts or css name under fonts/ that are not on disk."""
    miss = set()
    for pat in ("*.html", "*.js", "*.css", "lib/*.js"):
        for f in demo.glob(pat):
            text = f.read_text(encoding="utf-8", errors="ignore")
            for m in re.findall(r"fonts/([\w\-\[\]%.,]+\.(?:woff2?|ttf|otf|svg))", text):
                name = m.replace("%5B", "[").replace("%5D", "]")
                if not (demo / "fonts" / name).exists() and not next(demo.rglob(name), None):
                    miss.add(name)
    return sorted(miss)


def run_font_steps(spec: dict, tree: Path) -> str | None:
    """Run the demo's own font steps (its build.sh font lines, else its font downloader) in the staged tree.
    Returns None when fonts are in place, else a one-line reason. A marker file skips repeats."""
    demo = tree / "styles" / spec["slug"] / "demo"
    marker = demo / ".lemo_fonts_ok"
    if marker.exists():
        return None
    venv = tree / ".venv" / "bin"
    venv.mkdir(parents=True, exist_ok=True)
    for name, target in (("python", sys.executable), ("pyftsubset", shutil.which("pyftsubset"))):
        link = venv / name
        if target and not link.exists():
            os.symlink(target, link)
    (demo / "fonts").mkdir(exist_ok=True)
    sh = demo / "build.sh"
    script = font_script(sh.read_text(encoding="utf-8", errors="ignore")) if sh.exists() else ""
    reasons = []
    if script and FONT_KEEP.search(re.sub(r"^\s*(HERE|FILM|LIB|PY|NAME)=.*$", "", script, flags=re.M)):
        env = dict(os.environ, LIB=str(tree), PY=sys.executable)
        r = subprocess.run(["sh", "-c", rewrite_hosts(script), str(sh)], cwd=str(tree), env=env,
                           capture_output=True, text=True)
        gone = missing_fonts(demo)
        if r.returncode == 0 and not gone:
            marker.write_text("build.sh\n")
            return None
        tail = ((r.stderr or r.stdout).strip().splitlines() or [""])[-1]
        reasons.append(f"build.sh font steps exit {r.returncode}, missing {gone[:3]}: {tail[:110]}")
    cmd = font_cmd(demo)
    if cmd:
        r = subprocess.run(cmd, capture_output=True, text=True, cwd=str(demo))
        if r.returncode == 0:
            marker.write_text(Path(cmd[-1]).name + "\n")
            return None
        tail = ((r.stderr or r.stdout).strip().splitlines() or [""])[-1]
        reasons.append(f"{Path(cmd[-1]).name} exit {r.returncode}: {tail[:110]}")
    return "; ".join(reasons) or None


def link_demo_modules(spec: dict, tree: Path) -> None:
    """Demos whose import map points at ./node_modules (build.sh runs npm ci there): link the shared vendored modules."""
    demo = tree / "styles" / spec["slug"] / "demo"
    nm = tree / "node_modules"
    if not demo.is_dir() or (demo / "node_modules").exists() or not nm.exists():
        return
    try:
        if "./node_modules/" in (demo / "index.html").read_text(errors="ignore"):
            os.symlink(nm, demo / "node_modules")
    except OSError:
        pass


def ensure_assets(spec: dict, out_dir: Path) -> Path:
    """Stage the tree, run the demo's own font steps and fetch the excluded files; write the credits. Returns the tree."""
    tree = stage()
    done, _ = fetch_style(spec, tree)          # excluded files first: some font tools read a fetched plot.json
    link_demo_modules(spec, tree)
    why = run_font_steps(spec, tree)
    if why:
        print(f"lemo: {spec['slug']}: fonts not in place ({why})", file=sys.stderr)
    write_credits(out_dir, spec, done)
    return tree


def cmd_fetch(a) -> int:
    spec = find(a.slug)
    tree = stage()
    done, errors = fetch_style(spec, tree)
    write_credits(Path(a.credits_dir or Path.cwd()), spec, done)
    print(f"{spec['slug']}: {len(done)} fetched, {len(errors)} failed; tree {tree}")
    return 1 if errors else 0


def run_python_film(spec: dict, tree: Path) -> int:
    """film.py styles: a Python pipeline (demo/build.sh) (numpy, scipy, pillow, manim ...). Exit 2 with an install hint if one is missing."""
    import importlib.util
    demo = tree / "styles" / spec["slug"] / "demo"
    text = "\n".join(f.read_text(encoding="utf-8", errors="ignore") for f in demo.glob("*.py"))
    need = sorted({PY_DEPS[m] for m in PY_DEPS if f"import {m}" in text or f"from {m}" in text})
    missing = [pkg for mod, pkg in PY_DEPS.items() if pkg in need and importlib.util.find_spec(mod) is None]
    if missing:
        die(f"{spec['slug']}: Python packages missing: {', '.join(missing)}. Install them: pip install "
            f"{' '.join(missing)} (manim also needs its system libraries; this tool does not install them)")
    # film.py is the frame worker of the demo's build.sh (voice, picture, mix); run that pipeline with this Python
    env = dict(os.environ, LIB=str(tree), PY=sys.executable)
    return subprocess.run(["sh", str(demo / "build.sh")], cwd=demo, env=env).returncode


def cmd_fonts(a) -> int:
    """Run the demo's own font steps (OFL fonts into the git-ignored staged copy). Needs network."""
    spec = find(a.slug)
    why = run_font_steps(spec, stage())
    if why:
        die(f"{spec['slug']}: fonts not in place ({why})", 1)
    print(f"{spec['slug']}: fonts in place")
    return 0


def python_still(spec: dict, tree: Path, t: float, out: Path) -> int:
    """film.py styles that expose a `still` command: render frame t into a temp folder and move it to out."""
    demo = tree / "styles" / spec["slug"] / "demo"
    tmp = out.parent / f".lemo_{spec['slug']}"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    env = dict(os.environ, STILLS=str(tmp), WORKERS="1")
    r = subprocess.run([sys.executable, str(demo / "film.py"), "still", str(t)], cwd=str(demo), env=env,
                       capture_output=True, text=True)
    files = sorted(tmp.glob("*.jpg"))
    if r.returncode != 0 or not files:
        print((r.stderr or r.stdout).strip()[-1500:], file=sys.stderr)
        shutil.rmtree(tmp, ignore_errors=True)
        die(f"{spec['slug']}: python still failed (exit {r.returncode})", 1)
    finish_still(files[0], out)
    shutil.rmtree(tmp, ignore_errors=True)
    return 0


def finish_still(src: Path, out: Path) -> None:
    if out.suffix.lower() == ".png":
        if not shutil.which("ffmpeg"):
            die("ffmpeg needed to write a .png still; use a .jpg path")
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostats", "-y", "-i", str(src), str(out)],
                       check=True)
    else:
        shutil.move(str(src), out)


def cmd_still(a) -> int:
    spec = find(a.slug)
    mode = spec.get("still_mode", "browser")
    if mode == "excluded-rights":
        die(f"{spec['slug']}: excluded-rights (third-party marks are not in this repo); no still", 3)
    if mode == "render-only":
        die(f"{spec['slug']}: render-only (Python/Manim renderer without a frame command; use `render`)", 3)
    t = a.t if a.t is not None else spec.get("poster_t", spec["frame_sec"])
    q = a.q if a.q is not None else spec.get("poster_q", "")
    out = (Path(a.out) if a.out else Path.cwd() / f"{spec['slug']}.jpg").resolve()
    tmp = out.parent / f".lemo_{spec['slug']}"
    with maybe_lock(out.parent):
        out.parent.mkdir(parents=True, exist_ok=True)
        tree = ensure_assets(spec, out.parent)
        if mode == "python-frame":
            return python_still(spec, tree, t, out) or print(out) or 0
        env = engine_env()
        shutil.rmtree(tmp, ignore_errors=True)
        cmd = ["node", "core/render/still.mjs", demo_dir(spec, tree), str(t), "--out", str(tmp), "--size",
               a.size or spec["res"]]
        if q:
            cmd += ["--q", q]
        r = subprocess.run(cmd, cwd=tree, env=env, capture_output=True, text=True)
        files = sorted(tmp.glob("*.jpg"))
        if r.returncode != 0 or not files:
            shutil.rmtree(tmp, ignore_errors=True)
            print((r.stderr or r.stdout).strip()[-1500:], file=sys.stderr)
            die(f"{spec['slug']}: still failed (exit {r.returncode})", 1)
        finish_still(files[0], out)
        shutil.rmtree(tmp, ignore_errors=True)
    print(out)
    return 0


def cmd_render(a) -> int:
    spec = find(a.slug)
    if is_3d(spec):
        print("lemo: warning: three.js/WebGL style; about 16-19 s per frame without a GPU "
              f"({int(spec['dur'] * a.fps)} frames at {a.fps} fps)", file=sys.stderr)
    out = Path(a.out).resolve()
    with maybe_lock(out):
        out.mkdir(parents=True, exist_ok=True)
        if spec["entry"].endswith(".py"):
            return run_python_film(spec, ensure_assets(spec, out))
        env = engine_env()
        tree = ensure_assets(spec, out)
        r = subprocess.run(["node", "core/render/video.mjs", demo_dir(spec, tree), "--fps", str(a.fps), "--size",
                            spec["res"], "--out", str(out / f"{spec['slug']}.mp4")], cwd=tree, env=env)
    return r.returncode


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Lemo styles: list, show, still, render.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("list")
    p.add_argument("--category")
    p.set_defaults(fn=cmd_list)
    p = sub.add_parser("show")
    p.add_argument("slug")
    p.set_defaults(fn=cmd_show)
    p = sub.add_parser("still")
    p.add_argument("slug")
    p.add_argument("--t", type=float, help="seconds; default = the style's poster time (poster_t)")
    p.add_argument("--q", help="query string the demo reads, e.g. 'poster=1&nosub=1'")
    p.add_argument("--size", help="WxH override (default: the style's own size); 3D styles are slow at full size")
    p.add_argument("--out", help="output path (.jpg, or .png via ffmpeg)")
    p.set_defaults(fn=cmd_still)
    p = sub.add_parser("fonts", help="fetch a demo's OFL fonts with its own fonts.sh (network)")
    p.add_argument("slug")
    p.set_defaults(fn=cmd_fonts)
    p = sub.add_parser("fetch", help="pull the files the licence filter left out, from the pinned commit")
    p.add_argument("slug")
    p.add_argument("--credits-dir", help="where CREDITS.lemo.txt goes (default: here)")
    p.set_defaults(fn=cmd_fetch)
    p = sub.add_parser("render")
    p.add_argument("slug")
    p.add_argument("--out", required=True, help="output folder")
    p.add_argument("--fps", type=int, default=24)
    p.set_defaults(fn=cmd_render)
    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
