# Bob V4 human-performance benchmark

## Build and use
The synthetic courtyard scene is an original technical benchmark, NOT an approved Laddu Gopal character/location or a reference-quality animation. Two distinct authored human meshes, 17 joints each, 6-second Action clips (nonlooping) plus Survey clips; analytic two-bone limb solve generates walk/stop and staggered greeting/nod. Hands and faces remain stylized, motion is not motion capture. Props are independently editable; point attachment can be tested by selecting a prop, actor and wrist in the Rig / attachment inspector. Attach at current offset, detach to preserve current world position. Attached position fields are disabled; offsets are world-space, not rotated grips. Actor deletion is blocked while a dependent prop is attached. Joint XYZ offsets rotate in normalized asset axes around each animated joint pivot, propagate down the rig, preserve bone lengths, and persist in scene JSON and HTML. They are constant offsets, not a bone timeline.

Dependencies: Python with numpy, scipy, trimesh, Pillow, scikit-image, optional vtk, Playwright/Chromium, FFmpeg. Mac native adapter requires an installed Blender 4.x. No external downloads or paid service are invoked by the generator. Repository may store only generation scripts for the synthetic assets; regenerate them with the first command if absent. Downloaded skill includes generated fixture assets.

```sh
python scripts/make_v4_fixture.py
python scripts/build_v3.py assets/asset_registry_v4.json assets/mesh_example_v4.json /tmp/bob4.html /tmp/qc.json --cache-dir /tmp/bob-cache
python scripts/test_v3.py
python scripts/test_v3_strict.py
python scripts/test_v31_browser.py
python scripts/test_v4.py
python scripts/export_preview.py /tmp/bob4.html /tmp/bob4.mp4 --fps 12
python scripts/render_v3_native.py /tmp/bob4.html /tmp/bob4.png --time 3.5
python scripts/export_structure.py /tmp/bob4.html /tmp/structure --frame 84
python scripts/production_preflight.py assets/asset_registry_v4.json assets/mesh_example_v4.json
python scripts/prepare_blender_job.py /tmp/bob4.html /tmp/blender-job
# Optional native execution, NOT verified in current runtime:
python scripts/prepare_blender_job.py /tmp/bob4.html /tmp/blender-job --blend /tmp/bob4.blend
```

Source rig: self-contained glTF 2.0 / GLB, one skinned mesh node, one primitive, TRS nodes, LINEAR animation, base-color texture. Unsupported external resources/complex rigs must fail rather than silently flatten. Rights must be verified at asset level before registration; source hash and version pinned. Static geometry retains face base colors only. Cache key includes asset source digest, kind, compiler and loader code hashes, NumPy and trimesh versions; cached payload integrity checked. No GPU acceleration or mesh LOD certified. Native VTK shading is smoother than browser; lighting and appearance are not pixel-equivalent. Export exact source-frame sampling via FFmpeg. Structural pass includes actual edited joint positions, camera-forward depth and instance IDs; not target-model-specific input certification. Baked native transfer keeps exact evaluated vertex samples and positions, including rig offsets and attachments, as 144 frames in the demo; Blender adapter still needs a real runtime test and yields shape keys, not editable original armatures. Do not use older unmodified bridge for V4 edits.

## Verified local evidence, 2026-12-08
- Synthetic humans 4462 and 4576 vertices, 17 joints each; 9 assets, 12 instances, three shot cameras, 6 seconds at source 24fps.
- Python vs Chromium sampled deformation match to 3e-6 tolerance in test; zero offsets match original samples; elbow joint pivot and forearm bone length preserved. Real image changes on joint edit; prop point attachment tracks joint; detach and edited HTML reopen verified.
- Self-contained GLB roundtrip produced identical baked frames for synthetic courier. Not arbitrary downloaded rigs.
- V3 registry regression, 15 invalid scene mutations, V3.1 browser regression and three V4 tests passed. Repeat compile 9/9 cache hits and byte-identical HTML. Offline H.264 800x450, 12fps, 72 frames, exact 6s. 1280x720 VTK native sample. Structural export 2 actors. Native transfer NPZ: 144 frames, 14 arrays.
- Actual browser storyboard and native frame visually self-reviewed: readable distinct humans, courtyard architecture and coverage; stylized low-poly faces, fingers, shoulders, cloth, foot placement and staging remain rough. No independent model QC. No reference-level approval.

## Remaining production gates
1. Install/use Blender on authorized workstation; preflight, render and open actual `.blend`; compare camera and edited geometry with portable frame. Do not claim native backend from source alone.
2. Resolve licensed or owner-approved exact hero character meshes, anatomy, costumes and connected locations. Generate asset turnarounds and contact sheets; owner approves before master scale/identity lock. No claim that generic synthetic humans are digital doubles.
3. Native rig retargeting and editable bone animation, facial expressions, lip-sync, IK, foot/hand contact, joint orientation attachments, cloth and physics, crowd and advanced environment/VFX. Current analytic fixture is not these systems.
4. Author cinematic lighting/materials with actual Blender or equivalent; verify against reference and preserve scene on roundtrip. No automatic final visual acceptance.
5. Model router: use higher planner/reviewer and lower deterministic execution when available. No hidden model switching or self-training claim. Record real render/accepted-shot time and cost; unknowns null. Test longer sequences and GPU throughput; 30s previous sample test is not a full render benchmark.
6. Real downstream AI generation test requires documented model input support and authorization for paid calls. Existing depth/mask/joints and MP4 are reference artifacts only.
