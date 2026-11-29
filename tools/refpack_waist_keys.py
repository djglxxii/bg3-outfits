"""Waist keys for a shell generator from the pack's front and back traces (refpack_hem.py --down).

  python tools/refpack_waist_keys.py <waist-front.json> <waist-back.json> <max |x| mm> <out.json>

Averages the two sides, fits an even curve (1, x^2, x^4) to each view inside max |x| (beyond it the trace runs
off the body's outline), and ends both on one height at the side (their mean at max |x|, eased in over the
last 30 mm), so front and back meet. Heights in cm above the sole.
"""
import json
import sys

import numpy as np

lim, out = float(sys.argv[3]), sys.argv[4]


def basis(x):
    x = np.asarray(x, float)
    return np.column_stack([np.ones_like(x), (x / 100) ** 2, (x / 100) ** 4])


coefs = {}
for name, path in (("front", sys.argv[1]), ("back", sys.argv[2])):
    t = np.array(json.load(open(path)))
    t = t[np.abs(t[:, 0]) <= lim]
    c, *_ = np.linalg.lstsq(basis(np.abs(t[:, 0])), t[:, 1], rcond=None)
    err = basis(np.abs(t[:, 0])) @ c - t[:, 1]
    coefs[name] = c
    print(f"OUT {name}: {len(t)} columns, fit rms {np.sqrt((err ** 2).mean()):.2f} cm, worst {np.abs(err).max():.2f};"
          f" centre {c[0]:.1f}, at {lim:.0f} mm {(basis([lim]) @ c)[0]:.1f}")
side = float(((basis([lim]) @ coefs["front"])[0] + (basis([lim]) @ coefs["back"])[0]) / 2)
xs = np.r_[np.arange(0, lim, 10), lim, lim + 15]
keys = {}
for name, c in coefs.items():
    z = basis(np.minimum(xs, lim)) @ c
    w = np.clip((xs - (lim - 30)) / 30, 0, 1) ** 2
    keys[name] = [[float(x), round(float(v * (1 - k) + side * k), 2)] for x, v, k in zip(xs, z, w)]
json.dump({"side_cm": round(side, 2), **keys}, open(out, "w"), indent=1)
print("OUT side", round(side, 2), "front", keys["front"][0], keys["front"][-1], "back", keys["back"][0], keys["back"][-1])
