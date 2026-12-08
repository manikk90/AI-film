# V3.1 audit repairs

Use the current `scripts/build_v3.py`, `scripts/validate_v3.py` and `assets/mesh_studio_v3.html`. Keep V1/V2 for legacy only. Version 3.1 requires `scene_mode` (`actor_scene` or `environment_only`), `world` (`enabled`, `extent` half-size in metres, `path_width`, `ground_color`, `path_color`), lighting and frame-aligned scene duration, shot ranges, motion keys and stop time. An approved skinned registry asset must specify `master_height_m`; the source asset's normalized rest bounds multiplied by master scale must match. Demo asset entries remain unapproved. Do not silently approve, replace or overwrite an asset. `scripts/register_asset.py` accepts local licensed static GLB or supported embedded skinned glTF; verifies contents, copies to a hash-pinned ID and refuses ID replacement. It is not a live external asset downloader or arbitrary skinned GLB/FBX importer.

Shot `end_camera` optionally defines position, target and lens. Linear interpolation in time; compiler rejects path crossing the target. Adaptive view-up supports exact top camera; near-plane triangle clipping interpolates UV. Preview front/top/side views are perspective, not orthographic. Runtime edits: direct visible-surface selection, numeric guards, bounded scene undo/redo (40 checkpoints, not a persistent history), scene retime, cut-point edit, camera start/end save, world parameters; height drift blocks handoff until restored. Retime changes shot and motion key times, not source clip speed. HTML save preserves scene, not history. No full gizmo, skeleton editor, NLE or live simultaneous camera views.

## Run
```sh
python scripts/build_v3.py assets/asset_registry_v3.json assets/mesh_example_v3.json /tmp/bob.html /tmp/qc.json
python scripts/test_v3.py
python scripts/test_v3_strict.py
python scripts/test_v31_browser.py
python scripts/export_preview.py /tmp/bob.html /tmp/previs.mp4 --fps 12 --width 1920 --height 1080
python scripts/export_preview.py /tmp/bob.html /tmp/with_audio.mp4 --fps 12 --start 1 --end 2 --audio /path/to/authorized.wav
python scripts/export_structure.py /tmp/bob.html /tmp/structure --frame 60
python scripts/render_v3_native.py /tmp/bob.html /tmp/native.png --time 2.5 --width 1920 --height 1080
# Blender 4.x optional adapter; source compiles, actual Blender runtime unverified:
blender -b --python scripts/blender_v3_bridge.py -- /tmp/bob.html /tmp/bob.blend
```
Native raster resolution via offline exporter; browser MediaRecorder export is real-time and may scale the canvas. Offline audio is a single supplied track muxed to selected range, no dialogue alignment or lip sync. Structural pass includes actual camera-forward depth metres (`NaN` sky), instance IDs and joint positions from the baked rig. ID 0 combines ground/background; approximate shadow plane affects depth. No semantic segmentation, occlusion labels or model-specific compatibility. Native VTK consumes the same world and camera path but its lighting, shadows and appearance still differ. Blender adapter bakes shape keys, not a native editable skeleton, and is limited to 600 frames; original licensed glTF rig retained. It must run and be visually checked before production use.

## Evidence boundaries
Tests: 15 invalid mutations rejected; valid environment-only mode and vertical camera accepted; browser regression exercises state edits, timing, undo/redo, camera path, viewport selection, guard, scale repair, review and save/reopen. 5-second 1080p H.264 (12fps, 60 frames) exact export, native 1080p PNG, 1-second AAC mux test, 30-second retimed fixture sampled at 13 timestamps. No proof of 30-second full render or real-time playback quality, exact human likeness, high-quality environment, human performance, IK/contact, cloth, face, advanced lighting or physics. Technical pass is not a visual gate. External DNS unavailable, Blender not installed. Use approved project assets and stronger independent visual review before claiming cinematic readiness.
