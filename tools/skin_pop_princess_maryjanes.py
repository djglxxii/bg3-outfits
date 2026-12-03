"""Pop Princess shoes item (Mary Janes, 2026-12-03), stage 4: skin weights for the leg warmers over the Sock Hop Mary Janes.

Run after tools/create_pop_princess_warmers.py (--shoe=maryjane, the default), which rebuilds PP_Warmer and drops its weights:

  blender.cmd --background reference/game/workbench/pop-princess.blend --python-exit-code 1
      --python tools/skin_pop_princess_maryjanes.py -- [--save] [--report=<json>]

The Mary Janes' pieces (SH_ShoeUpper, SH_ShoeSole, SH_ShoeStrap, SH_ShoeBuckle, SH_Sock, SH_Leg_Skin) keep the weights
they came with from the Sock Hop workbench (tools/skin_sock_hop_shoes.py, passed in game): everything follows the
reshaped lower leg, rigid below z 0.25 on 0.8 shin (Knee_*) and 0.2 foot (Ankle_*), blending to the body's own weights
by z 0.40.

The warmer follows what it sits on, by the same rule (references/skinning.md, "everything follows what it sits on"):
- below z 0.25 the leg piece's rigid blend, exactly, as the shoe, strap, buckle and sock have it, so the bottom band
  and the hem move by the same transform as the shoe they rest on;
- above it, the leg piece's own weights at the nearest point of its surface (interpolated across its triangle), so
  the folds and the top band move with the calf under them.
Each side by the sign of x. At most four influences a vertex, weights under 0.01 dropped, normalized.
"""
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import skinlib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
REPORT = Path(OPT.get("report", ROOT / "projects/pop-princess/review/stage4-maryjanes-skin.json"))
RIG, WARMER, LEG = "Armature", "PP_Warmer", "SH_Leg_Skin"
SHIN, FOOT, RIGID_BELOW = 0.8, 0.2, 0.25       # tools/skin_sock_hop_shoes.py [passed in game]

rig = bpy.data.objects[RIG]
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
leg = bpy.data.objects[LEG]
LV = sl.world_verts(leg)
LW = sl.vertex_weights(leg)
leg.data.calc_loop_triangles()
LT = [tuple(t.vertices) for t in leg.data.loop_triangles]
tree = BVHTree.FromPolygons(LV, LT, all_triangles=True)


def lerp_weights(p):
    loc, _n, ti, _d = tree.find_nearest(p)
    a, b, c = LT[ti]
    bary = barycentric_transform(loc, LV[a], LV[b], LV[c], Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)))
    out = {}
    for k, s in zip((a, b, c), bary):
        for g, w in LW[k].items():
            out[g] = out.get(g, 0.0) + max(s, 0.0) * w
    return out


def tidy(w):
    w = sorted(((g, v) for g, v in w.items() if v >= 0.01), key=lambda e: -e[1])[:4]
    s = sum(v for _, v in w)
    return {g: v / s for g, v in w}


# check the leg piece really is rigid below RIGID_BELOW, so the rule matches the shoe's
rigid_dev = 0.0
for p, w in zip(LV, LW):
    if p.z < RIGID_BELOW - 0.01:
        side = "L" if p.x > 0 else "R"
        rigid_dev = max(rigid_dev, abs(w.get(f"Knee_{side}", 0) - SHIN), abs(w.get(f"Ankle_{side}", 0) - FOOT))
print(f"OUT the leg piece below z {RIGID_BELOW}: largest departure from {SHIN}/{FOOT}: {rigid_dev:.4f}")

wv = sl.world_verts(bpy.data.objects[WARMER])
weights = []
for p in wv:
    side = "L" if p.x > 0 else "R"
    if p.z < RIGID_BELOW:
        weights.append({f"Knee_{side}": SHIN, f"Ankle_{side}": FOOT})
    else:
        weights.append(tidy(lerp_weights(p)))
sl.bind(bpy.data.objects[WARMER], rig, weights)
summary = sl.summary(bpy.data.objects[WARMER], weights)
print("OUT " + summary)
rows = {}
for z in (0.10, 0.20, 0.26, 0.30, 0.36, 0.40, 0.46, 0.52):
    ring = [w for p, w in zip(wv, weights) if p.x > 0 and abs(p.z - z) < 0.006]
    if ring:
        rows[f"{z:.2f}"] = {g: round(sum(w.get(g, 0) for w in ring) / len(ring), 3) for g in sorted({g for w in ring for g in w})}
        print(f"OUT warmer z {z:.2f} mean weights (left):", rows[f"{z:.2f}"])
REPORT.write_text(json.dumps(dict(method="the leg piece's weights (Sock Hop); rigid shin/foot below z 0.25",
                                  leg_rigid_departure=round(rigid_dev, 4), warmer_left_by_height=rows, summary=summary),
                             indent=1) + "\n", encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
