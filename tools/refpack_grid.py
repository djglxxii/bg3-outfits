"""A crop of a pack view with a centimetre grid, for reading where details sit (reference-pack workflow, step 5).

  python tools/refpack_grid.py <view.png> <pxmm> <mid_cm> <x0_mm> <x1_mm> <z0_cm> <z1_cm> <out.png> [scale=2] [--mirror]

Thin lines every 1 cm, heavier and labelled every 5 cm: heights in cm above the sole, x in cm from the body's centre
line (with --mirror the labels' sign is flipped, so a back view reads in the front's x).
"""
import sys

from PIL import Image, ImageDraw, ImageFont

a = [v for v in sys.argv[1:] if not v.startswith("--")]
path, pxmm, mid = a[0], float(a[1]), float(a[2])
x0, x1, z0, z1 = (float(v) for v in a[3:7])
out, scale = a[7], float(a[8]) if len(a) > 8 else 2.0
mirror = "--mirror" in sys.argv
im = Image.open(path).convert("RGB")
W, H = im.size
X = lambda x: W / 2 + x * pxmm
Y = lambda z: H / 2 - (z - mid) * 10 * pxmm
box = tuple(int(round(v)) for v in (X(x0), Y(z1), X(x1), Y(z0)))
crop = im.crop(box)
crop = crop.resize((int(crop.width * scale), int(crop.height * scale)), Image.LANCZOS).convert("RGBA")
ov = Image.new("RGBA", crop.size, (0, 0, 0, 0))
d = ImageDraw.Draw(ov)
f = ImageFont.truetype("arial.ttf", 20)
for zc in range(int(z0), int(z1) + 1):
    y = (Y(zc) - box[1]) * scale
    five = zc % 5 == 0
    d.line([(0, y), (crop.width, y)], fill=(255, 0, 255, 150 if five else 60), width=2 if five else 1)
    if five or (z1 - z0) < 16:
        d.text((4, y - 22), str(zc), fill=(255, 0, 255, 255), font=f)
for xc in range(int(x0 // 10), int(x1 // 10) + 1):
    x = (X(xc * 10) - box[0]) * scale
    five = xc % 5 == 0
    d.line([(x, 0), (x, crop.height)], fill=(0, 200, 255, 150 if five else 60), width=2 if five else 1)
    if five or (x1 - x0) < 160:
        d.text((x + 3, crop.height - 24), str(-xc if mirror else xc), fill=(0, 140, 255, 255), font=f)
Image.alpha_composite(crop, ov).convert("RGB").save(out)
print("OUT", out)
