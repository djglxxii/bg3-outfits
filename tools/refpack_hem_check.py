"""Check a shell's hem line for lobes and kinks, as each view shows it (reference-pack workflow, step 8).

  python tools/refpack_hem_check.py <line.json from refpack_overlay.py --overlay-line> [min_mm]

For the front and back views it takes each leg's hem from the inseam out to the side and lists every place
where the edge turns: a dip or a bump of at least min_mm (default 3) against its neighbours. Seen from the
back a cut-off's hem should only rise from the inseam to the side; seen from the front it rises to one high
point on the outer thigh. Any other turn is what the eye reads as a lobe or a kink. The side views are
checked the same way from the front of the thigh to the back. Prints PASS or the turns found.
"""
import json
import sys

import numpy as np

L = json.load(open(sys.argv[1]))
tol = (float(sys.argv[2]) if len(sys.argv) > 2 else 3.0) / 10
W, H, pxmm, mid = 2048, 2560, 1.3, 91.65
bad = 0
for view in ("front", "back", "left", "right"):
    pts = np.array([p for seg in L[view] for p in seg])
    x, z = (pts[:, 0] - W / 2) / pxmm, mid + (H / 2 - pts[:, 1]) / pxmm / 10
    halves = ((x > 2, "picture right"), (x < -2, "picture left")) if view in ("front", "back") else ((np.ones(len(x), bool), "near leg"),)
    for sel, name in halves:
        xs, zs = np.abs(x[sel]) if view in ("front", "back") else x[sel], z[sel]
        o = np.argsort(xs)
        xs, zs = xs[o], zs[o]
        grid = np.arange(xs.min(), xs.max(), 4.0)
        zg = np.array([zs[np.abs(xs - g) < 4].mean() if (np.abs(xs - g) < 4).any() else np.nan for g in grid])
        keep = ~np.isnan(zg)
        grid, zg = grid[keep], zg[keep]
        turns = []
        i0 = 0
        direction = 0
        for i in range(1, len(zg)):                               # turning points with at least tol of travel either side
            dz = zg[i] - zg[i0]
            if direction == 0 and abs(dz) >= tol:
                direction = np.sign(dz)
                i0 = i
            elif direction and (zg[i] - zg[i0]) * direction > 0:
                i0 = i
            elif direction and (zg[i0] - zg[i]) * direction >= tol:
                turns.append((round(float(grid[i0])), round(float(zg[i0]), 1), "high" if direction > 0 else "low"))
                direction = -direction
                i0 = i
        allowed = 0 if view == "back" else 1
        extra = turns if view == "back" else [t for t in turns if not (t[2] == "high")][:] + [t for t in turns if t[2] == "high"][1:]
        state = "PASS" if not extra else "TURNS"
        bad += len(extra)
        print(f"OUT {view:5s} {name:13s} {state}: hem {zg[0]:.1f} cm at {grid[0]:.0f} mm to {zg[-1]:.1f} at {grid[-1]:.0f} mm;"
              f" turning points (mm, cm): {turns}")
print("OUT hem check:", "PASS" if not bad else f"{bad} extra turn(s)")
