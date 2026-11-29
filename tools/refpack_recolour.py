"""Recolour one cloth to another inside boxes of a painted view, keeping its shading (reference-pack step 5).

  python tools/refpack_recolour.py <in.png> <out.png> <boxes.json> <sample box x0,y0,x1,y1 of the target cloth> [shade]

For a fault that is only a colour (the wrong cloth showing through an opening): inside each box, pixels of a
warm tan (r - b over 40, r over 140) take the target cloth's median colour, scaled by their own lightness
against the tan's median and by shade (default 0.9, a little darker: it lies under the cloth above it). Every
other pixel of the picture stays byte for byte. A masked model edit repainted the whole garment instead
(handbook 2026-11-29).
"""
import json
import sys

import numpy as np
from PIL import Image, ImageFilter

src, out, boxes = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3]))
sx0, sy0, sx1, sy1 = (int(v) for v in sys.argv[4].split(","))
shade = float(sys.argv[5]) if len(sys.argv) > 5 else 0.9
im = Image.open(src).convert("RGB")
a = np.asarray(im).astype(np.float32)
target = np.median(a[sy0:sy1, sx0:sx1].reshape(-1, 3), axis=0)
sel = np.zeros(a.shape[:2], bool)
for x0, y0, x1, y1 in boxes:
    r, b = a[y0:y1, x0:x1, 0], a[y0:y1, x0:x1, 2]
    sel[y0:y1, x0:x1] = (r - b > 40) & (r > 140)
lum = a.mean(2)
ref = np.median(lum[sel])
new = np.clip(target[None, :] * (lum[sel] / ref)[:, None] * shade, 0, 255)
soft = np.asarray(Image.fromarray((sel * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32) / 255
res = a.copy()
res[sel] = new
near = (soft > 0.02) & ~sel                                   # blend the fringe of each patch, nothing further
tint = target[None, :] * (lum[near] / ref)[:, None] * shade
warm = ((a[near, 0] - a[near, 2]) > 25)[:, None]
res[near] = np.where(warm, a[near] * (1 - soft[near][:, None]) + np.clip(tint, 0, 255) * soft[near][:, None], a[near])
Image.fromarray(res.round().astype(np.uint8)).save(out)
changed = np.abs(res - a).max(2) > 0.5
print(f"OUT {out}: {int(sel.sum())} px recoloured to {target.round().tolist()} x {shade}; {int(changed.sum())} px changed in all,"
      f" all inside the boxes: {bool(all(any(x0 <= x < x1 and y0 <= y < y1 for x0, y0, x1, y1 in boxes) for y, x in zip(*np.where(changed))))}")
