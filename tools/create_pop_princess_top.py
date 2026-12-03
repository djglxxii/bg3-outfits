"""Pop Princess crop tee for HUM_F (part of the camp body item, projects/pop-princess-clothes). Stage 3: the model.

The user (2026-12-02): "take clues from the Y2K crop tee, but ours will need to ride higher to show some underside of the
breast (no nipple)". So this is tools/create_y2k_tee.py (passed in game) with the Pop Princess numbers: one connected
shell cut like the garment (front, back and cap-sleeve panels sharing their seams), relaxed as a membrane over the smooth
fit body (toplib), the left half built and mirrored. The scoop is then a flat cut: the relaxed shell, made with the Y2K
tee's closed crew neck, is cut by an upright elliptic cylinder (half an ellipse in the front view, one for the front and
one for the back), and a narrow binding grows from the cut edge (the Hello Owlie and Mosh Pit tops' method; modelling.md,
"Hold what the membrane would slide"). With the scoop as the panels' top edge (v2), the patch's rows crowded under it
where it climbs, to 0.7 mm apart, and folded into the binding; squaring them up left creases of 35-90 degrees [measured].
No lettuce waves: the hem is a turned edge with a facing inside (tl.turned_edge), so it shows cloth from below between
the breasts (objects.md row 4).

Numbers from the approved views (projects/pop-princess/reference/pack/{front,back,left,right}.png, 1.3 px/mm, mid 916.5
mm above the sole; the sole is at world z -0.0068, so a view's height less 6.8 mm is world z) [measured, pixel scans]: the
neckline's top edge at world z 1.455 at the centre front and 1.467 at the back, an ellipse in the front view about 100 mm
from the middle to where it crosses the shoulder (+7 mm at x 40, +16 at 60, +33 at 80, +48 at 90 at the front); its
binding 11-12 mm; the hem 1.347 at the front, 1.345 at x 60, 1.338 at x 110, about 1.318 at the side and the back. The
cap sleeves read like the Y2K tee's. (v1 took the views' heights as world z: everything 6.8 mm high, the neck 16 mm.)

  blender.cmd --background reference/game/workbench/pop-princess.blend --python-exit-code 1
      --python tools/create_pop_princess_top.py -- [--save] [--iters=700] [--coarse]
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
import toplib as tl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
REPORT = Path(OPT.get("report", ROOT / "projects/pop-princess/review/stage3-top.json"))
ITERS = int(OPT.get("iters", 700))
MM = ml.MM
COLL, MAT, ATTR = "PP_TopItem", "PP_Top", "PP_Region"
TAGS = dict(front=60, back=61, sleeve=62, band=63, band_in=64, sleeve_in=65, hem_in=66)
BODY = "HUM_F_NKD_Body_A_Mesh"
HEAD = ROOT / tl.HEAD_B

# ------------------------------------------------------------------------------------------------ design [source]
OFF = 4.0 * MM               # cloth off the skin (4-7 mm rule)
OFF_BAND = 3.2 * MM          # binding off the skin (the Y2K tee's)
BRIDGE = float(OPT.get("bridge", 75)) * MM      # bridging length on the chest, back and sleeves [mine]
BRIDGE_HANG = 90 * MM        # from under the bust to the hem: nearly straight, as on the sheet [mine]
# The scoop [measured on the views]: its top edge 1.455 at the centre front, 1.467 at the back, crossing the shoulder about
# 100 mm from the middle. The cut is the binding's seam, BAND_W below that edge along the body: half an ellipse in the
# front view, 1.4472 at the centre front, 1.4566 at the back, 112.5 mm out at 1.5369 on the shoulder (v2's seam, walked
# down from that edge) [measured]. The binding's top edge is checked against the views below.
SCOOP_X, SCOOP_ZS, SCOOP_ZF, SCOOP_ZB = 0.1125, 1.5369, 1.4472, 1.4566
PAINTED_TOP = ((0.0, 1.455), (0.040, 1.462), (0.060, 1.471), (0.080, 1.488), (0.090, 1.503))   # front [measured]
# The shell is relaxed with the Y2K tee's crew neck (passed in game), all of it above the scoop, and then cut.
NECK_X, NECK_ZF, NECK_ZB = 0.0705, 1.5195, 1.5440
BAND_W = 11.0 * MM           # the views: 10-11 mm
SHOULDER_Y = -0.034          # the shoulder seam's plane: HUM_F's highest line
TIP_X, TIP_Z = 0.142, 1.5255   # sheet: armhole seam 140 mm from the middle at the top, 149 at the underarm
UNDER = Vector((0.150, -0.028, 1.396))  # 13 mm under HUM_F's armpit (1.409) [mine]
HEM_F, HEM_S, HEM_B = 1.347, 1.318, 1.318   # front, side, back [measured on the views, smoothed]
HEM_Z = ((0, HEM_F), (30, 1.345), (60, 1.338), (90, HEM_S), (135, 1.313), (180, HEM_B))   # degrees from the front
HEM_SIDE_Y = -0.020          # where the side seam meets the hem: nearly straight down from the underarm [mine]
HEM_GAP = ((0, 5.0), (40, 5.0), (90, 5.0), (140, 5.0), (180, 5.0))  # mm off the body's hull: it hugs [mine]
HEM_T = 1.2 * MM             # the turned hem's thickness, as the sleeve's (1.1) [mine]
# sleeve hem, along the arm's axis from Shoulder_L: the tile's top length is 107 mm over the deltoid, the sheet's underside 50
S_TOP, S_BOT = 0.064, 0.080
SLEEVE_GAP = 6.0 * MM        # sheet's T-pose: 6-9 mm
# The user asked for a very, very slight outline of the nipples (2026-11-24): on the breast without them, a broad 1.0 mm lift
# and a 1.6 mm rise about 8 mm across. The real tips stand 4.8 mm out of it [measured], the cloth 7-8 mm.
NIP_LIFT, NIP_LIFT_S, NIP_DOME, NIP_S = 1.0 * MM, 12 * MM, float(OPT.get("nip", 1.6)) * MM, 4.6 * MM
ROUND = float(OPT.get("round", 12)) * MM
FAIR = int(OPT.get("fair", 20))   # smoothing passes on the fit body, whose edges are about 3 mm
FACING = 11 * MM

K = 0.6 if "--coarse" in ARGS else 1.0
# columns: the crew neckline front and back as the tee; 10 on its shoulder [mine] (the tee's 24 fanned into 1.3-2 mm
# slivers beside the armhole, bends to 122 degrees; 8-12: none over 31) [measured]
NFN, NFS, NBN = round(30 * K), round(int(OPT.get("nfs", 10)) * K), round(26 * K)
JU, JF, JB = round(14 * K), round(34 * K), round(32 * K)         # side seam (7 cm, the Y2K tee's 15), armholes (rows)
NS, NR = round(16 * K), 6                                         # sleeve rows, neckband rows
NF, NB = NFN + NFS, NBN + NFS
RF, RB = JU + JF, JU + JB


def lerp(a, b, t):
    return a + (b - a) * t


# ================================================================================================ the smooth fit body
body = bpy.data.objects[BODY]
# skin_push: the scoop crosses the shoulder's ridge, where the faired body lies up to 1.7 mm inside the skin (v1: the band
# 0.4 mm off the skin there), and the hem's facing sits under the breast, where the rounding cut in [measured]
FB = tl.FitBody(body, head=tl.grab_head(HEAD), round_=ROUND, passes=FAIR, skin_push=True,
                outline=(NIP_LIFT, NIP_LIFT_S, NIP_DOME, NIP_S))
SKIN, FIT, nip = FB.SKIN, FB.FIT, FB.nip
for sunk, stood in FB.rounded:
    print("OUT breast rounded: sank at most mm %.2f, stood out %.2f; lifted by the first less 0.8" % (sunk * 1000, stood * 1000))
print("OUT fairing moved the fit body mm p1 %.2f p99 %.2f (nipples apart)" % (np.percentile(FB.moved, 1), np.percentile(FB.moved, 99)))
print("OUT nipples", [x.round(4) for x in nip], "tip above the smoothed breast mm", np.round(np.array(FB.tips), 2))
print("OUT fit body", len(FB.PF), "verts", len(FB.TF), "tris; pushed back to the skin", FB.pushed)
near, cast = FB.near, FB.cast
smooth_ring, smooth_open, cum, at_k = tl.smooth_ring, tl.smooth_open, tl.cum, tl.at_k


# ================================================================================================ fixed curves
_q, _n = cast(Vector((NECK_X, SHOULDER_Y, 1.70)), Vector((0, 0, -1)))
NECK_ZS = _q.z + OFF_BAND
print("OUT neckline crosses the shoulder at x %.3f z %.4f" % (NECK_X, NECK_ZS))


def neck_ring():
    """Dense neckline from the centre front (0) round the left to the centre back (180): the band's top edge. Front and
    back are half ellipses in x and z; y is where the point is OFF_BAND off the skin, coming from the front or the back
    (the nearest point of the shoulder's ridge, where it never comes that near)."""
    out = []
    for k in range(181):
        front = k <= 90
        psi = math.radians(k if front else 180 - k)
        x, z = NECK_X * math.sin(psi), NECK_ZS - (NECK_ZS - (NECK_ZF if front else NECK_ZB)) * math.cos(psi)
        ys = np.arange(0.10, -0.034, -0.0005) if front else np.arange(-0.15, -0.030, 0.0005)
        best = (1e9, None)
        for y in ys:
            d = near(Vector((x, y, z)))[2]
            if d < best[0]:
                best = (d, y)
            if d < OFF_BAND:
                break
        out.append(Vector((x, best[1], z)))
    return out


def bridge_ring(R, n, zone):
    """The ring's front drawn taut over the notch between the collar bones: only its y moves, so the neckline keeps its
    curve from the front, and never nearer the skin."""
    R = [p.copy() for p in R]
    Y0 = [p.y for p in R]
    for _ in range(n):
        ext = [R[1].y] + [p.y for p in R]
        for k in range(zone):
            R[k].y = max(Y0[k], (ext[k] + ext[k + 2]) / 2 * 0.6 + R[k].y * 0.4)
    return R


ring_top = bridge_ring(smooth_ring(neck_ring(), 25), 250, 46)
ring_top = [near(p)[0] + near(p)[1] * max(OFF_BAND, near(p)[2]) for p in ring_top]
ring_top = smooth_ring(ring_top, 6)


def keep_off(R, off, rounds=4):
    """Smoothing cuts across the shoulder's ridge (v2: the seam 0.4 mm off the skin there): pushed back out to `off` and
    smoothed lightly, a few times, then pushed out once more."""
    for _ in range(rounds):
        R = smooth_ring([FB.onto(p, off) for p in R], 3)
    return [FB.onto(p, off) for p in R]


ring_top = keep_off(ring_top, OFF_BAND)
ring_seam = []
for k, p in enumerate(ring_top):
    a_, b_ = ring_top[max(k - 1, 0)], ring_top[min(k + 1, 180)]
    tg = (b_ - a_).normalized()
    q = p.copy()
    for _ in range(32):
        c0, n, _ = near(q)
        s = tg.cross(n)
        s = (s if s.z < 0 else -s).normalized()       # square to the neckline, down the slope
        q = q + s * (BAND_W / 32)
        c0, n, dd = near(q)
        q = c0 + n * max(OFF, dd)
    ring_seam.append(q)
ring_seam = keep_off(bridge_ring(smooth_ring(ring_seam, 40), 250, 40), OFF)


S_ = cum(ring_seam)
ks = next(k for k in range(1, 181) if ring_seam[k].y < SHOULDER_Y)
ks = ks - 1 + (ring_seam[ks - 1].y - SHOULDER_Y) / (ring_seam[ks - 1].y - ring_seam[ks].y)
s_sh = float(np.interp(ks, range(181), S_))
kf = [float(np.interp(s, S_, range(181))) for s in np.linspace(0, s_sh, NFN + 1)]
kb = [float(np.interp(s, S_, range(181))) for s in np.linspace(S_[-1], s_sh, NBN + 1)]
NECKPT = at_k(ring_seam, ks)
print("OUT neck: front edge", ring_top[0].to_tuple(4), "seam", ring_seam[0].to_tuple(4), "| side", at_k(ring_top, ks).to_tuple(4), NECKPT.to_tuple(4),
      "| back", ring_top[-1].to_tuple(4), ring_seam[-1].to_tuple(4), "| half length mm", round(cum(ring_top)[-1] * 1000), round(S_[-1] * 1000))

q, n = cast(Vector((TIP_X, SHOULDER_Y, 1.47)), Vector((0, 0, 1)))
TIP = q + n * OFF
TIP = Vector((TIP_X, SHOULDER_Y, TIP.z))
PLANE = lambda z: TIP_X + (TIP.z - z) / (TIP.z - UNDER.z) * (UNDER.x - TIP_X)   # noqa: E731
SIDE_Y = lambda z: UNDER.y + (UNDER.z - z) / (UNDER.z - HEM_S) * (HEM_SIDE_Y - UNDER.y)   # noqa: E731
print("OUT shoulder tip", TIP.to_tuple(4))
shoulder = []
for t in np.linspace(0, 1, 60):
    p = NECKPT.lerp(TIP, t)
    q, n = cast(Vector((p.x, p.y, 1.45)), Vector((0, 0, 1)))
    shoulder.append(Vector((p.x, p.y, max(q.z + OFF, p.z - 0.001))))
shoulder[0], shoulder[-1] = NECKPT, TIP
shoulder = ml.resample(shoulder, NFS)


def armhole(front):
    """TIP -> UNDER on the armhole's plane, dense."""
    C = Vector((PLANE(1.465), -0.030, 1.465))
    out = [TIP.copy()]
    for a in np.linspace(8, 150, 72):
        r = math.radians(a)
        d = Vector((0, (1 if front else -1) * math.sin(r), math.cos(r)))
        d.x = -d.z * (UNDER.x - TIP_X) / (TIP.z - UNDER.z)
        q, n = cast(C, d)
        p = q + d.normalized() * OFF * 1.1
        w = ml.smoothstep(105, 150, a)
        line = C + d * ((UNDER.z - C.z) / d.z) if d.z < -0.2 else p
        if line.z < p.z - 1e-4 and w > 0:
            p = p.lerp(Vector((line.x, np.clip(p.y, -0.085, 0.03), UNDER.z + 0.006)), w * 0.5)
        out.append(Vector((PLANE(p.z), p.y, p.z)))
    out.append(UNDER.copy())
    return out


ah_f = ml.resample(smooth_open(armhole(True), 40), JF)[::-1]    # UNDER -> TIP
ah_b = ml.resample(smooth_open(armhole(False), 40), JB)[::-1]
print("OUT armhole lengths mm front %.0f back %.0f" % (cum(ah_f)[-1] * 1000, cum(ah_b)[-1] * 1000))

# hem: her waist's hull at each height, plus the gap
BS = ml.BodySections(body)
hem_gap = ml.pchip(HEM_GAP)
hem_z = ml.pchip(HEM_Z)
AX = Vector((0, 0.042, 0))


HEM_OVER = 0.012             # the hem hangs straight down from the widest section this far above it [mine]: on the
                             # section at its own height (v2) it sat 2.4 mm under the breast's overhang [measured]


def hem_at(deg):
    z = hem_z(deg)
    th = math.radians(deg)
    d = Vector((math.sin(th), math.cos(th)))
    h = 0.0
    for zz in np.arange(z, z + HEM_OVER + 1e-6, 0.002):
        hit = ml.ray_poly(Vector((0, AX.y)), d, HULLS[min(HULLS, key=lambda k: abs(k - zz))])
        if not isinstance(hit, (int, float)):
            hit = (Vector(hit[:2]) - Vector((0, AX.y))).length
        h = max(h, hit or 0.0)
    r = h + hem_gap(deg) * MM
    return Vector((d.x * r, AX.y + d.y * r, z))


HULLS = {z: BS.hull(z, 0.15) for z in np.arange(1.295, 1.375, 0.001)}
hem = smooth_ring([hem_at(k) for k in range(181)], 60)
Sh = cum(hem)
k_side = next(k for k in range(1, 181) if hem[k].y < HEM_SIDE_Y)
k_side = k_side - 1 + (hem[k_side - 1].y - HEM_SIDE_Y) / (hem[k_side - 1].y - hem[k_side].y)
s_side = float(np.interp(k_side, range(181), Sh))
hem_f = [at_k(hem, float(np.interp(s, Sh, range(181)))) for s in np.linspace(0, s_side, NF + 1)]
hem_b = [at_k(hem, float(np.interp(s, Sh, range(181)))) for s in np.linspace(Sh[-1], s_side, NB + 1)]
HEMPT = hem_f[-1]
HEM_HALF = Sh[-1]
print("OUT hem half length mm %.0f, front %.0f; front %s side %s back %s" % (HEM_HALF * 1000, s_side * 1000, hem[0].to_tuple(4), HEMPT.to_tuple(4), hem[-1].to_tuple(4)))

# sleeve hem ring, from the underarm round the front to the top and back
SH, EL = Vector((0.152, -0.0326, 1.4763)), Vector((0.3783, -0.049, 1.325))
ARM = (EL - SH).normalized()
UP = (Vector((0, 0, 1)) - ARM * ARM.z).normalized()
FR = UP.cross(ARM)
if FR.y < 0:
    FR = -FR


def sleeve_raw(phi):
    """phi degrees from the top of the arm toward the front (negative: the back)."""
    s = lerp(S_BOT, S_TOP, 0.5 + 0.5 * math.cos(math.radians(phi)))
    cen = SH + ARM * s
    d = UP * math.cos(math.radians(phi)) + FR * math.sin(math.radians(phi))
    q, n = cast(cen, d, 0.2)
    return cen, d, (q - cen).length + SLEEVE_GAP


phis = np.arange(0, 360, 3.0)
rad = np.array([sleeve_raw(p)[2] for p in phis])
ft = np.fft.rfft(rad)
ft[5:] = 0
rad_s = np.fft.irfft(ft, len(rad))
rad_s += max(0.0, (rad - SLEEVE_GAP + 4.5 * MM - rad_s).max())


def sleeve_pt(phi):
    cen, d, _ = sleeve_raw(phi)
    return cen + d * float(np.interp(phi % 360, np.append(phis, 360), np.append(rad_s, rad_s[0])))


ring_fr = ml.resample([sleeve_pt(p) for p in np.linspace(180, 0, 91)], JF)    # bottom -> front -> top
ring_bk = ml.resample([sleeve_pt(p) for p in np.linspace(-180, 0, 91)], JB)   # bottom -> back -> top
slv = ring_fr + ring_bk[::-1][1:]                                             # ... -> bottom again
print("OUT sleeve hem round mm %.0f, arm gap %.1f..%.1f" % (sum((slv[i + 1] - slv[i]).length for i in range(len(slv) - 1)) * 1000,
                                                            (rad_s - rad + SLEEVE_GAP).min() * 1000, (rad_s - rad + SLEEVE_GAP).max() * 1000))

# ================================================================================================ the half shell's vertices
V, FIXED, KIND = [], [], []      # KIND: 0 free, 1 x = 0, 2 armhole plane, 3 side plane, 4 shoulder plane


def new(p, kind=0, fixed=False):
    V.append(Vector(p))
    FIXED.append(fixed)
    KIND.append(kind)
    return len(V) - 1


def inner(x, z):
    return Vector((0.35 * x, -0.005, min(z, 1.43)))


def out_from(p):
    a = inner(p.x, p.z)
    q, n = cast(a, p - a)
    return q + n * OFF if q is not None else p


hem_F = [new(p, 1 if i == 0 else 3 if i == NF else 0, True) for i, p in enumerate(hem_f)]
hem_B = [new(p, 1 if i == 0 else 3 if i == NB else 0, True) if i < NB else hem_F[-1] for i, p in enumerate(hem_b)]
side = [hem_F[-1]] + [new(HEMPT.lerp(UNDER, j / JU), 3) for j in range(1, JU)] + [new(UNDER, 2, True)]
AF = [side[-1]] + [new(p, 2) for p in ah_f[1:-1]] + [new(TIP, 4, True)]
AB = [side[-1]] + [new(p, 2) for p in ah_b[1:-1]] + [AF[-1]]
neck_F = [new(at_k(ring_seam, k), 1 if i == 0 else 4 if i == NFN else 0, True) for i, k in enumerate(kf)]
neck_B = [new(at_k(ring_seam, k), 1 if i == 0 else 0, True) if i < NBN else neck_F[-1] for i, k in enumerate(kb)]
sh = [neck_F[-1]] + [new(p, 4) for p in shoulder[1:-1]] + [AF[-1]]


def panel(hemrow, right, neckrow, n_cols, n_rows, front):
    """Vertex grid [row][col] of a panel, its inside new."""
    top = neckrow + sh[1:]
    z0, z1 = V[hemrow[0]], V[neckrow[0]]
    left = [hemrow[0]]
    for j in range(1, n_rows):
        p = z0.lerp(z1, j / n_rows)
        a = Vector((0, -0.005, min(p.z, 1.43)))
        d = Vector((0, 1 if front else -1, max(0.0, p.z - 1.43) * 6))
        q, n = cast(a, d)
        left.append(new(Vector((0, q.y + n.y * OFF, p.z)) if q else p, 1))
    left.append(neckrow[0])
    G = ml.coons([V[i][:] for i in hemrow], [V[i][:] for i in top], [V[i][:] for i in left], [V[i][:] for i in right])
    grid = [list(hemrow)]
    for j in range(1, n_rows):
        row = [left[j]]
        for i in range(1, n_cols):
            row.append(new(out_from(Vector(G[j, i]))))
        row.append(right[j])
        grid.append(row)
    grid.append(list(top))
    return grid


GF = panel(hem_F, side + AF[1:], neck_F, NF, RF, True)
GB = panel(hem_B, side + AB[1:], neck_B, NB, RB, False)
arm_ring = AF + AB[::-1][1:]                                    # UNDER -> front -> TIP -> back -> UNDER
NA = len(arm_ring) - 1
assert NA == JF + JB == len(slv) - 1
GS = [arm_ring]
for r in range(1, NS + 1):
    t = r / NS
    row = []
    for c_ in range(NA):
        a, b = V[arm_ring[c_]], slv[c_]
        row.append(new(a.lerp(b, t), 0, r == NS))
    GS.append(row + [row[0]])
# neckband: columns centre front -> neck point -> centre back
bc = neck_F + neck_B[::-1][1:]
kk = kf + kb[::-1][1:]
GN = [bc]
for r in range(1, NR + 1):
    t = r / NR
    GN.append([new(V[bc[i]].lerp(at_k(ring_top, kk[i]), t), 1 if i in (0, len(bc) - 1) else 0, r == NR) for i in range(len(bc))])
print("OUT half shell vertices", len(V))

# ------------------------------------------------------------------------------------------------ faces (half)
P = np.array([v[:] for v in V])
quads, qtag = [], []


def grid_quads(G, tag, out):
    fs = [(G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]) for j in range(len(G) - 1) for i in range(len(G[0]) - 1)]
    s = 0.0
    for f in fs:
        a, b, c_, d = (P[k] for k in f)
        s += np.sign(np.cross(c_ - a, d - b) @ out((a + b + c_ + d) / 4))
    if s < 0:
        fs = [tuple(reversed(f)) for f in fs]
    quads.extend(fs)
    qtag.extend([tag] * len(fs))


def from_body(p):
    q, n, _ = near(Vector(p))
    return np.array(n[:])


grid_quads(GF, TAGS["front"], from_body)
grid_quads(GB, TAGS["back"], from_body)
grid_quads(GS, TAGS["sleeve"], lambda p: np.array((Vector(p) - SH - ARM * (Vector(p) - SH).dot(ARM))[:]))
grid_quads(GN, TAGS["band"], from_body)

# ------------------------------------------------------------------------------------------------ relaxation
pairs = set()
for f in quads:
    for a, b in zip(f, f[1:] + f[:1]):
        pairs.add((min(a, b), max(a, b)))
E = np.array(sorted(pairs))
n_v = len(P)
KIND_ = np.array(KIND)
FIX = np.array(FIXED)
mid = KIND_ == 1
# a mid-line vertex sees its neighbour off the line twice (the mirrored one), its line neighbours once
w_ab = np.ones(len(E))
w_ba = np.ones(len(E))
w_ab[mid[E[:, 0]] & ~mid[E[:, 1]]] = 2      # weight of E1 in E0's mean
w_ba[mid[E[:, 1]] & ~mid[E[:, 0]]] = 2
NIPV = np.array([nip[0]])


def weights(P):
    """Edge weights: 1, up to DENSE near the nipple, which draws the grid's lines together there."""
    m_ = (P[E[:, 0]] + P[E[:, 1]]) / 2
    r = np.linalg.norm(m_ - NIPV[0], axis=1)
    g = 1 + (DENSE - 1) * np.exp(-(r / 0.026) ** 2)
    return w_ab * g, w_ba * g


def local_h(P):
    return tl.local_h(P, E, n_v)


DENSE = float(OPT.get("dense", 2.6))
W_STEP = 0.8
hloc = local_h(P)
is_band = np.zeros(n_v, bool)
is_band[[i for r in GN[1:] for i in r]] = True
is_sleeve = np.zeros(n_v, bool)
is_sleeve[[i for r in GS[1:] for i in r]] = True


def fields(P):
    off = np.full(n_v, OFF)
    off[is_band] = OFF_BAND + 0.4 * MM
    L = np.full(n_v, BRIDGE)
    under = ml.smoothstep(1.375, 1.335, P[:, 2]) if False else np.clip((1.372 - P[:, 2]) / 0.045, 0, 1)
    under = under * under * (3 - 2 * under)
    L[~is_sleeve] = (BRIDGE + (BRIDGE_HANG - BRIDGE) * under)[~is_sleeve]
    L[is_sleeve] = 60 * MM
    L[is_band] = 25 * MM
    kap = W_STEP / 4 * (hloc / L) ** 2
    return off, kap


move = ~FIX
_st = {}
# The centre lines keep their heights (they move only in y): left free, the front's piled up under the scoop and rose
# 2.7 mm above the binding's seam, its rows 0.4 mm apart there, and folded into the binding (v2 relaxed) [measured]
CZ = np.array([g[j][0] for g in (GF, GB) for j in range(1, len(g) - 1)])
CZ0 = P[CZ, 2].copy()


def state(P, it):
    if it % 25 == 0:
        wa, wb = weights(P)
        deg = np.zeros(n_v)
        np.add.at(deg, E[:, 0], wa)
        np.add.at(deg, E[:, 1], wb)
        _st.update(wa=wa, wb=wb, deg=deg)
        global hloc
        hloc = local_h(P)
    off, kap = fields(P)
    return _st["wa"], _st["wb"], _st["deg"], off, kap


# A stretched knit: the approved front view shows one smooth form across the bust, no dip between the breasts (v2
# relaxed as the Y2K tee sank 23-28 mm there). Each horizontal section in front lies on the fit body's section hull
# (modelling.md, "Spanning the cleavage"; the Sock Hop top's window).
HULLS_F = tl.FrontHulls(FB.PF, FB.E)


def cleavage(P):
    """1 in front between and round the breasts, 0 elsewhere."""
    return (np.clip((P[:, 1] - 0.04) / 0.04, 0, 1) * np.clip((0.11 - np.abs(P[:, 0])) / 0.05, 0, 1)
            * np.clip((P[:, 2] - 1.29) / 0.03, 0, 1) * np.clip((1.455 - P[:, 2]) / 0.03, 0, 1))


def constrain(Q):
    a = move & (cleavage(Q) > 0)
    Q[a, :2] += HULLS_F.push(Q[a], cleavage(Q[a]), OFF)
    k = KIND_
    Q[k == 1, 0] = 0
    a = (k == 2) & move
    Q[a, 0] = PLANE(Q[a, 2])
    a = (k == 3) & move
    Q[a, 1] = SIDE_Y(Q[a, 2])
    a = (k == 4) & move
    Q[a, 1] = SHOULDER_Y
    Q[CZ, 2] = CZ0


P = tl.relax(P, E, move, mid, ITERS, FIT, state, constrain, step=W_STEP, log=print)


# ================================================================================================ checks of the bare shell
d_fit = np.array([near(Vector(p))[2] for p in P]) * 1000
for name, ids in (("front", [i for r in GF for i in r]), ("back", [i for r in GB for i in r]), ("sleeve", [i for r in GS[1:] for i in r]),
                  ("band", [i for r in GN[1:] for i in r])):
    d = d_fit[sorted(set(ids))]
    print("OUT off the fit body mm %-6s min %.2f median %.2f p90 %.2f max %.2f" % (name, d.min(), np.median(d), np.percentile(d, 90), d.max()))
VF = BVHTree.FromPolygons([Vector(p) for p in P], quads)
for z in (1.42, 1.40, 1.38, 1.36, 1.34, 1.32, 1.30):
    row = [VF.ray_cast(Vector((x, 0.4, z)), Vector((0, -1, 0)), 0.5)[0] for x in np.arange(0.0005, 0.12, 0.004)]
    ys = [q.y * 1000 if q else -999 for q in row]
    print("OUT cloth at z %.2f: middle y %.1f, farthest %.1f at x %.0f, valley %.1f mm" % (z, ys[0], max(ys), np.argmax(ys) * 4, max(ys) - ys[0]))
(ROOT / "temp/pop-princess").mkdir(parents=True, exist_ok=True)
np.savez(ROOT / "temp/pop-princess/top_half.npz", P=P, quads=np.array(quads), tags=np.array(qtag))

# ================================================================================================ edges and thickness (half)
VN = np.zeros_like(P)


def normals_of(P, quads, mirror_mid=True):
    N = np.zeros((len(P), 3))
    for f in quads:
        pts = P[list(f)]
        n = np.cross(pts[2] - pts[0], pts[-1] - pts[1]) if len(f) == 4 else np.cross(pts[1] - pts[0], pts[2] - pts[0])
        for k in f:
            N[k] += n
    if mirror_mid:
        N[np.abs(P[:, 0]) < 1e-9, 0] = 0
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)


VN = normals_of(P, quads)
VL = [Vector(p) for p in P]
BAND_STEP, BAND_T, SLEEVE_T = 0.9 * MM, 1.5 * MM, 1.1 * MM


def add(p):
    VL.append(Vector(p))
    return len(VL) - 1


def replace_quads(tag):
    """Drops the grid's quads of a tag so a rebuilt version can be added."""
    keep_ = [i for i, t in enumerate(qtag) if t != tag]
    quads[:] = [quads[i] for i in keep_]
    qtag[:] = [qtag[i] for i in keep_]


def strip(rows, tag, out_sign_ref):
    """Quads between rows of vertex indices, oriented like out_sign_ref (a function of the face centre)."""
    fs = [(rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]) for j in range(len(rows) - 1) for i in range(len(rows[0]) - 1)]
    s = 0.0
    for f in fs:
        a, b, c_, d = (np.array(VL[k][:]) for k in f)
        s += np.sign(np.cross(c_ - a, d - b) @ np.array(out_sign_ref((a + b + c_ + d) / 4)))
    if s < 0:
        fs = [tuple(reversed(f)) for f in fs]
    quads.extend(fs)
    qtag.extend([tag] * len(fs))


# ------------------------------------------------------------------------------------------------ the scoop: a flat cut
def keep(p):
    """Positive on the cloth that stays: below the scoop's ellipse (the front's or the back's, by the shoulder's plane)."""
    x = abs(p[0])
    if x >= SCOOP_X:
        return 1.0
    zf = SCOOP_ZF if p[1] > SHOULDER_Y - 1e-6 else SCOOP_ZB
    return SCOOP_ZS - (SCOOP_ZS - zf) * math.sqrt(1 - (x / SCOOP_X) ** 2) - p[2]


replace_quads(TAGS["band"])                       # the crew neck's binding goes with the cut
half_n0 = len(VL)
SV = {}
cut_v, eid = set(), {}


def sv(k):
    if k not in SV:
        SV[k] = keep(VL[k])
    return SV[k]


def crossing(a, b):
    """Where the cut passes between a kept vertex a and a cut-away b, on the edge (one vertex per edge, so the front and
    back panels share it on the shoulder seam); a kept corner within 6% of it is used instead (a sliver otherwise)."""
    key = (min(a, b), max(a, b))
    if key not in eid:
        pa, pb = VL[a], VL[b]
        lo, hi = 0.0, 1.0
        for _ in range(30):
            m_ = (lo + hi) / 2
            if keep(pa.lerp(pb, m_)) >= 0:
                lo = m_
            else:
                hi = m_
        eid[key] = a if lo < 0.06 else add(pa.lerp(pb, lo))
        cut_v.add(eid[key])
    return eid[key]


# A grid corner within SNAP of an edge's length of the cut moves onto it first: clipped as they lay, 32 of the 123 cells
# along the cut were under 1 mm across (0.14 the thinnest) and shaded as notches along the binding's seam (v3).
SNAP = 0.35                  # [mine]
pe = {}
for f, tg_ in zip(quads, qtag):
    if tg_ in (TAGS["front"], TAGS["back"]):
        for a_, b_ in zip(f, f[1:] + f[:1]):
            pe.setdefault(a_, set()).add(b_)
            pe.setdefault(b_, set()).add(a_)


def edge_cross(a, b):
    """Fraction from a along a -> b where the cut passes (a and b on either side)."""
    lo, hi = 0.0, 1.0
    sa = sv(a) >= 0
    for _ in range(30):
        m_ = (lo + hi) / 2
        if (keep(VL[a].lerp(VL[b], m_)) >= 0) == sa:
            lo = m_
        else:
            hi = m_
    return lo


snaps = {}
for a_, others in pe.items():
    on_mid, on_seam = abs(VL[a_].x) < 1e-9, abs(VL[a_].y - SHOULDER_Y) < 1e-7
    best = None
    for b_ in others:
        if (sv(a_) >= 0) == (sv(b_) >= 0):
            continue
        if on_mid and abs(VL[b_].x) >= 1e-9 or on_seam and abs(VL[b_].y - SHOULDER_Y) >= 1e-7:
            continue                              # the middle and the shoulder seam stay on their lines
        f_ = edge_cross(a_, b_)
        if f_ < SNAP and (best is None or f_ < best[0]):
            best = (f_, VL[a_].lerp(VL[b_], f_))
    if best is not None:
        snaps[a_] = best[1]
for a_, q_ in snaps.items():
    VL[a_] = q_
    SV[a_] = 0.0
for a_ in pe:
    if a_ not in snaps:
        SV.pop(a_, None)
print("OUT scoop cut: %d grid corners moved onto it" % len(snaps))

kept_f, kept_t = [], []
for f, tg_ in zip(quads, qtag):
    if tg_ not in (TAGS["front"], TAGS["back"]) or min(sv(k) for k in f) >= 0:
        kept_f.append(f)
        kept_t.append(tg_)
        continue
    poly = []
    for k in range(len(f)):
        a_, b_ = f[k], f[(k + 1) % len(f)]
        if sv(a_) >= 0:
            poly.append(a_)
        if (sv(a_) >= 0) != (sv(b_) >= 0):
            poly.append(crossing(a_, b_) if sv(a_) >= 0 else crossing(b_, a_))
    poly = [v for n_, v in enumerate(poly) if v != poly[n_ - 1]]
    if len(poly) < 3:
        continue
    # a clipped cell of five or six corners: a quad and triangles (left whole, the export splits it its own way)
    for part_ in ([poly] if len(poly) <= 4 else [poly[:4]] + [[poly[0], poly[k], poly[k + 1]] for k in range(3, len(poly) - 1)]):
        kept_f.append(tuple(part_))
        kept_t.append(tg_)
quads[:], qtag[:] = kept_f, kept_t

def cut_edge():
    """The cut edge, in order from the centre front over the shoulder to the centre back, and its neighbours."""
    cnt = {}
    for f, tg_ in zip(quads, qtag):
        if tg_ in (TAGS["front"], TAGS["back"]):
            for a_, b_ in zip(f, f[1:] + f[:1]):
                cnt[(min(a_, b_), max(a_, b_))] = cnt.get((min(a_, b_), max(a_, b_)), 0) + 1
    nb = {}
    for (a_, b_), c_ in cnt.items():
        if c_ == 1 and a_ in cut_v and b_ in cut_v:
            nb.setdefault(a_, []).append(b_)
            nb.setdefault(b_, []).append(a_)
    assert all(len(v) <= 2 for v in nb.values()), "the cut edge branches"
    bc = [next(k for k in nb if abs(VL[k].x) < 1e-9 and VL[k].y > 0)]
    while True:
        nxt = [k for k in nb[bc[-1]] if k not in bc]
        if not nxt:
            break
        bc.append(nxt[0])
    assert abs(VL[bc[-1]].x) < 1e-9 and VL[bc[-1]].y < 0, "the cut edge does not reach the centre back"
    return bc, nb


# Two crossings next to a corner just past the cut fall close together (0.11 mm apart, v3): such a pair is merged into
# one point, a grid corner if either is one, else their middle, and the faces they shared lose that corner.
MERGE = 1.2 * MM             # [mine]: under a third of the cut's median spacing (4.3 mm)
bc, nb = cut_edge()
merged = 0
while True:
    pair = next(((a_, b_) for a_, b_ in zip(bc, bc[1:]) if (VL[a_] - VL[b_]).length < MERGE), None)
    if pair is None:
        break
    a_, b_ = pair
    if b_ < half_n0 and a_ >= half_n0:
        a_, b_ = b_, a_
    if a_ >= half_n0 and b_ >= half_n0:
        VL[a_] = (VL[a_] + VL[b_]) / 2
    if abs(VL[b_].x) < 1e-9:                      # a point on the middle stays there
        VL[a_] = VL[b_].copy()
    new_f, new_t = [], []
    for f, tg_ in zip(quads, qtag):
        f = [a_ if k == b_ else k for k in f]
        f = [v for n_, v in enumerate(f) if v != f[n_ - 1]]
        if len(set(f)) >= 3:
            new_f.append(tuple(f))
            new_t.append(tg_)
    quads[:], qtag[:] = new_f, new_t
    merged += 1
    bc, nb = cut_edge()
print("OUT scoop cut: merged %d close pairs" % merged)
inward = {}
for f, tg_ in zip(quads, qtag):
    if tg_ in (TAGS["front"], TAGS["back"]):
        c_ = sum((VL[k] for k in f), Vector()) / len(f)
        for k in f:
            if k in nb:
                inward[k] = inward.get(k, Vector()) + (c_ - VL[k])
ce = [VL[k] for k in bc]
gaps = [(ce[i + 1] - ce[i]).length * 1000 for i in range(len(ce) - 1)]
print("OUT scoop cut: %d edge points (%d of them grid corners), spacing mm min %.2f median %.2f max %.2f, half length mm %.0f"
      % (len(bc), sum(1 for k in bc if k < half_n0), min(gaps), float(np.median(gaps)), max(gaps), sum(gaps)))

# the binding: from each point of the cut, BAND_W up the body square to the cut, from the shell's offset to OFF_BAND


def out_to(q, off):
    """q pushed out to `off` off the fit body where it is nearer, never drawn in: across the spine's groove the cloth
    spans 8.7 mm off it, and setting it on the nearest point's normal held the walk there (v3: the centre back 8 mm low)."""
    c0, n, d = near(q)
    return q + n * (off - d) if d < off else q


cols = len(bc)
raw, rawn = [], []
for i, k in enumerate(bc):
    p0 = VL[k].copy()
    if i in (0, cols - 1):
        q_ = VL[bc[1 if i == 0 else cols - 2]]
        tg = Vector(((q_.x - (-q_.x)) * (1 if i == 0 else -1), 0, 0)).normalized()
    else:
        tg = (VL[bc[i + 1]] - VL[bc[i - 1]]).normalized()
    col, nrm = [p0], [near(p0)[1]]
    q_ = p0.copy()
    steps = 8 * NR
    for s_ in range(1, steps + 1):
        n_ = near(q_)[1]
        d_ = tg.cross(n_)
        d_ = (d_ if d_.dot(inward[k]) < 0 else -d_).normalized()
        q_ = q_ + d_ * (BAND_W / steps)
        q_ = out_to(q_, OFF + (OFF_BAND - OFF) * s_ / steps)
        if i in (0, cols - 1):
            q_.x = 0.0
        if s_ % 8 == 0:
            col.append(q_.copy())
            nrm.append(near(q_)[1])
    raw.append(col)
    rawn.append(nrm)
# the top edge evened along the scoop (each column walked alone), ends held on the middle
for r in range(1, NR + 1):
    row = smooth_open([raw[i][r] for i in range(cols)], 3)
    for i in range(1, cols - 1):
        raw[i][r] = out_to(row[i], OFF + (OFF_BAND - OFF) * r / NR)
top_f = [raw[i][NR] for i in range(cols) if VL[bc[i]].y > SHOULDER_Y]
for x_, z_ in PAINTED_TOP:
    q_ = min(top_f, key=lambda v: abs(v.x - x_))
    print("OUT binding top at x %.3f: z %.4f, the views %.4f, %+.1f mm" % (q_.x, q_.z, z_, (q_.z - z_) * 1000))
print("OUT binding top: centre back z %.4f (views 1.467), highest %s" % (raw[-1][NR].z, max((raw[i][NR] for i in range(cols)), key=lambda v: v.z).to_tuple(4)))

# a step up at its seam, a turned top, a facing inside. The step starts half a millimetre up the binding, on a flat strip:
# at the seam itself its downward normal shared the cut's uneven cells and shaded as teeth under the binding (v3)
prof = ((0.05, 0.0), (0.09, 0.55), (0.14, 0.95), (0.28, 1.0), (0.46, 1.0), (0.64, 1.0), (0.82, 1.0), (0.93, 0.95), (0.985, 0.72))
bands = [list(bc)]


def col_at_t(i, t):
    x = t * NR
    r = min(int(x), NR - 1)
    return raw[i][r].lerp(raw[i][r + 1], x - r), rawn[i][r].lerp(rawn[i][r + 1], x - r).normalized()


for t, o in prof:
    row = []
    for i in range(cols):
        p, n = col_at_t(i, t)
        q = p + n * BAND_STEP * o
        if i in (0, cols - 1):
            q.x = 0
        row.append(add(q))
    bands.append(row)
inner_rows = []
for t, o in ((1.0, 0.15), (0.985, -0.35), (0.90, -0.62), (0.70, -0.66), (0.45, -0.66)):
    row = []
    for i in range(cols):
        p, n = col_at_t(i, t)
        q = p + n * BAND_STEP * o
        if i in (0, cols - 1):
            q.x = 0
        row.append(add(q))
    inner_rows.append(row)
strip(bands + inner_rows[:1], TAGS["band"], from_body)
strip([inner_rows[0]] + inner_rows[1:], TAGS["band_in"], lambda p: -from_body(p))

# the sleeve's hem: turned, with a facing 11 mm deep
n_s = VN
row_e = GS[-1]
al = [(Vector(P[GS[-1][c_]]) - Vector(P[GS[-2][c_]])).normalized() for c_ in range(NA)]
rows = [list(row_e)]
for d_al, d_n in ((0.40 * MM, -0.35 * MM), (0.40 * MM, -0.85 * MM), (0.0, -SLEEVE_T)):
    r_ = [add(Vector(P[row_e[c_]]) + al[c_] * d_al + Vector(n_s[row_e[c_]]) * d_n) for c_ in range(NA)]
    rows.append(r_ + [r_[0]])


def sleeve_back(c_, dist):
    """The sleeve's surface dist above its edge along column c_."""
    left = dist
    for r in range(NS, 0, -1):
        a, b = Vector(P[GS[r][c_]]), Vector(P[GS[r - 1][c_]])
        L = (b - a).length
        if left <= L:
            t = left / L
            return a.lerp(b, t), Vector(VN[GS[r][c_]]).lerp(Vector(VN[GS[r - 1][c_]]), t).normalized()
        left -= L
    return Vector(P[GS[0][c_]]), Vector(VN[GS[0][c_]])


for dist in (FACING * 0.33, FACING * 0.67, FACING):
    r_ = []
    for c_ in range(NA):
        p, n = sleeve_back(c_, dist)
        r_.append(add(p - n * SLEEVE_T))
    rows.append(r_ + [r_[0]])
sl_axis = lambda p: -np.array((Vector(p) - SH - ARM * (Vector(p) - SH).dot(ARM))[:])   # noqa: E731
strip(rows, TAGS["sleeve_in"], sl_axis)

# the hem: turned, with a facing inside (objects.md row 4: it shows from below between the breasts)
body_q = [f for f, tg in zip(quads, qtag) if tg in (TAGS["front"], TAGS["back"]) and len(f) == 4]
hem_edge = list(GF[0]) + list(GB[0])[::-1][1:]                  # centre front -> side -> centre back
shell = tl.Shell(np.array([v[:] for v in VL]), body_q)
hem_rows = tl.turned_edge(shell, body_q, hem_edge, FACING, HEM_T, mid_ends=True)
hem_idx = [[add(Vector(p)) for p in row] for row in hem_rows]
for f in tl.strip_faces(body_q, hem_edge, hem_idx):
    quads.append(f)
    qtag.append(TAGS["hem_in"])

# ================================================================================================ whole shell
half_n = len(VL)
X = np.array([v[:] for v in VL])
onmid = np.abs(X[:, 0]) < 1e-9
mirror = np.arange(half_n)
extra = np.flatnonzero(~onmid)
mirror[extra] = half_n + np.arange(len(extra))
XX = np.vstack([X, X[extra] * [-1, 1, 1]])
lf, lt = list(quads), list(qtag)
rf = [tuple(reversed([int(mirror[k]) for k in f])) for f in lf]
allf = lf + rf
used = np.unique([k for f in allf for k in f])   # the crew neck's binding and the cut-away cloth have no faces
to = np.full(len(XX), -1)
to[used] = np.arange(len(used))
XX_all, XX = XX, XX[used]
allf = [tuple(int(to[k]) for k in f) for f in allf]
part = ml.Part()
part.add([Vector(p) for p in XX], allf, lt + lt)
obj, tris = ml.make_object("PP_Top", part, COLL, MAT, tag_attr=ATTR)
print("OUT top: verts", len(part.verts), "tris", tris, {k: sum(1 for t in part.tags if t == v) for k, v in TAGS.items()})

# ================================================================================================ gate
me = {"PP_Top": ml.world_mesh(obj, triangles=True)}
own, between = ml.crossings(me, against=["PP_Top"])
print("OUT self crossings", own["PP_Top"])
t_tee = BVHTree.FromPolygons(me["PP_Top"][0], me["PP_Top"][1], all_triangles=True)
print("OUT crossing the body", len(t_tee.overlap(SKIN)))
if own["PP_Top"]:
    TV, TT = me["PP_Top"]
    sets = ml.keyed(TV, TT)
    shown = 0
    for a, b in t_tee.overlap(t_tee):
        if a < b and not (sets[a] & sets[b]):
            print("OUT   at", [round(x, 4) for x in sum((TV[k] for k in TT[a]), Vector()) / 3])
            shown += 1
            if shown > 12:
                break
so = ml.skin_offsets(me["PP_Top"][0], SKIN)
tagv = np.zeros(len(part.verts), int)
for f, t in zip(part.faces, part.tags):
    for k in f:
        tagv[k] = t
for name, t in TAGS.items():
    d = so[tagv == t]
    at = np.array([v[:] for v in me["PP_Top"][0]])[tagv == t][int(np.argmin(d))]
    print("OUT off the skin mm %-9s min %.2f p1 %.2f median %.2f p99 %.2f max %.2f; least at" % (name, d.min(), np.percentile(d, 1), np.median(d), np.percentile(d, 99), d.max()), at.round(4))
# the skin's nearest approach: over the triangles, not only the vertices
cent = []
for f in me["PP_Top"][1]:
    a, b, c_ = (me["PP_Top"][0][k] for k in f)
    cent += [(a + b + c_) / 3, (a + b) / 2, (b + c_) / 2, (c_ + a) / 2]
d = ml.skin_offsets(cent, SKIN)
i = int(np.argmin(d))
print("OUT least clearance over faces mm %.2f at" % d[i], [round(x, 4) for x in cent[i]])
# quad shape
Pn = XX_all
el = np.array([np.linalg.norm(Pn[a] - Pn[b]) for a, b in E]) * 1000
k_ = int(np.argmax(el))
print("OUT longest edge at", Pn[E[k_, 0]].round(4), Pn[E[k_, 1]].round(4))
print("OUT edge mm p1 %.2f median %.2f p99 %.2f max %.2f" % (np.percentile(el, 1), np.median(el), np.percentile(el, 99), el.max()))
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(dict(tris=tris, crossings_self=own["PP_Top"], crossings_body=len(t_tee.overlap(SKIN)),
                                  least_clearance_mm=round(float(d[i]), 2)), indent=1) + "\n", encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
