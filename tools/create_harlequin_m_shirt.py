"""Harlequin Outfit, Body Type 2 (HUM_M): the shirt and the waistcoat. Stage 3.

NOTE (2026-12-09): the workbench's HQM_Waistcoat, HQM_Buttons and HQM_Cravat now come from the Marvelous Designer route
(tools/import_harlequin_m_md_waistcoat.py, then tools/fit_harlequin_m_cravat_motion.py; result r6). Rerunning this script
with --save would overwrite them with the older hand-built waistcoat and buttons.

The plan: projects/harlequin/reference/bt2/pack/pieces.json (v6) and objects.md, agreed with the user 2026-12-08; the
user, 2026-12-08: "go ahead with the shirt, cravat and waistcoat". The cravat is its own script.

Example first (the user's rule): the shirt is Larian's HUM_M_CLT_Shirt_B, a buttoned shirt with a fall collar and a
turned cuff on a long sleeve (projects/harlequin/review/bt2/examples-shirt-waistcoat.png). The cravat
(tools/create_harlequin_m_cravat.py, collection HQM_Neck) is wrapped round this shirt's collar: rerun it after this one.
Its sleeves and cuffs stay as they are, with their weights. What is ours:
- its collar: Shirt_B's open spread collar is replaced by a standing collar (HQM_Collar), a band T_C thick sewn to the
  neckline, as a cravat is wrapped round (the user, 2026-12-08: "just do whatever you feel is easier");
- its torso laid in under the waistcoat on the tape line plus SHIRT_EASE (Larian's hangs 6-30 mm off the chest and
  waist, cut for wearing loose);
- tucked into the trousers: under their top it lies between the body and the trousers' facing, and its tail is cut
  TUCK under the belt line (Larian's hangs to 97 cm over the trousers).

The game has no Body Type 2 waistcoat with a V neck and a pointed hem (the nearest, MiddleClass_Body_A_0's, is buttoned to
the chest and cut in one with its coat), so the waistcoat is built here as its own object: a fitted panel round the
torso from the hem up over the shoulders, open down the front, each row a ray section round the torso's axis taken off
what is under it (the fitted shirt, and at the hem the waistband, belt and buckle), smoothed on or over it (so it spans
the hollows and hangs over the belt's edge), WC_GAP over it, WC_T thick with a rounded (piped) lip on every edge. The
fronts: a V from each side-neck point down to the centre front at the V point, then straight down; his left front laps
LAP past the centre over his right, lying on it. Armholes and back neck are flat cuts. The hem: pointed fronts, a
straight back. Five domed buttons on his right front, two welts. The darts and the buttonholes are painted.

Objects (collection HQM_Top, material HQM_Suit, face attribute HQM_Region): HQM_Shirt (Larian's mesh, 20), HQM_Collar (21),
HQM_Waistcoat (30 panel, 31 welt), HQM_Buttons (32).

  blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/create_harlequin_m_shirt.py -- [--save]
Numbers marked [mine] are my choices; [pack] come from pieces.json; [measured] from the meshes.
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
MM = ml.MM
SRC = ROOT / "reference/game/harlequin-bt2/examples/HUM_M_CLT_Shirt_B.glb"
SRC_MESH = "HUM_M_CLT_Shirt_B_Mesh"
REPORT = ROOT / "projects/harlequin/review/bt2/stage3-shirt.json"
COLL, MAT, ATTR = "HQM_Top", "HQM_Suit", "HQM_Region"
REG = dict(shirt=20, panel=30, welt=31, button=32, collar=21)

# the belt line, as the trousers script has it [pack]: the belt's top 114.4 cm in front (y +0.13), 118.3 at the back
Y_F, Y_B, Z_F, Z_B = 0.13, -0.11, 1.144, 1.183
SLOPE = (Z_F - Z_B) / (Y_F - Y_B)
TROUSERS_TOP = -6 * MM            # the trousers' cut edge under the belt's top (band rise 2 - cut under 8) [trousers]


def belt_top(y):
    return Z_B + SLOPE * (y - Y_B)


SHIRT_EASE = 3.0 * MM             # the shirt over the tape line, under the waistcoat [mine]
TUCK = 85 * MM                    # the shirt's tail under the belt line [mine]
BLOUSE = 70 * MM                  # the shirt eases out of the trousers over this height [mine]
WC_GAP, WC_T = 1.2 * MM, 2.0 * MM  # the waistcoat over the shirt [mine]; two layers, 2 mm [pack]
LAP = 18 * MM                     # his left front past the centre: a 16 mm button and 10 mm beyond it [pack 16 mm; mine]
Z_V = 1.423                       # the V point [pack]
SNP_X = 0.105                     # the side-neck point, half across [mine, from the body's neck]
Z_SNP = 1.615                     # the V line's top, at the side-neck point [mine]
Z_TOP = 1.665                     # the panel's top row, over the shoulder's crest; the neckline is cut [mine]
NECK_R, NECK_Z = 0.110, 1.605     # the neckline at the sides: a circle round the neck, above NECK_Z [mine]
SHIRT_ALLOW = 1.5 * MM            # room for the shirt under the waistcoat, over its fitted field [mine]
Z_BACKNECK = 1.612                # the back neckline under the shirt's collar [mine]
BACK_U_X, BACK_U_Z = 0.110, 0.06  # the back neck's U: half across, and its height over Z_BACKNECK to where it is widest [mine]
ARMHOLE_DROP = 70 * MM            # the armhole's bottom under the armpit [mine]: under the shirt's underarm, which hangs 2.5-3 cm under it
ARMHOLE_TOP_X = 0.150             # where the armhole meets the shoulder seam, half across [mine]
# the hem round the waist [pack: points 110.7, back 118.7]: (angle from the front in degrees, height)
HEM = [(0.0, 1.130), (28.0, 1.107), (90.0, 1.168), (180.0, 1.175)]   # back at 117.5, 9 mm over the belt's top [mine]
BUTTONS = 5                       # [pack]
BUTTON_D, BUTTON_H = 16 * MM, 4.0 * MM
Z_BUTTON0, Z_BUTTON1 = 1.192, 1.398   # [pack 119.2-139.8]
WELT_Z, WELT_L, WELT_W, WELT_T = 1.235, 75 * MM, 11 * MM, 1.5 * MM   # [pack: 123.5, 75 mm]; 11 x 1.5 mm [mine]
WELT_X = 0.085                    # the welt's centre, half across [mine]
NCOL, NROW = 96, 60
Z_GRID_LO = 1.095                 # the grid's lowest row, under the points; the hem is cut on it
OVER_BELT = 1.5 * MM              # extra room over the waistband, belt and buckle [mine]
ARM_A, ARM_X_TOP, ARM_X_BOT = 0.115, 0.150, 0.120   # the armhole: half its depth front to back; how far out it starts
# at the shoulder seam and at its bottom, half across [mine]

report = {}
sc = bpy.context.scene
rig = next(o for o in sc.objects if o.type == "ARMATURE")
body = bpy.data.objects["HUM_M_NKD_Body_A_Mesh"]
coll = bpy.data.collections.get(COLL) or bpy.data.collections.new(COLL)
if coll.name not in sc.collection.children:
    sc.collection.children.link(coll)
mat = bpy.data.materials.get(MAT) or bpy.data.materials.new(MAT)
for o in list(coll.objects):
    bpy.data.objects.remove(o, do_unlink=True)

ARM_KEYS = ("Shoulder", "Elbow", "Wrist", "Finger", "Scapula_never")


def arm_weight(obj):
    gi = {g.index: g.name for g in obj.vertex_groups}
    w = np.zeros(len(obj.data.vertices))
    for v in obj.data.vertices:
        for g in v.groups:
            if any(k in gi[g.group] for k in ARM_KEYS):
                w[v.index] += g.weight
    return w


def world(obj):
    M = obj.matrix_world
    return [M @ v.co for v in obj.data.vertices]


def tri_tree(V, polys, keep=None):
    F = [tuple(p) for i, p in enumerate(polys) if keep is None or keep[i]]
    return BVHTree.FromPolygons(V, F)


# ---- the body's torso, its axis and its tape line --------------------------------------------------------------
bV = world(body)
bP = [tuple(p.vertices) for p in body.data.polygons]
b_arm = arm_weight(body)
b_torso_face = [max(b_arm[i] for i in p) < 0.5 for p in bP]
body_torso = tri_tree(bV, bP, b_torso_face)
body_all = tri_tree(bV, bP)
BP = np.array([tuple(v) for v in bV])
torso_pts = BP[b_arm < 0.5]
# the armpit: the lowest point of the body that moves with an arm, near the torso [measured]
arm_pts = BP[(b_arm > 0.5) & (np.abs(BP[:, 0]) < 0.22) & (BP[:, 2] > 1.2)]
Z_ARMPIT = float(arm_pts[:, 2].min())
report["armpit_z"] = round(Z_ARMPIT, 4)

ZG = np.arange(1.00, 1.700, 0.004)
NPHI = 128
PHIS = np.arange(NPHI) * 2 * math.pi / NPHI


def pdir(phi):
    return Vector((math.sin(phi), math.cos(phi), 0.0))


cx, cy = [], []
for z in ZG:
    s = torso_pts[np.abs(torso_pts[:, 2] - z) < 0.01]
    if len(s) < 10:
        cx.append(np.nan)
        cy.append(np.nan)
        continue
    H = np.array(ml.hull2d(s[:, :2]))
    cx.append(0.0)
    cy.append((H[:, 1].min() + H[:, 1].max()) / 2)
cy = np.array(cy)
good = ~np.isnan(cy)
cy = np.interp(np.arange(len(ZG)), np.flatnonzero(good), cy[good])
# smoothed over about 4 cm (sigma): over 1.5 cm it still wobbled 8 mm front to back between the shoulder blades and the
# small of the back, and a waistcoat laid at smooth radii round it rippled across the back by as much
for _ in range(150):
    cy[1:-1] = (cy[:-2] + cy[1:-1] + cy[2:]) / 3


def axis_at(z):
    return Vector((0.0, float(np.interp(z, ZG, cy)), z))


def outer_hit(trees, o, d, reach=0.5, facing=True):
    """The outermost surface along the ray from o in direction d: cast from outside inward. Radius from o, or nan."""
    best = np.nan
    for t in trees:
        start = o + d * reach
        hit = t.ray_cast(start, -d, reach)
        while hit[0] is not None and facing and hit[1].dot(d) < 0:   # a face seen from inside: through an opening
            start = hit[0] - d * 1e-5
            hit = t.ray_cast(start, -d, (start - o).dot(d))
        if hit[0] is not None:
            r = (hit[0] - o).dot(d)
            best = r if np.isnan(best) else max(best, r)
    return best


def capped_hit(t, o, d, cap):
    """The outermost surface within `cap` of o along d (a sleeve further out is not under the waistcoat)."""
    start = o + d * cap
    hit = t.ray_cast(start, -d, cap)
    while hit[0] is not None and hit[1].dot(d) < 0:
        start = hit[0] - d * 1e-5
        hit = t.ray_cast(start, -d, (start - o).dot(d))
    return (hit[0] - o).dot(d) if hit[0] is not None else np.nan


def inner_hit(t, o, d, reach=0.5):
    hit = t.ray_cast(o, d, reach)
    return (hit[0] - o).dot(d) if hit[0] is not None else np.nan


def field(trees, facing=True):
    F = np.full((NPHI, len(ZG)), np.nan)
    for j, z in enumerate(ZG):
        o = axis_at(z)
        for i, ph in enumerate(PHIS):
            F[i, j] = outer_hit(trees, o, pdir(ph), facing=facing)
    return F


def fill(F):
    """fill_periodic round each ring; a ring with no hit at all takes its nearest ring's values."""
    good_cols = [j for j in range(F.shape[1]) if (~np.isnan(F[:, j])).sum() >= 2]
    for j in range(F.shape[1]):
        if j not in good_cols:
            F[:, j] = F[:, min(good_cols, key=lambda g: abs(g - j))]
    return ml.fill_periodic(F)


def sample(F, phi, z):
    """Bilinear, periodic in phi."""
    u = (phi % (2 * math.pi)) / (2 * math.pi) * NPHI
    i0 = int(math.floor(u)) % NPHI
    i1, fu = (i0 + 1) % NPHI, u - math.floor(u)
    v = (z - ZG[0]) / (ZG[1] - ZG[0])
    j0 = int(min(max(math.floor(v), 0), len(ZG) - 2))
    fv = min(max(v - j0, 0.0), 1.0)
    return ((F[i0, j0] * (1 - fu) + F[i1, j0] * fu) * (1 - fv) + (F[i0, j0 + 1] * (1 - fu) + F[i1, j0 + 1] * fu) * fv)


def polar(p):
    a = axis_at(p.z)
    return math.atan2(p.x - a.x, p.y - a.y), math.hypot(p.x - a.x, p.y - a.y)


RB = field([body_torso])                               # the body's torso, outermost
RB = fill(RB)
TAPE = np.zeros_like(RB)
ang = math.pi / 2 - PHIS                               # hull_radii's angle: x = r cos a, y = r sin a
for j in range(len(ZG)):
    TAPE[:, j] = ml.hull_radii(RB[:, j], ang)

# ---- Larian's shirt -------------------------------------------------------------------------------------------------
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(SRC))
new = [o for o in bpy.data.objects if o not in before]
sh = next(o for o in new if o.name == SRC_MESH)
for o in new:
    if o is not sh:
        bpy.data.objects.remove(o, do_unlink=True)
for a in list(bpy.data.armatures):
    if a.users == 0:
        bpy.data.armatures.remove(a)
missing = [g.name for g in sh.vertex_groups if g.name not in rig.data.bones]
assert not missing, missing
for c in list(sh.users_collection):
    c.objects.unlink(sh)
coll.objects.link(sh)
sh.name = sh.data.name = "HQM_Shirt"
me = sh.data
# bake the import transform into the vertices, so the object's frame is the world's
M = sh.matrix_world.copy()
me.transform(M)
sh.matrix_world.identity()
sh.parent = None
# Shirt_B's open spread collar (two loose layers, its fall over the shoulders and its points down a V) comes off: the
# cravat is wrapped round the collar (source; pieces.json), and under that collar it had no room (stage 3, 2026-12-08).
# A standing collar is built in its place (HQM_Collar, below). The 40-vertex facing inside the neck stays.
_comp, _nc = ml.loose_parts(me)
_size, _low = [0] * _nc, [9.0] * _nc
for v in me.vertices:
    _size[_comp[v.index]] += 1
    _low[_comp[v.index]] = min(_low[_comp[v.index]], v.co.z)
_drop = {c for c in range(_nc) if _low[c] > 1.50 and _size[c] > 100}
bm = bmesh.new()
bm.from_mesh(me)
bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[v for v in bm.verts if _comp[v.index] in _drop], context="VERTS")
bm.to_mesh(me)
bm.free()
me.update()
report["shirt_b_collar_removed"] = sorted(_size[c] for c in _drop)
me.calc_loop_triangles()
report["shirt_b_own_crossings"] = ml.crossings({"b": ([v.co.copy() for v in me.vertices],
                                                     [tuple(t.vertices) for t in me.loop_triangles])})[0]["b"]
# the tuck zone, subdivided once: a Larian face 3.5 cm tall cannot bend at the trousers' turned top edge
bm = bmesh.new()
bm.from_mesh(me)
tz = [e for e in bm.edges if all(1.0 < v.co.z < 1.24 for v in e.verts)]
bmesh.ops.subdivide_edges(bm, edges=tz, cuts=1, use_grid_fill=True)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
bm.to_mesh(me)
bm.free()
me.update()
assert all(v.groups for v in me.vertices)
s_arm = arm_weight(sh)
sV = [v.co.copy() for v in me.vertices]
sP = [tuple(p.vertices) for p in me.polygons]
gi = {g.index: g.name for g in sh.vertex_groups}
s_neck = np.zeros(len(sV))
for v in me.vertices:
    for g in v.groups:
        if gi[g.group] == "Neck_M":
            s_neck[v.index] += g.weight
s_torso_face = [max(s_arm[i] for i in p) < 0.5 for p in sP]
shirt_tree0 = tri_tree(sV, sP, s_torso_face)
RS = fill(field([shirt_tree0]))            # the shirt's own torso, outermost
report["shirt_off_tape_mm_before"] = dict(
    median=round(float(np.nanmedian((RS - TAPE)[:, (ZG > 1.1) & (ZG < Z_ARMPIT)])) / MM, 1))

def close_z(F, zs, rc=0.50):
    """Morphological closing of each column along z with a parabola of radius rc: cloth pulled taut from the shoulders
    to the hem spans valleys narrower than a few cm (the abdominals, 2-3 mm deep) and keeps the broad shape (the waist,
    25 cm long). F[..., k] at heights zs[k]."""
    a = 1 / (2 * rc)
    D = (zs[:, None] - zs[None, :]) ** 2 * a
    out = np.empty_like(F)
    for i in range(F.shape[0]):
        f = F[i]
        e = (f[None, :] - D).max(1)
        out[i] = (e[None, :] + D).min(1)
    out = np.maximum(out, F)
    # only on the torso: over the shoulders the section falls away at the end of the range, and closing would fill it
    w = 1 - np.array([ml.smoothstep(Z_ARMPIT, Z_ARMPIT + 0.06, z) for z in zs])
    return F + (out - F) * w[None, :]


# the target: the tape line + SHIRT_EASE, bridged along z, smoothed on or over it
FT = ml.fit_above(close_z(TAPE + SHIRT_EASE, ZG), passes=8)
# the trousers: their innermost face (the facing) under the belt line, from the axis outward
tr = bpy.data.objects["HQM_Trousers"]
dg = bpy.context.evaluated_depsgraph_get()
trV, trF = ml.world_mesh(tr, True)
tr_tree = BVHTree.FromPolygons(trV, trF, all_triangles=True)
wbV, wbF = ml.world_mesh(bpy.data.objects["HQM_Waistband"], True)
wb_tree = BVHTree.FromPolygons(wbV, wbF, all_triangles=True)
RTI = np.full_like(RB, np.nan)
for j, z in enumerate(ZG):
    if z > 1.20:
        break
    o = axis_at(z)
    for i, ph in enumerate(PHIS):
        RTI[i, j] = inner_hit(tr_tree, o, pdir(ph))


# the trousers' top edge round the waist, read off their mesh (the belt line through a guessed radius was 1 cm low at
# the back of the hips): the highest trousers vertex in each of 128 bins round the axis, smoothed round
_tt = np.full(NPHI, -1.0)
for v_ in trV:
    if v_.z < 1.05:
        continue
    ph_, _ = polar(v_)
    b_ = int(round((ph_ % (2 * math.pi)) / (2 * math.pi) * NPHI)) % NPHI
    _tt[b_] = max(_tt[b_], v_.z)
_g = _tt > 0
_tt = np.interp(np.arange(NPHI), np.flatnonzero(_g), _tt[_g], period=NPHI)
TT = np.maximum(np.maximum(np.roll(_tt, 1), _tt), np.roll(_tt, -1))   # the highest of three bins: a mean ran 1.4 cm low
report["trousers_top_cm"] = dict(front=round(float(TT[0]) * 100, 1), side=round(float(TT[NPHI // 4]) * 100, 1),
                                 back=round(float(TT[NPHI // 2]) * 100, 1))


def tuck_top(phi, z_axis_y):
    u = (phi % (2 * math.pi)) / (2 * math.pi) * NPHI
    i0 = int(u) % NPHI
    return float(TT[i0] * (1 - (u - int(u))) + TT[(i0 + 1) % NPHI] * (u - int(u)))


DELTA = ml.smooth2d(FT - RS, 2, 2)
moved = 0
tucked_clamped = 0
for k, v in enumerate(me.vertices):
    p = v.co
    w = (1 - min(s_arm[k] * 1.6, 1.0)) * (1 - ml.smoothstep(Z_ARMPIT - 0.03, Z_ARMPIT + 0.06, p.z)) * (1 - s_neck[k])
    if w <= 0 or p.z < ZG[0] or p.z > ZG[-1]:
        continue
    ph, r = polar(p)
    a = axis_at(p.z)
    r_new = r + sample(DELTA, ph, p.z) * w
    tt = tuck_top(ph, a.y)
    if p.z < tt + BLOUSE:
        # inside the trousers' facing until clear of their turned top edge, and inside the band: above each, its inner
        # radius at its top (a shirt face 2 cm tall otherwise clips the facing's fold on its way out)
        # (from this vertex's own axis point, lowered: the axis leans, and radii from two points of it do not compare)
        a1 = Vector((a.x, a.y, min(p.z, tt - 2 * MM)))
        a2 = Vector((a.x, a.y, min(p.z, tt + 6 * MM)))
        # the facing hangs 12 mm inside the top edge, 2-4 mm in from the wall, which slopes in toward the top; under
        # its lower edge the inner face steps back out to the wall. The shirt keeps to the facing's radius under it
        # too, widening 0.5 mm per mm below, so it does not step out round the facing's lower edge.
        rf = inner_hit(tr_tree, Vector((a.x, a.y, tt - 6 * MM)), pdir(ph))
        z_fb = tt - 15 * MM
        # and at its own height and up to 2 cm above it (a face reaches up past the vertex; the wall slopes in)
        own = [inner_hit(t_, Vector((a.x, a.y, p.z + k * 5 * MM)), pdir(ph)) for t_ in (tr_tree, wb_tree)
               for k in range(5)]
        rti = np.nanmin([inner_hit(tr_tree, a1, pdir(ph)), rf + max(0.0, z_fb - p.z) * 0.5,
                         inner_hit(wb_tree, a2, pdir(ph))] + own)
        rb = sample(RB, ph, p.z)
        if not np.isnan(rti):
            lim = rti - 1.2 * MM   # where the trousers lie on the skin the tail goes into the body: hidden either way
            q = ml.smoothstep(tt + BLOUSE, tt + 35 * MM, p.z)   # 1 inside the trousers and the band, 0 above
            depth = max(sample(RS, ph, p.z) - r, 0.0)       # how far under the shirt's outermost layer (the placket)
            r_t = min(r_new, lim - depth)
            r_new = r_new + (r_t - r_new) * q
            tucked_clamped += q > 0.99
    d = pdir(ph)
    v.co = Vector((a.x + d.x * r_new, a.y + d.y * r_new, p.z))
    moved += 1
report["shirt_moved"] = moved


report["shirt_tucked"] = int(tucked_clamped)

# the tail: cut on a plane under the belt line and parallel to it
bm = bmesh.new()
bm.from_mesh(me)
n_plane = Vector((0.0, -SLOPE, 1.0)).normalized()
co_plane = Vector((0.0, Y_B, Z_B - TUCK))
res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co_plane, plane_no=n_plane,
                             clear_inner=True)
bm.to_mesh(me)
bm.free()
me.update()
sh.parent = rig
for m_ in list(sh.modifiers):
    sh.modifiers.remove(m_)
sh.modifiers.new("Armature", "ARMATURE").object = rig
sh.data.materials.clear()
sh.data.materials.append(mat)
attr = me.attributes.get(ATTR) or me.attributes.new(ATTR, "INT", "FACE")
for i in range(len(me.polygons)):
    attr.data[i].value = REG["shirt"]
me.calc_loop_triangles()
tris = {"HQM_Shirt": len(me.loop_triangles)}

# ---- the waistcoat ----------------------------------------------------------------------------------------------------
sV2 = [v.co.copy() for v in me.vertices]
sP2 = [tuple(p.vertices) for p in me.polygons]
s_arm2 = arm_weight(sh)
s_neck2 = np.zeros(len(sV2))
gi2 = {g.index: g.name for g in sh.vertex_groups}
for v in me.vertices:
    for g in v.groups:
        if gi2[g.group] == "Neck_M":
            s_neck2[v.index] += g.weight
# the torso without the sleeves or the collar (the waistcoat stops at the side of the neck)
shirt_torso2 = tri_tree(sV2, sP2, [max(s_arm2[i] for i in p) < 0.5 and max(s_neck2[i] for i in p) < 0.5 for p in sP2])
# the shirt without its sleeves: under the arm the sleeve's inner side is within 3 cm of the body's side, and a floor
# read off it held the waistcoat's side 2-3 cm off the shirt, its armhole's bottom through the sleeve's underarm
shirt_nocollar = tri_tree(sV2, sP2, [max(s_neck2[i] for i in p) < 0.5 and max(s_arm2[i] for i in p) < 0.5 for p in sP2])
shirt_nosleeve = tri_tree(sV2, sP2, [max(s_arm2[i] for i in p) < 0.5 for p in sP2])
under, over_belt = [shirt_torso2], []
for n in ("HQM_Trousers", "HQM_Waistband", "HQM_Belt", "HQM_Buckle"):
    V_, F_ = ml.world_mesh(bpy.data.objects[n], True)
    (under if n == "HQM_Trousers" else over_belt).append(BVHTree.FromPolygons(V_, F_, all_triangles=True))


def hem_z(phi):
    a = abs(math.degrees(((phi + math.pi) % (2 * math.pi)) - math.pi))
    xs, ys = zip(*HEM)
    return float(np.interp(a, xs, ys))


def edge_x(z, side):
    """The front edge, x of his left front (side +1) or his right (side -1): the V line from the side-neck point to the
    centre at Z_V, then straight down, LAP past the centre for the left front (over), LAP short of it for the right
    (under)."""
    x = SNP_X * (z - Z_V) / (Z_SNP - Z_V)            # 0 at the V point, SNP_X at the side-neck point
    return max(x, -LAP) if side > 0 else -max(x, -LAP)


def phi_of_x(x, z, front=True):
    """The angle at which the ring at height z reaches x, on the front."""
    lo, hi = -math.pi / 2, math.pi / 2
    o = axis_at(z)
    for _ in range(40):
        mid = (lo + hi) / 2
        r = sample(FT, mid, z)
        if o.x + r * math.sin(mid) < x:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


# columns: from his right front's edge (just past the centre on his left) round through his right side, the back, his
# left side, to his left front's edge (LAP past the centre on his right): 2 pi + a little
def col_phis(z):
    p_r = phi_of_x(edge_x(z, -1), z)                  # right front's edge, x > 0 below the V
    p_l = phi_of_x(edge_x(z, +1), z)                  # left front's edge, x < 0 below the V
    start = p_r
    end = p_l - 2 * math.pi                            # going the negative way round
    return np.linspace(start, end, NCOL)


# rows: v from the hem to Z_TOP, per column (the hem differs round the waist); the columns' angles from the row's z
V0 = np.linspace(0, 1, NROW)
R = np.zeros((NROW, NCOL))
Zs = np.zeros((NROW, NCOL))
Ph = np.zeros((NROW, NCOL))
for i in range(NROW):
    # rows bunch toward the top, where the shoulder slopes (a ring a few mm higher moves far in)
    Zs[i, :] = Z_GRID_LO + (Z_TOP - Z_GRID_LO) * (1 - (1 - V0[i]) ** 1.5)
for i in range(NROW):
    for j in range(NCOL):
        Ph[i, j] = col_phis(Zs[i, j])[j]
# cuts, each a field cut along its zero line (ml.cut_by_field): the pointed hem; the armholes, an oval tube through
# each shoulder along x (its bottom ARMHOLE_DROP under the armpit), outward of a line ARM_X_BOT..ARM_X_TOP across; the
# back neck, a curve rising from Z_BACKNECK at the centre to the side-neck point
_nk = torso_pts[np.abs(torso_pts[:, 2] - 1.66) < 0.01]
NECK_Y = float((_nk[:, 1].min() + _nk[:, 1].max()) / 2)
report["neck_y"] = round(NECK_Y, 4)
Y_ARM = float(np.mean(arm_pts[arm_pts[:, 2] < Z_ARMPIT + 0.03][:, 1]))   # the arm's own middle
Z_ARM_LO = Z_ARMPIT - ARMHOLE_DROP
ARM_B = 0.14
Z_ARM_C = Z_ARM_LO + ARM_B
report["armhole"] = dict(y=round(Y_ARM, 4), bottom_z=round(Z_ARM_LO, 4), depth_half_mm=ARM_A / MM)


def f_hem(p):
    ph, _ = polar(p)
    return hem_z(ph) - p.z


def f_arm(p):
    # a U, not an oval: rounder at the bottom (z to the 4th), so its edges clear the shirt where it turns out to
    # the sleeve (an oval's bottom reached 0.5-1.5 cm into the armpit hollow and crossed the shirt there)
    e = 1 - ((p.y - Y_ARM) / ARM_A) ** 2 - ((p.z - Z_ARM_C) / ARM_B) ** 4
    x_in = ARM_X_BOT + (ARM_X_TOP - ARM_X_BOT) * ml.smoothstep(Z_ARM_LO, Z_TOP, p.z)
    # a smooth min: the armhole's top meets the shoulder strap in a curve, not a corner (garment review top-r2)
    a_, b_, k_ = e * 0.05, abs(p.x) - x_in, 0.006
    m_ = min(a_, b_)
    return m_ - k_ * math.log(math.exp(-(a_ - m_) / k_) + math.exp(-(b_ - m_) / k_))


def f_neck(p):
    a = axis_at(p.z)
    # the back neck: one U from Z_BACKNECK at the centre up past the side-neck, an ellipse in (x, z); the sides and front:
    # a circle round the neck, in front of the neck's back
    e = 1 - (p.x / BACK_U_X) ** 2 - ((p.z - (Z_BACKNECK + BACK_U_Z)) / BACK_U_Z) ** 2
    back = min(e * 0.05, NECK_Y - 0.02 - p.y)
    side = min(NECK_R - math.hypot(p.x, p.y - NECK_Y), p.z - NECK_Z, p.y - (NECK_Y - 0.02))
    return max(back, side)




def edge_near(p, i, j):
    """0..1: how near the grid point is to a cut edge of the panel (armhole, neck, the front's V edge). Within 2 cm the
    panel lies on the shirt itself, as a waistcoat's edge does, so the shirt comes out from under it without a step."""
    d = min(abs(f_arm(p)), abs(f_neck(p)))
    if Zs[i, j] > Z_V - 0.03:
        dv = min(j, NCOL - 1 - j) * (2 * math.pi / NCOL) * 0.13
        d = min(d, dv)
    return ml.smoothstep(0.04, 0.02, d)


miss = 0
for i in range(NROW):
    for j in range(NCOL):
        z = Zs[i, j]
        o = axis_at(z)
        r = np.nan
        w_edge = edge_near(o + pdir(Ph[i, j]) * sample(FT, Ph[i, j], z), i, j)
        dphi = 0.5 * 2 * math.pi / NCOL
        dz = 4 * MM
        for a_ in (-dphi, 0.0, dphi):
            for b_ in (-dz, 0.0, dz):
                oo = axis_at(z + b_)
                dd = pdir(Ph[i, j] + a_)
                cand = [outer_hit(under[1:], oo, dd), sample(FT, Ph[i, j] + a_, z + b_) + SHIRT_ALLOW]
                if z > Z_ARMPIT - 0.04:                  # over the shoulders: Larian's shirt, kept, is what is under
                    cand.append(capped_hit(shirt_nocollar, oo, dd, sample(FT, Ph[i, j], z) + 0.03))
                if w_edge > 0:                           # by the edges: on the shirt itself (its collar too, by the neck)
                    hs = capped_hit(shirt_nosleeve, oo, dd, sample(FT, Ph[i, j], z) + (0.06 if z > Z_ARMPIT + 0.05 else 0.03))
                    if not np.isnan(hs):
                        cand.append(hs)
                rb_ = outer_hit(over_belt, oo, dd)
                if not np.isnan(rb_):
                    cand.append(rb_ + OVER_BELT)
                cand = [c_ for c_ in cand if not np.isnan(c_)]
                if cand:
                    r = max(cand) if np.isnan(r) else max(r, max(cand))
        if np.isnan(r):
            miss += 1
        R[i, j] = r
report["waistcoat_ray_misses"] = miss
# fill misses along the row (the armhole, cut away later)
for i in range(NROW):
    row = R[i]
    good = ~np.isnan(row)
    if not good.all():
        R[i] = np.interp(np.arange(NCOL), np.flatnonzero(good), row[good])
FLOOR = R.copy()


def smooth_open(f):
    g = f.copy()
    g[:, 1:-1] = (f[:, :-2] + f[:, 1:-1] + f[:, 2:]) / 3
    h = g.copy()
    h[1:-1] = (g[:-2] + g[1:-1] + g[2:]) / 3
    return h


FLOOR = close_z(FLOOR.T, Zs[:, 0]).T
# over the shoulders the rays alternate between the shirt and the gaps by its collar: smooth there first, freely
top = Zs[:, 0] > Z_ARMPIT
F2 = FLOOR.copy()
for _ in range(6):
    F2[top] = smooth_open(F2)[top]
Rf = F2.copy()
for _ in range(20):
    Rf = np.maximum(smooth_open(Rf), F2)
# his left front lies on his right over the lap: lifted WC_T + 0.3 mm over x in [-LAP, +LAP + ramp]
LIFT_LAP = WC_T + 0.8 * MM
pts = np.zeros((NROW, NCOL, 3))
for i in range(NROW):
    for j in range(NCOL):
        z, ph = Zs[i, j], Ph[i, j]
        o = axis_at(z)
        d = pdir(ph)
        r = Rf[i, j]
        p = o + d * r
        pts[i, j] = tuple(o + d * r)
# his left front over his right: at each row, on the right front's own surface + WC_T + 0.8 mm where they overlap (and
# over the right's rounded edge), easing back to its own over 16 mm; only under the V point
for i in range(NROW):
    z = Zs[i, 0]
    if z > Z_V + 0.02:
        continue
    o = axis_at(z)
    xr = np.array([pts[i, j][0] for j in range(NCOL // 4)])
    rr = np.array([math.hypot(pts[i, j][0] - o.x, pts[i, j][1] - o.y) for j in range(NCOL // 4)])
    order = np.argsort(xr)
    for j in range(NCOL // 2, NCOL):
        x = pts[i, j][0]
        if x > LAP + 18 * MM or abs(math.degrees((Ph[i, j] + math.pi) % (2 * math.pi) - math.pi)) > 40:
            continue
        r_own = math.hypot(pts[i, j][0] - o.x, pts[i, j][1] - o.y)
        r_on = float(np.interp(min(x, LAP + 2 * MM), xr[order], rr[order])) + LIFT_LAP
        q = ml.smoothstep(LAP + 18 * MM, LAP + 2 * MM, x) * ml.smoothstep(Z_V + 0.02, Z_V + 0.005, z)
        r_new = max(r_own, r_own + (r_on - r_own) * q)
        d = pdir(Ph[i, j])
        pts[i, j] = tuple(o + d * r_new)
# the panel's sheet: faces wound outward
part = ml.Part()
verts = [Vector(tuple(pts[i, j])) for i in range(NROW) for j in range(NCOL)]
faces = []
for i in range(NROW - 1):
    for j in range(NCOL - 1):
        a, b, c, d = i * NCOL + j, i * NCOL + j + 1, (i + 1) * NCOL + j + 1, (i + 1) * NCOL + j
        faces.append((a, b, c, d))
part.add(verts, faces, [REG["panel"]] * len(faces))
ml.outward(part)
# offset the sheet WC_GAP off what is under it, along its own normals
N = ml.sheet_normals(part.verts, part.faces)
part.verts = [v + n * WC_GAP for v, n in zip(part.verts, N)]
# over the shoulders the rays from the torso's axis run nearly along the shoulder's top and miss the sharp crease Larian's
# shirt has there (it came through the panel's inner face by up to 4 mm): each panel point stands WC_GAP off the shirt's
# nearest face, the push spread over two grid steps round it
D = np.zeros((NROW, NCOL))
for i in range(NROW):
    if Zs[i, 0] < Z_ARMPIT:
        continue
    for j in range(NCOL):
        v = part.verts[i * NCOL + j]
        q, n, _f, _d = shirt_nocollar.find_nearest(v)
        if q is None:
            continue
        a_ = axis_at(v.z)
        if n.dot(Vector((v.x - a_.x, v.y - a_.y, 0.0))) < 0 and n.z < 0.5:
            n = -n
        h = (v - q).dot(n)
        c = N[i * NCOL + j].dot(n)
        if -6 * MM < h < WC_GAP and c > 0.3 and (v - q).length < 0.015:
            D[i, j] = min((WC_GAP - h) / c, 6 * MM)
D0 = D.copy()
for _ in range(2):
    E = D.copy()
    E[1:-1, 1:-1] = np.maximum(D[1:-1, 1:-1], 0.6 * np.maximum.reduce([D[:-2, 1:-1], D[2:, 1:-1], D[1:-1, :-2], D[1:-1, 2:]]))
    D = E
part.verts = [v + N[k] * float(D.flat[k]) for k, v in enumerate(part.verts)]
report["waistcoat_shoulder_kept_off_mm"] = dict(points=int((D0 > 0).sum()), most=round(float(D0.max()) / MM, 2))

panel = part
for fn in (f_hem, f_arm, f_neck):
    panel = ml.cut_by_field(panel, fn)
panel.tags = [REG["panel"]] * len(panel.faces)
ml.tidy(panel)
# the shirt under the waistcoat: pressed in to 1 mm under its inner face wherever the waistcoat is over it (a fitted
# waistcoat holds the shirt down; Larian's shirt keeps its own shape at the shoulders, looser than the panel)
pan_V = [Vector(v) for v in panel.verts]
pan_tree = BVHTree.FromPolygons(pan_V, [tuple(f) for f in panel.faces])
# the panel's open edges: a nearest point on an edge is not "over" the shirt
_ec = {}
for f in panel.faces:
    for u_, w_ in zip(f, f[1:] + f[:1]):
        key = (min(u_, w_), max(u_, w_))
        _ec[key] = _ec.get(key, 0) + 1
_edge_v = sorted({i for k_, c_ in _ec.items() if c_ == 1 for i in k_})
from mathutils.kdtree import KDTree
edge_kd = KDTree(len(_edge_v))
for n_, i in enumerate(_edge_v):
    edge_kd.insert(pan_V[i], n_)
edge_kd.balance()
# Larian's shirt triangles are 2-4 cm across: one spanning from under the panel to past its edge cuts through the panel's
# edge whatever its corners do. Within EDGE_SUB of the panel's edges each shirt edge is cut in three (weights and UVs are
# interpolated), so the shirt can bend down under the edge.
EDGE_SUB = 0.045
bm = bmesh.new()
bm.from_mesh(me)
near = {v for v in bm.verts if edge_kd.find(v.co)[2] < EDGE_SUB and 1.30 < v.co.z < 1.58 and abs(v.co.x) > 0.10}   # armholes
sub_edges = [e for e in bm.edges if e.verts[0] in near or e.verts[1] in near]
bmesh.ops.subdivide_edges(bm, edges=sub_edges, cuts=2, use_grid_fill=True)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
bm.to_mesh(me)
bm.free()
me.update()
report["shirt_edges_subdivided_by_panel_edges"] = len(sub_edges)

_dv = [v for v in me.vertices if not v.groups]
assert not _dv, f"{len(_dv)} shirt vertices lost their weights in the subdivision"
s_neck_now = np.zeros(len(me.vertices))
_gi = {g.index: g.name for g in sh.vertex_groups}
for v in me.vertices:
    for g in v.groups:
        if _gi[g.group] == "Neck_M":
            s_neck_now[v.index] += g.weight


def is_collar(k):
    return s_neck_now[k] > 0.5 and me.vertices[k].co.z > 1.60


def over_panel(p, reach=0.03, edge_ok=False):
    """(nearest point on the panel, its outward normal, height of p over it) where the nearest point is inside the panel
    (3 mm or more from its edges) and within reach; else None. 3D nearest, not a horizontal ray: at the armholes and
    the neck the panel is steep, and a ray from the axis passes through the opening."""
    q, n, fi, dist = pan_tree.find_nearest(p, reach)
    if q is None:
        return None
    co, idx, de = edge_kd.find(q)
    if de < 3 * MM and not edge_ok:
        return None
    if n.dot(q - axis_at(q.z)) < 0:
        n = -n
    return q, n, (p - q).dot(n)


# the shirt under the waistcoat: 1 mm under its inner face wherever the panel is over it; out from under the panel's
# edges it rises back to its own over a few rings (decaying), so no shirt face runs from under the panel over its edge
disp = {}
for k, v in enumerate(me.vertices):
    if v.co.z < Z_GRID_LO - 0.01 or v.co.z > 1.58 or is_collar(k):    # over the shoulders the panel lies on the shirt
        continue
    o_ = over_panel(v.co)
    if o_ is None:
        continue
    q, n, h = o_
    if h > -1.0 * MM:
        disp[k] = n * (-1.0 * MM - h)
nbr = {}
for e in me.edges:
    a_, b_ = e.vertices
    nbr.setdefault(a_, []).append(b_)
    nbr.setdefault(b_, []).append(a_)
spread = dict(disp)
for _ in range(6):
    nxt = dict(spread)
    for k in range(len(me.vertices)):
        if k in disp or is_collar(k) or me.vertices[k].co.z > 1.58:
            continue
        vals = [spread[n_] for n_ in nbr.get(k, []) if n_ in spread]
        if vals:
            nxt[k] = sum(vals, Vector()) * (0.7 / len(nbr[k]))
    spread = nxt
pressed = 0
for k, dv in spread.items():
    if dv.length > 1e-6:
        me.vertices[k].co += dv
        pressed += 1
lifted = 0
me.update()
report["collar_lifted_over_waistcoat"] = lifted
report["shirt_pressed_under_waistcoat"] = pressed


sV2 = [v.co.copy() for v in me.vertices]
thick, side_ = ml.thick_sheet(panel, WC_T, lip=4)
wc_part = thick

# ---- welts: a strip WELT_L x WELT_W, WELT_T thick, lying on each front --------------------------------------------
wc_sheet_V = [Vector(v) for v in thick.verts]
wc_tree = BVHTree.FromPolygons(wc_sheet_V, [tuple(f) for f in thick.faces])


def on_front(x, z, lift):
    o = axis_at(z)
    ph = phi_of_x(x, z)
    d = pdir(ph)
    hit = wc_tree.ray_cast(o + d * 0.4, -d, 0.4)
    q, n = hit[0], hit[1]
    if n.dot(d) < 0:
        n = -n
    return q + n * lift, n


welts = ml.Part()
for s in (+1, -1):
    nu, nv = 24, 3
    top, bot = [], []
    for a in range(nu + 1):
        x = s * WELT_X + (a / nu - 0.5) * WELT_L
        z_c = WELT_Z + (a / nu - 0.5) * WELT_L * 0.10 * s   # a slight slant up toward the side [mine]
        trow, brow = [], []
        for b in range(nv + 1):
            z = z_c + (b / nv - 0.5) * WELT_W
            p, n = on_front(x, z, 0.4 * MM)
            brow.append(p)
            trow.append(p + n * WELT_T)
        top.append(trow)
        bot.append(brow)
    V, F = [], []
    for g in (top, bot):
        for r_ in g:
            V += r_
    nu1, nv1 = nu + 1, nv + 1

    def ix(g, a, b):
        return g * nu1 * nv1 + a * nv1 + b
    for a in range(nu):
        for b in range(nv):
            F.append((ix(0, a, b), ix(0, a + 1, b), ix(0, a + 1, b + 1), ix(0, a, b + 1)))
            F.append((ix(1, a, b), ix(1, a, b + 1), ix(1, a + 1, b + 1), ix(1, a + 1, b)))
    for a in range(nu):
        F.append((ix(0, a, 0), ix(1, a, 0), ix(1, a + 1, 0), ix(0, a + 1, 0)))
        F.append((ix(0, a, nv), ix(0, a + 1, nv), ix(1, a + 1, nv), ix(1, a, nv)))
    for b in range(nv):
        F.append((ix(0, 0, b), ix(0, 0, b + 1), ix(1, 0, b + 1), ix(1, 0, b)))
        F.append((ix(0, nu, b), ix(1, nu, b), ix(1, nu, b + 1), ix(0, nu, b + 1)))
    w = ml.Part()
    w.add(V, F)
    ml.outward(w)
    welts.add(w.verts, w.faces, [REG["welt"]] * len(w.faces))
wc_part.add(welts.verts, welts.faces, welts.tags)

# ---- weights: the shirt's, read off the shirt under each point (barycentric on its nearest triangle) ------------------
me.calc_loop_triangles()
sT = [tuple(t.vertices) for t in me.loop_triangles]
s_tree_tri = BVHTree.FromPolygons(sV2, sT, all_triangles=True)
s_w = []
for v in me.vertices:
    s_w.append({gi[g.group]: g.weight for g in v.groups})


def shirt_w(p):
    q, n, fi, d = s_tree_tri.find_nearest(p)
    a, b, c = (sV2[k] for k in sT[fi])
    v0, v1, v2 = b - a, c - a, q - a
    d00, d01, d11 = v0.dot(v0), v0.dot(v1), v1.dot(v1)
    d20, d21 = v2.dot(v0), v2.dot(v1)
    den = d00 * d11 - d01 * d01 or 1e-12
    l1 = (d11 * d20 - d01 * d21) / den
    l2 = (d00 * d21 - d01 * d20) / den
    bary = (1 - l1 - l2, l1, l2)
    acc = {}
    for k, wt in zip(sT[fi], bary):
        for g, x in s_w[k].items():
            acc[g] = acc.get(g, 0) + x * max(wt, 0)
    return acc


def top4(acc):
    best = sorted(acc.items(), key=lambda e: -e[1])[:4]
    tot = sum(w for _, w in best) or 1.0
    return {g: w / tot for g, w in best if w / tot > 1e-3}


def finish(name, part, weights, sharp=None):
    ml.tidy(part)
    o_, n_ = ml.make_object(name, part, COLL, MAT, tag_attr=ATTR, sharp_angle=sharp)
    for v in o_.data.vertices:
        for g, w in top4(weights(o_.matrix_world @ v.co)).items():
            (o_.vertex_groups.get(g) or o_.vertex_groups.new(name=g)).add([v.index], w, "REPLACE")
    o_.parent = rig
    o_.modifiers.new("Armature", "ARMATURE").object = rig
    tris[name] = n_
    return o_


finish("HQM_Waistcoat", wc_part, shirt_w)

# ---- buttons: domed, on his right front at the centre, under the left front's buttonholes -> on top of the left front
# (a button is sewn to the right front and comes through the hole in the left: what shows is the button on the left
# front's face)
wcV, wcF = ml.world_mesh(bpy.data.objects["HQM_Waistcoat"], True)
wc_t2 = BVHTree.FromPolygons(wcV, wcF, all_triangles=True)
btn = ml.Part()
for k in range(BUTTONS):
    z = Z_BUTTON0 + (Z_BUTTON1 - Z_BUTTON0) * k / (BUTTONS - 1)
    o = axis_at(z)
    ph = phi_of_x(0.0, z)
    d = pdir(ph)
    hit = wc_t2.ray_cast(o + d * 0.4, -d, 0.4)
    c = hit[0]
    prof = [(1.0, 0.0), (1.0, 1.2), (0.85, 2.6), (0.55, 3.6), (0.0, BUTTON_H / MM)]
    V, F, base, ax = ml.dome([wc_t2], c, d, BUTTON_D / 2, 24, prof)
    b = ml.Part()
    b.add(V, F)
    ml.outward(b)
    btn.add(b.verts, b.faces, [REG["button"]] * len(b.faces))
bw = {}


_wco = bpy.data.objects["HQM_Waistcoat"]
_wgi = {g.index: g.name for g in _wco.vertex_groups}
_wkd = __import__("mathutils").kdtree.KDTree(len(_wco.data.vertices))
for _v in _wco.data.vertices:
    _wkd.insert(_wco.matrix_world @ _v.co, _v.index)
_wkd.balance()


def btn_w(p):
    """A button moves with the waistcoat it is sewn to: the weights of the waistcoat's nearest vertices (inverse
    distance, 4 nearest) (garment review top-r2: with the shirt's they crossed the waistcoat in the sprint)."""
    acc = {}
    for co, k, d in _wkd.find_n(p, 4):
        wt = 1.0 / max(d, 1e-4)
        for g in _wco.data.vertices[k].groups:
            acc[_wgi[g.group]] = acc.get(_wgi[g.group], 0.0) + g.weight * wt
    return acc


finish("HQM_Buttons", btn, btn_w, sharp=50)

# Larian's shirt is 17 loose parts laid through each other (placket strips, cuff and collar layers): each overlay goes
# wholly to its side of the part under it
# (and folds of one part through themselves step apart); the two alternate, each moving what the other left
# and what neither clears is relaxed (ml.smooth_crossings)
report["shirt_layers_ordered"], report["shirt_folds_untangled"], report["shirt_crossings_relaxed"] = [], [], []
for _pass in range(6):
    ol_log, ol_ok = ml.order_layers(bpy.data.objects["HQM_Shirt"].data, rounds=30)
    ut_log, ut_ok = ml.untangle_parts(bpy.data.objects["HQM_Shirt"].data, step=0.2 * MM, rounds=60)
    sm_log, sm_ok = ml.smooth_crossings(bpy.data.objects["HQM_Shirt"].data, rounds=4)
    report["shirt_layers_ordered"].append(ol_log[-1] if not ol_ok else 0)
    report["shirt_folds_untangled"].append(ut_log[-1] if not ut_ok else 0)
    report["shirt_crossings_relaxed"].append(sm_log[-1] if not sm_ok else 0)
    if sm_ok:
        break
# the last few shirt faces through the waistcoat (a sharp crease on the shoulder's top, the placket's fold under the
# lap): their corners step in under the panel, along its normal, 0.5 mm a round
sh_ob = bpy.data.objects["HQM_Shirt"]
wV, wF = ml.world_mesh(bpy.data.objects["HQM_Waistcoat"], True)
w_tree = BVHTree.FromPolygons(wV, wF, all_triangles=True)
in_log = []
for _round in range(20):
    sme = sh_ob.data
    sme.calc_loop_triangles()
    SV = [v.co.copy() for v in sme.vertices]
    ST = [tuple(t.vertices) for t in sme.loop_triangles]
    hit = {k for i, _j in BVHTree.FromPolygons(SV, ST, all_triangles=True).overlap(w_tree) for k in ST[i]}
    in_log.append(len(hit))
    if not hit:
        break
    for k in hit:
        q, n, _f, _d = pan_tree.find_nearest(SV[k])
        if q is not None:
            sme.vertices[k].co = SV[k] - n * 0.5 * MM
    sme.update()
report["shirt_stepped_under_waistcoat"] = dict(rounds=len(in_log), vertices_first=in_log[0], left=in_log[-1])

# ---- the collar: a standing collar on the shirt's neckline ----------------------------------------------------------
# A band round the neck: its lower edge SEAM inside the shirt's neckline (sewn in, between the shirt and the neck), its
# top COLLAR_H above the neckline, its inner face GAP_C off the largest of the 32 male heads' necks along a straight
# line leaning with the neck; T_C thick (two layers and the interlining), the top a rounded fold, its two front ends
# closed, square to the band, at A_OPEN either side of the centre front (under the cravat's knot).
SEAM, GAP_C, T_C = -1.0 * MM, 2.0 * MM, 3.0 * MM  # the collar's base 1 mm above the neckline's edge (the band covers it) [mine]
SEAM_IN = 2.0 * MM                                   # its outer face this far inside the shirt's edge [mine]
COLLAR_H = [(20, 22 * MM), (60, 28 * MM), (100, 32 * MM), (180, 34 * MM)]   # by azimuth from the front [mine]
A_OPEN, N_COL = 24.0, 48                            # [mine]
nfield = ml.NeckField(ROOT / "reference/game/workbench/build-harlequin-m-cravat/neck.npz")
sme = sh_ob.data
_bm = bmesh.new()
_bm.from_mesh(sme)
_nl = []                                            # the neckline: the shirt's boundary nearest the neck
for e in _bm.edges:
    if e.is_boundary:
        for v in e.verts:
            if v.co.z > 1.52:
                _cy = nfield.cy_at(v.co.z)
                a = math.degrees(math.atan2(v.co.x, v.co.y - _cy))
                r = math.hypot(v.co.x, v.co.y - _cy)
                if r - nfield.rad_at(v.co.z, a) < 25 * MM:
                    _nl.append((a % 360.0, v.co.z, r))
_bm.free()
_nl = np.array(_nl)
col_az = [A_OPEN + (360.0 - 2 * A_OPEN) * i / (N_COL - 1) for i in range(N_COL)]


def _neckline_z(a):
    """(z, r) of the neckline's highest point within 6 degrees of a (nan: none)."""
    d = np.abs((_nl[:, 0] - a + 180.0) % 360.0 - 180.0)
    near = _nl[d < 6.0]
    if not len(near):
        return float("nan"), float("nan")
    k = int(np.argmax(near[:, 1]))
    return float(near[k, 1]), float(near[k, 2])


_zr = np.array([_neckline_z(a) for a in col_az])
zl, rl = _zr[:, 0], _zr[:, 1]
report["collar_neckline_missing_deg"] = [round(a) for a, z in zip(col_az, zl) if np.isnan(z)]
_ok_ = ~np.isnan(zl)
assert _ok_.sum() > N_COL // 2, "no neckline found round the collar"
zl = np.interp(col_az, np.array(col_az)[_ok_], zl[_ok_])
rl = np.interp(col_az, np.array(col_az)[_ok_], rl[_ok_])
for _ in range(6):
    zl[1:-1] = (zl[:-2] + zl[1:-1] + zl[2:]) / 3
    rl[1:-1] = (rl[:-2] + rl[1:-1] + rl[2:]) / 3


def _fold(a):
    return abs((a + 180.0) % 360.0 - 180.0)


cgrid = []
c_lines = []
for a, z_nl, r_nl in zip(col_az, zl, rl):
    h = float(np.interp(_fold(a), *zip(*COLLAR_H)))
    z0, z1 = z_nl - SEAM, z_nl + h
    zs = np.linspace(z0, z1, 9)
    fl = [nfield.rad_at(z, a) + GAP_C for z in zs]
    # its base sewn to the neckline: just inside the shirt's edge, so no gap shows between them from outside
    r0, r1 = max(fl[0], r_nl - T_C / 2 - SEAM_IN), fl[-1]
    short = max(f - (r0 + (r1 - r0) * (z - z0) / (z1 - z0)) for z, f in zip(zs, fl))
    c_lines.append([z0, r0 + max(short, 0.0), z1, r1 + max(short, 0.0)])
c_lines = np.array(c_lines)
for _ in range(8):                                    # round it round the neck, never inside
    sm_ = c_lines.copy()
    sm_[1:-1] = (c_lines[:-2] + c_lines[1:-1] + c_lines[2:]) / 3
    c_lines[:, 1] = np.maximum(c_lines[:, 1], sm_[:, 1])
    c_lines[:, 3] = np.maximum(c_lines[:, 3], sm_[:, 3])
for a, (z0, r0, z1, r1) in zip(col_az, c_lines):
    L = math.hypot(z1 - z0, r1 - r0)
    t2 = Vector((r1 - r0, z1 - z0)).normalized()
    nrm2 = Vector((t2.y, -t2.x))
    if nrm2.x < 0:
        nrm2 = -nrm2
    ar = math.radians(a)
    col = []
    for d, hh in ml.stadium(L, T_C, 4, arc=3):
        f = hh / L
        r = (r0 + r1) / 2 + f * (r1 - r0) + nrm2.x * d
        z = (z0 + z1) / 2 + f * (z1 - z0) + nrm2.y * d
        col.append(Vector((r * math.sin(ar), nfield.cy_at(z) + r * math.cos(ar), z)))
    cgrid.append(col)
collar_part = ml.strip_part(cgrid, REG["collar"], caps=True)
ml.outward(collar_part)
report["collar"] = dict(neckline_z_front_side_back=[round(float(zl[0]), 3), round(float(np.interp(90, col_az, zl)), 3),
                                                   round(float(np.interp(180, col_az, zl)), 3)],
                        top_z_back=round(float(c_lines[N_COL // 2][2]), 3))
finish("HQM_Collar", collar_part, shirt_w)

# quads with three corners in a line (an edge split by the subdivision above, its middle a corner): split from that
# middle corner, or the exported split leaves a zero-area triangle (6 at the cuffs; the garment check fails on them)
_bmd = bmesh.new()
_bmd.from_mesh(sh_ob.data)
_pairs = []
for f in _bmd.faces:
    if len(f.verts) != 4:
        continue
    vs = list(f.verts)
    for i in range(4):
        a_, m_, b_ = vs[i - 1].co, vs[i].co, vs[(i + 1) % 4].co
        if (b_ - a_).length > 1e-9 and (m_ - a_).cross(b_ - a_).length / (b_ - a_).length < 2e-5:
            _pairs.append((vs[i], vs[(i + 2) % 4]))
            break
for v0, v1 in _pairs:
    bmesh.ops.connect_verts(_bmd, verts=[v0, v1])
report["shirt_collinear_quads_split"] = len(_pairs)
_bmd.to_mesh(sh_ob.data)
_bmd.free()
sh_ob.data.update()

# the shirt's weights: at most 4 bones a vertex, summing to 1 (the tuck blends the trousers' in; Divine keeps 4)
_lim = 0
for v in sh_ob.data.vertices:
    gs = sorted(((g.group, g.weight) for g in v.groups if g.weight > 0), key=lambda e: -e[1])
    keep = gs[:4]
    tot = sum(w for _g, w in keep) or 1.0
    if len(gs) > 4 or abs(tot - 1.0) > 1e-4:
        _lim += 1
    for g in list(v.groups):
        sh_ob.vertex_groups[g.group].remove([v.index])
    for gidx, w in keep:
        sh_ob.vertex_groups[gidx].add([v.index], w / tot, "REPLACE")
report["shirt_weights_limited_to_4"] = _lim

# the shirt as built, for the cravat's script: it eases the collar's fall out over the band, from this each time
BUILT = ROOT / "reference/game/workbench/build-harlequin-m-cravat/shirt_built.npy"
BUILT.parent.mkdir(parents=True, exist_ok=True)
np.save(BUILT, np.array([tuple(v.co) for v in bpy.data.objects["HQM_Shirt"].data.vertices]))

# ---- report ---------------------------------------------------------------------------------------------------------
names = ["HQM_Shirt", "HQM_Waistcoat", "HQM_Buttons", "HQM_Collar", "HQM_Trousers", "HQM_Waistband", "HQM_Belt", "HQM_Buckle"]
meshes = {n: ml.world_mesh(bpy.data.objects[n], True) for n in names}
own, pairs = ml.crossings({n: meshes[n] for n in names[:4]})
_, pairs2 = ml.crossings(meshes, against=names[4:])
report["crossings"] = dict(own=own, pairs={f"{a}|{b}": v for (a, b), v in pairs.items()},
                           with_trousers={f"{a}|{b}": v for (a, b), v in pairs2.items() if a in names[:4] and v})
bTv, bTf = ml.world_mesh(body, True)
btree = BVHTree.FromPolygons(bTv, bTf, all_triangles=True)
report["clearance_to_body_mm"] = {n: round(ml.clearance(meshes[n][0], btree)[0], 2) for n in names[:4]}
# the waistcoat over the tape line (hull depth of its inner face, by height band)
P = np.array([tuple(v) for v in panel.verts])
off = []
for p in P:
    ph, r = polar(Vector(p))
    off.append((r - sample(TAPE, ph, p[2])) / MM)
off = np.array(off)
band = (P[:, 2] > 1.2) & (P[:, 2] < Z_ARMPIT)
report["waistcoat_inner_over_tape_mm"] = dict(min=round(float(off[band].min()), 2), p10=round(float(np.percentile(off[band], 10)), 2),
                                              median=round(float(np.median(off[band])), 2))
report["triangles"] = tris


def where(a, b):
    """Where two meshes cross: (x, y, z) in cm of the crossing triangles, clustered to 2 cm."""
    Va, Fa = meshes[a]
    Vb, Fb = meshes[b]
    ta = BVHTree.FromPolygons(Va, Fa, all_triangles=True)
    tb = BVHTree.FromPolygons(Vb, Fb, all_triangles=True)
    cl = {}
    pairs_ = ta.overlap(tb) if a != b else [(p_, q_) for p_, q_ in ta.overlap(ta) if p_ < q_ and not set(Fa[p_]) & set(Fa[q_])]
    for p_, q_ in pairs_:
        c = sum((Va[k] for k in Fa[p_]), Vector()) / 3
        key = tuple(int(round(x * 50)) * 2 for x in c)
        cl[key] = cl.get(key, 0) + 1
    return sorted(cl.items(), key=lambda e: -e[1])[:12]


report["where"] = {f"{a}|{b}": where(a, b) for a, b in [("HQM_Shirt", "HQM_Shirt"), ("HQM_Shirt", "HQM_Waistcoat"), ("HQM_Shirt", "HQM_Collar"),
                                                       ("HQM_Collar", "HQM_Waistcoat"),
                                                       ("HQM_Waistcoat", "HQM_Waistcoat"), ("HQM_Shirt", "HQM_Trousers"),
                                                       ("HQM_Waistcoat", "HQM_Belt"), ("HQM_Waistcoat", "HQM_Buckle")]}
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(report, indent=1), encoding="utf-8")
print("OUT", json.dumps(report))
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
