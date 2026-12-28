#!/usr/bin/env python3
"""The studio's open-source video toolbox: the 18 tools of studio/video_tools.json (owner request, 2026-12-07).

    python3 studio/video_tools.py list                      # what each tool does, licence, what was verified
    python3 studio/video_tools.py doctor [--json]           # which tools are installed here
    python3 studio/video_tools.py install <id ...>|--all [--dry-run]
    python3 studio/video_tools.py where <id>                # the python, repo and weight paths to run it with
    python3 studio/video_tools.py allow <id> --project projects/<slug> --words "<owner's exact words>"
    python3 studio/video_tools.py can-use <id> [--project projects/<slug>]   # exit 0 = allowed, 1 = not

Tools that clash with the studio's Python (pinned torch or numpy) get their own venv under ~/.cache/aifilm/venvs/<id>;
cloned repos go to ~/.cache/aifilm/repos/<id>, weights to ~/.cache/aifilm/weights/<id>. Licence `nc` (non-commercial)
tools need the owner's recorded words per project before use (`allow`); nothing auto-approves them.
Standard library only. Exit codes: 0 ok, 1 a check failed or a tool is not allowed, 2 bad input.
"""
from __future__ import annotations

import argparse
import datetime
import importlib.util
import json
import os
import platform
import shutil
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REGISTRY = HERE / "video_tools.json"
RIGHTS = "video_tools_rights.json"   # per project: the owner's words allowing an nc tool
USES = {"ok": "commercial use allowed", "agpl": "AGPL-3.0: outputs are ours; never ship modified tool code",
        "nc": "non-commercial only: needs the owner's recorded words for this project"}


class Bad(Exception):
    pass


def load(path=REGISTRY):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return data, {t["id"]: t for t in data["tools"]}


def cache(data):
    return Path(os.path.expanduser(os.environ.get("AIFILM_CACHE", data["cache"])))


def tool(tools, tid):
    if tid not in tools:
        raise Bad("unknown tool {!r}; known: {}".format(tid, ", ".join(sorted(tools))))
    return tools[tid]


def venv_python(data, tid):
    return cache(data) / "venvs" / tid / "bin" / "python"


def status(data, t):
    """(installed, how) for one tool, judged only from what is on this machine."""
    c = t["check"]
    if c.get("app"):
        return None, "owner's machine (not for agents)"
    if "cmd" in c:
        path = shutil.which(c["cmd"])
        return bool(path), path or "{} not on PATH".format(c["cmd"])
    if "venv" in c:
        py = venv_python(data, c["venv"])
        if not py.exists():
            return False, "no venv {}".format(py.parent.parent)
        ok = subprocess.run([str(py), "-c", "import importlib.util,sys; sys.exit(0 if importlib.util.find_spec({!r}) else 1)"
                             .format(c["module"])], capture_output=True).returncode == 0
        return ok, str(py) if ok else "{} missing in {}".format(c["module"], py)
    if "module" in c:
        ok = importlib.util.find_spec(c["module"]) is not None
        return ok, sys.executable if ok else "python module {} missing".format(c["module"])
    if "repo" in c:
        repo = cache(data) / "repos" / c["repo"]
        need = repo / c["file"] if c.get("file") else repo
        return need.exists(), str(need) if need.exists() else "{} missing".format(need)
    raise Bad("tool {} has no check".format(t["id"]))


def cpu_torch_index():
    """Linux without an NVIDIA driver: the CPU wheels (the default PyPI torch pulls ~2.5 GB of CUDA)."""
    return platform.system() == "Linux" and not shutil.which("nvidia-smi")


def pip_cmds(python, inst):
    spec, nodeps, index = inst.get("spec", []), set(inst.get("no_deps", [])), inst.get("index", {})
    base = [python, "-m", "pip", "install", "-q", "--no-cache-dir"]
    if inst.get("no_build_isolation"):
        base.append("--no-build-isolation")
    cmds = []
    for pkg in spec:
        extra = []
        if pkg in nodeps:
            extra.append("--no-deps")
        if pkg in index and cpu_torch_index():
            extra += ["--index-url", index[pkg]]
        cmds.append(base + extra + [pkg])
    return cmds


def new_venv(path, python, uv_version=None):
    """(steps that create the venv, the pip command inside it). uv also fetches a missing Python version."""
    py = str(path / "bin" / "python")
    uv = uv_version and shutil.which("uv")
    steps = []
    if not Path(py).exists():   # safe to re-run: an existing venv is reused
        steps.append(["uv", "venv", "-q", "--python", uv_version, str(path)] if uv else [python, "-m", "venv", str(path)])
    pip = ["uv", "pip", "install", "-q", "--no-cache", "--python", py] if uv else [py, "-m", "pip", "install", "-q", "--no-cache-dir"]
    return steps, pip


def plan(data, t):
    """The exact commands (lists) and downloads that install one tool. Nothing runs here."""
    inst, steps, root = t["install"], [], cache(data)
    kind = inst["kind"]
    if kind == "system":   # a system package may need an admin password: printed for the owner, never run here
        if not shutil.which(t["check"]["cmd"]):
            how = "brew install " + inst["brew"] if shutil.which("brew") else "sudo apt-get install -y " + inst["apt"]
            steps.append({"note": "system package, run it yourself: " + how})
    elif kind == "pip":
        steps += pip_cmds(sys.executable, inst)
    elif kind == "venv":
        v = root / "venvs" / t["id"]
        py = str(v / "bin" / "python")
        made, pip = new_venv(v, "python{}".format(inst["python"]), inst["python"])
        steps += made
        if inst.get("torch"):
            steps.append(pip + inst["torch"] + (["--index-url", "https://download.pytorch.org/whl/cpu"] if cpu_torch_index() else []))
        steps.append(pip + inst["spec"])
        for pkg in t.get("drop", []):
            steps.append((["uv", "pip", "uninstall", "-q", "--python", py] if shutil.which("uv") else [py, "-m", "pip", "uninstall", "-y", "-q"]) + [pkg])
        for res in t.get("nltk", []):
            steps.append({"env": {"NLTK_ALLOW_PROXIED_URLOPEN": "1"}, "cmd": [py, "-m", "nltk.downloader", "-q", "-d", str(v / "nltk_data"), res]})
    elif kind == "repo":
        repo = root / "repos" / t["id"]
        if not repo.exists():
            steps.append(["git", "clone", "-q", "--depth", "1", inst["url"], str(repo)])
        if inst.get("requirements"):   # their pins would break the studio's Python: a venv of their own
            want = inst.get("python")   # old torch pins have no wheels for the newest Python
            made, pip = new_venv(root / "venvs" / t["id"], "python{}".format(want) if want else sys.executable, want)
            steps += made
            if inst.get("torch"):   # before the requirements, so they do not pull a newer or CUDA build
                steps.append(pip + inst["torch"] + (["--index-url", "https://download.pytorch.org/whl/cpu"] if cpu_torch_index() else []))
            for req in inst["requirements"]:
                steps.append(pip + ["-r", str(repo / req)])
        for rel, text in inst.get("files", {}).items():   # files the repo's own setup would generate
            steps.append({"write": str(repo / rel), "text": text})
    elif kind == "app":
        steps.append({"note": inst["steps"]})
    else:
        raise Bad("tool {}: unknown install kind {}".format(t["id"], kind))
    for w in t.get("weights", []):
        if w.get("dest"):
            dest = Path(os.path.expanduser(w["dest"]))
        elif w.get("unzip_to_repo"):
            dest = root / "repos" / t["id"]
        elif w.get("repo_subdir"):   # where the repo's own scripts look for them
            dest = root / "repos" / t["id"] / w["repo_subdir"]
        else:
            dest = root / "weights" / t["id"]
        steps.append({"download": w["url"], "to": str(dest / (Path(w["url"].split("?")[0]).name if not w.get("unzip_to_repo") else "weights.zip")),
                      "unzip": bool(w.get("unzip") or w.get("unzip_to_repo"))})
    return [s if isinstance(s, dict) else {"cmd": [a for a in s if a != ""]} for s in steps]


def run_step(step, dry):
    if "note" in step:
        print("  manual: " + step["note"])
        return
    if "write" in step:
        print("  write " + step["write"])
        if not dry:
            Path(step["write"]).write_text(step["text"], encoding="utf-8")
        return
    if "download" in step:
        to = Path(step["to"])
        print("  download {} -> {}".format(step["download"], to))
        if dry or (to.exists() and to.stat().st_size > 0):
            return
        to.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(step["download"], headers={"User-Agent": "aifilm-video-tools"})
        with urllib.request.urlopen(req, timeout=600) as r, open(to, "wb") as f:   # noqa: S310 (registry URLs only)
            shutil.copyfileobj(r, f)
        if step["unzip"]:
            with zipfile.ZipFile(to) as z:
                z.extractall(to.parent)
        return
    print("  $ " + " ".join(step["cmd"]))
    if not dry:
        env = dict(os.environ, **step.get("env", {}))
        subprocess.run(step["cmd"], check=True, env=env)


def install(data, tools, ids, dry=False):
    failed = []
    for tid in ids:
        t = tool(tools, tid)
        env = t["install"].get("env", {})
        print("== {} ({})".format(tid, t["licence"]))
        try:
            for step in plan(data, t):
                if env and "cmd" in step:
                    step = dict(step, env=dict(env, **step.get("env", {})))
                run_step(step, dry)
        except (subprocess.CalledProcessError, OSError) as exc:
            print("  FAILED: {}".format(exc))
            failed.append(tid)
    if failed:
        print("failed: " + ", ".join(failed))
    return 1 if failed else 0


def rights_file(project):
    return Path(project) / RIGHTS


def can_use(t, project=None):
    """(allowed, reason). ok and agpl tools always; nc tools only with the owner's recorded words for this project."""
    if t["use"] != "nc":
        return True, USES[t["use"]]
    if not project:
        return False, "{}: {}; pass --project".format(t["id"], USES["nc"])
    try:
        rec = json.loads(rights_file(project).read_text(encoding="utf-8")).get(t["id"])
    except (OSError, ValueError):
        rec = None
    if isinstance(rec, dict) and str(rec.get("words", "")).strip():
        return True, "allowed by the owner on {}: \"{}\"".format(rec.get("date"), rec["words"])
    return False, "{}: {}. Ask the owner; record with: video_tools.py allow {} --project {} --words \"...\"".format(
        t["id"], USES["nc"], t["id"], project)


def allow(t, project, words):
    if t["use"] != "nc":
        raise Bad("{} needs no permission ({})".format(t["id"], USES[t["use"]]))
    if not words or not words.strip():
        raise Bad("--words must be the owner's own words; nothing auto-approves a non-commercial tool")
    path = rights_file(project)
    if not Path(project).is_dir():
        raise Bad("project folder {} does not exist".format(project))
    try:
        rec = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        rec = {}
    rec[t["id"]] = {"words": words.strip(), "date": datetime.date.today().isoformat(), "licence": t["licence"]}
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(rec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(path)   # atomic
    return path


def where(data, t):
    out = {"id": t["id"], "licence": t["licence"], "use": USES[t["use"]]}
    c, root = t["check"], cache(data)
    if "venv" in c:
        out["python"] = str(venv_python(data, c["venv"]))
    elif "module" in c:
        out["python"] = sys.executable
    if "cmd" in c:
        out["cmd"] = shutil.which(c["cmd"]) or c["cmd"]
    if "repo" in c:
        out["repo"] = str(root / "repos" / c["repo"])
    if t.get("weights"):
        out["weights"] = str(root / "weights" / t["id"])
    if t.get("hook"):
        out["studio_hook"] = t["hook"]
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description="The studio's open-source video toolbox (studio/video_tools.json).")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    d = sub.add_parser("doctor")
    d.add_argument("--json", action="store_true")
    i = sub.add_parser("install")
    i.add_argument("ids", nargs="*")
    i.add_argument("--all", action="store_true")
    i.add_argument("--dry-run", action="store_true")
    w = sub.add_parser("where")
    w.add_argument("id")
    a = sub.add_parser("allow")
    a.add_argument("id")
    a.add_argument("--project", required=True)
    a.add_argument("--words", required=True)
    u = sub.add_parser("can-use")
    u.add_argument("id")
    u.add_argument("--project")
    args = p.parse_args(argv)
    try:
        data, tools = load()
        if args.cmd == "list":
            for t in data["tools"]:
                print("{:<20} {:<9} {:<5} {}".format(t["id"], t["stage"], t["use"], t["job"]))
                print("{:<36} {}".format("", t["verified"]))
            return 0
        if args.cmd == "doctor":
            rows = []
            for t in data["tools"]:
                ok, how = status(data, t)
                rows.append({"id": t["id"], "installed": ok, "where": how, "use": t["use"]})
            if args.json:
                print(json.dumps(rows, indent=2))
            else:
                for r in rows:
                    mark = {True: "ok     ", False: "MISSING", None: "app    "}[r["installed"]]
                    print("{} {:<20} {:<5} {}".format(mark, r["id"], r["use"], r["where"]))
            return 0
        if args.cmd == "install":
            ids = [t["id"] for t in data["tools"]] if args.all else args.ids
            if not ids:
                raise Bad("name the tools to install, or --all")
            for tid in ids:
                tool(tools, tid)
            return install(data, tools, ids, args.dry_run)
        if args.cmd == "where":
            print(json.dumps(where(data, tool(tools, args.id)), indent=2))
            return 0
        if args.cmd == "allow":
            print("recorded in {}".format(allow(tool(tools, args.id), args.project, args.words)))
            return 0
        if args.cmd == "can-use":
            ok, why = can_use(tool(tools, args.id), args.project)
            print(why)
            return 0 if ok else 1
    except Bad as exc:
        print("error: {}".format(exc), file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    sys.exit(main())
