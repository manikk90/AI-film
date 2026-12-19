# rust-blender-mcp in the studio

- **Source:** github.com/EL4CTEO/rust-blender-mcp, release v0.6.0 (commit 7c11615, "Pin the bridge checksums of v0.6.0"). Apache-2.0, `LICENSE` copied here.
- **Owner request:** 2026-12-19, "https://github.com/EL4CTEO/rust-blender-mcp.git isko install kro".
- **What it is:** an MCP server, written in Rust, that lets Claude drive a running or headless Blender (4.2+). It has 21 typed tools:
  - `scene`, `inspect`, `look` and `measure`
  - `object`, `modifier`, `mesh_edit` and `set`
  - `material`, `nodes`, `uv` and `bake`
  - `assets` (Poly Haven, Sketchfab, Poly Pizza)
  - `animate`, `stage` and `render`
  - `file`, `undo`, `session`, `exec` and `batch`

  It also has 4 prompts and 3 resources.
- **What is vendored:** only this note and the licence. No upstream code is copied into the repo. The binary is built from crates.io.

## Install (done by `bash studio/setup_env.sh`)
1. `cargo install --locked rust-blender-mcp@0.6.0`, which builds the server. Without cargo, the script uses `npm install -g @el4cteo/rust-blender-mcp@0.6.0`.
2. The Blender bridge library (`bmcp_bridge-linux-x64.so`) comes from the v0.6.0 GitHub release. Before use, it is checked against the SHA-256 pinned in the crate (`936818707070041ad803720e8ce6e93eef49cf03b4c20e92d64a9c9109a422c2`) and placed next to the binary as `libbmcp_bridge.so`.
   - Why the script downloads it with curl: the server's own download uses rustls with built-in roots, so it rejects the cloud proxy's certificate with `UnknownIssuer`. curl uses the system CA bundle.
   - A file that does not match the pin is not installed.
3. `rust-blender-mcp install` adds and enables the "Blender MCP (Rust)" extension in Blender. It also keeps a stable copy in `~/.local/share/rust-blender-mcp/bin/`, which the script links to `/usr/local/bin/rust-blender-mcp`.
4. Claude Code reads `.mcp.json` (server `blender`, `--exec guarded`). Approve the project server once when Claude Code asks.

To check an install:

    python3 studio/blender_mcp.py check

To run a headless render through MCP:

    python3 studio/blender_mcp.py smoke [--out DIR]

## Checked in the cloud session (2026-12-19, Blender 4.5.18 LTS, Linux x64)
- `cargo install` built 0.6.0 in about 2 minutes. `doctor` reported Blender, the extension and the bridge all ok.
- `blender_mcp.py smoke` did the following over stdio:
  - listed all 21 tools
  - launched a headless Blender
  - created a cube and gave it a Principled material
  - ran `stage` (iso camera, studio light, ground plane)
  - rendered a 320x180 Cycles PNG: 67 KB, a correct image, about 1.5 s in all
- Not checked here:
  - the GUI and viewport tools (`look` screenshots of an open window)
  - the `assets` imports (they need network access to the libraries, and keys for Sketchfab and Poly Pizza)
  - upstream's full e2e suite

## Studio rules on top
- **Gates first.** Blender work for a film starts only after the story and script gates (G1/G2), and shots follow the approved storyboard (G3). The MCP is a tool for the crew and the Director, not a way around a gate.
- **Exec stays `guarded`.**
  - Use `--exec full` only for a one-off job the owner asks for in their own words. Never set it in `.mcp.json`.
  - Use `--read-only` for review sessions.
- **Keys:**
  - Sketchfab and Poly Pizza keys go only in the env vars `BMCP_SKETCHFAB_TOKEN` and `BMCP_POLYPIZZA_KEY`, or in Blender's own MCP panel on the owner's machine.
  - Never put a key in chat, in files or in `.mcp.json`.
- **Asset rights:**
  - Poly Haven is CC0.
  - Sketchfab and Poly Pizza models each carry their own licence: CC-BY needs credit, and NonCommercial is never used.
  - Record every model in the project's `CREDITS.md` with its link and licence, as `3d-documentary` §4 asks.
- **Renders:** long renders still run as background Blender jobs with a status file (`3d-documentary` §5). The MCP `render` tool is for stills, test frames and short ranges.
- **Never post.** The owner publishes.

## Known limits
- The server's own bridge download fails behind the cloud proxy (see Install step 2).
- `.mcp.json` names `rust-blender-mcp` on `PATH`. In a container without the setup script, the server fails to connect and nothing else breaks.
- Blender 4.2 or newer is required. `setup_env.sh` installs 4.5 LTS.
