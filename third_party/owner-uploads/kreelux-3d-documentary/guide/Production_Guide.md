# How To Make 3D Documentaries with Claude + Blender (10–15 min)

kreelux.com/resources/claude-3d-documentary-free-workflow

This guide takes you from a story idea to a finished **10–15 minute 3D documentary**, made by Claude in Blender: archive-style visuals, long camera moves with hidden cuts, a narrator, chapters, and a full sound mix. Our example is Victor Lustig selling the Eiffel Tower for scrap, Paris, 1925. Every step comes with prompts you can copy; fill in the `[BRACKETS]` with your own story.

**Cost:** Claude Pro ($20/month; Max if you hit the limits on a long project), plus ElevenLabs for the narrator. A 15-minute script is about 2,100 words, roughly 12,000–13,000 characters before any regenerations, so check your plan's monthly characters. Everything else is free. **Time:** about two weeks for your first film: a few days of story and look, then a chapter a day, then a few nights of rendering. **PC:** Windows or Mac; a recent NVIDIA GPU is close to essential at this length.

1. **The story.** A facts table, then an outline: a cold open and 5–8 chapters, each one opening a question the viewer can't walk away from.
2. **Show Claude what good looks like.** Study frames from real channels, then match every shot type to a reference frame.
3. **Claude finds, it doesn't sculpt.** Real archive, free models, one rigged mannequin, one asset library and one look file for the whole film.
4. **Long takes, hidden cuts, a render budget.** Each chapter is one long camera move, approved as stills, then rendered on a plan that fits your nights.
5. **Sound and the finish.** A hit on every event, a sound world per place, every chapter mixed the same way, then the whole film assembled, mastered and uploaded.

> **Make the cold open first, as a pilot.** Take your first 30–60 seconds through every step, start to finish, before you write chapter 2. Everything you learn on the pilot (the look file, the mannequin, your render speed) makes every chapter after it faster.

## What you need

| Tool | What it's for | Cost |
| --- | --- | --- |
| [Claude](https://claude.ai) desktop app | does the work: research, script, Python in Blender, post, mix | Pro, $20/month (Max for long projects) |
| [Blender 5.x](https://www.blender.org/download/) | the 3D world and the render (Cycles / EEVEE) | Free |
| [Blender MCP add-on](https://www.blender.org/lab/mcp-server/) | lets Claude run Python inside Blender | Free |
| [ElevenLabs](https://elevenlabs.io/pricing) | the narrator voice | paid plan with a commercial licence; pick one with enough characters for ~2,100 words + retakes |
| [Poly Haven](https://polyhaven.com) | CC0 models, textures, HDRIs | Free |
| [Sketchfab](https://sketchfab.com) | models (Downloadable, CC-BY or CC0 only) | Free account |
| [Wikimedia Commons](https://commons.wikimedia.org), [Library of Congress](https://www.loc.gov/free-to-use/), museum open collections | public-domain archive: newspapers, photos, documents, maps | Free |
| [Natural Earth](https://www.naturalearthdata.com) + [AWS Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) | coastlines, rivers and real elevation for maps and landscapes | Free |
| faster-whisper | word timings from your voice files | Free |
| ffmpeg | encode, loudness, join chapters | Free |
| [Freesound](https://freesound.org) (CC0) / [Pixabay](https://pixabay.com/sound-effects/) | sound effects and music | Free |

**House rules (paste these first).** At this length, organisation is the difference between finishing and giving up. These rules give every chapter its own folder and every shot a line in one tracker:

```prompt title="00-house-rules.txt"
This is a 10-15 minute documentary, built chapter by chapter. Keep everything in one project folder:
01_research, 02_script, 03_audio, 04_assets, 05_blender, 06_render, 07_post, 08_final, versions.
Inside 02_script, 03_audio, 05_blender and 06_render, one subfolder per chapter: ch00_cold_open, ch01, ch02...
Keep TRACKER.csv up to date: one row per shot with chapter, shot, time, shot type, assets, status (todo / still approved / rendered / final).
Add WORKFLOW.md and CREDITS.md. After EVERY step, log in WORKFLOW.md: the exact prompt, commands, output paths, time, every mistake and its fix, my feedback word for word with the date.
Every model, texture, photo, sound and music track goes in CREDITS.md with its link and licence.
Never save over my .blend files. Work in a new file. Never touch Blender while it renders.
Every build step is a saved script, so any chapter can be rebuilt from nothing.
Each revision gets a new file name (_r2, _r3) so an old copy can never run by mistake.
Never invent a fact, a number or a result. If something fails, log it.
Preview first (25% size, few samples), show me, wait for my OK, then the full render.
```

The tracker and outline templates are in the files (`tracker-template.csv`, `outline-template.md`).

## 1. The story: one big question, a chapter at a time

A good documentary is a chain of questions. The cold open asks the big one: someone is about to do something, it will cost them, and you don't know how it ends. Then **every chapter answers one question and opens the next**, so there's never a moment where it feels safe to leave. The big answer lands at the end.

The first line does most of the work. It needs **a person, an action and a price**, in under 12 words: "[PLACE, YEAR]. This [PERSON] is about to [ACTION]. For [PRICE]."

**Research the whole story first.** At 15 minutes you'll use dozens of facts, and true stories are full of numbers that sources disagree on and popular claims that never happened. Find them before they're in your voiceover. The source list goes in your description later.

```prompt title="01-research-facts.txt"
Research [YOUR STORY] for a 10-15 minute documentary and build a facts table in 01_research/facts.md.
Cover the whole story: the people, the dates, the places, the numbers, what happened before and after.
Every fact needs 2+ independent sources, with links.
Mark each fact: ✅ sources agree / ⚠️ sources disagree (show me the disagreement) / ❌ don't use.
Add a "don't use" list for popular claims the sources don't support.
For any ⚠️ number, suggest wording that stays true ("around", "reportedly").
Then list 10 moments in the story that would make a strong scene, and the archive that probably exists for each.
Save the final source list as 01_research/sources.md: it goes in the video description.
```

**Outline the film.** About **140 spoken words a minute**: 10 minutes ≈ 1,400 words, 15 minutes ≈ 2,100. Plan the chapters and their word budgets before you write a single line.

```prompt title="02-outline.txt"
Using only the ✅ facts, plan a [LENGTH]-minute documentary at about 140 spoken words a minute ([N] words in total).
Structure:
- Cold open (30-60 s): a moment → the stakes → a choice → stop before the answer. Then the title.
- [5-8] chapters. Each chapter opens its own question in the first 10 seconds and answers the previous one.
- One re-hook around the 2-minute mark and one in the middle ("but that's not the strangest part").
- The answer to the cold open lands in the last chapter, then one closing line.
Give it as a table: chapter, title, the question it opens, the question it answers, length, word budget, main places, fact numbers.
Then 3 title options for the video and a chapter list with timestamps.
```

| Part | Length | What it does |
| --- | --- | --- |
| Cold open | 30–60 s | the big question, then the title |
| Chapters 1–2 | 1–2 min each | who, where, how it started; re-hook around 2:00 |
| Middle chapters | 1.5–2.5 min each | escalation, a mid-film re-hook ("but that's not the strangest part") |
| Last chapter | 1.5–2 min | the answer to the cold open |
| End | 10–20 s | one closing line and a question for the comments |

**Write the cold open first, then one chapter at a time.**

```prompt title="03-write-chapters.txt"
Write chapter [N] of the outline in 02_script/ch[N]/script.md, about [WORDS] words.
Rules: short sentences that are easy to say out loud, one idea per sentence, exact numbers from facts.md (no number that isn't there), the chapter's open question in the first 10 seconds.
Then the shot table: time, shot, voice line, shot type (from PIPELINE.md), place, assets, fact numbers.
A new picture at least every 6-8 seconds. Reuse places and assets from earlier chapters wherever you can.
Add every shot to TRACKER.csv.
```

**Voice and word timings, per chapter.** Record each chapter's voice before you animate it. Every camera move, flash and sound will land on a real word time.

1. [ElevenLabs](https://elevenlabs.io) → **Text to Speech**. Pick a calm, deep documentary voice. **Use the same voice, model and settings for every chapter**, and write them down.
2. Generate one chapter at a time. Regenerate only the lines that sound wrong.
3. Save it as `03_audio/ch[N]/vo.mp3`, then:

```prompt title="04-voice-and-timings.txt"
I've generated the voice for chapter [N] in ElevenLabs and saved it as 03_audio/ch[N]/vo.mp3.
Transcribe it with faster-whisper (base.en, word_timestamps=True): decode with ffmpeg to 16 kHz mono WAV first and pass the samples as a numpy array.
Save every word with its start and end time to 03_audio/ch[N]/words.json and check it matches the script word for word. List every word that doesn't.
Measure its loudness and tell me if it's louder or quieter than the chapters before it.
```

If a scene needs more room (an action moment with no words), add silence to the voice and shift every timing after it. The ffmpeg command is in `commands.txt`.

## 2. Show Claude what good looks like

This is the step most people skip, and it's why most AI 3D looks like a video game. Claude knows what a documentary is; it doesn't know what **yours** should look like. Describe a style and it guesses. Show it real frames and it copies what's actually there. Over 15 minutes, a bad look isn't one bad shot, it's 150.

**Make a "no rules" baseline.** Ask for one shot with no rules at all and keep the result, however bad. It's your "before", and it shows you exactly what each rule after it fixes.

```prompt title="05-no-rules.txt"
Make a 3D scene in Blender: [ONE SENTENCE DESCRIBING YOUR HERO SHOT]. Render it.
Save it as versions/v1_no_rules.png and don't fix it.
```

**The reference study.** Pick 2 channels that make long documentaries in the look you want. Claude samples their videos, sorts every frame, and turns what it sees into rules, including how long their shots last, which sets the pace of your film.

```prompt title="06-reference-study.txt"
Before building anything, study the look we want.
Open [CHANNEL 1] and [CHANNEL 2] in the built-in browser and take 10 long videos from each.
On each video, pull 16 evenly spaced frames (between 4% and 97% of the video) into a 4×4 contact sheet with timestamps.
Classify every frame: what's in it, how it's lit, palette, type, camera.
Group them into shot types with a letter each, and count how often each type appears and how long a shot lasts on average.
Pull 1–3 target frames per shot type into a style board.
Then write PIPELINE.md: the pipeline we'll follow, and re-plan every chapter's shot table so every shot names its shot type and the reference frame it must match.
```

- YouTube pages can't be read as text. Claude needs the desktop app's **built-in browser** and a small script per watch page: mute, wait out the ads, seek to each time, wait until the frame is actually decoded, draw it into a grid.
- Skip videos that are age-gated or come out as black frames.
- **Expect a surprise.** Many top documentary channels aren't building realistic movie sets: they stage real archive (newspapers, photos, maps) in 3D, often in black and white with one accent colour on what matters. That's also what makes 15 minutes possible: a handful of shot types, reused well.

Typical shot types a study like this finds (use your own study's list):

| Code | Shot type | Use it for |
| --- | --- | --- |
| A | Archive macro: real paper in the dark, raking light, an underline in the accent colour | documents, newspapers, money |
| B | Word or number card | a place and year, a name, a key number, a chapter title |
| C | Map with a glowing route | travel, escape, spread |
| D | One hero object on a plinth | the landmark or object the story is about |
| E | Diorama with faceless figures | meetings, crowds, a person singled out |
| F | Cut-out photo standing in the dark | a real person from archive |

**The one rule that changes everything:** no shot type gets animated until it matches a real reference frame, side by side. "Good" stops being a feeling and becomes a picture you can compare against.

```prompt title="07-style-frames.txt"
Render 3 style frames at final quality, each a different shot type from PIPELINE.md.
Put each one next to its reference frame on one comparison sheet.
Under each pair, list honestly what ours is missing (texture, contrast, type, light, depth).
Write down how many seconds each frame took to render.
No animation until I approve the 3 frames.
```

The honest gap list is the useful part. Typical gaps: ink not black and crisp enough, type smaller and lighter than the reference, a macro gone soft because the scan was too small. The seconds per frame matter too: you'll need them for the render budget in Step 4.

## 3. Claude finds, it doesn't sculpt

Anything built from scratch looks like a computer made it. A real newspaper, a real photo, a real map already has the texture of the real world. So Claude's job is to **find real things and put them in 3D**, never to model or paint them. At this length, build everything **once** and reuse it in every chapter.

**Connect Claude to Blender.**

1. Install the [Blender MCP add-on](https://www.blender.org/lab/mcp-server/) and start its server inside Blender.
2. In the Claude desktop app, connect your project folder.
3. Have Claude run downloads from **Blender's own Python**, which has normal internet access. Keep any API token in a file and tell Claude never to print it.

**Real archive, checked licences.**

```prompt title="08-find-archive.txt"
Find real archive for every shot in TRACKER.csv: newspapers, photos, documents, money, maps from [PLACE, YEARS].
Search Wikimedia Commons, Library of Congress and museum open-content collections from Blender's Python.
Only public domain or CC0. Read the licence on each file's page, never guess it.
Download the highest resolution there is (4,000 px+ for anything shot in macro) into 04_assets/archive/.
Log every file in CREDITS.md with its link and licence, and the shots that use it in TRACKER.csv.
If a document doesn't survive, make a recreation and label it on screen ("Shown: recreation").
```

> Never fake a document and present it as real. A recreated prop is fine when the film says so.

Then turn each scan into paper:

```prompt title="09-paper-kit.txt"
Turn each scan into a paper object in Blender: black and white with more contrast, a real paper texture for roughness and bump (e.g. ambientCG Paper001), a little thickness, a slight bend, and torn edges (random-walk alpha along one edge).
Keep the displacement small (about 1.5 mm) so raking light doesn't make black blobs.
Make it one function, paper(scan, size), in the look file, so every chapter makes paper the same way.
```

**One asset library.** Every model lives once in `library.blend` and every chapter links it. Change it once and it changes everywhere, and memory stays low.

```prompt title="10-download-models.txt"
Find [OBJECTS] on Poly Haven (CC0) and Sketchfab (Downloadable, CC-BY or CC0 only, never NonCommercial).
Search through the APIs from Blender's Python, sorted by likes. Save the thumbnails as one contact sheet and show me before downloading anything.
Read my Sketchfab token from [TOKEN FILE] and never print it.
Save every model once in 04_assets/library.blend, black and white inside the material, so every chapter links it from there.
Credit every CC-BY model in CREDITS.md.
```

Maps and landscapes are better as real data than as models, and a long documentary usually comes back to the same map several times:

```prompt title="11-maps-and-terrain.txt"
Build the map from Natural Earth (coastlines, rivers; no modern borders if the story is historical).
Build relief from AWS Terrain Tiles (Terrarium PNGs: height = R·256 + G + B/256 − 32768 m), cached as a height grid. Low zoom for a continent map, high zoom for a landscape the camera flies through.
Texture landscapes from Poly Haven (grass, rock, snow) by slope and altitude.
Draw routes as glowing curves in the accent colour. Say on screen if a route is approximate.
Save it as one map set we come back to in every chapter that travels.
```

**One faceless mannequin, rigged by Claude.** Faceless figures keep the archive look and dodge the uncanny valley. Use one free mannequin for every person, and give each main character one detail that never changes (our scrap dealer's red tie), so viewers recognise them chapter after chapter.

```prompt title="12-rig-the-mannequin.txt"
My mannequin has no skeleton. Build a 16-bone armature from the mesh's own measurements (hips, spine, neck, head, shoulders, elbows, wrists, legs, knees), parent with automatic weights, and pose the arms down.
Find which local axis is its front and write a face() helper that turns a figure toward any point. Check it with a test render.
Give me pose presets: standing, walking, looking down, hands folded, pointing, seated (thighs forward, shins down, hands on knees), head turned.
Set poses by bone directions in armature space, so they work in background Blender too.
Give each main character one detail that stays the same in every chapter (a red tie, a hat), and list them in CAST.md.
```

**One look file.** This is what makes eight chapters feel like one film. One Python file holds the floor, the accent colour, the font, the light direction, the grade and the grain, and every chapter loads it. Without it, each chapter invents its own idea of the film, and you can feel it.

```prompt title="13-look-file.txt"
Build one shared look kit as a Python file (look_kit.py) and make every chapter load it.
One LOOK dict: the accent colour, key light colour and direction, floor, grid strength, font, samples.
Helpers: new_scene (Cycles GPU, Standard view, slightly negative exposure, black world, bloom), paper, floor (near-black, grid, distance fade), glowing line and ring, 3D title, chapter card, light, camera (large clip end), render.
Black and white happens inside every material, so the accent colour keeps its colour.
All surfaces matte and slightly imperfect: rough, uneven roughness, a fine surface bump, almost no lacquer.
Then make a lookbook: one still per chapter, all from this kit, side by side on one sheet, and show me. They must look like the same film.
```

> Two Blender 5 settings to set on day one: the **Glare** node defaults to Streaks, which puts a milky veil on every frame (use **Bloom**); and **AgX** lifts deep blacks to grey (use **Standard**).

## 4. Long takes, hidden cuts, a render budget

A cut tells your brain something new is starting. A long continuous move feels like someone walking you through the story, and that's what makes it feel expensive. Make **each chapter one long take**: the camera glides from moment to moment and every change of place is hidden. Between chapters, a chapter card or a cut to black is fine: that's the one place a "new start" is what you want.

**Storyboard each chapter against its voice.** Before anything is in 3D, Claude draws the chapter as an animatic that plays against your voice. You judge it in a few minutes, not after a night of rendering, and the film's animatic page grows chapter by chapter.

```prompt title="14-storyboard.txt"
Storyboard chapter [N] against its voice (03_audio/ch[N]/words.json).
Plan it as ONE long take with hidden cuts: for each moment give the time range, the voice line, shot type and reference frame, camera (move + lens), light, sound, and the cover that hides each change of place.
Then build an animatic page for the chapter: drawn frames in the final palette, a camera move per moment, flashes on the word times, captions highlighted word by word, a scrubbable timeline, my voice.
Add it to the film's animatic page so I can play every finished chapter in a row on my phone.
```

**The no-cut trick.** Every time the place changes, something covers the whole screen for a split second. The camera is really in a new scene on the other side.

| Cover | Works for |
| --- | --- |
| Lightning white-out | any change during a storm; a big reveal |
| A tilt into black | moving between people or rooms in the dark |
| Push into paper | from a document into a map or another document |
| Fly into cloud or smoke | from a map into a landscape, or back out |
| A frame-filling object passing the lens | a train, a wall, a curtain |

```prompt title="15-build-the-chapter.txt"
Build chapter [N] in one script (05_blender/ch[N]/anim.py): build() once, then render_frame(f).
Split it into segments, one camera per world, each joined at a frame that is all white, all black or all cloud. Export the cut times for post and sound.
Link sets, models and characters from 04_assets/library.blend; never copy them in.
Key the camera on every frame from a monotone cubic curve (Fritsch-Carlson) through the storyboard keys, so it never overshoots. Key position, aim, lens, focus distance and f-stop.
Add an operator's feel: a slow multi-sine drift on every move, a short shake on big impacts.
If there's weather, make it one system: a list of strikes timed to the voice, each with re-strikes and afterglow, driving every flash light, the rain glow and the clouds. Export that list too.
Anything that changes over time is set per frame in state(f).
```

Why a monotone curve: smooth curves like Catmull-Rom overshoot after a long move and push your subject out of frame.

**Stills first, then the render.** Stills take minutes; a chapter takes hours. Every mistake you catch on a still is hours you don't lose.

```prompt title="16-approval-stills.txt"
Before rendering chapter [N], render one still at every moment (50% size, final samples), run them through the same post as the film, and put them on one numbered sheet with a label under each.
Under each, say honestly what isn't working yet.
Add the seconds per frame of each still.
Wait for my OK. Fix only what I name, re-render only those stills, send a new sheet. Mark approved shots in TRACKER.csv.
```

Be brutal in your notes. "The prop doesn't read as what it is", "everything is too glossy", "the line isn't visible": each one becomes a concrete fix. Plan on two or three rounds for the pilot; later chapters go faster.

**The render budget.** This is the step that decides whether a 15-minute film is possible on your computer. 15 minutes at 24 fps is **21,600 frames**:

| Seconds per frame | 10 minutes (14,400 frames) | 15 minutes (21,600 frames) |
| --- | --- | --- |
| 30 s (Cycles, high samples) | 120 hours | 180 hours |
| 10 s | 40 hours | 60 hours |
| 4 s (EEVEE or low samples + denoise) | 16 hours | 24 hours |

So measure first, and cut until it fits. Most shots in this style (paper, cards, maps) look the same at a fraction of the samples; save the expensive frames for the hero shots.

```prompt title="17-render-budget.txt"
Make a render budget for the whole film in 06_render/BUDGET.md.
For every chapter: number of frames at 24 fps, measured seconds per frame from the approval stills, total hours.
Add it up and tell me how many nights it is on my machine.
If it's more than [N] nights, propose cuts until it fits, cheapest first: EEVEE instead of Cycles for simple shots, fewer samples + denoise, lower volume quality, 2D pans over real photos instead of 3D for some shots, holding on a still longer, reusing an already-rendered shot.
Show me the plan before you change anything.
```

**The render.** Chapters render as a queue, overnight, and resume after any crash.

```prompt title="18-render.txt"
Render chapter [N] in background Blender processes, never in the open window: blender -b [FILE].blend --python render.py.
Render only the 2.39:1 band (post adds the bars). Cap textures at 2048 px.
Persistent data, GPU denoise, adaptive sampling, motion blur.
Skip frames already on disk so a crash just resumes. Write a status file with the chapter, the frame, seconds per frame and an ETA for the whole film.
Run the chapters as a queue, one after another, through the night.
Watch free RAM: if the machine gets low, stop the helper process, never the main render.
If the CPU is idle, start a second CPU-only process from the end of the chapter, with a lock file per frame.
```

Volumes (clouds, haze, smoke) and motion blur are the slow frames. If the GPU looks busy but slow, check it isn't idle between frames: persistent data and GPU denoise usually fix that.

**Post: the movie finish.** One post settings file for the whole film, so chapter 7 is graded exactly like chapter 1.

```prompt title="19-post.txt"
Write post.py and run it on each chapter's frames: black and white except the accent colour, a split tone (cool shadows, faintly warm highlights), vignette, highlight bloom, slight lens fringing at the edges, gate weave, film grain in the shadows, 2.39:1 bars.
Add the white and black frames at the cut times, the type cards and chapter cards (one clean modern font, soft shadow, no glow), and labels at the 3D pins' screen positions exported by the render.
The grade must be identical in every chapter: same settings file, no per-chapter tweaks.
Check each finished chapter every 0.25 s on contact sheets before you send it.
```

## 5. Sound and the finish

Most people skip sound, and it's the part you feel the most. The picture tells you what's happening; the sound tells you how to feel about it. Over 15 minutes, it's also what carries the viewer through the quieter stretches.

Claude can't hear, so it doesn't guess. It has the exact time of every flash, every cut and every change of place (the lists from Step 4) and puts a sound right on each one.

**Four layers.** None of these sounds is loud on its own. Together they make the world feel real.

| Layer | What it is | Examples |
| --- | --- | --- |
| Voice | the narrator, one file per chapter | your ElevenLabs files, mastered with the whole film to -14 LUFS |
| Music | one track per chapter, or one theme that comes back | pick tracks whose build lands on each chapter's turning point |
| Beds | one sound world per place, crossfaded on the cuts | rain on glass, a room tone, a ticking clock, wind, a city at night, a dark drone |
| Hits | one sound per event | thunder on each flash, a whoosh on each cut, a sub drop on white-outs, an impact on a reveal, foley for every object that moves |

**Gather the sounds.** Free: [Freesound](https://freesound.org) (filter to CC0) and [Pixabay](https://pixabay.com/sound-effects/). If you already pay for a library, it works the same way. Reuse a place's sound every time the film returns there.

```prompt title="20-sound-list.txt"
Read chapter [N]'s animation script and list every event with its time: each strike, each cut, each change of place, each object that moves on screen.
From that, write the sound list: one bed per place, one hit per event, foley for every object touched.
Reuse sounds already in 03_audio/sfx/ for places and events that came before, so the film sounds like one world.
Pick music for the chapter: [one track for the whole film / one per chapter], with its build on the chapter's turning point.
Search [Freesound CC0 / Pixabay / your library] for anything new, show me the list with links and durations, and wait for my OK before downloading.
Log each file in CREDITS.md.
```

**Mix each chapter the same way.**

```prompt title="21-mix.txt"
Write mix.py (numpy + ffmpeg, 48 kHz) and mix chapter [N]. A put(stem, sound, time, gain, start, length, fades, align) helper that can line up a sound's loudest moment (not its start) with the event time.
Four stems: voice, music, beds, hits. Take the strike and cut times straight from the animation script.
Duck everything under the voice: music -7 dB, beds -5 dB, long tails -3 dB, 80 ms attack, 400 ms release, driven by the voice's own level.
Use the same balance in every chapter. Crossfade music and beds across chapter joins so nothing stops dead.
Save the stems next to the mix so I can rebalance. Print the loudness of each stem.
```

Aligning the peak matters: a thunder file often has a second of rumble before the crack. Line up the crack with the flash and it lands as if the picture made it.

A balance that works as a starting point: **voice -14, hits around -20, music and beds around -28 LUFS**. Claude sets this from measurements, not by ear, so always do one listening pass yourself, on headphones and on a phone.

**Assemble, master and upload.** Join the chapters, master the whole film once (not chapter by chapter, or the level jumps at every join), then let Claude write everything YouTube needs.

```prompt title="22-assemble-and-upload.txt"
Assemble the film from every chapter in order: picture and mix, with 0.5 s crossfades on the audio at each join.
Master the whole film to -14 LUFS with a -1 dBTP limiter (measure, correct, measure again).
Export H.264 (crf 18) to 08_final/film.mp4 and check the joins on a contact sheet.
Write 08_final/captions.srt from the words.json files, shifted to each chapter's start time.
Write 08_final/description.txt: a 2-line hook, the chapter list with timestamps (the first one at 0:00), the sources from 01_research/sources.md, and every credit from CREDITS.md.
Write 08_final/upload.md: title options, the AI disclosure answer (the voice is AI, the visuals are 3D), and the tags.
```

- **Chapters in the description.** The first timestamp must be 0:00. YouTube turns the list into chapters on the progress bar.
- **Sources and credits.** Paste the source list and every CC-BY credit.
- **Altered or synthetic content.** If YouTube asks, answer honestly: the voice is AI.
- **Watch it once, all the way through, before you publish.** A join you missed in a contact sheet is obvious at full speed.

The ffmpeg commands to join chapters and measure the whole film are in `commands.txt`.

## How to make money with it

A 10–15 minute documentary earns from **long-form ad revenue**, paid through AdSense. Long videos are the point: a video over 8 minutes can carry mid-roll ads, and you keep **55%** of the ad revenue on long-form videos (Shorts pay 45%).

1. **Join the YouTube Partner Program:** 1,000 subscribers + 4,000 public watch hours in the last 12 months. Shorts watch time doesn't count.
2. **From February 1, 2027,** new channels need 8,000 watch hours in 12 months (the 1,000 subscribers stay the same). Channels already in the program keep their long-form ad revenue.
3. **Link AdSense** to get paid.

Income follows watch time, and that's exactly what the chapter structure is built for: every open question is a reason to keep watching.

## Common mistakes and the fix

Paste this table into Claude at the start of your project; each row has cost someone a render. It's also in `common-mistakes.txt`.

| What goes wrong | Why | Fix |
| --- | --- | --- |
| The 3D looks like a video game | the style was described in words, not shown | reference study + style frames side by side (Step 2) |
| Chapter 4 doesn't look like chapter 1 | each chapter tweaked its own light and grade | one look file + one post settings file, a lookbook of every chapter side by side |
| The render would take three weeks | Cycles at final quality on every frame of 15 minutes | render budget first: EEVEE for simple shots, fewer samples + denoise, 2D pans, reuse shots |
| Viewers leave at minute 2 | the cold open's question was answered too early | each chapter answers one question and opens the next; re-hook at ~2:00 and the middle |
| The narrator sounds different in each chapter | new voice settings or a different model per generation | same voice, model and settings for every chapter; check loudness per chapter |
| A character changes between chapters | rebuilt per chapter instead of linked | everything in library.blend, linked, never copied; CAST.md |
| Milky veil on every frame | Blender 5's Glare node defaults to Streaks | set it to Bloom |
| Black floors come out grey | AgX view transform | Standard view, slightly negative exposure |
| Nothing visible far away | camera clip end is 100 m by default | raise clip end on every camera |
| Camera overshoots, subject at the frame edge | Catmull-Rom style curve | monotone cubic (Fritsch-Carlson) |
| Figures face the wrong way | the model's front isn't the axis you assumed | a face() helper + a test render |
| Lights show up as white blobs | lights visible to camera and reflections | hide them from camera and glossy rays |
| Everything looks plastic | lacquer coats and low roughness | one matte pass: rough, uneven, fine bump |
| The computer runs out of memory | big textures + volumes | texture cap, link from the library, one chapter per process, memory watchdog |
| An edited script runs as its old version | a synced or cached copy | new file name per revision + check a line only the new one has |
| A click or a gap at every chapter join | audio cut hard at the join | crossfade music and beds across joins, master the whole film once |

## Next steps

- [ ] Pick a story big enough for 10-15 minutes: a person, an action, a price, and what happened next
- [ ] Build the facts table and the source list
- [ ] Outline: cold open + 5-8 chapters, each opening its own question
- [ ] Write the cold open first and make it as a pilot, start to finish
- [ ] Study 20 reference videos, approve 3 style frames
- [ ] Build the asset library, the mannequin and the look file once
- [ ] Write, voice, storyboard and approve each chapter
- [ ] Make the render budget, then render the chapters overnight
- [ ] Sound per chapter, then assemble and master the whole film
- [ ] Chapters, sources and credits in the description, AI disclosure, publish
