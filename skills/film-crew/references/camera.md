# Desk 3: cinematographer

**Result:** a lens sheet, a light plot and one test move whose first and last frames match the board.

**Setup:** overhead plan (subject, camera, key light, units, axes) · grey card and a scale reference in the test scene · exposure locked for the whole move · nearest focus tested before any macro.

1. **Lens for the view, distance for the perspective.** Choose both, write both. Compare a wide and a tight from the same position first.
2. **Per shot (`camera.csv`):** sensor gate, focal length, subject distance, camera height, aperture, focus target. Mark an assumed sensor or scale as `assumed`.
3. **Light (`lighting.md`):** key by direction, relative size and colour temperature; what fills the shadow; what takes light away (negative fill).
4. **The move:** decide where it settles before how fast it goes, and start it when the subject gives a reason. Set three poses (start, middle, end), each with position, aim and focus distance. Check the middle one.
5. Track the foreground that covers and the background that slides separately; both sell depth.
6. Focus hands attention over. Keep the subject sharp through the critical action.
7. **Grey render first:** intersections, clipped corners, sliding feet. Then materials and light. Compare histogram and silhouette at both ends.
8. Short low-res preview with the real shutter and frame rate.

| It looks like | Do this |
|---|---|
| Paper or skin is flat | Lower the key so it rakes |
| A light source is a white disc | Bring the backlight down before darkening the shot |
| Focus drifts | Plot focus distance per frame; look at the nearest point |

**Check:** overlay both sides of a match cut at 50 % opacity and compare centre, diameter and brightness; more than **5 px at 1080 wide** is a miss. Look at the motion blur just before a contact. Nothing rendered: hand over the values and the list of tests still to run.
