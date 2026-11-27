"""Pose tests for the skinned Dorothy clothes (stage 4). Never saves.

  blender.cmd --background reference/game/workbench/dorothy.blend --python-exit-code 1
      --python tools/check_dorothy_outfit_poses.py -- json=<path> [poses=a,b,...] [body=HUM_FS]

body=HUM_FS checks the Body Type 3 workbench (dorothy-fs.blend, tools/refit_to_body.py): its body, and the
stocking-fold heights raised by 9.4 mm, the difference in where the visible leg starts (95.4 vs 104.8 mm). body=GNO_F checks the gnome workbench
(dorothy-gno.blend): her seam threshold 0.12 m, and the stocking fold ring found by topology (below). body=HFL_F
checks the halfling workbench (dorothy-hfl.blend) the same way, body=DWR_F the dwarf's (dorothy-dwr.blend) with
a seam threshold of 0.14 m, and body=HRC_F the half-orc's (dorothy-hrc.blend) with Body Type 3's heights.

- check_garment on the fifteen v2 pieces joined (structure, weights, rest fit), no poses;
- per pose: vertices > 1.5 mm inside the visible body (the body minus the knees/shins masks, doubles
  merged; faces on its cut edges excluded), surface crossings with it, crossings between pieces and
  within each piece, each with its depth in mm and up to three rest positions;
- footless stockings (2026-11-17): the feet show, so per pose also how far the stocking's lower fold
  reaches below the hidden shins' lower edge along each shin (seam_cover_mm; negative = a gap);
- the visible body's own self-crossings per pose (body_self), to tell the body's residue from the clothes';
- bare skin (gnome plan, stage D, 2026-11-21), two areas in mm2 per pose:
  - shin_holes_mm2: masked shin within 60 mm of an ankle joint that nothing covers: a ray along the posed
    normal (15 points per triangle) meets neither the stocking nor visible skin within 30 mm, nor the
    stocking just behind it (skin come out through the stocking). The gnome's stocking hem (stage C1);
  - skin_exposed_mm2: visible skin the stocking covers at rest (normal ray hits it within 25 mm) whose posed
    normal ray misses it within 30 mm, per leg, split into the back of the knee (within 0.16 x the knee's
    height of it: Body Type 1's 0.09 m) and elsewhere. Body Type 3's running knee (its plan §17).

anim=<LSLib DAE> times=t1,t2,... [anim_tag=run] adds poses sampled from a vanilla animation (tools/anim_poses.py),
named <anim_tag>-<time>, e.g. the run loop's swing (Body Type 3 plan §17, 2026-11-20).
The v1 results (14 pieces, 2026-11-15) are in git history of projects/dorothy-outfit/review/
outfit-stage4-check.json. Moved from a session scratchpad into tools/ for the redo (2026-11-18)."""
import json
import math
import sys

import bmesh
import bpy
from mathutils import Quaternion, Vector
from mathutils.bvhtree import BVHTree

ns = {"__name__": "bg3_check_garment"}
exec(open(r"C:\src\Outfits\.claude\skills\bg3-outfit-blender\scripts\check_garment.py").read(), ns)
opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a)
PIECES = ["DOR_Stockings", "DOR_StockingBows", "DOR_Garters", "DOR_GarterHardware", "DOR_Shorts",
          "DOR_ShortsLace", "DOR_Belt", "DOR_BeltLoops", "DOR_Buckle", "DOR_Buttons", "DOR_Corset",
          "DOR_CorsetLace", "DOR_Vest", "DOR_VestBows", "DOR_Studs"]
MASKED = (15, 36)                 # knees, shins (the footless stockings leave the feet shown)
rig = bpy.data.objects["Armature"]
BODY_TYPE = opts.get("body", "HUM_F")
body = bpy.data.objects[f"{BODY_TYPE}_NKD_Body_A_Mesh"]
FOLD_Z, SEAM_Z = {"HUM_F": (0.0875, 0.13), "HUM_FS": (0.0969, 0.1394), "GNO_F": (None, 0.12),
                  "HFL_F": (None, 0.12), "DWR_F": (None, 0.14),
                  "HRC_F": (0.0969, 0.1394)}[BODY_TYPE]
# GNO_F: her feet region starts at 0.089 m (Body Type 1: 0.099). Her stocking's fold ring tilts over 8 mm
# (0.073-0.081 m), so no height picks it: it is taken as the ring next to the stocking's open lower edge,
# which on Body Type 1 is exactly the z < 0.0875 set (80 vertices).
# HFL_F (halfling plan, C1, 2026-11-22): the gnome's skeleton and the same carried stocking; her feet region starts
# at 0.085 m, so the gnome's settings apply.
# DWR_F (dwarf plan, C1, 2026-11-23): her shins mask ends at 90-110 mm over the ankle (Body Type 1: 90-100 mm, under its
# 0.13), so her seam threshold is 0.14; the stocking's fold ring is found by topology, as on the gnome.
# HRC_F (half-orc plan, C1, 2026-11-23): Body Type 3's skeleton, legs and feet (her shins within 3.5 mm of its), and
# Body Type 3's carried stocking, so Body Type 3's heights apply.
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
joined.name = "DOR_Outfit_Check"
data = ns["check"](joined.name, poses=False)
print(ns["format_report"](data))
joined.hide_set(True)
joined.hide_render = True

vis = copy(body, "DOR_CheckBody")
col = vis.data.color_attributes["Color"]
masked = {p.index for p in vis.data.polygons
          if all(any(abs(col.data[li].color[1] * 255 - m) < 2.5 for m in MASKED) for li in p.loop_indices)}
bm = bmesh.new()
bm.from_mesh(vis.data)
bm.faces.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index in masked], context="FACES")
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
bm.to_mesh(vis.data)
bm.free()
cnt = {}
for p in vis.data.polygons:
    for ek in p.edge_keys:
        cnt[ek] = cnt.get(ek, 0) + 1
EDGE = {p.index for p in vis.data.polygons if any(cnt[ek] == 1 for ek in p.edge_keys)}
print(f"OUT masked faces removed {len(masked)}; visible body faces {len(vis.data.polygons)}, on cut edges {len(EDGE)}")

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
    "ankle-up-25": [("Ankle_L", lateral, 25), ("Ankle_R", lateral, 25)],
    "ankle-down-30": [("Ankle_L", lateral, -30), ("Ankle_R", lateral, -30)],
    "ankle-roll-15": [("Ankle_L", forward, 15), ("Ankle_R", forward, -15)],
    "ankle-roll-out-12": [("Ankle_L", forward, -12), ("Ankle_R", forward, 12)],
})
if "poses" in opts:
    POSES = {k: v for k, v in POSES.items() if k in opts["poses"].split(",") or k == "rest"}
if "anim" in opts:
    from pathlib import Path
    sys.path.insert(0, str(Path(r"C:\src\Outfits") / "tools"))
    import anim_poses
    _skel, _anim = anim_poses.Skeleton(BODY_TYPE), anim_poses.Animation(Path(opts["anim"]))
    for _t in map(float, opts["times"].split(",")):
        POSES[f"{opts.get('anim_tag', 'anim')}-{_t:.2f}"] = anim_poses.world_deltas(_skel, _anim, _t)

KEYS = {n: [(round(v.co.x, 6), round(v.co.y, 6), round(v.co.z, 6)) for v in bpy.data.objects[n].data.vertices]
        for n in PIECES}
REST = {n: [bpy.data.objects[n].matrix_world @ v.co for v in bpy.data.objects[n].data.vertices] for n in PIECES}
REST_VIS = [vis.matrix_world @ v.co for v in vis.data.vertices]
SEAM = sorted({v for p in vis.data.polygons for ek in p.edge_keys if cnt[ek] == 1 for v in ek
               if REST_VIS[v].z < SEAM_Z})
if FOLD_Z is not None:
    FOLD = [i for i, p in enumerate(REST["DOR_Stockings"]) if p.z < FOLD_Z]
else:
    _st = bpy.data.objects["DOR_Stockings"].data
    _cnt = {}
    for _p in _st.polygons:
        for _ek in _p.edge_keys:
            _cnt[_ek] = _cnt.get(_ek, 0) + 1
    _open = {v for _ek, _c in _cnt.items() if _c == 1 for v in _ek if REST["DOR_Stockings"][v].z < 0.2}
    FOLD = sorted({b for _e in _st.edges for a, b in (tuple(_e.vertices), tuple(_e.vertices)[::-1])
                   if a in _open and b not in _open})
ANKLE_X = (rig.matrix_world @ b["Ankle_L"].head_local).x
# Bare skin (gnome plan, stage D, 2026-11-21): masked triangles near the ankles on the full body, and the knee band.
_bcol = body.data.color_attributes["Color"]
_bmask = {p.index for p in body.data.polygons
          if all(any(abs(_bcol.data[li].color[1] * 255 - m) < 2.5 for m in MASKED) for li in p.loop_indices)}
body.data.calc_loop_triangles()
_brest = [body.matrix_world @ v.co for v in body.data.vertices]
_ankles = [rig.matrix_world @ b["Ankle_" + s].head_local for s in "LR"]
NEAR_ANKLE = [k for k, tr in enumerate(body.data.loop_triangles) if tr.polygon_index in _bmask
              and min((sum((_brest[i] for i in tr.vertices), Vector()) / 3 - a).length for a in _ankles) < 0.06]
KNEE_Z = (rig.matrix_world @ b["Knee_L"].head_local).z
KNEE_BAND = 0.16 * KNEE_Z
BARY = [(i / 5 + 1 / 15, j / 5 + 1 / 15) for i in range(5) for j in range(5 - i)]
EXPOSE_ZONE = None                                 # set in the rest pose: [(vis triangle, rest centroid)]
print(f"OUT masked triangles near the ankles {len(NEAR_ANKLE)}; knee z {KNEE_Z:.3f}, back-of-knee band {KNEE_BAND:.3f}")
print(f"OUT seam verts {len(SEAM)} (z {min(REST_VIS[i].z for i in SEAM):.4f}-{max(REST_VIS[i].z for i in SEAM):.4f}),"
      f" stocking fold verts {len(FOLD)}; Ankle_L at x {ANKLE_X:.3f}")


def evaluated(o, dg):
    e = o.evaluated_get(dg)
    m = e.to_mesh()
    m.calc_loop_triangles()
    V = [o.matrix_world @ v.co for v in m.vertices]
    T = [tuple(t.vertices) for t in m.loop_triangles]
    e.to_mesh_clear()
    return V, T


def where(n, tris, M):
    pts = sorted({tuple(round(c, 2) for c in sum((REST[n][k] for k in M[n][1][t]), Vector()) / 3) for t in tris})
    return pts[:3]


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
            pb = rig.pose.bones
            res_knee = {s: round(math.degrees((pb["Knee_" + s].head - pb["Hip_" + s].head).angle(
                pb["Ankle_" + s].head - pb["Knee_" + s].head)), 1) for s in "LR"}
            print(f"OUT {name}: knee bend L {res_knee['L']}, R {res_knee['R']}")
        else:
            for bone, axis, deg in moves:
                ns["_rotate"](rig, bone, axis, deg)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        BV, BT = evaluated(vis, dg)
        btree = BVHTree.FromPolygons(BV, BT, all_triangles=True)
        bface = []                                 # loop triangle -> polygon index
        me = vis.evaluated_get(dg).to_mesh()
        me.calc_loop_triangles()
        bface = [t.polygon_index for t in me.loop_triangles]
        vis.evaluated_get(dg).to_mesh_clear()
        M = {n: evaluated(bpy.data.objects[n], dg) for n in PIECES}
        T = {n: BVHTree.FromPolygons(V, F, all_triangles=True) for n, (V, F) in M.items()}
        res = {"inside": {}, "body_x": {}, "pieces_x": {}, "self_x": {}, "seam_cover_mm": {}}
        # The visible body's own self-crossings (Body Type 3 plan, stage D, 2026-11-20): the residue a garment
        # on its skin can't avoid. Count, then the 5 cm cells (rest positions) with the most pairs.
        bset = [set(t) for t in BT]
        bself = [(i, j) for i, j in btree.overlap(btree) if i < j and not (bset[i] & bset[j])]
        cells = {}
        for i, _ in bself:
            c = tuple(round(x / 0.05) * 0.05 for x in sum((REST_VIS[k] for k in BT[i]), Vector()) / 3)
            cells[c] = cells.get(c, 0) + 1
        res["body_self"] = (len(bself), [(tuple(round(x, 2) for x in c), k)
                                         for c, k in sorted(cells.items(), key=lambda e: -e[1])[:4]])
        SVp, STp = M["DOR_Stockings"]
        stree = T["DOR_Stockings"]
        binfo = []
        for tri in BT:
            nrm = (BV[tri[1]] - BV[tri[0]]).cross(BV[tri[2]] - BV[tri[0]])
            binfo.append(((BV[tri[0]] + BV[tri[1]] + BV[tri[2]]) / 3, nrm.normalized(), nrm.length / 2))
        if EXPOSE_ZONE is None:                    # the rest pose comes first
            EXPOSE_ZONE = [(k, c) for k, (c, nrm, ar) in enumerate(binfo)
                           if ar > 0 and stree.ray_cast(c + nrm * 1e-4, nrm, 0.025)[0] is not None]
            print(f"OUT skin the stockings cover at rest: {len(EXPOSE_ZONE)} triangles")
        expo, other_at = {}, []
        for k, c0 in EXPOSE_ZONE:
            c, nrm, ar = binfo[k]
            if stree.ray_cast(c + nrm * 1e-4, nrm, 0.03)[0] is None:
                key = ("L" if c0.x > 0 else "R") + (":knee-back" if abs(c0.z - KNEE_Z) < KNEE_BAND and c0.y < 0
                                                    else ":other")
                e = expo.setdefault(key, [0, 0.0])
                e[0] += 1
                e[1] += ar * 1e6
                if key.endswith(":other"):
                    other_at.append(tuple(round(x, 3) for x in c0))
        res["skin_exposed_mm2"] = {k: (n, round(a, 1)) for k, (n, a) in sorted(expo.items())}
        res["skin_exposed_other_at"] = other_at[:8]    # rest places outside the knee band (dwarf plan stage D)
        FV, FT = evaluated(body, dg)
        holes, hole_at = 0.0, []
        for k in NEAR_ANKLE:
            pa, pb_, pc = (FV[i] for i in FT[k])
            nrm = (pb_ - pa).cross(pc - pa)
            ar = nrm.length / 2
            if ar < 1e-12:
                continue
            nrm.normalize()
            miss = 0
            for wa, wb in BARY:
                o = pa * wa + pb_ * wb + pc * (1 - wa - wb)
                hit = (stree.ray_cast(o + nrm * 2e-4, nrm, 0.03)[0] or btree.ray_cast(o + nrm * 2e-4, nrm, 0.03)[0]
                       or stree.ray_cast(o - nrm * 2e-4, -nrm, 0.008)[0])
                miss += hit is None
            if miss:
                holes += ar * miss / len(BARY)
                hole_at.append(tuple(round(x, 3) for x in sum((_brest[i] for i in FT[k]), Vector()) / 3))
        res["shin_holes_mm2"] = (round(holes * 1e6, 1), sorted(hole_at)[:3])
        for s in (1, -1):
            sfx = "_L" if ANKLE_X * s > 0 else "_R"
            pb = rig.pose.bones
            A = rig.matrix_world @ pb["Ankle" + sfx].head
            a = ((rig.matrix_world @ pb["Knee" + sfx].head) - A).normalized()
            u = (Vector((0, 1, 0)) - a * a.y).normalized()
            v = a.cross(u)
            ang = lambda p: math.atan2((p - A).dot(v), (p - A).dot(u))
            SV = M["DOR_Stockings"][0]
            folds = [(ang(SV[i]), SV[i].dot(a)) for i in FOLD if REST["DOR_Stockings"][i].x * s > 0]
            worst = None
            for i in SEAM:
                if REST_VIS[i].x * s <= 0:
                    continue
                t = ang(BV[i])
                near = [h for f, h in folds if abs((f - t + math.pi) % math.tau - math.pi) < math.radians(12)]
                if near:
                    m = BV[i].dot(a) - max(near)
                    worst = m if worst is None else min(worst, m)
            res["seam_cover_mm"]["+x" if s > 0 else "-x"] = round(worst * 1000, 1)
        for n in PIECES:
            V, F = M[n]
            ins = []
            for i, co in enumerate(V):
                q, nrm, k, _ = btree.find_nearest(co, 0.05)
                if q is not None and bface[k] not in EDGE:
                    o = (co - q).dot(nrm)
                    # Behind the face and over it, not off to one side: on the gnome's short shins the masked
                    # region leaves the foot's faces within 5 cm of the calf, and calf vertices 47 mm from them
                    # tested 4.5 mm behind their plane (gnome plan, stage C1, 2026-11-21).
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
                res["self_x"][n[4:]] = (len(selfp), where(n, [i for i, _ in selfp], M))
            for m in PIECES[PIECES.index(n) + 1:]:
                pairs = T[n].overlap(T[m])
                if pairs:
                    d = max(deepest(V, F, [i for i, _ in pairs], T[m]),
                            deepest(M[m][0], M[m][1], [j for _, j in pairs], T[n]))
                    res["pieces_x"][f"{n[4:]} x {m[4:]}"] = (len(pairs), d, where(n, [i for i, _ in pairs], M))
        results[name] = res
        print(f"OUT {name}: shin holes {res['shin_holes_mm2'][0]} mm2 | skin exposed {res['skin_exposed_mm2']} | "
              f"seam cover {res['seam_cover_mm']} | inside {res['inside']} | body x {res['body_x']} | pieces x {res['pieces_x']} | self {res['self_x']} | body self {res['body_self']}")
finally:
    for pb in rig.pose.bones:
        mode, q, loc, scl = saved[pb.name]
        pb.rotation_quaternion, pb.location, pb.scale, pb.rotation_mode = q, loc, scl, mode
    rig.data.pose_position = pp
    bpy.context.view_layer.update()
if "json" in opts:
    with open(opts["json"], "w", encoding="utf-8") as fh:
        json.dump({"check": data, "poses": results}, fh, indent=2)
