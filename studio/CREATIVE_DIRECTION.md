# Creative direction: taste, specificity and the slop audit

Owner rule, 2026-12-05/07: "creative direction kaafi ai sloppy h... creative director ki skills ko enhance krna h." The AI Director (and its `director` desk) works from this file at every stage. It sits on top of `docs/DIRECTOR_RULES.md` (shot planning) and `studio/WORKFLOW.md` (gates). Where those are silent on taste, this file decides.

## 1. What slop is
Slop is a **default that nobody chose**: the first image any model or template would produce, repeated because it is easy, not because the story asked for it. It shows up as:
- **sameness**: every frame is the same shot size, light, palette and texture
- **genericness**: a candle, a crown or a sunset any story could have
- **decoration over meaning**: glow, particles, a vignette or a filter added to look "cinematic"
- **dead acting**: figures posed to camera, with no thought behind the eyes

The cure is decisions: every visible choice has a reason that comes from *this* story.

## 2. The Director's Treatment (required at G1, `03-format.md` §Treatment, ≤ 60 lines)
1. **Visual thesis.** One sentence: what the film should feel like and why, tied to the story's emotional turn. Example (illustrative): "a palace that shrinks around the queen until the last frame is one candle in black."
2. **Three references.** At least one comes from the owner's reference reel (`studio/REFERENCE_REEL.md`, the visual bar). Each is a real film, painter, illustrator, photographer, animator or a reel clip. Write exactly what we take from each one: a palette, a framing habit, a texture or a rhythm. Copy the method, never the image. "Cinematic" or "epic" is not a reference.
3. **Motif system.** One visual motif and one sound motif. Each appears 3+ times and changes meaning: it is introduced, then twisted, then paid off.
4. **Colour script.** A colour and a value key per act. State the dominant hue, the accent hue and light vs dark. Name **one rule the climax breaks** (for example, the only saturated red in the film).
5. **Shot grammar.**
   - Rules per character and per state: lens feel (wide or tele), camera height and distance.
   - Example: "power = low angle, wide lens; isolation = tele, small in frame, negative space."
   - When the camera moves, and when it never moves.
6. **Light logic.** The sources (practical, window, moon, fire), the time of day per scene, and what light does in the turn. Every lit face has a visible or implied source.
7. **Texture rule.** Texture belongs to materials: cloth weave, wall plaster, paper grain on the sky only. Never one noise or brush overlay on the whole frame.
8. **We refuse.** Five clichés banned for this film, picked from §4.
9. **Experiment.** One bold option the safe plan does not take.

## 3. The specificity test (every shot row in `06-shots.md`)
Each shot must answer these five questions, in at most 6 words each:
1. **Change:** what is different at the end of this shot from the start?
2. **POV:** whose eyes or whose feeling are we in?
3. **Only-us detail:** one prop, gesture or texture only this story has, taken from the research detail bank.
4. **Why this framing:** the size, lens and height, tied to §2.5.
5. **Cut reason:** why the next shot starts here.

If an answer is "generic", "establishing" or blank, redesign the shot or cut it.

## 4. Anti-slop catalogue (slop → fix)
Examples marked *(seen)* come from studio test frames: andhe-ka-putra and dragon-peak, 2026-12. Each is an example, not project canon.

**Composition**
- Subject dead centre in every frame *(seen)* → use thirds, off-centre weight and negative space toward the look direction. Centre only as a deliberate beat (confrontation, icon, symmetry that means something).
- One-point corridor with a glowing vanishing point *(seen)* → break symmetry: angle the corridor, occlude with a foreground pillar, put the light off-axis.
- A row of figures facing camera like a class photo *(seen)* → stage in depth: overlapping planes, figures turned to each other, one in focus.
- The same medium shot three times in a row → vary shot size. Never 3 consecutive shots of the same size. Progress wide → close as tension rises.
- No foreground → put an occluding foreground element (doorframe, leaf, shoulder) in ≥ 30 % of shots.

**Character and acting**
- Template faces with a dead stare at the lens *(seen)* → give each character a distinct silhouette, face shape, age marks and costume logic. Eyelines go to each other or to the object of desire. Lens contact only as a chosen beat.
- Neutral pose, arms hidden → show one readable gesture per shot (hands do the acting). The emotion visibly shifts at least once per scene.
- The same costume colour language for everyone *(seen: the same sash on all)* → give each character a costume that says rank, region and temperament, from research.

**Light and colour**
- Warm candle glow + vignette on every frame *(seen)* → light follows the colour script. A candle lights the faces near it, falls off, and casts shadows.
- Golden-hour or dusk gradient sky by default *(seen, dragon-peak)* → pick the time of day for the story (harsh noon, blue hour, overcast, night with one source).
- Teal-orange grade on everything → the grade follows the colour script per act.
- Flat values: everything mid-grey under the colour → pass the **3-value notan test**: the frame reads in black, grey and white at thumbnail size.

**Texture and finish**
- One brush, noise or film-grain overlay on the whole frame *(seen)* → texture by material (§2.7). Grain only if the reference medium has it, and identical everywhere is forbidden.
- Glow, bloom, particles, lens flare or "god rays" as decoration *(seen)* → one atmospheric effect per scene, and only where light physically does it.

**Camera and motion**
- A slow push-in or Ken Burns zoom on every shot → motivate movement (follow action, reveal, a pressure push on a decision). ≤ 30 % of shots drift. Lock off the rest.
- Floaty, even easing everywhere → anticipation, overshoot and settle. Use holds. Vary timing with emotion.
- Everything animates all the time → stillness is a tool. One moving element can carry a shot.

**Edit and rhythm**
- Uniform shot lengths → rhythm follows the story: the shot-length spread grows toward the climax, and the climax holds or breaks the pattern.
- A cut on every beat of the music → cut on action, on look and on breath. Use J/L cuts so sound leads the picture.
- Repeated shots used as filler *(seen: first and last frame identical)* → a callback shot is allowed only if something changed (light, framing or a new element).

**Sound and music**
- Wall-to-wall epic score with swells everywhere → the music arc follows the colour script. Use silence before the turn. One theme that varies, not stock moods.
- A whoosh on every transition → SFX come from the world (cloth, footsteps, room tone, distant life). Every scene has ≥ 2 ambient layers.
- Sounds that feel random: late, all one loudness, no place, a new sound for the same thing → plan them in `sound.csv` at the sound desk (`skills/film-crew/references/sound.md`); every sound has a cause and lands on its frame.

**Type and graphics**
- Captions with glow, drop shadow or emoji → one type system from the style. Hierarchy by size and weight, not effects.

**Words** (writer; also see `.claude/agents/writer.md`)
- Openers like "Kya aap jaante hain…", "Ye kahani hai ek aise…", "Socho zara…", "In a world where…" → open on an image, an action or a line of dialogue.
- Filler turns like "Lekin kahani yahin khatam nahi hui", "Aur phir jo hua…", "little did they know", "duniya hil gayi" → state the specific thing that happened.
- Abstract nouns where a concrete detail fits (destiny, legacy, testament, tapestry, journey) → name the object, the place, the number.

## 5. Craft toolbox (use deliberately)
- **Composition:** thirds; frames within frames; leading lines; diagonals for tension, horizontals for calm; scale contrast; negative space; a clear focal point by value contrast; the squint test.
- **Staging:** blocking in depth; triangle arrangements for groups; power by height and position; eyelines and over-the-shoulder for relationships; readable silhouettes; hands.
- **Coverage plan per scene:** a master or geography shot, the relationship shot, the emotion close-up, an insert detail, and a reaction. Choose which to show; never use all of them by habit.
- **Progression:** shot size, colour and camera height each make an arc across the film (§2.4–2.5).
- **Sound:** room tone, foley, an off-screen world, music entering late, and a silence beat before the turn.

## 6. Process: kill the first idea
1. **Thumbnails first.** For each key beat (hook, turn, climax), make 6 composition thumbnails in grey values, varying the angle, size and staging. Pick one and write why. This uses `docs/DIRECTOR_RULES.md` "Explore composition by default".
2. **Greyscale + flip + squint check** on every look-pack frame. It must read in values alone and still balance when mirrored.
3. **Contact-sheet rhythm review** of all shots before G3. Check that shot sizes, angles and values vary. No two adjacent shots may share size + angle + light.
4. **Critic pass.** A fresh `director` desk agent, given only the frames and §4, lists the 10 sloppiest things. The AI Director fixes each one or writes why it stays.
5. **Slop audit** (§7) at G2, G3 and G4. The score goes in the gate packet.

## 7. Slop audit (score 0 / 1 / 2 each; pass ≥ 32 of 40 and no 0 on items marked ★)
1. ★ Visual thesis visible in the frames
2. ★ Specificity test answered for every shot
3. Motif appears 3+ times and evolves
4. Colour script followed; the climax breaks its rule
5. ★ Notan: every key frame reads in 3 values
6. Subject placement varied (centre only on purpose)
7. No 3 consecutive same-size shots
8. Foreground depth in ≥ 30 % of shots
9. ★ Faces and characters distinct, with eyelines that act
10. A readable gesture in every character shot
11. Light motivated by a source in every scene
12. ★ No global overlay; texture by material
13. Decorative effects ≤ 1 per scene
14. Camera drift ≤ 30 % of shots, each motivated
15. Shot-length rhythm follows the story arc
16. No filler repeats
17. ≥ 2 ambient sound layers per scene, plus silence used once
18. Music arc follows the story; no stock swell wall
19. ★ No banned phrase in the words (§4 Words)
20. The `experiment` option was considered and the decision written down

`python3 studio/slop_audit.py <frames-or-video>` measures the items it can: subject centring, consecutive shot sizes, duplicate frames, global-overlay similarity, drift ratio and the shot-length spread. The AI Director scores the rest by eye with notes, in `07-qc.md` §Slop.

## 8. The owner's visual bar (reference reel, owner rule 2026-12-07)
The owner showed 8 code/Blender clips as the bar (`studio/REFERENCE_REEL.md`, per-clip notes). What the Director learned from them, applied to every film:
1. **Real 3D, not flat 2D.** A lit 3D world (three.js or Blender) with real materials (gold, paper, wet wood, rubber, translucent tissue), real shadows, depth of field and atmosphere (fog, mist, rain, particles). A flat vector canvas with a drop shadow is below the bar.
2. **Every light has a source.** Lanterns, lightning, a lamp, a glowing core, sun shafts through trees. Default key: warm practicals (amber/gold) against a cool ambient (teal/indigo). Bloom only on real emitters.
3. **The camera travels, slowly and continuously.** Few cuts (the refs: 1-8 detected cuts in 12-71 s). The story runs as one move: along a track, a dive through scales, an orbit. This is motivated travel, not the aimless drift §7.14 caps: every move has a destination.
4. **Explain with a miniature world.** A pop-up book, a toy train set, a cross-section of the ground. Each point is one object with one label, revealed when the camera arrives.
5. **Type lives in the world or stays quiet.** Printed on the page, painted on a placard, or a small numbered chapter label lower-left with an italic serif line. Big centred word-by-word captions only for VO-led explainers. No floating glow text.
6. **A designed ending.** A recap card that belongs to the world (a book page, a signboard) or one emotional line ("37 trillion cells. / One you."). The last frame works as the cover.
7. **Spectacle still needs one subject and one event.** Ref 1 (same prompt, maximal vs restrained): however many effects, the frame has one subject and one clear event. Restraint holds tension longer. Default to restraint with one big event; offer the maximal version as the `experiment` until the owner picks.

**Engine:** three.js or Blender first (`blender-video`, `3d-explainer`, `lemo`). Flat canvas only when the format is truly 2D (lyrics, comic), and even then with light, depth layers and material texture.

**Frame check (G2, G3, G4; scored in `07-qc.md` §Slop next to §7):** (1) real depth: foreground, subject, background, atmosphere? (2) every bright thing has a source? (3) the camera moves with a reason and stays continuous where it can? (4) information sits on an object in the world, or the text is quiet and consistent? (5) holds next to refs 3, 5, 6 or 8 at phone size? A "no" on 1 or 2 fails the frame; fix it before the owner sees it.

## 9. 3D craft in Blender (owner-shared workflow, 2026-12-07)
From the Kreelux 3D documentary workflow the owner shared (`third_party/owner-uploads/kreelux-3d-documentary/`; full pipeline in `.claude/skills/3d-documentary/SKILL.md`). These hold for every Blender or three.js film:
1. **Show, don't describe.** A style described in words comes out looking like a video game. Run a reference study: 16 evenly spaced frames per reference video on a contact sheet, each frame classified (subject, light, palette, type, camera), grouped into lettered shot types with counts and average shot length. Every shot names its shot type and target frame.
2. **Match before you animate.** No shot type is animated until a final-quality style frame sits beside its reference frame on one sheet, with an honest gap list (texture, contrast, type, light, depth) and its seconds per frame. Keep a no-rules baseline render as the "before".
3. **Find, don't sculpt.** Real archive (public domain or CC0, licence read per file), CC0/CC-BY models and real terrain data carry real texture; staged in 3D they beat anything modelled from scratch. A recreated document is labelled on screen; a fake is never presented as real.
4. **A few shot types, reused well.** Long films are possible because 5-6 shot types (archive macro, word/number card, glowing-route map, hero object on a plinth, faceless-figure diorama, cut-out photo) repeat with variation. Faceless mannequins avoid the uncanny valley; each character keeps one constant detail.
5. **One look kit, one post file.** Accent colour, key light, floor, font, samples and grade live in one file every chapter loads; a lookbook (one still per chapter, side by side) proves they are one film. B/W inside each material so the single accent colour stays pure.
6. **One long take, hidden cuts.** Inside a chapter the camera glides moment to moment; every change of place hides behind a cover (white-out, tilt into black, push into paper, fly through cloud or smoke, an object filling the lens). Camera curves are monotone cubic (`studio/longdoc.py`, no overshoot) with a slow operator drift and a short shake on impacts.
7. **Blender traps (set on day one):** Glare node on Bloom, not the default Streaks (a milky veil otherwise); Standard view with slightly negative exposure when the look needs true blacks (AgX lifts deep blacks to grey; keep AgX where the style wants its soft roll-off, as the stickman kit does); raise every camera's clip end (default 100 m hides far objects); hide lights from camera and glossy rays (white blobs); one matte pass on all surfaces (rough, uneven roughness, fine bump, almost no clearcoat), or everything looks plastic.
8. **Measure the render before promising it.** Seconds per frame from approval stills → a budget (`studio/longdoc.py budget`); spend Cycles samples on hero shots only.

## 10. 3D scene build order (owner-shared steps, 2026-12-25)
The 8 steps come from "8 keywords for better 3D scenes with AI" (ByteSize Gyaan, a PDF the owner shared); the wording, the Blender settings, step 0 and the checks are the studio's. They hold for every Blender or three.js scene. "Make it beautiful" tells the builder nothing: every order names the technique **and** its detail.

**Build in this order.** Glow and grade never rescue weak shapes, so a step starts only when the one before it holds in a still. Skip a step the shot does not need (no river, no water) and write `n/a` with the reason.

| # | Step | What to write in the order | In Blender (settings checked on 4.5) | Still passes when |
|---|---|---|---|---|
| 0 | Frame first (studio) | Subject, lens, camera height, real scale in metres, time of day | Blockout + camera before any detail | The subject reads at phone size in plain grey |
| 1 | Procedural modeling | The named parts: pillars, arches, windows, carved layers. No plain boxes | Python / Geometry Nodes, bevelled edges; detail goes where the camera looks | No bare box in the foreground or on the subject |
| 2 | PBR materials | Each surface by name: stone rough, wood grainy, brass shiny | Principled BSDF: roughness, metallic, normal/bump; texture at real-world scale | Stone, wood and metal are told apart without colour; no noisy or oversized texture |
| 3 | Instancing | How many, where, and what varies: size, colour, direction **and pose** | Linked data or instances (`object` scatter), 4+ base poses | No two neighbours look cloned; the crowd faces something |
| 4 | Shadows ("shadow mapping") | Sun height, soft or hard, colour of the shadow side | Low sun, larger sun `angle` = softer. Cycles casts shadows by itself; "shadow mapping" is the real-time term (three.js `shadowMap`, EEVEE) | Everything touches the ground; nothing floats |
| 5 | Water shader | Wave size, speed, what it reflects | Low roughness + animated noise bump; EEVEE needs `use_raytracing` on for reflections | The buildings and lamps show, broken up, in the water |
| 6 | Emissive lighting | Which lamps glow, and the warm light beside each | Emission material **plus** a small warm light per lamp; ambient turned down | The wall beside each lamp is lit, not only the lamp |
| 7 | Particle systems | What, from where, how fast: smoke, sparks, petals. Slow but visible | Particles or instanced petals; a volume for smoke | It moves from a source and never hides the subject |
| 8 | Bloom + colour grading | Glow on lamps only; highlight colour, shadow colour, contrast | Compositor Glare set to `BLOOM` (the default is `STREAKS`; EEVEE has no bloom switch since 4.2), then colour balance in the film's one post file | Bloom only on real emitters; blacks stay black; §7 and `studio/COLOR.md` still pass |

- **Checks:** the crew renders a small still after each step, looks at it and fixes it before the next. These stills are internal: the owner sees the finished style frames at G2 and the storyboard at G3, not eight extra approvals.
- **With §9:** real archive, scans and CC0/CC-BY models still come first (find, don't sculpt). Procedural modeling is for the world around them (architecture, repeats, set dressing), never for faking a real document or place as authentic.
- **Restraint (§8.7):** the steps are a build order, not a shopping list. One subject and one event; petals, smoke and crowd only when the shot's story asks for them.

**Order template** (fill it per scene, put it in the work order; delete the lines that are `n/a`):
```text
Scene: <place, time of day, real scale>. Subject: <one>. Event: <one>.
Camera: <lens>, <height>, <move and its destination>, <depth of field>, <haze>.
Shape: procedural modeling for <parts>. No plain boxes.
Materials: PBR. <surface: rough / grainy / shiny, real-world texture scale>.
Repeats: <count> instanced <what>, varied in size, colour, direction and pose.
Light: <sun height, soft or hard>, shadows <colour>.
Water: <wave size, speed, reflections>.
Lamps: emissive <which>, each with a small <colour> light beside it.
Particles: <what, source, speed>.
Finish: bloom on the lamps only; <highlight colour>, <shadow colour>, <contrast>.
Work in this order, with one still after each step.
```
