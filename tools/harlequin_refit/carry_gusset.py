"""Gnome plan stage F (2026-12-17): the bodysuit's gusset carried as one piece. Carried point by point by the body map
it came out 14-20 mm wide, narrower than her crotch (a ridge about 24 mm across, her thighs falling away beside it), and
hung under it as a strip that showed from behind as a tongue (the fresh-eyes review, 2026-12-17). A tailor keeps the
gusset's own cut, graded once for her size: Body Type 1's crotch (about 56 mm across) scaled by F about its lowest
point, set at that point's place on her, each point at Body Type 1's offset off the skin (her nearest skin point plus
that offset along its normal), and blended into the carried bodysuit by Body Type 1's height above its crotch (full
below BLEND[0], none past BLEND[1]). Every layer alike (the piping ends above it). Tried first and dropped: bridging
each section across the gusset to its upper hull (the Hello Owlie crotch method turned sideways) barely moved it, as
the strip is flat across; it is narrow and low, not sagging.

  blender.cmd --background reference/game/workbench/harlequin-gno.blend --python-exit-code 1
      --python tools/harlequin_refit/carry_gusset.py -- [--save]
"""
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[2]
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
F = 0.87                     # her body across both thighs over Body Type 1's, 30-60 mm above the crotch (318/367, 313/356) [measured]
BLEND = (0.030, 0.060)       # [mine]
SIGMA = 0.005                # [mine] (8 mm let the gusset touch her)
SRC = ROOT / "reference/game/workbench/harlequin.blend"


def pts(o):
    return np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])


def bvh(o):
    return BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])


def ramp(v, a, b):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


her = next(o for o in bpy.data.objects if o.type == "MESH" and o.name.endswith("_NKD_Body_A_Mesh"))
ours = bpy.data.objects["HQ_Motley"]
with bpy.data.libraries.load(str(SRC), link=False) as (src, dst):
    dst.objects = ["HQ_Motley", "HUM_F_NKD_Body_A_Mesh"]
bt1, bt1_body = dst.objects
assert [tuple(p.vertices) for p in ours.data.polygons] == [tuple(p.vertices) for p in bt1.data.polygons]
P, A = pts(ours), pts(bt1)
HB, AB = bvh(her), bvh(bt1_body)
i0 = int(np.argmin(A[:, 2]))
a0 = A[i0]
hA = A[:, 2] - a0[2]
w = 1 - ramp(hA, *BLEND)
on = np.flatnonzero(w > 0)
p0 = Vector(P[i0])
q0, n0, _, _ = HB.find_nearest(p0)
qa, na, _, _ = AB.find_nearest(Vector(a0))
anchor = np.array(q0) + (np.array(a0) - np.array(qa)).dot(np.array(na)) * np.array(n0)   # her crotch, at Body Type 1's offset
new = P.copy()
for i in on:
    s = anchor + F * (A[i] - a0)
    qa, na, _, _ = AB.find_nearest(Vector(A[i]))
    off = (Vector(A[i]) - qa).dot(na)
    q, n, _, _ = HB.find_nearest(Vector(s))
    new[i] = np.array(q + n * off)
# both layers move as one: the move smoothed over space (Gaussian SIGMA), so the outer and inner layers, which find
# different skin points, keep their spacing
from mathutils.kdtree import KDTree
kd = KDTree(len(P))
for i, p in enumerate(P):
    kd.insert(p, i)
kd.balance()
d = (new - P) * w[:, None]
ds = d.copy()
for i in np.flatnonzero(w > 0):
    near = kd.find_range(P[i], 3 * SIGMA)
    idx = np.array([n[1] for n in near])
    g = np.exp(-0.5 * (np.array([n[2] for n in near]) / SIGMA) ** 2)
    ds[i] = (d[idx] * g[:, None]).sum(0) / g.sum()
grow = np.flatnonzero((w == 0) & (hA < BLEND[1] + 3 * SIGMA))
for i in grow:                                            # and just past the blend, so nothing steps there
    near = kd.find_range(P[i], 3 * SIGMA)
    idx = np.array([n[1] for n in near])
    g = np.exp(-0.5 * (np.array([n[2] for n in near]) / SIGMA) ** 2)
    ds[i] = (d[idx] * g[:, None]).sum(0) / g.sum()
Q = P + ds
moved = np.linalg.norm(Q - P, axis=1)
gap = np.array([(Vector(Q[i]) - HB.find_nearest(Vector(Q[i]))[0]).dot(HB.find_nearest(Vector(Q[i]))[1]) for i in on])
inv = ours.matrix_world.inverted()
for v, p in zip(ours.data.vertices, Q):
    v.co = inv @ Vector(p)
ours.data.update()
for o in (bt1, bt1_body):
    bpy.data.objects.remove(o, do_unlink=True)
low = Q[Q[:, 2] < Q[:, 2].min() + 0.006]
print(f"OUT gusset carried whole, x{F}: {len(on)} vertices, moved up to {moved.max() * 1000:.1f} mm; off her skin least "
      f"{gap.min() * 1000:.1f}, median {np.median(gap) * 1000:.1f} mm; across within 6 mm of its lowest "
      f"{(low[:, 0].max() - low[:, 0].min()) * 1000:.1f} mm")
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
