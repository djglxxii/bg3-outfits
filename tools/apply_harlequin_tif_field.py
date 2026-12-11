"""Put the Harlequin Motley's tiefling fit on the workbench pieces, in memory only (1.0.0.54), for tools that read the
workbench (tools/render_raking.py and the like): run it as a first --python before them. Never saves.

  blender.cmd --background reference/game/workbench/harlequin.blend --python-exit-code 1
      --python tools/apply_harlequin_tif_field.py --python tools/render_raking.py -- objects=HQ_Motley,... out=<folder>

The field is tools/fit_harlequin_motley_tiefling.py's (reference/game/harlequin/tif-field.npz): the same displacement
that turns art/mesh/HUM_F.glb into art/mesh/TIF_F.glb.
"""
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
F = np.load(ROOT / "reference/game/harlequin/tif-field.npz")
i = 0
for name, k in zip(F["pieces"], F["counts"]):
    o = bpy.data.objects[str(name)]
    inv = o.matrix_world.inverted().to_3x3()
    assert len(o.data.vertices) == int(k), (name, len(o.data.vertices), int(k))
    for j, v in enumerate(o.data.vertices):
        v.co += inv @ Vector(F["D"][i + j])
    o.data.update()
    i += int(k)
print("OUT tiefling fit applied to", ", ".join(str(n) for n in F["pieces"]), flush=True)
