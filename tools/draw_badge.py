"""The maker's badge, for any outfit with room for it, as masks: white is burned, stamped or printed into the part.

  python tools/draw_badge.py            -> shared/badge/badge-natural20.png and badge-d20.png

How to use them: shared/badge/README.md. The design is the user's pick of six on 2026-11-24 ("5 natural 20"), made for the Y2K jeans: a
d20, the maker's name, LIMITED EDITION, NATURAL 20 FIT. Drawn as it is read. Lettered in Inter Black (SIL Open Font License
1.1), the copy that comes with the portable Blender; only the drawn letters ship. Lengths are mm from the badge's middle, x to the
right as read and y up, on the badge it was drawn for: a leather patch of 57 x 23.5 mm with a row of stitching 2.3 mm in.
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "shared/badge"
W, H = 57.0, 23.5                        # mm
PX = 40                                  # pixels per mm in the files (the jeans' badge has 11 texels per mm)
SS = 2                                   # drawn larger, then averaged down
K = PX * SS
FONT = sorted((ROOT / "tools/external").glob("blender-*/*/datafiles/fonts/Inter.woff2"))[-1]
BLACK = 900

canvas = Image.new("L", (round(W * K), round(H * K)), 0)
draw = ImageDraw.Draw(canvas)


def at(x, y):
    return (x + W / 2) * K, (H / 2 - y) * K


def text(s, x0, x1, base, cap, track=0.0):
    """s from x0 to x1 (mm), its capitals `cap` mm tall on the baseline `base`; track: extra space between letters, in caps."""
    f = ImageFont.truetype(str(FONT), 600)
    f.set_variation_by_axes([32, BLACK])
    top, bottom = f.getbbox("H", anchor="ls")[1], 0
    caps = bottom - top
    x, big = 100.0, Image.new("L", (int(f.getlength(s) + len(s) * abs(track) * caps + 400), 1800), 0)
    d = ImageDraw.Draw(big)
    for ch in s:
        d.text((x, 1000), ch, font=f, fill=255, anchor="ls")
        x += f.getlength(ch) + track * caps
    l, t, r, b = big.getbbox()
    crop = big.crop((l, t, r, b))
    ky = cap * K / caps
    size = (round((x1 - x0) * K), max(1, round((b - t) * ky)))
    px, py = at(x0, base)
    crop = crop.resize(size, Image.LANCZOS)
    canvas.paste(255, (round(px), round(py - (1000 - t) * ky)), crop)
    return (r - l) / caps * cap                                      # its own width at this cap height


def line(a, b, w):
    draw.line([at(*a), at(*b)], fill=255, width=round(w * K))
    for p in (a, b):
        x, y = at(*p)
        draw.ellipse([x - w * K / 2, y - w * K / 2, x + w * K / 2, y + w * K / 2], fill=255)


def d20(cx, cy, r, w):
    """A d20 seen on a face: the outline, the front face and the edges from it to the outline."""
    ring = [(cx + r * math.sin(math.radians(60 * i)), cy + r * math.cos(math.radians(60 * i))) for i in range(6)]       # top, clockwise
    face = [(cx + 0.64 * r * math.sin(math.radians(a)), cy + 0.64 * r * math.cos(math.radians(a))) for a in (0, 120, 240)]
    for i in range(6):
        line(ring[i], ring[(i + 1) % 6], w * 1.15)
    for i in range(3):
        line(face[i], face[(i + 1) % 3], w)
    for i, k in ((0, 0), (1, 0), (1, 1), (2, 1), (3, 1), (3, 2), (4, 2), (5, 2), (5, 0)):
        line(ring[i], face[k], w * 0.85)


def save(name):
    OUT.mkdir(parents=True, exist_ok=True)
    img = canvas.resize((round(canvas.width / SS), round(canvas.height / SS)), Image.BOX)
    img.save(OUT / name)
    print(OUT / name, img.size)


def start(w, h):
    global W, H, canvas, draw
    W, H = w, h
    canvas = Image.new("L", (round(W * K), round(H * K)), 0)
    draw = ImageDraw.Draw(canvas)


d20(-16.4, 0.15, 7.3, 0.44)
widths = {"20": text("20", -18.15, -14.65, -1.75, 2.45)}
widths["djgLXXII"] = text("djgLXXII", -7.3, 23.4, 2.05, 4.75, 0.06)
widths["LIMITED EDITION"] = text("LIMITED EDITION", -7.3, 23.4, -2.95, 2.25, 0.10)
widths["NATURAL 20 FIT"] = text("NATURAL 20 FIT", -3.4, 19.5, -6.6, 1.75, 0.16)
print({k: round(v, 1) for k, v in widths.items()})                   # each line's own width at its height: no letters squeezed
save("badge-natural20.png")
start(18.0, 18.0)                                                    # the die alone, for a place too small for the words
d20(0.0, 0.0, 7.3, 0.44)
text("20", -1.75, 1.75, -1.9, 2.45)
save("badge-d20.png")
