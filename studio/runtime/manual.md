# Studio runtime recovery · 18 December 2026

This recovery kit targets a fresh Linux x86_64 workspace with Python 3.12, Git, npm, uv, curl and FFmpeg. It contains source revisions, package pins, checks and selected test evidence. Binaries, model weights, private files and credentials are excluded. Restoring requires network and disk. Copy studio/runtime to an empty directory outside your checkout. Run commands from there. Before depth or QC, run `python fixture.py` once to create a synthetic test image. Package licenses and model terms apply individually.

| Command | Expected check or limitation |
|---|---|
| python restore.py web | HyperFrames and Remotion CLI packages, Babylon NullEngine mesh, Rapier gravity, Spark import. GPU previews require separate checks. |
| python restore.py depth | Depth Anything V2 Small CPU inference on the included rendered frame. Relative depth only. |
| python restore.py qc | MediaPipe negative pose control, Supervision area and local MCP for Blender package. Enable the add-on from blender-mcp/addon.py in a GUI session for a live Blender bridge. |
| python restore.py godot | Build the Godot stdio bridge. Requires an existing Godot installation. |
| python restore.py unreal | Build Python environment and apply compatibility patch. The editor needs the Unreal plugin and a project. |
| python restore.py materials | Extract Material Maker for Linux. GUI and graphics context needed to review a material. |
| bash ot-restore.sh | Verify and unpack OpenToonz from Snapcrafters with local Debian libraries. Test CLI release only. |
| python restore.py sound | Restore audio packages. Confirm weights and compute before generation. |
| python restore.py toon | Restore the CPU dependency experiment without xFormers. CUDA generation remains untested. |
| python restore.py toon-source | Restore ToonCrafter source. Official inference uses CUDA. |

For bridge checks use Python with the MCP 1.x SDK and run probe.py with godot, blender or unreal as an argument. Set the Godot path in the probe if it differs. These are local tests and do not register an always-on service. Use a separate authorized GUI machine for live editor connections.

The style archive is saved separately. For search and extraction use Motion Designer’s styles.py with MOTION_ATLAS pointing to MotionAtlas630.zip. The original run used a rendered atlas study. The new synthetic fixture requires fresh inference. The pose test source is https://storage.googleapis.com/mediapipe-assets/pose.jpg and is not bundled. Download as pose.jpg before running positive.py in the QC environment.

The component checks ran in the original workspace. Fresh-machine restoration of this complete kit remains untested.

## Initial checks before follow-up fixes

See docs/STUDIO_HANDOFFS.md in the repository for the subsequent Blender, material and MMAudio results.
- Blender 4.3.2 registered the add-on but background mode refused the bridge. Unreal exposed tools after the patch. There was no live Unreal Editor. Godot returned its actual engine version.
- OpenToonz 1.5.0 responded to the release command with a camera initialization warning. Material Maker 1.8 was extracted and the embedded engine returned a version. No GUI project was tested.
- MediaPipe 0.10.21 returned 33 landmarks on one sample. ToonCrafter's decord wheel reported a platform warning but decoded 24 test frames. Its optional xFormers backend was omitted after download failure. The sample code requires CUDA.
- MMAudio and ACE-Step imported successfully. ACE-Step has a future PEFT compatibility warning. Checkpoints for both audio models and ToonCrafter are absent. No generation or cost claims.
