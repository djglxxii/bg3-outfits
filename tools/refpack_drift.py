"""Body drift of a painted view against the bare-body render it was painted on (reference-pack workflow, step 2).

  python tools/refpack_drift.py <body.png> <painted.png> <pxmm> <mid_cm> [z_cm,z_cm,...]

At each height it lists the runs of non-background pixels along the row in both pictures, as x in mm from the
picture's centre (negative = picture's left), and prints the edge differences. Read it at heights where skin
shows; clothed rows show the garment's stand-off instead. Also prints the crown, the sole and the hand tips.
"""
import sys

import numpy as np
from PIL import Image

body, painted, pxmm, mid = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
zs = [float(v) for v in sys.argv[5].split(",")] if len(sys.argv) > 5 else [150, 128, 118, 112, 70, 62, 55]


def mask(path):
    a = np.asarray(Image.open(path).convert("RGB")).astype(np.int16)
    return (a.min(2) < 225) | (a.max(2) - a.min(2) > 25)


def runs(row, gap):
    xs = np.where(row)[0]
    if not len(xs):
        return []
    cuts = np.where(np.diff(xs) > gap)[0]
    starts = np.r_[xs[0], xs[cuts + 1]]
    ends = np.r_[xs[cuts], xs[-1]]
    return [(s, e) for s, e in zip(starts, ends) if e - s > 3 * pxmm]


A, B = mask(body), mask(painted)
H, W = A.shape
mm = lambda x: (x - W / 2) / pxmm
zcm = lambda y: mid + (H / 2 - y) / pxmm / 10
for name, M in (("body", A), ("painted", B)):
    rows = np.where(M.sum(1) > 3)[0]
    cols = np.where(M.sum(0) > 3)[0]
    print(f"OUT {name:8s} top {zcm(rows.min()):6.1f} cm  bottom {zcm(rows.max()):6.1f} cm  x {mm(cols.min()):7.0f}..{mm(cols.max()):6.0f} mm"
          f"  hand tips z {zcm(np.where(M[:, cols.min() + 2])[0].mean()):.1f} / {zcm(np.where(M[:, cols.max() - 2])[0].mean()):.1f} cm")
for z in zs:
    y = int(round(H / 2 - (z - mid) * 10 * pxmm))
    ra, rb = runs(A[y], 4 * pxmm), runs(B[y], 4 * pxmm)
    fa = " ".join(f"[{mm(s):6.0f},{mm(e):6.0f}]" for s, e in ra)
    fb = " ".join(f"[{mm(s):6.0f},{mm(e):6.0f}]" for s, e in rb)
    d = ""
    if len(ra) == len(rb):
        d = "  diff mm " + " ".join(f"({mm(sb) - mm(sa):+.0f},{mm(eb) - mm(ea):+.0f})" for (sa, ea), (sb, eb) in zip(ra, rb))
    print(f"OUT z {z:5.1f}  body {fa}\n             paint {fb}{d}")
