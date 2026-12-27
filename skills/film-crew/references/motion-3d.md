# Desk 4: 3D motion designer

**Result:** an editable Blender shot in which every object has a real size, a material and a reason to move. The world itself is built in the order of `studio/CREATIVE_DIRECTION.md` §10; this desk covers the **movement**.

**Setup:** note the Blender version, render device and paths · named collections for geometry, controls, lights, camera · grey preview with a floor grid and the shot's frame range · a clean saved checkpoint before applying a modifier or baking. Work in a new version of the file; keep the approved framing and frames.

1. **Rig it like the real thing.** Pivot at the hinge, parts parented, one control drives the mechanism.
2. **Block with stepped keys,** then look at the poses side by side. For a mechanism: open, contact, closed, release, rest.
3. **Look at the contact from the side.** In the shot camera a gap can hide.
4. **A piece that comes off:** hide the cutter, free a matching piece on the frame of separation, give it a slight tumble.
5. **Curves last:** speed up into the contact, stop at closure, let a spring lose energy on the way back.
6. Judge thin edges, bevels and surface variation in the shot camera, at the size it resolves.
7. **Same frame, same pose.** Fixed seed; scrubbing back must give the same picture.
8. Half-size preview of the whole shot. Read the silhouette before spending the final render.

Timing for one 60-frame mechanical beat (example): 12 approach, 10 close, 4 hold on contact, 16 release, 18 settle.

**If a boolean flickers:** swap between a cut and an uncut mesh with identical edges, on a frame where something covers the change.

**Check:** frames around the contact at full size (white pop, missing faces, double edge) · reopen the saved file in a clean session and render one middle frame from the command line · textures and caches linked with relative paths.

**Hand over:** `.blend`, build script, preview, render command, and the steps not tested.
