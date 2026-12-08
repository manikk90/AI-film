# Bob V2: asset-first visual quality gate

Owner rejection 2026-12-08: V1 primitive city animation is not close to supplied bottom Blender previs. Functional UI is not cinematic acceptance. Before scaling a scene, test one licensed/refined mesh with recognizable anatomy, articulated action, readable contacts, motivated light, three distinct cameras and the same editable geometry. Fail visual delivery if these do not meet the supplied reference; label blocking-only previews honestly. Do not confuse arbitrary group scale with measured mesh bounds.

## Implemented first slice
- `scripts/prepare_mesh.py`: reads a licensed embedded glTF with one skinned primitive, TRS nodes, LINEAR channels and base-color texture; bakes original skin clips to sampled vertices using joint inverse bind matrices and quaternion interpolation. Preserve original asset with rig and license. Does not import arbitrary GLB/FBX yet; do not claim that support.
- `scripts/build_mesh_scene.py`: validates basic V2 schema, asset license, frame-aligned cut times, scales and clips, embeds sampled mesh and manifest in `assets/mesh_studio.html`. Portable HTML is a depth-buffer software rasterizer, not Blender or a WebGL engine. Actor rest bounds normalized to one metre; actor uniform scale controls rest height. Animated pose bounds legitimately vary.
- Browser: actual textured mesh motion; three shot cameras; free orbit, lens and camera coordinates; editable actor/prop transforms, clip, tint and position keys; duplicate/delete, locked actor height, name toggle, clean PNG, scene JSON, saved HTML, handoff JSON. V1 renderer retained only for explicitly marked blockouts. Browser does not expose bone editing, animation blending, physics, arbitrary mesh import, calibrated depth or full Blender roundtrip.
- `scripts/render_native.py`: optional VTK native EGL renderer for sample PNG with actual depth/shadows and lights, separate from browser; not pixel-identical to browser; not Blender. Run only where VTK installed. `scripts/export_preview.py`: browser sampled PNG sequence and FFmpeg MP4. A 12fps preview is not 24fps animation source.
- `scripts/blender_bridge.py`: optional adapter for installed Blender, build native mesh geometry and sampled shape-key animation. Original glTF retained for original rig; adapter does not reconstruct editable skeleton. Not executed in the current runtime, so capability pending validation.

## Run included synthetic benchmark
From the skill folder, install numpy/scipy for mesh prep, optional vtk for native sample, playwright and Chromium plus FFmpeg for MP4. No network required for the included CC BY 4.0 Fox source. Preserve attribution in redistributed artifacts.

```bash
python scripts/prepare_mesh.py assets/Fox.gltf /tmp/fox_baked.json
python scripts/build_mesh_scene.py assets/mesh_example.json /tmp/fox_baked.json /tmp/bob.html
python scripts/render_native.py assets/mesh_example.json /tmp/fox_baked.json /tmp/native.png --time 2.25
python scripts/export_preview.py /tmp/bob.html /tmp/previs.mp4 --fps 12
# On a workstation with Blender installed (untested here):
blender -b -t 4 --python scripts/blender_bridge.py -- assets/mesh_example.json /tmp/fox_baked.json /tmp/bob.blend
```

## Acceptance
1. Preflight backend and asset rights. Source model, rig, actual mesh bounds, asset version, clip names, attribution and actor ID map. If exact approved assets unavailable, state gap, avoid claiming likeness.
2. Plan with stronger model; execute deterministically or lower tier; independently review with stronger vision model if available. Otherwise label self-review. Keep expected visual target explicit, reference bottom render as target, never upper AI transformation as base. No paid calls without authorization.
3. Technical test: mesh deformation differs across frames; master scale unchanged; actor/camera transforms independent; depth and occlusion correct; timing integer frame indices; exports and reopen. Record actual sample timestamps, render backend, observed failures, not just success.
4. Visual test: recognizable anatomical shapes, natural contact/weight, distinct action framing, environment/lighting/reference match. A low-poly animal clip demo is not a kaiju/film-level pass. Escalate missing assets, rig, native renderer, simulation or reference quality rather than substituting primitives and declaring V2 complete. Keep untested proposals out of verified capabilities.
5. Handoff: original licensed asset and attribution, scene JSON, start/end or shot PNGs, motion reference MP4, actual render metadata. Verify chosen AI model input support separately.
