"""Height marks for a side or back body view (reference-pack workflow, step 3).

  python tools/refpack_marks.py <out.png> <WxH> <pxmm> <mid_cm> <marks.json> [--on=<body.png>]

marks.json: [{"z": cm, "label": "top hem", "side": "both"|"left"|"right", "x": [inner mm, outer mm]}].
Writes a transparent PNG with a red tick and label at each height, on the picture's left, right or both
(x is the tick's distance from the centre line). With --on it also writes <out>-baked.png, the marks drawn
onto the body view, for a model or endpoint that takes no overlay.
"""
import json
import sys

from PIL import Image, ImageDraw, ImageFont

out, size, pxmm, mid, marks = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), json.load(open(sys.argv[5]))
W, H = (int(v) for v in size.split("x"))
on = next((a[5:] for a in sys.argv[6:] if a.startswith("--on=")), None)
font = ImageFont.truetype("arial.ttf", 30)


def draw(im):
    d = ImageDraw.Draw(im)
    for m in marks:
        y = round(H / 2 - (m["z"] - mid) * 10 * pxmm)
        a, b = (v * pxmm for v in m.get("x", [215, 290]))
        for sgn in ([-1, 1] if m.get("side", "both") == "both" else [-1] if m["side"] == "left" else [1]):
            d.line([(W / 2 + sgn * a, y), (W / 2 + sgn * b, y)], fill=(230, 0, 0, 255), width=4)
            w = d.textlength(m["label"], font=font)
            d.text((W / 2 + sgn * (b + 10) - (w if sgn < 0 else 0), y - 17), m["label"], fill=(230, 0, 0, 255), font=font)


ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
draw(ov)
ov.save(out)
if on:
    base = Image.open(on).convert("RGBA")
    draw(base)
    base.convert("RGB").save(out.replace(".png", "-baked.png"))
print("OUT", out)
