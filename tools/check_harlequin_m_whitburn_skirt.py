"""The Whitburn coat's skinned skirt shape against the legs, in the game's loops (Harlequin Body Type 2, 1.0.0.48). Never
saves. The same measures as tools/whitburn_mock_poses.py, so the numbers read beside the mock-up's (Larian's weights
as they are, reference/game/harlequin-bt2/whitburn-coat/poses-orig.json and poses-knee.json).

  blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/check_harlequin_m_whitburn_skirt.py -- [--tags=walk,run,sprint,idle] [--fps=30] [--out=<json>]

The skinned shape is what the cloth's drive pulls each particle toward (AnimDriveSpringForce), so where the legs pass it
the cloth is pulled into them and only the body's colliders push it out (references/cloth.md §3, §9). Two shapes:
- shell: HQM_WBShell below SKIRT_TOP (shell, lining, bindings); its outer shell's triangles for "leg_through";
- waistcoat: the long waistcoat's front below the belt (HQM_WBCoat, parts waistcoat*), skinned, not cloth.
Per frame: skirt_in_leg (shape vertices more than 2 mm inside the trousers or boots, mm and count), leg_through
(trouser and boot vertices under the shape at rest and more than 2 mm outside it in the pose), pairs (crossing
triangle pairs). Every animation set that wears HUM_M (anim_poses.loop_files: the human's and the elf's), sampled at
the loop's own frame rate (30 a second), root motion removed.
"""
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import anim_poses  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in ARGS if a.startswith("--"))
TAGS = OPT.get("tags", "walk,run,sprint,idle").split(",")
FPS = float(OPT.get("fps", 30))
OUTF = Path(OPT.get("out", ROOT / "reference/game/harlequin-bt2/whitburn-coat/poses-1048-skirt.json"))
SKIRT_TOP = 1.10
rig = bpy.data.objects["Armature"]
LEGS = [bpy.data.objects[n] for n in ("HQM_Trousers", "HQM_BootShell")]
SHAPES = {"shell": (bpy.data.objects["HQM_WBShell"], None, ("coat_shell",)),
          "waistcoat": (bpy.data.objects["HQM_WBCoat"], ("waistcoat", "waistcoat_binding", "waistcoat_button"),
                        ("waistcoat",))}


def static(o, parts, outer):
    me = o.data
    a = np.zeros(len(me.vertices), int)
    me.attributes["HQM_Part"].data.foreach_get("value", a)
    pn = np.array(o["part_names"])[a]
    me.calc_loop_triangles()
    tris = [tuple(t.vertices) for t in me.loop_triangles]
    rest = np.array([tuple(o.matrix_world @ v.co) for v in me.vertices])
    use = (rest[:, 2] < SKIRT_TOP) & (np.isin(pn, parts) if parts else True)
    sv = np.flatnonzero(use)
    st = [i for i, t in enumerate(tris) if all(use[k] for k in t)]
    ot = [i for i in st if pn[tris[i][0]] in outer]
    return dict(tris=tris, skirt_v=sv, skirt_t=st, shell_t=ot)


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


ST = {k: static(*v) for k, v in SHAPES.items()}


def measure(dg, covered=None):
    LV, LT = legs_mesh(dg)
    ltree = BVHTree.FromPolygons(LV, LT, all_triangles=True)
    res, cov = {}, {}
    for k, (o, _, _) in SHAPES.items():
        st = ST[k]
        V = evaluated(o, dg)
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
        shtree = BVHTree.FromPolygons(V, [st["tris"][t] for t in st["shell_t"]], all_triangles=True)
        sides = []
        for p in LV:
            q, n, _, d = shtree.find_nearest(p, 0.15)
            if q is None:
                sides.append(None)
                continue
            s, ok = over(p, q, n, d)
            sides.append(s if ok else None)
        thru, tcnt, tat = 0.0, 0, None
        if covered is None:
            cov[k] = [s is not None and s < 0 for s in sides]
        else:
            for j, s in enumerate(sides):
                if covered[k][j] and s is not None and s > 0.002:
                    tcnt += 1
                    if s > thru:
                        thru, tat = s, tuple(round(c, 3) for c in LV[j])
        sktree = BVHTree.FromPolygons(V, [st["tris"][t] for t in st["skirt_t"]], all_triangles=True)
        res[k] = dict(skirt_in_leg_mm=round(deep * 1000, 1), skirt_in_leg_verts=cnt, skirt_in_leg_at=at,
                      leg_through_mm=round(thru * 1000, 1), leg_through_verts=tcnt, leg_through_at=tat,
                      pairs=len(sktree.overlap(ltree)))
    return res, cov


def pose_identity():
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.matrix_basis.identity()
    bpy.context.view_layer.update()


rig.data.pose_position = "POSE"
pose_identity()
rest, covered = measure(bpy.context.evaluated_depsgraph_get())
print("OUT rest", json.dumps(rest), flush=True)
skel = anim_poses.Skeleton("HUM_M")
res = {k: {"rest": rest[k], "loops": {}} for k in SHAPES}
for label, tag, rg, path in anim_poses.loop_files("HUM_M", tags=TAGS):
    anim = anim_poses.Animation(path)
    n = int(round(anim.length * FPS))
    for k in SHAPES:
        res[k]["loops"][f"{rg}:{tag}"] = {"length_s": round(anim.length, 3), "frames": n, "samples": []}
    for f in range(n):
        t = f / FPS
        anim_poses.apply(rig, anim_poses.world_deltas(skel, anim, t))
        bpy.context.view_layer.update()
        m, _ = measure(bpy.context.evaluated_depsgraph_get(), covered)
        for k in SHAPES:
            res[k]["loops"][f"{rg}:{tag}"]["samples"].append(dict(frame=f, t=round(t, 3), **m[k]))
    for k in SHAPES:
        L = res[k]["loops"][f"{rg}:{tag}"]
        a = max(L["samples"], key=lambda s: s["skirt_in_leg_mm"])
        b = max(L["samples"], key=lambda s: s["leg_through_mm"])
        p = max(L["samples"], key=lambda s: s["pairs"])
        L["worst"] = dict(skirt_in_leg=dict(mm=a["skirt_in_leg_mm"], frame=a["frame"], at=a["skirt_in_leg_at"]),
                          leg_through=dict(mm=b["leg_through_mm"], frame=b["frame"], at=b["leg_through_at"]),
                          pairs=dict(n=p["pairs"], frame=p["frame"]),
                          frames_with_crossing=sum(1 for s in L["samples"] if s["pairs"] > 0))
        print(f"OUT {k} {rg}:{tag} ({n} frames)", json.dumps(L["worst"]), flush=True)
pose_identity()
rig.data.pose_position = "REST"
OUTF.parent.mkdir(parents=True, exist_ok=True)
OUTF.write_text(json.dumps(res, indent=1), encoding="utf-8")
print("WROTE", OUTF)
