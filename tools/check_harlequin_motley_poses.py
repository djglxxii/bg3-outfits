"""Pose tests for the skinned Harlequin Motley item (stage 4). Never saves.

  blender.cmd --background reference/game/workbench/harlequin.blend --python-exit-code 1
      [--python tools/skin_harlequin_motley.py] --python tools/check_harlequin_motley_poses.py
      -- json=<path> [poses=a,b,...] [anim=<LSLib DAE> times=t1,t2,... anim_tag=run] [pieces=HQ_Glove]

Adapted from tools/check_dorothy_outfit_poses.py, without its stocking measures:
- check_garment on the item's pieces joined (structure, weights, rest fit), no poses;
- per pose: vertices > 1.5 mm inside the visible body (doubles merged; faces on its open edges excluded), surface
  crossings with it, crossings between pieces and within each piece, each with its depth in mm and up to three
  rest positions (2 cm cells); self crossings also by region pair (HQ_Region: leotard shell 1, band 2, rim 3,
  facing 4);
- the visible body's own self-crossings per pose (body_self), to tell the body's residue from the clothes'.
The leotard masks only separate meshes (underwear, nipple covers, private parts: plan §5.5), so the whole naked
body is visible. anim= adds poses sampled from a vanilla animation (tools/anim_poses.py), named <anim_tag>-<time>.
body=GNO_F (gnome plan stage E, 2026-12-17) checks her fit on reference/game/workbench/harlequin-gno.blend: her body
and her skeleton for the animation (pass her own loops, anim_poses.loop_files("GNO_F")).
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
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))   # check_garment imports dentlib
ns = {"__name__": "bg3_check_garment"}
exec(open(ROOT / ".claude/skills/bg3-outfit-blender/scripts/check_garment.py").read(), ns)
opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a)
PIECES = opts.get("pieces", "HQ_Motley,HQ_Piping,HQ_Straps,HQ_Hardware,HQ_Garter,HQ_Choker").split(",")   # pieces=HQ_Glove for the glove
rig = bpy.data.objects["Armature"]
BODY = opts.get("body", "HUM_F")
body = bpy.data.objects[f"{BODY}_NKD_Body_A_Mesh"]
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
joined.name = "HQ_Motley_Check"
data = ns["check"](joined.name, poses=False)
print(ns["format_report"](data))
joined.hide_set(True)
joined.hide_render = True

vis = copy(body, "HQ_CheckBody")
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

up, forward, lateral = ns["_axes"](rig)
b = rig.data.bones


def arm_axis(side, toward):
    d = (b["Elbow_" + side].head_local - b["Shoulder_" + side].head_local).normalized()
    return d.cross(toward).normalized()


POSES = {"rest": []}
POSES.update(ns["_poses"](rig))
spine = ("Spine1_M", "Spine2_M", "Chest_M")
POSES.update({
    "arms-up-100": [("Shoulder_L", arm_axis("L", up), 100), ("Shoulder_R", arm_axis("R", up), 100)],
    "arms-forward-90": [("Shoulder_L", arm_axis("L", forward), 90), ("Shoulder_R", arm_axis("R", forward), 90)],
    "arms-back-35": [("Shoulder_L", arm_axis("L", forward), -35), ("Shoulder_R", arm_axis("R", forward), -35)],
    "arms-down-20": [("Shoulder_L", arm_axis("L", up), -20), ("Shoulder_R", arm_axis("R", up), -20)],
    "bend-forward-36": [(s, lateral, -12) for s in spine],
    "bend-back-24": [(s, lateral, 8) for s in spine],
    "twist-36": [(s, up, 12) for s in spine],
    "side-bend-24": [(s, forward, 8) for s in spine],
    "crouch": [("Hip_L", lateral, 75), ("Hip_R", lateral, 75), ("Knee_L", lateral, -110), ("Knee_R", lateral, -110)],
    "kneel": [("Hip_L", lateral, 95), ("Knee_L", lateral, -125), ("Hip_R", lateral, -10), ("Knee_R", lateral, -95)],
    "leg-side-35": [("Hip_L", forward, -35)],          # -: abduction (+ swings the left leg inward)
    "leg-back-25": [("Hip_L", lateral, -25), ("Knee_L", lateral, -30)],
})
if "poses" in opts:
    POSES = {k: v for k, v in POSES.items() if k in opts["poses"].split(",") or k == "rest"}
if "anim" in opts:
    sys.path.insert(0, str(ROOT / "tools"))
    import anim_poses
    _skel, _anim = anim_poses.Skeleton(BODY), anim_poses.Animation(Path(opts["anim"]))
    for _t in map(float, opts["times"].split(",")):
        POSES[f"{opts.get('anim_tag', 'anim')}-{_t:.2f}"] = anim_poses.world_deltas(_skel, _anim, _t)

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
if "json" in opts:
    with open(opts["json"], "w", encoding="utf-8") as fh:
        json.dump({"check": data, "poses": results}, fh, indent=2)
