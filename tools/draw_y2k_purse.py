"""Y2K Street Outfit: the layout sketch of its container icon, the fuzzy purse (projects/y2k/icon-brief.md).

  python tools/draw_y2k_purse.py

Writes projects/y2k/review/purse-layout.png (the purse with the outfit in it) and purse-emblem.png (the mind flayer badge
alone), 1024 x 1024 on transparency, and the layout's 64 px copy. Drawn here from shapes: no picture is read. They show an
image model where things go, how large they are and their colours; they are not the icon. The colours of the clothes are
the items' measured ones (the brief has the list); the purse's and the emblem's are the user's pick (sketch 1) and mine.
"""
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "projects/y2k/review"
S = 2                                           # drawn at twice the size
N = 1024 * S
PINK, WHITE, SILVER, SILVER_DARK, GEM, GEM_LIGHT = "#D2487F", "#EFE7E6", "#C9CBD2", "#80838D", "#E77AA8", "#F6B3CF"
SKIN, SKIN_DARK, EYE, CHEEK, THREAD, FELT = "#6C3E9E", "#51297D", "#CFF3F0", "#EE8DB4", "#2A1640", "#F4D5E4"
TEE, TEE_SHADE, DENIM, DENIM_DARK, DENIM_LIGHT, STITCH = "#E3E2E8", "#BDBCC6", "#787A7D", "#47484B", "#8E8F90", "#A59988"
SHOE, SUEDE, SOLE, LENS, FRAME, GOLD, GOLD_DARK = "#D3D4D5", "#867B75", "#DDD9D3", "#402416", "#9A9DA6", "#E5C68F", "#A9853F"
BODY = [(70, 640), (84, 540), (150, 478), (330, 452), (512, 446), (694, 452), (874, 478), (940, 540), (954, 640), (950, 780), (920, 900),
        (830, 946), (512, 958), (194, 946), (104, 900), (74, 780)]
EMBLEM = (512, 722, 270)                        # centre, and the width of the drawing: 200 units


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def spline(pts, closed=True, n=16):
    p, out, m = np.array(pts, float), [], len(pts)
    for i in range(m if closed else m - 1):
        a, b, c, d = (p[(i + k) % m] if closed else p[min(max(i + k, 0), m - 1)] for k in (-1, 0, 1, 2))
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not closed:
        out.append(p[-1])
    return np.array(out)


def poly(d, pts, fill):
    d.polygon([tuple(q) for q in np.asarray(pts) * S], fill=rgb(fill))


def rope(d, pts, w, fill):
    """A round-ended stroke of even width, drawn as overlapping discs (PIL's thick lines leave notches)."""
    p = np.asarray(pts)
    seg = np.linalg.norm(np.diff(p, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    for t in np.arange(0, s[-1], 0.6):
        x, y = np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])
        d.ellipse([(x - w / 2) * S, (y - w / 2) * S, (x + w / 2) * S, (y + w / 2) * S], fill=rgb(fill))


def oval(d, x, y, rx, ry, fill, outline=None, w=0):
    d.ellipse([(x - rx) * S, (y - ry) * S, (x + rx) * S, (y + ry) * S], fill=rgb(fill), outline=rgb(outline) if outline else None, width=w * S)


def heart(cx, cy, r, rot=0.0):
    t = np.linspace(0, 2 * math.pi, 60, endpoint=False)
    x, y = 16 * np.sin(t) ** 3, -(13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t))
    c, s = math.cos(rot), math.sin(rot)
    return np.stack([cx + r / 16 * (c * x - s * y), cy + r / 16 * (s * x + c * y)], 1)


def fur(img):
    rng = np.random.default_rng(4)
    area = Image.new("L", (N, N), 0)
    ImageDraw.Draw(area).polygon([tuple(q) for q in spline(BODY) * S], fill=255)
    white = Image.new("L", (N, N), 0)
    d = ImageDraw.Draw(white)
    ex, ey, ew = EMBLEM
    for row in range(5):
        for col in range(8):
            cx, cy = 60 + col * 138 + (row % 2) * 69, 500 + row * 110
            if abs(cx - ex) < .62 * ew and abs(cy - ey) < .70 * ew:     # plain pink behind the emblem, so that it stands out
                continue
            d.polygon([tuple(q) for q in heart(cx, cy, 60) * S], fill=255)
    area, white = np.asarray(area) > 127, np.asarray(white) > 127
    d = ImageDraw.Draw(img)
    ys, xs = np.nonzero(area)
    pick = rng.integers(0, len(ys), 26000)
    pink, whi = np.array(rgb(PINK)), np.array(rgb(WHITE))
    poly(d, spline(BODY), PINK)
    for k in pick[np.argsort(ys[pick])]:
        x, y = xs[k], ys[k]
        light = 1.12 - .34 * (y / S - 446) / 512 - .24 * abs(x / S - 470) / 470 + rng.normal(0, .08)
        col = tuple(int(c) for c in np.clip((whi if white[y, x] else pink) * np.clip(light, .55, 1.16), 0, 255))
        ang = math.pi / 2 - .9 * (x / S - 512) / 442 + rng.normal(0, .45)
        ln = S * rng.uniform(14, 34)
        d.line([(x, y), (x + math.cos(ang) * ln, y + math.sin(ang) * ln)], fill=col, width=int(S * rng.uniform(2, 4.5)))


def mind_flayer(img, cx, cy, w):
    """The emblem: a tall ridged skull, two pale glowing eyes, four curling tentacles. Own design: no bow, no whiskers."""
    d, k = ImageDraw.Draw(img), w / 200

    def at(pts, closed=True):
        return spline([(cx + x * k, cy + y * k) for x, y in pts], closed)
    tentacles = [([(-36, 36), (-54, 66), (-56, 96), (-80, 108), (-94, 90)], 25), ([(36, 36), (54, 66), (56, 96), (80, 108), (94, 90)], 25),
                 ([(-13, 40), (-18, 78), (-14, 108), (-32, 126), (-48, 113)], 23), ([(13, 40), (18, 78), (14, 108), (32, 126), (48, 113)], 23)]
    skull = [(0, -118), (44, -112), (78, -84), (86, -44), (72, -6), (58, 24), (40, 48), (0, 54), (-40, 48), (-58, 24), (-72, -6), (-86, -44),
             (-78, -84), (-44, -112)]
    for grow, fill in ((26, THREAD), (15, FELT), (6, THREAD)):      # dark stitching, a pale felt edge, dark stitching
        for t, tw in tentacles:
            rope(d, at(t, False), (tw + grow) * k, fill)
        poly(d, at(skull), fill)
        rope(d, np.concatenate([at(skull), at(skull)[:1]]), grow * k, fill)
    for t, tw in tentacles:
        rope(d, at(t, False), (tw + 4) * k, SKIN_DARK)
        rope(d, at([(x - 2, y - 3) for x, y in t], False), tw * k * .62, SKIN)
    poly(d, at(skull), SKIN)
    poly(d, at([(-86, -44), (-72, -6), (-58, 24), (-40, 48), (0, 54), (40, 48), (58, 24), (72, -6), (86, -44), (64, 4), (30, 32), (0, 36),
                (-30, 32), (-64, 4)]), SKIN_DARK)
    poly(d, at([(0, -118), (-8, -70), (0, -52), (8, -70)]), SKIN_DARK)
    for s in (-1, 1):
        rope(d, at([(s * 8, -50), (s * 34, -60), (s * 66, -50)], False), 9 * k, SKIN_DARK)
        ex, ey = cx + s * 36 * k, cy - 20 * k
        oval(d, ex, ey, 22 * k, 24 * k, THREAD)
        oval(d, ex, ey, 17 * k, 19 * k, EYE)
        oval(d, ex + 4 * k, ey - 6 * k, 6 * k, 6 * k, "#FFFFFF")
        oval(d, cx + s * 56 * k, cy + 15 * k, 13 * k, 7 * k, CHEEK)


def contents(img):
    d = ImageDraw.Draw(img)
    # inside of the purse, dark, between the rim and the clothes
    poly(d, spline([(150, 520), (200, 430), (512, 400), (824, 430), (874, 520)]), "#4A1730")
    # jeans, folded, on the left: the cargo pocket shows
    poly(d, spline([(150, 520), (150, 372), (215, 312), (380, 300), (452, 350), (460, 520)]), DENIM)
    poly(d, spline([(160, 372), (215, 322), (380, 310), (446, 352), (430, 374), (215, 384)]), DENIM_LIGHT)
    d.rectangle([x * S for x in (206, 400, 330, 520)], fill=rgb(DENIM), outline=rgb(DENIM_DARK), width=4 * S)
    d.rectangle([x * S for x in (198, 392, 338, 432)], fill=rgb(DENIM_LIGHT), outline=rgb(DENIM_DARK), width=4 * S)
    for y in (424, 428):
        d.line([(202 * S, y * S), (334 * S, y * S)], fill=rgb(STITCH), width=2 * S)
    # tee in the middle, against the jeans and the dark inside, its scalloped hem folded over
    poly(d, spline([(400, 520), (410, 380), (470, 306), (560, 296), (640, 350), (656, 520)]), TEE)
    rope(d, spline([(440, 372), (490, 344), (560, 336), (624, 372)], False), 10, TEE_SHADE)
    for a in ((470, 500, 496, 380), (590, 505, 576, 376)):
        d.line([(a[0] * S, a[1] * S), (a[2] * S, a[3] * S)], fill=rgb(TEE_SHADE), width=6 * S)
    # sneaker, on the right, toe up: chunky sole at the back
    poly(d, spline([(660, 520), (668, 380), (700, 300), (760, 250), (840, 240), (880, 290), (870, 400), (860, 520)]), SHOE)
    poly(d, spline([(820, 520), (846, 400), (862, 300), (850, 240), (900, 262), (916, 330), (900, 440), (884, 520)]), SOLE)
    poly(d, spline([(690, 440), (720, 360), (770, 340), (800, 385), (790, 480), (720, 490)]), SUEDE)
    poly(d, spline([(716, 318), (770, 270), (836, 262), (846, 300), (780, 310)]), SUEDE)
    for y in (330, 350, 370):
        d.line([(690 * S, (y + 14) * S), (752 * S, (y - 16) * S)], fill=rgb(SOLE), width=8 * S)


def outside(img):
    d = ImageDraw.Draw(img)
    for sx in (-1, 1):                                              # silver straps down the front
        x = 512 + sx * 214
        poly(d, [(x - 34, 452), (x + 34, 452), (x + 38, 950), (x - 38, 950)], SILVER_DARK)
        poly(d, [(x - 27, 452), (x + 27, 452), (x + 31, 950), (x - 31, 950)], SILVER)
    for off, w in ((20, 24), (0, 30)):                              # two braided handles
        pts = spline([(298 + off, 480), (292 + off, 360), (330 + off, 180), (430 + off, 76), (512 + off, 56), (594 + off, 76), (694 + off, 180),
                      (732 + off, 360), (726 + off, 480)], False)
        rope(d, pts, w + 8, "#5F626B")
        rope(d, pts, w, SILVER if off == 0 else "#A4A7B0")
        if off == 0:
            for q in pts[1:-1:3]:
                d.line([((q[0] - 9) * S, (q[1] - 7) * S), ((q[0] + 9) * S, (q[1] + 7) * S)], fill=rgb("#8E919B"), width=2 * S)
    for sx in (-1, 1):                                              # three pink gems a strap
        for y in (560, 700, 840):
            for r, c in ((38, "#8E9099"), (32, GEM), (20, GEM_LIGHT)):
                a = np.linspace(math.pi / 6, 2 * math.pi + math.pi / 6, 7)
                poly(d, np.stack([512 + sx * 214 + r * np.cos(a), y + r * np.sin(a)], 1), c)
    # sunglasses hooked on the rim, the waist chain hanging in a loop at the right
    for ex in (452, 566):
        oval(d, ex, 488, 52, 34, LENS, FRAME, 6)
    rope(d, spline([(503, 482), (509, 474), (515, 482)], False), 6, FRAME)
    for ln in ([(772, 492), (786, 600), (836, 660), (886, 600), (884, 486)], [(776, 492), (800, 570), (836, 606), (872, 560), (880, 486)]):
        pts = spline(ln, False, 20)
        rope(d, pts, 11, GOLD_DARK)
        for q in pts[::3]:
            oval(d, q[0], q[1], 5, 5, GOLD)


def save(img, name):
    big = img.resize((1024, 1024), Image.LANCZOS)
    big.save(OUT / f"{name}.png")
    if name == "purse-layout":
        big.resize((64, 64), Image.LANCZOS).save(OUT / f"{name}-64.png")


def main():
    img = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    contents(img)
    fur(img)
    outside(img)
    mind_flayer(img, *EMBLEM)
    save(img, "purse-layout")
    img = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    mind_flayer(img, 512, 496, 690)
    save(img, "purse-emblem")


main()
