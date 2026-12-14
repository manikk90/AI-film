# Seed learning record | 15 December 2026
Source: accessible conversation reviews and dated research ledgers 8–14 December 2026. Historical counts are reported, not independently re-audited here.

## Adopted user requirements
- Five unique actual posters daily, mandatory self-QC, repair, re-QC; no material defects counted as pass.
- Avoid repeating generic faces, over-sharpened or glossy skin, unjustified cinematic effects, repeated layouts, fabricated credits. Do not confuse anti-slop with mandatory minimalism or desaturation.
- Use independent type where possible; preserve approved identity and unchanged layers.

## Mechanisms to test
Narrative inventory with missing item; shared-action staging; contradictory gaze; typography as architecture; meaningful negative space; regional print language; material-specific grading; motivated color accents; power through blocking. Select for story, not as a fixed checklist of effects.

## Prior output failures (same-context subjective review)
Aakhri Daak: excessive facial texture and predictable rural styling. Ginti: unnecessary aged metal, stronger object premise. Namak Ki Rekha: floating portraits and landscape blending. Kaagaz Ka Shehar: repetitive detailing. The Quiet Orbit: generic astronaut/planet trope. Multiple outputs were collages rather than five independent posters. Correction outcomes not verified; do not mark fixed. Proposed repairs: restrained local skin/metal finish, shared physical staging, simplify graphic structure, replace generic sci-fi metaphor, generate independently.

## Previously reported experiment
14 December ledger reports selective highlight compression on a 640x960 preview, 7.27% reduction in measured P95 intensity and zero changed pixels outside mask. Technical result reported by prior run; independent aesthetic review pending. Do not generalize into automatic preference rule.

## 15 December 2026 — Aakhri Daak localized repair test
Full-image regeneration rejected: changed gaze, expression, pose, framing and typography. Retried on original 1024x1536 raster using feathered hand-defined forehead/cheek mask, edge-preserving bilateral filter (diameter 9, sigmaColor 20, sigmaSpace 4), and maximum 60% blend. Eyes, mouth, beard and silhouette excluded from intended mask. Measured 14,396 changed pixels and zero changed pixels outside nonzero mask; grayscale mean absolute residual against Gaussian blur sigma 1.2 in mask core decreased from 4.17351 to 3.24133 (22.3%). Actual crop comparison and 160px thumbnail visually inspected; wrinkles retained and title readable. Technical local preservation gate passed. Aesthetic gain remains subjective; other poster concept and typography issues not certified fixed. Validated scoped rule: for locked raster microtexture corrections, prefer deterministic feathered region blending over whole-image regeneration; compare decoded RGB pixels outside mask and reject any unintended changes. Tune parameters per image, not as a universal skin preset.
