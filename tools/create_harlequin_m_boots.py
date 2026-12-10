"""Harlequin Outfit, Body Type 2 (HUM_M): the riding boots (shell, sole and stacked heel, ankle strap, tab, keeper,
buckle). Stage 3, after the trousers (create_harlequin_m_trousers.py), whose legs go inside the shafts.

The plan: projects/harlequin/reference/bt2/pack/pieces.json (v6: boot_shell, boot_sole, boot_zip, boot_ankle_strap) and
objects.md, agreed with the user 2026-12-08; the user said "Proceed" on Larian's HUM_M_ARM_Footwear_Leather_C as the
starting mesh and "start the boots" on 2026-12-08.

Example first (the user's rule): the shell is Leather_C's own upper, with its weights, cut down and let out. What is ours:
- the shaft cut level at 22 cm [pack: boot_top], its edge turned inward and down (a facing), so it has thickness;
- the shaft let out to stand 6 mm [pack] off the trouser legs inside it, and 5 mm [mine] off the body below them;
- a new sole and a 35 mm [pack] stacked block heel, as one closed solid, the shell's bottom edge lifted onto it (the
  body's foot stays flat on the floor in game, so the heel's height comes out of the heel cup: the feet are masked);
- an ankle strap round the front of the shaft [pack: 14-17 cm, 25 mm wide], stitched on the inner side 20 mm forward of
  the zip line, buckled on the outer side: the buckle hangs on a short tab stitched to the shaft from behind, the strap
  comes in from the front, the prong (hinged on the back bar, where the tab folds round) through it, and its tip goes on
  back over the tab through a keeper. Leather_C's instep strap and buckle are dropped. The zip is painted.

Objects (collection HQM_Boots, material HQM_Boots, face attribute HQM_Region): HQM_BootShell (20 shell, 21 rim),
HQM_BootSole (22), HQM_BootStrap (23 strap, 24 tab, 25 keeper), HQM_BootBuckle (26 frame, 27 prong).

  blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/create_harlequin_m_boots.py -- [--save]
Numbers marked [mine] are my choices; [pack] come from pieces.json; [measured] from the meshes.
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
MM = ml.MM
SRC = ROOT / "reference/game/harlequin-bt2/examples/HUM_M_ARM_Footwear_Leather_C.glb"
SRC_MESH = "HUM_M_ARM_Footwear_Leather_C_Mesh"
REPORT = ROOT / "projects/harlequin/review/bt2/stage3-boots.json"
COLL, MAT, ATTR = "HQM_Boots", "HQM_Boots", "HQM_Region"
REG = dict(shell=20, rim=21, sole=22, strap=23, tab=24, keeper=25, frame=26, prong=27)

BOOT_TOP = 0.22                                   # [pack: boot_top 22 cm]
RIM_IN, RIM_DOWN = 2.5 * MM, 15 * MM              # the turned top edge [mine]
GAP_TROUSERS, GAP_BODY = 3.5 * MM, 5 * MM         # [mine: the pack's 6 read as a stovepipe (review pass 4); the user: "whatever looks natural"]; [mine]
Z_JOIN, ROWS, SHAFT_PASSES, RING = 0.06, 18, 4, 40  # the new shaft starts on the foot here; rings; smoothing; points round [mine]
Z_JOIN_BACK, JOIN_YF, JOIN_YB = 0.013, 0.06, -0.07   # the join's plane: Z_JOIN at JOIN_YF in front of the axis, Z_JOIN_BACK at JOIN_YB [mine]
FOOT_SMOOTH, LOW_SMOOTH = 12, 10                  # Taubin passes on the foot [mine]
JOIN_SMOOTH, JOIN_SM_LO, JOIN_SM_HI = 12, 0.015, 0.12   # the counter and ankle smoothed after the loft [mine]
CT_N, CT_LO, CT_DZ, CT_PASSES = 72, 0.012, 4 * MM, 10   # the counter's grid round the axis [mine]
ANK_FRONT0, ANK_FRONT1 = math.radians(20), math.radians(40)   # the second pass: the instep left alone [mine]
BACK_FRONT0, BACK_FRONT1 = math.radians(100), math.radians(130)   # the straight-down back [mine]
CT_SMOOTH = 12                                    # plain smoothing passes on the counter's field [mine]
CT_HOLD, CT_FRONT0, CT_FRONT1 = 0.014, math.radians(40), math.radians(65)   # held below; front left alone [mine]
JOIN_WELD = 2.0 * MM                              # the cut edge's points closer than this are merged [mine]
TROUSER_HEM = 0.12                                # the trousers' hem (create_harlequin_m_trousers.HEM_Z)
Z0 = 0.004                                        # Leather_C's bottom edge [measured]
SOLE_GAP = 0.4 * MM                               # the shell's bottom edge over the sole [mine]
FADE_H = 0.09                                     # the lift onto the sole fades out over this height [mine]
HEEL_H, HEEL_LEN = 0.035, 0.075                   # [pack: heel_mm 35]; the block's length from the back [mine]
SOLE_T, WELT, SOLE_EDGE = 0.010, 3 * MM, 1.5 * MM  # forefoot sole [pack: 8-35 mm, mine 10]; welt; rounded edge [mine]
HEEL_WELT, WELT_RAMP = 0.6 * MM, 25 * MM          # the heel block flush with the counter; the welt grows in front of it [mine]
BALL_AT, SPRING_AT, TOE_SPRING = 0.66, 0.86, 4 * MM  # the ball and where the toe spring starts, as a share of the length
Z_STRAP, STRAP_W, STRAP_T = 0.155, 25 * MM, 3.0 * MM   # [pack: boot_strap 14-17 cm, width 25, 3 mm]
TAB_T = 2.5 * MM                                  # [mine]
STRAP_GAP = 1.0 * MM                              # the strap's inner face over the shaft [mine]
ANCHOR_FWD = 8 * MM                               # the stitched end, forward of the zip line [mine; pack 20: its corner stood off where the shaft turns to the instep, r9]
BUCKLE_PHI = math.radians(90)                     # the buckle's centre: the outer side [pack]
BUCKLE_IN, BUCKLE_OUT, BUCKLE_LEN = 28 * MM, 42 * MM, 30 * MM   # across inside/outside [pack]; along [mine]
BUCKLE_DEPTH = 2.5 * MM                           # [mine]
TAB_PAST, TIP_PAST, KEEPER_AT, KEEPER_W = 24 * MM, 20 * MM, 12 * MM, 8 * MM   # behind the back bar; short, clear of the back's crease in the sprint (r7) [mine]
KEEPER_T = 1.6 * MM
PRONG_HOLE = 4 * MM                               # the strap's hole, in from the back bar [mine]
SKIVE, SKIVE_LEN = 0.35, 15 * MM                  # the strap's stitched end thinned to this share over this length [mine]
WSMOOTH, WSMOOTH_LO, WSMOOTH_HI = 6, -1.0, 0.21   # weight smoothing over the foot and ankle [mine]

report = {}
sc = bpy.context.scene
rig = next(o for o in sc.objects if o.type == "ARMATURE")
body = bpy.data.objects["HUM_M_NKD_Body_A_Mesh"]
trousers = bpy.data.objects["HQM_Trousers"]
coll = bpy.data.collections.get(COLL) or bpy.data.collections.new(COLL)
if coll.name not in sc.collection.children:
    sc.collection.children.link(coll)
mat = bpy.data.materials.get(MAT) or bpy.data.materials.new(MAT)
for o in list(coll.objects):
    bpy.data.objects.remove(o, do_unlink=True)


def tree_of(obj, side=None):
    V, F = ml.world_mesh(obj, True)
    if side is not None:
        F = [f for f in F if sum(V[i].x for i in f) * side > 0]
    return BVHTree.FromPolygons(V, F, all_triangles=True)


body_tree = tree_of(body)
TR_TREES = {s: tree_of(trousers, s) for s in (1, -1)}
BODY_TREES = {s: tree_of(body, s) for s in (1, -1)}

# ---- Larian's boot -------------------------------------------------------------------------------------------------
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(SRC))
new = [o for o in bpy.data.objects if o not in before]
bo = next(o for o in new if o.name == SRC_MESH)
for o in new:
    if o is not bo:
        bpy.data.objects.remove(o, do_unlink=True)
for a in list(bpy.data.armatures):
    if a.users == 0:
        bpy.data.armatures.remove(a)
missing = [g.name for g in bo.vertex_groups if g.name not in rig.data.bones]
assert not missing, missing

bm = bmesh.new()
bm.from_mesh(bo.data)
bm.transform(bo.matrix_world)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
bm.verts.ensure_lookup_table()

# keep the two shells (the uppers); drop the instep straps, buckles and the stray bits
comp_of = {}
for v in bm.verts:
    if v in comp_of:
        continue
    st, c = [v], [v]
    comp_of[v] = c
    while st:
        a = st.pop()
        for e in a.link_edges:
            b = e.other_vert(a)
            if b not in comp_of:
                comp_of[b] = c
                c.append(b)
                st.append(b)
drop = [v for v, c in comp_of.items() if len(c) < 400]
report["dropped_verts"] = len(drop)
bmesh.ops.delete(bm, geom=drop, context="VERTS")
# the bottom (Leather_C's flat sole sheet, welded in): the new sole replaces it
bot = [f for f in bm.faces if max(v.co.z for v in f.verts) < 0.012 and f.normal.z < -0.5]
report["bottom_faces_dropped"] = len(bot)
bmesh.ops.delete(bm, geom=bot, context="FACES")
loose = [v for v in bm.verts if not v.link_faces]
bmesh.ops.delete(bm, geom=loose, context="VERTS")
bm.verts.ensure_lookup_table()
bm.normal_update()

# each boot's shaft axis: vertical through the centre of the trouser leg just above its hem
AX = {}
TV = np.array([tuple(trousers.matrix_world @ v.co) for v in trousers.data.vertices])
for s in (1, -1):
    m = (TV[:, 0] * s > 0) & (TV[:, 2] > 0.125) & (TV[:, 2] < 0.16)
    AX[s] = Vector((float((TV[m, 0].min() + TV[m, 0].max()) / 2), float((TV[m, 1].min() + TV[m, 1].max()) / 2), 0))
report["shaft_axes"] = {str(s): [round(AX[s].x, 4), round(AX[s].y, 4)] for s in (1, -1)}


def side(p):
    return 1 if p.x > 0 else -1


def radial(p, s):
    d = Vector((p.x - AX[s].x, p.y - AX[s].y, 0.0))
    return d.length, d.normalized()


def outer_r(tree, s, z, dirn, start=0.10):
    """The outermost surface of `tree` along dirn from the axis at height z (cast inward from `start` out)."""
    o = Vector((AX[s].x, AX[s].y, z)) + dirn * start
    hit = tree.ray_cast(o, -dirn, start)
    return None if hit[0] is None else start - hit[3]


def smoothstep(a, b, x):
    q = min(max((x - a) / (b - a), 0.0), 1.0)
    return q * q * (3 - 2 * q)


# ---- a new shaft, lofted from the foot at Z_JOIN up to the boot top, over the trousers ------------------------------
# Leather_C's upper folds over itself at the instep (13-14.5 cm, where its own strap sat) and its shaft front lies behind
# the trouser leg (section, 2026-12-08). Its foot is kept below Z_JOIN; above, a ring grid round the shaft axis: on or
# outside the old upper's outer surface, the trousers + GAP_TROUSERS and the body + GAP_BODY, smoothed (fit_above).
# Leather_C's vamp overlay stands 1-2 mm proud of the upper, from the instep to a lip over the toe, and its instep is
# crumpled where its strap sat: smooth the foot (Taubin: shrink, then swell back), the bottom edge held.
for _ in range(FOOT_SMOOTH):
    for lam in (0.5, -0.53):
        new_co = {}
        for v in bm.verts:
            if 0.012 < v.co.z < 0.16 and not v.is_boundary:
                nb = [e.other_vert(v).co for e in v.link_edges]
                avg = sum(nb, Vector()) / len(nb)
                new_co[v] = v.co + (avg - v.co) * lam
        for v, c in new_co.items():
            v.co = c
# The heel counter and the ankle: Larian's foot kept the hollows of the body's ankle bones and heel there (r4: dents over
# both ankle bones and above the heel, in the unposed views). Stiffened leather spans them. Sides and back only (the
# front is the instep, which flexes): sample the surface's outermost radius round the shaft axis on a grid, fit a smooth
# field on or above it (fit_above, as the shaft), and push each point out onto it; never in.
def bridge(zlo, zhi, front0, front1, passes, key, both=False, straight_below=None):
    """Push the shell out onto a smooth field on or above its outermost surface round the shaft axis (fit_above on a
    grid), between zlo and zhi, from front0 (none) to front1 (all) away from the front; never in."""
    report[key] = {}
    bm.verts.index_update()
    for s in (1, -1):
        fs = [f for f in bm.faces if f.calc_center_median().x * s > 0]
        vs = list({v for f in fs for v in f.verts})
        tree = BVHTree.FromPolygons([v.co for v in bm.verts], [[v.index for v in f.verts] for f in fs])
        th = np.arange(CT_N) * 2 * math.pi / CT_N
        zz = np.arange(zlo - 0.004, zhi + 0.012, CT_DZ)
        dirs_ = [Vector((s * math.sin(a), math.cos(a), 0.0)) for a in th]
        floor = np.zeros((CT_N, len(zz)))
        for i, dn in enumerate(dirs_):
            for j, z in enumerate(zz):
                r = outer_r(tree, s, z, dn, start=0.16)
                floor[i, j] = r if r is not None else 0.0
        if both:          # a plain smoothed field, in and out: the body there is hidden in game (feet and shins)
            Rc = floor.copy()
            for _ in range(passes):
                Rc = ml.smooth2d(Rc)
        else:
            Rc = ml.fit_above(floor, passes)
        if straight_below is not None:       # the counter runs straight down to the heel below this height
            jb = int(np.searchsorted(zz, straight_below))
            Rc[:, :jb] = Rc[:, jb:jb + 1]
        moved = []
        for v in vs:
            z = v.co.z
            if not ((zlo < z < zhi) or (straight_below is not None and 0.02 < z < zhi)):
                continue
            r, dn = radial(v.co, s)
            a = math.atan2((v.co.x - AX[s].x) * s, v.co.y - AX[s].y) % (2 * math.pi)
            front = min(a, 2 * math.pi - a)                             # 0 at the front, pi at the back
            hold = 1.0 if straight_below is not None else smoothstep(zlo, zlo + 0.012, z)
            w = smoothstep(front0, front1, front) * hold * (1 - smoothstep(zhi - 0.012, zhi, z))
            if w <= 0:
                continue
            fi = a / (2 * math.pi) * CT_N
            i0, t_ = int(fi) % CT_N, fi - int(fi)
            fj = min(max((z - zz[0]) / CT_DZ, 0), len(zz) - 1.001)
            j0, u_ = int(fj), fj - int(fj)
            Rt = ((1 - t_) * ((1 - u_) * Rc[i0, j0] + u_ * Rc[i0, j0 + 1])
                  + t_ * ((1 - u_) * Rc[(i0 + 1) % CT_N, j0] + u_ * Rc[(i0 + 1) % CT_N, j0 + 1]))
            push = w * ((Rt - r) if both else max(0.0, Rt - r))
            if push != 0:
                v.co += dn * push
                moved.append(abs(push))
        report[key][str(s)] = dict(moved=len(moved), max_mm=round(max(moved, default=0) / MM, 1))
    bm.normal_update()


bridge(CT_HOLD, Z_JOIN + 0.013, CT_FRONT0, CT_FRONT1, CT_PASSES, "counter")
deform = bm.verts.layers.deform.verify()
GROUPS = [g.name for g in bo.vertex_groups]
OV = [v.co.copy() for v in bm.verts]
OW = [{GROUPS[k]: w for k, w in v[deform].items()} for v in bm.verts]
OKD = KDTree(len(OV))
for i, v in enumerate(OV):
    OKD.insert(v, i)
OKD.balance()
ORIG = {}
for s in (1, -1):
    fs = [f for f in bm.faces if f.calc_center_median().x * s > 0]
    ORIG[s] = BVHTree.FromPolygons(OV, [[v.index for v in f.verts] for f in fs])


def orig_w(p, k=4):
    acc, tot = {}, 0.0
    for _, idx, d in OKD.find_n(p, k):
        w_ = 1.0 / max(d, 1e-4)
        tot += w_
        for g, w in OW[idx].items():
            acc[g] = acc.get(g, 0.0) + w * w_
    best = sorted(acc.items(), key=lambda e: -e[1])[:4]
    t_ = sum(w for _, w in best) or 1.0
    return {g: w / t_ for g, w in best if w / t_ > 1e-3}


# The join is a plane tilted down to the back (r6 cut level at 7.5 cm: below it the counter was Larian's, 1-3 points per
# 45 deg x 1 cm, and stayed lumpy through two review passes): the whole counter is part of the new smooth shaft.
Y_REF = (AX[1].y + AX[-1].y) / 2
J_SLOPE = (Z_JOIN - Z_JOIN_BACK) / (JOIN_YF - JOIN_YB)
J_NO = Vector((0.0, -J_SLOPE, 1.0)).normalized()
J_CO = Vector((0.0, Y_REF + JOIN_YB, Z_JOIN_BACK))


def join_d(p):
    return (p - J_CO).dot(J_NO)


bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=J_CO, plane_no=J_NO,
                       clear_outer=True)
join_v = list({v for e in bm.edges if e.is_boundary and all(abs(join_d(x.co)) < 1e-5 for x in e.verts) for v in e.verts})
bmesh.ops.remove_doubles(bm, verts=join_v, dist=JOIN_WELD)
region = bm.faces.layers.int.new(ATTR)
for f in bm.faces:
    f[region] = REG["shell"]
report["shaft"] = dict(join_z_front=Z_JOIN, join_z_back=Z_JOIN_BACK, rows=ROWS, sides={})
for s in (1, -1):
    loop = [v for v in bm.verts if v.is_boundary and abs(join_d(v.co)) < 1e-5 and v.co.x * s > 0]

    def ang(p, _s=s):
        return math.atan2((p.x - AX[_s].x) * _s, p.y - AX[_s].y) % (2 * math.pi)    # 0 front, growing to the outer side
    loop.sort(key=lambda v: ang(v.co))
    a_loop = np.array([ang(v.co) for v in loop])
    r_loop = np.array([radial(v.co, s)[0] for v in loop])
    k = RING
    angs = np.arange(k) * 2 * math.pi / k                  # the rings above the join: even angles
    dirs = [Vector((s * math.sin(a), math.cos(a), 0.0)) for a in angs]
    r0 = np.interp(angs, np.r_[a_loop - 2 * math.pi, a_loop, a_loop + 2 * math.pi], np.r_[r_loop, r_loop, r_loop])
    z_loop = np.array([v.co.z for v in loop])
    z0 = np.interp(angs, np.r_[a_loop - 2 * math.pi, a_loop, a_loop + 2 * math.pi], np.r_[z_loop, z_loop, z_loop])
    ZR = [list(np.linspace(z0[i], BOOT_TOP, ROWS)) for i in range(k)]      # each ring's heights, from the tilted join
    floor = np.zeros((k, ROWS))
    for i, dn in enumerate(dirs):
        for j, z in enumerate(ZR[i]):
            need = r0[i] if j == 0 else 0.0
            ro = outer_r(ORIG[s], s, z, dn, start=0.16)
            rb = outer_r(BODY_TREES[s], s, z, dn)
            if ro is not None:
                need = max(need, ro)
            if rb is not None:
                need = max(need, rb + GAP_BODY)
            w = smoothstep(TROUSER_HEM - 0.02, TROUSER_HEM, z)
            if w > 0:
                rt = outer_r(TR_TREES[s], s, max(z, TROUSER_HEM + 0.006), dn)
                if rt is not None:
                    need = max(need, (1 - w) * need + w * (rt + GAP_TROUSERS))
            floor[i, j] = need
    R = ml.fit_above(floor, SHAFT_PASSES)
    R[:, 0] = r0
    rows = []
    for j in range(1, ROWS):
        rows.append([bm.verts.new(Vector((AX[s].x, AX[s].y, ZR[i][j])) + dn * float(R[i, j])) for i, dn in enumerate(dirs)])
    # the turned top edge: in by RIM_IN at the top, then down the inside RIM_DOWN
    rz = BOOT_TOP - RIM_DOWN
    rows.append([bm.verts.new(Vector((AX[s].x, AX[s].y, BOOT_TOP)) + dn * float(R[i, -1] - RIM_IN)) for i, dn in enumerate(dirs)])
    rows.append([bm.verts.new(Vector((AX[s].x, AX[s].y, rz)) + dn * (float(np.interp(rz, ZR[i], R[i])) - RIM_IN))
                 for i, dn in enumerate(dirs)])
    for row in rows:
        for v in row:
            for g, w in orig_w(v.co).items():
                v[deform][GROUPS.index(g)] = w
    # the join: the foot's cut edge (its own points) zipped to the first even ring, by angle
    A = [(a, 0, v) for a, v in zip(a_loop, loop)] + [(a, 1, v) for a, v in zip(angs, rows[0])]
    lo_i, hi_i = 0, 0
    L0, L1 = [(a, v) for a, _, v in A if _ == 0], [(a, v) for a, _, v in A if _ == 1]
    n0, n1 = len(L0), len(L1)
    while lo_i < n0 or hi_i < n1:
        a0, v0 = L0[lo_i % n0]
        a1, v1 = L1[hi_i % n1]
        na0 = L0[(lo_i + 1) % n0][0] + (2 * math.pi if lo_i + 1 >= n0 else 0)
        na1 = L1[(hi_i + 1) % n1][0] + (2 * math.pi if hi_i + 1 >= n1 else 0)
        if hi_i >= n1 or (lo_i < n0 and na0 <= na1):
            f = bm.faces.new((v0, L0[(lo_i + 1) % n0][1], v1))
            lo_i += 1
        else:
            f = bm.faces.new((v0, L1[(hi_i + 1) % n1][1], v1))
            hi_i += 1
        f[region] = REG["shell"]
    for j in range(len(rows) - 1):
        for i in range(k):
            f = bm.faces.new((rows[j][i], rows[j][(i + 1) % k], rows[j + 1][(i + 1) % k], rows[j + 1][i]))
            f[region] = REG["rim"] if j >= ROWS - 2 else REG["shell"]
    report["shaft"]["sides"][str(s)] = dict(ring_verts=k, join_verts=len(loop), let_out_max_mm=round(float((R[:, 1:] - floor[:, 1:]).max()) / MM, 1),
                                            over_old_max_mm=round(float((R[:, 1:] - np.array([[outer_r(ORIG[s], s, z, dn, start=0.16) or 0 for z in ZR[i_][1:]] for i_, dn in enumerate(dirs)])).max()) / MM, 1))


# the ankle bones under the new shaft's first rows (r5: lumps on the inner side over the inner ankle bone, where the
# shaft's floor is the body + 5 mm): bridged the same way, the instep alone left to flex
bridge(0.03, 0.13, ANK_FRONT0, ANK_FRONT1, CT_PASSES, "ankle")

# Stiffened leather spans the heel counter and the ankle bones: r4 kept Leather_C's dents there and a step at the join
# (alone-back, clay-front). Smooth the band from above the bottom edge to past the join (Taubin), all of it at once.
band_v = [v for v in bm.verts if JOIN_SM_LO < v.co.z < JOIN_SM_HI and not v.is_boundary]
for _ in range(JOIN_SMOOTH):
    for lam in (0.5, -0.53):
        new_co = {}
        for v in band_v:
            nb = [e.other_vert(v).co for e in v.link_edges]
            new_co[v] = v.co + (sum(nb, Vector()) / len(nb) - v.co) * lam
        for v, c in new_co.items():
            v.co = c

# ---- the shell's bottom edge lifted onto the sole -----------------------------------------------------------------
bottom_edges = [e for e in bm.edges if e.is_boundary and max(v.co.z for v in e.verts) < 0.03]
LOOP = {s: [] for s in (1, -1)}
for e in bottom_edges:
    for v in e.verts:
        if v not in LOOP[side(v.co)]:
            LOOP[side(v.co)].append(v)
report["bottom_loop_verts"] = {str(s): len(LOOP[s]) for s in (1, -1)}
FOOT = {}
for s in (1, -1):
    ys = [v.co.y for v in LOOP[s]]
    y0, y1 = min(ys), max(ys)
    FOOT[s] = dict(y0=y0, y1=y1, L=y1 - y0)


def z_top(s, y):
    """The sole's top (the insole line): the heel's height under the heel, down to the forefoot sole by the ball,
    the toe sprung."""
    f = FOOT[s]
    y_hf = f["y0"] - WELT + HEEL_LEN
    y_ball = f["y0"] + BALL_AT * f["L"]
    z = SOLE_T + (HEEL_H - SOLE_T) * (1 - smoothstep(y_hf, y_ball, y))
    return z + spring(s, y)


def spring(s, y):
    f = FOOT[s]
    ys = f["y0"] + SPRING_AT * f["L"]
    q = max(0.0, (y - ys) / (f["y1"] + WELT - ys))
    return TOE_SPRING * q * q


def z_bot(s, y, heel):
    return spring(s, y) if heel else max(spring(s, y), z_top(s, y) - SOLE_T)


for v in bm.verts:
    if v.co.z < Z0 + FADE_H:
        s = side(v.co)
        if v in LOOP[s]:
            v.co.z = Z0
        fade = max(0.0, 1 - (v.co.z - Z0) / FADE_H)
        v.co.z += (z_top(s, v.co.y) + SOLE_GAP - Z0) * fade
# the lift moves each point by its own height: the heel cup's lowest rows came out as a sawtooth of dents. Smooth them
# (Taubin), the bottom edge held, never below the sole's top.
low = [v for v in bm.verts if v.co.z < Z0 + 0.6 * FADE_H and not v.is_boundary]
for _ in range(LOW_SMOOTH):
    for lam in (0.5, -0.53):
        new_co = {}
        for v in low:
            nb = [e.other_vert(v).co for e in v.link_edges]
            new_co[v] = v.co + (sum(nb, Vector()) / len(nb) - v.co) * lam
        for v, c in new_co.items():
            v.co = c
            v.co.z = max(v.co.z, z_top(side(v.co), v.co.y) + SOLE_GAP + 0.3 * MM)

# the lift pinched the counter in just above the heel (r6, close-heel-from-behind): bridged once more, above the heel
bridge(HEEL_H + 1 * MM, 0.12, CT_FRONT0, CT_FRONT1, CT_PASSES, "counter_after_lift")

# normals: the shell faces out (votes on the shaft, away from its axis)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.normal_update()
votes = [f.normal.dot(radial(f.calc_center_median(), side(f.calc_center_median()))[1]) > 0
         for f in bm.faces if f[region] == REG["shell"] and 0.12 < f.calc_center_median().z < 0.2]
if sum(votes) < len(votes) / 2:
    bmesh.ops.reverse_faces(bm, faces=bm.faces)
report["shell_outward_share"] = round(max(sum(votes), len(votes) - sum(votes)) / max(len(votes), 1), 3)

# The shell's weights smoothed over the ankle (the instep folded into itself and up through the strap by 1.7 mm in the
# elf's run, boots r4): a few passes of each point's weights toward its neighbours', between WSMOOTH_LO and WSMOOTH_HI.
for _ in range(WSMOOTH):
    new_w = {}
    for v in bm.verts:
        if WSMOOTH_LO < v.co.z < WSMOOTH_HI:
            nb = [e.other_vert(v) for e in v.link_edges]
            acc = {}
            for u in nb:
                for gi, w in u[deform].items():
                    acc[gi] = acc.get(gi, 0.0) + w / len(nb)
            own = dict(v[deform].items())
            new_w[v] = {gi: 0.5 * own.get(gi, 0.0) + 0.5 * acc.get(gi, 0.0) for gi in set(own) | set(acc)}
    for v, w in new_w.items():
        best = sorted(w.items(), key=lambda e: -e[1])[:4]
        tot = sum(x for _, x in best) or 1.0
        v[deform].clear()
        for gi, x in best:
            if x / tot > 1e-3:
                v[deform][gi] = x / tot
bm.verts.index_update()
LOOP_IDX = [v.index for s_ in (1, -1) for v in LOOP[s_]]
LOOP_SEG_IDX = {s: [(e.verts[0].index, e.verts[1].index) for e in bottom_edges if side(e.verts[0].co) == s] for s in (1, -1)}
LOOP_SEGS = {s: [(tuple(e.verts[0].co), tuple(e.verts[1].co)) for e in bottom_edges if side(e.verts[0].co) == s]
             for s in (1, -1)}
bm.to_mesh(bo.data)
bm.free()
bo.matrix_world.identity()
bo.name = bo.data.name = "HQM_BootShell"
for c in list(bo.users_collection):
    c.objects.unlink(bo)
coll.objects.link(bo)
bo.data.materials.clear()
bo.data.materials.append(mat)
bo.parent = rig
for m in list(bo.modifiers):
    bo.modifiers.remove(m)
bo.modifiers.new("Armature", "ARMATURE").object = rig
bo["base"] = SRC_MESH
for p in bo.data.polygons:
    p.use_smooth = True
tris = {"HQM_BootShell": sum(len(p.vertices) - 2 for p in bo.data.polygons)}

SV = [bo.matrix_world @ v.co for v in bo.data.vertices]
SW = [{bo.vertex_groups[g.group].name: g.weight for g in v.groups} for v in bo.data.vertices]
SKD = KDTree(len(SV))
for i, v in enumerate(SV):
    SKD.insert(v, i)
SKD.balance()


def idw(p, k=4):
    """The shell's weights at p: the nearest k vertices, by inverse distance."""
    acc, tot = {}, 0.0
    for _, idx, d in SKD.find_n(p, k):
        w_ = 1.0 / max(d, 1e-4)
        tot += w_
        for g, w in SW[idx].items():
            acc[g] = acc.get(g, 0.0) + w * w_
    return {g: w / tot for g, w in acc.items()}


def top4(acc):
    best = sorted(acc.items(), key=lambda e: -e[1])[:4]
    tot = sum(w for _, w in best) or 1.0
    return {g: w / tot for g, w in best if w / tot > 1e-3}


def finish(name, part, sharp=None, weights=idw):
    ml.tidy(part)
    o_, n_ = ml.make_object(name, part, COLL, MAT, tag_attr=ATTR, sharp_angle=sharp)
    for g in list(o_.vertex_groups):
        o_.vertex_groups.remove(g)
    for v in o_.data.vertices:
        for g, w in top4(weights(o_.matrix_world @ v.co)).items():
            (o_.vertex_groups.get(g) or o_.vertex_groups.new(name=g)).add([v.index], w, "REPLACE")
    o_.parent = rig
    o_.modifiers.new("Armature", "ARMATURE").object = rig
    tris[name] = n_
    return o_


def as_part(chunks):
    out = ml.Part()
    for p_, tag in chunks:
        ml.outward(p_)
        out.add(p_.verts, p_.faces, [tag] * len(p_.faces))
    return out


# ---- the sole and heel: one closed solid, lofted along the foot ------------------------------------------------------
def outline_pts(s):
    """The shell's bottom edge in plan, each of its edges densely resampled (x, y). (Sorted by angle round its middle, the
    outline crossed itself in the arch and the sole came out narrower than the shell there.)"""
    out = []
    for a, b in LOOP_SEGS[s]:
        a, b = np.array(a[:2]), np.array(b[:2])
        k = max(1, int(np.linalg.norm(b - a) / (0.5 * MM)))
        out += [a + (b - a) * j / k for j in range(k + 1)]
    return np.array(out)


def sole_part(s):
    P = outline_pts(s)
    f = FOOT[s]
    y_hf = f["y0"] - WELT + HEEL_LEN

    def welt(y):
        return HEEL_WELT + (WELT - HEEL_WELT) * smoothstep(y_hf, y_hf + WELT_RAMP, y)

    def x_span(y):
        w = welt(y)
        dy = np.abs(P[:, 1] - y)
        m = dy <= w
        if not m.any():
            return None
        dx = np.sqrt(np.maximum(w ** 2 - dy[m] ** 2, 0))
        return float((P[m, 0] - dx).min()), float((P[m, 0] + dx).max())

    ya, yb = f["y0"] - HEEL_WELT + 0.2 * MM, f["y1"] + WELT - 0.05 * MM   # the toe's end ring nearly a point (a flat facet, r8)
    q = np.linspace(0, 1, 32)
    ys = list(ya + (yb - ya) * (1 - np.cos(q * math.pi)) / 2)
    ys = sorted(set([round(y, 6) for y in ys if abs(y - y_hf) > 2 * MM] + [y_hf, y_hf + 0.6 * MM]))
    rings = []
    for y in ys:
        sp = x_span(y)
        if sp is None:
            continue
        heel = y <= y_hf + 1e-6
        # the shell's bottom edges are straight between its points (up to 28 mm long) over the sole's curved top: the
        # top goes under the lowest of them here, SOLE_GAP off (splitting the edges left fans of dents in the heel cup)
        chords = [a[2] + (b[2] - a[2]) * (y - a[1]) / (b[1] - a[1]) for a, b in LOOP_SEGS[s]
                  if min(a[1], b[1]) <= y <= max(a[1], b[1]) and abs(b[1] - a[1]) > 1e-6]
        zt = min([z_top(s, y)] + [c - SOLE_GAP for c in chords])
        zb = min(z_bot(s, y, heel), zt - 2 * MM)
        xl, xr = sp
        b = min(SOLE_EDGE, (zt - zb) / 3, (xr - xl) / 4)
        across = [xl + b + (xr - xl - 2 * b) * k / 3 for k in range(4)]
        ring = [(x, y, zt) for x in across]
        ring += [(xr, y, zt - b), (xr, y, zb + b)]
        ring += [(x, y, zb) for x in reversed(across)]
        ring += [(xl, y, zb + b), (xl, y, zt - b)]
        rings.append(ring)
    V, F = [], []
    n = len(rings[0])
    for r in rings:
        V += [Vector(p) for p in r]
    for i in range(len(rings) - 1):
        for k in range(n):
            F.append((i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k))
    for i, flip in ((0, True), (len(rings) - 1, False)):          # the two end caps, wound opposite ways
        c = len(V)
        V.append(sum((V[i * n + k] for k in range(n)), Vector()) / n)
        F += [((i * n + (k + 1) % n, i * n + k, c) if flip else (i * n + k, i * n + (k + 1) % n, c)) for k in range(n)]
    part = ml.Part()
    part.add(V, F)
    return ml.outward(part), dict(length_mm=round((yb - ya) / MM, 1), heel_front_y=round(y_hf, 4),
                                  breast_mm=round((z_top(s, y_hf + 0.6 * MM) - SOLE_T) / MM, 1))


sole_chunks, report["sole"] = [], {}
for s in (1, -1):
    sp, info = sole_part(s)
    sole_chunks.append((sp, REG["sole"]))
    report["sole"][str(s)] = info
# the sole follows the shell's bottom edge, nearest in plan (from every shell point, the ball's flex parted them by 1.6 mm)
LKD2 = KDTree(len(LOOP_IDX))
for i, vi in enumerate(LOOP_IDX):
    LKD2.insert(Vector((SV[vi].x, SV[vi].y, 0.0)), i)
LKD2.balance()


def sole_w(p):
    """The sole at p takes the weights of the nearest point, in plan, on the shell's bottom edge: the two ends of that
    edge blended by where it falls. (From the 3 nearest edge points, the sole's top parted from the long edges' middles
    over the forefoot in the sprint and the elf's run, boots r4.)"""
    q = np.array((p.x, p.y))
    best = None
    for a, b in LOOP_SEG_IDX[side(p)]:
        pa, pb = np.array(SV[a].xy), np.array(SV[b].xy)
        ab = pb - pa
        t = float(np.clip(np.dot(q - pa, ab) / max(np.dot(ab, ab), 1e-12), 0, 1))
        d = float(np.linalg.norm(pa + ab * t - q))
        if best is None or d < best[0]:
            best = (d, a, b, t)
    _, a, b, t = best
    acc = {}
    for i, f in ((a, 1 - t), (b, t)):
        for g, w in SW[i].items():
            acc[g] = acc.get(g, 0.0) + w * f
    return acc


finish("HQM_BootSole", as_part(sole_chunks), sharp=50, weights=sole_w)
report["sole"].update(heel_mm=HEEL_H / MM, forefoot_mm=SOLE_T / MM, welt_mm=WELT / MM)

# ---- the ankle strap, tab, keeper and buckle on the shaft -----------------------------------------------------------
SHELL_TREES, SHELL_TRIS = {}, {}
SVn = np.array([tuple(v) for v in SV])
for s in (1, -1):
    me = bo.data
    me.calc_loop_triangles()
    F_ = [tuple(t.vertices) for t in me.loop_triangles if sum(SV[i].x for i in t.vertices) * s > 0
          and REG["shell"] == me.attributes[ATTR].data[t.polygon_index].value]
    SHELL_TREES[s] = BVHTree.FromPolygons(SV, F_, all_triangles=True)
    SHELL_TRIS[s] = F_


def surf_w(p):
    """The shell's weights at the point of its surface nearest p, blended from that triangle's corners (barycentric):
    from the 4 nearest shell points, the strap's end behind the buckle, 6-9 mm off the shaft, stood off it like a fin in
    the sprint (r7)."""
    s_ = side(p)
    loc, _, fi, _ = SHELL_TREES[s_].find_nearest(p)
    a, b, c = (SV[i] for i in SHELL_TRIS[s_][fi])
    v0, v1, v2 = b - a, c - a, loc - a
    d00, d01, d11, d20, d21 = v0.dot(v0), v0.dot(v1), v1.dot(v1), v2.dot(v0), v2.dot(v1)
    den = d00 * d11 - d01 * d01 or 1e-12
    wb, wc = (d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den
    bary = [max(0.0, 1 - wb - wc), max(0.0, wb), max(0.0, wc)]
    t_ = sum(bary) or 1.0
    acc = {}
    for i, f in zip(SHELL_TRIS[s_][fi], bary):
        for g, w in SW[i].items():
            acc[g] = acc.get(g, 0.0) + w * f / t_
    return acc

strap_chunks, buckle_chunks, report["strap"] = [], [], {}
for s in (1, -1):
    band = ml.limb_band(SHELL_TREES[s], Vector((AX[s].x, AX[s].y, 0.0)), Vector((0, 0, 1)), Vector((0, 1, 0)),
                        Vector((s, 0, 0)), lambda p: Z_STRAP, STRAP_W, STRAP_T, STRAP_GAP, n=192, rows=4, arc=1,
                        reach=0.12)
    R_B = float(np.mean([math.hypot(*(ml.band_at(band, BUCKLE_PHI, 0, 0) - Vector((AX[s].x, AX[s].y, Z_STRAP))).xy)]))

    def at(phi, h, d, _b=band):
        return ml.band_at(_b, phi, h, d)

    def slab(phi0, phi1, lift, thick, hw, n_u=None, round_end=0.0, rows=4, hs=None, onto=None):
        """A flat slab on the band from phi0 to phi1 (either order), across -hw..hw (or at hs), its underside lift(phi, h)
        over the band's inner face, `thick` thick; round_end rounds the phi1 end. Closed, faces outward."""
        n_u = n_u or max(4, int(abs(phi1 - phi0) * R_B / (4 * MM)))
        H = hs if hs is not None else [-hw + 2 * hw * k / (rows - 1) for k in range(rows)]
        top, bot_ = [], []
        for i in range(n_u + 1):
            t = i / n_u
            ph = phi0 + (phi1 - phi0) * t
            left = (1 - t) * abs(phi1 - phi0) * R_B
            sc_ = 1.0
            if round_end > 0 and left < round_end:
                qq = 1 - left / round_end
                sc_ = math.sqrt(max(1 - qq * qq, 0.04))
            trow, brow = [], []
            th = thick(ph) if callable(thick) else thick
            for h in H:
                hh = h * sc_
                lo = lift(ph, hh)
                b_, t_ = at(ph, hh, lo), at(ph, hh, lo + th)
                if onto is not None:
                    b_, t_ = onto(ph, hh, b_, t_, thick)
                brow.append(b_)
                trow.append(t_)
            top.append(trow)
            bot_.append(brow)
        nu, nv = len(top), len(H)
        V = [p for g in (top, bot_) for row in g for p in row]

        def idx(g, i, k):
            return g * nu * nv + i * nv + k
        F = []
        for i in range(nu - 1):
            for k in range(nv - 1):
                F.append((idx(0, i, k), idx(0, i + 1, k), idx(0, i + 1, k + 1), idx(0, i, k + 1)))
                F.append((idx(1, i, k), idx(1, i, k + 1), idx(1, i + 1, k + 1), idx(1, i + 1, k)))
            F.append((idx(0, i, 0), idx(1, i, 0), idx(1, i + 1, 0), idx(0, i + 1, 0)))
            F.append((idx(0, i, nv - 1), idx(0, i + 1, nv - 1), idx(1, i + 1, nv - 1), idx(1, i, nv - 1)))
        for i, flip in ((0, False), (nu - 1, True)):
            for k in range(nv - 1):
                f_ = (idx(0, i, k), idx(0, i, k + 1), idx(1, i, k + 1), idx(1, i, k))
                F.append(tuple(reversed(f_)) if flip else f_)
        p_ = ml.Part()
        p_.add(V, F)
        return ml.outward(p_)

    HU = BUCKLE_LEN / 2
    BAR = (BUCKLE_OUT - BUCKLE_IN) / 2
    HV = BUCKLE_OUT / 2
    ph_front = BUCKLE_PHI - HU / R_B                # the buckle's front edge (toward the toe)
    ph_back = BUCKLE_PHI + HU / R_B                 # its back edge
    ph_anchor = -math.pi / 2 + ANCHOR_FWD / R_B     # the stitched end, inner side, forward of the zip line
    TAB_LIFT = 0.0
    STRAP_ON_TAB = TAB_LIFT + TAB_T + 0.5 * MM
    RAMP = 10 * MM / R_B
    # How it fastens (r6 had the frame lying on an unbroken strap, review pass 2): the tab (chape) is stitched behind the
    # buckle and folds round the back bar; the strap comes in from the front under the front bar, up through the frame,
    # the prong through its hole, over the back bar and the tab, and into the keeper.
    ph_tab0 = ph_back - BAR / 2 / R_B               # the tab's folded end, round the back bar
    ph_tab1 = ph_back + TAB_PAST / R_B
    ph_tip = ph_back + TIP_PAST / R_B
    FRAME_BACK = STRAP_T + 0.4 * MM                 # the frame's underside, over the strap under the front bar
    STRAP_TOP = FRAME_BACK + BUCKLE_DEPTH + 0.4 * MM  # the strap's underside over the back bar
    u_a, u_b = -HU + BAR + 0.5 * MM, HU - BAR - 0.5 * MM   # rising through the frame's opening
    u_c, u_d = HU + 0.8 * MM, HU + 7.0 * MM         # down onto the tab, before the keeper

    def strap_lift(ph, h):
        u = (ph - BUCKLE_PHI) * R_B
        if u <= u_c:
            return STRAP_TOP * smoothstep(u_a, u_b, u)
        return STRAP_TOP + (STRAP_ON_TAB - STRAP_TOP) * smoothstep(u_c, u_d, u)

    hw = STRAP_W / 2 - 0.5 * MM
    # the stitched end is skived thin, as a maker thins leather before stitching it down (it stood 3 mm proud, r4)
    def strap_t(ph):
        return STRAP_T * (SKIVE + (1 - SKIVE) * smoothstep(ph_anchor, ph_anchor + SKIVE_LEN / R_B, ph))
    strap = slab(ph_anchor, ph_tip, strap_lift, strap_t, hw, round_end=10 * MM)
    tab = slab(ph_tab1, ph_tab0, lambda ph, h: TAB_LIFT, TAB_T, hw - 0.5 * MM)
    STACK = STRAP_ON_TAB + STRAP_T
    # the keeper: a closed loop of strap leather round the strap and the tab (r4's arch, stitched down to the shaft at its
    # ends, read as a folded sheet with flared wings). Its underside runs in the gap between the tab and the shaft.
    ph_k = ph_back + KEEPER_AT / R_B

    def rect(hh, d0_, d1_, ch, n=6):     # the long sides split, to follow the band's curve across (crossed the tab)
        lo = [(-hh + ch + (2 * hh - 2 * ch) * i / n, d0_) for i in range(n + 1)]
        hi = [(hh - ch - (2 * hh - 2 * ch) * i / n, d1_) for i in range(n + 1)]
        return lo + [(hh, d0_ + ch), (hh, d1_ - ch)] + hi + [(-hh, d1_ - ch), (-hh, d0_ + ch)]
    k_in = rect(hw + 0.4 * MM, -0.25 * MM, STACK + 0.3 * MM, 0.3 * MM)
    k_out = rect(hw + 0.4 * MM + KEEPER_T, -STRAP_GAP + 0.2 * MM, STACK + 0.3 * MM + KEEPER_T, 0.8 * MM)
    kV, kF, n8 = [], [], len(k_in)
    phis = np.linspace(ph_k - KEEPER_W / 2 / R_B, ph_k + KEEPER_W / 2 / R_B, 5)
    for ph in phis:
        kV += [at(ph, h, d) for h, d in k_out] + [at(ph, h, d) for h, d in k_in]

    def ko(i, k):
        return i * 2 * n8 + k % n8

    def ki(i, k):
        return i * 2 * n8 + n8 + k % n8
    L_ = len(phis) - 1
    for i in range(L_):
        for k in range(n8):
            kF.append((ko(i, k), ko(i, k + 1), ko(i + 1, k + 1), ko(i + 1, k)))
            kF.append((ki(i, k + 1), ki(i, k), ki(i + 1, k), ki(i + 1, k + 1)))
    for k in range(n8):
        kF.append((ko(0, k + 1), ko(0, k), ki(0, k), ki(0, k + 1)))
        kF.append((ko(L_, k), ko(L_, k + 1), ki(L_, k + 1), ki(L_, k)))
    keeper = ml.Part()
    keeper.add(kV, kF)
    keeper = ml.outward(keeper)
    strap_chunks += [(strap, REG["strap"]), (tab, REG["tab"]), (keeper, REG["keeper"])]

    # the buckle: a frame at the outer side; the prong hinged on the back bar (the tab folds round it, under the strap)
    # comes up through the strap's hole and points forward, its tip on the front bar

    def place(u, w, b):
        return at(BUCKLE_PHI + u / R_B, w, b)
    fV, fF = ml.buckle_frame(place, HU, HV, BAR, BUCKLE_DEPTH, corner=9 * MM, chamfer=0.8 * MM, back=FRAME_BACK)
    PR = 1.3 * MM
    # what shows of it: from the strap's hole (its hinge end hidden under the strap) to its tip on the front bar
    u0, u1 = HU - BAR - PRONG_HOLE, -HU + BAR / 2
    d0 = strap_lift(BUCKLE_PHI + u0 / R_B, 0) + STRAP_T + 0.2 * MM + PR
    d1 = FRAME_BACK + BUCKLE_DEPTH + 0.2 * MM + PR
    # a straight rod in space (laid on the band's curve, r4-r5's prong bowed with the shaft)
    P0, P1 = place(u0, 0.0, d0), place(u1, 0.0, d1)
    along = (P1 - P0).normalized()
    sts = []
    for t in np.linspace(0, 1, 9):
        c = P0 + (P1 - P0) * float(t)
        u = u0 + (u1 - u0) * float(t)
        out_ = (place(u, 0.0, 1 * MM) - place(u, 0.0, 0.0)).normalized()
        out_ = (out_ - along * out_.dot(along)).normalized()
        sts.append(dict(c=c, out=out_, side=along.cross(out_).normalized(), along=along))
    pV, pF = ml.tube(sts, PR, 8)
    pV[len(sts) * 8] = sts[0]["c"]                  # the end at the hole flat (one point only, at the tip)
    fP, pP = ml.Part(), ml.Part()
    fP.add(fV, fF)
    pP.add(pV, pF)
    buckle_chunks += [(fP, REG["frame"]), (pP, REG["prong"])]
    report["strap"][str(s)] = dict(radius_at_buckle_mm=round(R_B / MM, 1), band_min_gap_mm=round(band["min_gap_mm"], 2),
                                   strap_len_mm=round((ph_tip - ph_anchor) * R_B / MM, 1))



# The strap, tab, keeper and the buckle all take the shaft's weights where they lie: a rigid buckle crossed the strap
# under it by 0.3 mm in the elf's idle, and a strap held rigid round it crossed the shaft behind it (boots r4). The
# shaft under the buckle bends a fraction of a millimetre over its 30 mm.
# The keeper and tail moved as one block (the shell's weights at the keeper) sank up to 0.9 mm into the shaft in ~800
# poses, the shaft bending under them (r10 trial): they follow the shell under them, and crease a little with it.
finish("HQM_BootStrap", as_part(strap_chunks), weights=surf_w)
finish("HQM_BootBuckle", as_part(buckle_chunks), sharp=50, weights=surf_w)
report["buckle"] = dict(inside_across_mm=BUCKLE_IN / MM, outside_across_mm=BUCKLE_OUT / MM, along_mm=BUCKLE_LEN / MM,
                        bar_mm=(BUCKLE_OUT - BUCKLE_IN) / 2 / MM, depth_mm=BUCKLE_DEPTH / MM)

# ---- checks --------------------------------------------------------------------------------------------------------
report["triangles"] = tris
names = ["HQM_BootShell", "HQM_BootSole", "HQM_BootStrap", "HQM_BootBuckle", "HQM_Trousers"]
meshes = {n: ml.world_mesh(bpy.data.objects[n], True) for n in names}
own, pairs = ml.crossings(meshes)
report["crossings"] = dict(own=own, pairs={f"{a}|{b}": v for (a, b), v in pairs.items()})
report["clearance_to_body_mm"] = {n: round(ml.clearance(meshes[n][0], body_tree)[0], 2) for n in names[:4]}
# the shaft over the trouser legs: the smallest gap, shaft vertex to the trousers, between the hem and the top
trT = BVHTree.FromPolygons(*meshes["HQM_Trousers"], all_triangles=True)
gaps = [(v - trT.find_nearest(v)[0]).length for v in meshes["HQM_BootShell"][0] if TROUSER_HEM + 0.005 < v.z < BOOT_TOP - RIM_DOWN - 0.002]
report["shaft_over_trousers_mm"] = dict(min=round(min(gaps) / MM, 2), p10=round(float(np.percentile(gaps, 10)) / MM, 2))
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(report, indent=1), encoding="utf-8")
print("OUT", json.dumps(report))
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
