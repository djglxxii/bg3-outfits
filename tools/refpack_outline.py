"""A garment's outline per height, read off a reference pack's four views (docs/reference-pack-workflow.md).

For each height it takes the run of painted pixels through the body's centre column, after the white background has
been flood-filled from the corners (a white garment on white has unpainted pixels inside it; only the background
touches the corners). The front and back views give the half-widths to her right and left, the side views the front
and back extents. Plain Python (numpy, Pillow).

  python tools/refpack_outline.py <pack dir> <out.json> [--pxmm=1.3] [--mid=91.65] [--top=1.20] [--low=0.80]

Writes rows {z, front_half: [her right, her left], back_half: [...], y_front: [left view, right view], y_back: [...]}
in mm from the centre (y_back negative). The left view's front is the picture's left, the right view's the picture's
right. A zero means the run missed (no painted pixel at the centre column at that height). The arms are part of the
run where a hand touches the garment in the picture: read the hands' heights before trusting a row there.
"""
import json
import sys

import numpy as np
from PIL import Image, ImageDraw

args = [a for a in sys.argv[1:] if not a.startswith("--")]
opt = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
PACK, OUT = args[0].rstrip("/\\") + "/", args[1]
PX, MID = float(opt.get("pxmm", 1.3)), float(opt.get("mid", 91.65)) * 10
TOP, LOW = float(opt.get("top", 1.20)), float(opt.get("low", 0.80))


def load(path):
    a = np.asarray(Image.open(path).convert("RGB")).astype(int)
    painted = (a.min(2) < 236) | (a.max(2) - a.min(2) > 18)
    im = Image.fromarray(np.where(painted, 255, 0).astype(np.uint8)).copy()   # fromarray shares a read-only buffer
    for xy in ((0, 0), (im.width - 1, 0), (0, im.height - 1), (im.width - 1, im.height - 1)):
        ImageDraw.floodfill(im, xy, 128)
    return np.asarray(im) != 128


def run(mask, y, cx):
    r, out = mask[y], []
    for step in (-1, 1):
        x, gap, last = int(cx), 0, int(cx)
        while 0 < x < len(r) - 1 and gap < 5:
            x += step
            if r[x]:
                gap, last = 0, x
            else:
                gap += 1
        out.append(last)
    return out


views = {v: load(PACK + f"{v}.png") for v in ("front", "back", "left", "right")}
H, W = views["front"].shape
cx = W / 2
rows = []
for z in np.arange(TOP, LOW - 1e-6, -0.005):
    y = int(round(H / 2 - (z * 1000 - MID) * PX))
    fl, fr = run(views["front"], y, cx)
    bl, br = run(views["back"], y, cx)
    L, R = run(views["left"], y, cx), run(views["right"], y, cx)
    rows.append(dict(z=round(float(z), 3), front_half=[(cx - fl) / PX, (fr - cx) / PX], back_half=[(cx - bl) / PX, (br - cx) / PX],
                     y_front=[(cx - L[0]) / PX, (R[1] - cx) / PX], y_back=[-(L[1] - cx) / PX, -(cx - R[0]) / PX]))
    r = rows[-1]
    print(f"z {z:.3f}  front {sum(r['front_half'])/10:5.1f} cm  back {sum(r['back_half'])/10:5.1f}  "
          f"side front {r['y_front'][0]:4.0f}/{r['y_front'][1]:4.0f} back {r['y_back'][0]:5.0f}/{r['y_back'][1]:5.0f} mm")
with open(OUT, "w", encoding="utf-8") as f:
    json.dump({"pack": PACK, "pxmm": PX, "mid_mm": MID, "rows": rows}, f, indent=1)
print(f"OUT {OUT}: {len(rows)} rows")
