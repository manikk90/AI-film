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
| 01 | Gouache Visual Development | 5–6 | [01-gouache-visual-development.md](01-gouache-visual-development.md) |
| 02 | Editorial Caricature | 7–8 | [02-editorial-caricature.md](02-editorial-caricature.md) |
| 03 | Painterly Fantasy Anime | 9–10 | [03-painterly-fantasy-anime.md](03-painterly-fantasy-anime.md) |
| 04 | Steppe Modernism | 11–12 | [04-steppe-modernism.md](04-steppe-modernism.md) |
| 05 | Psychedelic Watercolor | 13–14 | [05-psychedelic-watercolor.md](05-psychedelic-watercolor.md) |
| 06 | Persian Fantasy | 15–16 | [06-persian-fantasy.md](06-persian-fantasy.md) |
| 07 | European Grotesque | 17–18 | [07-european-grotesque.md](07-european-grotesque.md) |
| 08 | UPA / Cartoon Modern | 19–20 | [08-upa-cartoon-modern.md](08-upa-cartoon-modern.md) |
| 09 | Textile Collage | 21–22 | [09-textile-collage.md](09-textile-collage.md) |
| 10 | Vintage Toy Miniatures | 23–24 | [10-vintage-toy-miniatures.md](10-vintage-toy-miniatures.md) |
| 11 | Geometric Gouache | 25–26 | [11-geometric-gouache.md](11-geometric-gouache.md) |
| 12 | Grainy Silhouette Illustration | 27–28 | [12-grainy-silhouette-illustration.md](12-grainy-silhouette-illustration.md) |
| 13 | Painted Ceramic Illustration | 29–30 | [13-painted-ceramic-illustration.md](13-painted-ceramic-illustration.md) |
| 14 | Brush-Outline Illustration | 31–32 | [14-brush-outline-illustration.md](14-brush-outline-illustration.md) |
