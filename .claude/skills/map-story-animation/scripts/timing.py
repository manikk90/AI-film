"""Word timings from pause detection: each speech span gets its words, spread by syllable weight."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
import json, re

FPS = 30
# speech spans (seconds) from ffmpeg silencedetect, paired with the words spoken in each
SPANS = [
    (0.11, 3.95, "America started as thirteen colonies with a long-distance landlord"),
    (4.21, 5.17, "the King of Britain"),
    (5.60, 8.31, "He kept taxing them, and then he came for their tea"),
    (8.75, 14.45, "So in 1773, colonists dumped 342 chests of it into Boston Harbor"),
    (14.96, 16.24, "Worst tea party ever"),
    (16.65, 17.97, "the fish had a great night"),
    (18.47, 23.45, "In 1776, they mailed the king a breakup letter called the Declaration of Independence"),
    (23.81, 24.61, "He took it badly"),
    (25.03, 26.20, "eight years of war"),
    (26.65, 27.15, "They won"),
    (27.35, 29.13, "wrote a rulebook called the Constitution"),
    (29.42, 30.67, "and the rest is history"),
]
BEATS = [0, 2, 3, 4, 6, 7, 9]          # span index where each beat starts
SYL = {"1773": 6, "1776": 6, "342": 6, "long-distance": 3, "america": 4, "colonies": 3, "thirteen": 2,
       "britain": 2, "colonists": 3, "harbor": 2, "declaration": 4, "independence": 4, "constitution": 4,
       "history": 3, "rulebook": 2, "badly": 2, "taxing": 2, "boston": 2, "breakup": 2, "letter": 2,
       "called": 1, "mailed": 1, "started": 2, "landlord": 2, "ever": 2, "party": 2}


def syl(w):
    w = re.sub(r"[^a-z0-9\-]", "", w.lower())
    if w in SYL: return SYL[w]
    return max(1, len(re.findall(r"[aeiouy]+", w)) - (1 if w.endswith("e") and len(w) > 3 else 0))


words = []
for i, (a, b, text) in enumerate(SPANS):
    ws = text.split(); wt = [syl(w) for w in ws]; tot = sum(wt); t = a
    for w, k in zip(ws, wt):
        words.append({"w": re.sub(r"[^a-z0-9]", "", w.lower()), "raw": w, "t": round(t, 3), "f": round(t * FPS), "span": i})
        t += (b - a) * k / tot

json.dump({"words": words, "beats": BEATS, "spans": SPANS, "duration": 30.85}, open("timing.json", "w"), indent=1)
for w in words: print(f'{w["f"]:4d} {w["raw"]}')
