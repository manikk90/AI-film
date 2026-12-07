---
name: "gta-vi-thumbnails"
description: "Build a 1920x1080 GTA VI-style YouTube thumbnail in code from a video title, using the user's character and logo PNGs. Use for any GTA 6 thumbnail request."
---

# GTA VI thumbnails

The user gives a video title. You build a finished 1920x1080 thumbnail in code and send it. There is no image generator, so everything is composited from the user's PNGs plus a background and text drawn in code.

## 1. Get the assets

- The user may keep them in a folder on their computer. If one is connected, list it with the device tools and stage the files. Otherwise ask for them as uploads.
- Known files: Jason (in-game render, floral shirt, phone), Raul Bautista (white linen shirt, arms crossed, glasses), Lucia (painted key art, gun and case), Lucia + Jason duo (painted, pointing guns), the GTA VI logo (transparent), a GTA 6 map, and "Wasted" text in three colours.
- Never draw real brand logos yourself (GTA, Claude, OpenAI and so on). Only place PNGs the user supplied. If a logo is missing, leave a slot and ask for the PNG.
- If a character's face is soft, suggest the user runs the PNG through Upscayl (free desktop app) at 4x first. Sharpening can't add detail that isn't there.

Fonts: Google Fonts on GitHub is blocked, so get them from npm and convert:

```bash
npm pack @fontsource/anton @fontsource/inter >/dev/null 2>&1
for f in fontsource-*.tgz; do tar xzf $f --one-top-level=${f%.tgz}; done
pip install --break-system-packages -q fonttools brotli
python3 -c "
from fontTools.ttLib import TTFont; import glob
for pat,dst in [('*/package/files/anton-latin-400-normal.woff2','Anton.ttf'),('*/package/files/inter-latin-900-normal.woff2','Inter900.ttf')]:
    f=TTFont(glob.glob(pat)[0]); f.flavor=None; f.save(dst)"
```

## 2. Turn the title into thumbnail words

- Use 1 or 2 words, never the full title. The video title does the explaining.
- Two colours: the first word in white, the danger or hook word in red (#EB1923).
- Examples: "Inside GTA VI's insane NPC AI" becomes INSANE + AI. Police AI becomes HE + KNOWS. Gangs become NO + MERCY. Dangerous places become NOT + WELCOME.
- Pick the character whose pose and attitude fits: Raul is smug and knowing, Jason is threatening, Lucia is tough.

## 3. The style (from the user's prime reference channel)

- Dark and cinematic: one big character close-up, with the face filling a third to half of the frame.
- Huge condensed text (Anton) spanning the frame, placed behind the character, so the character covers the middle letters. That layering is the premium look.
- Flat text colour with a soft dark shadow. No outlines, no boxes.
- Background: a blurred Miami night street with Art Deco blocks, neon strips, palms and bokeh, kept dark so the subject and text pop.
- Small GTA VI logo: top-left in split mode, bottom-left in cinematic mode. Keep the bottom-right clear for YouTube's timestamp.

Formats:
- **split** ("IMPOSSIBLE" style, for AI, NPC or tech topics): the left half of the character is a 3D clay model with a wireframe mesh. The whole left half of the frame is black-and-white, background included. A thin DARK divider runs through the nose, not a glowing line.
- **cinematic** (for threat, crime, police or gang topics): a full-colour hero with a red rim light on the left and blue on the right, police-light style.

## 4. Build it

Save the script below as `gta_thumb.py` and run it:

```bash
python3 gta_thumb.py out.png insane ai RAUL.png LOGO.png --mode split --face-x 0.493 --cx 900
python3 gta_thumb.py out.png he knows JASON.png LOGO.png --mode cinematic --height 1700 --bottom 700
```

- `--face-x` is the nose position as a fraction of the cut-out's width. Raul is about 0.493. Measure it for each new character by checking a full-resolution face crop.
- `--height`, `--cx` and `--bottom` control how big the character is and where it sits. Push in until the face is large.

```python
"""GTA VI YouTube thumbnail builder (1920x1080). Modes: split | cinematic."""
import sys, math, random, argparse, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

W, H = 1920, 1080

def palm(d, bx, by, h, lean, sc, col):
    pts = [(bx + lean * (i / 40) ** 1.7 * h, by - i / 40 * h) for i in range(41)]
    for i in range(40):
        d.line([pts[i], pts[i + 1]], fill=col, width=int((22 - 10 * i / 40) * sc))
    tx, ty = pts[-1]
    for a in range(0, 360, 24):
        ang = math.radians(a + random.uniform(-9, 9)); ln = random.uniform(170, 250) * sc
        droop = 0.95 if math.sin(ang) > -0.3 else 0.35; prev = (tx, ty)
        for s in range(1, 17):
            t = s / 16
            p = (tx + math.cos(ang) * ln * t, ty + math.sin(ang) * ln * t * 0.5 + t * t * ln * droop * 0.6)
            d.line([prev, p], fill=col, width=max(2, int((1 - t) * 20 * sc)))
            for sg in (-1, 1):
                la = ang + sg * 1.25 + 0.5; l2 = (1 - t * 0.6) * 36 * sc
                d.line([p, (p[0] + math.cos(la) * l2, p[1] + abs(math.sin(la)) * l2 * 0.9 + 6)], fill=col, width=max(2, int(4 * sc)))
            prev = p

def miami_bg(seed=5):
    random.seed(seed); rng = np.random.default_rng(seed)
    t = np.mgrid[0:H, 0:W][0].astype(np.float32) / H
    sky = np.array([12, 10, 34]) * (1 - t[..., None]) + np.array([120, 40, 110]) * t[..., None]
    img = Image.fromarray(np.clip(sky, 0, 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(img)
    x = -40; ground = 860
    while x < W + 40:
        w = random.randint(170, 320); h = random.randint(300, 560)
        body = random.choice([(46, 34, 70), (58, 40, 78), (40, 44, 72), (66, 44, 70)])
        d.rectangle([x, ground - h, x + w, ground], fill=body + (255,))
        d.rectangle([x + w * 0.3, ground - h - 50, x + w * 0.7, ground - h], fill=body + (255,))
        d.rectangle([x + w * 0.42, ground - h - 95, x + w * 0.58, ground - h - 50], fill=body + (255,))
        for wy in range(ground - h + 40, ground - 90, 46):
            for wx in range(x + 20, x + w - 30, 42):
                if random.random() < 0.55:
                    d.rectangle([wx, wy, wx + 18, wy + 24], fill=random.choice([(255, 210, 150), (255, 170, 120), (180, 230, 255)]) + (255,))
        neon = random.choice([(255, 40, 170), (40, 230, 255), (255, 90, 60), (190, 70, 255)])
        d.rectangle([x + 6, ground - h + 14, x + w - 6, ground - h + 22], fill=neon + (255,))
        d.rectangle([x + w * 0.5 - 4, ground - h + 30, x + w * 0.5 + 4, ground - 120], fill=neon + (255,))
        x += w + random.randint(10, 40)
    d.rectangle([0, ground, W, H], fill=(20, 16, 32, 255))
    for i in range(0, W, 160): d.rectangle([i, ground + 110, i + 80, ground + 118], fill=(230, 200, 150, 255))
    pal = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dp = ImageDraw.Draw(pal)
    for bx in range(80, W, 330):
        palm(dp, bx + random.randint(-50, 50), ground + 20, random.randint(520, 680), random.uniform(-0.2, 0.2), 0.95, (8, 6, 16, 255))
    arr = np.array(Image.alpha_composite(img, pal).convert('RGB'), np.float32)
    bright = np.clip(arr.max(2) - 170, 0, 255)[..., None] / 85 * arr
    arr = cv2.GaussianBlur(arr + cv2.GaussianBlur(bright, (0, 0), 22) * 0.9, (0, 0), 3.5)
    bok = np.zeros_like(arr)
    for _ in range(45):
        col = random.choice([(255, 60, 160), (60, 200, 255), (255, 190, 120), (255, 60, 60), (90, 120, 255)])
        cv2.circle(bok, (int(rng.uniform(0, W)), int(rng.uniform(250, 980))), int(rng.uniform(18, 70)), [c * rng.uniform(0.25, 0.7) for c in col], -1)
    arr = (arr + cv2.GaussianBlur(bok, (0, 0), 6)) * 0.9
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert('RGBA')

def clay_wire(rgb, alpha, spacing=8, mesh=0.38, feat=0.75, base=158, span=95, width=1.4, darkk=0.3, gamma=1.0, csharp=1.2):
    g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(np.float32)
    smooth = cv2.bilateralFilter(g.astype(np.uint8), 15, 60, 15).astype(np.float32)
    smooth = np.clip(smooth + (g - cv2.GaussianBlur(g, (0, 0), 2.0)) * csharp, 0, 255)
    shade = cv2.GaussianBlur(smooth, (0, 0), 8)
    lo, hi = np.percentile(smooth[alpha > 128], [2, 98])
    clay = base + np.clip((smooth - lo) / max(1, hi - lo), 0, 1) ** gamma * span
    gx = cv2.Sobel(shade, cv2.CV_32F, 1, 0, ksize=5); gy = cv2.Sobel(shade, cv2.CV_32F, 0, 1, ksize=5)
    yy, xx = np.mgrid[0:g.shape[0], 0:g.shape[1]].astype(np.float32)
    u = (xx + gx * 0.012) / spacing; v = (yy + gy * 0.012) / spacing
    lines = np.minimum(np.abs(u - np.round(u)), np.abs(v - np.round(v)))
    diag = np.abs((u + v) / 2 - np.round((u + v) / 2))
    wire = np.clip(np.clip(1 - lines * spacing / width, 0, 1) + 0.45 * np.clip(1 - diag * spacing / width, 0, 1), 0, 1)
    edges = cv2.GaussianBlur(cv2.Canny(cv2.GaussianBlur(g.astype(np.uint8), (0, 0), 1.4), 35, 95).astype(np.float32) / 255, (0, 0), 0.7)
    dark = np.clip((60 - smooth) / 60, 0, 1)
    out = clay * (1 - wire * mesh) * (1 - edges * feat) * (1 - dark * darkk)
    return np.dstack([np.clip(out, 0, 255)] * 3).astype(np.uint8)

def rim(rgb, a, color, strength, width, side):
    af = a.astype(np.float32) / 255
    edge = cv2.GaussianBlur(np.clip(af - cv2.erode(af, np.ones((width, width), np.uint8)), 0, 1), (0, 0), width * 0.7) * af
    ramp = np.linspace(1, 0, rgb.shape[1]) if side == 'left' else np.linspace(0, 1, rgb.shape[1])
    edge *= np.clip(ramp * 1.6, 0, 1)[None, :]
    return np.clip(rgb.astype(np.float32) + edge[..., None] * np.array(color) * strength, 0, 255).astype(np.uint8)

def prep_hero(path, height):
    im = Image.open(path).convert('RGBA'); im = im.crop(im.getbbox())
    im = im.resize((int(im.width * height / im.height), height), Image.LANCZOS)
    raw = np.array(im.convert('RGB'))
    a = cv2.GaussianBlur(cv2.erode(np.array(im.split()[3]), np.ones((5, 5), np.uint8)), (0, 0), 1.2)
    p = Image.fromarray(cv2.bilateralFilter(raw, 7, 24, 7))
    p = ImageEnhance.Color(ImageEnhance.Contrast(p).enhance(1.12)).enhance(1.12)
    p = p.filter(ImageFilter.UnsharpMask(radius=14, percent=28, threshold=3)).filter(ImageFilter.UnsharpMask(radius=1.3, percent=45, threshold=3))
    return np.array(p), a, raw

def big_text(canvas, words, cy, max_w, font_path, size=560, gap=36):
    while True:
        font = ImageFont.truetype(font_path, size); d = ImageDraw.Draw(canvas)
        ws = [d.textlength(t, font=font) for t, _ in words]; total = sum(ws) + gap * (len(words) - 1)
        if total <= max_w: break
        size -= 8
    sh = Image.new('RGBA', canvas.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh); x = (W - total) / 2
    for (t, c), w in zip(words, ws): ds.text((x + 8, cy + 14), t, font=font, fill=(0, 0, 0, 210), anchor='lm'); x += w + gap
    canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    x = (W - total) / 2
    for (t, c), w in zip(words, ws): d.text((x, cy), t, font=font, fill=c, anchor='lm'); x += w + gap

def make(out, w1, w2, hero_path, logo_path, mode='split', face_x=0.5, height=1900, cx=960, bottom=860,
         font='Anton.ttf', text_y=560, **clay):
    c = miami_bg()
    big_text(c, [(w1.upper(), (255, 255, 255)), (w2.upper(), (235, 25, 35))], text_y, 1800, font)
    real, a, raw = prep_hero(hero_path, height)
    x = int(cx - real.shape[1] / 2); y = H + bottom - real.shape[0]
    sx = int(a.shape[1] * face_x)
    if mode == 'split':
        real[:, :sx] = clay_wire(raw, a, **clay)[:, :sx]
    else:
        real = rim(rim(real, a, (255, 50, 60), 1.2, 16, 'left'), a, (60, 130, 255), 1.4, 16, 'right')
    him = Image.fromarray(real).convert('RGBA'); him.putalpha(Image.fromarray(a))
    sh = Image.new('L', c.size, 0); sh.paste(Image.fromarray(a), (x + 26, y + 10))
    c.paste(Image.new('RGBA', c.size, (0, 0, 0, 255)), (0, 0), sh.filter(ImageFilter.GaussianBlur(26)).point(lambda v: int(v * 0.7)))
    c.alpha_composite(him, (x, y))
    split = x + sx
    arr = np.array(c.convert('RGB'), np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    arr *= np.clip(1 - 0.45 * (((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.72)) ** 2), 0.35, 1)[..., None]
    xg = arr / 255
    arr = 255 * np.where(xg < 0.5, 0.5 * (2 * xg) ** 1.2, 1 - 0.5 * (2 * (1 - xg)) ** 1.1)
    if mode == 'split':
        arr[:, :split] = np.repeat(arr[:, :split].mean(2, keepdims=True), 3, 2) * np.array([0.996, 1.0, 1.009])
        arr[:, :split] += np.random.default_rng(2).normal(0, 6, (H, split, 1))
    arr += np.random.default_rng(1).normal(0, 3, (H, W, 1))
    arr = arr + (arr - cv2.GaussianBlur(arr, (0, 0), 2.5)) * 0.22
    f = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert('RGBA')
    if mode == 'split':
        ImageDraw.Draw(f).rectangle([split - 2, 0, split + 2, H], fill=(18, 18, 20, 255))
    logo = Image.open(logo_path).convert('RGBA'); logo = logo.crop(logo.getbbox())
    lh = 200 if mode == 'split' else 190
    logo = logo.resize((int(logo.width * lh / logo.height), lh), Image.LANCZOS)
    lx, ly = (50, 44) if mode == 'split' else (48, H - lh - 48)
    ls = Image.new('RGBA', f.size, (0, 0, 0, 0)); ls.paste((0, 0, 0, 200), (lx + 4, ly + 8), logo)
    f.alpha_composite(ls.filter(ImageFilter.GaussianBlur(12))); f.alpha_composite(logo, (lx, ly))
    f.convert('RGB').save(out, quality=95)
    return split

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    for n in ['out', 'w1', 'w2', 'hero', 'logo']: ap.add_argument(n)
    ap.add_argument('--mode', default='split'); ap.add_argument('--face-x', type=float, default=0.5)
    ap.add_argument('--height', type=int, default=1900); ap.add_argument('--cx', type=int, default=960)
    ap.add_argument('--bottom', type=int, default=860); ap.add_argument('--font', default='Anton.ttf')
    ap.add_argument('--text-y', type=int, default=560)
    r = ap.parse_args()
    print(make(r.out, r.w1, r.w2, r.hero, r.logo, r.mode, r.face_x, r.height, r.cx, r.bottom, r.font, r.text_y))
```

## 5. Check before sending (always)

1. View the thumbnail at half size: are the words readable, is the face big, is the bottom-right clear?
2. Crop the face at FULL resolution and look at it. Reject crunchy sharpening, posterised skin, halos or white cut-out fringes, even if a score says it's fine.
3. If the user gives a reference thumbnail, put it side by side with yours (`cmp.png`) and send both.
4. Metrics (sharpness, contrast, colour and so on) are only a guide. Tuning purely to a score made faces bleached or over-sharpened twice. Trust the full-resolution look over the number, and tell the user plainly when the two disagree.

## Lessons learned

- Put text on AFTER the grade, vignette and tone curve, or the white goes grey. In split mode the text sits behind the character, so it's drawn first. That's fine because the grade is gentle.
- The clay half must keep grey shading with readable eyes, beard and glasses. Pure white clay erases the face.
- The split goes through the nose, not the head's outline. Measure `face_x` for each character.
- Erode the cut-out alpha by about 2px to remove the white fringe from the source PNG.
- The painted art (Lucia, the duo) and the in-game renders (Jason, Raul) don't mix well up close. In a group shot, put the painted ones at the sides, slightly darkened.
- Other formats the user has liked: the "A + B = $$$" equation layout (dark purple background, white word + yellow rounded box, app-icon tiles, glowing green $$$), and a dark studio layout with the hero in the centre and characters either side in magenta and purple rim light, with Inter 900 text and a yellow box.

## Deliver

Send the PNG with SendUserFile, name it after the title (for example `inside_gta6_insane_npc_ai.png`), and add one line on what's in it. Mention any honest limits, such as a soft source face, and offer a variant (different words, a different character, or split vs cinematic).