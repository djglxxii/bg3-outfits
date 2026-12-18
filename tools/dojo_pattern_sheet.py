"""Dojo Outfit, the dress: draw the pattern sheet from projects/dojo/pattern/dress.json (system Python, PIL).

  python tools/dojo_pattern_sheet.py

Every piece at one scale (2 px per mm), each seam's two edges in one colour with its number and both lengths, unsewn
edges grey, corners and notches marked, a grain arrow, a 100 mm bar, the seam table and the design notes.
Writes projects/dojo/pattern/pattern-sheet.png (metadata-free: PIL writes no text chunks unless asked).
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import patternlib as pl  # noqa: E402

OUT = ROOT / "projects/dojo/pattern"
PAT = pl.from_json(OUT / "dress.json")
MEAS = json.loads((OUT / "measurements.json").read_text())
S = 2.0
COL = [(214, 39, 40), (31, 119, 180), (44, 160, 44), (148, 103, 189), (255, 127, 14), (23, 190, 207),
       (227, 119, 194), (140, 86, 75), (188, 189, 34), (90, 90, 200), (200, 90, 40), (40, 140, 140)]


def font(name, size):
    try:
        return ImageFont.truetype(name, size)
    except OSError:
        return ImageFont.load_default()


F, FS, FB, FT = font("arial.ttf", 15), font("arial.ttf", 13), font("arialbd.ttf", 17), font("arialbd.ttf", 26)

colour, label = {}, {}
for k, s in enumerate(PAT.seams):
    for end in (s.a, s.b):
        colour[end] = COL[k % len(COL)]
        label[end] = k + 1

ROWS = [("front_l", "front_r", "back_l", "back_r"), ("panel_front", "panel_back")]
size = {p.name: (np.array(p.points).max(0) - np.array(p.points).min(0)) * S for p in PAT.pieces}
layout, y0 = {}, 90
for row in ROWS:
    x = 60
    for nm in row:
        layout[nm] = (x, y0)
        x += size[nm][0] + 130
    y0 += max(size[nm][1] for nm in row) + 110
problems, rows = PAT.check()
notes = [f"{k}: {v}" for k, v in PAT.notes.items()]
meas = [f"{k}: {v}" for k, v in MEAS["M"].items()]
W = int(max(layout[n][0] + size[n][0] for n in layout) + 80)
W = max(W, 2600)
H = int(y0 + 40 + 20 * (len(rows) + len(notes) + len(meas) + len(problems) + 6))
im = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(im)
d.text((60, 30), "Dojo Outfit: the dress, pattern sheet (mm; every piece at the same scale)", fill="black", font=FT)

for p in PAT.pieces:
    P = np.array(p.points)
    mn, mx = P.min(0), P.max(0)
    ox, oy = layout[p.name]

    def T(q, mn=mn, mx=mx, ox=ox, oy=oy):
        return (ox + (q[0] - mn[0]) * S, oy + (mx[1] - q[1]) * S)
    d.polygon([T(q) for q in p.points], fill=(247, 243, 234))
    for en in p.edges:
        key = (p.name, en)
        c = colour.get(key, (150, 150, 150))
        pts = [T(q) for q in p.edge_points(en)]
        d.line(pts, fill=c, width=4 if key in colour else 2)
        mid = pts[len(pts) // 2]
        tag = f"{label[key]}: " if key in label else ""
        d.text((mid[0] + 4, mid[1] - 8), f"{tag}{en} {p.edge_length(en):.0f}", fill=c, font=FS)
    for i in p.corners():
        cx, cy_ = T(p.points[i])
        d.ellipse((cx - 4, cy_ - 4, cx + 4, cy_ + 4), fill="black")
    c0 = T(P.mean(0))
    g = np.array(p.grain, float)
    g = g / np.linalg.norm(g) * 50
    a, b = (c0[0] - g[0], c0[1] + g[1]), (c0[0] + g[0], c0[1] - g[1])
    d.line([a, b], fill=(60, 60, 60), width=2)
    d.polygon([b, (b[0] - 6 * g[0] / 50 + 5 * g[1] / 50, b[1] + 6 * g[1] / 50 + 5 * g[0] / 50),
               (b[0] - 6 * g[0] / 50 - 5 * g[1] / 50, b[1] + 6 * g[1] / 50 - 5 * g[0] / 50)], fill=(60, 60, 60))
    d.text((c0[0] - 40, c0[1] + 12), p.name, fill="black", font=FB)
    d.text((c0[0] - 40, c0[1] + 32), f"{mx[0] - mn[0]:.0f} x {mx[1] - mn[1]:.0f}", fill=(80, 80, 80), font=FS)

y = y0
d.line([(60, y), (60 + 100 * S, y)], fill="black", width=3)
d.text((60, y + 6), "100 mm", fill="black", font=F)
y += 34
d.text((60, y), "Seams (both edges, mm; a seam named eased is sewn with the longer edge eased in)", fill="black", font=FB)
y += 22
for k, r in enumerate(rows):
    d.text((60, y), f"{k + 1}. {r['seam']}: {r['a']} / {r['b']} (diff {r['diff']})", fill=COL[k % len(COL)], font=F)
    y += 20
for m in problems:
    d.text((60, y), f"PROBLEM: {m}", fill=(200, 0, 0), font=F)
    y += 20
y += 10
d.text((60, y), "Design notes", fill="black", font=FB)
y += 22
for s in notes:
    d.text((60, y), s, fill="black", font=F)
    y += 20
y += 10
d.text((60, y), "Body measurements (HUM_F)", fill="black", font=FB)
y += 22
for s in meas:
    d.text((60, y), s, fill=(60, 60, 60), font=F)
    y += 20
im.save(OUT / "pattern-sheet.png")
print("OUT", OUT / "pattern-sheet.png", im.size)
