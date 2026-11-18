"""Dorothy stage 3b: satin ribbon bands and bows on the stocking welts (original geometry).

Each part is laid out in bow-local coordinates (t along the ribbon toward the front, u up, n off
the stocking), then wrapped around the DOR_Stockings surface, so the band and tails hug the thigh.

Layers, as n off the stocking (mm): band 1.5; knot back wall >= 2.5, sitting on the band; loops
leave the knot's open ends and keep >= 1 mm off the band; tails start gathered inside the knot, leave
through a slit along its bottom, flare and settle onto the stocking at 1.5. Nothing crosses.

  blender.cmd --background reference/game/workbench/dorothy.blend --python-exit-code 1
      --python tools/create_dorothy_stocking_bows.py -- [--save]
"""
import math
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
NAME = "DOR_StockingBows"
MM = 0.001

Z_BAND = 0.740            # ribbon centre: lower half of the welt (0.725-0.770), as in the photo
BAND_W = 12 * MM
BAND_N = 1.5 * MM         # band height above the stocking surface
GAP = 1.0 * MM            # minimum clearance between ribbon layers
PHI_BOW = math.radians(145)  # 0 = back, 90 = outside, 180 = front: the bow sits front-outer
BAND_COLS = 48
# Proportions from the photo: each loop about a third of the thigh's width, tails about 13 cm,
# ending 4 cm above the knee joint so the knee bend doesn't fold them.
KNOT = dict(half_t=7 * MM, a_u=9 * MM, a_n=2.6 * MM, n=5.4 * MM, power=4, sides=16, swell=1.08)
LOOP = dict(t_in=5 * MM, length=50 * MM, n_out=8.5 * MM, thick=6.0 * MM, pinch=0.22, bulge=1.0 * MM,
            h_in=10 * MM, h_out=24 * MM, round_end=0.3, tilt=math.radians(3), segments=24)
TAIL = dict(t0=3.5 * MM, u0=-6.5 * MM, spread=math.radians(10), w0=4 * MM, w1=15 * MM, flare=30 * MM,
            notch=12 * MM, settle=(5 * MM, 32 * MM), ripple=0.4 * MM,
            rows=(0, 1.5, 3, 5, 8, 12, 17, 23, 30, 39, 50, 62, 75, 89, 104, 118, 130))

stock = bpy.data.objects["DOR_Stockings"]
rig = bpy.data.objects["Armature"]
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
sm = stock.matrix_world
s_verts = [sm @ v.co for v in stock.data.vertices]
s_tree = BVHTree.FromPolygons(s_verts, [tuple(p.vertices) for p in stock.data.polygons], all_triangles=False)
X = Vector((1, 0, 0))
BK = Vector((0, -1, 0))


def joint(name):
    return rig.matrix_world @ rig.data.bones[name].head_local


def direction(phi, side):
    return BK * math.cos(phi) + X * (side * math.sin(phi))


def smoothstep(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


_centres = {}


def centre(z, side):
    """Centre of the stocking's horizontal section at height z (iterated centroid of ray hits)."""
    key = (round(z, 4), side)
    if key in _centres:
        return _centres[key]
    sfx = "_L" if side > 0 else "_R"
    hip, knee = joint("Hip" + sfx), joint("Knee" + sfx)
    c = hip.lerp(knee, (hip.z - z) / (hip.z - knee.z))
    c.z = z
    for _ in range(3):
        hits = []
        for k in range(72):
            hit = s_tree.ray_cast(c, direction(math.tau * k / 72, side), 0.3)[0]
            if hit is not None:
                hits.append(hit)
        c = sum(hits, Vector()) / len(hits)
        c.z = z
    _centres[key] = c
    return c


def surf(side, phi, z, n):
    c = centre(z, side)
    d = direction(phi, side)
    hit = s_tree.ray_cast(c, d, 0.3)[0]
    if hit is None:
        raise RuntimeError(f"no stocking surface at phi={math.degrees(phi):.0f} z={z:.3f}")
    return hit + d * n


R_BOW = {}


def local(side, t, u, n):
    """Bow-local (t along the band toward the front, u up from the band centre, n off the stocking) to world."""
    if side not in R_BOW:
        R_BOW[side] = (surf(side, PHI_BOW, Z_BAND, 0) - centre(Z_BAND, side)).length
    return surf(side, PHI_BOW + t / R_BOW[side], Z_BAND + u, n)


def floor_n(u):
    """Lowest n a ribbon layer may take at height u: GAP above the band, or the band's own height elsewhere."""
    return BAND_N + GAP if abs(u) <= BAND_W / 2 + GAP else BAND_N


class Part:
    def __init__(self, faces, name):
        self.f0 = len(faces)
        self.name = name


def build(side, verts, faces, parts):
    def add(p):
        verts.append(p)
        return len(verts) - 1

    # Band all the way round.
    part = Part(faces, "band")
    rows = []
    for u in (-BAND_W / 2, 0.0, BAND_W / 2):
        rows.append([add(surf(side, PHI_BOW + math.tau * j / BAND_COLS, Z_BAND + u, BAND_N)) for j in range(BAND_COLS)])
    for a, b in zip(rows, rows[1:]):
        for j in range(BAND_COLS):
            k = (j + 1) % BAND_COLS
            faces.append((a[j], a[k], b[k], b[j]))
    part.f1 = len(faces)
    parts.append(part)

    # Knot: a boxy tube along t sitting on the band, open at both ends (loops) and along the bottom (tails).
    part = Part(faces, "knot")
    k = KNOT
    slit = k["sides"] // 2                       # the vertex at the bottom of the section is left out
    rings = []
    for t, swell in ((-k["half_t"], 1.0), (0.0, k["swell"]), (k["half_t"], 1.0)):
        ring = []
        for i in range(k["sides"]):
            if i == slit:
                ring.append(None)
                continue
            a = math.tau * i / k["sides"]
            c, s = math.cos(a), math.sin(a)
            su = math.copysign(abs(c) ** (2 / k["power"]), c) * k["a_u"] * swell
            sn = math.copysign(abs(s) ** (2 / k["power"]), s) * k["a_n"] * swell
            ring.append(add(local(side, t, su, k["n"] + sn)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(k["sides"]):
            j = (i + 1) % k["sides"]
            if slit in (i, j):
                continue
            faces.append((a[i], a[j], b[j], b[i]))
    part.f1 = len(faces)
    parts.append(part)

    # Two loops: flattened ribbon tubes (axis along u), pinched inside the knot and puffing outward.
    lp = LOOP
    for sigma in (1, -1):
        part = Part(faces, f"loop{sigma:+d}")
        cols = []
        for i in range(lp["segments"]):
            s = math.tau * i / lp["segments"]
            e = (1 + math.cos(s)) / 2                       # 0 inside the knot, 1 at the loop's far end
            t = sigma * (lp["t_in"] + lp["length"] * e)
            n_c = k["n"] + (lp["n_out"] - k["n"]) * e
            pinch = lp["pinch"] + (1 - lp["pinch"]) * e
            side_sign = 1 if math.sin(s) >= 0 else -1
            n = n_c + lp["thick"] * pinch * math.sin(s)
            # Widest at about 85% of the length, narrowing a little at the fold for a rounded end.
            h = lp["h_in"] + (lp["h_out"] - lp["h_in"]) * e ** 0.6 * (1 - lp["round_end"] * e ** 8)
            lift = abs(t) * math.sin(lp["tilt"])
            col = []
            for u, bulge in ((-h / 2, 0.0), (0.0, lp["bulge"]), (h / 2, 0.0)):
                uu = u + lift
                col.append(add(local(side, t, uu, max(floor_n(uu), n + bulge * side_sign))))
            cols.append(col)
        for i in range(lp["segments"]):
            a, b = cols[i], cols[(i + 1) % lp["segments"]]
            for r in range(2):
                faces.append((a[r], b[r], b[r + 1], a[r + 1]))
        part.f1 = len(faces)
        parts.append(part)

    # Two tails: gathered inside the knot, out through the bottom slit, flaring and settling onto the
    # stocking, with V-cut ends. They diverge enough never to overlap each other.
    tl = TAIL
    for sigma in (1, -1):
        part = Part(faces, f"tail{sigma:+d}")
        alpha = tl["spread"]
        d = (sigma * math.sin(alpha), -math.cos(alpha))
        q = (math.cos(alpha), sigma * math.sin(alpha))
        s0, s1 = tl["settle"]
        rows = []
        for i, s_mm in enumerate(tl["rows"]):
            s = s_mm * MM
            w = tl["w0"] + (tl["w1"] - tl["w0"]) * smoothstep(s / tl["flare"])
            if s <= s0:
                n = k["n"]
            elif s < s1:
                n = BAND_N + (k["n"] - BAND_N) * (1 - smoothstep((s - s0) / (s1 - s0)))
            else:
                n = BAND_N + tl["ripple"] * math.sin(math.pi * (s - s1) / (40 * MM)) ** 2
            last = i == len(tl["rows"]) - 1
            row = []
            for f in (-0.5, 0.0, 0.5):
                along = s - (tl["notch"] * (1 - 2 * abs(f)) if last else 0.0)
                t = sigma * tl["t0"] + d[0] * along + q[0] * f * w
                u = tl["u0"] + d[1] * along + q[1] * f * w
                row.append(add(local(side, t, u, n)))
            rows.append(row)
        for a, b in zip(rows, rows[1:]):
            for r in range(2):
                faces.append((a[r], a[r + 1], b[r + 1], b[r]))
        part.f1 = len(faces)
        parts.append(part)


verts, faces, parts = [], [], []
for side in (1, -1):
    start = len(parts)
    build(side, verts, faces, parts)
    for p in parts[start:]:
        p.side = side

# Drop the knot's unused slit vertices by compacting indices.
used = sorted({i for f in faces for i in f})
remap = {old: new for new, old in enumerate(used)}
verts = [verts[i] for i in used]
faces = [tuple(remap[i] for i in f) for f in faces]


def newell(face):
    n = Vector()
    pts = [verts[i] for i in face]
    for a, b in zip(pts, pts[1:] + pts[:1]):
        n += Vector(((a.y - b.y) * (a.z + b.z), (a.z - b.z) * (a.x + b.x), (a.x - b.x) * (a.y + b.y)))
    return n


# Orient each part outward: away from the leg for the band and tails; for the tubes, the face
# furthest from the leg must point away from it.
FLAT = Vector((1, 1, 0))
for p in parts:
    pf = range(p.f0, p.f1)
    c = centre(Z_BAND, p.side)
    if p.name == "band" or p.name.startswith("tail"):
        probe = pf[len(pf) // 2]
    else:
        probe = max(pf, key=lambda f: sum(((verts[i] - c) * FLAT).length for i in faces[f]))
    fc = sum((verts[i] for i in faces[probe]), Vector()) / len(faces[probe])
    if newell(faces[probe]).dot((fc - c) * FLAT) < 0:
        for f in pf:
            faces[f] = tuple(reversed(faces[f]))

old = bpy.data.objects.get(NAME)
if old is not None:
    bpy.data.objects.remove(old, do_unlink=True)
mesh = bpy.data.meshes.new(NAME)
mesh.from_pydata([tuple(v) for v in verts], [], faces)
mesh.update()
for poly in mesh.polygons:
    poly.use_smooth = True
obj = bpy.data.objects.new(NAME, mesh)
bpy.data.collections["DOR_Garment"].objects.link(obj)
mesh.materials.append(bpy.data.materials["DOR_Outfit"])

# Provisional UVs (stage 5 lays out the real atlas).
bpy.context.view_layer.objects.active = obj
for o in bpy.context.view_layer.objects:
    o.select_set(o is obj)
mesh.uv_layers.new(name="UVMap")
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.01)
bpy.ops.object.mode_set(mode="OBJECT")

mesh.calc_loop_triangles()
gaps = []
for v in mesh.vertices:
    hit, normal, _, _ = s_tree.find_nearest(v.co)
    gaps.append((v.co - hit).dot(normal) / MM)
print(f"OUT bows verts {len(mesh.vertices)} tris {len(mesh.loop_triangles)} parts {[p.name for p in parts[:6]]}")
print(f"OUT gap to stocking mm min {min(gaps):.2f} max {max(gaps):.2f}")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
