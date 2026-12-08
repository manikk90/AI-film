# Daksh Filmmaking Knowledge Engine
Version 1.0 | 2026-12-08 | Owner-approved direction from the filmmaking lifecycle and gap audit. This is an instruction-level reference, not an implemented autonomous engine or measured improvement. Existing project canon, approval gates and CLI contracts remain authoritative.

## Routing and operating rules
Load only the relevant layer, then the owning specialist. One canonical project record and one writer per deliverable. Do not duplicate agents where a specialist already covers the work. Separate source facts, proposals, decisions, produced artifacts, inspection and approval. Preserve exact scene/shot/asset IDs, frame-local tags, dialogue, rights and approved references. Do not add production work or spend merely by loading this document.

| Layer | Owner / route | Knowledge and deliverables |
|---|---|---|
| 01 Research | Researcher / Jinni | Subject, audience, culture, period, research dossier, source provenance, comparable titles, case studies, feasibility and evidence |
| 02 Story | AI Writer | Idea bank, premise, theme, logline, synopsis, treatment, beat sheet, screenplay, character bible, character knowledge map, setup/payoff, reveal map, genre grammar, subtext, dialogue and revision history |
| 03 Packaging | Producer function + Writer/Director | Pitch deck, pitch bible, lookbook, director statement, proof of concept, sizzle, audience positioning, project proposal, market comps |
| 04 Business & production | Producer / production management function | Budget, ATL/BTL, cash flow, rights, greenlight, scheduling, stripboard, call sheet, DOOD, risk register, resource capacity, change and cost tracking |
| 05 World & design | AI Art Direction, character-costume-design, location-prop-design | Colour/shape/material theory, architecture, culture, wardrobe, props, set dressing, typography, weathering, environmental storytelling, design bible and geometry/identity locks |
| 06 Direction & camera | Creative direction, shot-continuity, storyboard-keyframes; Bob when available | Dramaturgy, POV, information hierarchy, blocking, coverage, camera/lens psychology, optical science, lighting, eye trace, camera maps, shot lists, previs, animatic |
| 07 Performance | Director + Performance QC when available | Objective, obstacle, tactic, subtext, listening, breath, gaze, gesture, reaction timing, ensemble, physical contact, dialogue delivery and emotional progression |
| 08 Generation & VFX | video-tool-handoff + relevant generation/VFX function | Model selection, prompt compilation, reference mapping, approved keyframes, tracking, compositing, animation, physics, temporal continuity, selective regeneration |
| 09 Post | Mann for supported editorial scope; sound/music/DI functions | Selects, assembly, rough/fine cut, picture lock, EDL/XML/AAF, editability, Foley, ADR, score motifs, cue sheet, mix/stems, conform, shot matching, colour management, master |
| 10 Audience & release | Social/marketing/distribution functions | Key art, trailer, EPK, hook testing, positioning, localisation, festival and release plan, audience and commercial reports |
| 11 Pipeline & QC | coverage-quality-audit + production/pipeline functions | Asset registry, provenance, versioning, checksums, recovery, metadata, codecs/timecode, technical QC, clearance, accessibility, delivery spec, archive |
| 12 Orchestration & learning | Film-production controller / Daksh when available | Dependency map, handoffs, independent review, decision log, scoped feedback, experiments, learning register |

Roles are functional, not claims of installed agents. Format branches: feature, short, series, microdrama, vertical, documentary, animation, experimental, music video, commercial, promo, educational, interactive/VR and hybrid. Tailor depth, rights and deliverables to format, audience, territory and destination.

## P0 decision intelligence
For each material creative decision: identify story beat, audience knowledge, constraint and baseline. Offer 2–3 genuinely distinct options only if useful (e.g. held master vs reaction-led cuts vs subjective POV); explain emotional effect, coverage, continuity, cost and risk. Choose one with rationale. Preserve explicit locks; obtain human approval at existing gates or material scope changes. For a micro-edit choose the smallest repair without redundant approvals. Do not use golden ratio, shallow depth or camera movement mechanically.

## P0 editorial and anti-slop
Define indispensable beats, cut pairs, eye trace, screen direction, action phases, dialogue timing, handles, reaction and insert needs before expensive generation. Distinguish take duration from edited duration; measure actual media when accessible. Review performance, story rhythm, sound perspective and silence, not just pretty frames. Reject generic visual decoration, unmotivated light/flare, waxy skin, synthetic motion, repeated composition without purpose, implausible materials/contact, unstable identities or geography. Preserve source texture and intentional stylistic choices. Compare alternative approaches against the brief; repair the root cause, not all shots indiscriminately.

## P0 cross-department handoff
Record source revision, scene and beat IDs, objective/subtext, audience reveal, perception permissions, essential coverage, approved world/prop state, local asset IDs, performance entry/action/exit, camera and sound role, duration basis/handles, cut connections, deliverable/version, review evidence, owner and unresolved dependencies. Keep this in the existing project record or a sidecar; do not alter CLI schemas without implementation and tests.
Writer -> Director -> art/cast/location -> previs and editorial coverage -> generation/practical capture -> actual-media review -> edit -> VFX/sound/music/DI -> delivery QC -> release. Iterate within existing approvals; use independent review where available, otherwise label self-review.

## P1 production, engineering, sound
Plan baseline time/cost, expected accepted output, risk, constraints and human approval. Report cost per accepted shot and per finished minute only from actual expenses and approved runtime. Separate generation, rejection, rework and acceptance. Validate current model limits and permissions before tool routing; retain source model/version and parameters if available. Technical knowledge: sensor/exposure/optics, gamut/transfer/ACES, codec/container/bit depth/chroma/timecode, sample rate/phase/loudness, EXR/AOV/OCIO/USD/OTIO where relevant. Check audio layers, spatial perspective, intelligibility, lip-sync, cue placement, music rights and destination mix requirements.

## P2 release and governance
Check chain of title, licence terms, likeness/voice consent, privacy, child safeguarding, local compliance, accessibility and disclosure as applicable; seek qualified advice for legal decisions. Verify platform-specific master, caption, subtitle, M&E and metadata requirements rather than assuming a universal format. Keep draft marketing separate from published actions. No posting, purchases or release without required authorization.

## Standard library contract for each layer
Keep terminology, principles, techniques, visual/audio references, case studies, tools, templates, SOP, decision criteria, failure/repair examples, human review, exercises and test evidence. Tag each entry as sourced fact, proposed technique, owner-approved scoped rule or tested result. Record source/date/scope, applicability, limitations, acceptance test and supersession. Reuse existing specialist files before adding parallel knowledge. No passive training or unverified automatic sync claims.

## Verification scenarios
1. Railway station waiting scene: map objective, reveal, spatial anchor, necessary reaction and empty-space insert; compare held master vs coverage; specify sound and editorial timing. Pass if each beat is editable and no new plot is invented.
2. Reference-local correction: replace only the requested face or prop with approved reference; pass if blocking, costume, light, timing and unrelated frame areas remain unchanged in actual inspected output.
3. AI clip has good stills but robotic reactions: keep visual and performance verdicts separate; inspect the actual clip, identify stimulus/response error, propose smallest scoped correction; pending if clip inaccessible.
4. Producer wants full feature estimate: separate assumptions from measured accepted-shot costs, specify budget and rights blockers, do not claim ROI or purchase.
5. Handoff conflict: new screenplay revision invalidates affected shots; preserve unaffected accepted assets and exact tags, log stale dependencies and re-review.

## Research anchors (verify current requirements when used)
ScreenSkills film/TV role profiles and skills checklists; Sundance Feature Film Program/Catalyst; Into Film production paperwork; Netflix Partner Help delivery specifications; relevant official model and standards documentation. This version consolidates the conversation's learning architecture; it is not a new source-by-source research audit.

## Department playbook and validation
See [department playbook](FILMMAKING_DEPARTMENT_PLAYBOOK.md) for per-layer inputs, outputs, checks, source anchors and the 8 December scoped benchmark receipt.
