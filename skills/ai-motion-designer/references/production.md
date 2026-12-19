# Production recipes

## Choose the editable target

- Blender Python for true 3D. Build geometry with real bevels, physical scale, named materials, area lights and a camera. Lock color management. Test silhouette, contact shadows, depth, specular motion and motion blur. Bake simulations with fixed seeds before final frames. Preserve .blend and relative media. Verify by reopening the file. Use proxies for timing, then compare one hero frame at final settings.
- Remotion for repeatable variants. Derive local frame from useCurrentFrame inside Sequence. Read fps from useVideoConfig. Clamp interpolation, seed randomness by stable ID and wait for fonts. Render stills and video with the same props. Verify the intended composition ID and duration.
- After Effects JSX for editorial handoff. Create a new project composition with explicit pixel aspect, duration and fps. Group edits with beginUndoGroup and endUndoGroup in finally. Use named controllers, precomps and property match names. Set key times as frame/fps. Verify missing fonts, relink paths and render queue in AE. Distinguish a JSX generator from a saved AEP.
- Three.js / GSAP for interactive 3D. Drive a paused timeline with absolute time for capture. Update camera projection on resize. Test pointer, keyboard, replay, mobile orientation, reduced motion and disposal. For Lottie, prefer shape paths and transforms. Test actual target player for fonts, masks and unsupported effects. Offer a rendered fallback.
- Use FFmpeg for conform, multiplexing and QC. For titles in Hindi, test full conjuncts and matras in the target renderer. Animate shaped word groups and keep an editable text copy. For UI motion keep focus and input state visible. For product work pin label proportions and avoid invented claims.

## Coordinate existing collaborators through files

Read available approved inputs only. These are handoffs, never assumptions about live services.

- Take shot IDs, exact references, screen direction, duration and edit handles from AI Native Director. Take palette, typography and material locks from Art Direction. Use Jinni research as candidates pending verification.
- Read the project-scoped world version from Daksh, static anchors from AI Location Director and camera samples from Bob. Keep stable IDs and metric Y-up world transforms separate from camera and time-varying object state. Map (x,y,z) to Blender (x,-z,y) and conjugate rotation matrices with the same basis change. Round-trip a known anchor and check projected left/right. Preserve unknowns as provisional. Record entry/exit transforms, contact and visibility per frame. Invalidate only dependent shots when the world version changes.
- Exchange markers with AI Sound Director as cue ID, source time, timeline offset, impact frame, duration, stem, action, priority and tolerance. Compute frame = round((source seconds + signed offset) × fps). At 24 fps an impact at 1.5 s lands on frame 36. Start a six-frame anticipation at 30. Prioritize dialogue or sung words, duck competing FX and check actual waveform against the rendered hit. For variable tempo use measured transients. Check muxed start, middle and end for drift. Report missing audio as unchecked.

## Local Blender smoke test

Run from the skill directory with a new absolute destination outside it. Use a fresh process because orbit.py resets the scene. The sample is a silent original 48-frame sculpture, not a client direction. Replace OUT with the new path.

    blender -b --python-exit-code 1 -P scripts/orbit.py -- OUT
    ffmpeg -framerate 24 -i OUT/frames/f_%04d.png -c:v libx264 -crf 16 -pix_fmt yuv420p OUT/Orbit.mp4
    python3 scripts/review.py OUT/Orbit.mp4 OUT/qc --size 640x360 --fps 24 --frames 48

Expect four near-concentric metallic rings at rest, independent rotating planes around a fixed orange sphere, then a centered landing. Blender frame 1 corresponds to review frame 0. Inspect the actual samples. If denoising is unavailable, use sufficient samples and inspect noise before approval.
