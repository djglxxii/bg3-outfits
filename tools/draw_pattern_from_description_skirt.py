"""Check and draw the tailor's skirt pattern (docs/pattern-from-description/skirt-pattern.md)."""
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
APEX = np.array([0, -30.5]); T = [(-3.94, -0.26), (-1.95, -0.06), (0, 0), (1.95, -0.06), (3.94, -0.26)]
# H1 right edge, H2 fold, H3 centre, H4 left line, H5 left edge: (x, y, stated length)
H = {"C": [(7.69, 28.53, 29.03), (3.81, 28.95, 29.07), (0, 29.03, 29.03), (-3.81, 28.95, 29.07), (-7.69, 28.53, 29.03)],
     "P1": [(7.71, 28.68, 29.18), (3.83, 29.25, 29.37), (0, 29.19, 29.19), (-3.81, 28.95, 29.07), (-7.69, 28.53, 29.03)],
     "P2": [(7.76, 29.11, 29.61), (3.86, 29.78, 29.90), (0, 29.62, 29.62), (-3.83, 29.25, 29.37), (-7.71, 28.68, 29.18)],
     "P3": [(7.84, 29.68, 30.19), (3.90, 30.38, 30.50), (0, 30.20, 30.20), (-3.86, 29.78, 29.90), (-7.76, 29.11, 29.61)],
     "P4": [(7.91, 30.27, 30.78), (3.93, 30.92, 31.05), (0, 30.79, 30.79), (-3.90, 30.38, 30.50), (-7.84, 29.68, 30.19)],
     "P5": [(7.98, 30.74, 31.26), (3.96, 31.32, 31.45), (0, 31.27, 31.27), (-3.93, 30.92, 31.05), (-7.91, 30.27, 30.78)],
     "P6": [(8.02, 31.07, 31.59), (3.97, 31.57, 31.70), (0, 31.60, 31.60), (-3.96, 31.32, 31.45), (-7.98, 30.74, 31.26)],
     "P7": [(8.04, 31.25, 31.77), (3.98, 31.69, 31.82), (0, 31.77, 31.77), (-3.97, 31.57, 31.70), (-8.02, 31.07, 31.59)],
     "P8": [(8.05, 31.32, 31.84), (3.98, 31.72, 31.85), (0, 31.84, 31.84), (-3.98, 31.69, 31.82), (-8.04, 31.25, 31.77)]}
D = [(-2.00, -0.07), (0, 0), (2.00, -0.07), (4.09, 31.71), (0, 31.85), (-4.09, 31.71)]
d = lambda a, b: float(np.hypot(a[0] - b[0], a[1] - b[1]))
worst = 0
for n, hs in H.items():
    for t, h in zip(T[::-1], hs):                       # T5..T1 pair with H1..H5
        L = d(t, h); u, v = np.array(t) - APEX, np.array(h[:2]) - APEX; col = abs(u[0] * v[1] - u[1] * v[0]) / d(APEX, h)
        worst = max(worst, abs(L - h[2]), col)
        if abs(L - h[2]) > 0.03 or col > 0.03: print("  off:", n, t, h, round(L, 2), "collinear err", round(col, 3))
print("largest error, stated line length or straightness through the apex: %.3f cm" % worst)
ang = [math.atan2(t[0], t[1] + 30.5) for t in T]; arc = 30.5 * (ang[-1] - ang[0]); face = 30.5 * (ang[3] - ang[1])
print("top arc %.2f (stated 7.90), face %.2f (3.90), radius of T points %s" % (arc, face, [round(d(APEX, t), 2) for t in T]))
names = list(H); print("seams: " + ", ".join("%s/%s %.2f/%.2f" % (a, b, H[a][0][2], H[b][4][2]) for a, b in zip(names, names[1:])), "| P8/D %.2f/%.2f" % (H["P8"][0][2], d(D[2], D[3])))
print("fold on next placement line: " + ", ".join("%.2f/%.2f" % (H[a][1][2], H[b][3][2]) for a, b in zip(names, names[1:])))
top = 17 * face; k = top / 30.5                           # folded girth per cm of slant radius
sina = top / (2 * math.pi * 30.5); cosa = math.sqrt(1 - sina ** 2)
print("folded top %.1f; cone half-angle %.1f deg" % (top, math.degrees(math.asin(sina))))
body = {116: 73.3, 112: 80.2, 108: 87.2, 104: 93.9, 100: 98.5, 97: 99.6, 90: 95.9}
for h, b in body.items():
    g = k * (30.5 + (119 - h) / cosa); print("  height %d: skirt %.1f body %.1f (+%.1f), skirt radius if round %.1f" % (h, g, b, g - b, g / 2 / math.pi))
hemf = [d((H[n][1][0], H[n][1][1]), (H[n][3][0], H[n][3][1])) for n in names]
print("hem face widths", np.round(hemf, 2), "folded hem girth %.1f" % (hemf[0] + 2 * sum(hemf[1:])))
print("flat leather width at hem: %.0f cm" % (sum(d(H[n][0], H[n][4]) for n in names[1:]) * 2 + d(H["C"][0], H["C"][4]) + d(D[3], D[5])))
if len(sys.argv) > 1:
    k2 = 11; W, Hh = 2000, 640; im = Image.new("RGB", (W, Hh), "white"); dr = ImageDraw.Draw(im)
    f = ImageFont.truetype("arial.ttf", 18); fb = ImageFont.truetype("arialbd.ttf", 24)
    dr.text((W / 2, 24), "Pleated leather mini skirt, Body Type 1: the tailor's flat pieces (finished size)", font=fb, fill="black", anchor="mm")
    ox, top0 = 30, 90
    def poly(pts, cx): return [(cx + x * k2, top0 + (y + 0.3) * k2) for x, y in pts]
    for n in names + ["D"]:
        if n == "D": out = D; half = 4.09
        else: out = T + [h[:2] for h in H[n]]; half = 8.05
        cx = ox + half * k2
        dr.polygon(poly(out, cx), fill="#e0803a", outline="#5a2c0c", width=3)
        if n != "D":
            for ti, hi, colr in ((3, 1, "#ffffff"), (1, 3, "#ffffff" if n == "C" else "#5a2c0c")):
                a, b = poly([T[ti]], cx)[0], poly([H[n][hi][:2]], cx)[0]
                for s in np.arange(0, 1, 0.04): dr.line([(a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s), (a[0] + (b[0] - a[0]) * (s + 0.02), a[1] + (b[1] - a[1]) * (s + 0.02))], fill=colr, width=2)
        lab = {"C": "C centre front\nx1", "D": "D centre\nback\nunderlay x1"}.get(n, n + "\nx2")
        dr.multiline_text((cx, top0 + 33.5 * k2), lab, font=f, fill="black", anchor="ma", align="center"); ox += 2 * half * k2 + 14
    for i, (nm, L) in enumerate((("A outer waistband 69.1 x 2.5", 69.10), ("B waistband facing 67.3 x 2.5", 67.30))):
        y = Hh - 60 + i * 0 ; x0 = 30 + i * 980
        dr.rectangle([x0, Hh - 70, x0 + L * k2, Hh - 70 + 2.5 * k2], fill="#e0803a", outline="#5a2c0c", width=2); dr.text((x0, Hh - 30), nm + " cm", font=f, fill="black", anchor="lm")
    dr.line([(30, top0 - 28), (30 + 10 * k2, top0 - 28)], fill="black", width=4); dr.text((30 + 10 * k2 + 10, top0 - 28), "10 cm   white dashes: outer fold (ridge); dark dashes: line the next pleat's fold lies on", font=f, fill="black", anchor="lm")
    im.save(sys.argv[1])
