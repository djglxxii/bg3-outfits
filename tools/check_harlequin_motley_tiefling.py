"""Harlequin Motley on a tiefling: her own fit (TIF_F.glb) against her body in the game's loops (1.0.0.54). Never saves.

Tieflings (Body Type 1) have no idle or locomotion of their own (Models.listing.txt: TIF_F_Rig_DFLT holds NPC and
character-creation clips only), so they move with HUM_F_Rig's idle, walk, run and sprint (anim_poses.loop_files with
rigs=("HUM_F",)); sampled at `frames` even times [mine: 10, as the coat's check].

Three cases per pose, the same weights, the workbench Armature:
- human:  the HUM_F fit over HUM_F_NKD_Body_A (the baseline; it is what humans, elves and drow wear, unchanged);
- before: the HUM_F fit over TIF_F_NKD_Body_A (what the user saw);
- after:  the TIF_F fit (tools/fit_harlequin_motley_tiefling.py, its field in reference/game/harlequin/tif-field.npz) over
          TIF_F_NKD_Body_A, bound to the workbench Armature by its own vertex groups.
For each: vertices more than 1 mm inside the body (nearest point within 50 mm, on the body's normal side; vertices inside
her tail where it comes out left out, the tail covers them: the fit's `free`), the deepest, and where (2 cm cells, rest
positions); the back (y < -0.02, z 1.0-1.3) separately. At rest also the crossing triangle pairs between the pieces.

  blender.cmd --background reference/game/workbench/harlequin.blend --python-exit-code 1
      --python tools/check_harlequin_motley_tiefling.py -- [frames=10] [json=projects/harlequin-motley/review/tiefling-poses.json]
"""
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Quaternion, Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import anim_poses  # noqa: E402
import fit_harlequin_motley_tiefling as fit  # noqa: E402

opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a)
FRAMES = int(opts.get("frames", 10))
rig = bpy.data.objects["Armature"]
own = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
sc = bpy.context.scene.collection
F = np.load(fit.FIELD)
assert list(F["pieces"]) == fit.PIECES


def out(*a):
    print("OUT", *a, flush=True)


tif, added = fit.import_tif()
missing = sorted({g.name for g in tif.vertex_groups} - set(rig.data.bones.keys()))
heavy = 0
for v in tif.data.vertices:
    heavy += sum(g.weight for g in v.groups if tif.vertex_groups[g.group].name in missing) > 0.5
out(f"TIF_F groups the workbench rig lacks: {missing}; vertices mostly on them: {heavy}")
for m in list(tif.modifiers):
    tif.modifiers.remove(m)
mw = tif.matrix_world.copy()
tif.parent = None
tif.matrix_world = mw
mod = tif.modifiers.new("Armature", "ARMATURE")
mod.object = rig


def joined(name, offset=None):
    objs = []
    i = 0
    for n, k in zip(fit.PIECES, F["counts"]):
        o = bpy.data.objects[n]
        c = o.copy()
        c.data = o.data.copy()
        sc.objects.link(c)
        if offset is not None:
            inv = o.matrix_world.inverted().to_3x3()
            for j, v in enumerate(c.data.vertices):
                v.co += inv @ Vector(offset[i + j])
        i += k
        objs.append(c)
    return objs


human = joined("human")
after = joined("after", F["D"])
P0 = F["P0"]
counts = list(F["counts"])
split = np.cumsum([0] + counts)


def evaluated(o, dg):
    e = o.evaluated_get(dg)
    m = e.to_mesh()
    m.calc_loop_triangles()
    V = np.array([tuple(o.matrix_world @ v.co) for v in m.vertices])
    T = [tuple(t.vertices) for t in m.loop_triangles]
    e.to_mesh_clear()
    return V, T


def body_tree(o, dg, _unused=False):
    V, T = evaluated(o, dg)
    t = BVHTree.FromPolygons([Vector(p) for p in V], T, all_triangles=True)
    return t, np.zeros(len(T), bool)


def cloth(objs, dg):
    Vs = [evaluated(o, dg)[0] for o in objs]
    return np.concatenate(Vs)


# rest: which cloth vertices lie inside her tail (left out), and the crossings between the pieces
dg = bpy.context.evaluated_depsgraph_get()
FREE = F["free"]
out(f"cloth vertices inside her tail, left out: {int(FREE.sum())}")
BACK = (P0[:, 1] < -0.02) & (P0[:, 2] > 1.0) & (P0[:, 2] < 1.3)


def crossings(objs, dg):
    trees = []
    for o in objs:
        V, T = evaluated(o, dg)
        trees.append(BVHTree.FromPolygons([Vector(p) for p in V], T, all_triangles=True))
    res = {}
    for a in range(len(objs)):
        for b in range(a + 1, len(objs)):
            n = len(trees[a].overlap(trees[b]))
            if n:
                res[f"{fit.PIECES[a][3:]}-{fit.PIECES[b][3:]}"] = n
    return res


rest_x = {"human": crossings(human, dg), "after": crossings(after, dg)}
out(f"rest crossings between pieces: HUM_F fit {rest_x['human']}, TIF_F fit {rest_x['after']}")


def inside(V, tm):
    t, mask = tm
    depth = np.zeros(len(V))
    for i, p in enumerate(V):
        if FREE[i]:
            continue
        q, nn, f, d = t.find_nearest(Vector(p), 0.05)
        if q is None or mask[f]:
            continue
        o = (Vector(p) - q).dot(nn)
        if o < 0 and -o > 0.5 * d:
            depth[i] = -o
    return depth


def summary(depth):
    s = {}
    for part, sel in (("all", np.ones(len(depth), bool)), ("back", BACK)):
        d = np.where(sel, depth, 0)
        k = d > 0.001
        row = {"n_over_1mm": int(k.sum()), "deepest_mm": round(float(d.max()) * 1000, 2)}
        if k.any():
            i = int(d.argmax())
            row["at"] = [round(float(x), 2) for x in P0[i]]
            row["piece"] = fit.PIECES[int(np.searchsorted(split, i, side="right") - 1)]
        s[part] = row
    return s


results = {"rest_crossings": rest_x, "frames": FRAMES, "poses": {}}
saved = {pb.name: (pb.rotation_mode, pb.rotation_quaternion.copy(), pb.location.copy(), pb.scale.copy())
         for pb in rig.pose.bones}
pp = rig.data.pose_position
skel = anim_poses.Skeleton("HUM_F")
poses = [("rest", None)]
for label, tag, r, path in anim_poses.loop_files("HUM_F", rigs=("HUM_F",)):
    anim = anim_poses.Animation(path)
    for k in range(FRAMES):
        t = anim.length * k / FRAMES
        poses.append((f"{tag}-{t:.2f}", anim_poses.world_deltas(skel, anim, t)))
try:
    rig.data.pose_position = "POSE"
    for name, deltas in poses:
        for pb in rig.pose.bones:
            pb.rotation_mode = "QUATERNION"
            pb.rotation_quaternion = Quaternion((1, 0, 0, 0))
            pb.location = Vector()
            pb.scale = Vector((1, 1, 1))
        if deltas is not None:
            anim_poses.apply(rig, deltas)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        Th, Tt = body_tree(own, dg), body_tree(tif, dg, True)
        Vh, Va = cloth(human, dg), cloth(after, dg)
        row = {"human": summary(inside(Vh, Th)), "before": summary(inside(Vh, Tt)), "after": summary(inside(Va, Tt))}
        results["poses"][name] = row
        out(f"{name:12s} " + "  ".join(f"{c}: all {row[c]['all']['n_over_1mm']:4d}/{row[c]['all']['deepest_mm']:5.1f} "
                                       f"back {row[c]['back']['n_over_1mm']:4d}/{row[c]['back']['deepest_mm']:5.1f}"
                                       for c in ("human", "before", "after")))
finally:
    rig.data.pose_position = pp
    for pb in rig.pose.bones:
        m, q, l, s = saved[pb.name]
        pb.rotation_mode, pb.rotation_quaternion, pb.location, pb.scale = m, q, l, s

agg = {}
for name, row in results["poses"].items():
    loop = name.split("-")[0]
    for c in ("human", "before", "after"):
        for part in ("all", "back"):
            a = agg.setdefault(loop, {}).setdefault(c, {}).setdefault(part, {"frames_with": 0, "deepest_mm": 0.0})
            a["frames_with"] += row[c][part]["n_over_1mm"] > 0
            if row[c][part]["deepest_mm"] > a["deepest_mm"]:
                a["deepest_mm"] = row[c][part]["deepest_mm"]
                a["at"], a["piece"] = row[c][part].get("at"), row[c][part].get("piece")
results["by_loop"] = agg
for loop, r in agg.items():
    out(f"{loop:7s} " + "  ".join(f"{c}: all {r[c]['all']['frames_with']}f {r[c]['all']['deepest_mm']:.1f} mm "
                                  f"{r[c]['all'].get('piece', '')} {r[c]['all'].get('at', '')}; back {r[c]['back']['frames_with']}f "
                                  f"{r[c]['back']['deepest_mm']:.1f}" for c in ("human", "before", "after")))
if "json" in opts:
    p = ROOT / opts["json"]
    p.write_text(json.dumps(results, indent=1), encoding="utf-8")
    out("wrote", p)
