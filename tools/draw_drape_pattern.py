"""Draw the jacket trial's flat pattern (review/drape-trial-pattern.json) at scale, with a 10 cm grid.

  python tools/draw_drape_pattern.py projects/hello-owlie-jacket/review/drape-trial-pattern.json <out.png>
"""
import json
import sys

from PIL import Image, ImageDraw

pat = json.load(open(sys.argv[1]))
order = ["Back", "FrontL", "SleeveL", "CuffL", "BandB", "BandFL"]
S, PAD = 8, 30                                            # px per cm
boxes, x = [], PAD
for name in order:
    pts = [p for s in pat[name] for p in s["pts"]]
    u0, u1 = min(p[0] for p in pts), max(p[0] for p in pts)
    v0, v1 = min(p[1] for p in pts), max(p[1] for p in pts)
    boxes.append((name, x - u0 * S, u0, u1, v0, v1))
    x += (u1 - u0) * S + PAD
H = int(max((b[5] - b[4]) for b in boxes) * S + 2 * PAD + 30)
img = Image.new("RGB", (int(x), H), "white")
d = ImageDraw.Draw(img)
COL = {"cf": (200, 60, 90), "coltop": (200, 60, 90), "hem": (120, 120, 120), "cuffend": (120, 120, 120), "bandbot": (120, 120, 120),
       "bandcf": (200, 60, 90)}
for name, ox, u0, u1, v0, v1 in boxes:
    oy = PAD + 30 + (max(b[5] for b in boxes if True) - v1) * 0 + (v1 - v0) * S
    base = lambda p: (ox + p[0] * S, PAD + 30 + (v1 - p[1]) * S)
    for gx in range(int(u0 // 10) * 10, int(u1) + 1, 10):
        d.line([base((gx, v0)), base((gx, v1))], fill=(232, 232, 232))
    for gy in range(int(v0 // 10) * 10, int(v1) + 1, 10):
        d.line([base((u0, gy)), base((u1, gy))], fill=(232, 232, 232))
    for s in pat[name]:
        k = s["key"].rsplit("_", 1)[0] if s["key"].endswith(("_L", "_R")) else s["key"]
        k = k.rstrip("BF") if k not in COL else k
        free = any(s["key"].startswith(c) for c in COL)
        d.line([base(p) for p in s["pts"]], fill=(200, 60, 90) if free else (40, 40, 40), width=3)
    d.text((ox + u0 * S, 8), f"{name}  {u1 - u0:.1f} x {v1 - v0:.1f} cm", fill=(0, 0, 0))
img.save(sys.argv[2])
print("OUT", sys.argv[2], img.size)
