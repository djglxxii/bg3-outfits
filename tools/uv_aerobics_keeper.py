"""Aerobics Instructor Outfit, stage 5 for the widened back keeper (plan §27): UVs for AER_Slider alone.

The keeper was widened to 60 mm to carry the maker's badge (the user, 2026-11-29). This lays out only its faces in the
leotard item's existing 2048 map, in room no other island uses, and leaves every other island where it is, so the
leotard's maps outside the keeper come out as before:
- its outer face over the band (AER_Region 2, create_aerobics_belt.py) is one island at BADGE_TPM, about 10 texels a
  mm (shared/badge/README.md), in its own UV group "badge" so the texture's heights turn into normals at its size;
- the rest of it (the wraps, sides, inside and ends) is smart-projected as before (uv_aerobics_leotard.py) at the
  vinyl's density read from the saved report;
- each island is scaled to its density and put, biggest first, where its box and the margin touch nothing.
The lettering is placed from each texel's 3D position (texture_aerobics_leotard.py), so the islands' turn doesn't
matter. Rerun after uv_aerobics_leotard.py whenever the whole layout is redone (as Sock Hop's --badge), and after
create_aerobics_belt.py --only=AER_Slider.

  blender.cmd --background reference/game/workbench/aerobics.blend --python-exit-code 1
      --python tools/uv_aerobics_keeper.py -- [--save] [--report=<json>] [--layout=<json>]

--report replaces projects/aerobics/review/stage5-uv.json only when given; the texture stage reads that file.
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import uvlib as ul  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
SIZE, MARGIN_PX = 2048, 8                                # as uv_aerobics_leotard.py
GROUPS = ["cloth", "vinyl", "hidden", "badge"]           # uv_aerobics_leotard.GROUPS
PIECES = ["AER_Leotard", "AER_Belt", "AER_Buckle", "AER_Slider"]
UNIQUE = {"AER_Buckle", "AER_Slider"}
KEEPER = "AER_Slider"
SMART_ANGLE = math.radians(45)                           # as the main layout's hardware
BADGE_TPM = 10000                                        # texels a metre: 10 a mm [shared/badge/README.md]
STAGE5 = ROOT / "projects/aerobics/review/stage5-uv.json"
SAVED = json.loads(STAGE5.read_text(encoding="utf-8"))
VINYL_TPM = SAVED["groups"]["vinyl"]["texels_per_m"]
DENSITY = dict(cloth=1.0, vinyl=1.0, hidden=0.3, badge=BADGE_TPM / VINYL_TPM)


def split_spec(o):
    """As uv_aerobics_leotard.split_spec: left faces first, then their mirrors (centres within 3 mm)."""
    if o.name in UNIQUE:
        return (0, 0)
    P = o.data.polygons
    nl = 0
    while nl < len(P) and P[nl].center.x > 0:
        nl += 1
    k = 0
    while (k < nl and nl + k < len(P) and len(P[k].vertices) == len(P[nl + k].vertices)
           and (Vector((-P[k].center.x, P[k].center.y, P[k].center.z)) - P[nl + k].center).length < 0.003):
        k += 1
    assert nl and k == nl and 2 * nl == len(P), f"{o.name}: not built left first and mirrored ({nl}, {k})"
    return nl


objs = [bpy.data.objects[n] for n in PIECES]
SPEC = {o.name: split_spec(o) for o in objs}
for o in objs:
    if isinstance(SPEC[o.name], int):
        P = o.data.polygons
        nl = SPEC[o.name]
        assert all(P[k].center.x > 0 for k in range(nl)) and all(P[nl + k].center.x <= 0 for k in range(nl)), \
            f"{o.name}: not built left first and mirrored"

# ------------------------------------------------------------------------------------- the room the others leave
occ = np.zeros((SIZE, SIZE), bool)                       # row 0 is the top of the map (v = 1)
FACE_GROUP = {}


def fill_tri(a, b, c):
    """Mark the texels whose centres lie in the UV triangle a, b, c (in pixels, y down), and its corners' texels."""
    xs, ys = (a[0], b[0], c[0]), (a[1], b[1], c[1])
    x0, x1 = max(0, int(min(xs))), min(SIZE - 1, int(max(xs)))
    y0, y1 = max(0, int(min(ys))), min(SIZE - 1, int(max(ys)))
    for x, y in zip(xs, ys):
        occ[min(SIZE - 1, max(0, int(y))), min(SIZE - 1, max(0, int(x)))] = True
    if x1 < x0 or y1 < y0:
        return
    yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1] + 0.5
    d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
    if abs(d) < 1e-12:
        return
    w1 = ((xx - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (yy - a[1])) / d
    w2 = ((b[0] - a[0]) * (yy - a[1]) - (xx - a[0]) * (b[1] - a[1])) / d
    occ[y0:y1 + 1, x0:x1 + 1] |= (w1 >= 0) & (w2 >= 0) & (w1 + w2 <= 1)


for o in objs:
    if o.name == KEEPER:
        continue
    me = o.data
    uv = me.uv_layers.active.data
    g = me.attributes["AER_UVGroup"].data
    FACE_GROUP[o.name] = {p.index: GROUPS[g[p.index].value] for p in me.polygons}
    me.calc_loop_triangles()
    for t in me.loop_triangles:
        fill_tri(*((uv[i].uv.x * SIZE, (1 - uv[i].uv.y) * SIZE) for i in t.loops))


def dilate(mask, r):
    """Square dilation by r texels (an integral image: a texel is busy if any texel within r is)."""
    S = np.pad(mask.astype(np.int32), ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    i = np.arange(SIZE)
    lo, hi = np.clip(i - r, 0, SIZE), np.clip(i + r + 1, 0, SIZE)
    return (S[hi][:, hi] - S[lo][:, hi] - S[hi][:, lo] + S[lo][:, lo]) > 0


busy = dilate(occ, MARGIN_PX)
print(f"OUT the other pieces cover {occ.mean() * 100:.1f}% of the map, {busy.mean() * 100:.1f}% with the margin")

# ------------------------------------------------------------------------------------- the keeper's islands
o = bpy.data.objects[KEEPER]
for x in bpy.context.selected_objects:
    x.select_set(False)
bpy.context.view_layer.objects.active = o
o.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
me = o.data
bm = bmesh.from_edit_mesh(me)
bm.faces.ensure_lookup_table()
tag = bm.faces.layers.int.get("AER_Region")
badge_faces = {f.index for f in bm.faces if f[tag] == 2}
assert badge_faces, "no badge face (AER_Region 2): run create_aerobics_belt.py first"
for e in bm.edges:
    e.seam = len({f[tag] for f in e.link_faces}) > 1
for f in bm.faces:
    f.select_set(f.index not in badge_faces)
bmesh.update_edit_mesh(me)
bpy.ops.uv.smart_project(angle_limit=SMART_ANGLE, margin_method="FRACTION", island_margin=0.0, area_weight=0.0,
                         correct_aspect=True, scale_to_bounds=False)
bm = bmesh.from_edit_mesh(me)
bm.faces.ensure_lookup_table()
for f in bm.faces:
    f.select_set(f.index in badge_faces)
bmesh.update_edit_mesh(me)
bpy.ops.uv.unwrap(method="ANGLE_BASED", fill_holes=False, correct_aspect=True, margin=0.0, no_flip=True)

bm = bmesh.from_edit_mesh(me)
bm.faces.ensure_lookup_table()
uvl = bm.loops.layers.uv.active
groups = {f.index: ("badge" if f.index in badge_faces else "vinyl") for f in bm.faces}
isl = ul.islands(bm, list(bm.faces), uvl)
M = o.matrix_world


def area3(f):
    return f.calc_area() * abs(M.determinant()) ** (2 / 3)


def area_uv(f):
    c = [l[uvl].uv for l in f.loops]
    return 0.5 * abs(sum(c[i].x * c[i - 1].y - c[i - 1].x * c[i].y for i in range(len(c))))


placed, info = [], []
order = sorted(isl, key=lambda i: -sum(area_uv(f) for f in i))
for faces in order:
    g = {groups[f.index] for f in faces}
    assert len(g) == 1, "an island mixes the badge face and the rest"
    g = g.pop()
    tpm = BADGE_TPM if g == "badge" else VINYL_TPM
    a3, auv = sum(area3(f) for f in faces), sum(area_uv(f) for f in faces)
    s = tpm / (math.sqrt(auv / a3) * SIZE)                     # UV units a metre now -> wanted
    loops = [l for f in faces for l in f.loops]
    U = np.array([tuple(l[uvl].uv) for l in loops]) * s
    lo = U.min(0)
    U -= lo
    S = np.pad(busy.astype(np.int32), ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    m = MARGIN_PX
    hit = None
    for turn in (False, True):                              # as unwrapped, then a quarter turn
        V = U[:, ::-1] * np.array([1, -1]) if turn else U
        V = V - V.min(0)
        w, h = (int(math.ceil(q * SIZE)) + 1 for q in V.max(0))
        # first fit: the box with the margin all free, on a 2 px grid, top-left first
        for y in range(m, SIZE - h - m, 2):
            x0 = np.arange(m, SIZE - w - m, 2)
            tot = S[y + h + m, x0 + w + m] - S[y - m, x0 + w + m] - S[y + h + m, x0 - m] + S[y - m, x0 - m]
            free = np.flatnonzero(tot == 0)
            if len(free):
                hit = (int(x0[free[0]]), y)
                break
        if hit:
            U = V
            break
    if hit is None:
        if "map" in OPT:
            np.save(OPT["map"], busy)
        raise RuntimeError(f"no room for a {w} x {h} px {g} island")
    x, y = hit
    U += np.array([x / SIZE, 1 - (y + h) / SIZE])
    for l, q in zip(loops, U):
        l[uvl].uv = q
    busy[max(0, y - m):y + h + m, max(0, x - m):x + w + m] = True
    info.append(dict(group=g, faces=len(faces), box_px=[x, y, w, h], texels_per_m=tpm))
bmesh.update_edit_mesh(me)
bpy.ops.object.mode_set(mode="OBJECT")
o.select_set(False)
attr = me.attributes.get("AER_UVGroup") or me.attributes.new("AER_UVGroup", "INT", "FACE")
attr.data.foreach_set("value", [GROUPS.index(groups[i]) for i in range(len(me.polygons))])
FACE_GROUP[KEEPER] = groups
moved, left = ul.unflip(o, SPEC[KEEPER])
for d in info:
    print("OUT keeper island", d)
print(f"OUT keeper: {len(isl)} islands; unflip moved {moved}, flipped after {left}")

INFO = {n: dict(SAVED["pieces"].get(n, {})) for n in PIECES}     # the main layout's notes on the others
INFO[KEEPER] = dict(split=[0, 0], region_seams=sum(1 for e in me.edges if e.use_seam), islands=len(isl),
                    smart_faces=len(me.polygons) - len(badge_faces), badge_faces=len(badge_faces),
                    placed=info, unflip_moves=moved, flipped_after=left, by="tools/uv_aerobics_keeper.py")
report, layout = ul.uv_report(objs, SPEC, FACE_GROUP, SIZE, MARGIN_PX, DENSITY, INFO, label=lambda name: name[4:])
print("OUT report", json.dumps({k: v for k, v in report.items() if k != "pieces"}, indent=1))
if "report" in OPT:
    Path(OPT["report"]).write_text(json.dumps(report, indent=1), encoding="utf-8")
if "layout" in OPT:
    Path(OPT["layout"]).write_text(json.dumps(layout), encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
