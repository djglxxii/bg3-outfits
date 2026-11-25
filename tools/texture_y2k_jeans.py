"""Y2K, stage 6: BM, NM, PM and MSK for the jeans-and-sneakers item, 4096, on the stage-5 UVs (tools/uv_y2k_jeans.py).
Plan: projects/y2k/review/stage1-plan.md sections 5.4 and 17.

Run headless on the workbench; it never saves the .blend:
  tools\\bin\\blender.cmd --background reference\\game\\workbench\\y2k.blend --python-exit-code 1
      --python tools\\texture_y2k_jeans.py -- [--rebake] [--reshadow] [--bake-only] [--preview-only] [--wear=<x>] [--out=<dir>]

The garment-independent steps are texlib's (references/texturing.md). What is here is this item's lines, part
coordinates and recipes.
1. Bake, cached in reference/game/workbench/build-y2k-tex/bake.npz (redone when the workbench is newer, or with
   --rebake): per texel the rest position, normal, piece, UV group and region; how far it stands out of (or lies in)
   its surroundings, at two scales, for the wear on folds; part coordinates (cargo panel and gusset, flap, belt loops,
   laces); signed distances and arc lengths to the seams. Cycles AO is cached apart (shadow.npz, --reshadow).
2. Compose height (mm), tone, roughness, metal and dye channel; height becomes a tangent-space normal.
3. Write projects/y2k-jeans/art/textures/{BM,NM,PM,MSK}.png, art/material.json and
   projects/y2k/review/stage6-jeans-texture-report.json; previews go to the cache folder. --out=<dir> writes everything
   there instead (candidates).

Left halves only: the right leg and shoe share their UVs. The body faces +y, +x is its left.
Dye channels (plan 5.4): Cloth_Primary the denim, Cloth_Tertiary its stitching, Leather_Tertiary the patch, Metal_Primary
the button and rivets, Leather_Primary the sneakers' white leather, Leather_Secondary their suede, Cloth_Secondary soles,
laces, mesh, tongue and collar. Every size, tone and amplitude is mine unless marked; they were set by eye to the sheet
(projects/y2k-jeans/art/source/reference/y2k-turnaround.png) and to Derethee's worn denim (Sugewa's measures,
docs/third-party-mod-study.md "Worn denim").
"""
import json
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import texlib as tl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPTS = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in ARGS if a.startswith("--"))
PROJECT = ROOT / "projects/y2k-jeans"
REVIEW = ROOT / "projects/y2k/review"
REPORT = REVIEW / "stage6-jeans-texture-report.json"
CACHE = ROOT / "reference/game/workbench/build-y2k-tex"
CC0 = ROOT / "reference/cc0"
WORKBENCH = Path(bpy.data.filepath)
BADGE_ART, BADGE_PX = ROOT / "shared/badge/badge-natural20.png", 40      # tools/draw_badge.py: pixels per mm
OUT = Path(OPTS["out"]).resolve() if "out" in OPTS else None

SIZE, AO_SIZE, AO_DISTANCE, AO_SAMPLES = 4096, 2048, 0.06, 128
COLLECTIONS = ("Y2K_JeansItem", "Y2K_Sneakers")
PIECES = ["Y2K_Jeans", "Y2K_Waistband", "Y2K_WaistTab", "Y2K_Fly", "Y2K_BackPockets", "Y2K_CargoPockets", "Y2K_CargoFlaps", "Y2K_FrontLoops",
          "Y2K_SideLoops", "Y2K_BackLoop", "Y2K_Patch", "Y2K_Button", "Y2K_Rivets", "Y2K_SneakerUpper", "Y2K_SneakerSole", "Y2K_SneakerLaces"]
PI = {n[4:]: i for i, n in enumerate(PIECES)}
UNIQUE = {"Y2K_WaistTab", "Y2K_Fly", "Y2K_BackLoop", "Y2K_Patch", "Y2K_Button"}           # uv_y2k_jeans.UNIQUE
ONE_SIDED = ("WaistTab", "Fly", "Patch", "Button")
GROUPS = ["denim", "bag", "hem_inside", "band_inside", "flap_inside", "patch", "metal", "suede", "white", "mesh", "tongue",
          "collar", "step", "under", "covered", "midsole", "outsole_side", "outsole", "footbed", "inside", "laces", "badge"]
G = {g: i for i, g in enumerate(GROUPS)}
R = dict(denim=10, bag=11, step=12, hem_inside=13, band=20, rim=21, band_inside=22, fly=23, tab=24, pocket=25, pocket_wall=26,
         cargo=27, cargo_wall=28, flap=29, flap_edge=30, flap_inside=31, loop=32, patch=33, rivet=34, button=35,
         toe=40, suede=41, sstep=42, stub=43, strap=44, under=45, tongue=46, mesh=47, lace=49, collar=2, midsole=3, outsole=4,
         footbed=5, inside=6)                                # uv_y2k_jeans.R
MM = 0.001
# generators' layouts (create_y2k_trims.py): the cargo panel's grid, its gusset's rows, the flap's grid, a belt loop's ring
CARGO_NU, CARGO_NV, GUSSET_ROWS = 73, 65, 10
FLAP_NU, FLAP_ND, FLAP_IN = 77, 30, 21
LOOP_RING, LACE_RING = 16, 10
SEAM_Y = 0.012


def log(*a):
    print("OUT", *a, flush=True)


# ----------------------------------------------------------------------------------------------- bake: lines

def split_spec(o):
    if o.name in UNIQUE:
        return (0, 0)
    n = len(o.data.polygons)
    if n % 2:
        raise RuntimeError(f"{o.name}: odd face count")
    return n // 2


def face_loops(m, f):
    return range(m["ls"][f], m["ls"][f] + m["lt"][f])


def largest_part(m):
    """The laid-out faces of the mesh's largest connected part (a panel without its loose walls)."""
    parent = {}

    def find(i):
        while parent.setdefault(i, i) != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for f in m["laid"]:
        vs = [int(m["lv"][i]) for i in face_loops(m, f)]
        for v in vs[1:]:
            parent[find(v)] = find(vs[0])
    by = {}
    for f in m["laid"]:
        by.setdefault(find(int(m["lv"][m["ls"][f]])), []).append(int(f))
    return max(by.values(), key=len)


PANELS = {"Y2K_Waistband", "Y2K_WaistTab", "Y2K_Fly", "Y2K_BackPockets", "Y2K_Patch"}     # with loose walls


def edge_table(obj, m):
    """The laid-out faces' edges by kind: (a, b, kind, r1, r2) with kind seam, border (two regions), mirror, free. A panel's
    loose walls are left out, so its outline is one line."""
    ef = {}
    for f in largest_part(m) if obj.name in PANELS else m["laid"]:
        for i in face_loops(m, f):
            ef.setdefault(int(m["le"][i]), []).append(int(f))
    seam = np.zeros(len(obj.data.edges), bool)
    obj.data.edges.foreach_get("use_seam", seam)
    out = []
    for e, fs in ef.items():
        a, b = int(m["ev"][e, 0]), int(m["ev"][e, 1])
        r = sorted(int(m["region"][f]) for f in fs)
        if len(fs) == 2:
            if seam[e] or r[0] != r[1]:
                out.append((a, b, "seam" if seam[e] else "border", r[0], r[1]))
        elif len(fs) == 1:
            mid = abs(m["co"][a, 0]) < 1e-5 and abs(m["co"][b, 0]) < 1e-5
            out.append((a, b, "mirror" if mid else "free", r[0], r[0]))
    return out


def polys_of(m, edges, pick):
    """Chains (3D polylines, m) of the table's edges that pass pick(kind, r1, r2, midpoint, direction)."""
    co = m["co"]
    es = []
    for a, b, kind, r1, r2 in edges:
        d = co[b] - co[a]
        if pick(kind, r1, r2, (co[a] + co[b]) / 2, d / max(np.linalg.norm(d), 1e-12)):
            es.append((a, b))
    return [co[p] for p in tl.chains(es, split_junctions=True) if len(p) >= 2]


def smooth_poly(P, sigma, step=0.001):
    """The polyline evenly resampled and Gaussian-smoothed along its length (sigma m); its ends stay."""
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    n = max(8, int(s[-1] / step))
    t = np.linspace(0, s[-1], n)
    Q = np.stack([np.interp(t, s, P[:, k]) for k in range(3)], 1)
    r = int(3 * sigma / (s[-1] / (n - 1)))
    if r < 1:
        return Q
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / (r / 3)) ** 2)
    k /= k.sum()
    pad = np.concatenate([2 * Q[0] - Q[r:0:-1], Q, 2 * Q[-1] - Q[-2:-r - 2:-1]])
    return np.stack([np.convolve(pad[:, a], k, mode="valid") for a in range(3)], 1)


def samples_of(polys, step=0.0005):
    out = []
    for i, P in enumerate(polys):
        out.append(tl.sample_chains([np.arange(len(P))], P, i, step))
    return tl.merge_samples(*out)


def oriented(polys, key):
    """Each polyline turned so that key(point) grows along it."""
    return [P if key(P[0]) <= key(P[-1]) else P[::-1] for P in polys]


class Shell:
    """The jeans' shell (left half, outside) to lay construction lines on."""

    def __init__(self, m):
        faces = [f for f in m["laid"] if m["region"][f] in (R["denim"], R["bag"])]
        self.faces = faces
        self.tree = BVHTree.FromPolygons([tuple(v) for v in m["co"]], [[int(m["lv"][i]) for i in face_loops(m, f)] for f in faces])

    def toward(self, axis, angle, z):
        """The shell's outside point at height z seen from `axis` (x, y) at angle (0 = +x, 90 = +y): a ray inwards."""
        d = Vector((math.cos(angle), math.sin(angle), 0))
        hit = self.tree.ray_cast(Vector((axis[0], axis[1], z)) + d * 0.4, -d, 0.45)[0]
        return None if hit is None else np.array(hit)

    def along_x(self, y, z):
        hit = self.tree.ray_cast(Vector((0.45, y, z)), Vector((-1, 0, 0)), 0.45)[0]
        return None if hit is None else np.array(hit)

    def path(self, axis_of, stations):
        """Points on the shell along (angle degrees, z) stations, through a smooth curve, every degree or so."""
        st = np.array(stations, float)
        t = np.linspace(0, 1, 240)
        u = np.linspace(0, 1, len(st))
        a, z = pchip(u, st[:, 0], t), pchip(u, st[:, 1], t)
        out = []
        for k in range(len(t)):
            p = self.toward(axis_of(z[k]), math.radians(a[k]), z[k])
            if p is not None:
                out.append(p)
        return smooth_poly(np.array(out), 0.006)                     # the mesh's facets kink it, and a kink steps the arc length beside it


def pchip(x, y, t):
    """Monotone cubic through (x, y) at t."""
    h, d = np.diff(x), np.diff(y) / np.diff(x)
    m = np.zeros(len(x))
    m[0], m[-1] = d[0], d[-1]
    for k in range(1, len(x) - 1):
        if d[k - 1] * d[k] > 0:
            w1, w2 = 2 * h[k] + h[k - 1], h[k] + 2 * h[k - 1]
            m[k] = (w1 + w2) / (w1 / d[k - 1] + w2 / d[k])
    k = np.clip(np.searchsorted(x, t, side="right") - 1, 0, len(x) - 2)
    s = (t - x[k]) / h[k]
    return (y[k] * (1 + 2 * s) * (1 - s) ** 2 + h[k] * m[k] * s * (1 - s) ** 2 + y[k + 1] * s * s * (3 - 2 * s) + h[k] * m[k + 1] * s * s * (s - 1))


LEG_AXIS_Z = ((0.05, 0.126, -0.035), (0.30, 0.131, -0.030), (0.60, 0.124, -0.018), (0.80, 0.107, -0.014), (0.95, 0.098, -0.014))


def leg_axis(z):
    """The left leg's middle (x, y) at height z [from create_y2k_jeans' outline keys]."""
    t = np.array(LEG_AXIS_Z)
    return np.interp(z, t[:, 0], t[:, 1]), np.interp(z, t[:, 0], t[:, 2])


def convexity(m, iters, lam=0.5):
    """Per vertex (mm): how far it stands out of its surroundings, along its normal. The surroundings are its neighbours
    smoothed `iters` times; free edges stay put."""
    co, ev = m["co"], m["ev"]
    n = len(co)
    cnt = np.bincount(m["le"], minlength=len(ev))
    rim = np.zeros(n, bool)
    rim[ev[cnt == 1].ravel()] = True
    deg = np.bincount(ev.ravel(), minlength=n).astype(float)
    p = co.copy()
    for _ in range(iters):
        s = np.stack([np.bincount(ev[:, 0], p[ev[:, 1], k], n) + np.bincount(ev[:, 1], p[ev[:, 0], k], n) for k in range(3)], 1)
        q = p + lam * (s / np.maximum(deg, 1)[:, None] - p)
        p = np.where(rim[:, None], p, q)
    nv = np.stack([np.bincount(m["lv"], m["cn"][:, k], n) for k in range(3)], 1)
    nv /= np.maximum(np.linalg.norm(nv, axis=1, keepdims=True), 1e-9)
    return np.einsum("ij,ij->i", co - p, nv) * 1000


# ----------------------------------------------------------------------------------------------- bake: part coordinates

def cargo_corners(m):
    """Per corner: the panel's (u from the middle, v down from the mouth) mm; on the gusset (arc round it, 0 at the panel's
    edge .. 1 at the leg)."""
    nl = len(m["co"]) // 2
    grid = CARGO_NU * CARGO_NV
    border = [r * CARGO_NU for r in range(CARGO_NV)] + [(CARGO_NV - 1) * CARGO_NU + j for j in range(1, CARGO_NU - 1)] \
        + [r * CARGO_NU + CARGO_NU - 1 for r in range(CARGO_NV - 1, -1, -1)]
    assert nl == grid + GUSSET_ROWS * len(border), (nl, grid, len(border))
    co = m["co"]
    # real lengths along the mesh: u from the middle column, v from the mouth along each column
    P = co[:grid].reshape(CARGO_NV, CARGO_NU, 3) * 1000
    u = np.concatenate([np.zeros((CARGO_NV, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), axis=1)], 1)
    mid = CARGO_NU // 2
    u = u - u[:, mid:mid + 1]
    v = np.concatenate([np.zeros((1, CARGO_NU)), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), axis=0)], 0)
    v = np.repeat(v[:, mid:mid + 1], CARGO_NU, 1)
    arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(co[border], axis=0), axis=1))]) * 1000
    a = np.zeros(len(co))
    b = np.zeros(len(co))
    a[:grid], b[:grid] = u.ravel(), v.ravel()
    ga, gb = np.zeros(len(co)), np.zeros(len(co))
    ga[border], gb[border] = arc, 0.0
    for r in range(GUSSET_ROWS):
        k = grid + r * len(border)
        ga[k:k + len(border)], gb[k:k + len(border)] = arc, (r + 1) / GUSSET_ROWS
    poly_of = poly_of_loop(m)
    g = m["region"][poly_of] == R["cargo_wall"]
    return np.where(g, ga[m["lv"]], a[m["lv"]]), np.where(g, gb[m["lv"]], b[m["lv"]]), dict(
        pleat_col=float(np.abs(u[CARGO_NV // 2, 23])), bottom_v=float(v[-1, mid]), half=float(u[CARGO_NV // 2, -1]))


def poly_of_loop(m):
    lt, ls = m["lt"], m["ls"]
    out = np.empty(len(m["lv"]), np.int64)
    loops = np.repeat(ls, lt) + (np.arange(lt.sum()) - np.repeat(np.cumsum(lt) - lt, lt))
    out[loops] = np.repeat(np.arange(len(ls)), lt)
    return out


def flap_corners(m):
    """Per corner: the flap's (u from the middle, d down from its top edge), mm, outside and underside."""
    nl = len(m["co"]) // 2
    no = FLAP_NU * FLAP_ND
    walls = 2 * FLAP_ND * 2 + 2 * FLAP_NU * 2
    assert nl == no + walls + FLAP_NU * FLAP_IN, (nl, no, walls)
    P = m["co"][:no].reshape(FLAP_ND, FLAP_NU, 3) * 1000
    mid = FLAP_NU // 2
    u = np.concatenate([np.zeros((FLAP_ND, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), axis=1)], 1)
    u = u - u[:, mid:mid + 1]
    d = np.concatenate([np.zeros((1, FLAP_NU)), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), axis=0)], 0)
    a, b = np.zeros(len(m["co"])), np.zeros(len(m["co"]))
    a[:no], b[:no] = u.ravel(), d.ravel()
    k = no + walls
    a[k:k + FLAP_NU * FLAP_IN] = u[FLAP_ND - FLAP_IN:].ravel()
    b[k:k + FLAP_NU * FLAP_IN] = d[FLAP_ND - FLAP_IN:].ravel()
    return a[m["lv"]], b[m["lv"]], dict(half_top=float(u[0, -1]), half_low=float(u[-6, -1]), depth=float(d[-1, mid]))


def ring_corners(m, ring, apexes=0):
    """Belt loops and laces: tubes of `ring` vertices a station. Per corner: length along (mm), offset across (mm, from the
    ring's widest axis) and the offset out of it; per tube its length."""
    co = m["co"]
    n = len(co)
    adj = [[] for _ in range(n)]
    for a, b in m["ev"]:
        adj[a].append(int(b))
        adj[b].append(int(a))
    seen = np.full(n, -1)
    tubes = []
    for i in range(n):
        if seen[i] >= 0:
            continue
        stack, comp = [i], []
        seen[i] = len(tubes)
        while stack:
            v = stack.pop()
            comp.append(v)
            for w in adj[v]:
                if seen[w] < 0:
                    seen[w] = len(tubes)
                    stack.append(w)
        tubes.append(sorted(comp))
    S, X, Y = np.zeros(n), np.zeros(n), np.zeros(n)
    length = []
    for comp in tubes:
        comp = np.array(comp)
        body = comp[:len(comp) - apexes]
        assert len(body) % ring == 0 and comp[-1] - comp[0] == len(comp) - 1, (len(comp), ring)
        Q = co[body].reshape(-1, ring, 3) * 1000
        c = Q.mean(1)
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
        S[body] = np.repeat(s, ring)
        side = Q[:, 0] - Q[:, ring // 2]
        for k in range(len(Q)):
            w = Q[k] - c[k]
            t = np.gradient(c, axis=0)[k]
            t /= np.linalg.norm(t)
            e = w - np.outer(w @ t, t)
            _, _, vt = np.linalg.svd(e, full_matrices=False)
            ax = vt[0]
            if k and ax @ prev < 0:
                ax = -ax
            prev = ax
            X[body[k * ring:(k + 1) * ring]] = e @ ax
            Y[body[k * ring:(k + 1) * ring]] = e @ np.cross(t, ax)
        if apexes:
            S[comp[-2]], S[comp[-1]] = -1.0, s[-1] + 1.0
        length.append(float(s[-1]))
    return S[m["lv"]], X[m["lv"]], Y[m["lv"]], length, seen


# ----------------------------------------------------------------------------------------------- bake

def fields_of(meshes, edges):
    """name -> (piece, regions or None, polylines, reach m or None)."""
    J, B, T, F_, K, C = (PI[n] for n in ("Jeans", "Waistband", "WaistTab", "Fly", "BackPockets", "CargoPockets"))
    U, S_ = PI["SneakerUpper"], PI["SneakerSole"]
    mj = meshes[J]
    shell = Shell(mj)
    denim = (R["denim"], R["denim"])

    def jeans(pick):
        return polys_of(mj, edges[J], pick)
    f = {}
    col = jeans(lambda k, a, b, p, d: k == "seam" and (a, b) == denim and p[0] > 0.12 and -0.05 < p[1] < 0.03 and p[2] < 1.02)
    col = sorted((smooth_poly(P, 0.003) for P in oriented(col, lambda q: -q[2])), key=lambda P: -P[0, 2])
    top = [p for p in (shell.along_x(SEAM_Y + 0.002 * (z - 1.0115) / 0.1, z) for z in np.linspace(1.135, 1.0135, 120)) if p is not None]
    f["outseam"] = (J, [R["denim"], R["bag"], R["step"]], [np.vstack([top, col[0]])] + col[1:], 0.030)
    f["inseam"] = (J, [R["denim"]], [smooth_poly(P, 0.003) for P in oriented(jeans(
        lambda k, a, b, p, d: k == "seam" and (a, b) == denim and p[2] < 0.86 and p[0] < 0.075), lambda q: -q[2])], 0.030)
    f["rise"] = (J, [R["denim"]], oriented(jeans(lambda k, a, b, p, d: k == "mirror"), lambda q: -q[1]), 0.040)
    f["hem"] = (J, [R["denim"], R["hem_inside"]], jeans(lambda k, a, b, p, d: (a, b) == (10, 13)), 0.040)
    f["mouth"] = (J, [R["denim"], R["bag"], R["step"]], oriented(jeans(
        lambda k, a, b, p, d: k == "free" and a == R["denim"] and 1.0 < p[2] < 1.085 and p[0] > 0.085 and p[1] > 0.0), lambda q: q[0]), 0.030)
    # the back yoke: a V, deepest at the centre back [sheet: z 1.072, 1.0985 at the side's contour, 1.094 at the outseam]
    f["yoke"] = (J, [R["denim"]], [shell.path(lambda z: (0.0, -0.010), (
        (-90, 1.0720), (-84, 1.0755), (-76, 1.0812), (-65, 1.0885), (-50, 1.0950), (-34, 1.0980), (-18, 1.0975), (-6, 1.0960), (7.0, 1.0945)))], 0.030)
    # knee seams: front (z .497 inside, .488 at the outseam), a dart under it from the outseam, one across the back [sheet]
    f["knee_top"] = (J, [R["denim"]], [shell.path(leg_axis, ((172, 0.4985), (150, 0.4960), (120, 0.4905), (90, 0.4870), (60, 0.4860), (30, 0.4865), (8, 0.4880)))], 0.030)
    f["knee_low"] = (J, [R["denim"]], [shell.path(leg_axis, ((6, 0.4040), (25, 0.3990), (50, 0.3880), (72, 0.3770), (92, 0.3700)))], 0.030)
    f["knee_back"] = (J, [R["denim"]], [shell.path(leg_axis, ((-2, 0.4590), (-25, 0.4520), (-50, 0.4400), (-75, 0.4370), (-100, 0.4420), (-125, 0.4550),
                                                          (-150, 0.4640), (-172, 0.4670)))], 0.030)
    # soft pulls at the knee [sheet: from the lower dart to the calf's inside, from the outseam to the back, down to the dart]
    for k, pts in enumerate((((14, 0.4000), (40, 0.3740), (74, 0.3320), (108, 0.2960)), ((-2, 0.4460), (-20, 0.4020), (-45, 0.3460), (-66, 0.3060)),
                             ((34, 0.5480), (26, 0.4900), (16, 0.4460), (8, 0.4120)), ((120, 0.4700), (104, 0.4250), (84, 0.3900), (60, 0.3600)),
                             ((-72, 0.8800), (-82, 0.7600), (-97, 0.6200), (-118, 0.4900)), ((-42, 0.8100), (-52, 0.6800), (-64, 0.5600), (-74, 0.4700)),
                             ((126, 0.8000), (122, 0.6800), (110, 0.5600), (88, 0.4600)))):
        f[f"drag{k}"] = (J, [R["denim"]], [shell.path(leg_axis, pts)], 0.055)
    # waistband, its overlap and the shell's strip under it
    mb = meshes[B]
    f["band_top"] = (B, [R["band"], R["rim"]], polys_of(mb, edges[B], lambda k, a, b, p, d: (a, b) == (20, 21)), None)
    f["band_low"] = (B, [R["band"]], polys_of(mb, edges[B], lambda k, a, b, p, d: k == "free" and a == R["band"]), None)
    f["tab_low"] = (T, None, oriented(polys_of(meshes[T], edges[T], lambda k, a, b, p, d: k == "free" and p[2] < 1.083 and abs(d[2]) < 0.6), lambda q: q[0]), None)
    # the fly: its curved outer edge (the J), and the edge at the centre front
    mf = meshes[F_]
    J_ = polys_of(mf, edges[F_], lambda k, a, b, p, d: p[0] > 0.0006 and (p[0] > 0.0315 or p[2] < 0.985))
    f["fly_j"] = (F_, None, J_, None)
    f["fly_edge"] = (F_, None, polys_of(mf, edges[F_], lambda k, a, b, p, d: p[0] < 0.0005), None)
    # back pockets: mouth, and the sewn sides and bottom
    mk = meshes[K]
    f["pk_mouth"] = (K, None, polys_of(mk, edges[K], lambda k, a, b, p, d: k == "free" and p[2] > 1.036 and abs(d[2]) < 0.5), None)
    f["pk_edge"] = (K, None, polys_of(mk, edges[K], lambda k, a, b, p, d: k == "free" and not (p[2] > 1.036 and abs(d[2]) < 0.5)), None)
    f["seat_pk"] = (J, [R["denim"]], f["pk_edge"][2], 0.030)
    # cargo pocket: the panel's folded edge and the seam on the leg
    mc = meshes[C]
    f["cargo_edge"] = (C, [R["cargo"], R["cargo_wall"]], polys_of(mc, edges[C], lambda k, a, b, p, d: (a, b) == (27, 28)), None)
    f["cargo_seam"] = (C, [R["cargo_wall"]], polys_of(mc, edges[C], lambda k, a, b, p, d: k == "free" and a == R["cargo_wall"] and p[2] < 0.79), None)
    # the same seam seen from the leg, for the stitching and the pinch round the pocket; and the flap's top edge
    f["leg_cargo"] = (J, [R["denim"]], f["cargo_seam"][2], 0.030)
    ml_ = meshes[PI["CargoFlaps"]]
    f["leg_flap"] = (J, [R["denim"]], polys_of(ml_, edges[PI["CargoFlaps"]], lambda k, a, b, p, d: k == "free" and a == R["flap"] and p[2] > 0.795 and abs(d[2]) < 0.5), 0.030)
    f["flap_edge"] = (PI["CargoFlaps"], [R["flap"]], polys_of(ml_, edges[PI["CargoFlaps"]], lambda k, a, b, p, d: k == "free" and a == R["flap"]
                                                             and not (p[2] > 0.795 and abs(d[2]) < 0.5)), None)
    mp = meshes[PI["Patch"]]
    f["patch"] = (PI["Patch"], None, polys_of(mp, edges[PI["Patch"]], lambda k, a, b, p, d: k == "free"), None)
    # sneakers
    mu = meshes[U]

    def upper(pick):
        return polys_of(mu, edges[U], pick)

    def touches(*rs):
        return lambda k, a, b, p, d: (a in rs or b in rs) and a != b or (k == "free" and a in rs)
    f["suede"] = (U, [R["suede"], R["sstep"]], upper(lambda k, a, b, p, d: (a, b) == (41, 42) or (k == "free" and a == R["suede"])), None)
    f["toe"] = (U, [R["toe"]], upper(lambda k, a, b, p, d: k == "free" and a == R["toe"]), None)
    f["strap"] = (U, [R["strap"], R["under"]], upper(lambda k, a, b, p, d: (a, b) == (44, 45) or (k == "free" and a == R["strap"])), None)
    f["stub"] = (U, [R["stub"]], upper(lambda k, a, b, p, d: k == "free" and a == R["stub"]), None)
    f["tongue"] = (U, [R["tongue"]], upper(touches(R["tongue"])), None)
    f["collar"] = (U, [R["collar"]], upper(lambda k, a, b, p, d: (a, b) in ((2, 46), (2, 47))), None)
    f["mesh"] = (U, [R["mesh"]], upper(touches(R["mesh"])), None)
    ms = meshes[S_]
    f["mid_top"] = (S_, [R["midsole"]], polys_of(ms, edges[S_], lambda k, a, b, p, d: (a, b) == (3, 6)), None)
    f["mid_low"] = (S_, [R["midsole"], R["outsole"]], polys_of(ms, edges[S_], lambda k, a, b, p, d: (a, b) == (3, 4)), None)
    tread = polys_of(ms, edges[S_], lambda k, a, b, p, d: k == "seam" and (a, b) == (4, 4))
    f["tread"] = (S_, [R["outsole"]], [smooth_poly(P, 0.011) for P in tread if len(P) > 60], None)     # past the lugs' own notches
    return f


def bake():
    t0 = time.time()
    have = sorted(o.name for c in COLLECTIONS for o in bpy.data.collections[c].all_objects if o.type == "MESH")
    if have != sorted(PIECES):
        raise RuntimeError(f"{COLLECTIONS} hold {have}; this script's piece list differs")
    objs = [bpy.data.objects[n] for n in PIECES]
    meshes = [tl.mesh_arrays(o, {"group": "Y2K_UVGroup", "region": "Y2K_Region"}, split=split_spec(o)) for o in objs]
    edges = [edge_table(o, m) for o, m in zip(objs, meshes)]
    tex = tl.bake_texels(meshes, SIZE)
    idx, piece, face, P, N, tri, bary = (tex[k] for k in ("idx", "piece", "face", "P", "N", "tri", "bary"))
    n = len(idx)
    log(f"{n} texels covered ({100 * n / SIZE ** 2:.1f}%), {time.time() - t0:.0f} s")
    group, region = np.zeros(n, np.uint8), np.zeros(n, np.uint8)
    conv = np.zeros((n, 2), np.float32)
    ca, cb, cc = (np.zeros(n, np.float32) for _ in range(3))
    meta = {"chains": {}}

    def corners(sel, m, values):
        return np.einsum("nk,nk->n", bary[sel], values[m["tl"][tri[sel]]]).astype(np.float32)
    for p, m in enumerate(meshes):
        sel = np.flatnonzero(piece == p)
        group[sel] = m["group"][face[sel]]
        region[sel] = m["region"][face[sel]]
        if PIECES[p] == "Y2K_Jeans":                                  # stage 5 gave the bag's faces behind the outseam to the back panel
            region[sel[(region[sel] == R["bag"]) & (group[sel] == G["denim"])]] = R["denim"]
        for k, it in enumerate((6, 45)):
            conv[sel, k] = corners(sel, m, convexity(m, it)[m["lv"]])
        name = PIECES[p][4:]
        if name == "CargoPockets":
            a, b, meta["cargo"] = cargo_corners(m)
            ca[sel], cb[sel] = corners(sel, m, a), corners(sel, m, b)
        elif name == "CargoFlaps":
            a, b, meta["flap"] = flap_corners(m)
            ca[sel], cb[sel] = corners(sel, m, a), corners(sel, m, b)
        elif name in ("FrontLoops", "SideLoops", "BackLoop"):
            a, b, c, ln, _ = ring_corners(m, LOOP_RING)
            ca[sel], cb[sel], cc[sel] = corners(sel, m, a), corners(sel, m, b), corners(sel, m, c)
            meta["loop_" + name] = ln
        elif name == "Patch":                                             # its face's grid: 8 columns from the inner end out, 4 rows up
            a, b = np.zeros(len(m["co"]), np.float32), np.zeros(len(m["co"]), np.float32)
            a[:32], b[:32] = np.tile(np.arange(8), 4), np.repeat(np.arange(4), 8)
            ca[sel], cb[sel] = corners(sel, m, a[m["lv"]]), corners(sel, m, b[m["lv"]])
        elif name == "SneakerLaces":
            a, b, c, ln, tube = ring_corners(m, LACE_RING, 2)
            ca[sel], cb[sel], cc[sel] = corners(sel, m, a), corners(sel, m, b), corners(sel, m, c)
            meta["laces"] = ln
            ends = []
            for t in range(len(ln)):
                v = np.flatnonzero(tube == t)
                ends += [m["co"][v[:LACE_RING]].mean(0).tolist(), m["co"][v[-2 - LACE_RING:-2]].mean(0).tolist()]
            meta["lace_ends"] = [e for e in ends if e[0] > 0]
    log(f"curvature and part coordinates {time.time() - t0:.0f} s")
    arrays = {}
    for name, (p, regions, polys, reach) in fields_of(meshes, edges).items():
        if not polys:
            raise RuntimeError(f"field {name}: no lines")
        m = meshes[p]
        meta["chains"][name] = [dict(length_mm=round(float(np.linalg.norm(np.diff(q, axis=0), axis=1).sum() * 1000), 1),
                                     start_mm=(q[0] * 1000).round(1).tolist(), end_mm=(q[-1] * 1000).round(1).tolist(), points=len(q)) for q in polys]
        smp = samples_of(polys)
        ok = piece == p
        if regions:
            ok &= np.isin(region, regions)
        if reach:                                                  # only the faces near the lines
            _, dv = tl.kd_index(smp, m["co"])
            big = np.array([max(np.linalg.norm(m["co"][m["lv"][i]] - m["co"][m["lv"][m["ls"][f]]]) for i in face_loops(m, f)) for f in range(len(m["ls"]))])
            poly_of = poly_of_loop(m)
            near = np.full(len(m["ls"]), np.inf)
            np.minimum.at(near, poly_of, dv[m["lv"]])
            ok &= (near < reach + big)[face]
        sel = np.flatnonzero(ok)
        d, s, c = tl.kd_sided(smp, P[sel], N[sel])
        if reach:
            k = np.abs(d) < reach
            sel, d, s, c = sel[k], d[k], s[k], c[k]
        arrays[f"f_{name}_i"] = sel.astype(np.int32)
        arrays[f"f_{name}_d"], arrays[f"f_{name}_s"], arrays[f"f_{name}_c"] = (d * 1000).astype(np.float32), (s * 1000).astype(np.float32), c.astype(np.int16)
        log(f"field {name}: {len(sel)} texels, {len(polys)} chains {[q['length_mm'] for q in meta['chains'][name]][:8]}, {time.time() - t0:.0f} s")
    CACHE.mkdir(parents=True, exist_ok=True)
    np.savez(CACHE / "bake.npz", idx=idx.astype(np.int32), P=P.astype(np.float32), N=N.astype(np.float16), piece=piece.astype(np.uint8), group=group,
             region=region, conv=conv.astype(np.float16), ca=ca, cb=cb, cc=cc, meta=json.dumps(meta), **arrays)
    log(f"cached {CACHE / 'bake.npz'} {time.time() - t0:.0f} s")


def bake_shadow():
    """Ambient occlusion, cached apart from the lines: it changes only with the mesh and takes longest."""
    t0 = time.time()
    objs = [bpy.data.objects[n] for n in PIECES]
    meshes = [tl.mesh_arrays(o, split=split_spec(o)) for o in objs]
    shared = [m for o, m in zip(objs, meshes) if o.name[4:] not in ONE_SIDED]

    def ao(ms, other_half):
        out = tl.bake_ao(ms, AO_SIZE, AO_DISTANCE, AO_SAMPLES, "Y2K_TexBake", occlude_mirrored=other_half).astype(np.float16)
        log(f"ambient occlusion at {AO_SIZE}, {AO_SAMPLES} samples, {AO_DISTANCE} m: {time.time() - t0:.0f} s")
        return out
    # the fly, its tab, the button and the patch lie on one side only; their shadow would print on both halves. Nor should
    # one leg shade the other below the crotch: they swing apart
    np.savez(CACHE / "shadow.npz", ao_img=ao(meshes, True), ao_shared=ao(shared, True), ao_legs=ao(shared, False))


def load_bake():
    data = {}
    for name, fn in (("bake", bake), ("shadow", bake_shadow)):
        cache = CACHE / f"{name}.npz"
        if f"re{name}" in OPTS or not cache.is_file() or cache.stat().st_mtime < WORKBENCH.stat().st_mtime:
            fn()
        z = np.load(cache)
        data.update({k: z[k] for k in z.files})
    return data


# ----------------------------------------------------------------------------------------------- compose

# Colours at tone 1 [sampled on the sheet, lit: thigh 137 135 132 at tone .90, dark denim 88 90 94 at .60; stitching 146-159
# warm; patch 161 145 130; toe 225 226 227; suede 156-172 / 141-161 / 133-155; soles 186-203; button 145 139 132].
FULL = {"Cloth_Primary": (149, 152, 155.5), "Cloth_Tertiary": (174, 161, 143), "Leather_Tertiary": (189, 170, 152), "Metal_Primary": (178, 173, 166),
        "Leather_Primary": (232, 233, 234), "Leather_Secondary": (196, 181, 172), "Cloth_Secondary": (231, 227, 220)}
TONE = dict(dark=0.580, faded=0.850, thread=0.93, patch=0.85, metal=0.92, white=0.975, suede=0.85, step=0.74, laces=0.955, mesh=0.93, tongue=0.93,
            collar=0.92, midsole=0.90, outsole=0.80, tread=0.78, footbed=0.60)
ROUGH = dict(denim=0.86, thread=0.75, patch=0.60, metal=0.36, white=0.55, suede=0.90, laces=0.75, mesh=0.80, rubber=0.86)        # plan 5.4
DENIM_MM, GRAIN_MM, SUEDE_MM, RUBBER_MM = 381.0, 300.0, 180.0, 75.0
# Denim Fabric 06 is 254 mm a tile with twill lines 0.82 mm apart, 2.7 texels here, which the mips would blur to nothing;
# drawn 1.5 times its size they are 1.2 mm, 4 texels. Turned a quarter, so its slub runs down the leg as warp yarns do.
BURN = 0.13                                      # the burned letters' tone as the game reads it, 0.155 of the leather's [the mock-up's "burned"]
TILT = dict(denim=5.0, white=2.5, suede=4.0, rubber=3.0, patch=3.0)
WEAR = float(OPTS.get("wear", 1.4))             # how strong the pale edges, whiskers, mottling and puckers are
FADE = 1 + 0.3 * (WEAR - 1)                      # ... and the fade on the thighs
THREAD = dict(pitch=4.6, width=1.4, height=0.26)
CAST = 0.045                                     # the fade is warmer than the dark cloth [sheet: r/b .93 dark, .96 at L 97, .98 at 112, 1.01 at 127, 1.03]


class Fields:
    def __init__(self, d, meta):
        self.d, self.chains = d, meta["chains"]

    def get(self, name):
        d = self.d
        return d[f"f_{name}_i"].astype(np.int64), d[f"f_{name}_d"], d[f"f_{name}_s"], d[f"f_{name}_c"].astype(np.int64)

    def length(self, name, c):
        return np.array([q["length_mm"] for q in self.chains[name]], np.float32)[c]


class Canvas:
    """The per-texel layers the recipes write into: H (mm), tone, rough, metal, dye, stitching (thread and needle holes) and
    the denim's wash W (0 the dark cloth, 1 the faded thigh)."""

    def __init__(self, d, meta):
        self.d, self.meta, self.F = d, meta, Fields(d, meta)
        self.idx = d["idx"].astype(np.int64)
        n = self.n = len(self.idx)
        row, col = self.idx // SIZE, self.idx % SIZE
        self.P = d["P"].astype(np.float64)
        self.Pm = (self.P * 1000).astype(np.float32)
        self.Nn = d["N"].astype(np.float32)
        self.piece, self.group, self.region = d["piece"], d["group"], d["region"]
        self.conv = d["conv"].astype(np.float32)
        self.ca, self.cb, self.cc = d["ca"], d["cb"], d["cc"]
        uvrep = json.loads((REVIEW / "stage5-uv.json").read_text(encoding="utf-8"))["groups"]
        self.tpmm = np.array([uvrep.get(g, {"texels_per_m": 3277})["texels_per_m"] / 1000 for g in GROUPS], np.float32)[self.group]
        self.umm, self.vmm = (col / self.tpmm).astype(np.float32), (row / self.tpmm).astype(np.float32)
        w = tl.smoothstep(800, 862, self.Pm[:, 2])
        self.ao = (w * tl.sample_ao(d["ao_shared"].astype(np.float32), self.idx, SIZE)
                   + (1 - w) * tl.sample_ao(d["ao_legs"].astype(np.float32), self.idx, SIZE)).astype(np.float32)
        k = np.flatnonzero(np.isin(self.piece, [PI[q] for q in ONE_SIDED]))
        self.ao[k] = tl.sample_ao(d["ao_img"].astype(np.float32), self.idx[k], SIZE)
        z = lambda v=0.0: np.full(n, v, np.float32)
        self.H, self.tone, self.rough, self.metal = z(), z(0.9), z(0.8), z()
        self.thread, self.hole, self.W, self.stain = z(), z(), z(), z()
        self.dye = np.full(n, "Cloth_Secondary", object)
        self.cast = np.ones((n, 3), np.float32)

    def on(self, name, *regions):
        m = self.piece == PI[name]
        return np.flatnonzero(m & np.isin(self.region, regions)) if regions else np.flatnonzero(m)

    def groups(self, *names):
        return np.flatnonzero(np.isin(self.group, [G[g] for g in names]))

    def at(self, img, tile_mm, sel, turn=False):
        k = img.shape[1] / tile_mm
        u, v = self.umm[sel] * k, self.vmm[sel] * k
        return tl.bilinear(img, v, -u).astype(np.float32) if turn else tl.bilinear(img, u, v).astype(np.float32)

    def fbm(self, sel, scale, octaves, seed):
        return tl.fbm(self.Pm if sel is None else self.Pm[sel], scale, octaves, seed)

    def patchy(self, sel, seed, scale=9.0, lo=0.1, hi=1.2, mid=0.8, amp=0.6):
        return np.clip(mid + amp * self.fbm(sel, scale, 2, seed), lo, hi)

    def rows(self, sel, dd, s, offsets, pitch=THREAD["pitch"], width=THREAD["width"], keep=None):
        """Stitch rows at `offsets` mm on the positive side of a line; they lie in a shallow valley."""
        for off in offsets:
            t_, h_ = tl.stitch(dd, s, off, pitch, width)
            g_ = np.exp(-((dd - off) / 1.5) ** 2)
            if keep is not None:
                t_, h_, g_ = t_ * keep, h_ * keep, g_ * keep
            self.thread[sel] = np.maximum(self.thread[sel], t_)
            self.hole[sel] = np.maximum(self.hole[sel], h_)
            self.H[sel] -= 0.15 * g_
            self.stain[sel] = np.maximum(self.stain[sel], 0.6 * np.exp(-((np.abs(dd - off) - 0.5 * width - 0.35) / 0.7) ** 2) * (1 if keep is None else keep))

    def puckers(self, sel, s, env, pitch, relief, wash, seed, skew=0.0, scale=28.0):
        """Pale ridges and dark hollows across a sewn line."""
        ridge = np.cos(2 * np.pi * (s / pitch + skew + 0.35 * self.fbm(sel, scale, 2, seed)))
        e = env * np.clip(0.75 + 0.9 * self.fbm(sel, 42.0, 2, seed + 1), 0.12, 1.3)
        self.H[sel] += relief * ridge * e
        self.W[sel] += WEAR * wash * ridge * e


ss = tl.smoothstep


def gauss(x, w):
    return np.exp(-(x / w) ** 2)


def source(path, blur, channel=0):
    """One channel of a CC0 scan, blurred to a texel, zero mean and unit deviation."""
    img = tl.load_png(CC0 / path)
    a = img[..., :3].mean(axis=2) if channel == "rgb" else img[..., channel]
    a = tl.box_blur(a - a.mean(), blur)
    return (a / max(float(a.std()), 1e-6)).astype(np.float32)


def wrapped(a):
    return (a + 180) % 360 - 180


def wash_and_folds(c, rep):
    """Where the denim is faded, and the soft folds the mesh doesn't carry. Profiles measured on the sheet (plan 17)."""
    D, Pm, P, Nn, W, H = c.D, c.Pm, c.P, c.Nn, c.W, c.H
    z = Pm[:, 2]
    J = c.on("Jeans")
    p, zj = Pm[J], z[J]
    ax = np.interp(P[J, 2], [q[0] for q in LEG_AXIS_Z], [q[1] for q in LEG_AXIS_Z])
    ay = np.interp(P[J, 2], [q[0] for q in LEG_AXIS_Z], [q[2] for q in LEG_AXIS_Z])
    phi = np.degrees(np.arctan2(P[J, 1] - ay, P[J, 0] - ax)).astype(np.float32)       # round the leg: 0 outside, 90 front, -90 back
    c.phi, c.J = phi, J
    za = zj + 14.0 * tl.fbm(p, 70.0, 2, 13)                          # wandering borders
    wob = 7.0 * tl.fbm(p, 55.0, 2, 14)

    def knots(x, *t):
        k = sorted(t)
        return np.interp(x, [q[0] for q in k], [q[1] for q in k]).astype(np.float32)
    front = knots(za, (1010, 0.0), (960, 0.06), (915, 0.34), (872, 0.78), (830, 0.98), (620, 1.0), (545, 1.0), (495, 0.95), (450, 0.74), (405, 0.34),
                  (360, 0.08), (320, 0.0)) * gauss(wrapped(phi + wob - 84), 37)
    rear = knots(za, (960, 0.02), (915, 0.18), (870, 0.42), (810, 0.40), (720, 0.22), (600, 0.12), (500, 0.08), (400, 0.04), (330, 0.0)) \
        * gauss(wrapped(phi + wob + 92), 34)
    base = knots(zj, (60, -0.10), (330, -0.12), (420, -0.06), (700, -0.02), (880, 0.0), (960, -0.03), (1060, -0.02), (1100, 0.16), (1160, 0.22))
    inner = gauss(wrapped(phi + wob - 178), 46) * ss(900, 850, zj) * ss(330, 470, zj)
    seat = ss(900, 950, zj) * ss(1100, 1050, zj) * ss(-40, -85, p[:, 1])
    W[J] = base + FADE * (front + rear + 0.04 * seat) - 0.16 * inner
    # parts that lie on the shell carry the wash of their own cloth
    for name, w in (("Waistband", 0.32), ("WaistTab", 0.30), ("Fly", 0.20), ("BackPockets", 0.10), ("CargoPockets", 0.24), ("CargoFlaps", 0.40),
                    ("FrontLoops", 0.28), ("SideLoops", 0.28), ("BackLoop", 0.28)):
        s_ = c.on(name)
        W[s_] = w + 0.16 * WEAR * c.fbm(s_, 24.0, 2, 19)             # small parts are washed more unevenly
    W[c.on("Jeans", R["bag"])] = 0.32
    # stone wash: cloudy, with fine pale lines where the cloth creased in the drum
    pd = Pm[D]
    cloud, fine = tl.fbm(pd, 48.0, 3, 21), tl.fbm(pd, 12.0, 2, 22)
    warp = pd + 9.0 * np.stack([tl.fbm(pd, 30.0, 2, 23 + k) for k in range(3)], 1)
    cr = tl.fbm(warp * np.array([1.0, 1.0, 1.25], np.float32), 27.0, 2, 26)
    crackle = gauss(cr, 0.055) * ss(-0.25, 0.25, tl.fbm(pd, 42.0, 2, 27)) * ss(-0.25, 0.30, tl.fbm(pd, 11.0, 2, 29))
    W[D] += WEAR * (0.13 * cloud + 0.17 * tl.fbm(pd, 20.0, 2, 28) + 0.12 * fine + 0.15 * crackle - 0.03)
    del cloud, fine, warp, cr, crackle
    # wrinkles over everything, mirror-safe; the stack's and the cargo's own folds are in the mesh
    ps = tl.mirror_safe(pd)
    share = np.ones(c.n, np.float32)
    for name, w in (("Waistband", 0.35), ("WaistTab", 0.3), ("Fly", 0.4), ("BackPockets", 0.5), ("CargoPockets", 0.5), ("CargoFlaps", 0.45),
                    ("FrontLoops", 0.0), ("SideLoops", 0.0), ("BackLoop", 0.0)):
        share[c.on(name)] = w
    sh = share[D]
    hang = (ss(905, 845, pd[:, 2]) * ss(300, 380, pd[:, 2])).astype(np.float32)
    wr = (1 - hang) * tl.drape_wrinkles(ps, 0.65, 75.0, 24.0, 45.0, 130.0, 31) + hang * tl.drape_wrinkles(ps, 0.70, 27.0, 90.0, 40.0, 140.0, 35)
    wf = (1 - hang) * tl.drape_wrinkles(ps, 0.30, 30.0, 10.0, 20.0, 60.0, 32) + hang * tl.drape_wrinkles(ps, 0.28, 14.0, 24.0, 26.0, 70.0, 36)
    H[D] += sh * (wr + wf)
    W[D] += sh * WEAR * (0.15 * wr / 0.55 + 0.12 * np.clip(wf / 0.26, -1.2, 1.5))
    del wr, wf, ps
    # behind the knee the cloth is crumpled in short level creases
    k = np.flatnonzero((zj > 300) & (zj < 560))
    bk = gauss(zj[k] - 430, 60) * gauss(wrapped(phi[k] + 92), 45)
    kb = tl.drape_wrinkles(p[k], 0.9, 70.0, 11.0, 14.0, 60.0, 33)
    H[J[k]] += bk * kb
    W[J[k]] += WEAR * bk * 0.12 * kb / 0.9
    # whiskers: pale creases fanning out from the crotch over the front of the hip
    k = np.flatnonzero((zj > 890) & (zj < 1050) & (p[:, 1] > 35))
    q = p[k]
    fan = tl.fan_folds(tl.mirror_safe(q), (0.0, 95.0, 900.0), (0.0, 1.0, 0.0), 1.0, spacing=25.0, r0=110.0, bend=0.42, length=95.0, start=(38.0, 75.0),
                       warp=8.0, seed=41)
    ring_ = ss(0.10, 0.45, Nn[J[k], 1]) * ss(40, 75, q[:, 1]) * ss(898, 925, q[:, 2]) * ss(1040, 1000, q[:, 2])
    H[J[k]] += 0.8 * fan * ring_
    W[J[k]] += WEAR * ring_ * (0.30 * np.clip(fan * 2, 0, 1) ** 1.3 - 0.14 * np.clip(-fan * 2, 0, 1))
    k = np.flatnonzero((zj > 850) & (zj < 1030) & (p[:, 1] > 0) & (p[:, 0] > 35))
    q = p[k]
    fan = tl.fan_folds(q, (0.0, 95.0, 905.0), (0.0, 1.0, 0.0), 1.0, spacing=13.0, r0=120.0, bend=0.75, length=48.0, start=(45.0, 85.0), warp=7.0, seed=45)
    out_ = ss(45, 115, q[:, 0]) * ss(8, 40, q[:, 1]) * ss(868, 905, q[:, 2]) * ss(1018, 990, q[:, 2])
    H[J[k]] += 0.55 * fan * out_
    W[J[k]] += WEAR * out_ * (0.72 * np.clip(fan * 2, 0, 1) ** 1.2 - 0.36 * np.clip(-fan * 2, 0, 1))
    # the pulls at the knee
    for k, (amp, wide, steep) in enumerate(((5.6, 25.0, -14.0), (5.0, 24.0, 14.0), (2.6, 16.0, -10.0), (3.0, 19.0, 11.0),
                                                 (2.6, 24.0, 14.0), (2.2, 22.0, -13.0), (2.0, 22.0, 13.0))):
        sel, dd, s, ch = c.F.get(f"drag{k}")
        L = c.F.length(f"drag{k}", ch)
        e = np.sign(steep) * dd                                      # the steep flank is where e > 0
        a = amp * ss(0, 60, s) * ss(L, L - 70, s) * ss(54, 40, np.abs(dd)) * np.clip(0.85 + 0.4 * c.fbm(sel, 60.0, 2, 47 + k), 0.4, 1.2)
        crest = np.exp(-(e / np.where(e > 0, abs(steep), wide)) ** 2)
        hollow = gauss(e - 2.1 * abs(steep), 0.9 * abs(steep))
        H[sel] += a * (crest - 0.40 * hollow)
        W[sel] += WEAR * a * (0.065 * gauss(e + 2.0, 9.0) - 0.035 * hollow)
    W[D] -= 0.25 * (WEAR - 1)                                        # most of what wears is pale; keep the cloth's mean
    # what stands out fades; what lies in a fold keeps its dye, though its shade comes from the AO and the light
    big, small = np.tanh(c.conv[D, 1] / 2.6), np.tanh(c.conv[D, 0] / 0.5)
    W[D] += WEAR * (0.30 * np.maximum(big, 0) + 0.08 * np.minimum(big, 0) + 0.16 * np.maximum(small, 0) + 0.08 * np.minimum(small, 0))


def shell_seams(c, rep):
    """The jeans' shell: seams (groove, welt, puckers, sunk cloth) with their stitch rows, pocket mouth, hem."""
    F, H, W, Pm = c.F, c.H, c.W, c.Pm
    z = Pm[:, 2]

    def seam(name, offsets=(), welt_side=1, pucker=0.30, reach=8.5, pitch=13.0, keep=None, groove=0.35, both=False, sink=0.55, seed=51):
        sel, dd, s, ch = F.get(name)
        kp = np.ones(len(sel), np.float32) if keep is None else keep(sel, dd, s, ch).astype(np.float32)
        a = np.abs(dd)
        H[sel] -= kp * groove * gauss(dd, 0.65)
        W[sel] -= kp * (0.40 * gauss(dd, 1.0) + 0.14 * gauss(dd, 4.0))
        c.stain[sel] = np.maximum(c.stain[sel], kp * gauss(dd, 1.1))
        wl = gauss(a - 3.4, 2.2) if both else gauss(np.maximum(dd * welt_side, 0) - 3.4, 2.2) * ss(0.3, 1.5, dd * welt_side)
        H[sel] += kp * 0.40 * wl
        W[sel] += kp * WEAR * 0.34 * wl
        H[sel] -= kp * sink * gauss(a, 8.0)
        c.puckers(sel, s, gauss(a, reach) * kp, pitch, 0.60 * pucker, 0.50 * pucker / 0.30, seed, skew=0.018 * dd)
        for off in offsets:
            c.rows(sel, dd * math.copysign(1, off), s, (abs(off),), keep=kp)
        return sel, dd, s, ch

    # nothing is sewn under the waistband, cargo flap or pocket, but the lines run on; they are covered there
    seam("outseam", (-2.6,), welt_side=-1, pucker=0.36, reach=11.0)
    sel, dd, s, ch = F.get("outseam")                                # sewn down with a second row from the waist to the flap
    c.rows(sel, -dd, s, (7.0,), keep=ss(800, 812, z[sel]))
    seam("inseam", (2.6, 6.2), welt_side=1, pucker=0.36, reach=12.0, seed=53)
    sel, dd, s, ch = seam("rise", (), both=True, pucker=0.26, reach=7.0, seed=55)
    shown = np.where(Pm[sel, 1] > 0, ss(942, 934, z[sel]), 1.0).astype(np.float32)        # the fly covers the front above z .936
    c.rows(sel, np.abs(dd), s, (2.6, 6.4), keep=shown)
    def ended(name, at_start=True):
        return lambda sel, dd, s, ch: ss(F.length(name, ch) - 0.2, F.length(name, ch) - 2.0, s) * (ss(0.2, 2.0, s) if at_start else 1)
    seam("yoke", (2.4, 6.6), welt_side=1, pucker=0.38, reach=10.0, pitch=12.0, seed=57, keep=ended("yoke", False))
    seam("knee_top", (2.4, 6.4), welt_side=1, pucker=0.24, reach=7.0, seed=59, keep=ended("knee_top"))
    seam("knee_low", (-2.4,), welt_side=-1, pucker=0.30, reach=8.0, seed=61,
         keep=lambda sel, dd, s, ch: ss(0.2, 2.0, s) * ss(F.length("knee_low", ch), F.length("knee_low", ch) - 45.0, s))
    seam("knee_back", (2.4, 6.4), welt_side=1, pucker=0.28, reach=8.0, seed=63, keep=ended("knee_back"))

    # front pocket's mouth: turned edge, two rows, pale fold; the bag behind it shaded
    sel, dd, s, ch = F.get("mouth")
    k = np.flatnonzero(c.region[sel] == R["denim"])
    e, q, sk = np.abs(dd[k]), sel[k], s[k]
    c.rows(q, e, sk, (2.4, 8.4))
    W[q] += WEAR * (0.45 * ss(2.2, 0.2, e) * c.patchy(q, 65) + 0.24 * gauss(e - 5.4, 2.0))
    H[q] -= 0.25 * gauss(e - 10.6, 1.0)
    c.puckers(q, sk, ss(11, 7, e) * ss(0.5, 3, e), 11.0, 0.14, 0.20, 66, scale=25.0)
    k = np.flatnonzero(c.region[sel] == R["bag"])
    W[sel[k]] -= 0.30 * np.exp(-np.abs(dd[k]) / 7.0)
    W[c.on("Jeans", R["step"])] = 0.75

    # hem: one row at 15 mm, roped bars under it, the fold worn pale
    sel, dd, s, ch = F.get("hem")
    k = np.flatnonzero(c.region[sel] == R["denim"])
    q, e, sk = sel[k], np.abs(dd[k]), s[k]
    Lh = F.length("hem", ch[k])
    pitch = Lh / np.round(Lh / 10.5)
    bar = np.cos(2 * np.pi * ((sk + e * math.tan(math.radians(32))) / pitch + 0.20 * c.fbm(q, 26.0, 2, 71)))
    bar = np.sign(bar) * np.abs(bar) ** 0.75
    env = ss(15.0, 12.5, e) * ss(0.6, 2.5, e) * c.patchy(q, 72, 30.0, 0.35, 1.3, 0.9)
    H[q] += 0.26 * bar * env
    W[q] += WEAR * (0.40 * bar * env + 0.12 * ss(16, 13, e))
    H[q] -= 0.45 * gauss(e - 17.4, 1.3)                              # the step down off the doubled hem
    W[q] -= 0.16 * gauss(e - 17.6, 1.6)
    W[q] += WEAR * 0.65 * ss(2.4, 0.2, e) * c.patchy(q, 73, 10.0, 0.2, 1.2, 0.85, 0.7)
    c.rows(q, e, sk, (15.4,))
    k = np.flatnonzero(c.region[sel] == R["hem_inside"])
    W[sel[k]] += 0.5 * ss(2.2, 0.2, np.abs(dd[k]))
    c.rows(sel[k], np.abs(dd[k]), s[k], (13.6,))
    # the leg round the cargo pocket and under the flap's top edge: pinched by the seam
    for name, reach_, seed in (("leg_cargo", 16.0, 75), ("leg_flap", 14.0, 77)):
        sel, dd, s, ch = F.get(name)
        a = np.abs(dd)
        c.puckers(sel, s, gauss(a, reach_), 14.0, 0.22, 0.30, seed, scale=35.0)
        W[sel] -= 0.30 * np.exp(-a / 5.0)
        c.stain[sel] = np.maximum(c.stain[sel], 0.9 * gauss(a, 2.2))
    sel, dd, s, ch = F.get("seat_pk")
    a = np.abs(dd)
    c.puckers(sel, s, gauss(a, 11.0), 12.0, 0.15, 0.24, 79, scale=28.0)
    W[sel] -= 0.26 * np.exp(-a / 3.5)
    c.stain[sel] = np.maximum(c.stain[sel], 0.9 * gauss(a, 1.8))


def trims(c, rep):
    """Waistband, fly, back pockets, cargo pockets, flaps and belt loops."""
    F, H, W, Pm, meta = c.F, c.H, c.W, c.Pm, c.meta
    z = Pm[:, 2]
    TAB_MM = 31.1                                                    # from the tab's lower edge to where its rim begins [measured, both ends]
    for name, off, top in (("band_top", 3.2, True), ("band_low", 2.8, False), ("tab_low", 3.0, True), ("tab_low", 2.8, False)):
        sel, dd, s, ch = F.get(name)
        k = np.flatnonzero(np.isin(c.region[sel], (R["band"], R["tab"])))
        q, e, sk = sel[k], np.abs(dd[k]), s[k]
        if name == "tab_low" and top:
            e = TAB_MM + 1.0 - e
        c.rows(q, e, sk, (off,))
        c.puckers(q, sk, gauss(e - 3.0, 6.0), 12.0, 0.13, 0.36, 81)
        worn = ss(1.8, 0.1, e) if top else 0.6 * ss(1.0, 0.1, e)
        W[q] += WEAR * 0.45 * worn * c.patchy(q, 83, amp=0.7)
    W[c.on("Waistband", R["rim"])] += 0.30 * WEAR
    T = c.on("WaistTab")
    x_, zz = Pm[T, 0], z[T]
    c.rows(T, x_, zz, (2.6,))
    W[T] += WEAR * 0.45 * ss(1.4, 0.1, x_)
    # the buttonhole: a keyhole from the button toward the hip, its edges whipped
    B = c.on("Button")
    bx, bz = float(Pm[B, 0].mean()), float(Pm[B, 2].mean())
    up = zz - bz - 0.10 * (x_ - bx)
    slot = np.hypot(np.clip(x_ - (bx - 4), None, 0) + np.clip(x_ - (bx + 18.5), 0, None), up)
    H[T] -= 0.5 * gauss(slot, 0.7)
    ang = np.where(x_ > bx + 18.5, np.arctan2(up, x_ - bx - 18.5) * 1.7, 0.0)
    zig = 0.5 + 0.5 * np.cos(2 * np.pi * (x_ + ang) / 0.95)
    c.thread[T] = np.maximum(c.thread[T], gauss(slot - 1.7, 0.85) * (0.55 + 0.45 * zig))
    W[T] -= 0.9 * gauss(slot, 0.65)
    rep["buttonhole_mm"] = dict(x=round(bx, 1), z=round(bz, 1))

    # ---- fly
    sel, dd, s, ch = F.get("fly_j")
    e = np.abs(dd)
    c.rows(sel, e, s, (2.4, 6.6))
    W[sel] += WEAR * 0.40 * ss(1.3, 0.1, e)
    c.puckers(sel, s, ss(9, 5, e), 12.0, 0.10, 0.20, 85, scale=25.0)
    sel, dd, s, ch = F.get("fly_edge")
    e = np.abs(dd)
    c.rows(sel, e, s, (3.4,))
    W[sel] += WEAR * 0.40 * ss(1.3, 0.1, e)

    # ---- back pockets: the hem at the mouth, two rows round, puckered edges, the middle rubbed pale
    sel, dd, s, ch = F.get("pk_mouth")
    top_e = np.abs(dd)
    c.rows(sel, top_e, s, (2.4, 14.0))
    H[sel] -= 0.22 * gauss(top_e - 15.6, 1.0)
    W[sel] += WEAR * (0.50 * ss(1.8, 0.1, top_e) * c.patchy(sel, 87) + 0.22 * ss(15.0, 12.0, top_e))
    sel, dd, s, ch = F.get("pk_edge")
    e = np.abs(dd)
    c.rows(sel, e, s, (2.2, 6.4))
    c.puckers(sel, s, gauss(e - 3.5, 7.5), 12.0, 0.21, 0.52, 88, skew=0.02 * e, scale=26.0)
    W[sel] += WEAR * (0.45 * ss(1.4, 0.1, e) + 0.26 * gauss(e - 4.3, 1.6) - 0.20 * gauss(e - 8.2, 1.6) + 0.22 * ss(16, 42, e) * ss(14, 40, top_e))
    W[sel[c.region[sel] == R["pocket_wall"]]] = 0.6

    # ---- cargo pocket: the pleat's folds, rows along the edge, the pleat and its hem
    sel, dd, s, ch = F.get("cargo_edge")
    k = np.flatnonzero(c.region[sel] == R["cargo"])
    q, e, sk = sel[k], np.abs(dd[k]), s[k]
    c.rows(q, e, sk, (2.6,))
    W[q] += WEAR * (0.50 * ss(1.8, 0.1, e) * c.patchy(q, 91, mid=0.85) + 0.16 * gauss(e - 4.5, 2.5) - 0.20 * gauss(e - 8.5, 2.0))
    c.puckers(q, sk, gauss(e - 3.0, 7.0), 10.5, 0.15, 0.42, 92, scale=24.0)
    C = c.on("CargoPockets", R["cargo"])
    u, v = c.ca[C], c.cb[C]
    bottom = meta["cargo"]["bottom_v"]
    e = meta["cargo"]["pleat_col"] - np.abs(u)                        # in from the pleat's folded edge
    kp = ss(bottom - 4, bottom - 12, v)
    c.rows(C, e, v, (2.6,), keep=kp)
    W[C] += WEAR * 0.45 * gauss(e - 0.3, 1.1) * kp - 0.28 * gauss(e + 2.4, 2.0) * kp
    inside = ss(-0.2, 1.2, e)
    hem_v = 78.0 * bottom / 227.5                                    # the pleat's own hem (create_y2k_trims.panel_h)
    c.rows(C, hem_v - v, u, (3.4,), keep=inside * ss(2.5, 4.5, e))
    W[C] += WEAR * 0.40 * gauss(hem_v - v - 0.4, 1.0) * inside - 0.22 * gauss(v - hem_v - 1.8, 1.8) * inside
    sel, dd, s, ch = F.get("cargo_seam")
    e = np.abs(dd)
    c.rows(sel, e, s, (1.5,), pitch=4.0, width=1.0)
    W[sel] += WEAR * 0.25 * ss(0.9, 0.1, e)

    # ---- flap: a row in the groove of its turned edge, one near the rim, two along the top, bar tacks
    sel, dd, s, ch = F.get("flap_edge")
    e = np.abs(dd)
    c.rows(sel, e, s, (2.6, 8.4))
    W[sel] += WEAR * (0.62 * ss(2.0, 0.2, e) * c.patchy(sel, 95, 11.0, 0.2, 1.25, 0.9) + 0.20 * ss(10, 6, e) - 0.26 * gauss(e - 11.0, 1.8))
    c.puckers(sel, s, gauss(e - 6, 6.0), 10.0, 0.13, 0.36, 96, scale=24.0)
    L_ = c.on("CargoFlaps", R["flap"])
    u, v = c.ca[L_], c.cb[L_]
    c.rows(L_, v, u, (3.2, 14.0))
    W[L_] += WEAR * (0.30 * ss(1.6, 0.2, v) + 0.16 * ss(13, 10, v) - 0.20 * gauss(v - 16.0, 1.6))
    W[c.on("CargoFlaps", R["flap_edge"])] += 0.35 * WEAR
    half = meta["flap"]["half_top"]

    def bartack(sel, a_, b_, la, lb, pitch=0.9):
        """A dense zigzag bar: a_ along it (-la..la mm), b_ across (-lb..lb)."""
        m_ = ss(la, la - 0.6, np.abs(a_)) * ss(lb, lb - 0.5, np.abs(b_))
        c.thread[sel] = np.maximum(c.thread[sel], m_ * (0.8 + 0.2 * np.cos(2 * np.pi * (a_ + 0.25 * b_) / pitch)))
        H[sel] += 0.18 * m_
    for side in (-1, 1):
        bartack(L_, v - 9.0, u - side * (half - 4.5), 6.5, 1.3)
        bartack(C, c.cb[C] - 70.0, c.ca[C] - side * (meta["cargo"]["half"] - 5.0), 5.5, 1.3)

    # ---- belt loops
    for name in ("FrontLoops", "SideLoops", "BackLoop"):
        s_ = c.on(name)
        x_, l_ = c.cb[s_], c.ca[s_]
        total = meta["loop_" + name][0]
        c.rows(s_, 6.0 - np.abs(x_), l_, (2.2,), pitch=4.0, width=1.1)
        W[s_] += WEAR * (0.50 * ss(1.2, 0.2, 6.0 - np.abs(x_)) + 0.10 * gauss(x_, 1.2) + 0.22 * c.fbm(s_, 7.0, 2, 98))
        for at_ in (3.4, total - 4.2):
            bartack(s_, x_, l_ - at_, 5.4, 1.2)


def denim_cloth(c, rep):
    """The weave itself, and the wash turned into tone."""
    D, H, W = c.D, c.H, c.W
    back_side = np.isin(c.group[D], [G[g] for g in ("hem_inside", "band_inside", "flap_inside")])
    dh = source("polyhaven_denim_fabric_06/denim_fabric_06_disp_2k.png", 1)
    dc = source("polyhaven_denim_fabric_06/denim_fabric_06_diff_2k.jpg", 1, "rgb")
    dr = source("polyhaven_denim_fabric_06/denim_fabric_06_rough_2k.jpg", 1)
    amp = tl.tile_slope_amplitude(dh, DENIM_MM, TILT["denim"])
    tw, slub = c.at(dh, DENIM_MM, D, True), c.at(dc, DENIM_MM, D, True)
    H[D] += amp * tw * np.where(back_side, 0.6, 1.0)
    w = np.clip(W[D], -0.40, 1.22)
    bell = gauss(w - 0.55, 0.45)                                     # the weave shows most half-way through fading
    tn = (TONE["dark"] + (TONE["faded"] - TONE["dark"]) * w) * (1 + (0.034 + 0.026 * bell) * np.clip(tw, -2.2, 2.2)
                                                               + (0.030 + 0.020 * bell) * np.clip(slub, -2.5, 3.0))
    c.rough[D] = ROUGH["denim"] - 0.04 * np.clip(w, 0, 1) + 0.03 * np.clip(c.at(dr, DENIM_MM, D, True), -2, 2)
    q = np.clip(1.15 * w - 0.40 + 0.45 * c.fbm(D, 34.0, 3, 61), -0.7, 1.0) + 0.7 * np.clip(c.stain[D], 0, 1)
    c.cast[D, 0], c.cast[D, 2] = 1 + CAST * q, 1 - CAST * q
    tn *= 1 - 0.15 * np.clip(c.stain[D], 0, 1)                       # along stitching the cloth keeps its dye and soils [sheet: 85 75 70 beside the thread]
    c.tone[D] = np.where(back_side, (0.70 + 0.10 * w) * (1 + 0.03 * np.clip(slub, -2.5, 3.0)), tn)
    rep["denim"] = dict(amplitude_mm_per_sd=round(float(amp), 4), texels=len(D),
                        wash_percentiles={str(p_): round(float(np.percentile(W[D], p_)), 2) for p_ in (5, 25, 50, 75, 95)})


def hardware(c, rep):
    grain = c.grain = source("polyhaven_leather_white/leather_white_disp_2k.png", 1)
    c.grain_amp = tl.tile_slope_amplitude(grain, GRAIN_MM, 1.0)
    A = c.on("Patch")
    sel, dd, s, ch = c.F.get("patch")
    e = np.full(c.n, 99.0, np.float32)
    e[sel] = np.abs(dd)
    c.H[A] = c.grain_amp * TILT["patch"] * c.at(grain, GRAIN_MM, A)
    c.tone[A] = TONE["patch"] * (1 + 0.05 * c.fbm(A, 14.0, 3, 101) + 0.02 * c.fbm(A, 2.5, 2, 102))
    c.tone[A] += -0.16 * ss(2.2, 0.1, e[A]) - 0.05 * gauss(e[A] - 3.5, 0.45)
    c.H[A] -= 0.22 * gauss(e[A] - 3.5, 0.45) + 0.10 * ss(0.8, 0.0, e[A])
    c.rough[A] = ROUGH["patch"]
    c.dye[A] = "Leather_Tertiary"
    ends, sides = np.minimum(c.ca[sel], 7 - c.ca[sel]) * 8.2, np.minimum(c.cb[sel], 3 - c.cb[sel]) * 7.8         # mm from the face's edges
    c.rows(sel, np.abs(dd), s, (2.3,), pitch=3.4, width=0.9)
    corner = ss(0.3, 0.8, np.abs(ends - sides))                      # no stitch across a corner's mitre, where the edges' lines meet
    c.thread[sel], c.hole[sel] = c.thread[sel] * corner, c.hole[sel] * corner
    B = c.groups("badge")                                            # the lettering, burned in (plan 19.2)
    X, Y, where = tl.arc_frame(c.umm[B], c.vmm[B], np.abs(c.cb[B] - 1.5) < 0.05, c.ca[B], c.cb[B])
    ink, deep, scorch = tl.decal(BADGE_ART, BADGE_PX, X, Y)          # bowed in the map as it lies round the hip: it bends along
    ink = ink * np.clip(0.95 + 0.10 * c.fbm(B, 1.6, 2, 107), 0.78, 1.0)
    c.tone[B] = np.maximum(c.tone[B] - 0.20 * scorch * (1 - ink), 0.3) * (1 - ink) + BURN * (1 + 0.12 * c.fbm(B, 1.1, 2, 108)) * ink
    c.cast[B] *= 1 - np.outer(np.maximum(ink, 0.35 * scorch), np.float32([0.0, 0.13, 0.27]))
    c.H[B] -= 0.17 * deep
    c.rough[B] = np.clip(c.rough[B] + 0.14 * ink, 0, 1)
    rep["badge"] = dict(texels=len(B), burned_percent=round(100 * float((ink > 0.5).mean()), 1), px_per_mm=round(float(c.tpmm[B].mean()), 2), **where)
    M_ = c.groups("metal")
    c.tone[M_] = TONE["metal"] * (1 + 0.05 * c.fbm(M_, 1.6, 2, 104)) - 0.10 * ss(0.0, -0.06, c.conv[M_, 0])
    c.rough[M_] = ROUGH["metal"] + 0.10 * c.fbm(M_, 1.0, 2, 105) + 0.15 * (1 - c.ao[M_])
    c.metal[M_] = 1.0
    c.H[M_] = 0.02 * c.fbm(M_, 0.9, 2, 106)
    c.dye[M_] = "Metal_Primary"


def sneakers(c, rep):
    F, H, tone, rough, dye, Pm = c.F, c.H, c.tone, c.rough, c.dye, c.Pm
    z = Pm[:, 2]
    # white leather: toe, straps, tab
    s_ = c.groups("white")
    H[s_] = c.grain_amp * TILT["white"] * c.at(c.grain, GRAIN_MM, s_)
    crease = tl.fbm(Pm[s_] * np.array([0.5, 1.6, 1.0], np.float32), 9.0, 2, 111)
    H[s_] += 0.05 * crease
    tone[s_] = TONE["white"] * (1 + 0.010 * c.fbm(s_, 12.0, 2, 112)) - 0.012 * np.clip(-crease, 0, 1)
    rough[s_] = ROUGH["white"] + 0.03 * c.fbm(s_, 3.0, 2, 113)
    dye[s_] = "Leather_Primary"
    for name, off in (("strap", 1.7), ("stub", 1.5), ("toe", 2.0)):
        sel, dd, s, ch = F.get(name)
        k = np.flatnonzero(np.isin(c.region[sel], (R["strap"], R["stub"], R["toe"])))
        e = np.abs(dd[k])
        tone[sel[k]] -= 0.05 * ss(1.0, 0.0, e)
        if name != "toe":
            c.rows(sel[k], e, s[k], (off,), pitch=2.6, width=0.75)
    # suede, with its raw edges
    sd = source("ambientcg_leather039/maps/Leather039_2K-JPG_Displacement.jpg", 1)
    sc_ = source("ambientcg_leather039/maps/Leather039_2K-JPG_Color.jpg", 1, "rgb")
    s_ = np.flatnonzero(np.isin(c.group, [G["suede"], G["step"], G["under"]]) & (c.piece == PI["SneakerUpper"]))
    q = Pm[s_]
    nap = tl.fbm(q + 6.0 * np.stack([tl.fbm(q, 16.0, 2, 114 + k) for k in range(3)], 1), 20.0, 3, 118)
    H[s_] = tl.tile_slope_amplitude(sd, SUEDE_MM, TILT["suede"]) * c.at(sd, SUEDE_MM, s_)
    edge_ = np.isin(c.region[s_], (R["sstep"], R["under"]))
    tone[s_] = np.where(edge_, TONE["step"], TONE["suede"]) * (1 + 0.055 * nap + 0.030 * np.clip(c.at(sc_, SUEDE_MM, s_), -2.5, 2.5)
                                                              + 0.012 * np.clip(c.at(sd, SUEDE_MM, s_), -2, 2))
    rough[s_] = ROUGH["suede"] + 0.03 * nap
    dye[s_] = "Leather_Secondary"
    sel, dd, s, ch = F.get("suede")
    k = np.flatnonzero(c.region[sel] == R["suede"])
    e = np.abs(dd[k])
    tone[sel[k]] -= 0.08 * ss(1.1, 0.0, e)
    c.rows(sel[k], e, s[k], (2.4,), pitch=2.8, width=0.8)
    # punched eyelets where the laces go in
    U = c.on("SneakerUpper", R["suede"])
    dm = np.full(len(U), 99.0, np.float32)
    for q_ in np.array(c.meta["lace_ends"], np.float32) * 1000:
        dm = np.minimum(dm, np.linalg.norm(Pm[U] - q_, axis=1))
    H[U] += 0.22 * gauss(dm - 4.6, 0.7) - 0.45 * ss(4.2, 3.0, dm)
    tone[U] -= 0.10 * gauss(dm - 4.0, 0.8) + 0.45 * ss(3.9, 2.9, dm)
    # mesh and tongue: an air mesh of round holes; the collar's lining
    for name, pitch, r_, reg, tn in (("mesh", 2.1, 0.62, R["mesh"], TONE["mesh"]), ("tongue", 1.8, 0.50, R["tongue"], TONE["tongue"])):
        s_ = c.on("SneakerUpper", reg)
        x_, y_ = c.umm[s_], c.vmm[s_]
        ry = pitch * math.sqrt(3) / 2
        best = np.full(len(s_), 99.0, np.float32)
        j0 = np.round(y_ / ry)
        for dj in (-1, 0, 1):
            j = j0 + dj
            off = np.mod(j, 2) * pitch / 2
            i0 = np.round((x_ - off) / pitch)
            best = np.minimum(best, np.hypot(x_ - i0 * pitch - off, y_ - j * ry))
        h_ = ss(r_ + 0.30, r_ - 0.25, best)
        knit = np.cos(2 * np.pi * (x_ + y_) / 0.9) * np.cos(2 * np.pi * (x_ - y_) / 0.9)
        H[s_] = -0.28 * h_ + 0.03 * knit * (1 - h_)
        tone[s_] = tn * (1 - 0.20 * h_ + 0.02 * knit * (1 - h_)) * (1 + 0.015 * c.fbm(s_, 9.0, 2, 121))
        rough[s_] = ROUGH["mesh"]
        sel, dd, s, ch = F.get(name)
        c.rows(sel, np.abs(dd), s, (2.2,), pitch=2.8, width=0.8)
    s_ = c.on("SneakerUpper", R["collar"])
    knit = np.cos(2 * np.pi * c.umm[s_] / 1.1) * np.cos(2 * np.pi * c.vmm[s_] / 1.1)
    H[s_] = 0.05 * knit
    tone[s_] = TONE["collar"] * (1 + 0.02 * knit + 0.015 * c.fbm(s_, 8.0, 2, 122))
    rough[s_] = ROUGH["mesh"]
    sel, dd, s, ch = F.get("collar")
    c.rows(sel, np.abs(dd), s, (2.2,), pitch=2.8, width=0.8)
    # laces: flat cotton, a herringbone; the edges roll under
    s_ = c.on("SneakerLaces")
    half_w = float(np.percentile(np.abs(c.cb[s_]), 99))
    s1, x1 = c.ca[s_], c.cb[s_]
    braid = np.where(x1 >= 0, 0.5 + 0.5 * np.cos(2 * np.pi * (s1 + x1) / 1.9), 0.5 + 0.5 * np.cos(2 * np.pi * (s1 - x1) / 1.9)) ** 0.8
    roll = ss(half_w, half_w * 0.6, np.abs(x1))
    H[s_] = 0.11 * braid * roll - 0.10 * gauss(x1, 0.5)
    tone[s_] = TONE["laces"] * (0.90 + 0.10 * braid) * (1 + 0.03 * c.fbm(s_, 0.9, 2, 124))
    rough[s_] = ROUGH["laces"]
    rep["laces"] = dict(half_width_mm=round(half_w, 2), strands=len(c.meta["laces"]))
    # soles: rubber; ridges a little cleaner, valleys and the foot of the wall a little dirtier
    rub = source("ambientcg_Rubber004/Rubber004_2K-PNG_Displacement.png", 1)
    s_ = c.on("SneakerSole")
    rmic = c.at(rub, RUBBER_MM, s_)
    H[s_] = tl.tile_slope_amplitude(rub, RUBBER_MM, TILT["rubber"]) * rmic
    tn = np.full(len(s_), TONE["midsole"], np.float32)
    tn[c.region[s_] == R["outsole"]] = TONE["outsole"]
    tn[c.group[s_] == G["outsole"]] = TONE["tread"]
    tn[np.isin(c.group[s_], [G["footbed"], G["inside"]])] = TONE["footbed"]
    dirt = ss(26, 4, z[s_]) * np.clip(0.5 + 0.8 * c.fbm(s_, 22.0, 3, 131), 0, 1.3)
    scuff = gauss(tl.fbm(Pm[s_] * np.array([1, 0.35, 2.2], np.float32), 16.0, 2, 132), 0.05) * ss(0.1, 0.5, c.fbm(s_, 30.0, 2, 133))
    mid = c.region[s_] == R["midsole"]
    tone[s_] = tn * (1 + 0.012 * np.clip(rmic, -2, 2) + 0.02 * c.fbm(s_, 18.0, 2, 134)) \
        + mid * (0.035 * np.tanh(c.conv[s_, 1] / 0.5) + 0.02 * np.tanh(c.conv[s_, 0] / 0.12)) - 0.07 * dirt - 0.03 * scuff
    rough[s_] = ROUGH["rubber"] + 0.03 * c.fbm(s_, 10.0, 2, 135)
    sel, dd, s, ch = F.get("mid_top")
    e = np.abs(dd)
    H[sel] -= 0.22 * gauss(e - 3.0, 0.5)
    tone[sel] -= 0.06 * gauss(e - 3.0, 0.5)
    sel, dd, s, ch = F.get("mid_low")
    e = np.abs(dd)
    k = c.region[sel] == R["midsole"]
    H[sel] -= 0.28 * gauss(e - 1.6, 0.55) * k
    tone[sel] -= 0.10 * gauss(e - 1.2, 0.8) * k
    # the tread: lugs round the rim, diamonds between
    sel, dd, s, ch = F.get("tread")
    k = np.flatnonzero(c.group[sel] == G["outsole"])
    tsel, e, s1 = sel[k], np.abs(dd[k]), s[k]
    x_, y_ = Pm[tsel, 0], Pm[tsel, 1]
    Lt = max(q["length_mm"] for q in c.meta["chains"]["tread"])
    pl = Lt / round(Lt / 14.5)
    f_ = np.abs(s1 / pl - np.round(s1 / pl)) * pl                    # mm from a notch between rim lugs
    notch = ss(1.9, 1.0, f_) * ss(2.0, 3.5, e) * ss(17.0, 15.0, e)
    px = 15.0
    a_, b_ = (x_ * 1.15 + y_) / px, (x_ * 1.15 - y_) / px
    fa, fb = np.abs(a_ - np.round(a_)) * px * 0.7, np.abs(b_ - np.round(b_)) * px * 0.7
    lattice = np.maximum(ss(1.8, 0.9, fa), ss(1.8, 0.9, fb)) * ss(17.5, 19.0, e)
    ribs = (0.5 + 0.5 * np.cos(2 * np.pi * (x_ * 0.5 + y_) / 3.4)) * (1 - lattice) * ss(18.5, 21.0, e)
    cut = np.maximum(np.maximum(notch, lattice), gauss(e - 16.8, 1.3))
    H[tsel] += 0.10 * ribs - 0.9 * cut
    tone[tsel] = tone[tsel] * (1 - 0.16 * cut) - 0.03 * (1 - ribs) * ss(18.5, 21.0, e) * (1 - lattice)
    rep["tread"] = dict(rim_lugs=int(round(Lt / 14.5)), outline_mm=round(Lt, 1))


def compose(d, meta):
    t0 = time.time()
    rep = {"wear": WEAR}
    c = Canvas(d, meta)
    c.D = c.groups("denim", "bag", "hem_inside", "band_inside", "flap_inside", "covered")
    c.dye[c.D] = "Cloth_Primary"
    for step in (wash_and_folds, shell_seams, trims, denim_cloth, hardware, sneakers):
        step(c, rep)
        log(f"  {step.__name__} {time.time() - t0:.0f} s")
    n, P, idx, piece, group, ao, H, tone, dye, thread = c.n, c.P, c.idx, c.piece, c.group, c.ao, c.H, c.tone, c.dye, c.thread

    def steps(where=False):
        st = tl.height_steps(SIZE, idx, H, P)
        if where and len(st):
            log("  steps from (mm)", c.Pm[st].min(0).round(1).tolist(), "to", c.Pm[st].max(0).round(1).tolist())
            cells, count = np.unique(np.round(c.Pm[st] / 25).astype(int) * 25, axis=0, return_counts=True)
            log("  steps near (mm)", [(cells[i].tolist(), int(count[i])) for i in np.argsort(-count)[:14]])
        return {PIECES[p_][4:]: int((piece[st] == p_).sum()) for p_ in range(len(PIECES)) if (piece[st] == p_).any()}
    rep["height_steps_without_stitching"] = steps(True)
    H += THREAD["height"] * thread - 0.09 * c.hole
    is_d = np.zeros(n, bool)
    is_d[c.D] = True
    sewn = is_d | (piece == PI["Patch"])
    tc = thread > 0.40
    k = np.flatnonzero(tc & sewn)
    tone[k] = TONE["thread"] * (0.86 + 0.14 * thread[k]) * (1 + 0.04 * c.fbm(k, 5.0, 2, 141))
    dye[k] = "Cloth_Tertiary"
    c.cast[k] = 1.0                                                  # thread
    tone += 0.05 * thread * ~sewn * (group != G["white"])
    tone -= np.where(is_d, 0.16, 0.10) * c.hole * ~tc
    rough = np.where(thread > 0.3, np.minimum(c.rough, ROUGH["thread"]), c.rough)
    rep["stitch_texels"] = int(tc.sum())
    occl = np.where(c.metal > 0.5, 0.45, np.where(is_d, 0.68, 0.62)).astype(np.float32)
    tone = np.clip(tone * (1 - occl * (1 - ao)), 0.02, 1).astype(np.float32)
    rough = np.clip(rough, 0.08, 1).astype(np.float32)
    tl.check_finite(height=H, tone=tone, roughness=rough)
    nrm = tl.height_to_normal(SIZE, idx, H, P, 1 / (c.tpmm * 1000))
    tilt = tl.tilt_degrees(nrm)
    rep["nm_tilt_deg"] = {g: round(float(tilt[group == G[g]].mean()), 2) for g in GROUPS if (group == G[g]).any()}
    rep["height_steps"] = steps()
    colours = {k_: [round(float(v_), 4) for v_ in np.clip(tl.lin(np.array(q) / 255) / tl.cone_weight(tl.CONES[k_]), 0, 1)] for k_, q in FULL.items()}
    rep["colours_linear"], rep["colours_at_tone_1_srgb"] = colours, {k_: list(v) for k_, v in FULL.items()}
    hidden = np.isin(group, [G[g] for g in ("covered", "footbed", "inside", "under", "hem_inside", "band_inside", "flap_inside")])
    rep["regions"] = {}
    for k_, q in FULL.items():
        m = (dye == k_) & ~hidden
        rep["regions"][k_] = dict(texels=int((dye == k_).sum()), bm_mean_srgb=round(float(tone[m].mean()), 3),
                                  lit_mean_srgb=[round(float(v_) * 255) for v_ in tl.srgb(tl.lin(tone[m]).mean() * tl.lin(np.array(q) / 255))],
                                  roughness_mean=round(float(rough[m].mean()), 3))
    rep["undyed_texels"] = int((~np.isin(dye, list(tl.CONES))).sum())
    sat = (c.cast.max(1) - c.cast.min(1)) / c.cast.max(1)
    rep["bm_cast"] = dict(mean_saturation_denim=round(float(sat[c.D].mean()), 4), most=round(float(sat.max()), 4))
    log(f"  normals {time.time() - t0:.0f} s, tilt {rep['nm_tilt_deg']}, steps {rep['height_steps_without_stitching']}")
    atlas = tl.Atlas(SIZE, idx, 24)
    block = 160
    clear = atlas.clear_block(block) or tl.free_block(SIZE, idx, block, 24)
    if clear is None:
        raise RuntimeError(f"no free {block} px block for the cut-out shader's see-through area")
    rep["clear_block_px"] = dict(x=clear[0], y_from_bottom=clear[1], size=block, percent=round(100 * block * block / SIZE ** 2, 3))
    maps = tl.encode_maps(atlas, tone, nrm, rough, c.metal, dye, clear, "Cloth_Secondary", block, cast=c.cast)
    preview = tl.preview_maps(atlas, tone, nrm, dye, colours, cast=c.cast, as_built=True)         # as the game shows the built BM
    preview["albedo_srgb"] = tl.preview_maps(atlas, tone, nrm, dye, colours, cast=c.cast)["albedo"]       # as BM's tones were meant
    preview["pm"] = maps["PM"]
    log(f"  maps {time.time() - t0:.0f} s")
    return maps, preview, colours, rep


def main():
    data = load_bake()
    meta = json.loads(str(data["meta"]))
    if "bake-only" in OPTS:
        log("meta", json.dumps(meta))
        return
    log("compose, wear", WEAR)
    maps, preview, colours, rep = compose(data, meta)
    folder = OUT or PROJECT / "art/textures"
    folder.mkdir(parents=True, exist_ok=True)
    draft = "preview-only" in OPTS                                    # previews and a report beside them, no maps
    for kind, arr in preview.items():
        tl.write_png((OUT or CACHE) / f"preview_{kind}.png", arr)
    if not draft:
        for kind, arr in maps.items():
            tl.write_png(folder / f"{kind}.png", arr)
            log("wrote", folder / f"{kind}.png")
        mat_path = PROJECT / "art/material.json"
        material = json.loads(mat_path.read_text(encoding="utf-8"))
        material["colors"] = colours
        (OUT / "material.json" if OUT else mat_path).write_text(json.dumps(material, indent=2) + "\n", encoding="utf-8")
        rep["chains"] = meta["chains"]
    report = OUT / "texture-report.json" if OUT else CACHE / "texture-report.json" if draft else REPORT
    report.write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8")
    rep.pop("chains", None)
    log("report", json.dumps(rep))


if __name__ == "__main__":
    main()
