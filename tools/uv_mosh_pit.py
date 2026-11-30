"""Mosh Pit stage 5 (rebuilt 2026-11-29): the texture layout of one item, each piece cut where the real thing is sewn.

One item is one atlas (references/uv-layout.md). Every face is laid out on its own: nothing is mirrored yet, so a mark
drawn on one side never shows on the other [mine; mirrored boots would double their density].
Seams, per piece:
- the shorts: between their four sewing panels (MP_Panel, from the shell's own columns: centre front and back, side
  seams, inseams), and round their turned edges;
- the crop top: front from back along the side and shoulder (the tube's own columns), and round its turned edge;
- a boot's upper: the shaft from the foot at 12.5 cm, the foot's front from its back at the sides, the shaft up its
  back, and round the turned top, the inside and the tongue;
- the glove: the forearm up its inner line; the hand in pieces by angle (to cut properly later);
- everything else: along its sharp edges (a strap's faces from its sides), then whatever is still not a flat disc is
  opened along its back.
Groups set how many texels a face gets against the visible cloth [all mine]: main 1.0, art (the emblems' faces) 1.5,
trim 0.8, metal 0.6, threads 0.7, inner (turned edges, insides, undersides, walls) 0.4.

  blender.cmd --background reference/game/workbench/mosh-pit.blend --python-exit-code 1
      --python tools/uv_mosh_pit.py -- --item=top|wraps|boots [--size=4096] [--save]
  python tools/uv_mosh_pit_draw.py <item>      (the atlas picture, with the system Python)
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
ITEM, SIZE, SAVE = opt.get("item", "top"), int(opt.get("size", "4096")), "--save" in ARGS
MARGIN = 8
T0 = time.time()
H0 = 0.0068
COLL = dict(top="MP_Top", wraps="MP_Wraps", boots="MP_Boots")[ITEM]
objs = list(bpy.data.collections[COLL].objects)
rig = bpy.data.objects["Armature"]
J = lambda n: rig.matrix_world @ rig.data.bones[n].head_local
DENSITY = dict(main=1.0, art=1.5, trim=0.8, metal=0.6, threads=0.7, inner=0.4)
SHARP = math.radians(55.0)
# Long straps, cut across about every 24 cm: faces per length. A strap's faces are stored station by station along it
# (4 across its face and its 2 side walls), 4 mm a station for the wraps and 5 mm for the belt. Uncut, the two wound
# strips (1.3 and 1.2 m) lay corner to corner and left most of the wraps' atlas empty.
LONG = {"MP_ArmWrapDark": 360, "MP_ArmWrapLight": 360, "MP_CrossWrap": 360, "MP_ThighTapes": 360, "MP_Belt": 288}

# which group a face is in: by piece, then by its region tag
PIECE = {"MP_Buckle": "metal", "MP_ArmBuckle": "metal", "MP_BootBuckles": "metal", "MP_Bangles": "metal",
         "MP_TopThreads": "threads", "MP_Fringe": "threads", "MP_RipThreads": "threads",
         "MP_Yoke": "trim", "MP_PocketEdges": "trim", "MP_CoinPocket": "trim", "MP_Fly": "trim", "MP_Loops": "trim"}
INNER_TAGS = {4, 5, 23, 41, 81, 82, 84}                          # turned edges, insides, the tread
WALL_TAGS = {11, 13, 15, 17, 19, 31, 51, 52}                     # side walls of raised pieces, an emblem's rim and back
ART_TAGS = {50}


def group_of(name, t):
    if t in ART_TAGS:
        return "art"
    if t in INNER_TAGS or t in WALL_TAGS:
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
        if name == "MP_Cutoffs":
            pan = bm.faces.layers.int["MP_Panel"]
            seams |= between(faces, lambda f: f[pan] if groups[f.index] == "main" else -1)
        elif name == "MP_CropTop":
            seams |= between(faces, lambda f: (f.calc_center_median().y > -0.012) if groups[f.index] == "main" else None)
        elif name == "MP_BootUpper":
            def part(f):
                if groups[f.index] != "main":
                    return None
                c = f.calc_center_median()
                if c.z + H0 > 0.125:
                    return "shaft"
                return "vamp" if c.y > -0.02 else "counter"
            seams |= between(faces, part)
        elif name == "MP_Glove":
            e_, w_ = J("Elbow_R"), J("Wrist_R")
            ax = (w_ - e_)
            smart = [f for f in faces if (f.calc_center_median() - e_).dot(ax) / ax.dot(ax) > 0.97]
        else:
            seams |= sharp_seams(faces)
            if name in LONG:                                     # a strap over a metre long sets the whole atlas's scale:
                seams |= between(faces, lambda f: f.index // LONG[name])   # cut it across into lengths that pack
        rest = [f for f in faces if f not in set(smart)]
        cuts, odd = ul.cut_each(rest, seams, co)
        seams |= cuts
        for comp in odd:
            smart += list(comp)
        return groups, seams, smart, dict(still_not_discs=len(odd), straight=[22, 44])    # thread cards: laid as straight strips
    return fn


# ------------------------------------------------------------------------------------------------ the maker's badge (--badge)
# The badge (shared/badge/README.md) is pressed into the belt's back (the user, 2026-11-29: "put the maker's badge on the
# belt on the backside. as always, make it discreet"). A belt loop covers the back middle (18 mm wide), so the badge sits
# beside it, on her right [mine], clear of that loop and the next (11 cm out) by 2 cm. Its lettering needs about 10 texels
# a mm and the belt has 3.8: --badge moves the belt's outer faces there into free room at 10 a mm, scaled and moved only
# (no turn). Every other UV stays (uvlib.uv_hash). A full layout puts the patch back in the belt: run --badge after it.
# The move and the faces go into the report ("badge"), which the texture script reads.
BADGE = dict(centre_x=-0.055, width=72.0, texels_per_mm=10.0)    # workbench -X is her right; mm along the belt [mine]

if "--badge" in ARGS:
    assert ITEM == "top"
    belt = bpy.data.objects["MP_Belt"]
    me, uvs = belt.data, belt.data.uv_layers.active.data
    tags = me.attributes["MP_Region"].data
    station = {}                                                 # 6 faces a station along the belt: 4 across its face (tag 30), 2 walls
    for p in me.polygons:
        if tags[p.index].value == 30 and (belt.matrix_world @ p.center).y < 0:
            station.setdefault(p.index // 6, []).append(p.index)
    mean_x = lambda fs: sum((belt.matrix_world @ me.polygons[f].center).x for f in fs) / len(fs)
    faces = sorted(f for fs in station.values() if abs(mean_x(fs) - BADGE["centre_x"]) < BADGE["width"] / 2000 for f in fs)
    assert len(faces) % 4 == 0 and len({f // LONG["MP_Belt"] for f in faces}) == 1, (len(faces), "not whole stations of one length")
    loops = [l for f in faces for l in me.polygons[f].loop_indices]
    at = {}
    for l in loops:
        at.setdefault(me.loops[l].vertex_index, uvs[l].uv.copy())
    assert all((uvs[l].uv - at[me.loops[l].vertex_index]).length < 1e-6 for l in loops), "the patch isn't one piece of the belt's island"
    a3 = sum(me.polygons[f].area for f in faces)
    auv = sum(abs(sum(uvs[a].uv.cross(uvs[b].uv) for a, b in zip(me.polygons[f].loop_indices, list(me.polygons[f].loop_indices)[1:] + [me.polygons[f].loop_indices[0]]))) / 2
              for f in faces)
    own = math.sqrt(auv / a3) * SIZE / 1000                      # the belt's texels a mm there
    assert own < 6, f"the patch is already at {own:.1f} texels a mm: moved before? Run a full layout first"
    k = BADGE["texels_per_mm"] / own
    lo = Vector([min(w[j] for w in at.values()) for j in (0, 1)])
    hi = Vector([max(w[j] for w in at.values()) for j in (0, 1)])
    c = (lo + hi) / 2
    size = (hi - lo) * k * SIZE
    before = ul.uv_hash(objs, {"MP_Belt": faces})
    corner = ul.free_room(objs, size.x, size.y, SIZE, {("MP_Belt", f) for f in faces})
    assert corner is not None, f"no free room for a {size.x:.0f} x {size.y:.0f} px patch"
    to = (Vector(corner) + size / 2) / SIZE
    for l in loops:
        uvs[l].uv = (uvs[l].uv - c) * k + to
    after = ul.uv_hash(objs, {"MP_Belt": faces})
    xs = [(belt.matrix_world @ me.polygons[f].center).x * 1000 for f in faces]
    moved = dict(piece="MP_Belt", faces=faces, scale=round(k, 5), belt_texels_per_mm=round(own, 3),
                 from_centre_px=[round(c.x * SIZE, 3), round(c.y * SIZE, 3)], to_centre_px=[round(to.x * SIZE, 3), round(to.y * SIZE, 3)],
                 size_px=[round(size.x, 1), round(size.y, 1)], centres_x_mm=[round(min(xs), 1), round(max(xs), 1)],
                 rest_unchanged=before == after)
    print("OUT badge", json.dumps(moved))
    assert before == after, "a UV outside the patch changed"
    DENSITY["badge"] = round(BADGE["texels_per_mm"] / own, 3)
    face_group = {}
    for o in objs:
        t_ = o.data.attributes.get("MP_Region")
        face_group[o.name] = {i: group_of(o.name, t_.data[i].value if t_ else 0) for i in range(len(o.data.polygons))}
    for f in faces:
        face_group["MP_Belt"][f] = "badge"
    report, layout = ul.uv_report(objs, {o.name: (0, 0) for o in objs}, face_group, SIZE, MARGIN, DENSITY, {})
    rf = ROOT / f"projects/mosh-pit/review/stage5-uv-{ITEM}.json"
    old = json.loads(rf.read_text(encoding="utf-8"))
    report["pieces"], report["badge"] = old["pieces"], moved
    gate = {k_: report.get(k_) for k_ in ("fill_percent", "left_overlap_cells", "zero_area_faces", "flipped_faces_left",
                                          "flipped_triangles_left", "flipped_right", "loops_outside_0_1")}
    print("OUT badge gate", json.dumps(gate, default=str), json.dumps({g: v["texels_per_m"] for g, v in report["groups"].items()}))
    if SAVE:
        rf.write_text(json.dumps(report, indent=1, default=str) + "\n", encoding="utf-8")
        (ROOT / f"reference/game/workbench/build-mosh-pit-uv-{ITEM}-layout.json").write_text(json.dumps(layout, default=str), encoding="utf-8")
        bpy.ops.wm.save_mainfile()
        print("OUT saved", bpy.data.filepath)
    sys.exit(0)

laid = {o.name: list(range(len(o.data.polygons))) for o in objs}
for o in bpy.context.scene.objects:
    o.select_set(False)
face_group, info = ul.lay_out(objs, laid, {o.name: layout_for(o.name) for o in objs}, "MP_Region", DENSITY)
ul.pack_item(objs, laid, SIZE, MARGIN)
unflipped = {}
for o in objs:                                                   # a quad or a clipped cell that is concave in UV exports a
    moved, left_ = ul.unflip(o, (0, 0), both_diagonals=True)     # flipped triangle: move its reflex corner (uvlib.unflip)
    if moved or left_:
        unflipped[o.name] = (moved, left_)
print("OUT unflipped (corners moved, triangles still flipped)", unflipped)
report, layout = ul.uv_report(objs, {o.name: (0, 0) for o in objs}, face_group, SIZE, MARGIN, DENSITY, info)   # (0, 0): every face unique
out = ROOT / "projects/mosh-pit/review"
out.mkdir(parents=True, exist_ok=True)
(out / f"stage5-uv-{ITEM}.json").write_text(json.dumps(report, indent=1, default=str) + "\n", encoding="utf-8")
(ROOT / f"reference/game/workbench/build-mosh-pit-uv-{ITEM}-layout.json").write_text(json.dumps(layout, default=str), encoding="utf-8")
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
