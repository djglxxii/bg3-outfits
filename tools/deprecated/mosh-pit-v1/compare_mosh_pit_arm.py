"""The right forearm beside the turnaround's (wraps stage 3): each picture turned so the forearm runs straight up, at one
scale (the turnaround's scaled by hand length, 194 mm against the body's 192.5), the fingertips level, with lines every
2 cm from the fingertip and the body's elbow and wrist joints marked. The arm's axis and fingertip are read off each
picture's silhouette (its main direction, and the point furthest along it), so the turnaround's lower-hanging arm and the
body's compare along the arm, not by height.

Made for the forearm strap, 2026-11-28: by the wrist and the glove's cuff the strap read 1.7-2.7 cm below the elbow
joint; straightened and set fingertip to fingertip, the turnaround puts its centre 0.2 cm below, on the joint.

  python tools/compare_mosh_pit_arm.py <front panel>[,<front panel>...] <03-turnaround.png> <out.png> [label|label...]
      [--side=left] [--height=<mm of arm shown, 480>] [--width=<mm, 170>]

--width widens the window for an upper arm: it leaves the forearm's line by the elbow's bend (HUM_F's 19 degrees,
about 10 cm sideways 30 cm above the elbow).

--side=left reads her left arm (the turnaround's front view, picture right), both pictures mirrored to read as a right arm.

The front panels come from render_mosh_pit_review.py --panels=arm or wrap (panel_00.png, 0.5 mm a pixel).
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

POS = [a for a in sys.argv[1:] if not a.startswith("--")]
OPTS = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
RENDER = [Path(p) for p in POS[0].split(",")]
REF = Path(POS[1])
OUT = Path(POS[2])
LABELS = POS[3].split("|") if len(POS) > 3 else ["Model"] * len(RENDER)
LEFT = OPTS.get("side", "right") == "left"       # her left arm: both pictures mirrored, to read as a right arm
R_MMPX = 0.5                                     # the render's front panel: 0.56 m over 1120 px
T_MMPX = 2.339 * 192.5 / 194                     # the turnaround, scaled by hand length
OUT_MMPX = 0.5
WIN_W, WIN_H, FOOT = float(OPTS.get("width", 170)), float(OPTS.get("height", 480)), 12.0   # mm: the window, and room
                                                                                       # below the fingertip
PROJ = (0.801 ** 2 + 0.531 ** 2) ** 0.5              # the forearm as the front view shows it (its axis -0.801, 0.275, -0.531)
ELBOW_MM, WRIST_MM = (192.5 + 236.2) * PROJ, 192.5 * PROJ   # the body's joints from the fingertip, as the picture shows them


def silhouette(a, bg, tol=45):
    return np.abs(a.astype(int) - np.asarray(bg, int)).sum(axis=2) > tol


def axis_and_tip(mask, mmpx, guess=None):
    ys, xs = np.nonzero(mask)
    P = np.c_[xs, ys].astype(float)
    for _ in range(3):
        sel = P if guess is None else P[np.linalg.norm(P - guess[0], axis=1) * mmpx < 300]
        sel = sel if guess is None else sel[((sel - guess[0]) @ -guess[1]) * mmpx > 60]
        c = sel.mean(axis=0)
        u, s, vt = np.linalg.svd(sel - c, full_matrices=False)
        d = vt[0]
        if d[1] < 0:                              # point down the arm, toward the hand (down the picture)
            d = -d
        tip = P[np.argmax((P - c) @ d)]
        guess = (tip, d)
    return tip, d


def straighten(img, tip, d, mmpx):
    """The picture turned about the fingertip so the arm runs up, scaled to OUT_MMPX, cropped to the window."""
    W, H = int(WIN_W / OUT_MMPX), int(WIN_H / OUT_MMPX)
    up = -d                                       # toward the elbow
    side = np.array([-up[1], up[0]])
    # output pixel (i, j): mm right of the axis x = (i - W/2) * OUT, mm from the fingertip s = (H - FOOT/OUT - j) * OUT
    jj, ii = np.mgrid[0:H, 0:W]
    x = (ii - W / 2) * OUT_MMPX
    s = (H - FOOT / OUT_MMPX - jj) * OUT_MMPX
    src = tip[None, None, :] + (s[..., None] * up + x[..., None] * side) / mmpx
    a = np.asarray(img)
    sx = np.clip(np.round(src[..., 0]).astype(int), 0, a.shape[1] - 1)
    sy = np.clip(np.round(src[..., 1]).astype(int), 0, a.shape[0] - 1)
    out = a[sy, sx]
    return Image.fromarray(out.astype(np.uint8))


ref = Image.open(REF).convert("RGB")
if LEFT:
    ref = ref.transpose(Image.FLIP_LEFT_RIGHT)    # the front view's left arm now at x 1148-1403
ra = np.asarray(ref)
win = np.zeros(ra.shape[:2], bool)
z = lambda h_cm: int(347 + (1057 - (h_cm * 10 - 6.8)) / 2.339)       # noqa: E731
if LEFT:
    win[z(152):z(95), 1148:1403] = True
else:
    win[z(140):z(95), 0:235] = True
tmask = silhouette(ra, ra[z(140) + 3, 3]) & win
t_tip, t_d = axis_and_tip(tmask, T_MMPX)
t_img = straighten(ref.resize((ref.width * 4, ref.height * 4), Image.LANCZOS), t_tip * 4, t_d, T_MMPX / 4)
panels = [("Turnaround (front)", t_img)]
for path, lab in zip(RENDER, LABELS):
    im = Image.open(path).convert("RGB")
    if LEFT:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    a = np.asarray(im)
    m = silhouette(a, a[3, 3])
    tip, d = axis_and_tip(m, R_MMPX)
    panels.append((lab, straighten(im, tip, d, R_MMPX)))
    print("OUT", lab, "axis", d.round(3), "tip", tip)
print("OUT turnaround axis", t_d.round(3), "tip", t_tip)

try:
    font = ImageFont.truetype("arial.ttf", 20)
    small = ImageFont.truetype("arial.ttf", 15)
except OSError:
    font = small = ImageFont.load_default()
W, H = panels[0][1].size
LM, TM, GAP = 64, 40, 10
sheet = Image.new("RGB", (LM + len(panels) * (W + GAP), TM + H + 70), (24, 24, 28))
dr = ImageDraw.Draw(sheet)
for c, (lab, im) in enumerate(panels):
    x0 = LM + c * (W + GAP)
    sheet.paste(im, (x0, TM))
    dr.text((x0 + 4, 10), lab, fill=(235, 235, 235), font=font)
for cm in range(0, int(WIN_H / 10), 2):
    y = TM + H - FOOT / OUT_MMPX - cm * 10 / OUT_MMPX
    for c in range(len(panels)):
        x0 = LM + c * (W + GAP)
        for xx in range(x0, x0 + W, 12):
            dr.line([(xx, y), (xx + 5, y)], fill=(255, 140, 60) if cm % 10 == 0 else (150, 110, 80), width=1)
    dr.text((6, y - 9), f"{cm} cm", fill=(255, 170, 120), font=small)
for name, mm in (("elbow", ELBOW_MM), ("wrist", WRIST_MM)):
    y = TM + H - FOOT / OUT_MMPX - mm / OUT_MMPX
    for c in range(1, len(panels)):
        x0 = LM + c * (W + GAP)
        dr.line([(x0, y), (x0 + W, y)], fill=(90, 200, 255), width=2)
        dr.text((x0 + W - 110, y - 20), f"body's {name}", fill=(120, 210, 255), font=small)
dr.text((6, TM + H + 8), "Each arm turned so the forearm runs up, fingertips level, both at 0.5 mm a pixel (the turnaround scaled "
        "by hand length).", fill=(190, 190, 190), font=small)
dr.text((6, TM + H + 30), "Dashed lines: distance from the fingertip along the arm as the picture shows it. Blue: the body's "
        "elbow and wrist joints.", fill=(190, 190, 190), font=small)
sheet.save(OUT)
print("OUT", OUT, sheet.size)
