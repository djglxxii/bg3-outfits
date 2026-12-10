"""Harlequin Body Type 2: the shirt's cuff-to-sleeve join in motion (build 1.0.0.28). Read-only, never saves.

  blender.cmd --background <blend> --python-exit-code 1 --python tools/check_harlequin_m_cuff_poses.py -- json=<file>
      [frames=8]

Per pose (rest; skinlib.wrist_poses: flexion, deviation, forearm twist +-60 and elbow bends; and every loop of every
animation set that wears HUM_M, the human's and the elf's idle, walk, run and sprint, `frames` even samples each):
- the join's gap: Shirt_B's split seams on the sleeves found again on the shirt (meshlib.split_seams, as
  tools/fix_harlequin_m_cuffs.py finds them) and the widest of them, posed, per side and kind: sleeve-cuff (the sleeve
  meets the cuff's outer face: the slit seen in game), cuff layers (the cuff's faces and the ring inside its top),
  sleeve-sleeve and slit (seams along the sleeve). A sewn shirt has no split seam left there: its gap is 0 by construction and is reported as such,
  with the count of open edges at the join;
- crossings near the join, per side: pairs of the shirt's own triangles within 60 mm of the wrist along the forearm that
  cross (faces sharing a place don't count), and those triangles against the visible body (the hand; the lower arm is
  masked by the top), with the deepest vertex behind the other surface (mm);
- the forearm's twist in the pose (degrees, the wrist against the elbow about the forearm's axis).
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
sys.path.insert(0, str(ROOT / "tools"))
import anim_poses  # noqa: E402
import meshlib as ml  # noqa: E402
import skinlib as sl  # noqa: E402

ns = {"__name__": "bg3_check_garment"}
exec(open(ROOT / ".claude/skills/bg3-outfit-blender/scripts/check_garment.py").read(), ns)
OPTS = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a)
NF = int(OPTS.get("frames", 8))
BAND = 0.06
rig = bpy.data.objects["Armature"]
sh = bpy.data.objects["HQM_Shirt"]
body = bpy.data.objects["HUM_M_NKD_Body_A_Mesh"]
mw = rig.matrix_world


def frame(side):
    e = mw @ rig.data.bones["Elbow_" + side].head_local
    w = mw @ rig.data.bones["Wrist_" + side].head_local
    return w, (w - e).normalized()


FR = {s: frame(s) for s in "LR"}


def t_of(p, s):
    w, a = FR[s]
    return (p - w).dot(a)


# the seams, found at rest
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(ROOT / "reference/game/harlequin-bt2/examples/HUM_M_CLT_Shirt_B.glb"))
imported = [o for o in bpy.data.objects if o not in before]
src = next(o for o in imported if o.name == "HUM_M_CLT_Shirt_B_Mesh")
bpy.context.view_layer.update()
groups, _rep = ml.split_seams(sh, src, keep=lambda co: abs(co[0]) > 0.30, fit=0.012,
                              inserted=lambda p0, p1: int(all(1.0 < p[2] < 1.24 for p in (p0, p1))))
for o in imported:
    bpy.data.objects.remove(o, do_unlink=True)
R0 = [sh.matrix_world @ v.co for v in sh.data.vertices]
COMP, _nc = ml.loose_parts(sh.data)
SLEEVE = {}                     # per side, the loose part that is the forearm's sleeve (most vertices 60-200 mm up)
for s in "LR":
    tally = {}
    for k, p in enumerate(R0):
        if (p.x > 0.3 if s == "L" else p.x < -0.3) and -0.2 < t_of(p, s) < -0.06:
            tally[COMP[k]] = tally.get(COMP[k], 0) + 1
    SLEEVE[s] = max(tally, key=tally.get) if tally else None
GR = {}
for g in groups:
    c = sum((R0[k] for k in g), Vector()) / len(g)
    s = "L" if c.x > 0 else "R"
    parts = {COMP[k] for k in g}
    if len(parts) == 1:
        place = "slit"          # a seam within one part (along the sleeve)
    elif SLEEVE[s] in parts:
        place = "sleeve-cuff" if t_of(c, s) > -0.05 else "sleeve-sleeve"
    else:
        place = "cuff layers"   # the cuff's outer and inner faces and the ring inside its top
    GR.setdefault((s, place), []).append(g)
cnt = {}
for f in sh.data.polygons:
    for ek in f.edge_keys:
        cnt[ek] = cnt.get(ek, 0) + 1
OPEN = {s: sum(1 for (a, b), k in cnt.items() if k == 1 and (R0[a].x > 0.3 if s == "L" else R0[a].x < -0.3)
               and t_of((R0[a] + R0[b]) / 2, s) > -0.27) for s in "LR"}
# the shirt's triangles near each wrist (rest), and the visible body
sh.data.calc_loop_triangles()
TRI = [tuple(t.vertices) for t in sh.data.loop_triangles]
KEY = [(round(v.x, 6), round(v.y, 6), round(v.z, 6)) for v in R0]
NEAR = {s: [i for i, t in enumerate(TRI) if (R0[t[0]].x > 0.3 if s == "L" else R0[t[0]].x < -0.3)
            and abs(t_of(sum((R0[k] for k in t), Vector()) / 3, s)) < BAND] for s in "LR"}
vis = body.copy()
vis.data = body.data.copy()
vis.name = "cuff_vis_body"
bpy.context.scene.collection.objects.link(vis)
code = ml.body_region_codes(body, 50)
MASK = (50, 30, 65, 80, 110, 130)
hid = {i for i, c in enumerate(code) if any(abs(c - h) <= 2.5 for h in MASK)}
bm = bmesh.new()
bm.from_mesh(vis.data)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.index in hid for v in f.verts)], context="FACES")
bm.to_mesh(vis.data)
bm.free()

up, forward, lateral = ns["_axes"](rig)
POSES = {"rest": []}
POSES.update(sl.wrist_poses(rig))
skel = anim_poses.Skeleton("HUM_M")
for _label, tag, rname, path in anim_poses.loop_files("HUM_M"):
    anim = anim_poses.Animation(path)
    for k in range(NF):
        t = anim.length * k / NF
        POSES[f"{rname}:{tag}-{t:.2f}"] = anim_poses.world_deltas(skel, anim, t)


def evaluated(o, dg):
    e = o.evaluated_get(dg)
    m = e.to_mesh()
    m.calc_loop_triangles()
    V = [o.matrix_world @ v.co for v in m.vertices]
    T = [tuple(t.vertices) for t in m.loop_triangles]
    e.to_mesh_clear()
    return V, T


def deepest(V, idx, tree):
    worst = 0.0
    for i in idx:
        q, nrm, _f, _d = tree.find_nearest(V[i], 0.006)
        if q is not None:
            worst = max(worst, -(V[i] - q).dot(nrm))
    return round(worst * 1000, 1)


def twist(side):
    pb = rig.pose.bones
    a = FR[side][1]
    qe = (pb["Elbow_" + side].matrix @ rig.data.bones["Elbow_" + side].matrix_local.inverted()).to_quaternion()
    qw = (pb["Wrist_" + side].matrix @ rig.data.bones["Wrist_" + side].matrix_local.inverted()).to_quaternion()
    q = qe.inverted() @ qw              # the wrist's move after the elbow's, in the rest frame: twist about a
    proj = Vector((q.x, q.y, q.z)).dot(a)
    return round(math.degrees(2 * math.atan2(proj, q.w)), 1)


saved = {pb.name: (pb.rotation_mode, pb.rotation_quaternion.copy(), pb.location.copy(), pb.scale.copy())
         for pb in rig.pose.bones}
pp = rig.data.pose_position
res = {"open_edges_forearm_and_cuff_at_rest": OPEN,
       "split_seams_left": {f"{s} {r}": len(g) for (s, r), g in GR.items()}, "poses": {}}
try:
    rig.data.pose_position = "POSE"
    for name, moves in POSES.items():
        for pb in rig.pose.bones:
            pb.rotation_mode = "QUATERNION"
            pb.rotation_quaternion = Quaternion((1, 0, 0, 0))
            pb.location = Vector()
            pb.scale = Vector((1, 1, 1))
        if isinstance(moves, dict):
            anim_poses.apply(rig, moves)
        else:
            for bone, axis, deg in moves:
                ns["_rotate"](rig, bone, axis, deg)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        V, T = evaluated(sh, dg)
        BV, BT = evaluated(vis, dg)
        btree = BVHTree.FromPolygons(BV, BT, all_triangles=True)
        row = {}
        for s in "LR":
            gaps = {}
            for (s2, r), gs in GR.items():
                if s2 == s:
                    gaps[r] = round(max(max((V[a] - V[b]).length for a in g for b in g) for g in gs) * 1000, 2)
            sel = NEAR[s]
            sub = [T[i] for i in sel]
            st = BVHTree.FromPolygons(V, sub, all_triangles=True)
            sets = [{KEY[k] for k in t} for t in sub]
            own = [(i, j) for i, j in st.overlap(st) if i < j and not (sets[i] & sets[j])]
            bx = st.overlap(btree)
            row[s] = dict(gap_mm=gaps or {"sleeve-cuff": 0.0},
                          own_pairs=len(own), own_deep_mm=deepest(V, {k for i, j in own for k in sub[i]}, st) if own else 0.0,
                          body_pairs=len(bx), body_deep_mm=deepest(V, {k for i, _ in bx for k in sub[i]}, btree) if bx else 0.0,
                          twist_deg=twist(s))
        res["poses"][name] = row
        print("OUT", name, json.dumps(row))
finally:
    for pb in rig.pose.bones:
        mode, q, loc, scl = saved[pb.name]
        pb.rotation_quaternion, pb.location, pb.scale, pb.rotation_mode = q, loc, scl, mode
    rig.data.pose_position = pp
    bpy.context.view_layer.update()
    bpy.data.objects.remove(vis, do_unlink=True)
summary = {}
for name, row in res["poses"].items():
    grp = "rest" if name == "rest" else ("synthetic" if ":" not in name else name.split("-")[0])
    for s in "LR":
        e = summary.setdefault(f"{grp} {s}", dict(gap_mm={}, own_pairs_max=0, own_deep_mm=0.0, body_pairs_max=0,
                                                  body_deep_mm=0.0, twist_deg_max=0.0))
        r = row[s]
        for place, gmm in r["gap_mm"].items():
            e["gap_mm"][place] = max(e["gap_mm"].get(place, 0.0), gmm)
        e["own_pairs_max"] = max(e["own_pairs_max"], r["own_pairs"])
        e["own_deep_mm"] = max(e["own_deep_mm"], r["own_deep_mm"])
        e["body_pairs_max"] = max(e["body_pairs_max"], r["body_pairs"])
        e["body_deep_mm"] = max(e["body_deep_mm"], r["body_deep_mm"])
        e["twist_deg_max"] = max(e["twist_deg_max"], abs(r["twist_deg"]))
res["summary"] = summary
print("OUT summary", json.dumps(summary, indent=1))
Path(OPTS["json"]).parent.mkdir(parents=True, exist_ok=True)
Path(OPTS["json"]).write_text(json.dumps(res, indent=1), encoding="utf-8")
