"""Santa's Enchantress Outfit, stage 4: skin weights for the knee boots, stockings and their trims (HUM_F,
projects/santa-enchantress-boots).

Run after the create scripts (tools/create_santa_enchantress_boots.py, _boot_fur.py, _boot_fur_cards.py,
_stocking_bows.py), which rebuild the pieces and so drop their weights:

  blender.cmd --background reference/game/workbench/santa-enchantress.blend --python-exit-code 1
      --python tools/skin_santa_enchantress_boots.py -- [--save]

Method: Harlequin's boots (tools/skin_harlequin_boots.py, passed in game), the boot raised to the knee as Dragon
Officer's knee boots (rigid from the knee over a reshaped lower leg, passed in game) and Checkmate's (study only: its
whole boot on the knee bone, no ankle or toe bones):
- the boot, its sole, heel, strap, buckle and zip: one rigid thing on the shin 80% (Knee_*) and the foot 20% (Ankle_*),
  each side by the sign of x; the boot's fur cuff (tags 110, 111) on the same;
- the stocking: the body's own weights read on the reshaped leg (boots-form.npz), made the boot's below Z0 and blended
  back to the body's by Z1, Z0 under the rim so the stocking moves with the boot inside it and with the knee above it;
- the leg skin (SE_Leg_Skin, the item's skin mesh since 1.0.0.2: the leg form above the shaft, collection SE_BootsSkin):
  the stocking's field, as the stocking;
- the stocking's fur band (112, 113): the stocking's weights where it lies, smoothed round the band so its 10 mm move as
  one; the fur cards: the fur's at their roots; the bows: the band's under each vertex; the bells: rigid on the knot's.
"""
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402
import skinlib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
SOLE = -0.00676
RIGID = ["SE_BootUpper", "SE_BootSole", "SE_BootStrap", "SE_BootBuckle", "SE_BootZip"]
STOCKING, COLL, FORM_OBJ = "SE_Stocking", "SE_BootsItem", "SE_Leg_Form"
FUR, CARDS, BOWS, BELLS = "SE_BootFur", "SE_BootFurCards", "SE_StockingBows", "SE_StockingBells"
SHIN, FOOT = 1.0, 0.0           # a knee boot: all on the shin, as Dragon Officer's (passed in game; its note: on a tall
                                # shaft 20% of the ankle's turn moves the rim cm against the calf; loop check v1 here)
Z0, Z1 = 0.455, 0.53            # rigid below Z0 (the rim 0.482-0.489), the body's own from Z1 [mine]
CUFF_TAGS, BAND_TAGS = (110, 111), (112, 113)

rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
listed = {o.name for o in bpy.data.collections[COLL].objects if o.type == "MESH"}
want = set(RIGID) | {STOCKING, FORM_OBJ, FUR, CARDS, BOWS, BELLS}
assert listed == want, f"{COLL} holds {sorted(listed)}, expected {sorted(want)}"


def rigid_w(p):
    s = "L" if p.x > 0 else "R"
    return {f"Knee_{s}": SHIN, f"Ankle_{s}": FOOT} if FOOT > 0 else {f"Knee_{s}": 1.0}


for name in RIGID:
    o = bpy.data.objects[name]
    V = sl.world_verts(o)
    assert all(abs(p.x) > 0.02 for p in V), f"{name}: a vertex within 2 cm of the middle"
    sl.bind(o, rig, [rigid_w(p) for p in V])
    print(f"OUT {name}: {len(V)} vertices on Knee {SHIN} + Ankle {FOOT}, by side")

# ---- the stocking on the reshaped leg
BW, BV = sl.vertex_weights(body), sl.world_verts(body)
FP = np.load(ROOT / "reference/game/workbench/build-santa-enchantress/boots-form.npz")["P"]
assert len(FP) == len(BV), "boots-form.npz is not this body's: rerun the create script"
CODE = ml.body_region_codes(body)
wb = []
for i, (p, w) in enumerate(zip(BV, BW)):
    t = float(ml.smoothstep_array(Z0, Z1, [p.z])[0])
    out = {b: x * t for b, x in w.items()}
    for k, v in rigid_w(p).items():
        out[k] = out.get(k, 0.0) + v * (1 - t)
    wb.append(out)
FV = [Vector(p) for p in FP]
src = sl.SkinSource(body, lambda tri, c: all(abs(BV[i].x) > 0.004 and BV[i].z < 0.97 and abs(CODE[i] - 150) > 2 for i in tri.vertices),
                    wb, FV)
st = bpy.data.objects[STOCKING]
SV = sl.world_verts(st)
sw = [sl.finish(src.weights_at(p)) for p in SV]
wrong = sum(1 for p, w in zip(SV, sw) if any(b.endswith("_R" if p.x > 0 else "_L") for b in w))
assert wrong == 0, f"{wrong} stocking vertices took the other leg's weights"
sl.bind(st, rig, sw)
print("OUT", str(sl.summary(st, sw))[:300])

# ---- the leg skin (the item's skin mesh since 1.0.0.2; the user, 1.0.0.1: "the shin skin is clipping through the front of
# the boots"): the body's own knee (z 0.364-0.542, all on Knee_*) was drawn unreshaped inside the shaft, which is built
# round the reshaped leg. The boots now hide the knees too, and SE_Leg_Skin draws the reshaped knee in its place: the
# leg form's faces from SKIN_CUT up (under the fur cuff, which covers 0.423-0.506; inside the shaft nothing need be
# drawn: the form's calf crosses the shaft's back at z 0.30-0.45), pulled SKIN_IN behind the stocking where it lies
# within it, on the stocking's weights field (the body's own Knee_* there, as the join with the thighs needs).
SKIN_CUT, SKIN_IN, SKIN_NAME, SKIN_COLL = 0.480, 0.0012, "SE_Leg_Skin", "SE_BootsSkin"
import bmesh  # noqa: E402
lf = bpy.data.objects[FORM_OBJ]
old = bpy.data.objects.get(SKIN_NAME)
if old is not None:
    bpy.data.objects.remove(old, do_unlink=True)
sk = lf.copy()
sk.data = lf.data.copy()
sk.name = sk.data.name = SKIN_NAME
for m in list(sk.modifiers):
    sk.modifiers.remove(m)
coll_ = bpy.data.collections.get(SKIN_COLL) or bpy.data.collections.new(SKIN_COLL)
if coll_.name not in bpy.context.scene.collection.children:
    bpy.context.scene.collection.children.link(coll_)
coll_.objects.link(sk)
sk.parent = None
sk.matrix_world = lf.matrix_world.copy()
bm = bmesh.new()
bm.from_mesh(sk.data)
M = sk.matrix_world
bmesh.ops.delete(bm, geom=[f for f in bm.faces if max((M @ v.co).z for v in f.verts) < SKIN_CUT], context="FACES")
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
bm.to_mesh(sk.data)
bm.free()
st_tree0 = BVHTree.FromPolygons(sl.world_verts(st), [tuple(p.vertices) for p in st.data.polygons])
Mi = sk.matrix_world.inverted()
pulled = 0
for v in sk.data.vertices:
    p = sk.matrix_world @ v.co
    q, n_, f_, d_ = st_tree0.find_nearest(p)
    if q is None or d_ > 0.01:
        continue
    out_ = (p - q).dot(n_)              # + outside the stocking
    fade = 1.0 - float(ml.smoothstep_array(0.505, 0.525, [p.z])[0])   # none at the join with the thighs (z 0.542):
    if out_ > -SKIN_IN and fade > 0:                                   # the stocking crossed it at 0.446-0.499 only
        v.co = Mi @ (p - n_ * (out_ + SKIN_IN) * fade)
        pulled += 1
LFV = sl.world_verts(sk)
lw = [sl.finish(src.weights_at(p)) for p in LFV]
wrong = sum(1 for p, w in zip(LFV, lw) if any(b.endswith("_R" if p.x > 0 else "_L") for b in w))
assert wrong == 0, f"{wrong} leg skin vertices took the other leg's weights"
sl.bind(sk, rig, lw)
print(f"OUT {SKIN_NAME}: {len(sk.data.vertices)} vertices, {len(sk.data.polygons)} faces from z {SKIN_CUT}, {pulled} pulled "
      f"{SKIN_IN * 1000:.1f} mm behind the stocking;", str(sl.summary(sk, lw))[:200])

top = max(p.z for n in RIGID for p in sl.world_verts(bpy.data.objects[n]))
worst = 0.0
for p, w in zip(SV, sw):
    if p.z < top + 0.002:
        want_ = rigid_w(p)
        worst = max(worst, max(abs(w.get(k, 0.0) - want_.get(k, 0.0)) for k in set(want_) | set(w)))
print(f"OUT the boot's rim at z {top:.4f}; the stocking's largest difference from the boot's weights up to there {worst:.4f}")

# ---- the fur: the cuff on the boot's weights, the band on the stocking's, smoothed round the band
ST_T = sl.world_verts(st)
st_tree = BVHTree.FromPolygons(ST_T, [tuple(p.vertices) for p in st.data.polygons])
fo = bpy.data.objects[FUR]
FVw = sl.world_verts(fo)
tags = [d.value for d in fo.data.attributes["SE_Region"].data]
vtag = {}
for poly, tg in zip(fo.data.polygons, tags):
    for i in poly.vertices:
        vtag[i] = tg
CUFF_FREE = top - 0.004                   # the cuff's fold over the rim follows the stocking it lies on
fw = []
for i, p in enumerate(FVw):
    if vtag[i] in CUFF_TAGS and p.z < CUFF_FREE:
        fw.append(rigid_w(p))
    else:                                   # the band, and the cuff's fold above the rim, lying on the stocking
        q, n, f, d = st_tree.find_nearest(p)
        tri = st.data.polygons[f]
        acc = {}
        vs = list(tri.vertices)
        wsum = 0.0
        for k in vs:
            wk = 1.0 / max((ST_T[k] - q).length, 1e-5)
            sl.add(acc, sw[k], wk)
            wsum += wk
        fw.append(sl.finish({b: x / wsum for b, x in acc.items()}))
# the band moves as one through its thickness: each band vertex takes the mean of the band's vertices at its height and
# angle, through the section (the section's rows at one column share one weight set)
band_ix = [i for i in range(len(FVw)) if vtag[i] in BAND_TAGS]
P = np.array([tuple(FVw[i]) for i in band_ix])
for side in (1, -1):
    sel = [k for k, i in enumerate(band_ix) if FVw[i].x * side > 0]
    if not sel:
        continue
    c = P[sel].mean(0)
    ang = np.arctan2(P[sel, 1] - c[1], (P[sel, 0] - c[0]) * side)
    bins = np.round(ang / (np.pi / 48)).astype(int)
    groups = {}
    for k, b in zip(sel, bins):
        groups.setdefault(int(b), []).append(k)
    for ks in groups.values():
        acc = {}
        for k in ks:
            sl.add(acc, fw[band_ix[k]], 1.0 / len(ks))
        m = sl.finish(acc)
        for k in ks:
            fw[band_ix[k]] = m
sl.bind(fo, rig, fw)
print(f"OUT {FUR}: cuff {sum(1 for i in range(len(FVw)) if vtag[i] in CUFF_TAGS)} vertices rigid, band {len(band_ix)} on the stocking")

# ---- the fur cards at their roots
co = bpy.data.objects[CARDS]
roots = [Vector(d.vector) for d in co.data.attributes["fur_root"].data]
fur_tree = BVHTree.FromPolygons(FVw, [tuple(p.vertices) for p in fo.data.polygons])
cw = []
for r in roots:
    q, n, f, d = fur_tree.find_nearest(r)
    k = min(fo.data.polygons[f].vertices, key=lambda k: (FVw[k] - q).length)
    cw.append(fw[k])
sl.bind(co, rig, cw)
print(f"OUT {CARDS}: {len(cw)} vertices on their roots' fur weights")

# ---- the bows: the band's weights under each vertex; the bells: rigid on the weights at the knot
band_tree_ix = band_ix
BT = BVHTree.FromPolygons(FVw, [tuple(p.vertices) for p, tg in zip(fo.data.polygons, tags) if tg in BAND_TAGS])
band_polys = [p for p, tg in zip(fo.data.polygons, tags) if tg in BAND_TAGS]


def band_w(p):
    q, n, f, d = BT.find_nearest(p)
    k = min(band_polys[f].vertices, key=lambda k: (FVw[k] - q).length)
    return fw[k]


bo = bpy.data.objects[BOWS]
BOV = sl.world_verts(bo)
bw = [band_w(p) for p in BOV]
sl.bind(bo, rig, bw)
be = bpy.data.objects[BELLS]
BEV = sl.world_verts(be)
knots = {s: max((p for p in BOV if p.x * s > 0), key=lambda p: p.z) for s in (1, -1)}
# the knot: the bow's vertex nearest the top of each bell
lw = {}
for s in (1, -1):
    top_b = max((p for p in BEV if p.x * s > 0), key=lambda p: p.z)
    kn = min((p for p in BOV if p.x * s > 0), key=lambda p: (p - top_b).length)
    lw[s] = band_w(kn)
sl.bind(be, rig, [lw[1 if p.x > 0 else -1] for p in BEV])
print(f"OUT {BOWS}: {len(bw)} vertices per vertex from the band; {BELLS}: rigid on the knot's weights")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
