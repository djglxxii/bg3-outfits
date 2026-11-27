"""Sock Hop Outfit, stage 5: UVs for the dress's one texture set (projects/sock-hop-dress).

  blender.cmd --background reference/game/workbench/sock-hop.blend --python-exit-code 1 --python tools/uv_sock_hop_dress.py
      -- [--save] [--preview=<blend>] [--report=<json>] [--layout=<json>] [--margin=16] [--rotate=ANY|AXIS_ALIGNED]
         [--strips=1] [--collar_strip=0] [--size=4096]
  blender.cmd ... --python tools/uv_sock_hop_dress.py -- --badge [--save] [--preview=<blend>] [--report=<json>] [--layout=<json>]
  python tools/uv_sock_hop_dress.py --draw <layout.json> <out.png>

One 4096 atlas [mine] for every piece of the dress but the thigh skin, which keeps the body's UVs and skin material
(`_Skin`): the top, the collar, the belt with its tip, the buckle, the skirt, the petticoat (the skirt's inside) and the
bloomers. Everything is laid out whole, nothing shares texels: the poodle and its leash sit on her left front, the badge on
the belt's back, the skirt's folds aren't symmetric, and a plain pink top would show a mirror line down the chest
(uv-layout.md, "Lay out a plain, pale garment whole").

Seams, where the dress is sewn or hidden:
- the top: its raglan seams and side seams (the region tags front 70, back 71, sleeve 72), and each sleeve's underarm seam, a
  column of the sleeve's grid from the underarm point through the turned hem's facing (73, one island with the sleeve over
  the fold). The front and back are welded at the middle, so each is one panel.
- the collar, a closed roll: across at the centre back (the ring of vertices at x = 0), then along the side that lies on the
  top (uvlib.disc_cuts, its cost the distance to the top).
- the belt's band, a closed band: across at the front middle, under the buckle, then along its inside face (the cost: the
  distance to the skirt's outside), and laid out straight (uvlib.straighten). The tip's five faces-sets are discs already.
- the skirt and the petticoat: each at the centre back, the grid column at x = 0 (a circle skirt's flat pattern is a ring
  with one cut; this one opens to about 198 degrees).
- the bloomers: the leg's facings cut off along their rim (82), each opened at the inseam, and the shell opened from the
  waist down the centre back and along both inseams (disc_cuts' cost: near x = 0, and the back over the front).
- the buckle: smart projection, as Dorothy's metal.

Relative texel density [mine]: visible cloth 1.0 (top, collar, belt, skirt); the buckle 0.6, black metal, as Dorothy's;
the petticoat and bloomers 0.5, seen only from below or when the skirt swings. The top's and skirt's strips tucked under the
belt keep their panel's density: splitting them off would save under 3 % of the atlas.

The top's panels keep the garment's vertical up the map and the sleeves the arm's direction (uvlib.orient_islands, pinned in
the pack): it is a knit. The skirt (felt or fleece), collar (plush), belt, petticoat and bloomers may turn. Nothing else on
the mesh changes: UV map, seam flags and the face attribute SH_UVGroup (GROUPS order).
"""
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

GROUPS = ["top", "collar", "belt", "buckle", "skirt", "petticoat", "bloomers"]
GROUP_COLOURS = {"top": (222, 96, 120), "collar": (235, 190, 80), "belt": (96, 140, 210), "buckle": (170, 120, 210),
                 "skirt": (110, 180, 130), "petticoat": (190, 190, 196), "bloomers": (230, 140, 70),
                 "badge": (240, 240, 90), "scarf": (60, 60, 70)}     # badge and scarf: their own modes, appended to GROUPS below


def draw(layout_path, out):
    """The atlas: each laid-out face filled with its group's colour, outlined darker (scripts/uvdraw.py)."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".claude/skills/bg3-outfit-blender/scripts"))
    import uvdraw
    uvdraw.draw(layout_path, out, GROUP_COLOURS)


if "--draw" in sys.argv:
    i = sys.argv.index("--draw")
    draw(sys.argv[i + 1], sys.argv[i + 2])
    sys.exit(0)

import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import uvlib as ul  # noqa: E402  (references/uv-layout.md)

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
SIZE, MARGIN_PX = int(OPT.get("size", 4096)), int(OPT.get("margin", 16))   # 16 at 4096, as the Y2K tee [mine]
DENSITY = dict(top=1.0, collar=1.0, belt=1.0, buckle=0.6, skirt=1.0, petticoat=0.5, bloomers=0.5)   # [mine]
STAGE5 = ROOT / "projects/sock-hop-dress/review/stage5-uv.json"      # the layout's gate report; --badge and --scarf add to it
REPORT = Path(OPT.get("report", STAGE5))
ROTATE = OPT.get("rotate", "ANY")
STRIPS = OPT.get("strips", "1") == "1"
STRIP_OF = {"SH_Belt": 75, "SH_Collar": 74} if OPT.get("collar_strip", "0") == "1" else {"SH_Belt": 75}   # the collar straight: +2 % density, its rows off by -11 to +9 %, face density p95 1.21 [measured]
PIECES = ["SH_Top", "SH_Collar", "SH_Belt", "SH_Buckle", "SH_Skirt", "SH_Bloomers"]
SKIN = "SH_Thigh_Skin"                           # the body's UVs and skin material at the build
# SH_Region tags (the create scripts): top front 70, back 71, sleeve 72, sleeve facing 73; collar 74; belt band 75, tip 76;
# buckle frame 77, prong 78; skirt outside 79, petticoat 80; bloomers 81, their edge's turn and facing 82
GROUP_OF = {70: "top", 71: "top", 72: "top", 73: "top", 74: "collar", 75: "belt", 76: "belt", 77: "buckle", 78: "buckle",
            79: "skirt", 80: "petticoat", 81: "bloomers", 82: "bloomers"}
JOINED = {frozenset((72, 73))}                  # a sleeve and its facing: one island over the hem's fold
SMART = {"SH_Buckle"}
METAL_ANGLE = math.radians(45)                  # smart projection, as Dorothy's metal [mine]
PINNED = {"SH_Top"}                             # a knit's grain: kept in the pack

scene = bpy.context.scene
scene.tool_settings.use_uv_select_sync = True
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
SCARF = ["SH_ScarfBand", "SH_ScarfKnot", "SH_ScarfEnds"]      # laid out by --scarf, into the room the layout left
assert {x.name for x in bpy.data.collections["SH_DressItem"].objects} - {"SH_CollarFur"} == set(PIECES) | {SKIN} | set(SCARF), \
    "the piece list and SH_DressItem differ"     # the collar's fur cards lay out their own UVs (create_sock_hop_collar_fur.py)
objs = [bpy.data.objects[n] for n in PIECES]
for o in objs:
    assert o.matrix_world == o.matrix_world.Identity(4), f"{o.name}: the script reads local coordinates as world"
for o in bpy.context.view_layer.objects:
    o.select_set(False)


# ------------------------------------------------------------------------------------------------ the maker's badge (--badge)
# The badge (shared/badge/README.md) is pressed into the belt's back. Its lettering needs about 10 texels a mm, the belt has 2.5:
# --badge moves the faces round the back middle of the belt's outer face into free room at the badge's density, scaled and
# moved only (no turn), so their shape in the map stays the straightened belt's. Every other UV stays as it was packed. A full
# layout leaves the badge in the belt; run --badge after it. The move is recorded in the report ("badge"), so the texture can
# read each patch texel's place on the straight belt.
BADGE = dict(width=69.0, height=40.0)          # mm round the back middle: the badge's 57 x 23.5 and room round it [mine]
GROUPS.append("badge")
GROUP_COLOURS["badge"] = (240, 240, 90)
DENSITY["badge"] = 4.0                          # 4 x the belt's 2,499 texels/m: 10 a mm [README]
GROUPS.append("scarf")                          # after the badge, so the old numbers hold (--scarf)
DENSITY["scarf"] = 1.0                          # visible cloth, as the top and collar [mine]


def badge_faces(o):
    """The belt band's outer faces whose centres lie within BADGE's box round the back middle."""
    me = o.data
    tags = me.attributes["SH_Region"]
    band = [p for p in me.polygons if tags.data[p.index].value == 75]
    cy = sum(me.vertices[v].co.y for p in band for v in p.vertices) / sum(len(p.vertices) for p in band)

    def outer(p):
        c = p.center
        return p.normal.dot(Vector((c.x, c.y - cy, 0.0)).normalized()) > 0.85
    back = [p for p in band if outer(p) and p.center.y < cy and abs(p.center.x) < 0.06]
    zmid = 0.5 * (min(p.center.z for p in back) + max(p.center.z for p in back))
    pick = [p.index for p in back if abs(p.center.x) < BADGE["width"] / 2000 and abs(p.center.z - zmid) < BADGE["height"] / 2000]
    xs = [me.polygons[f].center.x * 1000 for f in pick]
    zs = [me.polygons[f].center.z * 1000 for f in pick]
    return pick, dict(centres_x_mm=[round(min(xs), 1), round(max(xs), 1)], centres_z_mm=[round(min(zs), 1), round(max(zs), 1)],
                      middle_z_mm=round(zmid * 1000, 1))


def free_room(w_px, h_px, skip, margin=24, q=4, extra=(), also=()):
    """The lower left corner (px) of a w x h box clear of every other island by `margin` px, searched on a 1/q map.
    extra: more UV triangles (3 x 2 arrays) to keep clear; also: more objects whose islands count (all their faces)."""
    import texlib as tl
    n = SIZE // q
    tris = list(extra)
    for o in list(objs) + list(also):
        me = o.data
        uv = np.zeros(len(me.loops) * 2, np.float32)
        me.uv_layers.active.data.foreach_get("uv", uv)
        uv = uv.reshape(-1, 2)
        me.calc_loop_triangles()
        for t in me.loop_triangles:
            if (o.name, t.polygon_index) not in skip:
                tris.append(uv[list(t.loops)])
    tri, _ = tl.raster(np.array(tris), n)
    occ = (tri >= 0).reshape(n, n)
    r = math.ceil(margin / q) + 1
    grow = occ.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            grow |= np.roll(np.roll(occ, dy, 0), dx, 1)
    grow[:r], grow[-r:], grow[:, :r], grow[:, -r:] = True, True, True, True
    sat = np.pad(grow.astype(np.int32).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    bw, bh = math.ceil(w_px / q), math.ceil(h_px / q)
    best = None
    for y in range(0, n - bh):
        row = sat[y + bh, bw:] - sat[y, bw:] - sat[y + bh, :n + 1 - bw] + sat[y, :n + 1 - bw]
        free = np.flatnonzero(row == 0)
        if len(free):
            best = (int(free[0]) * q, y * q)
            break
    return best


def move_badge(o, faces):
    me, uvs = o.data, o.data.uv_layers.active.data
    loops = [l for f in faces for l in me.polygons[f].loop_indices]
    at = {}
    for l in loops:
        at.setdefault(me.loops[l].vertex_index, uvs[l].uv.copy())
    assert all((uvs[l].uv - at[me.loops[l].vertex_index]).length < 1e-6 for l in loops), "the patch isn't one piece of the belt's island"
    k = DENSITY["badge"] / DENSITY["belt"]
    lo = Vector([min(w[j] for w in at.values()) for j in (0, 1)])
    hi = Vector([max(w[j] for w in at.values()) for j in (0, 1)])
    c = (lo + hi) / 2
    size = (hi - lo) * k * SIZE
    corner = free_room(size.x, size.y, {(o.name, f) for f in faces})
    assert corner is not None, f"no free room for a {size.x:.0f} x {size.y:.0f} px patch"
    to = (Vector(corner) + size / 2) / SIZE
    for l in loops:
        uvs[l].uv = (uvs[l].uv - c) * k + to
    attr = me.attributes["SH_UVGroup"]
    vals = [0] * len(me.polygons)
    attr.data.foreach_get("value", vals)
    fs = set(faces)
    attr.data.foreach_set("value", [GROUPS.index("badge") if i in fs else v for i, v in enumerate(vals)])
    return dict(faces=len(faces), scale=k, from_centre_px=[round(c.x * SIZE, 3), round(c.y * SIZE, 3)],
                to_centre_px=[round(to.x * SIZE, 3), round(to.y * SIZE, 3)], size_px=[round(size.x, 1), round(size.y, 1)])


def uv_hash(skip):
    import hashlib
    h = hashlib.md5()
    for o in objs:
        me = o.data
        uv = np.zeros(len(me.loops) * 2, np.float32)
        me.uv_layers.active.data.foreach_get("uv", uv)
        uv = uv.reshape(-1, 2)
        keep = np.ones(len(me.loops), bool)
        for f in skip.get(o.name, ()):
            keep[list(me.polygons[f].loop_indices)] = False
        h.update(uv[keep].tobytes())
        co = np.zeros(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", co)
        h.update(co.tobytes())
    return h.hexdigest()


if "--badge" in ARGS:                           # one patch moved, the rest as packed (uv-layout.md, "Adding a part to a finished item")
    import numpy as np
    belt = bpy.data.objects["SH_Belt"]
    faces, where = badge_faces(belt)
    before = uv_hash({"SH_Belt": faces})
    moved = move_badge(belt, faces)
    after = uv_hash({"SH_Belt": faces})
    moved.update(where, rest_unchanged=before == after)
    print("OUT badge", json.dumps(moved))
    assert before == after, "a UV outside the patch changed"
    face_group = {}
    for o in objs:
        vals = [0] * len(o.data.polygons)
        o.data.attributes["SH_UVGroup"].data.foreach_get("value", vals)
        face_group[o.name] = {i: GROUPS[v] for i, v in enumerate(vals)}
    report, layout = ul.uv_report(objs, {o.name: len(o.data.polygons) for o in objs}, face_group, SIZE, MARGIN_PX, DENSITY, {},
                                  label=lambda name: name[3:])
    old = json.loads((ROOT / "projects/sock-hop-dress/review/stage5-uv.json").read_text(encoding="utf-8"))
    report["pieces"], report["pack"], report["badge"] = old["pieces"], old.get("pack"), moved
    keys = ("fill_percent", "left_overlap_cells", "zero_area_faces", "flipped_faces_left", "flipped_triangles_left", "flipped_right",
            "loops_outside_0_1", "stretched_islands")
    print("OUT badge gate", json.dumps({k: report[k] for k in keys}), json.dumps({g: v["texels_per_m"] for g, v in report["groups"].items()}))
    if "preview" in OPT:
        bpy.ops.wm.save_as_mainfile(filepath=str((ROOT / OPT["preview"]).resolve()), copy=True)
        print("OUT preview saved", OPT["preview"])
    if SAVE or "report" in OPT:
        REPORT.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    if "layout" in OPT:
        Path(OPT["layout"]).write_text(json.dumps(layout), encoding="utf-8")
    if SAVE:
        bpy.ops.wm.save_mainfile()
        print("OUT saved", bpy.data.filepath)
    sys.exit(0)


# ------------------------------------------------------------------------------------------------ the scarf (--scarf)
# The scarf (tools/create_sock_hop_scarf.py) joined the dress after its maps were approved, so it goes into the room the
# layout left, as the badge did (uv-layout.md, "Adding a part to a finished item"): every other UV stays as it was, proved
# by a hash. Each end is a closed piece open at its top inside the knot: cut down its back face's middle (SH_Cut). The band
# is a tube open at the knot: cut lengthwise along the grid loop on its inner face, against the neck,
# and laid straight at its widest cross line (uvlib.straighten across="widest": the cloth's open width, so the dots stay
# round where the band lies open and crowd together where it gathers into the knot, as printed silk does), in rows. The knot and the two ends are discs already. Each
# island gets the dress's absolute density (the belt's texels a metre x DENSITY["scarf"]) and goes, largest first, into
# the lowest free box that fits, turned 90 degrees if that fits lower; the collar's fur cards and their sprite block are
# kept clear. Run it after a full layout, --badge and the fur script (create_sock_hop_collar_fur.py), in that order.
def place_islands(o, isl_faces, placed, fur_tris, margin=24):
    """Move each island of o (lists of face indices) into free room; returns what moved where."""
    me, uvs = o.data, o.data.uv_layers.active.data
    out = []
    for faces in sorted(isl_faces, key=lambda fs: -sum(me.polygons[f].area for f in fs)):
        loops = [l for f in faces for l in me.polygons[f].loop_indices]
        uv = np.array([tuple(uvs[l].uv) for l in loops])
        lo, hi = uv.min(0), uv.max(0)
        c = (lo + hi) / 2
        best = None
        for turn in (0, 90):
            w, h = (hi - lo) * SIZE if turn == 0 else (hi - lo)[::-1] * SIZE
            corner = free_room(w, h, set(), margin=margin, extra=fur_tris + placed, also=())
            if corner is not None and (best is None or corner[1] < best[1][1]):
                best = (turn, corner, (w, h))
        assert best is not None, f"{o.name}: no free room for an island of {len(faces)} faces"
        turn, corner, (w, h) = best
        to = (np.array(corner, float) + np.array([w, h]) / 2) / SIZE
        d = uv - c
        if turn:
            d = np.stack([-d[:, 1], d[:, 0]], 1)
        new = d + to
        for l, p in zip(loops, new):
            uvs[l].uv = tuple(p)
        me.calc_loop_triangles()
        fs = set(faces)
        placed.extend(np.array([tuple(uvs[l].uv) for l in t.loops]) for t in me.loop_triangles if t.polygon_index in fs)
        out.append(dict(faces=len(faces), turn=turn, corner_px=list(corner), size_px=[round(float(w), 1), round(float(h), 1)]))
    return out


def scarf_layout():
    tpm = json.loads(STAGE5.read_text(encoding="utf-8"))["groups"]["belt"]["texels_per_m"] / DENSITY["belt"]
    info, isl_of = {}, {}
    for name in SCARF:
        o = bpy.data.objects[name]
        assert o.matrix_world == o.matrix_world.Identity(4), f"{name}: the script reads local coordinates as world"
        inf = info.setdefault(name, {})
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT")
        me = o.data
        bm = bmesh.from_edit_mesh(me)
        bm.faces.ensure_lookup_table()
        bm.verts.ensure_lookup_table()
        bm.normal_update()
        tag = bm.faces.layers.int["SH_Region"]
        faces = list(bm.faces)
        seams = {e for e in bm.edges if len(e.link_faces) == 2 and e.link_faces[0][tag] != e.link_faces[1][tag]}
        if name == "SH_ScarfBand":              # lengthwise along the inner face: the grid loop whose normals face the neck most
            cy = sum(v.co.y for v in bm.verts) / len(bm.verts)

            def inward(v):
                r = Vector((v.co.x, v.co.y - cy, 0.0))
                return -v.normal.dot(r.normalized()) if r.length > 1e-9 else 0.0
            best = None
            for v in {v for e in bm.edges if e.is_boundary for v in e.verts}:
                e = next(x for x in v.link_edges if not x.is_boundary)
                path = ul.grid_loop(v, e)
                s = sum(inward(x.verts[0]) + inward(x.verts[1]) for x in path) / (2 * len(path))
                if best is None or s > best[0]:
                    best = (s, path, v)
            s, path, v = best
            assert all(x.verts[0].is_boundary or x.verts[1].is_boundary for x in (path[-1],)), "the inner cut doesn't reach the other end"
            seams |= set(path)
            inf["inner_cut"] = dict(edges=len(path), facing_neck=round(s, 3), at=[round(c, 4) for c in v.co])
        if name == "SH_ScarfEnds":              # each end, a closed piece open at its top in the knot: down its back face's middle
            cut = bm.verts.layers.int["SH_Cut"]         # to its tip (create_sock_hop_scarf.py), against her
            back = {e for e in bm.edges if e.verts[0][cut] and e.verts[1][cut]}
            seams |= back
            inf["back_cut_edges"] = len(back)
        for comp in ul.components(faces, seams):
            chi, loops = ul.cut_topology(comp, seams)
            assert chi == 1 and len(loops) == 1, f"{name}: a part of {len(comp)} faces is not a disc: {chi}, {len(loops)}"
        for e in bm.edges:
            e.seam = e in seams
        for f in bm.faces:
            f.select_set(True)
        bmesh.update_edit_mesh(me)
        method = "ANGLE_BASED" if name == "SH_ScarfEnds" else "MINIMUM_STRETCH"   # the closed ends: minimum stretch flipped
        bpy.ops.uv.unwrap(method=method, fill_holes=False, correct_aspect=True, margin=0.0, iterations=40, no_flip=True)
        bm = bmesh.from_edit_mesh(me)
        bm.faces.ensure_lookup_table()
        uvl = bm.loops.layers.uv.active
        isl = ul.islands(bm, list(bm.faces), uvl)
        folded = ul.folded_islands(isl, uvl)
        if folded:
            for f in bm.faces:
                f.select_set(f.index in set(folded))
            bmesh.update_edit_mesh(me)
            bpy.ops.uv.unwrap(method="ANGLE_BASED", fill_holes=False, correct_aspect=True, margin=0.0, no_flip=True)
            bm = bmesh.from_edit_mesh(me)
            bm.faces.ensure_lookup_table()
            uvl = bm.loops.layers.uv.active
            isl = ul.islands(bm, list(bm.faces), uvl)
            inf["reunwrapped_angle_based"] = len(folded)
            assert not ul.folded_islands(isl, uvl), f"{name}: an island still folds over itself"
        if name == "SH_ScarfBand":
            assert len(isl) == 1, len(isl)
            inf["strip"] = ul.straighten(isl[0], uvl, spread=True, across="widest")   # its open width: the dots crowd only where it gathers
            isl = ul.islands(bm, list(bm.faces), uvl)
        else:                                    # the ends hang: their length up the map, as the knot's
            inf["oriented"] = ul.orient_islands(isl, uvl)
        if name == "SH_ScarfBand":              # straighten laid it in metres: scale it whole, so its widest line keeps the density
            k = DENSITY["scarf"] * tpm / SIZE
            for f in bm.faces:
                for lp in f.loops:
                    lp[uvl].uv = lp[uvl].uv * k
        else:
            ul.scale_islands(isl, uvl, {f.index: "scarf" for f in bm.faces}, {"scarf": DENSITY["scarf"] * tpm / SIZE})
        inf["islands"] = len(isl)
        isl_of[name] = [[f.index for f in i] for i in isl]
        bmesh.update_edit_mesh(me)
        bpy.ops.object.mode_set(mode="OBJECT")
        o.select_set(False)
    fur = bpy.data.objects["SH_CollarFur"]      # its cards, and the whole sprite block they sample
    fme = fur.data
    fuv = np.zeros(len(fme.loops) * 2, np.float32)
    fme.uv_layers.active.data.foreach_get("uv", fuv)
    fuv = fuv.reshape(-1, 2)
    fme.calc_loop_triangles()
    fur_tris = [fuv[list(t.loops)] for t in fme.loop_triangles]
    blk = json.loads((ROOT / "projects/sock-hop-dress/review/collar-fur.json").read_text(encoding="utf-8"))
    bx, by = blk["block"]
    bs = 128
    sq = np.array([[bx, by], [bx + bs, by], [bx + bs, by + bs], [bx, by + bs]], float) / SIZE
    fur_tris += [sq[[0, 1, 2]], sq[[0, 2, 3]]]
    placed = []
    for name in sorted(SCARF, key=lambda n: -sum(p.area for p in bpy.data.objects[n].data.polygons)):
        info[name]["placed"] = place_islands(bpy.data.objects[name], isl_of[name], placed, fur_tris)
    for name in SCARF:
        o = bpy.data.objects[name]
        me = o.data
        moved, left = ul.unflip(o, len(me.polygons), both_diagonals=True)
        info[name].update(unflip_moves=moved, flipped_after=left)
        attr = me.attributes.get("SH_UVGroup") or me.attributes.new("SH_UVGroup", "INT", "FACE")
        attr.data.foreach_set("value", [GROUPS.index("scarf")] * len(me.polygons))
        print(f"OUT {name}: {len(me.polygons)} faces", json.dumps(info[name]))
    return info, tpm


if "--scarf" in ARGS:
    import numpy as np
    before = uv_hash({})
    info, tpm = scarf_layout()
    after = uv_hash({})
    print("OUT scarf: the dress's other UVs unchanged:", before == after)
    assert before == after, "a UV outside the scarf changed"
    every = objs + [bpy.data.objects[n] for n in SCARF]
    face_group = {}
    for o in every:
        vals = [0] * len(o.data.polygons)
        o.data.attributes["SH_UVGroup"].data.foreach_get("value", vals)
        face_group[o.name] = {i: GROUPS[v] for i, v in enumerate(vals)}
    report, layout = ul.uv_report(every, {o.name: len(o.data.polygons) for o in every}, face_group, SIZE, MARGIN_PX, DENSITY,
                                  info, label=lambda name: name[3:])
    old = json.loads(STAGE5.read_text(encoding="utf-8"))
    report["pieces"] = {**old["pieces"], **{n: report["pieces"][n] for n in SCARF if n in report["pieces"]}}
    report["pack"], report["badge"] = old.get("pack"), old.get("badge")
    report["scarf"] = dict(texels_per_m_target=round(DENSITY["scarf"] * tpm), rest_unchanged=before == after,
                           islands={n: info[n]["placed"] for n in SCARF},
                           note="the band is laid at its widest line, the open cloth; it is denser toward the knot, where it gathers "
                                "(its stretched_islands entry, by design). The ends are closed pieces unwrapped angle-based "
                                "(minimum stretch flipped 4 triangles by the cut); their extremes are small faces: the inner rim "
                                "just under the knot (to 3.3x) and the last 2 mm of each tip (0.37x)")
    keys = ("fill_percent", "left_overlap_cells", "zero_area_faces", "flipped_faces_left", "flipped_triangles_left", "flipped_right",
            "loops_outside_0_1", "stretched_islands")
    print("OUT scarf gate", json.dumps({k: report[k] for k in keys}), json.dumps({g: v["texels_per_m"] for g, v in report["groups"].items()}))
    if "preview" in OPT:
        bpy.ops.wm.save_as_mainfile(filepath=str((ROOT / OPT["preview"]).resolve()), copy=True)
        print("OUT preview saved", OPT["preview"])
    if SAVE or "report" in OPT:
        REPORT.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    if "layout" in OPT:
        Path(OPT["layout"]).write_text(json.dumps(layout), encoding="utf-8")
    if SAVE:
        bpy.ops.wm.save_mainfile()
        print("OUT saved", bpy.data.filepath)
    sys.exit(0)


def tree_of(name, keep=lambda p: True):
    o = bpy.data.objects[name]
    vs = [v.co.copy() for v in o.data.vertices]
    tags = o.data.attributes.get("SH_Region")
    fs = [list(p.vertices) for p in o.data.polygons if keep(tags.data[p.index].value if tags else 0)]
    return BVHTree.FromPolygons(vs, fs)


def ring_at_x0(bm, faces, front):
    """Edges of `faces` with both ends on x = 0, at the front (y > 0) or the back."""
    fs = set(faces)
    return {e for f in faces for e in f.edges
            if all(abs(v.co.x) < 1e-5 and (v.co.y > 0) == front for v in e.verts) and all(g in fs for g in e.link_faces)}


def z_centres(points, step=0.005):
    acc = defaultdict(list)
    for p in points:
        acc[int(math.floor(p.z / step))].append(p.y)
    cen = {k: sum(v) / len(v) for k, v in acc.items()}
    keys = sorted(cen)
    return lambda z: cen.get(int(math.floor(z / step))) if int(math.floor(z / step)) in cen else cen[min(keys, key=lambda j: abs(j - z / step))]


def lengthwise(ring, dist):
    """The lengthwise cut of a closed ring already cut across at `ring`: the grid loop through one of the ring's vertices
    that lies nearest, on average, to what the ring sits on (dist(point) -> m). Leaves the edges in info."""
    best = None
    for v in {v for e in ring for v in e.verts}:
        e = next(x for x in v.link_edges if x not in ring)
        path = ul.grid_loop(v, e)
        d = sum(dist(x.verts[0].co) for x in path) / len(path)
        if best is None or d < best[0]:
            best = (d, path, v)
    d, path, v = best
    info["lengthwise_edges"] = path
    ds = [dist(x.verts[0].co) for x in path]
    assert v in path[-1].verts, "the lengthwise loop doesn't close"
    return dict(edges=len(path), mean_mm=round(d * 1000, 1),
                max_mm=round(max(ds) * 1000, 1), at=[round(c, 3) for c in v.co])


FACE_GROUP, INFO = {}, {}
top_tree = tree_of("SH_Top")
skirt_tree = tree_of("SH_Skirt", lambda t: t == 79)
bones = bpy.data.objects["Armature"].data.bones

for o in objs:
    info = INFO.setdefault(o.name, {})
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    me = o.data
    bm = bmesh.from_edit_mesh(me)
    bm.faces.ensure_lookup_table()
    bm.verts.ensure_lookup_table()
    bm.normal_update()
    tag = bm.faces.layers.int["SH_Region"]
    faces = list(bm.faces)
    co = {v.index: v.co.copy() for v in bm.verts}
    groups = {f.index: GROUP_OF[f[tag]] for f in faces}

    def regions(e):
        return {f[tag] for f in e.link_faces}

    seams = {e for e in bm.edges if len(e.link_faces) == 2 and e.link_faces[0][tag] != e.link_faces[1][tag]
             and frozenset((e.link_faces[0][tag], e.link_faces[1][tag])) not in JOINED}
    info["region_seams"] = len(seams)
    pen = None
    if o.name == "SH_Top":                      # each sleeve's underarm seam, from the underarm point to the facing's free edge
        for v in bm.verts:
            if {70, 71, 72} <= {f[tag] for f in v.link_faces} and v.co.z < 1.45:
                path, end = ul.grid_column(v, lambda e: regions(e) <= {72, 73})
                assert end.is_boundary, "the underarm seam stops inside the sleeve"
                seams |= set(path)
                info.setdefault("underarm_seams", []).append([round(c, 3) for c in v.co] + [len(path)])
        assert len(info["underarm_seams"]) == 2, info
    elif o.name == "SH_Collar":                 # across at the centre back, then along the side lying on the top
        ring = ring_at_x0(bm, faces, front=False)
        assert len(ring) == 24, len(ring)
        seams |= ring
        info["lengthwise"] = lengthwise(ring, lambda p: top_tree.find_nearest(p)[3])
        seams |= set(info.pop("lengthwise_edges"))
    elif o.name == "SH_Belt":                   # across under the buckle, then along the inside face
        band = [f for f in faces if f[tag] == 75]
        ring = ring_at_x0(bm, band, front=True)
        assert len(ring) == 20, len(ring)
        seams |= ring
        info["lengthwise"] = lengthwise(ring, lambda p: skirt_tree.find_nearest(p)[3])
        seams |= set(info.pop("lengthwise_edges"))
    elif o.name == "SH_Skirt":                  # the centre back, the grid column at x = 0, outside and inside
        for t in (79, 80):
            col = ring_at_x0(bm, [f for f in faces if f[tag] == t], front=False)
            assert len(col) == 29, (t, len(col))
            seams |= col
            info[f"centre_back_{t}"] = len(col)
    elif o.name == "SH_Bloomers":               # down the centre back and the inseams, the facings at their inseam
        ycen = z_centres([v.co for v in bm.verts])
        pen = lambda p: min(1.0, abs(p.x) / 0.05) + (0.5 if p.y > ycen(p.z) else 0.0)
    smart = set(faces) if o.name in SMART else set()
    if pen is not None:
        cost = lambda v, u, pen=pen: (co[v] - co[u]).length * (1 + 30 * pen(co[u]))
        cut, odd = ul.disc_cuts(faces, seams, cost)
        seams |= cut
        assert not odd, f"{o.name}: {len(odd)} parts still not discs"
        info["cut_edges"] = len(cut)
    if not smart:
        for comp in ul.components(faces, seams):
            chi, loops = ul.cut_topology(comp, seams)
            assert chi == 1 and len(loops) == 1, f"{o.name}: a part of {len(comp)} faces ({groups[comp[0].index]}) is not a disc: {chi}, {len(loops)}"
    for e in bm.edges:
        e.seam = e in seams
    for f in bm.faces:
        f.select_set(True)
    bmesh.update_edit_mesh(me)
    if smart:
        bpy.ops.uv.smart_project(angle_limit=METAL_ANGLE, margin_method="FRACTION", island_margin=0.0, area_weight=0.0,
                                 correct_aspect=True, scale_to_bounds=False)
    else:
        bpy.ops.uv.unwrap(method="MINIMUM_STRETCH", fill_holes=False, correct_aspect=True, margin=0.0, iterations=40, no_flip=True)

    bm = bmesh.from_edit_mesh(me)
    bm.faces.ensure_lookup_table()
    uvl = bm.loops.layers.uv.active
    isl = ul.islands(bm, list(bm.faces), uvl)
    for method in ("ANGLE_BASED", "SMART"):    # islands the unwrap folded over themselves
        folded = set(ul.folded_islands(isl, uvl))
        if not folded or smart:
            break
        for f in bm.faces:
            f.select_set(f.index in folded)
        bmesh.update_edit_mesh(me)
        if method == "SMART":
            bpy.ops.uv.smart_project(angle_limit=math.radians(50), margin_method="FRACTION", island_margin=0.0, area_weight=0.0,
                                     correct_aspect=True, scale_to_bounds=False)
        else:
            bpy.ops.uv.unwrap(method="ANGLE_BASED", fill_holes=False, correct_aspect=True, margin=0.0, no_flip=True)
        bm = bmesh.from_edit_mesh(me)
        bm.faces.ensure_lookup_table()
        uvl = bm.loops.layers.uv.active
        isl = ul.islands(bm, list(bm.faces), uvl)
        info[f"reunwrapped_{method.lower()}"] = len(folded)
    if o.name in STRIP_OF and STRIPS:            # the belt's band and the collar as straight strips
        band = [i for i in isl if i[0][tag] == STRIP_OF[o.name]]
        assert len(band) == 1, len(band)
        info["strip"] = ul.straighten(band[0], uvl, spread=True)
        isl = ul.islands(bm, list(bm.faces), uvl)
    if o.name == "SH_Top":
        info["oriented"] = ul.orient_islands([i for i in isl if i[0][tag] in (70, 71)], uvl)
        for side, sgn in (("L", 1), ("R", -1)):  # a sleeve's wales run down the arm
            up = (bones["Shoulder_" + side].head_local - bones["Elbow_" + side].head_local).normalized()
            i = [i for i in isl if i[0][tag] in (72, 73) and i[0].calc_center_median().x * sgn > 0]
            assert len(i) == 1, len(i)
            info["oriented_" + side] = ul.orient_islands(i, uvl, up=up)
    elif not smart:                              # the rest upright too, before the pack may turn them
        info["oriented"] = ul.orient_islands(isl, uvl)
    ul.scale_islands(isl, uvl, groups, DENSITY)
    info["islands"] = len(isl)
    bmesh.update_edit_mesh(me)
    FACE_GROUP[o.name] = groups
    bpy.ops.object.mode_set(mode="OBJECT")
    o.select_set(False)
    print(f"OUT {o.name}: {len(faces)} faces, {len(isl)} islands", json.dumps(info))

LAID = {o.name: list(range(len(o.data.polygons))) for o in objs}
pk = ul.pack_outlines(objs, LAID, lambda o, fs: o.name in PINNED, MARGIN_PX / SIZE, rotate_method=ROTATE)
INFO["pack"] = {k: round(v, 4) if isinstance(v, float) else v for k, v in pk.items()}
print("OUT pack", INFO["pack"])
for o in objs:
    me = o.data
    moved, left = ul.unflip(o, len(me.polygons), both_diagonals=True)
    INFO[o.name].update(unflip_moves=moved, flipped_after=left)
    attr = me.attributes.get("SH_UVGroup") or me.attributes.new("SH_UVGroup", "INT", "FACE")
    attr.data.foreach_set("value", [GROUPS.index(FACE_GROUP[o.name][i]) for i in range(len(me.polygons))])
if "preview" in OPT:                             # before any check adds objects (uv-layout.md)
    bpy.ops.wm.save_as_mainfile(filepath=str((ROOT / OPT["preview"]).resolve()), copy=True)
    print("OUT preview saved", OPT["preview"])
report, layout = ul.uv_report(objs, {o.name: len(o.data.polygons) for o in objs}, FACE_GROUP, SIZE, MARGIN_PX, DENSITY,
                              INFO, label=lambda name: name[3:])
report["pack"] = INFO["pack"]
print("OUT report", json.dumps({k: v for k, v in report.items() if k != "pieces"}, indent=1))
REPORT.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
if "layout" in OPT:
    Path(OPT["layout"]).write_text(json.dumps(layout), encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
