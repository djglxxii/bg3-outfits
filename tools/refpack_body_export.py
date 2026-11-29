"""Write the workbench body's vertices and triangles to an .npz for the reference-pack tools (no Blender needed after).

  blender.cmd --background reference/game/workbench/<outfit>.blend --python tools/refpack_body_export.py -- --out=<file.npz>
World coordinates in metres, z from the lowest vertex (the sole). Front is +Y; +X is the picture's right in a
front view made by refpack_body_views.py (the wearer's left, as the pictures show her).
"""
import sys

import bpy
import numpy as np

out = next(a[6:] for a in sys.argv if a.startswith("--out="))
body = next(o for o in bpy.context.scene.objects if o.type == "MESH" and o.name.endswith("_NKD_Body_A_Mesh"))
me = body.data
me.calc_loop_triangles()
v = np.array([body.matrix_world @ x.co for x in me.vertices], dtype=np.float64)
v[:, 2] -= v[:, 2].min()
t = np.array([lt.vertices[:] for lt in me.loop_triangles], dtype=np.int32)
np.savez(out, v=v, t=t)
print("OUT", out, len(v), len(t))
