"""Y2K Street Outfit, jeans-and-sneakers test build (projects/y2k/review/stage1-plan.md §10 Q1): crude block-out.

Not the item's art. It is only to learn in game whether trousers draw from the camp-shoes slot, whether the body masks
hide the legs without holes, how the hands sit against the wide legs and what the legs do when they pass. The real
pieces are modelled at stages 3a-3d.

- Jeans: a lofted hip off ray-cast body rings plus one superellipse tube a leg (the sheet's widths at 4.59 mm/px),
  united, voxel-remeshed and decimated; caps removed. Against the stage 1 block-out the waistband is raised so it covers
  the Thighs region's top edge (front z 1.089, sides 1.135, back 1.129 [measured]), and the outer thigh is slimmed at
  z 0.75-0.92, where the hands hang. The cargo pockets are 11 mm bumps. All sizes are [mine] from the plan.
- Weights: the leg takes the body's mean weights at its height (so a ring bends as one and uses the body's own twist
  bones), smoothed over +-40 mm; the hip copies the body under it and the two blend over z 0.92-1.03.
- Sneakers: the Aerobics outfit's own high-tops (its uppers, soles, laces, tongues) as a stand-in, so `feet` can be
  masked. `shins` stays drawn (an open hem would show a hollow leg).
- Flat 512 maps: grey denim (Cloth_Primary), white uppers (Leather_Primary), taupe soles (Leather_Secondary).

Run on aerobics.blend (body, rig and the sneakers). The workbench is never saved; the result goes to
reference/game/workbench/y2k-jeans-test.blend:
  blender.cmd --background reference/game/workbench/aerobics.blend --python-exit-code 1
      --python tools/create_y2k_jeans_test.py -- [--poses <folder>] [--save] [--textures]
Retired: the real item replaced this build at stages 3-7, and tools/export_y2k.py no longer exports it. Don't run it with
--textures: that writes flat maps over the real ones.
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
POSES = Path(ARGS[ARGS.index("--poses") + 1]) if "--poses" in ARGS else None
PROJECT = ROOT / "projects/y2k-jeans"
OUT_BLEND = ROOT / "reference/game/workbench/y2k-jeans-test.blend"
COLLECTION = "Y2K_JeansTest"
SHOE_CLEAR = 0.003
SHOES = {"AER_SneakerUpper": "upper", "AER_SneakerSole": "sole", "AER_SneakerFacings": "upper",
         "AER_SneakerEyelets": "sole", "AER_SneakerLaces": "upper", "AER_SneakerTongue": "upper"}
# UV blocks (u0, v0, u1, v1), tone (sRGB BM grey), roughness, dye channel, default colour target (sRGB)
PARTS = {"jeans": ((.02, .36, .98, .98), .80, .85, "Cloth_Primary", (.47, .50, .53)),
         "upper": ((.02, .02, .30, .30), .90, .55, "Leather_Primary", (.86, .85, .83)),
         "sole": ((.36, .02, .64, .30), .80, .60, "Leather_Secondary", (.66, .60, .54))}
SIZE, CLEAR = 512, (400, 20, 100)         # map size; the clear block's x, y, side

scene = bpy.context.scene
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
rig = bpy.data.objects["Armature"]
rig.data.pose_position = "POSE"
for pb in rig.pose.bones:
    pb.matrix_basis.identity()
BV = np.array([body.matrix_world @ v.co for v in body.data.vertices])
BT = BVHTree.FromPolygons([tuple(v) for v in BV], [tuple(p.vertices) for p in body.data.polygons])


def ss(e0, e1, x):
    t = np.clip((np.asarray(x) - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


# --- shape ----------------------------------------------------------------------------------------------------
def top_z(a):                                             # waistband top by angle (0 = +x side, 90 deg = front)
    s = math.sin(a)
    return 1.151 - .046 * max(s, 0) ** 1.6 + .007 * max(-s, 0) ** 1.6


def hull_ring(z, n, ease):
    c = np.array([0, .005])
    pts = []
    for k in range(72):
        a = 2 * math.pi * k / 72
        d = Vector((math.cos(a), math.sin(a), 0))
        loc = BT.ray_cast(Vector((c[0], c[1], z)) + d * .23, -d, .23)[0]
        if loc is not None:
            pts.append((loc.x, loc.y))
    P = np.array(pts)
    sup = []
    for j in range(72):
        b = 2 * math.pi * j / 72
        u = np.array([math.cos(b), math.sin(b)])
        sup.append((u, ((P - c) @ u).max() + ease(b)))
    out = []
    for k in range(n):
        a = 2 * math.pi * k / n
        d = np.array([math.cos(a), math.sin(a)])
        best = min(h / (u @ d) for u, h in sup if u @ d > .05)
        out.append((c[0] + d[0] * best, c[1] + d[1] * best))
    return out


def loft(rings):
    n = len(rings[0])
    V = [p for r in rings for p in r]
    F = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k)
         for i in range(len(rings) - 1) for k in range(n)]
    return V, F + [tuple(range(n))[::-1], tuple(len(V) - n + k for k in range(n))]


N = 64
hip, cache = [], {}
for zc in np.linspace(0.0, 1.0, 26):
    pts = []
    for k in range(N):
        a = 2 * math.pi * k / N
        z = (1 - zc) * (.815 + .03 * abs(math.cos(a))) + zc * top_z(a)
        zq = round(max(z, .95), 2)
        if zq not in cache:
            t = max(0, min(1, (1.14 - zq) / .19))          # ease grows below the waistband
            cache[zq] = hull_ring(zq, N, lambda b, t=t: .0065 + .014 * t + .012 * t * abs(math.sin(b)))
        x, y = cache[zq][k]
        pts.append((x, y, z))
    hip.append(pts)

KEYS = [  # z, inner x, outer x, back y, front y
    (.92, .009, .202, -.140, .118), (.85, .009, .200, -.144, .122), (.80, .009, .203, -.146, .124),
    (.75, .010, .210, -.148, .125), (.70, .010, .219, -.150, .126), (.56, .011, .228, -.156, .126),
    (.42, .011, .230, -.162, .112), (.32, .012, .232, -.166, .100), (.22, .012, .238, -.176, .098),
    (.185, .011, .240, -.182, .104), (.150, .018, .222, -.164, .094), (.120, .014, .232, -.172, .108),
    (.090, .024, .214, -.152, .100), (.060, .022, .212, -.150, .100), (.030, .026, .204, -.142, .096)]


def leg(side):
    zs = np.array([k[0] for k in KEYS])[::-1]
    tab = np.array([k[1:] for k in KEYS])[::-1]
    rings = []
    for z in np.linspace(.92, .030, 64):
        xi, xo, yb, yf = (np.interp(z, zs, tab[:, j]) for j in range(4))
        cx, cy, rx, ry = (xi + xo) / 2, (yb + yf) / 2, (xo - xi) / 2, (yf - yb) / 2
        pts = []
        for k in range(48):
            a = 2 * math.pi * k / 48
            c, s = math.cos(a), math.sin(a)
            e = 2 / 2.5
            x = cx + rx * math.copysign(abs(c) ** e, c)
            y = cy + ry * math.copysign(abs(s) ** e, s)
            lift = .075 * max(0, (y - cy) / ry) ** 1.5 * max(0, 1 - (z - .03) / .18)
            wob = .004 * math.sin(3 * a + z * 60) * max(0, 1 - abs(z - .13) / .12)
            pts.append((side * (x + wob * c), y + wob * s, z + lift))
        rings.append(pts if side > 0 else pts[::-1])
    return loft(rings)


def add(name, V, F):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, v)) for v in V], [], F)
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    return o


def baked(obj):
    me = bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    obj.modifiers.clear()
    old, obj.data = obj.data, me
    bpy.data.meshes.remove(old)
    return me


objs = [add("hip", *loft(hip))] + [add("leg%d" % s, *leg(s)) for s in (1, -1)]
jeans = objs[0]
jeans.name = "Y2K_JeansTest"
for o in objs[1:]:
    m = jeans.modifiers.new("u", "BOOLEAN")
    m.operation, m.object, m.solver = "UNION", o, "EXACT"
m = jeans.modifiers.new("r", "REMESH")
m.mode, m.voxel_size = "VOXEL", .007
m = jeans.modifiers.new("s", "SMOOTH")
m.factor, m.iterations = .5, 4
me = baked(jeans)
for o in objs[1:]:
    bpy.data.objects.remove(o)
bm = bmesh.new()
bm.from_mesh(me)
bm.normal_update()
kill = [f for f in bm.faces for c in (f.calc_center_median(),)
        if (f.normal.z > .75 and c.z > top_z(math.atan2(c.y, c.x)) - .03) or (f.normal.z < -.6 and c.z < .13)]
bmesh.ops.delete(bm, geom=kill, context="FACES")
# cargo pockets: a bump on the outer thigh, z 0.55-0.80
bm.normal_update()
for v in bm.verts:
    if abs(v.co.x) > .14 and v.normal.x * math.copysign(1, v.co.x) > .5:
        w = float(ss(.545, .560, v.co.z) * ss(.805, .790, v.co.z) * ss(-.105, -.090, v.co.y) * ss(.085, .070, v.co.y))
        v.co.x += math.copysign(.011 * w, v.co.x)
bm.to_mesh(me)
bm.free()
m = jeans.modifiers.new("d", "DECIMATE")
m.ratio = .26
me = baked(jeans)
bm = bmesh.new()
bm.from_mesh(me)
bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges)
loose = [v for v in bm.verts if not v.link_faces]
bmesh.ops.delete(bm, geom=loose, context="VERTS")
# keep the biggest island only (stray bits of a cap)
seen, isles = set(), []
for v in bm.verts:
    if v in seen:
        continue
    st, isle = [v], []
    seen.add(v)
    while st:
        u = st.pop()
        isle.append(u)
        for e in u.link_edges:
            q = e.other_vert(u)
            if q not in seen:
                seen.add(q)
                st.append(q)
    isles.append(isle)
isles.sort(key=len)
print("OUT islands", [len(i) for i in isles])
bmesh.ops.delete(bm, geom=[v for i in isles[:-1] for v in i], context="VERTS")
bmesh.ops.triangulate(bm, faces=bm.faces)
bm.to_mesh(me)
bm.free()

# --- shoes, and clear the hem off them --------------------------------------------------------------------------
shoes = []
for n, part in SHOES.items():
    o = bpy.data.objects[n].copy()
    o.data = o.data.copy()
    o.name = o.data.name = "Y2K_Test_" + n[4:]
    o.modifiers.clear()
    o["part"] = part
    shoes.append(o)
SV, SF = [], []
for o in shoes:
    off = len(SV)
    SV += [tuple(o.matrix_world @ v.co) for v in o.data.vertices]
    SF += [tuple(off + i for i in p.vertices) for p in o.data.polygons]
ST = BVHTree.FromPolygons(SV, SF)
SVA = np.array(SV)


def shoe_axis(p):                                         # out from the shoe's middle line (x .104, y, z)
    s = math.copysign(1, p.x)
    return Vector((p.x - s * .104, (p.y - .02) * .35, max(p.z - .05, 0))).normalized()


bm = bmesh.new()
bm.from_mesh(me)
pushed = 0
for it in range(40):
    moved = 0
    for v in bm.verts:
        if v.co.z > .26:
            continue
        loc, nor, idx, dist = ST.find_nearest(v.co)
        if loc is None:
            continue
        signed = (v.co - loc).dot(nor)
        inside = signed < 0 and dist < .03
        if inside or dist < SHOE_CLEAR:
            v.co += shoe_axis(v.co) * ((dist if inside else 0) + SHOE_CLEAR - (0 if inside else dist) + 5e-4)
            moved += 1
    pushed += moved
    if not moved:
        break
bm.to_mesh(me)
bm.free()
print("OUT hem: %d vertex pushes off the shoes in %d rounds" % (pushed, it + 1))
for p in me.polygons:
    p.use_smooth = True
co = np.array([v.co for v in me.vertices])
print("OUT jeans %d verts, %d tris; x %.3f, y %.3f..%.3f, z %.3f..%.3f" % (
    len(co), len(me.polygons), np.abs(co[:, 0]).max(), co[:, 1].min(), co[:, 1].max(), co[:, 2].min(), co[:, 2].max()))
off = np.array([(Vector(p) - BT.find_nearest(Vector(p))[0]).dot(BT.find_nearest(Vector(p))[1]) for p in co])
hi = co[:, 2] > 1.0
print("OUT hip offsets off the skin (mm): min %.1f median %.1f" % (off[hi].min() * 1000, np.median(off[hi]) * 1000))
for lab, sel in (("front", (np.abs(co[:, 0]) < .03) & (co[:, 1] > 0)), ("side", np.abs(co[:, 0]) > .13),
                 ("back", (np.abs(co[:, 0]) < .03) & (co[:, 1] < 0))):
    print("OUT waistband top", lab, co[sel, 2].max().round(3))

# --- weights ----------------------------------------------------------------------------------------------------
groups = [g.name for g in body.vertex_groups]
BW = np.zeros((len(BV), len(groups)))
for v in body.data.vertices:
    for g in v.groups:
        BW[v.index, g.group] = g.weight
BW /= np.maximum(BW.sum(1, keepdims=True), 1e-9)
zs = np.arange(0.0, 1.06, .01)
leg_table = {}
for side, sg in (("L", 1), ("R", -1)):
    rows = np.full((len(zs), len(groups)), np.nan)
    own = [i for i, n in enumerate(groups) if not n.endswith("_" + ("R" if side == "L" else "L")) and "_%s_" % ("R" if side == "L" else "L") not in n]
    for i, z in enumerate(zs):
        sel = (np.abs(BV[:, 2] - z) < .012) & (BV[:, 0] * sg > .01) & (np.abs(BV[:, 0]) < .26)
        if sel.sum() > 3:
            r = np.zeros(len(groups))
            r[own] = BW[sel].mean(0)[own]
            rows[i] = r / r.sum()
    for j in range(len(groups)):
        c = rows[:, j]
        ok = ~np.isnan(c)
        rows[:, j] = np.interp(zs, zs[ok], c[ok])
    k = np.exp(-.5 * (np.arange(-12, 13) * .01 / .04) ** 2)
    k /= k.sum()
    rows = np.stack([np.convolve(np.pad(rows[:, j], 12, "edge"), k, "valid") for j in range(len(groups))], 1)
    leg_table[side] = rows
W_leg = np.zeros((len(co), len(groups)))
wb = .004 + .05 * ss(.83, .96, co[:, 2])
sx = np.clip((co[:, 0] + wb) / (2 * wb), 0, 1)
sx = sx * sx * (3 - 2 * sx)
for j in range(len(groups)):
    W_leg[:, j] = sx * np.interp(co[:, 2], zs, leg_table["L"][:, j]) + (1 - sx) * np.interp(co[:, 2], zs, leg_table["R"][:, j])
W_hip = np.zeros_like(W_leg)
for i in np.flatnonzero(co[:, 2] > .85):
    loc, nor, idx, dist = BT.find_nearest(Vector(co[i]))
    vs = body.data.polygons[idx].vertices
    d = np.array([1 / max((Vector(BV[q]) - loc).length, 1e-4) for q in vs])
    W_hip[i] = (BW[list(vs)] * (d / d.sum())[:, None]).sum(0)
blend = ss(.92, 1.03, co[:, 2])[:, None]
W = W_leg * (1 - blend) + W_hip * blend
nb = [[] for _ in co]
for e in me.edges:
    a, b = e.vertices
    nb[a].append(b)
    nb[b].append(a)
free = co[:, 2] > .80
for _ in range(12):
    W2 = np.array([W[n].mean(0) if n else W[i] for i, n in enumerate(nb)])
    W = np.where(free[:, None], .5 * W + .5 * W2, W)
order = np.argsort(-W, axis=1)
for i in range(len(co)):
    W[i, order[i, 4:]] = 0
W[W < .004] = 0
W /= W.sum(1, keepdims=True)
for j, n in enumerate(groups):
    sel = np.flatnonzero(W[:, j] > 0)
    if len(sel):
        vg = jeans.vertex_groups.new(name=n)
        for i in sel:
            vg.add([int(i)], float(W[i, j]), "REPLACE")
print("OUT groups", [g.name for g in jeans.vertex_groups])

# --- collection, binding, UVs --------------------------------------------------------------------------------
coll = bpy.data.collections.new(COLLECTION)
scene.collection.children.link(coll)
scene.collection.objects.unlink(jeans)
jeans["part"] = "jeans"
pieces = [jeans] + shoes
for o in pieces:
    coll.objects.link(o)
    o.parent = rig
    o.matrix_parent_inverse = rig.matrix_world.inverted()
    o.modifiers.new("Armature", "ARMATURE").object = rig
    o.hide_render = False
for o in bpy.context.view_layer.objects:
    o.select_set(False)
jeans.select_set(True)
bpy.context.view_layer.objects.active = jeans
me.uv_layers.new(name="UVMap")
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.004)
bpy.ops.object.mode_set(mode="OBJECT")
for o in pieces:
    b = PARTS[o["part"]][0]
    uvs = o.data.uv_layers.active.data
    uv = np.zeros(len(uvs) * 2)
    uvs.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    lo, hi_ = (uv.min(0), uv.max(0)) if o is jeans else (np.zeros(2), np.ones(2))
    uv = (uv - lo) / (hi_ - lo)
    uv = np.array(b[:2]) + uv * (np.array(b[2:]) - np.array(b[:2]))
    uvs.foreach_set("uv", uv.ravel())

# --- crossings ---------------------------------------------------------------------------------------------------
from meshlib import crossings, world_mesh  # noqa: E402
meshes = {o.name: world_mesh(o, triangles=True) for o in pieces}
found = crossings(meshes)
print("OUT crossings", found)
report = {"note": "crude test block-out, not the item's art (projects/y2k/review/stage1-plan.md §10 Q1)",
          "triangles": {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in pieces}}
print("OUT", json.dumps(report))

# --- maps --------------------------------------------------------------------------------------------------------
if "--textures" in ARGS:
    from texlib import CONES, lin, cone_weight, write_png  # noqa: E402
    bm_, nm, pm, msk = (np.zeros((SIZE, SIZE, 4), np.float32) for _ in range(4))
    bm_[:] = (.8, .8, .8, 1)
    nm[:] = (0, .5, 1, .5)
    pm[:] = (0, .8, 1, 1)
    msk[:] = (*CONES["Cloth_Primary"], 1)
    colors = {}
    for name, (b, tone, rough, dye, target) in PARTS.items():
        x0, y0, x1, y1 = (int(round(q * SIZE)) for q in (b[0] - .015, b[1] - .015, b[2] + .015, b[3] + .015))
        bm_[y0:y1, x0:x1, :3] = tone
        pm[y0:y1, x0:x1, 1] = rough
        msk[y0:y1, x0:x1, :3] = CONES[dye]
        colors[dye] = [round(float(c), 4) for c in np.clip(lin(np.array(target)) / (lin(tone) * cone_weight(CONES[dye])), 0, 1)]
    x, y, s = CLEAR
    bm_[y:y + s, x:x + s, 3] = 0
    out = PROJECT / "art/textures"
    out.mkdir(parents=True, exist_ok=True)
    for n, a in (("BM", bm_), ("NM", nm), ("PM", pm), ("MSK", msk)):
        write_png(out / (n + ".png"), a)
    (PROJECT / "art/material.json").write_text(json.dumps({
        "shader": "CHAR_BASE_AlphaTest_2S", "normal_encoding": "bg3-ag",
        "mask_slots": ["Thighs", "knees", "feet", "Underwear_Panties", "Underwear_Panties_Tail", "Private_Parts",
                       "ModestyLeaf"],
        "colors": colors}, indent=2) + "\n", encoding="utf-8")
    print("OUT colours", colors)

if "--save" in ARGS:
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND), copy=True)
    print("OUT saved", OUT_BLEND)

# --- posed renders -----------------------------------------------------------------------------------------------
if POSES:
    import anim_poses as ap
    POSES.mkdir(parents=True, exist_ok=True)
    g = np.zeros(len(BV))
    col = body.data.color_attributes[0]
    if col.domain == "POINT":
        for i, d in enumerate(col.data):
            g[i] = d.color[1]
    else:
        for li, l in enumerate(body.data.loops):
            g[l.vertex_index] = col.data[li].color[1]
    # the region codes are stored linear or sRGB depending on the import: take the reading that finds the thighs
    reads = {"linear": np.round(g * 255),
             "srgb": np.round(np.where(g <= .0031308, 12.92 * g, 1.055 * np.maximum(g, 1e-9) ** (1 / 2.4) - .055) * 255)}
    name = max(reads, key=lambda n: (np.abs(reads[n] - 185) <= 2).sum())
    code = reads[name]
    print("OUT region codes", name, sorted({(int(c), int((code == c).sum())) for c in np.unique(code)}))
    hidden = np.zeros(len(BV), bool)
    for c in (185, 15):                                    # Thighs, knees
        hidden |= np.abs(code - c) <= 2
    feet = (BV[:, 2] < .099) & (np.abs(BV[:, 0]) < .25)
    hidden |= feet & ~(np.abs(code - 36) <= 2)
    show = body.copy()
    show.data = body.data.copy()
    scene.collection.objects.link(show)
    bm = bmesh.new()
    bm.from_mesh(show.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(hidden[v.index] for v in f.verts)], context="FACES")
    bm.to_mesh(show.data)
    bm.free()
    for o in scene.objects:
        o.hide_render = o not in pieces + [show]

    def mat(n, c):
        m = bpy.data.materials.new(n)
        m.diffuse_color = (*c, 1)
        return m

    for o, c in [(show, (.72, .5, .4))] + [(o, {"jeans": (.22, .25, .29), "upper": (.8, .8, .78), "sole": (.5, .42, .34)}[o["part"]]) for o in pieces]:
        o.data.materials.clear()
        o.data.materials.append(mat(o.name, c))
        for p in o.data.polygons:
            p.material_index = 0
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "MATERIAL"
    scene.display.shading.show_cavity = True
    scene.render.resolution_x, scene.render.resolution_y = 520, 900
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "Standard"
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 1.45

    def shoot(tag, d, target=(0, 0, .62)):
        d = Vector(d).normalized()
        cam.location = Vector(target) + d * 4
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = str(POSES / (tag + ".png"))
        bpy.ops.render.render(write_still=True)

    for n, d in dict(front=(0, 1, 0), side=(-1, 0, 0), back=(0, -1, 0), q=(-.7, .7, .15)).items():
        shoot("rest_" + n, d)
    skel = ap.Skeleton("HUM_F")
    for tag, (n, times) in dict(idle=("IDLE_Still_Peace_01", (0, .5)), walk=("LOCO_Walk_F_Peace_01", (0, .25, .5, .75)),
                                run=("LOCO_Run_F_Peace_01", (0, .25, .5, .75))).items():
        an = ap.Animation(ROOT / ("reference/game/anims/HUM_F_Rig_DFLT_%s.dae" % n))
        for j, f in enumerate(times):
            ap.apply(rig, ap.world_deltas(skel, an, an.length * f))
            bpy.context.view_layer.update()
            shoot("%s_%d_front" % (tag, j), (0, 1, 0))
            shoot("%s_%d_q" % (tag, j), (-.75, .65, .12))
            shoot("%s_%d_back" % (tag, j), (.4, -.9, .15))
