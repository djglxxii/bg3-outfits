"""Kunoichi top, made to measure: the pattern sheet (pieces as cut, 1 cm grid, corners and seam lengths, the body's
measurements). Reads reference/game/kunoichi/md-made/{outlines,pattern}.json (tools/kunoichi_md_pattern.py).

  python tools/kunoichi_pattern_sheet.py projects/kunoichi/review/made-pattern-sheet.png
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "reference/game/kunoichi/md-made"
O = json.loads((D / "outlines.json").read_text())
M = json.loads((D / "pattern.json").read_text())["measurements"]
S = 2.2                                                    # px per mm
SHOW = [("panel_l", "Panel (her left; her right is its mirror) - red", (40, 140), (200, 40, 40)),
        ("band_l", "Neck band and collar (her left; mirror for her right) - white", (700, 210), (110, 110, 110)),
        ("hem_l", "Hem band (her left; mirror for her right) - white", (700, 420), (110, 110, 110)),
        ("back_l", "Back band (one piece) - white", (700, 560), (110, 110, 110))]
LABEL = {"hem_in": "hem corner", "hem_side": "side", "dart_lo": "dart", "dart_hi": "dart", "dart_tip": "dart tip",
         "side_top": "side top", "strap_out": "strap end", "strap_in": "strap end", "notch": "collar ends",
         "nape_seam": "nape", "nape_free": "nape (top)", "hem_free": "hem", "hem_seam": "hem corner",
         "in_bot": "", "in_top": "band end", "side_bot": "", "side_top_h": "side", "a_bot": "", "a_top": "", "b_bot": "", "b_top": ""}
try:
    font = ImageFont.truetype("arial.ttf", 15)
    small = ImageFont.truetype("arial.ttf", 12)
    big = ImageFont.truetype("arialbd.ttf", 22)
except OSError:
    font = small = big = ImageFont.load_default()
W_, H_ = 1900, 1300
im = Image.new("RGB", (W_, H_), "white")
d = ImageDraw.Draw(im)
for x in range(0, W_, int(10 * S)):
    d.line([(x, 0), (x, H_)], fill=(236, 236, 236))
for y in range(0, H_, int(10 * S)):
    d.line([(0, y), (W_, y)], fill=(236, 236, 236))
d.text((40, 20), "Kunoichi top, made to measure: the pattern as cut (grid 1 cm)", fill=(0, 0, 0), font=big)
d.text((40, 56), "Drafted on her dress form (Body Type 1 + ease), one side dart; every piece is cut twice, "
       "mirrored, except the back band.", fill=(60, 60, 60), font=font)
for key, title, (ox, oy), col in SHOW:
    o = O[key]
    pts = o["points"]
    ys = [p[1] for p in pts]
    top = max(ys)
    tf = lambda p: (ox + p[0] * S, oy + (top - p[1]) * S)            # noqa: E731
    poly = [tf(p) for p in pts]
    d.polygon(poly, fill=tuple(int(c * .25 + 255 * .75) for c in col), outline=col)
    d.line(poly + [poly[0]], fill=col, width=2)
    corners = [p for p in pts if p[2] == 0]
    names = o["corners"]
    for i, (p, nm) in enumerate(zip(corners, names)):
        q = tf(p)
        d.ellipse([q[0] - 3, q[1] - 3, q[0] + 3, q[1] + 3], fill=(0, 0, 0))
        nxt = corners[(i + 1) % len(corners)]
        # this edge's length along the outline
        k0, k1 = pts.index(p), pts.index(nxt)
        seg = pts[k0:k1 + 1] if k1 > k0 else pts[k0:] + pts[:k1 + 1]
        L = sum(((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** .5 for a, b in zip(seg, seg[1:]))
        if L > 25:
            mid = seg[len(seg) // 2]
            m = tf(mid)
            d.text((m[0] + 6, m[1] - 8), f"{L / 10:.1f} cm", fill=(20, 20, 120), font=small)
    w_ = (max(p[0] for p in pts) - min(p[0] for p in pts)) / 10
    h_ = (top - min(ys)) / 10
    d.text((ox, oy - 26), f"{title}   {w_:.1f} x {h_:.1f} cm", fill=(0, 0, 0), font=font)
# the measurements
y = 760
d.text((700, y), "Measured on the body (Body Type 1), and on the dress form (body + 2-4 mm ease)", fill=(0, 0, 0), font=font)
rows = [("Bust girth, tape over the apexes", f"{M['bust girth, body (tape over the apexes)']:.1f} cm body, "
         f"{M['bust girth, dress form (body + ease)']:.1f} cm form"),
        ("Under-bust girth at the hem's top", f"{M['under-bust girth at the hem' + chr(39) + 's top, body']:.1f} cm body, "
         f"{M['under-bust girth at the hem' + chr(39) + 's top, dress form']:.1f} cm form"),
        ("Bust span (apex to apex)", f"{M['bust span (apex to apex)']:.1f} cm, apex at {M['apex']['pack_z']:.1f} cm above the sole"),
        ("Panel flat with no dart / one side dart", "edge lengths off the form p5-p95: "
         f"{M['panel flat, no dart: edge length off the form p5/p95 %'][0]:+.1f} to {M['panel flat, no dart: edge length off the form p5/p95 %'][1]:+.1f}% / "
         f"{M[[k for k in M if k.startswith('panel flat, 1 darts')][0]][0]:+.1f} to {M[[k for k in M if k.startswith('panel flat, 1 darts')][0]][1]:+.1f}%"),
        ("Collar, nape to the neckline", f"lower edge {M[[k for k in M if k.startswith('collar (nape')][0]][0]:.1f} cm, upper "
         f"{M[[k for k in M if k.startswith('collar (nape')][0]][1]:.1f} cm, {M['collar height at the back (cm)']:.1f} cm high; split 6 mm at the back"),
        ("Neck girth (largest of 31 heads / median)", "  ".join(f"{k}: {v[0]:.0f}/{v[1]:.0f}" for k, v in
                                                                list(M['neck girth by height (pack cm): largest of 31 heads / median head'].items())[2:10:2]) + " cm")]
for i, (a, b) in enumerate(rows):
    d.text((700, y + 30 + 26 * i), a, fill=(40, 40, 40), font=font)
    d.text((1060, y + 30 + 26 * i), b, fill=(40, 40, 40), font=font)
y2 = y + 30 + 26 * len(rows) + 20
d.text((700, y2), "Seams: band to the panel's inner edge (hem corner to where the collar ends); side dart, leg to leg;",
       fill=(40, 40, 40), font=font)
d.text((700, y2 + 24), "hem band to the panel's hem and to the band's end; the straps' ends to each other at the nape "
       "(the bow's knot).", fill=(40, 40, 40), font=font)
d.text((700, y2 + 48), "Not sewn: the back band (laced to the panels' side edges by the cords); the collar's split.",
       fill=(40, 40, 40), font=font)
out = Path(sys.argv[1])
im.save(out)
print("wrote", out)
