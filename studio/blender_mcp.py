#!/usr/bin/env python3
"""Rust Blender MCP helper: check the install and run a headless smoke render.

    python3 studio/blender_mcp.py check            # binary, bridge, extension, Blender (runs `doctor`)
    python3 studio/blender_mcp.py smoke [--out DIR] # MCP over stdio: cube + material + stage + render

The server itself (github.com/EL4CTEO/rust-blender-mcp, Apache-2.0) is installed by
`bash studio/setup_env.sh` and registered for Claude Code in `.mcp.json`. See
`third_party/rust-blender-mcp/STUDIO_IMPORT.md`. Errors exit with code 2.
"""
from __future__ import annotations

import argparse
import json
import os
import queue
import shutil
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

BINARY = "rust-blender-mcp"
PROTOCOL = "2025-06-18"


def find_binary() -> str | None:
    found = shutil.which(BINARY)
    if found:
        return found
    for cand in (Path.home() / ".local/share/rust-blender-mcp/bin" / BINARY,
                 Path.home() / ".cargo/bin" / BINARY):
        if cand.is_file():
            return str(cand)
    return None


def fail(msg: str) -> None:
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(2)


class Mcp:
    """Minimal MCP stdio client: one JSON message per line."""

    def __init__(self, binary: str, args: list[str]):
        env = dict(os.environ)
        # Asset-library keys never reach a smoke run.
        for var in ("BMCP_SKETCHFAB_TOKEN", "BMCP_POLYPIZZA_KEY"):
            env.pop(var, None)
        self.proc = subprocess.Popen([binary, *args], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=subprocess.DEVNULL, text=True, env=env)
        self.replies: queue.Queue = queue.Queue()
        threading.Thread(target=self._read, daemon=True).start()
        self.next_id = 1
        init = self.request("initialize", {"protocolVersion": PROTOCOL, "capabilities": {},
                                           "clientInfo": {"name": "ai-film-smoke", "version": "1"}})
        if init.get("result", {}).get("serverInfo", {}).get("name") != BINARY:
            fail(f"unexpected initialize reply: {init}")
        self.send({"jsonrpc": "2.0", "method": "notifications/initialized"})

    def _read(self) -> None:
        for line in self.proc.stdout:
            try:
                self.replies.put(json.loads(line))
            except ValueError:
                continue

    def send(self, msg: dict) -> None:
        self.proc.stdin.write(json.dumps(msg) + "\n")
        self.proc.stdin.flush()

    def request(self, method: str, params: dict, timeout: float = 300) -> dict:
        rid = self.next_id
        self.next_id += 1
        self.send({"jsonrpc": "2.0", "id": rid, "method": method, "params": params})
        while True:
            try:
                msg = self.replies.get(timeout=timeout)
            except queue.Empty:
                fail(f"no reply to {method} within {timeout:.0f}s")
            if msg.get("id") == rid:
                return msg

    def call(self, tool: str, args: dict) -> dict:
        reply = self.request("tools/call", {"name": tool, "arguments": args})
        result = reply.get("result") or {}
        text = " ".join(c.get("text", "") for c in result.get("content", []) if c.get("type") == "text")
        if "error" in reply or result.get("isError"):
            fail(f"{tool} failed: {reply.get('error') or text[:400]}")
        return {"text": text, "data": result.get("structuredContent") or {}}

    def close(self) -> None:
        try:
            self.proc.stdin.close()
            self.proc.wait(timeout=20)
        except (OSError, subprocess.TimeoutExpired):
            self.proc.kill()


def cmd_check(_args) -> int:
    binary = find_binary()
    if not binary:
        fail(f"{BINARY} not found; run `bash studio/setup_env.sh`")
    out = subprocess.run([binary, "doctor"], capture_output=True, text=True, timeout=180)
    print(out.stdout.strip() or out.stderr.strip())
    return 0 if out.returncode == 0 and "[fail]" not in out.stdout.lower() else 2


def cmd_smoke(args) -> int:
    binary = find_binary()
    if not binary:
        fail(f"{BINARY} not found; run `bash studio/setup_env.sh`")
    out_dir = Path(args.out or tempfile.mkdtemp(prefix="blender_mcp_smoke_")).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    png = out_dir / "smoke.png"
    mcp = Mcp(binary, ["--exec", "guarded"])
    try:
        tools = {t["name"] for t in mcp.request("tools/list", {})["result"]["tools"]}
        need = {"session", "object", "material", "stage", "render"}
        if not need <= tools:
            fail(f"missing tools: {sorted(need - tools)}")
        mcp.call("session", {"action": "launch", "headless": True})
        mcp.call("object", {"action": "create", "kind": "cube", "name": "Smoke_Box", "location": [0, 0, 1]})
        mcp.call("material", {"name": "Smoke_Paint", "base_color": [0.9, 0.35, 0.1], "roughness": 0.4,
                              "objects": ["Smoke_Box"]})
        mcp.call("stage", {"targets": ["Smoke_Box"], "camera": "iso", "lighting": "studio", "ground": "plane",
                           "resolution": [320, 180]})
        mcp.call("render", {"engine": "CYCLES", "resolution": [320, 180], "samples": 8, "output": str(png)})
        mcp.call("session", {"action": "close"})
    finally:
        mcp.close()
    if not png.is_file() or png.stat().st_size < 1000 or not png.read_bytes().startswith(b"\x89PNG"):
        fail(f"render did not write a real PNG at {png}")
    print(f"ok: {len(tools)} tools; rendered {png} ({png.stat().st_size} bytes)")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    sm = sub.add_parser("smoke")
    sm.add_argument("--out")
    args = ap.parse_args(argv)
    return {"check": cmd_check, "smoke": cmd_smoke}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
