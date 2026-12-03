"""Pose tests for the skinned Aerobics footwear item (stage 4). Never saves.

  blender.cmd --background reference/game/workbench/aerobics.blend --python-exit-code 1
      [--python tools/skin_aerobics_footwear.py] --python tools/check_aerobics_footwear_poses.py
      -- json=<path> [poses=a,b,...] [anims=tag:<LSLib DAE>,...] [anim_step=0.1]
         [pieces=A,B,... attr=AER_Region]   (other footwear: the Pop Princess shoes item is
         pieces=PP_ShoeUpper,PP_ShoeSole,PP_ShoeEyelets,PP_ShoeLaces,PP_Warmer attr=PP_Region)

Adapted from tools/check_aerobics_leotard_poses.py (and Dorothy's check_dorothy_boot_poses.py):
- check_garment on the item's seven pieces joined (structure, weights, rest fit), no poses;
- the visible body: the HUM_F body without the faces the item masks (feet 150, shins 36), doubles merged;
- per pose: piece vertices > 1.5 mm inside the visible body (within 1 cm, faces on its open edges excluded:
  under an open end the nearest face says nothing), surface crossings with it, crossings between pieces and
  within each piece, each with its depth in mm and up to three rest positions (2 cm cells); self crossings also
  by region pair (the attr= face attribute);
- the visible body's own self-crossings per pose (body_self), and those of its legs below z 0.75 (body_self_legs:
  the back of the thigh on the calf), to tell the body's residue from the item's;
- per pose, the knee bend, the ankle flex (+ toes up, - pointed) and the toe bend (+ up), degrees from bind.
Poses: rest, check_garment's eight, skinlib's foot_poses and the leg poses of body_poses (crouch, kneel, leg out
and back). anims= adds a vanilla loop's frames every anim_step seconds (tools/anim_poses.py), named <tag>-<t>.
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
PIECES = opts.get("pieces", "AER_SneakerUpper,AER_SneakerSole,AER_SneakerFacings,AER_SneakerEyelets,AER_SneakerLaces,"
                  "AER_SneakerTongue,AER_LegWarmer").split(",")
ATTR = opts.get("attr", "AER_Region")
HIDDEN = tuple(int(c) for c in opts.get("hidden", "150,36").split(","))   # feet, shins; hidden=150,36,15 adds knees (Blender reads 151 and 36; hidden_by_code matches +-2.5)
rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
sc = bpy.context.scene.collection


def short(n):
    return n.split("_", 1)[-1].replace("Sneaker", "")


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
joined.name = "AER_Footwear_Check"
data = ns["check"](joined.name, poses=False)
print(ns["format_report"](data))
joined.hide_set(True)
joined.hide_render = True

# the visible body: faces wholly in a masked region go (mesh API colours, as hidden_by_code reads them)
vis = copy(body, "AER_CheckBody")
col = vis.data.color_attributes["Color"]
gone = {p.index for p in vis.data.polygons
        if any(all(abs(col.data[li].color[1] * 255 - c) < 2.5 for li in p.loop_indices) for c in HIDDEN)}
bm = bmesh.new()
bm.from_mesh(vis.data)
bm.faces.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index in gone], context="FACES")
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
bm.to_mesh(vis.data)
bm.free()
cnt = {}
for p in vis.data.polygons:
    for ek in p.edge_keys:
        cnt[ek] = cnt.get(ek, 0) + 1
EDGE = {p.index for p in vis.data.polygons if any(cnt[ek] == 1 for ek in p.edge_keys)}
print(f"OUT masked faces removed {len(gone)}; visible body faces {len(vis.data.polygons)}, on open edges {len(EDGE)}")

POSES = {"rest": []}
POSES.update(sl.standard_poses(rig))
POSES.update(sl.foot_poses(rig))
POSES.update({k: v for k, v in sl.body_poses(rig).items() if k in ("crouch", "kneel", "leg-side-30", "leg-back-20")})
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
REST = {n: [bpy.data.objects[n].matrix_world @ v.co for v in bpy.data.objects[n].data.vertices] for n in PIECES}
REST_VIS = [vis.matrix_world @ v.co for v in vis.data.vertices]
TAGS = {}
for n in PIECES:
    me_ = bpy.data.objects[n].data
    me_.calc_loop_triangles()
    attr = me_.attributes.get(ATTR)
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


def toe_angle(s):
    """The toes' rotation from the foot about the lateral axis, signed + up: a point 5 cm ahead of the Toes head
    carried by the Toes bone against the same point carried by the Ankle bone."""
    W = rig.matrix_world
    Mt = W @ pbs[f"Toes_{s}"].matrix @ pbs[f"Toes_{s}"].bone.matrix_local.inverted() @ W.inverted()
    Ma = W @ pbs[f"Ankle_{s}"].matrix @ pbs[f"Ankle_{s}"].bone.matrix_local.inverted() @ W.inverted()
    h = W @ rig.data.bones[f"Toes_{s}"].head_local
    f = h + Vector((0.0, 0.05, 0.0))
    a, b = Mt @ f - Mt @ h, Ma @ f - Ma @ h
    lat = Ma.to_3x3() @ Vector((1.0, 0.0, 0.0))
    return math.degrees(b.angle(a)) * (1 if b.cross(a).dot(lat) >= 0 else -1)


def bend(pbs, a, b, c):
    return math.degrees((pbs[b].head - pbs[a].head).angle(pbs[c].head - pbs[b].head))


pbs = rig.pose.bones
_rest_flex, _rest_toe = {}, {}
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
        flex = {s: bend(pbs, f"Knee_{s}", f"Ankle_{s}", f"Toes_{s}") for s in "LR"}
        toe = {s: toe_angle(s) for s in "LR"}
        if name == "rest":
            _rest_flex, _rest_toe = flex, toe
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
        legs = [(i, j) for i, j in bself if all(REST_VIS[k].z < 0.75 for k in BT[i] + BT[j])]
        res["body_self_legs"] = (len(legs), deepest(BV, BT, [i for i, _ in legs], btree) if legs else 0.0)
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
            sets = [{KEYS[n][i] for i in t} for t in F]
            selfp = [(i, j) for i, j in T[n].overlap(T[n]) if i < j and not (sets[i] & sets[j])]
            if selfp:
                tp = {}
                for i, j in selfp:
                    key = "-".join(str(t) for t in sorted((TAGS[n][i], TAGS[n][j])))
                    tp[key] = tp.get(key, 0) + 1
                res["self_x"][short(n)] = (len(selfp), where(n, [i for i, _ in selfp], M), tp)
            for m in PIECES[PIECES.index(n) + 1:]:
                pairs = T[n].overlap(T[m])
                if pairs:
                    d = max(deepest(V, F, [i for i, _ in pairs], T[m]),
                            deepest(M[m][0], M[m][1], [j for _, j in pairs], T[n]))
                    res["pieces_x"][f"{short(n)} x {short(m)}"] = (len(pairs), d, where(n, [i for i, _ in pairs], M))
        res["knee_bend"] = {s: round(bend(pbs, f"Hip_{s}", f"Knee_{s}", f"Ankle_{s}"), 1) for s in "LR"}
        res["ankle_flex"] = {s: round(flex[s] - _rest_flex.get(s, flex[s]), 1) for s in "LR"}
        res["toe_bend"] = {s: round(toe[s] - _rest_toe.get(s, toe[s]), 1) for s in "LR"}
        results[name] = res
        print(f"OUT {name}: knee {res['knee_bend']} ankle {res['ankle_flex']} toes {res['toe_bend']} | "
              f"inside {res['inside']} | "
              f"body x {res['body_x']} | pieces x {res['pieces_x']} | self {res['self_x']} | "
              f"body self {res['body_self'][0]} legs {res['body_self_legs']}")
finally:
    for pb in rig.pose.bones:
        mode, q, loc, scl = saved[pb.name]
        pb.rotation_quaternion, pb.location, pb.scale, pb.rotation_mode = q, loc, scl, mode
    rig.data.pose_position = pp
    bpy.context.view_layer.update()
if "json" in opts:
    with open(opts["json"], "w", encoding="utf-8") as fh:
        json.dump({"check": data, "poses": results}, fh, indent=2)
