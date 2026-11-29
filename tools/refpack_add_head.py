"""Add the head from the HUM_F body sheet to a front or back body view from refpack_body_views.py.

The workbench body mesh stops at the neck (157.3 cm). The body sheet (reference/game/brief, 1 px = 1 mm)
has the head. This copies the sheet's rows above the neck cut, with the sheet's blue guide lines removed,
scaled to the view's px/mm.   python tools/refpack_add_head.py <view.png> <pxmm> <mid_cm> [front|back]
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
path, pxmm, mid, view = Path(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), (sys.argv[4] if len(sys.argv) > 4 else "front")
sheet = np.asarray(Image.open(ROOT / "reference/game/brief/HUM_F-rest-pose-sheet.png").convert("RGB")).astype(np.int16)
x0, x1 = {"front": (200, 1760), "left": (1790, 2270), "back": (2270, 3830), "right": (3870, 4300)}[view]   # the view's panel on the sheet
panel = sheet[:, x0:x1]
r, g, b = panel[..., 0], panel[..., 1], panel[..., 2]
grey = (abs(r - g) < 12) & (abs(g - b) < 12) & (r < 235)        # body pixels; the guides and labels are blue
rows = np.where(grey[:1940].sum(1) > 20)[0]              # the caption below the feet is grey too
crown, sole = rows.min(), rows.max()
print("OUT sheet crown row", crown, "sole row", sole, "height px", sole - crown)
cut_z = 1560.0                                                  # mm; below the chin, inside the neck of both
cut_row = int(round(sole - cut_z))
head = panel[crown - 4:cut_row].copy()
hg = grey[crown - 4:cut_row]
blue = (head[..., 2] - head[..., 0] > 25)
for y, x in zip(*np.where(blue)):                               # fill a guide pixel from the nearest clean row
    for dy in (1, -1, 2, -2, 3, -3, 4, -4):
        yy = y + dy
        if 0 <= yy < head.shape[0] and not blue[yy, x]:
            head[y, x] = head[yy, x]
            hg[y, x] = hg[yy, x]
            break
head[~hg] = 255
im = Image.open(path).convert("RGB")
W, H = im.size
cols = np.where(hg[-3:].sum(0) > 0)[0]                          # the neck at the cut, on the sheet
cx_sheet = (cols.min() + cols.max()) / 2.0
neck_row = int(round(H / 2 - (cut_z - 4 - mid * 10) * pxmm))    # and 4 mm below it on the render
nb = np.where(np.asarray(im).min(2)[neck_row] < 235)[0]
neck_cx = (nb.min() + nb.max()) / 2.0
print("OUT neck width mm: sheet", cols.max() - cols.min(), "render", round((nb.max() - nb.min()) / pxmm))
him = Image.fromarray(head.astype(np.uint8))
new = (max(1, round(head.shape[1] * pxmm)), max(1, round(head.shape[0] * pxmm)))
him = him.resize(new, Image.LANCZOS)
mask = Image.fromarray((hg * 255).astype(np.uint8)).resize(new, Image.LANCZOS)
top_z = (sole - (crown - 4))                                    # mm above the sole of the crop's first row
py = H / 2 - (top_z - mid * 10) * pxmm
px = neck_cx - cx_sheet * pxmm
if view == "left":                                              # side views: line up the back of the neck
    px = nb.max() - cols.max() * pxmm
if view == "right":
    px = nb.min() - cols.min() * pxmm
im.paste(him, (int(round(px)), int(round(py))), mask)
if view == "front":                                             # a plain mannequin: smooth the anatomical detail
    from PIL import ImageFilter
    blur = im.filter(ImageFilter.GaussianBlur(14 * pxmm))
    a = np.asarray(im).copy()
    bl = np.asarray(blur)
    body_px = a.min(2) < 235
    for z0, z1, half in ((1320, 1460, 150), (880, 1010, 70)):
        ya, yb = int(H / 2 - (z1 - mid * 10) * pxmm), int(H / 2 - (z0 - mid * 10) * pxmm)
        xa, xb = int(W / 2 - half * pxmm), int(W / 2 + half * pxmm)
        box = np.zeros(a.shape[:2], bool)
        box[ya:yb, xa:xb] = True
        k = 2 * max(2, int(10 * pxmm)) + 1                      # stay inside the outline
        box &= np.asarray(Image.fromarray((body_px * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(k))) > 0
        a[box] = bl[box]
    im = Image.fromarray(a)
im.save(path)
print("OUT head added", path, "at", int(round(px)), int(round(py)))
