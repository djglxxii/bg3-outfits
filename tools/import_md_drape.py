"""Bring a Marvelous Designer garment OBJ into a copy of a workbench (2026-11-30, Hello Owlie jacket drape trial).

MD works in millimetres, +Y up, the avatar facing +Z. The workbench is metres, +Z up, front +Y, the wearer's left +X,
so a point maps (X, Y, Z)mm -> (X, Z, Y)/1000 m. That swap is a mirror, so every face's winding is reversed to keep
its normal. Each MD pattern (OBJ group) is turned to face away from the nearest body surface, then joined into one object. With
--lining, a copy with flipped normals sits 0.8 mm inside, so wherever the cloth turns out (a rolled collar) the
inner face shows in its own colour in a backface-culled clay render.

  blender.cmd --background reference/game/workbench/hello-owlie.blend --python tools/import_md_drape.py --
      --md-obj=<garment.obj> [--md-name=HO_JacketDrape] [--md-lining=HO_JacketPink] [--md-out=<copy.blend>]
      [--md-facing=garment|piece]

Never saves over the opened workbench: --md-out must name another file.
"""
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

o = dict(a[2:].split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if a.startswith("--md-") and "=" in a)
NAME, LINING, OUT = o.get("md-name", "HO_JacketDrape"), o.get("md-lining", ""), o.get("md-out", "")
FACING = o.get("md-facing", "garment")   # garment: one decision for all pieces (MD keeps one winding when every
#   piece is drawn clockwise); piece: each piece on its own (a loose piece far from the body can be misjudged)
if OUT and Path(OUT).resolve() == Path(bpy.data.filepath).resolve():
    raise SystemExit("--md-out must not be the opened workbench")

V, groups, cur = [], {}, None
for line in open(o["md-obj"], encoding="utf-8", errors="replace"):
    if line.startswith("v "):
        X, Y, Z = (float(t) for t in line.split()[1:4])
        V.append((X / 1000, Z / 1000, Y / 1000))
    elif line[:2] in ("o ", "g "):
        cur = line.split(None, 1)[1].strip()
        groups.setdefault(cur, [])
    elif line.startswith("f "):
        groups.setdefault(cur, []).append([int(t.split("/")[0]) - 1 for t in line.split()[1:]][::-1])
V = np.array(V)
body = next(ob for ob in bpy.data.objects if ob.type == "MESH" and ob.name.endswith("_NKD_Body_A_Mesh"))
BODY = BVHTree.FromPolygons([body.matrix_world @ v.co for v in body.data.vertices], [tuple(p.vertices) for p in body.data.polygons])

parts = []
for g, F in groups.items():
    if not F:
        continue
    ids = sorted({i for f in F for i in f})
    remap = {i: k for k, i in enumerate(ids)}
    me = bpy.data.meshes.new(g)
    me.from_pydata([tuple(V[i]) for i in ids], [], [[remap[i] for i in f] for f in F])
    me.update()
    ob = bpy.data.objects.new(g, me)
    bpy.context.scene.collection.objects.link(ob)
    # face away from the body: each face's normal against the direction from the nearest body point (works on the
    # torso and along the arms alike; a torso-axis test misjudged the sleeves, 2026-11-30)
    s = 0.0
    for p in me.polygons:
        c = p.center
        q = BODY.find_nearest(c)[0]
        if q is not None and (c - q).length > 1e-6:
            s += p.normal.dot((c - q).normalized()) * p.area
    parts.append((ob, s))


def flip(me):
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()


total = sum(s for ob, s in parts)
for ob, s in parts:
    f = (s < 0) if FACING == "piece" else (total < 0)
    if f:
        flip(ob.data)
    print(f"MD part {ob.name}: {len(ob.data.vertices)} vertices, own test {s:+.4f}, {'flipped' if f else 'kept'}")
parts = [ob for ob, s in parts]

for ob in bpy.context.selected_objects:
    ob.select_set(False)
for ob in parts:
    ob.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
drape = bpy.context.view_layer.objects.active
old = bpy.data.objects.get(NAME)
if old is not None and old is not drape:
    old.name = NAME + "_old"
drape.name = drape.data.name = NAME
bpy.ops.object.select_all(action="DESELECT")

if LINING:
    old = bpy.data.objects.get(LINING)
    if old is not None:
        old.name = LINING + "_old"
    lin = drape.copy()
    lin.data = drape.data.copy()
    lin.name = lin.data.name = LINING
    bpy.context.scene.collection.objects.link(lin)
    bm = bmesh.new()
    bm.from_mesh(lin.data)
    bm.normal_update()
    for v in bm.verts:
        v.co -= v.normal * 0.0008
    bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(lin.data)
    bm.free()
if OUT:
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(OUT).resolve()), copy=True)
    print("OUT md drape", OUT)
