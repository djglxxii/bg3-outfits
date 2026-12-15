"""Santa's Enchantress skirt: the black leather belt over the skirt, through the six belt loops, its square gold buckle
and the belt's tongue (SE_Belt, SE_Buckle; HUM_F, camp clothes item projects/santa-enchantress-clothes).

Route (pieces.json belt, buckle): our Sock Hop belt (tools/create_sock_hop_belt.py, passed in game), copied, with:
- the band laid on the skirt, not the body: each row on the skirt's own section hull at its height plus BELT_GAP, the
  hull smoothed round the ring as there; the band slopes as the loops were built for it (50 mm, front 104.5-109.5 cm,
  back 105.5-110.5 above the sole; tools/create_santa_enchantress_belt_loops.py BELT);
- the band symmetric: each row's radius the larger of her left's and her right's (the skirt's slit is far below it);
- the buckle square at the centre front, 72 mm wide (pieces.json buckle, outer 72 x 63), the prong toward her left,
  and the tongue running 95 mm past the frame toward her left (a woman's belt in the picture), under the left front
  belt loop, which stands over two thicknesses for it;
- the holes are painted (small hardware), not modelled.
Regions (SE_Region): band 74, tongue 75, buckle 76, prong 77. Collection SE_ClothesItem, material SE_Clothes.

  tools\\bin\\blender.cmd --background reference/game/workbench/santa-enchantress.blend --python-exit-code 1
      --python tools/create_santa_enchantress_belt.py -- [--save]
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
REPORT = ROOT / "projects/santa-enchantress-clothes/review/stage3-belt.json"
MM = ml.MM
COLL, MAT, ATTR = "SE_ClothesItem", "SE_Clothes", "SE_Region"
TAGS = dict(band=74, tip=75, buckle=76, prong=77)
BODY, SKIRT = "HUM_F_NKD_Body_A_Mesh", "SE_Skirt"
SOLE, CY = -0.00676, -0.0199
BELT_CM = dict(front=(104.5, 109.5), back=(105.5, 110.5))    # the loops' belt [tools/create_santa_enchantress_belt_loops.py]

# ------------------------------------------------------------------------------------------------ design
BELT_OFF = 1.1 * MM         # inner face off the skirt's hull [the loops' BELT_GAP]
BELT_T = 3.0 * MM           # leather [pieces.json]
RING_SIG = 6.0
RING_TOL = 0.5 * MM
NW = 12                     # rows across the band (Sock Hop 6: on the skirt's hip the 8 mm rows cut into the velvet)
N_HALF = 80
EDGE_STEPS = 4
FRAME_HU = 36.0 * MM        # 72 mm wide [pieces.json buckle]
BAR = 5.0 * MM              # [pieces.json]
CBAR = 4.5 * MM
FRAME_T = 4.0 * MM          # [pieces.json]
FRAME_CH = 1.5 * MM
FRAME_RC = 5.5 * MM
GAP = 0.3 * MM
TIP_T = 2.5 * MM
TIP_RUN = 95 * MM           # past the frame [pieces.json belt]
TIP_RC = 9 * MM
PRONG_R = 1.3 * MM
SIDE = 1.0                  # the tongue and prong toward her left (+sigma)

body = bpy.data.objects[BODY]
skirt = bpy.data.objects[SKIRT]
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
for o in (body, skirt):
    pass
rig = bpy.data.objects["Armature"]
rig.data.pose_position = "REST"
bpy.context.view_layer.update()
BV, BF = ml.world_mesh(body, triangles=True)
SKIN = BVHTree.FromPolygons(BV, BF, all_triangles=True)
AXY = CY


def ray(hull, deg):
    th = math.radians(deg)
    return ml.ray_poly((0.0, AXY), (math.sin(th), math.cos(th)), hull)


def ray_x(hull, deg, sx):
    th = math.radians(deg)
    return ml.ray_poly((0.0, AXY), (sx * math.sin(th), math.cos(th)), hull)


def z_of(deg, k):
    w = (1 - math.cos(math.radians(deg))) / 2           # 0 at the front middle, 1 at the back
    zb = BELT_CM["front"][0] + (BELT_CM["back"][0] - BELT_CM["front"][0]) * w
    zt = BELT_CM["front"][1] + (BELT_CM["back"][1] - BELT_CM["front"][1]) * w
    zb, zt = zb + BELT_T / 2 / .01, zt - BELT_T / 2 / .01     # the rounded edges inside the 50 mm (they ran 1.5 mm past it, under the loops' sewn ends)
    return SOLE + (zb + (zt - zb) * k / NW) / 100


# ================================================================================================ the band's inner face
DEG = np.arange(0.0, 180.001, 0.25)
# the skirt's outer face by rays from outside, both sides (v1 read its section's convex hull: across the front the
# hull bridged the belly's flat 7-10 mm off the velvet, and the belt stood off it in the air)
SV, ST = ml.world_mesh(skirt, triangles=True)
SKT = BVHTree.FromPolygons(SV, ST, all_triangles=True)


def skirt_r(deg, z, sx):
    th = math.radians(deg)
    d = Vector((sx * math.sin(th), math.cos(th), 0.0))
    o = Vector((0.0, AXY, z)) + d * .4
    h = SKT.ray_cast(o, -d, .4)
    return .4 - h[3] if h[0] is not None else 0.0


R = np.zeros((len(DEG), NW + 1))
ZG = np.zeros((len(DEG), NW + 1))
for i, a in enumerate(DEG):
    for k in range(NW + 1):
        z = z_of(float(a), k)
        ZG[i, k] = z
        R[i, k] = max(skirt_r(float(a), z, 1), skirt_r(float(a), z, -1)) + BELT_OFF
# Her waist's hull is a polygon with a corner of 10-15 degrees every 10-18 mm (her mesh is coarse there), and a band laid
# on it shows each one. Smoothed along the ring (a Gaussian over RING_SIG of turn), cutting the corners by at most
# RING_TOL; then up and down, never in.


def gauss_ring(col, sig):
    """Gaussian over the half ring's samples (0.25 degree apart), mirrored at the front and back middles."""
    k = int(3 * sig / 0.25)
    w = np.exp(-0.5 * (np.arange(-k, k + 1) * 0.25 / sig) ** 2)
    w /= w.sum()
    pad = np.concatenate([col[k:0:-1], col, col[-2:-k - 2:-1]])
    return np.convolve(pad, w, mode="valid")


R0 = R.copy()
# The skirt is MD cloth, already smooth round the ring; its radius climbs fast from the front to the hips, and
# smoothing the radius by angle (Sock Hop's Gaussian over 6 degrees) pushed the band 7 mm off the velvet there. So
# only a light smoothing, kept between the skirt (+ the gap) and RING_TOL outside it. Holes in the read (the zip's
# hairline at the centre back) are filled from their neighbours first.
for k in range(NW + 1):
    col = R0[:, k]
    bad = col < BELT_OFF + .05
    if bad.any():
        col[bad] = np.interp(DEG[bad], DEG[~bad], col[~bad])
    R0[:, k] = col
    R[:, k] = np.clip(gauss_ring(col, 2.0), col, col + RING_TOL)
RING_CUT = 0.0
# Under the buckle the leather is held straight up and down by the metal frame (review 2026-12-14: laid on a band that
# followed the skirt in and out, the straight frame had to stand 4.7 mm off it and floated). Each column there is a
# straight line across the band, moved out until it clears the skirt, faded back to the band over 12 degrees.
STRAIGHT_DEG, FADE_DEG = 19.0, 12.0
_k = np.arange(NW + 1)
for i, a in enumerate(DEG):
    w = 1.0 if a <= STRAIGHT_DEG else max(0.0, 1 - (a - STRAIGHT_DEG) / FADE_DEG)
    if w <= 0:
        continue
    b_, a_ = np.polyfit(_k, R[i], 1)
    lin = a_ + b_ * _k
    lin += max(0.0, float((R0[i] - lin).max()))
    R[i] = w * lin + (1 - w) * R[i]
# (Sock Hop smoothed the rows up and down, never in: on the skirt's waist, which turns in sharply above the seat and
# under the belly, that held the band 7-8 mm off the velvet. Here the band follows the skirt up and down.)


def zk(deg, k):
    return float(np.interp(deg, DEG, ZG[:, k]))


def ring_pt(deg, r, z):
    th = math.radians(deg)
    return Vector((0.0 if deg in (0.0, 180.0) else math.sin(th) * r, AXY + math.cos(th) * r, z))


# equal steps along the band's middle row
mid = [ring_pt(a, r, ZG[i, NW // 2]) for i, (a, r) in enumerate(zip(DEG, R[:, NW // 2]))]
arc = np.concatenate([[0.0], np.cumsum([(b - a).length for a, b in zip(mid, mid[1:])])])
deg_s = np.interp(np.linspace(0, arc[-1], N_HALF + 1), arc, DEG)
deg_s[0], deg_s[-1] = 0.0, 180.0
PIN = [[ring_pt(float(a), float(np.interp(a, DEG, R[:, k])), zk(float(a), k)) for k in range(NW + 1)] for a in deg_s]


def mirror(v):
    return Vector((-v.x, v.y, v.z))


def nbr(P, s, k):
    if s < 0:
        return mirror(P[-s][k])
    if s > N_HALF:
        return mirror(P[2 * N_HALF - s][k])
    return P[s][k]


NN, UU = [], []
for s in range(N_HALF + 1):
    nrow, urow = [], []
    for k in range(NW + 1):
        dS = nbr(PIN, s + 1, k) - nbr(PIN, s - 1, k)
        dK = PIN[s][min(k + 1, NW)] - PIN[s][max(k - 1, 0)]
        n = dS.cross(dK).normalized()
        p = PIN[s][k]
        if n.dot(Vector((p.x, p.y - AXY, 0.0))) < 0:
            n = -n
        u = (dK - n * n.dot(dK)).normalized()
        if s in (0, N_HALF):
            n.x, u.x = 0.0, 0.0
            n.normalize()
            u.normalize()
        nrow.append(n)
        urow.append(u)
    NN.append(nrow)
    UU.append(urow)
POUT = [[PIN[s][k] + NN[s][k] * BELT_T for k in range(NW + 1)] for s in range(N_HALF + 1)]

# ================================================================================================ the band
half = ml.Part()
V, sections = [], []
for s in range(N_HALF + 1):
    loop = [PIN[s][k] for k in range(NW, -1, -1)]               # inner face, top to bottom
    n0, u0 = NN[s][0], UU[s][0]
    cb = PIN[s][0] + n0 * (BELT_T / 2)
    loop += [cb + (-n0 * math.cos(f) - u0 * math.sin(f)) * (BELT_T / 2)
             for f in np.linspace(0, math.pi, EDGE_STEPS + 1)[1:-1]]
    loop += [POUT[s][k] for k in range(NW + 1)]                 # outer face, bottom to top
    n1, u1 = NN[s][NW], UU[s][NW]
    ct = PIN[s][NW] + n1 * (BELT_T / 2)
    loop += [ct + (n1 * math.cos(f) + u1 * math.sin(f)) * (BELT_T / 2)
             for f in np.linspace(0, math.pi, EDGE_STEPS + 1)[1:-1]]
    if s in (0, N_HALF):
        for p in loop:
            p.x = 0.0
    sections.append((loop, PIN[s][NW // 2] + NN[s][NW // 2] * (BELT_T / 2)))
m = len(sections[0][0])
for loop, _ in sections:
    V += loop
# One winding for every quad, set by a quad on the outer face: the loops all run the same way. (Facing each quad away
# from the section's middle flips those near the edges of a section 57 mm tall and 3 mm thick wherever the band curves
# up and down.)
k_out = NW + 1 + (EDGE_STEPS - 1) + NW // 2              # a point on the outer face's middle row
q0 = [k_out, k_out + 1, m + k_out + 1, m + k_out]
flip = ml.newell(V, q0).dot(NN[0][NW // 2] + NN[1][NW // 2]) < 0
F = []
for s in range(N_HALF):
    for k in range(m):
        k1 = (k + 1) % m
        q = [s * m + k, s * m + k1, (s + 1) * m + k1, (s + 1) * m + k]
        F.append(tuple(reversed(q)) if flip else tuple(q))
half.add(V, F, [TAGS["band"]] * len(F))
band, dropped = ml.pair_welded(half)
n_band = len(band.faces)

# ================================================================================================ the band's surface as a map
# (sigma along the band from the front middle, + toward her left; v up the face from its middle row; h out from the
# outer face) -> a point. Rigid parts and the tip are laid out in it.
mid_out = [POUT[s][NW // 2] for s in range(N_HALF + 1)]
SIG = np.concatenate([[0.0], np.cumsum([(b - a).length for a, b in zip(mid_out, mid_out[1:])])])
VK = []
for s in range(N_HALF + 1):
    c = np.concatenate([[0.0], np.cumsum([(POUT[s][k + 1] - POUT[s][k]).length for k in range(NW)])])
    VK.append(c - c[NW // 2])
V_LO = max(v[0] for v in VK)
V_HI = min(v[-1] for v in VK)


def _at(s, v, h):
    vk = VK[s]
    if v <= vk[0]:
        p, n, u = POUT[s][0], NN[s][0], UU[s][0]
        return p + u * (v - vk[0]) + n * h, n
    if v >= vk[-1]:
        p, n, u = POUT[s][NW], NN[s][NW], UU[s][NW]
        return p + u * (v - vk[-1]) + n * h, n
    k = int(np.searchsorted(vk, v) - 1)
    t = (v - vk[k]) / (vk[k + 1] - vk[k])
    n = NN[s][k].lerp(NN[s][k + 1], t).normalized()
    return POUT[s][k].lerp(POUT[s][k + 1], t) + n * h, n


def at(sig, v, h):
    """The point and normal over the band's outer face."""
    a = min(abs(sig), SIG[-1])
    s = min(int(np.searchsorted(SIG, a) - 1), N_HALF - 1)
    s = max(s, 0)
    t = (a - SIG[s]) / (SIG[s + 1] - SIG[s])
    p0, n0 = _at(s, v, h)
    p1, n1 = _at(s + 1, v, h)
    p, n = p0.lerp(p1, t), n0.lerp(n1, t).normalized()
    return (mirror(p), mirror(n)) if sig < 0 else (p, n)


# ================================================================================================ the tip
# from under the frame's right bar, through the frame (under its centre bar), out past its left bar toward her left
tip = ml.Part()
# it comes up from behind the band through the frame's opening on her left, beside the folded fixed end (v4 ran it
# under the centre bar, through the fold)
s_start = SIDE * (CBAR / 2 + 2 * GAP + TIP_T + 0.5 * MM)
s_end = SIDE * (FRAME_HU + TIP_RUN)
v_half = min(-V_LO, V_HI)
n_st = int(round(abs(s_start - s_end) / (2.5 * MM)))
secs = []
for sig in np.linspace(s_start, s_end, n_st + 1):
    d = SIDE * (sig - (s_end - SIDE * TIP_RC))      # into the rounded end
    hw = v_half if d <= 0 else v_half - TIP_RC + math.sqrt(max(TIP_RC ** 2 - d ** 2, 0.0))
    secs.append([at(float(sig), float(v), GAP) for v in np.linspace(-hw, hw, NW + 1)])
tv, tf = ml.strap_n(secs, TIP_T)
tip.add(tv, tf, [TAGS["tip"]] * len(tf))
TIP_TOP = GAP + TIP_T

# ================================================================================================ the buckle
buckle = ml.Part()
# The frame is metal: straight up and down (laid on the band's surface it kinked where the band follows the skirt in
# and out, review renders 2026-12-14). Each point: the band's middle row at that sigma, then straight along the middle
# row's up-vector, the whole frame lifted out until it clears the band under it.


def _up(sig):
    a_, _ = at(sig, -5 * MM, 0.0)
    b_, _ = at(sig, 5 * MM, 0.0)
    return (b_ - a_).normalized()


def at_flat(sig, v, h):
    p0, n0 = at(sig, 0.0, 0.0)
    u0 = _up(sig)
    n0 = (n0 - u0 * n0.dot(u0)).normalized()
    return p0 + u0 * v + n0 * (h + FLAT_LIFT), n0


FLAT_LIFT = 0.0
_lift = 0.0
for _s in np.linspace(-FRAME_HU - 2 * MM, FRAME_HU + 2 * MM, 25):
    for _v in np.linspace(-FRAME_HU, FRAME_HU, 25):
        if abs(_v) > v_half + BAR + GAP:
            continue
        q_band, _ = at(float(_s), float(_v), 0.0)
        q_flat, n_ = at_flat(float(_s), float(_v), 0.0)
        _lift = max(_lift, (q_band - q_flat).dot(n_))
FLAT_LIFT = _lift
print("OUT buckle: lifted", round(FLAT_LIFT / MM, 2), "mm to clear the band under its straight frame")
H0 = TIP_TOP + GAP                                   # the frame's back face over the band
FRAME_HV = v_half + GAP + BAR                        # its opening clears the tip
hx, hy = FRAME_HU - BAR / 2, FRAME_HV - BAR / 2      # the bars' centre line
rcc = FRAME_RC - BAR / 2


def bar_section(sig, v, msig, mv, width, depth, h0):
    """A rounded-rectangle section of a bar at (sig, v), across (msig, mv), from h0 out."""
    w2, ch = width / 2, FRAME_CH
    pts = ((-w2 + ch, 0.0), (w2 - ch, 0.0), (w2, ch), (w2, depth - ch), (w2 - ch, depth), (-w2 + ch, depth),
           (-w2, depth - ch), (-w2, ch))
    out = [at_flat(sig + msig * a, v + mv * a, h0 + b)[0] for a, b in pts]
    return out, at_flat(sig, v, h0 + depth / 2)[0]


def sweep(secs_, closed=False, caps=False):
    V_, F_ = [], []
    mm = len(secs_[0][0])
    for pts, _ in secs_:
        V_ += pts
    ns = len(secs_)
    for s in range(ns if closed else ns - 1):
        s1 = (s + 1) % ns
        cen = (secs_[s][1] + secs_[s1][1]) / 2
        for k in range(mm):
            k1 = (k + 1) % mm
            q = [s * mm + k, s * mm + k1, s1 * mm + k1, s1 * mm + k]
            F_.append(ml.orient(V_, q, sum((V_[i] for i in q), Vector()) / 4 - cen))
    if caps and not closed:
        for s, inner in ((0, 1), (ns - 1, ns - 2)):
            # a row of quads across the cap (no n-gon: slivers)
            pts = list(range(s * mm, s * mm + mm))
            out = secs_[s][1] - secs_[inner][1]
            F_.append(ml.orient(V_, [pts[0], pts[1], pts[2], pts[7]], out))
            F_.append(ml.orient(V_, [pts[7], pts[2], pts[3], pts[6]], out))
            F_.append(ml.orient(V_, [pts[6], pts[3], pts[4], pts[5]], out))
    return V_, F_


path = []                                             # (sig, v, outward across msig, mv)
for cx, cy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
    for step in range(5):
        a = math.radians(a0 + 90 * step / 4)
        path.append((cx * (hx - rcc) + rcc * math.cos(a), cy * (hy - rcc) + rcc * math.sin(a), math.cos(a), math.sin(a)))
    # the straight run to the next corner, in 3 mm steps
    p0 = (cx * (hx - rcc) + rcc * math.cos(a), cy * (hy - rcc) + rcc * math.sin(a))
    if a0 in (0, 180):          # top or bottom bar, along sigma
        p1 = (-p0[0], p0[1])
    else:                       # a side bar, along v
        p1 = (p0[0], -p0[1])
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    nstep = max(1, int(round(L / (3 * MM))))
    for j in range(1, nstep):
        t = j / nstep
        path.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, math.cos(a), math.sin(a)))
frame_secs = [bar_section(s_, v_, ms, mv, BAR, FRAME_T, H0) for s_, v_, ms, mv in path]
fv, ff = sweep(frame_secs, closed=True)
buckle.add(fv, ff, [TAGS["buckle"]] * len(ff))
# the centre bar, upright, its ends just short of the frame's top and bottom bars
cy_ = FRAME_HV - BAR - 0.15 * MM
cb_secs = [bar_section(0.0, float(v), 1.0, 0.0, CBAR, FRAME_T, H0) for v in np.linspace(-cy_ + 1.6 * MM, cy_ - 1.6 * MM, 13)]   # inside the leather fold, which stops 1 mm short of the frame
cv, cf = sweep(cb_secs, caps=True)
buckle.add(cv, cf, [TAGS["buckle"]] * len(cf))
# the belt's fixed end, from her right, folded round the centre bar and stitched behind it (review 2026-12-14: the bar
# stood bare and the buckle fastened to nothing): a leather sleeve round the bar, over the frame's opening, its back on
# the band; part of the belt object (the tongue's tag)
WRAP_T = TIP_T
sleeve = []
for v in np.linspace(-cy_ + 1.0 * MM, cy_ - 1.0 * MM, 13):
    pts_, c_ = bar_section(0.0, float(v), 1.0, 0.0, CBAR + 2 * (GAP + WRAP_T), FRAME_T + 2 * (GAP + WRAP_T), H0 - GAP - WRAP_T)
    sleeve.append((pts_, c_))
wv, wf = sweep(sleeve, caps=True)
WRAP = (wv, wf)
# the prong: from the centre bar's right face, up over the frame and level to the top of its right bar
s_a = SIDE * (CBAR / 2 + GAP + TIP_T + 0.3 * MM + PRONG_R)   # out of the leather sleeve
s_b = SIDE * (FRAME_HU - BAR / 2)
h_a = H0 + FRAME_T / 2
h_b = H0 + FRAME_T + PRONG_R + 0.25 * MM
sts = []
for t in np.linspace(0, 1, 13):
    sig = s_a + (s_b - s_a) * t
    # out of the sleeve, down through the tongue's (painted) hole, up onto the outer bar
    h_dip = TIP_TOP + PRONG_R + 0.2 * MM
    tt = float(t)
    h = (h_a + (h_dip - h_a) * ml.smoothstep(0.0, 0.45, tt)) if tt < 0.45 else (h_dip + (h_b - h_dip) * ml.smoothstep(0.45, 1.0, tt))
    c, n = at_flat(sig, 0.0, h)
    sts.append((sig, c, n))
st_out = []
for i, (sig, c, n) in enumerate(sts):
    along = (sts[min(i + 1, len(sts) - 1)][1] - sts[max(i - 1, 0)][1]).normalized()
    out = (n - along * n.dot(along)).normalized()
    st_out.append(dict(c=c, out=out, side=along.cross(out).normalized(), along=along))
sts = st_out
pv, pf = ml.tube(sts, PRONG_R, 10, tip=0.5)
prong_base = buckle.add(pv, pf, [TAGS["prong"]] * len(pf))
_parts = {"frame": (fv, ff), "centre": (cv, cf), "prong": (pv, pf)}
_o, _b = ml.crossings({k: (v_, [t for f in f_ for t in ([tuple(f)] if len(f) == 3 else [(f[0], f[1], f[2]), (f[0], f[2], f[3])])])
                           for k, (v_, f_) in _parts.items()})
print("OUT buckle parts: own", _o, "between", _b)

# ================================================================================================ objects and the gate
belt_part = ml.Part()
belt_part.extend(band)
belt_part.extend(tip)
belt_part.add(WRAP[0], WRAP[1], [TAGS["tip"]] * len(WRAP[1]))
for n_ in ("SE_Belt", "SE_Buckle"):
    if n_ in bpy.data.objects:
        bpy.data.objects.remove(bpy.data.objects[n_], do_unlink=True)
obj_belt, tris_belt = ml.make_object("SE_Belt", belt_part, COLL, MAT, tag_attr=ATTR)
obj_buckle, tris_buckle = ml.make_object("SE_Buckle", buckle, COLL, MAT, tag_attr=ATTR, sharp_angle=50)
print("OUT band: tidy", dropped, "faces", n_band, "| belt tris", tris_belt, "| buckle tris", tris_buckle)
names = ["SE_Belt", "SE_Buckle", "SE_Skirt", "SE_BeltLoops", "SE_SkirtBow", BODY]
me = {n_: ml.world_mesh(bpy.data.objects[n_], triangles=True) for n_ in names}
own, between = ml.crossings(me)
print("OUT crossings own", own, "between", {"%s/%s" % k: v for k, v in between.items()})
band_v = [obj_belt.matrix_world @ obj_belt.data.vertices[i].co for i in range(len(band.verts))]
sk_tree = ml.tree_any(*ml.world_mesh(skirt))[0]
lp_tree = ml.tree_any(*ml.world_mesh(bpy.data.objects["SE_BeltLoops"]))[0]
bv_all = [obj_belt.matrix_world @ v.co for v in obj_belt.data.vertices]
clear = dict(band_skirt=ml.clearance(band_v, sk_tree)[0], belt_loops=ml.clearance(bv_all, lp_tree)[0],
             buckle_belt=ml.clearance(fv + cv, ml.tree_any(*ml.world_mesh(obj_belt))[0])[0])
clear = {k: round(v, 2) for k, v in clear.items()}
print("OUT clearances mm", clear)
info = dict(tris=dict(belt=tris_belt, buckle=tris_buckle), crossings_self=own,
            crossings_between={"%s/%s" % k: v for k, v in between.items()},
            band=dict(half_length_mm=round(float(SIG[-1]) / MM, 1), face_mm=round((V_HI - V_LO) / MM, 1),
                      ring_cut_mm=round(RING_CUT / MM, 2)),
            buckle_mm=dict(width=round(2 * FRAME_HU / MM, 1), height=round(2 * FRAME_HV / MM, 1), depth=FRAME_T / MM),
            tip_mm=dict(past_frame=TIP_RUN / MM, thick=TIP_T / MM), clearance_mm=clear)
print("OUT", json.dumps(info["band"]), json.dumps(info["buckle_mm"]))
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(info, indent=1) + "\n", encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
