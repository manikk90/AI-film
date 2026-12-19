"""Checks for the rust-blender-mcp wiring (.mcp.json, setup, docs) and studio/blender_mcp.py.

The smoke test runs against a synthetic fake server (a test fixture, not Blender): it speaks MCP over stdio and
writes a tiny PNG where `render` asks, so the client logic is covered in CI without Blender.
"""
from __future__ import annotations

import json
import os
import re
import stat
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "studio" / "blender_mcp.py"
PIN = "936818707070041ad803720e8ce6e93eef49cf03b4c20e92d64a9c9109a422c2"

FAKE_SERVER = textwrap.dedent('''\
    #!{python}
    """Synthetic fixture: a fake rust-blender-mcp for tests. Not Blender."""
    import json, struct, sys, zlib
    TOOLS = ["scene","inspect","look","measure","object","modifier","mesh_edit","set","material","nodes","uv",
             "bake","assets","animate","stage","render","file","undo","session","exec","batch"]
    def png(w=64, h=36):
        raw = b"".join(b"\\x00" + bytes([200, 90, 30]) * w for _ in range(h))
        def chunk(t, d): return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
        return (b"\\x89PNG\\r\\n\\x1a\\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(raw, 0)) + chunk(b"IEND", b""))
    calls = []
    for line in sys.stdin:
        msg = json.loads(line)
        if "id" not in msg:
            continue
        m, p = msg["method"], msg.get("params", {{}})
        if m == "initialize":
            res = {{"serverInfo": {{"name": "rust-blender-mcp", "version": "0.6.0"}}, "capabilities": {{}}}}
        elif m == "tools/list":
            res = {{"tools": [{{"name": t}} for t in TOOLS]}}
        else:
            name, args = p["name"], p.get("arguments", {{}})
            calls.append(name)
            if name == "render":
                open(args["output"], "wb").write(png())
            res = {{"content": [{{"type": "text", "text": "ok " + name}}], "isError": name == "{fail_tool}"}}
        print(json.dumps({{"jsonrpc": "2.0", "id": msg["id"], "result": res}}), flush=True)
''')


def fake_bin(tmp: Path, fail_tool: str = "") -> Path:
    exe = tmp / "bin" / "rust-blender-mcp"
    exe.parent.mkdir(parents=True)
    exe.write_text(FAKE_SERVER.format(python=sys.executable, fail_tool=fail_tool))
    exe.chmod(exe.stat().st_mode | stat.S_IXUSR)
    return exe.parent


def run_script(bin_dir: Path, *args: str) -> subprocess.CompletedProcess:
    env = dict(os.environ, PATH=f"{bin_dir}{os.pathsep}{os.environ.get('PATH', '')}")
    return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True, env=env, timeout=60)


class WiringTest(unittest.TestCase):
    def test_licence_and_source(self):
        lic = (ROOT / "third_party/rust-blender-mcp/LICENSE").read_text()
        self.assertIn("Apache License", lic)
        note = (ROOT / "third_party/rust-blender-mcp/STUDIO_IMPORT.md").read_text()
        for needle in ("github.com/EL4CTEO/rust-blender-mcp", "v0.6.0", "7c11615", PIN, "2026-12-19",
                       "guarded", "CREDITS.md", "BMCP_SKETCHFAB_TOKEN"):
            self.assertIn(needle, note)

    def test_mcp_json_is_guarded_and_keyless(self):
        cfg = json.loads((ROOT / ".mcp.json").read_text())
        srv = cfg["mcpServers"]["blender"]
        self.assertEqual(srv["command"], "rust-blender-mcp")
        args = srv.get("args", [])
        self.assertEqual(args[args.index("--exec") + 1], "guarded")
        self.assertNotIn("full", args)
        raw = (ROOT / ".mcp.json").read_text().lower()
        for secret in ("token", "key", "env"):
            self.assertNotIn(secret, raw)

    def test_setup_pins_version_and_bridge(self):
        sh = (ROOT / "studio/setup_env.sh").read_text()
        self.assertIn("BMCP_VER=0.6.0", sh)
        self.assertIn(f"BMCP_BRIDGE_SHA={PIN}", sh)
        self.assertRegex(sh, r'sha256sum /tmp/bmcp_bridge\.so .*= "\$BMCP_BRIDGE_SHA"')
        self.assertEqual(subprocess.run(["bash", "-n", str(ROOT / "studio/setup_env.sh")]).returncode, 0)

    def test_docs_wired(self):
        for path, needle in (("AGENTS.md", "Blender MCP (owner request, 2026-12-19)"),
                             ("studio/README.md", "**Blender MCP (Claude drives Blender):**"),
                             ("studio/LEARNINGS.md", "isko install kro"),
                             (".claude/skills/3d-documentary/SKILL.md", "**Blender MCP:**"),
                             ("studio/check_env.py", '"rust-blender-mcp"')):
            self.assertIn(needle, (ROOT / path).read_text(), path)
        learn = (ROOT / "studio/LEARNINGS.md").read_text()
        self.assertIsNone(re.search(r"\)- \d{4}-\d{2}-\d{2} · ", learn), "two LEARNINGS entries share a line")


class SmokeClientTest(unittest.TestCase):
    def test_smoke_against_fake_server(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            out = run_script(fake_bin(tmp), "smoke", "--out", str(tmp / "out"))
            self.assertEqual(out.returncode, 0, out.stderr)
            self.assertIn("ok: 21 tools", out.stdout)
            self.assertTrue((tmp / "out" / "smoke.png").read_bytes().startswith(b"\x89PNG"))

    def test_tool_error_exits_2(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            out = run_script(fake_bin(tmp, fail_tool="stage"), "smoke", "--out", str(tmp / "out"))
            self.assertEqual(out.returncode, 2)
            self.assertIn("stage failed", out.stderr)


if __name__ == "__main__":
    unittest.main()
