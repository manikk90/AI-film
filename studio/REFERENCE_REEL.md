# Owner reference reel: the visual bar

Owner rule, 2026-12-07: "creative director ko m ab kuch videos dunga jo samjhana h ki kis type ki video chahiye visuals ke hisab se." These 8 clips (X posts, all pure code or Blender, no video model) set the **minimum visual bar** for every film. The Director reads this with `studio/CREATIVE_DIRECTION.md` before the Treatment (G1) and checks the look pack (G2), boards (G3) and final cut (G4) against it. They are study references only: copy the method (light, depth, camera, type placement, structure), never their models, characters, layouts or text. Our own films stay Hindi/Hinglish and our own stories.

Measured: duration, size (ffprobe). Observed: one look at 24 evenly spaced frames per clip; audio not heard.

## The common thread (what the owner is asking for)
1. **Real 3D depth, not flat 2D.** Every clip is a lit 3D space: three.js / WebGL or Blender (Cycles/EEVEE). Physically based materials (gold, brass, wet wood, paper, rubber, translucent tissue), real shadows, depth of field, atmosphere (fog, mist, rain, particles). A flat vector canvas with a drop shadow is below the bar.
2. **Motivated, dramatic light.** Light comes from things in the world: lanterns, lightning, a glowing core, a desk lamp, sun shafts through trees. Warm practicals against a cool ambient (teal/indigo vs amber) is the recurring key. Bloom only on real emitters.
3. **The camera travels.** Long, slow, continuous moves (dolly along a track, push through scales, orbit a turntable) instead of hard cuts every second. Measured cut counts are low (1–8 detected scene cuts in 12–71 s). Hidden cuts or one take; the world is built so the camera can keep moving.
4. **A miniature world as the explainer.** Information lives on physical objects in a diorama: a pop-up book page, a toy train set with stations, a cross-section of a yard. Each item = one object + one label, revealed as the camera reaches it.
5. **Type belongs to the world or stays quiet.** Either printed into the scene (book page with drop caps, placard on a station) or small, editorial and consistent (numbered chapter label lower-left, serif italic subline). Big centred word-by-word captions only for VO-led explainers. No floating glow text.
6. **A designed ending.** A recap card that reads as part of the world (book page list, signboard) or one emotional line ("37 trillion cells. / One you."). The last frame is a cover.

## The 8 references
| # | Source (study only) | Size · length | Engine (observed) | What we take |
|---|---|---|---|---|
| 1 | @KeepBloomire, Opus 5.5 vs Sonnet 5.6, same prompt | 1080×1350 · 31 s | WebGL, procedural | Two ends of one scale. Top: maximal (swirling sky, galaxy, lightning, exploding burning tree, debris). Bottom: documentary restraint (one lone tree, dark plain, a single strike, embers, long static frame). Lesson: spectacle must still have one subject and one event; restraint holds tension longer |
| 2 | @alexcooldev, overgrown robot | 1920×1080 · 48 s | painterly 2D/2.5D, code | Ghibli-adjacent painted world: moss on rusted red metal, god rays, mist layers, golden-hour sky. A story in 8 shots with no words: wake, glow, stand, launch, empty crater. Scale shifts (forest close-up → aerial sea of trees) |
| 3 | @Rhoxbt, pirate game trailer in Blender | 1920×1080 · 12.5 s | Blender | Stylised low-poly but fully lit: storm sea, breaking waves, rain, lightning, 13 swinging lanterns. Teal-black sea vs orange horizon band and lantern glow. 6 camera moves in 12 s, low angles, deck-level push |
| 4 | @bruceradley, pool cutaway explainers (100M-view creator) | 1200×976 · 60 s | 3D cutaway | Cross-section diorama: house, lawn, soil layers, pool shell, pipes, water pressure arrows. One white bold word centred per spoken word. The explainer is the cutaway, physically showing the hidden mechanism |
| 5 | @Ethanm876, "15 repos" pop-up book | 1440×1800 · 35 s | WebGL/Blender | Candle-lit antique book; each item pops up as a gilded 3D miniature (tower, frame, shield, hourglass) with a drop-cap title, italic serif line and red link line printed on the page. Camera glides page to page; ends on a full-page numbered list. Warm, tactile, luxury |
| 6 | @Yokii_26, "The Inner Voyage" | 1080×1350 · 71 s | WebGL particles/volumes | Scale journey (skin → blood → heart → neurons → DNA → eye) as one continuous dive. Translucent, glowing, point-cloud organs on black; colour changes per chapter (sand, red, violet-blue, gold). Small numbered chapter label + italic fact lower-left. Ends pulling out of the eye to one line |
| 7 | @m1ksa444, warrior rig build | 2160×2160 · 21.5 s | Blender + code panel | Process-reveal format: left dark UI card (step 01–08, code typing, a counter), right the model changing state (segmentation colours, rig bones, weights, textured). Turntable on a dark grid floor, then hero spins. Makes the work itself the spectacle |
| 8 | @Y0urDumble, "17 skills" toy train | 1080×1350 · 30 s | three.js | Toy railway diorama at night: each station is a soft clay-like prop (laptop, easel, robot, bulb, traffic light) with a numbered placard; camera tracks along the rails; string lights and warm lamps. Ends on a top-down of the whole loop + a signboard recap |

## How the Director uses it
The learnings and the frame check are also in the craft book, `studio/CREATIVE_DIRECTION.md` §8.
- **G1 Treatment:** at least one of the three references names a clip here and what we take (light key, camera grammar, diorama idea or type rule). Pick the engine for real depth: three.js or Blender (`blender-video`, `3d-explainer`, `lemo`) before flat canvas; canvas is allowed when the format is truly 2D (lyrics, comic) and still needs light, depth layers and material texture.
- **G2 look pack / G3 boards:** each frame passes this check, scored in `07-qc.md` §Slop next to the slop audit:
  1. Is there real depth (foreground, subject, background, atmosphere)?
  2. Does every bright thing have a source?
  3. Does the camera move with a reason, and is the move continuous where it can be?
  4. Does information sit on an object in the world, or is the text quiet and consistent?
  5. Would this frame hold next to refs 3, 5, 6 or 8 at phone size?
  A "no" on 1 or 2 is a fail; fix before showing the owner.
- **Open question for the owner:** ref 1 shows both maximal and restrained versions. Until the owner picks, default to restraint with one big event (bottom half) and offer the maximal version as the `experiment`.
