"""Pose tests for the skinned boots over the footless stocking. Never saves.
- check_garment on the five pieces joined (structure, weights, rest fit), no poses;
- per pose (check_garment's eight plus ankle and toe bends): boot vertices more than 1.5 mm inside
  (a) the visible bare leg (body minus its feet hide region) and (b) the visible leg plus the whole
  stocking (DOR_Stockings, footless since 2026-11-17, on its own skin);
  crossings between and within boot pieces; the left toe tip's height change (sign check).
Args: json=<path> [pieces=A,B,...] (default the lace-up boots' five; the first is the upper, whose toe tip and
heel are tracked; pieces=DOR_RedBootUpper,DOR_RedBootSole checks Dorothy's Red Boots) [body=HUM_FS] (the
body prefix: HUM_FS on the Body Type 2 workbench, dorothy-fs.blend) [anims=tag:<LSLib DAE>,...] [anim_step=0.1]
(frames of the body's own loops every anim_step seconds, tools/anim_poses.py: a gnome's run flexes the ankle up
45 degrees from bind and her sprint 32, Body Type 1's run 19, where the synthetic bends stop at 25; gnome plan §9)
  blender.cmd --background reference/game/workbench/dorothy.blend --python-exit-code 1
      --python tools/check_dorothy_boot_poses.py -- json=<path>
Moved from a session scratchpad into tools/ for the clothes redo (2026-11-18): the redo's stage 3a gate
asks for this check to come out unchanged with the v2 stocking skinned (projects/dorothy-boots/review/
boot-pose-check.json holds the result with the v1 stocking)."""
import json
import math
import sys
from pathlib import Path

import bpy
import bmesh
from mathutils import Quaternion, Vector
from mathutils.bvhtree import BVHTree

ns = {"__name__": "bg3_check_garment"}
exec(open(r"C:\src\Outfits\.claude\skills\bg3-outfit-blender\scripts\check_garment.py").read(), ns)
opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a)
PIECES = opts["pieces"].split(",") if "pieces" in opts else [
    "DOR_BootUpper", "DOR_BootSole", "DOR_BootFacings", "DOR_BootEyelets", "DOR_BootLaces"]


def short(n):
    return n[8:] if n.startswith("DOR_Boot") else n[4:]
FEET = 150.5
rig = bpy.data.objects["Armature"]
body = bpy.data.objects[opts.get("body", "HUM_F") + "_NKD_Body_A_Mesh"]
scene_coll = bpy.context.scene.collection


def copy(o, name):
    c = o.copy()
    c.data = o.data.copy()
    c.name = name
    scene_coll.objects.link(c)
    c.hide_set(False)
    return c


def select_only(objs, active):
    for o in bpy.context.view_layer.objects:
        o.select_set(o in objs)
    bpy.context.view_layer.objects.active = active


# 1. the standard report on the joined pieces
copies = [copy(bpy.data.objects[n], n + "_chk") for n in PIECES]
select_only(copies, copies[0])
bpy.ops.object.join()
joined = bpy.context.view_layer.objects.active
joined.name = "DOR_Boots_Check"
data = ns["check"](joined.name, poses=False)
print(ns["format_report"](data))

# 2. the visible bare leg: the body without faces wholly in the feet region
leg = copy(body, "DOR_CheckLeg")
col = leg.data.color_attributes["Color"]          # mesh API colours are linear, as the probes read them;
feet = {p.index for p in leg.data.polygons        # bmesh byte colours are sRGB, so test here
        if all(abs(col.data[li].color[1] * 255 - FEET) < 2.5 for li in p.loop_indices)}
print("OUT feet faces removed from the check leg:", len(feet))
bm = bmesh.new()
bm.from_mesh(leg.data)
bm.faces.ensure_lookup_table()
gone = [f for f in bm.faces if f.index in feet]
bmesh.ops.delete(bm, geom=gone, context="FACES")
bm.to_mesh(leg.data)
bm.free()

# 3. the stocking, whole (footless: all of it is visible) on its own skin from skin_dorothy_outfit.py,
#    joined with the leg
st = copy(bpy.data.objects["DOR_Stockings"], "DOR_CheckStocking")
print("OUT stocking modifiers:", [m.type for m in st.modifiers], "groups", len(st.vertex_groups),
      "lowest z", round(min((st.matrix_world @ v.co).z for v in st.data.vertices), 4))
legst = copy(leg, "DOR_CheckLegStocking")
select_only([legst, st], legst)
bpy.ops.object.join()

def boundary_faces(o):
    count = {}
    for p in o.data.polygons:
        for ek in p.edge_keys:
            count[ek] = count.get(ek, 0) + 1
    return {p.index for p in o.data.polygons if any(count[ek] == 1 for ek in p.edge_keys)}


BOUNDARY = {o.name: boundary_faces(o) for o in (leg, legst)}
print("OUT cut-edge faces:", {k: len(v) for k, v in BOUNDARY.items()})

# 4. poses
up, forward, lateral = ns["_axes"](rig)
poses = {"rest": []}
poses.update(ns["_poses"](rig))
poses.update({
    "ankle-up-20": [("Ankle_L", lateral, 20), ("Ankle_R", lateral, 20)],
    "ankle-down-30": [("Ankle_L", lateral, -30), ("Ankle_R", lateral, -30)],
    "toe-off": [("Ankle_L", lateral, -15), ("Toes_L", lateral, 30), ("Ankle_R", lateral, -15), ("Toes_R", lateral, 30)],
    "toes-up-35": [("Toes_L", lateral, 35), ("Toes_R", lateral, 35)],
    "toes-up-40": [("Toes_L", lateral, 40), ("Toes_R", lateral, 40)],
    "ankle-up-25": [("Ankle_L", lateral, 25), ("Ankle_R", lateral, 25)],
    "ankle-roll-15": [("Ankle_L", forward, 15), ("Ankle_R", forward, -15)],
    "ankle-roll-out-12": [("Ankle_L", forward, -12), ("Ankle_R", forward, 12)],
    "kneel-ish": [("Hip_L", lateral, 90), ("Knee_L", lateral, -110), ("Ankle_L", lateral, -25)],
})
if "anims" in opts:
    import numpy as np
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import anim_poses
    _skel = anim_poses.Skeleton(opts.get("body", "HUM_F"))
    for _item in opts["anims"].split(","):
        _tag, _path = _item.split(":", 1)
        _anim = anim_poses.Animation(Path(_path))
        for _t in np.arange(0, _anim.length, float(opts.get("anim_step", 0.1))):
            poses[f"{_tag}-{_t:.2f}"] = anim_poses.world_deltas(_skel, _anim, float(_t))
upper = bpy.data.objects[PIECES[0]]
tip = max((i for i, v in enumerate(upper.data.vertices) if v.co.x > 0), key=lambda i: upper.data.vertices[i].co.y)
heel = min((i for i, v in enumerate(upper.data.vertices) if v.co.x > 0), key=lambda i: upper.data.vertices[i].co.y)


def evaluated(o, dg):
    e = o.evaluated_get(dg)
    m = e.to_mesh()
    m.calc_loop_triangles()
    V = [o.matrix_world @ v.co for v in m.vertices]
    T = [tuple(t.vertices) for t in m.loop_triangles]
    e.to_mesh_clear()
    return V, T


KEYS = {n: [(round(v.co.x, 6), round(v.co.y, 6), round(v.co.z, 6)) for v in bpy.data.objects[n].data.vertices]
        for n in PIECES}


def depth(A, B, treeB):
    """Deepest vertex of A behind B's surface (B's normals face out), within 3 mm, in mm."""
    worst = 0.0
    for p in A[0]:
        q, nrm, _, d = treeB.find_nearest(p, 0.003)
        if q is not None:
            s = (p - q).dot(nrm)
            if s < -worst:
                worst = -s
    return round(worst * 1000, 2)


def crossings(meshes):
    trees = {n: BVHTree.FromPolygons(V, T, all_triangles=True) for n, (V, T) in meshes.items()}
    out = {}
    names = list(meshes)
    for a in names:
        Ta, Ka = meshes[a][1], KEYS[a]
        sets = [{Ka[i] for i in t} for t in Ta]
        n = sum(1 for i, j in trees[a].overlap(trees[a]) if i < j and not (sets[i] & sets[j]))
        if n:
            out[f"{short(a)} self"] = n
        for b in names[names.index(a) + 1:]:
            n = len(trees[a].overlap(trees[b]))
            if n:
                out[f"{short(a)} x {short(b)}"] = (n, max(depth(meshes[a], meshes[b], trees[b]),
                                                    depth(meshes[b], meshes[a], trees[a])))
    return out


saved = {pb.name: (pb.rotation_mode, pb.rotation_quaternion.copy(), pb.location.copy(), pb.scale.copy())
         for pb in rig.pose.bones}
pp = rig.data.pose_position
results = {}
try:
    rig.data.pose_position = "POSE"
    for name, moves in poses.items():
        for pb in rig.pose.bones:
            pb.rotation_mode = "QUATERNION"
            pb.rotation_quaternion = Quaternion((1, 0, 0, 0))
            pb.location = Vector()
            pb.scale = Vector((1, 1, 1))
        if isinstance(moves, dict):                 # a game-loop frame: per-bone world deltas
            anim_poses.apply(rig, moves)
        else:
            for bone, axis, deg in moves:
                ns["_rotate"](rig, bone, axis, deg)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        res = {}
        meshes = {n: evaluated(bpy.data.objects[n], dg) for n in PIECES}
        for label, ref in (("leg", leg), ("leg+stocking", legst)):
            # The visible leg is an open tube (its feet faces are gone): a boot point under the open end
            # is not inside it, so the signed offset only counts against faces off the cut edges, and
            # surface crossings are counted separately.
            tree, _, _ = ns["_world_bvh"](ref, dg)
            edge_faces = BOUNDARY[ref.name]
            per, cross = {}, {}
            deepest = 0.0
            for n in PIECES:
                V, T = meshes[n]
                ins = []
                for co in V:
                    # within 1 cm only: under the leg's open end the nearest face's normal says nothing
                    # (the photo-matched boot's footbed lies 3 cm below it); deeper real pokes also cross
                    q, nrm, k, _ = tree.find_nearest(co, 0.010)
                    if q is not None and k not in edge_faces:
                        o = (co - q).dot(nrm)
                        if o < -0.0015:
                            ins.append(o)
                if ins:
                    per[short(n)] = len(ins)
                    deepest = max(deepest, -min(ins))
                hits = len(BVHTree.FromPolygons(V, T, all_triangles=True).overlap(tree))
                if hits:
                    cross[short(n)] = hits
            res[label] = {"inside": sum(per.values()), "deepest_mm": round(deepest * 1000, 1), "by_piece": per,
                          "crossing_pairs": cross}
        res["crossings"] = crossings(meshes)
        V = meshes[PIECES[0]][0]
        res["toe_tip_dz_mm"] = round((V[tip].z - (upper.matrix_world @ upper.data.vertices[tip].co).z) * 1000, 1)
        res["heel_dz_mm"] = round((V[heel].z - (upper.matrix_world @ upper.data.vertices[heel].co).z) * 1000, 1)
        results[name] = res
        L, S = res["leg"], res["leg+stocking"]
        print(f"OUT {name:18s} leg in {L['inside']} ({L['deepest_mm']} mm) x {L['crossing_pairs']}  "
              f"leg+stk in {S['inside']} ({S['deepest_mm']} mm) x {S['crossing_pairs']}  "
              f"boot {res['crossings']}  tip dz {res['toe_tip_dz_mm']} heel dz {res['heel_dz_mm']}")
finally:
    for pb in rig.pose.bones:
        mode, q, loc, sc = saved[pb.name]
        pb.rotation_quaternion, pb.location, pb.scale, pb.rotation_mode = q, loc, sc, mode
    rig.data.pose_position = pp
    bpy.context.view_layer.update()
if "json" in opts:
    with open(opts["json"], "w", encoding="utf-8") as fh:
        json.dump({"check": data, "poses": results}, fh, indent=2)
