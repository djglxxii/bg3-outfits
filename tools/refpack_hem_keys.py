"""Turn the hem curve joined round a thigh (refpack_hem3d.py) into smooth keys a shell generator can read.

  python tools/refpack_hem_keys.py <hem-3d.json> <leg> <order> <out.json>

Order 0 (use this): keeps the ring points some view sees squarely, bridges the unseen stretch straight across
and smooths round the leg (14 degrees). Order n > 0 fits a mean plus n harmonics instead; it wobbles across
gaps. Prints the error against the trace and the curve's turning points: a closed hem has one high point and
one low point, and any more is a bump the eye reads as a kink or a lobe. Writes {"centre_mm", "coef", "by_angle": [[deg, cm]...], "front": [[|x| mm, cm]...], "back": [...]}.
**A generator must read by_angle** (angle about centre_mm: 0 front, 90 outer side, 180 back). The front and
back keys by |x| are kept for comparison only: near the outer side many angles share one |x|, so a generator
that blends a front and a back key there by direction drops the hem 4 cm within a few centimetres of arc. That
made the dip the user circled in the side view on 2026-11-29, and the kinks of the earlier sessions.
"""
import json
import sys

import numpy as np

src, leg, order, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
d = json.load(open(src))[leg]
A = np.deg2rad(np.array(d["deg"]))
z = np.array([np.nan if v is None else v for v in d["hem_cm"]])
xy = np.array(d["ring_xy_mm"])
wt = np.array(d.get("weight", np.ones(len(A))))
MIN_W = 0.45
ok = ~np.isnan(z) & (wt >= MIN_W)
if order > 0:
    M = lambda a: np.column_stack([np.ones_like(a)] + [f(k * a) for k in range(1, order + 1) for f in (np.cos, np.sin)])
    coef, *_ = np.linalg.lstsq(M(A[ok]), z[ok], rcond=None)
    fit = M(A) @ coef
else:
    # order 0: no harmonics. Keep only points some view sees squarely (weight MIN_W or more), bridge the unseen
    # stretch (the inner thigh, which every view sees edge-on) straight across, then smooth round the leg.
    # A harmonic fit put a 1 cm bump there from three edge-on readings, which showed as a lobe under each cheek
    # in the back view (the user, 2026-11-29).
    coef = np.zeros(1)
    deg_ = np.rad2deg(A)
    fit = np.interp(deg_, deg_[ok], z[ok], period=360.0)
    sig = 14.0 / (deg_[1] - deg_[0])
    k = np.exp(-0.5 * (np.arange(-int(3 * sig), int(3 * sig) + 1) / sig) ** 2)
    k /= k.sum()
    n = len(fit)
    fit = np.array([sum(w * fit[(i + o) % n] for o, w in zip(range(-int(3 * sig), int(3 * sig) + 1), k)) for i in range(n)])
if order == 0:
    # One high point, one low point: going down from the peak either way round, the hem never climbs again. Extra
    # bumps (0.7 cm at the bridged inner thigh, from noisy readings at the bridge's ends) are filled level.
    n = len(fit)
    pk = int(fit.argmax())
    r = np.roll(fit, -pk)                                   # r[0] is the peak
    cw = np.minimum.accumulate(r)                           # going one way round from the peak
    back = np.r_[r[0], r[:0:-1]]                            # the peak, then the other way round
    ccw = np.minimum.accumulate(back)
    ccw = np.r_[ccw[0], ccw[:0:-1]]
    uni = np.roll(np.maximum(cw, ccw), pk)
    sig = 6.0 / np.rad2deg(A[1] - A[0])
    span = int(3 * sig) + 1
    k = np.exp(-0.5 * (np.arange(-span, span + 1) / sig) ** 2)
    k /= k.sum()
    fit = np.array([sum(w * uni[(i + o) % n] for o, w in zip(range(-span, span + 1), k)) for i in range(n)])
if order == -1:
    # order -1: a DRAWN arc, not a traced one. The hem is two smooth sweeps between one high point and
    # one low point: height = low + (high - low) * ease(t), t running 0..1 from the low point to the high point each
    # way round, ease(t) = smoothstep(t ** a). Six numbers in all (the two angles, the two heights, a for each
    # way round), found by least squares against the squarely seen points. Nothing wavy can come out of it. The
    # user, 2026-11-29, after a traced-and-smoothed curve still read as straight pieces: "it's not a smooth arc ...
    # everything feels like its created from straight lines to some degree", with a single path drawn from the
    # side to the inseam.
    deg_ = np.rad2deg(A)
    best = None
    sm = lambda t: t * t * (3 - 2 * t)
    for pk in range(20, 71, 3):
        for tr in range(200, 301, 5):
            long_span, short_span = (tr - pk) % 360, (pk - tr) % 360
            for a1 in (0.6, 0.8, 1.0, 1.25, 1.6, 2.0):
                for a2 in (0.6, 0.8, 1.0, 1.25, 1.6, 2.0):
                    u = (deg_ - pk) % 360                          # 0 at the peak, going the long way to the low point
                    on_long = u <= long_span
                    t = np.where(on_long, 1 - u / long_span, (u - long_span) / short_span)
                    w = sm(np.clip(t, 0, 1) ** np.where(on_long, a1, a2))
                    G = np.column_stack([1 - w[ok], w[ok]])
                    (lo, hi), *_ = np.linalg.lstsq(G, z[ok], rcond=None)
                    r = float(((G @ np.array([lo, hi]) - z[ok]) ** 2).sum())
                    if best is None or r < best[0]:
                        best = (r, pk, tr, a1, a2, lo, hi, lo + (hi - lo) * w)
    _, pk, tr, a1, a2, lo, hi, fit = best
    print(f"OUT drawn arc: high {hi:.1f} cm at {pk} deg, low {lo:.1f} cm at {tr} deg, ease powers {a1} (round the back) and {a2} (round the front)")
plane = None
if order == -2:
    # order -2 (use this for a cut-off leg, a sleeve end, any tube cut across): the hem is where a flat cut meets the
    # tube. A pant leg is a tube round the thigh; cutting it off is one plane through that tube, so the edge is an
    # oval lying in a tilted plane: height = a + b * X + c * Y at the point (X, Y) of the ring, three numbers. Seen
    # from the front it is a straight slope with a slight arch, from the back the same slope with a slight sag, from
    # the side a straight diagonal: all one object. The user, 2026-11-29: "What are shorts? They are pant legs that
    # are cut off, so they are effectively circular and the legs goes through them ... You need to create the shorts
    # as 3D first and then adjust to fit our 3D model."
    coef = np.zeros(1)
    G = np.column_stack([np.ones(ok.sum()), xy[ok, 0], xy[ok, 1]])
    plane, *_ = np.linalg.lstsq(G, z[ok], rcond=None)
    fit = plane[0] + plane[1] * xy[:, 0] + plane[2] * xy[:, 1]
    print(f"OUT flat cut: {plane[0]:.1f} cm at the body's centre line, rising {plane[1] * 100:.1f} cm per 10 cm outward"
          f" and {plane[2] * 100:.1f} cm per 10 cm forward; tilt {np.degrees(np.arctan(np.hypot(plane[1], plane[2]) * 10)):.0f} degrees")
    plane = [float(v) for v in plane]
err = fit[ok] - z[ok]
gap =np.rad2deg(A[~ok])
print(f"OUT {leg}: {ok.sum()} of {len(A)} ring points seen squarely (weight >= {MIN_W}); unseen {gap.min():.0f}-{gap.max():.0f} deg bridged;"
      f" order {order}: rms {np.sqrt((err**2).mean()):.2f} cm, worst {np.abs(err).max():.2f} cm at {np.rad2deg(A[ok][np.abs(err).argmax()]):.0f} deg")
ext = [int(i) for i in range(len(fit)) if (fit[i] - fit[i - 1]) * (fit[(i + 1) % len(fit)] - fit[i]) < 0]
print("OUT turning points (deg: cm):", {float(np.rad2deg(A[i])): round(float(fit[i]), 1) for i in ext}, "- a closed hem has two: one high, one low")
deg = np.rad2deg(A)
outer = int(np.argmax(np.abs(xy[:, 0])))
print(f"OUT front centre {fit[0]:.1f}  peak {fit.max():.1f} at {deg[fit.argmax()]:.0f} deg  outer side {fit[outer]:.1f} (|x| {abs(xy[outer,0]):.0f} mm)"
      f"  back {fit[len(A)//2]:.1f}  lowest {fit.min():.1f} at {deg[fit.argmin()]:.0f} deg")
ax = np.abs(xy[:, 0])
front = xy[:, 1] >= xy[outer, 1]
keys = {}
for name, sel in (("front", front), ("back", ~front)):
    xs = np.r_[ax[sel], ax[outer]]
    zs = np.r_[fit[sel], fit[outer]]
    grid = np.arange(5, ax[outer] + 0.1, 10)
    order_ = np.argsort(xs)
    # one height per |x|: the half ring is single-valued in |x| between the inner thigh and the outer side
    keys[name] = [[float(g), round(float(np.interp(g, xs[order_], zs[order_])), 2)] for g in grid] + [[round(float(ax[outer]), 1), round(float(fit[outer]), 2)]]
json.dump({"leg": leg, "order": order, "plane_cm_per_mm": plane, "centre_mm": d["centre_mm"], "coef": [float(v) for v in coef], "by_angle": [[float(a), round(float(v), 2)] for a, v in zip(deg, fit)], **keys}, open(out, "w"), indent=1)
print("OUT front keys", keys["front"])
print("OUT back keys ", keys["back"])
