"""Pop Princess Outfit: the skirt's shared pieces, for the block-out (tools/pop_princess_skirt_blockout.py), the rough
test (tools/create_pop_princess_test.py) and the real skirt. Runs inside Blender (mathutils).

- The body from its reference glTF, in the game's vertex order, with dense weights (BV, BW, NAMES), and skin(): linear
  blend skinning in glTF space for the game's loops (tools/anim_poses.py's world_deltas).
- The approved pack's outline (projects/pop-princess/reference/pack/skirt-outline.json, tools/refpack_outline.py), its
  left/right side views averaged, held at the width above z 0.88 below it (the pictures' hem curls under and their
  last rows read the legs), smoothed along z.
- section(z, a): the skirt's point at height z and angle a (0 her left, pi/2 the front): a superellipse through the
  outline's half-width, front and back, eased 6 mm off the body where the body is wider.
- held_edge(angles): per column, the height down from which the shape stays outside the body's own cloth colliders in
  the bind pose (.claude/skills/bg3-outfit-blender/references/cloth.md §3).
- weights(P, edge, legs): the Sock Hop skirt's rule: the skin's weights over the held part, the thighs' share given to
  the pelvis; below, the pelvis with `legs` of the thighs at the hem.

Coordinates are Blender's (x her left, y front, z up, metres) unless a name says glTF.
"""
import json
import os
import math
import sys
from pathlib import Path

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import anim_poses as ap  # noqa: E402
import cloth_colliders as cc  # noqa: E402
from cloth_cover import BODY_BANK, BODY_SET, accessor, margin  # noqa: E402

TOPZ = 1.155        # waistband top: 1.143-1.155 front, 1.156-1.164 back [measured, objects.md]
HEM = 0.850         # level hem (the user picked back A, level); front 0.845, sides 0.865 painted [measured]
EASE = 0.006        # off the skin where the body is wider than the outline [mine]
EXP = 2.3           # superellipse exponent of the cross-section [mine]
SIGMA = 0.020       # outline smoothing along z (the tiers' steps are detail, not shape) [mine]
FLARE = 0.88        # below this the outline keeps the width of the rows just above it [mine]
G = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)   # glTF -> Blender; Blender -> glTF is P @ G


def ss(e0, e1, x):
    t = np.clip((np.asarray(x, float) - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


# --- the body ----------------------------------------------------------------------------------------------------------
BODY = os.environ.get("PP_BODY", "HUM_F")   # another body (HUM_FS) for a refit's weights: set before importing
_gl = ROOT / f"reference/game/bodies/{BODY}/{BODY}_NKD_Body_A.gltf"
_g = json.loads(_gl.read_text(encoding="utf-8"))
_raw = (_gl.parent / _g["buffers"][0]["uri"]).read_bytes()
_mesh = next(m for m in _g["meshes"] if m["name"] == f"{BODY}_NKD_Body_A_Mesh")
_prim = _mesh["primitives"][0]
BPg = accessor(_g, _raw, _prim["attributes"]["POSITION"]).astype(float)
_BJ = accessor(_g, _raw, _prim["attributes"]["JOINTS_0"]).astype(int)
_BWt = accessor(_g, _raw, _prim["attributes"]["WEIGHTS_0"]).astype(float)
_BWt /= _BWt.sum(1, keepdims=True)
BF = accessor(_g, _raw, _prim["indices"]).astype(int).reshape(-1, 3)
_node = next(n for n in _g["nodes"] if n.get("mesh") == _g["meshes"].index(_mesh))
NAMES = [_g["nodes"][j]["name"] for j in _g["skins"][_node.get("skin", 0)]["joints"]]
NI = {n: i for i, n in enumerate(NAMES)}
BV = BPg @ G.T
BW = np.zeros((len(BV), len(NAMES)))
for _k in range(4):
    np.add.at(BW, (np.arange(len(BV)), _BJ[:, _k]), _BWt[:, _k])
arm = BW[:, [i for i, n in enumerate(NAMES) if any(k in n for k in ("Shoulder", "Elbow", "Wrist", "Finger", "Scapula"))]].sum(1) > 0.5
hand = BW[:, [i for i, n in enumerate(NAMES) if "Wrist" in n or "Finger" in n]].sum(1) > 0.5
skel = ap.Skeleton(BODY)
BT = BVHTree.FromPolygons([tuple(v) for v in BV], [tuple(f) for f in BF if not arm[f].any()])


def skin(Pg, W, deltas):
    """Dense linear blend skinning in glTF space; W is (n, bones) on NAMES."""
    M = np.array([deltas[n] for n in NAMES])
    v = np.c_[Pg, np.ones(len(Pg))]
    out = np.zeros((len(Pg), 3))
    for b in np.flatnonzero(W.any(0)):
        out += W[:, b:b + 1] * (v @ M[b].T)[:, :3]
    return out


# --- the outline -------------------------------------------------------------------------------------------------------
_rows = json.loads((ROOT / "projects/pop-princess/reference/pack/skirt-outline.json").read_text(encoding="utf-8"))["rows"]
Z = np.array([r["z"] for r in _rows])
half = np.array([(sum(r["front_half"]) + sum(r["back_half"])) / 4 for r in _rows]) / 1000
_yfL, _yfR = np.array([r["y_front"] for r in _rows]).T / 1000
_ybL, _ybR = np.array([r["y_back"] for r in _rows]).T / 1000
# the right view sits about 23 mm behind the left (fronts 2.3 cm apart, backs 2.4, from z 1.11 down); above that the left
# view's run missed, so the right one is moved half that forward there
_ok = (_yfL > 0.05) & (Z < 1.115)
SHIFT = np.median((_yfL - _yfR)[_ok] + (_ybL - _ybR)[_ok]) / 4
yf = np.where(_yfL > 0.05, (_yfL + _yfR) / 2, _yfR + SHIFT)
yb = np.where(_yfL > 0.05, (_ybL + _ybR) / 2, _ybR + SHIFT)
_band = (Z >= FLARE) & (Z <= FLARE + 0.02)
_low = Z < FLARE
half[_low], yf[_low], yb[_low] = half[_band].max(), yf[_band].max(), yb[_band].min()
_sel = (Z <= TOPZ + 0.01) & (Z >= HEM - 0.02)
Z, half, yf, yb = Z[_sel], half[_sel], yf[_sel], yb[_sel]
_w = np.exp(-((Z[:, None] - Z[None, :]) / SIGMA) ** 2 / 2)
half, yf, yb = ((_w @ a) / _w.sum(1) for a in (half, yf, yb))


def centre_y(z):
    return (np.interp(z, Z[::-1], yf[::-1]) + np.interp(z, Z[::-1], yb[::-1])) / 2


def section(z, a, narrow=0.0):
    """The point at angle a (0 her left, pi/2 the front) at height z, eased off the body. `narrow` (m) comes off the
    half-width at hand height (z 0.86-0.98), at the sides only."""
    h = np.interp(z, Z[::-1], half[::-1]) - narrow * ss(0.84, 0.88, z) * ss(1.00, 0.96, z) * abs(math.cos(a)) ** 4
    f, b = np.interp(z, Z[::-1], yf[::-1]), np.interp(z, Z[::-1], yb[::-1])
    yc, d = (f + b) / 2, (f - b) / 2
    c, s = math.cos(a), math.sin(a)
    p = np.array([h * math.copysign(abs(c) ** (2 / EXP), c), yc + d * math.copysign(abs(s) ** (2 / EXP), s), z])
    o = np.array([0, yc, z])
    u = (p - o) / np.linalg.norm(p - o)
    hit = BT.ray_cast(Vector(o + u * 0.6), Vector(-u), 0.6)       # the outermost skin along this direction
    if hit[0] is not None:
        r = (np.array(hit[0]) - o) @ u + EASE
        if r > np.linalg.norm(p - o):
            p = o + u * r
    return p


def held_edge(angles, narrow=0.0):
    """Per column, the lowest height from which the shape is outside the body's cloth colliders all the way down."""
    spheres = cc.read_bank(BODY_BANK)[BODY_SET]["spheres"]
    at = {q["name"]: ((skel.bind[q["bone"]] @ np.array([*q["position"], 1]))[:3], q["radius"]) for q in spheres}
    segs = [(at[x["name"]], at[(y or x)["name"]]) for x, y in cc.capsules(spheres)]
    zz = np.arange(HEM, TOPZ - 0.02, 0.005)
    grid = np.array([section(z, a, narrow) for z in zz for a in angles])
    inside = margin(grid @ G, segs).reshape(len(zz), len(angles))
    clear = np.cumprod(inside < 0, axis=0).astype(bool)             # from the hem up
    return np.where(clear, zz[:, None], HEM).max(0)


def weights(P, edge, legs=0.30):
    """Dense weights (n, bones) for skirt points P with the held edge per point."""
    sel = (~arm) & (BV[:, 2] > 0.60) & (BV[:, 2] < 1.45)
    Q, QW = BV[sel], BW[sel]
    N = np.zeros((len(P), len(NAMES)))
    for i, p in enumerate(P):
        d = np.linalg.norm(Q - p, axis=1)
        w = np.exp(-((d - d.min()) / 0.02) ** 2 / 2)
        N[i] = w @ QW / w.sum()
    thigh = np.array([n.startswith(("Hip_", "Knee_", "Ankle_", "Toes")) for n in NAMES])
    N[:, NI["Root_M"]] += N[:, thigh].sum(1)
    N[:, thigh] = 0
    top = ss(edge - 0.10, edge - 0.02, P[:, 2])[:, None]
    f = (legs * ss(TOPZ - 0.12, HEM, P[:, 2]))[:, None]           # 0 at 12 cm under the waistband, `legs` at the hem [mine]
    left = ss(-0.20, 0.20, P[:, 0])[:, None]
    base = np.zeros((len(P), len(NAMES)))
    base[:, NI["Root_M"]] = 1
    legw = np.zeros((len(P), len(NAMES)))
    legw[:, NI["Hip_L"]], legw[:, NI["Hip_R"]] = left[:, 0], 1 - left[:, 0]
    W = top * N + (1 - top) * ((1 - f) * base + f * legw)
    return W / W.sum(1, keepdims=True)


# --- the drape ---------------------------------------------------------------------------------------------------------
# The user, 2026-12-02, on rough test A (the bell): "too puffed out from the body ... a noticeable gap in the waistband
# area with the skin ... should fall naturally from the waistline down onto the upper legs but the skirt itself is of a
# thicker material". So: a waistband on the skin, and below it cloth that hangs from the waistband's lower edge onto what
# lies under it, plus a little fullness for the thick gathered cloth.
AXIS_Y = 0.010      # the drape's vertical axis (y, m): inside every cut from the waistband to the hem [mine]


def _hull(pts):
    """2D convex hull (monotone chain), counter-clockwise."""
    p = np.unique(np.round(pts, 6), axis=0)
    p = p[np.lexsort((p[:, 1], p[:, 0]))]
    if len(p) < 3:
        return p

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    def half_hull(seq):
        out = []
        for q in seq:
            while len(out) >= 2 and cross(out[-2], out[-1], q) <= 0:
                out.pop()
            out.append(q)
        return out
    lo, hi = half_hull(p), half_hull(p[::-1])
    return np.array(lo[:-1] + hi[:-1])


def _polar(hull, c, angles):
    """Distance from c to a convex counter-clockwise polygon along each angle (c inside it)."""
    a, b = hull, np.roll(hull, -1, axis=0)
    n = np.c_[b[:, 1] - a[:, 1], a[:, 0] - b[:, 0]]
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    d = ((a - c) * n).sum(1)
    u = np.c_[np.cos(angles), np.sin(angles)]
    nu = u @ n.T
    with np.errstate(divide="ignore", invalid="ignore"):
        t = np.where(nu > 1e-9, d[None] / nu, np.inf)
    return t.min(1)


def slice_skin(z):
    """The body's cut at height z (arms left out), as 2D points."""
    tri = BF[~arm[BF].any(1)]
    out = []
    for i, j in ((0, 1), (1, 2), (2, 0)):
        a, b = BV[tri[:, i]], BV[tri[:, j]]
        da, db = a[:, 2] - z, b[:, 2] - z
        m = da * db < 0
        t = da[m] / (da[m] - db[m])
        out.append(a[m, :2] + t[:, None] * (b[m, :2] - a[m, :2]))
    return np.concatenate(out)


_SEGS = []


def collider_segs():
    """The body's own cloth colliders as capsules (centre, radius) pairs in glTF space, bind pose."""
    if not _SEGS:
        spheres = cc.read_bank(BODY_BANK)[BODY_SET]["spheres"]
        at = {q["name"]: ((skel.bind[q["bone"]] @ np.array([*q["position"], 1]))[:3], q["radius"]) for q in spheres}
        _SEGS.extend((at[x["name"]], at[(y or x)["name"]]) for x, y in cc.capsules(spheres))
    return _SEGS


def slice_colliders(z, step=0.003):
    """The body's cloth colliders cut at height z (bind pose), as 2D grid points inside them."""
    g = np.arange(-0.36, 0.36 + 1e-9, step)
    X, Y = np.meshgrid(g, g)
    P = np.c_[X.ravel(), Y.ravel(), np.full(X.size, z)]
    return P[margin(P @ G, collider_segs()) >= 0][:, :2]


def drape_table(angles, flare=0.0, flare_from=None, wb=1.12, wb_ease=0.002, skin_ease=0.003, colliders=True,
                coll_ease=0.006, guard=0.03, dz=0.005):
    """Radii (rows: z from TOPZ down to HEM every dz; columns: angles) of a skirt hanging from a waistband on the skin,
    about a vertical axis at AXIS_Y.
    - Above `wb` (the waistband, 3.5 cm deep): the skin's convex cut plus `wb_ease` [mine].
    - Below, in each column's vertical plane, the cloth is taut from the waistband's lower edge over what lies under it
      and falls plumb below its widest point. What lies under it: the skin's convex cut plus `skin_ease`, and, from where
      the free cloth may start down, the body's cloth colliders plus `coll_ease`: the game rests simulated cloth on them
      (references/cloth.md §1).
    - Where the free cloth may start, per column: the highest point below `wb` from which the colliders stand no more
      than `guard` outside the skin's curtain all the way to the hem. Above it the cloth follows the body and is held,
      so the 16 cm ball off the small of the back doesn't push it into a bustle (cloth.md §3) [guard mine].
    - `colliders=False` leaves the colliders out: the shape as worn, to measure against them afterwards.
    - `flare` (m) is added at the hem, growing linearly from `flare_from` (default the waistband) down: an A-line, the
      pleats or gathers of a thick cloth standing off what they fall over [mine]."""
    zs = np.round(np.arange(TOPZ, HEM - 1e-6, -dz), 4)
    c = np.array([0.0, AXIS_Y])
    skin, coll = np.zeros((len(zs), len(angles))), np.zeros((len(zs), len(angles)))
    for i, z in enumerate(zs):
        skin[i] = _polar(_hull(slice_skin(z)), c, angles)
        cp = slice_colliders(z) if colliders else np.zeros((0, 2))
        coll[i] = _polar(_hull(cp), c, angles) if len(cp) >= 3 else 0.0
    curtain = np.maximum.accumulate(skin, axis=0)
    ok = (coll - curtain) <= guard
    below_ok = np.cumprod(ok[::-1], axis=0)[::-1].astype(bool)
    n = len(angles)
    free_from = np.array([zs[(zs <= wb) & below_ok[:, k]].max() if ((zs <= wb) & below_ok[:, k]).any() else HEM
                          for k in range(n)])
    kk = max(1, round(n / 28))                                     # round the body: never upwards, then smoothed
    low = np.min([np.roll(free_from, i) for i in range(-kk, kk + 1)], axis=0)
    for _ in range(3 * kk):
        low = (np.roll(low, 1) + 2 * low + np.roll(low, -1)) / 4
    free_from = np.minimum(low, free_from)
    obs = skin + skin_ease
    obs = np.where(zs[:, None] <= free_from[None], np.maximum(obs, coll + coll_ease), obs)
    R = np.zeros_like(skin)
    top = zs >= wb - 1e-9
    R[top] = skin[top] + wb_ease
    ia = np.flatnonzero(top)[-1]                                   # the waistband's lower edge: the cloth hangs from here
    for k in range(n):
        za, ra = zs[ia], R[ia, k]
        for i in range(ia + 1, len(zs)):
            plumb = obs[ia + 1:i + 1, k].max()
            zb, rb = zs[i + 1:], obs[i + 1:, k]
            taut = (ra + (rb - ra) * (za - zs[i]) / (za - zb)).max() if len(zb) else 0.0
            R[i, k] = max(plumb, taut, ra)
    f0 = wb if flare_from is None else flare_from
    R += flare * np.clip((f0 - zs) / (f0 - HEM), 0, 1)[:, None]
    return zs, R, dict(skin=skin, coll=coll, free_from=free_from)


def drape_point(table, z, a):
    """The drape's point at height z and angle a, from (zs, R, angles)."""
    zs, R, angles = table
    k = int(np.argmin(np.abs((angles - a + np.pi) % (2 * np.pi) - np.pi)))
    r = np.interp(z, zs[::-1], R[::-1, k])
    return np.array([r * math.cos(a), AXIS_Y + r * math.sin(a), z])


def held_edge_of(points_fn, angles):
    """Per column, the lowest height from which points_fn(z, a) stays outside the body's cloth colliders to the hem."""
    zz = np.arange(HEM, TOPZ - 0.02, 0.005)
    grid = np.array([points_fn(z, a) for z in zz for a in angles])
    inside = margin(grid @ G, collider_segs()).reshape(len(zz), len(angles))
    clear = np.cumprod(inside < 0, axis=0).astype(bool)
    return np.where(clear, zz[:, None], HEM).max(0)


# --- the fit picture (the user, 2026-12-02: "This might be a better representation of what I'm going for";
# projects/pop-princess/reference/source/skirt-fit.png) --------------------------------------------------------------
# Read from it [rough; perspective from below]: the waistband low on the hips and snug, no gap; the skirt follows the hips
# to their widest, then opens a little (an A-line of thick pressed cloth); at the hem the sides stand 2-3 cm off the
# thigh. The drape already stands 1 cm off the side at the hem (it falls plumb from the hip's widest, z 0.94), so:
FIT_FLARE = 0.020       # m added at the hem [mine, from the reading above]
FIT_FLARE_FROM = 1.00   # the flare grows from here down: the hip's lower half [mine]


def _round_smooth(R, passes=2):
    """Smooth each row round the body ([1, 2, 1] / 4), never more than 1 mm inward: the body's flat faces stay out of
    the cloth's own curve."""
    S = R.copy()
    for _ in range(passes):
        S = (np.roll(S, 1, axis=1) + 2 * S + np.roll(S, -1, axis=1)) / 4
    return np.maximum(S, R - 0.001)


def fit_tables(angles, flare=None):
    """Two shapes as radius tables (rows zs, columns angles) about the axis at AXIS_Y:
    - "close": as the fit picture shows it worn (the drape on the skin plus the A-line flare), for a skinned skirt;
    - "on colliders": the same, pushed out where the body's cloth colliders stand further out (plus 6 mm), from where
      the free cloth may start down: the shape a simulated hem settles to (references/cloth.md §1)."""
    flare = FIT_FLARE if flare is None else flare
    zs, close, info = drape_table(angles, colliders=False, flare=flare, flare_from=FIT_FLARE_FROM)
    _, coll, cinfo = drape_table(angles, colliders=True)
    close = _round_smooth(close)
    on = _round_smooth(np.maximum(close, coll))
    return zs, {"close": close, "on colliders": on}, dict(skin=info["skin"], coll=cinfo["coll"],
                                                          free_from=cinfo["free_from"])


def table_xyz(zs, R, angles, z, k):
    """The point of column k at height z on a radius table."""
    r = np.interp(z, zs[::-1], R[::-1, k])
    return np.array([r * math.cos(angles[k]), AXIS_Y + r * math.sin(angles[k]), z])


def swap_side(name):
    """Hip_L <-> Hip_R and the like."""
    for a, b in (("_L_", "_R_"), ("_R_", "_L_")):
        if a in name:
            return name.replace(a, b)
    if name.endswith("_L"):
        return name[:-2] + "_R"
    if name.endswith("_R"):
        return name[:-2] + "_L"
    return name


SWAP = None


def weights_skinned(P, sigma=0.035, mid_x=0.05):
    """A short skirt skinned whole, as the Dragon Officer tunic's skirt (passed in game, tools/skin_dragon_officer_tunic.py;
    references/skinning.md, "Short skinned skirts"): the skin's weights near each point, smoothed over `sigma`, the
    middle shared between both legs within `mid_x` of the centre line (half and half on it)."""
    global SWAP
    if SWAP is None:
        SWAP = np.array([NI.get(swap_side(n), i) for i, n in enumerate(NAMES)])
    sel = (~arm) & (BV[:, 2] > 0.60) & (BV[:, 2] < 1.45)
    Q, QW = BV[sel], BW[sel]
    N = np.zeros((len(P), len(NAMES)))
    for i, p in enumerate(P):
        d = np.linalg.norm(Q - p, axis=1)
        w = np.exp(-((d - d.min()) / sigma) ** 2 / 2)
        N[i] = w @ QW / w.sum()
    m = np.clip((mid_x - np.abs(P[:, 0])) / (mid_x - 0.02), 0, 1)
    m = (0.5 * m * m * (3 - 2 * m))[:, None]
    N = (1 - m) * N + m * N[:, SWAP]
    return N / N.sum(1, keepdims=True)


def smooth_edge(edge):
    """A held edge smoothed round the body, never upwards (the Sock Hop skirt's full_skirt rule)."""
    k = max(1, round(len(edge) / 28))
    low = np.min([np.roll(edge, i) for i in range(-k, k + 1)], axis=0)
    for _ in range(3 * k):
        low = (np.roll(low, 1) + 2 * low + np.roll(low, -1)) / 4
    return np.minimum(low, edge)


def skirt_grid(zs, R, angles, edge=None, up=6, below=12, dz=0.010):
    """A skirt mesh on a radius table: points (rows x columns), quads facing out, and which points are free.
    With `edge` (per column): `up` rows from the waistband to the held edge, a ring 10 mm under it, then `below` free rows
    from 20 mm under it to the hem (the Sock Hop rough test's B1 layout); without: rows every `dz`, all held."""
    n = len(angles)
    if edge is None:
        rz = np.linspace(TOPZ, HEM, int(round((TOPZ - HEM) / dz)) + 1)
        grid, up = np.repeat(rz[:, None], n, axis=1), len(rz)
    else:
        grid = np.array([np.r_[np.linspace(TOPZ, e, up + 1), e - .010, np.linspace(e - .020, HEM, below + 1)]
                         for e in edge]).T
    rows = len(grid)
    P = np.array([table_xyz(zs, R, angles, grid[i, k], k) for i in range(rows) for k in range(n)])
    F = [(i * n + c, i * n + (c + 1) % n, (i + 1) * n + (c + 1) % n, (i + 1) * n + c)
         for i in range(rows - 1) for c in range(n)]
    a, b, c = P[F[0][0]], P[F[0][1]], P[F[0][2]]
    if np.cross(b - a, c - a) @ np.r_[a[:2] - [0, AXIS_Y], 0] < 0:
        F = [f[::-1] for f in F]
    free = (np.arange(len(P)) // n >= up + 2) if edge is not None else np.zeros(len(P), bool)
    return P, F, free, grid


LEG_BONES = None


def weights_pleats(P, n_cols, steps, z_from=1.00, z_full=0.93, sigma=0.015, mid_x=0.02, top_sigma=0.035, top_mid=0.05):
    """Pleats that follow the legs (the user, 2026-12-02, test 1.0.0.2: B's shape and hold "perfect", but "when the
    character runs their legs are clipping through"). Above `z_from` the held skirt's weights (weights_skinned, which the
    user passed for the hold); from there down to `z_full` they turn into the leg's own: the skin's weights near the
    point (smoothed `sigma`) with everything but the leg bones taken out, the same across each pleat's face, so a face
    turns with its thigh and the fold walls between faces stretch and open. The middle is shared between the legs within
    `mid_x` of the centre line. Points are rows of `n_cols` columns, a pleat every steps + 1 columns (pleated_grid)
    [heights, sigma and mid_x mine]. `top_sigma`, `top_mid`: the held part's smoothing and shared middle (1.0.0.3: 35 mm
    and 5 cm, the user saw the skin through at the waist and the cleft; close cloth wants the body's weights nearly
    unsmoothed, references/skinning.md)."""
    global LEG_BONES, SWAP
    if LEG_BONES is None:
        LEG_BONES = np.array([n.startswith(("Hip", "Knee", "Ankle", "Toes", "Thigh")) for n in NAMES])
    top = weights_skinned(P, sigma=top_sigma, mid_x=top_mid)
    sel = (~arm) & (BV[:, 2] > 0.60) & (BV[:, 2] < 1.30)
    Q, QW = BV[sel], BW[sel]
    N = np.zeros((len(P), len(NAMES)))
    for i, p in enumerate(P):
        d = np.linalg.norm(Q - p, axis=1)
        w = np.exp(-((d - d.min()) / sigma) ** 2 / 2)
        N[i] = w @ QW / w.sum()
    leg = N * LEG_BONES
    s = leg.sum(1, keepdims=True)
    leg = np.where(s > 1e-6, leg / np.maximum(s, 1e-9), N)
    per = steps + 1
    rows = len(P) // n_cols
    L = leg.reshape(rows, n_cols // per, per, -1).mean(2, keepdims=True)
    leg = np.broadcast_to(L, (rows, n_cols // per, per, L.shape[-1])).reshape(len(P), -1)
    m = np.clip((mid_x - np.abs(P[:, 0])) / max(mid_x - 0.005, 1e-6), 0, 1)
    m = (0.5 * m * m * (3 - 2 * m))[:, None]
    leg = (1 - m) * leg + m * leg[:, SWAP]
    g = ss(z_from, z_full, P[:, 2])[:, None]
    W = (1 - g) * top + g * leg
    return W / W.sum(1, keepdims=True)


# --- knife pleats (the user, 2026-12-02: "a very short skirt with has pleats") ------------------------------------------
def pleat_columns(n_pleats, steps=3, start=0.0):
    """Angles for a ring of knife pleats and the columns on them. Each pleat's face rises from its root to its crease
    over `steps` segments, then a wall drops back to the next pleat's root at the same angle, so every face is turned
    the same way. Returns (angles, cols): the distinct angles, and per column (angle index, t), t the rise 0..1."""
    p = 2 * np.pi / n_pleats
    angles = start + p * np.arange(n_pleats * steps) / steps
    cols = []
    for j in range(n_pleats):
        cols += [(j * steps + s, s / steps) for s in range(steps)]
        cols.append((((j + 1) * steps) % (n_pleats * steps), 1.0))
    return angles, cols


def pleated_grid(zs, R, angles, cols, depth, edge=None, up=6, below=12, dz=0.010):
    """A pleated skirt on a radius table (columns = `angles`): column k sits at angles[cols[k][0]], `depth(z)` times its
    rise t outside the table's radius there (the roots on the table, the creases outside). Rows as skirt_grid's; `edge`
    per column. Returns points, quads facing out, free points, the grid of heights and the rise per point."""
    n = len(cols)
    if edge is None:
        rz = np.linspace(TOPZ, HEM, int(round((TOPZ - HEM) / dz)) + 1)
        grid, up = np.repeat(rz[:, None], n, axis=1), len(rz)
    else:
        grid = np.array([np.r_[np.linspace(TOPZ, e, up + 1), e - .010, np.linspace(e - .020, HEM, below + 1)]
                         for e in edge]).T
    rows = len(grid)
    P = np.zeros((rows * n, 3))
    rise = np.zeros(rows * n)
    for i in range(rows):
        for k, (ai, t) in enumerate(cols):
            z = grid[i, k]
            r = np.interp(z, zs[::-1], R[::-1, ai]) + depth(z) * t
            a = angles[ai]
            P[i * n + k] = r * math.cos(a), AXIS_Y + r * math.sin(a), z
            rise[i * n + k] = t
    F = [(i * n + c, i * n + (c + 1) % n, (i + 1) * n + (c + 1) % n, (i + 1) * n + c)
         for i in range(rows - 1) for c in range(n)]
    a, b, c = P[F[0][0]], P[F[0][1]], P[F[0][2]]
    if np.cross(b - a, c - a) @ np.r_[a[:2] - [0, AXIS_Y], 0] < 0:
        F = [f[::-1] for f in F]
    free = (np.arange(len(P)) // n >= up + 2) if edge is not None else np.zeros(len(P), bool)
    return P, F, free, grid, rise



# --- thickness (the user, 2026-12-02: "can the skirt material be made thicker? ... making it paper thin?") -------------
def thicken(P, F, cols, rise, depth, t=0.003):
    """A pleated ring skirt with a real thickness: the outside as built, a lining `t` inside the pleats' roots (a smooth
    tube, one column per angle, faces turned inward), and bands closing the top edge and the hem. The outside never
    dips below its roots, so the lining can't come through it (a lining offset along the pleated surface's normals
    crossed it at every wall: 189 face pairs at 3 mm). Drawn one-sided, a fold shows this lining where a single sheet on
    a two-sided shader shows its own back (Hello Owlie's shards, handbook 2026-11-30). P is rows of len(cols) columns,
    top row first (pleated_grid, with its `rise` and the `depth(z)` it was built with), F its quads facing out. Returns
    points, faces (quads; triangles at the walls' ends), per point its source point on the outside (copy weights,
    flags through it) and 0 outside / 1 lining [t mine]."""
    P = np.asarray(P, float)
    n = len(cols)
    N, rows = len(P), len(P) // n
    lin_cols = [k for k, (ai, r) in enumerate(cols) if r < 1.0]          # one per angle: every column but the creases
    m = len(lin_cols)
    of_angle = {cols[k][0]: j for j, k in enumerate(lin_cols)}
    L, src = [], []
    for i in range(rows):
        for k in lin_cols:
            p = P[i * n + k]
            u = p[:2] - np.array([0.0, AXIS_Y])
            r = np.linalg.norm(u)
            r0 = r - depth(p[2]) * rise[i * n + k] - t
            z = p[2] - t if i == 0 else (p[2] + t if i == rows - 1 else p[2])   # the edges bevelled, not flat
            L.append(np.r_[np.array([0.0, AXIS_Y]) + u / r * r0, z])
            src.append(i * n + k)
    P2 = np.r_[P, np.array(L)]
    lv = lambda i, j: N + i * m + (j % m)                                # noqa: E731
    F2 = [tuple(f) for f in F]
    q0 = (lv(0, 0), lv(0, 1), lv(1, 1), lv(1, 0))
    a, b, c = P2[list(q0[:3])]
    inward = np.cross(b - a, c - a) @ np.r_[a[:2] - [0, AXIS_Y], 0] < 0
    for i in range(rows - 1):
        for j in range(m):
            q = (lv(i, j), lv(i, j + 1), lv(i + 1, j + 1), lv(i + 1, j))
            F2.append(q if inward else q[::-1])                          # the lining faces in
    def add(f, up):
        pts = P2[list(f)]
        nrm = np.cross(pts[1] - pts[0], pts[2] - pts[0]) if len(f) == 3 else np.cross(pts[2] - pts[0], pts[3] - pts[1])
        F2.append(tuple(f) if (nrm[2] > 0) == up else tuple(f[::-1]))

    crease = [r >= 1.0 for ai, r in cols]
    for row, up in ((0, True), (rows - 1, False)):
        o = lambda k: row * n + k % n                                    # noqa: E731
        lng = lambda k: lv(row, of_angle[cols[k % n][0]])               # noqa: E731
        for k in range(n):
            if crease[k]:
                continue                                                 # closed with the face before it
            if crease[(k + 1) % n]:                                      # the fold under a crease: its own face, then
                add((o(k), o(k + 1), o(k + 2)), up)                      # the band straight to the next root
                add((o(k), o(k + 2), lng(k + 2), lng(k)), up)
            else:
                add((o(k), o(k + 1), lng(k + 1), lng(k)), up)
    src = np.r_[np.arange(N), np.array(src)]
    side = np.r_[np.zeros(N, int), np.ones(len(L), int)]
    return P2, F2, src, side
