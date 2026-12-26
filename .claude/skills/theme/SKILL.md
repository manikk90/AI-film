---
name: theme
description: "Find, show and apply any theme or look in the repo: 99 coded film styles, 24 living-painting looks, the ready format skills, 50 edit styles, 74 draft styles (Madhubani, Warli, claymation, synthwave...), 12 format prompts, 14 cartoon references and 12 colour themes. Use when the owner asks which themes or styles exist, names one, or wants a look suggested for a film, reel, edit or poster."
argument-hint: "[theme name, or what the video is about]"
---

# Theme: one door to every look

The libraries stay where they are; `studio/themes.py` reads their own catalogues, so this list is never a second copy.

- **"Kaunse themes hain?"** Run `python3 studio/themes.py list --md` into a scratch file and send that file. In chat give only the count per group and five picks.
- **A name** (`/theme madhubani`): `python3 studio/themes.py show <name>`. One name can sit in two groups (a painted look and a draft film style); show the ready one first.
- **A topic** (`/theme shaadi ka reel`): turn it into one or two English words, run `python3 studio/themes.py find <words>` a few times, then recommend one theme, one safe alternative and one `experiment`, each with its status.

## Apply it
Open the `Spec` file and follow the `Use` line that `show` prints. It hands over to the skill that owns the theme (`/lemo`, `/living-painting`, `/style-montage`, `/mann-edit`, `/viral-studio` or the format's own command).

- Always tell the owner the status. **Ready** means code or a recipe exists. **Draft** means the engine is built first, so it takes longer. **Reference** and **prompt** are untested here.
- A theme changes the look, never the words or the gates: script approval, the look frame and the storyboard in `studio/WORKFLOW.md` still apply.
- Owner rules that sit over any theme: 60-30-10 colour (`studio/COLOR.md`), and Hindi text checked in the real frame.
- Folk and community traditions: credit the tradition and never call the result handmade.
