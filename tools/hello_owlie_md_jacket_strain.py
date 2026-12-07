"""The MD jacket's flat pieces coloured by how much each face is stretched flat against the coat (area ratio - 1):
blue shrunk, red stretched, white within 2%. Reads reference/game/hello-owlie/md-jacket/flat_*.npz
(tools/hello_owlie_md_jacket_prep.py); writes the PNG named as the first argument.

  python tools/hello_owlie_md_jacket_strain.py projects/hello-owlie-jacket-md/pattern/strain.png
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "reference/game/hello-owlie/md-jacket"
out = Path(sys.argv[1])
pieces = sorted(D.glob("flat_*.npz"))
S, GAP = 1.0, 40                                   # px per mm
data = []
for f in pieces:
    z = np.load(f)
    tris = [t for t in z["F"].tolist() if t[0] != t[1]]
    for q in z["Q"].tolist():
        if q[0] != q[1]:
            tris += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
    data.append((f.stem[5:], z["P"], z["UV"] * 1000, tris, z["loop"], z["cidx"]))
W = int(sum(uv[:, 0].max() for _, _, uv, _, _, _ in data) + GAP * (len(data) + 1))
H = int(max(uv[:, 1].max() for _, _, uv, _, _, _ in data) + 2 * GAP + 30)
im = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(im)
x0 = GAP
for name, P, UV, T, loop, cidx in data:
    rs = []
    for t in T:
        a3 = np.linalg.norm(np.cross(P[t[1]] - P[t[0]], P[t[2]] - P[t[0]])) / 2 * 1e6
        u = UV[t]
        a2 = abs((u[1, 0] - u[0, 0]) * (u[2, 1] - u[0, 1]) - (u[2, 0] - u[0, 0]) * (u[1, 1] - u[0, 1])) / 2
        r = a2 / max(a3, 1e-9) - 1
        rs.append(r)
        k = max(-1, min(1, r / .12))
        c = (255, int(255 * (1 - k)), int(255 * (1 - k))) if k > 0 else (int(255 * (1 + k)), int(255 * (1 + k)), 255)
        if abs(r) < .02:
            c = (255, 255, 255)
        d.polygon([(x0 + p[0], H - GAP - p[1]) for p in u], fill=c, outline=(225, 225, 225))
    d.line([(x0 + UV[i, 0], H - GAP - UV[i, 1]) for i in list(loop) + [loop[0]]], fill="black", width=2)
    for i in cidx:
        d.ellipse([x0 + UV[i, 0] - 4, H - GAP - UV[i, 1] - 4, x0 + UV[i, 0] + 4, H - GAP - UV[i, 1] + 4], fill="green")
    rs = np.array(rs)
    d.text((x0, 8), f"{name}  area p5 {100 * np.percentile(rs, 5):+.0f}% p95 {100 * np.percentile(rs, 95):+.0f}%", fill="black")
    x0 += UV[:, 0].max() + GAP
im.save(out)
print(out, im.size)
