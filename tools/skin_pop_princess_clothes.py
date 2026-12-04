"""Pop Princess Outfit, stage 4: skin weights for the camp body item's three pieces (HUM_F).

Run after create_pop_princess_top.py and create_pop_princess_skirt.py, which rebuild their pieces and so drop the
weights:

  blender.cmd --background reference/game/workbench/pop-princess.blend --python-exit-code 1
      --python tools/skin_pop_princess_clothes.py -- [--save] [--report=<json>] [--skirts=PP_Skirt,...] [--only=skirt]

--skirts weights each named skirt the same way (the Peekaboo test's hiked skirts, tools/create_pop_princess_skirt_hike.py:
the same vertices with the rows below the seam stretched to a tilted hem, so the pleats' turn into the legs, set by height,
starts nearer the hem at the back); --only=skirt leaves the tee and the briefs alone.

Then tools/check_y2k_tee_poses.py tee=PP_Top attr=PP_Region (the tee's pose gate).

Method: references/skinning.md of the bg3-outfit-blender skill. Sorted by kind:
- the crop tee (PP_Top) lies on the skin: skinlib.fitted_top_weights with the Y2K tee's numbers, which passed in game
  ("Sleeved tops"). Panels front 60, back 61 and the neck's binding 63 are the shell, the sleeves 62; the turned-in
  facings (64, 65, 66) are trims and read the shell's surface at their nearest point (trims="surface": the Mosh Pit
  crop top's 9 mm facing crossed its panel on the nearest vertex's weights).
- the skirt (PP_Skirt): exactly the weights the user passed in game on rough test 1.0.0.5 B ("the thicker blue skirt
  one is my selection"; docs/validation.md): pop_princess_lib.weights_pleats with the held part on the body's own
  weights smoothed 8 mm and shared between the legs within 3 cm (TOP_SIGMA, TOP_MID, as create_pop_princess_test.py),
  the pleats turning with their thigh below z 1.00 and fully from 0.93, each pleat face as one. The test's lining took
  the outside's weights at the same point; here the lining (3 mm inside the roots) takes the root's at its angle and
  row. The waistband (new since the test, z 1.124-1.155) lies in the held part, so it is the held weights, unchanged.
  Limited as the test was: weights under 0.004 dropped, at most four, normalized (its set_weights).
- the briefs (PP_Briefs): the elf thong's own Larian weights, kept as built (create_pop_princess_briefs.py).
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
import pop_princess_lib as pl  # noqa: E402

pl.HEM = 0.88                                   # as create_pop_princess_skirt.py
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
REPORT = Path(OPT.get("report", ROOT / "projects/pop-princess/review/stage4-clothes-skin.json"))
SKIRTS = OPT.get("skirts", "PP_Skirt").split(",")
ONLY = OPT.get("only")
TAGS = dict(front=60, back=61, sleeve=62, band=63, band_in=64, sleeve_in=65, hem_in=66)   # create_pop_princess_top.py

# the skirt, as built (create_pop_princess_skirt.py) and as tested (create_pop_princess_test.py, 1.0.0.5 B)
N_PLEATS, STEPS = 32, 3
TOP_SIGMA, TOP_MID = 0.008, 0.03
BAND_W, EASE, DZ = 0.031, 0.004, 0.010

if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
report = {}

# ---- the crop tee
if ONLY in (None, "top"):
    top = bpy.data.objects["PP_Top"]
    w_top = sl.fitted_top_weights(top, body, "PP_Region", panel_tags=(TAGS["front"], TAGS["back"], TAGS["band"]),
                                  sleeve_tags=(TAGS["sleeve"],), trims="surface")
    sl.bind(top, rig, w_top)
    print("OUT", sl.summary(top, w_top))
    report["top"] = sl.summary(top, w_top)

# ---- the skirt: its vertices in the create script's order, checked against the mesh
def skirt_weights(name):
    skirt = bpy.data.objects[name]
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
    if name == "PP_Skirt":
        assert np.abs(P[:n_band + n_pleat, 2] - zrow).max() < 1e-4, "the skirt's vertex order is not the create script's"
    else:                                       # a hiked hem: the band as built, each pleat column falling to its hem
        assert np.abs(P[:n_band, 2] - zrow[:n_band]).max() < 1e-4, f"{name}: the band is not the create script's"
        pr = P[n_band:n_band + n_pleat, 2].reshape(len(pz) - 1, n)
        assert (np.diff(pr, axis=0) < 0).all(), f"{name}: its pleat rows are not the create script's"

    W = np.zeros((len(P), len(pl.NAMES)))
    W[:n_band] = pl.weights_skinned(P[:n_band], sigma=TOP_SIGMA, mid_x=TOP_MID)          # the band: all held (z > 1.12)
    W[n_band:n_band + n_pleat] = pl.weights_pleats(P[n_band:n_band + n_pleat], n, STEPS, top_sigma=TOP_SIGMA, top_mid=TOP_MID)
    col_of = np.array([(ai // STEPS) * (STEPS + 1) + ai % STEPS for ai in range(m)])      # each angle's face column (t < 1)
    assert all(cols[k][0] == ai for ai, k in enumerate(col_of))
    for r in range(len(bz) + len(pz) - 1):                                                # the lining: the outside at its root
        rows = np.arange(m) + n_band + n_pleat + r * m
        src = np.arange(m) + r * m if r < len(bz) else n_band + (r - len(bz)) * n + col_of
        W[rows] = W[src]
    W[W < 0.004] = 0                                                                      # the test's set_weights
    order = np.argsort(-W, axis=1)
    for i in range(len(W)):
        W[i, order[i, 4:]] = 0
    W /= W.sum(1, keepdims=True)
    w_skirt = [{pl.NAMES[j]: float(W[i, j]) for j in np.flatnonzero(W[i])} for i in range(len(W))]
    sl.bind(skirt, rig, w_skirt)
    print("OUT", sl.summary(skirt, w_skirt))
    report["skirt" if name == "PP_Skirt" else name] = sl.summary(skirt, w_skirt)
    legs = np.array([nm.startswith(("Hip", "Knee", "Ankle", "Toes", "Thigh")) for nm in pl.NAMES])
    hem = slice(n_band + n_pleat - n, n_band + n_pleat)
    back = hem.start + int(np.argmin(P[hem, 1]))
    print(f"OUT {name}: the hem {W[hem][:, legs].sum(1).mean() * 100:.0f}% on the legs ({W[back][legs].sum() * 100:.0f}% at "
          f"the centre back, z {P[back, 2]:.3f}); the band "
          f"{W[:n_band][:, legs].sum(1).mean() * 100:.0f}%")


if ONLY in (None, "skirt"):
    for nm in SKIRTS:
        skirt_weights(nm)

# ---- the briefs: Larian's weights, as built
if ONLY in (None, "briefs"):
    briefs = bpy.data.objects["PP_Briefs"]
    w_briefs = sl.vertex_weights(briefs)
    print("OUT", sl.summary(briefs, w_briefs), "(kept)")
    report["briefs"] = sl.summary(briefs, w_briefs)

REPORT.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
