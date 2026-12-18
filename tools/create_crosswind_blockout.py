"""Crosswind Outfit: rough block-out of every garment (reference-pack workflow, step 6).

Plain shells at the heights read off the approved views (projects/crosswind/reference/pack/front-readings.md;
pieces.json v6), to check what the pictures can't show: how far the open jacket stands off the leotard, where the
forward pouches sit against the hanging hands, and how the thigh straps' U lies on the leg. Not garments: no
thickness, no skinning, no construction. Nothing is saved without --save. After tools/create_santa_enchantress_blockout.py.

  tools/bin/blender.cmd --background reference/game/workbench/crosswind.blend --python-exit-code 1
      --python tools/create_crosswind_blockout.py [--python tools/refpack_clay.py] -- [--save] [--clay-...]

Blender axes: x side (+x is her left: the workbench is mirror-handed), +y front, z up, metres above the sole.
Angles: 0 at the front, 90 at +x (her left), 180 the back. [pack] = read off the views, [mine] = my choice.
- hull shells (jacket, belt): per height, the convex hull of the torso's slice, so cloth bridges hollows.
- skin shells (leotard, leggings, collar, gloves, cuffs, sleeves, boots, knit): the body's faces pushed out along normals.
- objects (pouches, thigh straps): boxes and a ribbon at their real sizes, set on the belt and the leg.
"""
import math
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
DTH = 3.0
# [pack] heights, m
COLLAR = (1.52, 1.575)                       # body mesh ends at the neck; collar read 152-159.5
CUTOUT = (1.16, 1.305)                       # waist cutouts, her sides
CUT_TH = (55.0, 125.0)                       # cutout from the side's front to its back, degrees off the front [mine, from front and back views]
CROTCH_TOP = 1.13
J_TOP, J_HEM_F, J_HEM_B = 1.46, 1.23, 1.255  # jacket from the shoulder line; hem band bottom front 123, back 125.5
J_OPEN, J_OFF = 22.0, 0.012                  # open front, half-angle at the hem [pack: front gap]; off the hull [mine]
BELT = (1.09, 1.135, 0.004)                  # [pack: back 108.5-113.5, sides 110-114]; off the leggings [pieces v5]
POUCH = dict(z=(1.055, 1.15), w=0.110, d=0.030, th=135.0)  # [pack: sides 105.5-115]; centre angle off the front [the user: back of the hip, after the loop check]
for a in ARGS:                               # variants for the loop check: --pouch-th=90 --pouch-d=0.018
    if a.startswith("--pouch-th="):
        POUCH["th"] = float(a.split("=")[1])
    if a.startswith("--pouch-d="):
        POUCH["d"] = float(a.split("=")[1])
STRAP = dict(w=0.025, front_th=24.0, back_th=172.0, low=0.89, top=1.10, off=0.004)  # [pack: U to 88-90.5]; ends [pieces v5]
LEGGINGS = (0.24, 1.135)                     # into the boot to under the belt
BOOT, KNIT, BAND = (-0.01, 0.295, 0.005), (0.255, 0.34, 0.008), (0.255, 0.295, 0.009)  # [pack]
SLEEVE_END, GAUNTLET, CUFF = 0.185, 0.110, (0.0, 0.060)  # along the forearm from the wrist [pieces v5]

body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
rig = bpy.data.objects["Armature"]
for ob in bpy.data.objects:
    if ob.name.endswith("_LOD1"):
        ob.hide_render = ob.hide_viewport = True
dg = bpy.context.evaluated_depsgraph_get()
me = body.evaluated_get(dg).to_mesh()
BP = [body.matrix_world @ v.co for v in me.vertices]
BN = [(body.matrix_world.to_3x3() @ v.normal).normalized() for v in me.vertices]
FACES = [tuple(p.vertices) for p in me.polygons]
tree = BVHTree.FromPolygons(BP, FACES)
WRIST = rig.matrix_world @ rig.data.bones["Wrist_L"].head_local
ELBOW = rig.matrix_world @ rig.data.bones["Elbow_L"].head_local
SHOULDER = rig.matrix_world @ rig.data.bones["Shoulder_L"].head_local
FORE = (ELBOW - WRIST).normalized()


def make(name, verts, faces):
    old = bpy.data.objects.get(name)
    if old:
        bpy.data.objects.remove(old)
    m = bpy.data.meshes.new(name)
    m.from_pydata([tuple(v) for v in verts], [], faces)
    m.update()
    ob = bpy.data.objects.new(name, m)
    bpy.context.scene.collection.objects.link(ob)
    print(f"OUT {name}: {len(faces)} faces")
    return ob


def ang(x, y):
    return abs(math.degrees(math.atan2(x, y)))   # 0 front .. 180 back, either side


# ---- hull shells -------------------------------------------------------------------------------------------------
def slice_pts(z, xmax):
    pts = []
    for th in np.arange(0, 360, 2.0):
        d = Vector((math.sin(math.radians(th)), math.cos(math.radians(th)), 0))
        hit = tree.ray_cast(Vector((0, 0, z)), d, 0.40)
        if hit[0] is not None and abs(hit[0].x) < xmax:
            pts.append((hit[0].x, hit[0].y))
    return pts, (float(np.mean([p[1] for p in pts])) if pts else 0.0)


def hull(pts):
    pts = sorted(set(pts))

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def hull_r(h, cy, th):
    d = (math.sin(math.radians(th)), math.cos(math.radians(th)))
    best = 0.0
    for i in range(len(h)):
        a, b = h[i], h[(i + 1) % len(h)]
        ex, ey = b[0] - a[0], b[1] - a[1]
        den = d[0] * ey - d[1] * ex
        if abs(den) < 1e-12:
            continue
        t = (a[0] * ey - (a[1] - cy) * ex) / den
        u = (a[0] * d[1] - (a[1] - cy) * d[0]) / den
        if t > 0 and -1e-9 <= u <= 1 + 1e-9:
            best = max(best, t)
    return best


TH = np.arange(0, 360, DTH)
nk = len(TH)


def ring_grid(Z, xmax):
    R, C = [], []
    for z in Z:
        pts, cy = slice_pts(z, xmax)
        h = hull(pts)
        R.append([hull_r(h, cy, t) for t in TH])
        C.append(cy)
    return np.array(R), np.array(C)


def tube(name, Z, R, C, keep):
    V = [(R[i, k] * math.sin(math.radians(TH[k])), C[i] + R[i, k] * math.cos(math.radians(TH[k])), Z[i])
         for i in range(len(Z)) for k in range(nk)]
    F = []
    for i in range(len(Z) - 1):
        for k in range(nk):
            if keep((Z[i] + Z[i + 1]) / 2, (TH[k] + DTH / 2) % 360):
                k2 = (k + 1) % nk
                F.append((i * nk + k, i * nk + k2, (i + 1) * nk + k2, (i + 1) * nk + k))
    used = sorted({v for f in F for v in f})
    idx = {v: n for n, v in enumerate(used)}
    return make(name, [V[v] for v in used], [tuple(idx[v] for v in f) for f in F])


def a360(th):
    return abs(((th + 180) % 360) - 180)


# jacket: hull of the chest (arms out of it), off by J_OFF, open at the front, hem rising to the back
ZJ = np.round(np.arange(J_TOP, J_HEM_F - 0.006, -0.005), 4)
RJ, CJ = ring_grid(ZJ, xmax=0.16)   # the chest without the arm roots [mine]
RJ = np.maximum.accumulate(RJ, axis=0)        # hangs plumb below the bust, never pulls in to the waist


def j_hem(th):
    return J_HEM_F + (J_HEM_B - J_HEM_F) * a360(th) / 180.0


def j_open(z, th):
    return a360(th) < J_OPEN * (0.55 + 0.45 * (J_TOP - z) / (J_TOP - J_HEM_F))


tube("CW_Jacket", ZJ, RJ + J_OFF, CJ, lambda z, th: z >= j_hem(th) and not j_open(z, th))

# belt: hull of the hips
ZB = np.round(np.arange(BELT[1], BELT[0] - 0.0049, -0.005), 4)
RB, CB = ring_grid(ZB, xmax=0.30)
RB = RB + 0.0012 + BELT[2]
tube("CW_Belt", ZB, RB, CB, lambda z, th: True)


# ---- skin shells -------------------------------------------------------------------------------------------------
def centre(f):
    return sum((BP[v] for v in f), Vector()) / len(f)


def skin(name, off, pick):
    F = [f for f in FACES if pick(centre(f))]
    used = sorted({v for f in F for v in f})
    idx = {v: n for n, v in enumerate(used)}
    return make(name, [BP[v] + BN[v] * off for v in used], [tuple(idx[v] for v in f) for f in F])


def fore(p):
    """Distance from the wrist towards the elbow along the forearm (negative: on the hand)."""
    q = Vector((abs(p.x), p.y, p.z))
    return (q - WRIST).dot(FORE)


def is_arm(p):
    return abs(p.x) > 0.17 and p.z > 1.05


def is_leg(p):
    return abs(p.x) > 0.012 and abs(p.x) < 0.25 and p.z < 1.0


def leotard(p):
    if is_arm(p) or p.z > COLLAR[0] or p.z < 0.90:
        return False
    if CUTOUT[0] <= p.z <= CUTOUT[1] and CUT_TH[0] <= ang(p.x, p.y) <= CUT_TH[1]:
        return False
    return p.z >= CROTCH_TOP - 0.20 and not (is_leg(p) and p.z < 0.96)


skin("CW_Leotard", 0.0012, leotard)
skin("CW_Collar", 0.003, lambda p: not is_arm(p) and COLLAR[0] <= p.z <= COLLAR[1])
skin("CW_Leggings", 0.0025, lambda p: not is_arm(p) and LEGGINGS[0] <= p.z <= LEGGINGS[1] and (is_leg(p) or p.z > 0.90))
skin("CW_Sleeves", 0.016, lambda p: is_arm(p) and fore(p) >= SLEEVE_END and abs(p.x) > 0.19)
skin("CW_Gloves", 0.0015, lambda p: is_arm(p) and fore(p) <= GAUNTLET)
skin("CW_WristCuffs", 0.006, lambda p: is_arm(p) and CUFF[0] <= fore(p) <= CUFF[1])
skin("CW_Boots", BOOT[2], lambda p: is_leg(p) and BOOT[0] <= p.z <= BOOT[1])
skin("CW_Knit", KNIT[2], lambda p: is_leg(p) and BOOT[1] <= p.z <= KNIT[1])
skin("CW_BootBands", BAND[2], lambda p: is_leg(p) and BAND[0] <= p.z <= BAND[1])


# ---- objects on the belt and the leg ------------------------------------------------------------------------------
def belt_point(z, th):
    i = int(np.argmin(np.abs(ZB - z)))
    k = int(round(th / DTH)) % nk
    r = RB[i, k]
    return Vector((r * math.sin(math.radians(th)), CB[i] + r * math.cos(math.radians(th)), z))


def box(name, c, tangent, normal, w, h, d):
    up = Vector((0, 0, 1))
    V, F = [], []
    for sx in (-0.5, 0.5):
        for sz in (-0.5, 0.5):
            for sd in (0.0, 1.0):
                V.append(c + tangent * (sx * w) + up * (sz * h) + normal * (sd * d))
    F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return V, F


PV, PF = [], []
for sgn in (1, -1):
    th = POUCH["th"] if sgn > 0 else 360 - POUCH["th"]
    zc = sum(POUCH["z"]) / 2
    c = belt_point(min(zc, BELT[1]), th)
    c.z = zc
    a = belt_point(BELT[0], th + 3)
    b = belt_point(BELT[0], th - 3)
    tangent = (a - b).normalized()
    normal = Vector((c.x, c.y - float(np.mean(CB)), 0)).normalized()
    v, f = box("pouch", c + normal * 0.004, tangent, normal, POUCH["w"], POUCH["z"][1] - POUCH["z"][0], POUCH["d"])
    n0 = len(PV)
    PV += v
    PF += [tuple(i + n0 for i in q) for q in f]
make("CW_Pouches", PV, PF)


def leg_surface(z, th, sgn):
    """The skin of her leg at height z, along angle th from the leg's own axis (x = sgn * 0.09)."""
    o = Vector((sgn * 0.085, 0.0, z))
    d = Vector((sgn * math.sin(math.radians(th)), math.cos(math.radians(th)), 0))
    hit = tree.ray_cast(o + d * 0.30, -d, 0.30)
    return (hit[0], hit[1]) if hit[0] is not None else (None, None)


SV, SF = [], []
for sgn in (1, -1):
    path = []
    for u in np.linspace(0, 1, 41):
        th = STRAP["front_th"] + (STRAP["back_th"] - STRAP["front_th"]) * u
        z = STRAP["top"] - (STRAP["top"] - STRAP["low"]) * math.sin(math.pi * u) ** 0.8
        p, n = leg_surface(z, th, sgn)
        if p is not None:
            path.append((p + n * STRAP["off"], n))
    print(f"OUT strap path sgn {sgn}: x {min(q.x for q, _ in path):.3f}..{max(q.x for q, _ in path):.3f} y {min(q.y for q, _ in path):.3f}..{max(q.y for q, _ in path):.3f} z {min(q.z for q, _ in path):.3f}..{max(q.z for q, _ in path):.3f}")
    n0 = len(SV)
    for i, (p, n) in enumerate(path):
        nxt = path[min(i + 1, len(path) - 1)][0] - path[max(i - 1, 0)][0]
        side = nxt.cross(n).normalized()
        SV += [p + side * STRAP["w"] / 2, p - side * STRAP["w"] / 2]
    SF += [(n0 + 2 * i, n0 + 2 * i + 1, n0 + 2 * i + 3, n0 + 2 * i + 2) for i in range(len(path) - 1)]
    length = sum((path[i + 1][0] - path[i][0]).length for i in range(len(path) - 1))
    print(f"OUT strap {'left' if sgn > 0 else 'right'}: {len(path)} points, {length * 1000:.0f} mm from belt front to belt back")
make("CW_ThighStraps", SV, SF)

# ---- the stand-off this block-out is for -------------------------------------------------------------------------
for z in (1.40, 1.33, 1.28, 1.24):
    i = int(np.argmin(np.abs(ZJ - z)))
    row = []
    for th in (30, 60, 90, 135, 180):
        d = Vector((math.sin(math.radians(th)), math.cos(math.radians(th)), 0))
        hit = tree.ray_cast(Vector((0, CJ[i], ZJ[i])), d, 0.40)
        raw = (hit[0] - Vector((0, CJ[i], ZJ[i]))).length if hit[0] is not None else 0
        row.append(f"{th} deg {1000 * (RJ[i, int(th / DTH)] + J_OFF - raw):3.0f} mm")
    print(f"OUT jacket z {ZJ[i]:.2f}: off the body " + ", ".join(row))
print(f"OUT wrist {tuple(round(v, 3) for v in WRIST)}, forearm {1000 * (ELBOW - WRIST).length:.0f} mm")
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
