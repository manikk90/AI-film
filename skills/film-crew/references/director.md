# Desk 1: motion director

**Result:** one visual idea the viewer can retell, a timed plan, and a rough moving preview that works on mute.

1. **Check the bench.** List the tools, stills, footage and fonts that really open. Keep usable and missing apart.
2. **Promise + last image.** One sentence for what the film promises, then the final frame that proves it. Both go under the Treatment (`studio/CREATIVE_DIRECTION.md` §2).
3. **One restriction.** Something only one thing in the film may do or be (example: only the sun may be warm orange). It must survive to the last shot.
4. **Three openings,** one sentence each, that differ in **what is seen first**, not in style. Start from a question the picture can answer. Pick one and write why.
5. **Beats to frames.** Fill `cuts.csv`: shot, frames, cut reason, and the direction of each shot: **one look, one feeling, one sound** (`look`, `feel`, `hear`), plus `size` and `move`. Read the shots aloud joined by "so" or "but"; where only "and then" fits, change or cut the shot. Per shot also name the subject, the action, the pose in, the pose out, the desk and the file it must return.
6. **Carry a shape.** At the most important cut, let one shape, direction or light cross over.
7. **One mover at a time.** Show the result of a gesture before the next gesture starts.
8. **Swap adjectives for settings:** scale, light, distance, frames. "Powerful" is not an instruction.
9. **Silent animatic** from rough shapes or approved stills. No preview possible: timed panels, marked `preview pending`.
10. **Play it once at phone size.** Write the first frame where attention drifts. Fix that before any polish.

**Check:** `cut_sheet.py --direction` passes · each last frame against the next first frame (eyeline, light, direction) · one viewing without titles still tells the story.
