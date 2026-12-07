"""Harlequin Outfit, stage 5: the texture layout of the Motley item, one 4096 atlas, each piece cut where it is sewn.

A fork of tools/uv_mosh_pit.py (references/uv-layout.md). Every face is laid out on its own: the Motley's two halves
differ (black pinstripe on her right, purple dots on her left, the band on one side), so nothing is mirrored.
Seams, per piece:
- the shell: into four panels along the centre front and back (under the centre seams' piping) and at the sides (the
  hip band and the gusset, front from back); its turned edge's facing is cut off along the rim;
- the overlaid band: its face from its walls;
- piping and straps: along their sharp edges (a strip's face from its sides), and across wherever they pass from one
  18 cm cell of the body to the next, so no strip is long enough to set the atlas's scale;
- hardware and the choker: along sharp edges, then whatever is still not a flat disc is opened or smart-projected.
Groups set how many texels a face gets against the cloth [all mine]: main 1.0, trim (piping, straps) 0.8, metal 0.6,
inner (facings, walls) 0.4.

  blender.cmd --background reference/game/workbench/harlequin.blend --python-exit-code 1
      --python tools/uv_harlequin.py -- --item=motley [--size=4096] [--save]
  python tools/uv_harlequin_draw.py <item>      (the atlas picture, with the system Python)
"""
import json
import math
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import uvlib as ul  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opt = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
ITEM, SIZE, SAVE = opt.get("item", "motley"), int(opt.get("size", "4096")), "--save" in ARGS
MARGIN = 8
T0 = time.time()
H0 = 0.0068
COLL = dict(motley="HQ_Motley", boots="HQ_BootsItem", glove="HQ_GloveItem")[ITEM]
objs = [o for o in bpy.data.collections[COLL].objects if o.name != "HQ_Leg_Form"]      # the leg form is not part of the item
rig = bpy.data.objects["Armature"]
J = lambda n: rig.matrix_world @ rig.data.bones[n].head_local
DENSITY = dict(main=1.0, trim=0.8, metal=0.6, inner=0.4, badge=1.9)
SHARP = math.radians(55.0)
CELL = 0.18                                                      # strips are cut across between cells this big [mine]
PIECE = {"HQ_Piping": "trim", "HQ_Straps": "trim", "HQ_Hardware": "metal", "HQ_Choker": "metal",
         # the boots item: both boots and both stockings have their own texels (her right stocking is purple, her left black);
         # the plain stockings and the soles take fewer texels than the patent upper [mine]
         "HQ_BootUpper": "main", "HQ_BootStrap": "main", "HQ_Stocking": "trim", "HQ_BootSole": "metal", "HQ_BootBuckle": "main",
         "HQ_BootZip": "main", "HQ_Garter": "trim"}
INNER = {("HQ_Motley", 4), ("HQ_Band", 2), ("HQ_Glove", 72)}                       # the turned edge's facing, the band's walls


def group_of(name, t):
    if (name, t) in INNER:
        return "inner"
    return PIECE.get(name, "main")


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
        if name == "HQ_Choker":                                  # the pendant's flat front carries the maker's d20: 10 texels a mm
            for f in faces:
                c = f.calc_center_median()
                if abs(c.x) < 0.012 and 1.505 < c.z < 1.545 and f.normal.y > 0.8 and f.calc_area() > 1e-4:
                    groups[f.index] = "badge"
        seams = between(faces, lambda f: groups[f.index])
        smart = []
        if name == "HQ_Motley":                                  # four panels: centre front and back, the sides
            def panel(f):
                c = f.calc_center_median()
                return (c.x > 0, c.y > -0.012)
            seams |= between(faces, panel)
        elif name == "HQ_Glove":                                  # a front and a back half: the seams run along the arm's upper and under sides
            pts = [J(b) for b in ("Shoulder_R", "Elbow_R", "Wrist_R", "MiddleFinger1_R")]

            def half(f):
                c = f.calc_center_median()
                k = max(i for i in range(len(pts) - 1) if i == 0 or c.x <= pts[i].x)        # the arm runs toward -x
                a, b = pts[k], pts[k + 1]
                w = (c.x - a.x) / (b.x - a.x) if abs(b.x - a.x) > 1e-9 else 0.0
                return (c.y > a.y + (b.y - a.y) * w, c.x < pts[2].x - 0.012)        # and the hand apart from the arm, past the wrist
            seams |= between(faces, half)
        elif name == "HQ_Stocking":                               # a front and a back half a leg: the seams run down the leg's sides
            def half(f):
                c = f.calc_center_median()
                return (c.x > 0, c.y > -0.040)
            seams |= between(faces, half)
        elif name == "HQ_BootUpper":                              # an inner and an outer half a boot, the rim's facing apart
            def half(f):
                c = f.calc_center_median()
                return (c.x > 0, abs(c.x) > 0.0951, t(f) == 91 and f.normal.z < -0.5)
            seams |= between(faces, half)
        elif name == "HQ_Band":
            seams |= sharp_seams(faces)
        else:
            seams |= sharp_seams(faces)
            if name in ("HQ_Piping", "HQ_Straps"):
                def cell(f):
                    c = f.calc_center_median()
                    return (int(c.z // CELL), c.x > 0, c.y > -0.012)
                seams |= between(faces, cell)
        rest = [f for f in faces if f not in set(smart)]
        cuts, odd = ul.cut_each(rest, seams, co)
        seams |= cuts
        for comp in odd:
            smart += list(comp)
        return groups, seams, smart, dict(still_not_discs=len(odd))
    return fn


# ------------------------------------------------------------------------------------------------ the maker's badge (--badge)
# The badge (shared/badge/README.md) is a label on the back brief, under its top edge on her right, beside the centre
# seam (the user, 2026-12-01: "That all sounds fine"). Its lettering needs about 10 texels a mm and the cloth has 5.3:
# --badge moves the shell's faces under the label into free room at 10 a mm, scaled and moved only (no turn). Every
# other UV stays (uvlib.uv_hash). A full layout puts the patch back in the panel: run --badge after it. The move and
# the faces go into the report ("badge"), which the texture script reads.
BADGE = dict(x=(-0.074, -0.017), z=(1.1765, 1.2000), margin=0.016, texels_per_mm=10.0)   # workbench -X is her right [mine]

if "--badge" in ARGS:
    shell = bpy.data.objects["HQ_Motley"]
    me, uvs = shell.data, shell.data.uv_layers.active.data
    tags = me.attributes["HQ_Region"].data
    m_ = BADGE["margin"]
    faces = []
    for pl in me.polygons:
        c = shell.matrix_world @ pl.center
        if (tags[pl.index].value in (1, 2) and c.y < 0.0 and BADGE["x"][0] - m_ < c.x < BADGE["x"][1] + m_
                and BADGE["z"][0] - m_ < c.z < BADGE["z"][1] + m_):
            faces.append(pl.index)
    assert faces, "no shell faces under the badge"
    loops = [l for f in faces for l in me.polygons[f].loop_indices]
    at = {}
    for l in loops:
        at.setdefault(me.loops[l].vertex_index, uvs[l].uv.copy())
    assert all((uvs[l].uv - at[me.loops[l].vertex_index]).length < 1e-6 for l in loops), "the patch isn't one piece of the panel's island"
    a3 = sum(me.polygons[f].area for f in faces)

    def uv_area(f):
        li = list(me.polygons[f].loop_indices)
        return abs(sum(uvs[a_].uv.cross(uvs[b_].uv) for a_, b_ in zip(li, li[1:] + li[:1]))) / 2
    own = math.sqrt(sum(uv_area(f) for f in faces) / a3) * SIZE / 1000        # the cloth's texels a mm there
    assert own < 7, f"the patch is already at {own:.1f} texels a mm: moved before? Run a full layout first"
    k = BADGE["texels_per_mm"] / own
    lo = Vector([min(w[j] for w in at.values()) for j in (0, 1)])
    hi = Vector([max(w[j] for w in at.values()) for j in (0, 1)])
    c = (lo + hi) / 2
    size = (hi - lo) * k * SIZE
    before = ul.uv_hash(objs, {"HQ_Motley": faces})
    corner = ul.free_room(objs, size.x, size.y, SIZE, {("HQ_Motley", f) for f in faces})
    assert corner is not None, f"no free room for a {size.x:.0f} x {size.y:.0f} px patch"
    to = (Vector(corner) + size / 2) / SIZE
    for l in loops:
        uvs[l].uv = (uvs[l].uv - c) * k + to
    after = ul.uv_hash(objs, {"HQ_Motley": faces})
    moved = dict(piece="HQ_Motley", faces=faces, scale=round(k, 5), cloth_texels_per_mm=round(own, 3),
                 from_centre_px=[round(c.x * SIZE, 3), round(c.y * SIZE, 3)], to_centre_px=[round(to.x * SIZE, 3), round(to.y * SIZE, 3)],
                 size_px=[round(size.x, 1), round(size.y, 1)], x=list(BADGE["x"]), z=list(BADGE["z"]), rest_unchanged=before == after)
    print("OUT badge", json.dumps({k_: v for k_, v in moved.items() if k_ != "faces"}), len(faces), "faces")
    assert before == after, "a UV outside the patch changed"
    DENSITY["badge"] = round(BADGE["texels_per_mm"] / own, 3)
    face_group = {}
    for o in objs:
        t_ = o.data.attributes.get("HQ_Region")
        face_group[o.name] = {i: group_of(o.name, t_.data[i].value if t_ else 0) for i in range(len(o.data.polygons))}
    for f in faces:
        face_group["HQ_Motley"][f] = "badge"
    report, layout = ul.uv_report(objs, {o.name: (0, 0) for o in objs}, face_group, SIZE, MARGIN, DENSITY, {})
    rf = ROOT / f"projects/harlequin/review/stage5-uv-{ITEM}.json"
    old = json.loads(rf.read_text(encoding="utf-8"))
    report["pieces"], report["badge"] = old["pieces"], moved
    gate = {k_: report.get(k_) for k_ in ("fill_percent", "left_overlap_cells", "zero_area_faces", "flipped_faces_left",
                                          "flipped_triangles_left", "flipped_right", "loops_outside_0_1")}
    print("OUT badge gate", json.dumps(gate, default=str), json.dumps({g: v["texels_per_m"] for g, v in report["groups"].items()}))
    if SAVE:
        rf.write_text(json.dumps(report, indent=1, default=str) + "\n", encoding="utf-8")
        (ROOT / f"reference/game/workbench/build-harlequin-uv-{ITEM}-layout.json").write_text(json.dumps(layout, default=str), encoding="utf-8")
        bpy.ops.wm.save_mainfile()
        print("OUT saved", bpy.data.filepath)
    sys.exit(0)

laid = {o.name: list(range(len(o.data.polygons))) for o in objs}
for o in bpy.context.scene.objects:
    o.select_set(False)
face_group, info = ul.lay_out(objs, laid, {o.name: layout_for(o.name) for o in objs}, "HQ_Region", DENSITY)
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


# The badge's patch (--badge, run after this) needs free room at 10 texels a mm: about 1030 x 825 px on 4096. Through
# 1.0.0.15 the pack happened to leave it; with the straps' undersides and looped ends (garment review, 2026-12-06) it
# filled the atlas. A placeholder island the patch's size, at the main cloth's scale, is packed with the rest and then
# removed, so the room is kept [the patch's size measured on 1.0.0.15; 5% over, mine]
room = None
if ITEM == "motley":
    import bmesh
    sh = bpy.data.objects["HQ_Motley"]
    uv_ = sh.data.uv_layers.active.data
    tg_ = sh.data.attributes["HQ_Region"].data
    a3_ = auv_ = 0.0
    for pl in sh.data.polygons:
        if face_group["HQ_Motley"].get(pl.index) == "main":
            li = list(pl.loop_indices)
            auv_ += abs(sum(uv_[a_].uv.cross(uv_[b_].uv) for a_, b_ in zip(li, li[1:] + li[:1]))) / 2
            a3_ += pl.area
    per_m = math.sqrt(auv_ / a3_)                               # UV units a metre of main cloth, before the pack
    own_mm = 5.5                                                # the main cloth's texels a mm after the pack [measured: 5.5-5.6]
    # the patch is 1030 px at 10 a mm = 103 mm of badge texels, which is 103 * 10 / 5.5 mm of main cloth
    w_ = h_ = 1030 * 1.05 / own_mm * 1e-3 * per_m              # square: the pack may turn it, and the patch is never turned
    me_ = bpy.data.meshes.new("HQ_BadgeRoom")
    me_.from_pydata([(0, 0, 0), (0.1, 0, 0), (0.1, 0, 0.1), (0, 0, 0.1)], [], [(0, 1, 2, 3)])
    me_.uv_layers.new()
    for l_, (u_, v_) in zip(me_.loops, [(0, 0), (w_, 0), (w_, h_), (0, h_)]):
        me_.uv_layers.active.data[l_.index].uv = (u_ + 2.0, v_)
    room = bpy.data.objects.new("HQ_BadgeRoom", me_)
    bpy.context.scene.collection.objects.link(room)
pack_all(objs + ([room] if room else []), SIZE, MARGIN)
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
out = ROOT / "projects/harlequin/review"
out.mkdir(parents=True, exist_ok=True)
(out / f"stage5-uv-{ITEM}.json").write_text(json.dumps(report, indent=1, default=str) + "\n", encoding="utf-8")
(ROOT / f"reference/game/workbench/build-harlequin-uv-{ITEM}-layout.json").write_text(json.dumps(layout, default=str), encoding="utf-8")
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
