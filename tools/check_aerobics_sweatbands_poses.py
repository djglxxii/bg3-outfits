"""Pose tests for the skinned Aerobics Headband and Wristbands item (stage 4). Never saves.

  blender.cmd --background reference/game/workbench/aerobics.blend --python-exit-code 1
      [--python tools/skin_aerobics_sweatbands.py] --python tools/check_aerobics_sweatbands_poses.py
      -- json=<path> [poses=a,b,...] [anims=tag:<LSLib DAE>,...] [anim_step=0.1]

Adapted from tools/check_aerobics_footwear_poses.py:
- check_garment on the item's two pieces joined (structure, weights, rest fit), no poses;
- the visible body: the whole HUM_F body (the item masks nothing), doubles merged;
- per pose: band vertices > 1.5 mm inside the visible body (within 1 cm, faces on its open edges excluded), surface
  crossings with it, with the leotard item's pieces (AER_Leotard, AER_Belt, AER_Buckle, AER_Slider: the hands come
  down by the hips), between the two pieces and within each, each with its depth in mm and up to three rest
  positions (2 cm cells);
- the visible body's own self-crossings per pose that touch the arms (a triangle more than 0.30 m out from the
  midline at rest: the forearm and hand into the thigh or hip), to tell the body's residue from the item's;
- per pose and side: the elbow bend, and the hand against the forearm: flexion (+ toward the palm), deviation
  (+ toward the thumb), twist (+ pronation) and Elbow_Twist's own turn about the forearm, degrees from rest
  (skinlib.hand_frame's axes).
The headband is rigid to Head_M, like the head's skin round it, so it keeps its stage-3 fit on every head in every
pose; the head isn't in the workbench and isn't loaded here. Poses: rest, check_garment's eight, the arm moves of
skinlib.body_poses, skinlib.wrist_poses. anims= adds a vanilla loop's frames every anim_step seconds
(tools/anim_poses.py), named <tag>-<t>.
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Quaternion, Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import skinlib as sl  # noqa: E402

ns = sl.check_garment()
opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a and not a.startswith("--"))
PIECES = ["AER_Headband", "AER_Wristband"]
LEOTARD = ["AER_Leotard", "AER_Belt", "AER_Buckle", "AER_Slider"]
ARM_X = 0.30
rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
sc = bpy.context.scene.collection


def short(n):
    return n[4:]


def copy(o, name):
    c = o.copy()
    c.data = o.data.copy()
    c.name = name
    sc.objects.link(c)
    return c


copies = [copy(bpy.data.objects[n], n + "_chk") for n in PIECES]
for o in bpy.context.view_layer.objects:
    o.select_set(o in copies)
bpy.context.view_layer.objects.active = copies[0]
bpy.ops.object.join()
joined = bpy.context.view_layer.objects.active
joined.name = "AER_Sweatbands_Check"
data = ns["check"](joined.name, poses=False)
print(ns["format_report"](data))
joined.hide_set(True)
joined.hide_render = True

vis = copy(body, "AER_CheckBody")
bm = bmesh.new()
bm.from_mesh(vis.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
bm.to_mesh(vis.data)
bm.free()
cnt = {}
for p in vis.data.polygons:
    for ek in p.edge_keys:
        cnt[ek] = cnt.get(ek, 0) + 1
EDGE = {p.index for p in vis.data.polygons if any(cnt[ek] == 1 for ek in p.edge_keys)}
print(f"OUT visible body faces {len(vis.data.polygons)}, on open edges {len(EDGE)}")

POSES = {"rest": []}
POSES.update(sl.standard_poses(rig))
POSES.update({k: v for k, v in sl.body_poses(rig).items() if k.startswith("arms-")})
POSES.update(sl.wrist_poses(rig))
if "poses" in opts:
    POSES = {k: v for k, v in POSES.items() if k in opts["poses"].split(",") or k == "rest"}
if "anims" in opts:
    import numpy as np
    sys.path.insert(0, str(ROOT / "tools"))
    import anim_poses
    _skel = anim_poses.Skeleton("HUM_F")
    for _item in opts["anims"].split(","):
        _tag, _path = _item.split(":", 1)
        _anim = anim_poses.Animation(Path(_path))
        for _t in np.arange(0, _anim.length, float(opts.get("anim_step", 0.1))):
            POSES[f"{_tag}-{_t:.2f}"] = anim_poses.world_deltas(_skel, _anim, float(_t))

KEYS = {n: [(round(v.co.x, 6), round(v.co.y, 6), round(v.co.z, 6)) for v in bpy.data.objects[n].data.vertices]
        for n in PIECES}
REST = {n: [bpy.data.objects[n].matrix_world @ v.co for v in bpy.data.objects[n].data.vertices]
        for n in PIECES + LEOTARD}
REST_VIS = [vis.matrix_world @ v.co for v in vis.data.vertices]
FRAME = {s: sl.hand_frame(rig, s) for s in "LR"}
PRON = {"L": -1.0, "R": 1.0}


def evaluated(o, dg):
    e = o.evaluated_get(dg)
    m = e.to_mesh()
    m.calc_loop_triangles()
    V = [o.matrix_world @ v.co for v in m.vertices]
    T = [tuple(t.vertices) for t in m.loop_triangles]
    e.to_mesh_clear()
    return V, T


def where(n, tris, M):
    pts = {}
    for t in tris:
        c = tuple(round(x * 50) / 50 for x in sum((REST[n][k] for k in M[n][1][t]), Vector()) / 3)
        pts[c] = pts.get(c, 0) + 1
    return [(c, k) for c, k in sorted(pts.items(), key=lambda e: -e[1])[:3]]


def deepest(V, F, tris, tree):
    """Deepest vertex of the given triangles behind the other surface (its normals face out), mm."""
    worst = 0.0
    for i in {i for t in tris for i in F[t]}:
        q, nrm, _, _ = tree.find_nearest(V[i], 0.006)
        if q is not None:
            worst = max(worst, -(V[i] - q).dot(nrm))
    return round(worst * 1000, 1)


pbs = rig.pose.bones


def arm_angles(s):
    """Elbow bend; the hand's flexion, deviation and twist against the forearm; Elbow_Twist's turn. Degrees."""
    F = FRAME[s]
    a, r, p = F["forearm"], F["radial"], F["palm"]
    E = pbs[f"Elbow_{s}"].matrix @ pbs[f"Elbow_{s}"].bone.matrix_local.inverted()
    Ei = E.inverted()
    h = lambda n: Ei @ pbs[f"{n}_{s}"].head                    # the hand's points in the forearm's rest frame
    m = (h("MiddleFinger1") - h("Wrist")).normalized()
    rr = h("IndexFinger1") - h("PinkyFinger1")
    rr = rr - a * rr.dot(a)
    T = Ei @ pbs[f"Elbow_Twist_{s}"].matrix @ pbs[f"Elbow_Twist_{s}"].bone.matrix_local.inverted()
    rt = T.to_3x3() @ r
    rt = rt - a * rt.dot(a)
    about = lambda u, v: math.degrees(math.atan2(u.cross(v).dot(a), u.dot(v)))
    up_, el, wr = (pbs[f"{n}_{s}"].head for n in ("Shoulder", "Elbow", "Wrist"))
    return {"elbow": math.degrees((el - up_).angle(wr - el)),
            "flex": math.degrees(math.atan2(m.dot(p), m.dot(a))), "dev": math.degrees(math.atan2(m.dot(r), m.dot(a))),
            "twist": PRON[s] * about(r, rr), "twist_bone": PRON[s] * about(r, rt)}


saved = {pb.name: (pb.rotation_mode, pb.rotation_quaternion.copy(), pb.location.copy(), pb.scale.copy())
         for pb in rig.pose.bones}
pp = rig.data.pose_position
results = {}
rest_angles = {}
try:
    rig.data.pose_position = "POSE"
    for name, moves in POSES.items():
        for pb in rig.pose.bones:
            pb.rotation_mode = "QUATERNION"
            pb.rotation_quaternion = Quaternion((1, 0, 0, 0))
            pb.location = Vector()
            pb.scale = Vector((1, 1, 1))
        if isinstance(moves, dict):                  # sampled from a game animation
            anim_poses.apply(rig, moves)
        else:
            for bone, axis, deg in moves:
                ns["_rotate"](rig, bone, axis, deg)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        ang = {s: arm_angles(s) for s in "LR"}
        if name == "rest":
            rest_angles = ang
        BV, BT = evaluated(vis, dg)
        btree = BVHTree.FromPolygons(BV, BT, all_triangles=True)
        me = vis.evaluated_get(dg).to_mesh()
        me.calc_loop_triangles()
        bface = [t.polygon_index for t in me.loop_triangles]
        vis.evaluated_get(dg).to_mesh_clear()
        M = {n: evaluated(bpy.data.objects[n], dg) for n in PIECES + LEOTARD}
        T = {n: BVHTree.FromPolygons(V, F, all_triangles=True) for n, (V, F) in M.items()}
        res = {"inside": {}, "body_x": {}, "leotard_x": {}, "pieces_x": {}, "self_x": {}}
        bset = [set(t) for t in BT]
        arm_tri = [any(abs(REST_VIS[k].x) > ARM_X for k in t) for t in BT]
        bself = [(i, j) for i, j in btree.overlap(btree) if i < j and not (bset[i] & bset[j])
                 and (arm_tri[i] or arm_tri[j])]
        cells = {}
        for i, j in bself:
            k = i if arm_tri[i] else j
            c = tuple(round(x / 0.05) * 0.05 for x in sum((REST_VIS[v] for v in BT[k]), Vector()) / 3)
            cells[c] = cells.get(c, 0) + 1
        res["body_self_arms"] = (len(bself), [(tuple(round(x, 2) for x in c), k)
                                              for c, k in sorted(cells.items(), key=lambda e: -e[1])[:4]])
        for n in PIECES:
            V, F = M[n]
            ins = []
            for i, co in enumerate(V):
                q, nrm, k, _ = btree.find_nearest(co, 0.010)
                if q is not None and bface[k] not in EDGE:
                    o = (co - q).dot(nrm)
                    if o < -0.0015 and -o > 0.5 * (co - q).length:
                        ins.append((o, i))
            if ins:
                worst = min(ins)
                res["inside"][short(n)] = (len(ins), round(-worst[0] * 1000, 1),
                                           tuple(round(c, 3) for c in REST[n][worst[1]]))
            pairs = T[n].overlap(btree)
            if pairs:
                res["body_x"][short(n)] = (len(pairs), deepest(V, F, [i for i, _ in pairs], btree),
                                           where(n, [i for i, _ in pairs], M))
            for m in LEOTARD:
                pairs = T[n].overlap(T[m])
                if pairs:
                    res["leotard_x"][f"{short(n)} x {short(m)}"] = (
                        len(pairs), deepest(V, F, [i for i, _ in pairs], T[m]), where(n, [i for i, _ in pairs], M))
            sets = [{KEYS[n][i] for i in t} for t in F]
            selfp = [(i, j) for i, j in T[n].overlap(T[n]) if i < j and not (sets[i] & sets[j])]
            if selfp:
                res["self_x"][short(n)] = (len(selfp), where(n, [i for i, _ in selfp], M))
            for m in PIECES[PIECES.index(n) + 1:]:
                pairs = T[n].overlap(T[m])
                if pairs:
                    d = max(deepest(V, F, [i for i, _ in pairs], T[m]),
                            deepest(M[m][0], M[m][1], [j for _, j in pairs], T[n]))
                    res["pieces_x"][f"{short(n)} x {short(m)}"] = (len(pairs), d, where(n, [i for i, _ in pairs], M))
        res["arms"] = {s: {k: round(v - rest_angles[s][k], 1) for k, v in ang[s].items()} for s in "LR"}
        results[name] = res
        print(f"OUT {name}: arms {res['arms']} | inside {res['inside']} | body x {res['body_x']} | "
              f"leotard x {res['leotard_x']} | pieces x {res['pieces_x']} | self {res['self_x']} | "
              f"body self (arms) {res['body_self_arms'][0]}")
finally:
    for pb in rig.pose.bones:
        mode, q, loc, scl = saved[pb.name]
        pb.rotation_quaternion, pb.location, pb.scale, pb.rotation_mode = q, loc, scl, mode
    rig.data.pose_position = pp
    bpy.context.view_layer.update()
if "json" in opts:
    with open(opts["json"], "w", encoding="utf-8") as fh:
        json.dump({"check": data, "poses": results}, fh, indent=2)
