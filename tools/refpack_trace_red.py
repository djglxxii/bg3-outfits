"""Trace a red-and-white outfit's edges in a reference pack's four views (reference-pack workflow, step 5; Kunoichi).

  python tools/refpack_trace_red.py <refpack out dir> <out.json> [--pxmm=1.3] [--mid=91.65]

Classes: red (saturated red cloth), white (trim and cords: bright, unsaturated, not connected to the background),
grey (the mannequin). Per view it reads, along listed columns (x mm from the picture's centre), the runs of red and
white between z 40 and 150 cm, and per height the outermost cloth on each side against the body's outline (the
stand-off). Heights in cm above the sole.
"""
import json
import sys

import numpy as np
from PIL import Image, ImageDraw

args = [a for a in sys.argv[1:] if not a.startswith("--")]
opt = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
D, OUT = args[0], args[1]
PX, MID = float(opt.get("pxmm", 1.3)), float(opt.get("mid", 91.65))


def classes(path):
    P = np.asarray(Image.open(path).convert("RGB")).astype(np.int16)
    r, g, b = P[..., 0], P[..., 1], P[..., 2]
    mx, mn = P.max(2), P.min(2)
    red = (r > 110) & (r - g > 60) & (r - b > 50)
    bright = (mn > 205) & (mx - mn < 30)
    m = Image.fromarray((bright * 255).astype(np.uint8))
    for xy in ((0, 0), (m.width - 1, 0), (0, m.height - 1), (m.width - 1, m.height - 1)):
        if m.getpixel(xy) == 255:
            ImageDraw.floodfill(m, xy, 128)
    bg = np.asarray(m) == 128
    white = bright & ~bg
    grey = ~bg & ~red & ~white & (mx - mn < 30)
    return red, white, grey, bg


def z_of(y, H):
    return round(MID - (y - H / 2) / PX / 10, 1)


def runs(col, H, lo=40, hi=150):
    y0, y1 = int(H / 2 - (hi - MID) * 10 * PX), int(H / 2 - (lo - MID) * 10 * PX)
    out, start = [], None
    for y in range(y0, y1):
        if col[y] and start is None:
            start = y
        if (not col[y] or y == y1 - 1) and start is not None:
            if y - start >= 3:
                out.append([z_of(start, H), z_of(y, H)])
            start = None
    return out


COLS = {"front": [-140, -100, -60, -25, 0, 25, 60, 100, 140], "back": [-140, -100, -60, -25, 0, 25, 60, 100, 140],
        "left": [-120, -80, -40, 0, 40, 80, 120], "right": [-120, -80, -40, 0, 40, 80, 120]}
res = {}
for view, cols in COLS.items():
    red, white, grey, bg = classes(f"{D}/{view}.png")
    H, W = red.shape
    v = {"columns": {}, "extent": []}
    for x in cols:
        c = int(W / 2 + x * PX)
        v["columns"][x] = {"red": runs(red[:, c], H), "white": runs(white[:, c], H)}
    cloth = red | white
    for z in range(150, 39, -2):
        y = int(H / 2 - (z - MID) * 10 * PX)
        row = ~bg[y]
        xs = np.where(cloth[y])[0]
        if len(xs):
            body = np.where(grey[y] | cloth[y])[0]
            v["extent"].append([z, round((xs.min() - W / 2) / PX), round((xs.max() - W / 2) / PX)])
    res[view] = v
json.dump(res, open(OUT, "w"), indent=1)
for view, v in res.items():
    print("OUT", view)
    for x, c in v["columns"].items():
        print(f"  x {x:+5d}  red {c['red']}  white {c['white']}")
