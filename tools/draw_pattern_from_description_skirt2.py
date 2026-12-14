"""Check and draw the skirt redraft (docs/pattern-from-description/skirt-pattern-2.md). The points are read from the
file's own tables. Usage: python tools/draw_pattern_from_description_skirt2.py [pattern.md] [out.png]"""
import re, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parents[1]
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "docs/pattern-from-description/skirt-pattern-2.md"
txt = SRC.read_text(encoding="utf-8").replace("\u2212", "-")
pt = lambda s: tuple(float(x) for x in re.findall(r"-?\d+\.?\d*", s))
def table(first_col_header):
    rows, on = {}, False
    for line in txt.split("\n"):
        if line.startswith("| " + first_col_header):
            on = True; continue
        if on and line.startswith("| P"):
            c = [x.strip() for x in line.strip("|").split("|")]
            rows[c[0]] = [pt(x) for x in c[1:]]
        elif on and not line.startswith("|"):
            if rows: break
    return rows
FACE = table("Piece | K_L"); HID = table("Piece | UK")
assert len(FACE) == 8 and len(HID) == 8, (len(FACE), len(HID))
L = lambda *P: float(sum(np.hypot(*(np.subtract(b, a))) for a, b in zip(P, P[1:])))
T_L, T_R = (-2.28, 0.0), (2.28, 0.0)
C = dict(K=(2.99, 9.99), R=(3.06, 11.99), H=(3.47, 24.00), EK=(3.59, 9.95), ER=(6.06, 11.89), EH=(6.97, 23.88))
print("line        fold T-K  K-H  | placement T-K  K-H | hidden seam R-H: return / underlay")
names = ["C"] + [f"P{i}" for i in range(1, 9)]
worst = 0
for a, b in zip(names, names[1:]):
    if a == "C":
        fold = (L(T_R, C["K"]), L(C["K"], C["H"])); ret = L(C["ER"], C["EH"])
    else:
        KL, RL, HL, KR, RR, HR = FACE[a]; fold = (L(T_R, KR), L(KR, HR)); ret = L(HID[a][4], HID[a][5])
    KL, RL, HL, KR, RR, HR = FACE[b]; plc = (L(T_L, KL), L(KL, HL)); und = L(HID[b][1], HID[b][2])
    worst = max(worst, abs(fold[0] - plc[0]), abs(fold[1] - plc[1]), abs(ret - und))
    print(f"{a}/{b:<4}   {fold[0]:6.2f} {fold[1]:6.2f} | {plc[0]:6.2f} {plc[1]:6.2f} | {ret:6.2f} / {und:6.2f}")
print(f"largest mismatch between a fold and the line it lies on, or between two sewn edges: {worst:.2f} cm")
w = lambda k: [2 * C[k][0]] + [FACE[n][{"K": 3, "R": 4, "H": 5}[k]][0] - FACE[n][{"K": 0, "R": 1, "H": 2}[k]][0] for n in names[1:] for _ in (0, 1)]
for k, stated in (("K", 101.8), ("R", 104.1), ("H", 117.9)):
    print(f"folded girth at {k}: {sum(w(k)):.1f} (stated {stated}); faces {len(w(k))}")
print(f"folded girth at the top line: {17 * 4.56:.1f} (stated 77.6)")
band = []
for line in txt.split("\n"):
    c = [x.strip() for x in line.strip("|").split("|")]
    if line.startswith("|") and len(c) == 5 and c[1].startswith("("):
        band.append((c[0], [pt(x) for x in c[1:]]))
ring = [v for k, v in band if not k.startswith("E,")]
for j, (nm, stated) in enumerate((("A top", 73.3), ("A bottom", 78.1), ("B top", 72.8), ("B bottom", 77.1))):
    P = [v[j] for v in ring]
    print(f"band {nm}: {L(*P):.1f} through the listed points, S to the ring end (stated {stated} for the full ring; straight chords run short)")
if len(sys.argv) > 2:
    k = 26; W, H = 1700, 900; im = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(im)
    f = ImageFont.truetype("arial.ttf", 18); fb = ImageFont.truetype("arialbd.ttf", 24)
    d.text((W / 2, 24), "Skirt redraft: one of the 17 pleat panels of each kind, and the curved band. Blue: fold. Red dashes: stitched closed above R.", font=fb, fill="black", anchor="mm")
    def panel(ox, name, K_L, R_L, H_L, K_R, R_R, H_R, UK, UR, UH, EK, ER, EH):
        X = lambda p: (ox + p[0] * k, 90 + p[1] * k)
        out = [(-3.28, 0), (2.88, 0), EK, ER, EH, H_R, H_L, UH, UR, UK]
        d.polygon([X(p) for p in out], fill="#f0c9a0", outline="#333333")
        d.polygon([X(p) for p in (T_L, T_R, K_R, R_R, H_R, H_L, R_L, K_L)], fill="#e08a3c", outline="#333333")
        d.line([X(T_R), X(K_R), X(H_R)], fill="#1a4fd0", width=4)
        d.line([X(T_L), X(K_L), X(H_L)], fill="#333333", width=2)
        for a, b in ((T_R, R_R), (T_L, R_L)):
            for t in np.arange(0, 1, 0.08):
                p, q = np.add(a, np.multiply(np.subtract(b, a), t)), np.add(a, np.multiply(np.subtract(b, a), t + 0.04))
                d.line([X(p + [0.25, 0]), X(q + [0.25, 0])], fill="#d01a1a", width=3)
        d.text((ox, 90 + 27 * k), name, font=f, fill="black", anchor="ma")
    m = lambda p: (-p[0], p[1])
    panel(230, "C centre front (drawn as P1's mirror on its left)", m(C["K"]), m(C["R"]), m(C["H"]), C["K"], C["R"], C["H"], m(C["EK"]), m(C["ER"]), m(C["EH"]), C["EK"], C["ER"], C["EH"])
    for n, ox in (("P1", 640), ("P8", 1050)):
        panel(ox, n + (" (next to centre front)" if n == "P1" else " (at centre back)"), *FACE[n], *HID[n][:3], *HID[n][3:])
    kb = 6.5; ox, oy = 1400, 700
    for j, col in ((0, "#333333"), (1, "#333333")):
        d.line([(ox + v[j][0] * kb, oy + v[j][1] * kb) for _, v in band], fill=col, width=3)
    d.text((ox + 60, oy + 40), "A band (S to E), smaller scale", font=f, fill="black", anchor="ma")
    d.line([(40, 60), (40 + 10 * k, 60)], fill="black", width=4); d.text((40 + 10 * k + 10, 60), "10 cm (panels)", font=f, fill="black", anchor="lm")
    im.save(sys.argv[2])
