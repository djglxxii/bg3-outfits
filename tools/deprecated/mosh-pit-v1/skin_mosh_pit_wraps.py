"""Mosh Pit Outfit, stage 4: skin weights for the Wraps and Glove item (HUM_F, projects/mosh-pit-wraps; plan 6, 7).

Run after the create scripts (each rebuild drops its piece's weights), or on the saved workbench:

  blender.cmd --background reference/game/workbench/mosh-pit.blend --python-exit-code 1
      --python tools/skin_mosh_pit_wraps.py -- [--save] [--buckle=<r_in mm>,<r_out mm>] [--staple=<r_in>,<r_out>]

Then tools/check_mosh_pit_wraps_poses.py (the pose gate).

Method: references/skinning.md of the bg3-outfit-blender skill, on skinlib; tools/skin_aerobics_sweatbands.py (wristbands
that passed in game) is the model for the bands. Measured 2026-11-28, the skin within 15 mm of each piece:
- thigh tapes and crossed wrap: Hip_*_Twist_01 (to 0.90), Hip_*_Twist_02 (to 0.64), Hip_* (to 0.22);
- forearm strap (2.7 cm below the elbow): Elbow_R (to 1.0), Shoulder_R (to 0.51: the elbow's blend reaches 3 cm down
  the forearm), Elbow_Twist_R (to 0.06);
- striped wrap (13 cm above to 15.7 cm below the elbow): Elbow_L, Shoulder_L, Shoulder_L_Twist_01/02, Elbow_Twist_L,
  Scapula_L (to 0.004);
- bracer: Wrist_L, Elbow_Twist_L, Elbow_L, and the hand's ThumbFinger1_L (to 0.49) and PinkyFinger0_L by its hand end;
- glove: every right finger bone, Wrist_R, Elbow_R, Elbow_Twist_R.
Kinds (skinning.md, "Sort every piece into one kind"):
- **Bands round a limb** (MP_ThighTapes, MP_CrossWrap, MP_ArmStrap, MP_ArmWrap, MP_Bracer): each vertex copies the skin's
  weights where a ray from the limb's axis through it meets the skin, the rays the band was built on, so the layers of
  one column (inner and outer faces, the wrap's laps, the strap's tail and keeper, the bracer's arcs, the bracer over
  the wrap's end) move as one. Axes: each thigh's vertical axis (stage3a-thighs.json, create_mosh_pit_thigh_wraps.py);
  the right forearm's elbow-to-wrist line (create_mosh_pit_forearm_strap.py); for the left arm one frame bent through
  the elbow (ml.limb_axis on wrist, elbow, shoulder, as create_mosh_pit_arm_wrap.py) shared by the wrap and the
  bracer, so the bracer and the wrap's end under it copy the same skin. Only the limb's own bones are read: a thigh's
  Hip bones, an arm's Shoulder (and twists), Elbow, Elbow_Twist and Wrist. The bracer's hand end touches the thumb's
  skin, as the Aerobics wristbands' did; a cuff doesn't follow the thumb.
- **Rigid on a band** (MP_ArmBuckle; MP_BracerRing's staple and ring): one weight set each, the band's at its centre
  (skinning.md: one weight set for a rigid part that can meet itself), and the band round it handed over to that set
  (skinlib.stiff_patch): the strap, tail and keeper within BUCKLE r_in of the buckle's centre take its set, their own
  from r_out; the bracer round the staple likewise. [mine: the Sock Hop buckle's proportions, rigid to 0.55 of its
  size and its own from 1.7, on the 29 mm frame; the staple's 6 and 20 mm]
- **The glove** (MP_Glove shell 98): the hand's own weights at the nearest skin point (plan 6: "weights copied from the
  hand"): the shell was built 1.5 mm off along the line from each vertex's nearest skin point, so the nearest point is
  the one under it. Only the right arm's and hand's bones are read. Its lip (99) takes the weights of the edge vertex it
  was rolled from (the nearest round the cuff), so the roll and its facing move as one ring.
Each vertex keeps at most four influences, weights under 0.01 dropped, normalized (skinlib.finish).
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402
import skinlib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
MM = ml.MM
RIG, BODY, COLL, ATTR = "Armature", "HUM_F_NKD_Body_A_Mesh", "MP_Wraps", "MP_Region"
PIECES = ["MP_ArmBuckle", "MP_ArmStrap", "MP_ArmWrap", "MP_Bracer", "MP_BracerRing", "MP_CrossWrap", "MP_Glove",
          "MP_ThighTapes"]
BUCKLE = [float(x) * MM for x in OPT.get("buckle", "16,48").split(",")]
STAPLE = [float(x) * MM for x in OPT.get("staple", "6,20").split(",")]
REPORT = ROOT / "projects/mosh-pit-wraps/review/stage4-skin.json"
THIGHS = json.loads((ROOT / "projects/mosh-pit-wraps/review/stage3a-thighs.json").read_text())["axes_xy_m"]

rig = bpy.data.objects[RIG]
body = bpy.data.objects[BODY]
coll = sorted(o.name for o in bpy.data.collections[COLL].all_objects if o.type == "MESH")
if coll != sorted(PIECES):
    raise SystemExit(f"{COLL} holds {coll}, not this script's pieces {sorted(PIECES)}")
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
J = {b.name: rig.matrix_world @ b.head_local for b in rig.data.bones}


def arm_bones(s):
    return {f"Shoulder_{s}", f"Shoulder_{s}_Twist_01", f"Shoulder_{s}_Twist_02", f"Elbow_{s}", f"Elbow_Twist_{s}",
            f"Wrist_{s}"}


def leg_bones(s):
    return {f"Hip_{s}", f"Hip_{s}_Twist_01", f"Hip_{s}_Twist_02"}


HAND_R = {b.name for b in rig.data.bones if "Finger" in b.name and b.name.endswith("_R")}


def regions(o):
    """Per vertex, the set of region tags of the faces round it."""
    att = o.data.attributes[ATTR].data
    out = [set() for _ in o.data.vertices]
    for p in o.data.polygons:
        for v in p.vertices:
            out[v].add(att[p.index].value)
    return out


def limited(w, allowed):
    keep = {b: x for b, x in w.items() if b in allowed}
    return sl.finish(keep), sum(x for b, x in w.items() if b not in allowed)


def ray_copy(src, points, axis_at, allowed):
    """Each point's weights from the skin where a ray from the axis through it lands. axis_at(p) -> (origin, along):
    the axis point level with p and the axis there; the ray runs square to it."""
    out, missed, dropped = [], 0, 0.0
    for p in points:
        o, a = axis_at(p)
        d = p - o
        d = (d - a * d.dot(a)).normalized()
        hit, _, k, _ = src.tree.ray_cast(o, d, 0.15)
        w = sl.interp(hit, src.tris[k], src.verts, src.weights) if hit is not None else src.weights_at(p)
        missed += hit is None
        w, dr = limited(w, allowed)
        dropped = max(dropped, dr)
        out.append(w)
    return out, missed, dropped


results, notes = {}, {}

# ------------------------------------------------------------------------------------------------ thighs
for name in ("MP_ThighTapes", "MP_CrossWrap"):
    o = bpy.data.objects[name]
    P = sl.world_verts(o)
    W = [None] * len(P)
    for side, s, sgn in (("right", "R", -1), ("left", "L", 1)):
        ids = [i for i, p in enumerate(P) if p.x * sgn > 0]
        if not ids:
            continue
        ax, ay = THIGHS[side]
        src = sl.SkinSource(body, keep=lambda t, c, g=sgn: c.x * g > 0.02 and 0.45 < c.z < 1.0)
        ws, missed, dropped = ray_copy(src, [P[i] for i in ids], lambda p, x=ax, y=ay: (Vector((x, y, p.z)),
                                                                                         Vector((0, 0, 1))), leg_bones(s))
        for i, w in zip(ids, ws):
            W[i] = w
        notes[f"{name} {side}"] = dict(vertices=len(ids), rays_missed=missed, largest_dropped_share=round(dropped, 4))
    results[name] = W

# ------------------------------------------------------------------------------------------------ right forearm: strap, buckle
ELBOW_R, WRIST_R = J["Elbow_R"], J["Wrist_R"]
AX_R = (WRIST_R - ELBOW_R).normalized()
src_r = sl.SkinSource(body, keep=lambda t, c: c.x < -0.2)


def axis_r(p):
    return ELBOW_R + AX_R * (p - ELBOW_R).dot(AX_R), AX_R


strap = bpy.data.objects["MP_ArmStrap"]
SP = sl.world_verts(strap)
SW, missed, dropped = ray_copy(src_r, SP, axis_r, arm_bones("R"))
notes["MP_ArmStrap"] = dict(vertices=len(SP), rays_missed=missed, largest_dropped_share=round(dropped, 4))
buckle = bpy.data.objects["MP_ArmBuckle"]
BP = sl.world_verts(buckle)
b_centre = sum(BP, Vector()) / len(BP)
b_w = sl.finish(sl.add({}, ray_copy(src_r, [b_centre], axis_r, arm_bones("R"))[0][0]))
results["MP_ArmBuckle"] = [dict(b_w) for _ in BP]
results["MP_ArmStrap"] = sl.stiff_patch(SP, SW, b_centre, b_w, *BUCKLE)
notes["MP_ArmBuckle"] = dict(weights={b: round(x, 3) for b, x in b_w.items()},
                             strap_handed_over_mm=[round(r / MM, 1) for r in BUCKLE])

# ------------------------------------------------------------------------------------------------ left arm: wrap, bracer, ring
BODY_V, BODY_F = ml.world_mesh(body, triangles=True)
FRAME_L, INFO_L = ml.limb_axis(ml.tree(BODY_V, BODY_F), (J["Wrist_L"], J["Elbow_L"], J["Shoulder_L"]), -300 * MM,
                               180 * MM, zero=1)
CL, TL, LL = np.asarray(INFO_L["centres"]), np.asarray(INFO_L["tangents"]), np.asarray(INFO_L["t"])
src_l = sl.SkinSource(body, keep=lambda t, c: c.x > 0.15)


def axis_l(p):
    q = np.array(tuple(p))
    i = int(np.argmin(np.linalg.norm(CL - q, axis=1)))
    t = float(LL[i] + (q - CL[i]) @ TL[i])
    o, e0, e1 = FRAME_L(t)
    return o, e0.cross(e1)


for name in ("MP_ArmWrap", "MP_Bracer"):
    o = bpy.data.objects[name]
    P = sl.world_verts(o)
    results[name], missed, dropped = ray_copy(src_l, P, axis_l, arm_bones("L"))
    notes[name] = dict(vertices=len(P), rays_missed=missed, largest_dropped_share=round(dropped, 4))
ring = bpy.data.objects["MP_BracerRing"]
RP = sl.world_verts(ring)
staple = [RP[i] for i, r in enumerate(regions(ring)) if 96 in r]
s_centre = sum(staple, Vector()) / len(staple)
s_w = ray_copy(src_l, [s_centre], axis_l, arm_bones("L"))[0][0]
results["MP_BracerRing"] = [dict(s_w) for _ in RP]
results["MP_Bracer"] = sl.stiff_patch(sl.world_verts(bpy.data.objects["MP_Bracer"]), results["MP_Bracer"], s_centre,
                                      s_w, *STAPLE)
notes["MP_BracerRing"] = dict(weights={b: round(x, 3) for b, x in s_w.items()},
                              bracer_handed_over_mm=[round(r / MM, 1) for r in STAPLE])

# ------------------------------------------------------------------------------------------------ the glove
glove = bpy.data.objects["MP_Glove"]
GP = sl.world_verts(glove)
reg = regions(glove)
allowed = arm_bones("R") | HAND_R
GW, dropped = [None] * len(GP), 0.0
shell = [i for i, r in enumerate(reg) if 98 in r]
for i in shell:
    GW[i], dr = limited(src_r.weights_at(GP[i]), allowed)
    dropped = max(dropped, dr)
edge = [i for i, r in enumerate(reg) if r == {98, 99}]
lip = [i for i, r in enumerate(reg) if r == {99}]
centre = sum((GP[i] for i in edge), Vector()) / len(edge)


def angle(p):
    d = p - centre
    d = d - AX_R * d.dot(AX_R)
    e0 = (Vector((0, 0, 1)) - AX_R * AX_R.z).normalized()
    return math.atan2(d.dot(AX_R.cross(e0)), d.dot(e0))


ea = np.array([angle(GP[i]) for i in edge])
for i in lip:
    a = angle(GP[i])
    GW[i] = dict(GW[edge[int(np.argmin(np.abs(np.angle(np.exp(1j * (ea - a))))))]])
results["MP_Glove"] = GW
notes["MP_Glove"] = dict(shell_vertices=len(shell), edge_vertices=len(edge), lip_vertices=len(lip),
                         largest_dropped_share=round(dropped, 4))

# ------------------------------------------------------------------------------------------------ bind
summaries = {}
for name in PIECES:
    w = results[name]
    if any(x is None or not x for x in w):
        raise SystemExit(f"{name}: {sum(1 for x in w if not x)} vertices without weights")
    obj = bpy.data.objects[name]
    sl.bind(obj, rig, w)
    summaries[name] = sl.summary(obj, w)
    print("OUT " + summaries[name])
for k, v in notes.items():
    print("OUT", k, v)
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(dict(notes=notes, summaries=summaries), indent=2) + "\n", encoding="utf-8")
print("OUT report", REPORT)
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
