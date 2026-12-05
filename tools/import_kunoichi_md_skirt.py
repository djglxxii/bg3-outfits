"""Kunoichi skirt, redone (2026-12-05): the Marvelous Designer drape F (tools/kunoichi_md_skirt.py) brought into the
workbench with real thickness, its cloth guide, and the sash cord tied in a bow at her left hip.

  blender.cmd --background reference/game/workbench/kunoichi.blend --python-exit-code 1
      --python tools/import_kunoichi_md_skirt.py -- [obj=reference/game/kunoichi/md-skirt/drape-f12-600.obj] [--save]
      [render=<folder>]

The user, 2026-12-05, on drape F (back not gathered, flare 1.35, 30 mm channels): "go ahead with F and bring it into
the game". Wind on both panels (agreed 2026-12-05).

Pieces (each a real object; the construction audit is in docs/validation.md, Kunoichi 1.0.0.13):
- KN_Skirt: the front panel and the back half-skirt, each sewn to its channel, as one welded sheet with real thickness
  (meshlib.thick_sheet: the drape is the inner face). A channel is the cloth folded over the cord: CH_T thick, a closed
  tube with its top fold and its ends turned (the ends are where the cord comes out). A panel is T_PANEL; its open edges
  (sides and hem) are bound: BIND_T, the binding painted white over BIND_W (tools/texture_kunoichi.py). One cloth mesh in
  game: the channels pinned, the panels free below their held top (tools/skin_kunoichi.py, tools/export_kunoichi.py).
- KN_Skirt_Proxy (collection KN_ClothProxy, hidden): the drape's own sheet, one particle per drawn inner vertex, which
  the game simulates and which moves KN_Skirt (references/cloth.md §5: a proxy made of the garment's own surface).
- KN_Sash: the cord. It runs inside both channels (only CORD_IN of it is built inside each end: the rest is hidden in
  the casing), crosses her right hip taut on the tape line (the hull of body and brief), and at her left hip its two ends
  meet in a bow (kunoichi_lib.bow, ends_in_knot): two loops and two tails that hang from the knot and lie on what they
  reach, each ending in an overhand knot with a short tuft below it.
- The first skirt (KN_Skirt, KN_SkirtPiping, KN_SkirtTassels, KN_Belt) is kept hidden in collection v1_KN_Skirt as
  v1_<name>.

Numbers: T_PANEL 1.5 mm (the top's panels), BIND_T 3 mm (the top's bands) [mine, the top passed in game]; CH_T 6 mm (the
cord's 4 mm and the cloth either side) [mine]; CORD_R 2 mm [mine; the fan's hip cord 2.5]; BIND_W 8 mm [mine]; the bow's
loops 32 x 14 mm, tails 100 and 120 mm [mine]. Particle distance 12 mm in MD: 6,672 triangles single, the half-skirt
5.0 mm at most inside the tape line [measured, drape f12]; at 6 mm 26,625 triangles.
"""
import math
import sys
from collections import defaultdict
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import meshlib as ml  # noqa: E402
import mdlib  # noqa: E402
import kunoichi_lib as kl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a.split("=", 1) for a in ARGS if "=" in a)
OBJ = Path(OPT.get("obj", "reference/game/kunoichi/md-skirt/drape-f12-600.obj"))
if not OBJ.is_absolute():
    OBJ = ROOT / OBJ
COLL, MAT = "KN_Clothes", "KN_Clothes"
T_PANEL, BIND_T, CH_T, LIP = .0015, .003, .006, 4
CORD_R, CORD_IN = .002, .020
BOW_LOOP, TAILS = (.032, .014), (.100, .120)
CHANNELS = ["Front channel", "Back channel"]
PANELS = ["Front panel", "Back half-skirt"]
OLD = ["KN_Skirt", "KN_SkirtPiping", "KN_SkirtTassels", "KN_Belt"]

rig = bpy.data.objects["Armature"]
rig.data.pose_position = "REST"
bpy.context.view_layer.update()
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BV = [body.matrix_world @ v.co for v in body.data.vertices]
BT = BVHTree.FromPolygons(BV, [tuple(p.vertices) for p in body.data.polygons])


def out(*a):
    print("OUT", *a, flush=True)


V, pieces = mdlib.read_obj(OBJ)
assert {n for n, _ in pieces} == set(CHANNELS + PANELS), [n for n, _ in pieces]
out(f"drape {OBJ.name}: " + ", ".join(f"{n} {len(f)} faces" for n, f in pieces))
SHEET, piece_ix, NAMES, _, SEAMS = mdlib.garment(V, pieces, BT)
PIECE = [NAMES[i] for i in piece_ix]


def neighbours(part):
    nb = defaultdict(set)
    for f in part.faces:
        for k in range(len(f)):
            nb[f[k]].add(f[(k + 1) % len(f)])
            nb[f[(k + 1) % len(f)]].add(f[k])
    return nb


def turn_out(part):
    """Each connected piece wound away from the body (area-weighted), as thick_sheet needs."""
    parent = list(range(len(part.verts)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for f in part.faces:
        for i in f[1:]:
            parent[root(i)] = root(f[0])
    score = defaultdict(float)
    for f in part.faces:
        a, b, c = (part.verts[i] for i in f[:3])
        q = BT.find_nearest((a + b + c) / 3)[0]
        score[root(f[0])] += (b - a).cross(c - a).dot((a + b + c) / 3 - q)
    part.faces = [tuple(reversed(f)) if score[root(f[0])] < 0 else f for f in part.faces]


turn_out(SHEET)
on_ch = {i for f, n in zip(SHEET.faces, PIECE) if n in CHANNELS for i in f}
on_pn = {i for f, n in zip(SHEET.faces, PIECE) if n in PANELS for i in f}
seam = on_ch & on_pn
open_v = {i for e in mdlib.open_edges(SHEET.faces) for i in e}
THICK = np.array([CH_T if (i in on_ch and i not in seam) else BIND_T if (i in seam or i in open_v) else T_PANEL
                  for i in range(len(SHEET.verts))])
out(f"welded sheet: {len(SHEET.verts)} vertices, {len(SHEET.faces)} faces; channels {len(on_ch - seam)} v at {CH_T * 1000:.0f} mm, "
    f"seams {len(seam)} and bound edges {len(open_v - on_ch)} v at {BIND_T * 1000:.0f} mm")


def smooth_normals(rounds=4):
    N = mdlib.vertex_normals(SHEET.verts, SHEET.faces)
    nb = neighbours(SHEET)
    for _ in range(rounds):
        N = [(N[i] + sum((N[j] for j in nb[i]), Vector()) / max(len(nb[i]), 1)).normalized() for i in range(len(N))]
    return N


NORMALS = smooth_normals()
SHEET.tags = [2 if n in CHANNELS else 1 for n in PIECE]
THICK_PART, SIDE = ml.thick_sheet(SHEET, THICK, LIP, normals=NORMALS)
THICK_PART.piece = [NAMES.index(PIECE[k]) for k in THICK_PART.src]
THICK_PART.side = SIDE


# --- the sash cord ------------------------------------------------------------------------------------------------------
def section_centre():
    sel = [v for v in BV if 1.04 < v.z < 1.12 and abs(v.x) < .12]
    return (max(v.y for v in sel) + min(v.y for v in sel)) / 2


CY = section_centre()


def ang(q):
    return math.atan2(q.y - CY, q.x)


brief = bpy.data.objects["KN_Brief"]
BRV = [brief.matrix_world @ v.co for v in brief.data.vertices]
UNDER = BVHTree.FromPolygons(BV + BRV, [tuple(p.vertices) for p in body.data.polygons] +
                             [tuple(i + len(BV) for i in p.vertices) for p in brief.data.polygons])
HULL_A = np.radians(np.arange(0, 360, 1.0))


def hull_at(z, tree=UNDER):
    """The tape line at height z: the radius about (0, CY) of the convex hull of what is there, per degree."""
    pts = []
    for a in HULL_A:
        d = Vector((math.cos(a), math.sin(a), 0))
        h = tree.ray_cast(Vector((0, CY, z)) + d * .40, -d, .40)
        if h[0] is not None:
            pts.append((h[0].x, h[0].y - CY))
    H = np.array(ml.hull2d(pts))
    r = np.zeros(len(HULL_A))
    for k, a in enumerate(HULL_A):
        d = np.array([math.cos(a), math.sin(a)])
        best = 0
        for p, q in zip(H, np.roll(H, -1, 0)):
            e = q - p
            den = d[0] * e[1] - d[1] * e[0]
            if abs(den) < 1e-12:
                continue
            s = (p[0] * e[1] - p[1] * e[0]) / den
            u = (p[0] * d[1] - p[1] * d[0]) / den
            if s > 0 and -1e-9 <= u <= 1 + 1e-9:
                best = max(best, s)
        r[k] = best
    return r


HULLS = {}


def hull_r(z, a):
    zk = round(z, 3)
    if zk not in HULLS:
        HULLS[zk] = hull_at(zk)
    return float(np.interp(math.degrees(a) % 360, np.degrees(HULL_A), HULLS[zk], period=360))


def channel_line(name):
    """The channel's middle line, half its thickness out from the drape: (angle, point), every 2 degrees along it."""
    ids = sorted({i for f, n in zip(SHEET.faces, PIECE) if n == name for i in f} - seam)
    P = [SHEET.verts[i] + NORMALS[i] * (CH_T / 2) for i in ids]
    A = np.array([ang(q) for q in P])
    if name == "Back channel":                                     # its angles run from 15 deg down through -90 to -195
        A = np.where(A > math.radians(60), A - 2 * math.pi, A)
    bins = defaultdict(list)
    for a, q in zip(A, P):
        bins[int(math.floor(math.degrees(a) / 2))].append(q)
    line = sorted((math.radians(2 * k + 1), sum(v, Vector()) / len(v)) for k, v in bins.items() if len(v) >= 2)
    return line


FRONT, BACK = channel_line("Front channel"), channel_line("Back channel")
front_l, front_r = FRONT[0], FRONT[-1]          # her left end is the lower angle (49 deg), her right the higher (131)
back_l, back_r = BACK[-1], BACK[0]              # her left end at 15 deg, her right at -195
out(f"channel ends (deg): front {math.degrees(front_l[0]):.0f}..{math.degrees(front_r[0]):.0f}, back {math.degrees(back_r[0]):.0f}..{math.degrees(back_l[0]):.0f}")


def inside(line, from_end, length):
    """The part of a channel's middle line within `length` of one end, from inside out to the end."""
    seq = line if from_end == 0 else line[::-1]
    pts, run = [seq[0][1]], 0.0
    for _, q in seq[1:]:
        run += (q - pts[-1]).length
        pts.append(q)
        if run >= length:
            break
    return pts[::-1]


ACROSS_CLEAR = .0025   # the span's clearance over the tape line [mine]: at .0005 (1.0.0.14's first import) the sash crossed the
                      # body 222/331/757 pairs in the walk/run/sprint, at her left hip where it leaves the front channel


def across(p0, p1, n=24):
    """A taut span over the open hip from p0 to p1: straight in angle and height, on the tape line + the cord's radius."""
    a0, a1 = ang(p0), ang(p1)
    if a1 - a0 > math.pi:
        a1 -= 2 * math.pi
    if a0 - a1 > math.pi:
        a1 += 2 * math.pi
    r0, r1 = (Vector((p.x, p.y - CY, 0)).length for p in (p0, p1))
    pts = []
    for t in np.linspace(0, 1, n):
        a, z = a0 + (a1 - a0) * t, p0.z + (p1.z - p0.z) * t
        r = max(r0 + (r1 - r0) * t, max(hull_r(z + dz, a) for dz in (-CORD_R, 0, CORD_R)) + CORD_R + ACROSS_CLEAR)   # the cord's own height: the brief's slanting hip cord
        pts.append(Vector((r * math.cos(a), CY + r * math.sin(a), z)))
    return pts


def resample(pts, step=.004):
    arc = np.r_[0, np.cumsum([(b - a).length for a, b in zip(pts, pts[1:])])]
    n = max(int(arc[-1] / step), 2)
    P = np.array([tuple(p) for p in pts])
    return [Vector([float(np.interp(s, arc, P[:, k])) for k in range(3)]) for s in np.linspace(0, arc[-1], n + 1)]


SASH = ml.Part()
# her right hip: from inside the front channel's right end, taut over the open hip, into the back channel's right end
span_r = inside(FRONT, 1, CORD_IN) + across(front_r[1], back_r[1])[1:-1] + inside(BACK, 0, CORD_IN)[::-1]
SASH.extend(kl.cord(resample(span_r), CORD_R, tag=4))
# her left hip: both ends, from inside their channels, to a knot in the middle of the opening, tied in a bow
mid_a = (back_l[0] + front_l[0]) / 2
zk = (back_l[1].z + front_l[1].z) / 2
rk = hull_r(zk, mid_a) + CORD_R * 1.9 + ACROSS_CLEAR
KNOT = Vector((rk * math.cos(mid_a), CY + rk * math.sin(mid_a), zk))
OUTW = Vector((math.cos(mid_a), math.sin(mid_a), 0))
SIDE_DIR = Vector((-math.sin(mid_a), math.cos(mid_a), 0))         # along the cord, toward the front
for path in (inside(FRONT, 0, CORD_IN) + across(front_l[1], KNOT, 12)[1:],
             inside(BACK, 1, CORD_IN) + across(back_l[1], KNOT, 12)[1:]):
    path[-1] = KNOT
    SASH.extend(kl.cord(resample(path), CORD_R, tag=4))


def place(q, lift):
    """A bow's point on the tape line under it, `lift` further out."""
    a = ang(q)
    r = hull_r(q.z, a) + CORD_R + .0005 + lift
    return Vector((r * math.cos(a), CY + r * math.sin(a), q.z)), Vector((math.cos(a), math.sin(a), 0))


SKIRT_TREE = BVHTree.FromPolygons(THICK_PART.verts, THICK_PART.faces)


def tail(dx, length, step=.004):
    """A tail hangs from the knot: plumb where nothing is under it, lying on the tape line (body, brief) or on the skirt
    where they reach it, the cord's radius out."""
    start = KNOT + SIDE_DIR * dx - Vector((0, 0, CORD_R * 1.5))
    pts, run, prev = [KNOT + SIDE_DIR * dx * .3], 0.0, None
    q = start.copy()
    while run < length:
        a = ang(q)
        r_need = hull_r(q.z, a) + CORD_R + .0006
        d = Vector((math.cos(a), math.sin(a), 0))
        hit = SKIRT_TREE.ray_cast(Vector((0, CY, q.z)) + d * .40, -d, .40)
        if hit[0] is not None and Vector((hit[0].x, hit[0].y - CY, 0)).length > r_need - CORD_R:
            r_skirt = Vector((hit[0].x, hit[0].y - CY, 0)).length + CORD_R + .0006
            r_need = max(r_need, r_skirt)
        rq = Vector((q.x, q.y - CY, 0)).length
        if rq < r_need:
            q = Vector((r_need * math.cos(a), CY + r_need * math.sin(a), q.z))
        if prev is not None:
            run += (q - prev).length
        pts.append(q.copy())
        prev = q.copy()
        q = q - Vector((0, 0, step))
    return pts


bow = kl.bow(KNOT, OUTW, SIDE_DIR, CORD_R, loop=BOW_LOOP, rise=.15, lift=.002, tails=(), tag=4, place=place,
             ends_in_knot=True)
SASH.extend(bow)
for dx, length in zip((-.004, .004), TAILS):
    pts = resample(tail(dx, length), .003)
    end = pts[-1]
    a = ang(end)
    knot_c = end + Vector((0, 0, CORD_R * 2.2)) + Vector((math.cos(a), math.sin(a), 0)) * CORD_R   # the overhand knot, its tuft below it
    tip = end - Vector((0, 0, .008))
    a = ang(tip)
    rr = max(Vector((tip.x, tip.y - CY, 0)).length, hull_r(tip.z, a) + CORD_R + .0006)
    tip = Vector((rr * math.cos(a), CY + rr * math.sin(a), tip.z))
    SASH.extend(kl.cord([KNOT + (pts[0] - KNOT) * .3] + pts + [tip], CORD_R * .95, tag=4, tip=.8))
    SASH.extend(ml.sphere(knot_c, CORD_R * 1.9, n=12, m=8, tag=4))
out(f"sash: knot at her left hip, {math.degrees(mid_a):.0f} deg, pack z {100 * zk + .68:.1f} cm; {len(SASH.faces)} faces")

# --- keep the first skirt, hidden ----------------------------------------------------------------------------------------
old = bpy.data.collections.get("v1_KN_Skirt")
if old is None:
    old = bpy.data.collections.new("v1_KN_Skirt")
    bpy.context.scene.collection.children.link(old)
for n in OLD:
    o = bpy.data.objects.get(n)
    if o is None:
        continue
    if "v1_" + n in bpy.data.objects:                              # a rerun: the old pieces are already kept
        bpy.data.objects.remove(o)
        continue
    for c in list(o.users_collection):
        c.objects.unlink(o)
    old.objects.link(o)
    o.name = "v1_" + n
    o.hide_render = o.hide_viewport = True
old.hide_render = old.hide_viewport = True

objs = {}
for name, part in (("KN_Skirt", THICK_PART), ("KN_Sash", SASH)):
    o, tris = ml.make_object(name, part, COLL, MAT, tag_attr="KN_Region")
    if name == "KN_Skirt":
        for attr, vals in (("KN_Piece", part.piece), ("KN_Side", part.side)):
            a = o.data.attributes.get(attr) or o.data.attributes.new(attr, "INT", "FACE")
            a.data.foreach_set("value", vals)
        sh = o.data.attributes.get("KN_Shell") or o.data.attributes.new("KN_Shell", "INT", "POINT")
        n = len(SHEET.verts)                                       # 0 the inner face (the drape's own vertices), 1 the outer copy, 2 the lips
        sh.data.foreach_set("value", [0] * n + [1] * n + [2] * (len(part.verts) - 2 * n))
    o.parent = rig
    o.modifiers.new("Armature", "ARMATURE").object = rig
    objs[name] = o
    out(f"{name}: {tris} triangles")

# the proxy: the drape's own sheet (the drawn mesh's inner face, vertex for vertex)
pc = bpy.data.collections.get("KN_ClothProxy")
if pc is None:
    pc = bpy.data.collections.new("KN_ClothProxy")
    bpy.context.scene.collection.children.link(pc)
prox = ml.Part()
prox.verts, prox.faces, prox.tags = [v.copy() for v in SHEET.verts], list(SHEET.faces), list(SHEET.tags)
po, ptris = ml.make_object("KN_Skirt_Proxy", prox, "KN_ClothProxy", MAT, tag_attr="KN_Region")
po.parent = rig
po.modifiers.new("Armature", "ARMATURE").object = rig
po.hide_render = True
pc.hide_render = True
out(f"KN_Skirt_Proxy: {len(prox.verts)} particles, {ptris} triangles")

# --- checks -------------------------------------------------------------------------------------------------------------
meshes = {n: ml.world_mesh(o, True) for n, o in objs.items()}
for n in ("KN_Top", "KN_TopBands", "KN_TopCords", "KN_TopBow", "KN_Brief", "KN_Legging", "KN_LegPiping"):
    meshes[n] = ml.world_mesh(bpy.data.objects[n], True)
own, pairs = ml.crossings(meshes)
out(f"crossings: self {own}; between {pairs}")
for n, o in objs.items():
    off = ml.skin_offsets([o.matrix_world @ v.co for v in o.data.vertices], BT)
    out(f"{n} off the skin: min {off.min():.1f} mm, p5 {np.percentile(off, 5):.1f}, median {np.median(off):.1f}")

if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    out("saved")
