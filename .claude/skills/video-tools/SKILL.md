---
name: video-tools
description: The studio's open-source video toolbox (18 tools, owner request 2026-12-07) - yt-dlp, PySceneDetect, auto-editor, AI Shorts Generator, WhisperX, faster-whisper, MediaPipe, YOLO, SAM 2, ProPainter, CodeFormer, Real-ESRGAN, RIFE, Demucs, DeepFilterNet, Chatterbox, OpenCut, FFmpeg. Says which tool does which job (download, find cuts, cut silences, viral clips, word-timed captions, keep the face in frame, track people, cut out anyone, erase objects, fix faces, upscale, slow-mo, split voice and music, denoise voice, local voiceover, final render), how to install and run it, and its licence gate. Use when an edit or production step needs one of these jobs, or when the owner asks to install or use any of them.
---

# Video tools: the right open-source tool for each job

Registry: `studio/video_tools.json` (licence, install, what was verified and when). CLI: `python3 studio/video_tools.py`.
Mann (`/mann-edit`) and the `crew` use these; the studio's gates (script, storyboard, Mann's `approve --words`) stay in force. A tool output is an input to the edit, never a reason to skip a gate.

## Start of a job
1. `python3 studio/video_tools.py doctor`: what is installed here.
2. Missing and needed: `python3 studio/video_tools.py install <id>` (safe to re-run; `--dry-run` shows the commands). A blocked download: name the host to the owner, carry on with what works.
3. `python3 studio/video_tools.py where <id>`: the python, repo and weights to use.

## Licence gate (never bends, never auto-approved)
- `ok`: commercial use allowed.
- `agpl` (YOLO): running it on our footage is fine and the video is ours; never copy its code into the studio or ship a modified copy.
- `nc` (ProPainter, CodeFormer: S-Lab non-commercial): before use, `can-use <id> --project projects/<slug>` must exit 0. It only does after the owner's own words are recorded with `allow <id> --project ... --words "..."`. Ask the owner, with the commercial-safe option next to it. Auto mode never covers this.

## Which tool for which job (download -> cut -> reframe -> polish -> render)
| Job | Tool (id) | Here (CPU) | Studio default it adds to |
|---|---|---|---|
| Download a reference or the owner's upload | `yt-dlp` | yes | `aifilm.editor fetch` |
| Find every cut in a video | `pyscenedetect` | yes | Marich breakdowns, `assets` shots |
| Remove silences (rough pass) | `auto-editor` | yes | Mann's `takes` stays the edit |
| Pick viral moments from a long video | `ai-shorts-generator` | needs a paid key | Mann's `clips` (no key) |
| Transcript + word timings | `faster-whisper` | yes | `transcribe`, `takes` (its default engine) |
| Tighter word alignment, speakers | `whisperx` | yes (own venv) | Hindi: `word_timing` / `mms_align` |
| Keep the face in frame, person matte | `mediapipe` | yes | `reframe: auto`, `studio/person_matte.py` |
| Track every person or object | `yolo` (agpl) | yes | reframe on the right person, avoid faces with text |
| Cut out anyone/anything from one click | `sam2` | yes (tiny model, short clips) | mattes for type behind people, cutouts |
| Erase an object or logo | `propainter` (nc) | yes, short clips (12 small frames took 48 s on CPU) | commercial-safe: crop, cover, FFmpeg `delogo` |
| Fix a blurry face | `codeformer` (nc) | yes, a still face | commercial-safe: `real-esrgan` on the frame |
| Upscale to 2x/4x | `real-esrgan` | yes | AI-generated or archive frames before the edit |
| Smooth slow motion, 2x/4x frames | `rife` | yes (slow on long HD) | FFmpeg `minterpolate` fallback |
| Split voice and music | `demucs` | yes | `studio/separate_vocals.py` |
| Clean a noisy voice | `deepfilternet` | yes (own venv) | before the mix, never on music |
| Local voiceover, voice clone | `chatterbox` | needs ~3 GB weights | ElevenLabs stays the VO; Chatterbox for scratch VO and offline |
| Hand edit on a timeline | `opencut` | owner's machine | Editroom (`.room` from every render) |
| Final MP4 | `ffmpeg` | yes | every Mann render, -14 LUFS master |

## Commands (each verified 2026-12-07 on synthetic clips; see `verified` in the registry)
- Cuts: `scenedetect -i in.mp4 detect-adaptive list-scenes -o out/`
- Silences: `auto-editor in.mp4 -o out.mp4 --no-open --margin 0.2s`
- Transcript: `python3 -m aifilm.editor transcribe <media> <out_dir> --language hi` (faster-whisper, decoded by FFmpeg first)
- WhisperX: `NLTK_DATA=~/.cache/aifilm/venvs/whisperx/nltk_data ~/.cache/aifilm/venvs/whisperx/bin/python -c "import whisperx; ..."`: `load_model(size, "cpu", compute_type="int8")`, `transcribe`, `load_align_model(language_code=...)`, `align`
- Track: `python3 -c "from ultralytics import YOLO; YOLO('~/.cache/aifilm/weights/yolo/yolo11n.pt').track('in.mp4', classes=[0], persist=True)"` (class 0 = person; expand `~` in real code)
- Cut-out: `SAM2ImagePredictor(build_sam2("configs/sam2.1/sam2.1_hiera_t.yaml", "<weights>/sam2.1_hiera_tiny.pt", device="cpu"))`, `set_image`, `predict(point_coords=[[x, y]], point_labels=[1])`; video: `build_sam2_video_predictor`
- Upscale: `spandrel.ModelLoader().load_from_file("<weights>/realesr-general-x4v3.pth")`, RGB float tensor 0-1 in, x4 out
- Slow-mo: in `~/.cache/aifilm/repos/rife`: `python3 inference_video.py --exp=1 --video in.mp4` (2x; `--exp=2` 4x)
- Stems: `python3 studio/separate_vocals.py song.mp3 stems/`
- Denoise: `~/.cache/aifilm/venvs/deepfilternet/bin/deepFilter -m ~/.cache/DeepFilterNet/DeepFilterNet3 voice.wav -o outdir` (48 kHz)

## Honesty
- Report the tool, model and settings used in the job's QC notes. A tool that failed or was skipped is said, never faked.
- CPU limits: SAM 2 and RIFE on long HD clips, Chatterbox and ProPainter want a GPU or the owner's Mac (MPS). Say so and give the time estimate before starting a long run.
- Voice clones: only the owner's own voice or a voice with written consent.
