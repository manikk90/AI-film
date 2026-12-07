"""A big engraved map: North America's east coast, the Atlantic, Britain and western Europe."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
import math, os
import numpy as np, cv2
from PIL import Image, ImageDraw
from lib import INK, BOARD, YEL, font, paint_block
import figures as fg

LON0, LON1, LAT0, LAT1 = -105.0, 14.0, 22.0, 62.0
K = 7200 / ((LON1 - LON0) * math.cos(math.radians(42)))     # px per degree latitude
MW = 7200; MH = int(round((LAT1 - LAT0) * K))
COS = math.cos(math.radians(42))


def M(lon, lat):
    return ((lon - LON0) * COS * K, (LAT1 - lat) * K)


GULF = [(-97.9, 20.0), (-97.6, 24.0), (-97.3, 27.0), (-94.5, 29.5), (-91.0, 29.3), (-89.3, 29.1), (-88.0, 30.3), (-85.4, 29.7), (-84.0, 30.0), (-83.0, 29.0), (-82.6, 27.5), (-81.8, 26.1), (-81.0, 25.1), (-80.4, 25.2),
        (-80.1, 26.5), (-80.6, 28.4), (-81.2, 29.2)]
NORTH = [(-66.9, 44.8), (-66.0, 45.2), (-64.8, 45.8), (-64.5, 46.3), (-64.8, 47.8), (-64.4, 48.9), (-66.8, 49.15), (-69.6, 47.9),
         (-69.2, 48.4), (-68.0, 49.3), (-66.0, 50.2), (-61.0, 50.2), (-57.0, 51.5), (-56.0, 52.5), (-56.0, 54.0), (-58.0, 55.0),
         (-60.0, 56.0), (-61.5, 57.5), (-63.0, 58.5), (-64.5, 60.0), (-65.2, 64.0), (-112.0, 66.0), (-112.0, 18.0), (-97.9, 18.0)]
NA = GULF + list(reversed(fg.COAST))[1:] + NORTH
NOVA = [(-66.2, 44.4), (-65.6, 43.5), (-64.0, 44.4), (-61.0, 45.3), (-60.0, 46.0), (-60.6, 47.0), (-61.5, 45.9), (-63.5, 45.7), (-64.6, 45.3)]
NEWF = [(-59.4, 47.6), (-56.0, 49.7), (-55.5, 51.6), (-53.5, 49.5), (-52.7, 47.5), (-53.6, 46.6), (-55.8, 47.0)]
GB = [(-5.7, 50.05), (-4.0, 50.3), (-1.0, 50.7), (1.4, 51.2), (1.7, 52.6), (0.3, 53.4), (-0.2, 54.1), (-1.6, 55.6), (-2.1, 56.9),
      (-1.8, 57.6), (-3.3, 58.6), (-5.0, 58.6), (-6.2, 57.5), (-5.6, 56.3), (-5.0, 55.0), (-3.6, 54.6), (-3.0, 53.4), (-4.6, 52.9),
      (-4.2, 52.2), (-5.3, 51.7), (-3.2, 51.4), (-4.5, 51.0)]
IRE = [(-6.0, 52.2), (-6.1, 53.5), (-5.6, 54.5), (-6.2, 55.2), (-7.4, 55.3), (-8.5, 54.6), (-10.0, 54.2), (-9.9, 53.4), (-10.3, 51.8),
       (-9.5, 51.5), (-7.6, 51.9)]
EUR = [(25.0, 54.5), (20.0, 54.5), (14.0, 53.9), (11.0, 54.0), (10.0, 54.5), (10.5, 57.6), (8.2, 57.0), (8.0, 55.5), (8.6, 53.9),
       (7.0, 53.6), (4.7, 53.0), (4.0, 52.0), (3.5, 51.4), (1.6, 50.9), (1.6, 50.1), (0.2, 49.7), (-1.2, 49.7), (-1.9, 48.7), (-4.7, 48.4), (-4.3, 47.8),
       (-2.3, 47.2), (-1.2, 46.0), (-1.3, 44.5), (-1.8, 43.4), (-4.5, 43.4), (-8.0, 43.7), (-9.3, 43.0), (-8.8, 41.5), (-9.5, 38.8),
       (-8.9, 37.0), (-7.4, 37.2), (-6.3, 36.8), (-5.6, 36.0), (-6.0, 35.7), (-9.8, 31.4), (-9.7, 30.2), (-13.0, 27.7), (-14.5, 26.2),
       (-16.0, 22.0), (-17.0, 18.0), (25.0, 18.0)]
SCAN = [(25.0, 66.0), (5.0, 66.0), (4.9, 61.0), (5.6, 59.3), (6.5, 58.1), (8.0, 58.1), (10.5, 59.1), (11.3, 58.9), (11.9, 57.6),
        (12.6, 56.2), (12.9, 55.5), (14.2, 55.4), (16.0, 56.2), (16.6, 57.8), (18.5, 59.4), (17.5, 61.0), (19.0, 63.0), (25.0, 66.0)]
CITIES = dict(fg.CITIES, london=(-0.13, 51.5), yorktown=(-76.5, 37.24), saratoga=(-73.6, 43.0), lexington=(-71.3, 42.45))


def chaikin(q, closed, it=3):
    q = np.asarray(q, np.float64)
    for _ in range(it):
        a = q if not closed else np.vstack([q, q[:1]])
        p0, p1 = a[:-1], a[1:]
        new = np.empty((len(p0) * 2, 2)); new[0::2] = p0 * .75 + p1 * .25; new[1::2] = p0 * .25 + p1 * .75
        q = new if closed else np.vstack([q[:1], new, q[-1:]])
    return [tuple(p) for p in q]


def _poly(d, pts, S, smooth=True, **k):
    q = [M(*p) for p in pts]
    if smooth: q = chaikin(q, True)
    d.polygon([(x * S, y * S) for x, y in q], **k)


def build(cache=None):
    cache = cache or os.path.join(HERE, "atlas_cache")
    os.makedirs(cache, exist_ok=True)
    f0 = f"{cache}/map0.png"
    if os.path.exists(f0):
        return load(cache)
    w, h = MW, MH
    land = Image.new("L", (w, h), 0); d = ImageDraw.Draw(land)
    for P in (NA, NOVA, NEWF, GB, IRE, EUR, SCAN): _poly(d, P, 1, fill=255)
    land = np.asarray(land) > 127
    col = Image.new("L", (w, h), 0); d = ImageDraw.Draw(col)
    _poly(d, fg.COAST[:-2] + [(-81.45, 30.6)] + fg.COLONY_W[1:], 1, smooth=False, fill=255)
    col = (np.asarray(col) > 127) & land
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    inkm = np.zeros((h, w), np.float32)
    dist = cv2.distanceTransform((~land).astype(np.uint8), cv2.DIST_L2, 5)
    for d0, wd in [(8, 2.2), (19, 1.8), (32, 1.5), (48, 1.3)]:
        inkm = np.maximum(inkm, np.clip(1 - np.abs(dist - d0) / wd, 0, 1) * 0.85)
    wav = np.abs(((yy + 4 * np.sin(xx / 46)) % 22) - 11) < 1.1
    inkm = np.maximum(inkm, wav * (dist > 64) * 0.42)
    h1 = np.abs(((xx + yy) % 13) - 6.5) < 1.2; h2 = np.abs(((xx - yy) % 13) - 6.5) < 1.1
    inkm = np.maximum(inkm, col * h1 * 0.7)
    inkm = np.maximum(inkm, col * h2 * 0.45)
    inkm = np.maximum(inkm, (land & ~col) * (np.abs(((xx + yy * 0.3) % 22) - 11) < 1.0) * 0.38)
    del h1, h2, wav, dist
    im = Image.fromarray((inkm * 255).astype(np.uint8)); del inkm
    d = ImageDraw.Draw(im)

    def pl(pts, wd, dashed=False, closed=False, smooth=True):
        q = [M(*p) for p in pts]
        q = chaikin(q, closed) if smooth else q + ([q[0]] if closed else [])
        if closed and smooth: q = q + [q[0]]
        if not dashed: d.line(q, fill=255, width=wd, joint="curve"); return
        res = np.array(q); seg = np.hypot(*np.diff(res, axis=0).T); L = np.concatenate([[0], np.cumsum(seg)])
        s = np.arange(0, L[-1], 2.0); px, py = np.interp(s, L, res[:, 0]), np.interp(s, L, res[:, 1]); on = (s % 40) < 22
        for i in range(1, len(s)):
            if on[i]: d.line([(px[i - 1], py[i - 1]), (px[i], py[i])], fill=255, width=wd)
    # graticule every 10 degrees, fine dotted
    for lon in range(-100, 11, 10): pl([(lon, LAT0), (lon, LAT1)], 2, dashed=True, smooth=False)
    for lat in range(30, 61, 10): pl([(LON0, lat), (LON1, lat)], 2, dashed=True, smooth=False)
    for P in (NA[:-3], NOVA, NEWF, GB, IRE, EUR[1:-2], SCAN[1:-1]):
        pl(P, 6, closed=P in (NOVA, NEWF, GB, IRE))
    for b in fg.BORDERS: pl(b, 4, dashed=True)
    pl(fg.COLONY_W, 4, dashed=True)
    for c in CITIES.values():
        x, y = M(*c); d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=255)
    # compass rose
    cx, cy = M(-38, 29); R = 170
    d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=255, width=4); d.ellipse([cx - R * .8, cy - R * .8, cx + R * .8, cy + R * .8], outline=255, width=2)
    for k in range(8):
        a = k * math.pi / 4 - math.pi / 2; rr = R * (1.3 if k % 2 == 0 else 0.8)
        tip = (cx + math.cos(a) * rr, cy + math.sin(a) * rr)
        l = (cx + math.cos(a + 0.35) * R * .2, cy + math.sin(a + 0.35) * R * .2); r_ = (cx + math.cos(a - 0.35) * R * .2, cy + math.sin(a - 0.35) * R * .2)
        d.polygon([tip, l, (cx, cy)], fill=255); d.line([tip, r_, (cx, cy)], fill=255, width=3)
    # engraved labels
    def label(text, lon, lat, fname, size, sp):
        f = font(fname, size); x, y = M(lon, lat)
        tw = sum(f.getlength(c) for c in text) + sp * (len(text) - 1); x -= tw / 2
        for c in text:
            d.text((x, y), c, font=f, fill=235); x += f.getlength(c) + sp
    label("ATLANTIC  OCEAN", -40, 41, "italic", 120, 22)
    label("NORTH  AMERICA", -79, 52, "serif", 100, 26)
    label("GREAT BRITAIN", -9, 59.0, "serif", 46, 8)
    label("EUROPE", 4, 47.5, "serif", 70, 18)
    a = np.asarray(im, np.float32) / 255
    gray = (255 - a * 230).astype(np.uint8)
    cv2.imwrite(f0, gray)
    # yellow colony paint layer at half resolution (multiplied over the map)
    cm = cv2.resize(col.astype(np.uint8) * 255, (w // 2, h // 2), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    r = np.random.default_rng(5)
    st = cv2.blur(r.normal(0, 1, cm.shape).astype(np.float32), (61, 3)); st /= st.std()
    rough = cv2.GaussianBlur(r.normal(0, 1, cm.shape).astype(np.float32), (0, 0), 4)
    am = np.clip(cv2.GaussianBlur(cm, (0, 0), 1.5) * 1.2 + rough * 0.25 - 0.1, 0, 1)
    am *= 1 - 0.35 * (cv2.GaussianBlur(r.normal(0, 1, cm.shape).astype(np.float32), (0, 0), 1.0) > 0.7)
    shade = np.clip(1 + 0.05 * st, 0.85, 1.1)
    np.save(f"{cache}/yel_a.npy", am.astype(np.float16)); np.save(f"{cache}/yel_s.npy", shade.astype(np.float16))
    return load(cache)


def load(cache=None):
    cache = cache or os.path.join(HERE, "atlas_cache")
    g0 = cv2.imread(f"{cache}/map0.png", cv2.IMREAD_GRAYSCALE)
    mips = [g0]
    for _ in range(3): mips.append(cv2.resize(mips[-1], (mips[-1].shape[1] // 2, mips[-1].shape[0] // 2), interpolation=cv2.INTER_AREA))
    ya = np.load(f"{cache}/yel_a.npy").astype(np.float32); ys = np.load(f"{cache}/yel_s.npy").astype(np.float32)
    return mips, ya, ys
