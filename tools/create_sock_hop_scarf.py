"""Sock Hop Outfit: the neck scarf, part of the dress (projects/sock-hop-dress), for HUM_F. Stage 3.

The plan (2026-11-27, the user: "I'll go with your scarf recommendations"): a black scarf with pink dots, skinned, no
cloth; a band round the neck, a square knot at the throat, two pointed ends over the collarbones, slightly asymmetric as
drawn; a two-sided shader; the dress's black and pink dyes. Sizes are measured here (the plan's were mine). It was
planned as its own Underwear-slot item, but its ends lie on the dress's fur collar and would hang 19-23 mm off a bare
chest, so it is part of the dress (the user, 2026-11-27: "making pieces separate only makes sense if they could
potentially be compatible with other outfits. in this case I do not think it can be").

Reference: the turnaround sheet's scarf close-up (sheet pixels 380-556 x 835-995) and its head views. The close-up is
read at 0.97 mm a sheet pixel: the chin (row 850) at z 1.600 (the 31 heads' chins are at 1.599-1.609,
review/stage3-neck.json) and the fur collar's top at the front (row 963) at the dress's, z 1.4906 [measured]. The neck's
middle is column 473 (between the band's outer edges, 410 and 536). The head views are read at 2.1 mm a pixel (chin row
649 to the fur's front top, row 701). Measured there:
  - band: 31 mm wide at the sides (z 1.556-1.587, close-up), 38 mm at the back (z 1.552-1.590, the back view);
    14 mm half-width and centre 1.561 at 30 degrees from the front; gathered into the knot.
  - knot: 24 x 23 mm (columns 458-482, rows 895-918), centre z 1.546; drawn 3 mm to her right of the middle, built on it
    so the band and knot mirror [mine].
  - ends: pennants, the inner edge near plumb and the outer one leaning out, cut on a diagonal to a point at the outer
    corner; tips at x -52 / +54 mm, z 1.467, so 20 mm down over the fur collar's front (as drawn in the close-up; the
    head views' front shows the tips at the fur's top). About 39 mm across at the widest. The right one (her left) sits
    further out (inner edge 17 mm off the middle against 2).
The plan said the ends stop above the fur collar [mine]; drawn, they reach 20 mm over it, and our collar's top is only
44 mm under the knot, and it rises toward the shoulders more than the sheet's, so drawn length covers the whole roll at
the tips' sides. --ends=midfur (A2, the default, my pick, which the user agreed to with the merge into the dress) ends
the tips half-way down the fur's front, as the sheet's tips sit against its collar; --ends=sheet builds them as drawn
(A); --ends=above stops them 3 mm over the fur's top (B, 31-33 mm long). The same shape each time, its drop scaled.
Review: projects/sock-hop-dress/review/stage3-scarf-v1.png.

The fit:
  - The band is a flat tube (stadium section, T_BAND thick) GAP off the largest of the 31 heads' necks joined with
    HUM_F's body, at each height and azimuth (tools/measure_sock_hop_neck.py), along the convex hull of each height's
    section (taut round the neck), smoothed with its floor re-applied. Near the knot it lifts off the throat and gathers
    into the knot's side openings; its ends stop inside the knot. Left half built, mirrored and welded at the back.
  - The knot is a rounded tube across the throat (superellipse section), pinched at its open ends round the band,
    with a slit along its bottom where the ends come out. GAP_KNOT off the largest throat.
  - The ends start inside the knot under the band and come out through the slit. From there each column hangs as cloth
    does: a straight span forward and down, sagging SAG in its middle, to where it first meets what is in front of her
    (the line from the slit that clears everything below it), then lies on that, GAP_END off a smooth field over the
    chest and the dress's top, collar and fur that bridges the fur's cards and lets the cloth hang from the fur's front,
    not tuck under it (HANG). Drawn, the ribbons stand clear of her throat and upper chest from the knot to the fur (the
    sheet's side view); v1 lay on her skin all the way down, and the user: "the ribbons should hang naturally down and
    not stick to the lower neck / upper chest" (2026-11-27). The spans run about 40 degrees from plumb and land on the
    fur's top edge. Per vertex SH_Hang (1 in the knot, falling along the span to 0 where it lands) tells the skinning
    how much it hangs from the knot.
  - Thickness: every part is closed (the dress's shader is one-sided). 1.0.0.25's ends were one sheet each, and the user:
    "The scarf looks like a thin piece of paper here. It needs to have thickness and volume" (2026-11-27). The band is
    T_BAND thick with its outer face rounded out BULGE; each end is a ring of RIM-rounded edges and two faces round a
    grid, T_END thick (thinner at its edges, through the slit and at its tip). The fit above places each end's back face
    (GAP_END off what is under it) and the thickness grows outward from there: built round a mid-surface, the inside of
    the bend over the fur folded into itself. EASE rounds the span out of the slit, and the thickness and cup change over
    14-16 mm, or the thick end crosses itself and the knot. SH_Cut (a point attribute) marks the line down each end's
    back and its tip, where tools/uv_sock_hop_dress.py --scarf opens it.
Region tags (SH_Region): 120 band, 121 knot, 122 her right end, 123 her left end.

  blender.cmd --background reference/game/workbench/sock-hop.blend --python-exit-code 1
      --python tools/create_sock_hop_scarf.py -- [--ends=sheet|above] [--sag=<mm>] [--render=<folder>] [--save]
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
ENDS = OPT.get("ends", "midfur")         # midfur (A2) | sheet (A) | above (B)
RENDER = OPT.get("render")
REPORT = Path(OPT.get("report", ROOT / "projects/sock-hop-dress/review/stage3-scarf.json"))
NECK = ROOT / "reference/game/workbench/build-sock-hop-scarf/neck.npz"
HEADS = ROOT / "reference/game/workbench/build-aerobics-sweatbands/heads"
MM = ml.MM
COLL, MAT, ATTR = "SH_DressItem", "SH_Dress", "SH_Region"   # the dress's own
TAGS = dict(band=120, knot=121, end_r=122, end_l=123)
NAMES = dict(band="SH_ScarfBand", knot="SH_ScarfKnot", ends="SH_ScarfEnds")
BODY = "HUM_F_NKD_Body_A_Mesh"
UNDER = ("SH_Top", "SH_Collar", "SH_CollarFur")       # the dress under the ends

# ------------------------------------------------------------------------------------------------ sheet [measured]
PX = 0.97 * MM               # the close-up: metres a sheet pixel
CX, CHIN_ROW, CHIN_Z = 473.0, 850.0, 1.600


def sheet_x(col):
    return (col - CX) * PX    # her left (+x) is the sheet's right: she faces us


def sheet_z(row):
    return CHIN_Z - (row - CHIN_ROW) * PX


# The ends' outlines, row by row off the close-up's scarf mask (dark pixels and the dots they enclose): (row, inner
# column, outer column). Her right end is the sheet's left one. Rows 971-975 of her left end lose a dot at the edge;
# read across it.
END_ROWS = {
    "end_r": [(927, 471, 444), (931, 471, 441), (935, 472, 439), (939, 472, 436), (943, 472, 434), (947, 471, 432),
              (951, 467, 430), (955, 464, 428), (959, 465, 428), (963, 464, 428), (967, 460, 424), (971, 449, 423),
              (975, 447, 423), (979, 439, 422), (983, 430, 421)],
    "end_l": [(927, 490, 517), (931, 489, 520), (935, 490, 522), (939, 489, 524), (943, 488, 526), (947, 488, 527),
              (951, 489, 529), (955, 490, 529), (959, 492, 530), (963, 495, 531), (967, 497, 531), (971, 505, 531),
              (975, 513, 531), (979, 517, 530), (983, 522, 530)],
}
TIP = {"end_r": (421.0, 987.0), "end_l": (528.0, 987.0)}

# ------------------------------------------------------------------------------------------------ design
GAP = 2.5 * MM               # band off the largest neck [mine]
GAP_KNOT = 2.0 * MM          # knot off the largest throat [mine]
GAP_END = 2.0 * MM           # ends off the smooth field over the chest and dress [mine]
T_BAND = 7.0 * MM            # the folded band's thickness: a soft roll, not a strap [mine]; it was 3 mm, and the user on
                             # 1.0.0.25 (2026-11-27): "The scarf looks like a thin piece of paper here. It needs to have
                             # thickness and volume"
BULGE = 1.5 * MM             # the band's outer face rounds out this much at its middle, fading out into the knot [mine]
HANG = math.radians(20)      # below a bulge (the fur's front) the ends lean back toward the body at most this much [mine]
ZK = 1.546                   # knot centre [measured]
KNOT = dict(half_x=12 * MM, hh=11.5 * MM, hd=10 * MM, end_hh=8.6 * MM, end_hd=3.9 * MM, power=2.4, sides=24)   # hd, end_*:
                             # deeper, and its open ends snug round the thicker band, so it doesn't read as a hoop [mine]
CUP = 3.0 * MM               # an end's middle stands this much proud of its edges, so it reads as cloth [mine]
# Each end is a closed, cushioned piece, not a sheet: this thick across its middle and at its rounded edges, through the
# knot's slit, and at its tip [mine] (the user on 1.0.0.25, as T_BAND). The edges' outsides lie on the drawn outline.
T_END = dict(mid=7.0 * MM, edge=3.0 * MM, slit=3.5 * MM, tip=2.0 * MM)
EASE = 5.0 * MM              # an end bends out of the knot's slit over about this, not at once: thick cloth folded into
                             # itself on the inside of a sharp turn there [mine]
RIM = 3                      # points round each end's rounded edge, between its two faces
# Band centre height and half-width by azimuth from the front (degrees) [measured, see above]; inside the knot it is
# gathered to HW_KNOT at the knot's height.
ZC_CTRL = [(30, 1.561), (60, 1.571), (90, 1.572), (180, 1.571)]
HW_CTRL = [(30, 14 * MM), (60, 15.5 * MM), (90, 15.5 * MM), (135, 17.5 * MM), (180, 19 * MM)]
HW_KNOT = 8 * MM
A_LIFT = 26.0                # degrees: the band starts to lift off the throat toward the knot [mine]
X_IN = 8 * MM                # the band ends this far from the middle, inside the knot
N_BAND = 64                  # columns from the knot round to the back, a half
BAND_ROWS = 6                # rows across each face of the band
EXIT_X = {"end_r": (-1.5 * MM, -10 * MM), "end_l": (1.5 * MM, 10 * MM)}   # (inner, outer) in the knot's slit
ACROSS = 9                   # columns across an end
SAG = float(OPT.get("sag", 1.5)) * MM   # the hanging span dips this much toward her in its middle [mine]

body = bpy.data.objects[BODY]
nk = np.load(NECK)
Z, AZ, CY = nk["Z"], nk["AZ"].astype(float), nk["cy"]


# ------------------------------------------------------------------------------------------------ the neck field
def neck_field():
    """Largest neck radius over the 31 heads, along each height's convex hull, smoothed above itself: [ia, iz]."""
    env = np.nanmax(nk["r"], axis=0).T.copy()           # [ia, iz]
    for j in range(env.shape[1]):
        col = env[:, j]
        good = ~np.isnan(col)
        env[:, j] = np.interp(np.arange(len(col)), np.flatnonzero(good), col[good], period=len(col))
    rad = np.radians(AZ)
    hull = np.zeros_like(env)
    for j in range(env.shape[1]):
        pts = [(r * math.sin(a), r * math.cos(a)) for r, a in zip(env[:, j], rad)]
        poly = ml.hull2d(pts)
        hull[:, j] = [ml.ray_poly((0.0, 0.0), (math.sin(a), math.cos(a)), poly) for a in rad]
    f = hull.copy()
    for _ in range(16):
        g = f.copy()
        for _ in range(2):
            g = (np.roll(g, 1, 0) + g + np.roll(g, -1, 0)) / 3
        h = g.copy()
        h[:, 1:-1] = (g[:, :-2] + g[:, 1:-1] + g[:, 2:]) / 3
        f = np.maximum(h, hull)
    return f


RF = neck_field()


def rad_at(z, a_deg):
    """The smoothed neck radius at height z and azimuth a (bilinear; periodic round)."""
    fa = (a_deg % 360.0) / 5.0
    ia = int(math.floor(fa))
    ta = fa - ia
    fz = min(max((z - Z[0]) / (Z[1] - Z[0]), 0.0), len(Z) - 1.001)
    iz = int(math.floor(fz))
    tz = fz - iz
    a0, a1 = ia % len(AZ), (ia + 1) % len(AZ)
    return float((RF[a0, iz] * (1 - ta) + RF[a1, iz] * ta) * (1 - tz) + (RF[a0, iz + 1] * (1 - ta) + RF[a1, iz + 1] * ta) * tz)


def cy_at(z):
    return float(np.interp(z, Z, CY))


def at_az(z, a_deg, rho):
    a = math.radians(a_deg)
    return Vector((rho * math.sin(a), cy_at(z) + rho * math.cos(a), z))


# ------------------------------------------------------------------------------------------------ knot
kh, kd = KNOT["hh"], KNOT["hd"]
throat = max(rad_at(z, a) for z in np.arange(ZK - kh, ZK + kh + 1e-9, 1 * MM) for a in range(-16, 17, 2))
YK = cy_at(ZK) + throat + GAP_KNOT + kd                # the knot's centre, its back GAP_KNOT off the throat


def sc(c, p):
    return math.copysign(abs(c) ** (2 / p), c)


def knot_half():
    """The knot's left half (x >= 0): rings along x, open at the end, the bottom vertex left out (the slit)."""
    k = KNOT
    xs = [0.0, 2.5, 5.0, 7.5, 9.5, 11.0, 12.0]
    slit = k["sides"] * 3 // 4
    verts, rows = [], []
    for x in xs:
        x *= MM
        s = ml.smoothstep(k["half_x"], k["half_x"] - 4.5 * MM, x)
        hh = k["end_hh"] + (k["hh"] - k["end_hh"]) * s
        hd = k["end_hd"] + (k["hd"] - k["end_hd"]) * s
        ring = []
        for i in range(k["sides"]):
            if i == slit:
                ring.append(None)
                continue
            t = math.tau * i / k["sides"]
            ring.append(len(verts))
            verts.append(Vector((x, YK + hd * sc(math.cos(t), k["power"]), ZK + hh * sc(math.sin(t), k["power"]))))
        rows.append(ring)
    faces = []
    for a, b in zip(rows, rows[1:]):
        for i in range(k["sides"]):
            j = (i + 1) % k["sides"]
            if a[i] is None or a[j] is None:
                continue
            faces.append((a[i], b[i], b[j], a[j]))
    part = ml.Part()
    part.add(verts, faces, [TAGS["knot"]] * len(faces))
    return part


# ------------------------------------------------------------------------------------------------ band
zc_f, hw_f = ml.pchip(ZC_CTRL), ml.pchip(HW_CTRL)
RHO_K = YK - cy_at(ZK)                                  # the knot's mid-depth as a radius from the neck's centre
A_K = math.degrees(math.asin(KNOT["half_x"] / RHO_K))   # the knot's open end
A_IN = math.degrees(math.asin(X_IN / RHO_K))


def band_frame(a):
    """(centre height, half-width, lift 0..1 toward the knot's mid-depth) at azimuth a (degrees, 0..180)."""
    g = ml.smoothstep(A_LIFT, A_K, a)                   # 0 on the neck, 1 at the knot's end and inside it
    zc = ZK + (zc_f(max(a, 30.0)) - ZK) * ml.smoothstep(A_K, 30.0, a) if a < 30 else zc_f(a)
    hw = HW_KNOT + (hw_f(max(a, 30.0)) - HW_KNOT) * ml.smoothstep(A_K, 30.0, a) if a < 30 else hw_f(a)
    return zc, hw, g


def band_half():
    """The band's left half, from inside the knot (A_IN) round to the back (180): columns of the stadium section."""
    cols_a = [A_IN + (A_K - A_IN) * i / 4 for i in range(4)]
    cols_a += [A_K + (180.0 - A_K) * (1 - math.cos(math.pi * i / (N_BAND - 4))) / 2 for i in range(N_BAND - 3)]
    verts, cols = [], []
    for a in cols_a:
        zc, hw, g = band_frame(a)
        sec = ml.stadium(2 * hw, T_BAND, BAND_ROWS, arc=4)    # (d off the inner face, h across), h up
        half = hw - T_BAND / 2
        ring = []
        for d, h in sec:
            if d > T_BAND - 1e-9 and abs(h) <= half + 1e-9:     # the outer face, rounded out at its middle
                d += BULGE * (1 - (h / half) ** 2) ** 2 * (1 - g)
            z = zc + h
            rho_neck = rad_at(z, a) + GAP
            rho_knot = RHO_K / max(math.cos(math.radians(a)), 1e-6) - T_BAND / 2
            rho = rho_neck + (max(rho_knot, rad_at(z, a) + 1 * MM) - rho_neck) * g
            p = at_az(z, a, rho + d)
            if a >= 180.0 - 1e-9:
                p.x = 0.0
            ring.append(len(verts))
            verts.append(p)
        cols.append(ring)
    faces = []
    n = len(cols[0])
    for c0, c1 in zip(cols, cols[1:]):
        for i in range(n):
            j = (i + 1) % n
            faces.append((c0[i], c0[j], c1[j], c1[i]))
    part = ml.Part()
    part.add(verts, faces, [TAGS["band"]] * len(faces))
    return part, cols


# ------------------------------------------------------------------------------------------------ what the ends lie on
FX = np.arange(-0.085, 0.0851, 0.001)
FZ = np.arange(1.430, 1.5601, 0.001)


def front_field():
    """y of the frontmost surface (body, every head, the dress's top, collar and fur) on a grid in the frontal plane."""
    trees = []
    for n in (BODY,) + UNDER:
        V, F = ml.world_mesh(bpy.data.objects[n], triangles=True)
        trees.append(BVHTree.FromPolygons(V, F, all_triangles=True))
    ns = {"__file__": str(ROOT / "tools/measure_y2k_heads.py")}
    src = (ROOT / "tools/measure_y2k_heads.py").read_text(encoding="utf-8")
    exec(src[:src.index("def tree(")], ns)
    n_dress = len(trees)
    for f in sorted(HEADS.glob("*_F_NKD_Head_*.gltf")):
        M = ns["load"](f)
        P, T = M["Mesh"] if "Mesh" in M else M[""]
        trees.append(BVHTree.FromPolygons([tuple(p) for p in P], [tuple(int(i) for i in t) for t in T],
                                          all_triangles=True))
    F = np.full((len(FZ), len(FX)), np.nan)
    for i, z in enumerate(FZ):
        use = trees if z > 1.505 else trees[:n_dress]      # the heads end at the body's top edge (front 1.518)
        for j, x in enumerate(FX):
            best = None
            for t in use:
                h = t.ray_cast(Vector((x, 0.30, z)), Vector((0, -1, 0)), 0.5)[0]
                if h is not None and (best is None or h.y > best):
                    best = h.y
            if best is not None:
                F[i, j] = best
    # Thin cards seen edge-on slip between the rays: every vertex of the dress's pieces in front counts too, spread
    # over the cells round it.
    for n in UNDER:
        V = np.array(ml.world_mesh(bpy.data.objects[n])[0])
        V = V[(V[:, 1] > 0) & (V[:, 2] >= FZ[0]) & (V[:, 2] <= FZ[-1]) & (np.abs(V[:, 0]) <= FX[-1])]
        ix = np.rint((V[:, 0] - FX[0]) / (FX[1] - FX[0])).astype(int)
        iz = np.rint((V[:, 2] - FZ[0]) / (FZ[1] - FZ[0])).astype(int)
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                ii, jj = np.clip(iz + di, 0, len(FZ) - 1), np.clip(ix + dj, 0, len(FX) - 1)
                cur = F[ii, jj]
                F[ii, jj] = np.where(np.isnan(cur) | (V[:, 1] > cur), V[:, 1], cur)
    return F


def smooth_above(F, passes=24):
    """Box-smooth (clamped at the edges) with the floor re-applied each pass: bridges the fur's cards."""
    f = F.copy()
    for _ in range(passes):
        g = f.copy()
        g[1:-1] = (f[:-2] + f[1:-1] + f[2:]) / 3
        h = g.copy()
        h[:, 1:-1] = (g[:, :-2] + g[:, 1:-1] + g[:, 2:]) / 3
        f = np.maximum(h, F)
    return f


def hang(F):
    """Going down each column, the cloth leans back toward the body at most HANG: it hangs from a bulge's front."""
    out = F.copy()
    dz = FZ[1] - FZ[0]
    for i in range(len(FZ) - 2, -1, -1):                # FZ rises with i: walk from the top down
        out[i] = np.maximum(out[i], out[i + 1] - dz * math.tan(HANG))
    return out


RAW = front_field()
RAW = np.where(np.isnan(RAW), np.nanmin(RAW), RAW)
SURF = smooth_above(hang(smooth_above(RAW)), 6)


def surf_y(x, z):
    fx = min(max((x - FX[0]) / (FX[1] - FX[0]), 0.0), len(FX) - 1.001)
    fz = min(max((z - FZ[0]) / (FZ[1] - FZ[0]), 0.0), len(FZ) - 1.001)
    j, i = int(fx), int(fz)
    tx, tz = fx - j, fz - i
    return float((SURF[i, j] * (1 - tx) + SURF[i, j + 1] * tx) * (1 - tz)
                 + (SURF[i + 1, j] * (1 - tx) + SURF[i + 1, j + 1] * tx) * tz)


# ------------------------------------------------------------------------------------------------ ends
Z_EXIT = ZK - KNOT["hh"]                                # the slit's height
Z_START = ZK - HW_KNOT - 1.5 * MM                       # inside the knot, just under the band
fur = np.array(ml.world_mesh(bpy.data.objects["SH_CollarFur"])[0])


def fur_top(x):
    m = (np.abs(fur[:, 0] - x) < 3 * MM) & (fur[:, 1] > 0.0)
    return float(fur[m, 2].max())


def fur_bottom(x):
    m = (np.abs(fur[:, 0] - x) < 3 * MM) & (fur[:, 1] > 0.0)
    return float(fur[m, 2].min())


def end_part(key):
    rows = END_ROWS[key]
    tipx, tipz = sheet_x(TIP[key][0]), sheet_z(TIP[key][1])
    # (z, inner x, outer x) from the slit down to the tip
    ctrl = [(Z_START, *EXIT_X[key]), (Z_EXIT, *EXIT_X[key])]
    # the mask's edges step by whole pixels: a 3-row moving average, ends kept
    ii = np.array([r[1] for r in rows], float)
    oo = np.array([r[2] for r in rows], float)
    ii[1:-1] = (ii[:-2] + ii[1:-1] + ii[2:]) / 3
    oo[1:-1] = (oo[:-2] + oo[1:-1] + oo[2:]) / 3
    ctrl += [(sheet_z(r[0]), sheet_x(i), sheet_x(o)) for r, i, o in zip(rows, ii, oo)]
    ctrl.append((tipz, tipx, tipx))
    scale = 1.0
    if ENDS in ("above", "midfur"):                     # the same shape, its drop shortened
        target = fur_top(tipx) + 3 * MM if ENDS == "above" else (fur_top(tipx) + fur_bottom(tipx)) / 2
        scale = (Z_EXIT - target) / (Z_EXIT - tipz)
        ctrl = [(z if z >= Z_EXIT else Z_EXIT - (Z_EXIT - z) * scale, i, o) for z, i, o in ctrl]
    zs = [c[0] for c in ctrl]
    fin = ml.pchip([(-z, i) for z, i, _ in ctrl])
    fout = ml.pchip([(-z, o) for z, _, o in ctrl])
    z_tip = zs[-1]
    # rows: dense under the knot and toward the tip
    levels = [Z_START, (Z_START + Z_EXIT) / 2, Z_EXIT, Z_EXIT - 0.75 * MM]
    z = Z_EXIT - 0.75 * MM
    while z > z_tip + 2.0 * MM:
        step = 1.5 * MM if z > Z_EXIT - 8 * MM else (2.0 * MM if z > z_tip + 12 * MM else 1.25 * MM)
        z -= step
        levels.append(z)
    levels.append(z_tip + 0.6 * MM)

    def thick(f, zl):
        """The end's thickness at f across (0 inner edge, 1 outer) and height zl."""
        full = T_END["edge"] + (T_END["mid"] - T_END["edge"]) * math.sin(math.pi * f) ** 0.6
        t = T_END["slit"] + (full - T_END["slit"]) * ml.smoothstep(Z_EXIT - 2 * MM, Z_EXIT - 16 * MM, zl)   # out of the slit
        return T_END["tip"] + (t - T_END["tip"]) * ml.smoothstep(z_tip, z_tip + 10 * MM, zl)

    def edges_at(zl):
        """The mid-surface's inner and outer x at zl: the drawn outline, less the rounded edge's radius."""
        xi, xo = fin(-zl), fout(-zl)
        sgn = math.copysign(1, xo - xi)
        r = min(thick(0.0, zl) / 2, max(abs(xo - xi) - 0.8 * MM, 0.0) / 2)
        return xi + sgn * r, xo - sgn * r

    def col_x(f, zl):
        xi, xo = edges_at(zl)
        return xi + (xo - xi) * f

    # Each column hangs from the slit as cloth does: a straight span, sagging a little, forward and down to where it first
    # meets what is in front of her (the line from the slit that clears everything below it touches there), then lying on
    # it. Where nothing below comes forward of the slit it hangs plumb. This is the end's back face, GAP_END off what is
    # under it; its thickness grows outward (+y) from there, so it wraps the fur's top edge without folding into itself
    # (built round a mid-surface, the back face crossed itself 84 times along that edge). In the slit it is centred.
    y_b0 = YK - T_END["slit"] / 2
    span = []
    for c in range(ACROSS):
        f = c / (ACROSS - 1)
        zz = np.arange(Z_EXIT - 1.0 * MM, z_tip + 0.6 * MM, -0.5 * MM)
        ratio = [(surf_y(col_x(f, z), z) + GAP_END - y_b0) / (Z_EXIT - z) for z in zz]
        k = int(np.argmax(ratio))
        span.append((max(ratio[k], 0.0), zz[k] if ratio[k] > 0 else z_tip))
    G, Hg, Tg = [], [], []
    for zl in levels:
        xi, xo = edges_at(zl)
        if zl <= z_tip + 0.6 * MM + 1e-9:                # the point, 0.8 mm across, keeping the edges' order
            mid, sgn = (xi + xo) / 2, math.copysign(1, EXIT_X[key][0] - EXIT_X[key][1])
            xi, xo = mid + 0.4 * MM * sgn, mid - 0.4 * MM * sgn
        row, hrow, trow = [], [], []
        for c in range(ACROSS):
            f = c / (ACROSS - 1)
            x = xi + (xo - xi) * f
            t = thick(f, zl)
            slope, z_land = span[c]
            cup = CUP * math.sin(math.pi * f) * ml.smoothstep(Z_EXIT - 2 * MM, Z_EXIT - 14 * MM, zl)
            if zl >= Z_EXIT - 1e-9:
                y, h = y_b0, 1.0
            elif zl > z_land:
                u = (Z_EXIT - zl) / (Z_EXIT - z_land)
                d = Z_EXIT - zl                          # eased out of the slit: plumb there, the span's slope EASE below
                y = max(y_b0 + slope * (d - EASE * (1 - math.exp(-d / EASE))) - SAG * 4 * u * (1 - u),
                        surf_y(x, zl) + GAP_END) + cup
                h = 1 - u
            else:
                y, h = surf_y(x, zl) + GAP_END + cup, 0.0
            row.append((x, y, zl))
            hrow.append(h)
            trow.append(t)
        G.append(row)
        Hg.append(hrow)
        Tg.append(trow)
    G, Hg, Tg = np.array(G), np.array(Hg), np.array(Tg)
    G[-1, :, 1] = G[-1, ACROSS // 2, 1]                 # the point, 0.8 mm across: one depth (its columns land apart)
    N = np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0))
    N *= np.sign(N[..., 1].mean())                       # toward the front (+y)
    N /= np.linalg.norm(N, axis=2, keepdims=True)
    N[-2:] = N[-3]                                       # the last rows, too narrow for their own: the row above's

    def outward(a, b):                                   # across the edge, in the surface: a - b without its normal part
        e = G[:, a] - G[:, b]
        e -= (e * N[:, a]).sum(1, keepdims=True) * N[:, a]
        return e / np.linalg.norm(e, axis=1, keepdims=True)
    e_in, e_out = outward(0, 1), outward(-1, -2)
    e_in[-2:], e_out[-2:] = e_in[-3], e_out[-3]         # as N: the point's own directions are noise
    B = G                                                # the back face; the mid-surface half the thickness out from it
    G = B + N * Tg[..., None] / 2
    A = ACROSS
    back_mid = A + RIM + (A - 1 - A // 2)               # the back face's middle column: where the UVs open it (SH_Cut)
    verts, hang_of, cut_of, rings = [], [], [], []
    for L in range(len(levels)):
        ring = []

        def add(p, h, cut=0):
            ring.append(len(verts))
            verts.append(Vector(tuple(p)))
            hang_of.append(float(h))
            cut_of.append(cut)
        for c in range(A):                               # the front face, inner edge to outer
            add(B[L, c] + N[L, c] * Tg[L, c], Hg[L, c])
        r = Tg[L, -1] / 2
        for k in range(1, RIM + 1):                      # round the outer edge
            a = math.pi * k / (RIM + 1)
            add(G[L, -1] + r * (math.cos(a) * N[L, -1] + math.sin(a) * e_out[L]), Hg[L, -1])
        for c in range(A - 1, -1, -1):                   # the back face, outer edge to inner
            add(B[L, c], Hg[L, c], int(len(ring) == back_mid))
        r = Tg[L, 0] / 2
        for k in range(1, RIM + 1):                      # round the inner edge
            a = math.pi * k / (RIM + 1)
            add(G[L, 0] + r * (-math.cos(a) * N[L, 0] + math.sin(a) * e_in[L]), Hg[L, 0])
        rings.append(ring)
    faces = []
    for a, b in zip(rings, rings[1:]):
        n = len(a)
        for i in range(n):
            j = (i + 1) % n
            faces.append((a[i], a[j], b[j], b[i]))
    down = G[-1, A // 2] - G[-2, A // 2]
    tip = len(verts)                                     # the tip: a fan to a point just past the last row
    verts.append(Vector(tuple(G[-1, A // 2] + down / np.linalg.norm(down) * 0.4 * MM)))
    hang_of.append(float(Hg[-1, A // 2]))
    cut_of.append(1)
    last = rings[-1]
    faces += [(last[i], last[(i + 1) % len(last)], tip) for i in range(len(last))]
    part = ml.Part()
    part.add(verts, faces, [TAGS[key]] * len(faces))
    probe = faces[(len(levels) // 2) * len(rings[0]) + A // 2]   # a front face half-way down: it must face +y
    if ml.newell(part.verts, probe).y < 0:
        part.faces = [tuple(reversed(f)) for f in part.faces]
    info = dict(tip=[round(tipx / MM, 1), round(z_tip, 4)], scale=round(scale, 3),
                widest_mm=round(max(abs(fout(-zz) - fin(-zz)) for zz in np.arange(z_tip, Z_EXIT, 1 * MM)) / MM, 1),
                drop_mm=round((Z_EXIT - z_tip) / MM, 1), rows=len(levels),
                span_deg=[round(math.degrees(math.atan(a)), 1) for a, _ in span[::4]],
                lands_z=[round(float(b), 4) for _, b in span[::4]],
                thick_mm=dict(mid=round(float(Tg[:, A // 2].max()) / MM, 2), edge=round(float(Tg[:, 0].max()) / MM, 2)))
    key_of = [tuple(np.round(tuple(v), 7)) for v in verts]
    return part, info, dict(zip(key_of, hang_of)), dict(zip(key_of, cut_of))


# ------------------------------------------------------------------------------------------------ build
def orient_out(part, centre_y):
    """Faces away from the neck's axis (the band and knot are closed round it)."""
    probe = max(range(len(part.faces)), key=lambda f: sum(part.verts[i].y for i in part.faces[f]))
    fc = sum((part.verts[i] for i in part.faces[probe]), Vector()) / len(part.faces[probe])
    if ml.newell(part.verts, part.faces[probe]).dot(Vector((fc.x, fc.y - centre_y, 0))) < 0:
        part.faces = [tuple(reversed(f)) for f in part.faces]


band_l, band_cols = band_half()
orient_out(band_l, cy_at(1.57))
band, band_tidy = ml.pair_welded(band_l, middle=band_cols[-1])
knot_l = knot_half()
orient_out(knot_l, cy_at(ZK))
knot, knot_tidy = ml.pair_welded(knot_l)
ends = ml.Part()
info, hang, cut = {}, {}, {}
for key in ("end_r", "end_l"):
    p, info[key], h, ct = end_part(key)
    ends.extend(p)
    hang.update(h)
    cut.update(ct)
ends_tidy = ml.tidy(ends)

objs, tris = {}, {}
for k, part in (("band", band), ("knot", knot), ("ends", ends)):
    objs[k], tris[k] = ml.make_object(NAMES[k], part, COLL, MAT, tag_attr=ATTR)
# SH_Hang: per vertex of the ends, how much it hangs from the knot (1 in the knot, falling along the span to 0 where it
# lands), for tools/skin_sock_hop_scarf.py
me = objs["ends"].data
attr = me.attributes.new("SH_Hang", "FLOAT", "POINT")
attr.data.foreach_set("value", [hang[tuple(np.round(tuple(v.co), 7))] for v in me.vertices])
# SH_Cut: 1 down the middle of each end's back face and at its tip, where tools/uv_sock_hop_dress.py --scarf opens it
attr = me.attributes.new("SH_Cut", "INT", "POINT")
attr.data.foreach_set("value", [cut[tuple(np.round(tuple(v.co), 7))] for v in me.vertices])

# ------------------------------------------------------------------------------------------------ checks
M = {NAMES[k]: ml.world_mesh(o, triangles=True) for k, o in objs.items()}
own, pairs = ml.crossings(M)
dress = {n: ml.world_mesh(bpy.data.objects[n], triangles=True) for n in (BODY,) + UNDER}
vs_dress = {}
for a, (V, F) in M.items():
    ta = BVHTree.FromPolygons(V, F, all_triangles=True)
    for b, (V2, F2) in dress.items():
        hits = len(ta.overlap(BVHTree.FromPolygons(V2, F2, all_triangles=True)))
        if hits:
            vs_dress[f"{a} x {b}"] = hits

# clearance from every head joined with the body: signed, along the nearest face's normal
bt = BVHTree.FromPolygons(*dress[BODY], all_triangles=True)
ns = {"__file__": str(ROOT / "tools/measure_y2k_heads.py")}
src = (ROOT / "tools/measure_y2k_heads.py").read_text(encoding="utf-8")
exec(src[:src.index("def tree(")], ns)
neck_v = [v for n in (NAMES["band"], NAMES["knot"]) for v in M[n][0]]
worst = {}
for f in sorted(HEADS.glob("*_F_NKD_Head_*.gltf")):
    P, T = (lambda m: m["Mesh"] if "Mesh" in m else m[""])(ns["load"](f))
    ht = BVHTree.FromPolygons([tuple(p) for p in P], [tuple(int(i) for i in t) for t in T], all_triangles=True)
    best = 1e9
    for v in neck_v:
        for t in (ht, bt):
            q, nrm, _, d = t.find_nearest(v, 0.05)
            if q is not None and d < 0.02:
                best = min(best, (v - q).dot(nrm))
    worst[f.stem.replace("_NKD_Head_", "_")] = round(best / MM, 2)
fur_t = BVHTree.FromPolygons(*dress["SH_CollarFur"], all_triangles=True)
end_fur = min((v - fur_t.find_nearest(v)[0]).length for v in M[NAMES["ends"]][0]) / MM

bv = np.array(M[NAMES["band"]][0])
kv = np.array(M[NAMES["knot"]][0])
rep = {
    "ends": ENDS, "triangles": tris, "triangles_total": sum(tris.values()),
    "tidy": {"band": band_tidy, "knot": knot_tidy, "ends": ends_tidy},
    "self_crossings": own, "pair_crossings": {f"{a} x {b}": n for (a, b), n in pairs.items()},
    "crossings_with_body_and_dress": vs_dress,
    "min_offset_mm_band_knot_per_head": worst,
    "ends_min_distance_to_fur_mm": round(end_fur, 2),
    "knot": {"centre_y": round(YK, 4), "centre_z": ZK, "width_mm": round((kv[:, 0].max() - kv[:, 0].min()) / MM, 1),
             "height_mm": round((kv[:, 2].max() - kv[:, 2].min()) / MM, 1),
             "depth_mm": round((kv[:, 1].max() - kv[:, 1].min()) / MM, 1)},
    "band": {"z_back": [round(float(bv[(np.abs(bv[:, 0]) < 2 * MM) & (bv[:, 1] < 0), 2].min()), 4),
                        round(float(bv[(np.abs(bv[:, 0]) < 2 * MM) & (bv[:, 1] < 0), 2].max()), 4)],
             "a_knot_deg": round(A_K, 1), "a_in_deg": round(A_IN, 1)},
    "end_info": info,
}
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8")
print(f"OUT ends={ENDS} tris {tris} total {sum(tris.values())}")
print(f"OUT self crossings {own}; pairs {rep['pair_crossings'] or 'none'}; with body/dress {vs_dress or 'none'}")
print(f"OUT band+knot min offset over heads mm {min(worst.values()):.2f} (max {max(worst.values()):.2f}); ends to fur {end_fur:.2f} mm")
print(f"OUT knot {rep['knot']}; band back z {rep['band']['z_back']}; ends {info}")

# ------------------------------------------------------------------------------------------------ review renders
if RENDER:
    folder = Path(RENDER)
    folder.mkdir(parents=True, exist_ok=True)
    old = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(HEADS / "HUM_F_NKD_Head_B.gltf"))
    new = [o for o in bpy.data.objects if o not in old]
    head = [o for o in new if o.type == "MESH" and "LOD" not in o.name]
    sc_ = bpy.context.scene
    sc_.render.engine = "BLENDER_WORKBENCH"
    sh = sc_.display.shading
    sh.light, sh.color_type, sh.show_specular_highlight = "STUDIO", "OBJECT", False
    sh.show_object_outline, sh.object_outline_color = True, (0.0, 0.0, 0.0)
    sc_.render.film_transparent = True
    show = {BODY: (0.80, 0.62, 0.53), "SH_Top": (0.93, 0.55, 0.64), "SH_Collar": (0.95, 0.95, 0.95),
            "SH_CollarFur": (0.97, 0.97, 0.97), "SH_Belt": (0.05, 0.05, 0.05),
            NAMES["band"]: (0.20, 0.18, 0.21), NAMES["knot"]: (0.26, 0.22, 0.26), NAMES["ends"]: (0.20, 0.18, 0.21)}
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.hide_render = not (o.name in show or o in head)
            o.color = (*show.get(o.name, (0.80, 0.62, 0.53)), 1)
    for o in head:
        o.color = (0.75, 0.55, 0.30, 1) if "Hair" in o.name or "Scalp" in o.name else (0.80, 0.62, 0.53, 1)
    cam_d = bpy.data.cameras.new("SC_ReviewCam")
    cam_d.type = "ORTHO"
    cam = bpy.data.objects.new("SC_ReviewCam", cam_d)
    sc_.collection.objects.link(cam)
    sc_.camera = cam
    views = {  # name: (direction to the camera, centre, ortho scale m, (w, h))
        "front": ((0, 1, 0), (0, 0, 1.530), 0.24, (900, 900)),
        "side": ((1, 0, 0), (0, 0, 1.530), 0.24, (900, 900)),
        "back": ((0, -1, 0), (0, 0, 1.530), 0.24, (900, 900)),
        "threeq": ((0.62, 0.72, 0.30), (0, 0.01, 1.530), 0.24, (900, 900)),
        "below": ((0.25, 0.75, -0.62), (0, 0.02, 1.530), 0.20, (900, 900)),
        # the sheet's close-up window (columns 380-556, rows 835-995) at 4 px a sheet pixel
        "sheetfront": ((0, 1, 0), (sheet_x(468.0), 0, sheet_z(915.0)), 176 * PX, (704, 640)),
    }
    for name, (d, c, scale, (w, h)) in views.items():
        d = Vector(d).normalized()
        cam.location = Vector(c) + d * 1.0
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        cam_d.ortho_scale = scale
        sc_.render.resolution_x, sc_.render.resolution_y = w, h
        sc_.render.resolution_percentage = 100
        sc_.render.filepath = str(folder / f"{name}.png")
        bpy.ops.render.render(write_still=True)
    for o in new + [cam]:
        bpy.data.objects.remove(o, do_unlink=True)
    print(f"OUT review renders in {folder}")

if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
