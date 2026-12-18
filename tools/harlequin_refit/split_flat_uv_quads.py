"""Gnome plan stage F (2026-12-17): a quad whose UV corners lie three in a line exports a UV triangle of no area, or one
folded, when Blender splits it on that line's diagonal; on her glove the re-cut knuckle opening (tools/
recut_openings_to_plane.py) tipped one such quad (face 2201) onto that diagonal, and the export stopped. Each such quad
is split here on its other diagonal, its UVs kept.

  blender.cmd --background <workbench> --python-exit-code 1 --python tools/harlequin_refit/split_flat_uv_quads.py
      -- --piece=HQ_Glove [--save]
"""
import sys

import bmesh
import bpy

OPT = dict(a[2:].split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if a.startswith("--") and "=" in a)
o = bpy.data.objects[OPT["piece"]]
bm = bmesh.new()
bm.from_mesh(o.data)
uvl = bm.loops.layers.uv.active


def area(a, b, c):
    return (b.x - a.x) * (c.y - a.y) - (c.x - a.x) * (b.y - a.y)


todo = []
for f in bm.faces:
    if len(f.verts) != 4:
        continue
    L = list(f.loops)
    u = [l[uvl].uv for l in L]
    full = abs(area(u[0], u[1], u[2]) + area(u[0], u[2], u[3]))
    for k in (0, 1):                                     # diagonal k-(k+2): its two triangles
        t1 = abs(area(u[k], u[k + 1], u[(k + 2) % 4]))
        t2 = abs(area(u[k], u[(k + 2) % 4], u[(k + 3) % 4]))
        if min(t1, t2) < 0.01 * full:                    # one is (nearly) a line: split on the other diagonal
            todo.append((f, L[(k + 1) % 4].vert, L[(k + 3) % 4].vert))
            break
for f, a, b in todo:
    bmesh.utils.face_split(f, a, b)
bm.to_mesh(o.data)
bm.free()
print(f"OUT {o.name}: {len(todo)} quads split on the diagonal whose triangles both have UV area")
if "--save" in sys.argv:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
