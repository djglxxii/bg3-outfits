"""Body Type 3 carry, after tools/refit_tangerine_tide.py: level the skirt's waistband (2026-12-15).

Carried through the body map the band followed Body Type 3's pelvis: its lower edge 1.184-1.199 m round the waist, lower at
the sides than at the back, where on Body Type 1 it ran level at 1.124. A waistband runs level. Per angle round the waist the
band's lower edge is moved to its mean height, the whole skirt item (skirt, briefs, belt, loops, buckle, ring tabs, rings)
by the same field: full above the band's lower edge, easing to none RAMP below it, so the pleats take it up over their
upper hip. Prints the band's height per 30 degrees after. --save writes the workbench.

  blender.cmd --background reference/game/workbench/tangerine-tide-fs.blend --python-exit-code 1
      --python tools/level_tangerine_tide_band.py -- [--ramp=0.08] [--height=<m>] [--clear=0.002] [--sigma=0.015] [--save]
"""
import math
import sys

import bpy
import numpy as np

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
RAMP = float(OPT.get("ramp", 0.08))
PIECES = ["TT_Skirt", "Study_Briefs", "TT_Belt", "TT_BeltLoops", "TT_Buckle", "TT_RingTabs", "TT_Rings"]
BINS = 72

sk = bpy.data.objects["TT_Skirt"]; me = sk.data
reg = np.zeros(len(me.polygons), int); me.attributes["TT_Region"].data.foreach_get("value", reg)
P = np.array([sk.matrix_world @ v.co for v in me.vertices])
band = np.array(sorted({v for p in me.polygons if reg[p.index] == 70 for v in p.vertices}))
ang = np.arctan2(P[band, 0], P[band, 1])
k = ((ang + math.pi) / (2 * math.pi) * BINS).astype(int) % BINS
low = np.array([P[band[k == b], 2].min() for b in range(BINS)])
low = (low + low[::-1][np.r_[BINS - 1, :BINS - 1]] if False else low)
# mirror-symmetric: average each bin with its mirror (angle -> -angle)
mir = (BINS - 1 - np.arange(BINS))
low = (low + low[mir]) / 2
# smooth round the waist (3 bins each side, circular)
ker = np.exp(-0.5 * (np.arange(-4, 5) / 2.0) ** 2); ker /= ker.sum()
low = np.array([sum(ker[j + 4] * low[(b + j) % BINS] for j in range(-4, 5)) for b in range(BINS)])
target = float(low.mean())
print("OUT band lower edge before: %.4f-%.4f, levelled to %.4f" % (low.min(), low.max(), target))
centres = (np.arange(BINS) + 0.5) / BINS * 2 * math.pi - math.pi


def dz_at(p):
    a = math.atan2(p[0], p[1])
    f = (a + math.pi) / (2 * math.pi) * BINS - 0.5
    i0 = int(math.floor(f)) % BINS; t = f - math.floor(f)
    l = low[i0] * (1 - t) + low[(i0 + 1) % BINS] * t
    zl = l
    w = 1.0 if p[2] >= zl else max(0.0, 1 - (zl - p[2]) / RAMP)
    w = w * w * (3 - 2 * w)
    return (target - l) * w


for n in PIECES:
    o = bpy.data.objects[n]
    mw = o.matrix_world; inv = mw.inverted()
    moves = []
    for v in o.data.vertices:
        p = mw @ v.co
        d = dz_at(p)
        p.z += d
        v.co = inv @ p
        moves.append(abs(d))
    print("OUT %-14s moved up to %.1f mm" % (n, max(moves) * 1000))
    o.data.update()

# then the top edge: above the (now level) lower edge each angle's band is scaled to the mean height
P = np.array([sk.matrix_world @ v.co for v in me.vertices])
ang = np.arctan2(P[band, 0], P[band, 1])
k = ((ang + math.pi) / (2 * math.pi) * BINS).astype(int) % BINS
top = np.array([P[band[k == b_], 2].max() for b_ in range(BINS)])
top = (top + top[mir]) / 2
top = np.array([sum(ker[j + 4] * top[(b_ + j) % BINS] for j in range(-4, 5)) for b_ in range(BINS)])
H = float(OPT.get("height", 0)) or float((top - target).mean())
print("OUT band top before: %.4f-%.4f; band height set to %.1f mm" % (top.min(), top.max(), H * 1000))


def scale_at(p):
    a_ = math.atan2(p[0], p[1])
    f = (a_ + math.pi) / (2 * math.pi) * BINS - 0.5
    i0 = int(math.floor(f)) % BINS; t = f - math.floor(f)
    h = top[i0] * (1 - t) + top[(i0 + 1) % BINS] * t - target
    return H / h


for n in PIECES:
    o = bpy.data.objects[n]
    mw = o.matrix_world; inv = mw.inverted()
    mx = 0.0
    for v in o.data.vertices:
        p = mw @ v.co
        if p.z > target:
            nz = target + (p.z - target) * scale_at(p)
            mx = max(mx, abs(nz - p.z)); p.z = nz
            v.co = inv @ p
    o.data.update()
    print("OUT %-14s top levelled, moved up to %.1f mm" % (n, mx * 1000))

# then the clearance: levelling the top brought the band down onto Body Type 3's upper seat (2.2 mm inside it at +-130
# degrees). Where the band's outer face is closer to the body than CLEAR, every piece is pushed out radially by a field
# smoothed round the waist and in height (SIGMA), so the layers keep their gaps; repeated until the deficit is gone.
from mathutils.bvhtree import BVHTree  # noqa: E402
CLEAR = float(OPT.get("clear", 0.002))
SIGMA = float(OPT.get("sigma", 0.015))
body = bpy.data.objects[OPT.get("body-obj", "HUM_FS_NKD_Body_A_Mesh")]
dg = bpy.context.evaluated_depsgraph_get(); bme = body.evaluated_get(dg).to_mesh()
bt = BVHTree.FromPolygons([body.matrix_world @ v.co for v in bme.vertices], [p_.vertices[:] for p_ in bme.polygons])
outer = band if "--clear-all" not in ARGS else np.arange(len(me.vertices))
for it in range(8):
    P = np.array([sk.matrix_world @ v.co for v in me.vertices])
    src, need = [], []
    for i in outer:
        loc, nrm, fi, d = bt.find_nearest(P[i])
        from mathutils import Vector
        g = d if (Vector(P[i]) - loc).dot(nrm) > 0 else -d
        if g < CLEAR:
            src.append(P[i]); need.append(CLEAR - g)
    if not src:
        print("OUT clearance: band at least %.1f mm off the body after %d passes" % (CLEAR * 1000, it)); break
    src = np.array(src); need = np.array(need)
    print("OUT clearance pass %d: %d band vertices short, up to %.2f mm" % (it, len(src), need.max() * 1000))
    for n in PIECES:
        o = bpy.data.objects[n]; mw = o.matrix_world; inv = mw.inverted()
        for v in o.data.vertices:
            p = mw @ v.co
            d2 = ((src[:, :2] - (p.x, p.y)) ** 2).sum(1) + (src[:, 2] - p.z) ** 2
            w = np.exp(-0.5 * d2 / SIGMA ** 2)
            if w.max() < 1e-3:
                continue
            push = float((w * need).sum() / max(w.sum(), 1.0)) * 1.15 + 0.0
            push = max(push, float((w * need).max()))
            r = math.hypot(p.x, p.y)
            if r < 1e-6:
                continue
            p.x += p.x / r * push; p.y += p.y / r * push
            v.co = inv @ p
        o.data.update()

P = np.array([sk.matrix_world @ v.co for v in me.vertices])
q = P[band]; a = np.degrees(np.arctan2(q[:, 0], q[:, 1]))
for s in range(-180, 180, 30):
    m = (a >= s) & (a < s + 30)
    print("OUT %4d..%4d  bottom %.4f top %.4f" % (s, s + 30, q[m, 2].min(), q[m, 2].max()))
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
