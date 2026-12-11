"""Hello Owlie jacket, painted-wear trial (2026-12-11): compose the with-and-without sheets from
tools/render_hello_owlie_wear_compare.py's renders.

  python tools/compose_hello_owlie_wear_sheet.py --renders=<dir> --out=<png> [--rows=front,back,side,arm]
      [--sets=current,trial] [--labels=current maps,trial maps (light painted wear)]
      [--crops=front=<png>,back=<png>,...] [--zoom=name:shot:x0:y0:x1:y1;...] [--rake=sleeve,panel] [--title=<text>]

Each row: one cell per set (<set>_<shot>.png in --renders), then (if given) the source crop, scaled to one height,
labelled "<row>: <label>". Zoom rows crop every set's render of a shot at full resolution. Raking tiles
(<set>_rake_<tile>.png) go in last rows. Pillow only; strip the result with outfit.py strip-metadata."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

opt = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
R = Path(opt["renders"])
rows = [r for r in opt.get("rows", "front,back,side,arm").split(",") if r]
sets = [s for s in opt.get("sets", "current,trial").split(",") if s]
default_labels = {"current": "current maps", "trial": "trial maps (light painted wear)"}
labels = opt["labels"].split(",") if "labels" in opt else [default_labels.get(s, s) for s in sets]
crops = dict(c.split("=", 1) for c in opt.get("crops", "").split(",") if c)
rake = [r for r in opt.get("rake", "").split(",") if r]
H, GAP, LAB = int(opt.get("height", 520)), 8, 34
try:
    font = ImageFont.truetype("arial.ttf", 22)
except OSError:
    font = ImageFont.load_default()


def fit(im, h):
    return im.resize((max(1, round(im.size[0] * h / im.size[1])), h), Image.LANCZOS)


lines = []
for r in rows:
    cells = [(lb, fit(Image.open(R / f"{s}_{r}.png").convert("RGB"), H)) for s, lb in zip(sets, labels)]
    if r in crops:
        cells.append(("source / reference", fit(Image.open(crops[r]).convert("RGB"), H)))
    lines.append((r, cells))
for z in [z for z in opt.get("zoom", "").split(";") if z]:      # name:shot:x0:y0:x1:y1, a full-resolution close-up
    nm, shot, *box = z.split(":")
    box = tuple(int(v) for v in box)
    lines.append((nm, [(lb, fit(Image.open(R / f"{s}_{shot}.png").convert("RGB").crop(box), H)) for s, lb in zip(sets, labels)]))
for t in rake:
    lines.append((f"raking light, {t}", [(lb, fit(Image.open(R / f"{s}_rake_{t}.png").convert("RGB"), H)) for s, lb in zip(sets, labels)]))
W = max(sum(im.size[0] for _, im in cells) + GAP * (len(cells) + 1) for _, cells in lines)
title = opt.get("title", "")
top = 46 if title else 0
sheet = Image.new("RGB", (W, top + len(lines) * (H + LAB + GAP) + GAP), (250, 250, 250))
dr = ImageDraw.Draw(sheet)
if title:
    dr.text((GAP, 10), title, fill=(20, 20, 20), font=font)
y = top + GAP
for name, cells in lines:
    x = GAP
    for t, im in cells:
        dr.text((x, y + 4), f"{name}: {t}", fill=(30, 30, 30), font=font)
        sheet.paste(im, (x, y + LAB))
        x += im.size[0] + GAP
    y += H + LAB + GAP
out = Path(opt["out"])
out.parent.mkdir(parents=True, exist_ok=True)
sheet.save(out, optimize=True)
print("OUT", out, sheet.size)
