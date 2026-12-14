"""Check and draw the tailor's corrected tee pattern (docs/pattern-from-description/tee-pattern-2.md), and overlay the first."""
import sys, importlib.util, io, contextlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont
A = [(0, 0), (9.0, -0.15), (14.0, -0.30), (17.0, -0.30), (18.6, -0.15), (19.6, 0.0), (19.3, 2.0), (19.05, 4.0), (18.85, 6.0), (18.75, 8.1), (18.9, 10.1), (19.2, 11.1),
     (19.55, 12.1), (20.05, 13.4), (20.6, 15.1), (21.25, 17.0), (21.95, 18.9), (22.8, 20.7), (24.0, 22.5), (10.0, 24.65), (24.0, 26.8), (24.35, 28.5), (24.6, 30.3), (24.8, 32.0),
     (22.6, 32.12), (20.6, 32.6), (18.9, 33.6), (17.75, 34.9), (17.2, 36.1), (16.5, 38.8), (16.25, 42.0), (16.3, 45.3), (16.6, 47.9), (17.3, 50.0), (10.5, 52.24), (0, 33.0)]
B = [(0, 0), (10.0, 0.0), (15.0, 0.15), (18.0, 0.5), (19.6, 1.0), (20.5, 1.55), (19.2, 3.3), (18.1, 5.2), (17.4, 7.1), (16.8, 9.0), (16.5, 10.9), (16.6, 11.8),
     (16.6, 14.8), (16.93, 16.8), (17.22, 18.8), (17.5, 20.8), (18.3, 22.9), (19.3, 24.9), (20.0, 26.8), (20.2, 28.85),
     (19.15, 29.35), (18.25, 30.75), (17.5, 32.9), (16.9, 35.6), (16.5, 38.5), (16.4, 41.5), (16.6, 44.3), (17.3, 46.4), (10.5, 48.64), (9.85, 47.75), (8.75, 46.85), (7.2, 46.1), (5.0, 45.6), (2.5, 45.36), (0, 45.3)]
C = [(19.1, 0), (16.95, 0.52), (15.04, 1.38), (13.13, 2.58), (11.34, 4.08), (11.07, 4.35), (9.07, 6.34), (7.16, 9.08), (4.66, 10.98), (2.27, 11.83), (0, 12.0), (-1.75, 11.58), (-3.72, 10.5),
     (-5.70, 8.83), (-7.45, 6.67), (-8.33, 5.38), (-8.87, 4.5), (-10.08, 2.75), (-11.17, 1.5), (-12.38, 0.58), (-13.8, 0), (-12.8, -2.0), (18.1, -2.0)]
D = [(0, 0), (63.7, 0), (59.1, 2.5), (63.7, 5.0), (0, 5.0), (4.6, 2.5)]
FDi = [(5.0, 11.1), (5.08, 14.1), (5.15, 16.1), (5.3, 18.1), (5.6, 20.1), (6.15, 22.3), (7.0, 23.7)]
FDo = [(9.0, 11.1), (8.92, 14.1), (8.85, 16.1), (8.7, 18.1), (8.4, 20.1), (7.85, 22.3), (7.0, 23.7)]
FD = [(7.0, 1.5)] + FDi + FDo[-2::-1]
BD = [(8.5, 4.8), (7.5, 11.8), (8.5, 24.8), (9.5, 11.8)]
L = lambda P: float(np.sum(np.linalg.norm(np.diff(np.array(P, float), axis=0), axis=1)))
i = A.index; j = B.index; c = C.index
rows = [("shoulder", L(A[i((17.3, 50.0)):i((10.5, 52.24)) + 1]), 7.16, L(B[j((17.3, 46.4)):j((10.5, 48.64)) + 1]), 7.16),
        ("side, underarm to waist", L(A[i((19.2, 11.1)):i((24.0, 22.5)) + 1]) + L(A[i((24.0, 26.8)):i((24.8, 32.0)) + 1]), 17.69, L(B[j((16.6, 11.8)):j((20.2, 28.85)) + 1]), 17.64),
        ("side, waist to hem", L(A[i((19.6, 0.0)):i((19.2, 11.1)) + 1]), 11.20, L(B[j((20.5, 1.55)):j((16.6, 11.8)) + 1]), 11.22),
        ("front armhole / cap", L(A[i((24.8, 32.0)):i((17.3, 50.0)) + 1]), 23.42, L(C[:c((0, 12.0)) + 1]), 23.39),
        ("back armhole / cap", L(B[j((20.2, 28.85)):j((17.3, 46.4)) + 1]), 18.82, L(C[c((0, 12.0)):c((-13.8, 0)) + 1]), 18.85),
        ("underarm to notch, front", L(A[i((24.8, 32.0)):i((17.2, 36.1)) + 1]), 9.29, L(C[:c((11.07, 4.35)) + 1]), 9.29),
        ("underarm to notch, back", L(B[j((20.2, 28.85)):j((16.9, 35.6)) + 1]), 7.87, L(C[c((-8.33, 5.38)):c((-13.8, 0)) + 1]), 7.87),
        ("sleeve underseam", L([(19.1, 0), (18.1, -2.0)]), 2.24, L([(-13.8, 0), (-12.8, -2.0)]), 2.24),
        ("bust dart legs", L([(24.0, 22.5), (10.0, 24.65)]), 14.16, L([(10.0, 24.65), (24.0, 26.8)]), 14.16),
        ("front fisheye, upper legs", L(FDi), 12.94, L(FDo), 12.94),
        ("front fisheye, lower legs", L([(7.0, 1.5), (5.0, 11.1)]), 9.81, L([(7.0, 1.5), (9.0, 11.1)]), 9.81),
        ("back fisheye, upper legs", L([(7.5, 11.8), (8.5, 24.8)]), 13.04, L([(9.5, 11.8), (8.5, 24.8)]), 13.04),
        ("back fisheye, lower legs", L([(8.5, 4.8), (7.5, 11.8)]), 7.07, L([(8.5, 4.8), (9.5, 11.8)]), 7.07)]
worst = 0
for n, a, sa, b, sb in rows:
    worst = max(worst, abs(a - sa), abs(b - sb)); print("%-28s %6.2f (stated %5.2f)  %6.2f (stated %5.2f)  pair differs %.2f" % (n, a, sa, b, sb, abs(a - b)))
print("worst difference from a stated length: %.3f" % worst)
V = L([(10.5, 52.24), (0, 33.0)]); bn = L(B[j((10.5, 48.64)):])
print("V edge %.2f (21.92); back neck %.2f (23.03); neckline %.2f (66.87); band %.1f = %.0f%%; band parts %.2f / %.2f" % (V, 2 * bn, 2 * (V + bn), 63.7, 6370 / (2 * (V + bn)), 21.26, 42.45 - 21.26))
print("mitre ends %.2f; sleeve opening %.1f (30.9), band 27.8 = %.0f%%; bicep %.1f (32.9)" % (L([(63.7, 0), (59.1, 2.5)]), 18.1 + 12.8, 2780 / 30.9, 19.1 + 13.8))
sx = lambda P, y, lo, hi: float(np.interp(y, np.array(P[lo:hi + 1])[:, 1], np.array(P[lo:hi + 1])[:, 0]))
fw = lambda P, y: float(np.interp(y, [p[1] for p in P], [p[0] for p in P]))
print("girths: underarm %.1f (90.0) | waist %.1f (59.6) | hem %.1f (80.2)" % (2 * (24.8 + 20.2), 2 * (19.2 - 4.0 + 16.6 - 2.0), 2 * (19.6 + 20.5)))
# underbust, height 132: back y = 20; front y = 20 below the dart (the dart takes 4.3 of length above it)
fx = sx(A, 20.0, 11, 18); bx = sx(B, 20.0, 11, 19); fd = fw(FDo, 20.0) - fw(FDi, 20.0); bd = 2 * (1 - (20 - 11.8) / 13.0)
print("underbust (y 20): front half %.2f less dart %.2f, back half %.2f less dart %.2f -> girth %.1f (stated about 73.6, body 72.9)" % (fx, fd, bx, bd, 2 * (fx - fd + bx - bd)))
print("front heights (hem 112, dart 4.3 closed): underarm %.1f, shoulder point %.1f, neck edge %.1f, V point %.1f" % (112 + 32.0 - 4.3, 112 + 50.0 - 4.3, 112 + 52.24 - 4.3, 112 + 33.0 - 4.3))
print("back heights: underarm %.1f, shoulder point %.1f, neck edge %.1f, CB neck %.1f" % (112 + 28.85, 112 + 46.4, 112 + 48.64, 112 + 45.3))
print("front length CF over bust to height 152 level: %.1f ; shoulder slope %.3f front, %.3f back" % (50.0 - 0, (52.24 - 50.0) / 6.8, (48.64 - 46.4) / 6.8))
if len(sys.argv) > 1:
    spec = importlib.util.spec_from_file_location("t1", __file__.replace("tee2", "tee"))
    t1 = importlib.util.module_from_spec(spec); argv = sys.argv; sys.argv = argv[:1]
    with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(t1)
    sys.argv = argv
    k = 12; W, H = 2000, 880; im = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(im)
    f = ImageFont.truetype("arial.ttf", 18); fb = ImageFont.truetype("arialbd.ttf", 24)
    d.text((W / 2, 24), "Close-fitting V-neck tee: the corrected pattern (grey), with the first pattern's outline in orange", font=fb, fill="black", anchor="mm")
    base = 760
    def piece(P, cx, old, mirror=True):
        P = np.array(P, float); full = np.vstack([P, np.c_[-P[::-1, 0], P[::-1, 1]]]) if mirror else P
        d.polygon([(cx + x * k, base - y * k) for x, y in full], fill="#d5d5d2", outline="#333333", width=3)
        O = np.array(old, float); fo = np.vstack([O, np.c_[-O[::-1, 0], O[::-1, 1]]]) if mirror else O
        d.line([(cx + x * k, base - y * k) for x, y in np.vstack([fo, fo[:1]])], fill="#e07a10", width=2)
    def dart(P, cx):
        for sgn in (1, -1): d.line([(cx + sgn * x * k, base - y * k) for x, y in P + [P[0]]], fill="#aa3333", width=2)
    cx = 40 + 24.8 * k; piece(A, cx, t1.A); dart(FD, cx)
    for sgn in (1, -1): d.line([(cx + sgn * 24.0 * k, base - 22.5 * k), (cx + sgn * 10 * k, base - 24.65 * k), (cx + sgn * 24.0 * k, base - 26.8 * k)], fill="#aa3333", width=2)
    d.text((cx, base + 14), "A front, cut 1 on the fold\nred: darts", font=f, fill="black", anchor="ma", align="center")
    cx2 = cx + 24.8 * k + 60 + 21.2 * k; piece(B, cx2, t1.B); dart(BD, cx2); d.text((cx2, base + 14), "B back, cut 1 on the fold", font=f, fill="black", anchor="ma")
    cx3 = cx2 + 21.2 * k + 60 + 13.8 * k
    for n, yb in ((0, 2), (1, 24)):
        s = 1 if n == 0 else -1; off = cx3 + (0 if n == 0 else 5.3 * k)
        d.polygon([(off + s * x * k, base - (y + yb) * k) for x, y in C], fill="#d5d5d2", outline="#333333", width=3)
        d.line([(off + s * x * k, base - (y + yb) * k) for x, y in t1.C + t1.C[:1]], fill="#e07a10", width=2)
    d.text((cx3 + 30, base + 14), "C sleeve, a mirrored pair", font=f, fill="black", anchor="ma")
    x0 = cx3 + 19.1 * k + 70
    d.polygon([(x0 + y * k, base - x * k * 0.93) for x, y in D], fill="#2f55a4", outline="#1a2f5c", width=2); d.text((x0 + 30, base + 14), "D neckband\n63.7 x 5.0\n(was 61.9)", font=f, fill="black", anchor="ma", align="center")
    for n in (0, 1):
        xe = x0 + 130 + n * 90; d.rectangle([xe, base - 27.8 * k, xe + 5 * k, base], fill="#2f55a4", outline="#1a2f5c", width=2)
    d.text((x0 + 130 + 78, base + 14), "E sleeve bands\n27.8 x 5.0\n(was 25.5)", font=f, fill="black", anchor="ma", align="center")
    d.line([(40, 70), (40 + 10 * k, 70)], fill="black", width=4); d.text((40 + 10 * k + 10, 70), "10 cm", font=f, fill="black", anchor="lm")
    im.save(sys.argv[1])
