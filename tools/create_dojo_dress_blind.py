"""Dojo Outfit: the blind tailor's dress into the workbench (process-flow stage 8, assembly). Reads the drape the user
accepted on 2026-12-16 (projects/dojo/md/drape-bench-ctl-600.obj), brought in by tools/dojo_bring_in.py
(tag=bench-ctl band=none: welded, faces out, edges trued, the wrap's lap lifted) and thickened 1.5 mm with closed
edges (Blender's Solidify; --thicken=sculta reads projects/dojo/md/dress-bench-ctl.glb instead), and makes DJ_Dress in collection DJ_Dress:
- since build sheet v5 the bodice only (the panels: tools/create_dojo_panels.py);
- DJ_Region 1 for the dress cloth, 2 for the collar bands that are pieces of the drape
  (UB_, LB_, NeckBand): each face takes the piece of the nearest sheet vertex (dress-bench-ctl-owners.json).
The m1-route pieces (DJ_Dress, DJ_CollarBand, DJ_Binding) are kept as v1_ in collection DJ_v1, hidden.

  tools\\bin\\blender.cmd --background reference/game/workbench/dojo.blend --python-exit-code 1
      --python tools/create_dojo_dress_blind.py -- [--tag=bench-ctl] [--save]
"""
import json
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
TAG = OPT.get("tag", "bench-ctl")
COLL, MAT, ATTR = "DJ_Dress", "DJ_Dress", "DJ_Region"
BANDS = ("UB_", "LB_", "NeckBand")
PANELS = ("FrontPanel", "BackPanel")
REPORT = ROOT / "projects/dojo-clothes/review/stage8-dress.json"
MD = ROOT / "projects/dojo/md"

if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")

# keep the m1-route pieces as v1_
v1 = bpy.data.collections.get("DJ_v1") or bpy.data.collections.new("DJ_v1")
if v1.name not in bpy.context.scene.collection.children:
    bpy.context.scene.collection.children.link(v1)
for n in ("DJ_Dress", "DJ_CollarBand", "DJ_Binding"):
    o = bpy.data.objects.get(n)
    if o is None or o.get("dj_stage") == "8":       # already this route's piece: rebuilt below
        continue
    for c in list(o.users_collection):
        c.objects.unlink(o)
    v1.objects.link(o)
    o.name = "v1_" + n
    o.hide_render = True
    o.hide_set(True)
v1.hide_render = True

# the sheet and which piece each of its vertices came from
sheet, owners = [], json.loads((MD / f"dress-{TAG}-owners.json").read_text())
for line in open(MD / f"dress-{TAG}-sheet.obj"):
    if line.startswith("v "):
        sheet.append(tuple(float(t) for t in line.split()[1:4]))
kd = KDTree(len(sheet))
for i, p in enumerate(sheet):
    kd.insert(p, i)
kd.balance()

before = set(bpy.data.objects)
THICK = OPT.get("thicken", "blender")
if THICK == "sculta":
    bpy.ops.import_scene.gltf(filepath=str(MD / f"dress-{TAG}.glb"))
    new = [o for o in bpy.data.objects if o not in before]
else:
    # Blender's Solidify on the sheet (since 2026-12-16): Sculta's solidify offset each open edge's vertices along
    # their own uneven normals and left the collar bands' and hems' outer edges a sawtooth after the sheet's edges were
    # trued; Blender's thickness with quality normals keeps a trued edge straight. 1.5 mm, outward (offset 1),
    # rims closing the edges, as before.
    faces_ = [[int(x) - 1 for x in ln.split()[1:]] for ln in open(MD / f"dress-{TAG}-sheet.obj") if ln.startswith("f ")]
    # build sheet v5 (approved 2026-12-16): the panels are their own cloth mesh (tools/create_dojo_panels.py), cut off
    # at the waist seam, which the obi covers; --panels=keep leaves them in the dress (the skinned route, v4)
    if OPT.get("panels", "split") == "split":
        fown = json.loads((MD / f"dress-{TAG}-face-owners.json").read_text())
        fown_kept = [n for n in fown if not n.startswith(PANELS)]
        faces_ = [f for f, n in zip(faces_, fown) if not n.startswith(PANELS)]
    else:
        fown_kept = json.loads((MD / f"dress-{TAG}-face-owners.json").read_text())
    me_ = bpy.data.meshes.new("DJ_sheet")
    me_.from_pydata(sheet, [], faces_)
    me_.update()
    ob_ = bpy.data.objects.new("DJ_sheet", me_)
    bpy.context.scene.collection.objects.link(ob_)
    mod = ob_.modifiers.new("thick", "SOLIDIFY")
    mod.thickness, mod.offset = float(OPT.get("thick", 1.5)) / 1000, 1.0
    # no even offset: it blew one vertex out 24 mm below the hem where the two back panels' hem corners meet (a
    # spike hanging at centre back; clamping didn't stop it). Plain offset keeps every vertex within the thickness.
    mod.use_rim, mod.use_even_offset, mod.use_quality_normals = True, False, True
    bpy.context.view_layer.objects.active = ob_
    n_in = len(ob_.data.polygons)
    bpy.ops.object.modifier_apply(modifier="thick")
    # which layer each face is (Solidify keeps the input faces first, then their offset copies, then the rims): the
    # UV layout cuts the inner layer apart from the outer and its rims (tools/uv_dojo.py)
    lay_ = ob_.data.attributes.new("DJ_Layer", "INT", "FACE")
    lay_.data.foreach_set("value", [0 if k < n_in else 1 if k < 2 * n_in else 2 for k in range(len(ob_.data.polygons))])
    # and which pattern piece (an index into PIECE_NAMES): the outer and inner copies of a sheet face are its piece;
    # a rim takes the piece of the sheet face nearest it (rims run along open edges only, never along a seam)
    PIECE_NAMES = sorted(set(fown_kept))
    _sc = [tuple(sum(sheet[i][j] for i in f) / len(f) for j in range(3)) for f in faces_]
    _kf = KDTree(len(_sc))
    for k_, c_ in enumerate(_sc):
        _kf.insert(c_, k_)
    _kf.balance()
    pv = []
    for k, poly in enumerate(ob_.data.polygons):
        if k < 2 * n_in:
            pv.append(PIECE_NAMES.index(fown_kept[k % n_in]))
        else:
            pv.append(PIECE_NAMES.index(fown_kept[_kf.find(poly.center)[1]]))
    pa_ = ob_.data.attributes.new("DJ_Piece", "INT", "FACE")
    pa_.data.foreach_set("value", pv)
    new = [ob_]
bm = bmesh.new()
for o in new:
    if o.type != "MESH":
        continue
    me = o.data.copy()
    me.transform(o.matrix_world)
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
n0 = len(bm.verts)
bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=2e-5)
n0 -= len(bm.verts)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")     # the panels' vertices
bm.verts.ensure_lookup_table()
layer_l = bm.faces.layers.int.get("DJ_Layer")
layers = [f[layer_l] if layer_l is not None else 0 for f in bm.faces]
piece_l = bm.faces.layers.int.get("DJ_Piece")
pieces_ = [f[piece_l] if piece_l is not None else 0 for f in bm.faces]
tags = []
for f in bm.faces:
    _, i, _ = kd.find(f.calc_center_median())
    tags.append(2 if owners[i].startswith(BANDS) else 1)
if piece_l is not None:            # exact, from the pattern piece (the nearest vertex's owner speckled along the seams)
    tags = [2 if PIECE_NAMES[p_].startswith(BANDS) else 1 for p_ in pieces_]
part = ml.Part()
part.add([v.co.copy() for v in bm.verts], [tuple(v.index for v in f.verts) for f in bm.faces], tags)
out = dict(welded=n0, open_edges=sum(1 for e in bm.edges if len(e.link_faces) == 1),
           nonmanifold_edges=sum(1 for e in bm.edges if len(e.link_faces) > 2),
           band_faces=tags.count(2), dress_faces=tags.count(1))
bm.free()
for o in new:
    bpy.data.objects.remove(o, do_unlink=True)
obj, tris = ml.make_object("DJ_Dress", part, COLL, MAT, tag_attr=ATTR)
la_ = obj.data.attributes.new("DJ_Layer", "INT", "FACE")
la_.data.foreach_set("value", layers)
pa_ = obj.data.attributes.new("DJ_Piece", "INT", "FACE")
pa_.data.foreach_set("value", pieces_)
# the closed edges' rims shade on their own: smooth shading across the 90-degree turn from cloth face to 1.5 mm rim
# drew a sawtooth highlight along every cut edge (the collar bands, the hems), though the edge itself is straight to
# 0.1 mm. Edges turning more than 60 degrees are marked sharp (the user, 2026-12-16: "fix ... the edges").
import bmesh, math
_bm = bmesh.new()
_bm.from_mesh(obj.data)
n_sharp = 0
for e in _bm.edges:
    if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(60):
        e.smooth = False
        n_sharp += 1
_bm.to_mesh(obj.data)
_bm.free()
obj["dj_stage"] = "8"
obj["dj_source"] = f"projects/dojo/md/drape-{TAG}-600.obj"
out["tris"], out["sharp_edges"], out["thicken"] = tris, n_sharp, THICK
me = {n: ml.world_mesh(bpy.data.objects[n], triangles=True) for n in ("DJ_Dress", "DJ_Obi")}
own, between = ml.crossings(me)
out["crossings_self"], out["crossings_between"] = own, {"%s/%s" % k: v for k, v in between.items()}
print("OUT", json.dumps(out))
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(dict(source=f"projects/dojo/md/dress-{TAG}.glb", **out), indent=1) + "\n")
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
