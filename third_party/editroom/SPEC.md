# SPEC: Editroom (robbietilton/Editroom @220360a, 2026-11-29) vs Mann (Marich, 2026-11-30)

Clone read-only, nothing run. Paths under `Editroom/Editroom/`; evidence observed unless *inf*.

## 1. Licence
- App code MIT (c) 2026 Wonder Assembly LLC: port methods + numbers, credit "method after Editroom (MIT, Wonder Assembly)" in docstrings. No Swift pasted.
- `Vendor/ffmpeg/` FFmpeg 9.1 LGPL binary: EXCLUDED, never copied; Mann uses system FFmpeg.
- Sparkle: updater, irrelevant. Apple engines (AUSoundIsolation, Vision): not portable; port only the maths.

## 2. Gap table
| Capability | Mann has | Missing: Editroom method (evidence) | P |
|---|---|---|---|
| Loudness targets | `render.py:render` 2-pass loudnorm, ≤2 gain+alimiter fixes; `_qc` LUFS/TP | Presets -14 social, -16 podcast, -23 broadcast (`ExportSheet:76`), range -40..-5 (`MCPTools:901`). Ceiling -1.5 dBTP mp4, -1.1 wav (`Exporter:171`). gain=min(target-I, 40); TP+gain>ceiling → limiter; ≤4 rounds until \|err\|<0.1 LU; re-measure file, flag >1 LU (`Exporter:127-167`) | P1 |
| True-peak limiter | alimiter | Look-ahead 240 frames (5 ms@48k), running-min gain → 240-tap average, release 80 ms (exp(-1/(0.08·48000))), hard clamp (`Limiter:241-318`). TP = 16-tap Hann sinc, phases .25/.5/.75 (4x) (`:195-235`). FFmpeg: `alimiter=attack=5:release=80:level=disabled` + `ebur128=peak=true` verify | P1 |
| Contact sheet | `render.py:contact_frames` 540 px singles / 1.5 s, unlabelled | ≤12 frames at (i+0.5)·d/n or given times, ≤360 px each; cols n≤4→n, ≤6→3, else 4; gap 4, bg grey 0.1; label "%.1fs" mono 15 pt on 0.6-alpha box; JPEG q0.8; returns times (`MCP/ContactSheet.swift`). FFmpeg select+tile+drawtext | P1 |
| Eased zoom | `edl.py` zoom {from,to} linear, no hold | ZoomMove {mode in/inOut/out, p1..p4 s, smooth}. Starter m=min(max(.25·len,.5),2,len/2): in (0,m,len,len), out (0,0,len-m,len), inOut (0,m,len-m,len) (`ZoomMove:28-36`); k smoothstep k²(3-2k) (`:47-51`); scale 1+(S-1)k, offset clamp ±(S-1)/2, edge never shows (`:104-109`); focus point 0..1 instead of offset | P1 |
| Caption phrasing | `edl.py:animated_events` ASS words; cps 17 | Break on pause ≥0.5 s or .?!; n=max(ceil(chars/26), ceil(dur/2.6)), split at even char shares, comma −6 bonus (`Captions:157-160`); end=min(next, clipEnd, max(lastEnd+.25, first+.6)) (`:274`); overlap → keep ≥.05 s. Style size 64@1080 (28-140), y .78, highlight (1,.84,.25) | P1 |
| `.room` export | none | New `aifilm/editor/editroom.py` (proposed, not written): EDL → `.room` (§3); owner finishes on Mac, Mann drives via MCP (§4) | P1 |
| Speed ramps | `render.py:atempo` constant .25-4 | {inFrom,inTo,outFrom,outTo,startSpeed,endSpeed}; log-speed smoothstep exp(la+(lb-la)u²(3-2u)) (`SpeedRamp:17-33`); span Simpson n=24, inverse 40-step bisection (`:58-68`); pieces clamp(ceil(span·30),4,90) (`CompositionBuilder:435-440`); speed .05-100; no audio >32x or <1/32. FFmpeg setpts+atempo per piece; defaults ease .4 s, around 1 | P2 |
| Fade curves, crossfade | xfade+acrossfade default; linear afade | linear x, easeIn x³, easeOut 1-(1-x)³, smooth x²(3-2x) (`Project:86-108`); linked audio sin(kπ/2) equal power for dissolve/wipe, linear for dip (`:120-131,1027-1057`) → `acrossfade=c1=qsin:c2=qsin`, afade cub/icub. Span: dip min(dur,2a,2b) centred; dissolve min(dur,a,b), b head room first (`:982-997`). Wipe smoothstep (`TimelineCompositor:87-103`) | P2 |
| Level evening | `sound.py:voice_p95`, sfx roles | Each audio clip → -20 dB typical (RMS of peaks >.003, `Loudness:7-20`) or median of outputs, cap -1-peak; round .1, clamp -24..12 (`EditorModel:2602-2646`) | P2 |
| Duck envelope | sidechaincompress .02/10/15/350 | Activity peak·gain >.03 per 50 ms, merge gaps <.35 s, linear attack .15 s, release .5 s, -12 dB (`Loudness:32-77`): deterministic `volume` automation | P2 |
| Voice polish | none | After isolation (Linux sub arnndn/afftdn *inf*): HP 100 Q.7; peak 500 +2.5, 1400 +5.5, 3200 +4; shelf 7k +4; adaptive 4k shelf −min(3,.25·excess) vs studio [125..8k]=[-1,3,3,0,-3,-5,-11] dB re 1k (`AudioEnhancer:338-341,409-435`); thr LUFS+6, expander 2:1 at LUFS-24, att 4/rel 120 ms (`:489-504`); air >10.5 kHz voice-gated; -1 dBTP | P2 |
| Grade maths | `edl.py:grade_chain` eq/colortemperature, lut3d | 2^exp; r+=t/50·.12, b-=same, g-=tint/50·.1; 709 luma weights 1-l, 4l(1-l), l; wheel min(1,\|xy\|)·.22 at cos(a), cos(a∓120°); contrast 1+c/50·.6 about .5; sat 1+s/100 (`ColorGrade:100-121`); bake 32³ .cube (`:338-377`). Exposure match round10(clamp(log2(.45/luma)·.5,±.5)), apply if ≥.2 (`AutoPlanner:183`) | P2 |
| Shot scoring (AutoPlanner) | `engine.py:autocut`, `treatment.py:rank_clips` | q=.36 sharp+.2 exposure(1-\|l-.45\|/.38)+.14 colour+.16 faces+.26 aesthetic −.35 utility −motion (`AutoPlanner:335-351`); window mean·.75+min·.25; round-robin by date; length clamp(.5·good,12,40); beats/shot first of [2,4,8,16] ≥1.5 s; end on bar; dissolve each 4 bars; own sound -16 (`:84-316`) | P2 |
| LocalImprover | `treatment.py:snap_clip` | Drop repeats (>50% overlap) and shots < p15-.05; trim to best window (−.01/s drift); cuts on beats, min max(.8, 2 beats); fades first in .3, last out .6, song out min(2, 15%) (`LocalImprover:166-427`) | P2 |
| MagicPlan ops | EDL whole-state, `edl.py:diff` | place, trimHead/Tail, move, blade, remove(ripple), type, gain, fadeIn/Out, look, grade, transition; deps, one undo (`MagicPlan:1-200`). Diff vocabulary only | P3 |
| Bitrate | `reframe.py` covers reframe | bpp .2 high/.085 web, HEVC ×.62 (`Exporter`) | P3 |
| SceneTags | `engine.py:analyze_file` | Apple Vision only | P3 |

## 3. `.room` format (also `.cutplay`; UTI `com.wonderassembly.editroom.project`)
`{"version":1,"project":{...}}`, both required (`EditorModel:44-47`); saved sorted keys, atomic (`:2908-2917`); on open, missing `path` → `relativePath` from project folder (`:780-786`). Swift Codable: non-Optional = REQUIRED even with default; only Track, ColorGrade, CaptionStyle decode with defaults.
- UUID uppercase string; seconds Double; RGBA {r,g,b,a} 0-1, all 4 required.
- **Project** req: width, height, fps, settingsLocked, videoTracks (0=V1 bottom), audioTracks (0=A1 top), clips, assets. Opt: hdr, exportName, exportDir, markers [{id,time,name,tint}], inPoint, outPoint, captions, folders, hiddenMedia. Omit captionFixes, magicHistory.
- **Track** req id, kind "video"|"audio"; opt hidden, muted, solo, locked, gainDB, duckUnder (track id), duckDB -12.
- **MediaAsset** req id, path (abs), name, kind "video"|"audio"|"image", duration, width Int, height Int, fps, hasAudio; opt relativePath.
- **Clip** req id, trackID, kind "video"|"audio"|"image"|"solid"|"text", start, duration (timeline), sourceStart (file), speed, fadeIn, fadeOut, gainDB, color, text. Source length=duration·speed. Opt assetID, fadeIn/OutCurve "linear"|"easeIn"|"easeOut"|"smooth", linkID, grade, transform, transitionIn, freeze, reversed, ramp, captioned, mask, greenScreen, dropShadow, hueSaturation, levels, voiceIsolation.
- **TextStyle** req string, fontName, bold, size (110 @1080), color, x .5, y .5; opt outline, shadow. Every clip carries one.
- **transitionIn** (incoming clip) {kind "dissolve"|"dipToBlack"|"wipe", duration}. **transform** {scale,x,y} req (+y down), opt zoom {mode "in"|"inOut"|"out",p1,p2,p3,p4,smooth} all req. **ramp** all 6 req. **grade** any subset: look ("Warm film","Golden hour","Film print","Teal and orange","Pastel","Bleach bypass","Mono","Cool night"), lookIntensity, exposure ±2, contrast ±50, saturation ±100, temperature ±50, tint ±50.
- Video+sound = 2 clips sharing linkID. Dropped: unknown trackID, duration ≤1e-6. Snap round(t·fps)/fps.

Minimal (ids shortened; real ones are UUIDs; C2 = C1 with id C2, trackID A1, kind audio, no transform):
```json
{"version":1,"project":{"width":1080,"height":1920,"fps":30,"settingsLocked":false,
 "videoTracks":[{"id":"V1","kind":"video"}],
 "audioTracks":[{"id":"A1","kind":"audio"},{"id":"A2","kind":"audio","duckUnder":"A1","duckDB":-12}],
 "assets":[{"id":"M1","path":"/Users/o/f/raw/a.mp4","relativePath":"raw/a.mp4","name":"a.mp4","kind":"video","duration":12.5,"width":1920,"height":1080,"fps":30,"hasAudio":true}],
 "clips":[{"id":"C1","trackID":"V1","kind":"video","assetID":"M1","start":0,"duration":2,"sourceStart":3.1,"speed":1,"fadeIn":0,"fadeOut":0,"gainDB":0,"linkID":"L1",
  "color":{"r":0.16,"g":0.16,"b":0.2,"a":1},
  "text":{"string":"","fontName":"Helvetica","bold":false,"size":110,"color":{"r":1,"g":1,"b":1,"a":1},"x":0.5,"y":0.5},
  "transform":{"scale":1.2,"x":0,"y":0,"zoom":{"mode":"in","p1":0,"p2":0.5,"p3":2,"p4":2,"smooth":true}}}]}}
```
Mapping (`edl.py:timeline` rows): start=row start; sourceStart=in; duration=(out-in)/speed; fade/dissolve→dissolve, fadeblack→dipToBlack, wipe*→wipe, other xfade→dissolve (log); text→kind text on V2, no assetID; music→A2 gainDB=gain_db, fadeOut=fade_out, duckUnder A1; sfx→A3; zoom 1→S: scale S, mode in, p=(0,d,d,d), smooth false; S→1: mode out; S1→S2 both >1 not representable (log). Grade *inf*, probe first: contrast (c-1)/.6·50, saturation (s-1)·100, exposure ≈log2((.45+b)/.45), Kelvin unknown; else preset→nearest look. Validate required keys, ID resolution, no same-track overlap.

## 4. MCP playbook (owner's Mac)
Streamable HTTP 127.0.0.1:47920/mcp (`MCPServer:6-13`, next free port if taken). Add: `claude mcp add --scope user --transport http editroom http://127.0.0.1:47920/mcp` (`AgentConnect:119`). Each call = 1 undo step. No open-project tool: owner opens the `.room`.
- Read: get_project, list_media, get_transcript(asset_id, words), analyze_media(asset_id, moment_length) (moments, beats), look_at_media(asset_id, frames|times) (labelled grid), get_frame(time) 640 px, search_media(shows, said), list_looks, export_status.
- Library: import_media(paths), download_media(url, source_page, licence req), note_media(asset_id, notes).
- Timeline: add_clip(asset_id, start, track, source_start, duration), add_title, add_solid(color hex), move_clip(clip_id, start, track), trim_clip(clip_id, start, end), split_clip(clip_id, at), delete_clips(clip_ids, ripple), duplicate_clip, detach_audio, freeze_frame(clip_id, at, seconds), reverse_clip, add_track(kind), set_track(track, hidden, muted, solo, locked, gain_db).
- Craft: set_speed, set_speed_ramp(clip_id, speed, from, to, ease, around, remove), set_transform(clip_id, scale, x, y, focus_x, focus_y, zoom in|in_out|out|off, zoom_seconds, zoom_start, zoom_smooth, reset), set_grade(clip_ids, look, look_intensity, exposure, contrast, saturation, temperature, tint, *_level, enabled), set_effects(hue_saturation, levels, mask, green_screen, voice_isolation), set_audio(clip_id, gain_db, fade_in, fade_out), set_transition(clip_id, kind, duration), set_title_style, set_captions, set_sequence(width, height, fps, hdr), set_marker, delete_markers, set_in_out.
- Control: playback(play|pause|seek), history(undo|redo), auto_edit (replaces timeline), save_project (never-saved needs owner).
- Deliver: export(name, format video|audio, shape original|vertical|square|portrait, height, codec h264|hevc, quality high|web, include_audio, loudness, range_only, reframe_x, reframe_y, wait).
Loop: get_project → look_at_media/get_frame → edits → export(wait, loudness -14) → `render.py:_qc` on the file. Mann's storyboard gate still applies: an Editroom export of an unapproved EDL is a preview only.

## Acceptance checks
1. Loudness: synthetic clips at -14/-16/-23 → \|I-target\| ≤0.1 LU in ≤4 rounds; TP ≤-1.5 mp4 / -1.1 wav (`ebur128=peak=true`).
2. Contact sheet: 12 frames → 4×3, labels ±0.1 s, long side ≤1024 px.
3. Zoom: m for len 1/4/10 s = 0.5/1/2; at u=m/2 scale 1+(S-1)·.5; no pad pixels at edges.
4. Captions: no line >26 chars or >2.6 s; breaks at 0.5 s pauses.
5. Ramp: duration within 1 frame of Simpson span.
6. `.room`: synthetic EDL passes key/ID checks; owner opens it on Mac (manual).

## Risks / unknowns
- No Mac here: `.room` open, MCP, render look unverified until owner runs it.
- Grade mapping inferred. Captions use Editroom's transcript, not Mann's words.json.
- Format v1 @220360a may drift: pin, fail on unknown version.
- Linux voice-isolation substitute quality unmeasured.
