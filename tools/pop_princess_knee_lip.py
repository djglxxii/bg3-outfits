"""Pop Princess Mary Janes: a lip under the thigh from the leg piece's top edge (2026-12-03).

The user, on tieflings: "where the lower leg joins with the knee you can see a very thin line/gap separating the two".
The shoes draw Sock Hop's leg piece (SH_Leg_Skin, cut from Body Type 1) on every HUM_F race; tieflings get it on their
own skin (the builder's skin twin), but their knee edge is not Body Type 1's: 0.2-1.5 mm off it (median 0.5 mm, mostly
inward at the inner knee), so the piece's rim stands proud of her thigh. The Sock Hop dress hid the knee; the Pop
Princess skirt doesn't. This adds PP_KneeLip (meshlib.skin_lip): the thigh's first ring of triangles above the edge,
folded in under it, so the gap shows skin. Exported with the leg piece (tools/export_pop_princess.py, "Skin").

Reports:
- Body Type 1 over the game's loops: how deep each moved-in lip vertex stays under its own body vertex (along the
  deformed normal; the least, and where), and new crossing pairs with the drawn body beside the leg piece's own (the
  lip's include pairs that only touch along the thigh's ring, so its count is never 0: the depth is the measure);
- Tiefling Female at rest (reference/game/bodies/TIF_F): how far her knee edge is from the piece alone and from the
  piece with the lip.

  blender.cmd --background reference/game/workbench/pop-princess.blend --python-exit-code 1
      --python tools/pop_princess_knee_lip.py -- [--save] [inset=1.5] [loops=run,sprint,...] [step=0.1]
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
INSET = float(opts.get("inset", 1.5)) * ml.MM   # [mine]: past the tiefling's 1.3 mm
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
    for j, n in enumerate(GROUPS):
        sel = np.flatnonzero(W[:, j] > 0)
        if len(sel):
            vg = o.vertex_groups.new(name=n)
            for i in sel:
                vg.add([int(i)], float(W[i, j]), "REPLACE")
    o.parent = rig
    o.matrix_parent_inverse = rig.matrix_world.inverted()
    o.modifiers.new("Armature", "ARMATURE").object = rig


lip, info = ml.skin_lip(piece, body, HIDDEN, bind, "PP_KneeLip", inset=INSET, collection="PP_ShoesItem")
print("OUT lip", {k: v for k, v in info.items() if k not in ("inner", "under")}, "moved in:", len(info["inner"]))
INNER, UNDER = np.array(info["inner"]), np.array(info["under"])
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


def tree(P, T):
    return BVHTree.FromPolygons([tuple(p) for p in P], [tuple(t) for t in T], all_triangles=True)


L, B, PL = load(lip), load(body), load(piece)
BN = np.array([tuple(v.normal) for v in body.data.vertices]) @ np.array(body.matrix_world.to_3x3()).T
CODE = ml.body_region_codes(body, 150)
hid = np.any([np.abs(CODE - c) <= 2.5 for c in HIDDEN], axis=0)
BT = B["T"][~hid[B["T"]].all(1)]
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
under = dict(least=9.0, at=None, where_mm=None, rest=None)
cross, rest = {}, {}
for name, v in POSES.items():
    X = np.array([np.eye(4)] * len(BONES)) if v is None else sk.game_mats(anim_poses.world_deltas(skel, *v), BONES)
    Vl, Vb, Vp = sk.deform(L["P"], L["W"], X), sk.deform(B["P"], B["W"], X), sk.deform(PL["P"], PL["W"], X)
    Nb = sk.deform_normals(BN[UNDER], B["W"][UNDER], X)
    d = ((Vb[UNDER] - Vl[INNER]) * Nb).sum(1) / ml.MM
    if name == "rest":
        under["rest"] = [round(float(d.min()), 3), round(float(d.max()), 3)]
    if d.min() < under["least"]:
        under["least"], under["at"] = round(float(d.min()), 3), name
        under["where_mm"] = [round(float(c) * 1000) for c in L["P"][INNER[int(np.argmin(d))]]]
    tb = tree(Vb, BT)
    for key, tr in (("lip", tree(Vl, L["T"])), ("leg_piece", tree(Vp, PL["T"]))):
        f = set(tr.overlap(tb))
        if name == "rest":
            rest[key] = f
            continue
        f -= rest[key]
        c = cross.setdefault(key, dict(poses=0, most=0, at=None))
        if f:
            c["poses"] += 1
            if len(f) > c["most"]:
                c["most"], c["at"] = len(f), name
print("OUT Body Type 1: moved-in lip vertices under their body vertex (mm):", under)
print("OUT new crossings with the drawn body over", len(POSES) - 1, "poses:", cross)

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
ids = {}
weld = np.array([ids.setdefault(tuple(np.round(p, 5)), len(ids)) for p in TV])
side = {}
for t in TT:
    h = bool(thid[t].all())
    for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
        side.setdefault((min(weld[a], weld[b]), max(weld[a], weld[b])), set()).add(h)
first = {}
for i, w in enumerate(weld):
    first.setdefault(int(w), i)
EV = np.array([TV[first[w]] for w in sorted({int(i) for k, s in side.items() if s == {True, False} for i in k})])
EV = EV[(EV[:, 2] > 0.25) & (EV[:, 2] < 0.6)]
both = tree(np.vstack([PL["P"], L["P"]]), np.vstack([PL["T"], L["T"] + len(PL["P"])]))
alone = tree(PL["P"], PL["T"])
gap = np.array([both.find_nearest(Vector(p))[3] for p in EV]) / ml.MM
gap0 = np.array([alone.find_nearest(Vector(p))[3] for p in EV]) / ml.MM
TB = TT[~thid[TT].all(1)]


def see_through(meshes, rays=200):
    """Rays at her knee edge from outside (within 75 degrees of the leg's outward direction), back faces culled as the
    game culls them: the count whose first front face is not within 3 mm of the aimed point, i.e. that pass through the
    seam."""
    V = np.vstack([m[0] for m in meshes])
    T, off = [], 0
    for P, Tm in meshes:
        T.append(Tm + off)
        off += len(P)
    T = np.vstack(T)
    tr = tree(V, T)
    rng = np.random.default_rng(1)
    centre = {s: EV[EV[:, 0] * s > 0].mean(0) for s in (1, -1)}
    through = total = 0
    for p in EV:
        out = p - centre[np.sign(p[0])]
        out[2] = 0
        out /= np.linalg.norm(out)
        for _ in range(rays // 10):
            d = rng.normal(size=3)
            d /= np.linalg.norm(d)
            if d @ out < np.cos(np.radians(75)):
                d = d - 2 * min(0.0, d @ out) * out
                if d @ out < np.cos(np.radians(75)):
                    continue
            for aim in (p, p + rng.uniform(-1.5, 1.5, 3) * ml.MM):
                total += 1
                o, ray = Vector(aim + d * 0.2), Vector(-d)
                for _ in range(8):
                    hit, n, k, dist = tr.ray_cast(o, ray)
                    if hit is None:
                        through += 1
                        break
                    if n.dot(ray) < 0:              # a front face: what she shows there
                        through += int((np.array(hit) - aim) @ (np.array(hit) - aim) > (3 * ml.MM) ** 2)
                        break
                    o = hit + ray * 1e-6             # a back face: culled, the ray goes on
    return through, total


tb_alone = see_through([(TV, TB), (PL["P"], PL["T"])])
tb_both = see_through([(TV, TB), (PL["P"], PL["T"]), (L["P"], L["T"])])
hb_alone = see_through([(B["P"], BT), (PL["P"], PL["T"])])
tif_report = dict(edge_places=len(EV), to_piece_alone_mm=[round(float(np.median(gap0)), 2), round(float(gap0.max()), 2)],
                  to_piece_and_lip_mm=[round(float(np.median(gap)), 2), round(float(gap.max()), 2)],
                  rays_through_seam=dict(tiefling_piece_alone=tb_alone, tiefling_with_lip=tb_both,
                                         body_type_1_piece_alone=hb_alone))
print("OUT Tiefling Female at rest, her knee edge:", tif_report)
for o in [o for o in bpy.data.objects if o not in before]:
    bpy.data.objects.remove(o, do_unlink=True)
for o in bpy.data.objects:
    for m in o.modifiers:
        m.show_viewport = True
REPORT.write_text(json.dumps(dict(lip={k: v for k, v in info.items() if k not in ("inner", "under")}, inset_mm=INSET / ml.MM,
                                  body_type_1_under=under, new_crossings=cross, tiefling=tif_report,
                                  poses=len(POSES) - 1), indent=1) + "\n", encoding="utf-8", newline="\n")
print("OUT wrote", REPORT.relative_to(ROOT))
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
