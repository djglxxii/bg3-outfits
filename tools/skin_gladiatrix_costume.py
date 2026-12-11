"""Gladiatrix Outfit: skin weights for the Costume's pieces so far (HUM_F, projects/gladiatrix-costume), 2026-12-10.

  blender.cmd --background reference/game/workbench/gladiatrix.blend --python-exit-code 1
      --python tools/skin_gladiatrix_costume.py -- [--save]

Each piece by what it is (references/skinning.md):
- GX_Mini, a short skirt: the skin's weights at the nearest place (hips and thighs), smoothed across the skirt
  (SIGMA), and toward the middle shared between both legs out to MID_X ("Short skinned skirts": 5 cm passed on the
  Dragon Officer tunic), so the cloth between the legs spans them.
- GX_DrapesNS, cut from Larian's Nightsong: Larian's own weights (Hip/Knee/Root), except where it now lies over the
  mini: there it takes the mini's weights under it, eased back to Larian's over EASE below the mini's hem, so the
  drape moves with the skirt it hangs over and does not pass through it.
"""
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import skinlib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SIGMA = .035          # m [mine, the tunic's]
MID_X = .05           # m [the tunic's, passed in game]
EASE = float(dict(a.split("=", 1) for a in ARGS if "=" in a).get("ease", .03))   # m below the mini's hem [mine; .10 put the drape into the idle hands, 2026-12-10]
rig = bpy.data.objects["Armature"]
rig.data.pose_position = "REST"
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
SOLE = min((body.matrix_world @ v.co).z for v in body.data.vertices)


def out(*a):
    print("OUT", *a, flush=True)


def swap(b):
    for a_, c_ in (("_L_", "_R_"), ("_R_", "_L_")):
        if a_ in b:
            return b.replace(a_, c_)
    if b.endswith("_L"):
        return b[:-2] + "_R"
    if b.endswith("_R"):
        return b[:-2] + "_L"
    return b


def mix(a, b, t):
    keys = set(a) | set(b)
    return {k: (1 - t) * a.get(k, 0) + t * b.get(k, 0) for k in keys}


# --- the mini -------------------------------------------------------------------------------------------------------
mini = bpy.data.objects["GX_Mini"]
MV = sl.world_verts(mini)
src = sl.SkinSource(body, lambda tri, c: abs(c.x) < .30 and .70 < c.z - SOLE < 1.15)
raw = [sl.finish(src.weights_at(p)) for p in MV]
W = sl.spatial_smooth(MV, raw, SIGMA)
for k, p in enumerate(MV):
    m = float(np.clip((MID_X - abs(p.x)) / (MID_X - .02), 0, 1))
    m = .5 * m * m * (3 - 2 * m)
    if m > 0:
        W[k] = mix(W[k], {swap(b): x for b, x in W[k].items()}, m)
W = [sl.finish(w) for w in W]
sl.bind(mini, rig, W)
hem_z = min(p.z for p in MV)
low = [w for p, w in zip(MV, W) if p.z < hem_z + .02]
mean = {}
for w in low:
    for b, x in w.items():
        mean[b] = mean.get(b, 0) + x / len(low)
out(f"GX_Mini: {len(MV)} points from the skin, smoothed {1000 * SIGMA:.0f} mm, middle shared to {100 * MID_X:.0f} cm; "
    f"hem at {100 * (hem_z - SOLE):.1f} cm, its mean weights", {b: round(x, 2) for b, x in sorted(mean.items(), key=lambda e: -e[1])[:6]})

# --- the drapes -----------------------------------------------------------------------------------------------------
dr = bpy.data.objects["GX_DrapesNS"]
DV = sl.world_verts(dr)
DW = [sl.finish(w) for w in sl.vertex_weights(dr)]
msrc = sl.SkinSource(mini, None, W, MV)
# the mini's hem height round her side, by angle: the drape follows the mini down to there, then eases to Larian's
CY = float(np.mean([p.y for p in MV]))
ang = np.array([np.arctan2(p.y - CY, abs(p.x)) for p in MV])
bins = np.linspace(-np.pi, np.pi, 73)
hem_at = np.array([min([p.z for p, a in zip(MV, ang) if lo <= a < hi] or [hem_z]) for lo, hi in zip(bins[:-1], bins[1:])])
n_over = 0
for i, p in enumerate(DV):
    a = np.arctan2(p.y - CY, abs(p.x))
    h = hem_at[min(int((a + np.pi) / (2 * np.pi) * 72), 71)]
    t = float(np.clip((p.z - (h - EASE)) / EASE, 0, 1))
    t = t * t * (3 - 2 * t)
    if t > 0:
        n_over += 1
        DW[i] = sl.finish(mix(DW[i], sl.finish(msrc.weights_at(p)), t))
sl.bind(dr, rig, DW)
out(f"GX_DrapesNS: {len(DV)} points, {n_over} take the mini's weights (all of it above the mini's hem, eased to Larian's "
    f"over {100 * EASE:.0f} cm below)")
for o in (mini, dr):
    o.data.ls_properties.rigid = False
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    out("saved", bpy.data.filepath)
