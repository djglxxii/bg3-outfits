"""Santa's Enchantress bustier: three gold frog closures down the centre front (SE_Frogs). Stage 3.

  tools\\bin\\blender.cmd --background reference/game/workbench/santa-enchantress.blend --python-exit-code 1
      --python tools/create_santa_enchantress_frogs.py -- [--save]

Route (pieces.json frogs, the user's pick at intake): cut from Larian's HUM_F_CLT_EPI_MiddleClass_Body_B#07 (Quinara's
fleur frogs; pulled by tools/catalog/pull.py into reference/game/catalog/_pulled/vanilla/, Larian's own mesh: may be
cut inside a BG3 mod). That part is five pairs of fleur knots down a bodice, each knot 40 x 29 mm on HUM_F, this body.

Per frog (pieces.json: two knots, one each side of the 10 mm gap, and a bar joining them across it; 68 mm wide,
heights 133.7 / 128.0 / 122.1 cm [pack]):
- the knots of Larian's row nearest in height, each scaled by KNOT_SCALE about its centre (68 mm across the pair
  with the gap [pieces.json]), moved so its inner tip is GAP_HALF + TIP_IN from the midline, at the frog's height;
- laid onto the bustier: each vertex keeps its height over HUM_F's skin as Larian modelled it (h - h_min: the knot's
  own relief and thickness), measured from the bustier's outer face instead of the skin, LIFT off it;
- the bar: a gold cord of radius BAR_R across the gap at the frog's height, from one knot's inner lobe to the other's,
  resting on them (its ends sink into the knots).
Region tags (SE_Region): knots 70, bar 71.

Numbers [mine] unless marked: KNOT_SCALE 0.72, TIP_IN 1 mm, LIFT 0.4 mm, BAR_R 2.0 mm, BAR_HALF 11 mm.
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
NAME, BUST, COLL, MAT, ATTR = "SE_Frogs", "SE_Bustier", "SE_ClothesItem", "SE_Clothes", "SE_Region"
SRC = ROOT / "reference/game/catalog/_pulled/vanilla/HUM_F_CLT_EPI_MiddleClass_Body_B-07-closure.blend"
SRC_OBJ = "PULL_HUM_F_CLT_EPI_MiddleClass_Body_B_07"
MM = .001
SOLE = -0.00676
HEIGHTS = (133.7, 128.0, 122.1)          # cm above the sole [pack, pieces.json frogs]
GAP_HALF = 5 * MM                        # the 10 mm centre-front gap [pieces.json bustier_body]
KNOT_SCALE, TIP_IN, LIFT = .72, 1 * MM, .4 * MM
BAR_R, BAR_HALF = 2.0 * MM, 11 * MM
TAG_KNOT, TAG_BAR = 70, 71
REPORT = ROOT / "projects/santa-enchantress-clothes/review/stage3-frogs.json"


def out(*a):
    print("OUT", *a, flush=True)


rig = bpy.data.objects["Armature"]
rig.data.pose_position = "REST"
bpy.context.view_layer.update()
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
KV, KF = ml.world_mesh(body, True)
KT = BVHTree.FromPolygons(KV, KF, all_triangles=True)
BV, BF = ml.world_mesh(bpy.data.objects[BUST], True)
BT = BVHTree.FromPolygons(BV, BF, all_triangles=True)

with bpy.data.libraries.load(str(SRC), link=False) as (_, into):
    into.objects = [SRC_OBJ]
so = into.objects[0]
SV = [so.matrix_world @ v.co for v in so.data.vertices]
bm = bmesh.new()
bm.from_mesh(so.data)
bm.verts.ensure_lookup_table()
bm.faces.ensure_lookup_table()
seen, islands = set(), []
for v in bm.verts:
    if v.index in seen:
        continue
    st, comp = [v], []
    seen.add(v.index)
    while st:
        a = st.pop()
        comp.append(a.index)
        for e in a.link_edges:
            b = e.other_vert(a)
            if b.index not in seen:
                seen.add(b.index)
                st.append(b)
    islands.append(sorted(comp))
faces_src = [[v.index for v in f.verts] for f in bm.faces]
bpy.data.objects.remove(so, do_unlink=True)
out(f"source: {len(islands)} knots")


def skin_y(x, z):
    """HUM_F's front skin y at (x, z)."""
    loc = KT.ray_cast(Vector((x, .4, z)), Vector((0, -1, 0)), .6)[0]
    return loc.y


def bust_y(x, z):
    """The bustier's outer face y at (x, z), from the front."""
    loc = BT.ray_cast(Vector((x, .4, z)), Vector((0, -1, 0)), .6)[0]
    return loc.y if loc is not None else None


knot_info = []
for comp in islands:
    Q = np.array([tuple(SV[i]) for i in comp])
    knot_info.append(dict(comp=comp, cz=float((Q[:, 2].min() + Q[:, 2].max()) / 2), side=1 if Q[:, 0].mean() > 0 else -1))

part = ml.Part()
tags = []
report = []
for H in HEIGHTS:
    z0 = SOLE + H / 100
    row = sorted(knot_info, key=lambda k: abs(k["cz"] - z0))[:2]
    assert {k["side"] for k in row} == {1, -1}, "the nearest row is not a pair"
    knot_front = []
    for k in row:
        comp, sd = k["comp"], k["side"]
        Q = np.array([tuple(SV[i]) for i in comp])
        # the knot's own relief: its height over a quadratic fitted to it (v1 measured it over the skin, but Larian's
        # row sits over the cleavage's hollow: 5-17 mm of "relief" that was the hollow)
        A = np.c_[np.ones(len(Q)), Q[:, 0], Q[:, 2], Q[:, 0] ** 2, Q[:, 0] * Q[:, 2], Q[:, 2] ** 2]
        coef = np.linalg.lstsq(A, Q[:, 1], rcond=None)[0]
        h = Q[:, 1] - A @ coef
        h -= h.min()
        c = np.array([(Q[:, 0].min() + Q[:, 0].max()) / 2, 0, k["cz"]])
        xz = Q[:, [0, 2]] - c[[0, 2]]
        xz *= KNOT_SCALE
        inner = xz[:, 0].min() if sd > 0 else xz[:, 0].max()
        x_new = xz[:, 0] - inner + sd * (GAP_HALF + TIP_IN)
        z_new = xz[:, 1] + z0
        P_new = []
        for j in range(len(Q)):
            yb = bust_y(x_new[j], z_new[j])
            assert yb is not None, (x_new[j], z_new[j])
            P_new.append(Vector((x_new[j], yb + LIFT + h[j], z_new[j])))
        loc = {g: j for j, g in enumerate(comp)}
        fs = [tuple(loc[i] for i in f) for f in faces_src if f[0] in loc]
        base = len(part.verts)
        part.add(P_new, fs, [TAG_KNOT] * len(fs))
        knot_front.append(max(p.y for p in P_new if abs(p.x) < BAR_HALF + BAR_R and abs(p.z - z0) < BAR_R * 2))
        report.append(dict(height_cm=H, side=sd, width_mm=round(1000 * (x_new.max() - x_new.min()), 1),
                           height_mm=round(1000 * (z_new.max() - z_new.min()), 1), relief_mm=round(1000 * float(h.max()), 1)))
    # the bar across the gap, resting on the knots' inner lobes
    yb = max(bust_y(x, z0) for x in np.linspace(-BAR_HALF, BAR_HALF, 9))
    y_bar = max(yb + LIFT + BAR_R, max(knot_front) + BAR_R + .2 * MM)     # resting on the knots' inner lobes
    sts = [dict(c=Vector((x, y_bar, z0)), out=Vector((0, 1, 0)), side=Vector((0, 0, 1)), along=Vector((1, 0, 0)))
           for x in np.linspace(-BAR_HALF, BAR_HALF, 12)]
    tv, tf = ml.tube(sts, BAR_R, 10)
    part.add(tv, tf, [TAG_BAR] * len(tf))

if NAME in bpy.data.objects:
    bpy.data.objects.remove(bpy.data.objects[NAME], do_unlink=True)
o_, tris_n = ml.make_object(NAME, part, COLL, MAT, tag_attr=ATTR)
o_.parent = rig
o_.modifiers.new("Armature", "ARMATURE").object = rig
meshes = {NAME: ml.world_mesh(o_, True), BUST: (BV, BF), "body": (KV, KF)}
for extra in ("SE_BustierFur", "SE_BustierFurCards"):
    if bpy.data.objects.get(extra):
        meshes[extra] = ml.world_mesh(bpy.data.objects[extra], True)
own, pairs = ml.crossings(meshes, against=[NAME])
FV = ml.world_mesh(o_, True)[0]
clear = min((p - BT.find_nearest(p)[0]).length for p in FV)
out(f"{NAME}: {tris_n} triangles; knots {report}")
out(f"crossings: self {own}; between {pairs}; nearest the bustier {1000 * clear:.2f} mm")
REPORT.write_text(json.dumps(dict(triangles=tris_n, knots=report, crossings_self=own,
                                  crossings={'+'.join(k): v for k, v in pairs.items()}), indent=1))
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    out("saved", bpy.data.filepath)
