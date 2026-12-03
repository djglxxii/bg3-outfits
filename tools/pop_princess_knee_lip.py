"""Pop Princess Mary Janes: a lip under the thigh from the leg piece's top edge (2026-12-03).

The user, on tieflings: "where the lower leg joins with the knee you can see a very thin line/gap separating the two".
The shoes draw Sock Hop's leg piece (SH_Leg_Skin, cut from Body Type 1) on every HUM_F race; tieflings get it on their
own skin (the builder's skin twin) but their knee edge is not Body Type 1's: 0.2-1.5 mm off it (median 0.5 mm, mostly
inward at the inner knee), so the piece's rim stands proud of her thigh. The Sock Hop dress hid the knee; the Pop
Princess skirt doesn't. This adds PP_KneeLip (meshlib.skin_lip): from the piece's top edge, rows tucked under the thigh,
so the gap shows skin. Exported with the leg piece (tools/export_pop_princess.py, "Skin").

Reports, per lip row: depth under Body Type 1's drawn thigh at rest and the least over the game's loops; and on the
tiefling body (reference/game/bodies/TIF_F, at rest): how far her knee edge is from the piece-and-lip surface, and the
rows' depth under her thigh.

  blender.cmd --background reference/game/workbench/pop-princess.blend --python-exit-code 1
      --python tools/pop_princess_knee_lip.py -- [--save] [loops=run,sprint,...] [step=0.1]
"""
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import anim_poses  # noqa: E402
import cloth_cover as cc  # noqa: E402
import meshlib as ml  # noqa: E402
import skinlib as sk  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opts = dict(a.split("=", 1) for a in ARGS if "=" in a and not a.startswith("--"))
HIDDEN = (150.5, 36, 15)        # the shoes' masks: feet, shins, knees (art/material.json mask_slots)
LOOPS = dict(idle="IDLE_Still_Peace_01", walk="LOCO_Walk_F_Peace_01", run="LOCO_Run_F_Peace_01",
             sprint="LOCO_Sprint_F_Combat_01")
DEFAULT_LOOPS = "idle,walk,run,sprint,sneak,sneak_walk,jump,landing,fall,pick_up,corpse,sit_ground"
REPORT = ROOT / "projects/pop-princess/review/knee-lip.json"
rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
piece = bpy.data.objects["SH_Leg_Skin"]
GROUPS = [g.name for g in body.vertex_groups]


def bind(o, W):
    W = np.array(W)
    order = np.argsort(-W, axis=1)
    for i in range(len(W)):
        W[i, order[i, 4:]] = 0
    W[W < .004] = 0
    W /= W.sum(1, keepdims=True)
    for j, n in enumerate(GROUPS):
        sel = np.flatnonzero(W[:, j] > 0)
        if len(sel):
            vg = o.vertex_groups.new(name=n)
            for i in sel:
                vg.add([int(i)], float(W[i, j]), "REPLACE")
    o.parent = rig
    o.matrix_parent_inverse = rig.matrix_world.inverted()
    o.modifiers.new("Armature", "ARMATURE").object = rig


lip, info = ml.skin_lip(piece, body, HIDDEN, bind, "PP_KneeLip", collection="PP_ShoesItem")
print("OUT lip", info)
ROWS = np.arange(info["vertices"]) % (len(info["depth_mm"]) + 1)

BONES = [b.name for b in rig.data.bones]
IX = {b: k for k, b in enumerate(BONES)}


def load(o):
    me = o.data
    me.calc_loop_triangles()
    P = np.array([tuple(o.matrix_world @ v.co) for v in me.vertices])
    T = np.array([t.vertices[:] for t in me.loop_triangles])
    names = {g.index: g.name for g in o.vertex_groups}
    W = np.zeros((len(P), len(BONES)))
    for v in me.vertices:
        for g in v.groups:
            if names[g.group] in IX and g.weight > 0:
                W[v.index, IX[names[g.group]]] = g.weight
    W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
    return dict(P=P, T=T, W=W)


L, B = load(lip), load(body)
CODE = ml.body_region_codes(body, 150)
hid = np.any([np.abs(CODE - c) <= 2.5 for c in HIDDEN], axis=0)
BT = B["T"][~hid[B["T"]].all(1)]


def depth(P, V, T, q):
    """Signed depth of points q under the surface (V, T): + inside (against the face normal)."""
    tr = BVHTree.FromPolygons([tuple(p) for p in V], [tuple(t) for t in T], all_triangles=True)
    out = []
    for x in q:
        hit, n, k, d = tr.find_nearest(Vector(x))
        out.append(d if (Vector(x) - hit).dot(n) < 0 else -d)
    return np.array(out)


for o in bpy.data.objects:
    for m in o.modifiers:
        m.show_viewport = False
POSES = {"rest": None}
skel = anim_poses.Skeleton("HUM_F")
for tag in opts.get("loops", DEFAULT_LOOPS).split(","):
    an = anim_poses.Animation(ROOT / f"reference/game/anims/HUM_F_Rig_DFLT_{LOOPS[tag]}.dae" if tag in LOOPS else
                              cc.BULK / f"HUM_F_Rig_DFLT_{cc.ANIMS[tag]}.dae")
    step = float(opts.get("step", 0.1)) * (5 if tag == "idle" else 1)
    for t in np.arange(0, an.length, step):
        POSES[f"{tag}-{t:.2f}"] = (an, float(t))
PL = load(piece)


def tree(P, T):
    return BVHTree.FromPolygons([tuple(p) for p in P], [tuple(t) for t in T], all_triangles=True)


DEEP = L["T"][(ROWS[L["T"]] > 0).all(1)]          # the lip's triangles with no corner on the piece's edge
rows, cross, rest = {}, {}, {}
for name, v in POSES.items():
    X = np.array([np.eye(4)] * len(BONES)) if v is None else sk.game_mats(anim_poses.world_deltas(skel, *v), BONES)
    Vl, Vb, Vp = sk.deform(L["P"], L["W"], X), sk.deform(B["P"], B["W"], X), sk.deform(PL["P"], PL["W"], X)
    tb = tree(Vb, BT)
    for key, tr in (("lip", tree(Vl, L["T"])), ("lip_off_the_edge", tree(Vl, DEEP)), ("leg_piece", tree(Vp, PL["T"]))):
        f = set(tr.overlap(tb))
        if name == "rest":
            rest[key] = f
            continue
        f -= rest[key]
        c = cross.setdefault(key, dict(poses=0, most=0, at=None, loops=set()))
        if f:
            c["poses"] += 1
            c["loops"].add(name.split("-")[0])
            if len(f) > c["most"]:
                c["most"], c["at"] = len(f), name
            if key != "leg_piece":
                src = L["T"] if key == "lip" else DEEP
                for i, _ in f:
                    q = L["P"][src[i]].mean(0)
                    cell = ("front" if q[1] < -0.04 else "back" if q[1] > 0.0 else "side")
                    c.setdefault("where", {})
                    c["where"][cell] = c["where"].get(cell, 0) + 1
    if name == "rest":
        d = depth(None, Vb, BT, Vl)
        for r in range(1, len(info["depth_mm"]) + 1):
            rows[r] = [round(float(d[ROWS == r].min()) * 1000, 2), round(float(d[ROWS == r].max()) * 1000, 2)]
for c in cross.values():
    c["loops"] = sorted(c["loops"])
print("OUT new crossings with the drawn body over", len(POSES) - 1, "poses:", cross)
print("OUT Body Type 1 at rest, rows under the drawn thigh (mm):", rows)

# the tiefling body at rest
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(ROOT / "reference/game/bodies/TIF_F/TIF_F_NKD_Body_A.gltf"))
tif = next(o for o in bpy.data.objects if o not in before and o.type == "MESH" and "NKD" in o.name and "LOD" not in o.name)
tme = tif.data
tme.calc_loop_triangles()
TV = np.array([tuple(tif.matrix_world @ v.co) for v in tme.vertices])
TT = np.array([t.vertices[:] for t in tme.loop_triangles])
tcode = ml.body_region_codes(tif, 150)
thid = np.any([np.abs(tcode - c) <= 2.5 for c in HIDDEN], axis=0)
TB = TT[~thid[TT].all(1)]
count = {}
ids = {}
weld = np.array([ids.setdefault(tuple(np.round(p, 5)), len(ids)) for p in TV])
side = {}
for t in TT:
    h = bool(thid[t].all())
    for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
        side.setdefault((min(weld[a], weld[b]), max(weld[a], weld[b])), set()).add(h)
edge = sorted({int(i) for k, s in side.items() if s == {True, False} for i in k})
first = {}
for i, w in enumerate(weld):
    first.setdefault(int(w), i)
EV = np.array([TV[first[w]] for w in edge])
EV = EV[(EV[:, 2] > 0.25) & (EV[:, 2] < 0.6)]
pl = PL
surf = BVHTree.FromPolygons([tuple(p) for p in np.vstack([pl["P"], L["P"]])],
                            [tuple(t) for t in np.vstack([pl["T"], L["T"] + len(pl["P"])])], all_triangles=True)
gap = np.array([surf.find_nearest(Vector(p))[3] for p in EV]) * 1000
bare = BVHTree.FromPolygons([tuple(p) for p in pl["P"]], [tuple(t) for t in pl["T"]], all_triangles=True)
gap0 = np.array([bare.find_nearest(Vector(p))[3] for p in EV]) * 1000
td = depth(None, TV, TB, L["P"])
tif_rows = {r: [round(float(td[ROWS == r].min()) * 1000, 2), round(float(td[ROWS == r].max()) * 1000, 2)]
            for r in range(1, len(info["depth_mm"]) + 1)}
tif_report = dict(edge_places=len(EV), to_piece_only_mm=[round(float(np.median(gap0)), 2), round(float(gap0.max()), 2)],
                  to_piece_and_lip_mm=[round(float(np.median(gap)), 2), round(float(gap.max()), 2)],
                  rows_depth_under_her_thigh_mm=tif_rows)
print("OUT Tiefling Female at rest:", tif_report)
bpy.data.objects.remove(tif, do_unlink=True)
for o in [o for o in bpy.data.objects if o not in before]:
    bpy.data.objects.remove(o, do_unlink=True)
for o in bpy.data.objects:
    for m in o.modifiers:
        m.show_viewport = True
REPORT.write_text(json.dumps(dict(lip=info, body_type_1_rest_depth_mm=rows, new_crossings=cross, tiefling=tif_report, poses=len(POSES) - 1), indent=1) + "\n",
                  encoding="utf-8", newline="\n")
print("OUT wrote", REPORT.relative_to(ROOT))
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
