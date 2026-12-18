"""Y2K Street Outfit, stage 4: skin weights for the tee (HUM_F; plan section 21).

Run after tools/create_y2k_tee.py, which rebuilds the piece and so drops the weights:

  blender.cmd --background reference/game/workbench/y2k.blend --python-exit-code 1
      --python tools/skin_y2k_tee.py -- [--save] [--report=<json>]

Method: references/skinning.md of the bg3-outfit-blender skill, in skinlib.fitted_top_weights (moved there from this
script when the Mosh Pit crop top needed it, 2026-11-28; its output is unchanged). The tee lies on the skin, so it copies
the body's weights at the nearest allowed point:
- The panels and the neckband read skin the arm moves by less than PANEL_ARM; the sleeves read skin it moves by more than
  SLEEVE_ARM. Round the armhole, where they share vertices, the two are mixed by the distance from it (ARMHOLE_MIX).
- Weights are averaged on the mesh: a little everywhere (the body's own facets), more where the cloth spans a hollow instead
  of lying on skin: the armpit, and under the bust to the hem, where the nearest skin can jump.
- The hem's bead, the neckband's and the sleeve hems' facings take the weights of the nearest shell vertex, so an edge
  moves as one.
Every number without a source is [mine], tuned by tools/check_y2k_tee_poses.py. At most four influences a vertex, weights
under 0.01 dropped, normalized.
"""
import json
import sys
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import skinlib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
BODY = OPT.get("body", "HUM_F")                     # another body: its refitted workbench (tools/refit_y2k.py)
REPORT = Path(OPT.get("report", ROOT / "projects/y2k/review" / ("stage4-tee-skin.json" if BODY == "HUM_F" else f"stage4-tee-skin-{BODY.lower()}.json")))
PANEL_ARM, SLEEVE_ARM = float(OPT.get("panel-arm", 0.65)), float(OPT.get("sleeve-arm", 0.15))
ARMHOLE_MIX = float(OPT.get("mix", 0.030))
SMOOTH_N = int(OPT.get("smooth", 2))                 # passes everywhere
PIT_N, PIT_R = int(OPT.get("pit", 4)), float(OPT.get("pit-r", 0.030))
HANG_N = int(OPT.get("hang", 40))                    # more where the cloth stands far off the skin
FREE_Z = float(OPT.get("free-z", 1.43))              # above this both read any skin: no armpit there to confuse them
TAGS = dict(front=60, back=61, sleeve=62, band=63, band_in=64, sleeve_in=65, bead=66)
NAME = "Y2K_Tee"

rig = bpy.data.objects["Armature"]
body = bpy.data.objects[f"{BODY}_NKD_Body_A_Mesh"]
if BODY != "HUM_F" and "free-z" not in OPT:          # the same place on a taller body: scaled by its height (Body Type 1: 1.573 m)
    FREE_Z *= max((body.matrix_world @ v.co).z for v in body.data.vertices) / 1.573
    print(f"OUT free-z {FREE_Z:.3f} on {BODY}")
tee = bpy.data.objects[NAME]
NOT = ("Elbow", "Wrist", "Finger", "Thumb", "Cup", "Hip", "Knee")
weights = sl.fitted_top_weights(tee, body, "Y2K_Region", panel_tags=(TAGS["front"], TAGS["back"], TAGS["band"]),
                                sleeve_tags=(TAGS["sleeve"],), panel_arm=PANEL_ARM, sleeve_arm=SLEEVE_ARM,
                                armhole_mix=ARMHOLE_MIX, smooth_n=SMOOTH_N, pit_n=PIT_N, pit_r=PIT_R, hang_n=HANG_N,
                                free_z=FREE_Z)
V = sl.world_verts(tee)
P = np.array([v[:] for v in V])
BONES = sorted({b for w in sl.vertex_weights(body) for b in w})
ix = {b: k for k, b in enumerate(BONES)}
sl.bind(tee, rig, weights)
print("OUT", sl.summary(tee, weights))
bad = [b for w in weights for b in w if b.startswith(NOT)]
print("OUT bones that should not be here:", sorted(set(bad)), len(bad))
# the steepest weight step along an edge
Wn = np.zeros((len(V), len(BONES)))
for i, w in enumerate(weights):
    for b, x in w.items():
        Wn[i, ix[b]] = x
Ea = np.array([e.vertices[:] for e in tee.data.edges])
L = np.linalg.norm(P[Ea[:, 0]] - P[Ea[:, 1]], axis=1)
g = np.abs(Wn[Ea[:, 0]] - Wn[Ea[:, 1]]).sum(1) / 2
k = np.argsort(-g)[:4]
print("OUT largest weight steps", [(round(float(g[j]), 3), round(float(L[j] * 1000), 1), P[Ea[j, 0]].round(3).tolist()) for j in k])
REPORT.write_text(json.dumps(dict(verts=len(V), largest_step=round(float(g.max()), 3)), indent=1) + "\n", encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
