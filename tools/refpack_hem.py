"""The lower edge of a garment across a painted view, as height against x (reference-pack workflow, step 5).

  python tools/refpack_hem.py <painted.png> <pxmm> <mid_cm> <seed_z> <top_z> <x_lo> <x_hi> [step_mm]
      [--mirror] [--skip=cream] [--down] [--json=<out.json>]

For each column it starts at seed_z (a height on bare skin or background below the garment) and climbs until
it meets 6 mm of cloth: pixels that are neither background nor the grey mannequin. --skip=cream also passes
over cream pixels, so a pocket bag hanging below a denim hem is not taken for the hem. Columns whose seed is
already cloth are left out. With --down it descends from seed_z to top_z instead (a waist's top edge; top_z is
then the lowest height searched). Prints x (mm from the centre; --mirror flips the sign so a back view lines up
with the front) and the edge's height in cm. Colour runs (rips, stitching, pockets) don't disturb it, which
a "lowest blue pixel" trace did (handbook 2026-11-29).
"""
import json
import sys

import numpy as np
from PIL import Image

a = [v for v in sys.argv[1:] if not v.startswith("--")]
fl = dict(v[2:].split("=", 1) if "=" in v else (v[2:], "1") for v in sys.argv[1:] if v.startswith("--"))
path, pxmm, mid = a[0], float(a[1]), float(a[2])
seed, top, x0, x1 = (float(v) for v in a[3:7])
step = float(a[7]) if len(a) > 7 else 10
P = np.asarray(Image.open(path).convert("RGB")).astype(np.int16)
H, W = P.shape[:2]
mx, mn, mean = P.max(2), P.min(2), P.mean(2)
bg = (mn > 225) & (mx - mn < 25)
skin = (mx - mn < 22) & (mean > 95) & (mean < 225) & ~bg
cloth = ~bg & ~skin
if fl.get("skip") == "cream":
    cloth &= ~((mean > 150) & (P[..., 0] - P[..., 2] > 8))
Y = lambda z: int(round(H / 2 - (z - mid) * 10 * pxmm))
need = int(round(6 * pxmm))
out = []
for xm in np.arange(x0, x1 + 0.1, step):
    x = int(round(W / 2 + xm * pxmm))
    col = cloth[:, x - 2:x + 3].sum(1) >= 3
    y = Y(seed)
    if col[y - need:y + 1].any():
        continue
    if "down" in fl:                                           # --down: an upper edge, from bare skin above it
        if col[y:y + need + 1].any():
            continue
        while y < Y(top) and col[y:y + need].mean() < 0.8:
            y += 1
        ok = y < Y(top)
    else:
        while y > Y(top) and col[y - need:y].mean() < 0.8:
            y -= 1
        ok = y > Y(top)
    if ok:
        out.append((float(-xm if "mirror" in fl else xm), round(mid + (H / 2 - y) / pxmm / 10, 1)))
out.sort()
print("OUT " + " ".join(f"{x:.0f}:{z}" for x, z in out))
if "json" in fl:
    json.dump(out, open(fl["json"], "w"))
