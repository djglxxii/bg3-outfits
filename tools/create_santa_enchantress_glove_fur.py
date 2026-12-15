"""Santa's Enchantress Outfit, stage 3: the white fur cuff at the top of each opera glove (SE_GloveFur).

  blender.cmd --background reference/game/workbench/santa-enchantress.blend --python-exit-code 1
      --python tools/create_santa_enchantress_glove_fur.py -- [--save]

Route (pieces.json glove_cuffs): the Sock Hop collar fur, as the boot cuff (tools/create_santa_enchantress_boot_fur.py):
a closed rolled section swept round the limb, its backing on what it lies on. Here the limb is her upper arm: the
section is swept round the upper arm's axis (shoulder joint to elbow) in NC columns; in each column and at each place
along the axis, the base is the outermost of the glove and the arm's own skin met by a ray from the axis outward (the
torso left out). The cuff is 80 mm along the arm [pieces.json], its top 20 mm above the glove's edge [pieces.json], so
the glove's edge and hem lie under it; the roll stands 18 mm at its fullest [pieces.json: 10 to 18], its backing
1.2 mm off the base. Built on her left arm and mirrored (ml.pair).

Tags: SE_GloveFur 123 (the roll), 124 (the backing).
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
MM = 0.001
NAME, COLL, MAT, ATTR = "SE_GloveFur", "SE_GlovesItem", "SE_Gloves", "SE_Region"
TAG_FUR, TAG_BACK = 123, 124
NC = 72
TOP_T = 0.45                      # the glove's edge (tools/create_santa_enchantress_gloves.py)
REPORT = ROOT / "projects/santa-enchantress-gloves/review/stage3-glove-fur.json"

rig = bpy.data.objects["Armature"]
rig.data.pose_position = "REST"
bpy.context.view_layer.update()
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
J = lambda n: Vector(rig.matrix_world @ rig.data.bones[n].head_local)   # noqa: E731
SH, E = J("Shoulder_L"), J("Elbow_L")
upper = (E - SH).length
axu = (E - SH).normalized()
TOP_C = SH + axu * TOP_T * upper

# what the cuff lies on: the glove and her left arm's skin (the arm's triangles only, so a ray never meets the torso)
BV, BF = ml.world_mesh(body, triangles=True)
names = {g.index: g.name for g in body.vertex_groups}
arm = {i for i, n in names.items() if (n.endswith("_L") or "_L_" in n) and any(k in n for k in ("Shoulder", "Elbow"))}
wr = np.array([sum(g.weight for g in v.groups if g.group in arm) for v in body.data.vertices])
ARM_F = [t for t in BF if all(wr[i] >= 0.5 for i in t)]
GV, GF = ml.world_mesh(bpy.data.objects["SE_Gloves"], triangles=True)
GF_L = [t for t in GF if all(GV[i].x > 0 for i in t)]
T_ARM = BVHTree.FromPolygons(BV, ARM_F, all_triangles=True)
T_GLOVE = BVHTree.FromPolygons(GV, GF_L, all_triangles=True)
e1 = Vector((0, 1, 0)) - axu * axu.y
e1.normalize()                     # round the arm: 0 at the front (+y), 90 below/out
e2 = axu.cross(e1).normalized()


def base(s_mm, j):
    """The outermost of the glove and the arm met going out from the axis at s mm past the glove's edge (toward the
    elbow), column j: (point, outward direction)."""
    a = math.tau * j / NC
    d = (e1 * math.cos(a) + e2 * math.sin(a)).normalized()
    o = TOP_C + axu * (s_mm * MM)
    best = None
    for tree in (T_ARM, T_GLOVE):
        p, dist = o, 0.0
        for _ in range(4):                       # the last face met within 7 cm: the arm's outer surface
            hit = tree.ray_cast(p + d * 1e-5, d, 0.07 - dist)
            if hit[0] is None:
                break
            dist = (hit[0] - o).length
            p = hit[0]
            if best is None or dist > best[1]:
                best = (hit[0], dist)
    assert best is not None, f"nothing round the arm at s {s_mm} mm, column {j}"
    return best[0], d


# the section: (s mm along the arm from the glove's edge, toward the elbow +; mm out from the base), a closed loop
OUTER = [(60, 1.2), (59, 5), (56, 10), (49, 14.5), (38, 17.2), (24, 18), (8, 17.2), (-4, 15), (-13, 11),
         (-18, 6.5), (-20, 2.5), (-20, 1.2)]
BACK = [(s, 1.2) for s in (-14, -6, 2, 10, 20, 30, 40, 50, 57)]
SECTION = OUTER + BACK
TAGS_ROW = [TAG_FUR] * (len(OUTER) - 1) + [TAG_BACK] * (len(BACK) + 1)

# the side toward her torso: the roll thinner there, as the boot cuff at the back of the knee (the loops: with the arm
# hanging in the idle, the full roll pressed 25 to 30 mm into her side)
INNER_THIN = 0.6


def inner_w(d):
    return float(np.clip((-d.x - 0.2) / 0.6, 0, 1)) ** 1.5


part = ml.Part()
rows = []
for s, u in SECTION:
    row = []
    for j in range(NC):
        p, d = base(s, j)
        u_ = u * (1 - INNER_THIN * inner_w(d)) if u > 1.5 else u
        row.append(len(part.verts))
        part.verts.append(p + d * (u_ * MM))
    rows.append(row)
for k in range(len(rows)):
    A, B = rows[k], rows[(k + 1) % len(rows)]
    for j in range(NC):
        jn = (j + 1) % NC
        part.faces.append((A[j], A[jn], B[jn], B[j]))
        part.tags.append(TAGS_ROW[k])
# wound outward: the first outer face's normal away from the axis
f0 = part.faces[NC * 4]
p0, p1, p2 = (part.verts[i] for i in f0[:3])
c0 = sum((part.verts[i] for i in f0), Vector()) / 4
rel = c0 - TOP_C
rad = rel - axu * rel.dot(axu)
if (p1 - p0).cross(p2 - p0).dot(rad) < 0:
    part.faces = [tuple(reversed(f)) for f in part.faces]
obj, tris = ml.make_object(NAME, ml.pair(part), COLL, MAT, tag_attr=ATTR)
obj.parent = rig
obj.modifiers.new("Armature", "ARMATURE").object = rig

objs = {n: ml.world_mesh(bpy.data.objects[n], True) for n in (NAME, "SE_Gloves")}
bv, bf = BV, [t for t in BF if all(BV[i].z > 1.0 for i in t)]
objs["body"] = (bv, bf)
own, pairs = ml.crossings(objs)
print(f"OUT {NAME}: {tris} triangles; crossings own {own}, between {pairs}")
REPORT.write_text(json.dumps(dict(triangles=tris, crossings=dict(own=own, between={str(k): v for k, v in pairs.items()})), indent=1),
                  encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
