"""Sock Hop Outfit: the dress's wide belt, its buckle and the belt's tip, for HUM_F (camp body item, projects/sock-hop-dress).
Stage 3b.

Reference: the turnaround sheet, on the torso scale of tools/create_sock_hop_top.py (5.83 mm a pixel, the belt's middle,
row 216.75, at HUM_F's narrowest waist, z 1.234).
- The band: rows 211.5-221.5 in all three views, so z 1.2063-1.2646 (58 mm), level all round. Black.
- The buckle: at the front middle, rows 210.5-221.5 and columns 122.5-131.5 (11 x 9 px), a rectangular frame with a
  lighter upright bar in its middle (column 126), standing out from the band in the side view (columns 491-495.5). The
  sheet's waist is drawn narrower than hers (front 40.5 px, side 29 px against her 209 x 168 mm), so its widths don't
  scale; the buckle is sized against the band's height instead: as tall as the band's face plus its bars, 48 mm wide.
- The back: a plain band. The maker's badge goes there as a texture (shared/badge), black on black.

Layers at the waist, off her waist's hull: the top 5 mm (its hem at z 1.238, under the belt), the skirt's waistband about
6.5 mm (stage 3c), the belt's inner face BELT_OFF. Each row of the band lies on her section's hull at its height, so the
belt draws her waist in as the sheet's does; it is smoothed up and down, never in.

The fastening [mine, the sheet is too small to show it]: a centre-bar buckle. The tip passes through the frame under its
centre bar, the prong goes from the centre bar over the tip to the frame's right bar, and the tip runs on past the frame
toward her right (a woman's belt), with rounded corners.

Face order: the band's left half (front middle to back middle), then its mirror, welded at both middles; then the tip
(unique). The buckle is unique: frame, centre bar, prong. Objects in SH_DressItem, material SH_Dress, face attribute
SH_Region: band 75, tip 76, buckle 77, prong 78.

  blender.cmd --background reference/game/workbench/sock-hop.blend --python-exit-code 1
      --python tools/create_sock_hop_belt.py -- [--save]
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
REPORT = Path(OPT.get("report", ROOT / "projects/sock-hop-dress/review/stage3-belt.json"))
MM = ml.MM
COLL, MAT, ATTR = "SH_DressItem", "SH_Dress", "SH_Region"
TAGS = dict(band=75, tip=76, buckle=77, prong=78)
BODY = "HUM_F_NKD_Body_A_Mesh"
PX = 5.83e-3


def sheet_z(row):
    return 1.234 + (216.75 - row) * PX


# ------------------------------------------------------------------------------------------------ design [source]
BELT_Z = (sheet_z(221.5), sheet_z(211.5))   # the band's bottom and top edges [sheet]
BELT_OFF = float(OPT.get("off", 8.0)) * MM  # inner face off her waist's hull: top 5, skirt's waistband 6.5 under it [mine]
TOP_GAP = 2.5 * MM          # and at least this off the top's own section, where the top is under it [mine]
BELT_T = 3.0 * MM           # leather, edges rounded right round [mine]
RING_SIG = 6.0              # degrees round her (about 10 mm) [mine]
RING_TOL = 0.5 * MM
NW = 6                      # rows across the band's faces (about 10 mm apart: it curves gently up and down)
N_HALF = 80                 # stations along the half band, front middle to back middle (about 4.3 mm)
EDGE_STEPS = 4              # the half-round edges

# the buckle: outer half width and bar widths [mine, 9 px wide against the band's 10 px]; its opening clears the tip
FRAME_HU = 24.0 * MM
BAR = 5.0 * MM              # the frame's bars [sheet: about 1.5 px of the buckle's 9]
CBAR = 4.5 * MM             # the centre bar [sheet: about 1 px]
FRAME_T = 4.0 * MM          # depth [mine; the sheet's side view shows a chunky buckle]
FRAME_CH = 1.5 * MM         # rounded corners of the bars' section
FRAME_RC = 5.5 * MM         # the frame's outer corner radius
GAP = 0.3 * MM              # between stacked leather and metal
# the tip [mine]: as wide as the band's face, 2.5 mm thick, 26 mm past the frame, corners rounded 9 mm
TIP_T = 2.5 * MM
TIP_RUN = 26 * MM
TIP_RC = 9 * MM
PRONG_R = 1.3 * MM

body = bpy.data.objects[BODY]
top = bpy.data.objects["SH_Top"]
collar = bpy.data.objects["SH_Collar"]
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
BV, BF = ml.world_mesh(body, triangles=True)
SKIN = BVHTree.FromPolygons(BV, BF, all_triangles=True)
BS = ml.BodySections(body)
TS = ml.BodySections(top)
AXY = BS.axis(1.234, 0.2).y


def ray(hull, deg):
    th = math.radians(deg)
    return ml.ray_poly((0.0, AXY), (math.sin(th), math.cos(th)), hull)


# ================================================================================================ the band's inner face
ZK = np.linspace(BELT_Z[0], BELT_Z[1], NW + 1)
DEG = np.arange(0.0, 180.001, 0.25)
R = np.zeros((len(DEG), NW + 1))
top_rows = []
for k, z in enumerate(ZK):
    hb = BS.hull(float(z), 0.2)
    R[:, k] = [ray(hb, a) + BELT_OFF for a in DEG]
    ts = TS.section(float(z), 0.25)
    if len(ts) >= 3:
        ht = ml.hull2d(ts[:, :2])
        R[:, k] = np.maximum(R[:, k], [ray(ht, a) + TOP_GAP for a in DEG])
        top_rows.append(k)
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
for k in range(NW + 1):
    S = R0[:, k].copy()
    for _ in range(10):
        S = np.maximum(gauss_ring(S, RING_SIG), R0[:, k] - RING_TOL)
    R[:, k] = gauss_ring(S, RING_SIG)
RING_CUT = float((R0 - R).max())
for _ in range(6):
    S = R.copy()
    S[:, 1:-1] = (R[:, :-2] + 2 * R[:, 1:-1] + R[:, 2:]) / 4
    R = np.maximum(R, S)


def ring_pt(deg, r, z):
    th = math.radians(deg)
    return Vector((0.0 if deg in (0.0, 180.0) else math.sin(th) * r, AXY + math.cos(th) * r, z))


# equal steps along the band's middle row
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
# from under the frame's left bar, through the frame (under its centre bar), out past its right bar
tip = ml.Part()
s_start = FRAME_HU - BAR / 2
s_end = -(FRAME_HU + TIP_RUN)
v_half = min(-V_LO, V_HI)
n_st = int(round((s_start - s_end) / (2.5 * MM)))
secs = []
for sig in np.linspace(s_start, s_end, n_st + 1):
    d = (s_end + TIP_RC) - sig                       # into the rounded end
    hw = v_half if d <= 0 else v_half - TIP_RC + math.sqrt(max(TIP_RC ** 2 - d ** 2, 0.0))
    secs.append([at(float(sig), float(v), GAP) for v in np.linspace(-hw, hw, NW + 1)])
tv, tf = ml.strap_n(secs, TIP_T)
tip.add(tv, tf, [TAGS["tip"]] * len(tf))
TIP_TOP = GAP + TIP_T

# ================================================================================================ the buckle
buckle = ml.Part()
H0 = TIP_TOP + GAP                                   # the frame's back face over the band
FRAME_HV = v_half + GAP + BAR                        # its opening clears the tip
hx, hy = FRAME_HU - BAR / 2, FRAME_HV - BAR / 2      # the bars' centre line
rcc = FRAME_RC - BAR / 2


def bar_section(sig, v, msig, mv, width, depth, h0):
    """A rounded-rectangle section of a bar at (sig, v), across (msig, mv), from h0 out."""
    w2, ch = width / 2, FRAME_CH
    pts = ((-w2 + ch, 0.0), (w2 - ch, 0.0), (w2, ch), (w2, depth - ch), (w2 - ch, depth), (-w2 + ch, depth),
           (-w2, depth - ch), (-w2, ch))
    out = [at(sig + msig * a, v + mv * a, h0 + b)[0] for a, b in pts]
    return out, at(sig, v, h0 + depth / 2)[0]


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
cb_secs = [bar_section(0.0, float(v), 1.0, 0.0, CBAR, FRAME_T, H0) for v in np.linspace(-cy_, cy_, 13)]
cv, cf = sweep(cb_secs, caps=True)
buckle.add(cv, cf, [TAGS["buckle"]] * len(cf))
# the prong: from the centre bar's right face, up over the frame and level to the top of its right bar
s_a = -(CBAR / 2 + 0.3 * MM + PRONG_R * 0.6)
s_b = -(FRAME_HU - BAR / 2)
h_a = H0 + FRAME_T / 2
h_b = H0 + FRAME_T + PRONG_R + 0.25 * MM
sts = []
for t in np.linspace(0, 1, 13):
    sig = s_a + (s_b - s_a) * t
    h = h_a + (h_b - h_a) * ml.smoothstep(0.0, 0.35, float(t))
    c, n = at(sig, 0.0, h)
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
obj_belt, tris_belt = ml.make_object("SH_Belt", belt_part, COLL, MAT, tag_attr=ATTR)
obj_buckle, tris_buckle = ml.make_object("SH_Buckle", buckle, COLL, MAT, tag_attr=ATTR, sharp_angle=50)
for o in (obj_belt, obj_buckle):
    o["sh_stage"] = "3b"
print("OUT band: tidy", dropped, "faces", n_band, "| belt tris", tris_belt, "| buckle tris", tris_buckle)

me = {n_: ml.world_mesh(bpy.data.objects[n_], triangles=True) for n_ in ("SH_Belt", "SH_Buckle", "SH_Top", "SH_Collar")}
own, between = ml.crossings(me)
print("OUT self crossings", own, "between", {"%s/%s" % k: v for k, v in between.items()})
cross_body = {n_: len(BVHTree.FromPolygons(*me[n_], all_triangles=True).overlap(SKIN)) for n_ in ("SH_Belt", "SH_Buckle")}
print("OUT crossing the body", cross_body)
trees = {n_: ml.tree_any(*ml.world_mesh(bpy.data.objects[n_]))[0] for n_ in ("SH_Top", "SH_Belt")}
band_v = [obj_belt.matrix_world @ obj_belt.data.vertices[i].co for i in range(len(band.verts))]
tip_v = [obj_belt.matrix_world @ obj_belt.data.vertices[i].co for i in range(len(band.verts), len(belt_part.verts))]
so = ml.skin_offsets(band_v, SKIN)
clear = dict(band_top=ml.clearance(band_v, trees["SH_Top"])[0],
             tip_band=ml.clearance(tip_v, BVHTree.FromPolygons(band.verts, [tuple(f) for f in band.faces]))[0],
             buckle_belt=ml.clearance(fv + cv, trees["SH_Belt"])[0],
             prong_belt=ml.clearance(pv, trees["SH_Belt"])[0])
clear = {k: round(v, 2) for k, v in clear.items()}
print("OUT band off the skin mm min %.2f median %.2f max %.2f" % (so.min(), np.median(so), so.max()))
print("OUT clearances mm", clear)
f0 = at(0.0, 0.0, 0.0)[0]
b0 = at(SIG[-1], 0.0, 0.0)[0]
info = dict(tris=dict(belt=tris_belt, buckle=tris_buckle), crossings_self=own,
            crossings_between={"%s/%s" % k: v for k, v in between.items()}, crossings_body=cross_body,
            band=dict(z=[round(float(ZK[0]), 4), round(float(ZK[-1]), 4)], half_length_mm=round(float(SIG[-1]) / MM, 1),
                      station_mm=round(float(SIG[-1]) / N_HALF / MM, 2), face_mm=round((V_HI - V_LO) / MM, 1),
                      rows_over_the_top=top_rows, ring_cut_mm=round(RING_CUT / MM, 2), front_y=round(f0.y, 4), back_y=round(b0.y, 4),
                      skin_mm=dict(min=round(float(so.min()), 2), median=round(float(np.median(so)), 2))),
            buckle_mm=dict(width=round(2 * FRAME_HU / MM, 1), height=round(2 * FRAME_HV / MM, 1), depth=FRAME_T / MM,
                           out_of_band=round((H0 + FRAME_T) / MM, 2)),
            tip_mm=dict(past_frame=TIP_RUN / MM, thick=TIP_T / MM), clearance_mm=clear)
print("OUT", json.dumps(info["band"]), json.dumps(info["buckle_mm"]))
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(info, indent=1) + "\n", encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
