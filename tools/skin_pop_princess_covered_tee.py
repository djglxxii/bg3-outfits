"""Pop Princess covered tee, stage 4: skin weights for PP_TeeCovered (HUM_F).

Run after create_pop_princess_covered_tee.py, which rebuilds the piece and so drops its weights:

  blender.cmd --background reference/game/workbench/pop-princess.blend --python-exit-code 1
      --python tools/skin_pop_princess_covered_tee.py -- [--save] [--report=<json>]

Then tools/check_y2k_tee_poses.py tee=PP_TeeCovered attr=PP_Region (the pose gate).

The tee is the shipped Y2K tee with a plain hem (create_pop_princess_covered_tee.py), so its weights are the crop tee's
and the Y2K tee's method: skinlib.fitted_top_weights with the same tags and numbers (references/skinning.md, "Sleeved
tops"), the turned-in facings (64, 65, 66) as trims on the shell's surface. The shipped Y2K tee's own weights, which
passed in game, are read too and compared vertex by vertex on the shell (same vertex order): the report says how far
today's library is from them.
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
REPORT = Path(OPT.get("report", ROOT / "projects/pop-princess/review/stage4-covered-tee-skin.json"))
TAGS = dict(front=60, back=61, sleeve=62, band=63, band_in=64, sleeve_in=65, hem_in=66)
Y2K = ROOT / "reference/game/workbench/y2k.blend"

if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
tee = bpy.data.objects["PP_TeeCovered"]
w = sl.fitted_top_weights(tee, body, "PP_Region", panel_tags=(TAGS["front"], TAGS["back"], TAGS["band"]),
                          sleeve_tags=(TAGS["sleeve"],), trims="surface")
report = {"tee": sl.summary(tee, w)}
print("OUT", report["tee"])

# today's weights against the shipped Y2K tee's, on the shell (the first vertices, same order in both)
with bpy.data.libraries.load(str(Y2K), link=False) as (src, dst):
    dst.objects = ["Y2K_Tee"]
y2k = dst.objects[0]
w_y2k = sl.vertex_weights(y2k)
on_shell = np.zeros(len(tee.data.vertices), bool)       # touched by a face other than the turned hem's
fa = tee.data.attributes["PP_Region"].data
for p in tee.data.polygons:
    if fa[p.index].value != TAGS["hem_in"]:
        on_shell[list(p.vertices)] = True
ns = int(np.flatnonzero(~on_shell).min())              # the hem rows come after the shell
assert on_shell[:ns].all() and not on_shell[ns:].any()
names = sorted({b for d in w[:ns] + w_y2k[:ns] for b in d})
A = np.array([[d.get(b, 0.0) for b in names] for d in w[:ns]])
B = np.array([[d.get(b, 0.0) for b in names] for d in w_y2k[:ns]])
diff = np.abs(A - B).sum(1) / 2                      # share of the weight that moved, 0..1
P = np.array([tuple(tee.matrix_world @ v.co) for v in tee.data.vertices])
worst = int(np.argmax(diff))
report["vs_shipped_y2k"] = dict(shell_vertices=ns, moved_share_median=float(np.median(diff)),
                                p99=float(np.percentile(diff, 99)), max=float(diff.max()),
                                at=[round(c, 4) for c in P[worst]], over_5pct=int((diff > 0.05).sum()))
print("OUT against the shipped Y2K tee:", report["vs_shipped_y2k"])
bpy.data.objects.remove(y2k, do_unlink=True)

sl.bind(tee, rig, w)
REPORT.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
