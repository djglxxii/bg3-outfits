"""Mulhorandi Priestess Outfit: the jewels against the moving body (collar, cuffs, arm rings).

Poses: rest; the game's standing idle at four times; both arms raised 45 and 90 degrees to the side (the photo-mode
poses lift them at least that far); each wrist bent 40 degrees four ways. For each piece and pose it prints how many of
its vertices are under the posed skin and the deepest, in mm. Read-only: nothing is saved.

  blender.cmd --background reference/game/bodies/HUM_F/HUM_F_reference.blend --python-exit-code 1
      --python tools/check_mulhorandi_jewels_poses.py --
"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from mulhorandi_lib import *  # noqa: E402,F401,F403
from mulhorandi_lib import _skel  # noqa: E402
import anim_poses as ap  # noqa: E402

NAMES = ["MP_Collar", "MP_Cuff_L", "MP_Cuff_R", "MP_ArmRings_L", "MP_ArmRings_R"]
before = set(bpy.data.objects)
with bpy.data.libraries.load(str(ROOT / "reference/game/workbench/mulhorandi-priestess-jewels.blend")) as (src, dst):
    dst.objects = [n for n in NAMES if n in src.objects]
PIECES = {}
for o in dst.objects:
    scene.collection.objects.link(o)
    o.parent = rig
    o.matrix_parent_inverse = rig.matrix_world.inverted()
    for m in o.modifiers:
        if m.type == "ARMATURE":
            m.object = rig
    PIECES[o.name.split(".")[0]] = o
for o in set(bpy.data.objects) - before - set(dst.objects):
    bpy.data.objects.remove(o)


def posed(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    e = ob.evaluated_get(dg)
    me = e.to_mesh()
    P = np.array([tuple(e.matrix_world @ v.co) for v in me.vertices])
    F = [tuple(p.vertices) for p in me.polygons]
    e.to_mesh_clear()
    return P, F


def clear():
    for pb in rig.pose.bones:
        pb.matrix_basis.identity()


def turn(bone, axis, deg):
    """Turn a pose bone about a world axis through its head."""
    pb = rig.pose.bones[bone]
    head = rig.matrix_world @ pb.head
    R = Matrix.Translation(head) @ Matrix.Rotation(math.radians(deg), 4, Vector(axis)) @ Matrix.Translation(-head)
    pb.matrix = rig.matrix_world.inverted() @ R @ rig.matrix_world @ pb.matrix
    bpy.context.view_layer.update()


POSES = {"rest": lambda: None}
idle = ROOT / "reference/game/anims/HUM_F_Rig_DFLT_IDLE_Still_Peace_01.dae"
if idle.is_file():
    an = ap.Animation(idle)
    for k in range(4):
        POSES[f"idle {k}/4"] = (lambda t=an.length * k / 4: ap.apply(rig, ap.world_deltas(_skel, an, t)))
for deg in (45, 90):
    POSES[f"arms up {deg}"] = (lambda d=deg: (turn("Shoulder_L", (0, 1, 0), -d), turn("Shoulder_R", (0, 1, 0), d)))
for lab, axis in (("in", (0, 0, 1)), ("out", (0, 0, -1)), ("up", (0, 1, 0)), ("down", (0, -1, 0))):
    POSES[f"wrists bent {lab}"] = (lambda a=axis: (turn("Wrist_L", a, 40), turn("Wrist_R", a, -40)))

for stem in ("CMBT_Skill_Fly_01_Cast", "CMBT_Skill_JumpFlight_01_Ascend", "CMBT_Skill_Power_01_Attack", "CMBT_Skill_Fly_01_Takeoff"):
    f_ = ROOT / f"reference/game/anims/HUM_F_Rig_DFLT_{stem}.dae"          # the game's own arm-raising moves: the shoulder blades lift with the arms
    if f_.is_file():
        an_ = ap.Animation(f_)
        for k in range(1, 6):
            POSES[f"{stem[11:]} {k}/6"] = (lambda a=an_, t=an_.length * k / 6: ap.apply(rig, ap.world_deltas(_skel, a, t)))
print("OUT pose".ljust(30) + "".join(n[3:].rjust(18) for n in PIECES))
for name, pose in POSES.items():
    clear()
    pose()
    bpy.context.view_layer.update()
    BP, BF = posed(body)
    tree = BVHTree.FromPolygons([tuple(v) for v in BP], BF)
    row = []
    for n, o in PIECES.items():
        P, _ = posed(o)
        deep = []
        for q in P[::3]:
            c, nrm, *_ = tree.find_nearest(Vector(q))
            deep.append((Vector(q) - c).dot(nrm))
        deep = np.array(deep)
        row.append(f"{int((deep < 0).sum()) * 3:6d} v {1000 * min(deep.min(), 0):6.1f} mm")
    print(("OUT " + name).ljust(30) + "".join(r.rjust(18) for r in row))
clear()
