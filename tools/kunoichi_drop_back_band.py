"""Kunoichi top: remove the white back band from KN_TopBands (the user, 2026-12-04, on 1.0.0.5 in game: "that white strip
piece in the back doesn't make sense. it's not really attached to anything. can we just remove it?").

  blender.cmd --background reference/game/workbench/kunoichi.blend --python-exit-code 1
      --python tools/kunoichi_drop_back_band.py -- [--save]

The band is its own connected piece of KN_TopBands (tools/import_kunoichi_made_top.py, "Back band"): the one whose faces all
lie behind y -0.01 below z 1.30 (1,164 faces at z 1.258-1.285). The drape is kept as it was simulated; the side cords
(KN_TopCords) hold the top's sides. Its texels stay in the maps, unused. Backup: kunoichi-pre-backband.blend.
"""
import sys

import bmesh
import bpy
import numpy as np

SAVE = "--save" in sys.argv
o = bpy.data.objects["KN_TopBands"]
bm = bmesh.new()
bm.from_mesh(o.data)
bm.faces.ensure_lookup_table()
seen, comps = set(), []
for f in bm.faces:
    if f.index in seen:
        continue
    stack, comp = [f], []
    seen.add(f.index)
    while stack:
        g = stack.pop()
        comp.append(g)
        for e in g.edges:
            for h in e.link_faces:
                if h.index not in seen:
                    seen.add(h.index)
                    stack.append(h)
    comps.append(comp)
M = o.matrix_world
back = []
for comp in comps:
    P = np.array([list(M @ f.calc_center_median()) for f in comp])
    if P[:, 1].max() < -0.01 and P[:, 2].max() < 1.30:
        back.append(comp)
assert len(back) == 1, f"expected one back band, found {len(back)} of {len(comps)} pieces"
assert 1000 < len(back[0]) < 1400, len(back[0])
verts = {v for f in back[0] for v in f.verts}
bmesh.ops.delete(bm, geom=list(verts), context="VERTS")
bm.to_mesh(o.data)
o.data.update()
print(f"OUT removed the back band: {len(back[0])} faces, {len(verts)} vertices; KN_TopBands now {len(o.data.polygons)} faces",
      flush=True)
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath, flush=True)
