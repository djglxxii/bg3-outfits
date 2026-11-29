"""Draw a shell's hem line (from refpack_overlay.py --overlay-line) over the pack's painted views.

  python tools/refpack_hemline.py <pack dir> <line.json> <out.png> [x0,y0,x1,y1 per view crop as in the overlay]
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

pack, lines, out = Path(sys.argv[1]), json.load(open(sys.argv[2])), sys.argv[3]
CROP = {"front": (560, 1000, 1490, 1560), "left": (680, 1000, 1370, 1560), "back": (560, 1000, 1490, 1560), "right": (680, 1000, 1370, 1560)}
NAME = {"front": "Front", "left": "Her left side", "back": "Back", "right": "Her right side"}
f = ImageFont.truetype("arial.ttf", 30)
tiles = []
for v in ("front", "left", "back", "right"):
    im = Image.open(pack / f"{v}.png").convert("RGB")
    d = ImageDraw.Draw(im)
    for a, b in lines[v]:
        d.line([tuple(a), tuple(b)], fill=(255, 0, 0), width=5)
    t = im.crop(CROP[v])
    ImageDraw.Draw(t).text((14, 10), NAME[v], fill="black", font=f)
    tiles.append(t)
sheet = Image.new("RGB", (sum(t.width for t in tiles) + 16 * 3, tiles[0].height), "white")
x = 0
for t in tiles:
    sheet.paste(t, (x, 0))
    x += t.width + 16
sheet.save(out)
print("OUT", out)
