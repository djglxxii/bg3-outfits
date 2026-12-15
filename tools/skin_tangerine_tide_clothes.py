"""Tangerine Tide Outfit, stage 4: skin weights for the tee and the skirt (HUM_F).

Run after create_tangerine_tide_tee.py and create_tangerine_tide_skirt.py, which rebuild their pieces without weights:

  blender.cmd --background reference/game/workbench/tangerine-tide-copper-study.blend --python-exit-code 1
      --python tools/skin_tangerine_tide_clothes.py -- [--save] [--report=<json>]

Both are the Pop Princess recipes' weights (tools/skin_pop_princess_clothes.py and skin_pop_princess_covered_tee.py,
passed in game on the Pop Princess rough test and the covered tee):
- the tee (TT_Tee, the shipped Y2K tee's surface kept, rows grown below): skinlib.fitted_top_weights with the Y2K tee's
  tags and numbers; the inner layer (70) and the turned edges (71) are trims on the shell's surface;
- the skirt (TT_Skirt, the Pop Princess skirt at 16 pleats x 6 steps): the held band on the body's weights, the pleats
  turning with their thigh below z 1.00, each face as one, the lining on its root's weights.
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import skinlib as sl  # noqa: E402
import os  # noqa: E402
_A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
BODY = next((a.split("=", 1)[1] for a in _A if a.startswith("--body=")), "HUM_F")
os.environ["PP_BODY"] = BODY   # pop_princess_lib reads this body's skin weights
import pop_princess_lib as pl  # noqa: E402
# another body's heights: Body Type 1's skirt heights mapped linearly onto the carried skirt's (hem 0.880 -> 0.909, seam
# 1.124 -> 1.194 on Body Type 3), so the pleats turn with the thigh from the same place on the skirt
ZMAP = {"HUM_F": (0.880, 1.0), "HUM_FS": (0.909, (1.194 - 0.909) / (1.124 - 0.880))}[BODY]
zb = lambda z: ZMAP[0] + (z - 0.880) * ZMAP[1]  # noqa: E731

pl.HEM = 0.88                                   # as create_tangerine_tide_skirt.py
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
REPORT = Path(OPT.get("report", ROOT / "projects/tangerine-tide-clothes/review" / ("stage4-clothes-skin.json" if BODY == "HUM_F" else f"stage4-clothes-skin-{BODY.split('_')[1].lower()}.json")))
TEE_TAGS = dict(front=60, back=61, sleeve=62, inner=70, lip=71)   # create_tangerine_tide_tee.py
N_PLEATS, STEPS = 16, 6                                            # create_tangerine_tide_skirt.py
TOP_SIGMA, TOP_MID = 0.008, 0.03
BAND_W, EASE, DZ = 0.031, 0.004, 0.010

if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
rig = bpy.data.objects["Armature"]
body = bpy.data.objects[f"{BODY}_NKD_Body_A_Mesh"]
report = {}

tee = bpy.data.objects["TT_Tee"]
if "--skirt-only" in ARGS:
    tee = None
if tee is not None:
    w_tee = sl.fitted_top_weights(tee, body, "TT_Region", panel_tags=(TEE_TAGS["front"], TEE_TAGS["back"]),
                                  sleeve_tags=(TEE_TAGS["sleeve"],), trims="surface")
    sl.bind(tee, rig, w_tee)
    report["tee"] = sl.summary(tee, w_tee)
    print("OUT", report["tee"])

if "--tee-only" in ARGS:            # Body Type 3's tee after the skirt's chain (refit_tangerine_tide.py --tee)
    REPORT = REPORT.with_name(REPORT.stem + "-tee.json")
    REPORT.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    if "--save" in ARGS:
        bpy.ops.wm.save_mainfile()
        print("OUT saved", bpy.data.filepath)
    raise SystemExit
skirt = bpy.data.objects["TT_Skirt"]
angles, cols = pl.pleat_columns(N_PLEATS, STEPS, start=math.pi / 2)
m, n = len(angles), len(cols)
SEAM = pl.TOPZ - BAND_W
bz = np.r_[np.linspace(pl.TOPZ, SEAM + EASE, 5), SEAM]
pz = np.linspace(SEAM, pl.HEM, int(round((SEAM - pl.HEM) / DZ)) + 1)
n_band, n_pleat = len(bz) * m, (len(pz) - 1) * n
n_lin = (len(bz) + len(pz) - 1) * m
P = np.array([tuple(skirt.matrix_world @ v.co) for v in skirt.data.vertices])
assert len(P) == n_band + n_pleat + n_lin, (len(P), n_band, n_pleat, n_lin)
zrow = np.r_[np.repeat(bz, m), np.repeat(pz[1:], n)]
assert BODY != "HUM_F" or np.abs(P[:n_band + n_pleat, 2] - zrow).max() < 1e-4, "the skirt's vertex order is not the create script's"
W = np.zeros((len(P), len(pl.NAMES)))
W[:n_band] = pl.weights_skinned(P[:n_band], sigma=TOP_SIGMA, mid_x=TOP_MID)
W[n_band:n_band + n_pleat] = pl.weights_pleats(P[n_band:n_band + n_pleat], n, STEPS, z_from=zb(1.00), z_full=zb(0.93), top_sigma=TOP_SIGMA, top_mid=TOP_MID)
col_of = np.array([(ai // STEPS) * (STEPS + 1) + ai % STEPS for ai in range(m)])
assert all(cols[k][0] == ai for ai, k in enumerate(col_of))
for r in range(len(bz) + len(pz) - 1):
    rows = np.arange(m) + n_band + n_pleat + r * m
    src = np.arange(m) + r * m if r < len(bz) else n_band + (r - len(bz)) * n + col_of
    W[rows] = W[src]
W[W < 0.004] = 0
order = np.argsort(-W, axis=1)
for i in range(len(W)):
    W[i, order[i, 4:]] = 0
W /= W.sum(1, keepdims=True)
w_skirt = [{pl.NAMES[j]: float(W[i, j]) for j in np.flatnonzero(W[i])} for i in range(len(W))]
sl.bind(skirt, rig, w_skirt)
report["skirt"] = sl.summary(skirt, w_skirt)
print("OUT", report["skirt"])

REPORT.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
