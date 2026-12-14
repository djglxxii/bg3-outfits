"""Check and draw the corrected plain tee (docs/pattern-from-description/tee-pattern-5.md) over tee-pattern-4."""
import sys, importlib.util, io, contextlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont
spec = importlib.util.spec_from_file_location("t4", __file__.replace("tee5", "tee4")); t4 = importlib.util.module_from_spec(spec); argv = sys.argv; sys.argv = argv[:1]
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(t4)
sys.argv = argv
up = lambda P, dy: [(x, round(y + dy, 2)) for x, y in P]
FV, FSH, FAH = up(t4.FV, 0.6), up(t4.FSH, 0.6), up(t4.FAH, 0.6)
BN, BSH, BAH = up(t4.BN, -0.5), up(t4.BSH, -0.5), up(t4.BAH, -0.5)
FS = [(22.5, 26.95), (22.65, 26.10), (23.25, 25.25), (23.65, 24.40), (23.45, 23.55), (22.6, 22.70), (21.65, 21.85), (19.85, 20.15), (18.4, 18.45), (16.9, 16.75), (15.75, 15.05), (15.1, 13.35), (15.0, 12.50), (15.2, 11.55), (16.15, 9.65), (17.35, 7.75), (18.55, 5.85), (19.4, 3.95)]
FH = [(19.4, 3.95), (18.3, 3.47), (17.0, 2.95), (15.0, 2.24), (13.0, 1.64), (11.0, 1.13), (8.0, 0.56), (4.0, 0.12), (0, 0)]
BS = [(22.5, 25.85), (22.15, 24.92), (21.75, 23.99), (21.35, 23.06), (20.85, 22.13), (20.2, 21.20), (19.5, 20.27), (18.3, 18.41), (17.6, 16.55), (16.8, 14.69), (16.0, 12.83), (15.45, 10.97), (15.4, 10.04), (15.65, 9.09), (16.6, 7.19), (17.75, 5.29), (18.95, 3.39), (19.8, 1.49)]
BH = [(19.8, 1.49), (18.6, 1.03), (17.5, 0.72), (16.0, 0.42), (14.0, 0.19), (10.0, 0.03), (8.0, 0), (0, 0)]
# the stated shifted points, as the tailor lists them, against the originals shifted
stated_front = [(0, 31.4), (7.9, 42.6), (8.45, 43.5), (8.9, 44.4), (9.25, 45.35), (9.5, 46.35), (9.67, 47.35), (17.5, 42.85), (16.95, 41.1), (16.7, 39.1), (16.6, 37.1), (16.6, 35.1), (16.7, 33.1), (17.0, 31.2), (17.6, 29.6), (18.6, 28.3), (19.9, 27.4), (21.2, 27.03), (22.5, 26.95)]
stated_back = [(0, 41.6), (4.0, 41.6), (7.0, 41.67), (8.6, 41.85), (9.5, 42.25), (10.0, 42.8), (18.3, 40.5), (17.8, 38.5), (17.45, 36.5), (17.3, 34.5), (17.3, 32.5), (17.5, 30.5), (17.95, 28.8), (18.75, 27.45), (20.0, 26.4), (21.25, 25.97), (22.5, 25.85)]
print("front upper points = originals + 0.6:", np.allclose(stated_front, FV + FSH[1:] + FAH[1:], atol=0.006), "| back = originals - 0.5:", np.allclose(stated_back, BN + BSH[1:] + BAH[1:], atol=0.006))
L = lambda P: float(np.sum(np.linalg.norm(np.diff(np.array(P, float), axis=0), axis=1)))
fi, bi = FS.index((15.0, 12.50)), BS.index((15.4, 10.04))
print("side, underarm to waist notch: front %.2f (17.9) back %.2f (17.5)" % (L(FS[:fi + 1]), L(BS[:bi + 1])))
print("side, waist notch to hem:      front %.2f (9.67) back %.2f (9.66)" % (L(FS[fi:]), L(BS[bi:])))
print("hem, half: front %.2f (19.95) back %.2f (19.97)" % (L(FH), L(BH)))
fx = lambda y: float(np.interp(y, [p[1] for p in FS[::-1]], [p[0] for p in FS[::-1]])); bx = lambda y: float(np.interp(y, [p[1] for p in BS[::-1]], [p[0] for p in BS[::-1]]))
print("girths, taking the underarm (front y 26.95, back y 25.85) as height 140:")
for h, st in ((140, 90.0), (138, 90.1), (136, 88.7), (132, 76.4), (128, 67.8), (123, 61.7), (120, 66.4), (118, 71.1), (114, 79.8)):
    d = 140 - h; fy, by = 26.95 - d * (26.95 - 3.95) / 26.0, 25.85 - d * (25.85 - 1.49) / 26.0
    print("  %d: front %.1f + back %.1f = %.1f (stated %s); front share %.1f%%" % (h, 2 * fx(fy), 2 * bx(by), 2 * (fx(fy) + bx(by)), st, 100 * fx(fy) / (fx(fy) + bx(by))))
print("waist notches: front x %.1f back x %.1f -> %.1f ; hem ends: %.1f" % (15.0, 15.4, 2 * (15.0 + 15.4), 2 * (19.4 + 19.8)))
A = FV + FSH[1:] + FAH[1:] + FS[1:] + FH[1:]; B = BN + BSH[1:] + BAH[1:] + BS[1:] + BH[1:]
if len(sys.argv) > 1:
    k = 14; W, H = 1500, 800; im = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(im)
    f = ImageFont.truetype("arial.ttf", 18); fb = ImageFont.truetype("arialbd.ttf", 24)
    d.text((W / 2, 24), "Plain tee, corrected (grey), with the first plain pattern's outline in orange. Sleeves and bands unchanged.", font=fb, fill="black", anchor="mm")
    base = 730
    def piece(P, cx, old, dy):
        P = np.array(P, float); full = np.vstack([P, np.c_[-P[::-1, 0], P[::-1, 1]]])
        d.polygon([(cx + x * k, base - y * k) for x, y in full], fill="#d5d5d2", outline="#333333", width=3)
        O = np.array(old, float) + [0, dy]; fo = np.vstack([O, np.c_[-O[::-1, 0], O[::-1, 1]]])
        d.line([(cx + x * k, base - y * k) for x, y in np.vstack([fo, fo[:1]])], fill="#e07a10", width=2)
    cx = 40 + 24 * k; piece(A, cx, t4.A, 0.6); d.text((cx, base + 14), "A front (old outline lined up at the shoulder)", font=f, fill="black", anchor="ma")
    cx2 = cx + 48 * k + 50; piece(B, cx2, t4.B, -0.5); d.text((cx2, base + 14), "B back", font=f, fill="black", anchor="ma")
    d.line([(40, 70), (40 + 10 * k, 70)], fill="black", width=4); d.text((40 + 10 * k + 10, 70), "10 cm", font=f, fill="black", anchor="lm")
    im.save(sys.argv[1])
