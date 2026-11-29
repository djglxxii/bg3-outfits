"""Trace garment edges in a painted view to centimetres on the body (reference-pack workflow, step 5).

  python tools/refpack_trace.py <painted.png> <body.png> <pxmm> <mid_cm> <config.json> <out.json> [overlay.png]

The config lists pieces: {"name", "colour": blue|dark|cream|any|notskin, "z": [lo, hi] cm, "x": [lo, hi] mm,
"cols": [x mm, ...]}. For each piece the script takes the pixels of that colour class inside the window and
reports, per listed column, the top and bottom of the longest run (cm above the sole), plus the piece's
outermost x on each side with the body's own outline at that height (the stand-off, in mm). x is mm from the
picture's centre, negative = the picture's left (her right in a front view).
"""
import json
import sys

import numpy as np
from PIL import Image, ImageDraw

painted, body, pxmm, mid, cfg, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), sys.argv[5], sys.argv[6]
P = np.asarray(Image.open(painted).convert("RGB")).astype(np.int16)
Bd = np.asarray(Image.open(body).convert("RGB")).astype(np.int16)
H, W = P.shape[:2]
r, g, b = P[..., 0], P[..., 1], P[..., 2]
mx, mn, mean = P.max(2), P.min(2), P.mean(2)
bg = (mn > 225) & (mx - mn < 25)
skin = (mx - mn < 22) & (mean > 95) & (mean < 225) & ~bg
CL = {"blue": (b - r > 18) & ~bg, "dark": (mean < 85), "cream": (mean > 150) & (r - b > 8) & ~bg,
      "any": ~bg, "notskin": ~bg & ~skin}
body_mask = Bd.min(2) < 225
X = lambda x_mm: int(round(W / 2 + x_mm * pxmm))
Y = lambda z_cm: int(round(H / 2 - (z_cm - mid) * 10 * pxmm))
Z = lambda y: mid + (H / 2 - y) / pxmm / 10
MM = lambda x: (x - W / 2) / pxmm


def longest(col):
    ys = np.where(col)[0]
    if not len(ys):
        return None
    cuts = np.where(np.diff(ys) > 3)[0]
    s = np.r_[ys[0], ys[cuts + 1]]
    e = np.r_[ys[cuts], ys[-1]]
    i = int(np.argmax(e - s))
    return int(s[i]), int(e[i])


res = {}
im = Image.fromarray(P.astype(np.uint8))
dr = ImageDraw.Draw(im)
for pc in json.load(open(cfg, encoding="utf-8")):
    m = CL[pc["colour"]]
    y0, y1 = Y(pc["z"][1]), Y(pc["z"][0])
    x0, x1 = X(pc["x"][0]), X(pc["x"][1])
    win = np.zeros_like(m)
    win[y0:y1, x0:x1] = m[y0:y1, x0:x1]
    entry = {"cols": {}}
    for xm in pc.get("cols", []):
        x = X(xm)
        band = win[:, x - 2:x + 3].sum(1) >= 3
        run = longest(band)
        if run:
            entry["cols"][str(xm)] = {"top_cm": round(Z(run[0]), 1), "bottom_cm": round(Z(run[1]), 1)}
            dr.line([(x - 12, run[0]), (x + 12, run[0])], fill=(255, 0, 0), width=3)
            dr.line([(x - 12, run[1]), (x + 12, run[1])], fill=(0, 200, 0), width=3)
    rows = np.where(win.sum(1) > 4 * pxmm)[0]
    if len(rows):
        entry["top_cm"], entry["bottom_cm"] = round(Z(rows.min()), 1), round(Z(rows.max()), 1)
        side = []
        for z in pc.get("side_z", []):
            y = Y(z)
            xs = np.where(win[y])[0]
            bx = np.where(body_mask[y, x0:x1])[0] + x0
            if len(xs) and len(bx):
                side.append({"z_cm": z, "piece_x_mm": [round(MM(xs.min())), round(MM(xs.max()))],
                             "body_x_mm": [round(MM(bx.min())), round(MM(bx.max()))],
                             "standoff_mm": [round(MM(bx.min()) - MM(xs.min())), round(MM(xs.max()) - MM(bx.max()))]})
        if side:
            entry["side"] = side
    res[pc["name"]] = entry
    print("OUT", pc["name"], json.dumps(entry))
json.dump(res, open(out, "w", encoding="utf-8"), indent=1)
if len(sys.argv) > 7:
    im.save(sys.argv[7])
