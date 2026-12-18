"""Crosswind Outfit, stage 5: the texture layout of the Jacket and Suit Top item, one 4096 atlas (2026-12-17).

A fork of tools/uv_harlequin.py (references/uv-layout.md). Every face is laid out on its own, nothing mirrored: the
suit's colour blocks are painted, and the zip and the collar's lettering are not symmetric.
Seams, per piece:
- the bodysuit (CW_SuitTop): four panels along the centre front and back and at the sides; its rim and facing apart
  from the shell along the turned edge;
- the stand collar (CW_SuitCollar): two halves at the centre front (the zip) and back; the lining from the outside
  along the rolled top and the foot;
- then whatever is still not a flat disc is opened or smart-projected.
Groups set how many texels a face gets against the cloth [all mine]: main 1.0, trim (the rolled edges) 0.8, inner
(the facings, the collar's lining) 0.4.
The jacket (not built yet) joins this atlas when it is: the layout is then run again with it.

  blender.cmd --background reference/game/workbench/crosswind.blend --python-exit-code 1
      --python tools/uv_crosswind.py -- [--size=4096] [--save]
"""
import json
import math
import sys
import time
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import uvlib as ul  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opt = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SIZE, SAVE = int(opt.get("size", "4096")), "--save" in ARGS
ITEM = "crosswind-clothes"
MARGIN = 8
T0 = time.time()
objs = [bpy.data.objects[n] for n in ("CW_SuitTop", "CW_SuitCollar")]
DENSITY = dict(main=1.0, trim=0.8, inner=0.4)
SHARP = math.radians(55.0)
TRIM = {("CW_SuitTop", 3), ("CW_SuitCollar", 3)}                 # the rolled rim / the collar's rolled top
INNER = {("CW_SuitTop", 4), ("CW_SuitCollar", 4)}                # the bodysuit's facing / the collar's lining


def group_of(name, t):
    if (name, t) in INNER:
        return "inner"
    if (name, t) in TRIM:
        return "trim"
    return "main"


def sharp_seams(faces):
    fs = set(faces)
    out = set()
    for e in {e for f in faces for e in f.edges}:
        lf = [f for f in e.link_faces if f in fs]
        if len(lf) == 2 and lf[0].normal.angle(lf[1].normal, 0.0) > SHARP:
            out.add(e)
    return out


def between(faces, part):
    """Edges between faces whose `part` differs."""
    fs = set(faces)
    val = {f: part(f) for f in faces}
    return {e for f in faces for e in f.edges if len([g for g in e.link_faces if g in fs]) == 2
            and len({val[g] for g in e.link_faces if g in fs}) == 2}


def layout_for(name):
    def fn(bm, faces, co, tag):
        t = (lambda f: f[tag]) if tag is not None else (lambda f: 0)
        groups = {f.index: group_of(name, t(f)) for f in faces}
        seams = between(faces, lambda f: groups[f.index])

        def half(f):
            c = f.calc_center_median()
            return (c.x > 0, c.y > -0.012) if name == "CW_SuitTop" else (c.x > 0,)
        seams |= between(faces, half)
        cuts, odd = ul.cut_each(list(faces), seams, co)
        seams |= cuts
        smart = [f for comp in odd for f in comp]
        return groups, seams, smart, dict(still_not_discs=len(odd))
    return fn


laid = {o.name: list(range(len(o.data.polygons))) for o in objs}
for o in bpy.context.scene.objects:
    o.select_set(False)
face_group, info = ul.lay_out(objs, laid, {o.name: layout_for(o.name) for o in objs}, "CW_Region", DENSITY)


def pack_all(objs, size, margin_px):
    """uvlib.pack_item with every UV selected as well as every face. Without the UV selection Blender 4.5 left each
    piece packed on its own in this scene (79,805 overlapping cells, fill 23%)."""
    import bmesh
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
room = None
if room:
    ruv = [tuple(d.uv) for d in room.data.uv_layers.active.data]
    print("OUT badge room kept at", [round(min(c[j] for c in ruv) * SIZE) for j in (0, 1)], "to", [round(max(c[j] for c in ruv) * SIZE) for j in (0, 1)], "px")
    bpy.data.objects.remove(room, do_unlink=True)
    bpy.data.meshes.remove(me_)
unflipped = {}
for o in objs:                                                   # a quad or a clipped cell that is concave in UV exports a
    moved, left_ = ul.unflip(o, (0, 0), both_diagonals=True)     # flipped triangle: move its reflex corner (uvlib.unflip)
    if moved or left_:
        unflipped[o.name] = (moved, left_)
print("OUT unflipped (corners moved, triangles still flipped)", unflipped)
report, layout = ul.uv_report(objs, {o.name: (0, 0) for o in objs}, face_group, SIZE, MARGIN, DENSITY, info)   # (0, 0): every face unique
out = ROOT / "projects/crosswind-clothes/review"
out.mkdir(parents=True, exist_ok=True)
(out / f"stage5-uv-{ITEM}.json").write_text(json.dumps(report, indent=1, default=str) + "\n", encoding="utf-8")
(ROOT / f"reference/game/workbench/build-crosswind-uv-{ITEM}-layout.json").write_text(json.dumps(layout, default=str), encoding="utf-8")
gate = {k: report.get(k) for k in ("left_overlap_cells", "zero_area_faces", "flipped_faces_left", "flipped_triangles_left",
                                   "flipped_right", "loops_outside_0_1")}
print("OUT gate", json.dumps(gate, default=str))
print("OUT stretched_islands", json.dumps(report.get("stretched_islands"), default=str)[:600])
print("OUT groups", json.dumps(report.get("groups"), default=str)[:900])
print("OUT pieces", json.dumps({n: (v.get("islands"), v.get("still_not_discs"), v.get("smart_faces")) for n, v in info.items()}, default=str))
print(f"OUT done in {time.time() - T0:.0f} s")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
