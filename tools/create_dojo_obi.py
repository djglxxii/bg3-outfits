"""Dojo Outfit: the obi, for HUM_F (camp clothes, projects/dojo-clothes). Stage 3b.

The recipe of the Sock Hop wide belt (tools/create_sock_hop_belt.py, passed in game): the band's inner face laid on
rings round what it covers, smoothed round the ring, given its thickness with half-round edges, built as its left half
and mirrored, welded at the front and back middles. Changed for the obi:
- Wider: z 1.185-1.300 (115 mm), level all round (pieces file, stations "obi").
- What it covers is the dress (DJ_Dress, 1.5 mm) and the collar band's lower end (DJ_CollarBand), not the skin: each
  ring lies GAP off their hull at its height, and never nearer the skin than SKIN_OFF.
- Stiffened (an obi has a firm interlining, a tailor's answer to a band this tall): it bridges the hollows above and
  below her waist. Each column of the band, top to bottom, is the least convex line over what it covers (the upper
  hull of (z, r)), never drawn in to follow her waist.
- No buckle or tip: it is a ready-tied obi (tsuke obi), closed at the centre back on hooks: its end laps over the band
  from the centre back 45 mm toward her left (DJ_Region 4; after the garment review, 2026-12-16). The hooks, the gold
  embroidery and the two gold cords are drawn in the texture (the user, 2026-12-16).

Object DJ_Obi in DJ_Dress, material DJ_Dress, face attribute DJ_Region 3.

  tools\\bin\\blender.cmd --background reference/game/workbench/dojo.blend --python-exit-code 1
      --python tools/create_dojo_obi.py -- [--save]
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
REPORT = ROOT / "projects/dojo-clothes/review/stage3-obi.json"
MM = ml.MM
COLL, MAT, ATTR = "DJ_Dress", "DJ_Dress", "DJ_Region"
TAGS = dict(obi=3, closure=4)
BODY = "HUM_F_NKD_Body_A_Mesh"

OBI_Z = (1.185, 1.300)      # [pieces file: stations "obi", 118.5-130 cm]
GAP = float(OPT.get("gap", 1.0)) * MM   # inner face off the dress's (and band's) hull [mine]
SKIN_OFF = 4.0 * MM         # and never nearer her hull than this [mine: the dress 1.5, the band 2, a gap]
OBI_T = 4.0 * MM            # a stiffened obi: outer cloth, interlining, lining [mine]
RING_SIG = 6.0              # degrees round her (Sock Hop's)
RING_TOL = 0.5 * MM
NW = 12                     # rows up the band (about 10 mm apart)
N_HALF = 80                 # stations along the half band, front middle to back middle
EDGE_STEPS = 4              # the half-round edges
END_U = 45.0 * MM          # the end's edge, this far toward her left from the centre back [mine]
END_RC = 8.0 * MM          # its corners rounded [mine]
END_T = 2.5 * MM           # the end's layer [mine]
TAPER = 40.0 * MM          # where the band goes over, the layer rises out of it [mine]
CLOSE_GAP = 0.2 * MM       # off the band [mine]
PAD_Z0 = 1.22              # from above the panels' seam (121 cm) [mine]
# the blind tailor's dress since build sheet v5: the bodice ends at the waist seam (1.219 to 1.236 round her) and the
# panels are their own mesh below it; the padding starts above the seam's highest point, so its lower edge doesn't
# cut the bodice's closed bottom edge (551 crossings with it at 1.22)
if "DJ_Panels" in bpy.data.objects:
    _d = bpy.data.objects["DJ_Dress"]
    _z = sorted((_d.matrix_world @ v.co).z for v in _d.data.vertices)
    _X = [(_d.matrix_world @ v.co) for v in _d.data.vertices]
    _a = {}
    for q in _X:
        if q.z > 1.27:                 # the seam only: the V's point and the armholes are higher bottoms
            continue
        k = round(math.degrees(math.atan2(q.x, q.y)) / 4)
        _a[k] = min(_a.get(k, 9.0), q.z)
    PAD_Z0 = max(_a.values()) + 3 * MM
    print("OUT padding from", round(PAD_Z0, 4), flush=True)
PAD_DZ = 4.0 * MM          # its rows [mine]
PAD_FLOOR = 0.2 * MM       # its inner face at least this far off what the obi covers [mine]
PAD_END = 0.5 * MM         # its top and bottom this far inside the obi's [mine]
PAD_OUT = 0.3 * MM         # its outer face inside the obi's inner face [mine]
PAD_IN = 0.6 * MM          # its inner face this far into the GAP off the dress's hull [mine]
PAD_MIN = 0.15 * MM         # at least this thick [mine]
XLIM = 0.2                  # the torso without the arms

body = bpy.data.objects[BODY]
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
BV, BF = ml.world_mesh(body, triangles=True)
SKIN = BVHTree.FromPolygons(BV, BF, all_triangles=True)
BS = ml.BodySections(body)
UNDER_NAMES = [n for n in ("DJ_Dress", "DJ_Panels", "DJ_CollarBand", "DJ_Binding") if n in bpy.data.objects]   # the blind tailor's dress
# (2026-12-16) carries its collar bands in DJ_Dress and paints the bindings; since build sheet v5 its panels are
# DJ_Panels, whose tops lie under the obi below the waist seam
UNDER = [bpy.data.objects[n] for n in UNDER_NAMES]
US = [ml.BodySections(o) for o in UNDER]
AXY = BS.axis(sum(OBI_Z) / 2, XLIM).y


def ray(hull, deg):
    th = math.radians(deg)
    return ml.ray_poly((0.0, AXY), (math.sin(th), math.cos(th)), hull)


# ================================================================================================ the band's inner face
# what it covers, sampled every 2 mm up (the dress's folds between the band's rows reach out too), each ring smoothed
# round her and never cut in by more than RING_TOL; then each column made stiff (its least convex line over them all)
# and read at the band's rows
ZK = np.linspace(OBI_Z[0], OBI_Z[1], NW + 1)
ZS = np.linspace(OBI_Z[0] - 6 * MM, OBI_Z[1] + 6 * MM, int(round((OBI_Z[1] - OBI_Z[0] + 12 * MM) / (2 * MM))) + 1)  # past its rounded edges
DEG = np.arange(0.0, 180.001, 0.25)
R0 = np.zeros((len(DEG), len(ZS)))
for k, z in enumerate(ZS):
    # the band is symmetric (its left half mirrored) and what it covers is not (the wrap, the band's end on her right):
    # each angle takes the farther of her left and her right
    hb = BS.hull(float(z), XLIM)
    R0[:, k] = [max(ray(hb, a), ray(hb, -a)) + SKIN_OFF for a in DEG]
    pts = [s.section(float(z), XLIM)[:, :2] for s in US]
    pts = np.vstack([q for q in pts if len(q)] or [np.zeros((0, 2))])
    if len(pts) >= 3:
        hu = ml.hull2d(pts)
        R0[:, k] = np.maximum(R0[:, k], [max(ray(hu, a), ray(hu, -a)) + GAP for a in DEG])


def gauss_ring(col, sig):
    """Gaussian over the half ring's samples (0.25 degree apart), mirrored at the front and back middles."""
    k = int(3 * sig / 0.25)
    w = np.exp(-0.5 * (np.arange(-k, k + 1) * 0.25 / sig) ** 2)
    w /= w.sum()
    pad = np.concatenate([col[k:0:-1], col, col[-2:-k - 2:-1]])
    return np.convolve(pad, w, mode="valid")


RS = R0.copy()
for k in range(len(ZS)):
    S = R0[:, k].copy()
    for _ in range(10):
        S = np.maximum(gauss_ring(S, RING_SIG), R0[:, k] - RING_TOL)
    RS[:, k] = np.maximum(gauss_ring(S, RING_SIG), R0[:, k] - RING_TOL)
RING_CUT = float((R0 - RS).max())


def upper_hull(z, r):
    """The least concave function of z over the points (z, r): the stiffened band's column."""
    hull = []
    for p in zip(z, r):
        while len(hull) >= 2 and ((hull[-1][0] - hull[-2][0]) * (p[1] - hull[-2][1])
                                  - (hull[-1][1] - hull[-2][1]) * (p[0] - hull[-2][0])) >= 0:
            hull.pop()
        hull.append(p)
    hz, hr = zip(*hull)
    return np.interp(z, hz, hr)


R = np.array([upper_hull(ZS, RS[i]) for i in range(len(DEG))])
BRIDGE = R - RS                                      # how far the stiff band stands off what it covers
BRIDGE_AT = np.unravel_index(int(np.argmax(BRIDGE)), BRIDGE.shape)
BRIDGE_MAX = float(BRIDGE.max())
# read at the band's rows: straight between rows, the column's chords cut inside its curve; each column is moved out by
# the most its chords cut in
RK = np.array([np.interp(ZK, ZS, R[i]) for i in range(len(DEG))])
CHORD = np.array([(R[i] - np.interp(ZS, ZK, RK[i])).max() for i in range(len(DEG))]).clip(0)
CHORD_MAX = float(CHORD.max())
R = RK + CHORD[:, None]


def ring_pt(deg, r, z):
    th = math.radians(deg)
    return Vector((0.0 if deg in (0.0, 180.0) else math.sin(th) * r, AXY + math.cos(th) * r, z))


mid = [ring_pt(a, r, ZK[NW // 2]) for a, r in zip(DEG, R[:, NW // 2])]
arc = np.concatenate([[0.0], np.cumsum([(b - a).length for a, b in zip(mid, mid[1:])])])
deg_s = np.interp(np.linspace(0, arc[-1], N_HALF + 1), arc, DEG)
deg_s[0], deg_s[-1] = 0.0, 180.0
PIN = [[ring_pt(float(a), float(np.interp(a, DEG, R[:, k])), float(ZK[k])) for k in range(NW + 1)] for a in deg_s]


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
POUT = [[PIN[s][k] + NN[s][k] * OBI_T for k in range(NW + 1)] for s in range(N_HALF + 1)]

# ================================================================================================ the band
half = ml.Part()
V = []
for s in range(N_HALF + 1):
    loop = [PIN[s][k] for k in range(NW, -1, -1)]               # inner face, top to bottom
    n0, u0 = NN[s][0], UU[s][0]
    cb = PIN[s][0] + n0 * (OBI_T / 2)
    loop += [cb + (-n0 * math.cos(f) - u0 * math.sin(f)) * (OBI_T / 2)
             for f in np.linspace(0, math.pi, EDGE_STEPS + 1)[1:-1]]
    loop += [POUT[s][k] for k in range(NW + 1)]                 # outer face, bottom to top
    n1, u1 = NN[s][NW], UU[s][NW]
    ct = PIN[s][NW] + n1 * (OBI_T / 2)
    loop += [ct + (n1 * math.cos(f) + u1 * math.sin(f)) * (OBI_T / 2)
             for f in np.linspace(0, math.pi, EDGE_STEPS + 1)[1:-1]]
    if s in (0, N_HALF):
        for p in loop:
            p.x = 0.0
    V += loop
m = len(V) // (N_HALF + 1)
k_out = NW + 1 + (EDGE_STEPS - 1) + NW // 2
q0 = [k_out, k_out + 1, m + k_out + 1, m + k_out]
flip = ml.newell(V, q0).dot(NN[0][NW // 2] + NN[1][NW // 2]) < 0
F = []
for s in range(N_HALF):
    for k in range(m):
        k1 = (k + 1) % m
        q = [s * m + k, s * m + k1, (s + 1) * m + k1, (s + 1) * m + k]
        F.append(tuple(reversed(q)) if flip else tuple(q))
half.add(V, F, [TAGS["obi"]] * len(F))
band, dropped = ml.pair_welded(half)

# ================================================================================================ the band's surface as a map
# (sigma along the band from the front middle, + toward her left; v up the face from its middle row; h out from the
# outer face) -> a point and normal: the Sock Hop belt's map (create_sock_hop_belt.py), for the closure
mid_out = [POUT[s_][NW // 2] for s_ in range(N_HALF + 1)]
SIG = np.concatenate([[0.0], np.cumsum([(b - a).length for a, b in zip(mid_out, mid_out[1:])])])
VK = []
for s_ in range(N_HALF + 1):
    c = np.concatenate([[0.0], np.cumsum([(POUT[s_][k + 1] - POUT[s_][k]).length for k in range(NW)])])
    VK.append(c - c[NW // 2])
V_LO = max(v[0] for v in VK)
V_HI = min(v[-1] for v in VK)


def _at(s_, v, h):
    vk = VK[s_]
    k = int(np.clip(np.searchsorted(vk, v) - 1, 0, NW - 1))
    t = (v - vk[k]) / (vk[k + 1] - vk[k])
    n = NN[s_][k].lerp(NN[s_][k + 1], t).normalized()
    return POUT[s_][k].lerp(POUT[s_][k + 1], t) + n * h, n


def at(sig, v, h):
    a = min(abs(sig), SIG[-1])
    s_ = max(min(int(np.searchsorted(SIG, a) - 1), N_HALF - 1), 0)
    t = (a - SIG[s_]) / (SIG[s_ + 1] - SIG[s_])
    p0, n0 = _at(s_, v, h)
    p1, n1 = _at(s_ + 1, v, h)
    p, n = p0.lerp(p1, t), n0.lerp(n1, t).normalized()
    return (mirror(p), mirror(n)) if sig < 0 else (p, n)


def at_back(u, v, h):
    """u along the band from the centre back, + toward her left."""
    return at(SIG[-1] - u, v, h) if u >= 0 else (lambda p_n: (mirror(p_n[0]), mirror(p_n[1])))(at(SIG[-1] + u, v, h))


# ================================================================================================ the closure
# A ready-tied obi closes at the centre back: its end laps over the band from her right to END_U toward her left, where
# it stops in a rounded edge (the hooks under it are drawn in the texture). Its start is not an edge but the band itself
# going over: modelled as the end's layer rising out of the band over TAPER mm before the centre back.
closure = ml.Part()
us = np.linspace(-TAPER, END_U, int(round((END_U + TAPER) / (2.5 * MM))) + 1)
v_half = min(-V_LO, V_HI) - 0.5 * MM
secs = []
for u in us:
    d = u - (END_U - END_RC)                                    # into the rounded corners of the end
    hw = v_half if d <= 0 else v_half - END_RC + np.sqrt(max(END_RC ** 2 - d ** 2, 0.0))
    f = min(1.0, max((u + TAPER) / TAPER, 0.04))                # the layer's thickness, rising out of the band
    f = f * f * (3 - 2 * f)
    secs.append([(p, n * max(f, .04)) for p, n in (at_back(float(u), float(v), CLOSE_GAP) for v in np.linspace(-hw, hw, NW + 1))])
cv, cf = ml.strap_n(secs, END_T)
closure.add(cv, cf, [TAGS["closure"]] * len(cf))
band.extend(closure)

# ================================================================================================ the padding
# A stiff obi is worn over a board (obi-ita, inside its front: no mesh) and padding wrapped round the waist, so it rests
# on something all round rather than standing off the hollow under the bust (the garment review, 2026-12-16; the user:
# "obi with board and padding"). The padding: a soft ring from the dress's hull (what the obi covers, R0, already GAP
# off it) out to just inside the obi's inner face, over the obi's height; mirrored as the obi is.
pz = np.linspace(PAD_Z0, ZK[NW] - PAD_END, int(round((ZK[NW] - PAD_END - PAD_Z0) / PAD_DZ)) + 1)
pad_v, pad_f = [], []


def _face_at(s_, z):
    """The obi's inner face at station s_ (its own stations, so the padding's faces run parallel to it) and height z."""
    k = int(np.clip(np.searchsorted(ZK, z) - 1, 0, NW - 1))
    t = (z - ZK[k]) / (ZK[k + 1] - ZK[k])
    return PIN[s_][k].lerp(PIN[s_][k + 1], t), NN[s_][k].lerp(NN[s_][k + 1], t).normalized()


thin = []
for sgn, sts in ((1, range(N_HALF + 1)), (-1, range(N_HALF - 1, 0, -1))):
    for s_ in sts:
        a = float(deg_s[s_])
        i = int(round(a / 0.25))
        outer, inner = [], []
        for z in pz:
            q, n = _face_at(s_, float(z))
            q = q - n * PAD_OUT
            r_out = math.hypot(q.x, q.y - AXY)
            r0 = float(np.interp(z, ZS, R0[i]))
            r_in = max(min(r0 - PAD_IN, r_out - PAD_MIN), r0 - GAP + PAD_FLOOR)
            thin.append(r_out - r_in)
            outer.append(q)
            inner.append(ring_pt(a, r_in, float(z)))
        loop = outer[::-1] + inner                                  # outer face top down, inner face bottom up
        if sgn < 0:
            loop = [mirror(q) for q in loop]
        pad_v += loop
n_sec = 2 * len(pz)
n_st = len(pad_v) // n_sec
for st in range(n_st):
    a0, a1 = st * n_sec, ((st + 1) % n_st) * n_sec
    for k in range(n_sec):
        k1 = (k + 1) % n_sec
        pad_f.append((a0 + k, a1 + k, a1 + k1, a0 + k1))
_q = pad_f[len(pz) // 2]
if ml.newell(pad_v, list(_q)).dot(Vector((pad_v[_q[0]].x, pad_v[_q[0]].y - AXY, 0.0))) < 0:
    pad_f = [tuple(reversed(f)) for f in pad_f]
pad = ml.Part()
pad.add(pad_v, pad_f, [TAGS["obi"]] * len(pad_f))
band.extend(pad)
PAD_MM = dict(thick_mm_min=round(min(thin) / MM, 2), thick_mm_max=round(max(thin) / MM, 2),
              top_z=round(float(pz[-1]), 4), bottom_z=round(float(pz[0]), 4))
obj, tris = ml.make_object("DJ_Obi", band, COLL, MAT, tag_attr=ATTR)
obj["dj_stage"] = "3b"

# ================================================================================================ the gate
names = ("DJ_Obi", *UNDER_NAMES)
me = {n: ml.world_mesh(bpy.data.objects[n], triangles=True) for n in names}
own, between = ml.crossings(me)
cross_body = len(BVHTree.FromPolygons(*me["DJ_Obi"], all_triangles=True).overlap(SKIN))
inner_v = [p for row in PIN for p in row]
so = ml.skin_offsets(inner_v, SKIN)
under_tree = {n: ml.tree_any(*ml.world_mesh(bpy.data.objects[n]))[0] for n in UNDER_NAMES if n != "DJ_Binding"}
clear = {n: round(ml.clearance(inner_v, t)[0], 2) for n, t in under_tree.items()}
mid_in = [PIN[s][NW // 2] for s in range(N_HALF + 1)]
girth = 2 * sum((b - a).length for a, b in zip(mid_in, mid_in[1:]))
info = dict(tris=tris, crossings_self=own, crossings_between={"%s/%s" % k: v for k, v in between.items()},
            crossings_body=cross_body, padding=PAD_MM, z=[OBI_Z[0], OBI_Z[1]], thick_mm=OBI_T / MM, gap_mm=GAP / MM,
            ring_cut_mm=round(RING_CUT / MM, 2), bridge_mm=round(BRIDGE_MAX / MM, 2), chord_out_mm=round(CHORD_MAX / MM, 2),
            bridge_at=dict(deg=float(DEG[BRIDGE_AT[0]]), z=round(float(ZS[BRIDGE_AT[1]]), 3)),
            girth_mid_mm=round(girth / MM, 1), front_y=round(PIN[0][NW // 2].y, 4), back_y=round(PIN[-1][NW // 2].y, 4),
            skin_mm=dict(min=round(float(so.min()), 2), median=round(float(np.median(so)), 2), max=round(float(so.max()), 2)),
            clearance_mm=clear)
print("OUT", json.dumps(info))
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(info, indent=1) + "\n", encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
