"""Check and draw the plain tee with the bust divided at the armpit (docs/pattern-from-description/tee-pattern-6.md)."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
FH = [(0, 0), (3, 0.15), (7, 0.9), (11, 2.1), (14, 3.15), (16.9, 4.4)]
FS = [(16.9, 4.4), (15.9, 9.75), (19.9, 15.3), (28.0, 26.6)]
FAH = [(28.0, 26.6), (26.3, 27.6), (23.6, 28.3), (21.1, 29.6), (19.2, 31.6), (17.95, 34.1), (17.3, 36.8), (17.2, 39.3), (17.60, 41.54)]
FSH = [(17.60, 41.54), (9.71, 45.73)]; FV = [(9.71, 45.73), (0, 27.83)]
BH = [(0, 0), (10, 0), (14, 0.2), (17.6, 0.9)]
BS = [(17.6, 0.9), (15.5, 5.83), (15.54, 12.7), (15.6, 24.7)]
BAH = [(15.6, 24.7), (16.4, 24.8), (17.2, 25.2), (18.1, 26.6), (18.45, 28.8), (18.2, 31.5), (17.75, 34.5), (17.7, 37.2), (18.11, 39.51)]
BSH = [(18.11, 39.51), (9.82, 42.86)]; BN = [(9.82, 42.86), (9.3, 41.8), (8.1, 40.95), (6.0, 40.15), (3.0, 39.65), (0, 39.5)]
BC = [(0, 0), (1.9, 0.8), (4.2, 2.4), (6.6, 4.6), (9.0, 6.6), (11.3, 7.8), (13.5, 8.0)]
FC = [(13.5, 8.0), (16.0, 7.9), (18.6, 7.5), (21.2, 6.6), (23.8, 5.1), (26.3, 3.2), (29.0, 0.9), (31.6, 0)]
C = BC + FC[1:] + [(31.3, -1.0), (0.3, -1.0)]
D = [(0, 0), (57.3, 0), (52.9, 2.5), (57.3, 5.0), (0, 5.0), (4.4, 2.5)]
A = FH + FS[1:] + FAH[1:] + FSH[1:] + FV[1:]; B = BH + BS[1:] + BAH[1:] + BSH[1:] + BN[1:]
L = lambda P: float(np.sum(np.linalg.norm(np.diff(np.array(P, float), axis=0), axis=1)))
for n, v, st in (("shoulder, front", L(FSH), 8.94), ("shoulder, back", L(BSH), 8.94), ("side underarm-ease notch, front", L(FS[2:]), 13.9), ("same, back", L(BS[2:]), 12.0),
                 ("side ease notch-waist, front", L(FS[1:3]), 6.84), ("same, back", L(BS[1:3]), 6.87), ("side waist-hem, front", L(FS[:2]), 5.44), ("same, back", L(BS[:2]), 5.36),
                 ("front armhole", L(FAH), 20.7), ("front cap", L(FC), 20.3), ("back armhole", L(BAH), 16.4), ("back cap", L(BC), 16.05), ("sleeve underarm", L([(31.6, 0), (31.3, -1.0)]), 1.04),
                 ("V edge", L(FV), 20.36), ("back neck, whole", 2 * L(BN), 21.9), ("sleeve edge", 31.0, 31.0), ("band mitre end", L([(57.3, 0), (52.9, 2.5)]), None), ("hem front half", L(FH), None), ("hem back half", L(BH), None)):
    print("%-32s %6.2f %s" % (n, v, ("(stated %.2f, off %+.2f)" % (st, v - st)) if st else ""))
print("bust at the underarm: front %.1f back %.1f total %.1f (stated 57.9 / 31.2 / 89.1); waist %.1f (64.2)... hem %.1f (70.4)" % (2 * 28.0, 2 * 15.6, 2 * (28.0 + 15.6), 2 * (15.9 + 15.5), 2 * (16.9 + 17.6)))
print("neckline %.2f on a band of 57.3" % (2 * L(FV) + 2 * L(BN)))
if len(sys.argv) > 1:
    k = 12; W, H = 2050, 760; im = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(im)
    f = ImageFont.truetype("arial.ttf", 18); fb = ImageFont.truetype("arialbd.ttf", 24)
    d.text((W / 2, 24), "Plain V-neck T-shirt, third draft: side seams at the armpit, so a wide front and a narrow back", font=fb, fill="black", anchor="mm")
    base = 660
    def piece(P, cx):
        P = np.array(P, float); full = np.vstack([P, np.c_[-P[::-1, 0], P[::-1, 1]]])
        d.polygon([(cx + x * k, base - y * k) for x, y in full], fill="#d5d5d2", outline="#333333", width=3)
    cx = 40 + 28 * k; piece(A, cx); d.text((cx, base + 14), "A front, cut 1 on the fold", font=f, fill="black", anchor="ma")
    cx2 = cx + 28 * k + 40 + 18.5 * k; piece(B, cx2); d.text((cx2, base + 14), "B back, cut 1 on the fold", font=f, fill="black", anchor="ma")
    x3 = cx2 + 18.5 * k + 50
    for n, yb in ((0, 1), (1, 15)):
        d.polygon([(x3 + (x if n == 0 else 31.6 - x) * k, base - (y + yb) * k) for x, y in C], fill="#d5d5d2", outline="#333333", width=3)
    d.text((x3 + 15.8 * k, base + 14), "C sleeve, a mirrored pair", font=f, fill="black", anchor="ma")
    x0 = x3 + 31.6 * k + 50
    d.polygon([(x0 + y * k, base - x * k * 0.85) for x, y in D], fill="#2f55a4", outline="#1a2f5c", width=2); d.text((x0 + 30, base + 14), "D neckband\n57.3 x 5.0", font=f, fill="black", anchor="ma", align="center")
    for n in (0, 1):
        xe = x0 + 110 + n * 80; d.rectangle([xe, base - 28.5 * k, xe + 5 * k, base], fill="#2f55a4", outline="#1a2f5c", width=2)
    d.text((x0 + 110 + 70, base + 14), "E sleeve bands\n28.5 x 5.0", font=f, fill="black", anchor="ma", align="center")
    d.line([(40, 70), (40 + 10 * k, 70)], fill="black", width=4); d.text((40 + 10 * k + 10, 70), "10 cm", font=f, fill="black", anchor="lm")
    im.save(sys.argv[1])
