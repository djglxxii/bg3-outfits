"""Hello Owlie stage 5: the texture layout of one item, each piece cut where the real thing is sewn (after
tools/uv_mosh_pit.py; references/uv-layout.md). One item is one atlas; every face is laid out on its own.
Seams, per piece:
- the shorts: between their four sewing panels (HO_Panel) and round their turned edges;
- the crop top: front from back, and round its turned edge;
- the jacket made in Marvelous Designer: along MD's own seams (each pattern piece as cut), outside, lining and rim
  apart; the generated jacket before it: outside, lining, cut edges and collar apart; the outside and the lining each as two sleeves (opened
  along the underarm), two fronts and a back;
- a boot's upper: the shaft from the foot at 12.5 cm, the foot's front from its back, the shaft up its back;
- round wire, cord, teeth, eyelets and pom-poms: projected, not unfolded (every edge of a six-sided wire is sharp);
- everything else: along its sharp edges, then whatever is still not a flat disc is opened along its back.

  blender.cmd --background reference/game/workbench/hello-owlie.blend --python-exit-code 1
      --python tools/uv_hello_owlie.py -- --item=top|jacket|boots [--size=4096] [--save]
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
COLL = dict(top="HO_Top", jacket="HO_Jacket", boots="HO_Boots")[ITEM]
objs = list(bpy.data.collections[COLL].objects)
rig = bpy.data.objects["Armature"]
J = lambda n: rig.matrix_world @ rig.data.bones[n].head_local
DENSITY = dict(main=1.0, art=1.5, trim=0.8, metal=0.6, threads=0.7, inner=0.4, inside=0.2)
# inside: the crop top's inside (tag 45, since the garment review of 2026-12-06), plain knit seen only past its edges;
# at the inner group's 0.4 it took 1582 cm2 of page and the outside fell 7% in density
SHARP = math.radians(55.0)
# Long straps, cut across about every 24 cm: faces per length. A strap's faces are stored station by station along it
# (4 across its face and its 2 side walls), 4 mm a station for the wraps and 5 mm for the belt. Uncut, the two wound
# strips (1.3 and 1.2 m) lay corner to corner and left most of the wraps' atlas empty.
LONG = {"HO_Belt": 288, "HO_Garters": 360}
SMART = {"HO_GarterMetal", "HO_BootCord", "HO_Eyelets", "HO_Zip", "HO_PomPoms"}    # projected whole

# which group a face is in: by piece, then by its region tag
PIECE = {"HO_Buckle": "metal", "HO_Eyelets": "metal", "HO_GarterMetal": "metal", "HO_Zip": "metal",
         "HO_Fringe": "threads", "HO_RipThreads": "threads",
         "HO_Yoke": "trim", "HO_PocketEdges": "trim", "HO_CoinPocket": "trim", "HO_Fly": "trim", "HO_Loops": "trim", "HO_BootCord": "trim"}
INNER_TAGS = {4, 5, 23, 81, 82, 97, 101, 102, 106}                       # turned edges, insides, the jacket's lining and cut edges
WALL_TAGS = {11, 13, 15, 17, 19, 31, 51, 36}                     # side walls of raised pieces, a patch's rim, an eyelet's hole
ART_TAGS = {50}


def group_of(name, t):
    if t in ART_TAGS:
        return "art"
    if name == "HO_CropTop" and t == 45:
        return "inside"
    if t in INNER_TAGS or t in WALL_TAGS or (name == "HO_CropTop" and t == 41):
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
        if name == "HO_Cutoffs":
            pan = bm.faces.layers.int["HO_Panel"]
            seams |= between(faces, lambda f: f[pan] if groups[f.index] == "main" else -1)
        elif name == "HO_CropTop":
            seams |= between(faces, lambda f: (f.calc_center_median().y > -0.012) if groups[f.index] == "main" else None)
        elif name == "HO_BootUpper":
            def part(f):
                if groups[f.index] != "main":
                    return None
                c = f.calc_center_median()
                side = c.x > 0
                if c.z + H0 > 0.125:
                    return ("shaft", side)
                return ("vamp" if c.y > -0.02 else "counter", side)
            seams |= between(faces, part)
        elif name == "HO_Jacket" and bm.faces.layers.int.get("HO_MDPiece") is not None:
            # the Marvelous Designer jacket (tools/create_hello_owlie_jacket_md.py, 2026-11-30): cut where it was sewn,
            # MD's seams (marked on the mesh: between pieces, and each sleeve and cuff along its own underarm), so each
            # pattern piece opens as it was cut; the outside, the lining and the rim apart by tag; the rim as before
            seams |= {e for f in faces for e in f.edges if e.seam}
            seams |= between(faces, lambda f: ((round(f.calc_center_median().x / 0.08), round(f.calc_center_median().z / 0.08),
                                                f.calc_center_median().y > -0.012) if t(f) == 102 else None))
        elif name == "HO_Jacket" and bpy.data.objects[name].get("base"):
            # the jacket built on Larian's coat (tools/create_hello_owlie_jacket_base.py, 2026-11-30): outside (100) and
            # lining (101) cut along Larian's own UV seams (marked on the mesh: its islands flatten; cut by place, most
            # of the jacket folded in the unwrap); the hem band (103) in lengths of about 9 cm round the body, the
            # cuffs (107) each on its own; whatever is still a tube (a cuff, the band's section) is opened by cut_each
            def part(f):
                c = f.calc_center_median()
                if t(f) == 107:
                    return ("cuff", c.x > 0)
                if t(f) == 103:
                    return ("band", round(math.atan2(c.x, -(c.y + 0.012)) * 0.165 / 0.09))
                return None
            seams |= between(faces, lambda f: (t(f), part(f)))
            seams |= {e for f in faces for e in f.edges if e.seam}
        elif name == "HO_Jacket":
            arms = {s_: (J("Shoulder" + s_), (J("Elbow" + s_) - J("Shoulder" + s_)).normalized()) for s_ in ("_L", "_R")}

            def part(f):
                c = f.calc_center_median()
                s_ = "_L" if c.x > 0 else "_R"
                sh, ax_ = arms[s_]
                along_ = (c - sh).dot(ax_)
                if along_ > 0.035 and (c - (sh + ax_ * along_)).length < 0.095:      # down the arm AND near its axis (the
                    return ("sleeve", s_)                                            # body under the arm is down the arm too)
                if c.y > -0.012:
                    return ("front", s_)
                return ("back",)
            seams |= between(faces, lambda f: (t(f), part(f)))
            # the collar and its lining: left from right at the middle of the back, and each third of its length apart
            # (whole, its narrow tips folded two triangles in the layout)
            seams |= between(faces, lambda f: (round(f.calc_center_median().x / 0.07 + (0.5 if t(f) == 106 else 0.0)) if t(f) in (103, 106) else None))
            # the cut edges run right round the hem, the cuffs, the fronts and the collar as closed rings: cut across
            # every 8 cm of height and width, so each length is a strip that flattens
            seams |= between(faces, lambda f: ((round(f.calc_center_median().x / 0.08), round(f.calc_center_median().z / 0.08),
                                                f.calc_center_median().y > -0.012) if t(f) == 102 else None))
        elif name in SMART:
            smart = list(faces)
        else:
            seams |= sharp_seams(faces)
            if name in LONG:
                seams |= between(faces, lambda f: f.index // LONG[name])
        rest = [f for f in faces if f not in set(smart)]
        # An edge shared by three faces or more (the collar's tip, where its outside, its lining and the cut edge's strip
        # all meet in one edge) is a seam too, and so is any edge between two tags there: `between` only looks at edges
        # with exactly two faces, and missing these left the collar's tips unflattened (and projected over each other).
        fs_ = set(rest)
        for e_ in {e_ for f in rest for e_ in f.edges}:
            lf_ = [g for g in e_.link_faces if g in fs_]
            if len(lf_) > 2 or len({(groups[g.index], t(g)) for g in lf_}) > 1:
                seams.add(e_)
        cuts, odd = ul.cut_each(rest, seams, co)
        seams |= cuts
        for comp in odd:
            smart += list(comp)
            if "--debug-odd" in ARGS:
                import collections
                cs = [f.calc_center_median() for f in comp]
                print("OUT odd", name, len(comp), dict(collections.Counter(t(f) for f in comp)),
                      [round(min(c[i] for c in cs), 3) for i in range(3)], [round(max(c[i] for c in cs), 3) for i in range(3)])
        return groups, seams, smart, dict(still_not_discs=len(odd), straight=[22, 44])    # thread cards: laid as straight strips
    return fn


# ------------------------------------------------------------------------------------------------ the maker's badge (--badge)
# The badge (shared/badge/README.md) is pressed into the belt's back, as on the Mosh Pit belt (standing rule: every outfit
# with room for it; discreet). A belt loop covers the back middle (18 mm wide), so the badge sits
# beside it, on her right [mine], clear of that loop and the next (11 cm out) by 2 cm. Its lettering needs about 10 texels
# a mm and the belt has 3.8: --badge moves the belt's outer faces there into free room at 10 a mm, scaled and moved only
# (no turn). Every other UV stays (uvlib.uv_hash). A full layout puts the patch back in the belt: run --badge after it.
# The move and the faces go into the report ("badge"), which the texture script reads.
BADGE = dict(centre_x=-0.055, width=72.0, texels_per_mm=float(opt.get("badge-tpm", 6.0)))    # workbench -X is her right; mm along the belt [mine]

def badge_faces():
    belt = bpy.data.objects["HO_Belt"]
    me = belt.data
    tags = me.attributes["HO_Region"].data
    station = {}                                                 # 6 faces a station along the belt: 4 across its face (tag 30), 2 walls
    for p in me.polygons:
        if tags[p.index].value == 30 and (belt.matrix_world @ p.center).y < 0:
            station.setdefault(p.index // 6, []).append(p.index)
    mean_x = lambda fs: sum((belt.matrix_world @ me.polygons[f].center).x for f in fs) / len(fs)
    return sorted(f for fs in station.values() if abs(mean_x(fs) - BADGE["centre_x"]) < BADGE["width"] / 2000 for f in fs)


if "--badge" in ARGS:
    assert ITEM == "top"
    belt = bpy.data.objects["HO_Belt"]
    me, uvs = belt.data, belt.data.uv_layers.active.data
    faces = badge_faces()
    assert len(faces) % 4 == 0 and len({f // LONG["HO_Belt"] for f in faces}) == 1, (len(faces), "not whole stations of one length")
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
    before = ul.uv_hash(objs, {"HO_Belt": faces})
    corner = ul.free_room(objs, size.x, size.y, SIZE, {("HO_Belt", f) for f in faces})
    assert corner is not None, f"no free room for a {size.x:.0f} x {size.y:.0f} px patch"
    to = (Vector(corner) + size / 2) / SIZE
    for l in loops:
        uvs[l].uv = (uvs[l].uv - c) * k + to
    after = ul.uv_hash(objs, {"HO_Belt": faces})
    xs = [(belt.matrix_world @ me.polygons[f].center).x * 1000 for f in faces]
    moved = dict(piece="HO_Belt", faces=faces, scale=round(k, 5), belt_texels_per_mm=round(own, 3),
                 from_centre_px=[round(c.x * SIZE, 3), round(c.y * SIZE, 3)], to_centre_px=[round(to.x * SIZE, 3), round(to.y * SIZE, 3)],
                 size_px=[round(size.x, 1), round(size.y, 1)], centres_x_mm=[round(min(xs), 1), round(max(xs), 1)],
                 rest_unchanged=before == after)
    print("OUT badge", json.dumps(moved))
    assert before == after, "a UV outside the patch changed"
    DENSITY["badge"] = round(BADGE["texels_per_mm"] / own, 3)
    face_group = {}
    for o in objs:
        t_ = o.data.attributes.get("HO_Region")
        face_group[o.name] = {i: group_of(o.name, t_.data[i].value if t_ else 0) for i in range(len(o.data.polygons))}
    for f in faces:
        face_group["HO_Belt"][f] = "badge"
    report, layout = ul.uv_report(objs, {o.name: (0, 0) for o in objs}, face_group, SIZE, MARGIN, DENSITY, {})
    rf = ROOT / f"projects/hello-owlie/review/stage5-uv-{ITEM}.json"
    old = json.loads(rf.read_text(encoding="utf-8"))
    report["pieces"], report["badge"] = old["pieces"], moved
    gate = {k_: report.get(k_) for k_ in ("fill_percent", "left_overlap_cells", "zero_area_faces", "flipped_faces_left",
                                          "flipped_triangles_left", "flipped_right", "loops_outside_0_1")}
    print("OUT badge gate", json.dumps(gate, default=str), json.dumps({g: v["texels_per_m"] for g, v in report["groups"].items()}))
    if SAVE:
        rf.write_text(json.dumps(report, indent=1, default=str) + "\n", encoding="utf-8")
        (ROOT / f"reference/game/workbench/build-hello-owlie-uv-{ITEM}-layout.json").write_text(json.dumps(layout, default=str), encoding="utf-8")
        bpy.ops.wm.save_mainfile()
        print("OUT saved", bpy.data.filepath)
    sys.exit(0)

laid = {o.name: list(range(len(o.data.polygons))) for o in objs}
for o in bpy.context.scene.objects:
    o.select_set(False)
face_group, info = ul.lay_out(objs, laid, {o.name: layout_for(o.name) for o in objs}, "HO_Region", DENSITY)
# Room for the badge (top item): since the crop top got its inside (2026-12-06) the pack left no free block for it at
# any readable size (6, 5.5, 5 texels a mm). A placeholder island the badge's size at the full map's scale goes into the
# pack and is deleted after it, so --badge finds its block free.
dummy = None
if ITEM == "top":
    belt = bpy.data.objects["HO_Belt"]
    bf = badge_faces()
    buv = belt.data.uv_layers.active.data
    pts = [buv[l].uv.copy() for f in bf for l in belt.data.polygons[f].loop_indices]
    a3 = sum(belt.data.polygons[f].area for f in bf)
    auv = 0.0
    for f in bf:
        li = list(belt.data.polygons[f].loop_indices)
        auv += abs(sum(buv[a_].uv.cross(buv[b_].uv) for a_, b_ in zip(li, li[1:] + li[:1]))) / 2
    lo = Vector([min(q[j] for q in pts) for j in (0, 1)])
    hi = Vector([max(q[j] for q in pts) for j in (0, 1)])
    # the belt is in the main group, at the main density: the badge wants BADGE texels a mm against the main's ~3.8
    grow = BADGE["texels_per_mm"] / 3.3                           # 3.3: room too for free_room's 24 px margin
    wd, ht = (hi.x - lo.x) * grow, (hi.y - lo.y) * grow
    dm = bpy.data.meshes.new("build_badge_room")
    dm.from_pydata([(0, 0, 0), (0.01, 0, 0), (0.01, 0.01, 0), (0, 0.01, 0)], [], [(0, 1, 2, 3)])
    uvl_ = dm.uv_layers.new(name=belt.data.uv_layers.active.name)
    for l, (u, v) in zip(range(4), ((0, 0), (wd, 0), (wd, ht), (0, ht))):
        uvl_.data[l].uv = (u, v)
    dummy = bpy.data.objects.new("build_badge_room", dm)
    bpy.context.scene.collection.objects.link(dummy)
    laid[dummy.name] = [0]
ul.pack_item(objs + ([dummy] if dummy else []), laid, SIZE, MARGIN)
if dummy:
    print("OUT badge_room_px", [round(c * SIZE) for c in (wd, ht)])
    laid.pop(dummy.name)
    bpy.data.objects.remove(dummy)
    bpy.data.meshes.remove(dm)
unflipped = {}
for o in objs:                                                   # a quad or a clipped cell that is concave in UV exports a
    moved, left_ = ul.unflip(o, (0, 0), both_diagonals=True)     # flipped triangle: move its reflex corner (uvlib.unflip)
    if moved or left_:
        unflipped[o.name] = (moved, left_)
print("OUT unflipped (corners moved, triangles still flipped)", unflipped)
report, layout = ul.uv_report(objs, {o.name: (0, 0) for o in objs}, face_group, SIZE, MARGIN, DENSITY, info)   # (0, 0): every face unique
out = ROOT / "projects/hello-owlie/review"
out.mkdir(parents=True, exist_ok=True)
(out / f"stage5-uv-{ITEM}.json").write_text(json.dumps(report, indent=1, default=str) + "\n", encoding="utf-8")
(ROOT / f"reference/game/workbench/build-hello-owlie-uv-{ITEM}-layout.json").write_text(json.dumps(layout, default=str), encoding="utf-8")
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
