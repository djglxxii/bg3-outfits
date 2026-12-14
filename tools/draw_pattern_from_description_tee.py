"""Check and draw the tailor's tee pattern (docs/pattern-from-description/tee-pattern.md)."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
A = [(0, 0), (9.0, -0.15), (14.0, -0.30), (17.0, -0.30), (18.6, -0.15), (19.6, 0.0), (19.3, 2.0), (19.05, 4.0), (18.85, 6.0), (18.75, 8.1), (18.9, 10.1), (19.2, 11.1),
     (19.45, 13.9), (19.9, 15.8), (20.2, 17.7), (20.35, 19.7), (20.9, 20.9), (21.7, 21.8), (22.5, 22.5), (10.0, 25.0), (22.7, 26.3), (23.0, 27.7), (23.5, 29.3), (23.8, 31.5),
     (21.8, 31.65), (19.9, 32.3), (18.3, 33.6), (17.2, 35.6), (16.5, 38.3), (16.25, 41.5), (16.3, 44.8), (16.6, 47.4), (17.3, 49.5), (10.0, 51.9), (0, 32.5)]
B = [(0, 0), (10.0, 0.0), (15.0, 0.15), (18.0, 0.5), (19.6, 1.0), (20.5, 1.55), (19.2, 3.3), (18.1, 5.2), (17.4, 7.1), (16.8, 9.0), (16.5, 10.9), (16.6, 11.8),
     (16.6, 14.8), (16.93, 16.8), (17.22, 18.8), (17.42, 20.8), (18.1, 22.8), (19.4, 24.6), (20.6, 26.4), (21.2, 28.3),
     (19.8, 29.0), (18.6, 30.8), (17.6, 33.0), (16.9, 35.6), (16.5, 38.5), (16.4, 41.5), (16.6, 44.3), (17.3, 46.4), (10.0, 48.8), (9.4, 47.9), (8.3, 47.0), (6.0, 46.0), (3.0, 45.45), (0, 45.3)]
C = [(16.0, 0), (14.2, 0.62), (12.6, 1.65), (11.0, 3.09), (9.5, 4.9), (7.6, 7.61), (6.0, 10.9), (3.9, 13.17), (1.9, 14.19), (0, 14.4), (-1.6, 13.9), (-3.4, 12.6), (-5.2, 10.6),
     (-6.8, 8.0), (-7.4, 6.9), (-8.1, 5.4), (-9.2, 3.3), (-10.2, 1.8), (-11.3, 0.7), (-12.6, 0), (-12.2, -2.0), (15.6, -2.0)]
D = [(0, 0), (61.9, 0), (57.2, 2.5), (61.9, 5.0), (0, 5.0), (4.7, 2.5)]
FD = [(7.0, 1.5), (5.0, 11.1), (5.08, 14.1), (5.25, 16.1), (5.55, 18.1), (6.05, 20.1), (6.68, 22.3), (7.0, 23.4), (7.32, 22.3), (7.95, 20.1), (8.45, 18.1), (8.75, 16.1), (8.92, 14.1), (9.0, 11.1)]
BD = [(8.5, 4.8), (7.5, 11.8), (8.5, 24.8), (9.5, 11.8)]
L = lambda P: float(np.sum(np.linalg.norm(np.diff(np.array(P, float), axis=0), axis=1)))
i = A.index; j = B.index; c = C.index
print("shoulder  front %.2f back %.2f (stated 7.69)" % (L(A[i((17.3, 49.5)):i((10.0, 51.9)) + 1]), L(B[j((17.3, 46.4)):j((10.0, 48.8)) + 1])))
fu = L(A[i((19.2, 11.1)):i((22.5, 22.5)) + 1]) + L(A[i((22.7, 26.3)):i((23.8, 31.5)) + 1])
print("side, underarm to waist  front %.2f (17.61) back %.2f (17.55)" % (fu, L(B[j((16.6, 11.8)):j((21.2, 28.3)) + 1])))
print("side, waist to hem  front %.2f (11.20) back %.2f (11.22)" % (L(A[i((19.6, 0.0)):i((19.2, 11.1)) + 1]), L(B[j((20.5, 1.55)):j((16.6, 11.8)) + 1])))
print("armhole front %.2f (22.49) cap front %.2f (22.53)" % (L(A[i((23.8, 31.5)):i((17.3, 49.5)) + 1]), L(C[:c((0, 14.4)) + 1])))
print("armhole back %.2f (19.79) cap back %.2f (19.76)" % (L(B[j((21.2, 28.3)):j((17.3, 46.4)) + 1]), L(C[c((0, 14.4)):c((-12.6, 0)) + 1])))
print("bust dart legs %.2f %.2f; sleeve underseams %.2f %.2f" % (L([(22.5, 22.5), (10.0, 25.0)]), L([(10.0, 25.0), (22.7, 26.3)]), L([(16.0, 0), (15.6, -2.0)]), L([(-12.6, 0), (-12.2, -2.0)])))
print("V edge %.2f (21.83); back neck half %.2f (11.05); neckline whole %.1f (65.8); band %.1f" % (L([(10.0, 51.9), (0, 32.5)]), L(B[j((10.0, 48.8)):]), 2 * (L([(10.0, 51.9), (0, 32.5)]) + L(B[j((10.0, 48.8)):])), 61.9))
print("sleeve opening %.1f (27.8) band 25.5; bicep %.1f" % (15.6 + 12.2, 16 + 12.6))
def w(P, y, lo, hi):   # x of the side seam at height y, between point indexes
    seg = np.array(P[lo:hi + 1]); return float(np.interp(y, seg[:, 1], seg[:, 0]))
print("girths: bust (front y 31.5, back 28.3) %.1f | waist %.1f | hem %.1f" % (2 * (23.8 + 21.2), 2 * (19.2 - 4.0 + 16.6 - 2.0), 2 * (19.6 + 20.5)))
# heights: front hem at 112 -> y = h - 112; back y likewise
print("front: underarm at height %.1f, shoulder point %.1f, neck edge %.1f, V point %.1f, waist notch %.1f" % (112 + 31.5 - 3.8, 112 + 49.5 - 3.8, 112 + 51.9 - 3.8, 112 + 32.5, 112 + 11.1))
print("back: underarm %.1f, shoulder point %.1f, neck edge %.1f, CB neck %.1f, waist notch %.1f" % (112 + 28.3, 112 + 46.4, 112 + 48.8, 112 + 45.3, 112 + 11.8))
if len(sys.argv) > 1:
    k = 12; W, H = 2000, 860; im = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(im)
    f = ImageFont.truetype("arial.ttf", 18); fb = ImageFont.truetype("arialbd.ttf", 24)
    d.text((W / 2, 24), "Close-fitting V-neck tee, Body Type 1: the tailor's flat pieces (finished size)", font=fb, fill="black", anchor="mm")
    base = 740
    def piece(P, cx, mirror=True, fill="#d5d5d2", y0=0):
        P = np.array(P, float); full = np.vstack([P, np.c_[-P[::-1, 0], P[::-1, 1]]]) if mirror else P
        d.polygon([(cx + x * k, base - (y - y0) * k) for x, y in full], fill=fill, outline="#333333", width=3)
    def dart(P, cx):
        for sgn in (1, -1): d.line([(cx + sgn * x * k, base - y * k) for x, y in P + [P[0]]], fill="#aa3333", width=2)
    cx = 40 + 23.8 * k; piece(A, cx); dart(FD, cx)
    for sgn in (1, -1): d.line([(cx + sgn * 22.5 * k, base - 22.5 * k), (cx + sgn * 10 * k, base - 25 * k), (cx + sgn * 22.7 * k, base - 26.3 * k)], fill="#aa3333", width=2)
    d.text((cx, base + 14), "A front, cut 1 on the fold\nred: darts", font=f, fill="black", anchor="ma", align="center")
    cx2 = cx + 23.8 * k + 60 + 21.2 * k; piece(B, cx2); dart(BD, cx2); d.text((cx2, base + 14), "B back, cut 1 on the fold", font=f, fill="black", anchor="ma")
    cx3 = cx2 + 21.2 * k + 60 + 12.6 * k
    for n, yb in ((0, 0), (1, 22)):
        Cp = [((x if n == 0 else -x), y) for x, y in C]; off = cx3 + (0 if n == 0 else 3.4 * k)
        d.polygon([(off + x * k, base - (y + 2 + yb) * k) for x, y in Cp], fill="#d5d5d2", outline="#333333", width=3)
    d.text((cx3 + 20, base + 14), "C sleeve, a mirrored pair", font=f, fill="black", anchor="ma")
    x0 = cx3 + 16 * k + 70
    d.polygon([(x0 + y * k, base - x * k * 0.93) for x, y in D], fill="#2f55a4", outline="#1a2f5c", width=2); d.text((x0 + 30, base + 14), "D neckband\n61.9 x 5.0\n(folds to 2.5)", font=f, fill="black", anchor="ma", align="center")
    for n in (0, 1):
        xe = x0 + 130 + n * 90; d.rectangle([xe, base - 25.5 * k, xe + 5 * k, base], fill="#2f55a4", outline="#1a2f5c", width=2)
    d.text((x0 + 130 + 78, base + 14), "E sleeve bands\n25.5 x 5.0", font=f, fill="black", anchor="ma", align="center")
    d.line([(40, 70), (40 + 10 * k, 70)], fill="black", width=4); d.text((40 + 10 * k + 10, 70), "10 cm", font=f, fill="black", anchor="lm")
    im.save(sys.argv[1])
