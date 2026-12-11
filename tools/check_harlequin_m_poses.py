"""Pose tests for the Harlequin Body Type 2 (HUM_M) items (garment review, 2026-12-08). Never saves.

  blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/check_harlequin_m_poses.py -- item=trousers json=<folder> [synthetic=1] [frames=8 | fps=30]

Adapted from tools/check_hello_owlie_poses.py: the item's pieces each on their own; per pose, vertices > 1.5 mm inside
the visible body, crossings with it, between pieces and within each piece, and the visible body's own self-crossings.
The visible body leaves out the regions the item masks in game (MASK below, by the body's region codes). The loops are
every animation set that wears HUM_M (anim_poses.loop_files: the human's and the elf's idle, walk, run and sprint),
sampled at `frames` even times; one JSON per rig, audit-poses-<rig>.json in the folder.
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
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))   # check_garment imports dentlib from there
ns = {"__name__": "bg3_check_garment"}
exec(open(ROOT / ".claude/skills/bg3-outfit-blender/scripts/check_garment.py").read(), ns)
opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a)
ITEM = opts["item"]
_BASE = {"baseline": "HUM_M_CLT_Pants_D", "baseline-boots": "HUM_M_ARM_Footwear_Leather_C"}
if ITEM in _BASE:                       # Larian's mesh as it ships: what the trousers (or the boots) started from
    _before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(ROOT / f"reference/game/harlequin-bt2/examples/{_BASE[ITEM]}.glb"))
    for _o in [o for o in bpy.data.objects if o not in _before]:
        if _o.name != f"{_BASE[ITEM]}_Mesh":
            bpy.data.objects.remove(_o, do_unlink=True)
    _pd = bpy.data.objects[f"{_BASE[ITEM]}_Mesh"]
    _pd.matrix_world = _pd.matrix_world.copy()
    _pd.parent = bpy.data.objects["Armature"]
    _pd.matrix_parent_inverse.identity()
    for _m in list(_pd.modifiers):
        _pd.modifiers.remove(_m)
    _pd.modifiers.new("Armature", "ARMATURE").object = bpy.data.objects["Armature"]
    bpy.context.view_layer.update()
PIECES = {"trousers": ["HQM_Trousers", "HQM_Waistband", "HQM_Belt", "HQM_Buckle"],
          "boots": ["HQM_BootShell", "HQM_BootSole", "HQM_BootStrap", "HQM_BootBuckle", "HQM_Trousers"],
          "baseline": ["HUM_M_CLT_Pants_D_Mesh"], "baseline-boots": ["HUM_M_ARM_Footwear_Leather_C_Mesh"],
          "top": ["HQM_Shirt", "HQM_Collar", "HQM_Waistcoat", "HQM_Buttons", "HQM_Cravat"],
          # 1.0.0.48: the Whitburn coat's drawn, skinned top (its cloth skirts: tools/check_harlequin_m_whitburn_skirt.py),
          # and 1.0.0.47's top, kept hidden on the workbench, as the baseline it replaces
          "coat": ["HQM_WBCoat", "HQM_WBCollar", "HQM_WBJabot"],
          "v1top": ["v1_1047_HQM_Shirt", "v1_1047_HQM_Collar", "v1_1047_HQM_Waistcoat", "v1_1047_HQM_Buttons",
                    "v1_1047_HQM_Cravat"],
          # the Harlequin Suit item: the top and the trousers, worn together (one item in game)
          "suit": ["HQM_Shirt", "HQM_Collar", "HQM_Waistcoat", "HQM_Buttons", "HQM_Cravat",
                   "HQM_Trousers", "HQM_Waistband", "HQM_Belt", "HQM_Buckle"]}[ITEM]
# the body regions each item hides in game (docs/outfit-art-workflow.md, "Body hide regions"): Thighs 185, knees 15,
# shins 36, feet 150; the top: Torso 50, Shoulders 30, upper and lower arms 65 and 80, decolletage 110 and 130
MASK = {"trousers": (185, 15, 36), "boots": (150, 185, 15, 36), "baseline": (185, 15, 36),
        "baseline-boots": (150, 36), "top": (50, 30, 65, 80, 110, 130), "coat": (50, 30, 65, 80, 110, 130),
        "v1top": (50, 30, 65, 80, 110, 130),
        "suit": (50, 30, 65, 80, 110, 130, 185, 15, 36)}[ITEM]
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
joined.name = "HQM_Item_Check"
data = ns["check"](joined.name, poses=False)
print(ns["format_report"](data))
joined.hide_set(True)
joined.hide_render = True

vis = copy(body, "HQM_CheckBody")
bm = bmesh.new()
bm.from_mesh(vis.data)
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml_  # noqa: E402
code = ml_.body_region_codes(body, MASK[0])
hid = {i for i, c in enumerate(code) if any(abs(c - h) <= 2.5 for h in MASK)}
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
    _nf = int(round(_anim.length * float(opts["fps"]))) if "fps" in opts else NF    # fps=30: every frame of the loop
    for _k in range(_nf):
        _t = _anim.length * _k / _nf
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
    attr = me_.attributes.get("HQM_Region")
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
                res["inside"][n[4:]] = (len(ins), round(-worst[0] * 1000, 1),
                                        tuple(round(c, 2) for c in REST[n][worst[1]]))
            pairs = T[n].overlap(btree)
            if pairs:
                res["body_x"][n[4:]] = (len(pairs), deepest(V, F, [i for i, _ in pairs], btree),
                                        where(n, [i for i, _ in pairs], M))
            sets = [{KEYS[n][i] for i in t} for t in F]
            selfp = [(i, j) for i, j in T[n].overlap(T[n]) if i < j and not (sets[i] & sets[j])]
            if selfp:
                tp = {}
                for i, j in selfp:
                    key = "-".join(str(t) for t in sorted((TAGS[n][i], TAGS[n][j])))
                    tp[key] = tp.get(key, 0) + 1
                res["self_x"][n[4:]] = (len(selfp), where(n, [i for i, _ in selfp], M), tp)
            for m in PIECES[PIECES.index(n) + 1:]:
                pairs = T[n].overlap(T[m])
                if pairs:
                    d = max(deepest(V, F, [i for i, _ in pairs], T[m]),
                            deepest(M[m][0], M[m][1], [j for _, j in pairs], T[n]))
                    res["pieces_x"][f"{n[4:]} x {m[4:]}"] = (len(pairs), d, where(n, [i for i, _ in pairs], M))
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
