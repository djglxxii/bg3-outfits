"""Harlequin Outfit, Body Type 2 (HUM_M), build 1.0.0.48: the costume's top becomes Larian's "Lady Whitburn" frock coat
(HUM_M_CLT_MiddleClass_Body_A_2), lengthened to the knee, over our trousers and riding boots. The user, 2026-12-10: "go
with knee length V1 and cloth skirts", after the mock-up (tools/whitburn_mock_build.py, approved look
projects/harlequin/review/bt2/whitburn-coat/whitburn-knee-v1-*.png); before that: "forget trying to match the source
directly. I say lower the length of the coat, keep the thematic coloring and diamond patterns where possible. yes keep
our trousers".

  blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/create_harlequin_m_whitburn.py -- [--save]

Route: cut from Larian's garment, changed as little as possible (AGENTS.md, "Building a garment piece").
- 1.0.0.47's top (HQM_Shirt, HQM_Collar, HQM_Waistcoat, HQM_Buttons; HQM_Cravat) moves to the hidden collection
  v1_1047_HQM_Top as v1_1047_<name> (the workbench was backed up to harlequin-m-pre-whitburn.blend first).
- HQM_WBCoat: Whitburn's main mesh minus the coat body: sleeves, cuffs and their buttons, lapels, collar, back yoke,
  shoulder flaps, the long waistcoat and its buttons, the shirt front and collar band, the belt, loops and buckle.
- HQM_WBShell: the coat body, the part the game simulates below the belt (tools/cloth_harlequin_m_whitburn.py): the
  outer shell from the shoulders to the hem, the skirt lining, the back vent's underlap and every binding of the skirt
  (front edges, side slits, hem, vent). Welded as Larian made it, so the held body and the free skirt are one cloth.
- HQM_WBCollar: Whitburn's stand collar (the collar mesh's islands 9-12); her ruffle (islands 0-8) is left out.
- HQM_WBJabot: 1.0.0.47's jabot (Magpie Davys's, HUM_M_CLT_MiddleClass_Body_A_1, thickened by
  tools/fit_harlequin_m_vanilla_cravat.py and passed in game), on the shirt front where the mock-up hung Davys's raw island
  (the two lie 5 mm apart, median), its weights taken again from the shirt front, collar band and stand collar under it.

The lengthening [the 0.50 m hem is the mock-up's, approved]: the skirt islands are cut with new rows in the band Z_LOW
to Z_TOP, spaced ROW apart once stretched (the mock-up's 35 mm rows read as facets), then everything below Z_TOP moves
down by DROP * s(z): s is a smoothstep from 0 at Z_TOP to 1 at Z_LOW, so the surface keeps a continuous slope at both
ends of the band (the mock-up's linear ramp put a crease at each). Each vertex also moves outward by the skirt's own
flare at its angle round the hips (dr/dz of the shell, fitted per 10 degrees and smoothed to its first FLARE_HARMONICS
harmonics round the body, so the flare has no corners between sectors). New vertices take the weights interpolated
along the edge they cut. The hem keeps Larian's curve and moves down rigidly.
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "reference/game/vanilla/ftcc-cravat"
REPORT = ROOT / "reference/game/harlequin-bt2/whitburn-coat/build-1048.json"
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in ARGS if a.startswith("--"))
assert Path(bpy.data.filepath).name == "harlequin-m.blend", bpy.data.filepath
assert (ROOT / "reference/game/workbench/harlequin-m-pre-whitburn.blend").exists(), "back up the workbench first"

HEM0, HEM = 0.666, 0.50              # Whitburn's lowest hem point; the knee length (mock-up, approved)
DROP = HEM0 - HEM
Z_TOP, Z_LOW = 1.08, 0.86            # the stretch band: under the belt, above the highest hem point (0.852) [mock-up's]
ROW = 0.015                          # row spacing after the stretch [mine; the mock-up's 35 mm faceted]
FLARE_HARMONICS = 4                  # [mine] the flare round the hips as a smooth function of the angle
AX = np.array([0.0, -0.01])          # the hips' vertical axis (x, y) [mock-up's: the centre of the hem's box]

P = {}


def put(part, ids):
    for i in ids:
        P[i] = part


# island -> part, Whitburn's main mesh (islands numbered by lowest vertex index); the mock-up's map, checked by eye on
# solo renders of each island (reference/game/harlequin-bt2/whitburn-coat/parts.json)
put("coat_shell", [89, 92, 91, 90])
put("coat_vent_underlap", [155])
put("coat_lining", [156, 158])
put("back_yoke", [53])
put("back_yoke_binding", [54, 55, 56])
put("shoulder_flap", [29, 41])
put("shoulder_flap_trim", [30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52])
put("sleeve", [133, 135, 134, 136])
put("cuff", [19, 24])
put("cuff_binding", [20, 21, 22, 23, 25, 26, 27, 28])
put("cuff_button", list(range(72, 88)))
put("lapel", [105, 125])
put("collar", [106, 126, 93])
put("lapel_binding", [99, 100, 107, 108, 102, 119, 120, 127, 128, 122, 109, 129, 104, 124, 101, 121, 110, 130, 111, 131])
put("front_edge_binding", [103, 123, 112, 132, 94, 113, 160, 167])
put("side_slit_binding", [95, 96, 114, 115, 161, 162, 168, 169])
put("hem_binding", [97, 98, 116, 118, 163, 164, 170, 172])
put("vent_binding", [117, 171, 178, 179])
put("waistcoat", [62, 64, 147, 149])
put("waistcoat_binding", [63, 66, 65, 67, 68, 69, 70, 71, 148, 150, 151, 152, 153, 154])
put("waistcoat_button", list(range(0, 14)) + [177])
put("shirt_front", [61])
put("shirt_collar_band", [57, 58, 59, 60])
put("belt", [140, 141, 142, 144, 145, 146, 139, 143, 157, 159, 165, 166, 173, 174])
put("belt_loop", [137, 138, 175, 176])
put("buckle", [14, 15, 16, 17, 18, 88])
SKIRT = {"coat_shell", "coat_vent_underlap", "coat_lining", "front_edge_binding", "side_slit_binding", "hem_binding",
         "vent_binding"}
STRETCH = SKIRT                      # the parts that reach below Z_TOP and are lengthened
PARTS = sorted(set(P.values()) | {"stand_collar", "jabot"})


def out(*a):
    print("OUT", *a, flush=True)


rig = bpy.data.objects["Armature"]
bones = {b.name for b in rig.data.bones}
rep = {}

# ---------------------------------------------------------------- 1.0.0.47's top, kept hidden
V1 = "v1_1047_HQM_Top"
if V1 not in bpy.data.collections:
    vc = bpy.data.collections.new(V1)
    bpy.context.scene.collection.children.link(vc)
    for cname, names in (("HQM_Top", ("HQM_Shirt", "HQM_Collar", "HQM_Waistcoat", "HQM_Buttons")), ("HQM_Neck", ("HQM_Cravat",))):
        for n in names:
            o = bpy.data.objects[n]
            bpy.data.collections[cname].objects.unlink(o)
            vc.objects.link(o)
            o.name = "v1_1047_" + n
            o.hide_render = True
            o.hide_set(True)
    vc.hide_render = True
    out("1.0.0.47's top moved to", V1, [o.name for o in vc.objects])
for c in ("HQM_Top", "HQM_Neck"):
    for o in list(bpy.data.collections[c].objects):          # a rerun: this script's own pieces
        assert o.name.startswith("HQM_WB"), f"{c} holds {o.name}, not this script's"
        bpy.data.objects.remove(o, do_unlink=True)


# ---------------------------------------------------------------- Larian's meshes
def import_meshes(name):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(SRC / name / f"{name}.gltf"))
    new = [o for o in bpy.data.objects if o not in before]
    keep = {}
    for o in new:
        if o.type == "MESH" and "LOD" not in o.name:
            mw = o.matrix_world.copy()
            o.parent = rig
            o.matrix_parent_inverse.identity()
            o.matrix_world = mw
            for m in list(o.modifiers):
                o.modifiers.remove(m)
            o.modifiers.new("Armature", "ARMATURE").object = rig
            keep[o.name] = o
    for o in new:
        if o.name not in keep:
            bpy.data.objects.remove(o, do_unlink=True)
    return keep


def islands(me):
    bm = bmesh.new()
    bm.from_mesh(me)
    comp = {}
    n = 0
    for v in bm.verts:
        if v.index in comp:
            continue
        st = [v]
        comp[v.index] = n
        while st:
            a = st.pop()
            for e in a.link_edges:
                b = e.other_vert(a)
                if b.index not in comp:
                    comp[b.index] = n
                    st.append(b)
        n += 1
    bm.free()
    return np.array([comp[i] for i in range(len(me.vertices))]), n


wb = import_meshes("HUM_M_CLT_MiddleClass_Body_A_2")
coat = wb["HUM_M_CLT_MiddleClass_Body_A_2_Mesh"]
collar = wb["HUM_M_CLT_MiddleClass_Body_A_2_Collar_Mesh"]
missing = sorted({g.name for o in (coat, collar) for g in o.vertex_groups} - bones)
assert not missing, f"Larian's groups without a bone here: {missing}"
isl, n_isl = islands(coat.data)
assert n_isl == 180, n_isl
assert not set(range(n_isl)) - set(P), sorted(set(range(n_isl)) - set(P))
pa = np.array([PARTS.index(P[int(i)]) for i in isl])
coat.data.attributes.new("HQM_Part", "INT", "POINT").data.foreach_set("value", pa.tolist())


def weld_parts(o, tol=5e-5):
    """Larian's import keeps each UV chart's vertices apart, so a smooth-shaded panel shades each chart alone and reads
    as patches (the first clay of this build). Weld coincident vertices within each part, never across parts (the
    lining lies on the shell, a binding on its panel's edge)."""
    # only vertices whose normals agree: an inner copy wound the other way lies on the same places (a binding's two
    # strips, the waistcoat's inside) and must stay apart
    a = np.zeros(len(o.data.vertices), int)
    o.data.attributes["HQM_Part"].data.foreach_get("value", a)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.verts.ensure_lookup_table()
    bm.normal_update()
    n0 = len(bm.verts)
    kd = KDTree(n0)
    for v in bm.verts:
        kd.insert(v.co, v.index)
    kd.balance()
    target = {}
    for v in bm.verts:
        if v in target:
            continue
        for _, j, _ in kd.find_range(v.co, tol):
            u = bm.verts[j]
            if j != v.index and u not in target and a[j] == a[v.index] and u.normal.dot(v.normal) > 0.5:
                target[u] = v
    bmesh.ops.weld_verts(bm, targetmap=target)
    # a weld can leave a triangle with two corners on one point (two vertices of different parts' strips): such
    # zero-area faces break the glTF read-back (failure-modes.md), so they go
    bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges[:])
    bm.to_mesh(o.data)
    bm.free()
    return n0 - len(o.data.vertices)


rep_weld = weld_parts(coat)
out("welded within parts:", rep_weld, "vertices")
pa = np.zeros(len(coat.data.vertices), int)
coat.data.attributes["HQM_Part"].data.foreach_get("value", pa)
cisl, _ = islands(collar.data)
bm = bmesh.new()
bm.from_mesh(collar.data)
bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[v for v in bm.verts if int(cisl[v.index]) not in (9, 10, 11, 12)], context="VERTS")
bm.to_mesh(collar.data)
bm.free()
collar.data.attributes.new("HQM_Part", "INT", "POINT").data.foreach_set("value", [PARTS.index("stand_collar")] * len(collar.data.vertices))
out("welded the stand collar:", weld_parts(collar), "vertices")

# ---------------------------------------------------------------- the skirt's flare, smooth round the hips
CO = np.array([tuple(coat.matrix_world @ v.co) for v in coat.data.vertices])
shell = (pa == PARTS.index("coat_shell")) & (CO[:, 2] < Z_TOP) & (CO[:, 2] > 0.70)
th = np.arctan2(CO[:, 0] - AX[0], CO[:, 1] - AX[1])
rr = np.hypot(CO[:, 0] - AX[0], CO[:, 1] - AX[1])
slope = np.full(36, np.nan)
for k in range(36):
    s = shell & (((np.degrees(th) + 180) // 10).astype(int) % 36 == k)
    if s.sum() > 6:
        A = np.vstack([CO[s, 2], np.ones(s.sum())]).T
        slope[k] = float(np.clip(-np.linalg.lstsq(A, rr[s], rcond=None)[0][0], 0.0, 0.35))
ok = np.isfinite(slope)
cen = np.radians(np.arange(36) * 10 - 180 + 5)
# least squares in a few harmonics: a smooth periodic flare
Hm = np.column_stack([np.ones(36)] + [f(k * cen) for k in range(1, FLARE_HARMONICS + 1) for f in (np.cos, np.sin)])
coef = np.linalg.lstsq(Hm[ok], slope[ok], rcond=None)[0]


def flare(t):
    t = np.atleast_1d(t)
    h = np.column_stack([np.ones(len(t))] + [f(k * t) for k in range(1, FLARE_HARMONICS + 1) for f in (np.cos, np.sin)])
    return np.clip(h @ coef, 0.0, 0.35)


rep["flare_by_sector"] = {int(round(math.degrees(c))): [None if not o_ else round(float(s), 3), round(float(flare(c)[0]), 3)]
                          for c, s, o_ in zip(cen, slope, ok)}


def sstep(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def moved_z(z):
    """Where a point at height z (rest, Larian's) ends: lowered by DROP * s, s 0 at Z_TOP, 1 at and below Z_LOW."""
    return z - DROP * sstep((Z_TOP - z) / (Z_TOP - Z_LOW))


# rows uniform once stretched: their heights before the stretch, by inverting moved_z on a fine table
zt = np.linspace(Z_LOW - 0.001, Z_TOP + 0.001, 20001)
mz = moved_z(zt)
n_rows = int(math.ceil((Z_TOP - (Z_LOW - DROP)) / ROW)) - 1
final = np.linspace(Z_LOW - DROP, Z_TOP, n_rows + 2)[1:-1]
cuts = np.interp(final, mz, zt)

# ---------------------------------------------------------------- the cuts and the move, on the skirt's islands
me = coat.data
bm = bmesh.new()
bm.from_mesh(me)
pl = bm.verts.layers.int.get("HQM_Part")
ol = bm.verts.layers.int.new("orig")
dl = bm.verts.layers.deform.active
for v in bm.verts:
    v[ol] = 1
skirt_ids = {PARTS.index(n) for n in STRETCH}


def geom():
    gv = [v for v in bm.verts if v[pl] in skirt_ids]
    s = set(gv)
    return gv + [e for e in bm.edges if e.verts[0] in s and e.verts[1] in s] + [f for f in bm.faces if all(v in s for v in f.verts)]


for z in cuts:
    bmesh.ops.bisect_plane(bm, geom=geom(), dist=1e-5, plane_co=(0, 0, float(z)), plane_no=(0, 0, 1))
    todo = [v for v in bm.verts if not v[ol]]
    for v in todo:                                     # a cut's vertex: the part and weights of the edge it splits
        nb = [e.other_vert(v) for e in v.link_edges if e.other_vert(v)[ol]]
        nb = [b for b in nb if abs(b.co.z - z) > 1e-6] or nb
        lo = [b for b in nb if b.co.z < z]
        hi = [b for b in nb if b.co.z > z]
        a, b = (lo[0], hi[0]) if lo and hi else (nb[0], nb[-1])
        t = 0.0 if abs(b.co.z - a.co.z) < 1e-9 else (z - a.co.z) / (b.co.z - a.co.z)
        v[pl] = a[pl]
        w = {}
        for g, x in a[dl].items():
            w[g] = w.get(g, 0) + x * (1 - t)
        for g, x in b[dl].items():
            w[g] = w.get(g, 0) + x * t
        v[dl].clear()
        for g, x in w.items():
            if x > 1e-4:
                v[dl][g] = x
        v[ol] = 1
lowest, moved = 9.0, 0
for v in bm.verts:
    if v[pl] not in skirt_ids or v.co.z >= Z_TOP:
        continue
    z0 = v.co.z
    d = DROP * float(sstep((Z_TOP - z0) / (Z_TOP - Z_LOW)))
    t = math.atan2(v.co.x - AX[0], v.co.y - AX[1])
    dx, dy = v.co.x - AX[0], v.co.y - AX[1]
    r = math.hypot(dx, dy) or 1.0
    o_ = float(flare(t)[0]) * d
    v.co.x += dx / r * o_
    v.co.y += dy / r * o_
    v.co.z -= d
    lowest = min(lowest, v.co.z)
    moved += 1
bm.verts.layers.int.remove(ol)
bm.to_mesh(me)
bm.free()
rep["lengthening"] = dict(hem_target=HEM, hem_reached=round(lowest, 4), drop=round(DROP, 3), band=[Z_LOW, Z_TOP],
                          rows_added=n_rows, row_mm=round(1000 * float(np.diff(final).mean()), 1), moved_verts=moved)
out("lengthened", rep["lengthening"])
# Larian's panels meet at seams whose two edges lie up to a fraction of a millimetre apart; unwelded, each panel shades
# alone and the stretched hips read as patches (the second clay). Weld again, wider, after the cuts: also the slivers a cut leaves beside a vertex of Larian's [2 mm mine]
rep["welded_after_cuts"] = weld_parts(coat, tol=float(OPT.get("weld2", 2e-3)))
out("welded after the cuts:", rep["welded_after_cuts"], "vertices")


def relax_panels(o, passes, factor=0.5):
    """The stretched hips shade in a sawtooth where the cut rows cross Larian's long triangles (the first textured
    renders, 1.0.0.48). Relax the skirt panels' inner vertices, never a vertex on an edge or next to another part. In x
    and y only it did nothing for the sawtooth (it runs along the rows); in all three, 6 passes took the band's 99th
    percentile dihedral angle from 31 to 12 degrees, 15 passes to 11 [mine: 10 passes at half; the cloth script pushes the
    shape back out of the colliders afterwards]."""
    a = np.zeros(len(o.data.vertices), int)
    o.data.attributes["HQM_Part"].data.foreach_get("value", a)
    keep = {PARTS.index(n) for n in ("coat_shell", "coat_lining", "coat_vent_underlap")}
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.verts.ensure_lookup_table()
    vs = [v for v in bm.verts if a[v.index] in keep and HEM + 0.03 < v.co.z < Z_TOP and not v.is_boundary
          and all(a[e.other_vert(v).index] == a[v.index] for e in v.link_edges)]
    for _ in range(passes):
        bmesh.ops.smooth_vert(bm, verts=vs, factor=factor, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.to_mesh(o.data)
    bm.free()
    return len(vs)


rep["relaxed"] = dict(vertices=relax_panels(coat, int(OPT.get("smooth", 10))), passes=int(OPT.get("smooth", 10)))
out("relaxed skirt panels:", rep["relaxed"])
for o in (coat, collar):
    if o.data.has_custom_normals:
        with bpy.context.temp_override(object=o, active_object=o):
            bpy.ops.mesh.customdata_custom_splitnormals_clear()
    o.data.shade_smooth()


# ---------------------------------------------------------------- split into the pieces
def split(src, keep_parts, name):
    o = src.copy()
    o.data = src.data.copy()
    o.name = o.data.name = name
    bpy.context.scene.collection.objects.link(o)
    a = np.zeros(len(o.data.vertices), int)
    o.data.attributes["HQM_Part"].data.foreach_get("value", a)
    keep = {PARTS.index(n) for n in keep_parts}
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if a[v.index] not in keep], context="VERTS")
    bm.to_mesh(o.data)
    bm.free()
    return o


shell_o = split(coat, SKIRT, "HQM_WBShell")
coat_o = split(coat, set(P.values()) - SKIRT, "HQM_WBCoat")
bpy.data.objects.remove(coat, do_unlink=True)
collar.name = collar.data.name = "HQM_WBCollar"

# the jabot: 1.0.0.47's, its weights from the shirt front, collar band and stand collar under it (nearest 4, by 1/d^2)
old = bpy.data.objects["v1_1047_HQM_Cravat"]
jab = old.copy()
jab.data = old.data.copy()
jab.name = jab.data.name = "HQM_WBJabot"
bpy.context.scene.collection.objects.link(jab)
jab.hide_render = False
jab.hide_set(False)
src_pts, src_w = [], []
for o, parts in ((coat_o, ("shirt_front", "shirt_collar_band")), (collar, ("stand_collar",))):
    a = np.zeros(len(o.data.vertices), int)
    o.data.attributes["HQM_Part"].data.foreach_get("value", a)
    gn = {g.index: g.name for g in o.vertex_groups}
    for v in o.data.vertices:
        if PARTS[a[v.index]] in parts:
            src_pts.append(o.matrix_world @ v.co)
            src_w.append({gn[g.group]: g.weight for g in v.groups if g.weight > 0})
kd = KDTree(len(src_pts))
for i, p in enumerate(src_pts):
    kd.insert(p, i)
kd.balance()
jw, jd = [], []
for v in jab.data.vertices:
    p = jab.matrix_world @ v.co
    acc, tot = {}, 0.0
    hits = kd.find_n(p, 4)
    jd.append(hits[0][2])
    for _, i, d in hits:
        k = 1.0 / max(d, 1e-4) ** 2
        tot += k
        for g, x in src_w[i].items():
            acc[g] = acc.get(g, 0) + x * k
    items = sorted(((g, x / tot) for g, x in acc.items() if x / tot >= 0.01), key=lambda gx: -gx[1])[:4]
    s = sum(x for _, x in items)
    jw.append({g: x / s for g, x in items})
for vg in list(jab.vertex_groups):
    jab.vertex_groups.remove(vg)
groups = {}
for i, w in enumerate(jw):
    for g, x in w.items():
        if g not in groups:
            groups[g] = jab.vertex_groups.new(name=g)
        groups[g].add([i], x, "REPLACE")
if "HQM_Part" not in jab.data.attributes:
    jab.data.attributes.new("HQM_Part", "INT", "POINT")
jab.data.attributes["HQM_Part"].data.foreach_set("value", [PARTS.index("jabot")] * len(jab.data.vertices))
rep["jabot_source_mm_p50_max"] = [round(1000 * float(np.median(jd)), 1), round(1000 * float(max(jd)), 1)]

mat = bpy.data.materials.get("HQM_Suit")
for o, cname in ((coat_o, "HQM_Top"), (shell_o, "HQM_Top"), (collar, "HQM_Neck"), (jab, "HQM_Neck")):
    for c in list(o.users_collection):
        c.objects.unlink(o)
    bpy.data.collections[cname].objects.link(o)
    if o is not jab:
        o.data.materials.clear()
        o.data.materials.append(mat)
        for p in o.data.polygons:
            p.material_index = 0
    for m in [m for m in o.modifiers if m.type == "ARMATURE"]:
        m.object = rig
    o["part_names"] = PARTS
    lp = o.data.ls_properties
    lp.rigid, lp.cloth, lp.cloth_physics, lp.lod, lp.lod_distance, lp.export_order = False, False, False, 0, 0.0, 0
    rep[o.name] = dict(verts=len(o.data.vertices), tris=sum(len(p.vertices) - 2 for p in o.data.polygons),
                       unweighted=sum(1 for v in o.data.vertices if not v.groups))
    out(o.name, rep[o.name])
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(rep, indent=1), encoding="utf-8")
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    out("saved", bpy.data.filepath)
