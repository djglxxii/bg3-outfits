"""Pose tests for the Hello Owlie items, after the fact (garment review, 2026-12-06). Never saves.

  blender.cmd --background reference/game/workbench/hello-owlie.blend --python-exit-code 1
      --python tools/check_hello_owlie_poses.py -- item=top|jacket|boots json=<folder> [synthetic=1] [frames=8]

Adapted from tools/check_harlequin_motley_poses.py: the item's pieces each on their own; per pose, vertices > 1.5 mm
inside the visible body, crossings with it, between pieces and within each piece (depth in mm, up to three rest
positions), and the visible body's own self-crossings. The visible body leaves out what the item masks in game: the
jacket item the arms inside the sleeves, the boots the feet (their material.json masks only those). The loops are every animation set that
wears HUM_F (anim_poses.loop_files: the human's and the elf's idle, walk, run and sprint), sampled at `frames` even
times; one JSON per rig, audit-poses-<rig>.json in the folder.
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
ns = {"__name__": "bg3_check_garment"}
exec(open(ROOT / ".claude/skills/bg3-outfit-blender/scripts/check_garment.py").read(), ns)
opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a)
TOP = ["HO_CropTop", "HO_Mascot", "HO_Cutoffs", "HO_PocketEdges", "HO_CoinPocket", "HO_Fly", "HO_Yoke", "HO_BackPockets",
       "HO_Loops", "HO_PocketBags", "HO_Fringe", "HO_Belt", "HO_Buckle", "HO_Eyelets", "HO_Garters", "HO_GarterMetal",
       "HO_Hearts"]
ITEM = opts["item"]
PIECES = {"top": TOP, "jacket": ["HO_Jacket", "HO_JacketMascot", "HO_CropTop", "HO_Cutoffs", "HO_Belt"],
          "boots": ["HO_BootUpper", "HO_BootSole", "HO_BootCord", "HO_BootMascot", "HO_BootFur", "HO_PomPoms"]}[ITEM]
rig = bpy.data.objects["Armature"]
body = next(o for o in bpy.data.objects if o.type == "MESH" and o.name.endswith("_NKD_Body_A_Mesh")
            and not o.name.startswith("live_"))   # HUM_F, or HUM_M on hello-owlie-m.blend (2026-12-07)
BODY = body.name.split("_NKD_")[0]
sc = bpy.context.scene.collection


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
joined.name = "HO_Item_Check"
data = ns["check"](joined.name, poses=False)
print(ns["format_report"](data))
joined.hide_set(True)
joined.hide_render = True

vis = copy(body, "HO_CheckBody")
bm = bmesh.new()
bm.from_mesh(vis.data)
if ITEM == "jacket":            # upperarm + lowerarm masked: the arm inside each sleeve is not drawn
    # by the body's region codes (COLOR_0 green), not a box: the box (.16 < |x| < .50, z > 1.15) also hid the shoulder
    # region (code 30), which the game draws, and with it the back of Body Type 2's armpit coming through the jacket
    # (the user in game, 1.0.0.31, 2026-12-08). Along the arm: 30 shoulder (drawn), 65 upper arm, 80 elbow, 58 forearm
    # (hidden: under the sleeve), 95 hand (drawn) [measured, HUM_F and HUM_M, centroids out from the shoulder].
    # Since 1.0.0.32 the jacket masks `Shoulders` (30) too, as Larian's clothing does: the region lies wholly under the
    # jacket on both bodies, and it was its skin, half on the shoulder twist bone, that came through
    sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
    import meshlib as ml_
    code = ml_.body_region_codes(body, 65)
    hid = {i for i, c in enumerate(code) if any(abs(c - h) <= 2.5 for h in (30, 65, 80, 58))}
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.index in hid for v in f.verts)], context="FACES")
if ITEM == "boots":             # the boots mask the feet only (region code 150; art/material.json)
    sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
    import meshlib as ml_
    code = ml_.body_region_codes(body, 150)
    hid = {i for i, c in enumerate(code) if any(abs(c - h) <= 2.5 for h in (150,))}
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.index in hid for v in f.verts)], context="FACES")
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
bm.to_mesh(vis.data)
bm.free()
cnt = {}
for p in vis.data.polygons:
    for ek in p.edge_keys:
        cnt[ek] = cnt.get(ek, 0) + 1
EDGE = {p.index for p in vis.data.polygons if any(cnt[ek] == 1 for ek in p.edge_keys)}
print(f"OUT visible body faces {len(vis.data.polygons)}, on open edges {len(EDGE)}")

up, forward, lateral = ns["_axes"](rig)
b = rig.data.bones


def arm_axis(side, toward):
    d = (b["Elbow_" + side].head_local - b["Shoulder_" + side].head_local).normalized()
    return d.cross(toward).normalized()


POSES = {"rest": []}
if opts.get("synthetic"):
    POSES.update(ns["_poses"](rig))
    spine = ("Spine1_M", "Spine2_M", "Chest_M")
    POSES.update({
        "arms-up-100": [("Shoulder_L", arm_axis("L", up), 100), ("Shoulder_R", arm_axis("R", up), 100)],
        "arms-forward-90": [("Shoulder_L", arm_axis("L", forward), 90), ("Shoulder_R", arm_axis("R", forward), 90)],
        "arms-down-20": [("Shoulder_L", arm_axis("L", up), -20), ("Shoulder_R", arm_axis("R", up), -20)],
        "bend-forward-36": [(s_, lateral, -12) for s_ in spine],
        "twist-36": [(s_, up, 12) for s_ in spine],
        "crouch": [("Hip_L", lateral, 75), ("Hip_R", lateral, 75), ("Knee_L", lateral, -110), ("Knee_R", lateral, -110)],
        "kneel": [("Hip_L", lateral, 95), ("Knee_L", lateral, -125), ("Hip_R", lateral, -10), ("Knee_R", lateral, -95)],
        "leg-side-35": [("Hip_L", forward, -35)],
    })
sys.path.insert(0, str(ROOT / "tools"))
import anim_poses  # noqa: E402
_skel = anim_poses.Skeleton(BODY)
RIG_OF = {k: BODY for k in POSES}
NF = int(opts.get("frames", 8))
for _label, _tag, _rig, _path in anim_poses.loop_files(BODY):
    _anim = anim_poses.Animation(_path)
    for _k in range(NF):
        _t = _anim.length * _k / NF
        POSES[f"{_rig}:{_tag}-{_t:.2f}"] = anim_poses.world_deltas(_skel, _anim, _t)
        RIG_OF[f"{_rig}:{_tag}-{_t:.2f}"] = _rig

KEYS = {n: [(round(v.co.x, 6), round(v.co.y, 6), round(v.co.z, 6)) for v in bpy.data.objects[n].data.vertices]
        for n in PIECES}
REST = {n: [bpy.data.objects[n].matrix_world @ v.co for v in bpy.data.objects[n].data.vertices] for n in PIECES}
REST_VIS = [vis.matrix_world @ v.co for v in vis.data.vertices]
TAGS = {}                       # per loop triangle, the face's HQ_Region (self crossings report the region pairs)
for n in PIECES:
    me_ = bpy.data.objects[n].data
    me_.calc_loop_triangles()
    attr = me_.attributes.get("HQ_Region")
    TAGS[n] = [attr.data[t.polygon_index].value if attr else 0 for t in me_.loop_triangles]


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


saved = {pb.name: (pb.rotation_mode, pb.rotation_quaternion.copy(), pb.location.copy(), pb.scale.copy())
         for pb in rig.pose.bones}
pp = rig.data.pose_position
results = {}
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
        BV, BT = evaluated(vis, dg)
        btree = BVHTree.FromPolygons(BV, BT, all_triangles=True)
        me = vis.evaluated_get(dg).to_mesh()
        me.calc_loop_triangles()
        bface = [t.polygon_index for t in me.loop_triangles]
        vis.evaluated_get(dg).to_mesh_clear()
        M = {n: evaluated(bpy.data.objects[n], dg) for n in PIECES}
        T = {n: BVHTree.FromPolygons(V, F, all_triangles=True) for n, (V, F) in M.items()}
        res = {"inside": {}, "body_x": {}, "pieces_x": {}, "self_x": {}}
        bset = [set(t) for t in BT]
        bself = [(i, j) for i, j in btree.overlap(btree) if i < j and not (bset[i] & bset[j])]
        cells = {}
        for i, _ in bself:
            c = tuple(round(x / 0.05) * 0.05 for x in sum((REST_VIS[k] for k in BT[i]), Vector()) / 3)
            cells[c] = cells.get(c, 0) + 1
        res["body_self"] = (len(bself), [(tuple(round(x, 2) for x in c), k)
                                         for c, k in sorted(cells.items(), key=lambda e: -e[1])[:4]])
        for n in PIECES:
            V, F = M[n]
            ins = []
            for i, co in enumerate(V):
                q, nrm, k, _ = btree.find_nearest(co, 0.05)
                if q is not None and bface[k] not in EDGE:
                    o = (co - q).dot(nrm)
                    if o < -0.0015 and -o > 0.5 * (co - q).length:
                        ins.append((o, i))
            if ins:
                worst = min(ins)
                res["inside"][n[3:]] = (len(ins), round(-worst[0] * 1000, 1),
                                        tuple(round(c, 2) for c in REST[n][worst[1]]))
            pairs = T[n].overlap(btree)
            if pairs:
                res["body_x"][n[3:]] = (len(pairs), deepest(V, F, [i for i, _ in pairs], btree),
                                        where(n, [i for i, _ in pairs], M))
            sets = [{KEYS[n][i] for i in t} for t in F]
            selfp = [(i, j) for i, j in T[n].overlap(T[n]) if i < j and not (sets[i] & sets[j])]
            if selfp:
                tp = {}
                for i, j in selfp:
                    key = "-".join(str(t) for t in sorted((TAGS[n][i], TAGS[n][j])))
                    tp[key] = tp.get(key, 0) + 1
                res["self_x"][n[3:]] = (len(selfp), where(n, [i for i, _ in selfp], M), tp)
            for m in PIECES[PIECES.index(n) + 1:]:
                pairs = T[n].overlap(T[m])
                if pairs:
                    d = max(deepest(V, F, [i for i, _ in pairs], T[m]),
                            deepest(M[m][0], M[m][1], [j for _, j in pairs], T[n]))
                    res["pieces_x"][f"{n[3:]} x {m[3:]}"] = (len(pairs), d, where(n, [i for i, _ in pairs], M))
        if isinstance(moves, dict):
            pbs = rig.pose.bones
            res["knee_bend"] = {s: round(math.degrees((pbs["Knee_" + s].head - pbs["Hip_" + s].head).angle(
                pbs["Ankle_" + s].head - pbs["Knee_" + s].head)), 1) for s in "LR"}
        results[name] = res
        print(f"OUT {name}: inside {res['inside']} | body x {res['body_x']} | pieces x {res['pieces_x']} | "
              f"self {res['self_x']} | body self {res['body_self'][0]}")
finally:
    for pb in rig.pose.bones:
        mode, q, loc, scl = saved[pb.name]
        pb.rotation_quaternion, pb.location, pb.scale, pb.rotation_mode = q, loc, scl, mode
    rig.data.pose_position = pp
    bpy.context.view_layer.update()
out_dir = Path(opts["json"])
out_dir.mkdir(parents=True, exist_ok=True)
for _r in sorted(set(RIG_OF.values())):
    with open(out_dir / f"audit-poses-{_r}.json", "w", encoding="utf-8") as fh:
        json.dump({"item": ITEM, "pieces": PIECES, "check": data if _r == BODY else None,
                   "poses": {k: v for k, v in results.items() if RIG_OF[k] == _r or k == "rest"}}, fh, indent=1)
print("WROTE", out_dir)
