"""Sock Hop Outfit: the dress's skirt and the petticoat inside it, for HUM_F (camp body item, projects/sock-hop-dress).
Stages 3c (the skirt) and 3d (the petticoat).

The rough test settled the skirt (docs/validation.md, Sock Hop 1.0.0.1-1.0.0.10): B1's shape and mesh, simulated as it is drawn,
with blue's cloth (spring 500, damping force 500, damping .10; the user: "B9 Blue is it", 2026-11-25), its spring since
lowered to 100: at 500 the idle hands sank into the skirt (1.0.0.11-1.0.0.13; projects/sock-hop-dress/art/cloth.json,
.claude/skills/bg3-outfit-blender/references/cloth.md §6). This is B1 again
(`full_skirt` in tools/create_sock_hop_test.py), with only its top changed: B1 tucked under the test's belt, this one
under the finished belt (tools/create_sock_hop_belt.py, z 1.206-1.265).
- Below the belt: the sheet's outline (5.02 mm a pixel from its waist at z 1.24, front and back views averaged for the
  width, the side views for the depth), 9 mm clear of the skin, 14 folds from the belt down to the hem (18 mm either side
  of the outline there), 84 columns. Each column is held by skinning down to where the skirt's own shape lies outside the
  body's cloth colliders; then two rings 10 mm apart, then 12 rows to the hem, painted to be simulated. Unchanged from B1.
- Under the belt [mine]: from the top's hem (z 1.238) up to z 1.248 the skirt's waistband lies over the top, below it on her
  waist's hull, each row halfway between what is under it (the top, or her hull plus 4 mm) and the belt's inner face. It
  comes out under the belt's lower edge: a row level with the belt's inner face 4 mm under the edge, then B1's outline.
- The hem's lower edge is the petticoat's lace (LOW, z .735, read off the side views); on the sheet the black skirt ends
  about 28 mm above it (5-6 px of lace). That line is the texture's, not the mesh's.

The petticoat (the plan: "white petticoat whose lace is the hem") is the skirt's inside: every face again, wound inward, on
vertices of its own at exactly the skirt's positions. A second cloth would cut through the skirt (the rough test's dense
skirts on proxies all clipped), and the game simulates a cloth mesh's vertices welded by position (docs/windows-workflow.md,
"Cloth settings and proxies"), so the inside should move as the skirt does, on the same particles. It needs a one-sided shader
(CHAR_BASE_AlphaTest, which also cuts the lace's scallops): with the two-sided one, the two faces at one place would fight.
The export then moves it PETTICOAT_INSET inside wherever it is out from under the belt (tools/export_sock_hop.py): exactly
on the skirt it shaded in facets where it swings (1.0.0.11; .claude/skills/bg3-outfit-blender/references/cloth.md §5).
From outside the inside's faces turn away and aren't drawn, and from inside the skirt's. The inside is white tulle with the
lace at its foot; the skirt's outside has the same lace for its last 28 mm (textures, stage 6).

A ring, not mirrored: B1's folds are not symmetric and the poodle is on one side. Columns go round from her left (+x) through
the front. Object SH_Skirt in SH_DressItem, material SH_Dress, face attribute SH_Region 79 outside, 80 inside (the petticoat);
the outside's vertices first, then the inside's in the same order. Colour attribute Col (red 1 where the game simulates, as
the rough test painted it); vertex attribute SH_Held (the held edge's height per column).

  blender.cmd --background reference/game/workbench/sock-hop.blend --python-exit-code 1
      --python tools/create_sock_hop_skirt.py -- [--save]
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
REPORT = Path(OPT.get("report", ROOT / "projects/sock-hop-dress/review/stage3-skirt.json"))
MM = ml.MM
COLL, MAT, ATTR = "SH_DressItem", "SH_Dress", "SH_Region"
TAG, TAG_IN = 79, 80
LACE = 28 * MM              # the lace below the black, on the sheet (5-6 px at 5.02 mm) [sheet]
BODY = "HUM_F_NKD_Body_A_Mesh"

# --- B1, as the rough test built it (tools/create_sock_hop_test.py) -------------------------------------------------------
LOW = .735                  # the lace hem's lower edge [read off the side views]
CLEARANCE = .009            # of the held part over the skin [mine]
FOLD, FOLDS = .018, 14      # folds: depth either side of the outline at the hem, and how many [mine]
GAP = .0                    # the simulated part starts this far outside the colliders [mine]
COLUMNS, UP, BELOW = 84, 8, 12
PX = 5.02e-3
TABLE = np.array([(223, 47, 45, 36, 36), (229, 58, 55, 42, 42), (235, 66, 63, 48, 49), (241, 75, 70, 55, 56),
                  (247, 83, 78, 60, 61), (253, 91, 84, 65, 67), (259, 99, 91, 71, 72), (265, 106, 98, 75, 78),
                  (271, 113, 105, 80, 82), (277, 119, 112, 84, 87), (283, 126, 117, 89, 92), (289, 132, 124, 93, 97),
                  (295, 139, 130, 97, 102), (301, 144, 136, 101, 107), (307, 149, 140, 106, 111), (314.8, 156, 147, 113, 117)], float)
TZ = (.774 + (307 - TABLE[:, 0]) * PX)[::-1]
HALF_W = ((TABLE[:, 1] + TABLE[:, 2]) / 4 * PX)[::-1]
HALF_D = ((TABLE[:, 3] + TABLE[:, 4]) / 4 * PX)[::-1]
B1_TOP = 1.235              # B1's top; its held rows started here
OUT_Z = 1.197               # the first row out from under the belt: B1's outline (the sheet's skirt starts at row 223, z 1.196)

# --- the tuck under the belt [mine] ----------------------------------------------------------------------------------------
TUCK_Z = (1.248, 1.240, 1.232, 1.224, 1.216, 1.2085)   # waistband rows, top first; the belt's lower edge is at z 1.2063
EDGE_Z = 1.2025             # level with the belt's inner face, 3.8 mm under the lowest point of its rounded edge
UNDER_OFF = 4.0 * MM        # under the belt, below the top's hem: her waist's hull plus this
TOP_HEM = 1.2385            # the top reaches down to z 1.238

body = bpy.data.objects[BODY]
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
BV = [body.matrix_world @ v.co for v in body.data.vertices]
BT = BVHTree.FromPolygons(BV, [tuple(p.vertices) for p in body.data.polygons])
BS = ml.BodySections(body)


def bvh(name):
    V, F = ml.world_mesh(bpy.data.objects[name], triangles=True)
    return BVHTree.FromPolygons(V, F, all_triangles=True)


TOP_T, BELT_T = bvh("SH_Top"), bvh("SH_Belt")


def ss(e0, e1, x):
    t = np.clip((np.asarray(x, float) - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def outline(z):
    w, d = np.interp(z, TZ, HALF_W), np.interp(z, TZ, HALF_D)
    c = np.interp(z, [.735, 1.20], [-.002, .0355])
    return w, d, c


def at(a, z):
    """B1's point at angle a (0 her left, pi/2 the front) and height z: the sheet's outline with its folds, 9 mm clear of the
    skin above z 1.0 (the sheet's waist dips into her back there). B1 also tucked in over z 1.15-1.185, under the test's belt."""
    w, d, c = outline(z)
    deep = FOLD * float(np.interp(z, (LOW, 1.0, 1.10, 1.187), (1.0, .62, .34, .0)))
    f = 1 + deep / math.hypot(w * math.cos(a), d * math.sin(a)) * math.sin(FOLDS * a + .6 * math.sin(3 * a))
    x, y = w * f * math.cos(a), d * f * math.sin(a)
    if z > 1.0:
        h = BT.ray_cast(Vector((0, c, z)), Vector((x, y, 0)).normalized(), .3)[0]
        r = math.hypot(x, y)
        g = max(1.0, (math.hypot(h.x, h.y - c) + CLEARANCE) / r) if h else 1.0
        x, y = x * g, y * g
    return x, c + y, z


BODY_BANK = ROOT / "reference/game/vanilla/banks/Shared/Public/Shared/Content/Assets/Characters/Humans/[PAK]_Female_Body/_merged.lsx"
BODY_SET = "36550e8b-4302-b290-954d-626f53ee7c91"


def in_colliders(P):
    """How deep each point lies inside the body's own cloth colliders, the body standing (negative outside)."""
    import anim_poses as ap
    import cloth_colliders as cc
    from cloth_cover import margin
    skel = ap.Skeleton("HUM_F")
    spheres = cc.read_bank(BODY_BANK)[BODY_SET]["spheres"]
    where = {q["name"]: ((skel.bind[q["bone"]] @ np.array([*q["position"], 1]))[:3], q["radius"]) for q in spheres}
    return margin(np.c_[P[:, 0], P[:, 2], -P[:, 1]], [(where[a["name"]], where[(b or a)["name"]]) for a, b in cc.capsules(spheres)])


# ================================================================================================ B1's held edge
angle = 2 * np.pi * np.arange(COLUMNS) / COLUMNS
zs = np.arange(LOW, B1_TOP - .039, .005)
P = np.array([at(a, z) for z in zs for a in angle])
ok = np.cumprod((in_colliders(P) < -GAP).reshape(len(zs), COLUMNS), axis=0).astype(bool)   # from the hem up
edge = np.where(ok, zs[:, None], 0).max(0)
k = max(1, round(COLUMNS / 28))                               # smooth round the body, never upwards
low = np.min([np.roll(edge, i) for i in range(-k, k + 1)], axis=0)
for _ in range(3 * k):
    low = (np.roll(low, 1) + 2 * low + np.roll(low, -1)) / 4
edge = np.minimum(low, edge)
print(f"OUT held to z {edge[COLUMNS // 4]:.3f} in front, {edge[3 * COLUMNS // 4]:.3f} at the rear, {edge.min():.3f}..{edge.max():.3f} round")

# ================================================================================================ rows
lower = np.array([np.r_[np.linspace(OUT_Z, e, UP + 1), e - .010, np.linspace(e - .020, LOW, BELOW + 1)] for e in edge]).T
rings = [[Vector(at(a, z)) for a, z in zip(angle, r)] for r in lower]
# each column keeps its direction from the axis up into the waistband
dirs = []
for p in rings[0]:
    c = outline(OUT_Z)[2]
    dirs.append(Vector((p.x, p.y - c, 0.0)).normalized())


def hull_r(z, c, d):
    return ml.ray_poly((0.0, c), (d.x, d.y), BS.hull(z, 0.2))


def cast(tree, o, d):
    h = tree.ray_cast(o, d, 0.3)[0]
    return (h - o).length if h else None


gaps = {"under": [], "belt": []}
tuck = []
for z in TUCK_Z:
    c = outline(z)[2]
    ring = []
    for d in dirs:
        o = Vector((0.0, c, z))
        under = hull_r(z, c, d) + UNDER_OFF
        if z > TOP_HEM:
            rt = cast(TOP_T, o, d)
            under = max(under, rt) if rt else under
        rb = cast(BELT_T, o, d)
        r = (under + rb) / 2
        gaps["under"].append(r - under)
        gaps["belt"].append(rb - r)
        ring.append(o + d * r)
    tuck.append(ring)
# out under the belt's edge: level with its inner face there
c = outline(EDGE_Z)[2]
ring = []
for d in dirs:
    o = Vector((0.0, c, EDGE_Z))
    ring.append(o + d * cast(BELT_T, Vector((0.0, c, 1.2075)), d))
tuck.append(ring)
rings = tuck + rings
n_rows = len(rings)
first_free = len(tuck) + UP + 2          # B1 painted from the row 20 mm under the held edge (up + 2 in its own rows)

# ================================================================================================ mesh
V = [p for r in rings for p in r]
F = [(i * COLUMNS + k, i * COLUMNS + (k + 1) % COLUMNS, (i + 1) * COLUMNS + (k + 1) % COLUMNS, (i + 1) * COLUMNS + k)
     for i in range(n_rows - 1) for k in range(COLUMNS)]
# one winding for all: outward on a quad at the front
q = F[(len(tuck) + 2) * COLUMNS + COLUMNS // 4]
cen = sum((V[i] for i in q), Vector()) / 4
if ml.newell(V, q).dot(Vector((cen.x, cen.y - outline(cen.z)[2], 0))) < 0:
    F = [tuple(reversed(f)) for f in F]
part = ml.Part()
part.add(V, F, [TAG] * len(F))
part.add([v.copy() for v in V], [tuple(reversed(f)) for f in F], [TAG_IN] * len(F))     # the petticoat: the inside
obj, tris = ml.make_object("SH_Skirt", part, COLL, MAT, tag_attr=ATTR)
obj["sh_stage"] = "3d"
obj["sh_lace_mm"] = LACE / MM
me = obj.data
red = np.tile((np.arange(len(V)) // COLUMNS >= first_free).astype(float), 2)
cols = np.zeros((len(me.loops), 4), np.float32)
vi = np.empty(len(me.loops), np.int32)
me.loops.foreach_get("vertex_index", vi)
cols[:, 0], cols[:, 3] = red[vi], 1
ca = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
ca.data.foreach_set("color", cols.ravel())
me.color_attributes.active_color = ca
me.color_attributes.render_color_index = me.color_attributes.find(ca.name)
held = me.attributes.new("SH_Held", "FLOAT", "POINT")
held.data.foreach_set("value", np.tile(edge, 2 * n_rows).astype(np.float32))
if hasattr(me, "ls_properties"):
    me.ls_properties.cloth = True

# ================================================================================================ the gate
names = ("SH_Skirt", "SH_Belt", "SH_Buckle", "SH_Top", "SH_Collar")
mw = {n_: ml.world_mesh(bpy.data.objects[n_], triangles=True) for n_ in names}
own, between = ml.crossings(mw)
print("OUT self crossings", own, "between", {"%s/%s" % k_: v for k_, v in between.items()})
SKIN = BVHTree.FromPolygons(*ml.world_mesh(body, triangles=True), all_triangles=True)
cross_body = len(BVHTree.FromPolygons(*mw["SH_Skirt"], all_triangles=True).overlap(SKIN))
print("OUT skirt crossing the body", cross_body)
so = ml.skin_offsets(V, SKIN).reshape(n_rows, COLUMNS)
print("OUT skirt off the skin mm: waistband min %.2f, coming out min %.2f, held below min %.2f" % (
    so[:len(TUCK_Z)].min(), so[len(TUCK_Z):len(TUCK_Z) + 2].min(), so[len(tuck):first_free].min()))
belt_clear = ml.clearance(V[:len(tuck) * COLUMNS + COLUMNS], ml.tree_any(*ml.world_mesh(bpy.data.objects["SH_Belt"]))[0])[0]
top_clear = ml.clearance(V[:2 * COLUMNS], ml.tree_any(*ml.world_mesh(bpy.data.objects["SH_Top"]))[0])[0]
print("OUT waistband: to the top %.2f mm, to the belt %.2f mm (nearest vertex); halfway gaps under %.2f-%.2f, belt %.2f-%.2f mm" % (
    top_clear, belt_clear, min(gaps["under"]) / MM, max(gaps["under"]) / MM, min(gaps["belt"]) / MM, max(gaps["belt"]) / MM))
info = dict(tris=tris, verts=2 * len(V), columns=COLUMNS, rows=n_rows, painted_places=int(red.sum()) // 2,
            inside="every face again, wound inward, on its own vertices at the same places (the petticoat)",
            held_edge=dict(front=round(float(edge[COLUMNS // 4]), 3), rear=round(float(edge[3 * COLUMNS // 4]), 3),
                           min=round(float(edge.min()), 3), max=round(float(edge.max()), 3)),
            crossings_self=own, crossings_between={"%s/%s" % k_: v for k_, v in between.items()}, crossings_body=cross_body,
            waistband_mm=dict(to_top=round(top_clear, 2), to_belt=round(belt_clear, 2),
                              skin_min=round(float(so[:len(TUCK_Z)].min()), 2)))
same = max((obj.data.vertices[i].co - obj.data.vertices[i + len(V)].co).length for i in range(len(V)))
print("OUT verts", 2 * len(V), "tris", tris, "painted", int(red.sum()), "(each place twice); inside off the outside by %.1e m" % same)
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(info, indent=1) + "\n", encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
