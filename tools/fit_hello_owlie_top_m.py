"""Hello Owlie on Body Type 2 (HUM_M): two corrections to the crop top after refit_to_body.py (stage C, 2026-12-07).

1. The hem band hangs level, at Body Type 1's distance above the navel (the user's answer to the plan's question 2:
   "the hem stays at the same place on the body, measured from the navel"). Carried by the body map, it came out
   16 mm higher at the front (1.320 m) than at the sides (1.304): the map lays Body Type 1's bust onto the flat chest,
   and the hem kept the bust's lower curve [measured]. Each vertex of the crop top within FADE of the hem moves
   vertically by its column's difference from the target (smoothstep to nothing FADE above the hem band's top), then
   along the body's normal by the change in its gap off the body, smoothed over SMOOTH, so the knit neither sinks nor
   lifts and its layers move together. The navel is
   the dent in the body's front centre profile (Body Type 1 1.176 m, Body Type 2 1.219 m; Body Type 1's hem 95 mm
   above it) [measured].
2. The owlbear patch keeps its size. Carried on the knit as cloth (it is sewn on; held rigid it cut through the
   flatter chest, 385 crossing faces), it grew with the knit's stretch, 66.5 x 91.0 mm to 72.9 x 104.5 across and up the chest [measured].
   It is scaled back about its own centre in the chest's plane (across and up), then each vertex moves along the
   chest's normal by the change in the outer knit's height under it. Dead end: putting each vertex back at its own gap
   over the knit (nearest point) crossed the knit in 332 faces: the patch's back lies on it, and the nearest point
   jumps between the knit's two layers 1.2 mm apart.
3. The shoulder straps move STRAP_IN toward the neck (step 3, below; run before the patch).

Runs on the Body Type 2 workbench after refit_to_body.py; the source workbench gives Body Type 1's sizes.

  blender.cmd --background reference/game/workbench/hello-owlie-m.blend --python-exit-code 1
      --python tools/fit_hello_owlie_top_m.py -- [--source=reference/game/workbench/hello-owlie-mdtest.blend] [--save]
"""
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[1]
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPTS = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
SOURCE = ROOT / OPTS.get("source", "reference/game/workbench/hello-owlie-mdtest.blend")
SMOOTH = 0.010               # [mine] the gap correction's smoothing (Gaussian sigma) over the piece
FADE = 0.060
STRAP_IN = 0.018             # [mine, the user's go 2026-12-07] how far the straps move toward the neck
STRAP_FADE = (0.12, 0.04)    # [mine] full from 40 mm below the strap's top up, nothing 120 mm below it (mid-armhole)
STRAP_X = (0.03, 0.08)       # [mine] nothing within 30 mm of the centre line, full from 80 mm out                 # [mine] the hem correction fades out this far above the hem band's top
HEM = 43                     # the hem band's region (create_hello_owlie_crop_top.py)
NAMES = ("HO_CropTop", "HO_Mascot")


def world(o, co):
    m = np.array(o.matrix_world)
    return co @ m[:3, :3].T + m[:3, 3]


def local(o, co):
    m = np.linalg.inv(np.array(o.matrix_world))
    return co @ m[:3, :3].T + m[:3, 3]


def coords(o):
    co = np.empty(len(o.data.vertices) * 3)
    o.data.vertices.foreach_get("co", co)
    return world(o, co.reshape(-1, 3))


def regions(o):
    me = o.data
    vr = np.zeros(len(me.vertices), int)
    for p in me.polygons:
        vr[list(p.vertices)] = me.attributes["HO_Region"].data[p.index].value
    return vr


def bvh(co, o):
    return BVHTree.FromPolygons([tuple(v) for v in co], [p.vertices[:] for p in o.data.polygons])


def signed_gaps(tree, pts):
    out, nrm, foot = np.empty(len(pts)), np.empty((len(pts), 3)), np.empty((len(pts), 3))
    for i, p in enumerate(pts):
        loc, n, _, d = tree.find_nearest(Vector(p))
        s = 1.0 if (Vector(p) - loc).dot(n) >= 0 else -1.0
        out[i], nrm[i], foot[i] = s * d, n, loc
    return out, nrm, foot


def navel(body_co):
    """The navel: the one vertex of the body's front centre profile (1.0-1.3 m) set further in than both neighbours."""
    f = body_co[(np.abs(body_co[:, 0]) < 0.004) & (body_co[:, 1] > 0) & (body_co[:, 2] > 1.0) & (body_co[:, 2] < 1.3)]
    f = f[np.argsort(f[:, 2])]
    dent = [f[i, 2] for i in range(1, len(f) - 1) if f[i, 1] < f[i - 1, 1] and f[i, 1] < f[i + 1, 1]]
    if len(dent) != 1:
        raise SystemExit(f"navel: {len(dent)} dents in the front profile, expected one: {dent}")
    return dent[0]


def body_of(names):
    return next(o for o in names if o.name.endswith("_NKD_Body_A_Mesh"))


with bpy.data.libraries.load(str(SOURCE)) as (src, dst):
    dst.objects = [n for n in src.objects if n in NAMES or n.endswith("_NKD_Body_A_Mesh")]
old, src_body = {}, None
for o in dst.objects:
    if o.name.split(".")[0].endswith("_NKD_Body_A_Mesh"):
        src_body = coords(o)
    else:
        old[o.name.split(".")[0]] = (coords(o), regions(o))
    bpy.data.objects.remove(o)

body = next(o for o in bpy.data.objects if o.name.endswith("_NKD_Body_A_Mesh"))
BV = coords(body)
BODY = bvh(BV, body)
top, patch = bpy.data.objects["HO_CropTop"], bpy.data.objects["HO_Mascot"]

def keep_gap(before, moved, k):
    """The vertices k of `moved` put back at their gap off the body in `before`, along the body's normal, the change
    smoothed over SMOOTH. Set back point by point (each at its own gap from its own nearest body point) the hem band's
    fold went ragged, steps up to 5.25 mm along it (0.95 before), where the torso curves in under the ribs and
    neighbours share a nearest point."""
    g_before, _, _ = signed_gaps(BODY, before)
    g_after, nrm, _ = signed_gaps(BODY, moved)
    kd = KDTree(len(moved))
    for i, p_ in enumerate(moved):
        kd.insert(p_, i)
    kd.balance()
    need = g_before - g_after
    out = moved.copy()
    for i in np.flatnonzero(k):
        near = kd.find_range(moved[i], 3 * SMOOTH)
        idx = np.array([n_[1] for n_ in near])
        wt = np.exp(-0.5 * (np.array([n_[2] for n_ in near]) / SMOOTH) ** 2)
        out[i] += (nrm[idx] * (need[idx] * wt)[:, None]).sum(0) / wt.sum()
    return out


# ---- 1. the hem, level at Body Type 1's distance above the navel --------------------------------------------------
c0, r0 = old["HO_CropTop"]
n0, n1 = navel(src_body), navel(BV)
above = float(c0[r0 == HEM, 2].min() - n0)              # the hem's foot (the band's fold) over the navel on Body Type 1
co, reg = coords(top), regions(top)
band = reg == HEM
ang = np.degrees(np.arctan2(co[:, 0], co[:, 1]))
bins = np.round(ang / 5).astype(int)                   # 5 degree columns round the body
keys = np.array(sorted(set(bins[band])))
foot_now = np.array([co[band & (bins == b_), 2].min() for b_ in keys])
target = n1 + above
# the shift, smoothed round the body over 30 degrees (circular): column by column it jumped 5 mm between neighbours
# when it was read from each column's median height (2026-12-07), so the fold went ragged
raw = target - foot_now
sm = np.array([raw[np.abs(((keys - b_) * 5 + 180) % 360 - 180) <= 15].mean() for b_ in keys])
shift_of = np.interp(ang, keys * 5, sm, period=360)
band_top = np.array([co[band & (bins == b_), 2].max() for b_ in keys])
top_of = np.interp(ang, keys * 5, band_top, period=360)
w = np.clip(1 - (co[:, 2] - top_of) / FADE, 0, 1)
w = w * w * (3 - 2 * w)
moved = co.copy()
moved[:, 2] += shift_of * w
k = w > 0
moved = keep_gap(co, moved, w > 0)
d_top = moved - co
co_new = moved
foot_after = np.array([co_new[band & (bins == b_), 2].min() for b_ in keys])
print(f"OUT hem: navel {n0:.3f} -> {n1:.3f} m; the hem's foot {above * 1000:.0f} mm above it on Body Type 1; on Body Type 2 "
      f"{foot_now.min():.3f}-{foot_now.max():.3f} m before, {foot_after.min():.3f}-{foot_after.max():.3f} after (target {target:.3f}); "
      f"{int(k.sum())} vertices moved, up to {np.abs(d_top).max() * 1000:.1f} mm")

# ---- 3. the shoulder straps toward the neck ------------------------------------------------------------------------
# Carried, each strap kept its share of the way to the shoulder joint (0.67; Body Type 1 0.66), but Body Type 2's
# shoulder top is broader and flatter: its outer edge came 25 mm from where the shoulder turns down (Body Type 1 57),
# where a strap slides off (the garment reviewer, 2026-12-07). The user: "I'll go with your recommendations as long as
# it looks natural" (STRAP_IN). The top's upper part slides toward the neck: in full over the shoulder, fading out
# STRAP_FADE below the strap's top and within STRAP_X of the centre line, then back to its gap off the body.
zt = co_new[:, 2].max()
wz = np.clip((co_new[:, 2] - (zt - STRAP_FADE[0])) / (STRAP_FADE[0] - STRAP_FADE[1]), 0, 1)
wx = np.clip((np.abs(co_new[:, 0]) - STRAP_X[0]) / (STRAP_X[1] - STRAP_X[0]), 0, 1)
ws = (wz * wz * (3 - 2 * wz)) * (wx * wx * (3 - 2 * wx))
strap_x0 = np.abs(co_new[(co_new[:, 2] > zt - 0.012), 0]).mean()
moved = co_new.copy()
moved[:, 0] -= np.sign(co_new[:, 0]) * STRAP_IN * ws
moved = keep_gap(co_new, moved, ws > 0)
print(f"OUT straps: moved {STRAP_IN * 1000:.0f} mm toward the neck over the shoulder ({int((ws > 0).sum())} vertices); strap "
      f"centre {strap_x0 * 1000:.1f} -> {np.abs(moved[(moved[:, 2] > moved[:, 2].max() - 0.012), 0]).mean() * 1000:.1f} mm out")
co_new = moved

# ---- 2. the patch at its own size --------------------------------------------------------------------------------
p0, _ = old["HO_Mascot"]
p1 = coords(patch)
cen = p1.mean(0)
nrm_c = np.linalg.svd(p1 - cen)[2][2]
nrm_c *= np.sign(nrm_c[1])                               # the chest faces +y
up = np.array([0.0, 0.0, 1.0]) - nrm_c * nrm_c[2]
up /= np.linalg.norm(up)
across = np.cross(up, nrm_c)
size = lambda p, ax: np.ptp(p @ ax)
s_across = size(p0, np.array([1.0, 0, 0])) / size(p1, across)
s_up = size(p0, np.array([0, 0, 1.0])) / size(p1, up)
rel = p1 - cen
scaled = cen + across * (rel @ across)[:, None] * s_across + up * (rel @ up)[:, None] * s_up + nrm_c * (rel @ nrm_c)[:, None]
outer = np.array([reg[list(f.vertices)].min() == 40 for f in top.data.polygons])   # the knit's outside, region 40
OUTER = BVHTree.FromPolygons([tuple(v) for v in co_new], [f.vertices[:] for f, o_ in zip(top.data.polygons, outer) if o_])


def knit_height(pts):
    """The outer knit's height along the chest's normal under each point (a ray cast down the normal)."""
    out = np.empty(len(pts))
    for i, p in enumerate(pts):
        hit = OUTER.ray_cast(Vector(p + nrm_c * 0.05), Vector(-nrm_c))[0]
        out[i] = np.nan if hit is None else (np.array(hit) - p) @ nrm_c
    return out


dh = knit_height(scaled) - knit_height(p1)
if np.isnan(dh).any():
    raise SystemExit(f"patch: {int(np.isnan(dh).sum())} points have no knit under them")
scaled = scaled + nrm_c * dh[:, None]                   # over the knit as before: the height change under it, nothing else
KNIT = bvh(co_new, top)
for lift in np.arange(0, 0.00101, 0.0001):               # then clear of the knit: its rim grazed it (10 faces, 2026-12-07)
    if not bvh(scaled + nrm_c * lift, patch).overlap(KNIT):
        break
else:
    raise SystemExit("patch: still crosses the knit 1 mm out")
scaled = scaled + nrm_c * lift
print(f"OUT patch: {size(p1, across) * 1000:.1f} x {size(p1, up) * 1000:.1f} mm -> {size(scaled, across) * 1000:.1f} x "
      f"{size(scaled, up) * 1000:.1f} (Body Type 1 {size(p0, np.array([1.0, 0, 0])) * 1000:.1f} x {size(p0, np.array([0, 0, 1.0])) * 1000:.1f}); "
      f"centre {cen[2]:.3f} m; moved along the chest's normal by {np.abs(dh).max() * 1000:.2f} mm at most, then lifted {lift * 1000:.1f} mm off the knit")

top.data.vertices.foreach_set("co", local(top, co_new).ravel())
patch.data.vertices.foreach_set("co", local(patch, scaled).ravel())
for o in (top, patch):
    o.data.update()
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
