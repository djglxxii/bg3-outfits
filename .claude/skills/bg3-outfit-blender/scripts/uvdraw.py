"""Draw a UV layout for review, in plain Python (PIL), outside Blender.

The layout is the list uvlib.uv_report returns, saved as JSON: one {"piece", "group", "uv": [(u, v), ...]} per
laid-out face. Each face is filled with its group's colour and outlined darker, on a grid of eighths to read sizes
off, with a key in the top left.
"""
import json
from pathlib import Path


def draw(layout_path, out, colours, n=2048, key=True):
    """Draw the layout at layout_path to out (PNG, n x n); colours: {group: (r, g, b)}. key=False leaves out the key, which
    covers whatever is packed in the top left."""
    from PIL import Image, ImageDraw
    layout = json.loads(Path(layout_path).read_text(encoding="utf-8"))
    im = Image.new("RGB", (n, n), (24, 24, 26))
    d = ImageDraw.Draw(im)
    for f in layout:
        pts = [(u * n, (1 - v) * n) for u, v in f["uv"]]
        c = colours.get(f["group"], (200, 200, 200))
        d.polygon(pts, fill=c, outline=tuple(int(x * 0.7) for x in c))
    for k in range(1, 8):                          # eighths, to read sizes off
        d.line([(k * n / 8, 0), (k * n / 8, n)], fill=(60, 60, 64))
        d.line([(0, k * n / 8), (n, k * n / 8)], fill=(60, 60, 64))
    y = 8
    for g, c in colours.items() if key else ():
        d.rectangle((8, y, 28, y + 14), fill=c)
        d.text((34, y + 1), g, fill=(235, 235, 235))
        y += 20
    im.save(out)
    print("OUT layout", out)
