"""Santa's Enchantress Outfit: rough block-out of every garment (reference-pack workflow, step 6).

Plain shells at the heights read off the approved four views (projects/santa-enchantress/reference/pack/
front-readings.md; pieces.json v4 stations), to check what the pictures can't show: how far the bustier bridges the
cleavage, how far the skirt stands off the seat and thighs, where the slit falls, and the cuffs' bulk.
Not garments: no thickness, no skinning, no construction. Nothing is saved without --save.

  blender.cmd --background reference/game/workbench/santa-enchantress.blend --python-exit-code 1
      --python tools/create_santa_enchantress_blockout.py [--python tools/refpack_clay.py] -- [--save]
      [--clay-pack=projects/santa-enchantress/reference/pack --clay-out=... --clay-pieces=SE_Bustier,...]

Blender axes: x side (+x is her left: the workbench is mirror-handed), +y front, z up, metres above the sole.
Angles: 0 at the front, 90 at +x (her left), 270 her right. [pack] = read off the views, [mine] = my choice.
Two kinds of shell:
- hull shells (bustier, skirt, belt): per height, the convex hull of the body's slice, so cloth bridges hollows
  (cleavage, the small of the back, between the buttocks); the skirt below its widest point hangs plumb, then flares.
- skin shells (stockings, boots, gloves, choker, cuffs): the body's own faces pushed out along their normals.
"""
import math
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
DTH = 3.0                                       # degrees round [mine]
# bustier [pack: front 146.7 top at the sides, fur V bottom 137.1; hem 120.2 sides, 117.5 centre point]
B_TOP_SIDE, B_DIP, B_HEM_SIDE, B_HEM_PT = 1.452, 0.066, 1.202, 1.175
B_OFF, FUR_B = 0.003, (0.015, 0.015, 0.012)     # cloth off the hull [mine]; fur above edge, below edge, standing off
# skirt [pack: waist 108-110 under the belt, fur hem 86.3-93.6, slit top 99.4 on her right]
S_TOP, S_HEM, S_FUR, SLIT_TOP = 1.100, 0.863, 0.070, 0.994
S_OFF, S_EASE = 0.006, 0.12                     # off the widest body above [mine; skill 4-7 mm]; hem ease [pieces v2]
SLIT_TH, SLIT_GAP = 300.0, 0.050                # slit centre angle (her right front) [pack: front + right views], gap at hem [mine]
BELT = (1.052, 1.102, 0.004)                    # bottom, top [user: 50 mm], off the skirt
LEG = dict(stocking=(0.40, 0.735, 0.0012), band=(0.735, 0.780, 0.008), boot=(-0.01, 0.490, 0.004),
           cuff=(0.423, 0.506, 0.014), strap=(0.371, 0.408, 0.007))   # [pack], offsets [mine]
CHOKER = (1.545, 1.567, 0.002)                  # [pack 155.2-158.5; the body mesh ends at the neck, 157.3]
ARM0, ARM1 = Vector((0.17, 0, 1.42)), Vector((0.72, 0, 1.10))   # shoulder to hand tip in the rest pose [mine, from the views]
GLOVE_D, CUFF_D = 0.144, (0.124, 0.204)        # along the arm from the shoulder: glove top, fur cuff [pack: cuff 130-142]

body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
for ob in bpy.data.objects:
    if ob.name.endswith("_LOD1"):
        ob.hide_render = ob.hide_viewport = True
dg = bpy.context.evaluated_depsgraph_get()
me = body.evaluated_get(dg).to_mesh()
BP = [body.matrix_world @ v.co for v in me.vertices]
BN = [(body.matrix_world.to_3x3() @ v.normal).normalized() for v in me.vertices]
FACES = [tuple(p.vertices) for p in me.polygons]
tree = BVHTree.FromPolygons(BP, FACES)
VZ = np.array([p.z for p in BP])
VX = np.array([p.x for p in BP])
VY = np.array([p.y for p in BP])


def make(name, verts, faces):
    old = bpy.data.objects.get(name)
    if old:
        bpy.data.objects.remove(old)
    m = bpy.data.meshes.new(name)
    m.from_pydata([tuple(v) for v in verts], [], faces)
    m.update()
    ob = bpy.data.objects.new(name, m)
    bpy.context.scene.collection.objects.link(ob)
    return ob


# ---- hull shells -------------------------------------------------------------------------------------------------
def slice_pts(z, inside, xmax=0.30):
    """Body surface points round the torso at height z, and the slice's centre y (the mean of the points, so the
    rings share a smooth axis). inside: rays from the torso's axis outwards, keeping hits within |x| < xmax (the arms
    lie beyond it); else rays from 0.40 m outside inwards (between the legs)."""
    pts = []
    for cy0 in (0.0,):
        for th in np.arange(0, 360, 2.0):
            d = Vector((math.sin(math.radians(th)), math.cos(math.radians(th)), 0))
            o = Vector((0, cy0, z))
            hit = tree.ray_cast(o, d, 0.40) if inside else tree.ray_cast(o + d * 0.40, -d, 0.40)
            if hit[0] is not None and abs(hit[0].x) < xmax:
                pts.append((hit[0].x, hit[0].y))
    cy = float(np.mean([p[1] for p in pts])) if pts else 0.0
    return pts, cy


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
    """Distance from (0, cy) along angle th to the convex polygon h."""
    d = (math.sin(math.radians(th)), math.cos(math.radians(th)))
    best = 0.0
    for i in range(len(h)):
        a, b = h[i], h[(i + 1) % len(h)]
        ex, ey = b[0] - a[0], b[1] - a[1]
        den = d[0] * ey - d[1] * ex
        if abs(den) < 1e-12:
            continue
        t = ((a[0]) * ey - (a[1] - cy) * ex) / den
        u = ((a[0]) * d[1] - (a[1] - cy) * d[0]) / den
        if t > 0 and -1e-9 <= u <= 1 + 1e-9:
            best = max(best, t)
    return best


TH = np.arange(0, 360, DTH)
nk = len(TH)


def ring_grid(z_list, inside, xmax=0.30):
    R, C = [], []
    for z in z_list:
        pts, cy = slice_pts(z, inside, xmax)
        h = hull(pts)
        R.append([hull_r(h, cy, t) for t in TH])
        C.append(cy)
    return np.array(R), np.array(C)


def tube(name, Z, R, C, keep):
    """A tube over rings Z (top down) with radius R[i, k] round (0, C[i]); keep(z, th) -> bool per face."""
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
    ob = make(name, [V[v] for v in used], [tuple(idx[v] for v in f) for f in F])
    print(f"OUT {name}: {len(F)} faces")
    return ob


def ang(th):
    return abs(((th + 180) % 360) - 180)        # 0 front .. 180 back


def b_top(th):
    return B_TOP_SIDE - B_DIP * math.exp(-(ang(th) / 9.0) ** 2)


def b_hem(th):
    return B_HEM_SIDE - (B_HEM_PT - B_HEM_SIDE) * -max(0.0, 1 - ang(th) / 25.0)


# bustier: hull + B_OFF, between hem and top edge
ZB = np.round(np.arange(B_TOP_SIDE + FUR_B[0] + 0.005, B_HEM_PT - 0.006, -0.005), 4)
RB, CB = ring_grid(ZB, inside=True, xmax=0.175)   # the chest's half-width; the arms lie beyond [mine]
tube("SE_Bustier", ZB, RB + B_OFF, CB, lambda z, th: b_hem(th) <= z <= b_top(th))
tube("SE_BustierFur", ZB, RB + B_OFF + FUR_B[2], CB, lambda z, th: b_top(th) - FUR_B[1] <= z <= b_top(th) + FUR_B[0])

# skirt: hull below the top, hanging plumb from the widest above (cumulative max), flaring to the hem
ZS = np.round(np.arange(S_TOP, S_HEM - 0.0049, -0.005), 4)
RS0, CS = ring_grid(ZS, inside=False)
RS = np.maximum.accumulate(RS0, axis=0)
z_wide = ZS[int(np.argmax(RS0.mean(1)))]
flare = np.clip((z_wide - ZS) / (z_wide - S_HEM), 0, 1)[:, None] * S_EASE
RS = RS * (1 + flare) + S_OFF


def slit(z, th):
    u = (SLIT_TOP - z) / (SLIT_TOP - S_HEM)
    if u <= 0:
        return False
    half = math.degrees(SLIT_GAP / 2 * u / 0.17)   # gap as an arc at r ~ 0.17 m [mine]
    return abs(((th - SLIT_TH + 180) % 360) - 180) < half


tube("SE_Skirt", ZS, RS, CS, lambda z, th: not slit(z, th))
tube("SE_SkirtFur", ZS, RS + 0.010, CS, lambda z, th: z <= S_HEM + S_FUR and not slit(z, th))
tube("SE_Belt", ZS, RS + BELT[2], CS, lambda z, th: BELT[0] <= z <= BELT[1])


# ---- skin shells -------------------------------------------------------------------------------------------------
def skin(name, off, pick):
    """Faces whose centre passes pick (a band narrower than the body's faces still gets a row)."""
    F = [f for f in FACES if pick(sum((BP[v] for v in f), Vector()) / len(f))]
    used = sorted({v for f in F for v in f})
    idx = {v: n for n, v in enumerate(used)}
    make(name, [BP[v] + BN[v] * off for v in used], [tuple(idx[v] for v in f) for f in F])
    print(f"OUT {name}: {len(F)} faces")


def leg(p):
    return abs(p.x) > 0.015 and p.x * p.x < 0.25 ** 2


ARMD = (ARM1 - ARM0).normalized()


def along(p):
    q = Vector((abs(p.x), 0, p.z))
    return (q - ARM0).dot(ARMD)


for key, name in (("stocking", "SE_Stockings"), ("band", "SE_StockingBands"), ("boot", "SE_Boots"),
                  ("cuff", "SE_BootCuffs"), ("strap", "SE_BootStraps")):
    lo, hi, off = LEG[key]
    skin(name, off, lambda p, lo=lo, hi=hi: leg(p) and lo <= p.z <= hi)
skin("SE_Gloves", 0.0015, lambda p: abs(p.x) > 0.17 and along(p) >= GLOVE_D)
skin("SE_GloveCuffs", 0.012, lambda p: abs(p.x) > 0.17 and CUFF_D[0] <= along(p) <= CUFF_D[1])
skin("SE_Choker", CHOKER[2], lambda p: CHOKER[0] <= p.z <= CHOKER[1])

# ---- the stand-off this block-out is for -------------------------------------------------------------------------
for z in (1.40, 1.35, 1.30, 1.20):
    i = int(np.argmin(np.abs(ZB - z)))
    cy = CB[i]
    row = []
    for th in (0, 90, 180):
        d = Vector((math.sin(math.radians(th)), math.cos(math.radians(th)), 0))
        hit = tree.ray_cast(Vector((0, cy, ZB[i])), d, 0.40)
        raw = (hit[0] - Vector((0, cy, ZB[i]))).length if hit[0] is not None else 0
        row.append(f"{th} deg {1000 * (RB[i, int(th / DTH)] + B_OFF - raw):3.0f} mm")
    print(f"OUT bustier z {ZB[i]:.2f}: off the body " + ", ".join(row))
for z in (1.00, 0.95, 0.90, 0.87):
    i = int(np.argmin(np.abs(ZS - z)))
    print(f"OUT skirt z {ZS[i]:.2f}: off the body " + ", ".join(
        f"{th} deg {1000 * (RS[i, int(th / DTH)] - RS0[i, int(th / DTH)]):3.0f} mm" for th in (0, 45, 90, 135, 180, 270)))
print(f"OUT skirt widest body at z {z_wide:.3f}; hem circumference "
      f"{sum(math.hypot(RS[-1, k] * math.sin(math.radians(TH[k])) - RS[-1, (k + 1) % nk] * math.sin(math.radians(TH[(k + 1) % nk])), RS[-1, k] * math.cos(math.radians(TH[k])) - RS[-1, (k + 1) % nk] * math.cos(math.radians(TH[(k + 1) % nk]))) for k in range(nk)):.3f} m")
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
