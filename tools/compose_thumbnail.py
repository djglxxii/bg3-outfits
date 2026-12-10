"""The mod.io thumbnail, put together by script (docs/modio-thumbnail-template.md): three panels, two equal tall panels
when the spec lists two items, or a 2 x 2 grid for four (the bag is never shown as an item: the user, 2026-12-03).

  python tools/compose_thumbnail.py --spec=projects/<bundle>/thumbnail.json [--out=<png>] [--tagline=<text>] [--hero=<png>] [--dot=x,y]

The spec is a JSON file with title, tagline, hero (the painting), out, small (the 320 x 180 copy to look at), dot (where
the leader line starts on the character), items ([project, icon, label] or [project, icon, label, note] each, the tall
panel first; a note is a smaller line under the label, e.g. another version of the same item that needs no panel of
its own: the user, 2026-12-03, Pop Princess's "(also as the Modest Tee and Skirt)") and optionally glow
and gem (RGB: the title band's glow and the tagline's stones). Paths in it are relative to the repo. Mosh Pit's and Hello
Owlie's covers are made with it (projects/mosh-pit/thumbnail.json, projects/hello-owlie/thumbnail.json).

Nothing here is an image-model edit of an earlier picture, so nothing degrades (the user, 2026-11-29: the image model
"will perform many edits causing image degradation"):
- The frame, corner scrollwork, title filigree, gems, rules and panel outlines are Derethee's cover's own pixels
  (projects/dorothy/art/modio/, the standard's model). Its title, tagline, items, labels and left third are cleared.
- The left third is one painting: the image model's single paint pass over a picture of the example character wearing
  the real outfit (the bundle's thumbnail-brief.md says which).
- The item pictures are the items' inventory icons (art/icon), which have real alpha.
- The title, tagline and labels are set here in Palatino Linotype (a system font; only drawn letters ship), so they
  are spelled as written. The leader line is drawn.
Layout numbers are measured on Derethee's cover: outer border 6-9 px in; tall panel x 644-1133, y 204-1019; right panels
x 1189-1809, y 204-580 and 591-1019; label rules at y 1003, 561 and 999. Sizes and colours without a source are [mine].
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OPT = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
if "spec" not in OPT:
    sys.exit(__doc__)
SPEC = json.loads((ROOT / OPT["spec"]).read_text(encoding="utf-8"))
PLATE = ROOT / "projects/dorothy/art/modio/Derethee-items-explained-1920x1080.png"
HERO = Path(OPT["hero"]) if "hero" in OPT else ROOT / SPEC["hero"]
OUT = Path(OPT["out"]) if "out" in OPT else ROOT / SPEC["out"]
TITLE = SPEC["title"]
TAGLINE = OPT.get("tagline", SPEC["tagline"])
DOT = OPT.get("dot", SPEC["dot"])
ITEMS = [tuple(i) + (None,) * (4 - len(i)) for i in SPEC["items"]]
GLOW, GEM = SPEC.get("glow", [44, 4, 4]), tuple(SPEC.get("gem", [198, 19, 28]))
# panel: (x0, y0, x1, y1) of its outline, the y of its label rule
PANELS = [((644, 204, 1133, 1019), 1003), ((1189, 204, 1809, 580), 561), ((1189, 591, 1809, 1019), 999)]
W, H = 1920, 1080
FONT_B, FONT_R, FONT_I = "C:/Windows/Fonts/palab.ttf", "C:/Windows/Fonts/pala.ttf", "C:/Windows/Fonts/palai.ttf"
CREAM, DARK = (248, 233, 197), (17, 13, 5)

plate = Image.open(PLATE).convert("RGB")
src = np.asarray(plate).astype(np.float32)
img = src.copy()


def clean(box, size, blur):
    """What lies behind bright lettering in a box of the plate: the darkest nearby value, smoothed."""
    x0, y0, x1, y1 = box
    pad = size + blur * 3
    crop = plate.crop((x0 - pad, y0 - pad, x1 + pad, y1 + pad)).filter(ImageFilter.MinFilter(size)).filter(ImageFilter.GaussianBlur(blur))
    return np.asarray(crop).astype(np.float32)[pad:-pad, pad:-pad]


def feather(box, soft):
    x0, y0, x1, y1 = box
    m = Image.new("L", (x1 - x0, y1 - y0), 0)
    ImageDraw.Draw(m).rectangle((soft, soft, x1 - x0 - soft - 1, y1 - y0 - soft - 1), fill=255)
    return np.asarray(m.filter(ImageFilter.GaussianBlur(soft / 2))).astype(np.float32)[..., None] / 255


def erase(box, size=41, blur=14, soft=10):
    x0, y0, x1, y1 = box
    m = feather(box, soft)
    img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - m) + clean(box, size, blur) * m


# the title and tagline band: the plate's letters leave ghosts under a smoothed fill, so the band is painted new, a dark
# crimson glow (#230505) on the frame's near-black, feathered into the plate between the two filigree scrolls
TB = (704, 10, 1590, 168)
# A title made narrower than the plate's (one with a descender, below) no longer covers the plate's own first and last
# letters, which showed through the band's 40 px feather as ghosts: the feather is then 10 px [mine]
_sz = 150
while ImageFont.truetype(FONT_B, _sz).getlength(TITLE) > 870:
    _sz -= 2
_f = ImageFont.truetype(FONT_B, _sz)
_c = _f.getbbox("M")
SIDE = 10 if 62 - (_c[1] + _c[3]) / 2 + _f.getbbox(TITLE)[3] > 112 else 40
yy, xx = np.mgrid[TB[1]:TB[3], TB[0]:TB[2]].astype(np.float32)
glow = np.exp(-(((xx - 1147) / 400) ** 2 + ((yy - 84) / 62) ** 2))
band = np.array([14, 9, 5], np.float32) + glow[..., None] * np.array(GLOW, np.float32)
m = (np.clip((xx - TB[0]) / SIDE, 0, 1) * np.clip((TB[2] - xx) / SIDE, 0, 1) * np.clip((yy - TB[1] + 1) / 3, 0, 1) * np.clip((TB[3] - yy) / 12, 0, 1))[..., None]
img[TB[1]:TB[3], TB[0]:TB[2]] = img[TB[1]:TB[3], TB[0]:TB[2]] * (1 - m) + band * m
img[194:216, 1495:1565] = img[194:216, 1420:1490]                # a boot's pull loop crossed this panel's top line on the plate
if len(ITEMS) == 2:
    # Two items, two tall panels of equal width, as on Sock Hop's cover: the bag is not shown as an item (the user,
    # 2026-12-03). Each is the plate's tall panel, outline and 3 px round it, widened by repeating plain columns either
    # side of its centre gem (the corners and the gem keep their shape). Its left half is its right half mirrored: on
    # the plate the left side touches Derethee's painting and the old leader line's tip. Between and round the panels the
    # plate's own backdrop, the old panels erased into it (the right-hand outer edge lies where the old one did).
    M, ADD, GAP = 3, 65, 56
    tall = src[200:1024, 644 - M:1133 + M + 1]
    half = tall[:, tall.shape[1] // 2:]
    tall = np.concatenate([half[:, ::-1], half], 1)
    mid, q = tall.shape[1] // 2, tall.shape[1] // 4
    wide = np.concatenate([tall[:, :mid - 60], np.repeat(tall[:, q:q + 1], ADD // 2, 1), tall[:, mid - 60:mid + 60],
                           np.repeat(tall[:, 3 * q:3 * q + 1], ADD - ADD // 2, 1), tall[:, mid + 60:]], 1)
    x1a = 1133 + ADD
    x0b = x1a + GAP
    erase((1134, 192, 1822, 1031), size=41, blur=14, soft=6)    # the old panels' outlines, gone into the plate's backdrop
    # each row only from its outline's left edge to its right edge (gold: brightest channel over 90), 1 px either side,
    # so the corners' outsides stay the backdrop already there
    lit = wide.max(2) > 90
    for x0 in (644 - M, x0b - M):
        for r in range(wide.shape[0]):
            cols = np.flatnonzero(lit[r])
            if len(cols):
                a0, a1 = max(cols[0] - 1, 0), min(cols[-1] + 2, wide.shape[1])
                img[200 + r, x0 + a0:x0 + a1] = wide[r, a0:a1]
    PANELS = [((644, 204, x1a, 1019), 1003), ((x0b, 204, x0b + x1a - 644, 1019), 1003)]
elif len(ITEMS) == 4:
    # Four items, a 2 x 2 grid, the main garment top left (docs/modio-thumbnail-template.md, "Panel layouts"). Each column
    # is the plate's right-hand column of two stacked panels, outline and 3 px round it: rows evened to 400 and 404 px tall
    # (24 plain rows repeated at y 400 inside the upper panel, as many dropped at y 780-804 inside the lower one) and 66 px
    # narrower (33 plain columns dropped each side of the gems, at a quarter and three quarters of its width) [mine].
    # Round and between the panels (the gaps and the corners' outsides) the plate's own backdrop from its gap between the
    # tall panel and the right column, repeated across.
    M, ADD, CUT = 3, 24, 66
    col = src[200:1025, 1189 - M:1809 + M + 1].copy()
    col[:16, 1495 - 1186:1565 - 1186] = col[:16, 1420 - 1186:1490 - 1186]   # the boot's pull loop on the top line (above)
    col = np.concatenate([col[:200], np.repeat(col[200:201], ADD, 0), col[200:580], col[580 + ADD:]], 0)
    q = col.shape[1] // 4
    col = np.concatenate([col[:, :q - CUT // 4], col[:, q + CUT // 4 + 1:3 * q - CUT // 4], col[:, 3 * q + CUT // 4 + 1:]], 1)
    w = col.shape[1]
    x0r = 1809 + M + 1 - w                                       # the right column ends where the plate's did
    xa1, xb0 = 644 - M + w - M - 1, x0r + M                      # the left column's right outline, the right column's left
    erase((600, 192, 1822, 1031), size=41, blur=14, soft=6)     # the old outlines, the tall one's left side too
    vgap = src[192:1031, 1140:1183]                              # the plate's gap between its tall panel and right column
    span = np.arange(644 - M - 12, 1809 + M + 13)
    tex = vgap[:, np.abs((span - span[0]) % (2 * vgap.shape[1] - 2) - (vgap.shape[1] - 1))[::-1]]
    m = feather((span[0], 192, span[-1] + 1, 1031), 10)          # blended into the plate's backdrop round its edges
    img[192:1031, span[0]:span[-1] + 1] = img[192:1031, span[0]:span[-1] + 1] * (1 - m) + tex * m
    ramp = np.clip((np.arange(643, 730) - 643) / 87.0, 0, 1)[None, :, None]   # from the painting's dark edge, as above and
    img[192:1031, 643:730] = np.array(DARK, np.float32) * (1 - ramp) + img[192:1031, 643:730] * ramp   # below the panels
    lit = col.max(2) > 90
    for x0 in (644 - M, x0r):
        for r in range(col.shape[0]):
            cols = np.flatnonzero(lit[r])
            if len(cols):
                a0, a1 = max(cols[0] - 1, 0), min(cols[-1] + 2, w)
                img[200 + r, x0 + a0:x0 + a1] = col[r, a0:a1]
    PANELS = [((644, 204, xa1, 604), 585), ((xb0, 204, 1809, 604), 585), ((644, 615, xa1, 1019), 999),
              ((xb0, 615, 1809, 1019), 999)]
for (x0, y0, x1, y1), rule in PANELS:                            # the panels' insides, down to just above the label rule
    box = (x0 + 4, y0 + 4, x1 - 4, rule - 10)
    yy, xx = np.mgrid[box[1]:box[3], box[0]:box[2]].astype(np.float32)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    r = np.sqrt(((xx - cx) / (x1 - x0)) ** 2 + ((yy - cy) / (y1 - y0)) ** 2)
    fill = np.array([30, 20, 9], np.float32) * (1 - 1.25 * np.clip(r, 0, 0.62))[..., None] + np.array([7, 5, 2], np.float32)
    m = feather(box, 2)
    if len(ITEMS) in (2, 4):                                     # only inside the outline: the corners' outsides are erased backdrop
        lit = img[box[1]:box[3], x0 - 3:x1 + 4].max(2) > 90
        inside = np.zeros(lit.shape[0:1] + (box[2] - box[0],), np.float32)
        EDGE = 45                     # the outline lies within this of the panel's sides; brighter pixels further in are
        for r in range(lit.shape[0]):  # the plate's old item pictures, not the outline (the 2 x 2 grid's columns hold them)
            band = lit[r].copy()
            if len(ITEMS) == 4:
                band[EDGE:-EDGE] = False
            cols = np.flatnonzero(band) + (x0 - 3) - box[0]
            a = cols[cols < EDGE + (x0 - 3) - box[0]]
            b = cols[cols >= (x1 + 4 - EDGE) - box[0]]
            if len(ITEMS) == 4:
                inside[r, (max(a[-1] + 2, 0) if len(a) else 0):(b[0] - 1 if len(b) else inside.shape[1])] = 1
            elif len(cols) > 1:
                inside[r, max(cols[0] + 2, 0):max(cols[-1] - 1, 0)] = 1
        m = m * inside[..., None]
    img[box[1]:box[3], box[0]:box[2]] = img[box[1]:box[3], box[0]:box[2]] * (1 - m) + fill * m

# the left third: the painting, fading into the dark before the panels
hero = Image.open(HERO).convert("RGB")
hero = hero.resize((round(hero.width * H / hero.height), H), Image.LANCZOS)
ha = np.asarray(hero).astype(np.float32)
left = np.tile(np.array(DARK, np.float32), (H, 643, 1))
SHIFT = int(OPT.get("shift", 30))                                # the painting moved this far left, so she stands clear of the panels
ha = ha[:, SHIFT:]
wd = min(ha.shape[1], 643)
fade = np.clip((641 - np.arange(wd)) / 75.0, 0, 1) ** 1.5        # full to x 566, gone at 641
left[:, :wd] = left[:, :wd] * (1 - fade[None, :, None]) + ha[:, :wd] * fade[None, :, None]
img[:, :643] = left
ramp = np.clip((np.arange(643, 730) - 643) / 87.0, 0, 1)[None, :, None]         # above and below the panels the plate's own backdrop
for rows in (slice(0, 196), slice(1027, H)):                                    # comes back in gently, with no edge at x 643
    img[rows, 643:730] = np.array(DARK, np.float32) * (1 - ramp) + img[rows, 643:730] * ramp
# its border and corners: the plate's right side mirrored, added as light (the right side's background is near black)
mirror = src[:, ::-1]
zone = np.zeros((H, W), bool)
zone[:14, :960] = zone[-14:, :960] = True
zone[:, :14] = True
zone[:125, :125] = zone[-125:, :125] = True
for x0, y0, x1, y1 in SPEC.get("border_clear", []):                # boxes where a loose stroke of the corner scrollwork is left off
    zone[y0:y1, x0:x1] = False                                    # (it read as a stray line on a gold boot: Harlequin, 2026-12-10)
gold = np.clip(mirror - np.array([16, 12, 6], np.float32), 0, 255)
img[zone] = np.maximum(img[zone], gold[zone])

canvas = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


# ------------------------------------------------------------------------------------------------ lettering
def clear_spacing(text, font, spacing, gap):
    """The tightest line spacing from `spacing` up that keeps every line's ink `gap` px clear of the next line's ink
    (a descender over a capital: Pop Princess's "Leg" over "Janes" touched at -8, 2026-12-03)."""
    lines = text.split("\n")
    asc, desc = font.getmetrics()
    w = max(font.getbbox(l)[2] for l in lines) + 40
    inks = []
    for l in lines:
        m = Image.new("L", (w, asc + desc + 40), 0)
        ImageDraw.Draw(m).text((w / 2, 20), l, font=font, fill=255, anchor="ma")
        inks.append((np.asarray(m.filter(ImageFilter.MaxFilter(2 * gap + 1))) > 64, np.asarray(m) > 64))
    for s in range(spacing, spacing + 40):
        lh = asc + desc + s
        if not any((a[0][lh:] & b[1][:a[0].shape[0] - lh]).any() for a, b in zip(inks, inks[1:])):
            return s
    return spacing + 40


def text_layer(text, font, fill, spacing=0, shadow=True):
    """RGBA picture of centred text lines; fill: a colour, or a function(height) -> (h, 3) colours down the letters."""
    lines = text.split("\n")
    boxes = [font.getbbox(l) for l in lines]
    asc, desc = font.getmetrics()
    lh = asc + desc + spacing
    w = max(b[2] for b in boxes) + 40
    h = lh * len(lines) + 40
    mask = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(mask)
    for i, l in enumerate(lines):
        d.text((w / 2, 20 + i * lh), l, font=font, fill=255, anchor="ma")
    m = np.asarray(mask).astype(np.float32) / 255
    col = np.tile(np.array(fill, np.float32), (h, w, 1)) if not callable(fill) else None
    if col is None:
        ramp = fill(asc + desc)
        col = np.zeros((h, w, 3), np.float32)
        for i in range(len(lines)):
            col[20 + i * lh:20 + i * lh + asc + desc] = ramp[:, None]
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if shadow:
        sh = np.asarray(mask.filter(ImageFilter.GaussianBlur(5))).astype(np.float32) / 255
        sh = np.clip(sh * 2.2, 0, 1)
        out = Image.fromarray(np.dstack([np.zeros((h, w, 3)), sh * 215]).astype(np.uint8), "RGBA")
        out = Image.alpha_composite(Image.new("RGBA", (w, h), (0, 0, 0, 0)), out)
        out = out.transform(out.size, Image.AFFINE, (1, 0, -2, 0, 1, -3))
    top = Image.fromarray(np.dstack([col, m * 255]).astype(np.uint8), "RGBA")
    return Image.alpha_composite(out, top), mask


def gold_ramp(n):
    stops = [(0.0, (255, 240, 200)), (0.30, (254, 231, 179)), (0.55, (246, 205, 134)), (0.80, (225, 159, 75)), (1.0, (176, 110, 40))]
    t = np.linspace(0, 1, n)
    return np.stack([np.interp(t, [s[0] for s in stops], [s[1][k] for s in stops]) for k in range(3)], 1).astype(np.float32)


def put(layer, cx, top):
    canvas.paste(layer, (round(cx - layer.width / 2), round(top - 20)), layer)


# title: sized to span what Derethee's does (about 870 px), gilded, with a bevel
size = 150
while ImageFont.truetype(FONT_B, size).getlength(TITLE) > 870:
    size -= 2
# A title with a descender (the q of "Harlequin") reaches down into the tagline at that size: "the tagline is running over
# the bottom of the title a bit" (the user, 2026-12-01). Such a title sits TITLE_UP higher and is made smaller until its
# lowest ink clears the tagline's tallest letters by 6 px (they top out at y 118) [mine].
TITLE_UP = 0
def _title_bottom(sz, up):
    f = ImageFont.truetype(FONT_B, sz)
    c = f.getbbox("M")
    return 62 - up - (c[1] + c[3]) / 2 + f.getbbox(TITLE)[3]
if _title_bottom(size, 0) > 112:
    TITLE_UP = 8
    while _title_bottom(size, TITLE_UP) > 112:
        size -= 2
tf = ImageFont.truetype(FONT_B, size)
asc, desc = tf.getmetrics()
layer, mask = text_layer(TITLE, tf, gold_ramp)
m = np.asarray(mask).astype(np.float32) / 255
hi = np.clip(m - np.roll(np.roll(m, 2, 0), 2, 1), 0, 1)           # light on the upper left edges
lo = np.clip(m - np.roll(np.roll(m, -2, 0), -2, 1), 0, 1)         # shade on the lower right
la = np.asarray(layer).astype(np.float32)
la[..., :3] = np.clip(la[..., :3] + 70 * hi[..., None] - 85 * lo[..., None], 0, 255)
layer = Image.fromarray(la.astype(np.uint8), "RGBA")
title_cx = 1147
cap = tf.getbbox("M")
put(layer, title_cx, 62 - TITLE_UP - (cap[1] + cap[3]) / 2)      # the capitals' middle at y 62, as on the plate
# tagline between its two gems
gf = ImageFont.truetype(FONT_R, 44)
layer, _ = text_layer(TAGLINE, gf, (243, 230, 186))
tw = gf.getlength(TAGLINE)
gb = gf.getbbox("x")
put(layer, title_cx, 137 - (gb[1] + gb[3]) / 2)
# its two gems, drawn: a crimson stone (#C6131C) set in a gold diamond, at 4x and reduced
gs = Image.new("RGBA", (W * 4, 80 * 4), (0, 0, 0, 0))
gd = ImageDraw.Draw(gs)
for gx in (title_cx - tw / 2 - 36, title_cx + tw / 2 + 36):
    cx, cy = gx * 4, 40 * 4
    for r, colr in ((15, (236, 190, 110, 255)), (11, (60, 20, 8, 255)), (9, GEM + (255,))):
        gd.polygon([(cx, cy - r * 4), (cx + r * 4, cy), (cx, cy + r * 4), (cx - r * 4, cy)], fill=colr)
    gd.polygon([(cx, cy - 7 * 4), (cx + 3 * 4, cy - 2 * 4), (cx, cy - 1 * 4), (cx - 5 * 4, cy - 2 * 4)], fill=(255, 120, 120, 255))
gs = gs.resize((W, 80), Image.LANCZOS)
canvas = canvas.convert("RGBA")
canvas.alpha_composite(gs, (0, 137 - 40))
canvas = canvas.convert("RGB")

# ------------------------------------------------------------------------------------------------ items and labels
# one size for every label: 47 px, smaller only where a line would not fit its panel with 25 px either side [mine]
ls = 47
while any(ImageFont.truetype(FONT_R, ls).getlength(line) > (x1 - x0) - 50
          for (_, _, label, _), ((x0, _, x1, _), _) in zip(ITEMS, PANELS) for line in label.split("\n")):
    ls -= 1
lf, nf = ImageFont.truetype(FONT_R, ls), ImageFont.truetype(FONT_I, round(ls * 0.72))
# one line spacing for every label: 8 px tighter than the font's, opened as far as any label needs to keep its lines'
# ink 4 px apart [mine]
sp = max(clear_spacing(label, lf, -8, 4) for _, _, label, _ in ITEMS)
for (slug, icon, label, note), ((x0, y0, x1, y1), rule) in zip(ITEMS, PANELS):
    layer, _ = text_layer(label, lf, CREAM, spacing=sp)
    lines = label.count("\n") + 1
    asc, desc = lf.getmetrics()
    text_h = (asc + desc + sp) * lines
    note_h = sum(nf.getmetrics()) if note else 0
    text_top = rule - 16 - text_h - note_h
    put(layer, (x0 + x1) / 2, text_top)
    if note:
        note_layer, _ = text_layer(note, nf, (226, 206, 160))
        put(note_layer, (x0 + x1) / 2, text_top + text_h + 2)
    # an icon name with a folder is read from art/<folder>/ (e.g. art/container-icon/); the cover shows worn items only,
    # never the bag (the user, 2026-12-03)
    im = Image.open(ROOT / "projects" / slug / ("art" if "/" in icon else "art/icon") / (icon + ".png")).convert("RGBA")
    im = im.crop(im.getchannel("A").getbbox())
    room_w, room_h = (x1 - x0) - 70, (text_top - 6) - (y0 + 22)
    s = min(room_w / im.width, room_h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    canvas.paste(im, (round((x0 + x1) / 2 - im.width / 2), round(y0 + 22 + (room_h - im.height) / 2)), im)

# ------------------------------------------------------------------------------------------------ the leader line
# From a gold dot on her crop top to the tall panel's left edge, drawn at 4x and reduced.
S = 4
ov = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
d = ImageDraw.Draw(ov)
p0 = [float(v) for v in DOT.split(",")]
p3 = (644.0, 440.0 if len(ITEMS) != 4 else (PANELS[0][0][1] + PANELS[0][0][3]) / 2)   # the main panel's left edge
p1, p2 = (p0[0] + 120, p0[1] - 10), (p3[0] - 110, p3[1] + 5)
pts = [tuple(S * ((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * e) for a, b, c, e in zip(p0, p1, p2, p3))
       for t in np.linspace(0, 1, 200)]
d.line(pts, fill=(246, 205, 134, 255), width=3 * S, joint="curve")
r = 8 * S
d.ellipse((p0[0] * S - r, p0[1] * S - r, p0[0] * S + r, p0[1] * S + r), fill=(240, 190, 90, 255), outline=(120, 70, 20, 255), width=S)
d.ellipse((p0[0] * S - r * .45 - S * 2, p0[1] * S - r * .45 - S * 2, p0[0] * S + r * .1 - S * 2, p0[1] * S + r * .1 - S * 2), fill=(255, 240, 200, 255))
r = 4 * S
d.ellipse((p3[0] * S - r, p3[1] * S - r, p3[0] * S + r, p3[1] * S + r), fill=(246, 205, 134, 255))
ov = ov.resize((W, H), Image.LANCZOS)
glow = ov.filter(ImageFilter.GaussianBlur(3))
canvas = canvas.convert("RGBA")
canvas.alpha_composite(Image.fromarray((np.asarray(glow) * np.array([0, 0, 0, 0.6])).astype(np.uint8) + np.array([20, 10, 0, 0], np.uint8), "RGBA"))
canvas.alpha_composite(ov)
OUT.parent.mkdir(parents=True, exist_ok=True)
canvas.convert("RGB").save(OUT, optimize=True)
print(f"OUT {OUT} {canvas.size} {OUT.stat().st_size / 1e6:.2f} MB; title {size} px; tagline {TAGLINE!r}")
small = ROOT / SPEC["small"] if "out" not in OPT else OUT.with_name(OUT.stem + "-320.png")
small.parent.mkdir(parents=True, exist_ok=True)
canvas.convert("RGB").resize((320, 180), Image.LANCZOS).save(small)   # mod.io's smallest copy, to look at; art/modio holds one file only
