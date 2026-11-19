"""A labelled comparison sheet: crops of the reference images beside crops of review renders, row by row.
Plain Python with Pillow (not Blender). Use it at every review gate where the user judges the model against
a reference (stage 3 shapes, stage 6 textures): put each reference crop next to the render of the same part.

  python compare_sheet.py <layout.json>

layout.json (paths relative to the layout file):
  {"out": "outfit-v2-stage6-vs-reference.png",
   "images": {"tur": "../art/source/reference/dorothy-turnaround.png", "sheet": "outfit-v2-stage6-textured.png"},
   "rows": [{"height": 900, "items": [{"image": "tur", "box": [115, 0, 360, 480], "label": "turnaround front"},
                                      {"image": "sheet", "box": [0, 0, 500, 1000], "label": "render front"}]}]}

Each item is cropped to its box (x0, y0, x1, y1 in its image's pixels; the whole image without one), scaled
to the row's height and labelled. Rows are stacked 8 px apart; the sheet is as wide as the widest row.
Review sheets from render_<outfit>_review.py are a grid of panels, so a panel's box is its column and row
times the panel size plus the gap. projects/dorothy-outfit/review/outfit-v2-stage6-vs-reference.json is a
worked example.
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

BACKGROUND, GAP = (30, 30, 33), 8


def fit(im, h):
    return im.resize((round(im.width * h / im.height), h), Image.LANCZOS)


def label(im, text):
    im = im.copy()
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 8 * len(text) + 10, 18), fill=(20, 20, 22))
    d.text((5, 3), text, fill=(235, 235, 235))
    return im


def strip(items, h):
    ims = [label(fit(im, h), t) for im, t in items]
    s = Image.new("RGB", (sum(i.width for i in ims) + GAP * (len(ims) - 1), h), BACKGROUND)
    x = 0
    for i in ims:
        s.paste(i, (x, 0))
        x += i.width + GAP
    return s


def main(layout_path):
    layout_path = Path(layout_path).resolve()
    base = layout_path.parent
    layout = json.loads(layout_path.read_text(encoding="utf-8"))
    images = {k: Image.open(base / v).convert("RGB") for k, v in layout["images"].items()}
    rows = []
    for row in layout["rows"]:
        items = []
        for it in row["items"]:
            im = images[it["image"]]
            items.append((im.crop(tuple(it["box"])) if "box" in it else im, it.get("label", "")))
        rows.append(strip(items, row["height"]))
    sheet = Image.new("RGB", (max(r.width for r in rows), sum(r.height for r in rows) + GAP * (len(rows) - 1)), BACKGROUND)
    y = 0
    for r in rows:
        sheet.paste(r, (0, y))
        y += r.height + GAP
    out = base / layout["out"]
    sheet.save(out)
    print("wrote", out, sheet.size)


if __name__ == "__main__":
    main(sys.argv[1])
