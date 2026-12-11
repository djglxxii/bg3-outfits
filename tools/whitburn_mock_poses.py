"""Pose test of the Whitburn coat exploration's skirt lengths (tools/whitburn_mock_build.py) against our trousers and
riding boots: rigid skinning (the weights as they are), no cloth simulation. Never saves.

  blender.cmd --background reference/game/workbench/harlequin-m-whitburn.blend --python-exit-code 1
      --python tools/whitburn_mock_poses.py -- [--lengths=orig,knee,calf] [--tags=walk,run,sprint] [--fps=30]

Every animation set that wears HUM_M (anim_poses.loop_files: the human's and the elf's), each loop sampled at 30 frames a
second, root motion removed. Per frame and length:
- skirt_in_leg: coat-skirt vertices inside the trousers or boots (signed distance along the leg surface's normal below
  -2 mm, the vertex roughly over the face); deepest (mm) and how many;
- leg_through: trouser and boot vertices that lie under the skirt's outer shell at rest and outside it in the pose
  (more than 2 mm out along the shell's normal, roughly over the face); furthest out (mm) and how many;
- pairs: triangle pairs where the skirt (shell, lining, bindings) and the legs cross.
Writes reference/game/harlequin-bt2/whitburn-coat/poses-<length>.json and prints the worst frame per loop.
"""
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import anim_poses  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in ARGS if a.startswith("--"))
LENGTHS = OPT.get("lengths", "orig,knee,calf").split(",")
TAGS = OPT.get("tags", "walk,run,sprint").split(",")
FPS = float(OPT.get("fps", 30))
OUTD = ROOT / "reference/game/harlequin-bt2/whitburn-coat"
rig = bpy.data.objects["Armature"]
LEGS = [bpy.data.objects[n] for n in ("HQM_Trousers", "HQM_BootShell")]
COATS = {k: bpy.data.objects[f"WB_Coat_{k}"] for k in LENGTHS}


def static(o):
    me = o.data
    sk = np.zeros(len(me.vertices), int)
    me.attributes["skirt"].data.foreach_get("value", sk)
    pa = np.zeros(len(me.vertices), int)
    me.attributes["part"].data.foreach_get("value", pa)
    shell_id = list(o["part_names"]).index("coat_shell")
    me.calc_loop_triangles()
    tris = [tuple(t.vertices) for t in me.loop_triangles]
    skirt_v = np.flatnonzero(sk == 1)
    skset = set(skirt_v.tolist())
    rest = [o.matrix_world @ v.co for v in me.vertices]
    skirt_t = [i for i, t in enumerate(tris) if all(k in skset for k in t)]
    shell_t = [i for i in skirt_t if pa[tris[i][0]] == shell_id and min(rest[k].z for k in tris[i]) < 1.05]
    return dict(tris=tris, skirt_v=skirt_v, skirt_t=skirt_t, shell_t=shell_t)


def evaluated(o, dg):
    e = o.evaluated_get(dg)
    m = e.to_mesh()
    V = [o.matrix_world @ v.co for v in m.vertices]
    e.to_mesh_clear()
    return V


def legs_mesh(dg):
    V, T = [], []
    for o in LEGS:
        e = o.evaluated_get(dg)
        m = e.to_mesh()
        m.calc_loop_triangles()
        off = len(V)
        V += [o.matrix_world @ v.co for v in m.vertices]
        T += [tuple(off + k for k in t.vertices) for t in m.loop_triangles]
        e.to_mesh_clear()
    return V, T


def over(V, q, n, dist):
    s = (V - q).dot(n)
    return s, dist > 0 and abs(s) > 0.7 * dist


ST = {k: static(o) for k, o in COATS.items()}


def measure(dg, covered=None):
    LV, LT = legs_mesh(dg)
    ltree = BVHTree.FromPolygons(LV, LT, all_triangles=True)
    out, cov = {}, {}
    for k, o in COATS.items():
        st = ST[k]
        V = evaluated(o, dg)
        # skirt into the legs
        deep, cnt, at = 0.0, 0, None
        for i in st["skirt_v"]:
            q, n, _, d = ltree.find_nearest(V[i], 0.08)
            if q is None:
                continue
            s, ok = over(V[i], q, n, d)
            if ok and s < -0.002:
                cnt += 1
                if -s > deep:
                    deep, at = -s, tuple(round(c, 3) for c in V[i])
        # legs through the skirt's outer shell
        shtree = BVHTree.FromPolygons(V, [st["tris"][t] for t in st["shell_t"]], all_triangles=True)
        sides = []
        for j, p in enumerate(LV):
            q, n, _, d = shtree.find_nearest(p, 0.15)
            if q is None:
                sides.append(None)
                continue
            s, ok = over(p, q, n, d)
            sides.append(s if ok else None)
        if covered is None:
            cov[k] = [s is not None and s < 0 for s in sides]
            thru, tcnt, tat = 0.0, 0, None
        else:
            thru, tcnt, tat = 0.0, 0, None
            for j, s in enumerate(sides):
                if covered[k][j] and s is not None and s > 0.002:
                    tcnt += 1
                    if s > thru:
                        thru, tat = s, tuple(round(c, 3) for c in LV[j])
        sktree = BVHTree.FromPolygons(V, [st["tris"][t] for t in st["skirt_t"]], all_triangles=True)
        pairs = len(sktree.overlap(ltree))
        out[k] = dict(skirt_in_leg_mm=round(deep * 1000, 1), skirt_in_leg_verts=cnt, skirt_in_leg_at=at,
                      leg_through_mm=round(thru * 1000, 1), leg_through_verts=tcnt, leg_through_at=tat, pairs=pairs)
    return out, cov


def pose_identity():
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.matrix_basis.identity()
    bpy.context.view_layer.update()


rig.data.pose_position = "POSE"
pose_identity()
rest, covered = measure(bpy.context.evaluated_depsgraph_get())
print("OUT rest", json.dumps(rest))
skel = anim_poses.Skeleton("HUM_M")
res = {k: {"rest": rest[k], "loops": {}} for k in LENGTHS}
for label, tag, rg, path in anim_poses.loop_files("HUM_M", tags=TAGS):
    anim = anim_poses.Animation(path)
    n = int(round(anim.length * FPS))
    for k in LENGTHS:
        res[k]["loops"][f"{rg}:{tag}"] = {"length_s": round(anim.length, 3), "frames": n, "samples": []}
    for f in range(n):
        t = f / FPS
        anim_poses.apply(rig, anim_poses.world_deltas(skel, anim, t))
        bpy.context.view_layer.update()
        m, _ = measure(bpy.context.evaluated_depsgraph_get(), covered)
        for k in LENGTHS:
            res[k]["loops"][f"{rg}:{tag}"]["samples"].append(dict(frame=f, t=round(t, 3), **m[k]))
    for k in LENGTHS:
        L = res[k]["loops"][f"{rg}:{tag}"]
        a = max(L["samples"], key=lambda s: s["skirt_in_leg_mm"])
        b = max(L["samples"], key=lambda s: s["leg_through_mm"])
        p = max(L["samples"], key=lambda s: s["pairs"])
        L["worst"] = dict(skirt_in_leg=dict(mm=a["skirt_in_leg_mm"], frame=a["frame"], t=a["t"], at=a["skirt_in_leg_at"]),
                          leg_through=dict(mm=b["leg_through_mm"], frame=b["frame"], t=b["t"], at=b["leg_through_at"]),
                          pairs=dict(n=p["pairs"], frame=p["frame"], t=p["t"]),
                          frames_with_crossing=sum(1 for s in L["samples"] if s["pairs"] > 0))
        print(f"OUT {k} {rg}:{tag} ({n} frames)", json.dumps(L["worst"]), flush=True)
pose_identity()
rig.data.pose_position = "REST"
for k in LENGTHS:
    (OUTD / f"poses-{k}.json").write_text(json.dumps(res[k], indent=1), encoding="utf-8")
print("WROTE", OUTD)
