"""Pose check of the Harlequin Body Type 2 monocle's cord (tools/create_harlequin_m_monocle.py) over our suit, beside
Larian's untouched cord as the baseline. Never saves the workbench.

  tools\\bin\\blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/check_harlequin_m_monocle_poses.py -- [out=<folder>] [frames=10] [loops=idle,run]

The cord (HQM_MonocleCord, HQM_MonocleKnot, HQM_MonocleEnd: ours; the ref_Larian_Monocle* copies: Larian's as it
ships, at Larian's seat) against what it hangs past: our stock (HQM_Collar), the shirt (its collar), the jabot
(HQM_Cravat), the waistcoat, the body (HUM_M_NKD_Body_A_Mesh: neck and shoulders) and a head. The workbench has no head,
so one is imported for the run and thrown away: HUM_M_NKD_Head_A for the human loops and rest, ELF_M_NKD_Head_B for the
elf's (reference/game/vanilla/monocles/heads); its face bones, which the workbench rig lacks, are folded into their
nearest ancestor in the rig (Head_M): in the loops they move with the head, as nothing here animates the face.

Every animation set that wears HUM_M (anim_poses.loop_files: the human's and the elf's idle, walk, run and sprint; a
missing loop is an error), at `frames` even times [mine: 10, as the coat's check]. Per pose and cord, per obstacle:
crossing triangle pairs, cord vertices inside it (signed by its nearest face's normal) and the deepest, the least
clearance (signed) and the least distance (unsigned). The jabot is thin frills: a cord vertex behind a frill reads as
"inside" it, so for the jabot only the crossing pairs and the unsigned distance mean anything. Writes <out>/cord-poses.json; prints one table row per loop with the worst frame of each.
"""
import json
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Quaternion, Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import anim_poses  # noqa: E402

MM = 0.001
HEADS = ROOT / "reference/game/vanilla/monocles/heads"
HEAD_FOR = {"HUM_M": "HUM_M_NKD_Head_A", "ELF_M": "ELF_M_NKD_Head_B"}
CORD = ["HQM_MonocleCord", "HQM_MonocleKnot", "HQM_MonocleEnd"]
LARIAN = [n.replace("HQM_", "ref_Larian_") for n in CORD]
OBSTACLES = ["HQM_Collar", "HQM_Shirt", "HQM_Cravat", "HQM_Waistcoat", "HUM_M_NKD_Body_A_Mesh"]


def import_head(name, rig):
    """The head on the workbench rig: face bones folded into their nearest ancestor the rig has."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(HEADS / name / f"{name}.gltf"))
    new = [o for o in bpy.data.objects if o not in before]
    arm = next(o for o in new if o.type == "ARMATURE")
    head = next(o for o in new if o.type == "MESH" and o.name == f"{name}_Mesh")
    parent = {b.name: (b.parent.name if b.parent else None) for b in arm.data.bones}

    def known(b):
        while b is not None and b not in rig.data.bones:
            b = parent.get(b)
        return b
    groups = {g.index: g.name for g in head.vertex_groups}
    weights = []
    for v in head.data.vertices:
        w = {}
        for g in v.groups:
            b = known(groups[g.group])
            if b and g.weight > 0:
                w[b] = w.get(b, 0) + g.weight
        weights.append(w)
    mw = head.matrix_world.copy()
    for o in new:
        if o is not head:
            d, kind = o.data, o.type
            bpy.data.objects.remove(o, do_unlink=True)
            if d is not None and d.users == 0:
                (bpy.data.armatures if kind == "ARMATURE" else bpy.data.meshes).remove(d)
    head.parent = rig
    head.matrix_world = mw
    head.matrix_parent_inverse.identity()
    head.vertex_groups.clear()
    for m in list(head.modifiers):
        head.modifiers.remove(m)
    head.modifiers.new("Armature", "ARMATURE").object = rig
    for i, w in enumerate(weights):
        for b, x in w.items():
            g = head.vertex_groups.get(b) or head.vertex_groups.new(name=b)
            g.add([i], x, "REPLACE")
    head.name = "check_head_" + name
    return head


def mesh_now(o, dg):
    e = o.evaluated_get(dg)
    m = e.to_mesh()
    m.calc_loop_triangles()
    V = [o.matrix_world @ v.co for v in m.vertices]
    T = [tuple(t.vertices) for t in m.loop_triangles]
    e.to_mesh_clear()
    return V, T


def trees(obstacles, dg):
    out = {}
    for label, o in obstacles.items():
        V, T = mesh_now(o, dg)
        out[label] = BVHTree.FromPolygons(V, T, all_triangles=True)
    return out


def measure(cord_objs, obstacle_trees, dg):
    CV, CT, n = [], [], 0
    for o in cord_objs:
        V, T = mesh_now(o, dg)
        CV += V
        CT += [tuple(i + n for i in t) for t in T]
        n += len(V)
    ct = BVHTree.FromPolygons(CV, CT, all_triangles=True)
    zs = np.array([v.z for v in CV])
    out = {}
    for label, t in obstacle_trees.items():
        pairs = ct.overlap(t)
        inside, deepest, least, where, near = 0, 0.0, 1e9, None, 1e9
        for p in CV:
            q, nn, _, d = t.find_nearest(p, 0.06)
            if q is None:
                continue
            near = min(near, d)
            if (p - q).dot(nn) < 0:
                inside += 1
                if d > deepest:
                    deepest, where = d, p
                least = min(least, -d)
            else:
                least = min(least, d)
        cz = sorted({round(float(CV[CT[a][0]].z), 2) for a, _ in pairs})
        out[label] = dict(pairs=len(pairs), inside=inside, deepest_mm=round(deepest / MM, 1),
                          deepest_at=None if where is None else [round(c, 3) for c in where],
                          least_clearance_mm=round(least / MM, 1) if least < 1e8 else None,
                          least_distance_mm=round(near / MM, 1) if near < 1e8 else None,
                          crossing_heights=[cz[0], cz[-1]] if cz else None)
    out["_cord_z"] = [round(float(zs.min()), 3), round(float(zs.max()), 3)]
    return out


def main():
    opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a)
    out = Path(opts.get("out", ROOT / "projects/harlequin/review/bt2/monocle-r1"))
    out = out if out.is_absolute() else ROOT / out
    NF = int(opts.get("frames", 10))
    rig = bpy.data.objects["Armature"]
    rig.data.pose_position = "REST"
    for n in LARIAN:                                    # their collection is excluded from the view layer
        o = bpy.data.objects[n]
        if o.name not in bpy.context.view_layer.objects:
            bpy.context.scene.collection.objects.link(o)
    cords = {"ours": [bpy.data.objects[n] for n in CORD], "larian": [bpy.data.objects[n] for n in LARIAN]}
    heads = {r: import_head(h, rig) for r, h in HEAD_FOR.items()}
    obst = {n: bpy.data.objects[n] for n in OBSTACLES}
    skel = anim_poses.Skeleton("HUM_M")
    tags = opts["loops"].split(",") if "loops" in opts else None
    poses = [("rest", "HUM_M", None)]
    for label, tag, r, path in anim_poses.loop_files("HUM_M", tags):
        anim = anim_poses.Animation(path)
        for k in range(NF):
            t = anim.length * k / NF
            poses.append((f"{r}:{tag}-{t:.2f}", r, anim_poses.world_deltas(skel, anim, t)))
    saved = {pb.name: (pb.rotation_mode, pb.rotation_quaternion.copy(), pb.location.copy(), pb.scale.copy())
             for pb in rig.pose.bones}
    results, t0 = {}, time.time()
    try:
        rig.data.pose_position = "POSE"
        for name, r, deltas in poses:
            for pb in rig.pose.bones:
                pb.rotation_mode = "QUATERNION"
                pb.rotation_quaternion = Quaternion((1, 0, 0, 0))
                pb.location = Vector()
                pb.scale = Vector((1, 1, 1))
            if deltas:
                anim_poses.apply(rig, deltas)
            bpy.context.view_layer.update()
            dg = bpy.context.evaluated_depsgraph_get()
            ob = trees(dict(obst, head=heads[r]), dg)
            results[name] = {who: measure(objs, ob, dg) for who, objs in cords.items()}
            o, l_ = results[name]["ours"], results[name]["larian"]
            print(f"OUT {name} {time.time() - t0:.0f}s | ours " + " ".join(
                f"{k}:{v['pairs']}/{v['deepest_mm']}" for k, v in o.items() if not k.startswith("_")) + " | larian " + " ".join(
                f"{k}:{v['pairs']}/{v['deepest_mm']}" for k, v in l_.items() if not k.startswith("_")), flush=True)
    finally:
        for pb in rig.pose.bones:
            mode, q, loc, scl = saved[pb.name]
            pb.rotation_quaternion, pb.location, pb.scale, pb.rotation_mode = q, loc, scl, mode
        rig.data.pose_position = "REST"
        bpy.context.view_layer.update()
    table = {}
    for name, row in results.items():
        loop = name.rsplit("-", 1)[0] if name != "rest" else "rest"
        for who, m in row.items():
            e = table.setdefault(loop, {}).setdefault(who, {})
            for k, v in m.items():
                if k.startswith("_"):
                    continue
                w = e.setdefault(k, dict(pairs=0, inside=0, deepest_mm=0.0, least_clearance_mm=1e9, least_distance_mm=1e9))
                if v["least_distance_mm"] is not None and v["least_distance_mm"] < w["least_distance_mm"]:
                    w["least_distance_mm"], w["least_distance_frame"] = v["least_distance_mm"], name
                if v["pairs"] > w["pairs"]:
                    w["pairs"], w["pairs_frame"] = v["pairs"], name
                if v["deepest_mm"] > w["deepest_mm"]:
                    w["deepest_mm"], w["deepest_frame"], w["deepest_at"] = v["deepest_mm"], name, v["deepest_at"]
                w["inside"] = max(w["inside"], v["inside"])
                if v["least_clearance_mm"] is not None and v["least_clearance_mm"] < w["least_clearance_mm"]:
                    w["least_clearance_mm"], w["least_frame"] = v["least_clearance_mm"], name
    out.mkdir(parents=True, exist_ok=True)
    (out / "cord-poses.json").write_text(json.dumps(dict(frames=NF, heads=HEAD_FOR, table=table, poses=results), indent=1),
                                         encoding="utf-8")
    for loop, e in table.items():
        for who, m in e.items():
            print("TABLE", loop, who, " ".join(f"{k}: pairs {v['pairs']} deepest {v['deepest_mm']} least {v['least_clearance_mm']} near {v['least_distance_mm']}"
                                               for k, v in m.items()))
    print("WROTE", out / "cord-poses.json", f"{time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
