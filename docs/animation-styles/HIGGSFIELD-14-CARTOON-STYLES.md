# Higgsfield — 14 Cartoon / Animation Styles

Source: user-supplied `Higgsfield_14_Cartoon_Styles_EN.pdf`, 32 pages. Transcribed 2026-12-05. PDF SHA-256: `29a80caebf51a8f3a154425259b4d3330a95dafd2cc2df6decf1f9a76e5e0573`.

Status: **source reference / animation untested**. One still per style was generated in the accompanying ChatGPT session using Example 1. Those stills are visual previews, not an accepted animation or a renderer implementation. This documentation does not add an API integration or code-rendered style to `styles/catalog.json`.

All 28 image prompts and all 28 animation motion lines are copied from the source. PDF line wrapping is normalized; wording, including the source model labels, is retained. Model names, access and settings below are source metadata, not a current capability guarantee. Each standalone style file labels added execution suggestions separately from copied content. The source PDF and generated stills are not bundled here.

## Workflow

1. Pick a style and one source example. For a new story, replace the opening scene description while retaining the medium, palette, proportions and rendering instructions.
2. Generate a 16:9 style frame; the PDF specifies 2K. Review it before using it as a reference for additional scenes.
3. Attach the approved finished frame as the animation's first frame. Lock identity, proportions, costume, props, material, line work and palette.
4. Use the universal template with the source motion line. Keep one shot and avoid extra objects, characters or a scene change. Suggested medium/feel/camera values in the style files are implementation guidance, not extra source quotations.
5. Review the complete output for style drift, anatomy, contact, occlusion, flicker and continuity before acceptance. A successful generation alone is insufficient.

## Source animation template (PDF page 4)

```text
Animate this illustration as one shot from a hand-made animated film. The first frame is the exact art direction: keep the same drawing style, line quality, textures, colour palette, character designs and proportions for the whole shot — [medium]. Motion: [motion]. Camera: [camera]. Animation feel: [animation feel]. Do not switch to photorealism or glossy 3D rendering, do not add new characters, objects, text or logos, no morphing, no flicker, no cuts.
```

| Source setting | Value in the PDF |
|---|---|
| Model label | Seedance 2.5 |
| Mode | `omni_reference` |
| Start image | Finished illustration |
| Duration | 5 s |
| Resolution | 720p; final 1080p |
| Aspect ratio | 16:9 |

The PDF suggests one to three actions without a scene change; cameras may be locked off, a very slow push-in or slow lateral tracking. It suggests hand-drawn animation on twos for drawn styles, limited animation for flat graphics and stop-motion at 12 fps for puppet styles. These are descriptions of animation feel; check actual tool controls before use.

## Applying this in AI-film

Use a style file as a creative-direction reference. Store the selected style, approved frame and shot-specific adaptations with the production project. Preserve the project's existing screenplay, storyboard and acceptance gates. Source scenes are examples, not project canon. Sound is not specified by this PDF and needs a separate brief. This reference collection is separate from the existing code-rendered draft style catalogue.

## Index

| # | Style | Source pages | Standalone Markdown |
|---|---|---|---|
| 01 | Gouache Visual Development | 5–6 | [01-gouache-visual-development.md](higgsfield/01-gouache-visual-development.md) |
| 02 | Editorial Caricature | 7–8 | [02-editorial-caricature.md](higgsfield/02-editorial-caricature.md) |
| 03 | Painterly Fantasy Anime | 9–10 | [03-painterly-fantasy-anime.md](higgsfield/03-painterly-fantasy-anime.md) |
| 04 | Steppe Modernism | 11–12 | [04-steppe-modernism.md](higgsfield/04-steppe-modernism.md) |
| 05 | Psychedelic Watercolor | 13–14 | [05-psychedelic-watercolor.md](higgsfield/05-psychedelic-watercolor.md) |
| 06 | Persian Fantasy | 15–16 | [06-persian-fantasy.md](higgsfield/06-persian-fantasy.md) |
| 07 | European Grotesque | 17–18 | [07-european-grotesque.md](higgsfield/07-european-grotesque.md) |
| 08 | UPA / Cartoon Modern | 19–20 | [08-upa-cartoon-modern.md](higgsfield/08-upa-cartoon-modern.md) |
| 09 | Textile Collage | 21–22 | [09-textile-collage.md](higgsfield/09-textile-collage.md) |
| 10 | Vintage Toy Miniatures | 23–24 | [10-vintage-toy-miniatures.md](higgsfield/10-vintage-toy-miniatures.md) |
| 11 | Geometric Gouache | 25–26 | [11-geometric-gouache.md](higgsfield/11-geometric-gouache.md) |
| 12 | Grainy Silhouette Illustration | 27–28 | [12-grainy-silhouette-illustration.md](higgsfield/12-grainy-silhouette-illustration.md) |
| 13 | Painted Ceramic Illustration | 29–30 | [13-painted-ceramic-illustration.md](higgsfield/13-painted-ceramic-illustration.md) |
| 14 | Brush-Outline Illustration | 31–32 | [14-brush-outline-illustration.md](higgsfield/14-brush-outline-illustration.md) |

---

# 01. Gouache Visual Development

[Collection index](higgsfield/README.md) · Source: `Higgsfield_14_Cartoon_Styles_EN.pdf`, pages 5–6.

Status: **source reference / animation untested**. Example 1 has a generated still preview in the accompanying ChatGPT session. No video test or code renderer is included.

## How the style is built — copied from source

Dense matte gouache, dry brush and a chalky surface. Form is built from large overlapping planes, with no smooth gradients. Proportions come from fashion sketching: a tiny head, long limbs, enormous sleeves and shoes. Shadows fall as separate carmine shapes.

## Palette — source sRGB guide

| Colour | HEX |
|---|---|
| Pink | `#F56D8E` |
| Raspberry | `#DF5372` |
| Carmine | `#B5434A` |
| Cornflower | `#6C91E6` |
| Peach | `#F19C8B` |
| Dark plum | `#46272C` |

Keywords: gouache visual development; dry-brush edges; interlocking painted planes; fashion proportions; carmine shadow shapes.

## Suggested execution setup — added guidance

- Medium: opaque matte gouache with chalky pigment, dry-brush edges and interlocking painted planes.
- Camera: locked-off camera for the first consistency test.
- Animation feel: hand-drawn animation on twos.
- Use the finished approved illustration as the first frame. The complete prompt below fills the PDF template with these suggestions and the original motion line.
- QC: Keep dry edges, chalky pigment, exaggerated fashion proportions and carmine shadow shapes; avoid glossy gradients.

## Example 1: Jump over the fruit stand

Source image 01, PDF page 5. Source image-model label: **GPT IMAGE 2.6 · 16:9**. Source animation-model label: **Seedance 2.5**.

### Image prompt — copied in full

```text
Dynamic wide shot in a sunny city market street. A lanky girl skateboarder in a huge bubblegum-pink puffer jacket and oversized pink sneakers flies through the air above a fruit stand, long legs tucked, one hand grabbing the board, while the startled fruit seller ducks and oranges bounce off the stall. Peach buildings and a cornflower-blue sky behind. Painterly animation visual-development art. Opaque gouache with chalky pigment and rough dry-brush edges; forms are built from broad interlocking painted planes instead of smooth gradients. Exaggerated fashion proportions: tiny head, long thin limbs, enormous sleeves and oversized shoes. Simplified facial marks, selective dark accents, chunky carmine shadow shapes, lively matte surface. Palette: saturated bubblegum pink, carmine, cornflower blue, warm peach architecture, terracotta, deep black accents, small ivory highlights. No text, no lettering, no captions, no logos, no watermark, no frame or border around the image.
```

### Animation motion — copied in full

```text
the skateboarder sails through the air above the fruit stand in a smooth arc, her big jacket flutters, oranges bounce and roll off the stall, the fruit seller ducks down
```

### Ready animation prompt — template filled with suggested setup

```text
Animate this illustration as one shot from a hand-made animated film. The first frame is the exact art direction: keep the same drawing style, line quality, textures, colour palette, character designs and proportions for the whole shot — opaque matte gouache with chalky pigment, dry-brush edges and interlocking painted planes. Motion: the skateboarder sails through the air above the fruit stand in a smooth arc, her big jacket flutters, oranges bounce and roll off the stall, the fruit seller ducks down. Camera: locked-off camera. Animation feel: hand-drawn animation on twos. Do not switch to photorealism or glossy 3D rendering, do not add new characters, objects, text or logos, no morphing, no flicker, no cuts.
```

## Example 2: Saxophonist on the roof

Source image 02, PDF page 6. Source image-model label: **GPT IMAGE 2.6 · 16:9**. Source animation-model label: **Seedance 2.5**.

### Image prompt — copied in full

```text
Wide shot on a city rooftop at golden hour. A very tall thin heron in an enormous bubblegum-pink suit and black platform boots plays a saxophone with closed eyes, while a row of pigeons listens from a wire. Water towers and peach rooftops recede into a cornflower-blue haze. Painterly animation visual-development art. Opaque gouache with chalky pigment and rough dry-brush edges; forms are built from broad interlocking painted planes instead of smooth gradients. Exaggerated fashion proportions: tiny head, long thin limbs, enormous sleeves and oversized shoes. Simplified facial marks, selective dark accents, chunky carmine shadow shapes, lively matte surface. Palette: saturated bubblegum pink, carmine, cornflower blue, warm peach architecture, terracotta, deep black accents, small ivory highlights. No text, no lettering, no captions, no logos, no watermark, no frame or border around the image.
```

### Animation motion — copied in full

```text
the heron sways with the saxophone and taps one foot, his long fingers press the keys, the pigeons on the wire bob their heads to the music, clouds drift slowly
```

### Ready animation prompt — template filled with suggested setup

```text
Animate this illustration as one shot from a hand-made animated film. The first frame is the exact art direction: keep the same drawing style, line quality, textures, colour palette, character designs and proportions for the whole shot — opaque matte gouache with chalky pigment, dry-brush edges and interlocking painted planes. Motion: the heron sways with the saxophone and taps one foot, his long fingers press the keys, the pigeons on the wire bob their heads to the music, clouds drift slowly. Camera: locked-off camera. Animation feel: hand-drawn animation on twos. Do not switch to photorealism or glossy 3D rendering, do not add new characters, objects, text or logos, no morphing, no flicker, no cuts.
```

## Review before acceptance

Check the full clip against the first frame: recognizable character structure, fixed costume and props, consistent palette/texture, stable backgrounds and silhouettes, coherent motion/contact, no flicker, no extra text/logos and no cuts. Keep the recorded result as unreviewed until these checks have evidence.


---

# 02. Editorial Caricature

[Collection index](higgsfield/README.md) · Source: `Higgsfield_14_Cartoon_Styles_EN.pdf`, pages 7–8.

Status: **source reference / animation untested**. Example 1 has a generated still preview in the accompanying ChatGPT session. No video test or code renderer is included.

## How the style is built — copied from source

The character rests on stretched anatomy: a long neck, a wedge-shaped face, heavy half-closed eyelids. A thin precise contour sits next to large black fills. A solid vermilion field works as the stage, and two or three amber shadows stand in for light.

## Palette — source sRGB guide

| Colour | HEX |
|---|---|
| Vermilion | `#E81C05` |
| Dark red | `#7A180B` |
| Black | `#140D09` |
| Cream | `#F6CB89` |
| Amber | `#E0884E` |
| Terracotta | `#CC6C2F` |

Keywords: editorial caricature; elongated angular anatomy; thin ink contour; flat spot colour; solid vermilion field.

## Suggested execution setup — added guidance

- Medium: flat 2D ink-and-spot-colour caricature with thin precise contours and vermilion fields.
- Camera: locked-off camera for the first consistency test.
- Animation feel: limited animation.
- Use the finished approved illustration as the first frame. The complete prompt below fills the PDF template with these suggestions and the original motion line.
- QC: Keep thin contours, deadpan elongated faces, black masses and the uninterrupted vermilion background.

## Example 1: Checkmate

Source image 03, PDF page 7. Source image-model label: **GPT IMAGE 2.6 · 16:9**. Source animation-model label: **Seedance 2.5**.

### Image prompt — copied in full

```text
Wide full-body scene. A lanky chess player in a black turtleneck sits hunched on a tiny stool at a very small table, staring in exhausted disbelief at a chessboard, while his opponent, a plump grey pigeon standing on the opposite chair, calmly pushes a chess piece with one foot. A narrow cream floor strip, one hanging lamp. Contemporary editorial caricature with animation character design. Elongated angular anatomy: long necks, narrow wedge-shaped faces, heavy half-closed eyelids and deadpan expressions. Thin precise black ink contours next to large flat jet-black shapes, flat spot colours, skin almost flat with two or three sharply bounded amber shadows, dry understated visual humour. A vivid uninterrupted vermilion-red background fills most of the image, generous empty space, subtle fine paper grain. Palette: vermilion, dark red, jet black, cream skin, pale gold, a touch of blue-black. No text, no lettering, no captions, no logos, no watermark, no frame or border around the image.
```

### Animation motion — copied in full

```text
the pigeon slowly pushes a chess piece across the board with one foot and tilts its head, the lanky player blinks slowly, sighs and lowers his head a little more
```

### Ready animation prompt — template filled with suggested setup

```text
Animate this illustration as one shot from a hand-made animated film. The first frame is the exact art direction: keep the same drawing style, line quality, textures, colour palette, character designs and proportions for the whole shot — flat 2D ink-and-spot-colour caricature with thin precise contours and vermilion fields. Motion: the pigeon slowly pushes a chess piece across the board with one foot and tilts its head, the lanky player blinks slowly, sighs and lowers his head a little more. Camera: locked-off camera. Animation feel: limited animation. Do not switch to photorealism or glossy 3D rendering, do not add new characters, objects, text or logos, no morphing, no flicker, no cuts.
```

## Example 2: The barista

Source image 04, PDF page 8. Source image-model label: **GPT IMAGE 2.6 · 16:9**. Source animation-model label: **Seedance 2.5**.

### Image prompt — copied in full

```text
Wide scene at a minimal coffee counter. An extremely tall bored barista with a long neck and round glasses pours a thin stream of coffee from a pot held high above his head into one tiny espresso cup far below on the counter, not looking at it. A small black cat watches the stream. Cream counter, black machine silhouette. Contemporary editorial caricature with animation character design. Elongated angular anatomy: long necks, narrow wedge-shaped faces, heavy half-closed eyelids and deadpan expressions. Thin precise black ink contours next to large flat jet-black shapes, flat spot colours, skin almost flat with two or three sharply bounded amber shadows, dry understated visual humour. A vivid uninterrupted vermilion-red background fills most of the image, generous empty space, subtle fine paper grain. Palette: vermilion, dark red, jet black, cream skin, pale gold, a touch of blue-black. No text, no lettering, no captions, no logos, no watermark, no frame or border around the image.
```

### Animation motion — copied in full

```text
the thin stream of coffee keeps pouring from the pot held high into the tiny cup, the barista yawns without looking, the black cat's head follows the stream up and down
```

### Ready animation prompt — template filled with suggested setup

```text
Animate this illustration as one shot from a hand-made animated film. The first frame is the exact art direction: keep the same drawing style, line quality, textures, colour palette, character designs and proportions for the whole shot — flat 2D ink-and-spot-colour caricature with thin precise contours and vermilion fields. Motion: the thin stream of coffee keeps pouring from the pot held high into the tiny cup, the barista yawns without looking, the black cat's head follows the stream up and down. Camera: locked-off camera. Animation feel: limited animation. Do not switch to photorealism or glossy 3D rendering, do not add new characters, objects, text or logos, no morphing, no flicker, no cuts.
```

## Review before acceptance

Check the full clip against the first frame: recognizable character structure, fixed costume and props, consistent palette/texture, stable backgrounds and silhouettes, coherent motion/contact, no flicker, no extra text/logos and no cuts. Keep the recorded result as unreviewed until these checks have evidence.


---

# 03. Painterly Fantasy Anime

[Collection index](higgsfield/README.md) · Source: `Higgsfield_14_Cartoon_Styles_EN.pdf`, pages 9–10.

Status: **source reference / animation untested**. Example 1 has a generated still preview in the accompanying ChatGPT session. No video test or code renderer is included.

## How the style is built — copied from source

Characters and creatures follow retro cel animation: a fine ink contour and hard steps of shadow. Backgrounds are painted in loose gouache with visible brushwork. Three masses carry the colour: a saffron sky, vermilion cloth and nearly black rock.

## Palette — source sRGB guide

| Colour | HEX |
|---|---|
| Saffron | `#E7841B` |
| Vermilion | `#B8361A` |
| Sandstone | `#D19060` |
| Umber | `#784B32` |
| Charcoal | `#3F271F` |
| Blue-grey | `#8E8E96` |

Keywords: retro cel anime; fine ink contour; hard shadow planes; painted gouache background; saffron sky.

## Suggested execution setup — added guidance

- Medium: retro 1980s hand-drawn cel animation over rough painted gouache backgrounds.
- Camera: locked-off camera for the first consistency test.
- Animation feel: hand-drawn animation on twos.
- Use the finished approved illustration as the first frame. The complete prompt below fills the PDF template with these suggestions and the original motion line.
- QC: Keep cel characters separate from gouache backgrounds, with hard shadow bands and restrained film grain.

## Example 1: Caravan on a tortoise

Source image 05, PDF page 9. Source image-model label: **GPT IMAGE 2.6 · 16:9**. Source animation-model label: **Seedance 2.5**.

### Image prompt — copied in full

```text
Epic wide shot in a desert canyon. A colossal ancient tortoise walks slowly between sandstone cliffs carrying a small wooden watchtower and tents on its shell; a young rider in a long vermilion cloak stands at the front railing looking ahead, banners streaming in the wind. Tiny birds circle above, dust rises at the tortoise's feet. Retro hand-drawn fantasy anime frame with a 1980s cel-animation look. Semi-realistic proportions, fine expressive ink contours, cel-painted characters and creatures with clearly separated hard shadow shapes. Rough hand- painted gouache backgrounds: eroded sandstone, nearly black rocks and broad visible brushwork in the sky. Restrained amber light and subtle animation-film grain. Palette: a large saffron-ochre sky, saturated vermilion cloth, warm sandstone, deep umber and charcoal shadows, small cool-blue openings. No text, no lettering, no captions, no logos, no watermark, no frame or border around the image.
```

### Animation motion — copied in full

```text
the colossal tortoise takes one slow heavy step forward, dust rises at its feet, the rider's vermilion cloak and the banners stream in the wind, birds circle in the sky
```

### Ready animation prompt — template filled with suggested setup

```text
Animate this illustration as one shot from a hand-made animated film. The first frame is the exact art direction: keep the same drawing style, line quality, textures, colour palette, character designs and proportions for the whole shot — retro 1980s hand-drawn cel animation over rough painted gouache backgrounds. Motion: the colossal tortoise takes one slow heavy step forward, dust rises at its feet, the rider's vermilion cloak and the banners stream in the wind, birds circle in the sky. Camera: locked-off camera. Animation feel: hand-drawn animation on twos. Do not switch to photorealism or glossy 3D rendering, do not add new characters, objects, text or logos, no morphing, no flicker, no cuts.
```

## Example 2: The colossus head

Source image 06, PDF page 10. Source image-model label: **GPT IMAGE 2.6 · 16:9**. Source animation-model label: **Seedance 2.5**.

### Image prompt — copied in full

```text
Wide shot in open dunes. A young woman mechanic in weathered travel clothes and a vermilion headscarf kneels on the cheek of a gigantic rusted stone-and-bronze colossus head half-buried in sand, tightening a bolt with a long wrench. Her small pack animal waits below, wind drawing sand off the dune crests. Retro hand-drawn fantasy anime frame with a 1980s cel-animation look. Semi-realistic proportions, fine expressive ink contours, cel-painted characters and creatures with clearly separated hard shadow shapes. Rough hand- painted gouache backgrounds: eroded sandstone, nearly black rocks and broad visible brushwork in the sky. Restrained amber light and subtle animation-film grain. Palette: a large saffron-ochre sky, saturated vermilion cloth, warm sandstone, deep umber and charcoal shadows, small cool-blue openings. No text, no lettering, no captions, no logos, no watermark, no frame or border around the image.
```

### Animation motion — copied in full

```text
the mechanic turns the long wrench twice and wipes her forehead, her red headscarf flutters, wind draws sand off the dune crests, the pack animal shifts its weight
```

### Ready animation prompt — template filled with suggested setup

```text
Animate this illustration as one shot from a hand-made animated film. The first frame is the exact art direction: keep the same drawing style, line quality, textures, colour palette, character designs and proportions for the whole shot — retro 1980s hand-drawn cel animation over rough painted gouache backgrounds. Motion: the mechanic turns the long wrench twice and wipes her forehead, her red headscarf flutters, wind draws sand off the dune crests, the pack animal shifts its weight. Camera: locked-off camera. Animation feel: hand-drawn animation on twos. Do not switch to photorealism or glossy 3D rendering, do not add new characters, objects, text or logos, no morphing, no flicker, no cuts.
```

## Review before acceptance

Check the full clip against the first frame: recognizable character structure, fixed costume and props, consistent palette/texture, stable backgrounds and silhouettes, coherent motion/contact, no flicker, no extra text/logos and no cuts. Keep the recorded result as unreviewed until these checks have evidence.


---

# 04. Steppe Modernism

[Collection index](higgsfield/README.md) · Source: `Higgsfield_14_Cartoon_Styles_EN.pdf`, pages 11–12.

Status: **source reference / animation untested**. Example 1 has a generated still preview in the accompanying ChatGPT session. No video test or code renderer is included.

## How the style is built — copied from source

Tempera painting of 1930s regionalist modernism, moved to the steppe. Large simplified colour planes without outlines, soft modelling, towers of flat- bottomed cumulus, tiers of blue-grey hills and red mesas. Ornament stays on clothing and felt only.

## Palette — source sRGB guide

| Colour | HEX |
|---|---|
| Steppe ochre | `#BF8252` |
| Red ochre | `#A45831` |
| Sky blue | `#5D87B2` |
| Blue-grey | `#768296` |
| Ivory | `#F0D5B7` |
| Brown | `#623C2D` |

Keywords: regionalist modernism; flat tonal planes; no outlines; flat- bottomed cumulus; stepped mesas; matte tempera.

## Suggested execution setup — added guidance

- Medium: matte tempera regionalist animation with broad outline-free tonal planes.
- Camera: locked-off camera for the first consistency test.
- Animation feel: hand-drawn animation on twos.
- Use the finished approved illustration as the first frame. The complete prompt below fills the PDF template with these suggestions and the original motion line.
- QC: Keep outline-free broad planes, flat-bottomed clouds and ornament confined to clothing and felt.

## Example 1: The horse race

Source image 07, PDF page 11. Source image-model label: **GPT IMAGE 2.6 · 16:9**. Source animation-model label: **Seedance 2.5**.

### Image prompt — copied in full

```text
Wide panoramic composition with a low horizon. Five young Kazakh riders gallop at full speed across the open steppe in a horse race, leaning low over the necks of their horses, coats and horse tails flying, a long plume of ochre dust behind them. An enormous flat- bottomed cloud tower fills the sky and tiered blue hills close the distance. Painted in the manner of 1930s American Southwest regionalist modernism, transferred to the Central Asian steppe. Poster-like simplification: every form is reduced to two or three broad flat tonal planes with crisp edges and soft modelling, no outlines, no fine detail, no small brush strokes, no photographic realism. Monumental calm figures against the sky, towering banded cumulus clouds with flat bottoms, tiered blue-grey hills, stepped red mesas and faceted rock. Matte tempera surface, decorative ornament confined to coats, felt and saddle cloths. Restricted palette: steppe ochre, red ochre, sky blue, blue-grey, ivory, dark brown. No text, no lettering, no captions, no logos, no watermark, no frame or border around the image.
```

### Animation motion — copied in full

```text
the five riders gallop across the steppe from left to right, horses' legs stretching in full stride, coats and tails streaming, the dust plume rolls behind them, the huge clouds drift very slowly
```

### Ready animation prompt — template filled with suggested setup

```text
Animate this illustration as one shot from a hand-made animated film. The first frame is the exact art direction: keep the same drawing style, line quality, textures, colour palette, character designs and proportions for the whole shot — matte tempera regionalist animation with broad outline-free tonal planes. Motion: the five riders gallop across the steppe from left to right, horses' legs stretching in full stride, coats and tails streaming, the dust plume rolls behind them, the huge clouds drift very slowly. Camera: locked-off camera. Animation feel: hand-drawn animation on twos. Do not switch to photorealism or glossy 3D rendering, do not add new characters, objects, text or logos, no morphing, no flicker, no cuts.
```

## Example 2: Dombra at dusk

Source image 08, PDF page 12. Source image-model label: **GPT IMAGE 2.6 · 16:9**. Source animation-model label: **Seedance 2.5**.

### Image prompt — copied in full

```text
Wide composition at dusk beside a white yurt. An old man in a long ochre coat sits on a felt rug playing a dombra, while a mother, two children and a resting dog listen in a half circle. A tethered horse stands in profile, smoke rises straight from the yurt, stepped red mesas glow in the last light. Painted in the manner of 1930s American Southwest regionalist modernism, transferred to the Central Asian steppe. Poster-like simplification: every form is reduced to two or three broad flat tonal planes with crisp edges and soft modelling, no outlines, no fine detail, no small brush strokes, no photographic realism. Monumental calm figures against the sky, towering banded cumulus clouds with flat bottoms, tiered blue-grey hills, stepped red mesas and faceted rock. Matte tempera surface, decorative ornament confined to coats, felt and saddle cloths. Restricted palette: steppe ochre, red ochre, sky blue, blue-grey, ivory, dark brown. No text, no lettering, no captions, no logos, no watermark, no frame or border around the image.
```

### Animation motion — copied in full

```text
the old man plucks the dombra and nods to the rhythm, the children sway slightly, the dog's ear twitches, smoke rises straight from the yurt, the horse flicks its tail
```

### Ready animation prompt — template filled with suggested setup

```text
Animate this illustration as one shot from a hand-made animated film. The first frame is the exact art direction: keep the same drawing style, line quality, textures, colour palette, character designs and proportions for the whole shot — matte tempera regionalist animation with broad outline-free tonal planes. Motion: the old man plucks the dombra and nods to the rhythm, the children sway slightly, the dog's ear twitches, smoke rises straight from the yurt, the horse flicks its tail. Camera: locked-off camera. Animation feel: hand-drawn animation on twos. Do not switch to photorealism or glossy 3D rendering, do not add new characters, objects, text or logos, no morphing, no flicker, no cuts.
```

## Review before acceptance

Check the full clip against the first frame: recognizable character structure, fixed costume and props, consistent palette/texture, stable backgrounds and silhouettes, coherent motion/contact, no flicker, no extra text/logos and no cuts. Keep the recorded result as unreviewed until these checks have evidence.


---

# 05. Psychedelic Watercolor

[Collection index](higgsfield/README.md) · Source: `Higgsfield_14_Cartoon_Styles_EN.pdf`, pages 13–14.

Status: **source reference / animation untested**. Example 1 has a generated still preview in the accompanying ChatGPT session. No video test or code renderer is included.

## How the style is built — copied from source

A very fine flowing Art Nouveau line and a lot of unpainted paper. One figure is filled with a dense plum and berry shape; everything else is drawn in rose outline, layered like a double exposure. Images flow into one another: hair becomes birds, a dress turns into flowers.

## Palette — source sRGB guide

| Colour | HEX |
|---|---|
| Paper | `#FCF5E8` |
| Berry | `#B83C63` |
| Plum | `#7E284F` |
| Coral | `#CD797E` |
| Powder | `#EAD1C8` |
| Black ink | `#2F2B28` |

Keywords: fine Art Nouveau line; flat plum figure; rose outline double exposure; untouched paper; metamorphosis.

## Suggested execution setup — added guidance

- Medium: fine Art Nouveau ink and watercolour with plum figures and rose-outline double exposures.
- Camera: locked-off camera for the first consistency test.
- Animation feel: hand-drawn animation on twos.
- Use the finished approved illustration as the first frame. The complete prompt below fills the PDF template with these suggestions and the original motion line.
- QC: Keep fine rose outlines distinct from solid plum figures; the first-frame hair/bird or dress/flower design stays intact during motion.

## Example 1: Dance and cranes

Source image 09, PDF page 13. Source image-model label: **NANO BANANA 2.1 · 16:9**. Source animation-model label: **Seedance 2.5**.

### Image prompt — copied in full

```text
Medium shot filling the frame. A dancer in a heavy flat berry-magenta dress spins on one foot, her very long black hair whipping sideways across the whole sheet and turning into a dense flock of long-legged cranes drawn only in rose-pink outline, the birds overlapping each other all the way to the edges. Psychedelic animation illustration in the mood of a 1970s adult art film. Extremely fine continuous flowing ink line with Art Nouveau curves and elongated elegant anatomy. The main figure is filled with flat saturated plum and berry-magenta, with soft watercolour bleeding at the edges and jet-black flowing hair; everything around it is drawn only as rose-pink and coral outline, densely overlapping like a double exposure and filling the sheet edge to edge, with ivory paper showing between the lines. One image melts into another. Minimal facial marks, bold asymmetrical composition, fragile handmade texture. Palette: ivory paper, coral, rose terracotta, berry magenta, plum, a little dark olive. No text, no lettering, no captions, no logos, no watermark, no frame or border around the image.
```

### Animation motion — copied in full

```text
the dancer spins slowly, her dress swirls, her long black hair streams sideways and the outlined cranes flap their wings in a ripple across the sheet
```

### Ready animation prompt — template filled with suggested setup

```text
Animate this illustration as one shot from a hand-made animated film. The first frame is the exact art direction: keep the same drawing style, line quality, textures, colour palette, character designs and proportions for the whole shot — fine Art Nouveau ink and watercolour with plum figures and rose-outline double exposures. Motion: the dancer spins slowly, her dress swirls, her long black hair streams sideways and the outlined cranes flap their wings in a ripple across the sheet. Camera: locked-off camera. Animation feel: hand-drawn animation on twos. Do not switch to photorealism or glossy 3D rendering, do not add new characters, objects, text or logos, no morphing, no flicker, no cuts.
```

## Example 2: Sleeping in poppies

Source image 10, PDF page 14. Source image-model label: **NANO BANANA 2.1 · 16:9**. Source animation-model label: **Seedance 2.5**.

### Image prompt — copied in full

```text
Wide composition with a lot of empty paper. A young woman sleeps on her side, and the hem of her long dress spreads and transforms into a field of coral poppies and pale moths that drift upward and fade into untouched paper. Her dark hair flows in long Art Nouveau curves. Psychedelic animation illustration in the mood of a 1970s adult art film. Extremely fine continuous flowing ink line with Art Nouveau curves and elongated elegant anatomy. Colour is used sparingly and boldly: one or two figures are filled with flat saturated plum and berry-magenta pools with soft watercolour bleeding at the edges, while everything else is drawn only as transparent rose-coloured outline, overlapping like a double exposure. One image melts into another. More than half of the sheet stays untouched ivory paper. Minimal facial marks, asymmetrical composition, fragile handmade texture. Palette: ivory paper, coral, rose terracotta, berry magenta, plum, a little dark olive. No text, no lettering, no captions, no logos, no watermark, no frame or border around the image.
```

### Animation motion — copied in full

```text
the sleeping woman breathes slowly, her long hair drifts in gentle curves, the poppies sway and the pale moths flutter upward and fade into the paper
```

### Ready animation prompt — template filled with suggested setup

```text
Animate this illustration as one shot from a hand-made animated film. The first frame is the exact art direction: keep the same drawing style, line quality, textures, colour palette, character designs and proportions for the whole shot — fine Art Nouveau ink and watercolour with plum figures and rose-outline double exposures. Motion: the sleeping woman breathes slowly, her long hair drifts in gentle curves, the poppies sway and the pale moths flutter upward and fade into the paper. Camera: locked-off camera. Animation feel: hand-drawn animation on twos. Do not switch to photorealism or glossy 3D rendering, do not add new characters, objects, text or logos, no morphing, no flicker, no cuts.
```

## Review before acceptance

Check the full clip against the first frame: recognizable character structure, fixed costume and props, consistent palette/texture, stable backgrounds and silhouettes, coherent motion/contact, no flicker, no extra text/logos and no cuts. Keep the recorded result as unreviewed until these checks have evidence.


---

# 06. Persian Fantasy

[Collection index](higgsfield/README.md) · Source: `Higgsfield_14_Cartoon_Styles_EN.pdf`, pages 15–16.

Status: **source reference / animation untested**. Example 1 has a generated still preview in the accompanying ChatGPT session. No video test or code renderer is included.

## How the style is built — copied from source

Hand-drawn animation inspired by Persian miniature. A large ivory creature with a haughty squint fills most of the frame against a flat lapis sky. A confident contour, two steps of light and shadow, golden walls at the sides and dark red carpets in the corners.

## Palette — source sRGB guide

| Colour | HEX |
|---|---|
| Lapis | `#3D6AE3` |
| Cream | `#FAEEC8` |
| Blue shadow | `#939DAD` |
| Golden ochre | `#E1A859` |
| Dark ochre | `#B66E2D` |
| Dark red | `#3D191C` |

Keywords: Persian miniature animation; thick-and-thin contour; two- plane cel shading; lapis field; ivory creature.

## Suggested execution setup — added guidance

- Medium: Persian-miniature-inspired 2D cel animation with thick-and-thin contours and two-plane shading.
- Camera: locked-off camera for the first consistency test.
- Animation feel: hand-drawn animation on twos.
- Use the finished approved illustration as the first frame. The complete prompt below fills the PDF template with these suggestions and the original motion line.
- QC: Keep ivory creatures, half-closed eyes, lapis sky and exactly two light/shadow planes.

## Example 1: Owl on the balcony

Source image 11, PDF page 15. Source image-model label: **NANO BANANA PRO · 16:9**. Source animation-model label: **Seedance 2.5**.

### Image prompt — copied in full

```text
Low-angle close shot. An enormous ivory-white owl perches on a palace balcony rail, one huge wing half open across the frame, heavy- lidded amber eyes looking down with aristocratic boredom, black-tipped feathers. A tiny falconer in dark red robes stands on the rail beside its talon, offering it a small golden cup. Persian-miniature-inspired hand-drawn fantasy animation with bold graphic simplification. Large flat cel-painted shapes, a confident thick-and-thin ink contour, fine curved detail lines, exactly two planes of light and shadow. The ivory-white creature fills most of the frame and is seen from a low angle against a broad flat lapis-blue sky, with pale slate-blue shadow shapes and near-black markings. Warm golden-ochre palace walls frame the sides, dark red Persian carpets hang in the upper corners, floral ornament only on textiles and borders. Elegant exaggerated silhouette, haughty half-closed eyes. No text, no lettering, no captions, no logos, no watermark, no frame or border around the image.
```

### Animation motion — copied in full

```text
the enormous owl slowly blinks its heavy eyelids, turns its head toward the tiny falconer and ruffles its half-open wing, the falconer lifts the golden cup higher
```

### Ready animation prompt — template filled with suggested setup

```text
Animate this illustration as one shot from a hand-made animated film. The first frame is the exact art direction: keep the same drawing style, line quality, textures, colour palette, character designs and proportions for the whole shot — Persian-miniature-inspired 2D cel animation with thick-and-thin contours and two-plane shading. Motion: the enormous owl slowly blinks its heavy eyelids, turns its head toward the tiny falconer and ruffles its half-open wing, the falconer lifts the golden cup higher. Camera: locked-off camera. Animation feel: hand-drawn animation on twos. Do not switch to photorealism or glossy 3D rendering, do not add new characters, objects, text or logos, no morphing, no flicker, no cuts.
```

## Example 2: Astronomer on a camel

Source image 12, PDF page 16. Source image-model label: **NANO BANANA PRO · 16:9**. Source animation-model label: **Seedance 2.5**.

### Image prompt — copied in full

```text
Wide shot of a palace garden gate. A huge ivory-white camel with a long proud neck, half-closed amber eyes and a haughty expression steps through an ornate arch, carrying a tiny astronomer in dark red robes who holds a brass astrolabe up to the sky. Cypress trees and a tiled pool beside the path. Persian-miniature-inspired hand-drawn fantasy animation with bold graphic simplification. Large flat cel-painted shapes, a confident thick-and-thin ink contour, fine curved detail lines, exactly two planes of light and shadow. The ivory-white creature fills most of the frame and is seen from a low angle against a broad flat lapis-blue sky, with pale slate-blue shadow shapes and near-black markings. Warm golden-ochre palace walls frame the sides, dark red Persian carpets hang in the upper corners, floral ornament only on textiles and borders. Elegant exaggerated silhouette, haughty half-closed eyes. No text, no lettering, no captions, no logos, no watermark, no frame or border around the image.
```

### Animation motion — copied in full

```text
the huge camel takes two slow proud steps through the arch and lowers its eyelids, the tiny astronomer lifts the astrolabe toward the sky, the cypress tops sway
```

### Ready animation prompt — template filled with suggested setup

```text
Animate this illustration as one shot from a hand-made animated film. The first frame is the exact art direction: keep the same drawing style, line quality, textures, colour palette, character designs and proportions for the whole shot — Persian-miniature-inspired 2D cel animation with thick-and-thin contours and two-plane shading. Motion: the huge camel takes two slow proud steps through the arch and lowers its eyelids, the tiny astronomer lifts the astrolabe toward the sky, the cypress tops sway. Camera: locked-off camera. Animation feel: hand-drawn animation on twos. Do not switch to photorealism or glossy 3D rendering, do not add new characters, objects, text or logos, no morphing, no flicker, no cuts.
```

## Review before acceptance

Check the full clip against the first frame: recognizable character structure, fixed costume and props, consistent palette/texture, stable backgrounds and silhouettes, coherent motion/contact, no flicker, no extra text/logos and no cuts. Keep the recorded result as unreviewed until these checks have evidence.


---

# 07. European Grotesque

[Collection index](higgsfield/README.md) · Source: `Higgsfield_14_Cartoon_Styles_EN.pdf`, pages 17–18.

Status: **source reference / animation untested**. Example 1 has a generated still preview in the accompanying ChatGPT session. No video test or code renderer is included.

## How the style is built — copied from source

The design is built on caricature: a giant nose, tiny eyes, a pear-shaped body on short legs or a stretched bony figure. A lively uneven pencil-and-ink line, matte flat fills and one simple shadow. The background is made of a few large colour planes.

## Palette — source sRGB guide

| Colour | HEX |
|---|---|
| Ochre | `#D49038` |
| Cream yellow | `#F1C37E` |
| Dark teal | `#274B4B` |
| Burgundy | `#762A23` |
| Rust | `#99552E` |
| Ink | `#32231B` |

Keywords: grotesque caricature; wobbly pencil-ink line; flat matte fills; one cel shadow; sparse flat background.

## Suggested execution setup — added guidance

- Medium: flat matte 2D grotesque caricature with loose pencil-and-ink contours.
- Camera: locked-off camera for the first consistency test.
- Animation feel: hand-drawn animation on twos.
- Use the finished approved illustration as the first frame. The complete prompt below fills the PDF template with these suggestions and the original motion line.
- QC: Keep deliberately uneven contours, grotesque proportions, sparse backgrounds and one simple shadow.

## Example 1: Piano on a tricycle

Source image 13, PDF page 17. Source image-model label: **GPT IMAGE 2.6 · 16:9**. Source animation-model label: **Seedance 2.5**.

### Image prompt — copied in full

```text
Wide shot of a rainy street in an old European town. A tiny hunched old lady with an enormous nose pedals a rickety cargo tricycle that carries a full-size black grand piano tied with rope; a fat sleepy bulldog sits on top of the piano under a small burgundy umbrella. Behind them only a plain ochre wall with one door and a petrol-teal pavement; rain is drawn as thin vertical pencil strokes over the whole frame. European hand-drawn 2D feature-animation frame built on grotesque caricature. Flat matte colour shapes with almost no rendering: each form is one flat fill plus one simple cel shadow shape, drawn with a thin loose slightly wobbly pencil-and-ink outline. Strongly exaggerated anatomy: enormous noses, tiny eyes, heavy pear-shaped torsos on small sturdy legs or impossibly stretched bony figures, hunched posture, jutting elbows and long fingers, asymmetrical faces. The characters dominate the frame; the background is sparse, built from a few large flat colour planes, with no detailed textures, no painterly lighting and no reflections. Dry melancholy humour. Palette: ochre walls, warm cream-yellow highlights, deep petrol teal, burgundy, rust, ink black. No text, no lettering, no captions, no logos, no watermark, no frame or border around the image.
```

### Animation motion — copied in full

```text
the tiny old lady pedals with effort and the tricycle rolls slowly forward over the cobbles, the piano sways against its ropes, thin rain falls, the bulldog on top blinks sleepily under the umbrella
```

### Ready animation prompt — template filled with suggested setup

```text
Animate this illustration as one shot from a hand-made animated film. The first frame is the exact art direction: keep the same drawing style, line quality, textures, colour palette, character designs and proportions for the whole shot — flat matte 2D grotesque caricature with loose pencil-and-ink contours. Motion: the tiny old lady pedals with effort and the tricycle rolls slowly forward over the cobbles, the piano sways against its ropes, thin rain falls, the bulldog on top blinks sleepily under the umbrella. Camera: locked-off camera. Animation feel: hand-drawn animation on twos. Do not switch to photorealism or glossy 3D rendering, do not add new characters, objects, text or logos, no morphing, no flicker, no cuts.
```

## Example 2: Three waiters

Source image 14, PDF page 18. Source image-model label: **GPT IMAGE 2.6 · 16:9**. Source animation-model label: **Seedance 2.5**.

### Image prompt — copied in full

```text
Wide shot of a narrow spiral staircase in an old restaurant. Three extremely tall bony waiters in burgundy jackets carry one gigantic steaming soup tureen up the stairs, bodies bent at impossible angles, each looking suspiciously at the others. A small dog follows a falling drop of soup with its eyes. European hand-drawn 2D feature-animation frame built on grotesque caricature. Flat matte colour shapes with almost no rendering: each form is one flat fill plus one simple cel shadow shape, drawn with a thin loose slightly wobbly pencil-and-ink outline. Strongly exaggerated anatomy: enormous noses, tiny eyes, heavy pear-shaped torsos on small sturdy legs or impossibly stretched bony figures, hunched posture, jutting elbows and long fingers, asymmetrical faces. The characters dominate the frame; the background is sparse, built from a few large flat colour planes, with no detailed textures, no painterly lighting and no reflections. Dry melancholy humour. Palette: ochre walls, warm cream-yellow highlights, deep petrol teal, burgundy, rust, ink black. No text, no lettering, no captions, no logos, no watermark, no frame or border around the image.
```

### Animation motion — copied in full

```text
the three waiters climb one step in turn, bodies swaying, the huge tureen tilts and steam curls upward, one drop of soup falls and the small dog follows it with its eyes
```

### Ready animation prompt — template filled with suggested setup

```text
Animate this illustration as one shot from a hand-made animated film. The first frame is the exact art direction: keep the same drawing style, line quality, textures, colour palette, character designs and proportions for the whole shot — flat matte 2D grotesque caricature with loose pencil-and-ink contours. Motion: the three waiters climb one step in turn, bodies swaying, the huge tureen tilts and steam curls upward, one drop of soup falls and the small dog follows it with its eyes. Camera: locked-off camera. Animation feel: hand-drawn animation on twos. Do not switch to photorealism or glossy 3D rendering, do not add new characters, objects, text or logos, no morphing, no flicker, no cuts.
```

## Review before acceptance

Check the full clip against the first frame: recognizable character structure, fixed costume and props, consistent palette/texture, stable backgrounds and silhouettes, coherent motion/contact, no flicker, no extra text/logos and no cuts. Keep the recorded result as unreviewed until these checks have evidence.


---

# 08. UPA / Cartoon Modern

[Collection index](higgsfield/README.md) · Source: `Higgsfield_14_Cartoon_Styles_EN.pdf`, pages 19–20.

Status: **source reference / animation untested**. Example 1 has a generated still preview in the accompanying ChatGPT session. No video test or code renderer is included.

## How the style is built — copied from source

Modernist limited animation of the 1950s. Characters are assembled from circles, wedges and narrow rectangles; faces take two or three marks. Space is flat, perspective is skewed, furniture stands on thin legs. Large fields of coral, cream and turquoise, black silhouettes.

## Palette — source sRGB guide

| Colour | HEX |
|---|---|
| Coral | `#F48870` |
| Cream | `#F2E7CB` |
| Turquoise | `#8BBBBB` |
| Red | `#B02819` |
| Mustard | `#F1A649` |
| Charcoal | `#0D0D0D` |

Keywords: Cartoon Modern; limited animation; circles, wedges, rectangles; skewed perspective; flat gouache fields.

## Suggested execution setup — added guidance

- Medium: 1950s geometric Cartoon Modern limited animation with flat gouache fields.
- Camera: locked-off camera for the first consistency test.
- Animation feel: limited animation.
- Use the finished approved illustration as the first frame. The complete prompt below fills the PDF template with these suggestions and the original motion line.
- QC: Keep wedge/circle/rectangle anatomy, skewed perspective and limited movement; avoid adding volumetric rendering.

## Example 1: Jazz in the living room

Source image 15, PDF page 19. Source image-model label: **RECRAFT V4.1 · 16:9**. Source animation-model label: **Seedance 2.5**.

### Image prompt — copied in full

```text
Wide shot of a mid-century living room turned into a jazz club. A quartet plays: a wedge-shaped pianist bent over a skewed piano, a tall thin bassist whose double bass is taller than the room and pokes through the ceiling, a round drummer, and a trumpeter leaning back at a steep diagonal. A cat sleeps on the piano lid, a slanted floor lamp glows mustard. Mid-century modern limited-animation style of the 1950s (Cartoon Modern). Characters are constructed from circles, wedges and narrow rectangles with minimal facial marks, elegant asymmetry and expressive simplified anatomy. Flattened geometric space with skewed perspective and sparse furniture on thin legs, large uninterrupted fields of colour, opaque gouache, sparse offset outlines, occasional small painted shadows and gentle vintage grain, quiet visual comedy. Palette: dusty coral, red, mustard yellow, muted turquoise, cream, charcoal silhouettes. No text, no lettering, no captions, no logos, no watermark, no frame or border around the image.
```

### Animation motion — copied in full

```text
the jazz band plays in snappy limited animation: the pianist's hands hop over the keys, the bassist plucks the tall bass, the drummer taps, the trumpeter sways back, the cat's tail swings to the beat
```

### Ready animation prompt — template filled with suggested setup

```text
Animate this illustration as one shot from a hand-made animated film. The first frame is the exact art direction: keep the same drawing style, line quality, textures, colour palette, character designs and proportions for the whole shot — 1950s geometric Cartoon Modern limited animation with flat gouache fields. Motion: the jazz band plays in snappy limited animation: the pianist's hands hop over the keys, the bassist plucks the tall bass, the drummer taps, the trumpeter sways back, the cat's tail swings to the beat. Camera: locked-off camera. Animation feel: limited animation. Do not switch to photorealism or glossy 3D rendering, do not add new characters, objects, text or logos, no morphing, no flicker, no cuts.
```

## Example 2: A very long dachshund

Source image 16, PDF page 20. Source image-model label: **RECRAFT V4.1 · 16:9**. Source animation-model label: **Seedance 2.5**.

### Image prompt — copied in full

```text
Wide shot of a skewed city crosswalk. A tiny round man in a hat walks an absurdly long dachshund whose body stretches across the entire crossing, front paws already on the far pavement, back paws still on the near one, while a row of geometric cars waits patiently. Flat coral and turquoise buildings. Mid-century modern limited-animation style of the 1950s (Cartoon Modern). Characters are constructed from circles, wedges and narrow rectangles with minimal facial marks, elegant asymmetry and expressive simplified anatomy. Flattened geometric space with skewed perspective and sparse furniture on thin legs, large uninterrupted fields of colour, opaque gouache, sparse offset outlines, occasional small painted shadows and gentle vintage grain, quiet visual comedy. Palette: dusty coral, red, mustard yellow, muted turquoise, cream, charcoal silhouettes. No text, no lettering, no captions, no logos, no watermark, no frame or border around the image.
```

### Animation motion — copied in full

```text
the tiny man walks forward in snappy steps, the very long dachshund trots after him, its body rippling like a wave, the waiting cars bounce gently in place
```

### Ready animation prompt — template filled with suggested setup

```text
Animate this illustration as one shot from a hand-made animated film. The first frame is the exact art direction: keep the same drawing style, line quality, textures, colour palette, character designs and proportions for the whole shot — 1950s geometric Cartoon Modern limited animation with flat gouache fields. Motion: the tiny man walks forward in snappy steps, the very long dachshund trots after him, its body rippling like a wave, the waiting cars bounce gently in place. Camera: locked-off camera. Animation feel: limited animation. Do not switch to photorealism or glossy 3D rendering, do not add new characters, objects, text or logos, no morphing, no flicker, no cuts.
```

## Review before acceptance

Check the full clip against the first frame: recognizable character structure, fixed costume and props, consistent palette/texture, stable backgrounds and silhouettes, coherent motion/contact, no flicker, no extra text/logos and no cuts. Keep the recorded result as unreviewed until these checks have evidence.


---

# 09. Textile Collage

[Collection index](higgsfield/README.md) · Source: `Higgsfield_14_Cartoon_Styles_EN.pdf`, pages 21–22.

Status: **source reference / animation untested**. Example 1 has a generated still preview in the accompanying ChatGPT session. No video test or code renderer is included.

## How the style is built — copied from source

Every shape is cut from cloth: you can see the weave, the frayed edge and a few stitches. Faces are naive: two dots, a short line for the nose and a round cheek patch. The small calico print lives only on clothing and quilts; the background is unbleached linen.

## Palette — source sRGB guide

| Colour | HEX |
|---|---|
| Linen | `#DBD2C9` |
| Calico red | `#AB3B42` |
| Bordeaux | `#75121B` |
| Dark green | `#18231C` |
| Sage | `#989587` |
| Peach | `#F0AE8C` |

Keywords: fabric collage; visible weave; frayed edges; running stitches; dot-eye faces; calico print.

## Suggested execution setup — added guidance

- Medium: flat woven-cotton fabric collage with frayed edges, running stitches and a linen background.
- Camera: locked-off camera for the first consistency test.
- Animation feel: limited animation.
- Use the finished approved illustration as the first frame. The complete prompt below fills the PDF template with these suggestions and the original motion line.
- QC: Keep visible cotton weave, cut edges and simple dot-eye faces; prevent drift into plush, felt or glossy 3D.

## Example 1: Quilts in the wind

Source image 17, PDF page 21. Source image-model label: **RECRAFT V4.1 · 16:9**. Source animation-model label: **Seedance 2.5**.

### Image prompt — copied in full

```text
Wide shot on a windy green hillside above a small village. A round-faced grandmother and her little granddaughter pin three enormous patchwork quilts to a long clothesline; the wind lifts the quilts like sails, and a white goat tugs stubbornly at the corner of one quilt. Both figures are fully visible, arms raised to the line. Flat fabric-collage animation still. Every shape is a cut piece of thin woven cotton with softly frayed edges and clearly visible weave, held by a few running stitches. Plain naive characters, not cute: plump rounded bodies, hair as one flat dark piece of cloth, faces reduced to two small black dot eyes, one short hooked line for the nose, a tiny line mouth and one round pink cheek patch; no big eyes, no kawaii features, no embroidered shading. Large simple shapes and close framing, flat layered space with coarse unbleached linen as the background, a tiny calico floral print only on clothing and quilts. Soft even light. Palette: faded calico red, deep leaf green, sage green, unbleached linen, peach, pale sky blue. No text, no lettering, no captions, no logos, no watermark, no frame or border around the image.
```

### Animation motion — copied in full

```text
the wind keeps lifting and rippling the big patchwork quilts on the line, the two figures hold the fabric with raised arms and sway slightly, the goat hops forward and tugs the quilt corner
```

### Ready animation prompt — template filled with suggested setup

```text
Animate this illustration as one shot from a hand-made animated film. The first frame is the exact art direction: keep the same drawing style, line quality, textures, colour palette, character designs and proportions for the whole shot — flat woven-cotton fabric collage with frayed edges, running stitches and a linen background. Motion: the wind keeps lifting and rippling the big patchwork quilts on the line, the two figures hold the fabric with raised arms and sway slightly, the goat hops forward and tugs the quilt corner. Camera: locked-off camera. Animation feel: limited animation. Do not switch to photorealism or glossy 3D rendering, do not add new characters, objects, text or logos, no morphing, no flicker, no cuts.
```

## Example 2: The beekeeper

Source image 18, PDF page 22. Source image-model label: **RECRAFT V4.1 · 16:9**. Source animation-model label: **Seedance 2.5**.

### Image prompt — copied in full

```text
Medium-wide shot in an orchard in bloom. A plump beekeeper in a linen suit and a netted hat lifts the lid of a small wooden hive while a calm swarm of big round bees, each cut from yellow cloth with black stitched stripes and white gauze wings, floats around him in a loose spiral. A row of pastel hives and one apple tree heavy with blossom stand behind him. Flat fabric-collage animation still. Every shape is a cut piece of thin woven cotton with softly frayed edges and clearly visible weave, held by a few running stitches. Plain naive characters, not cute: plump rounded bodies, hair as one flat dark piece of cloth, faces reduced to two small black dot eyes, one short hooked line for the nose, a tiny line mouth and one round pink cheek patch; no big eyes, no kawaii features, no embroidered shading. Large simple shapes and close framing, flat layered space with coarse unbleached linen as the background, a tiny calico floral print only on clothing and quilts. Soft even light. Palette: faded calico red, deep leaf green, sage green, unbleached linen, peach, pale sky blue. No text, no lettering, no captions, no logos, no watermark, no frame or border around the image.
```

### Animation motion — copied in full

```text
the beekeeper slowly lifts the hive lid, the fabric bees circle around him in a loose spiral, blossom petals drift down from the apple tree
```

### Ready animation prompt — template filled with suggested setup

```text
Animate this illustration as one shot from a hand-made animated film. The first frame is the exact art direction: keep the same drawing style, line quality, textures, colour palette, character designs and proportions for the whole shot — flat woven-cotton fabric collage with frayed edges, running stitches and a linen background. Motion: the beekeeper slowly lifts the hive lid, the fabric bees circle around him in a loose spiral, blossom petals drift down from the apple tree. Camera: locked-off camera. Animation feel: limited animation. Do not switch to photorealism or glossy 3D rendering, do not add new characters, objects, text or logos, no morphing, no flicker, no cuts.
```

## Review before acceptance

Check the full clip against the first frame: recognizable character structure, fixed costume and props, consistent palette/texture, stable backgrounds and silhouettes, coherent motion/contact, no flicker, no extra text/logos and no cuts. Keep the recorded result as unreviewed until these checks have evidence.


---

# 10. Vintage Toy Miniatures

[Collection index](higgsfield/README.md) · Source: `Higgsfield_14_Cartoon_Styles_EN.pdf`, pages 23–24.

Status: **source reference / animation untested**. Example 1 has a generated still preview in the accompanying ChatGPT session. No video test or code renderer is included.

## How the style is built — copied from source

A frame from a puppet film: hand-painted tin robots on a real miniature set. Simple forms made of cylinders and boxes, thick turquoise enamel chipped down to metal, round hinge joints. Cream plaster, red rims, a black sky and hard low light.

## Palette — source sRGB guide

| Colour | HEX |
|---|---|
| Turquoise | `#72886E` |
| Plaster | `#F1C9A2` |
| Red rim | `#A4412D` |
| Lunar sand | `#B0927A` |
| Rust | `#785438` |
| Black sky | `#080505` |

Keywords: stop-motion tin toys; chipped turquoise enamel; cylinder- and-box forms; miniature set; hard low sun.

## Suggested execution setup — added guidance

- Medium: stop-motion hand-painted tin toys with chipped turquoise enamel on a real miniature set.
- Camera: locked-off camera for the first consistency test.
- Animation feel: stop-motion at 12 fps.
- Use the finished approved illustration as the first frame. The complete prompt below fills the PDF template with these suggestions and the original motion line.
- QC: Keep chipped enamel, clamp hands, simple hinge joints and miniature-set scale; avoid sleek modern robots.

## Example 1: The lighthouse keeper

Source image 19, PDF page 23. Source image-model label: **GPT IMAGE 2.6 · 16:9**. Source animation-model label: **Seedance 2.5**.

### Image prompt — copied in full

```text
Medium close shot. A chunky turquoise robot lighthouse keeper leans out of a round window in a cream plaster tower, holding a small red lantern in one clamp hand and squinting into the distance. A strip of grey lunar ground and black sky beside the tower. Stop-motion puppet film still with old hand-painted tin toy robots on a real miniature set. Chunky simple forms made of cylinders and boxes, thick turquoise enamel paint heavily chipped and worn to bare metal at the edges, simple round hinge joints, two small eyes and a grumpy little mouth. Cream plaster buildings with cherry-red painted rims, pale lunar sand, flat black sky. Warm low sunlight with hard shadows, shallow depth of field, close character framing, 1960s retro-futurism. No text, no lettering, no captions, no logos, no watermark, no frame or border around the image.
```

### Animation motion — copied in full

```text
the robot lighthouse keeper swings the red lantern slowly left and right, turns his head with a stiff mechanical motion and blinks, the lantern light flickers
```

### Ready animation prompt — template filled with suggested setup

```text
Animate this illustration as one shot from a hand-made animated film. The first frame is the exact art direction: keep the same drawing style, line quality, textures, colour palette, character designs and proportions for the whole shot — stop-motion hand-painted tin toys with chipped turquoise enamel on a real miniature set. Motion: the robot lighthouse keeper swings the red lantern slowly left and right, turns his head with a stiff mechanical motion and blinks, the lantern light flickers. Camera: locked-off camera. Animation feel: stop-motion at 12 fps. Do not switch to photorealism or glossy 3D rendering, do not add new characters, objects, text or logos, no morphing, no flicker, no cuts.
```

## Example 2: Postman on a scooter

Source image 20, PDF page 24. Source image-model label: **GPT IMAGE 2.6 · 16:9**. Source animation-model label: **Seedance 2.5**.

### Image prompt — copied in full

```text
Medium-wide shot on a lunar road. A turquoise tin robot postman rides a cream tin scooter with a red mailbag, holding one white envelope high in his clamp hand. A tiny cream post office with a red roof and a row of tin street lamps recede behind him, a fine trail of grey dust rising from the wheel. Stop-motion puppet film still with old hand-painted tin toy robots on a real miniature set. Chunky simple forms made of cylinders and boxes, thick turquoise enamel paint heavily chipped and worn to bare metal at the edges, simple round hinge joints, two small eyes and a grumpy little mouth. Cream plaster buildings with cherry-red painted rims, pale lunar sand, flat black sky. Warm low sunlight with hard shadows, shallow depth of field, close character framing, 1960s retro-futurism. No text, no lettering, no captions, no logos, no watermark, no frame or border around the image.
```

### Animation motion — copied in full

```text
the robot postman rides the scooter forward and waves the envelope with a stiff mechanical arm, dust trails from the wheel, the street lamps pass by
```

### Ready animation prompt — template filled with suggested setup

```text
Animate this illustration as one shot from a hand-made animated film. The first frame is the exact art direction: keep the same drawing style, line quality, textures, colour palette, character designs and proportions for the whole shot — stop-motion hand-painted tin toys with chipped turquoise enamel on a real miniature set. Motion: the robot postman rides the scooter forward and waves the envelope with a stiff mechanical arm, dust trails from the wheel, the street lamps pass by. Camera: locked-off camera. Animation feel: stop-motion at 12 fps. Do not switch to photorealism or glossy 3D rendering, do not add new characters, objects, text or logos, no morphing, no flicker, no cuts.
```

## Review before acceptance

Check the full clip against the first frame: recognizable character structure, fixed costume and props, consistent palette/texture, stable backgrounds and silhouettes, coherent motion/contact, no flicker, no extra text/logos and no cuts. Keep the recorded result as unreviewed until these checks have evidence.


---

# 11. Geometric Gouache

[Collection index](higgsfield/README.md) · Source: `Higgsfield_14_Cartoon_Styles_EN.pdf`, pages 25–26.

Status: **source reference / animation untested**. Example 1 has a generated still preview in the accompanying ChatGPT session. No video test or code renderer is included.

## How the style is built — copied from source

A flat graphic Western. Elongated figures, angular heads, heavy eyelids, broad moustaches and huge flat hat brims. Clothing reads as large black masses, dry matte gouache softens the edges. Cream adobe walls, a cobalt sky and a turquoise neckerchief as the accent.

## Palette — source sRGB guide

| Colour | HEX |
|---|---|
| Cobalt | `#205DCF` |
| Cream | `#F3D4A6` |
| Charcoal | `#2F2926` |
| Ochre | `#E29C5D` |
| Leather | `#825132` |
| Turquoise | `#57848A` |

Keywords: flat graphic Western; angular heads; wide flat hat brims; dry matte gouache; clear colour planes.

## Suggested execution setup — added guidance

- Medium: flat graphic Western gouache with angular figures, broad hat brims and separate colour planes.
- Camera: locked-off camera for the first consistency test.
- Animation feel: limited animation.
- Use the finished approved illustration as the first frame. The complete prompt below fills the PDF template with these suggestions and the original motion line.
- QC: Keep broad hat brims, angular faces, dry matte gouache and shallow graphic space.

## Example 1: High noon

Source image 21, PDF page 25. Source image-model label: **GPT IMAGE 2.6 · 16:9**. Source animation-model label: **Seedance 2.5**.

### Image prompt — copied in full

```text
Wide symmetrical shot of a dusty main street at high noon. Two very tall lanky cowboys stand far apart facing each other for a duel, hands hovering at their belts, while one small white chicken strolls calmly across the empty street exactly between them. Cream adobe buildings line both sides under a huge cobalt sky; both full figures and their short noon shadows are visible. Flat graphic Western storybook animation still. Elongated geometric figures with long angular heads, heavy upper eyelids, broad black moustaches and very wide flat hat brims; clothing reduced to large simple shapes. Matte dry-gouache texture with soft dry edges, sparse fine facial marks, shallow graphic space, clearly separated colour planes and restrained flat shadows. Palette: charcoal black clothing masses, cream adobe walls, cobalt- blue sky, small turquoise neckerchief accents, leather brown, muted ochre ground. No text, no lettering, no captions, no logos, no watermark, no frame or border around the image.
```

### Animation motion — copied in full

```text
the two cowboys stay almost frozen, only their fingers twitch near their belts and their neckerchiefs flutter slightly, while the white chicken walks across the street between them pecking the ground
```

### Ready animation prompt — template filled with suggested setup

```text
Animate this illustration as one shot from a hand-made animated film. The first frame is the exact art direction: keep the same drawing style, line quality, textures, colour palette, character designs and proportions for the whole shot — flat graphic Western gouache with angular figures, broad hat brims and separate colour planes. Motion: the two cowboys stay almost frozen, only their fingers twitch near their belts and their neckerchiefs flutter slightly, while the white chicken walks across the street between them pecking the ground. Camera: locked-off camera. Animation feel: limited animation. Do not switch to photorealism or glossy 3D rendering, do not add new characters, objects, text or logos, no morphing, no flicker, no cuts.
```

## Example 2: The barber

Source image 22, PDF page 26. Source image-model label: **GPT IMAGE 2.6 · 16:9**. Source animation-model label: **Seedance 2.5**.

### Image prompt — copied in full

```text
Medium shot outside a small frontier barber shop. A solemn barber in a charcoal waistcoat trims the gigantic black moustache of a customer seated in a wooden chair; the moustache is so wide it extends past both of the customer's shoulders. Scissors, a striped barber pole and a cream wall behind them. Flat graphic Western storybook animation still. Elongated geometric figures with long angular heads, heavy upper eyelids, broad black moustaches and very wide flat hat brims; clothing reduced to large simple shapes. Matte dry-gouache texture with soft dry edges, sparse fine facial marks, shallow graphic space, clearly separated colour planes and restrained flat shadows. Palette: charcoal black clothing masses, cream adobe walls, cobalt-blue sky, small turquoise neckerchief accents, leather brown, muted ochre ground. No text, no lettering, no captions, no logos, no watermark, no frame or border around the image.
```

### Animation motion — copied in full

```text
the barber snips the scissors along the gigantic moustache, the customer's eyes follow the blades left and right, the barber pole stripes turn slowly
```

### Ready animation prompt — template filled with suggested setup

```text
Animate this illustration as one shot from a hand-made animated film. The first frame is the exact art direction: keep the same drawing style, line quality, textures, colour palette, character designs and proportions for the whole shot — flat graphic Western gouache with angular figures, broad hat brims and separate colour planes. Motion: the barber snips the scissors along the gigantic moustache, the customer's eyes follow the blades left and right, the barber pole stripes turn slowly. Camera: locked-off camera. Animation feel: limited animation. Do not switch to photorealism or glossy 3D rendering, do not add new characters, objects, text or logos, no morphing, no flicker, no cuts.
```

## Review before acceptance

Check the full clip against the first frame: recognizable character structure, fixed costume and props, consistent palette/texture, stable backgrounds and silhouettes, coherent motion/contact, no flicker, no extra text/logos and no cuts. Keep the recorded result as unreviewed until these checks have evidence.


---

# 12. Grainy Silhouette Illustration

[Collection index](higgsfield/README.md) · Source: `Higgsfield_14_Cartoon_Styles_EN.pdf`, pages 27–28.

Status: **source reference / animation untested**. Example 1 has a generated still preview in the accompanying ChatGPT session. No video test or code renderer is included.

## How the style is built — copied from source

An illustration like an old two-colour silkscreen print. Dark unbroken silhouettes lie on a large field of night blue; a second layer of warm ochre is used for coats, reeds and light. Light is drawn as a flat shape, with no gradients. Grain and worn edges in every plane.

## Palette — source sRGB guide

| Colour | HEX |
|---|---|
| Night blue | `#35487C` |
| Periwinkle | `#5A6AA3` |
| Near black | `#212A43` |
| Ochre | `#E6A059` |
| Reed | `#BD875A` |
| Warm light | `#E7C696` |

Keywords: two-colour silkscreen; unbroken silhouettes; stipple grain; flat ochre light; night-blue field.

## Suggested execution setup — added guidance

- Medium: flat grainy two-colour silkscreen-style silhouettes with ochre light shapes.
- Camera: locked-off camera for the first consistency test.
- Animation feel: limited animation.
- Use the finished approved illustration as the first frame. The complete prompt below fills the PDF template with these suggestions and the original motion line.
- QC: Keep light as a flat ochre shape, with grain across every field; avoid bloom, gradients and realistic reflections.

## Example 1: Above the whale

Source image 23, PDF page 27. Source image-model label: **GPT IMAGE 2.6 · 16:9**. Source animation-model label: **Seedance 2.5**.

### Image prompt — copied in full

```text
Wide shot of a calm night sea. A small rowing boat with one hunched lighthouse keeper and a glowing lantern crosses the frame toward a tiny island lighthouse on the horizon. Beneath the boat, the enormous dark silhouette of a whale glides silently under the surface, far larger than the boat. A thin crescent moon above. Grainy print-like illustration for 2D animation, like an old two-colour silkscreen print. Only flat shapes: broad unbroken near-black and dark-blue silhouettes on one big field of night blue, and a second layer of warm ochre for coats, reeds and light. No realistic lighting, no glow gradients, no reflections; light is drawn as a flat ochre shape. Dry-brush marks, rough worn edges and visible stipple grain in every field. Simplified elongated figures with mask-like faces and tiny pale eyes. Flat graphic space with large quiet areas and an uncluttered nocturnal composition. Palette: night blue, periwinkle, near-black, warm ochre, reed amber, pale lantern cream. No text, no lettering, no captions, no logos, no watermark, no frame or border around the image.
```

### Animation motion — copied in full

```text
the keeper rows with slow steady strokes, the lantern light flickers softly, and the huge whale silhouette glides slowly forward under the boat, its tail moving once
```

### Ready animation prompt — template filled with suggested setup

```text
Animate this illustration as one shot from a hand-made animated film. The first frame is the exact art direction: keep the same drawing style, line quality, textures, colour palette, character designs and proportions for the whole shot — flat grainy two-colour silkscreen-style silhouettes with ochre light shapes. Motion: the keeper rows with slow steady strokes, the lantern light flickers softly, and the huge whale silhouette glides slowly forward under the boat, its tail moving once. Camera: locked-off camera. Animation feel: limited animation. Do not switch to photorealism or glossy 3D rendering, do not add new characters, objects, text or logos, no morphing, no flicker, no cuts.
```

## Example 2: Bus stop in the field

Source image 24, PDF page 28. Source image-model label: **GPT IMAGE 2.6 · 16:9**. Source animation-model label: **Seedance 2.5**.

### Image prompt — copied in full

```text
Wide shot of a lonely bus stop in a snowy field at night. A small girl in a long coat and a tall thin fox standing upright wait side by side under a single street lamp that casts one warm cone of light. Distant dark forest line, falling snow as sparse grainy flecks. Grainy print-like illustration for 2D animation, like an old two-colour silkscreen print. Only flat shapes: broad unbroken near-black and dark-blue silhouettes on one big field of night blue, and a second layer of warm ochre for coats, reeds and light. No realistic lighting, no glow gradients, no reflections; light is drawn as a flat ochre shape. Dry-brush marks, rough worn edges and visible stipple grain in every field. Simplified elongated figures with mask-like faces and tiny pale eyes. Flat graphic space with large quiet areas and an uncluttered nocturnal composition. Palette: night blue, periwinkle, near-black, warm ochre, reed amber, pale lantern cream. No text, no lettering, no captions, no logos, no watermark, no frame or border around the image.
```

### Animation motion — copied in full

```text
sparse snow falls through the flat cone of lamp light, the girl shifts from foot to foot, the fox's tail sways once, both turn their heads toward the road
```

### Ready animation prompt — template filled with suggested setup

```text
Animate this illustration as one shot from a hand-made animated film. The first frame is the exact art direction: keep the same drawing style, line quality, textures, colour palette, character designs and proportions for the whole shot — flat grainy two-colour silkscreen-style silhouettes with ochre light shapes. Motion: sparse snow falls through the flat cone of lamp light, the girl shifts from foot to foot, the fox's tail sways once, both turn their heads toward the road. Camera: locked-off camera. Animation feel: limited animation. Do not switch to photorealism or glossy 3D rendering, do not add new characters, objects, text or logos, no morphing, no flicker, no cuts.
```

## Review before acceptance

Check the full clip against the first frame: recognizable character structure, fixed costume and props, consistent palette/texture, stable backgrounds and silhouettes, coherent motion/contact, no flicker, no extra text/logos and no cuts. Keep the recorded result as unreviewed until these checks have evidence.


---

# 13. Painted Ceramic Illustration

[Collection index](higgsfield/README.md) · Source: `Higgsfield_14_Cartoon_Styles_EN.pdf`, pages 29–30.

Status: **source reference / animation untested**. Example 1 has a generated still preview in the accompanying ChatGPT session. No video test or code renderer is included.

## How the style is built — copied from source

Stop-motion with matte painted clay figures. Bodies are shaped like eggs and rounded cones, with tiny arms, dot eyes and a carrot nose. A rough milk-white surface, coarse cobalt stripes, no glossy glaze. Shot in a seaside set with shallow depth of field.

## Palette — source sRGB guide

| Colour | HEX |
|---|---|
| Milk white | `#DBD0C5` |
| Cobalt | `#2F4068` |
| Sky blue | `#9AB6C5` |
| Sand | `#D2BFAE` |
| Mustard | `#D7A266` |
| Dark wood | `#53392A` |

Keywords: matte painted clay; egg-shaped figures; rough cobalt stripes; stop-motion look; shallow depth of field.

## Suggested execution setup — added guidance

- Medium: stop-motion matte painted clay figures with rough cobalt stripes in a seaside miniature set.
- Camera: locked-off camera for the first consistency test.
- Animation feel: stop-motion at 12 fps.
- Use the finished approved illustration as the first frame. The complete prompt below fills the PDF template with these suggestions and the original motion line.
- QC: Keep chalky matte clay, egg/cone bodies, tiny arms, dot eyes and rough cobalt paint; avoid glossy glaze.

## Example 1: Catch of the week

Source image 25, PDF page 29. Source image-model label: **NANO BANANA 2.1 · 16:9**. Source animation-model label: **Seedance 2.5**.

### Image prompt — copied in full

```text
Wide shot on the quay of a small Atlantic fishing village. Four chunky egg-shaped fishermen in blue-striped shirts carry one big cobalt- painted clay octopus on two long poles like a festive procession, its tentacles curling over their heads. A small boy figure in a mustard cap marches in front with a drum; a white harbour wall and a strip of blue sea behind them. Stylized animation still that looks like hand-made matte painted clay figures in a stop-motion film. Chunky simplified bodies shaped like eggs and rounded cones, tiny arms, tiny dot eyes and a small carrot-like nose; matte chalky white surface with rough hand-painted cobalt-blue brush stripes and slightly uneven paint, no glossy glaze, no fine sculpted detail, no realistic anatomy. Photographed in a simple real seaside setting with soft daylight and shallow depth of field. Palette: warm milk white, cobalt blue, pale sky blue, coral, sand, one small mustard-yellow accent. No text, no lettering, no captions, no logos, no watermark, no frame or border around the image.
```

### Animation motion — copied in full

```text
the fishermen march forward in step carrying the big octopus, its tentacles sway and curl gently, the boy in front beats the drum, seagulls drift across the sky
```

### Ready animation prompt — template filled with suggested setup

```text
Animate this illustration as one shot from a hand-made animated film. The first frame is the exact art direction: keep the same drawing style, line quality, textures, colour palette, character designs and proportions for the whole shot — stop-motion matte painted clay figures with rough cobalt stripes in a seaside miniature set. Motion: the fishermen march forward in step carrying the big octopus, its tentacles sway and curl gently, the boy in front beats the drum, seagulls drift across the sky. Camera: locked-off camera. Animation feel: stop-motion at 12 fps. Do not switch to photorealism or glossy 3D rendering, do not add new characters, objects, text or logos, no morphing, no flicker, no cuts.
```

## Example 2: The baker and the cat

Source image 26, PDF page 30. Source image-model label: **NANO BANANA 2.1 · 16:9**. Source animation-model label: **Seedance 2.5**.

### Image prompt — copied in full

```text
Medium shot inside a seaside bakery with an open window onto the sea. A round baker with a big nose and a blue-dotted apron lifts a tray of small white loaves, while a fat white cat with cobalt stripes sits on the windowsill watching the bread. A strip of blue sea and one sailboat are visible through the window. Stylized animation still that looks like hand-made matte painted clay figures in a stop-motion film. Every character, including face and hands, is the same milk-white painted clay. Chunky simplified bodies shaped like eggs and rounded cones, tiny arms, tiny dot eyes and a small carrot-like nose; matte chalky white surface with rough hand-painted cobalt-blue brush stripes and slightly uneven paint, no glossy glaze, no fine sculpted detail, no realistic anatomy. Photographed in a simple real seaside setting with soft daylight and shallow depth of field. Palette: warm milk white, cobalt blue, pale sky blue, coral, sand, one small mustard-yellow accent. No text, no lettering, no captions, no logos, no watermark, no frame or border around the image.
```

### Animation motion — copied in full

```text
the baker lifts the tray of loaves a little higher, the striped cat leans forward and sniffs, a small sailboat drifts across the sea in the window
```

### Ready animation prompt — template filled with suggested setup

```text
Animate this illustration as one shot from a hand-made animated film. The first frame is the exact art direction: keep the same drawing style, line quality, textures, colour palette, character designs and proportions for the whole shot — stop-motion matte painted clay figures with rough cobalt stripes in a seaside miniature set. Motion: the baker lifts the tray of loaves a little higher, the striped cat leans forward and sniffs, a small sailboat drifts across the sea in the window. Camera: locked-off camera. Animation feel: stop-motion at 12 fps. Do not switch to photorealism or glossy 3D rendering, do not add new characters, objects, text or logos, no morphing, no flicker, no cuts.
```

## Review before acceptance

Check the full clip against the first frame: recognizable character structure, fixed costume and props, consistent palette/texture, stable backgrounds and silhouettes, coherent motion/contact, no flicker, no extra text/logos and no cuts. Keep the recorded result as unreviewed until these checks have evidence.


---

# 14. Brush-Outline Illustration

[Collection index](higgsfield/README.md) · Source: `Higgsfield_14_Cartoon_Styles_EN.pdf`, pages 31–32.

Status: **source reference / animation untested**. Example 1 has a generated still preview in the accompanying ChatGPT session. No video test or code renderer is included.

## How the style is built — copied from source

An illustration in the spirit of hand-painted Mexican shop signs, as if printed on an old press. A thick confident black outline, completely flat fills with slight misregistration and paper grain. Big friendly figures, very few objects and large calm colour fields.

## Palette — source sRGB guide

| Colour | HEX |
|---|---|
| Cobalt | `#11439D` |
| Tomato | `#DC3120` |
| Maize | `#F5B112` |
| Cream | `#F7D293` |
| Orange | `#EE8744` |
| Black outline | `#312320` |

Keywords: hand-painted sign graphics; thick black brush outline; flat fills; print misregistration; paper grain.

## Suggested execution setup — added guidance

- Medium: flat vintage-print illustration with thick black brush outlines and slight colour misregistration.
- Camera: locked-off camera for the first consistency test.
- Animation feel: limited animation.
- Use the finished approved illustration as the first frame. The complete prompt below fills the PDF template with these suggestions and the original motion line.
- QC: Keep thick variable brush outlines, flat fills, restrained shadows and slight print misregistration; avoid impasto and 3D shading.

## Example 1: The luchador ice-cream man

Source image 27, PDF page 31. Source image-model label: **GPT IMAGE 2.6 · 16:9**. Source animation-model label: **Seedance 2.5**.

### Image prompt — copied in full

```text
Eye-level medium-wide shot on a sunny street. A burly lucha libre wrestler in a tomato-red mask and cape pedals a maize-yellow ice- cream tricycle cart and holds one red popsicle high like a trophy, while two laughing children run alongside. A plain cobalt-blue wall and one potted cactus behind them. Flat character illustration like a hand-painted Mexican shop sign reproduced as a vintage print. Thick confident black brush outlines of varying weight, completely flat opaque colour fills with slight misregistration and fine paper grain, a few simple flat shadow shapes; no impasto, no thick paint relief, no gradients, no 3D shading. Simple chunky figures with big hands and bold friendly features, close image-filling framing with very few elements and large calm colour areas. Palette: tomato red, maize yellow, cobalt-blue walls, warm cream highlights, deep black outline. No text, no lettering, no captions, no logos, no watermark, no frame or border around the image.
```

### Animation motion — copied in full

```text
the wrestler pedals the ice-cream cart forward, his cape flaps behind him, the two children run alongside laughing and waving their arms
```

### Ready animation prompt — template filled with suggested setup

```text
Animate this illustration as one shot from a hand-made animated film. The first frame is the exact art direction: keep the same drawing style, line quality, textures, colour palette, character designs and proportions for the whole shot — flat vintage-print illustration with thick black brush outlines and slight colour misregistration. Motion: the wrestler pedals the ice-cream cart forward, his cape flaps behind him, the two children run alongside laughing and waving their arms. Camera: locked-off camera. Animation feel: limited animation. Do not switch to photorealism or glossy 3D rendering, do not add new characters, objects, text or logos, no morphing, no flicker, no cuts.
```

## Example 2: Serenade for a dog

Source image 28, PDF page 32. Source image-model label: **GPT IMAGE 2.6 · 16:9**. Source animation-model label: **Seedance 2.5**.

### Image prompt — copied in full

```text
Medium-wide shot on a flat rooftop at sunset. Three moustached mariachi musicians in red jackets and wide sombreros sing and play guitar, trumpet and a huge guitarron to one sleepy yellow dog lying on a blanket, who yawns. Water tanks, a clothesline and a cobalt evening sky behind. Flat character illustration like a hand-painted Mexican shop sign reproduced as a vintage print. Thick confident black brush outlines of varying weight, completely flat opaque colour fills with slight misregistration and fine paper grain, a few simple flat shadow shapes; no impasto, no thick paint relief, no gradients, no 3D shading. Simple chunky figures with big hands and bold friendly features, close image-filling framing with very few elements and large calm colour areas. Palette: tomato red, maize yellow, cobalt-blue walls, warm cream highlights, deep black outline. No text, no lettering, no captions, no logos, no watermark, no frame or border around the image.
```

### Animation motion — copied in full

```text
the three mariachis sing and sway side to side, the guitarist strums, the trumpeter raises his trumpet, the yellow dog yawns widely and puts its head back down
```

### Ready animation prompt — template filled with suggested setup

```text
Animate this illustration as one shot from a hand-made animated film. The first frame is the exact art direction: keep the same drawing style, line quality, textures, colour palette, character designs and proportions for the whole shot — flat vintage-print illustration with thick black brush outlines and slight colour misregistration. Motion: the three mariachis sing and sway side to side, the guitarist strums, the trumpeter raises his trumpet, the yellow dog yawns widely and puts its head back down. Camera: locked-off camera. Animation feel: limited animation. Do not switch to photorealism or glossy 3D rendering, do not add new characters, objects, text or logos, no morphing, no flicker, no cuts.
```

## Review before acceptance

Check the full clip against the first frame: recognizable character structure, fixed costume and props, consistent palette/texture, stable backgrounds and silhouettes, coherent motion/contact, no flicker, no extra text/logos and no cuts. Keep the recorded result as unreviewed until these checks have evidence.
