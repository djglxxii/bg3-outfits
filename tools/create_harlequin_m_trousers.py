"""Harlequin Outfit, Body Type 2 (HUM_M): the motley trousers, waistband, belt loops, belt and buckle. Stage 3.

The plan: projects/harlequin/reference/bt2/pack/pieces.json (v6) and objects.md, agreed with the user 2026-12-08. The
trousers are slim and hang from the hips (not skin tight), full length to the ankle, tucked into the riding boots; the
diamond motley and its gold piping are painted (the user's pick), so the mesh is plain cloth.

Example first (the user's rule): the trousers are Larian's HUM_M_CLT_Pants_D, the plainest slim full-length pair the game
puts on this body (3-18 mm off the leg, no panels, no cuffs), kept as it is below the belt line, with its weights. What is
ours:
- the top cut on the belt line, which dips toward the front (pieces.json stations: the belt 110.7-114.4 cm at the front,
  114.7-118.3 at the back), and the cut edge turned inward and down (a facing), so the edge has thickness;
- a waistband, 40 mm, made as its own closed band round the trousers' surface and covering the cut edge;
- five belt loops, a 35 mm belt through them, a gold frame buckle with a prong at the front, the belt's tip coming back
  through the buckle and lying over the belt toward his left, held by a keeper.

Objects (collection HQM_Suit, material HQM_Suit, face attribute HQM_Region): HQM_Trousers (10 trousers, 11 facing),
HQM_Waistband (12), HQM_Belt (13 belt, 14 tip, 15 keeper, 16 loops), HQM_Buckle (17 frame, 18 prong).

  blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/create_harlequin_m_trousers.py -- [--save] [--render=<folder>]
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
sys.path.insert(0, str(ROOT / "tools"))
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
MM = ml.MM
SRC = ROOT / "reference/game/harlequin-bt2/examples/HUM_M_CLT_Pants_D.glb"
SRC_MESH = "HUM_M_CLT_Pants_D_Mesh"
REPORT = ROOT / "projects/harlequin/review/bt2/stage3-trousers.json"
COLL, MAT, ATTR = "HQM_Suit", "HQM_Suit", "HQM_Region"
REG = dict(trousers=10, facing=11, waistband=12, belt=13, tip=14, keeper=15, loop=16, frame=17, prong=18)

# The belt line [pack]: the belt's top at 114.4 cm in front (y about +0.13) and 118.3 at the back (y about -0.11).
Y_F, Y_B = 0.13, -0.11
Z_F, Z_B = 1.144, 1.183
SLOPE = (Z_F - Z_B) / (Y_F - Y_B)


def belt_top(y):
    return Z_B + SLOPE * (y - Y_B)


BAND_W, BAND_T, BAND_GAP = 40 * MM, 3.0 * MM, 1.0 * MM     # [pack] 40 mm; 3 mm folded band [mine]; the gap over
# the trousers: 0.4 mm left their facet ridges (13 deg columns) poking through the band's chords between its rays
BAND_RISE = 2.0 * MM                                       # the band shows this much above the belt [mine]
CUT_UNDER = 8.0 * MM                                       # the trousers end this far under the band's top [mine]
FACING_IN, FACING_DOWN = 1.5 * MM, 12 * MM                 # the turned edge [mine]
HEM_Z = 0.12                                               # the hem, tucked into the boot (top 22 cm) [pack: 10-14, mine]
BELT_W, BELT_T = 35 * MM, 3.5 * MM                         # [pack, after inspector 2]
LOOP_W, LOOP_T = 10 * MM, 2.0 * MM                         # [pack]
LOOP_PHIS = [math.radians(a) for a in (38, -38, 105, -105, 180)]   # 5 loops [pack]: front either side, hips, back [mine]
BUCKLE_IN, BUCKLE_BAR, BUCKLE_DEPTH = 38 * MM, 3.5 * MM, 3.0 * MM  # inside width across the belt [pack]; bars [mine]
BUCKLE_LEN = 30 * MM                                       # along the belt, outside [mine]
TIP_LEN = 105 * MM                                         # past the buckle toward his left, 30 mm on under the first
# loop, as a worn belt's tip goes (70 mm ended at the loop, held by nothing: garment reviewer, r3) [pack: 60 overhang, mine]
KEEPER_AT, KEEPER_W = 52 * MM, 9 * MM                      # the keeper's centre past the buckle's centre [mine]
ORIGIN = Vector((0.0, 0.02, 1.0))                          # the waist's axis: x 0, y about the torso's middle
E0, E1 = Vector((0, 1, 0)), Vector((1, 0, 0))              # phi 0 is the front; phi grows toward +x, his left

report = {}
sc = bpy.context.scene
rig = next(o for o in sc.objects if o.type == "ARMATURE")
coll = bpy.data.collections.get(COLL) or bpy.data.collections.new(COLL)
if coll.name not in sc.collection.children:
    sc.collection.children.link(coll)
mat = bpy.data.materials.get(MAT) or bpy.data.materials.new(MAT)
for o in list(coll.objects):
    bpy.data.objects.remove(o, do_unlink=True)

# ---- Larian's trousers -------------------------------------------------------------------------------------------
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(SRC))
new = [o for o in bpy.data.objects if o not in before]
tr = next(o for o in new if o.name == SRC_MESH)
for o in new:
    if o is not tr:
        bpy.data.objects.remove(o, do_unlink=True)
for a in list(bpy.data.armatures):
    if a.users == 0:
        bpy.data.armatures.remove(a)
missing = [g.name for g in tr.vertex_groups if g.name not in rig.data.bones]
assert not missing, missing

bm = bmesh.new()
bm.from_mesh(tr.data)
bm.transform(tr.matrix_world)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)


def hull2(P):
    """Convex hull of 2D points (monotone chain), counter-clockwise."""
    P = sorted(set(map(tuple, P)))
    if len(P) < 3:
        return P

    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for q in P:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], q) <= 0:
            lo.pop()
        lo.append(q)
    for q in reversed(P):
        while len(hi) >= 2 and cr(hi[-2], hi[-1], q) <= 0:
            hi.pop()
        hi.append(q)
    return lo[:-1] + hi[:-1]


# Hanging cloth bridges hollows on the tape-measure line (docs/garment-review.md section 2). Larian's Pants_D follows
# the knee's hollows, the fork and the top of the seat cleft (garment reviewer, r3). Each vertex goes out onto the convex
# hull of its own section: each leg's on its own below the fork, the whole pelvis's from HULL_JOIN up (so the cloth
# bridges from the base of the fly to the inseam, and over the cleft), up to HULL_MAX out, the push smoothed.
# ---- the legs hang (the user picked B, 2026-12-08: "go with B") ----------------------------------------------------
# Larian's slim cut follows the knee's hollows and the calf like leggings (garment reviewer, r3 and r4). Each leg below
# the thigh becomes cloth stretched from the thigh to the hem: round each leg's own straight axis, for every angle the
# radius is the upper envelope (the concave hull) of the leg's profile over height, so it bridges the hollows above and
# behind the knee and the dip above the ankle and falls as a tapering column; plus ease from the knee down. Only ever
# out from Larian's surface. Blended back to Larian's over the top of the thigh.
COL_LO, COL_TOP, COL_FADE = 0.10, 0.74, 0.83               # the column from the hem to mid-thigh, faded out by 0.83 [mine]
EASE_KNEE, EASE_HEM = 4 * MM, 7 * MM                        # ease added from the knee (0.57) down to the hem [mine]
KEEP_BACK, KEEP_INNER = 0.8, 0.5                           # [mine], see below
NT, DZB = 48, 0.01                                          # angle bins, height bins (m)


def _upper_env(zr):
    """Upper concave envelope of (z, r) points, sorted by z: the tape stretched down the leg's side."""
    H = []
    for q in sorted(zr):
        while len(H) >= 2 and (H[-1][0] - H[-2][0]) * (q[1] - H[-2][1]) - (H[-1][1] - H[-2][1]) * (q[0] - H[-2][0]) >= 0:
            H.pop()
        H.append(q)
    return H


def _interp(H, z):
    if z <= H[0][0]:
        return H[0][1]
    for (z0, r0), (z1, r1) in zip(H, H[1:]):
        if z <= z1:
            return r0 + (r1 - r0) * (z - z0) / max(z1 - z0, 1e-9)
    return H[-1][1]


def _smooth01(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)


_col_moved, _tuck = [], []
BOOT_TOP, TUCK_TOP, TUCK_GAP = 0.22, 0.32, 4 * MM          # the riding boots' top [pack]; the taper above it; off the shin [mine]
_bo = bpy.data.objects["HUM_M_NKD_Body_A_Mesh"]
_body_tree = BVHTree.FromPolygons(*ml.world_mesh(_bo, True), all_triangles=True)
for sign in (1, -1):
    leg = [v for v in bm.verts if v.co.x * sign > 0.005 and COL_LO < v.co.z < COL_FADE]
    def _c(z0):
        ring = [v.co for v in leg if abs(v.co.z - z0) < 0.01]
        return sum(ring, Vector()) / len(ring)
    c_top, c_bot = _c(COL_TOP), _c(0.16)

    def axis_at(z, c_top=c_top, c_bot=c_bot):
        t = (z - c_bot.z) / (c_top.z - c_bot.z)
        return c_bot.lerp(c_top, t)
    polar = {}
    for v in leg:
        a_ = axis_at(v.co.z)
        dx, dy = v.co.x - a_.x, v.co.y - a_.y
        polar[v] = (math.atan2(dx, dy), math.hypot(dx, dy))
    env = []
    for k in range(NT):
        th = -math.pi + 2 * math.pi * (k + 0.5) / NT
        best = {}
        for v, (t_, r_) in polar.items():
            dth = (t_ - th + math.pi) % (2 * math.pi) - math.pi
            if abs(dth) < 2 * math.pi / NT and v.co.z <= COL_TOP + 0.02:
                zb = round(v.co.z / DZB)
                best[zb] = max(best.get(zb, 0.0), r_)
        env.append(_upper_env([(zb * DZB, r_) for zb, r_ in best.items()]) if best else None)
    for v, (t_, r_) in polar.items():
        x = (t_ + math.pi) / (2 * math.pi) * NT - 0.5
        k0 = int(math.floor(x)) % NT
        k1, f = (k0 + 1) % NT, x - math.floor(x)
        if env[k0] is None or env[k1] is None:
            continue
        z = v.co.z
        R = _interp(env[k0], min(z, COL_TOP)) * (1 - f) + _interp(env[k1], min(z, COL_TOP)) * f
        R += EASE_KNEE + (EASE_HEM - EASE_KNEE) * (1 - _smooth01(0.12, 0.57, z)) if z < 0.57 else             EASE_KNEE * (1 - _smooth01(0.57, COL_TOP, z))
        w = 1 - _smooth01(COL_TOP, COL_FADE, z)
        if R > r_ and w > 0:
            a_ = axis_at(z)
            d = Vector((v.co.x - a_.x, v.co.y - a_.y, 0.0)).normalized()
            # Behind the knee the bridged cloth folded into itself when the knee bent, and the inner calves met in the
            # run (pose check r5): there the column keeps closer to Larian's leg [mine]
            knee = _smooth01(0.40, 0.48, z) * (1 - _smooth01(0.62, 0.70, z))
            keep = 1 - KEEP_BACK * max(0.0, -d.y) * knee - KEEP_INNER * max(0.0, -sign * d.x)
            dv = d * (R - r_) * w * max(keep, 0.0)
            v.co += dv
            _col_moved.append(dv.length)
        # tucked into the boot (the source: the legs taper into the shafts, which fit close round them): below the
        # boot's top the leg is drawn in to TUCK_GAP off the shin, blended back to the column by TUCK_TOP
        z = v.co.z
        wt = 1 - _smooth01(BOOT_TOP, TUCK_TOP, z)
        if wt > 0:
            a_ = axis_at(z)
            d = Vector((v.co.x - a_.x, v.co.y - a_.y, 0.0))
            r_now = d.length
            d.normalize()
            hit = _body_tree.ray_cast(Vector((a_.x, a_.y, z)), d, 0.2)
            if hit[0] is not None:
                r_t = min(r_now, hit[3] + TUCK_GAP)
                r_new = r_now + (r_t - r_now) * wt
                v.co -= d * (r_now - r_new)
                _tuck.append(r_now - r_new)
report["leg_column"] = dict(moved=len(_col_moved), max_mm=round(max(_col_moved, default=0) / MM, 1),
                            mean_mm=round(sum(_col_moved) / max(len(_col_moved), 1) / MM, 1))
report["tuck"] = dict(moved=sum(1 for t in _tuck if t > 1e-5), max_mm=round(max(_tuck, default=0) / MM, 1),
                      boot_top=BOOT_TOP, tuck_top=TUCK_TOP, gap_mm=TUCK_GAP / MM)

HULL_LO, HULL_HI, HULL_JOIN, HULL_DZ, HULL_MAX = 0.12, 1.08, 0.855, 0.006, 5 * MM    # [mine]; 15 mm folded the fork (11 crossings)
HULL_MAX_SEAT = 14 * MM     # the seat bridges the cleft cheek to cheek (garment reviewer, r6); 5 mm left a groove [mine]
_vs = [v for v in bm.verts if HULL_LO < v.co.z < HULL_HI]
bm.normal_update()
# only the walls: the crotch's underside lies inside every section's hull and is not a hollow (pushed sideways, it folded)
_wall = {v for v in _vs if abs(v.normal.z) < 0.4}
_push = {}
for v in _vs:
    if v not in _wall:
        continue
    z = v.co.z
    same = [u.co for u in _vs if abs(u.co.z - z) < HULL_DZ and (z >= HULL_JOIN or u.co.x * v.co.x > 0)]
    H = hull2([(round(c.x, 6), round(c.y, 6)) for c in same])
    if len(H) < 3:
        continue
    px, py = v.co.x, v.co.y
    best = None
    for k in range(len(H)):
        ax, ay = H[k]
        bx, by = H[(k + 1) % len(H)]
        ex, ey = bx - ax, by - ay
        L2 = ex * ex + ey * ey or 1e-12
        t = max(0.0, min(1.0, ((px - ax) * ex + (py - ay) * ey) / L2))
        qx, qy = ax + t * ex, ay + t * ey
        d = math.hypot(px - qx, py - qy)
        if best is None or d < best[0]:
            best = (d, qx - px, qy - py)
    if best[0] > 0.3 * MM:
        cap = HULL_MAX_SEAT if (v.co.y < -0.03 and v.co.z > HULL_JOIN + 0.02) else HULL_MAX
        sc_ = min(1.0, cap / best[0])
        _push[v] = Vector((best[1] * sc_, best[2] * sc_, 0.0))
for _ in range(3):                                         # smooth the push over the neighbours (no new dents)
    nxt = {}
    for v in _vs:
        ns_ = [e.other_vert(v) for e in v.link_edges]
        acc = [_push.get(v, Vector())] + [_push.get(u, Vector()) for u in ns_]
        m = sum(acc, Vector()) / len(acc)
        own = _push.get(v, Vector())
        nxt[v] = own if own.length >= m.length else m      # never pull a vertex back inside its hull
    _push = nxt
_moved = [p_.length for p_ in _push.values() if p_.length > 1e-5]
for v, d in _push.items():
    v.co += d
# The crotch point: Larian's facets there, crumpled further by the pushes, stood as a spike inside the waist and sharp
# facets at the fork (garment reviewer, r6). Laplacian-smooth the vertices within CROTCH_R of it, a few passes, never
# moving one inward (toward the body) by more than it moved out.
CROTCH_C, CROTCH_R = Vector((0.0, 0.0, 0.875)), 0.045                     # [mine]; the crotch station 87.5 cm [measured]
_cv = [v for v in bm.verts if (v.co - CROTCH_C).length < CROTCH_R]
for _ in range(6):
    new_ = {}
    for v in _cv:
        nb_ = [e.other_vert(v).co for e in v.link_edges]
        if not nb_:
            continue
        w_ = 1 - (v.co - CROTCH_C).length / CROTCH_R
        new_[v] = v.co.lerp(sum(nb_, Vector()) / len(nb_), 0.5 * w_)
    for v, c in new_.items():
        v.co = c
report["crotch_smoothed"] = len(_cv)
report["hull_bridge"] = dict(moved=len(_moved), max_mm=round(max(_moved, default=0) / MM, 1),
                             mean_mm=round(sum(_moved) / max(len(_moved), 1) / MM, 1))
full_tree = BVHTree.FromBMesh(bm)                          # the uncut surface: the waistband hugs it above the cut
report["source"] = dict(name=SRC.name, verts=len(bm.verts), faces=len(bm.faces))

# ---- the cut on the belt line, its edge turned inward and down ----------------------------------------------------
# z = belt_top(y) + BAND_RISE - CUT_UNDER is a plane: normal (0, -SLOPE, 1).
cut_off = BAND_RISE - CUT_UNDER
pn = Vector((0.0, -SLOPE, 1.0)).normalized()
pc = Vector((0.0, Y_B, Z_B + cut_off))
res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=pc, plane_no=pn, clear_outer=True)
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, HEM_Z), plane_no=(0, 0, 1),
                       clear_inner=True)
bm.verts.ensure_lookup_table()
edge0 = [e for e in bm.edges if e.is_boundary and e.verts[0].co.z > 0.9]
hem0 = [e for e in bm.edges if e.is_boundary and e.verts[0].co.z < 0.5]
report["cut"] = dict(front_z=round(belt_top(Y_F) + cut_off, 4), back_z=round(belt_top(Y_B) + cut_off, 4),
                     boundary_edges=len(edge0), hem_z=HEM_Z, hem_edges=len(hem0))
region = bm.faces.layers.int.new(ATTR)
for f in bm.faces:
    f[region] = REG["trousers"]


def inward(v, d):
    h = Vector((v.co.x - ORIGIN.x, v.co.y - ORIGIN.y, 0.0))
    return v.co - h.normalized() * d


ext = bmesh.ops.extrude_edge_only(bm, edges=edge0)
ring1 = [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]
for v in ring1:
    v.co = inward(v, FACING_IN)
edges1 = [g for g in ext["geom"] if isinstance(g, bmesh.types.BMEdge) and all(x in ring1 for x in g.verts)]
ext2 = bmesh.ops.extrude_edge_only(bm, edges=edges1)
ring2 = [g for g in ext2["geom"] if isinstance(g, bmesh.types.BMVert)]
for v in ring2:
    v.co.z -= FACING_DOWN
for f in bm.faces:
    if any(v in ring1 or v in ring2 for v in f.verts):
        f[region] = REG["facing"]
# the hems the same way, turned in toward each leg's own axis and up
for sign in (1, -1):
    hem = [e for e in hem0 if e.verts[0].co.x * sign > 0]
    hv = {v for e in hem for v in e.verts}
    axis = sum((v.co for v in hv), Vector()) / len(hv)
    e1_ = bmesh.ops.extrude_edge_only(bm, edges=hem)
    r1 = [g for g in e1_["geom"] if isinstance(g, bmesh.types.BMVert)]
    for v in r1:
        h = Vector((v.co.x - axis.x, v.co.y - axis.y, 0.0))
        v.co -= h.normalized() * FACING_IN
    ed1 = [g for g in e1_["geom"] if isinstance(g, bmesh.types.BMEdge) and all(x in r1 for x in g.verts)]
    e2_ = bmesh.ops.extrude_edge_only(bm, edges=ed1)
    r2 = [g for g in e2_["geom"] if isinstance(g, bmesh.types.BMVert)]
    for v in r2:                        # up the inside of the leg's wall, FACING_IN under it (the wall curves in over
        z = v.co.z + FACING_DOWN        # the ankle: straight up, the facing came through it)
        h = Vector((v.co.x - axis.x, v.co.y - axis.y, 0.0)).normalized()
        hit = full_tree.ray_cast(Vector((axis.x, axis.y, z)), h, 0.2)
        v.co = (hit[0] if hit[0] is not None else Vector((v.co.x, v.co.y, z))) - h * FACING_IN * 1.5
    for f in bm.faces:
        if any(v in r1 or v in r2 for v in f.verts):
            f[region] = REG["facing"]
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
# recalc on an open sheet can flip it: keep the trousers' outside facing away from the leg
bm.normal_update()
out_votes = sum((f.normal.dot(Vector((f.calc_center_median().x - ORIGIN.x, f.calc_center_median().y - ORIGIN.y, 0))) > 0)
                for f in bm.faces if f[region] == REG["trousers"] and f.calc_center_median().z > 0.95)
all_votes = sum(1 for f in bm.faces if f[region] == REG["trousers"] and f.calc_center_median().z > 0.95)
if out_votes < all_votes / 2:
    bmesh.ops.reverse_faces(bm, faces=bm.faces)
report["normals_outward_share"] = round(max(out_votes, all_votes - out_votes) / max(all_votes, 1), 3)
bm.to_mesh(tr.data)
bm.free()
tr.matrix_world.identity()
tr.name = tr.data.name = "HQM_Trousers"
for c in list(tr.users_collection):
    c.objects.unlink(tr)
coll.objects.link(tr)
tr.data.materials.clear()
tr.data.materials.append(mat)
tr.parent = rig
for m in list(tr.modifiers):
    tr.modifiers.remove(m)
tr.modifiers.new("Armature", "ARMATURE").object = rig
tr["base"] = SRC_MESH

TV = [tr.matrix_world @ v.co for v in tr.data.vertices]
TW = [{tr.vertex_groups[g.group].name: g.weight for g in v.groups} for v in tr.data.vertices]
TKD = KDTree(len(TV))
for i, v in enumerate(TV):
    TKD.insert(v, i)
TKD.balance()
tris = {"HQM_Trousers": sum(len(p.vertices) - 2 for p in tr.data.polygons)}


def idw(p, k=4):
    """The trousers' weights at p: the nearest k vertices, by inverse distance."""
    acc, tot = {}, 0.0
    for _, idx, d in TKD.find_n(p, k):
        w_ = 1.0 / max(d, 1e-4)
        tot += w_
        for g, w in TW[idx].items():
            acc[g] = acc.get(g, 0.0) + w * w_
    return {g: w / tot for g, w in acc.items()}


def top4(acc):
    """At most 4 influences (the game's limit), renormalised."""
    best = sorted(acc.items(), key=lambda e: -e[1])[:4]
    tot = sum(w for _, w in best) or 1.0
    return {g: w / tot for g, w in best if w / tot > 1e-3}


def write_weights(o_, fn):
    for g in list(o_.vertex_groups):
        o_.vertex_groups.remove(g)
    for v in o_.data.vertices:
        for g, w in top4(fn(o_.matrix_world @ v.co)).items():
            (o_.vertex_groups.get(g) or o_.vertex_groups.new(name=g)).add([v.index], w, "REPLACE")


def finish(name, part, sharp=None, weights=idw):
    """The part as an object of the item, rigged; `weights(p)` gives each vertex's weights (default: the trousers
    under it)."""
    ml.tidy(part)
    o_, n_ = ml.make_object(name, part, COLL, MAT, tag_attr=ATTR, sharp_angle=sharp)
    write_weights(o_, weights)
    o_.parent = rig
    o_.modifiers.new("Armature", "ARMATURE").object = rig
    tris[name] = n_
    return o_


# ---- the waistband: a closed band round the uncut trousers, its top BAND_RISE over the belt's ----------------------
def centre_for(rise):
    """centre(phi) -> t along the axis from ORIGIN for a ring whose top follows belt_top + rise."""
    def c(phi):
        y = ORIGIN.y + 0.14 * math.cos(phi)
        return belt_top(y) + rise - ORIGIN.z
    return c


band_c = centre_for(BAND_RISE - BAND_W / 2)
wb = ml.limb_band(full_tree, ORIGIN, Vector((0, 0, 1)), E0, E1, band_c, BAND_W, BAND_T, BAND_GAP, n=96, rows=4,
                  arc=1, reach=0.35, tag=REG["waistband"])
# Everything at the waist moves as one stack: the waistband, the belt, its tip, keeper and loops read one weight field
# by angle round the waist (the trousers' weights under the band's centre line, smoothed round), so the layers keep their
# spacing in every pose; the buckle is rigid. Weighted per vertex from the trousers 8 mm under them, the belt, tip and
# buckle took different weights and crossed in the idle loops (first pose check, 2026-12-08).
NPHI = 96


def _phi(p):
    return math.atan2(p.x - ORIGIN.x, p.y - ORIGIN.y) % (2 * math.pi)


FIELD = []
for k in range(NPHI):
    ph = 2 * math.pi * k / NPHI
    FIELD.append(idw(ml.band_at(wb, ph, 0.0, -BAND_GAP), 6))
for _ in range(3):
    FIELD = [{g: (FIELD[k - 1].get(g, 0) + 2 * FIELD[k].get(g, 0) + FIELD[(k + 1) % NPHI].get(g, 0)) / 4
              for g in set(FIELD[k - 1]) | set(FIELD[k]) | set(FIELD[(k + 1) % NPHI])} for k in range(NPHI)]


# The belt's front (buckle, tip, keeper, first loop) is stiff leather and metal: the field is held at its front value
# over +-FLAT and blends back to the waist's own over the next BLEND_PHI, so the buckle (one set: FIELD[0]) and what it
# lies on move as one. Without it the rigid buckle crossed the belt in every idle frame (0.2-0.3 mm), the tip the belt
# in the run (pose check r2, 2026-12-08).
FLAT, BLEND_PHI = math.radians(35), math.radians(25)   # the tip runs to 54 deg since r4
_front = dict(FIELD[0])
for k in range(NPHI):
    ph = 2 * math.pi * k / NPHI
    d_ = min(ph, 2 * math.pi - ph)
    q = min(max((d_ - FLAT) / BLEND_PHI, 0.0), 1.0)
    if q < 1:
        FIELD[k] = {g: _front.get(g, 0) * (1 - q) + FIELD[k].get(g, 0) * q for g in set(_front) | set(FIELD[k])}


def field_at(p):
    x = _phi(p) / (2 * math.pi) * NPHI
    k0 = int(math.floor(x)) % NPHI
    k1, f = (k0 + 1) % NPHI, x - math.floor(x)
    return {g: FIELD[k0].get(g, 0) * (1 - f) + FIELD[k1].get(g, 0) * f for g in set(FIELD[k0]) | set(FIELD[k1])}


wbo = finish("HQM_Waistband", wb["part"], weights=field_at)
BLEND = 15 * MM                         # the trousers blend from their own weights to the field over this, below the band


# Inside the riding boots the legs are held by the shafts (pieces.json joins: trousers under boot_shell, held by
# tension): there they take the boot's weights (Larian's Leather_C, which the boots are cut from), blended back to their
# own over BOOT_BLEND above the boot top. On their own, the hem followed the shin and the shaft's back the foot, and the
# hem came 5.8 mm through the shaft in the run (boots r4 pose check).
BOOT_BLEND = 0.06                                           # [mine]
_lc_before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(ROOT / "reference/game/harlequin-bt2/examples/HUM_M_ARM_Footwear_Leather_C.glb"))
_lc = next(o for o in bpy.data.objects if o not in _lc_before and o.name == "HUM_M_ARM_Footwear_Leather_C_Mesh")
_LV = [_lc.matrix_world @ v.co for v in _lc.data.vertices]
_LW = [{_lc.vertex_groups[g.group].name: g.weight for g in v.groups} for v in _lc.data.vertices]
for _o in [o for o in bpy.data.objects if o not in _lc_before]:
    bpy.data.objects.remove(_o, do_unlink=True)
for _a in list(bpy.data.armatures):
    if _a.users == 0:
        bpy.data.armatures.remove(_a)
_LKD = KDTree(len(_LV))
for _i, _v in enumerate(_LV):
    if _v.z < 0.45:                                         # its shaft and foot, not its own strap pieces' far ends
        _LKD.insert(_v, _i)
_LKD.balance()


def boot_w(p, k=10):
    acc, tot = {}, 0.0
    for _, idx, d in _LKD.find_n(p, k):
        w_ = 1.0 / max(d, 1e-4)
        tot += w_
        for g, w in _LW[idx].items():
            acc[g] = acc.get(g, 0.0) + w * w_
    return {g: w / tot for g, w in acc.items()}


def trousers_w(p, own):
    qb = 1 - _smooth01(BOOT_TOP, BOOT_TOP + BOOT_BLEND, p.z)
    if qb > 0:
        bw = boot_w(p)
        own = {g: own.get(g, 0) * (1 - qb) + bw.get(g, 0) * qb for g in set(own) | set(bw)}
    zb = belt_top(p.y) + BAND_RISE - BAND_W
    q = min(max((p.z - (zb - BLEND)) / BLEND, 0.0), 1.0)
    if q <= 0:
        return own
    fw = field_at(p)
    return {g: own.get(g, 0) * (1 - q) + fw.get(g, 0) * q for g in set(own) | set(fw)}


_own = [{tr.vertex_groups[g.group].name: g.weight for g in v.groups} for v in tr.data.vertices]
_blended = 0
for v in tr.data.vertices:
    p = tr.matrix_world @ v.co
    w = top4(trousers_w(p, _own[v.index]))
    if p.z > belt_top(p.y) + BAND_RISE - BAND_W - BLEND:
        _blended += 1
    for g in list(tr.vertex_groups):
        g.remove([v.index])
    for g, x in w.items():
        (tr.vertex_groups.get(g) or tr.vertex_groups.new(name=g)).add([v.index], x, "REPLACE")
report["weights"] = dict(field_bins=NPHI, trousers_blended=_blended, blend_mm=BLEND / MM,
                         field_front=top4(FIELD[0]), field_back=top4(FIELD[NPHI // 2]))
# The band holds the trousers' top in: where a trousers vertex (a facet ridge of Larian's low mesh) reaches within
# 0.5 mm of the band's inner face, it is drawn in radially to that. Hidden under the band either way.
_me = wbo.data
_me.calc_loop_triangles()
_W = [wbo.matrix_world @ v.co for v in _me.vertices]
_wt = BVHTree.FromPolygons(_W, [tuple(t.vertices) for t in _me.loop_triangles], all_triangles=True)
_zlo, _zhi = min(w.z for w in _W), max(w.z for w in _W)
drawn = 0
for v in tr.data.vertices:
    p = v.co
    if not (_zlo - 1 * MM < p.z < _zhi + 1 * MM):
        continue
    rad = Vector((p.x - ORIGIN.x, p.y - ORIGIN.y, 0.0))
    r = rad.length
    d = rad / r
    o = p + d * 0.08
    inner = None
    while True:
        hit = _wt.ray_cast(o, -d, 0.2)
        if hit[0] is None:
            break
        inner = hit[0]
        o = hit[0] - d * 1e-5
    if inner is None:
        continue
    r_in = (Vector((inner.x - ORIGIN.x, inner.y - ORIGIN.y, 0.0))).length
    if r > r_in - 0.5 * MM:
        v.co = Vector((ORIGIN.x, ORIGIN.y, p.z)) + d * (r_in - 0.5 * MM)
        drawn += 1
tr.data.update()
report["trousers_drawn_in_under_band"] = drawn
report["waistband"] = dict(width_mm=BAND_W / MM, thick_mm=BAND_T / MM, min_gap_mm=round(wb["min_gap_mm"], 2))

# ---- the belt over the waistband ---------------------------------------------------------------------------------
belt_c = centre_for(-BELT_W / 2)
belt = ml.limb_band(full_tree, ORIGIN, Vector((0, 0, 1)), E0, E1, belt_c, BELT_W, BELT_T, BAND_GAP, n=96, rows=4,
                    arc=1, reach=0.35, over=wb, over_gap=0.8 * MM, tag=REG["belt"])
report["belt"] = dict(width_mm=BELT_W / MM, thick_mm=BELT_T / MM)


def belt_surface(phi, h, lift):
    """A point `lift` over the belt's outer face (lift 0 = on it), h across the belt from its centre line."""
    return ml.band_at(belt, phi, h, BELT_T + lift)


def front_radius():
    p = belt_surface(0.0, 0.0, 0.0)
    return math.hypot(p.x - ORIGIN.x, p.y - ORIGIN.y)


R_F = front_radius()


def strip(phi0, phi1, h_lo, h_hi, lift, thick, n_u=None, round_end=0.0, rows=5, hs=None, onto=None):
    """A flat strip lying on the belt from phi0 to phi1, across it from h_lo to h_hi (+h is up), its underside lift(h)
    over the belt's outer face (a number or a function of h), `thick` thick: a closed slab. round_end > 0 rounds the
    phi1 end over that length (a belt tip). Returns a Part, faces outward."""
    lift_fn = lift if callable(lift) else (lambda h, _l=lift: _l)
    n_u = n_u or max(4, int(abs(phi1 - phi0) * R_F / (3 * MM)))
    hm, hw0 = (h_lo + h_hi) / 2, (h_hi - h_lo) / 2
    top, bot = [], []
    for i in range(n_u + 1):
        t = i / n_u
        ph = phi0 + (phi1 - phi0) * t
        s_left = (1 - t) * abs(phi1 - phi0) * R_F               # distance to the phi1 end
        hw = hw0
        if round_end > 0 and s_left < round_end:
            q = 1 - s_left / round_end
            hw = hw0 * math.sqrt(max(1 - q * q, 0.04))
        trow, brow = [], []
        for k in range(len(hs) if hs is not None else rows):
            h = hs[k] if hs is not None else hm - hw + 2 * hw * k / (rows - 1)
            b_, t_ = belt_surface(ph, h, lift_fn(h)), belt_surface(ph, h, lift_fn(h) + thick)
            if onto is not None:
                b_, t_ = onto(ph, h, b_, t_, thick)
            brow.append(b_)
            trow.append(t_)
        top.append(trow)
        bot.append(brow)
    V, F = [], []
    nu, nv = len(top), (len(hs) if hs is not None else rows)
    for grid in (top, bot):
        for row in grid:
            V += row

    def idx(g, i, k):
        return g * nu * nv + i * nv + k
    for i in range(nu - 1):
        for k in range(nv - 1):
            F.append((idx(0, i, k), idx(0, i + 1, k), idx(0, i + 1, k + 1), idx(0, i, k + 1)))
            F.append((idx(1, i, k), idx(1, i, k + 1), idx(1, i + 1, k + 1), idx(1, i + 1, k)))
    for i in range(nu - 1):                                       # the two long sides
        F.append((idx(0, i, 0), idx(1, i, 0), idx(1, i + 1, 0), idx(0, i + 1, 0)))
        F.append((idx(0, i, nv - 1), idx(0, i + 1, nv - 1), idx(1, i + 1, nv - 1), idx(1, i, nv - 1)))
    for i, flip in ((0, False), (nu - 1, True)):                  # the two ends
        for k in range(nv - 1):
            f = (idx(0, i, k), idx(0, i, k + 1), idx(1, i, k + 1), idx(1, i, k))
            F.append(tuple(reversed(f)) if flip else f)
    part = ml.Part()
    part.add(V, F)
    return ml.outward(part)


def as_part(chunks):
    """(part, tag) chunks -> one Part, each chunk turned outward on its own (a sum of closed pieces' volumes can hide
    one wound inward)."""
    out = ml.Part()
    for p_, tag in chunks:
        ml.outward(p_)
        out.add(p_.verts, p_.faces, [tag] * len(p_.faces))
    return out


# the tip: from under the buckle toward his left, over the belt; the keeper round it
# it starts under the middle of the buckle's near bar (his right), so the frame rests on it all round and its cut end hides
phi_tip0 = -(BUCKLE_LEN / 2 - BUCKLE_BAR / 2) / R_F
phi_tip1 = (BUCKLE_LEN / 2 + TIP_LEN) / R_F
TIP_LIFT = 0.3 * MM
tip = strip(phi_tip0, phi_tip1, -(BELT_W / 2 - 0.5 * MM), BELT_W / 2 - 0.5 * MM, TIP_LIFT, BELT_T, round_end=14 * MM)
# The loops and the keeper: sewn to (or wrapped down to) the waistband past the belt's edges, arching over the belt
# (and the tip, where it runs under them) between. The waistband spans belt top +2 to -38 mm, the belt 0 to -35. Lifts
# are over the belt's outer face; the waistband's face is BELT_T + over_gap under it.
BASE = -BELT_T - 0.8 * MM + 0.15 * MM                     # on the waistband, 0.15 mm over it
TIP_TOP = TIP_LIFT + BELT_T
# the waistband reaches 19.5 mm over the belt's centre line and 20.5 under it: the loops end 0.5 mm inside both edges
LOOP_TOP, LOOP_BOT = 19.0 * MM, 20.0 * MM


def wrap(arch, top, bot, ramp):
    """(lift(h), hs): a strip arching `arch` over the belt's outer face across it, then down onto the waistband over
    `ramp` past each edge, ending `top` above the belt's centre line and `bot` below it."""
    e0 = BELT_W / 2 + 0.5 * MM

    def lift(h):
        e = abs(h) - e0
        return arch if e <= 0 else arch + (BASE - arch) * min(e / ramp, 1.0)
    across = list(np.linspace(-e0, e0, 7))
    up = [e0 + ramp * q for q in (0.25, 0.5, 0.75, 1.0)]
    hs = [-bot] + [-u for u in reversed(up) if u < bot] + across + [u for u in up if u < top] + [top]
    return lift, sorted(set(round(h, 6) for h in hs))


WB_TREE = BVHTree.FromPolygons([Vector(v) for v in wb["part"].verts], [tuple(f) for f in wb["part"].faces])
E_EDGE, E_RAMP = BELT_W / 2 + 0.5 * MM, 1.5 * MM


def onto_band(ph, h, b_, t_, thick):
    """Past the belt's edges a loop's (or keeper's) underside goes down onto the waistband's face, 0.15 mm off it,
    over E_RAMP: its ends are stitched there. Read off the band itself (a lift guessed from the belt left the back loop's
    ends 3.5-6.8 mm off the band: garment reviewer, r3)."""
    e = abs(h) - E_EDGE
    if e <= 0:
        return b_, t_
    rad = Vector((b_.x - ORIGIN.x, b_.y - ORIGIN.y, 0.0)).normalized()
    hit = WB_TREE.ray_cast(b_ + rad * 0.02, -rad, 0.04)          # radially: keeps the rows in order (nearest folded them)
    if hit[0] is None:
        q_, n_, _, _ = WB_TREE.find_nearest(b_)
    else:
        q_, n_ = hit[0], hit[1]
    if n_.dot(rad) < 0:
        n_ = -n_
    on = q_ + rad * 0.15 * MM
    w = min(e / E_RAMP, 1.0)
    nb = b_.lerp(on, w)
    return nb, nb + (t_ - b_).normalized() * thick


loops = []
for ph in LOOP_PHIS:
    half = LOOP_W / 2 / R_F
    over_tip = phi_tip0 < ph - half < phi_tip1 or phi_tip0 < ph + half < phi_tip1
    arch = TIP_TOP + 0.4 * MM if over_tip else 0.7 * MM      # 0.3 mm: the loops at -38 deg crossed the belt in the run
    lift, hs = wrap(arch, LOOP_TOP, LOOP_BOT, 1.5 * MM)
    loops.append((strip(ph - half, ph + half, 0, 0, lift, LOOP_T, n_u=3, hs=hs, onto=onto_band), REG["loop"]))
    report.setdefault("loops_over_tip", []).append(bool(over_tip))
k_phi0 = (KEEPER_AT - KEEPER_W / 2) / R_F
k_phi1 = (KEEPER_AT + KEEPER_W / 2) / R_F
k_lift, k_hs = wrap(TIP_TOP + 0.4 * MM, LOOP_TOP, LOOP_BOT, 1.5 * MM)
keeper = strip(k_phi0, k_phi1, 0, 0, k_lift, 1.6 * MM, n_u=4, hs=k_hs, onto=onto_band)
belt_part = as_part([(belt["part"], REG["belt"]), (tip, REG["tip"]), (keeper, REG["keeper"])] + loops)
finish("HQM_Belt", belt_part, weights=field_at)
report["belt"].update(tip_mm=TIP_LEN / MM, loops=len(LOOP_PHIS), keeper_at_mm=KEEPER_AT / MM, front_radius_m=round(R_F, 4))

# ---- the buckle: a frame over the tip at the front, a prong across it ---------------------------------------------
HV = (BUCKLE_IN + 2 * BUCKLE_BAR) / 2                       # across the belt
HU = BUCKLE_LEN / 2                                         # along the belt
FRAME_BACK = TIP_LIFT + BELT_T + 0.3 * MM                   # its back face just over the tip


def place(u, w, b):
    return belt_surface(u / R_F, w, b)


fV, fF = ml.buckle_frame(place, HU, HV, BUCKLE_BAR, BUCKLE_DEPTH, corner=6 * MM, chamfer=0.8 * MM, back=FRAME_BACK)
# the prong: hinged on the bar on his left (u > 0), where the belt's fixed end folds round; it lies over the tip
# and points to his right, toward the incoming strap, rising to rest on the right bar
PR = 1.2 * MM
u0, u_up, u1 = HU - BUCKLE_BAR - 0.9 * MM, -HU + BUCKLE_BAR + 1.0 * MM, -HU + BUCKLE_BAR / 2
P_DIR = 1.0 if u1 > u0 else -1.0
d0, d1 = TIP_TOP + 0.4 * MM + PR, FRAME_BACK + BUCKLE_DEPTH + 0.2 * MM + PR
us = np.linspace(u0, u1, 13)


def prong_d(u):
    q = min(max((u - u0) / (u_up - u0), 0.0), 1.0)
    return d0 + (d1 - d0) * q * q * (3 - 2 * q)


sts = []
for u in us:
    c = place(u, 0.0, prong_d(u))
    out_ = (place(u, 0.0, prong_d(u) + 1 * MM) - c).normalized()
    along = (place(u + 0.5 * MM * P_DIR, 0.0, prong_d(u + 0.5 * MM * P_DIR)) - place(u - 0.5 * MM * P_DIR, 0.0, prong_d(u - 0.5 * MM * P_DIR))).normalized()
    sts.append(dict(c=c, out=out_, side=along.cross(out_).normalized(), along=along))
pV, pF = ml.tube(sts, PR, 8)
fP, pP = ml.Part(), ml.Part()
fP.add(fV, fF)
pP.add(pV, pF)
buckle_part = as_part([(fP, REG["frame"]), (pP, REG["prong"])])
_bw = top4(FIELD[0])
finish("HQM_Buckle", buckle_part, sharp=50, weights=lambda p: _bw)        # rigid: one set, the field at the front
report["buckle"] = dict(inside_across_mm=BUCKLE_IN / MM, outside_across_mm=2 * HV / MM, along_mm=BUCKLE_LEN / MM,
                        bar_mm=BUCKLE_BAR / MM, depth_mm=BUCKLE_DEPTH / MM)
report["triangles"] = tris
# crossings on the exporter's triangles, each piece and each pair (the stage 3 gate: all zero at rest)
names = ["HQM_Trousers", "HQM_Waistband", "HQM_Belt", "HQM_Buckle"]
meshes = {n: ml.world_mesh(bpy.data.objects[n], True) for n in names}
own, pairs = ml.crossings(meshes)
report["crossings"] = dict(own=own, pairs={f"{a}|{b}": v for (a, b), v in pairs.items()})
body = bpy.data.objects["HUM_M_NKD_Body_A_Mesh"]
bV, bF = ml.world_mesh(body, True)
btree = BVHTree.FromPolygons(bV, bF, all_triangles=True)
report["clearance_to_body_mm"] = {n: round(ml.clearance(meshes[n][0], btree)[0], 2) for n in names}
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(report, indent=1), encoding="utf-8")
print("OUT", json.dumps(report))
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
