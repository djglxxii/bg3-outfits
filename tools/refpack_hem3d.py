"""Join a hem traced in four views into one curve round each leg, and test the join (reference-pack steps 5-7).

  python tools/refpack_hem3d.py <pack dir> <body.npz> <ring_z_cm> <standoff_mm> <out.json> <chart.png>

Reads hem-front.json, hem-back.json (x already mirrored to the front's sign), hem-left.json, hem-right.json
from refpack_hem.py. Cuts the body at ring_z to get each thigh's outline, pushes it out by the stand-off, and
for each point of that ring reads the hem height from every view that sees it: the front and back by the
point's x, a side view by its depth (left picture x = -Y, right picture x = +Y). Each view is weighted by how
squarely it faces the surface there, squared. Reports where two views that both see a point well (weight over
0.35 each) disagree, the blended curve, and its sharpest bend after a 3 cm smoothing (fringe is noise).
Angle 0 is the front of the thigh, 90 the outer side, 180 the back, 270 the inner thigh.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

pack, npz, ring_z, off = Path(sys.argv[1]), sys.argv[2], float(sys.argv[3]) / 100, float(sys.argv[4]) / 1000
d = np.load(npz)
V, T = d["v"], d["t"]
tr = {k: np.array(json.load(open(pack / f"hem-{k}.json"))) for k in ("front", "back", "left", "right")}


def ring(sign):
    pts = []
    for a, b in ((0, 1), (1, 2), (2, 0)):
        p, q = V[T[:, a]], V[T[:, b]]
        hit = (p[:, 2] - ring_z) * (q[:, 2] - ring_z) < 0
        t = (ring_z - p[hit, 2]) / (q[hit, 2] - p[hit, 2])
        pts.append(p[hit, :2] + t[:, None] * (q[hit, :2] - p[hit, :2]))
    pts = np.vstack(pts)
    pts = pts[(pts[:, 0] * sign > 0.005) & (np.abs(pts[:, 0]) < 0.24)]       # one leg, not the hand
    c = pts.mean(0)
    ang = np.arctan2((pts[:, 0] - c[0]) * sign, pts[:, 1] - c[1])            # 0 front, 90 deg outer
    order = np.argsort(ang)
    pts, ang = pts[order], ang[order]
    A = np.deg2rad(np.arange(0, 360, 3))
    A2 = np.where(A > np.pi, A - 2 * np.pi, A)
    R = np.interp(A2, ang, np.hypot(*(pts - c).T), period=2 * np.pi)
    P = c + np.c_[np.sin(A) * sign, np.cos(A)] * R[:, None]
    tan = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    n = np.c_[tan[:, 1], -tan[:, 0]]
    n /= np.linalg.norm(n, axis=1)[:, None]
    n *= np.sign((n * (P - c)).sum(1))[:, None]
    return np.rad2deg(A), P + n * off, n, c


def read(view, xs_mm):
    t = tr[view]
    if len(t) < 4:
        return np.full(len(xs_mm), np.nan)
    z = np.interp(xs_mm, t[:, 0], t[:, 1], left=np.nan, right=np.nan)
    near = np.abs(xs_mm[:, None] - t[None, :, 0]).min(1) < 12                # no reading far from a traced column
    return np.where(near, z, np.nan)


res, charts = {}, []
for sign, leg, side in ((1, "her_left", "left"), (-1, "her_right", "right")):
    A, P, n, centre = ring(sign)
    views = {"front": (read("front", P[:, 0] * 1000), np.clip(n[:, 1], 0, 1)),
             "back": (read("back", P[:, 0] * 1000), np.clip(-n[:, 1], 0, 1)),
             "side": (read(side, P[:, 1] * 1000 * (-1 if side == "left" else 1)), np.clip(n[:, 0] * sign, 0, 1))}
    zsum, wsum, worst = np.zeros(len(A)), np.zeros(len(A)), []
    for k, (z, w) in views.items():
        ok = ~np.isnan(z)
        zsum[ok] += z[ok] * w[ok] ** 2
        wsum[ok] += w[ok] ** 2
    names = list(views)
    for i in range(3):
        for j in range(i + 1, 3):
            (za, wa), (zb, wb) = views[names[i]], views[names[j]]
            both = (wa > 0.35) & (wb > 0.35) & ~np.isnan(za) & ~np.isnan(zb)
            if both.any():
                dz = za[both] - zb[both]
                k = int(np.argmax(np.abs(dz)))
                worst.append({"views": f"{names[i]}-{names[j]}", "points": int(both.sum()), "mean_cm": round(float(dz.mean()), 1),
                              "worst_cm": round(float(dz[k]), 1), "at_deg": float(A[both][k])})
    seen = wsum > 0.05
    blend = np.where(seen, zsum / np.maximum(wsum, 1e-9), np.nan)
    seg = np.linalg.norm(np.roll(P, -1, 0) - P, axis=1) * 1000               # mm between ring points
    # smooth over about 3 cm of arc, across seen points only
    sm = blend.copy()
    idx = np.where(seen)[0]
    win = max(1, int(round(15 / seg.mean())))
    for i in idx:
        nb = [(i + o) % len(A) for o in range(-win, win + 1)]
        vals = blend[nb]
        sm[i] = np.nanmean(vals)
    slope = (np.roll(sm, -1) - sm) / (seg / 10)                               # cm per cm of arc
    bend = np.abs(np.roll(slope, -1) - slope)
    kb = int(np.nanargmax(np.where(seen & np.roll(seen, -1) & np.roll(seen, -2), bend, np.nan)))
    res[leg] = {"centre_mm": (centre * 1000).round(1).tolist(), "weight": np.sqrt(wsum).round(3).tolist(), "deg": A.tolist(), "ring_xy_mm": (P * 1000).round(1).tolist(), "hem_cm": [None if np.isnan(v) else round(float(v), 2) for v in sm],
                "disagreements": worst, "steepest_slope_cm_per_cm": round(float(np.nanmax(np.abs(slope))), 2),
                "sharpest_bend": {"slope_change": round(float(bend[kb]), 2), "at_deg": float(A[kb])}}
    print("OUT", leg, "disagreements", json.dumps(worst))
    print("OUT", leg, "blend at 0/45/90/135/180/270 deg:", [None if np.isnan(sm[i]) else round(float(sm[i]), 1) for i in (0, 15, 30, 45, 60, 90)],
          "steepest slope", res[leg]["steepest_slope_cm_per_cm"], "sharpest bend", res[leg]["sharpest_bend"])
    charts.append((leg, A, views, sm))
json.dump(res, open(sys.argv[5], "w"))

Wc, Hc, pad = 1500, 620, 90
im = Image.new("RGB", (Wc, Hc * 2), "white")
dr = ImageDraw.Draw(im)
f = ImageFont.truetype("arial.ttf", 22)
zlo, zhi = 86.0, 106.0
col = {"front": (40, 110, 220), "back": (220, 120, 30), "side": (40, 160, 70)}
for r, (leg, A, views, sm) in enumerate(charts):
    oy = r * Hc
    X = lambda a: pad + a / 360 * (Wc - 2 * pad)
    Yc = lambda z: oy + Hc - 70 - (z - zlo) / (zhi - zlo) * (Hc - 140)
    for z in range(int(zlo), int(zhi) + 1, 2):
        dr.line([(pad, Yc(z)), (Wc - pad, Yc(z))], fill=(225, 225, 225))
        dr.text((pad - 60, Yc(z) - 12), f"{z}", fill="black", font=f)
    for a, t in ((0, "front"), (90, "outer side"), (180, "back"), (270, "inner thigh")):
        dr.line([(X(a), Yc(zlo)), (X(a), Yc(zhi))], fill=(200, 200, 200))
        dr.text((X(a) + 6, oy + Hc - 62), t, fill="black", font=f)
    for k, (z, w) in views.items():
        for a, zz, ww in zip(A, z, w):
            if not np.isnan(zz) and ww > 0.2:
                rr = 2 + 4 * ww
                dr.ellipse([X(a) - rr, Yc(zz) - rr, X(a) + rr, Yc(zz) + rr], fill=col[k])
    pts = [(X(a), Yc(z)) for a, z in zip(A, sm) if not np.isnan(z)]
    for p, q in zip(pts, pts[1:]):
        if q[0] - p[0] < 20:
            dr.line([p, q], fill=(0, 0, 0), width=4)
    dr.text((pad, oy + 14), f"{leg.replace('_', ' ')} leg: shorts hem height (cm) round the thigh. Dots: front (blue), side (green), back (orange), bigger = seen more squarely. Black: joined curve.", fill="black", font=f)
im.save(sys.argv[6])
