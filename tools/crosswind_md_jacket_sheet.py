"""The MD jacket's pattern sheet as a PNG: each piece's outline at 1 px per mm, every seam's two edges in one colour
with its number and both lengths, unsewn edges grey, a 100 mm bar. Reads reference/game/crosswind/md-jacket/
outlines.json and seams.json (tools/crosswind_md_jacket_prep.py).

  python tools/crosswind_md_jacket_sheet.py projects/crosswind-clothes/pattern/sheet.png
"""
import colorsys
import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "reference/game/crosswind/md-jacket"
O = json.loads((D / "outlines.json").read_text())
S = json.loads((D / "seams.json").read_text())
ROWS = [["back", "front_l", "front_r"], ["sleeve_l", "sleeve_r", "cuff_l", "cuff_r"], ["collar", "hem_band"]]
GAP, M = 50, 40


def run(o, c1, c2):
    pts, cn = o["points"], o["corners"]
    ci = [i for i, p in enumerate(pts) if p[2] == 0]
    for i in range(len(cn)):
        if {cn[i], cn[(i + 1) % len(cn)]} == {c1, c2} and (cn[i], cn[(i + 1) % len(cn)]) in ((c1, c2), (c2, c1)):
            a, b = ci[i], ci[(i + 1) % len(ci)]
            idx = list(range(a, b + 1)) if b > a else list(range(a, len(pts))) + list(range(0, b + 1))
            return [pts[k][:2] for k in idx]


def length(p):
    return sum(math.dist(a, b) for a, b in zip(p, p[1:]))


LO = {n: (min(p[0] for p in o["points"]), min(p[1] for p in o["points"])) for n, o in O.items()}
size = {n: (max(p[0] for p in o["points"]) - LO[n][0], max(p[1] for p in o["points"]) - LO[n][1]) for n, o in O.items()}
W = int(max(sum(size[n][0] for n in r) + GAP * (len(r) - 1) for r in ROWS) + 2 * M)
H = int(sum(max(size[n][1] for n in r) for r in ROWS) + GAP * len(ROWS) + 2 * M + 60)
im = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(im)
org, y = {}, M + 40
for r in ROWS:
    x, h = M, max(size[n][1] for n in r)
    for n in r:
        org[n] = (x, y + h)
        x += size[n][0] + GAP
    y += h + GAP
tf = lambda n, p: (org[n][0] + p[0] - LO[n][0], org[n][1] - p[1] + LO[n][1])
for n, o in O.items():
    pts = [tf(n, p) for p in o["points"]]
    d.polygon(pts, fill=(246, 246, 246), outline=(170, 170, 170))
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    d.text((cx - 25, cy - 6), n, fill="black")
seen = set()
for k, (a, c1, c2, b, d1, d2) in enumerate(S):
    col = tuple(int(255 * v) for v in colorsys.hsv_to_rgb((k * .161) % 1, .85, .8))
    for n, x1, x2 in ((a, c1, c2), (b, d1, d2)):
        r_ = run(O[n], x1, x2)
        d.line([tf(n, p) for p in r_], fill=col, width=4)
        m = r_[len(r_) // 2]
        q = tf(n, m)
        d.text((q[0] + 4, q[1] - 12), f"{k + 1}: {length(r_):.0f}", fill=col)
d.text((M, 12), "Crosswind jacket: Larian's coat pattern taken off at Crosswind's hem and cuff lines, leather collar, hem band and cuffs. "
       "Seams numbered, each edge's length in mm; grey edges are unsewn.", fill="black")
d.line([(W - M - 100, 30), (W - M, 30)], fill="black", width=3)
d.text((W - M - 70, 34), "100 mm", fill="black")
im.save(sys.argv[1])
print(sys.argv[1], im.size)
