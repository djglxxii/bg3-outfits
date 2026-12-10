"""Harlequin BT2 waistcoat: smooth the dimple above his left front hem (the user, 2026-12-10, in game: "a slight wrinkle
or dimple on the waistcoat on the character's bottom left ... Can we smoothen this out?").

Measured in the workbench: at (0.092, 0.134, 1.143), on the dart line 4 cm above the hem, two vertices (outer and inner
wall) sit 5.5 mm off the mean of their neighbours; the mirrored place on the other front is 3.1 mm, the fronts' median
0.9 mm. A pucker MD left at the dart's foot. Fix: within R of that point, move vertices along their normals toward the
mean of their neighbours (a Laplacian step, normal part only, so UVs and edge lengths barely change), full at the centre
and fading to nothing at R. R = 35 mm [mine: the dimple's size in the screenshot, about 3 cm]. Vertex order, UVs,
weights and attributes unchanged.

  blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/smooth_harlequin_m_waistcoat_dimple.py -- [--dry]
"""
import sys
import bmesh
import bpy
import numpy as np
from mathutils import Vector

DRY = "--dry" in sys.argv
C, R, ITER, STEP = Vector((0.092, 0.134, 1.143)), 0.035, 30, 0.5
o = bpy.data.objects["HQM_Waistcoat"]
assert o.matrix_world.is_identity or all(abs(o.matrix_world[i][j] - (i == j)) < 1e-6 for i in range(4) for j in range(4))
bm = bmesh.new()
bm.from_mesh(o.data)
bm.verts.ensure_lookup_table()
reg = [v for v in bm.verts if (v.co - C).length < R]
w = {v.index: (lambda t: (1 - t * t) ** 2)((v.co - C).length / R) for v in reg}
P0 = {v.index: v.co.copy() for v in reg}


def dev(v):
    nb = [e.other_vert(v).co for e in v.link_edges]
    return (v.co - sum(nb, Vector()) / len(nb)).length * 1000


before = max(dev(v) for v in reg)
for _ in range(ITER):
    bm.normal_update()
    move = {}
    for v in reg:
        nb = [e.other_vert(v).co for e in v.link_edges]
        d = sum(nb, Vector()) / len(nb) - v.co
        move[v.index] = v.normal * d.dot(v.normal) * STEP * w[v.index]
    for v in reg:
        v.co += move[v.index]
after = max(dev(v) for v in reg)
disp = np.array([(v.co - P0[v.index]).length * 1000 for v in reg])
print("DIMPLE region verts %d  worst deviation %.2f -> %.2f mm  moved: max %.2f mm, p95 %.2f mm, over 0.5 mm: %d"
      % (len(reg), before, after, disp.max(), np.percentile(disp, 95), int((disp > 0.5).sum())))
if not DRY:
    bm.to_mesh(o.data)
    o.data.update()
    bpy.ops.wm.save_mainfile()
    print("DIMPLE saved")
