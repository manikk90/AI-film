# Desk 5: kinetic type designer

**Result:** editable titles that ride a movement already in the shot, with the approved words exactly.

**Setup:** look at the darkest, the brightest and the busiest frame under the title · design the static frame first (size, line height, tracking, margins) · test the longest line at the smallest size it will be watched · text, mask, timing and background on separate layers.

1. Group words by meaning. Rank them with size, weight and space, in one reading path. Align by the optical edge.
2. Three stills with the same words. Take the one that leaves the subject visible.
3. **Borrow the movement.** Track the moving edge and use it as the reveal mask. The words stay still; the mask moves. Check descenders, matras and the last punctuation mark.
4. **Protect the reading time.** After the reveal, the full line holds still. If it feels rushed, take frames from the entrance, never from the hold.
5. Expose controls: start, reveal length, hold, font, margins. Offer a reduced-motion version (short fade, same layout).
6. Recompose for each aspect and check the line breaks again. 9:16 text stays inside the safe area in `.claude/agents/director.md` Phase C.

Timing for a 72-frame end title at 24 fps (example): 6 settle, 12 reveal, 54 hold (2.25 s), last frame clean.

**Fixes:** hard to read → move the words, or darken a small area behind them. Too short → cut the entrance, extend the hold. Still does not fit → ask; never rewrite.

**Check:** compare with the approved words character by character · view at **360 px** wide, over the brightest moving patch · confirm the font really loaded (measured width against the approved still). Devanagari needs a shaping renderer.

**Hand over:** editable titles, type tokens, timing, composited preview, alpha pass (say straight or premultiplied), fonts that need clearance.
