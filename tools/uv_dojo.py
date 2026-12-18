"""Dojo Outfit, stage 5: the dress item's texture layout (DJ_Dress, DJ_Panels, DJ_Obi) on one 4096 atlas.

A fork of tools/uv_santa_enchantress.py (its MD skirt kept its pattern pieces as islands). Seams, per piece:
- DJ_Dress and DJ_Panels: where the drape's pattern pieces meet (each face takes the piece of the nearest face of the
  brought-in sheet, projects/dojo/md/dress-<tag>-face-owners.json) and where DJ_Region changes; the dress's inner
  layer apart from its outer layer and rims (DJ_Layer), the panels' rolled hem apart at its sharp edges;
- DJ_Obi: DJ_Region and sharp edges, its left and right halves;
then whatever is still not a disc opened (uvlib.cut_each). Groups set the texels a face gets against the cloth
[mine]: main 1.0, trim 1.0 (the collar bands), the obi 0.8.

  blender.cmd --background reference/game/workbench/dojo.blend --python-exit-code 1 --python tools/uv_dojo.py
      -- [--size=4096] [--save]
"""
import json
import math
import sys
import time
from pathlib import Path

import bmesh
import bpy
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import uvlib as ul  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opt = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SIZE, SAVE, TAG = int(opt.get("size", "4096")), "--save" in ARGS, opt.get("tag", "bench-ctl")
MARGIN = 8
T0 = time.time()
NAMES = ["DJ_Dress", "DJ_Panels", "DJ_Obi"]
objs = [bpy.data.objects[n] for n in NAMES]
for o in objs:
    if "DJ_Region" not in o.data.attributes:
        o.data.attributes.new("DJ_Region", "INT", "FACE")
    if not o.data.uv_layers:
        o.data.uv_layers.new(name="UVMap")
DENSITY = dict(main=1.0, trim=1.0, obi=0.8)
SHARP = math.radians(55.0)
MD = ROOT / "projects/dojo/md"

# the drape's pattern piece of each face: the nearest face of the brought-in sheet
sheet = [tuple(float(t) for t in ln.split()[1:4]) for ln in open(MD / f"dress-{TAG}-sheet.obj") if ln.startswith("v ")]
sfaces = [[int(x) - 1 for x in ln.split()[1:]] for ln in open(MD / f"dress-{TAG}-sheet.obj") if ln.startswith("f ")]
fown = json.loads((MD / f"dress-{TAG}-face-owners.json").read_text())
kd = KDTree(len(sfaces))
for k, f in enumerate(sfaces):
    kd.insert(tuple(sum(sheet[i][j] for i in f) / len(f) for j in range(3)), k)
kd.balance()


def sharp_seams(faces):
    fs = set(faces)
    out = set()
    for e in {e for f in faces for e in f.edges}:
        lf = [f for f in e.link_faces if f in fs]
        if len(lf) == 2 and lf[0].normal.angle(lf[1].normal, 0.0) > SHARP:
            out.add(e)
    return out


def between(faces, part):
    fs = set(faces)
    val = {f: part(f) for f in faces}
    return {e for f in faces for e in f.edges if len([g for g in e.link_faces if g in fs]) == 2
            and len({val[g] for g in e.link_faces if g in fs}) == 2}


def layout_for(name):
    def fn(bm, faces, co, tag):
        t = (lambda f: f[tag]) if tag is not None else (lambda f: 0)
        groups = {f.index: ("obi" if name == "DJ_Obi" else "trim" if t(f) == 2 else "main") for f in faces}
        seams = between(faces, t)
        if name == "DJ_Dress":                 # the inner layer apart from the outer and its rims (DJ_Layer 0 / 1 / 2)
            lay = bm.faces.layers.int.get("DJ_Layer")
            seams |= between(faces, lambda f: f[lay] == 1)
            pc = bm.faces.layers.int.get("DJ_Piece")       # the pattern pieces, exact (tools/create_dojo_dress_blind.py)
            seams |= between(faces, lambda f: f[pc])
        else:
            seams |= sharp_seams(faces)
        if name == "DJ_Obi":
            seams |= between(faces, lambda f: f.calc_center_median().x > 0)
        elif name == "DJ_Panels":
            # the rolled hem's tube in lengths of about 20 cm: one strip round a whole panel (1.7 m) capped the atlas's
            # scale at 1 / 1.7 m, under the texel floor
            def seg(f):
                if len(f.verts) == 3:
                    return None
                c = f.calc_center_median()
                return (round(c.z / 0.2), c.x > 0, c.y > 0, round(c.x / 0.2))
            seams |= between(faces, seg)
            M = bpy.data.objects[name].matrix_world
            seams |= between(faces, lambda f: fown[kd.find(M @ f.calc_center_median())[1]])
        cuts, odd = ul.cut_each(list(faces), seams, co)
        seams |= cuts
        smart = [f for comp in odd for f in comp]
        return groups, seams, smart, dict(still_not_discs=len(odd))
    return fn


laid = {o.name: list(range(len(o.data.polygons))) for o in objs}
for o in bpy.context.scene.objects:
    o.select_set(False)
face_group, info = ul.lay_out(objs, laid, {o.name: layout_for(o.name) for o in objs}, "DJ_Region", DENSITY)


def pack_all(objs, size, margin_px):
    """uvlib.pack_item with every UV selected as well as every face (tools/uv_santa_enchantress.py)."""
    for o in bpy.context.scene.objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.mode_set(mode="EDIT")
    for o in objs:
        bm = bmesh.from_edit_mesh(o.data)
        uvl = bm.loops.layers.uv.active
        for f in bm.faces:
            f.select_set(True)
            for lp in f.loops:
                lp[uvl].select = True
                lp[uvl].select_edge = True
        bmesh.update_edit_mesh(o.data)
    bpy.ops.uv.pack_islands(udim_source="CLOSEST_UDIM", rotate=True, rotate_method="ANY", scale=True, merge_overlap=False,
                            margin_method="FRACTION", margin=margin_px / size, pin=True, pin_method="ROTATION",
                            shape_method="CONCAVE")
    for o in objs:
        bm = bmesh.from_edit_mesh(o.data)
        uvl = bm.loops.layers.uv.active
        for f in bm.faces:
            for lp in f.loops:
                lp[uvl].pin_uv = False
        bmesh.update_edit_mesh(o.data)
    bpy.ops.object.mode_set(mode="OBJECT")
    for o in objs:
        o.select_set(False)


pack_all(objs, SIZE, MARGIN)
unflipped = {}
for o in objs:
    moved, left_ = ul.unflip(o, (0, 0), both_diagonals=True)
    if moved or left_:
        unflipped[o.name] = (moved, left_)
print("OUT unflipped (corners moved, triangles still flipped)", unflipped)
report, layout = ul.uv_report(objs, {o.name: (0, 0) for o in objs}, face_group, SIZE, MARGIN, DENSITY, info)
out = ROOT / "projects/dojo-clothes/review"
(out / "stage5-uv.json").write_text(json.dumps(report, indent=1, default=str) + "\n", encoding="utf-8")
gate = {k: report.get(k) for k in ("fill_percent", "left_overlap_cells", "zero_area_faces", "flipped_faces_left",
                                   "flipped_triangles_left", "flipped_right", "loops_outside_0_1")}
print("OUT gate", json.dumps(gate, default=str))
print("OUT groups", json.dumps(report.get("groups"), default=str)[:700])
print("OUT pieces", json.dumps({n: (v.get("islands"), v.get("still_not_discs"), v.get("smart_faces")) for n, v in info.items()}, default=str)[:1500])
print(f"OUT done in {time.time() - T0:.0f} s")
# a quad whose UVs are concave folds when the exporter splits it on the wrong diagonal (two hem-tube slivers of run 5's
# panels): split each such quad here on the diagonal from its reflex corner, so both halves keep their UV winding
import bmesh  # noqa: E402
for o in objs:
    bm_ = bmesh.new(); bm_.from_mesh(o.data); uvl = bm_.loops.layers.uv.active; cuts = []
    for f in bm_.faces:
        if len(f.loops) != 4:
            continue
        u = [l_[uvl].uv.copy() for l_ in f.loops]
        s = [(u[i] - u[i - 1]).cross(u[(i + 1) % 4] - u[i]) for i in range(4)]
        tot = sum(s)
        bad = [i for i in range(4) if (s[i] > 0) != (tot > 0) and abs(s[i]) > 1e-12]
        if bad:
            i = bad[0]; cuts.append((f.loops[i].vert, f.loops[(i + 2) % 4].vert))
    for a_, b_ in cuts:
        bmesh.ops.connect_verts(bm_, verts=[a_, b_])
    if cuts:
        bm_.to_mesh(o.data); print("OUT concave UV quads split", o.name, len(cuts))
    bm_.free()
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
