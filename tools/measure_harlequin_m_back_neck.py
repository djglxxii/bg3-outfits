"""Harlequin Body Type 2 (HUM_M): how much shirt shows between the stock (HQM_Collar) and the waistcoat's back neckline,
seen from behind, at rest and in the game's loops (anim_poses.loop_files("HUM_M"): the human's and the elf's idle,
walk, run and sprint; a missing loop is an error).

The suit alone, as the Costume is worn without the coat. Parallel rays from behind, on a grid round the posed neck
(Neck_M's head; GRID mm apart [mine]), level and from 30 degrees above. Each ray takes the first suit piece or skin it
meets (the body without the regions the suit and boots hide in game). In each vertical column of the grid, the strip is what lies between the waistcoat's highest hit and the stock's
lowest hit above it that is neither (shirt, skin or nothing): its height in the picture (mm). Reports per pose the
largest strip, where (azimuth round the neck), and how many columns show any.

  tools\\bin\\blender.cmd --background <blend> --python-exit-code 1 --python tools/measure_harlequin_m_back_neck.py --
      [out=<json>] [frames=10] [loops=idle,run] [--rest-only]
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Quaternion, Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import anim_poses  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a.split("=", 1) for a in ARGS if "=" in a)
NF = int(OPT.get("frames", 10))
GRID = 0.5e-3
PIECES = ["HQM_Collar", "HQM_Waistcoat", "HQM_Shirt", "HQM_Cravat", "HQM_Buttons", "HUM_M_NKD_Body_A_Mesh"]
rig = bpy.data.objects["Armature"]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import layerlib as ll  # noqa: E402
import meshlib as ml  # noqa: E402
MASK = (50, 30, 65, 80, 110, 130, 185, 15, 36, 150)   # the suit's and boots' hidden body regions (as the coat's checks)
_body = bpy.data.objects["HUM_M_NKD_Body_A_Mesh"]
_code = ml.body_region_codes(_body, MASK[0])
HIDDEN = {i for i, c in enumerate(_code) if any(abs(c - h) <= 2.5 for h in MASK)}


def strip(dg, tilt):
    tree, owner = ll.owned_tree([bpy.data.objects[n] for n in PIECES], dg, hidden={_body.name: HIDDEN})
    nk = rig.matrix_world @ rig.pose.bones["Neck_M"].head
    d = Vector((0, math.cos(math.radians(tilt)), -math.sin(math.radians(tilt))))   # from behind, looking forward
    up = Vector((0, math.sin(math.radians(tilt)), math.cos(math.radians(tilt))))
    return ll.seen_strip(tree, owner, nk, d, up, np.arange(-0.07, 0.0701, 1e-3), np.arange(-0.06, 0.06, GRID),
                         "HQM_Waistcoat", "HQM_Collar")


def zero():
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = Quaternion((1, 0, 0, 0))
        pb.location = Vector()
        pb.scale = Vector((1, 1, 1))


POSES = {"rest": None}
if "--rest-only" not in ARGS:
    skel = anim_poses.Skeleton("HUM_M")
    tags = OPT["loops"].split(",") if "loops" in OPT else None
    for label, tag, r, path in anim_poses.loop_files("HUM_M", tags):
        anim = anim_poses.Animation(path)
        for k in range(NF):
            t = anim.length * k / NF
            POSES[f"{r}:{tag}-{t:.2f}"] = anim_poses.world_deltas(skel, anim, t)
res = {}
rig.data.pose_position = "POSE"
try:
    for name, deltas in POSES.items():
        zero()
        if deltas:
            anim_poses.apply(rig, deltas)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        res[name] = {f"tilt_{t}": strip(dg, t) for t in (0, 30)}
        print("OUT", name, res[name])
finally:
    zero()
    rig.data.pose_position = "REST"
table = {}
for name, r in res.items():
    loop = "rest" if name == "rest" else name.rsplit("-", 1)[0]
    for tilt, v in r.items():
        e = table.setdefault(loop, {}).setdefault(tilt, dict(largest_strip_mm=0.0, frame=None, columns_max=0))
        if v["largest_strip_mm"] > e["largest_strip_mm"]:
            e.update(largest_strip_mm=v["largest_strip_mm"], frame=name, at_x_mm=v["at_x_mm"], shows=v["shows"])
        e["columns_max"] = max(e["columns_max"], v["columns_showing"])
out = Path(OPT.get("out", ROOT / "projects/harlequin/review/bt2/fix-r4/back-neck.json"))
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(dict(table=table, poses=res), indent=1), encoding="utf-8")
for loop, e in table.items():
    print("TABLE", loop, json.dumps(e))
print("WROTE", out)
