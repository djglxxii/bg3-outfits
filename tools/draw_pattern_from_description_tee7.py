"""Check and draw the level-hem correction (docs/pattern-from-description/tee-pattern-7.md) over tee-pattern-6."""
import sys, importlib.util, io, contextlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont
spec = importlib.util.spec_from_file_location("t6", __file__.replace("tee7", "tee6")); t6 = importlib.util.module_from_spec(spec); argv = sys.argv; sys.argv = argv[:1]
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(t6)
sys.argv = argv
FH = [(0, 0), (4, 0.05), (8, 0.25), (12, 0.6), (16, 1.15), (19.7, 2.29)]
FS = [(19.7, 2.29), (18.5, 7.6), (21.55, 12.8), (23.85, 16.3), (24.9, 17.8), (25.7, 18.9), (27.3, 21.5), (27.85, 23.26), (28.0, 25.0)]
FAH = [(28.0, 25.0), (26.3, 26.0), (23.6, 26.7), (21.1, 28.0), (19.2, 30.0), (17.95, 32.5), (17.3, 35.2), (17.2, 37.7), (17.60, 39.94)]
FSH = [(17.60, 39.94), (9.71, 44.13)]; FV = [(9.71, 44.13), (0, 26.23)]
BH = [(0, 0), (6, 0), (10, -0.08), (13, -0.1), (15.3, 0.34)]
BS = [(15.3, 0.34), (12.9, 5.13), (14.52, 17.07), (15.6, 25.0)]
BAH = [(15.6, 25.0), (16.4, 25.1), (17.2, 25.5), (18.1, 26.9), (18.45, 29.1), (18.2, 31.8), (17.75, 34.8), (17.7, 37.5), (18.11, 39.81)]
BSH = [(18.11, 39.81), (9.82, 43.16)]; BN = [(9.82, 43.16), (9.3, 42.1), (8.1, 41.25), (6.0, 40.45), (3.0, 39.95), (0, 39.8)]
A = FH + FS[1:] + FAH[1:] + FSH[1:] + FV[1:]; B = BH + BS[1:] + BAH[1:] + BSH[1:] + BN[1:]
sh = lambda P, dy: np.array(P, float) + [0, dy]
print("front upper = third draft - 1.6:", np.allclose(sh(t6.FAH + t6.FSH[1:] + t6.FV[1:], -1.6), FAH + FSH[1:] + FV[1:], atol=0.011),
      "| back upper = third draft + 0.3:", np.allclose(sh(t6.BAH + t6.BSH[1:] + t6.BN[1:], 0.3), BAH + BSH[1:] + BN[1:], atol=0.011))
L = lambda P: float(np.sum(np.linalg.norm(np.diff(np.array(P, float), axis=0), axis=1)))
for n, v, st in (("side underarm-bust notch, front", L(FS[4:]), 8.0), ("same, back", L(BS[2:]), 8.0), ("side bust notch-waist, front", L(FS[1:5]), 12.05), ("same, back", L(BS[1:3]), 12.05),
                 ("side waist-hem, front", L(FS[:2]), 5.44), ("same, back", L(BS[:2]), 5.36), ("hem half, front", L(FH), None), ("hem half, back", L(BH), None)):
    print("%-32s %6.2f %s" % (n, v, ("(stated %.2f, off %+.2f)" % (st, v - st)) if st else ""))
print("widths x2: underarm front %.1f back %.1f = %.1f; waist front %.1f back %.1f = %.1f (stated 63.4); hem ends %.1f, along the hem %.1f (stated 70.5)" % (56.0, 31.2, 87.2, 37.0, 25.8, 62.8, 2 * (19.7 + 15.3), 2 * (L(FH) + L(BH))))
print("front at bust-notch level (y 17.8): %.1f wide; third draft at the same level (y 19.4): %.1f" % (2 * 24.9, 2 * np.interp(19.4, [9.75, 15.3, 26.6], [15.9, 19.9, 28.0])))
if len(sys.argv) > 1:
    k = 14; W, H = 1500, 800; im = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(im)
    f = ImageFont.truetype("arial.ttf", 18); fb = ImageFont.truetype("arialbd.ttf", 24)
    d.text((W / 2, 24), "Plain tee, level-hem correction (grey), with the third draft's outline in orange. Sleeves and bands unchanged.", font=fb, fill="black", anchor="mm")
    base = 740
    def piece(P, cx, old, dy):
        P = np.array(P, float); full = np.vstack([P, np.c_[-P[::-1, 0], P[::-1, 1]]])
        d.polygon([(cx + x * k, base - y * k) for x, y in full], fill="#d5d5d2", outline="#333333", width=3)
        O = np.array(old, float) + [0, dy]; fo = np.vstack([O, np.c_[-O[::-1, 0], O[::-1, 1]]])
        d.line([(cx + x * k, base - y * k) for x, y in np.vstack([fo, fo[:1]])], fill="#e07a10", width=2)
    cx = 40 + 29 * k; piece(A, cx, t6.A, -1.6); d.text((cx, base + 14), "A front (old outline lined up at the shoulder)", font=f, fill="black", anchor="ma")
    cx2 = cx + 29 * k + 60 + 19 * k; piece(B, cx2, t6.B, 0.3); d.text((cx2, base + 14), "B back", font=f, fill="black", anchor="ma")
    d.line([(40, 70), (40 + 10 * k, 70)], fill="black", width=4); d.text((40 + 10 * k + 10, 70), "10 cm", font=f, fill="black", anchor="lm")
    im.save(sys.argv[1])
