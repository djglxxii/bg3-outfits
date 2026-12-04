"""Pop Princess Outfit, stage 4: skin weights for the Choker and Navel Bar item (HUM_F).

Run after tools/create_pop_princess_choker.py, which rebuilds the pieces and so drops the weights:

  blender.cmd --background reference/game/workbench/pop-princess.blend --python-exit-code 1
      --python tools/skin_pop_princess_choker.py -- [--save]

Method: references/skinning.md of the bg3-outfit-blender skill, on skinlib.
- PP_Choker follows the neck skin under each vertex: the body above 1.40 with no limb bones, and head B's neck (z under
  1.63), averaged over BAND_SIGMA so the band's height moves as one: the Harlequin choker's band (passed in game,
  tools/skin_harlequin_motley.py; rigid on one average it went 3.4-4.5 mm into the neck's base in the sneak). One change:
  the head's face bones are folded into Head_M, as the game moves them when the face isn't animated (gullet hangs under
  jaw, jaw under Head_M, in the head's own skeleton). The throat at the band's height is 0.08-0.18 gullet on five heads
  [measured, 2026-12-03]; the Harlequin method left those triangles out (face share over 0.05), so the band's front
  copied the neck below and to the side, with less Head_M than the throat, and the throat came 4-6.6 mm out through the
  band's top edge in the sneak walk, the jump, the inspect and the cast (power). On the Harlequin choker the same dip sat
  behind its ring and pendant. FACE=drop gives the old method.
- PP_NavelBar is rigid on the belly skin's weights at the navel's pit: it is jewellery through the skin, so it moves with
  the skin it pierces (skinning.md, "Rigid items").
Each vertex keeps at most four influences, normalized (skinlib.finish). Numbers without a source are [mine].
"""
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import skinlib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
RIG, BODY = "Armature", "HUM_F_NKD_Body_A_Mesh"
HEAD = ROOT / "reference/game/workbench/build-aerobics-sweatbands/heads/HUM_F_NKD_Head_B.gltf"
ARM_BONES = ("Shoulder", "Elbow", "Wrist", "Finger")
LIMB = ("Shoulder", "Elbow", "Wrist", "Finger", "Thumb", "Cup")
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
FACE = OPT.get("face", "fold")                   # fold the face bones into Head_M, or drop them (Harlequin's method)
FACE_MAX = 0.05                                  # [Harlequin's, with face=drop]
BAND_SIGMA = 0.006                               # [Harlequin's, passed in game]
PIT = Vector((0.0, 0.1158, 1.1648))              # the navel's pit [measured; tools/create_pop_princess_choker.py]
OUT = ROOT / "projects/pop-princess-choker/review/stage4-skin.json"

if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
rig = bpy.data.objects[RIG]
body = bpy.data.objects[BODY]
RIGB = {b.name for b in rig.data.bones}
BW = sl.vertex_weights(body)
BV = sl.world_verts(body)


def share(w, bones):
    return sum(x for b, x in w.items() if b.startswith(bones))


SKIN = sl.SkinSource(body, lambda tri, c: max(share(BW[i], ARM_BONES) for i in tri.vertices) < 0.5, BW, BV)
info = {}


def bind(name, w):
    obj = bpy.data.objects[name]
    w = [sl.finish(x) for x in w]
    sl.bind(obj, rig, w)
    info[name] = sl.summary(obj, w)
    print("OUT", str(info[name])[:400])
    return w


# ---- the choker: the neck skin under it, body and head B
old = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(HEAD))
new = [o for o in bpy.data.objects if o not in old]
ho = next(o for o in new if o.name.startswith("HUM_F_NKD_Head_B_Mesh") and "LOD" not in o.name)
HWraw, HVv = sl.vertex_weights(ho), sl.world_verts(ho)
face = [sum(x for b, x in q.items() if b not in RIGB) for q in HWraw]
if FACE == "fold":
    HWd = [sl.finish(sl.add({b: x for b, x in q.items() if b in RIGB}, {"Head_M": f})) for q, f in zip(HWraw, face)]
else:
    HWd = [sl.finish({b: x for b, x in q.items() if b in RIGB}) if sum(x for b, x in q.items() if b in RIGB) > 0
           else {"Head_M": 1.0} for q in HWraw]
ho.data.calc_loop_triangles()
head_tris = [tuple(t.vertices) for t in ho.data.loop_triangles
             if sum((HVv[i] for i in t.vertices), Vector()).z / 3 < 1.63
             and (FACE == "fold" or max(face[i] for i in t.vertices) < FACE_MAX)]
body.data.calc_loop_triangles()
body_tris = [tuple(t.vertices) for t in body.data.loop_triangles
             if sum((BV[i] for i in t.vertices), Vector()).z / 3 > 1.40 and max(share(BW[i], LIMB) for i in t.vertices) < 0.05]
n0 = len(BV)
NV = list(BV) + list(HVv)
NW = list(BW) + HWd
NT = body_tris + [tuple(i + n0 for i in t) for t in head_tris]
neck_tree = BVHTree.FromPolygons(NV, NT, all_triangles=True)
for o in new:                                    # the head was only read
    bpy.data.objects.remove(o, do_unlink=True)


def neck_at(p):
    q, _, k, _ = neck_tree.find_nearest(p)
    return sl.interp(q, NT[k], NV, NW)


ch = bpy.data.objects["PP_Choker"]
CV = sl.world_verts(ch)
BAND = OPT.get("band", "skin")
if BAND == "column":                                # each column of the band moves as one: averaged over its height
    flat = [Vector((p.x, p.y, 0.0)) for p in CV]
    cw = sl.spatial_smooth(flat, [sl.finish(neck_at(p)) for p in CV], BAND_SIGMA)
else:
    cw = sl.spatial_smooth(CV, [sl.finish(neck_at(p)) for p in CV], BAND_SIGMA)
cw = bind("PP_Choker", cw)
front = max(range(len(CV)), key=lambda i: CV[i].y)
back = min(range(len(CV)), key=lambda i: CV[i].y)
print("OUT choker front", {b: round(x, 3) for b, x in cw[front].items()}, "back", {b: round(x, 3) for b, x in cw[back].items()})

# ---- the navel bar: rigid on the skin it pierces
nb = bpy.data.objects["PP_NavelBar"]
pit_w = sl.finish(SKIN.weights_at(PIT))
bind("PP_NavelBar", [dict(pit_w) for _ in nb.data.vertices])
print("OUT navel bar", {b: round(x, 3) for b, x in pit_w.items()})

OUT.write_text(json.dumps(dict(pieces={k: str(v) for k, v in info.items()},
                               choker_front={b: round(x, 4) for b, x in cw[front].items()},
                               choker_back={b: round(x, 4) for b, x in cw[back].items()},
                               navel_bar={b: round(x, 4) for b, x in pit_w.items()}), indent=1) + "\n", encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
