"""Santa's Enchantress Outfit, stage 4: skin weights for the opera gloves and their fur cuffs (HUM_F,
projects/santa-enchantress-gloves).

  blender.cmd --background reference/game/workbench/santa-enchantress.blend --python-exit-code 1
      --python tools/skin_santa_enchantress_gloves.py -- [--save]

As the Harlequin glove (tools/skin_harlequin_glove.py, passed in game): each vertex takes the body's weights at the
nearest place on that arm's skin, the arm's own bones only (Shoulder, Elbow, Wrist, Finger of that side). The fur cuff
takes them at the place under it (the nearest arm skin to the point straight in toward the arm's axis), so the roll moves
with the arm under it; the fur cards take the cuff's at their roots.
"""
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import skinlib as sl  # noqa: E402

SAVE = "--save" in sys.argv
ARM = ("Shoulder", "Elbow", "Wrist", "Finger")
rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BW, BV = sl.vertex_weights(body), sl.world_verts(body)
J = lambda n: Vector(rig.matrix_world @ rig.data.bones[n].head_local)   # noqa: E731


def arm_bone(b, s):
    return (b.endswith("_" + s) or f"_{s}_" in b) and any(k in b for k in ARM)


src = {}
for s in ("L", "R"):
    share = lambda i, s=s: sum(x for b, x in BW[i].items() if arm_bone(b, s))   # noqa: E731
    src[s] = sl.SkinSource(body, lambda t, c, share=share: min(share(i) for i in t.vertices) > 0.5, BW, BV)


KEEP_ALL = True   # v2: all the skin's own bones, not the arm's only: with the arm's only, near the armpit the glove and
                  # cuff left the skin by 20 to 30 mm in the idle (the skin there also follows the clavicle and spine)


def at(p):
    s = "L" if p.x > 0 else "R"
    other = "R" if s == "L" else "L"
    w = src[s].weights_at(p)
    if KEEP_ALL:
        return sl.finish({k: v for k, v in w.items() if not (k.endswith("_" + other) or f"_{other}_" in k)})
    return sl.finish({k: v for k, v in w.items() if arm_bone(k, s)})


glove = bpy.data.objects["SE_Gloves"]
V = sl.world_verts(glove)
w = [at(p) for p in V]
sl.bind(glove, rig, w)
print("OUT", str(sl.summary(glove, w))[:300])

fur = bpy.data.objects["SE_GloveFur"]
FV = sl.world_verts(fur)
fw = []
for p in FV:
    s = "L" if p.x > 0 else "R"
    sh, el = J(f"Shoulder_{s}"), J(f"Elbow_{s}")
    ax = (el - sh).normalized()
    q = sh + ax * (p - sh).dot(ax)                       # the arm's axis at this place
    r = p - q
    inner = q + r.normalized() * min(r.length, 0.035)    # toward the axis, about at the skin
    fw.append(at(inner))
sl.bind(fur, rig, fw)
print(f"OUT SE_GloveFur: {len(fw)} vertices on the arm under them")

cards = bpy.data.objects["SE_GloveFurCards"]
roots = [Vector(d.vector) for d in cards.data.attributes["fur_root"].data]
ftree = BVHTree.FromPolygons(FV, [tuple(p.vertices) for p in fur.data.polygons])
cw = []
for r in roots:
    q, n, f, d = ftree.find_nearest(r)
    k = min(fur.data.polygons[f].vertices, key=lambda k: (FV[k] - q).length)
    cw.append(fw[k])
sl.bind(cards, rig, cw)
print(f"OUT SE_GloveFurCards: {len(cw)} vertices on their roots' fur weights")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
