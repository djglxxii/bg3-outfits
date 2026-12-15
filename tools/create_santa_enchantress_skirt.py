"""Santa's Enchantress Outfit: the skirt, cut from Larian's bandit skirt (HUM_F_ARM_Bandit_A_Body#15, Brynna's).

Route (pieces.json v8, the user 2026-12-14): cut from that skirt. Its triangles, its two walls and rolled edges, its UVs
and its front hem split are kept. What changes:
- heights: rows remapped piecewise, its hem (77.8) to ours (86.3), its split top to our slit top (99.4), its top (121.1)
  to our waist (110) [pack];
- angles: turned smoothly round the body so its split (front centre) lands at her right front, 300 deg, while the back
  stays put (theta - 60 cos^2(theta/2): monotone, no folding);
- shape: each vertex on our profile, taut down each column from the waist (the upper hull of the body's slices, then
  plumb), 6 mm off the hip [mine; skill 4-7 mm], flaring front and back only (12% at the hem, pieces v2), the sides
  close to the hip (10-15 mm off at the hem: the user, 2026-12-14, after the block-out's idle hands), keeping each
  vertex's own depth under the outer wall (its walls and rolls);
- weights: Larian's skirt weights sampled where each vertex now sits (same height, same angle), inverse-distance over
  the 4 nearest of the same wall; bound to the workbench rig.

  blender.cmd --background reference/game/workbench/santa-enchantress.blend --python-exit-code 1
      --python tools/create_santa_enchantress_skirt.py -- [--save]

Blender axes: +x her left (the workbench is mirror-handed), +y front, z up, metres above the sole.
"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[1]
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SRC = ROOT / "reference/game/catalog/_pulled/vanilla/HUM_F_ARM_Bandit_A_Body-15-skirt.blend"
NAME = "SE_Skirt"
# heights [pack: front-readings.md; pieces.json v8 stations]
HEM, SLIT_TOP, TOP = 0.863, 0.994, 1.100
S_HEM, S_TOP = 0.778, 1.211               # the source's hem and top [measured]
S_SPLIT = 0.860                           # the source split's top [measured: gap closes by 0.84-0.88]
OFF = 0.008                               # outer wall off the widest body above [mine: 6 mm let the coarse inner wall's faces sag into the hip]
FLARE = 0.12                              # front/back flare at the hem, share of the radius [pieces v2 hem_ease_pct]
SIDE_HEM = 0.012                          # extra at the sides by the hem [the user: 10-15 mm off]
SPLIT_TO = -60.0                          # where the split goes: her right front [pack: front and right views]
DEPTH_MAX = 0.008                         # largest wall depth carried over [mine]

# ---------------------------------------------------------------------------------------------- the body's profile
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
rig = bpy.data.objects["Armature"]
dg = bpy.context.evaluated_depsgraph_get()
bme = body.evaluated_get(dg).to_mesh()
BP = [body.matrix_world @ v.co for v in bme.vertices]
btree = BVHTree.FromPolygons(BP, [tuple(p.vertices) for p in bme.polygons])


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


DTH = 2.0
TH = np.arange(0, 360, DTH)
ZG = np.round(np.arange(TOP + 0.01, HEM - 0.011, -0.0025), 4)     # rows, top down
RB, CY = [], []
for z in ZG:
    pts = []
    for th in np.arange(0, 360, 2.0):
        d = Vector((math.sin(math.radians(th)), math.cos(math.radians(th)), 0))
        hit = btree.ray_cast(Vector((0, 0, z)) + d * 0.40, -d, 0.40)
        if hit[0] is not None:
            pts.append((hit[0].x, hit[0].y))
    cy = float(np.mean([p[1] for p in pts]))
    h = hull(pts)
    RB.append([hull_r(h, cy, t) for t in TH])
    CY.append(cy)
RB, CY = np.array(RB), np.array(CY)
CY[:] = np.convolve(np.r_[[CY[0]] * 4, CY, [CY[-1]] * 4], np.ones(9) / 9, mode="valid")   # a smooth axis
RW = np.maximum.accumulate(RB, axis=0)                            # widest from the waist down: hangs plumb
z_wide = ZG[int(np.argmax(RB.mean(1)))]
down = np.clip((z_wide - ZG) / (z_wide - HEM), 0, 1)[:, None]
fb = np.cos(np.radians(TH))[None, :] ** 2                         # 1 front and back, 0 at the sides
R = RW * (1 + FLARE * down * fb) + OFF + SIDE_HEM * down * (1 - fb)


def target(z, th):
    """(radius of the outer wall, axis y) at height z, angle th: bilinear in the table."""
    i = float(np.interp(-z, -ZG, np.arange(len(ZG))))
    i0 = min(int(i), len(ZG) - 2)
    fi = i - i0
    k = (th % 360) / DTH
    k0 = int(k) % len(TH)
    k1 = (k0 + 1) % len(TH)
    fk = k - int(k)
    r = ((1 - fi) * ((1 - fk) * R[i0, k0] + fk * R[i0, k1]) + fi * ((1 - fk) * R[i0 + 1, k0] + fk * R[i0 + 1, k1]))
    return r, (1 - fi) * CY[i0] + fi * CY[i0 + 1]


# ---------------------------------------------------------------------------------------------- the source skirt
old = bpy.data.objects.get(NAME)
if old:
    bpy.data.objects.remove(old)
with bpy.data.libraries.load(str(SRC), link=False) as (src, dst):
    dst.objects = [n for n in src.objects if n.startswith("PULL_")]
sob = dst.objects[0]
me = sob.data.copy()
ob = bpy.data.objects.new(NAME, me)
bpy.context.scene.collection.objects.link(ob)
for g in sob.vertex_groups:
    ob.vertex_groups.new(name=g.name)
SP = np.array([tuple(sob.matrix_world @ v.co) for v in me.vertices])
SN = np.array([tuple((sob.matrix_world.to_3x3() @ v.normal).normalized()) for v in me.vertices])
names = {g.index: g.name for g in sob.vertex_groups}
SW = [{names[g.group]: g.weight for g in v.groups if g.weight > 0} for v in me.vertices]
for v in me.vertices:                                             # weights are set again below
    for g in list(v.groups):
        ob.vertex_groups[names[g.group]].remove([v.index])

s_cy = float(SP[:, 1].mean())
s_ang = np.degrees(np.arctan2(SP[:, 0], SP[:, 1] - s_cy))
s_rad = np.hypot(SP[:, 0], SP[:, 1] - s_cy)
radial = np.c_[np.sin(np.radians(s_ang)), np.cos(np.radians(s_ang))]
OUTER = (SN[:, :2] * radial).sum(1) > 0.0                          # faces away from the body: outer wall (and rolls)

# each column's own hem and top (the source hem is not level: pointed at the split, higher at the back) [measured]
COL_HEM, COL_TOP = np.zeros(len(SP)), np.zeros(len(SP))
for i in range(len(SP)):
    near = np.abs(((s_ang - s_ang[i] + 180) % 360) - 180) < 6
    COL_HEM[i], COL_TOP[i] = SP[near, 2].min(), SP[near, 2].max()
F_SPLIT = (S_SPLIT - S_HEM) / (S_TOP - S_HEM)                     # the split's share of the source's length
T_SPLIT = (SLIT_TOP - HEM) / (TOP - HEM)                          # the slit's share of ours
WALL = 0.002                                                       # inner wall under the outer [mine]
# which wall: by position in the source's local thickness, not by the face's direction (rolls and creased faces
# point anywhere; v2's patches were inner vertices sorted onto the outer wall) [attempt 3]
for i in range(len(SP)):
    near = (np.abs(SP[:, 2] - SP[i, 2]) < 0.012) & (np.abs(((s_ang - s_ang[i] + 180) % 360) - 180) < 7)
    lo, hi = s_rad[near].min(), s_rad[near].max()
    if hi - lo > 0.0015:
        OUTER[i] = s_rad[i] >= (lo + hi) / 2
depth = np.where(OUTER, 0.0, WALL)


def zmap_col(i):
    f = (SP[i, 2] - COL_HEM[i]) / max(COL_TOP[i] - COL_HEM[i], 1e-6)
    t = f * T_SPLIT / F_SPLIT if f <= F_SPLIT else T_SPLIT + (f - F_SPLIT) * (1 - T_SPLIT) / (1 - F_SPLIT)
    return HEM + t * (TOP - HEM)


def amap(a):
    return a + SPLIT_TO * math.cos(math.radians(a) / 2) ** 2


NP = np.zeros_like(SP)
TZ, TA = np.zeros(len(SP)), np.zeros(len(SP))
for i, (p, a) in enumerate(zip(SP, s_ang)):
    z = zmap_col(i)
    if SP[i, 2] - COL_HEM[i] < 0.006:                             # the hem's roll: level
        z = HEM + (SP[i, 2] - COL_HEM[i]) * 0.5
    if COL_TOP[i] - SP[i, 2] < 0.006:                             # the top's roll: level
        z = TOP - (COL_TOP[i] - SP[i, 2]) * 0.5
    th = amap(a)
    r, cy = target(z, th)
    r -= depth[i]
    NP[i] = (r * math.sin(math.radians(th)), cy + r * math.cos(math.radians(th)), z)
    TZ[i], TA[i] = z, th
for v, p in zip(me.vertices, NP):
    v.co = Vector(p)
me.update()

# ---------------------------------------------------------------------------------------------- weights
# Larian's weights where each vertex now sits: same height (clamped to the source), same angle, same wall
kd = {w: KDTree(int((OUTER == w).sum())) for w in (True, False)}
ids = {w: np.flatnonzero(OUTER == w) for w in (True, False)}
for w in (True, False):
    for n, i in enumerate(ids[w]):
        kd[w].insert((s_ang[i] / 180.0 * 0.15, 0.0, SP[i, 2]), n)    # angle scaled to metres at r ~ 0.15
    kd[w].balance()
for i in range(len(SP)):
    a = ((TA[i] + 180) % 360) - 180
    hits = kd[bool(OUTER[i])].find_n((a / 180.0 * 0.15, 0.0, min(max(TZ[i], S_HEM), S_TOP)), 4)
    acc, tot = {}, 0.0
    for _, n, d in hits:
        g = 1.0 / max(d, 1e-4)
        for b, x in SW[ids[bool(OUTER[i])][n]].items():
            acc[b] = acc.get(b, 0.0) + g * x
        tot += g
    for b, x in acc.items():
        if x / tot > 0.01:
            ob.vertex_groups[b].add([i], x / tot, "REPLACE")
mod = ob.modifiers.new("Armature", "ARMATURE")
mod.object = rig
ob.parent = rig

# ---------------------------------------------------------------------------------------------- report
print(f"OUT {NAME}: {len(me.vertices)} verts, {len(me.polygons)} faces, z {NP[:, 2].min():.3f}..{NP[:, 2].max():.3f}; "
      f"outer {int(OUTER.sum())}, inner {int((~OUTER).sum())}; widest body at z {z_wide:.3f}")
for z in (1.05, 1.00, 0.95, 0.90, 0.87):
    row = []
    for th in (0, 45, 90, 135, 180, 270, 300):
        sel = (np.abs(TZ - z) < 0.006) & OUTER & (np.abs(((TA - th + 180) % 360) - 180) < 6)
        if not sel.any():
            continue
        p = NP[sel][0]
        q = btree.find_nearest(Vector(p))
        row.append(f"{th}:{q[3] * 1000:.0f}")
    print(f"OUT off the body z {z:.2f} (deg:mm) " + " ".join(row))
crossing = 0
stree = BVHTree.FromPolygons([Vector(p) for p in NP], [tuple(p.vertices) for p in me.polygons])
crossing = len(stree.overlap(btree))
print(f"OUT skirt faces crossing the body at rest: {crossing} pairs")
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
