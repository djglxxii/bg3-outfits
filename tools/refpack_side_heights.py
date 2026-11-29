"""Heights at which garments meet the body's outline in a painted view, to compare views (reference-pack step 5).

  python tools/refpack_side_heights.py <painted.png> <pxmm> <mid_cm> [--mirror]

Prints, for the picture's left and right halves: the crop top's hem (lowest non-skin row above the waist at
the torso), belt top and bottom (dark, at the hip outline), the denim's lowest row at the outer outline, the
cream thigh pieces' top and bottom, and the boot top. Heights in cm above the sole. With --mirror the halves
are named for a back view, so "her right" is the same leg in both.
"""
import sys

import numpy as np
from PIL import Image

path, pxmm, mid = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
mirror = "--mirror" in sys.argv
P = np.asarray(Image.open(path).convert("RGB")).astype(np.int16)
H, W = P.shape[:2]
r, b = P[..., 0], P[..., 2]
mx, mn, mean = P.max(2), P.min(2), P.mean(2)
bg = (mn > 225) & (mx - mn < 25)
skin = (mx - mn < 22) & (mean > 95) & (mean < 225) & ~bg
blue, dark, cream, cloth = (b - r > 18) & ~bg, mean < 85, (mean > 150) & (r - b > 8) & ~bg, ~bg & ~skin
X = lambda x: int(round(W / 2 + x * pxmm))
Y = lambda z: int(round(H / 2 - (z - mid) * 10 * pxmm))
Z = lambda y: round(mid + (H / 2 - y) / pxmm / 10, 1)


def span(mask, z0, z1, x0, x1, need):
    win = mask[Y(z1):Y(z0), X(x0):X(x1)]
    rows = np.where(win.sum(1) >= need * pxmm)[0]
    return (Z(rows.min() + Y(z1)), Z(rows.max() + Y(z1))) if len(rows) else (None, None)


for sgn, pic in ((-1, "picture left"), (1, "picture right")):
    her = ("left" if sgn < 0 else "right") if mirror else ("right" if sgn < 0 else "left")
    lo, hi = sorted((sgn * 60, sgn * 110))
    olo, ohi = sorted((sgn * 150, sgn * 230))
    tlo, thi = sorted((sgn * 20, sgn * 210))
    blo, bhi = sorted((sgn * 30, sgn * 200))
    print(f"OUT her {her:5s} ({pic}): top hem {span(cloth, 116, 135, lo, hi, 30)[1]}"
          f"  belt {span(dark, 100, 118, olo, ohi, 8)}  denim side hem {span(blue, 84, 112, olo, ohi, 6)[1]}"
          f"  denim lowest {span(blue, 80, 112, tlo, thi, 6)[1]}  thigh cream {span(cream, 56, 86, tlo, thi, 20)}"
          f"  boot top {span(dark, 25, 50, blo, bhi, 40)[0]}")
