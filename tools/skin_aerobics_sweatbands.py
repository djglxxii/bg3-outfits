"""Aerobics Instructor Outfit, stage 4: skin weights for the Headband and Wristbands item (plan §13, §15).

Run after tools/create_aerobics_sweatbands.py, which rebuilds the bands and so drops the weights:

  blender.cmd --background reference/game/workbench/aerobics.blend --python-exit-code 1
      --python tools/skin_aerobics_sweatbands.py -- [--save] [--report=<json>] [--smooth=<m>]

Then tools/check_aerobics_sweatbands_poses.py (the pose gate) and tools/render_aerobics_poses.py item=sweatbands.

Method: references/skinning.md of the bg3-outfit-blender skill, on skinlib. Measured 2026-11-23:
- **Headband: rigid, Head_M 1.0, one influence.** Larian's own HUM_F leather circlet and headband are Head_M only,
  every vertex one influence (HUM_F_CLT_Headwear_Circlet_Leather_A, 542 vertices; HUM_F_CLT_Headwear_Headband_B,
  3,525). The scalp under the band is Head_M 0.996 on four heads checked (brow bones at most 0.075); the forehead
  skin below the band's front edge carries the brow bones (up to 0.93 within 15 mm of the band), so the brows
  move under its lower edge in expressions, as they do under Larian's.
- **Wristbands: on the skin.** The body's forearm under the band is Elbow_Twist with Wrist toward the hand (0.61
  Wrist at the joint, 0.39 at 1 cm, 0.09 at 3 cm) and Elbow toward the elbow (0.29 at the band's top edge, 7 cm).
  Each vertex takes the skin's weights where a ray from the forearm's axis through it meets the skin, the rays
  the band was built on (create_aerobics_sweatbands.py), so the inner face, the outer face and the rounded edges
  of one column share one weight function and the band's cross-section moves as one (skinning.md: give one weight
  function to parts that meet). Only the forearm's bones are read (Elbow, Elbow_Twist, Wrist): the hand's edge
  3 mm past the joint touches the thumb's skin (ThumbFinger1 0.005). The right band copies the left's weights
  at its mirror vertex, _L to _R, so the two move alike.
- SMOOTH (default 0, [mine]) averages the wristbands' weights over that distance (skinlib.spatial_smooth), to try
  if the pose check shows the band following a kink in the skin's weights.
Each vertex keeps at most four influences, weights under 0.01 dropped, normalized (skinlib.finish).
"""
import json
import sys
from pathlib import Path

import bpy
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import skinlib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
RIG, BODY = "Armature", "HUM_F_NKD_Body_A_Mesh"
HEADBAND, WRISTBAND = "AER_Headband", "AER_Wristband"
COLL = "AER_Sweatbands"
SMOOTH = float(OPT.get("smooth", 0.0))
FOREARM = ("Elbow", "Elbow_Twist", "Wrist")          # the bones a wristband may read
REPORT = Path(OPT.get("report", ROOT / "projects/aerobics-sweatbands/review/stage4-skin.json"))

rig = bpy.data.objects[RIG]
body = bpy.data.objects[BODY]
coll = sorted(o.name for o in bpy.data.collections[COLL].objects)
if coll != sorted((HEADBAND, WRISTBAND)):
    raise SystemExit(f"{COLL} holds {coll}, not this script's pieces")
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")


def head(bone):
    return rig.matrix_world @ rig.data.bones[bone].head_local


# ------------------------------------------------------------------ headband: rigid to the head
hb = bpy.data.objects[HEADBAND]
results = {HEADBAND: [{"Head_M": 1.0} for _ in hb.data.vertices]}

# ------------------------------------------------------------------ wristbands: the forearm's skin under each column
wb = bpy.data.objects[WRISTBAND]
WV = sl.world_verts(wb)
wrist, elbow = head("Wrist_L"), head("Elbow_L")
axis = (wrist - elbow).normalized()                  # toward the hand, as the band was built
allowed = {f"{b}_L" for b in FOREARM}
src = sl.SkinSource(body, keep=lambda t, c: c.x > 0.3)  # the left arm's skin only
left = [i for i, p in enumerate(WV) if p.x > 0]
right = [i for i, p in enumerate(WV) if p.x <= 0]
weights = [None] * len(WV)
missed, dropped = 0, 0.0
rows = {}
for i in left:
    p = WV[i]
    tt = (p - wrist).dot(axis)
    on_axis = wrist + axis * tt
    d = (p - on_axis).normalized()
    hit, _, k, _ = src.tree.ray_cast(on_axis, d, 0.08)
    if hit is None:                                  # never expected: the band is round the forearm
        missed += 1
        w = src.weights_at(p)
    else:
        w = sl.interp(hit, src.tris[k], src.verts, src.weights)
    dropped = max(dropped, sum(x for b, x in w.items() if b not in allowed))
    weights[i] = sl.finish({b: x for b, x in w.items() if b in allowed})
    rows.setdefault(round(tt * 100), []).append(weights[i])
if SMOOTH > 0:
    lw = sl.spatial_smooth([WV[i] for i in left], [weights[i] for i in left], SMOOTH)
    for i, w in zip(left, lw):
        weights[i] = sl.finish(w)
kd = KDTree(len(left))
for i in left:
    kd.insert(WV[i], i)
kd.balance()
mirror_err = 0.0
for i in right:
    p = WV[i]
    q, j, dist = kd.find((-p.x, p.y, p.z))
    mirror_err = max(mirror_err, dist)
    weights[i] = {b[:-2] + "_R": x for b, x in weights[j].items()}
results[WRISTBAND] = weights
print(f"OUT wristbands: {len(left)} left vertices from the skin ({missed} rays missed), largest share dropped from"
      f" other bones {dropped:.4f}; right band mirrored, largest mirror-match distance {mirror_err * 1000:.4f} mm")
ring = {}
for t in sorted(rows):                               # the spread round the band at each distance from the wrist
    ws = rows[t]
    ring[f"{-t:+d} cm"] = {b: [round(min(w.get(b, 0.0) for w in ws), 3), round(max(w.get(b, 0.0) for w in ws), 3)]
                           for b in ("Wrist_L", "Elbow_Twist_L", "Elbow_L")}
    print(f"OUT {-t:+d} cm up the forearm from the wrist: {len(ws)} vertices, min-max round the band",
          ring[f"{-t:+d} cm"])

summaries = {}
for name, w in results.items():
    obj = bpy.data.objects[name]
    sl.bind(obj, rig, w)
    summaries[name] = sl.summary(obj, w)
    print("OUT " + summaries[name])
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps({
    "headband": "Head_M 1.0, one influence (Larian's circlet and headband: the same)",
    "wristbands": {"bones": FOREARM, "smooth_m": SMOOTH, "rays_missed": missed,
                   "largest_dropped_share": round(dropped, 4), "mirror_match_mm": round(mirror_err * 1000, 4),
                   "ring_min_max_by_cm_up_from_wrist": ring},
    "summaries": summaries}, indent=2) + "\n", encoding="utf-8")
print("OUT report", REPORT)
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
