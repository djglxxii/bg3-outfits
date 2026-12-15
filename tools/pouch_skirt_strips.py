"""The unpleated skirt for the MD machinist, from the tailor's pattern 3 (build sheet version 3).

  python tools/pouch_skirt_strips.py [--json out.json]

One strip per pleat face (22 pleats and the pocket back's face): from the stitch-down line L' (or L) to the fold
edge C, in the pleat unit's own frame (hem centre at 0,0; y up; cm), scaled across to the tailor's inside girth.
Prints each strip's outline and edge lengths, the seam list, and where the band's side seams fall on the strip tops.
"""
import json, math, sys
import numpy as np

# pattern 3, "Pleat units": t (half-width at top), len
UNIT = {}
for ks, t, ln in [((1, 2, 3, 20, 21, 22, 23), 1.635, 24.5), ((4,), 1.72, 24.4), ((5, 18), 1.885, 24.4),
                  ((6,), 1.935, 24.4), ((7,), 2.44, 24.3), ((8,), 1.995, 24.3), ((9,), 1.60, 24.2),
                  ((10,), 1.60, 24.1), ((11, 12, 13), 1.60, 24.0), ((15,), 2.12, 24.3), ((16,), 2.44, 24.4),
                  ((17,), 1.835, 24.4), ((19,), 1.675, 24.4)]:
    for k in ks: UNIT[k] = (t, ln)
# "Stitch-down shaping": (depth below the band seam, width of L' inside L); the last point is where L' rejoins L
SHAPE = {}
for ks, pts in [((1, 2, 3, 20, 21, 22, 23), [(0, 0), (8.3, 0.17), (14.0, 0.09), (16.5, 0)]),
                ((4,), [(0, 0), (8.3, 0.16), (14.0, 0.22), (16.5, 0)]),
                ((19,), [(0, 0), (8.3, 0.17), (14.0, 0.16), (16.5, 0)]),
                ((5, 18), [(0, 0), (8.3, 0.15), (14.0, 0.47), (17.3, 0)]),
                ((6,), [(0, 0.27), (7.3, 0)]),
                ((7,), [(0, 1.52), (7.3, 0.47), (13.7, 0)]),
                ((8,), [(0, 0.71), (7.3, 0.21), (13.5, 0)]),
                ((12, 13), [(0, 0.25), (7.2, 0)]),
                ((15,), [(0, 1.19), (7.3, 0.24), (13.6, 0)]),
                ((16,), [(0, 1.77), (7.3, 0.47), (13.7, 0)])]:
    for k in ks: SHAPE[k] = pts
POCKET = (4.75, 6.75, 24.10)     # PB's L14..C14: half-width at top, at hem, length
HEM_W = 5.10
R_TOP, R_HEM = 80.5 / 82.29, 124.0 / 125.7   # inside over outside girth (tailor's checks)

def strip(k):
    if k == 14:
        tt, th, ln = POCKET; shape = []
    else:
        tt, ln = UNIT[k]; th = HEM_W / 2; shape = SHAPE.get(k, [])
    r = lambda y: R_HEM + (R_TOP - R_HEM) * (y / ln)
    xL = lambda y: -(th + (tt - th) * y / ln)          # L line
    xC = lambda y: (th + (tt - th) * y / ln)           # C line
    # L' points, top to bottom: the shaping points, then L itself down to the hem
    lp = [(ln - d, xL(ln - d) + s) for d, s in shape] or [(ln, xL(ln))]
    if lp[-1][0] > 0: lp.append((0.0, xL(0.0)))
    Lp = [(round(x * r(y), 3), round(y, 3)) for y, x in lp]
    C = [(round(xC(0) * r(0), 3), 0.0), (round(xC(ln) * r(ln), 3), round(ln, 3))]
    return Lp, C, ln

def plen(P): return float(sum(math.dist(P[i], P[i + 1]) for i in range(len(P) - 1)))

ORDER = list(range(1, 24))
out = {}
for k in ORDER:
    Lp, C, ln = strip(k)
    top = math.dist(Lp[0], C[1]); hem = math.dist(Lp[-1], C[0])
    out[k] = dict(Lprime=Lp, C=C, len=ln, top=round(top, 3), hem=round(hem, 3), Lp_len=round(plen(Lp), 3),
                  C_len=round(plen(C), 3))
tops = [out[k]["top"] for k in ORDER]; hems = [out[k]["hem"] for k in ORDER]
print("sum of tops %.2f (tailor inside 80.5), sum of hems %.2f (124.0)" % (sum(tops), sum(hems)))
cum = np.concatenate([[0], np.cumsum(tops)])
notch = {"right side": 21.1 * R_TOP, "centre front": 41.1 * R_TOP, "left side": 61.2 * R_TOP}
for n, v in notch.items():
    i = int(np.searchsorted(cum, v)) - 1
    print("%s notch %.2f from CB along the strip tops: strip %d, %.2f from its L' end" % (n, v, ORDER[i], v - cum[i]))
for k in ORDER:
    o = out[k]
    print("strip %2d: L' %s | C %s | top %.2f hem %.2f | L' %.2f C %.2f" % (k, o["Lprime"], o["C"], o["top"], o["hem"], o["Lp_len"], o["C_len"]))
print("seams (C of one strip to L' of the next):")
for i, k in enumerate(ORDER):
    n = ORDER[(i + 1) % 23]
    print("  C%d %.2f  to  L'%d %.2f  (diff %.2f)" % (k, out[k]["C_len"], n, out[n]["Lp_len"], out[k]["C_len"] - out[n]["Lp_len"]))
if "--json" in sys.argv:
    json.dump(out, open(sys.argv[sys.argv.index("--json") + 1], "w"), indent=1)
