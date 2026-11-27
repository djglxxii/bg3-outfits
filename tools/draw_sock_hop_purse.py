"""Sock Hop Outfit: the layout sketch of its container icon, a 1950s handbag with a poodle on it (projects/sock-hop/icon-brief.md).

  python tools/draw_sock_hop_purse.py [--variant=mint|blue|yellow]

The user (2026-11-27): "for the container let's go with a period-correct purse that has a little poodle emblem on it".
Writes to projects/sock-hop/review/:
  - purse-sketch.png: the three colours side by side, each with its 64 px copy in the bag's dusty pink slot frame
    (#CE84A2, docs/windows-workflow.md "Container frame");
  - purse-layout.png (the chosen variant, with the outfit coming out of it) and its 64 px copy, and purse-emblem.png (the
    poodle alone), 1024 x 1024 on transparency.
Drawn here from shapes: no picture is read. They show an image model where things go, how large they are and their
colours; they are not the icon. The bag is a structured top-handle frame bag with a kiss-lock clasp, as handbags were in
the 1950s; the poodle a felt appliqué in the dress's pink, as poodle skirts carried them, with a rhinestone collar. Its
colours are mine (pastels of the period, chosen to stand apart from the dress's pink, black and white and from the slot's
pink frame); the clothes' are the items' rendered ones (tools/render_sock_hop_icon_refs.py).
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "projects/sock-hop/review"
S = 2                                           # drawn at twice the size
N = 1024 * S
VARIANTS = dict(mint=("#8ED3BD", "#5FA992", "#C4EEE0"), blue=("#9EC4E8", "#6C93BC", "#D3E6F7"),
                yellow=("#F1D98A", "#C3A653", "#FBEFC4"))          # body, shade, highlight [mine]
GOLD, GOLD_DARK, GOLD_LIGHT = "#D8B45C", "#94722C", "#F7E3A6"
TOP, FUR, FUR_SHADE, SKIRT, DOT, PATENT, SOCK = "#F7BCCB", "#ECE6E6", "#BDB5B8", "#383637", "#F5AEBE", "#1D1D1D", "#F4F4F4"
POODLE, POODLE_DARK, FELT_EDGE, COLLAR, GEM = "#F5AEBE", "#C0607F", "#FFF4F6", "#1E1A1C", "#FFFFFF"
FRAME_PINK, SLOT = "#CE84A2", "#2B2523"
OPT = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def spline(pts, closed=True, n=14):
    p, out, m = np.array(pts, float), [], len(pts)
    for i in range(m if closed else m - 1):
        a, b, c, d = (p[(i + k) % m] if closed else p[min(max(i + k, 0), m - 1)] for k in (-1, 0, 1, 2))
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not closed:
        out.append(p[-1])
    return [(float(x) * S, float(y) * S) for x, y in out]


def poly(d, pts, fill, outline=None, w=0, closed=True):
    q = spline(pts, closed)
    d.polygon(q, fill=fill)
    if outline:
        d.line(q + q[:1], fill=outline, width=int(w * S), joint="curve")


def oval(d, x, y, rx, ry, fill, outline=None, w=0):
    d.ellipse([(x - rx) * S, (y - ry) * S, (x + rx) * S, (y + ry) * S], fill=fill, outline=outline, width=int(w * S))


def line(d, pts, w, fill):
    q = spline(pts, closed=False)
    d.line(q, fill=fill, width=int(w * S), joint="curve")
    for x, y in (q[0], q[-1]):
        d.ellipse([x - w * S / 2, y - w * S / 2, x + w * S / 2, y + w * S / 2], fill=fill)


BODY = [(262, 452), (512, 444), (762, 452), (818, 600), (858, 800), (846, 902), (782, 940), (512, 950), (242, 940), (178, 902),
        (166, 800), (206, 600)]
EMBLEM = (512, 712, 300)                        # centre, and the width of the drawing: 200 units


def poodle(img, cx, cy, w, edge=True):
    """A pom-pom poodle in profile, facing left (as the skirt's), in 200 units across: felt, with a darker stitched outline,
    a pale felt edge round it and a rhinestone collar."""
    k = w / 200.0
    d = ImageDraw.Draw(img)

    def at(x, y):
        return cx + x * k, cy + y * k
    legs = [((-38, 18), (-42, 72)), ((-16, 18), (-14, 72)), ((44, 12), (38, 72)), ((64, 12), (70, 72))]
    for grow, fill in ((9, FELT_EDGE), (3.5, POODLE_DARK), (0, POODLE)):    # each shape grown by `grow` px: edge, stitch, felt
        if fill == FELT_EDGE and not edge:
            continue
        g = grow / k                            # in 200-unit space
        for (x0, y0), (x1, y1) in legs:
            line(d, [at(x0, y0), at(x1, y1)], (11 + 2 * g) * k, fill)
            oval(d, *at(x1, y1 + 4), (12 + g) * k, (10 + g) * k, fill)
        line(d, [at(70, -18), at(80, -40), at(88, -58)], (8 + 2 * g) * k, fill)      # the tail and its pom
        oval(d, *at(90, -66), (14 + g) * k, (14 + g) * k, fill)
        poly(d, [at(-10, -8), at(20, -4), at(50, -8), at(52, 14), at(20, 12), at(-10, 16)], fill) if not g else \
            poly(d, [at(-10, -8 - g), at(20, -4 - g), at(50, -8 - g), at(52, 14 + g), at(20, 12 + g), at(-10, 16 + g)], fill)
        oval(d, *at(56, -2), (24 + g) * k, (22 + g) * k, fill)                       # the hip pom
        oval(d, *at(-28, -6), (34 + g) * k, (36 + g) * k, fill)                      # the chest's mane
        line(d, [at(-32, -24), at(-44, -58)], (24 + 2 * g) * k, fill)                # the neck
        oval(d, *at(-54, -70), (22 + g) * k, (20 + g) * k, fill)                     # the head
        oval(d, *at(-50, -94), (17 + g) * k, (14 + g) * k, fill)                     # the topknot
        poly(d, [at(-68, -78 - g), at(-104 - g, -68 - g), at(-106 - g, -58 + g), at(-68, -56 + g)], fill)   # the muzzle
        oval(d, *at(-40, -60), (11 + g) * k, (22 + g) * k, fill)                     # the ear
    oval(d, *at(-62, -76), 4.5 * k, 4.5 * k, COLLAR)                                 # the eye
    oval(d, *at(-104, -64), 5 * k, 5 * k, COLLAR)                                    # the nose
    line(d, [at(-50, -30), at(-38, -26), at(-24, -30)], 8 * k, COLLAR)               # the collar, on the neck under the ear
    for t in (0.2, 0.5, 0.8):
        oval(d, *at(-50 + 26 * t, -30 + 4 * np.sin(np.pi * t)), 2.8 * k, 2.8 * k, GEM)


def contents(img):
    """The outfit coming out of the open top: the pink top with its fur collar on the left, a fold of the polka-dot skirt in
    the middle, one Mary Jane in its white sock on the right, its toe out over the rim."""
    d = ImageDraw.Draw(img)
    poly(d, [(250, 470), (268, 360), (330, 318), (420, 306), (500, 324), (540, 380), (548, 470)], TOP)         # the top
    for i, x in enumerate(np.linspace(272, 520, 15)):                                                       # its fur roll
        y = 330 - 22 * np.sin(np.pi * (x - 272) / 248) + 6 * (i % 2)
        oval(d, x, y, 26, 21, FUR_SHADE)
        oval(d, x - 2, y - 3, 23, 18, FUR)
    poly(d, [(470, 470), (488, 380), (540, 336), (612, 322), (676, 350), (712, 410), (720, 470)], SKIRT)     # the skirt
    for x0, y0 in ((520, 360), (560, 340), (600, 350), (640, 340), (540, 400), (580, 385), (620, 395), (660, 385), (690, 420),
                   (510, 440), (560, 430), (600, 438), (645, 428)):
        oval(d, x0, y0, 9, 8, DOT)
    mary_jane(d, 586, 446, 16)


def mary_jane(d, x0, y0, deg, k=1.0):
    """One Mary Jane in its sock, in profile: heel at (x0, y0), toe turned `deg` degrees up from pointing right."""
    c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg))

    def at(pts):
        return [(x0 + k * (x * c - y * s), y0 - k * (x * s + y * c)) for x, y in pts]
    poly(d, at([(28, 135), (24, 200), (60, 214), (104, 206), (118, 112), (60, 104)]), SOCK, "#BDBDBD", 2)   # the sock
    for t in np.linspace(0, 1, 7):                                                                     # its lace ruffle
        x, y = 22 + 90 * t, 170 + 8 * np.sin(np.pi * t)
        p = at([(x, y)])[0]
        oval(d, *p, 13 * k, 11 * k, SOCK, "#C8C8C8", 1.5)
    poly(d, at([(0, 4), (52, 4), (58, 28), (122, 24), (236, 12), (252, 24), (246, 46), (214, 72), (150, 96), (118, 108),
                (60, 112), (22, 134), (2, 120), (-2, 70)]), PATENT, "#000000", 2)                        # upper, heel, sole
    line(d, at([(10, 6), (52, 6)]), 6, "#3A3A3A")                                                       # the heel's tread
    line(d, at([(126, 22), (238, 12)]), 6, "#3A3A3A")                                                   # the platform's edge
    line(d, at([(60, 114), (92, 112), (120, 108)]), 14, PATENT)                                        # the strap
    line(d, at([(70, 122), (110, 116)]), 3, "#5A5A5A")
    bx, by = at([(66, 112)])[0]
    d.rectangle([(bx - 9 * k) * S, (by - 9 * k) * S, (bx + 9 * k) * S, (by + 9 * k) * S], outline=GOLD, width=int(4 * k * S))
    for x, y in at([(200, 50), (170, 70)]):                                                            # patent highlights
        oval(d, x, y, 12 * k, 5 * k, "#8C8C8C")


def bag(img, body, shade, light, stuff=True):
    d = ImageDraw.Draw(img)
    line(d, [(300, 450), (318, 250), (400, 150), (512, 128), (624, 150), (706, 250), (724, 450)], 34, shade)     # the handle
    line(d, [(300, 450), (318, 250), (400, 150), (512, 128), (624, 150), (706, 250), (724, 450)], 26, body)
    line(d, [(268, 440), (380, 380), (512, 366), (644, 380), (756, 440)], 16, GOLD_DARK)                       # back jaw (open)
    if stuff:
        contents(img)
    poly(d, BODY, body)
    # shading: darker toward the bottom and the right, a highlight down the upper left
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).polygon(spline(BODY), fill=255)
    dark = Image.new("RGBA", img.size, rgb(shade) + (0,))
    yy = np.arange(img.size[1])[:, None] / S
    xx = np.arange(img.size[0])[None, :] / S
    a = np.clip((yy - 640) / 300, 0, 1) * 150 + np.clip((xx - 640) / 220, 0, 1) * 90
    dark.putalpha(Image.fromarray(np.minimum(a * (np.asarray(mask) > 0), 200).astype(np.uint8)))
    img.alpha_composite(dark)
    hl = Image.new("RGBA", img.size, rgb(light) + (0,))
    b = np.exp(-(((xx - 290) / 60) ** 2 + ((yy - 600) / 130) ** 2)) * 150
    hl.putalpha(Image.fromarray((b * (np.asarray(mask) > 0)).astype(np.uint8)))
    img.alpha_composite(hl)
    d = ImageDraw.Draw(img)
    line(d, [(186, 920), (512, 934), (838, 920)], 3, shade)                                                 # the base seam
    line(d, [(262, 452), (512, 444), (762, 452)], 22, GOLD_DARK)                                            # the front jaw
    line(d, [(264, 448), (512, 440), (760, 448)], 14, GOLD)
    line(d, [(300, 444), (512, 437), (724, 444)], 4, GOLD_LIGHT)
    for x, y in ((262, 452), (762, 452)):                                                                   # hinges
        oval(d, x, y, 18, 18, GOLD, GOLD_DARK, 3)
    oval(d, 490, 380, 21, 21, GOLD, GOLD_DARK, 3)                                                           # the kiss-lock,
    oval(d, 534, 430, 21, 21, GOLD, GOLD_DARK, 3)                                                           # open
    for x, y in ((484, 373), (528, 423)):
        oval(d, x, y, 6, 6, GOLD_LIGHT)
    poodle(img, *EMBLEM)


def canvas():
    return Image.new("RGBA", (N, N), (0, 0, 0, 0))


def small(img, n=64):
    return img.resize((n, n), Image.LANCZOS)


def save(img, name):
    big = img.resize((1024, 1024), Image.LANCZOS)
    big.save(OUT / f"{name}.png")
    return big


def slot(icon64):
    """The 64 px icon in a dark slot with the container's dusty pink frame, as the inventory draws a bag."""
    t = Image.new("RGBA", (72, 72), rgb(SLOT) + (255,))
    ImageDraw.Draw(t).rectangle([0, 0, 71, 71], outline=rgb(FRAME_PINK), width=3)
    t.alpha_composite(icon64, (4, 4))
    return t


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    names = list(VARIANTS)
    sheet = Image.new("RGB", (len(names) * 760, 1000), (28, 26, 26))
    d = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("segoeui.ttf", 34)
    except OSError:
        font = ImageFont.load_default()
    for i, key in enumerate(names):
        img = canvas()
        bag(img, *VARIANTS[key])
        big = img.resize((720, 720), Image.LANCZOS)
        panel = Image.new("RGBA", (720, 720), (44, 40, 38, 255))
        panel.alpha_composite(big)
        sheet.paste(panel.convert("RGB"), (i * 760 + 20, 70))
        d.text((i * 760 + 24, 18), f"{i + 1}  {key}", fill=(235, 235, 235), font=font)
        s64 = small(img)
        sl = slot(s64)
        sheet.paste(sl.convert("RGB"), (i * 760 + 40, 820))
        sheet.paste(slot(s64).resize((144, 144), Image.NEAREST).convert("RGB"), (i * 760 + 160, 812))
        d.text((i * 760 + 330, 860), "64 px, in the bag's slot", fill=(200, 200, 200), font=font)
    sheet.save(OUT / "purse-sketch.png")
    key = OPT.get("variant", "mint")
    img = canvas()
    bag(img, *VARIANTS[key])
    save(img, "purse-layout").resize((64, 64), Image.LANCZOS).save(OUT / "purse-layout-64.png")
    em = canvas()
    poodle(em, 512, 540, 760)
    save(em, "purse-emblem")
    print("wrote", OUT / "purse-sketch.png", "and the", key, "layout")


if __name__ == "__main__":
    main()
