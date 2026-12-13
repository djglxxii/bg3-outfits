"""STUDY round 3 (2026-12-12): how straight the V's two sides are, seen from the front: the neck opening's edge (the
front's free edge for a plain neck, the band's free edge with a band) between z 147.5 and 153.5 cm, its points' largest
distance from their own least-squares line (mm), each side. Plain Python.  args: <folder> <tag> [piece=Front|Band]"""
import sys
from pathlib import Path
import numpy as np
SOLE = -0.00676
d, tag = Path(sys.argv[1]), sys.argv[2]
piece = sys.argv[3] if len(sys.argv) > 3 else "Front"
V, G, cur = [], {}, None
for line in open(d / f"drape-{tag}-1200.obj"):
    if line.startswith("v "):
        V.append([float(t) for t in line.split()[1:4]])
    elif line[:2] in ("g ", "o "):
        cur = line.split(None, 1)[1].strip()
    elif line.startswith("f "):
        G.setdefault(cur, []).append([int(t.split("/")[0]) - 1 for t in line.split()[1:]])
V = np.array(V)[:, [0, 2, 1]] * 0.001
e = {}
for f in G[piece]:
    for a, b in zip(f, f[1:] + f[:1]):
        k = (min(a, b), max(a, b))
        e[k] = e.get(k, 0) + 1
B = V[sorted({v for k, c in e.items() if c == 1 for v in k})]
if piece == "Band":                                  # the free edge only: not within 1.5 mm of the front's edge
    ef = {}
    for f in G["Front"]:
        for a, b in zip(f, f[1:] + f[:1]):
            k = (min(a, b), max(a, b))
            ef[k] = ef.get(k, 0) + 1
    FB = V[sorted({v for k, c in ef.items() if c == 1 for v in k})]
    B = B[[np.linalg.norm(FB - p, axis=1).min() > 0.0015 for p in B]]
z = (B[:, 2] - SOLE) * 100
out = {}
for side, sg in (("her_left", 1), ("her_right", -1)):
    S = B[(B[:, 0] * sg > 0.003) & (B[:, 1] > 0.0) & (np.abs(B[:, 0]) < 0.085) & (z > 147.5) & (z < 153.5)]
    X, Z = S[:, 0] * 1000, S[:, 2] * 1000
    A = np.c_[Z, np.ones(len(Z))]
    c = np.linalg.lstsq(A, X, rcond=None)[0]
    dev = (X - A @ c) * np.cos(np.arctan(c[0]))
    out[side] = dict(points=len(S), max_from_line_mm=round(float(np.abs(dev).max()), 2), rms_mm=round(float(np.sqrt((dev ** 2).mean())), 2),
                     angle_from_vertical_deg=round(float(np.degrees(np.arctan(abs(c[0])))), 1))
print(tag, piece, out)
