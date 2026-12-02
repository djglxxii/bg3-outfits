"""Dragon Officer stage 5: the texture layout of one item, each piece cut where the real thing is sewn.

A fork of tools/uv_mosh_pit.py (one atlas an item, every face laid out on its own, nothing mirrored: the chest's dragon
is on one side only). Seams, per piece:
- the dress: front from back down the sides and over the shoulders; each sleeve a tube opened along its length; the
  edge cord as strips, cut across every 40 stations so no strip sets the atlas's scale;
- the belt and the hip strap: their faces from their walls, cut across every 40 stations;
- a boot's upper: the shaft from the foot at 16 cm, the foot's front from its back at the sides, the shaft up its back;
- everything else (plates, buckle, rings, studs, cuff, sole, eyelets, laces): along its sharp edges, then whatever is
  still not a flat disc is opened.
The reshaped leg (DO_Leg_Skin) keeps the body's own UVs and is left out.
Groups set how many texels a face gets against the visible cloth [all mine]: main 1.0, trim 0.8 (the cord, the laces),
metal 0.6, inner 0.4 (walls, the sole's underside).

  blender.cmd --background reference/game/workbench/dragon-officer.blend --python-exit-code 1
      --python tools/uv_dragon_officer.py -- --item=tunic|boots [--size=4096] [--save]
"""
import json
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import uvlib as ul  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opt = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
ITEM, SIZE, SAVE = opt.get("item", "tunic"), int(opt.get("size", "4096")), "--save" in ARGS
MARGIN = 8
T0 = time.time()
COLL = dict(tunic="DO_Tunic", boots="DO_BootsItem")[ITEM]
objs = [o for o in bpy.data.collections[COLL].objects if o.type == "MESH" and o.name not in ("DO_Leg_Skin", "DO_Thigh_Skin")]
DENSITY = dict(main=1.0, trim=0.8, metal=0.6, inner=0.4)
SHARP = math.radians(55.0)
# Long straps, cut across about every 24 cm: faces per length. A strap's faces are stored station by station along it
# (4 across its face and its 2 side walls), 4 mm a station for the wraps and 5 mm for the belt. Uncut, the two wound
# strips (1.3 and 1.2 m) lay corner to corner and left most of the wraps' atlas empty.
LONG = {"DO_Belt": 160, "DO_HipStrap": 160}          # 4 faces a station, cut every 40 stations

# which group a face is in: by piece, then by its region tag
PIECE = {"DO_Buckle": "metal", "DO_Rings": "metal", "DO_Studs": "metal", "DO_VialL": "metal", "DO_VialR": "metal", "DO_RingKeepers": "trim", "DO_BootEyelets": "metal", "DO_BootLaces": "trim"}
TRIM_TAGS = {4}                                      # the dress's edge cord
INNER_TAGS = {92, 94, 95, 97}                        # a boot's facing, footbed, outsole, top-lift


def group_of(name, t):
    if name == "DO_Dress" and t in TRIM_TAGS:
        return "trim"
    if t in INNER_TAGS:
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
        seams = between(faces, lambda f: (groups[f.index], t(f)))
        smart = []
        if name == "DO_Dress":
            def part(f):
                if groups[f.index] == "trim":
                    return ("cord", f.index // 320)              # 8 faces a station
                c = f.calc_center_median()
                if t(f) == 2:
                    return ("sleeve", c.x > 0)
                side = "front" if c.y > SIDE_Y else "back"
                if c.z > COLLAR_Z and abs(c.x) < 0.10:
                    return ("collar", side)                      # the stand collar is its own band, sewn on at the neck
                xp = float(np.interp(c.z, [p[0] for p in PRINCESS], [p[1] for p in PRINCESS]))
                return (side, "centre" if abs(c.x) < xp else c.x > 0)   # the princess seams: where the real dress is sewn
            seams |= between(faces, part)
        elif name == "DO_Rings":
            # a ring is a torus: cut into its face and its back, each in four arcs, so every piece lies flat
            def part(f):
                c = f.calc_center_median()
                sgn = 1 if c.x > 0 else -1
                ring = [g for g in faces if (g.calc_center_median().x > 0) == (c.x > 0)]
                return None
            cen = {}
            for sgn in (1, -1):
                pts = [f.calc_center_median() for f in faces if f.calc_center_median().x * sgn > 0]
                if pts:                                          # one ring since 1.0.0.9
                    cen[sgn] = sum(pts, Vector()) / len(pts)

            def part(f):                                         # noqa: F811
                c = f.calc_center_median()
                sgn = 1 if c.x > 0 else -1
                o = c - cen[sgn]
                return (sgn, f.normal.y > 0, int((math.atan2(o.z, o.x) + math.pi) / (math.pi / 2)) % 4)
            seams |= between(faces, part)
        elif name == "DO_BootUpper":
            def part(f):
                if groups[f.index] != "main":
                    return None
                c = f.calc_center_median()
                if c.z > 0.16:
                    return ("shaft", c.x > 0)
                return ("vamp" if c.y > -0.02 else "counter", c.x > 0)
            seams |= between(faces, part)
        else:
            seams |= sharp_seams(faces)
            if name in LONG:                                     # a strap over a metre long sets the whole atlas's scale:
                # the belt's cuts are moved half a length on, so its back's middle (the badge) lies inside one length
                seams |= between(faces, lambda f: (f.index + (80 if name == "DO_Belt" else 0)) // LONG[name])   # cut it across into lengths that pack
        rest = [f for f in faces if f not in set(smart)]
        cuts, odd = ul.cut_each(rest, seams, co)
        seams |= cuts
        for comp in odd:
            smart += list(comp)
        return groups, seams, smart, dict(still_not_discs=len(odd))
    return fn


# the princess seam's distance from the centre by height: through the slit at the hem, in at the waist, over the bust's
# point and out to the armhole; above it the panel is one yoke [mine, from the painted front and the slits' columns]
PRINCESS = ((0.81, 0.094), (0.85, 0.092), (1.09, 0.075), (1.20, 0.070), (1.33, 0.090), (1.42, 0.135), (1.44, 0.30))
COLLAR_Z = 1.505        # the neck seam [Larian's doublet: its ruff began at 1.511]
SIDE_Y = 0.0            # the side seam's plane: the body's middle, front to back [body]

for o in objs:                                                   # the leather pieces carry no tags: lay_out needs the layer
    if "DO_Region" not in o.data.attributes:
        o.data.attributes.new("DO_Region", "INT", "FACE")
laid = {o.name: list(range(len(o.data.polygons))) for o in objs}
for o in bpy.context.scene.objects:
    o.select_set(False)
face_group, info = ul.lay_out(objs, laid, {o.name: layout_for(o.name) for o in objs}, "DO_Region", DENSITY)
# The dress is an imported mesh whose UV loops are not selected; the pack then left its islands where they lay (2.25 M
# overlapping cells). With selection synced the pack takes the selected faces.
bpy.context.scene.tool_settings.use_uv_select_sync = True
ul.pack_item(objs, laid, SIZE, MARGIN)
unflipped = {}
for o in objs:                                                   # a quad or a clipped cell that is concave in UV exports a
    moved, left_ = ul.unflip(o, (0, 0), both_diagonals=True)     # flipped triangle: move its reflex corner (uvlib.unflip)
    if moved or left_:
        unflipped[o.name] = (moved, left_)
print("OUT unflipped (corners moved, triangles still flipped)", unflipped)
# ---- the maker's badge (shared/badge/README.md): pressed into the belt's back, beside the centre, on her right, as on the
# Mosh Pit belt (tools/uv_mosh_pit.py --badge; passed in game there), but at the back's middle, where the belt has no
# loop and its studs are left out (beside the middle two studs sat on the lettering). Its lettering needs about 10 texels a mm and the belt
# has 2.5: the belt's outer faces there move into free room at 10 a mm, scaled and moved only. The move goes into the
# report ("badge"), which the texture script reads.
BADGE = dict(centre_x=0.0, width=64.0, texels_per_mm=float(opt.get("badge-texels", 8.0)))   # 10 and 9 found no free room in the atlas   # workbench -X is her right; mm along the belt [Mosh Pit's place; 64 mm holds the 57 mm badge]
moved_badge = None
if ITEM == "tunic":
    belt = bpy.data.objects["DO_Belt"]
    me, uvs = belt.data, belt.data.uv_layers.active.data
    wc = lambda f: belt.matrix_world @ me.polygons[f].center     # noqa: E731
    # 4 faces a station round the belt; the third is its outer face (tools/create_dragon_officer_leather.py, band)
    faces = sorted(f for f in range(2, len(me.polygons), 4) if wc(f).y < 0 and abs(wc(f).x - BADGE["centre_x"]) < BADGE["width"] / 2000)
    assert faces and len({(f + 80) // LONG["DO_Belt"] for f in faces}) == 1, (len(faces), "not within one length of the belt")
    loops = [l for f in faces for l in me.polygons[f].loop_indices]
    at = {}
    for l in loops:
        at.setdefault(me.loops[l].vertex_index, uvs[l].uv.copy())
    assert all((uvs[l].uv - at[me.loops[l].vertex_index]).length < 1e-6 for l in loops), "the patch isn't one piece of the belt's island"
    a3 = sum(me.polygons[f].area for f in faces)
    auv = sum(abs(sum(uvs[a].uv.cross(uvs[b].uv) for a, b in zip(me.polygons[f].loop_indices, list(me.polygons[f].loop_indices)[1:] + [me.polygons[f].loop_indices[0]]))) / 2
              for f in faces)
    own = math.sqrt(auv / a3) * SIZE / 1000                      # the belt's texels a mm there
    k = BADGE["texels_per_mm"] / own
    lo = Vector([min(w[j] for w in at.values()) for j in (0, 1)])
    hi = Vector([max(w[j] for w in at.values()) for j in (0, 1)])
    c = (lo + hi) / 2
    size = (hi - lo) * k * SIZE
    before = ul.uv_hash(objs, {"DO_Belt": faces})
    corner = ul.free_room(objs, size.x, size.y, SIZE, {("DO_Belt", f) for f in faces})
    assert corner is not None, f"no free room for a {size.x:.0f} x {size.y:.0f} px patch"
    to = (Vector(corner) + size / 2) / SIZE
    for l in loops:
        uvs[l].uv = (uvs[l].uv - c) * k + to
    assert before == ul.uv_hash(objs, {"DO_Belt": faces}), "a UV outside the patch changed"
    xs = [wc(f).x * 1000 for f in faces]
    moved_badge = dict(piece="DO_Belt", faces=faces, scale=round(k, 5), belt_texels_per_mm=round(own, 3),
                       to_centre_px=[round(to.x * SIZE, 3), round(to.y * SIZE, 3)], size_px=[round(size.x, 1), round(size.y, 1)],
                       centres_x_mm=[round(min(xs), 1), round(max(xs), 1)])
    print("OUT badge", json.dumps(moved_badge))
    DENSITY["badge"] = round(BADGE["texels_per_mm"] / own, 3)
    for f in faces:
        face_group["DO_Belt"][f] = "badge"
report, layout = ul.uv_report(objs, {o.name: (0, 0) for o in objs}, face_group, SIZE, MARGIN, DENSITY, info)   # (0, 0): every face unique
out = ROOT / "projects/dragon-officer/review"
out.mkdir(parents=True, exist_ok=True)
if moved_badge:
    report["badge"] = moved_badge
(out / f"stage5-uv-{ITEM}.json").write_text(json.dumps(report, indent=1, default=str) + "\n", encoding="utf-8")
(ROOT / f"reference/game/workbench/build-dragon-officer-uv-{ITEM}-layout.json").write_text(json.dumps(layout, default=str), encoding="utf-8")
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
