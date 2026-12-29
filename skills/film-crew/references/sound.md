# Desk 7: sound designer

**Result:** a viewer with eyes closed can follow the scene, and every sound can say why it is there. The plan is `projects/<slug>/sound.csv`, one row per sound, on the frames of `cuts.csv`.

1. **Watch the silent animatic and spot it.** For each shot write the **one** thing to hear (`hear` in `cuts.csv`): a thing, `voice`, `music` or `silence`. Everything else in the shot sits under it or goes.
2. **Lay the place first.** Two beds per place (example: wind in trees + a loose board far off), running across its cuts. A new place changes the beds; a cut inside it does not.
3. **Choose the hits.** Only actions the story needs, as `action` or `detail`. One `hero` per shot, heroes in a third of the shots at most.
4. **Write the cause:** the contact seen in the picture, or what an off-screen sound tells the viewer. No cause, no sound.
5. **One thing, one source, all film.** The same door is the same file. Repeats change only the take.
6. **Land it.** `frame` is the frame of contact. The builder finds the hit inside the file and puts that on the frame, not the file's start.
7. **Put it in the scene:** `pan` follows the picture, `dist` follows the listener, one `space` per shot.
8. **Motif:** one sound that returns 3 or more times and means something new each time.
9. **Silence** before the turn. The music stops there too (`silences_s` in `report.json`).
10. Whoosh, riser and sting are `score`: at most one moment per four shots, never for a plain cut.

```csv
id,shot,frame,end,role,thing,source,cause,pan,dist,space
B1,SH_001,0,120,bed,wind blowing through trees,want:wind in trees,night air behind the houses,0,mid,street
S1,SH_002,72,,action,footsteps of a hard shoe on a hard floor,sound:step/heels,the shoe lands,-0.3,near,street
Q1,SH_003,150,192,silence,,,nobody answers,,,
```
(Illustrative rows.) Write `thing` as a plain English description; the listener compares the sound with it.

```bash
python3 studio/sound_sheet.py check  sound.csv --cuts cuts.csv --fps 24
python3 studio/sound_sheet.py listen sound.csv --cuts cuts.csv --fps 24
python3 studio/sound_sheet.py build  sound.csv --cuts cuts.csv --fps 24 --out mix/
```
Sources, in order: a recording (`file:`, `studio/openverse_audio.py`) or ElevenLabs when it is available, then earshot (`sound:`, `want:`), then code sounds for `score` only.

**Check:** all three commands pass · `listen` names no wrong sound, or a person has heard it · once with eyes closed, once without music. An agent cannot hear: say what was measured and what still needs the owner's ears.

**Hand over:** `sound.csv`, the four stems, `report.json`, the credits.
