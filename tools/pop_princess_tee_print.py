"""Pop Princess crop tee: the chest print's artwork, "CHARISMA" over a larger "20" (the user, 2026-12-03: "That's see
what you can do with 'Charisma 20'").

Writes projects/pop-princess-clothes/art/print/charisma20.npz: masks in millimetres on the tee's front, x across (her left
+) and z up, for tools/texture_pop_princess_clothes.py --print=<variant> to lay on by front projection:
  fill     the letters, rounded (bubble lettering: Inter Black, swelled and rounded)
  crown    a small crown over the "20" (variant C)
  extent   x0, x1, z0, z1 (mm), px_per_mm
Plus a preview PNG beside it (metadata stripped).

The space, measured on the tee's front (bake-4096.npz, 2026-12-03): the cloth is flat (y 158-166 mm) from x -80 to +80 and
z 1352 to 1405, bridging the bust; above 1410 it turns back toward the neckline; the hem is at 1347 in the middle. So the
print fits a box 130 x 55 mm centred at x 0, from z 1357 up [mine: 10 mm clear of the hem].

The font is Inter (SIL Open Font License 1.1), shipped with Blender (tools/external/.../datafiles/fonts/Inter.woff2):
its letters are drawn into a texture, which the OFL allows.

  python tools/pop_princess_tee_print.py [--layout=line|stack] [--text="CHA 20"] [--word=CHARISMA --num=20]
"line" (the default since the user's "you could shorten it to 'CHA'") is one line, "stack" the word over the number.
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OPT = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
FONT = next((ROOT / "tools/external").glob("blender-*/*/datafiles/fonts/Inter.woff2"))
OUT = ROOT / "projects/pop-princess-clothes/art/print"
PX = 20                                     # px per mm
BOX = dict(width=128.0, z0=1394.0, word_cap=18.0, num_cap=24.0, gap=9.0)   # mm [mine, inside the measured space]
SWELL, ROUND = 0.9, 0.7                     # mm the letters grow by, and the radius their corners round to [mine]


def text_mask(text, cap_mm, track_mm):
    """One line of Inter Black, cap height cap_mm, letters track_mm apart beyond their own advance: a float mask."""
    size = 400
    f = ImageFont.truetype(str(FONT), size)
    f.set_variation_by_axes([32, 900])                          # optical size, weight Black
    cap = f.getbbox("H")[3] - f.getbbox("H")[1]
    scale = cap_mm * PX / cap
    f = ImageFont.truetype(str(FONT), round(size * scale))
    f.set_variation_by_axes([32, 900])
    widths = [f.getlength(ch) for ch in text]
    track = track_mm * PX
    W = int(sum(widths) + track * (len(text) - 1) + 8 * PX)
    H = int(cap_mm * PX * 1.6 + 8 * PX)
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    x = 4 * PX
    top = f.getbbox("H")[1]
    for ch, w in zip(text, widths):
        d.text((x, 4 * PX - top), ch, font=f, fill=255)
        x += w + track
    a = np.asarray(im, np.float32) / 255
    ys, xs = np.nonzero(a > 0.5)
    return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def swell(a, grow_mm, round_mm):
    """Bubble letters: grow by grow_mm, then round every corner (blur by round_mm, threshold at the middle)."""
    pad = int((grow_mm + round_mm) * PX) + 4
    im = Image.fromarray((np.pad(a, pad) * 255).astype(np.uint8))
    r = int(grow_mm * PX)
    im = im.filter(ImageFilter.MaxFilter(2 * (r // 2) + 1)) if r >= 1 else im
    im = im.filter(ImageFilter.GaussianBlur(round_mm * PX))
    b = np.asarray(im, np.float32) / 255
    return np.clip((b - 0.5) * 6 + 0.5, 0, 1)                    # a soft edge about 1/6 of the rounding wide


def crown(w_mm, h_mm):
    """A small crown: a band and three points, each tipped with a ball, rounded."""
    W, H = int(w_mm * PX), int(h_mm * PX)
    im = Image.new("L", (W + 4 * PX, H + 4 * PX), 0)
    d = ImageDraw.Draw(im)
    o = 2 * PX
    band = 0.28 * H
    pts = [(0, H), (0, 0.35 * H), (0.25 * W, 0.62 * H), (0.5 * W, 0.12 * H), (0.75 * W, 0.62 * H), (W, 0.35 * H), (W, H)]
    d.polygon([(o + x, o + y) for x, y in pts], fill=255)
    r = 0.075 * W
    for x, y in ((0, 0.35 * H), (0.5 * W, 0.12 * H), (W, 0.35 * H)):
        d.ellipse((o + x - r, o + y - r, o + x + r, o + y + r), fill=255)
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(0.35 * PX)), np.float32) / 255
    a = np.clip((a - 0.5) * 6 + 0.5, 0, 1)
    # the band's line: a groove across, where a crown's rim meets its points
    yb = int(o + H - band)
    a[yb - PX // 3:yb + PX // 3, :] *= 0.35
    ys, xs = np.nonzero(a > 0.05)
    return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def tiara(w_mm, h_mm, line_mm=1.5):
    """A princess's tiara, seen from the front (the user, 2026-12-03: "the crown is a King's crown. Can you do a tiara
    with white puff print"): a band curving up at its ends, a tall pointed arch in the middle, a smaller round arch each
    side and a little one at each end, all drawn as lines; a gem on each arch's top and a drop in the middle arch."""
    S = 4                                                          # drawn 4x over, then reduced: smooth curves
    W, H, o = int(w_mm * PX * S), int(h_mm * PX * S), int(2 * PX * S)
    im = Image.new("L", (W + 2 * o, H + 2 * o), 0)
    d = ImageDraw.Draw(im)
    lw = int(line_mm * PX * S)

    def pt(x, y):                                                  # x 0..1 across, y 0..1 up
        return (o + x * W, o + (1 - y) * H)

    def stroke(points):                                            # a round nib stamped along the path: no joint spikes
        q = np.array(points, np.float64)
        seg = np.linalg.norm(np.diff(q, axis=0), axis=1)
        s_ = np.concatenate([[0], np.cumsum(seg)])
        r = lw / 2
        for t in np.arange(0, s_[-1] + 1e-9, max(r / 4, 1.0)):
            x_, y_ = np.interp(t, s_, q[:, 0]), np.interp(t, s_, q[:, 1])
            d.ellipse((x_ - r, y_ - r, x_ + r, y_ + r), fill=255)

    def base(x):
        return 0.10 + 0.16 * (2 * x - 1) ** 2

    xs = np.linspace(0, 1, 200)
    stroke([pt(x, base(x)) for x in xs])
    arches = [(0.03, 0.15, 0.40, 2.0), (0.15, 0.38, 0.62, 2.0), (0.38, 0.62, 0.86, 1.25), (0.62, 0.85, 0.62, 2.0),
              (0.85, 0.97, 0.40, 2.0)]                            # from, to, height, shape (2 round, near 1 pointed)
    r_gem = 1.15 * PX * S
    for a, b, top, k in arches:
        m, half = (a + b) / 2, (b - a) / 2
        t = np.linspace(-1, 1, 160)
        x = m + t * half
        y = base(x) + (top - base(x)) * (1 - np.abs(t) ** k)
        stroke([pt(*q) for q in zip(x, y)])
        gx, gy = pt(m, top)
        r = r_gem * (1.35 if k < 1.5 else 1.0)
        d.ellipse((gx - r, gy - r - r * 1.1, gx + r, gy + r - r * 1.1), fill=255)
    cx, cy = pt(0.5, 0.44)                                         # the drop in the middle arch
    rr = 1.6 * PX * S
    d.ellipse((cx - rr, cy - rr * 0.2, cx + rr, cy + rr * 1.8), fill=255)
    d.polygon([(cx - rr * 0.92, cy + rr * 0.4), (cx, cy - rr * 1.5), (cx + rr * 0.92, cy + rr * 0.4)], fill=255)
    im = im.resize((im.width // S, im.height // S), Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255
    ys, xs_ = np.nonzero(a > 0.05)
    return a[ys.min():ys.max() + 1, xs_.min():xs_.max() + 1]


def place(canvas, m, cx, top):
    h, w = m.shape
    x0, y0 = int(round(cx - w / 2)), int(round(top))
    canvas[y0:y0 + h, x0:x0 + w] = np.maximum(canvas[y0:y0 + h, x0:x0 + w], m)


LINE = dict(text="CHA 20", cap=32.0, width=140.0, track=3.4, crown_w=22.0, crown_h=14.0, tilt=-14.0,
            tiara_w=38.0, tiara_h=17.0, tiara_tilt=-9.0)                                                      # mm [mine]


def main_line():
    """The user, 2026-12-03: "you could shorten it to 'CHA'" (the stat block's abbreviation). One line, "CHA 20", much
    bigger letters (28 mm cap) than the stacked version, a crown tipped onto the "C"."""
    text = OPT.get("text", LINE["text"])
    t = swell(text_mask(text, LINE["cap"] - 2 * SWELL, LINE["track"]), SWELL, ROUND)
    k = min(1.0, LINE["width"] * PX / t.shape[1])
    if k < 0.98:
        t = np.asarray(Image.fromarray((t * 255).astype(np.uint8)).resize((round(t.shape[1] * k), round(t.shape[0] * k)),
                                                                          Image.LANCZOS), np.float32) / 255
    c_only = swell(text_mask(text[0], LINE["cap"] - 2 * SWELL, 0), SWELL, ROUND)
    c_w = c_only.shape[1] * k
    topper = OPT.get("topper", "tiara")
    cr = tiara(LINE["tiara_w"], LINE["tiara_h"]) if topper == "tiara" else crown(LINE["crown_w"], LINE["crown_h"])
    tilt = LINE["tiara_tilt"] if topper == "tiara" else LINE["tilt"]
    c_arr = np.asarray(Image.fromarray((cr * 255).astype(np.uint8)).rotate(-tilt, expand=True,
                                                                           resample=Image.BICUBIC), np.float32) / 255
    Wc = t.shape[1] + 20 * PX
    Hc = t.shape[0] + c_arr.shape[0] + 4 * PX
    fill = np.zeros((Hc, Wc), np.float32)
    crown_m = np.zeros_like(fill)
    top = Hc - 2 * PX - t.shape[0]
    place(fill, t, Wc / 2, top)
    left = Wc / 2 - t.shape[1] / 2
    if topper == "tiara":
        # the user, 2026-12-03: "have the tiara overlap the top of the 'C' as if resting on a head", "make it gold": gold
        # foil (the crown's mask, Metal_Primary), its band down across the C's top
        place(crown_m, c_arr, left + 0.50 * c_w, top - 0.50 * c_arr.shape[0])
    else:
        place(crown_m, c_arr, left + 0.48 * c_w, top - 0.62 * c_arr.shape[0])       # its band on the "C"'s top
    return finish(fill, crown_m, f"{text} ({topper})")


def main():
    if OPT.get("layout", "line") == "line":
        return main_line()
    word, num = OPT.get("word", "CHARISMA"), OPT.get("num", "20")
    w = swell(text_mask(word, BOX["word_cap"] - 2 * SWELL, 2.9), SWELL, ROUND)
    n = swell(text_mask(num, BOX["num_cap"] - 2 * SWELL, 3.2), SWELL, ROUND)
    k = BOX["width"] * PX / w.shape[1]                          # the word sets the width
    if abs(k - 1) > 0.02:
        w = np.asarray(Image.fromarray((w * 255).astype(np.uint8)).resize((round(w.shape[1] * k), round(w.shape[0] * k)),
                                                                          Image.LANCZOS), np.float32) / 255
    cr = crown(0.36 * n.shape[1] / PX, 0.36 * n.shape[0] / PX)
    gap = int(BOX["gap"] * PX)
    Wc = int(BOX["width"] * PX + 10 * PX)
    Hc = w.shape[0] + gap + n.shape[0] + 4 * PX
    fill = np.zeros((Hc, Wc), np.float32)
    place(fill, w, Wc / 2, 2 * PX)
    place(fill, n, Wc / 2, 2 * PX + w.shape[0] + gap)
    # the crown sits tilted on the "2"'s shoulder, as if tossed on, its own mask
    crown_m = np.zeros_like(fill)
    c_img = Image.fromarray((cr * 255).astype(np.uint8)).rotate(12, expand=True, resample=Image.BICUBIC)
    c_arr = np.asarray(c_img, np.float32) / 255
    two_left = Wc / 2 - n.shape[1] / 2
    cy = 2 * PX + w.shape[0] + gap - 0.66 * c_arr.shape[0]            # its band resting on the "2"
    place(crown_m, c_arr, two_left + 0.20 * n.shape[1], max(cy, 0))
    return finish(fill, crown_m, f"{word} {num}")


def finish(fill, crown_m, label):
    ys, xs = np.nonzero((fill > 0.02) | (crown_m > 0.02))
    fill, crown_m = fill[ys.min():ys.max() + 1, xs.min():xs.max() + 1], crown_m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    hmm, wmm = fill.shape[0] / PX, fill.shape[1] / PX
    nz = np.nonzero(fill > 0.02)[0]
    letters_bottom = (fill.shape[0] - nz.max()) / PX                # mm from the art's bottom to the letters' bottom
    z0 = BOX["z0"] - letters_bottom
    extent = np.array([-wmm / 2, wmm / 2, z0, z0 + hmm, PX], np.float64)
    OUT.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(OUT / "charisma20.npz", fill=(fill * 255).astype(np.uint8), crown=(crown_m * 255).astype(np.uint8),
                        extent=extent)
    prev = np.full(fill.shape + (3,), (241, 120, 171), np.float32)
    for m, col in ((fill, (245, 244, 242)), (crown_m, (250, 214, 92))):
        prev = prev * (1 - m[..., None]) + np.array(col, np.float32) * m[..., None]
    path = OUT / "charisma20-preview.png"
    Image.fromarray(prev.astype(np.uint8)).save(path)
    subprocess.run([sys.executable, str(ROOT / "outfit.py"), "strip-metadata", str(path)], check=True, capture_output=True)
    print(f"OUT {label}: {wmm:.1f} x {hmm:.1f} mm, z {z0:.1f}-{z0 + hmm:.1f} (letters from {BOX['z0']}), wrote {OUT}")


if __name__ == "__main__":
    main()
