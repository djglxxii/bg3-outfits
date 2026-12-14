"""Check and draw the plain (dartless) tee pattern (docs/pattern-from-description/tee-pattern-4.md)."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
SIDE = [(22.5, 26.35), (22.4, 24.38), (21.5, 22.42), (20.25, 20.45), (19.0, 18.48), (18.0, 16.52), (17.0, 14.56), (16.1, 12.60), (15.4, 10.63), (15.25, 9.65), (15.35, 8.67), (16.1, 6.70), (17.1, 4.73), (18.15, 2.76), (19.25, 0.80)]
HEM = [(19.25, 0.80), (18.4, 0.36), (17.4, 0.12), (16.2, 0.02), (15.0, 0), (0, 0)]
FV = [(0, 30.8), (7.9, 42.0), (8.45, 42.9), (8.9, 43.8), (9.25, 44.75), (9.5, 45.75), (9.67, 46.75)]
FSH = [(9.67, 46.75), (17.5, 42.25)]
FAH = [(17.5, 42.25), (16.95, 40.5), (16.7, 38.5), (16.6, 36.5), (16.6, 34.5), (16.7, 32.5), (17.0, 30.6), (17.6, 29.0), (18.6, 27.7), (19.9, 26.8), (21.2, 26.43), (22.5, 26.35)]
BN = [(0, 42.1), (4.0, 42.1), (7.0, 42.17), (8.6, 42.35), (9.5, 42.75), (10.0, 43.3)]
BSH = [(10.0, 43.3), (18.3, 41.0)]
BAH = [(18.3, 41.0), (17.8, 39.0), (17.45, 37.0), (17.3, 35.0), (17.3, 33.0), (17.5, 31.0), (17.95, 29.3), (18.75, 27.95), (20.0, 26.9), (21.25, 26.47), (22.5, 26.35)]
BC = [(17.15, 3.2), (15.44, 4.24), (13.72, 5.12), (12.0, 5.86), (10.21, 6.47), (8.58, 6.90), (6.86, 7.25), (5.15, 7.48), (3.43, 7.62), (1.72, 7.69), (0, 7.7)]
FC = [(0, 7.7), (-1.89, 7.69), (-3.78, 7.62), (-5.67, 7.48), (-7.56, 7.25), (-9.45, 6.90), (-11.34, 6.45), (-11.86, 6.28), (-13.23, 5.86), (-15.12, 5.12), (-17.01, 4.24), (-18.9, 3.2)]
A = FV + FSH[1:] + FAH[1:] + SIDE[1:] + HEM[1:]            # from the V point round to (0, 0)
B = BN + BSH[1:] + BAH[1:] + SIDE[1:] + HEM[1:]
C = [(-15.38, 0), (13.63, 0)] + BC + FC[1:]
D = [(0, 0), (54.1, 0), (50.7, 2.5), (54.1, 5.0), (0, 5.0), (3.4, 2.5)]
L = lambda P: float(np.sum(np.linalg.norm(np.diff(np.array(P, float), axis=0), axis=1)))
for n, v, st in (("front shoulder", L(FSH), 9.03), ("back shoulder", L(BSH), 8.61), ("side seam", L(SIDE), 28.22), ("front armhole", L(FAH), 19.36), ("front cap", L(FC), 19.70),
                 ("back armhole", L(BAH), 17.65), ("back cap", L(BC), 18.02), ("sleeve underarm, back", L([(13.63, 0), (17.15, 3.2)]), 4.76), ("sleeve underarm, front", L([(-18.9, 3.2), (-15.38, 0)]), 4.76),
                 ("sleeve band edge", 13.63 + 15.38, 29.0), ("back neck, whole", 2 * L(BN), 20.68), ("V edge", L(FV), 18.82), ("hem, half", L(HEM), 19.39), ("band mitre end", L([(54.1, 0), (50.7, 2.5)]), 4.25),
                 ("front notch to underarm: armhole", L(FAH[6:]), None), ("front notch to underarm: cap", L(FC[7:]), None), ("back notch to underarm: armhole", L(BAH[5:]), None), ("back notch to underarm: cap", L(BC[:5]), None)):
    print("%-34s %6.2f %s" % (n, v, ("(stated %.2f, off %.2f)" % (st, v - st)) if st else ""))
print("neckline %.2f; band %.1f; band parts V %.2f, back %.2f" % (2 * (L(FV) + L(BN)), 54.1, 18.25, 35.85 - 18.25))
sx = lambda y: float(np.interp(y, [p[1] for p in SIDE[::-1]], [p[0] for p in SIDE[::-1]]))
print("girth by height (hem 114 -> y = h - 114, less the 0.8 lift at the sides):")
for h, st, body in ((140, 90.0, 94.1), (136, 86, 88.0), (132, 76, 72.9), (128, 68, 66.6), (123, 61.0, 61.4), (118, 68.3, 68.9), (114, 77.6, 77.0)):
    y = h - 114 + (0.35 if h < 140 else 0.35); print("  %d: %.1f (stated %s, body %s)" % (h, 4 * sx(min(max(y, 0.8), 26.35)), st, body))
print("waist notch y %.2f -> width x4 = %.1f ; underarm x4 = %.1f ; hem x4 = %.1f ; bicep %.2f" % (9.65, 4 * 15.25, 4 * 22.5, 4 * 19.39, 17.15 + 18.9))
print("heights on paper: side seam 26.35 - 0.8 = %.2f tall for 140 - 114 = 26; front neck point y %.2f, back %.2f; front shoulder tip %.2f, back %.2f" % (25.55, 46.75, 43.3, 42.25, 41.0))
if len(sys.argv) > 1:
    k = 12; W, H = 2000, 760; im = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(im)
    f = ImageFont.truetype("arial.ttf", 18); fb = ImageFont.truetype("arialbd.ttf", 24)
    d.text((W / 2, 24), "Plain V-neck T-shirt, no darts, cut for arms held out: the tailor's flat pieces (finished size)", font=fb, fill="black", anchor="mm")
    base = 660
    def piece(P, cx):
        P = np.array(P, float); full = np.vstack([P, np.c_[-P[::-1, 0], P[::-1, 1]]])
        d.polygon([(cx + x * k, base - y * k) for x, y in full], fill="#d5d5d2", outline="#333333", width=3)
    cx = 40 + 22.5 * k; piece(A, cx); d.text((cx, base + 14), "A front, cut 1 on the fold", font=f, fill="black", anchor="ma")
    cx2 = cx + 45 * k + 50; piece(B, cx2); d.text((cx2, base + 14), "B back, cut 1 on the fold", font=f, fill="black", anchor="ma")
    cx3 = cx2 + 22.5 * k + 50 + 18.9 * k
    for n, yb in ((0, 0), (1, 14)):
        s = 1 if n == 0 else -1; off = cx3 + (0 if n == 0 else -1.75 * k)
        d.polygon([(off + s * x * k, base - (y + yb) * k) for x, y in C], fill="#d5d5d2", outline="#333333", width=3)
    d.text((cx3, base + 14), "C sleeve, a mirrored pair", font=f, fill="black", anchor="ma")
    x0 = cx3 + 17.2 * k + 50
    d.polygon([(x0 + y * k, base - x * k) for x, y in D], fill="#2f55a4", outline="#1a2f5c", width=2); d.text((x0 + 30, base + 14), "D neckband\n54.1 x 5.0", font=f, fill="black", anchor="ma", align="center")
    for n in (0, 1):
        xe = x0 + 110 + n * 80; d.rectangle([xe, base - 26.4 * k, xe + 5 * k, base], fill="#2f55a4", outline="#1a2f5c", width=2)
    d.text((x0 + 110 + 70, base + 14), "E sleeve bands\n26.4 x 5.0", font=f, fill="black", anchor="ma", align="center")
    d.line([(40, 70), (40 + 10 * k, 70)], fill="black", width=4); d.text((40 + 10 * k + 10, 70), "10 cm", font=f, fill="black", anchor="lm")
    im.save(sys.argv[1])
