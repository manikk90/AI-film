#!/usr/bin/env python3
"""Run the vendored rea-video CLI (third_party/rea-video, Apache-2.0) the studio way.

    python3 studio/rea_video.py projects/<slug> decompose <video file or URL> -o projects/<slug>/re/rea --lang en
    python3 studio/rea_video.py projects/<slug> review projects/<slug>/re/rea
    python3 studio/rea_video.py projects/<slug> plan projects/<slug>/re/rea --model minimax-h3

What it adds on top of `rea-video`:
- Holds the project's lock (`aifilm.core.project_lock`) for the whole run, so two agents or a retry cannot write the
  same breakdown at once.
  (The breakdown is written in place: it records absolute paths that later steps read, so it cannot be built in a
  scratch folder and moved. After a failed run, re-run `decompose` into the same folder before reviewing it.)
- A video link (http/https) is downloaded first with yt-dlp into `<project>/re/evidence/` and the local file is passed
  on; rea-video itself would treat the link as a file path.
- Remake planning (`plan`, `remake-plan`, `remake-run`, `capsule-draft`) runs only when the chosen model's limits are
  backed by the vendor or a dated direct test. Entries the upstream map marks `basis: third-party` or `knowledge` are
  refused until someone checks the official docs and saves a dated entry with `basis: vendor` (or `user` for a direct
  test) in ~/.rea-video/capabilities/models/<id>.yaml (AGENTS.md: tool limits need official docs or a dated test).
"""
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from aifilm.core import ProductionError, project_lock  # noqa: E402

BUNDLED_MODELS = REPO / "third_party" / "rea-video" / "rea_video" / "capabilities" / "models"
USER_MODELS = Path(os.environ.get("REA_VIDEO_HOME", Path.home() / ".rea-video")) / "capabilities" / "models"
TRUSTED_BASIS = {"vendor", "user"}
GATED = {"plan", "remake-plan", "remake-run", "capsule-draft"}
TAKES_VIDEO = {"decompose", "survey", "stems", "probe", "tiles", "moments", "drive"}
URL = re.compile(r"^https?://", re.I)


def tool(name, env):
    found = os.environ.get(env) or shutil.which(name)
    if not found:
        raise ProductionError(f"{name} is not installed (see .claude/skills/rea-video/SKILL.md, Studio notes)")
    return found


def option(args, *names):
    for i, a in enumerate(args):
        for n in names:
            if a == n and i + 1 < len(args):
                return args[i + 1]
            if a.startswith(n + "="):
                return a.split("=", 1)[1]
    return None


def fetch_url(url, project):
    folder = project / "re" / "evidence"
    folder.mkdir(parents=True, exist_ok=True)
    out = subprocess.run([tool("yt-dlp", "REA_VIDEO_YTDLP"), "--no-playlist", "-f", "mp4/best",
                          "-o", str(folder / "source.%(ext)s"), "--print", "after_move:filepath", url],
                         capture_output=True, text=True)
    if out.returncode:
        raise ProductionError(f"could not download {url}: {out.stderr.strip()[-400:]}")
    lines = [ln for ln in out.stdout.splitlines() if ln.strip()]
    path = Path(lines[-1].strip()) if lines else None
    if not path or not path.is_file():
        raise ProductionError(f"yt-dlp finished but no file was found for {url}")
    return str(path)


def yaml_module():
    try:
        import yaml
    except ImportError as exc:
        raise ProductionError("PyYAML is missing; install rea-video (it brings PyYAML) or `pip install pyyaml`") from exc
    return yaml


def load_models():
    """Every model entry, the user's own files overriding the bundled ones by id."""
    yaml = yaml_module()
    models = {}
    for folder in (BUNDLED_MODELS, USER_MODELS):
        for f in sorted(folder.glob("*.yaml")) if folder.is_dir() else []:
            data = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
            entries = data.get("models", data if isinstance(data, list) else [data])
            for m in entries or []:
                if isinstance(m, dict) and m.get("id"):
                    models[str(m["id"]).lower()] = m
    return models


def chosen_model(args, sub):
    model = option(args, "--model")
    if model:
        return model
    yaml = yaml_module()
    target = next((a for a in args if not a.startswith("-")), None)
    if target:
        intent = Path(target) / "remake" / "intent.yaml"
        if intent.is_file():
            model = (yaml.safe_load(intent.read_text(encoding="utf-8")) or {}).get("model")
    if not model:
        raise ProductionError(f"{sub}: name the model (--model <id> or `model:` in remake/intent.yaml) so its "
                              "limits can be checked")
    return model


def check_model(model):
    models = load_models()
    key = str(model).lower()
    entry = models.get(key) or next((m for m in models.values() if str(m.get("name", "")).lower() == key), None)
    if not entry:
        raise ProductionError(f"model {model!r} is not in the capability map; check its official docs and save a dated "
                              f"entry in {USER_MODELS}/<id>.yaml first")
    verified = entry.get("verified") or {}
    basis, date = verified.get("basis"), verified.get("date")
    if basis not in TRUSTED_BASIS or not date:
        raise ProductionError(
            f"model {entry['id']!r}: limits are basis={basis or 'unknown'}, not official docs or a dated test. "
            f"Check the vendor's current docs, then save the entry with verified: {{date: <today>, basis: vendor}} "
            f"and its sources in {USER_MODELS}/{entry['id']}.yaml")
    return entry


def run(project, args):
    project = Path(project).resolve()
    if not project.is_dir():
        raise ProductionError(f"project folder not found: {project}")
    if not args:
        raise ProductionError("give a rea-video subcommand, e.g. decompose <video> -o <project>/re/rea")
    sub, rest = args[0], list(args[1:])
    cli = tool("rea-video", "REA_VIDEO_BIN")
    with project_lock(project):
        if sub in GATED:
            check_model(chosen_model(rest, sub))
        if sub in TAKES_VIDEO:
            i = next((n for n, a in enumerate(rest) if not a.startswith("-")), None)
            if i is not None and URL.match(rest[i]):
                rest[i] = fetch_url(rest[i], project)
        return subprocess.run([cli, sub, *rest]).returncode


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    try:
        return run(argv[0], argv[1:])
    except ProductionError as exc:
        print(f"rea_video: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
