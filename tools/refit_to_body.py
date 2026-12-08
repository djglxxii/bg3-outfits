"""Carry finished garment pieces from one vanilla body to another through a body map (tools/body_map.py).

Runs on the source workbench and saves a new workbench for the target body; the source file is never
saved. Topology, UVs, attributes and vertex groups are kept, so one texture set serves both bodies.
Weights still name the source body's bones: rerun the skin scripts against the target body afterwards.

How a vertex moves (the method: .claude/skills/bg3-outfit-blender/references/other-bodies.md):
- Its closest point on the source body (a triangle and barycentric coordinates) is carried to the same
  place on the target body, and its offset from the body is turned with the body's normal there. The
  offset keeps its length, so clearance off the skin stays in millimetres.
- Vertices further from the body (bow tails, toe boxes, hems standing off) are smoothed along the piece:
  their displacement is blended with their neighbours', from none at SMOOTH_FROM to full at SMOOTH_TO,
  so the closest point jumping across a hollow doesn't tear them.
- Within a collection given to --spatial (collection:sigma), the displacement is then smoothed in space
  across all its pieces at once: each vertex takes the Gaussian-weighted mean of the displacements within
  3 sigma, rigid pieces reading the field without adding to it. A shell and the facing 1.5 mm inside it
  then move together. The field is made mirror-symmetric (each point averages its own value with the
  mirror of its mirror point's), so halves built as mirror images stay mirror images and vertices on the
  centre seam stay on x = 0: check_garment.py joins UV islands across the seam otherwise, and reads
  Dorothy's welded corset, vest and shorts as 8,024 folded triangles. Kept exactly, the offset off the skin forces layers through each other wherever
  the body's closest point jumps (the crotch, under the bust): shorts 119 crossing pairs, corset 203,
  vest 138 (stage C, 2026-11-20). Smoothed at 8 mm, clearance changes by 1-2 mm at most.
- Smoothing pulls a field in on a bulge, as a mean undershoots a peak: on Body Type 3's trapezius, deltoid
  and the side of the breast the vest and corset came to 1 mm off the skin where Body Type 1 has 5. For a
  collection also given to --body-clear, the field is then pushed back out (keep_clearance): every cloth
  vertex within NEAR of the source body that came closer to the target body than its own source gap marks
  that deficit along the target body's normal; the Gaussian mean of those vectors (the field's sigma) is
  taken on the target body's vertices, and every point of every piece moves by the value at its own nearest
  body point (mirror-symmetric), pass after pass until the deficits are gone. Layers stacked over one spot of
  the body move by the same vector, so they keep their gaps and order. Two dead ends: pushing each point along
  the normal at its own nearest point, tapered as lift_clear, folded the shorts and their frill (92 and 41
  crossing pairs: those normals part in the crotch); a Gaussian mean taken at each point itself let close
  layers drift apart (the shorts came to 0.68 mm over the frill, 1.55 on Body Type 1, and a garter clip's
  stocking rose under it). Nothing is pulled in, so the hollows, where smoothing leaves the cloth further
  out, stay as smoothed.
- Layers of a piece lying on the rest of it (--layers=piece:region+region,...: a placket, cords, facings)
  follow the rest of the piece as a carried piece follows its carrier (below), and are lifted off it
  (inward for a layer under it) where their faces cross.
- Pieces of a collection given to --body-clear are then lifted off the target body (lift_clear, along its
  normal) where a face crosses it that didn't cross the source body: the stockings' tucked lower edge
  grazed the ankle by 0.1 mm after smoothing.
- Gap floors (the plan's rule: keep Body Type 1's minimum gaps): a piece in a --body-clear collection keeps
  at least the smallest gap off the body it had on the source body, and a rigid carried part at least the
  smallest gap its piece had over each piece under it, each floor GAP_FLOOR at most. Cloth is pushed out
  with the spatial taper of lift_clear; a rigid part moves out as a whole, and not at all if that would make
  it cross something. Smoothing brought the stocking to 0.08 mm off the ankle (0.72 on Body Type 1), a
  button to 0.04 mm over the placket (0.25) and a garter clip to 0.04 mm over the welt (0.34).
- Where a rigid part still can't keep its floor (a garter clip's bar is inside the strap folded over it, so
  it can't move out), the piece under it is pressed in under it instead (press_under), tapered, as cloth gives
  under a clip, unless that would take the piece below its own floor off the body.
- Ribbons and straps (--ribbons=piece[:region+region],...), before the layer rule, keep their width: the edges across them, found
  from the quad grid, keep their source length while every other edge keeps the field's vector (least
  squares, the field's positions held lightly). Their length follows the body. Hardware keeps its size,
  so a strap threaded through a slider or a buckle has to keep its width too.
- Rigid pieces (--rigid=piece[:region+region],...) move island by island as one solid: a best-fit rotation
  and translation of each island's carried vertices, with no scaling, so a button keeps its size. Islands
  closer than RIGID_GROUP to each other share one rotation, so parts built nearly touching don't turn into
  each other. With regions, only those faces' islands (a bow's knot).
- --rigid-scale=local (the gnome plan's option b, 2026-11-21): a body much smaller than the source makes
  source-sized hardware look large, so each rigid group also takes the best-fit uniform scale of its carried
  vertices (it shrinks evenly by as much as the body around it, its shape kept), and a ribbon's edges across
  take their source length times the surface's even shrink there (the square root of its faces' area ratio).
  --rigid-scale=piece takes one scale per piece instead, the median of those: a row of eyelets, a fly's
  buttons, a buckle's frame and prong or a ribbon's width stay alike, as built. Local scales made the
  lace-up's eyelets x0.73-1.24 and the shorts' buttons x0.76-1.03, and the buckle's frame (x0.94) and prong
  (x1.07) crossed in 44 face pairs (gnome stage B, 2026-11-21).
- Pieces lying on another piece (--carriers=child:carrier,...) follow their carrier instead of the body:
  each vertex's closest point on the carrier is carried from the carrier's old shape to its new one, the
  offset turned with the carrier's normal. The body's field is smoothed along each piece separately, so
  without this an eyelet and the facing under it move differently and the eyelet sinks (stage A, 2026-11-20).
  Where the carried piece's faces then cross the carrier, they are lifted off it (lift_clear).
- Footwear (--foot=collection:sole,...) keeps its sole. Below the ankle a foot transform replaces the
  body's field: lengths and widths follow a straight-line fit of the map's foot pairs (one fit for both
  feet, the right mirrored onto the left, so the pair stays mirror images); every point at or below the
  sole's top (its rim, measured from the sole piece in 5 mm steps of length) keeps its height, so the
  outsole stays flat on the ground and a platform or heel keeps its height; above the rim the upper's
  height over the rim grows by the foot's own height ratio. From --foot-blend's first height to its
  second (original z) a smoothstep hands over to the body's field, which carries the shaft with the leg.
  --foot-height=k scales every height by k instead, sole and heel included, as Larian's gnome boots do
  (about x0.6); --foot-height=k:sole scales only the sole and heel, and the upper comes down with them over
  the 5 cm above the rim (sole_drop), for a foot taller than the source's (a dwarf's, x1.11). A gnome's foot is as tall as Body Type 1's, so --foot-clear=collection:piece+piece then
  pushes each upper out (keep_off) until it keeps its source gaps over the body and over the pieces named
  (the stockings), held at the sole's rim; the pieces carried on the upper follow it (gnome stage B,
  2026-11-21: the lace-up's front had sat up to 10 mm inside her stocking). Dead end: carrying them on the
  upper's shape before the push and moving them by the same field, as the clothes' layers are, made the
  lacing worse (eyelets x facings 386 crossing pairs, laces x eyelets 310; carried on the pushed upper 107
  and 100): the push changes too fast over the few millimetres between the layers' nearest body points.
- --shaft-heights=leg gives the footwear above the foot blend the body's own heights, ring by ring
  (leg_heights), in place of the field's, so a shaft that bridges the ankle's crease squeezes evenly; x and y
  still follow the field (dwarf stage B, 2026-11-23).
- --untangle=piece,... relaxes folds a refit makes where the body map collapses (untangle): the gnome map's
  six crotch slivers folded each of the shorts' leg panels over itself (10 crossing pairs, gnome stage C1,
  2026-11-21). It runs before the body lift and the gap floor, which put the clearance back.
- Halves that meet just off the centre line stay on their own sides (keep_sides): in the spine's groove the
  clearance push, along the body's normal, carried each of the belt's halves 0.04 mm across, and they crossed.
- A carried piece may name several carriers (--carriers=child:a+b): each vertex rides them weighted by its
  distance to each on the source (a soft minimum over CARRY_BLEND), and is lifted off along the blended normal. The belt loops wrap the belt but their ends are sewn
  to the waistband below it: carried on the belt alone, the ends followed the belt's edge 0.8 mm into the
  shorts, and the lift, along the belt edge's normal, slid them along the shorts instead of off them.

  blender.cmd --background reference/game/workbench/dorothy.blend --python-exit-code 1
      --python tools/refit_to_body.py -- --map=reference/game/bodies/map_HUM_F_HUM_FS.npz
      --target=reference/game/bodies/HUM_FS/HUM_FS_reference.blend --body=HUM_FS
      --collections=DOR_Garment,DOR_Footwear,DOR_RedBoots
      --rigid=DOR_Buttons,DOR_Studs,DOR_Buckle,DOR_GarterHardware,DOR_BootEyelets,DOR_StockingBows:2,DOR_VestBows:2
      --spatial=DOR_Garment:0.008 --body-clear=DOR_Garment --layers=DOR_Shorts:6,DOR_Corset:8,DOR_Vest:5,DOR_Belt:2
      --ribbons=DOR_StockingBows:1+3+4,DOR_VestBows:3+4,DOR_Garters,DOR_Belt,DOR_BeltLoops
      --carriers=DOR_BootFacings:DOR_BootUpper,DOR_BootLaces:DOR_BootUpper,DOR_BootEyelets:DOR_BootFacings
      --foot=DOR_Footwear:DOR_BootSole,DOR_RedBoots:DOR_RedBootSole [--foot-blend=0.10,0.17]
      --drop=DOR_Garment_v1,DOR_Guides --out=reference/game/workbench/dorothy-fs.blend
      [--report=<json>] [--rigid-scale=local|piece[:<collection>+<collection>]] [--foot-height=0.6[:sole]] [--shaft-heights=leg[:0.03]] [--foot-shaft=0.10,0.17] [--foot-clear=DOR_Footwear:DOR_Stockings]
      [--foot-clear-sigma=<m>] [--foot-clear-passes=<n>] [--untangle=DOR_Shorts]
      [--carriers=...,DOR_BeltLoops:DOR_Belt+DOR_Shorts]
"""
import json
import shutil
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[1]
opts = dict(a[2:].split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if a.startswith("--") and "=" in a)
SMOOTH_FROM, SMOOTH_TO, SMOOTH_ITERS = 0.008, 0.030, 30     # metres off the body; Jacobi rounds
FOOT_CODE = 150                 # the map's code (body COLOR_0 green) of the feet hide region
RIM_STEP = 0.005                # the sole's rim is measured in steps of this much length
RIM_DIP = 0.002                 # a slice this much under both sides' highest is a gap in the sole's rings (sole_rim)
RIGID_GROUP = 0.0006            # rigid islands closer than this share one rotation [mine]: the lace-up's top
                                # eyelet and hook sit 0.43 mm apart and touched when fitted apart
LIFT_STEP, LIFT_MAX = 0.0001, 0.001   # a carried piece crossing its carrier is lifted off it in these steps
LIFT_RADIUS = 0.008                   # ...each step tapering to nothing this far away in space [mine]: lifting
                                      # only the crossing faces' vertices folded the facings into themselves, and
                                      # tapering along the mesh lifted a strap but not the keeper loop over it
FOOT_BLEND = (0.10, 0.17)       # original heights: foot transform below, body's field above [mine]
WIDTH_HOLD = 1e-3               # keep_widths: weight holding each vertex at the field's position, per edge's 1
GAP_FLOOR = 0.001               # a gap floor is the source's smallest gap for the pair, this at most [mine]
FLOOR_MAX = 0.0015              # ...and a vertex or part moves out by this at most [mine]
NEAR = 0.008                    # vertices this close over a surface on the source body count for its gap
_FH, _, _FH_MODE = opts.get("foot-height", "").partition(":")
FOOT_HEIGHT = float(_FH) if _FH else None   # --foot-height=k: footwear
                                # heights scale by k, sole and heel included, as Larian's gnome boots shrink
                                # about x0.6 in height (gnome plan §9); without it the sole keeps its height.
FOOT_HEIGHT_SOLE = _FH_MODE == "sole"   # --foot-height=k:sole: the boot is refitted as without the option, then
                                # the sole and heel scale by k and the upper comes down with them by the sole's
                                # loss at its rim, fading out over FOOT_SOLE_FADE above it (sole_drop). A dwarf's
                                # foot is x1.11 as tall as Body Type 1's: every height x0.72 sank the lace-up's
                                # instep 29 mm into it, and the 30 mm push spread its lacing from 23 to 58 mm
                                # apart. Scaling only under the rim and blending to the shaft above turned the
                                # upper over on itself in the blend (10-133 edges) (dwarf plan §12, 2026-11-23)
FOOT_SOLE_FADE = 0.05           # --foot-height=k:sole: the upper's drop fades out over this above the rim [mine]
if _FH_MODE not in ("", "sole"):
    raise SystemExit(f"--foot-height={opts['foot-height']}: use k or k:sole")
OVER_COS = 0.9                  # keep_off: a point is over an open surface where its offset is this close to
                                # the face's normal (its nearest point inside a face, not on the edge) [mine]
FOOT_HOLD = (0.005, 0.025)      # --foot-clear's push: none this far over the sole's rim (original heights),
                                # full from here [mine], so the upper stays on its sole
CARRY_BLEND = 0.001             # several carriers: weights exp(-distance / this), so a loop's bend between
                                # the belt and the waistband blends their motions [mine]; switched outright at
                                # the nearest, the front loops folded there (17 pairs)
SEAM_X = 1e-4                   # vertices this close to x = 0 on the source lie on the centre line
PLANE_X = 1e-5                  # ... and this close lie on the mirror plane (check_garment's UV-island rule)
UNTANGLE = set(filter(None, opts.get("untangle", "").split(",")))   # --untangle=piece,...: relax new folds
RIGID_SCALE, _, _RS_IN = opts.get("rigid-scale", "").partition(":")   # --rigid-scale=local|piece[:coll+coll]:
RIGID_SCALE = RIGID_SCALE or None       # hardware and ribbon widths shrink evenly with the body around them (the
                                        # gnome plan's option b, 2026-11-21); without it they keep their size, as on
                                        # Body Type 3. With collections named, only their pieces scale: the dwarf's
                                        # boots scale their eyelets while her clothes keep Body Type 1's hardware
                                        # (dwarf plan §9, 2026-11-23)
RIGID_SCALE_IN = set(filter(None, _RS_IN.split("+")))
if RIGID_SCALE not in (None, "local", "piece"):
    raise SystemExit(f"--rigid-scale={RIGID_SCALE}: use local or piece")


SHAFT_HEIGHTS, _, _SH_SIGMA = opts.get("shaft-heights", "").partition(":")   # --shaft-heights=leg[:sigma]:
SHAFT_HEIGHTS = SHAFT_HEIGHTS or None                                       # see leg_heights
SHAFT_SIGMA = float(_SH_SIGMA) if _SH_SIGMA else 0.0
if SHAFT_HEIGHTS not in (None, "leg"):
    raise SystemExit(f"--shaft-heights={SHAFT_HEIGHTS}: use leg[:sigma]")
# --foot-shaft=z0,z1 (HUM_M stage B, 2026-12-07): a stiff boot keeps the foot's straight-line fit across (x, y) all
# the way up (with --foot-blend above the boot), while its heights hand over from the foot's (the rim plus x kz) to
# the leg's own map (--shaft-heights=leg) between z0 and z1, original heights. Both are functions of height alone,
# so no part of the boot can cross another; the shaft keeps its share of the shin on a body whose foot is taller
# but whose shin is not (HUM_M: foot heights x1.13, knee 5 mm higher).
_FS = opts.get("foot-shaft")
FOOT_SHAFT = tuple(float(v) for v in _FS.split(",")) if _FS else None
if FOOT_SHAFT and SHAFT_HEIGHTS != "leg":
    raise SystemExit("--foot-shaft needs --shaft-heights=leg")


def leg_heights(a, b, step=0.005, top=0.50, sigma=0.0):
    """--shaft-heights=leg: one height map for the footwear above the foot blend, the body's own, ring by ring:
    the median target height of the map's leg pairs in each `step` of source height, smoothed over three steps
    and kept rising. The body's field, read off the nearest body point, changes abruptly where a boot stands
    off the leg: the lace-up's front bridges the ankle's crease 20-30 mm out, and on the dwarf the field put
    27 mm of its lacing (0.124-0.149 m) into 7 mm, so the laces crossed themselves (268 pairs). Her body's own
    map is no better at the ankle: 0.10-0.12 m goes into 6 mm (x0.3), and the laces crossed themselves in
    728 pairs. A boot is stiff, so with sigma the map is smoothed over that much source height (a Gaussian,
    the ends extended in a straight line): the shaft squeezes about evenly from the foot's top to its own top
    (dwarf plan §12, 2026-11-23). Returns (source heights, target heights) for np.interp."""
    m = (np.abs(a[:, 0]) > 0.03) & (a[:, 2] < top)
    zs, ws = [], []
    for lo in np.arange(0.0, top, step):
        k = m & (a[:, 2] >= lo) & (a[:, 2] < lo + step)
        if k.sum() >= 5:
            zs.append(float(np.median(a[k, 2])))
            ws.append(float(np.median(b[k, 2])))
    zs, ws = np.array(zs), np.array(ws)
    ws = np.convolve(np.r_[ws[0], ws, ws[-1]], np.ones(3) / 3, "valid")
    if sigma > 0:
        grid = np.arange(zs[0] - 3 * sigma, zs[-1] + 3 * sigma + step / 2, step / 2)
        lo, hi = np.polyfit(zs[:6], ws[:6], 1), np.polyfit(zs[-6:], ws[-6:], 1)
        g = np.interp(grid, zs, ws)
        g = np.where(grid < zs[0], np.polyval(lo, grid), np.where(grid > zs[-1], np.polyval(hi, grid), g))
        k = np.exp(-0.5 * ((np.arange(-3 * sigma, 3 * sigma + step / 4, step / 2)) / sigma) ** 2)
        g = np.convolve(g, k / k.sum(), "same")
        inside = (grid >= zs[0]) & (grid <= zs[-1])
        zs, ws = grid[inside], g[inside]
    return zs, np.maximum.accumulate(ws)


def rigid_scale_for(cname):
    """The --rigid-scale mode for a piece in collection `cname`: every collection unless some are named."""
    return RIGID_SCALE if not RIGID_SCALE_IN or cname in RIGID_SCALE_IN else None


def path_opt(key):
    p = Path(opts[key])
    return p if p.is_absolute() else ROOT / p


def to_blender(p):
    """glTF (Y up, front -Z) to Blender (Z up, front +Y): (x, y, z) -> (x, -z, y)."""
    return np.c_[p[:, 0], -p[:, 2], p[:, 1]]


def vertex_normals(pos, tris):
    face = np.cross(pos[tris[:, 1]] - pos[tris[:, 0]], pos[tris[:, 2]] - pos[tris[:, 0]])
    out = np.zeros_like(pos)
    for k in range(3):
        np.add.at(out, tris[:, k], face)
    return out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-12)


def barycentric(p, a, b, c):
    v0, v1, v2 = b - a, c - a, p - a
    d00, d01, d11 = (v0 * v0).sum(1), (v0 * v1).sum(1), (v1 * v1).sum(1)
    d20, d21 = (v2 * v0).sum(1), (v2 * v1).sum(1)
    den = np.maximum(d00 * d11 - d01 * d01, 1e-20)
    v = (d11 * d20 - d01 * d21) / den
    w = (d00 * d21 - d01 * d20) / den
    return np.c_[1 - v - w, v, w]


def rotate_between(u, v, x):
    """Rotate each x by the smallest rotation taking unit u to unit v (Rodrigues)."""
    axis = np.cross(u, v)
    s = np.linalg.norm(axis, axis=1, keepdims=True)
    c = (u * v).sum(1, keepdims=True)
    k = axis / np.maximum(s, 1e-12)
    return x * c + np.cross(k, x) * s + k * (k * x).sum(1, keepdims=True) * (1 - c)


class Surface:
    def __init__(self, pos, tris):
        self.pos, self.tris = pos, tris
        self.normals = vertex_normals(pos, tris)
        self.bvh = BVHTree.FromPolygons([Vector(p) for p in pos], [tuple(map(int, t)) for t in tris],
                                        all_triangles=True)

    def nearest(self, points):
        loc, face, dist, fnorm = [], [], [], []
        for p in points:
            l, n, i, d = self.bvh.find_nearest(Vector(p))
            loc.append(l[:])
            fnorm.append(n[:])
            face.append(i)
            dist.append(d)
        return np.array(loc), np.array(face, int), np.array(dist), np.array(fnorm)

    def signed(self, points):
        loc, _, dist, fnorm = self.nearest(points)
        return np.sign(((points - loc) * fnorm).sum(1)) * dist


def carry(points, src, dst):
    """Closest point on src, carried to dst with the offset turned by the smooth normal."""
    loc, face, dist, _ = src.nearest(points)
    t = src.tris[face]
    bary = barycentric(loc, src.pos[t[:, 0]], src.pos[t[:, 1]], src.pos[t[:, 2]])
    q = np.einsum("nk,nkj->nj", bary, dst.pos[t])
    na = np.einsum("nk,nkj->nj", bary, src.normals[t])
    nb = np.einsum("nk,nkj->nj", bary, dst.normals[t])
    na /= np.linalg.norm(na, axis=1, keepdims=True)
    nb /= np.linalg.norm(nb, axis=1, keepdims=True)
    return q + rotate_between(na, nb, points - loc), dist, nb


def mesh_edges(me):
    e = np.empty(len(me.edges) * 2, int)
    me.edges.foreach_get("vertices", e)
    return e.reshape(-1, 2)


def smooth_far(delta, dist, edges):
    lam = np.clip((dist - SMOOTH_FROM) / (SMOOTH_TO - SMOOTH_FROM), 0, 1)[:, None]
    if not lam.any() or not len(edges):
        return delta
    deg = np.bincount(edges.ravel(), minlength=len(delta)).astype(float)[:, None]
    for _ in range(SMOOTH_ITERS):
        acc = np.zeros_like(delta)
        np.add.at(acc, edges[:, 0], delta[edges[:, 1]])
        np.add.at(acc, edges[:, 1], delta[edges[:, 0]])
        mean = np.where(deg > 0, acc / np.maximum(deg, 1), delta)
        delta = delta * (1 - lam) + mean * lam
    return delta


def coincident(co, tol=1e-6):
    """Pairs of vertices within tol of each other (1 um: as self_crossings rounds). Dorothy's belt halves meet
    at the front centre at copies 0.26 um apart."""
    kd = KDTree(len(co))
    for i, q in enumerate(co):
        kd.insert(Vector(q), i)
    kd.balance()
    return np.array([(i, j) for i, q in enumerate(co) for _, j, _ in kd.find_range(Vector(q), tol) if j > i],
                    int).reshape(-1, 2)


def weld_map(co, tol=1e-6):
    """(first, inverse): one representative per group of coincident vertices, and each vertex's group."""
    parent = np.arange(len(co))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for a, b in coincident(co, tol):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[max(ra, rb)] = min(ra, rb)
    roots = np.array([find(x) for x in range(len(co))])
    first, inverse = np.unique(roots, return_inverse=True)
    return first, inverse.ravel()


def islands(n, edges):
    parent = np.arange(n)

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for a, b in edges:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb
    roots = np.array([find(x) for x in range(n)])
    return [np.flatnonzero(roots == r) for r in np.unique(roots)]


def rigid_groups(co, edges):
    """Islands, with islands closer than RIGID_GROUP to each other merged into one group. Parts touching at
    shared vertex positions (a garter clip's button on its plate) are one island: they move as one solid."""
    isl = islands(len(co), np.concatenate([edges.reshape(-1, 2), coincident(co)]))
    parent = list(range(len(isl)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    lo = np.array([co[g].min(0) for g in isl]) - RIGID_GROUP
    hi = np.array([co[g].max(0) for g in isl]) + RIGID_GROUP
    for a in range(len(isl)):
        for b in range(a + 1, len(isl)):
            if (lo[a] <= hi[b]).all() and (lo[b] <= hi[a]).all():
                d = np.linalg.norm(co[isl[a]][:, None] - co[isl[b]][None], axis=2).min()
                if d < RIGID_GROUP:
                    parent[find(a)] = find(b)
    groups = {}
    for k, g in enumerate(isl):
        groups.setdefault(find(k), []).append(g)
    return list(groups.values()), len(isl)


def tree_of(V, T):
    return BVHTree.FromPolygons([Vector(p) for p in V], [tuple(map(int, t)) for t in T], all_triangles=True)


def poly_tree(V, P):
    """The faces as modelled (quads, n-gons): BVHTree splits a non-planar quad along its other diagonal from
    the loop triangles, and check_garment.py tests these."""
    return BVHTree.FromPolygons([Vector(p) for p in V], P, all_triangles=False)


def crossing_pairs(V, T):
    """Face pairs of one mesh that cross, not counting faces that share a vertex position."""
    key = [tuple(np.round(p, 6)) for p in V]
    sets = [{key[i] for i in t} for t in T]
    tree = tree_of(V, T)
    return {(i, j) for i, j in tree.overlap(tree) if i < j and not (sets[i] & sets[j])}


def self_crossings(V, T):
    return len(crossing_pairs(V, T))


def untangle(co, moved, tris, edges, rounds=30):
    """--untangle: where a piece's faces cross each other and didn't on the source, the vertices of those
    faces and their neighbours move to the centroid of their mesh neighbours, round after round, until none
    crosses (as create_dorothy_shorts.py untangles its shell). Coincident vertices move as one; vertices on
    the centre line keep their x, so the halves stay apart. Returns the positions and the new crossing pairs
    counted before each round."""
    first, weld = weld_map(co)
    nbr = [set() for _ in first]
    for a, b in weld[edges]:
        if a != b:
            nbr[a].add(b)
            nbr[b].add(a)
    nbr = [np.array(sorted(s), int) for s in nbr]
    centre = np.abs(co[first, 0]) < SEAM_X
    before = crossing_pairs(co, tris)
    w = moved[first].copy()
    counts = []
    for _ in range(rounds):
        pairs = crossing_pairs(w[weld], tris) - before
        counts.append(len(pairs))
        if not pairs:
            break
        ring = {weld[i] for pair in pairs for f in pair for i in tris[f]}
        ring |= {int(j) for i in list(ring) for j in nbr[i]}
        new = w.copy()
        for i in ring:
            if len(nbr[i]):
                new[i] = w[nbr[i]].mean(0)
                if centre[i]:
                    new[i, 0] = w[i, 0]
        w = new
    return w[weld], counts


def keep_sides(co, moved):
    """Vertices just off the centre line (within SEAM_X, not on it) whose mirror image is another vertex of the
    piece, where two halves meet, stay on their own side. In a groove (the spine) the body's normals on either
    wall point across, so the clearance push carries each side over: the belt's halves, 0.06 mm apart at the
    back, crossed by 0.02 mm (24 pairs; gnome stage C1, 2026-11-21). A vertex that crossed takes its source x;
    nothing else changes. Vertices on the mirror plane (within PLANE_X) keep their source x too: halves welded
    there share mirrored UVs, and one vest vertex that drifted 0.02 mm off it joined the two UV islands across
    the plane (check_garment: 184 folded UV triangles; gnome stage C1). Returns the positions and how many were
    put back."""
    moved = moved.copy()
    plane = np.flatnonzero((np.abs(co[:, 0]) < PLANE_X) & (moved[:, 0] != co[:, 0]))
    moved[plane, 0] = co[plane, 0]
    near = np.flatnonzero((np.abs(co[:, 0]) < SEAM_X) & (co[:, 0] != 0) & (moved[:, 0] * co[:, 0] < 0))
    if not len(near):
        return moved, len(plane)
    kd = KDTree(len(co))
    for i, q in enumerate(co):
        kd.insert(Vector(q), i)
    kd.balance()
    back = [i for i in near if any(j != i for _, j, _ in kd.find_range(Vector(co[i] * (-1, 1, 1)), 1e-6))]
    moved[back, 0] = co[back, 0]
    return moved, len(back) + len(plane)


def lift_clear(moved, tris, polys, normals, obstacles, same_mesh=False, ignore=(frozenset(), frozenset())):
    """Lift a carried piece off the pieces under it where their faces cross. Each round, every vertex within
    LIFT_RADIUS of a crossing face's vertex moves out along the carrier's normal by up to LIFT_STEP, tapering
    with distance, LIFT_MAX at most in all, so stacked layers (a strap and its keeper) lift together. A strap or
    panel tip built 0.25 mm over the upper crosses it once the upper bulges a little more between the strap's
    vertices. Faces are tested both as triangles and as modelled. obstacles: (vertices, triangles, polygons)
    of the carrier and the other pieces already placed. same_mesh: the obstacles index the same vertices (a
    layer on the rest of its piece), and faces sharing a vertex don't count. Vertices with a zero normal stay.
    ignore: (triangles, polygons) of the moving piece that crossed on the source too, and don't count."""
    trees = [(tree_of(V, T), poly_tree(V, P), [set(map(int, t)) for t in T], [set(p) for p in P])
             for V, T, P in obstacles]
    kd = KDTree(len(moved))
    for i, q in enumerate(moved):
        kd.insert(Vector(q), i)
    kd.balance()
    lifted = np.zeros(len(moved))
    left = 0
    for _ in range(int(round(LIFT_MAX / LIFT_STEP)) + 1):
        tree, ptree = tree_of(moved, tris), poly_tree(moved, polys)
        seeds = set()
        left = 0
        for t, pt, tset, pset in trees:
            pairs, ppairs = tree.overlap(t), ptree.overlap(pt)
            if same_mesh:
                pairs = [(i, j) for i, j in pairs if not (set(map(int, tris[i])) & tset[j])]
                ppairs = [(i, j) for i, j in ppairs if not (set(polys[i]) & pset[j])]
            pairs = [(i, j) for i, j in pairs if i not in ignore[0]]
            ppairs = [(i, j) for i, j in ppairs if i not in ignore[1]]
            left += len(pairs) + len(ppairs)
            seeds.update(int(v) for i, _ in pairs for v in tris[i])
            seeds.update(v for i, _ in ppairs for v in polys[i])
        if not seeds:
            break
        step = np.zeros(len(moved))
        for v in sorted(seeds):
            for _, i, d in kd.find_range(Vector(moved[v]), LIFT_RADIUS):
                step[i] = max(step[i], LIFT_STEP * smoothstep(1 - d / LIFT_RADIUS))
        step = np.minimum(step, LIFT_MAX - lifted)
        if step.max() <= 1e-9:
            break
        moved = moved + normals * step[:, None]
        lifted += step
    return moved, lifted, left


def away_from(points, trees, fallback):
    """The direction a rigid part leaves the surface under it: the normal of the nearest face of the nearest
    obstacle, turned to the part's side. The mean of a closed part's own vertex normals is close to nothing,
    so its direction is noise: a garter clip lifted along it went into its own button (2026-11-20)."""
    c = Vector(points.mean(0))
    best = None
    for t in trees:
        loc, nrm, _, d = t.find_nearest(c)
        if loc is not None and (best is None or d < best[0]):
            best = (d, loc, nrm)
    if best is None:
        n = fallback
    else:
        _, loc, nrm = best
        n = np.array(nrm[:]) * (1.0 if (c - loc).dot(nrm) >= 0 else -1.0)
    return n / max(np.linalg.norm(n), 1e-12)


def lift_rigid(moved, tris, polys, normals, obstacles, groups):
    """lift_clear for rigid parts: a group with a face crossing an obstacle moves out as a whole, away from the
    nearest obstacle (away_from), by LIFT_STEP a round and LIFT_MAX at most, so the part keeps its shape and
    the parts of a group (a clip and its button) stay together."""
    trees = [(tree_of(V, T), poly_tree(V, P)) for V, T, P in obstacles]
    owner = np.full(len(moved), -1)
    idx = [np.concatenate(g) for g in groups]
    for k, g in enumerate(idx):
        owner[g] = k
    gn = np.array([away_from(moved[g], [t for t, _ in trees], normals[g].mean(0)) for g in idx])
    lifted = np.zeros(len(idx))
    left = 0
    for _ in range(int(round(LIFT_MAX / LIFT_STEP)) + 1):
        tree, ptree = tree_of(moved, tris), poly_tree(moved, polys)
        hit, left = set(), 0
        for t, pt in trees:
            pairs, ppairs = tree.overlap(t), ptree.overlap(pt)
            left += len(pairs) + len(ppairs)
            hit.update(int(owner[int(tris[i][0])]) for i, _ in pairs)
            hit.update(int(owner[polys[i][0]]) for i, _ in ppairs)
        hit = [k for k in hit if k >= 0 and lifted[k] < LIFT_MAX - 1e-9]
        if not hit:
            break
        moved = moved.copy()
        for k in hit:
            moved[idx[k]] += gn[k] * LIFT_STEP
            lifted[k] += LIFT_STEP
    return moved, lifted, left


def keep_clearance(pool_co, pool_moved, query, src_s, dst_s, sigma, passes=12):
    """A smooth push field that moves the pool and `query` points out so that no pool vertex within NEAR of the
    source body sits closer to the target body than its own source gap. The push lives on the target body:
    each pass, every pool vertex's deficit (0 where it keeps its gap) along the body's normal at its nearest
    point, as a vector, is averaged (Gaussian, sigma) onto the body's vertices, and each point takes the value
    at its own nearest body point (fixed from the field's position, so it doesn't drift), symmetric in x as the
    field is. Layers stacked over one spot of the body therefore move by exactly the same vector. A mean
    undershoots, so it takes passes. Returns (pool push, query push, (vertices short, largest deficit, largest
    push, deficit left))."""
    d1 = src_s.signed(pool_co)
    near = (d1 > 0) & (d1 < NEAR)
    mir = np.array([-1.0, 1.0, 1.0])
    pts = np.concatenate([pool_moved, query])
    n, n_pool = len(pts), len(pool_moved)
    loc, face, _, _ = dst_s.nearest(np.concatenate([pts, pts * mir]))
    t = dst_s.tris[face]
    bary = barycentric(loc, dst_s.pos[t[:, 0]], dst_s.pos[t[:, 1]], dst_s.pos[t[:, 2]])
    push = np.zeros((n, 3))
    first = None

    def deficits():
        cur = pool_moved + push[:n_pool]
        lp, _, dist, fn = dst_s.nearest(cur)
        d2 = np.sign(((cur - lp) * fn).sum(1)) * dist
        return cur, fn, np.where(near, np.maximum(0.0, d1 - d2), 0.0)
    for _ in range(passes):
        cur, fn, deficit = deficits()
        if first is None:
            first = (int((deficit > 5e-5).sum()), float(deficit.max()))
        if deficit.max() < 5e-5:
            break
        on_body = np.nan_to_num(spatial_smooth(cur, fn * deficit[:, None], dst_s.pos, sigma))
        val = np.einsum("nk,nkj->nj", bary, on_body[t])
        push += (val[:n] + val[n:] * mir) / 2
    _, _, left = deficits()
    most = float(np.linalg.norm(push, axis=1).max())
    return push[:n_pool], push[n_pool:], (first[0], first[1], most, float(left.max()))


def keep_off(pool_co, pool_moved, pairs, field_s, sigma, hold, passes=12):
    """keep_clearance for footwear (--foot-clear): a smooth push field on the target body (field_s) that
    moves a boot upper out wherever a vertex came closer to one of `pairs`' target surfaces than it was to
    the source surface on the source body. Pairs are (source, target, closed): the body is closed, so every
    vertex outside it on the source keeps its gap there, up to NEAR (the x0.6 heights press the instep's
    front into a gnome's foot, which is as tall as Body Type 1's); a piece under the boot (the stockings)
    is open, so a vertex counts only within NEAR over it on the source, and only where its nearest point is
    inside a face (the offset within OVER_COS of the face's normal) on both bodies: the stocking ends at
    the ankle, and points below its edge read as deep inside it. As in keep_clearance, each pass
    averages the deficits along the body's normal (Gaussian, sigma) onto the body's vertices and every
    vertex takes the value at its own nearest body point, mirror-symmetric. Deficits and push are scaled
    by `hold` (0 at the sole's rim). Returns (push, (vertices short, largest deficit, largest push,
    deficit left))."""
    def signed_over(s, pts):
        loc, _, dist, fn = s.nearest(pts)
        dot = ((pts - loc) * fn).sum(1)
        return np.sign(dot) * dist, np.abs(dot) >= OVER_COS * np.maximum(dist, 1e-9)
    target = []
    for s, _, closed in pairs:
        d1, over = signed_over(s, pool_co)
        near = (d1 > 0) if closed else (d1 > 0) & (d1 < NEAR) & over
        target.append(np.where(near, np.minimum(d1, NEAR), -np.inf))
    mir = np.array([-1.0, 1.0, 1.0])
    n = len(pool_moved)
    loc, face, _, _ = field_s.nearest(np.concatenate([pool_moved, pool_moved * mir]))
    t = field_s.tris[face]
    bary = barycentric(loc, field_s.pos[t[:, 0]], field_s.pos[t[:, 1]], field_s.pos[t[:, 2]])
    push = np.zeros((n, 3))
    first = None

    def deficits():
        cur = pool_moved + push
        _, _, _, fn = field_s.nearest(cur)
        deficit = np.zeros(n)
        for (_, dst, closed), tg in zip(pairs, target):
            d2, over = signed_over(dst, cur)
            deficit = np.maximum(deficit, np.where(over | closed, tg - d2, 0.0))
        return cur, fn, deficit * hold
    for _ in range(passes):
        cur, fn, deficit = deficits()
        if first is None:
            first = (int((deficit > 5e-5).sum()), float(deficit.max()))
        if deficit.max() < 5e-5:
            break
        on_body = np.nan_to_num(spatial_smooth(cur, fn * deficit[:, None], field_s.pos, sigma))
        val = np.einsum("nk,nkj->nj", bary, on_body[t])
        push += (val[:n] + val[n:] * mir) / 2 * hold[:, None]
    _, _, left = deficits()
    return push, (first[0], first[1], float(np.linalg.norm(push, axis=1).max()), float(left.max()))


def floor_cloth(co, moved, src_s, dst_s):
    """Push vertices out along the target surface's normal wherever they came closer to it than the source's
    smallest gap (at most GAP_FLOOR), tapered in space over LIFT_RADIUS as lift_clear does."""
    d1, d2 = src_s.signed(co), dst_s.signed(moved)
    near = (d1 > 0) & (d1 < NEAR)
    if not near.any():
        return moved, None
    floor = min(float(d1[near].min()), GAP_FLOOR)
    deficit = np.where(near, np.maximum(0.0, floor - d2), 0.0)
    before = float(d2[near].min())
    if deficit.max() < 2e-5:
        return moved, (floor, before, before, 0, 0.0)
    kd = KDTree(len(moved))
    for i, q in enumerate(moved):
        kd.insert(Vector(q), i)
    kd.balance()
    push = np.zeros(len(moved))
    for i in np.flatnonzero(deficit > 2e-5):
        for _, j, d in kd.find_range(Vector(moved[i]), LIFT_RADIUS):
            push[j] = max(push[j], deficit[i] * smoothstep(1 - d / LIFT_RADIUS))
    push = np.minimum(push, FLOOR_MAX)
    _, _, _, fn = dst_s.nearest(moved)
    moved = moved + fn * push[:, None]
    after = float(dst_s.signed(moved)[near].min())
    return moved, (floor, before, after, int((push > 0).sum()), float(push.max()))


def floor_rigid(co, moved, parts, normals, obstacles, piece_tris):
    """Move each rigid part (a group of islands) out, away from the obstacle that asks most (away_from), until
    every near vertex keeps the source's smallest gap of its piece over each obstacle (at most GAP_FLOOR); a
    part that would then cross an obstacle or another part of its piece stays. A part partly under an
    obstacle on the source (threaded through it, or wrapped by it: a garter clip under the strap folded over
    its bar) takes no floor from it. Only vertices still over the obstacle count: one beside a strap's edge
    reads as under it without crossing it (the buckle asked for 7.4 mm), and crossings are lift_rigid's job.
    obstacles: (source vertices, target vertices, triangles, polygons)."""
    surf = [(Surface(c0, t), Surface(m, t), tree_of(m, t), poly_tree(m, q)) for c0, m, t, q in obstacles]
    floors = []
    for s0, s1, _, _ in surf:
        d1 = s0.signed(co)
        near = (d1 > 0) & (d1 < NEAR)
        floors.append((min(float(d1[near].min()), GAP_FLOOR), near, d1) if near.any() else None)
    moved = moved.copy()
    out = []
    for part in parts:
        need, ask = 0.0, None
        for (s0, s1, tr, _), fl in zip(surf, floors):
            if fl is None:
                continue
            floor, near, d1 = fl
            if ((d1[part] < 0) & (d1[part] > -NEAR)).any():
                continue
            d2 = s1.signed(moved[part])
            m = near[part] & (d2 > -2e-5)
            if m.any() and float(np.max(floor - d2[m])) > need:
                need, ask = float(np.max(floor - d2[m])), tr
        if need < 2e-5:
            continue
        n = away_from(moved[part], [ask], normals[part].mean(0))
        trial = moved[part] + n * min(need, FLOOR_MAX)
        pv = {int(v): k for k, v in enumerate(part)}
        tris = [tuple(pv[int(v)] for v in t) for t in piece_tris if int(t[0]) in pv]
        tt = tree_of(trial, np.array(tris)) if tris else None
        candidate = moved.copy()
        candidate[part] = trial
        if (tt is not None and any(tt.overlap(tr) for _, _, tr, _ in surf)) or                 self_crossings(candidate, piece_tris) > self_crossings(moved, piece_tris):
            out.append((len(part), need, False))
            continue
        moved[part] = trial
        out.append((len(part), need, True))
    return moved, out


def press_under(co, moved, parts, obstacles, body_src, body_dst):
    """Where a rigid part still sits closer over a piece under it than the source's smallest gap (floor_rigid
    could not move it: a garter clip's bar is inside the strap folded over it), press that piece in under it:
    each of its vertices moves away from the part by the largest nearby deficit, tapered over LIFT_RADIUS, at
    most FLOOR_MAX, as cloth gives under a clip. A press that would bring the piece closer to the body than its
    own floor (floor_cloth's) is left out. obstacles: (name, source vertices, target vertices, triangles).
    Returns {name: (new target vertices, vertices pressed, deepest press)}."""
    out = {}
    for name, c0, m, t in obstacles:
        s0, s1 = Surface(c0, t), Surface(m, t)
        d1 = s0.signed(co)
        near = (d1 > 0) & (d1 < NEAR)
        if not near.any():
            continue
        floor = min(float(d1[near].min()), GAP_FLOOR)
        kd = None
        new = m.copy()
        for part in parts:
            if ((d1[part] < 0) & (d1[part] > -NEAR)).any():
                continue
            d2 = s1.signed(moved[part])
            sel = near[part] & (d2 > -2e-5)
            deficit = np.where(sel, floor - d2, 0.0)
            if deficit.max() < 2e-5:
                continue
            if kd is None:
                kd = KDTree(len(m))
                for i, q in enumerate(m):
                    kd.insert(Vector(q), i)
                kd.balance()
            n = away_from(moved[part], [tree_of(m, t)], np.zeros(3))
            press = np.zeros(len(m))
            for h, dv in zip(moved[part][deficit > 2e-5], deficit[deficit > 2e-5]):
                for _, j, d in kd.find_range(Vector(h), LIFT_RADIUS):
                    press[j] = max(press[j], dv * smoothstep(1 - d / LIFT_RADIUS))
            trial = new - n * np.minimum(press, FLOOR_MAX)[:, None]
            hit = press > 0
            own = body_src.signed(c0[hit])
            if (body_dst.signed(trial[hit]) < np.minimum(np.maximum(own, 0.0), GAP_FLOOR) - 2e-5).any():
                continue
            new = trial
        if (new != m).any():
            moved_by = np.linalg.norm(new - m, axis=1)
            out[name] = (new, int((moved_by > 0).sum()), float(moved_by.max()))
    return out


def rigid_rotation(p, q):
    cp, cq = p.mean(0), q.mean(0)
    u, _, vt = np.linalg.svd((p - cp).T @ (q - cq))
    d = np.sign(np.linalg.det(vt.T @ u.T))
    return vt.T @ np.diag([1, 1, d]) @ u.T


def rigid_fit(co, moved, group, scaled=False, fixed=None):
    """Fit a group of islands: one best-fit rotation for the group (so parts built nearly touching don't
    turn into each other), each island keeping its own carried centre (so their gaps grow with the piece
    under them, as every other gap does). With scaled (--rigid-scale=local), the group also takes the best-fit
    uniform scale of its carried vertices (Umeyama): it shrinks evenly by as much as the body around it, its
    shape kept; `fixed` gives the scale instead (--rigid-scale=piece). Returns the moved positions and the
    scale (1 when not scaled)."""
    whole = np.concatenate(group)
    r = rigid_rotation(co[whole], moved[whole])
    s = 1.0
    if scaled:
        # Scaled, the group moves as one solid about its own centre: islands scaled each about their own
        # centre cut into each other where they nest or interlock (a buckle's frame and prong: 44 crossing
        # pairs; a button's layers: 21; gnome refit, 2026-11-21).
        p, q = co[whole] - co[whole].mean(0), moved[whole] - moved[whole].mean(0)
        s = float(np.einsum("ij,ij->", q, p @ r.T) / max(float((p * p).sum()), 1e-20)) if fixed is None else fixed
        moved[whole] = s * p @ r.T + moved[whole].mean(0)
        return moved, s
    for isl in group:
        moved[isl] = (co[isl] - co[isl].mean(0)) @ r.T + moved[isl].mean(0)
    return moved, s


def local_scale(co, moved, polys, n):
    """Per vertex: the square root of the area ratio, moved against source, of the faces around it, the even
    shrink of the surface there (--rigid-scale=local widths)."""
    acc, cnt = np.zeros(n), np.zeros(n)
    for q in polys:
        q = list(q)
        a0 = a1 = 0.0
        for k in range(1, len(q) - 1):
            a0 += np.linalg.norm(np.cross(co[q[k]] - co[q[0]], co[q[k + 1]] - co[q[0]]))
            a1 += np.linalg.norm(np.cross(moved[q[k]] - moved[q[0]], moved[q[k + 1]] - moved[q[0]]))
        if a0 > 1e-14:
            acc[q] += np.sqrt(a1 / a0)
            cnt[q] += 1
    return np.where(cnt > 0, acc / np.maximum(cnt, 1), 1.0)


def smoothstep(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


class Foot:
    """The feet's straight-line fit: (x, y) by a 2x3 affine map fitted to the map's foot pairs, heights
    over the sole's rim by the slope of the pairs' heights. Both feet are fitted at once, the right
    (x < 0) mirrored onto the left; pairs further off than 3x the median residual are dropped, twice."""

    def __init__(self, a, b, code):
        m = code == FOOT_CODE
        A, B = a[m].copy(), b[m].copy()
        A[A[:, 0] < 0, 0] *= -1
        B[B[:, 0] < 0, 0] *= -1
        X = np.c_[A[:, :2], np.ones(len(A))]
        keep = np.ones(len(A), bool)
        for rnd in range(3):
            self.M = np.linalg.lstsq(X[keep], B[keep, :2], rcond=None)[0]
            r = np.linalg.norm(B[:, :2] - X @ self.M, axis=1)
            if rnd < 2:
                keep = r < 3 * np.median(r)
        self.kz = float(np.polyfit(A[keep, 2], B[keep, 2], 1)[0])
        self.pairs, self.kept = len(A), int(keep.sum())
        self.residual_mm = (float(np.median(r[keep]) * 1000), float(np.percentile(r[keep], 95) * 1000))

    def xy(self, p):
        s = np.where(p[:, 0] < 0, -1.0, 1.0)
        q = np.c_[p[:, 0] * s, p[:, 1], np.ones(len(p))] @ self.M
        return np.c_[q[:, 0] * s, q[:, 1]]

    def apply(self, p, rim, keep_z=False):
        out = np.empty_like(p)
        out[:, :2] = self.xy(p)
        if FOOT_HEIGHT is not None and not FOOT_HEIGHT_SOLE:   # --foot-height=k: every height times k
            out[:, 2] = FOOT_HEIGHT * p[:, 2]
            return out
        r = rim(p)
        out[:, 2] = p[:, 2] if keep_z else np.where(p[:, 2] > r, r + self.kz * (p[:, 2] - r), p[:, 2])
        return out

    def describe(self):
        (ax, bx, cx), (ay, by, cy) = self.M.T
        return (f"x' = {ax:.4f} x {bx:+.4f} y {cx:+.4f}, y' = {ay:.4f} x {by:+.4f} y {cy:+.4f} (left foot; "
                f"the right mirrored), heights over the rim x {self.kz:.3f}; {self.kept} of {self.pairs} pairs, "
                f"residual median {self.residual_mm[0]:.2f} mm, 95% {self.residual_mm[1]:.2f} mm")


def blend_folds(co, moved, edges, band):
    """Edges in the foot blend's band that rise on the source by over 1 mm and fall after the refit: where the
    foot transform and the body's field disagree in height by more than the band can take, the smoothstep
    turns the boot over on itself (the dwarf's foot is x1.11 as tall as Body Type 1's, her shin x0.62:
    up to 50 mm apart in a 0.10-0.17 m band, and the lace-up's laces crossed themselves in 1238 pairs)."""
    e = edges[band[edges].all(1)]
    up = co[e[:, 1], 2] - co[e[:, 0], 2]
    e, up = e[np.abs(up) > 1e-3], up[np.abs(up) > 1e-3]
    after = moved[e[:, 1], 2] - moved[e[:, 0], 2]
    return int((np.sign(up) != np.sign(after)).sum())


def sole_drop(co, rim, k, fade=FOOT_SOLE_FADE):
    """--foot-height=k:sole: how far each point comes down once the boot is refitted. At or under the sole's
    rim (original heights) a point comes down to k of its height, as the sole does; above the rim the upper
    comes down by the rim's loss, (1 - k) times the rim, fading to nothing over `fade` (a smoothstep). The
    drop only ever shrinks going up, so the upper stretches down to the lower sole and never turns over."""
    r = rim(co)
    z = co[:, 2]
    return (1 - k) * np.minimum(z, r) * (1 - smoothstep((z - r) / fade))


def sole_rim(co):
    """The sole's top height by length, per side: the highest sole point in each RIM_STEP of y."""
    tables = {}
    for side in (1, -1):
        s = co[co[:, 0] * side > 0]
        lo = np.floor(s[:, 1].min() / RIM_STEP) * RIM_STEP
        k = ((s[:, 1] - lo) // RIM_STEP).astype(int)
        ys, zs = [], []
        for i in np.unique(k):
            ys.append(lo + (i + 0.5) * RIM_STEP)
            zs.append(s[k == i, 2].max())
        zs = np.array(zs)
        # A slice holding only the sole's underside (a sole with few rings along its length) is a dip, not the rim:
        # it takes the lower of the highest points two slices either side. Hello Owlie's slab sole read 33.2 and
        # -6.8 mm in turn, and the upper above it bent by up to 5 mm a slice (HUM_M stage B, 2026-12-07). A real
        # change of height (a heel's breast) has the same height on one side, so it is no dip and stays.
        fill = zs.copy()
        for i in range(len(zs)):
            before, after = zs[max(0, i - 2):i], zs[i + 1:i + 3]
            if len(before) and len(after) and zs[i] < min(before.max(), after.max()) - RIM_DIP:
                fill[i] = min(before.max(), after.max())
        tables[side] = (np.array(ys), fill)

    def rim(p):
        out = np.empty(len(p))
        left = p[:, 0] >= 0
        for side, m in ((1, left), (-1, ~left)):
            ys, zs = tables[side]
            out[m] = np.interp(p[m, 1], ys, zs)
        return out
    rim.tables = tables
    return rim


def object_tris(obj):
    obj.data.calc_loop_triangles()
    return np.array([tuple(t.vertices) for t in obj.data.loop_triangles])


def face_regions(obj):
    """The face tags (DOR_Region, HO_Region...: the face attribute named *_Region) per polygon and per loop triangle
    (None if the piece has none). Only DOR_Region was read until Hello Owlie's Body Type 2 refit (2026-12-07): its
    --layers then took the whole piece and failed."""
    me = obj.data
    a = next((a_ for a_ in me.attributes if a_.name.endswith("_Region") and a_.domain == "FACE"), None)
    if a is None:
        return None, None
    poly = np.array([d.value for d in a.data])
    me.calc_loop_triangles()
    return poly, poly[np.array([t.polygon_index for t in me.loop_triangles])]


def piece_spec(text):
    """'a,b:1+3' -> {'a': None, 'b': [1, 3]}: whole pieces, or the faces with those region tags."""
    out = {}
    for item in filter(None, text.split(",")):
        name, _, regs = item.partition(":")
        out[name] = [int(r) for r in regs.split("+")] if regs else None
    return out


def spatial_smooth(pool_co, pool_delta, query_co, sigma):
    """The Gaussian-weighted mean of the pool's displacements within 3 sigma of each query point (NaN where
    there are none)."""
    kd = KDTree(len(pool_co))
    for i, q in enumerate(pool_co):
        kd.insert(Vector(q), i)
    kd.balance()
    out = np.full((len(query_co), 3), np.nan)
    for i, q in enumerate(query_co):
        hits = kd.find_range(Vector(q), 3 * sigma)
        if not hits:
            continue
        idx = np.fromiter((h[1] for h in hits), int, len(hits))
        d = np.fromiter((h[2] for h in hits), float, len(hits))
        w = np.exp(-0.5 * (d / sigma) ** 2)
        out[i] = w @ pool_delta[idx] / w.sum()
    return out


def ribbon_across(co, polys):
    """Edges across a ribbon or strap, from its quad grid. From a quad, crossing one pair of its opposite edges
    again and again walks the ribbon's width (to its edge, or round a strap's section) and crossing the other
    pair walks its length; the edges crossed on the longer walk (in source metres) lie across."""
    quads = [p for p in polys if len(p) == 4]
    owner = {}
    for f, q in enumerate(quads):
        for k in range(4):
            owner.setdefault(frozenset((q[k], q[(k + 1) % 4])), []).append(f)
    centre = np.array([co[list(q)].mean(0) for q in quads]) if quads else np.zeros((0, 3))

    def walk(f, k):
        length, seen = 0.0, {f}
        while True:
            e = frozenset((quads[f][k], quads[f][(k + 1) % 4]))
            nxt = [g for g in owner[e] if g != f]
            if len(nxt) != 1 or nxt[0] in seen:
                return length
            g = nxt[0]
            q = quads[g]
            j = next(j for j in range(4) if frozenset((q[j], q[(j + 1) % 4])) == e)
            length += float(np.linalg.norm(centre[g] - centre[f]))
            f, k = g, (j + 2) % 4
            seen.add(f)

    across = set()
    for f, q in enumerate(quads):
        ends = []
        for k in (0, 1):
            ends.append(walk(f, k) + walk(f, k + 2))
        k = 0 if ends[0] > ends[1] else 1
        for kk in (k, k + 2):
            across.add(frozenset((q[kk], q[(kk + 1) % 4])))
    return across


def keep_widths(co, moved, edges, across, pinned, iters=2000, scale=None):
    """Least squares: edges across keep their source length (the field's direction), every other edge keeps
    the field's vector, and each vertex is held at the field's position by WIDTH_HOLD (pinned ones firmly).
    With scale (per edge), the edges across take their source length times it instead. Solved by conjugate
    gradients, x, y and z at once."""
    t = moved[edges[:, 1]] - moved[edges[:, 0]]
    l0 = np.linalg.norm(co[edges[:, 1]] - co[edges[:, 0]], axis=1)
    if scale is not None:
        l0 = l0 * scale
    l1 = np.linalg.norm(t, axis=1)
    t[across] *= (l0[across] / np.maximum(l1[across], 1e-12))[:, None]
    hold = np.where(pinned, 1e3, WIDTH_HOLD)[:, None]

    def A(x):
        d = x[edges[:, 1]] - x[edges[:, 0]]
        out = hold * x
        np.add.at(out, edges[:, 1], d)
        np.add.at(out, edges[:, 0], -d)
        return out
    b = hold * moved
    np.add.at(b, edges[:, 1], t)
    np.add.at(b, edges[:, 0], -t)
    x = moved.copy()
    r = b - A(x)
    p = r.copy()
    rs = (r * r).sum(0)
    for _ in range(iters):
        if rs.max() < 1e-24:
            break
        Ap = A(p)
        a = rs / np.maximum((p * Ap).sum(0), 1e-30)
        x += p * a
        r -= Ap * a
        rs_new = (r * r).sum(0)
        p = r + p * (rs_new / np.maximum(rs, 1e-30))
        rs = rs_new
    return x


def main():
    t0 = time.time()
    data = np.load(path_opt("map"))
    src = Surface(to_blender(data["pos_a"]), data["tris"])
    dst = Surface(to_blender(data["pos_b"]), data["tris"])
    body_name = opts.get("body", "HUM_FS")
    collections = opts["collections"].split(",")
    rigid = piece_spec(opts.get("rigid", ""))
    spatial = {c: float(v) for c, v in (item.split(":") for item in filter(None, opts.get("spatial", "").split(",")))}
    layers = piece_spec(opts.get("layers", ""))
    body_clear = set(filter(None, opts.get("body-clear", "").split(",")))
    ribbons = piece_spec(opts.get("ribbons", ""))

    old_rig = bpy.data.objects["Armature"]
    old_body = next(o for o in bpy.data.objects if o.type == "MESH" and o.name.endswith("_NKD_Body_A_Mesh"))
    bv = np.array([old_body.matrix_world @ v.co for v in old_body.data.vertices])
    gap = np.abs(src.signed(bv))
    print(f"OUT map vs {old_body.name}: largest gap {gap.max() * 1000:.3f} mm (the map's source is this body)")
    old_rig.name = "BT1_Armature"

    with bpy.data.libraries.load(str(path_opt("target")), link=False) as (lib, into):
        into.objects = [n for n in lib.objects if n == "Armature" or n == f"{body_name}_NKD_Body_A_Mesh"]
    for o in into.objects:
        bpy.context.scene.collection.objects.link(o)
    rig = bpy.data.objects["Armature"]
    new_body = bpy.data.objects[f"{body_name}_NKD_Body_A_Mesh"]
    new_body.data.calc_loop_triangles()
    real = Surface(np.array([new_body.matrix_world @ v.co for v in new_body.data.vertices]),
                   np.array([tuple(t.vertices) for t in new_body.data.loop_triangles]))
    centres = dst.pos[dst.tris].mean(1)                # the vertices lie on the body; the faces may not
    gap = np.abs(real.signed(centres))
    print(f"OUT map's faces vs {new_body.name}: median gap {np.median(gap) * 1000:.2f} mm, 99% "
          f"{np.percentile(gap, 99) * 1000:.2f}, largest {gap.max() * 1000:.2f} mm (quads split along "
          f"other diagonals)")

    carriers = {k: v.split("+") for k, v in (item.split(":") for item in filter(None, opts.get("carriers", "").split(",")))}
    foot_soles = dict(item.split(":") for item in filter(None, opts.get("foot", "").split(",")))
    foot_clear = {c: [p for p in v.split("+") if p] for c, _, v in
                  (item.partition(":") for item in filter(None, opts.get("foot-clear", "").split(",")))}
    z0, z1 = (float(v) for v in opts["foot-blend"].split(",")) if "foot-blend" in opts else FOOT_BLEND
    foot = Foot(to_blender(data["pos_a"]), to_blender(data["pos_b"]), data["code"]) if foot_soles else None
    leg_z = leg_heights(to_blender(data["pos_a"]), to_blender(data["pos_b"]), sigma=SHAFT_SIGMA) if SHAFT_HEIGHTS and foot else None
    if leg_z is not None:
        at = np.array([0.08, 0.10, 0.12, 0.15, 0.20, 0.25, 0.30, 0.40])
        print(f"OUT shaft heights from the leg's own map (smoothed over {SHAFT_SIGMA * 1000:.0f} mm): " + ", ".join(
            f"{z * 1000:.0f}->{h * 1000:.0f}" for z, h in zip(at, np.interp(at, *leg_z))) + " mm")
    rims = {}
    if foot:
        print("OUT foot transform:", foot.describe())
        for cname, sole in foot_soles.items():
            so = bpy.data.objects[sole]
            rims[cname] = sole_rim(np.array([so.matrix_world @ v.co for v in so.data.vertices]))
            ys, zs = rims[cname].tables[1]
            print(f"OUT {sole} rim (left): {zs.max() * 1000:.1f} mm at its highest, {zs[0] * 1000:.1f} at the "
                  f"heel end, {zs[-1] * 1000:.1f} at the toe end; blend into the body's field {z0}-{z1} m")

    queue = [(cname, obj) for cname in collections for obj in bpy.data.collections[cname].objects
             if obj.type == "MESH"]
    order, placed = [], set()
    while queue:                                   # carriers before the pieces on them
        ready = [(c, o) for c, o in queue if all(n in placed for n in carriers.get(o.name, []))]
        if not ready:
            raise SystemExit(f"carrier missing or circular: {[o.name for _, o in queue]}")
        for item in ready:
            order.append(item)
            placed.add(item[1].name)
            queue.remove(item)

    report, done, rigid_scales = {}, {}, {}
    polys_of = {o.name: [tuple(p.vertices) for p in o.data.polygons] for _, o in order}
    field = {}
    for cname, obj in order:
        co = np.array([obj.matrix_world @ v.co for v in obj.data.vertices])
        moved, dist, _ = carry(co, src, dst)
        field[obj.name] = (co, co + smooth_far(moved - co, dist, mesh_edges(obj.data)))
    old_body.data.calc_loop_triangles()
    src_real = (np.array([old_body.matrix_world @ v.co for v in old_body.data.vertices]),
                np.array([tuple(t.vertices) for t in old_body.data.loop_triangles]),
                [tuple(q.vertices) for q in old_body.data.polygons])
    dst_real = (real.pos, real.tris, [tuple(q.vertices) for q in new_body.data.polygons])
    src_body_s = Surface(src_real[0], src_real[1])
    for cname, sigma in spatial.items():
        names = [o.name for c, o in order if c == cname and o.name not in carriers]
        pool = [n for n in names if not (n in rigid and rigid[n] is None)]   # rigid pieces only read it
        t1 = time.time()
        q = np.concatenate([field[n][0] for n in names])
        both = spatial_smooth(np.concatenate([field[n][0] for n in pool]),
                              np.concatenate([field[n][1] - field[n][0] for n in pool]),
                              np.concatenate([q, q * (-1, 1, 1)]), sigma)
        sm, mirrored = both[:len(q)], both[len(q):] * (-1, 1, 1)
        sm = np.where(np.isnan(mirrored[:, :1]), sm, (sm + mirrored) / 2)      # mirror-symmetric
        k = 0
        for n in names:
            co, moved = field[n]
            d = sm[k:k + len(co)]
            k += len(co)
            own = np.isnan(d[:, 0])
            field[n] = (co, np.where(own[:, None], moved, co + np.nan_to_num(d)))
        print(f"OUT {cname}: field smoothed in space across {len(pool)} pieces ({len(names) - len(pool)} rigid "
              f"reading it), sigma {sigma * 1000:.0f} mm, mirror-symmetric, in {time.time() - t1:.0f} s")
        if cname in body_clear:
            t1 = time.time()
            pool_co = np.concatenate([field[n][0] for n in pool])
            pool_moved = np.concatenate([field[n][1] for n in pool])
            rest = [n for n in names if n not in pool]
            query = np.concatenate([field[n][1] for n in rest]) if rest else np.zeros((0, 3))
            pp, qp, (short, worst, most, left) = keep_clearance(pool_co, pool_moved, query, src_body_s, real,
                                                                sigma)
            k = j = 0
            for n in names:
                co, moved = field[n]
                if n in pool:
                    field[n] = (co, moved + pp[k:k + len(co)])
                    k += len(co)
                else:
                    field[n] = (co, moved + qp[j:j + len(co)])
                    j += len(co)
            report.setdefault("_clearance", {})[cname] = dict(short=short, worst_mm=worst * 1000,
                                                              push_mm=most * 1000, left_mm=left * 1000)
            print(f"OUT {cname}: clearance kept: {short} vertices came closer to the body than on the source, by up to "
                  f"{worst * 1000:.2f} mm; field pushed out by up to {most * 1000:.2f} mm; {left * 1000:.2f} mm left, in "
                  f"{time.time() - t1:.0f} s")
    same_collection = {c: {o.name for o in bpy.data.collections[c].objects} for c in collections}
    for cname, obj in order:
        me = obj.data
        co, moved = field[obj.name]
        edges = mesh_edges(me)
        deferred = None
        how = "body" if cname not in spatial else f"body, smoothed in space ({spatial[cname] * 1000:.0f} mm)"
        preg, treg = face_regions(obj)
        widths = None
        if obj.name in ribbons:
            regs = ribbons[obj.name]
            polys = polys_of[obj.name]
            sel = [q for q, r in zip(polys, preg if regs else [0] * len(polys)) if regs is None or r in regs]
            sub = np.unique(np.concatenate([np.array(q) for q in sel]))
            other = set(v for q, r in zip(polys, preg if regs else [0] * len(polys)) if regs and r not in regs
                        for v in q)
            # vertices at one place (an end cap built as its own island) are one unknown, so they stay together
            first, weld = weld_map(co[sub])
            index = -np.ones(len(co), int)
            index[sub] = weld
            sub_polys = [tuple(index[list(q)]) for q in sel]
            wco, wmoved = co[sub][first], moved[sub][first]
            across_set = ribbon_across(wco, sub_polys)
            e_sub = np.array(sorted({tuple(sorted((q[k], q[(k + 1) % len(q)]))) for q in sub_polys
                                     for k in range(len(q)) if q[k] != q[(k + 1) % len(q)]}))
            across = np.array([frozenset(e) in across_set for e in map(tuple, e_sub)])
            pinned = np.zeros(len(first), bool)
            pinned[weld[[i for i, v in enumerate(sub) if v in other]]] = True
            ratio0 = (np.linalg.norm(wmoved[e_sub[across, 1]] - wmoved[e_sub[across, 0]], axis=1)
                      / np.linalg.norm(wco[e_sub[across, 1]] - wco[e_sub[across, 0]], axis=1))
            scale = None
            rscale = rigid_scale_for(cname)
            if rscale:                          # option (b): widths shrink evenly with the surface under them
                vs = local_scale(wco, wmoved, sub_polys, len(wco))
                scale = (vs[e_sub[:, 0]] + vs[e_sub[:, 1]]) / 2
                if rscale == "piece":           # one width ratio along the whole ribbon
                    scale = np.full(len(scale), float(np.median(scale[across])))
            kept = keep_widths(wco, wmoved, e_sub, across, pinned, scale=scale)
            ratio1 = (np.linalg.norm(kept[e_sub[across, 1]] - kept[e_sub[across, 0]], axis=1)
                      / np.linalg.norm(wco[e_sub[across, 1]] - wco[e_sub[across, 0]], axis=1))
            moved = moved.copy()
            moved[sub] = kept[weld]
            widths = [float(np.median(ratio0)), float(np.median(ratio1)), float(np.percentile(ratio1, 5)),
                      float(np.percentile(ratio1, 95))]
            how += "; widths kept" if scale is None else "; widths scaled evenly"
            if scale is not None:
                widths.append(float(np.median(scale[across])))
            print(f"OUT {obj.name:20} ribbon widths {'kept' if scale is None else 'scaled evenly'} "
                  f"({'whole' if regs is None else 'regions ' + '+'.join(map(str, regs))}"
                  f", {int(across.sum())} edges across): across-edge length x{widths[0]:.3f} -> x{widths[1]:.3f} "
                  f"[{widths[2]:.3f}-{widths[3]:.3f}]"
                  + (f", target x{widths[4]:.3f} (median)" if scale is not None else ""))
        if obj.name in layers:
            tris = object_tris(obj)
            lay_t, lay_p = np.isin(treg, layers[obj.name]), np.isin(preg, layers[obj.name])
            rest_t = tris[~lay_t]
            only = np.setdiff1d(np.unique(tris[lay_t]), np.unique(rest_t))     # on the layer alone
            s_rest, d_rest = Surface(co, rest_t), Surface(moved, rest_t)
            new, _, nrm = carry(co[only], s_rest, d_rest)
            side = np.sign(s_rest.signed(co[only]))
            moved = moved.copy()
            moved[only] = new
            normals = np.zeros_like(moved)
            normals[only] = nrm * side[:, None]
            polys = polys_of[obj.name]
            rest_p = [q for q, lp in zip(polys, lay_p) if not lp]
            moved, lifted, left = lift_clear(moved, tris[lay_t], [q for q, lp in zip(polys, lay_p) if lp],
                                             normals, [(moved.copy(), rest_t, rest_p)], same_mesh=True)
            how += f"; regions {'+'.join(map(str, layers[obj.name]))} on the rest of it"
            print(f"OUT {obj.name:20} regions {layers[obj.name]} carried on the rest of the piece: {len(only)} "
                  f"vertices ({int((side < 0).sum())} under it), lifted {(lifted > 0).sum()} by up to "
                  f"{lifted.max() * 1000:.2f} mm; crossing faces left {left}")
        if obj.name in carriers:
            rides = [carry(co, Surface(done[cn][0], done[cn][2]), Surface(done[cn][1], done[cn][2]))
                     for cn in carriers[obj.name]]
            dists = np.array([d_ for _, d_, _ in rides])           # each vertex rides the carriers by their
            w = np.exp(-(dists - dists.min(0)) / CARRY_BLEND)       # distance on the source, a soft minimum
            w /= w.sum(0)
            moved = sum(w[k][:, None] * m_ for k, (m_, _, _) in enumerate(rides))
            normals = sum(w[k][:, None] * n_ for k, (_, _, n_) in enumerate(rides))
            normals /= np.linalg.norm(normals, axis=1, keepdims=True)
            how = "on " + "+".join(carriers[obj.name])
            tris = object_tris(obj)
            src_tree = tree_of(co, tris)                # pieces it already crossed on the source body don't count
            under_named = [(name, c0, m, t) for name, (c0, m, t) in done.items()
                           if name in same_collection[cname] and not src_tree.overlap(tree_of(c0, t))]
            under_src = [(c0, m, t, polys_of[name]) for name, c0, m, t in under_named]
            under = [(m, t, q) for _, m, t, q in under_src]
            if obj.name in rigid and rigid[obj.name] is None:
                deferred = (tris, normals, under, under_src, under_named)   # lifted as solids after the rigid fit
            else:
                moved, lifted, left = lift_clear(moved, tris, polys_of[obj.name], normals, under)
                if lifted.any() or left:
                    print(f"OUT {obj.name:20} lifted off the pieces under it: {(lifted > 0).sum()} vertices, up "
                          f"to {lifted.max() * 1000:.2f} mm; crossing faces left {left}")
        elif cname in rims:
            is_sole = obj.name == foot_soles[cname]
            f = foot.apply(co, rims[cname], keep_z=is_sole)
            if leg_z is not None and not is_sole:      # --shaft-heights=leg: heights from the leg's own map
                moved = moved.copy()
                moved[:, 2] = np.interp(co[:, 2], *leg_z)
            if FOOT_SHAFT and not is_sole:             # --foot-shaft: heights from the foot's to the leg's
                ws = smoothstep((co[:, 2] - FOOT_SHAFT[0]) / (FOOT_SHAFT[1] - FOOT_SHAFT[0]))
                f = f.copy()
                f[:, 2] = f[:, 2] * (1 - ws) + np.interp(co[:, 2], *leg_z) * ws
                if not np.all(np.diff(f[np.argsort(co[:, 2]), 2]) >= -1e-6):
                    print(f"OUT {obj.name:20} WARNING --foot-shaft: heights are not kept in order")
            w = smoothstep((co[:, 2] - z0) / (z1 - z0))[:, None]
            if is_sole:                        # the sole stays on the foot transform, flat on the ground, even
                w = np.zeros_like(w)           # where a low --foot-blend reaches it (the dwarf's 0.06 m)
            band = (w[:, 0] > 0) & (w[:, 0] < 1)
            if band.any():
                gapf = np.linalg.norm(f[band] - moved[band], axis=1) * 1000
                dz = (moved[band, 2] - f[band, 2]) * 1000
                print(f"OUT {obj.name:20} foot vs body field in the blend: median {np.median(gapf):.1f} mm, "
                      f"95% {np.percentile(gapf, 95):.1f}, largest {gapf.max():.1f}; heights (field - foot) "
                      f"{np.percentile(dz, 5):+.1f} to {np.percentile(dz, 95):+.1f} mm")
                zn = f * (1 - w) + moved * w            # the blend must keep heights in order up the boot
                fold = blend_folds(co, zn, mesh_edges(obj.data), band)
                if fold:
                    print(f"OUT {obj.name:20} WARNING the blend turns {fold} edges over in height (an edge rising "
                          f"on the source falls after): widen --foot-blend")
            moved = f * (1 - w) + moved * w
            if FOOT_HEIGHT_SOLE:                   # the sole x k, the upper down with it (sole_drop)
                moved = moved.copy()
                moved[:, 2] -= sole_drop(co, rims[cname], FOOT_HEIGHT)
            how = ("sole (heights kept)" if not FOOT_HEIGHT_SOLE else f"sole (heights x{FOOT_HEIGHT})") if is_sole else "foot"
            if cname in foot_clear and not is_sole:
                t1 = time.time()
                pairs = [(src_body_s, real, True)] + [(Surface(done[p][0], done[p][2]),
                                                       Surface(done[p][1], done[p][2]), False)
                                                      for p in foot_clear[cname]]
                hold = smoothstep((co[:, 2] - rims[cname](co) - FOOT_HOLD[0]) / (FOOT_HOLD[1] - FOOT_HOLD[0]))
                sig = float(opts.get("foot-clear-sigma", spatial.get(cname, 0.008)))
                push, (short, worst, most, left) = keep_off(co, moved, pairs, real, sig, hold,
                                                            passes=int(opts.get("foot-clear-passes", 12)))
                moved = moved + push
                how += "; kept off " + "+".join(["the body"] + foot_clear[cname])
                report.setdefault("_clearance", {})[obj.name] = dict(short=short, worst_mm=worst * 1000,
                                                                     push_mm=most * 1000, left_mm=left * 1000)
                print(f"OUT {obj.name:20} kept off the body and {'+'.join(foot_clear[cname])}: {short} vertices "
                      f"closer than on the source, by up to {worst * 1000:.2f} mm; pushed out by up to "
                      f"{most * 1000:.2f} mm; {left * 1000:.2f} mm left, in {time.time() - t1:.0f} s")
        if obj.name in rigid:
            regs = rigid[obj.name]
            if regs is None:
                sub, e_sub = np.arange(len(co)), edges
            else:
                sel = [q for q, r in zip(polys_of[obj.name], preg) if r in regs]
                sub = np.unique(np.concatenate([np.array(q) for q in sel]))
                index = -np.ones(len(co), int)
                index[sub] = np.arange(len(sub))
                e_sub = index[edges]
                e_sub = e_sub[(e_sub >= 0).all(1)]
            groups, n_isl = rigid_groups(co[sub], e_sub)
            if len(groups) < n_isl:
                print(f"OUT {obj.name:20} {n_isl} islands move as {len(groups)} groups sharing a rotation (closer than "
                      f"{RIGID_GROUP * 1000:.1f} mm merged)")
            moved = moved.copy()
            groups = [[sub[i] for i in g] for g in groups]
            rscale = rigid_scale_for(cname)
            scales = [rigid_fit(co, moved.copy(), g, True)[1] for g in groups] if rscale else []
            fixed = float(np.median(scales)) if rscale == "piece" else None
            for g in groups:
                moved, _ = rigid_fit(co, moved, g, bool(rscale), fixed)
            if rscale:
                rigid_scales[obj.name] = [float(np.median(scales)), float(min(scales)), float(max(scales))]
                one = "" if fixed is None else f"; one scale x{fixed:.3f} for the piece"
                how += f"; scaled x{np.median(scales):.3f} [{min(scales):.3f}-{max(scales):.3f}]{one}"
                print(f"OUT {obj.name:20} rigid parts scaled evenly: x{np.median(scales):.3f} median, "
                      f"{min(scales):.3f}-{max(scales):.3f} over {len(scales)} groups{one}")
            if regs is not None:
                how += f"; regions {'+'.join(map(str, regs))} rigid"
            if deferred:
                tris, normals, under, under_src, under_named = deferred
                solids = groups                                # each group, so a clip and its button move together
                moved, lifted, left = lift_rigid(moved, tris, polys_of[obj.name], normals, under, solids)
                if lifted.any() or left:
                    print(f"OUT {obj.name:20} lifted off the pieces under it as solids: {(lifted > 0).sum()} parts, up "
                          f"to {lifted.max() * 1000:.2f} mm; crossing faces left {left}")
                fl = None
                if cname in body_clear:                         # the clothes; the boots stay as stage B left them
                    moved, fl = floor_rigid(co, moved, [np.concatenate(g) for g in solids], normals, under_src,
                                            tris)
                if fl:
                    kept = [f for f in fl if f[2]]
                    print(f"OUT {obj.name:20} gap floors: {len(kept)} parts moved out, up to "
                          f"{max([f[1] for f in kept], default=0) * 1000:.2f} mm; {len(fl) - len(kept)} left (they "
                          f"would cross)")
                if cname in body_clear:
                    pressed = press_under(co, moved, [np.concatenate(g) for g in solids], under_named, src_body_s, real)
                    for name, (pm, n_v, depth) in pressed.items():
                        done[name] = (done[name][0], pm, done[name][2])
                        o = bpy.data.objects[name]
                        inv = o.matrix_world.inverted()
                        for v, q in zip(o.data.vertices, pm):
                            v.co = inv @ Vector(q)
                        report[name]["moved_by"] += f"; pressed in under {obj.name}"
                        print(f"OUT {name:20} pressed in under {obj.name}: {n_v} vertices, up to {depth * 1000:.2f} mm")
        if cname in body_clear and not (obj.name in rigid and rigid[obj.name] is None):
            tris, polys = object_tris(obj), polys_of[obj.name]
            if obj.name in UNTANGLE:
                moved, rounds = untangle(co, moved, tris, edges)
                if rounds[0]:
                    how += "; untangled"
                    print(f"OUT {obj.name:20} untangled: new crossing pairs before each round {rounds}")
            ign = ({i for i, _ in tree_of(co, tris).overlap(tree_of(src_real[0], src_real[1]))},
                   {i for i, _ in poly_tree(co, polys).overlap(poly_tree(src_real[0], src_real[2]))})
            _, _, _, fnorm = real.nearest(moved)
            moved, lifted, left = lift_clear(moved, tris, polys, fnorm, [dst_real], ignore=ign)
            if lifted.any() or left:
                how += "; lifted off the body"
                print(f"OUT {obj.name:20} lifted off the body: {(lifted > 0).sum()} vertices, up to "
                      f"{lifted.max() * 1000:.2f} mm; crossing faces left {left} ({len(ign[0])} triangles crossed "
                      f"the source body too)")
            moved, fl = floor_cloth(co, moved, src_body_s, real)
            if fl and fl[3]:
                how += "; gap floor"
                print(f"OUT {obj.name:20} gap floor off the body {fl[0] * 1000:.2f} mm: smallest gap {fl[1] * 1000:.2f} "
                      f"-> {fl[2] * 1000:.2f} mm, {fl[3]} vertices pushed out up to {fl[4] * 1000:.2f} mm")
        if not (obj.name in rigid and rigid[obj.name] is None):
            moved, n_back = keep_sides(co, moved)
            if n_back:
                how += "; sides kept"
                print(f"OUT {obj.name:20} {n_back} vertices on or beside the centre line put back on their own side")
        done[obj.name] = (co, moved, object_tris(obj))
        before = src.signed(co)
        after = real.signed(moved)
        stretch = (np.linalg.norm(moved[edges[:, 0]] - moved[edges[:, 1]], axis=1)
                   / np.maximum(np.linalg.norm(co[edges[:, 0]] - co[edges[:, 1]], axis=1), 1e-9))
        near = np.abs(before) < 0.02
        change = np.abs(after - before)[near] * 1000
        rec = {
            "vertices": len(co),
            "moved_mm_median": float(np.median(np.linalg.norm(moved - co, axis=1)) * 1000),
            "moved_mm_max": float(np.linalg.norm(moved - co, axis=1).max() * 1000),
            "edge_stretch_median": float(np.median(stretch)),
            "edge_stretch_5_95": [float(np.percentile(stretch, 5)), float(np.percentile(stretch, 95))],
            "clearance_change_mm_median": float(np.median(change)) if near.any() else None,
            "clearance_change_mm_95": float(np.percentile(change, 95)) if near.any() else None,
            "inside_before": int((before < -0.0015).sum()),
            "inside_after": int((after < -0.0015).sum()),
            "rigid": obj.name in rigid and rigid[obj.name] is None,
            "rigid_regions": rigid.get(obj.name),
            "rigid_scale": rigid_scales.get(obj.name),
            "across_edge_length": widths,
            "moved_by": how,
            "own_faces_crossing": [self_crossings(co, done[obj.name][2]), self_crossings(moved, done[obj.name][2])],
        }
        report[obj.name] = rec
        inv = obj.matrix_world.inverted()
        for v, p in zip(me.vertices, moved):
            v.co = inv @ Vector(p)
        me.update()
        print(f"OUT {obj.name:20} {rec['vertices']:6} v  moved {rec['moved_mm_median']:5.1f} mm "
              f"(max {rec['moved_mm_max']:5.1f})  stretch {rec['edge_stretch_median']:.3f} "
              f"[{rec['edge_stretch_5_95'][0]:.2f}-{rec['edge_stretch_5_95'][1]:.2f}]  clearance change "
              f"{rec['clearance_change_mm_median'] or 0:.2f}/{rec['clearance_change_mm_95'] or 0:.2f} mm  "
              f"inside {rec['inside_before']} -> {rec['inside_after']}{'  rigid' if rec['rigid'] else ''}  ({how})")
        if rec["own_faces_crossing"][1] > rec["own_faces_crossing"][0]:
            print(f"OUT {obj.name:20} WARNING its own faces cross: {rec['own_faces_crossing'][0]} pairs before, "
                  f"{rec['own_faces_crossing'][1]} after")
        world = obj.matrix_world.copy()
        obj.parent = rig
        obj.matrix_parent_inverse = rig.matrix_world.inverted()
        obj.matrix_world = world
        for mod in obj.modifiers:
            if mod.type == "ARMATURE":
                mod.object = rig

    for cname in collections:                     # pieces of one item crossing each other, before and after
        names = [n for n in done if n in same_collection[cname]]
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                (ca, ma, ta), (cb, mb, tb) = done[a], done[b]
                n0 = len(tree_of(ca, ta).overlap(tree_of(cb, tb)))
                n1 = len(tree_of(ma, ta).overlap(tree_of(mb, tb)))
                if n1 > n0:
                    print(f"OUT WARNING {a} x {b}: faces crossing {n0} before, {n1} after")
                report.setdefault("_crossings", {})[f"{a} x {b}"] = [n0, n1]

    for name in filter(None, opts.get("drop", "").split(",")):
        coll = bpy.data.collections.get(name)
        if coll:
            for o in list(coll.objects):
                bpy.data.objects.remove(o)
            bpy.data.collections.remove(coll)
    for o in [old_rig] + [o for o in bpy.data.objects if o.type == "MESH" and o.parent is None and
                          o.name.startswith(old_body.name)] + [old_body] + \
            [o for o in bpy.data.objects if o.name.startswith(old_body.name + "_LOD")]:
        if o.name in bpy.data.objects:
            bpy.data.objects.remove(o)
    bpy.data.orphans_purge(do_recursive=True)

    out = path_opt("out")
    if out.exists():
        backup = out.with_name(f"{out.stem}-{time.strftime('%Y%m%d-%H%M%S')}{out.suffix}")
        shutil.copy2(out, backup)
        print("OUT backed up", backup.name)
    bpy.ops.wm.save_as_mainfile(filepath=str(out))
    print("OUT saved", out.relative_to(ROOT) if out.is_relative_to(ROOT) else out, f"in {time.time() - t0:.0f} s")
    if "report" in opts:
        path_opt("report").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":       # Blender's --python runs it as __main__; tools/keep_layer_clear.py imports it
    main()
