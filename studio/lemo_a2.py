#!/usr/bin/env python3
"""A2 coverage driver for the Lemo styles: one verified still per style, scored against its poster.

    python3 studio/lemo_a2.py run [--slugs a,b] [--jobs 4] [--tsv PATH]   # still + score -> A2.tsv rows
    python3 studio/lemo_a2.py search slug [slug ...]                       # poster time search (+-3 s) -> lemo_poster_t.json
    python3 studio/lemo_a2.py sheet                                        # contact sheet: ours | theirs

The poster is read from the upstream clone (comparison only, never copied into the repo); stills, the TSV and the
sheet go to projects/lemo-opuscar/ (git-ignored). Needs numpy, scipy and Pillow (dev tool, not part of the CLI).
Pass = SSIM >= 0.95 on 960x540 grayscale. 3D and noise-heavy styles may pass at >= 0.90 as `pass-palette` when the two
main colours also agree (CIEDE2000 <= 5). Result is one of RESULTS, always with a reason.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SPECS = REPO / "studio" / "lemo_specs.json"
POSTER_T = REPO / "studio" / "lemo_poster_t.json"
PROJ = REPO / "projects" / "lemo-opuscar"
UPSTREAM = Path("/home/user/lemomo-ai/lemo-opuscar")
RESULTS = ("pass", "pass-palette", "fail", "needs_owner_input", "excluded-rights", "render-only", "error")
COLUMNS = ("slug", "class", "engine", "ssim", "result", "sec", "error", "de2000", "poster_t", "size")
SSIM_PASS, SSIM_PALETTE, DE_MAX = 0.95, 0.90, 5.0
NOISY = re.compile(r"grain|noise|dither|halftone|scratch|flicker|pointill|particle|ascii|scanline|film", re.I)
THIRD = ("3rd-footage", "3rd-photos-scans", "3rd-data-maps", "3rd-AI-images")


def load_specs() -> list[dict]:
    return json.loads(SPECS.read_text(encoding="utf-8"))


def is_3d(spec: dict) -> bool:
    return any(k in spec["engine"] for k in ("three", "webgl"))


def klass(spec: dict) -> str:
    mode = spec.get("still_mode", "browser")
    if mode != "browser":
        return mode
    return "3d" if is_3d(spec) else "canvas"


# ---- scoring
def _load_gray(path: Path, size=(960, 540)):
    import numpy as np
    from PIL import Image
    im = Image.open(path).convert("L")
    if im.size != size:
        im = im.resize(size, Image.LANCZOS)
    return np.asarray(im, dtype=np.float64)


def ssim_gray(a, b) -> float:
    from scipy.ndimage import gaussian_filter
    c1, c2 = (0.01 * 255) ** 2, (0.03 * 255) ** 2

    def g(x):
        return gaussian_filter(x, 1.5, truncate=3.5)
    ma, mb = g(a), g(b)
    sa, sb, sab = g(a * a) - ma * ma, g(b * b) - mb * mb, g(a * b) - ma * mb
    m = ((2 * ma * mb + c1) * (2 * sab + c2)) / ((ma * ma + mb * mb + c1) * (sa + sb + c2))
    return float(m.mean())


def ssim_files(ours: Path, theirs: Path) -> float:
    return ssim_gray(_load_gray(ours), _load_gray(theirs))


def _rgb2lab(rgb):
    import numpy as np
    c = np.asarray(rgb, dtype=np.float64) / 255.0
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    m = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750], [0.0193339, 0.1191920, 0.9503041]])
    xyz = c @ m.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 216 / 24389, np.cbrt(xyz), (24389 / 27 * xyz + 16) / 116)
    return np.array([116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])])


def de2000(rgb1, rgb2) -> float:
    """CIEDE2000 between two sRGB colours (Sharma et al. 2005)."""
    l1, a1, b1 = _rgb2lab(rgb1)
    l2, a2, b2 = _rgb2lab(rgb2)
    c1, c2 = math.hypot(a1, b1), math.hypot(a2, b2)
    cb = (c1 + c2) / 2
    g = 0.5 * (1 - math.sqrt(cb ** 7 / (cb ** 7 + 25 ** 7)))
    a1p, a2p = (1 + g) * a1, (1 + g) * a2
    c1p, c2p = math.hypot(a1p, b1), math.hypot(a2p, b2)
    h1p = math.degrees(math.atan2(b1, a1p)) % 360
    h2p = math.degrees(math.atan2(b2, a2p)) % 360
    dl, dc = l2 - l1, c2p - c1p
    if c1p * c2p == 0:
        dh = 0.0
    else:
        dh = h2p - h1p
        dh += -360 if dh > 180 else 360 if dh < -180 else 0
    dhh = 2 * math.sqrt(c1p * c2p) * math.sin(math.radians(dh) / 2)
    lb, cbp = (l1 + l2) / 2, (c1p + c2p) / 2
    if c1p * c2p == 0:
        hb = h1p + h2p
    elif abs(h1p - h2p) <= 180:
        hb = (h1p + h2p) / 2
    else:
        hb = (h1p + h2p + (360 if h1p + h2p < 360 else -360)) / 2
    t = (1 - 0.17 * math.cos(math.radians(hb - 30)) + 0.24 * math.cos(math.radians(2 * hb))
         + 0.32 * math.cos(math.radians(3 * hb + 6)) - 0.20 * math.cos(math.radians(4 * hb - 63)))
    sl = 1 + 0.015 * (lb - 50) ** 2 / math.sqrt(20 + (lb - 50) ** 2)
    sc, sh = 1 + 0.045 * cbp, 1 + 0.015 * cbp * t
    rt = -2 * math.sqrt(cbp ** 7 / (cbp ** 7 + 25 ** 7)) * math.sin(math.radians(60 * math.exp(-(((hb - 275) / 25) ** 2))))
    return math.sqrt((dl / sl) ** 2 + (dc / sc) ** 2 + (dhh / sh) ** 2 + rt * (dc / sc) * (dhh / sh))


def main_colours(path: Path, n: int = 2):
    """The n most common distinct colours of an image: 5-bit bins by pixel count, a next colour must differ by dE76 > 15."""
    import numpy as np
    from PIL import Image
    im = np.asarray(Image.open(path).convert("RGB").resize((240, 135), Image.BOX), dtype=np.int64)
    key = ((im[..., 0] >> 3) << 10) | ((im[..., 1] >> 3) << 5) | (im[..., 2] >> 3)
    bins, counts = np.unique(key.ravel(), return_counts=True)
    picked: list = []
    labs: list = []
    for i in np.argsort(-counts):
        k = bins[i]
        rgb = np.array([(k >> 10) & 31, (k >> 5) & 31, k & 31]) * 8 + 4
        sel = (key == k)[..., None]
        rgb = (im * sel).reshape(-1, 3).sum(0) / max(sel.sum(), 1) if sel.any() else rgb
        lab = _rgb2lab(rgb)
        if all(np.linalg.norm(lab - o) > 15 for o in labs):
            picked.append(rgb)
            labs.append(lab)
        if len(picked) == n:
            break
    return picked


def palette_de(ours: Path, theirs: Path) -> float:
    """Worst CIEDE2000 over the two main colours, paired by rank."""
    a, b = main_colours(ours), main_colours(theirs)
    n = min(len(a), len(b))
    return max(de2000(a[i], b[i]) for i in range(n)) if n else 99.0


def classify(spec: dict, ssim: float | None, de: float | None, error: str = "") -> tuple[str, str]:
    """(result, reason) for one style. Pure function of its inputs."""
    mode = spec.get("still_mode", "browser")
    if mode == "excluded-rights":
        return "excluded-rights", "third-party marks (Clawd and Claude UI) are not in this repo"
    if mode == "render-only":
        return "render-only", "Python/Manim renderer without a frame command; use `lemo.py render`"
    if error:
        if spec.get("owner_input"):
            return "needs_owner_input", spec["owner_input"]
        gone = re.search(r"optional file missing: \S*?/styles/[^/]+/demo/(\S+?) \(", error)
        flags = [f for f in spec.get("rights_flags", []) if f in THIRD or f == "voice-track-unlicensed"]
        if gone and flags:
            return "needs_owner_input", f"asset {gone.group(1)} is third-party/generated ({'/'.join(flags)}); not carried or generated here"
        return "error", error
    if ssim is None:
        return "error", "no score"
    if ssim >= SSIM_PASS:
        return "pass", f"ssim {ssim:.4f} >= {SSIM_PASS}"
    noisy = is_3d(spec) or bool(NOISY.search(spec.get("motion", "") + " " + spec.get("engine", "")))
    if noisy and ssim >= SSIM_PALETTE and de is not None and de <= DE_MAX:
        return "pass-palette", f"ssim {ssim:.4f}, main-colour dE2000 {de:.1f} (3D or noise-heavy)"
    third = [f for f in spec.get("rights_flags", []) if f in THIRD]
    if third:
        return "needs_owner_input", f"poster uses third-party {'/'.join(f[4:] for f in third)} that the repo does not carry; ssim {ssim:.4f}"
    return "fail", f"ssim {ssim:.4f}" + (f", dE2000 {de:.1f}" if de is not None else "")


# ---- stills
def poster_path(slug: str) -> Path:
    return UPSTREAM / "styles" / slug / "poster.jpg"


def render_still(spec: dict, out: Path, size: str | None = None, t: float | None = None, q: str | None = None,
                 timeout: int = 900) -> tuple[int, str]:
    cmd = [sys.executable, str(REPO / "studio" / "lemo.py"), "still", spec["slug"], "--out", str(out)]
    if size:
        cmd += ["--size", size]
    if t is not None:
        cmd += ["--t", str(t)]
    if q is not None:
        cmd += ["--q", q]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return 124, f"timeout after {timeout} s"
    return r.returncode, (r.stderr or r.stdout)


def reason_of(text: str) -> str:
    """One specific line out of a failed still's stderr."""
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    key = [ln for ln in lines if re.search(r"pageerror|404|not found|Error|needs|network|fonts not in place|failed", ln)]
    return " | ".join((key or lines)[:2]).replace("\t", " ")[:240] or "no output"


def run_one(spec: dict, size_3d: str | None = None) -> dict:
    # a smaller viewport crops these demos (fixed 1920x1080 stage) instead of scaling: render at full size
    slug = spec["slug"]
    out = PROJ / "stills" / f"{slug}.jpg"
    row = {"slug": slug, "class": klass(spec), "engine": spec["engine"], "ssim": "", "de2000": "", "size": "",
           "poster_t": spec.get("poster_t", ""), "error": "", "result": "", "sec": ""}
    mode = spec.get("still_mode", "browser")
    if mode in ("excluded-rights", "render-only"):
        row["result"], row["error"] = classify(spec, None, None)
        return row
    size = size_3d if (is_3d(spec) and size_3d) else None
    row["size"] = size or spec["res"]
    t0 = time.time()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.unlink(missing_ok=True)
    rc, log = render_still(spec, out, size=size)
    row["sec"] = f"{time.time() - t0:.1f}"
    ssim = de = None
    err = ""
    if rc != 0 or not out.exists():
        err = reason_of(log)
    elif not poster_path(slug).exists():
        err = "no poster to compare"
    else:
        ssim = ssim_files(out, poster_path(slug))
        de = palette_de(out, poster_path(slug))
        row["ssim"], row["de2000"] = f"{ssim:.4f}", f"{de:.1f}"
    row["result"], row["error"] = classify(spec, ssim, de, err)
    return row


def read_tsv(path: Path) -> dict[str, dict]:
    if not path.exists():
        return {}
    lines = path.read_text(encoding="utf-8").splitlines()
    head = lines[0].split("\t")
    rows = {}
    for ln in lines[1:]:
        r = dict(zip(head, ln.split("\t")))
        rows[r["slug"]] = r
    return rows


def write_tsv(path: Path, rows: dict[str, dict], order: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    out = ["\t".join(COLUMNS)]
    for slug in order:
        if slug in rows:
            out.append("\t".join(str(rows[slug].get(c, "")) for c in COLUMNS))
    path.write_text("\n".join(out) + "\n", encoding="utf-8")


def cmd_run(a) -> int:
    specs = load_specs()
    want = set(a.slugs.split(",")) if a.slugs else None
    todo = [s for s in specs if want is None or s["slug"] in want]
    tsv = Path(a.tsv)
    rows = read_tsv(tsv)
    flat = [s for s in todo if not is_3d(s)]
    heavy = [s for s in todo if is_3d(s)]
    done: list[dict] = []
    with ThreadPoolExecutor(a.jobs) as ex:
        for r in ex.map(run_one, flat):
            done.append(r)
            print(r["slug"], r["result"], r["ssim"], r["error"][:80], flush=True)
    for s in heavy:                               # 3D: one worker, one at a time
        r = run_one(s)
        done.append(r)
        print(r["slug"], r["result"], r["ssim"], r["sec"] + "s", r["error"][:80], flush=True)
    for r in done:
        rows[r["slug"]] = r
    write_tsv(tsv, rows, [s["slug"] for s in specs])
    from collections import Counter
    print(dict(Counter(r["result"] for r in rows.values())))
    return 0


# ---- poster time search
def search_stills(spec: dict, outdir: Path, times: list, q: str):
    """One browser page, many stills (core/render/still.mjs with explicit times); full size (a smaller viewport crops)."""
    sys.path.insert(0, str(REPO / "studio"))
    import lemo
    tree = lemo.ensure_assets(spec, outdir)
    cmd = ["node", "core/render/still.mjs", lemo.demo_dir(spec, tree), *[str(t) for t in times], "--out", str(outdir),
           "--size", spec["res"]]
    if q:
        cmd += ["--q", q]
    return subprocess.run(cmd, cwd=tree, env=lemo.engine_env(), capture_output=True, text=True)


def cmd_search(a) -> int:
    from PIL import Image
    specs = {s["slug"]: s for s in load_specs()}
    sidecar = json.loads(POSTER_T.read_text(encoding="utf-8")) if POSTER_T.exists() else {}
    for slug in a.slugs:
        spec = specs[slug]
        theirs = _load_gray(poster_path(slug), (480, 270))
        t0 = spec.get("poster_t", spec["frame_sec"])
        n = 13 if is_3d(spec) else a.max_frames
        step = max(1.0 / spec["fps"], 6.0 / max(n - 1, 1))
        lo = max(0.0, t0 - 3.0)
        times = []
        x = lo
        while x <= min(spec["dur"], t0 + 3.0) + 1e-9 and len(times) < n + 1:
            times.append(round(x, 3))
            x += step
        best = (-1.0, t0, spec.get("poster_q", ""))
        for q in dict.fromkeys([spec.get("poster_q", ""), "nosub=1", "nosubs=1"]):
            tmp = PROJ / "search" / slug
            tmp.mkdir(parents=True, exist_ok=True)
            for f in tmp.glob("*.jpg"):
                f.unlink()
            r = search_stills(spec, tmp, times, q)
            if r.returncode != 0:
                print(slug, "search render failed:", reason_of(r.stderr), flush=True)
                continue
            for f in sorted(tmp.glob("*.jpg")):
                im = Image.open(f).convert("L").resize((480, 270), Image.LANCZOS)
                import numpy as np
                v = ssim_gray(np.asarray(im, dtype=np.float64), theirs)
                if v > best[0]:
                    best = (v, float(f.stem.rsplit("_", 1)[-1]), q)
            if best[0] >= SSIM_PASS:
                break
        sidecar = json.loads(POSTER_T.read_text(encoding="utf-8")) if POSTER_T.exists() else {}   # parallel searches merge
        sidecar[slug] = {"t": best[1], "q": best[2], "ssim_480": round(best[0], 4), "frames": len(times)}
        print(slug, sidecar[slug], flush=True)
        POSTER_T.write_text(json.dumps(sidecar, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return 0


# ---- contact sheet
def cmd_sheet(a) -> int:
    from PIL import Image, ImageDraw
    rows = read_tsv(Path(a.tsv))
    items = [(s["slug"], rows.get(s["slug"], {})) for s in load_specs() if (PROJ / "stills" / f"{s['slug']}.jpg").exists()]
    tw, th, cols = 160, 90, 4
    lab = 14
    n = len(items)
    rws = math.ceil(n / cols)
    sheet = Image.new("RGB", (cols * (2 * tw + 6), rws * (th + lab)), (24, 24, 24))
    d = ImageDraw.Draw(sheet)
    for i, (slug, r) in enumerate(items):
        x, y = (i % cols) * (2 * tw + 6), (i // cols) * (th + lab)
        ours = Image.open(PROJ / "stills" / f"{slug}.jpg").convert("RGB").resize((tw, th), Image.LANCZOS)
        sheet.paste(ours, (x, y + lab))
        if poster_path(slug).exists():
            sheet.paste(Image.open(poster_path(slug)).convert("RGB").resize((tw, th), Image.LANCZOS), (x + tw, y + lab))
        d.text((x + 2, y + 1), f"{slug} {r.get('ssim', '')} {r.get('result', '')}", fill=(230, 230, 230))
    out = PROJ / "stills" / "contact_all.jpg"
    sheet.save(out, quality=80)
    print(out, sheet.size, n)
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("run")
    p.add_argument("--slugs")
    p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--tsv", default=str(PROJ / "re" / "A2.tsv"))
    p.set_defaults(fn=cmd_run)
    p = sub.add_parser("search")
    p.add_argument("slugs", nargs="+")
    p.add_argument("--max-frames", type=int, default=150)
    p.set_defaults(fn=cmd_search)
    p = sub.add_parser("sheet")
    p.add_argument("--tsv", default=str(PROJ / "re" / "A2.tsv"))
    p.set_defaults(fn=cmd_sheet)
    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
