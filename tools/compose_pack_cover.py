"""A full-frame cover (the Outfit Pack's): one painting across the whole picture, under the house frame and title.

  python tools/compose_pack_cover.py --painting=<png> --out=<png> --title="djgLXXII's Outfit Pack"
      --tagline="Every outfit. One wardrobe." [--width=1920 --height=1080] [--y=0.055] [--small=<png>]
      [--title_width=0.42]

It has no character and no item panels: the painting is one scene. The first was a generic steamer-trunk wardrobe
(2026-12-01); since 2026-12-03 it is a costume shop front with two released outfits on mannequins in its windows (the
user found the trunk "boring"). The frame's border, corner scrollwork, title filigree and the rule under
the tagline are Derethee's cover's own pixels (projects/dorothy/art/modio/, the house standard), laid over the painting
as light where they are bright. The title and tagline are set in Palatino Linotype, as tools/compose_thumbnail.py sets
them, so they are spelled as written. `--y` is where the crop of the painting starts, as a fraction of its scaled
height. With --width/--height other than 1920 x 1080 (the Nexus banner, 1300 x 372) the frame is left out and the title
is set on the left, at most --title_width of the width (default 0.42). Sizes and colours without a source are [mine].
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OPT = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
if not {"painting", "out", "title", "tagline"} <= set(OPT):
    sys.exit(__doc__)
PLATE = ROOT / "projects/dorothy/art/modio/Derethee-items-explained-1920x1080.png"
W, H = int(OPT.get("width", 1920)), int(OPT.get("height", 1080))
COVER = (W, H) == (1920, 1080)
FONT_B, FONT_R = "C:/Windows/Fonts/palab.ttf", "C:/Windows/Fonts/pala.ttf"
GEM = (198, 19, 28)

# the painting, scaled to the width and cropped to the height
paint = Image.open(OPT["painting"]).convert("RGB")
scale = max(W / paint.width, H / paint.height)
paint = paint.resize((round(paint.width * scale), round(paint.height * scale)), Image.LANCZOS)
y0 = min(round(float(OPT.get("y", 0.055)) * paint.height), paint.height - H)
x0 = (paint.width - W) // 2
img = np.asarray(paint.crop((x0, y0, x0 + W, y0 + H))).astype(np.float32)

# shade behind the title so the gold reads: at the top for the cover, on the left for the banner
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
if COVER:
    shade = 0.72 * np.clip(1 - yy / 235, 0, 1) ** 1.3
else:
    shade = 0.78 * np.clip(1 - xx / (W * 0.48), 0, 1) ** 1.2
    # a soft dark edge top and bottom: it also hides a seam the banner painting has near its crop's top
    edge = 0.6 * np.maximum(np.clip(1 - yy / 48, 0, 1), np.clip(1 - (H - 1 - yy) / 36, 0, 1)) ** 1.4
    shade = 1 - (1 - shade) * (1 - edge)
img *= (1 - shade)[..., None]

if COVER:
    plate = np.asarray(Image.open(PLATE).convert("RGB")).astype(np.float32)
    lum = plate.mean(2)
    # the border and corner scrollwork, and the title's filigree and the rule under it, where the plate is bright gold
    zone = np.zeros((H, W), bool)
    zone[:14], zone[-14:], zone[:, :14], zone[:, -14:] = True, True, True, True
    for ys, xs in ((slice(0, 125), slice(0, 125)), (slice(0, 125), slice(W - 125, W)),
                   (slice(H - 125, H), slice(0, 125)), (slice(H - 125, H), slice(W - 125, W))):
        zone[ys, xs] = True
    alpha = np.clip((lum - 55) / 90, 0, 1) * zone
    img = img * (1 - alpha[..., None]) + plate * alpha[..., None]
    # the plate's title sits right of centre (x 1147), so its right-hand scroll (x 1585-1745, y 20-170, measured) is
    # taken alone and set either side of a centred title, mirrored on the left; the rule under it is drawn
    SCROLL = (plate[20:170, 1585:1745], np.clip((lum[20:170, 1585:1745] - 55) / 90, 0, 1))

    def scroll(x, mirror):
        s, a = (SCROLL[0][:, ::-1], SCROLL[1][:, ::-1]) if mirror else SCROLL
        x = round(x)
        img[20:170, x:x + s.shape[1]] = img[20:170, x:x + s.shape[1]] * (1 - a[..., None]) + s * a[..., None]

def gold_ramp(n):
    stops = [(0.0, (255, 240, 200)), (0.30, (254, 231, 179)), (0.55, (246, 205, 134)), (0.80, (225, 159, 75)), (1.0, (176, 110, 40))]
    t = np.linspace(0, 1, n)
    return np.stack([np.interp(t, [s[0] for s in stops], [s[1][k] for s in stops]) for k in range(3)], 1).astype(np.float32)


def lettering(text, font, fill, bevel=False):
    """RGBA picture of one line of text with a soft dark shadow; fill: a colour, or gold_ramp."""
    asc, desc = font.getmetrics()
    w, h = round(font.getlength(text)) + 40, asc + desc + 40
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).text((20, 20), text, font=font, fill=255)
    m = np.asarray(mask).astype(np.float32) / 255
    col = np.tile(np.array(fill, np.float32), (h, w, 1)) if not callable(fill) else np.zeros((h, w, 3), np.float32)
    if callable(fill):
        col[20:20 + asc + desc] = fill(asc + desc)[:, None]
    if bevel:
        hi = np.clip(m - np.roll(np.roll(m, 2, 0), 2, 1), 0, 1)
        lo = np.clip(m - np.roll(np.roll(m, -2, 0), -2, 1), 0, 1)
        col = np.clip(col + 70 * hi[..., None] - 85 * lo[..., None], 0, 255)
    sh = np.clip(np.asarray(mask.filter(ImageFilter.GaussianBlur(6))).astype(np.float32) / 255 * 2.4, 0, 1)
    shadow = Image.fromarray(np.dstack([np.zeros((h, w, 3)), sh * 230]).astype(np.uint8), "RGBA")
    shadow = shadow.transform(shadow.size, Image.AFFINE, (1, 0, -2, 0, 1, -3))
    return Image.alpha_composite(shadow, Image.fromarray(np.dstack([col, m * 255]).astype(np.uint8), "RGBA"))


def gems(xs, cy, r=15):
    """Crimson stones set in gold diamonds, drawn at 4x and reduced (as compose_thumbnail.py's)."""
    layer = Image.new("RGBA", (W * 4, H * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    k = r / 15
    for gx in xs:
        cx, cyy = gx * 4, cy * 4
        for rr, colr in ((15, (236, 190, 110, 255)), (11, (60, 20, 8, 255)), (9, GEM + (255,))):
            rr *= k
            d.polygon([(cx, cyy - rr * 4), (cx + rr * 4, cyy), (cx, cyy + rr * 4), (cx - rr * 4, cyy)], fill=colr)
    return layer.resize((W, H), Image.LANCZOS)


title, tagline = OPT["title"], OPT["tagline"]
if COVER:
    size = 150
    while ImageFont.truetype(FONT_B, size).getlength(title) > 1080:    # wider than Derethee's 870: no panels here
        size -= 2
    tf, gf, cx = ImageFont.truetype(FONT_B, size), ImageFont.truetype(FONT_R, 44), W / 2
    half = tf.getlength(title) / 2
    scroll(cx + half + 14, False)
    scroll(cx - half - 14 - SCROLL[0].shape[1], True)
    canvas = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")
    rule = Image.new("RGBA", (W * 4, 40 * 4), (0, 0, 0, 0))     # a gold hairline fading at both ends, a stone mid-way
    rd = ImageDraw.Draw(rule)
    for i in range(0, 960 * 4, 4):
        a = round(235 * min(1, (480 * 4 - abs(i - 480 * 4)) / (160 * 4)))
        rd.line([(cx * 4 - 480 * 4 + i, 80), (cx * 4 - 480 * 4 + i + 4, 80)], fill=(226, 172, 96, a), width=6)
    canvas.alpha_composite(rule.resize((W, 40), Image.LANCZOS), (0, 182 - 20))
    t = lettering(title, tf, gold_ramp, bevel=True)
    cap = tf.getbbox("M")
    canvas.alpha_composite(t, (round(cx - t.width / 2), round(62 - (cap[1] + cap[3]) / 2 - 20)))
    g = lettering(tagline, gf, (243, 230, 186))
    gb = gf.getbbox("x")
    canvas.alpha_composite(g, (round(cx - g.width / 2), round(137 - (gb[1] + gb[3]) / 2 - 20)))
    tw = gf.getlength(tagline)
    canvas.alpha_composite(gems((cx - tw / 2 - 36, cx + tw / 2 + 36), 137))
    canvas.alpha_composite(gems((cx,), 182, r=9))
else:
    canvas = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")
    left = round(W * 0.045)
    size = round(H * 0.25)
    while ImageFont.truetype(FONT_B, size).getlength(title) > W * float(OPT.get("title_width", 0.42)):
        size -= 1
    tf, gf = ImageFont.truetype(FONT_B, size), ImageFont.truetype(FONT_R, round(size * 0.36))
    t = lettering(title, tf, gold_ramp, bevel=True)
    g = lettering(tagline, gf, (243, 230, 186))
    block = t.height - 40 + round(size * 0.25) + g.height - 40
    top = (H - block) / 2
    canvas.alpha_composite(t, (left - 20, round(top - 20)))
    gy = top + t.height - 40 + round(size * 0.25)
    canvas.alpha_composite(g, (left - 20 + 30, round(gy - 20)))
    gb = gf.getbbox("x")
    canvas.alpha_composite(gems((left + 9,), gy + (gb[1] + gb[3]) / 2, r=9))

out = Path(OPT["out"])
out.parent.mkdir(parents=True, exist_ok=True)
canvas.convert("RGB").save(out, optimize=True)
print(f"OUT {out} {canvas.size} {out.stat().st_size / 1e6:.2f} MB; title {size} px")
if "small" in OPT:
    small = Path(OPT["small"])
    small.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").resize((W // 6, H // 6) if COVER else (W // 2, H // 2), Image.LANCZOS).save(small)
