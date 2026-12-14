"""Tangerine Tide boots: an in-game test export (the user, 2026-12-14: "take them to the in-game test as they are").

The boots (tools/create_tangerine_tide_boots.py, skinned by tools/skin_tangerine_tide_boots.py) with test UVs only: every
boot face is projected into the plain block of the pouch test's swatch maps (copied to art/textures), so the boots show one
flat Cloth_Primary brown. Proper UVs and suede maps come at stages 5 and 6. The leg skin piece keeps the body's UVs
(skin_suffix). Two meshes, as the Sock Hop shoes and Harlequin boots: Body and Skin (tools/export_sock_hop_shoes.py).
The workbench is never saved. The GLB holds the body's own triangles (the leg piece): not committed (.gitignore).

  blender.cmd --background reference/game/workbench/tangerine-tide-boots-hq.blend --python-exit-code 1
      --python tools/export_tangerine_tide_boots_test.py
"""
import sys
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import exportlib as xl  # noqa: E402

BODY = ["TT_BootUpper", "TT_BootSole", "TT_BootStrap", "TT_BootBuckle", "TT_BootZip"]
CENTRE = np.array([0.42, 0.14])          # the swatch maps' plain block (Cloth_Primary in the mask)
# --real (2026-12-14): keep the stage-5 UVs and the suede maps already in art/ (tools/texture_tangerine_tide_boots.py)
REAL = "--real" in sys.argv
for name in (BODY if not REAL else []):
    me = bpy.data.objects[name].data
    for layer in list(me.uv_layers):
        me.uv_layers.remove(layer)
    uv = me.uv_layers.new(name="UVMap")
    for face in me.polygons:
        n = face.normal
        axis = max(range(3), key=lambda j: abs(n[j]))
        for li in face.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv = CENTRE + np.array([v[(axis + 1) % 3] * (1 if n[axis] > 0 else -1), v[(axis + 2) % 3]]) * 0.25
xl.export_item(ROOT / "projects/tangerine-tide-boots", ("TT_BootsItem",), [("Body", BODY), ("Skin", ["TT_Leg_Skin"])],
               body="HUM_F", material="TT_Export")
