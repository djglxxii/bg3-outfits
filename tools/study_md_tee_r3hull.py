"""STUDY round 3 (2026-12-12): hull depth (mm the cloth lies inside the convex hull of its own horizontal section, the
tape line) at the cleavage (front, |x| < 30 mm, z 135-144), the sternum (front, |x| < 30, z 144-150, the band included)
and the small of the back (back, |x| < 50, z 117-128), all garment pieces but the hem holders. args: <folder> <tag>"""
import sys
from pathlib import Path
import numpy as np
SOLE = -0.00676
d, tag = Path(sys.argv[1]), sys.argv[2]
V, G, cur = [], {}, None
for line in open(d / f"drape-{tag}-1200.obj"):
    if line.startswith("v "):
        V.append([float(t) for t in line.split()[1:4]])
    elif line[:2] in ("g ", "o "):
        cur = line.split(None, 1)[1].strip()
    elif line.startswith("f "):
        G.setdefault(cur, []).append([int(t.split("/")[0]) - 1 for t in line.split()[1:]])
V = np.array(V)[:, [0, 2, 1]] * 0.001
used = sorted({i for g, F in G.items() if not g.startswith("Hold") for f in F for i in f})
P = V[used]
z = (P[:, 2] - SOLE) * 100


def hull(Q):
    Q = Q[np.lexsort((Q[:, 1], Q[:, 0]))]
    def half(Q):
        h = []
        for p in Q:
            while len(h) >= 2 and ((h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0])) <= 0:
                h.pop()
            h.append(p)
        return h
    return np.array(half(Q)[:-1] + half(Q[::-1])[:-1])


def depth(p, H):
    """distance from p to the hull's boundary (mm, + inside)"""
    E = np.roll(H, -1, 0) - H
    t = np.clip(((p - H) * E).sum(1) / (E * E).sum(1), 0, 1)
    return float(np.linalg.norm(H + t[:, None] * E - p, axis=1).min()) * 1000


out = {}
for name, zr, sel in (("cleavage, front |x|<30 z 135-144", (135, 144), lambda q: (np.abs(q[:, 0]) < 0.03) & (q[:, 1] > 0)),
                      ("sternum, front |x|<30 z 144-150", (144, 150), lambda q: (np.abs(q[:, 0]) < 0.03) & (q[:, 1] > 0)),
                      ("small of the back, |x|<50 z 117-128", (117, 128), lambda q: (np.abs(q[:, 0]) < 0.05) & (q[:, 1] < 0))):
    ds = []
    for zz in np.arange(zr[0], zr[1] + 1e-6, 0.5):
        m = np.abs(z - zz) < 0.25
        S = P[m]
        if len(S) < 20:
            continue
        H = hull(S[:, :2])
        for q in S[sel(S)]:
            ds.append(depth(q[:2], H))
    ds = np.array(ds)
    out[name] = dict(points=len(ds), max_mm=round(float(ds.max()), 1), p95_mm=round(float(np.percentile(ds, 95)), 1))
print(tag, out)
