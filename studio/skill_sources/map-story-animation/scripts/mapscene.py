"""How the US was made - map animation. One engraved Atlantic map, a keyframed camera, collage pieces pinned to places."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
import math, functools
import numpy as np, cv2
from lib import *
import figures as fg
import atlas
import scene as base     # timing, cue(), pieces, cards, sfx helpers

cue, STARTS, DUR = base.cue, base.STARTS, base.DUR
SFX = []


def sfx(name, at, vol=1.0): SFX.append((name, int(at), vol))


A = atlas
MIPS = YA = YS = None
PAPER = SPECKS = None
P = base.P


def lonlat(lon, lat): return A.M(lon, lat)


# ------------------------------------------------------------------ camera
def C(lon, lat, z):
    x, y = A.M(lon, lat); return (x, y, z)


COL = C(-75.0, 39.4, 0.66); WIDE = C(-40.0, 42.0, 0.322); BOS = C(-67.2, 42.2, 1.35)
PHL = C(-72.6, 40.0, 1.15); COL2 = C(-75.5, 39.6, 0.72)
COL0 = (COL[0], COL[1], 0.6)
BOS2 = (BOS[0], BOS[1], 1.5); WIDE2 = (WIDE[0], WIDE[1], 0.335)
# (frame, view) - eased between consecutive keys
KEYS = [(0, COL0), (cue(0, "long", -4), COL), (cue(0, "landlord", 10), WIDE), (STARTS[2] + 2, WIDE), (STARTS[2] + 22, BOS),
        (STARTS[4] - 2, BOS2), (STARTS[4] + 16, PHL), (cue(4, "mailed", -2), PHL), (cue(4, "mailed", 26), WIDE),
        (STARTS[5] + 1, WIDE), (STARTS[5] + 18, COL2), (cue(6, "won", -4), COL2), (cue(6, "won", 22), WIDE), (DUR, WIDE2)]


def cam(f):
    for (f0, a), (f1, b) in zip(KEYS, KEYS[1:]):
        if f0 <= f <= f1:
            t = ease((f - f0) / max(1, f1 - f0))
            z = math.exp(math.log(a[2]) + (math.log(b[2]) - math.log(a[2])) * t)
            return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z)
    return KEYS[-1][1]


def S(lon, lat, c, dx=0, dy=0):
    x, y = A.M(lon, lat)
    return ((x - c[0]) * c[2] + W / 2 + dx, (y - c[1]) * c[2] + H / 2 + dy)


def draw_map(cv, c, f):
    cx, cy, z = c
    L = int(min(3, max(0, math.floor(math.log2(1 / z) + 0.15))))
    sL = 0.5 ** L; Az = z / sL
    Mx = np.float32([[Az, 0, W / 2 - cx * z], [0, Az, H / 2 - cy * z]])
    g = cv2.warpAffine(MIPS[L], Mx, (W, H), flags=cv2.INTER_LINEAR, borderValue=255).astype(np.float32) / 255
    cv[:] = BOARD[None, None] * g[..., None] + INK[None, None] * (1 - g[..., None])
    # yellow colonies, revealed south -> north on "colonies"
    t0 = cue(0, "colonies", -4)
    if f >= t0:
        My = np.float32([[z * 2, 0, W / 2 - cx * z], [0, z * 2, H / 2 - cy * z]])
        a = cv2.warpAffine(YA, My, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
        if a.max() > 0:
            sh = cv2.warpAffine(YS, My, (W, H), flags=cv2.INTER_LINEAR, borderValue=1)
            p = min(1, (f - t0) / 16)
            if p < 1:
                y_lo = A.M(0, 30.4)[1]; y_hi = A.M(0, 47.6)[1]; thr = y_lo + (y_hi - y_lo) * p
                ys = (np.arange(H, dtype=np.float32) - H / 2) / z + cy
                a = a * np.clip((ys[:, None] - thr) / 40 + 0.5, 0, 1)
            a = (a * 0.9)[..., None]
            col = YEL[None, None] / 255 * sh[..., None]
            cv[:] = cv * (1 - a) + cv * col * a


# ------------------------------------------------------------------ elements
def E(kind, at, **k):
    k.update(kind=kind, at=int(at)); return k


def anchor(el, c):
    if "ll" in el: return S(*el["ll"], c, el.get("dx", 0), el.get("dy", 0))
    return el["x"], el["y"]


def path_screen(ctrl, c):
    return [S(lo, la, c) if not isinstance(lo, str) else None for lo, la in ctrl]


def bez_point(pts, t):
    sp = spline(pts, 30); L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(sp, axis=0).T))])
    s = t * L[-1]; i = int(np.clip(np.searchsorted(L, s), 1, len(sp) - 1))
    k = (s - L[i - 1]) / max(1e-6, L[i] - L[i - 1]); p = sp[i - 1] + (sp[i] - sp[i - 1]) * k
    d = sp[i] - sp[i - 1]; return p, math.degrees(math.atan2(-d[1], d[0]))


def draw_el(el, cv, f, c):
    at = el["at"]
    if f < at or f >= el.get("until", 10 ** 9): return
    t = f - at; key = el["id"]
    bx, by, br = boil(key, f, el.get("boil", 1.3))
    k = el["kind"]
    if k in ("piece", "sheet", "fig"):
        x, y = anchor(el, c)
        if x < -400 or x > W + 400 or y < -400 or y > H + 400: return
        img = P[el["name"]]["img"] if k == "piece" else base.plain_sheet(el["w"], el["h"], el.get("seed", 3), el.get("color", "beige")) if k == "sheet" else base.fig_tag(el["text"], el.get("size", 24))
        sc = slap(t) if el.get("slap", True) else 1.0
        place(cv, img, x + bx, y + by, el.get("ang", 0) + br, sc)
    elif k == "mover":
        pts = [S(lo, la, c) for lo, la in el["path"]]
        p = ease((f - at) / (el["end"] - at)); pos, ang = bez_point(pts, min(1, p))
        img = P[el["name"]]["img"]
        place(cv, img, pos[0] + bx, pos[1] + by, el.get("ang", 0) + math.sin(t / 3) * 4, slap(t))
    elif k == "title":
        x, y = anchor(el, c); n = int(t * el.get("cps", 1.0)) + 1
        draw_text(cv, el["text"], x, y, el.get("font", "serif"), el["size"], n=n, spacing=el.get("sp", 0), anchor=el.get("anchor", "lt"))
    elif k == "note":
        x, y = anchor(el, c); lines = el["text"].split("\n"); n = int(t * 1.3) + 1
        for i, l in enumerate(lines):
            draw_text(cv, l, x + bx * .5, y + i * el["size"] * 1.05 + by * .5, "marker", el["size"], n=n, ang=el.get("ang", 0))
            n -= len(l)
            if n <= 0: break
    elif k == "ink":
        dur = el.get("dur", 12); frac = min(1.0, (t + 1) / dur)
        if "path" in el:
            pts = [S(lo, la, c) for lo, la in el["path"]]
            st = [spline(pts, 30)]
            if el.get("arrow"): st = arrow_strokes(st[0], el.get("head", 26))
        elif "circle" in el:
            x, y = S(*el["circle"], c, el.get("dx", 0), el.get("dy", 0)); rx, ry = el["r"]
            st = [ellipse_pts(x, y, rx, ry, seed=el.get("seed", 1))]
        elif "cross" in el:
            x, y = S(*el["cross"], c); r = el.get("r", 22)
            st = [np.array([(x - r, y - r), (x + r, y + r)]), np.array([(x + r, y - r), (x - r, y + r)])]
        elif "splash" in el:
            x, y = anchor(el, c); st = []
            for a_ in (-150, -110, -70, -30):
                a = math.radians(a_); st.append(np.array([(x + math.cos(a) * 28, y + math.sin(a) * 22), (x + math.cos(a) * 52, y + math.sin(a) * 40)]))
        else:
            st = [spline(el["pts"], 20)]
        ink(cv, st, frac, f, weight=el.get("w", 5), key=key, color=el.get("color", INK), kind=el.get("style", "marker"), dashed=el.get("dashed", False))
    elif k == "ransom":
        x, y = anchor(el, c)
        ransom(cv, el["text"], x, y, el["size"], f, at, seed=el.get("seed", 3), every=el.get("every", 3))


def card(b, lines, until, h=None, note=None, fig=None):
    """Title card, top-left: a beige sheet with typed serif lines."""
    s = STARTS[b]
    h = h or (90 + len(lines) * 78 + (100 if note else 0))
    els = [E("sheet", s, x=330, y=40 + h / 2, w=560, h=h, seed=80 + b, ang=-1.2, until=until),
           E("fig", s + 2, x=110, y=72, text=fig or f"FIG. 0{b + 1}", until=until)]
    for i, (text, at) in enumerate(lines):
        els.append(E("title", at, x=78, y=100 + i * 78, text=text, size=68, until=until))
    if note:
        els.append(E("note", note[1], x=90, y=100 + len(lines) * 78 + 4, text=note[0], size=74, ang=-3, until=until))
    return els


def build():
    global MIPS, YA, YS
    base.build_pieces()
    for name, pic, sc, kw in [("king_m", fg.king("smug"), 0.36, {}), ("king_sad_m", fg.king("sad"), 0.36, {}), ("chest_m", fg.tea_chest(), 0.3, {}),
                              ("fish_m", fg.fish(), 0.55, {}), ("decl_m", fg.declaration(), 0.3, dict(ht=False, tint=CREAM)),
                              ("decl_xs", fg.declaration(), 0.2, dict(ht=False, tint=CREAM)), ("quill_m", fg.quill(), 0.45, {}),
                              ("drum_m", fg.drum(), 0.5, {})]:
        P[name] = base.piece_from(pic, sc, **kw)
    MIPS, YA, YS = atlas.build()
    els = []
    LON_ = (-0.13, 51.5); BOSLL = (-71.06, 42.36); PHL_ = (-75.16, 39.95)
    # ---- beat 1: 13 colonies, one landlord far away
    e1 = STARTS[1]
    els += card(0, [("13 colonies,", cue(0, "thirteen", -6)), ("1 landlord:", cue(0, "landlord", -8)), ("the King.", cue(0, "king", -4))], e1)
    els += [
        E("ink", cue(0, "long", 0), pts=[(70, 250), (300, 245), (470, 252)], w=30, color=YEL, style="highlight", dur=10, until=e1),
        E("ransom", cue(0, "thirteen", -2), ll=(-78.6, 38.6), text="13", size=120, seed=5, every=4, until=cue(0, "long", -2)),
        E("ink", cue(0, "long", 10), path=[(-5.0, 51.0), (-22, 55.5), (-48, 51.5), (-70.4, 42.6)], dashed=True, w=5, dur=22, arrow=True, until=STARTS[1]),
        E("fig", cue(0, "landlord", 4), ll=(-36, 54.2), text="3,000+ MILES", size=26, until=STARTS[1]),
        E("piece", cue(0, "king", -4), name="king_m", ll=LON_, dx=60, dy=-30, until=STARTS[2]),
        E("ink", cue(0, "britain", -2), circle=LON_, dx=60, dy=-128, r=(78, 52), seed=3, w=5, dur=10, until=STARTS[1]),
        E("note", cue(0, "britain", 6), ll=LON_, dx=-400, dy=70, text="rent's due.", size=64, ang=3, until=STARTS[1]),
    ]
    # ---- beat 2: tax on tax on tax, then the tea
    e2 = STARTS[2]
    els += card(1, [("Tax on", STARTS[1] + 6), ("tax on tax.", cue(1, "taxing", -4))], e2)
    tea_path = [(-6.5, 51.6), (-24, 56.5), (-50, 49.5), (-70.3, 42.5)]
    els += [
        E("ink", cue(1, "kept", -2), path=[(-7.5, 49.2), (-28, 41.0), (-55, 33.5), (-78.8, 32.7)], arrow=True, w=5, dur=14, until=e2),
        E("fig", cue(1, "kept", 4), ll=(-40, 36.6), text="SUGAR ACT 1764", size=24, until=e2),
        E("ink", cue(1, "taxing", 0), path=[(-7.5, 50.4), (-28, 46.5), (-55, 41.8), (-73.4, 40.5)], arrow=True, w=5, dur=14, until=e2),
        E("fig", cue(1, "taxing", 6), ll=(-40, 45.6), text="STAMP ACT 1765", size=24, until=e2),
        E("ink", cue(1, "came", -4), path=tea_path, arrow=True, w=6, dur=14, until=e2),
        E("fig", cue(1, "came", 2), ll=(-38, 55.8), text="TEA ACT 1773", size=24, until=e2),
        E("mover", cue(1, "came", 0), end=cue(1, "tea", -2), name="chest_m", path=tea_path, until=cue(1, "tea", -2)),
        E("piece", cue(1, "tea", -2), name="chest_m", ll=(-70.3, 42.5), dx=40, dy=-20, slap=True, until=e2),
        E("ink", cue(1, "tea", 0), circle=BOSLL, r=(70, 52), seed=7, w=6, dur=10, until=e2),
        E("note", cue(1, "tea", 2), ll=BOSLL, dx=40, dy=150, text="not the\ntea!!", size=70, ang=-4, until=e2),
        E("piece", STARTS[1], name="king_m", ll=LON_, dx=60, dy=-30, slap=False, until=e2),
    ]
    # ---- beat 3: Boston, 342 chests into the harbour
    e3 = STARTS[3]; s3 = STARTS[2]
    els += card(2, [("Boston,", s3 + 8), ("Dec. 16, 1773.", cue(2, "1773", -4))], e3)
    drops = [(150, -60), (250, 40), (360, -40), (200, 150), (330, 160), (450, 70)]
    for i, (dx, dy) in enumerate(drops):
        at = cue(2, "dumped", -2 + i * 4)
        els += [E("piece", at, name="chest_m", ll=BOSLL, dx=dx, dy=dy, ang=(i * 37) % 30 - 15, until=STARTS[4]),
                E("ink", at + 2, ll=BOSLL, splash=True, dx=dx, dy=dy + 40, w=4, dur=6, until=STARTS[4], silent=True)]
    els += [
        E("ink", cue(2, "colonists", -4), path=[(-71.06, 42.36)] , pts=None, until=0),   # placeholder (unused)
        E("ransom", cue(2, "342", -3), ll=BOSLL, dx=860, dy=-170, text="342", size=170, seed=4, every=4, until=e3),
        E("title", cue(2, "chests", -2), ll=BOSLL, dx=860, dy=-50, text="CHESTS OF TEA", size=34, font="elite", sp=4, cps=2, anchor="mt", until=e3),
        E("ink", cue(2, "boston", 0), ll=BOSLL, pts=None, until=0),
        E("note", cue(2, "harbor", 0), ll=BOSLL, dx=520, dy=230, text="splash!", size=80, ang=-6, until=e3),
        E("fig", s3 + 6, ll=BOSLL, dx=0, dy=-70, text="BOSTON", size=24, until=STARTS[4]),
    ]
    # ---- beat 4: tea party review
    e4 = STARTS[4]
    els += card(3, [("Tea party", e3 + 4), ("review:", cue(3, "worst", -2))], e4, h=340, note=("0/10", cue(3, "ever", -4)))
    els += [
        E("piece", cue(3, "fish", -4), name="fish_m", ll=BOSLL, dx=760, dy=-60, ang=4, until=e4),
        E("note", cue(3, "fish", 4), ll=BOSLL, dx=650, dy=150, text="fish: 10/10", size=70, ang=3, until=e4),
        E("ink", cue(3, "great", -2), circle=BOSLL, dx=650, dy=-60, r=(90, 80), seed=9, w=6, dur=10, until=e4),
    ]
    # ---- beat 5: the breakup letter, mailed across the ocean
    e5 = STARTS[5]; s5 = STARTS[4]; mailed = cue(4, "mailed", 0)
    letter_path = [PHL_, (-50, 48.5), (-24, 53.5), (-1.5, 51.7)]
    els += card(4, [("The breakup", s5 + 10), ("letter.", cue(4, "letter", -2))], e5)
    els += [
        E("ink", s5 + 6, circle=PHL_, r=(46, 36), seed=11, w=5, dur=10, until=mailed),
        E("fig", cue(4, "1776", -4), ll=PHL_, dx=40, dy=60, text="PHILADELPHIA, JULY 4, 1776", size=26, until=mailed + 10),
        E("piece", cue(4, "1776", 6), name="decl_m", ll=PHL_, dx=260, dy=-120, ang=4, until=mailed + 2),
        E("mover", mailed + 2, end=cue(4, "declaration", -2), name="decl_xs", path=letter_path, until=cue(4, "declaration", -2)),
        E("ink", mailed + 4, path=letter_path, dashed=True, w=4, dur=cue(4, "declaration", -2) - mailed - 4, until=e5),
        E("piece", mailed + 6, name="king_m", ll=LON_, dx=60, dy=-30, until=e5),
        E("piece", cue(4, "declaration", -2), name="decl_xs", ll=LON_, dx=-60, dy=60, ang=-8, until=e5),
        E("note", cue(4, "called", -2), ll=(-44, 46.0), text="it's not me,\nit's you.", size=66, ang=-3, until=e5),
        E("fig", cue(4, "independence", -4), ll=LON_, dx=-90, dy=200, text="DECLARATION OF INDEPENDENCE", size=22, until=e5),
    ]
    # ---- beat 6: he took it badly - 8 years of war
    e6 = STARTS[6]; s6 = STARTS[5]
    els += card(5, [("1775-1783:", s6 + 6), ("8 years of war.", cue(5, "eight", -4))], e6, h=340, note=("badly.", cue(5, "badly", -2)))
    for (name, ll, at, dx, dy) in [("LEXINGTON 1775", (-71.3, 42.45), cue(5, "took", -2), 36, -12),
                                    ("SARATOGA 1777", (-73.6, 43.0), cue(5, "badly", 0), -250, -62),
                                    ("YORKTOWN 1781", (-76.5, 37.24), cue(5, "eight", 2), 36, -12)]:
        els += [E("ink", at, cross=ll, r=20, w=7, dur=6, until=e6),
                E("title", at + 4, ll=ll, dx=dx, dy=dy, text=name, size=26, font="elite", sp=2, cps=2, until=e6)]
    els += [E("piece", s6 + 10, name="drum_m", x=1760, y=930, ang=-8, until=e6)]
    # ---- beat 7: they won, new rulebook, the rest is history
    s7 = STARTS[6]; won = cue(6, "won", 0)
    els += card(6, [("They won.", won - 2), ("New rulebook.", cue(6, "rulebook", -4))], DUR + 1)
    els += [
        E("ransom", won + 14, ll=(-63.5, 40.6), text="U.S.A.", size=64, seed=7, every=3),
        E("piece", won + 22, name="king_sad_m", ll=LON_, dx=60, dy=-30),
        E("note", cue(6, "rulebook", -2), ll=LON_, dx=-420, dy=60, text="still salty.", size=58, ang=-4),
        E("ink", cue(6, "rulebook", 10), path=[(-12, 49.0), (-6.0, 49.3), (-2.0, 50.2)], w=4, dur=8, arrow=True, head=20),
        E("fig", cue(6, "constitution", -4), ll=PHL_, dx=170, dy=120, text="1787: CONSTITUTION", size=22),
        E("piece", cue(6, "constitution", 0), name="quill_m", ll=PHL_, dx=230, dy=190, ang=-15),
        E("sheet", cue(6, "rest", -10), x=1020, y=835, w=900, h=300, seed=90, ang=0.8),
        E("title", cue(6, "rest", -6), x=650, y=725, text="THE REST IS", size=80, font="serifb", cps=1.4),
        E("ransom", cue(6, "history", -2), x=1020, y=880, text="HISTORY.", size=86, seed=6, every=3),
        E("ink", cue(6, "history", 16), pts=[(700, 950), (1020, 944), (1340, 952)], w=26, color=YEL, style="highlight", dur=10),
    ]
    els = [e for e in els if e.get("until", 1) > 0 and not (e["kind"] == "ink" and "path" not in e and "circle" not in e and "cross" not in e and "splash" not in e and not e.get("pts"))]
    for i, e in enumerate(els): e["id"] = ("m", i)
    for e in els:
        k, at = e["kind"], e["at"]
        if e.get("silent"): continue
        if k == "piece" and e.get("slap", True): sfx("slap", at, 0.45)
        elif k in ("sheet", "fig"): sfx("slap", at, 0.35)
        elif k == "title": sfx("type", at, 0.45)
        elif k == "note": sfx("marker", at, 0.55)
        elif k == "ink": sfx("scribble" if e.get("style") == "highlight" else "marker", at, 0.35 if e.get("style") == "highlight" else 0.45)
        elif k == "mover": sfx("slide", at, 0.5)
        elif k == "ransom":
            for i, ch in enumerate(e["text"]):
                if ch not in " .": sfx("slap", at + i * e.get("every", 3), 0.38)
    for (f0, a), (f1, b) in zip(KEYS, KEYS[1:]):
        if a != b and f1 - f0 < 40: sfx("slide", f0, 0.35)
    sfx("scribble", cue(0, "colonies", -4), 0.4)
    return els


ELS = []


def frame(f):
    global PAPER, SPECKS, ELS
    if PAPER is None:
        PAPER = make_paper(); SPECKS = [make_specks(s) for s in (1, 2, 3)]
    sf = (f // 2) * 2
    c = cam(sf)
    cv = np.empty((H, W, 3), np.float32)
    draw_map(cv, c, sf)
    for el in ELS: draw_el(el, cv, sf, c)
    cv *= PAPER[..., None]
    cv *= SPECKS[(f // 8) % 3][..., None] * 0.35 + 0.65
    return np.clip(cv, 0, 255).astype(np.uint8)


def setup():
    global ELS
    ELS = build()
