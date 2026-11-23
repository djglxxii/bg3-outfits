"""Aerobics Instructor Outfit, stage 6: the footwear item's BM, NM, PM and MSK at 2048 on the stage-5 UVs
(tools/uv_aerobics_footwear.py). Plan: projects/aerobics/review/stage1-plan.md §5, §12.2.

Run headless on the workbench. It never saves the .blend:
  tools\\bin\\blender.cmd --background reference\\game\\workbench\\aerobics.blend --python-exit-code 1 \\
      --python tools\\texture_aerobics_footwear.py -- [--rebake] [--knit=fine|worsted|chunky] [--knit-tilt=<deg>] \\
      [--out=<dir>]

The garment-independent steps are texlib's (.claude/skills/bg3-outfit-blender/scripts/texlib.py, walk-through in
references/texturing.md); tools/texture_dorothy_boots.py is the model for the shoe. What is here is what only this
item has (the sole's station x profile grid, the flat laces' rings, the warmer's column x row grid, the overlay's
loose step wall, the tongue's rim and tag) and the material recipes.

1. Bake, cached in reference/game/workbench/build-aerobics-footwear-tex/bake.npz (redone when the workbench is newer
   than the cache, or with --rebake). Left halves only: the right shoe and warmer share their UVs (stage 5).
   - Every texel gets the rest position, corner normal, piece, UV group and region of the face it lies on.
   - Coordinates per part: round the sole (mm) and the profile point (0..12) on the sidewall; along each lace (mm)
     and across it (mm); on the warmer the grid column (0..80, a knit tube keeps its wale count round the leg, so
     the knit follows the columns) and the arc length down the column (mm), so rows run on through the rolls.
   - Lines, measured in 3D (distance and arc length): the overlay's top edge (where its loose step wall meets it),
     the step's foot on the upper, the eyestays' outlines, the padded tongue's rim seam and the tag's outline;
     on the underside the distance to the outsole's edge.
   - Cycles AO at 2048 (4 cm rays; the warmer shades the shoe under its hem, as they move together).
2. Compose height (mm), tone, roughness, metalness and dye channel per texel; height becomes a tangent-space
   normal from 3D distances between neighbouring texels.
3. Write projects/aerobics-footwear/art/textures/{BM,NM,PM,MSK}.png, art/material.json (shader, normal encoding,
   masks, default colours) and projects/aerobics/review/stage6-footwear-texture-report.json; the preview albedo and
   normal go to the cache folder. --out=<dir> writes all of it to <dir> instead (candidates).

Dye channels (plan §5.4): Cloth_Primary the warmers (the leotard's Heartwarder pink, fixed, so they match it);
Cloth_Secondary the laces; Leather_Primary the upper, eyestays and padded tongue; Leather_Secondary the cupsole,
outsole and the tongue's tag (the user's pick, 2026-11-23); Metal_Primary the eyelets [mine]. Every amplitude, pitch
and tone below is mine unless marked, matched by eye to the sheet's sneaker and leg-warmer tiles
(projects/aerobics-leotard/art/source/reference/aerobics-turnaround.png).
"""
import json
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import texlib as tl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPTS = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in ARGS if a.startswith("--"))
SLUG = "aerobics-footwear"
PROJECT = ROOT / "projects" / SLUG
REVIEW = ROOT / "projects/aerobics/review"
UV_REPORT = REVIEW / "stage5-footwear-uv.json"
REPORT = REVIEW / "stage6-footwear-texture-report.json"
CACHE = ROOT / "reference/game/workbench/build-aerobics-footwear-tex"
CC0 = ROOT / "reference/cc0"
WORKBENCH = Path(bpy.data.filepath)
OUT = Path(OPTS["out"]).resolve() if "out" in OPTS else None

SIZE, AO_SIZE, AO_DISTANCE, AO_SAMPLES = 2048, 2048, 0.04, 128
COLLECTION = "AER_Footwear"
PIECES = ["AER_SneakerUpper", "AER_SneakerSole", "AER_SneakerFacings", "AER_SneakerEyelets", "AER_SneakerLaces",
          "AER_SneakerTongue", "AER_LegWarmer"]
UPPER, SOLE, FACINGS, EYELETS, LACES, TONGUE, WARMER = range(len(PIECES))
GROUPS = ["leather", "sole", "tread", "footbed", "metal", "laces", "knit", "hidden"]   # uv_aerobics_footwear
G = {g: i for i, g in enumerate(GROUPS)}
REG = dict(upper=1, overlay=2, step=3, collar=4, cupsole=5, groove=6, outsole=7, footbed=8, eyestay=9, tag=10,
           eyelet=11, lace=12, rolls=13, cuff=14, top=15, bottom=16, tongue=17)          # create_aerobics_*.REGIONS
# create_aerobics_sneakers: the sole profile's 13 points (12 spans tagged PROFILE_BANDS), EDGE_OUT the lip's outermost
# point; the flat lace's section (out, side) and half-width
K_SOLE, EDGE_OUT = 13, 4
SOLE_BANDS = [REG["cupsole"]] * 5 + [REG["groove"]] * 2 + [REG["cupsole"]] + [REG["outsole"]] * 4
LACE_SECTION = ((1.0, 0.0), (1.0, 0.55), (0.55, 1.0), (-0.55, 1.0), (-1.0, 0.55), (-1.0, 0.0), (-1.0, -0.55),
                (-0.55, -1.0), (0.55, -1.0), (1.0, -0.55))
LACE_SIDES, LACE_W_MM = len(LACE_SECTION), 2.2
WARMER_COLS = 80                                   # create_aerobics_legwarmers.COLS; column 0 at the back
LINE = dict(none=0, step_top=1, step_foot=2, facing=3, rim=4, tag=5)

# Default colours, sRGB, solved per channel so that base colour x dye matches on average (texlib.solve_dye_colours).
# The whites are set against Derethee's cream whites, (0.906, 0.871, 0.835) on near-white BM 0.975, which look right
# in game (tools/texture_dorothy_outfit.py); the sneaker's is neutral. The soles' off-white is the user's (plan §5.4).
# The eyelets' silver is Derethee's (Metal_Primary 0.712, 0.702, 0.712).
TARGET = {"Leather_Primary": (0.90, 0.895, 0.88), "Leather_Secondary": (0.88, 0.86, 0.82),
          "Cloth_Secondary": (0.90, 0.895, 0.88), "Metal_Primary": (0.712, 0.702, 0.712)}
# The warmers wear the leotard's default (the Faerun Colors mod's Heartwarder dye, texture_aerobics_leotard.DYE_FIXED)
# on the leotard's cloth tone, so the pinks match.
DYE_FIXED = {"Cloth_Primary": [1.0, 0.5205047, 0.62460566]}
TONE = dict(leather=0.97, edge=0.90, cupsole=0.96, groove=0.80, outsole=0.80, footbed=0.55, lace=0.96, tag=0.95,
            metal=0.92, knit=0.95)
# Roughness (plan §5.1): leather 0.55 [doc], rubber 0.86 [doc], laces 0.75, knit 0.73 [doc]; the overlay's painted
# edge, the outsole and the tag are mine.
ROUGH = dict(leather=0.55, edge=0.45, cupsole=0.86, outsole=0.88, footbed=0.90, lace=0.75, tag=0.82, metal=0.32,
             knit=0.73, thread=0.62)
GRAIN_MM, RUBBER_MM = 300.0, 75.0                  # leather_white and Rubber004 tiles (art/source/cc0-materials.md)
GRAIN_TILT = 2.5                                   # deg; leather_red_03 measures 2.1, Derethee's boots wear 3.0
# The warmers' knit (plan §12.2: a candidates sheet first). Wales follow the grid columns, rows the arc length.
# - fine: ambientCG Fabric031 (stocking stitch, ~410 wales x 293 rows a tile [measured, FFT]) drawn so its stitches
#   are a fine machine knit's, ~1.15 x 1.6 mm (a 470 mm tile), with broad procedural 1x1 ribs ~7 mm apart.
# - worsted: procedural knit Vs, one wale per column (80 round the leg, ~4.5 mm at the cuff), rows 3.4 mm, a 1x1
#   rib (knit wales stand, purl wales sink), Fabric031 at its fine size on top for the yarn's irregularity.
# - chunky: the same at 56 wales (~6.5 mm) and 4.8 mm rows, a bulky hand knit.
# tilt: the knit's mean NM slope (deg), reached by scaling its height; the leotard's jersey wears 6, Skirbie's Dolphin
# Shorts' knit 5.8 (third-party-mod-study.md); a bulky rib is deeper.
KNITS = {"fine": dict(kind="scan", tile_mm=470.0, rib_mm=7.0, rib_share=0.5, tilt=7.0),
         "worsted": dict(kind="proc", wales=80, row_mm=3.4, rib_share=0.45, tilt=11.0),
         "chunky": dict(kind="proc", wales=56, row_mm=4.8, rib_share=0.45, tilt=12.0)}
KNIT_NAME = OPTS.get("knit", "worsted")
KNIT = dict(KNITS[KNIT_NAME], name=KNIT_NAME)
if "knit-tilt" in OPTS:
    KNIT["tilt"] = float(OPTS["knit-tilt"])


def log(*a):
    print("OUT", *a, flush=True)


# ----------------------------------------------------------------------------------------------- bake

def check_collection():
    coll = bpy.data.collections.get(COLLECTION)
    names = sorted(o.name for o in coll.all_objects if o.type == "MESH") if coll else []
    if names != sorted(PIECES):
        raise RuntimeError(f"{COLLECTION} holds {names}; this script's piece list is {sorted(PIECES)}")


def face_verts(m, f):
    return m["lv"][m["ls"][f]:m["ls"][f] + m["lt"][f]]


def sole_corners(m, tris):
    """Per triangle corner: arc length round the sole at the lip (mm) and profile point k (0..12), side faces only."""
    span = K_SOLE - 1
    band = np.array(SOLE_BANDS)
    R = 0
    while (R + 1) * span <= m["nl"] and (m["region"][R * span:(R + 1) * span] == band).all():
        R += 1
    n_side = R * span
    for f in (0, (R - 1) * span + 3):                              # spot-check the station x span order
        j, k = divmod(f, span)
        want = {j * K_SOLE + k, j * K_SOLE + k + 1, ((j + 1) % R) * K_SOLE + k + 1, ((j + 1) % R) * K_SOLE + k}
        if set(face_verts(m, f).tolist()) != want:
            raise RuntimeError(f"sole face {f}: not the station x profile grid {want}")
    edge = m["co"][np.arange(R) * K_SOLE + EDGE_OUT]
    step = np.linalg.norm(np.roll(edge, -1, axis=0) - edge, axis=1)
    s_station = np.concatenate([[0], np.cumsum(step)[:-1]]) * 1000
    length = float(step.sum() * 1000)
    side = m["tp"][tris] < n_side
    v = m["lv"][m["tl"][tris]]
    j, k = v // K_SOLE, (v % K_SOLE).astype(np.float32)
    s = np.where(v < R * K_SOLE, s_station[np.minimum(j, R - 1)], np.nan)
    s[~side] = 0.0
    hi = s.max(axis=1, keepdims=True)
    s = np.where(hi - s > length / 2, s + length, s)               # the station loop closes at j = 0
    s[~side] = np.nan
    k[~side] = np.nan
    under = [j * K_SOLE + K_SOLE - 1 for j in range(R)]            # the underside's edge loop
    return s.astype(np.float32), k, length, R, under


def lace_corners(m, tris):
    """Per triangle corner: arc length along the lace (mm), across it (mm, the section's side) and which face
    (+1 top, -1 underside). Each lace is rings of LACE_SIDES points, then the two end apexes."""
    nl, lv, ls, lt = m["nl"], m["lv"], m["ls"], m["lt"]
    left_v = np.unique(np.concatenate([lv[ls[f]:ls[f] + lt[f]] for f in range(nl)]))
    parent = {int(v): int(v) for v in left_v}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for f in range(nl):
        vs = lv[ls[f]:ls[f] + lt[f]].tolist()
        for a in vs[1:]:
            parent[find(a)] = find(vs[0])
    comps = {}
    for v in left_v.tolist():
        comps.setdefault(find(v), []).append(v)
    vs_s = np.full(len(m["co"]), np.nan)
    vs_x = np.full(len(m["co"]), np.nan)
    vs_o = np.full(len(m["co"]), np.nan)
    side = np.array([s for _, s in LACE_SECTION]) * LACE_W_MM
    out = np.array([o for o, _ in LACE_SECTION])
    ok = 0
    for vs in comps.values():
        vs.sort()
        a, n = vs[0], len(vs)
        if vs[-1] - a != n - 1 or (n - 2) % LACE_SIDES:
            continue
        rings = (n - 2) // LACE_SIDES
        ring = m["co"][a:a + rings * LACE_SIDES].reshape(rings, LACE_SIDES, 3)
        c = ring.mean(axis=1)
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]) * 1000
        vs_s[a:a + rings * LACE_SIDES] = np.repeat(s, LACE_SIDES)
        vs_x[a:a + rings * LACE_SIDES] = np.tile(side, rings)
        vs_o[a:a + rings * LACE_SIDES] = np.tile(out, rings)
        vs_s[a + rings * LACE_SIDES] = s[0] - 1.0                  # the end apexes
        vs_s[a + rings * LACE_SIDES + 1] = s[-1] + 1.0
        vs_x[a + rings * LACE_SIDES:a + rings * LACE_SIDES + 2] = 0.0
        vs_o[a + rings * LACE_SIDES:a + rings * LACE_SIDES + 2] = 0.0
        ok += 1
    v = lv[m["tl"][tris]]
    return vs_s[v].astype(np.float32), vs_x[v].astype(np.float32), vs_o[v].astype(np.float32), ok, len(comps)


def warmer_corners(m, tris):
    """Per triangle corner: grid column (0..80; faces across the back take 80 for column 0) and arc length down
    the column from the top lining's lower end (mm). Also the circumference per row and the UV seam's column."""
    C = WARMER_COLS
    if m["nl"] % C:
        raise RuntimeError(f"warmer: {m['nl']} left faces is not {C} columns")
    NR = m["nl"] // C + 1
    for f in (0, m["nl"] - 1):                                      # spot-check the column x row order
        j, i = divmod(f, NR - 1)
        j1 = (j + 1) % C
        want = {j * NR + i, j1 * NR + i, j1 * NR + i + 1, j * NR + i + 1}
        if set(face_verts(m, f).tolist()) != want:
            raise RuntimeError(f"warmer face {f}: not the column x row grid {want}")
    co = m["co"][:C * NR].reshape(C, NR, 3)
    seg = np.linalg.norm(np.diff(co, axis=1), axis=2)
    s_v = (np.concatenate([np.zeros((C, 1)), np.cumsum(seg, axis=1)], axis=1) * 1000).ravel()
    circ = np.linalg.norm(np.roll(co, -1, axis=0) - co, axis=2).sum(axis=0) * 1000      # per row, mm
    v = m["lv"][m["tl"][tris]]
    col = (v // NR).astype(np.float32)
    wrap = (col.max(axis=1, keepdims=True) - col.min(axis=1, keepdims=True)) > C / 2
    col = np.where(wrap & (col < C / 2), col + C, col)
    rows_reg = m["region"][:NR - 1]                                 # column 0's faces, top to bottom
    cuff_rows = np.flatnonzero(rows_reg == REG["cuff"])
    c_ref = float(circ[np.unique(np.concatenate([cuff_rows, cuff_rows + 1]))].mean())
    return col, s_v[v].astype(np.float32), NR, circ, c_ref


def open_edges(m, faces, pick):
    """Edges used by one face of `faces` only, whose face passes pick(f)."""
    by_edge = {}
    for f in faces:
        for L in range(m["ls"][f], m["ls"][f] + m["lt"][f]):
            by_edge.setdefault(int(m["le"][L]), []).append(f)
    return [tuple(m["ev"][e]) for e, fs in by_edge.items() if len(fs) == 1 and pick(fs[0])], by_edge


def near_verts(co, ref, tol=1e-5):
    """Which points of co lie within tol of a point of ref (mathutils KD tree)."""
    from mathutils.kdtree import KDTree
    kd = KDTree(len(ref))
    for i, p in enumerate(ref):
        kd.insert(p, i)
    kd.balance()
    return np.array([kd.find(p)[2] < tol for p in co.tolist()])


def upper_lines(m):
    """The overlay's loose step wall (region 3) shares no vertices: its top edge is the overlay's open edges that
    lie on step-wall vertices, its foot the upper's (region 1) open edges that do."""
    faces = list(range(m["nl"]))
    reg = m["region"]
    step_v = np.unique(np.concatenate([face_verts(m, f) for f in faces if reg[f] == REG["step"]]))
    on_step = np.zeros(len(m["co"]), bool)
    cand = np.unique(np.concatenate([face_verts(m, f) for f in faces if reg[f] in (REG["upper"], REG["overlay"])]))
    on_step[cand] = near_verts(m["co"][cand], m["co"][step_v])
    top, _ = open_edges(m, faces, lambda f: reg[f] == REG["overlay"])
    foot, _ = open_edges(m, faces, lambda f: reg[f] == REG["upper"])
    top = [e for e in top if on_step[e[0]] and on_step[e[1]]]
    foot = [e for e in foot if on_step[e[0]] and on_step[e[1]]]
    return top, foot


def bake():
    t0 = time.time()
    check_collection()
    meshes = [tl.mesh_arrays(bpy.data.objects[n], {"group": "AER_UVGroup", "region": "AER_Region"}, mirrored=True)
              for n in PIECES]
    log(f"raster {sum(int(np.isin(m['tp'], m['laid']).sum()) for m in meshes)} triangles at {SIZE}")
    tex = tl.bake_texels(meshes, SIZE)
    idx, piece, face, P, N = tex["idx"], tex["piece"], tex["face"], tex["P"], tex["N"]
    n = len(idx)
    log(f"  {n} texels covered ({100 * n / SIZE ** 2:.1f}%), {time.time() - t0:.0f} s")
    group = np.zeros(n, np.uint8)
    region = np.zeros(n, np.uint8)
    ca = np.full(n, np.nan, np.float32)        # sole: round the sole (mm); laces: along (mm); warmer: column
    cb = np.full(n, np.nan, np.float32)        # sole: profile point k; laces: across (mm); warmer: down (mm)
    cc = np.full(n, np.nan, np.float32)        # laces: top (+1) or underside (-1)
    meta = {}

    def corners(sel):
        return tex["tri"][sel], tex["bary"][sel]

    def interp(w, vals):
        return np.einsum("nk,nk->n", w, vals)
    for p, m in enumerate(meshes):
        sel = np.flatnonzero(piece == p)
        group[sel] = m["group"][face[sel]]
        region[sel] = m["region"][face[sel]]
        lt, w = corners(sel)
        uniq, inv = np.unique(lt, return_inverse=True)
        if p == SOLE:
            s, k, length, R, under = sole_corners(m, uniq)
            ca[sel], cb[sel] = interp(w, s[inv]), interp(w, k[inv])
            meta["sole"] = dict(length_mm=round(length, 1), stations=R)
            sole_under = under
        if p == LACES:
            s, x, o, ok, comps = lace_corners(m, uniq)
            ca[sel], cb[sel], cc[sel] = interp(w, s[inv]), interp(w, x[inv]), interp(w, o[inv])
            meta["laces"] = f"{ok} of {comps} components read as laces"
        if p == WARMER:
            col, s, NR, circ, c_ref = warmer_corners(m, uniq)
            ca[sel], cb[sel] = interp(w, col[inv]), interp(w, s[inv])
            meta["warmer"] = dict(rows=NR, cuff_circumference_mm=round(c_ref, 1),
                                  circumference_mm=dict(min=round(float(circ.min()), 1), max=round(float(circ.max()), 1)))
    log(f"  coordinates {time.time() - t0:.0f} s: {meta}")

    # lines, measured in 3D
    ld = np.full(n, np.inf, np.float32)
    ls_ = np.zeros(n, np.float32)
    lc = np.zeros(n, np.uint8)
    island = np.full(n, -1, np.int16)

    def measure(sel, polys, co, label):
        d, s, _ = tl.kd_query(tl.sample_chains(polys, co, label), P[sel])
        ld[sel], ls_[sel], lc[sel] = d * 1000, s * 1000, label
    up = meshes[UPPER]
    top, foot = upper_lines(up)
    measure(np.flatnonzero((piece == UPPER) & (region == REG["overlay"])), tl.chains(top), up["co"], LINE["step_top"])
    measure(np.flatnonzero((piece == UPPER) & (region == REG["upper"])), tl.chains(foot), up["co"], LINE["step_foot"])
    meta["upper"] = dict(step_top_edges=len(top), step_foot_edges=len(foot))
    fa = meshes[FACINGS]
    f_isl, by_edge = tl.face_islands(fa, list(range(fa["nl"])))
    outline = [tuple(fa["ev"][e]) for e, fs in by_edge.items() if len(fs) == 1 or f_isl[fs[0]] != f_isl[fs[1]]]
    sel = np.flatnonzero(piece == FACINGS)
    island[sel] = [f_isl[f] for f in face[sel]]
    measure(sel, tl.chains(outline), fa["co"], LINE["facing"])
    to = meshes[TONGUE]
    t_isl, by_edge = tl.face_islands(to, list(range(to["nl"])))
    rim = [tuple(to["ev"][e]) for e, fs in by_edge.items() if len(fs) == 2 and t_isl[fs[0]] != t_isl[fs[1]]
           and all(to["region"][f] == REG["tongue"] for f in fs)]
    tag, _ = open_edges(to, range(to["nl"]), lambda f: to["region"][f] == REG["tag"])
    measure(np.flatnonzero((piece == TONGUE) & (region == REG["tongue"])), tl.chains(rim), to["co"], LINE["rim"])
    measure(np.flatnonzero((piece == TONGUE) & (region == REG["tag"])), tl.chains(tag), to["co"], LINE["tag"])
    meta["tongue"] = dict(rim_edges=len(rim), tag_edges=len(tag))
    # the underside: distance to the outsole's edge, in plan view
    so = meshes[SOLE]
    flat = so["co"] * np.array([1.0, 1.0, 0.0])
    sel = np.flatnonzero((piece == SOLE) & (group == G["tread"]))
    d, _, _ = tl.kd_query(tl.sample_chains([sole_under + [sole_under[0]]], flat, 0), P[sel] * np.array([1.0, 1.0, 0.0]))
    edge_d = np.full(n, np.nan, np.float32)
    edge_d[sel] = d * 1000
    # the warmer's UV seam column: the outside's (knit) cut edges between two faces
    wa = meshes[WARMER]
    w_isl, by_edge = tl.face_islands(wa, list(range(wa["nl"])))
    NR = meta["warmer"]["rows"]
    cut_cols = [int(wa["ev"][e][0] // NR) for e, fs in by_edge.items() if len(fs) == 2 and w_isl[fs[0]] != w_isl[fs[1]]
                and all(wa["group"][f] == G["knit"] for f in fs) and wa["ev"][e][0] // NR == wa["ev"][e][1] // NR]
    meta["warmer"]["seam_column"] = int(np.bincount(cut_cols).argmax()) if cut_cols else 0
    log(f"  lines {time.time() - t0:.0f} s: {meta['upper']}, {meta['tongue']}, seam column "
        f"{meta['warmer']['seam_column']}")

    log(f"bake ambient occlusion at {AO_SIZE}, {AO_SAMPLES} samples, distance {AO_DISTANCE} m")
    ao_img = tl.bake_ao(meshes, AO_SIZE, AO_DISTANCE, AO_SAMPLES, "AER_FootwearTexBake")
    log(f"  ao done {time.time() - t0:.0f} s")
    CACHE.mkdir(parents=True, exist_ok=True)
    np.savez(CACHE / "bake.npz", idx=idx.astype(np.int32), P=P.astype(np.float32), N=N.astype(np.float16),
             piece=piece.astype(np.uint8), group=group, region=region, island=island, ca=ca, cb=cb, cc=cc,
             ld=ld, ls=ls_, lc=lc, edge_d=edge_d, ao_img=ao_img.astype(np.float16), meta=json.dumps(meta))
    log(f"cached {CACHE / 'bake.npz'} {time.time() - t0:.0f} s")


def load_bake():
    cache = CACHE / "bake.npz"
    stale = cache.is_file() and cache.stat().st_mtime < WORKBENCH.stat().st_mtime
    if "rebake" in OPTS or not cache.is_file() or stale:
        bake()
    z = np.load(cache)
    return {k: z[k] for k in z.files}


# --------------------------------------------------------------------------------------------- compose

def scan(name, kind):
    """A CC0 scan's height or colour channel, centred and normalised to unit SD."""
    a = tl.load_png(CC0 / name)[..., :3].mean(axis=2) if kind == "rgb" else tl.load_png(CC0 / name)[..., 0]
    a = a - a.mean()
    return a / max(float(a.std()), 1e-6)


def v_stitches(w, r, wmm, rmm, plump=None):
    """Stocking-stitch knit at wale coordinate w and row coordinate r (in stitches): the yarn's height 0..1. Each
    stitch is two legs leaning into a V; legs of the rows above and below overlap it. Each leg's profile is
    (1 - q)^2 over its ellipse (q the squared elliptical radius): it eases out at the rim, where a round sqrt dome
    rises vertically and drew 196 height steps (first run, 2026-11-23). plump(wale, row) scales each leg by its own
    stitch's yarn thickness: scaling by the texel's cell stepped where a neighbouring row's leg reaches in."""
    fw = (w - np.floor(w) - 0.5) * wmm
    best = np.zeros(len(w), np.float32)
    la = 0.62 * math.hypot(0.40 * wmm, 1.2 * rmm)
    lc = 0.21 * wmm
    for dr in (-1.0, 0.0, 1.0):
        y = (r - np.floor(r) - 0.5 + dr) * rmm
        gain = 1.0 if plump is None else plump(np.floor(w), np.floor(r) - dr)
        for side in (-1.0, 1.0):
            ax = np.array([side * 0.40 * wmm, 1.2 * rmm])
            ax /= np.linalg.norm(ax)
            dx, dy = fw - side * 0.24 * wmm, y
            along = dx * ax[0] + dy * ax[1]
            across = -dx * ax[1] + dy * ax[0]
            best = np.maximum(best, gain * np.clip(1 - (along / la) ** 2 - (across / lc) ** 2, 0, 1) ** 2)
    return best


def purl_bumps(w, r, wmm, rmm):
    """Reverse stocking stitch: rounded bumps across each wale, half a row apart."""
    fw = (w - np.floor(w) - 0.5) * wmm
    best = np.zeros(len(w), np.float32)
    for dr in (-0.5, 0.5):
        y = (r - np.floor(r) - 0.5 + dr) * rmm
        best = np.maximum(best, np.clip(1 - (fw / (0.48 * wmm)) ** 2 - (y / (0.32 * rmm)) ** 2, 0, 1) ** 2)
    return best


def knit_relief(col, down, Pm, c_ref, seam_col, f031):
    """The warmer's knit height (mm before the tilt scaling) and a 0..1 shade (yarn tops light, valleys dark)."""
    k = KNIT
    C = WARMER_COLS
    around_mm = col * c_ref / C                                     # fabric mm round the leg at the cuff
    wiggle = tl.fbm(Pm, 30.0, 2, 401)                               # rows and wales are never quite straight
    tile = f031.shape[1]
    if k["kind"] == "scan":
        sc = tile / k["tile_mm"]
        yarn = tl.bilinear(f031, around_mm * sc + 3 * wiggle, down * sc)
        n_rib = max(2, round(c_ref / k["rib_mm"] / 2) * 2)
        rib = 0.5 + 0.5 * np.cos(2 * np.pi * col * n_rib / C)
        h = 0.18 * yarn + k["rib_share"] * 2.0 * (rib - 1)
        shade = np.clip(0.5 + 0.22 * yarn, 0, 1) * (0.75 + 0.25 * rib)
        info = dict(ribs_round=n_rib, rib_mm=round(c_ref / n_rib, 2), stitch_mm=round(k["tile_mm"] / 410, 2),
                    row_mm=round(k["tile_mm"] / 293, 2))
        return h, shade, info
    wales = k["wales"]
    wmm, rmm = c_ref / wales, k["row_mm"]
    w = col * wales / C + 0.10 * wiggle
    r = down / rmm + 0.12 * tl.fbm(Pm, 22.0, 2, 402)
    knit_w = 0.5 + 0.5 * np.cos(np.pi * (w - 0.5))                  # 1 on a knit wale's centre, 0 on a purl's
    def plump(wi, ri):                                              # stitch to stitch, the yarn varies
        cell = np.stack([wi + 0.5, ri + 0.5, np.zeros_like(wi)], 1).astype(np.float32) * 0.731
        return 1 + 0.14 * tl.vnoise(cell, 403)
    legs = v_stitches(w, r, wmm, rmm, plump)
    bumps = purl_bumps(w, r, wmm, rmm)
    sc = tile / 470.0
    fuzz = tl.bilinear(f031, around_mm * sc, down * sc)
    stitch = knit_w * legs + (1 - knit_w) * 0.55 * bumps
    h = stitch + k["rib_share"] * 2.0 * (knit_w - 1) + 0.06 * fuzz
    shade = np.clip(0.30 + 0.70 * stitch, 0, 1) * (0.80 + 0.20 * knit_w)
    info = dict(wales_round=wales, wale_mm_at_cuff=round(wmm, 2), row_mm=rmm)
    return h, shade, info


def compose(d):
    t0 = time.time()
    rep = {}
    idx = d["idx"].astype(np.int64)
    n = len(idx)
    row, col = idx // SIZE, idx % SIZE
    P = d["P"].astype(np.float64)
    Pm = (P * 1000).astype(np.float32)
    Nn = d["N"].astype(np.float32)
    piece, group, region, island = d["piece"], d["group"], d["region"], d["island"]
    ca, cb, cc, ld, ls_, lc, edge_d = d["ca"], d["cb"], d["cc"], d["ld"], d["ls"], d["lc"], d["edge_d"]
    meta = json.loads(str(d["meta"]))

    uvrep = json.loads(UV_REPORT.read_text(encoding="utf-8"))["groups"]
    tpmm = np.array([uvrep[g]["texels_per_m"] / 1000 for g in GROUPS], np.float32)[group]
    umm, vmm = col / tpmm, row / tpmm
    ao = tl.sample_ao(d["ao_img"].astype(np.float32), idx, SIZE)

    H = np.zeros(n, np.float32)
    tone = np.full(n, 0.8, np.float32)
    rough = np.full(n, 0.8, np.float32)
    metal = np.zeros(n, np.float32)
    dye = np.full(n, "Leather_Secondary", object)
    thread = np.zeros(n, np.float32)
    hole = np.zeros(n, np.float32)

    def rows(sel, offsets, pitch=3.0, width=0.6):
        for off in offsets:
            t_, h_ = tl.stitch(ld[sel], ls_[sel], off, pitch, width)
            thread[sel] = np.maximum(thread[sel], t_)
            hole[sel] = np.maximum(hole[sel], h_)

    # ---- leather: the upper (all four regions), the eyestays, the padded tongue
    leather = (((piece == UPPER) | (piece == FACINGS) | (piece == TONGUE)) & (region != REG["tag"]))
    L = np.flatnonzero(leather)
    src = tl.box_blur(scan("polyhaven_leather_white/leather_white_disp_2k.png", "r"), 1)   # 0.15 mm source px
    src /= src.std()
    amp = tl.tile_slope_amplitude(src, GRAIN_MM, GRAIN_TILT)
    k = src.shape[1] / GRAIN_MM
    grain = tl.bilinear(src, umm[L] * k, vmm[L] * k) * amp
    rvar = tl.bilinear(scan("polyhaven_leather_white/leather_white_rough_2k.jpg", "rgb"), umm[L] * k, vmm[L] * k)
    del src
    H[L] = grain
    # mottling 0.6 % at 25 mm: at 1.5 % it read as grey smudges on the white heel counter (review 2026-11-23)
    tone[L] = TONE["leather"] * (1 + 0.012 * grain / amp + 0.006 * tl.fbm(Pm[L], 25.0, 3, 11))
    rough[L] = ROUGH["leather"] + 0.03 * np.clip(rvar, -2, 2)
    dye[L] = "Leather_Primary"
    rep["grain_amplitude_mm_per_sd"] = round(amp, 4)

    # faint flex creases across the vamp and toe cap behind the toe, where a sneaker bends at the ball
    up = np.flatnonzero(piece == UPPER)
    y_heel, y_toe = float(Pm[up, 1].min()), float(Pm[up, 1].max())
    ball = y_heel + 0.66 * (y_toe - y_heel)
    v = up[(Nn[up, 2] > 0.3) & np.isin(region[up], (REG["upper"], REG["overlay"]))]
    xc = float(np.median(Pm[v, 0]))
    crease = np.zeros(n, np.float32)
    rng = np.random.default_rng(17)
    for i, dy in enumerate((-12.0, -6.0, 0.5, 6.5)):
        y_i = ball + dy + rng.uniform(-1, 1)
        half = rng.uniform(22, 32)
        depth, width = rng.uniform(0.6, 1.0), rng.uniform(0.7, 0.95)
        x_rel = Pm[v, 0] - xc + rng.uniform(-4, 4)
        y_eff = Pm[v, 1] + 1.4 * np.sin(x_rel / 8 + rng.uniform(0, 6.3)) + 1.2 * tl.fbm(Pm[v], 14.0, 2, 30 + i)
        crease[v] = np.maximum(crease[v], depth * np.exp(-((y_eff - y_i) / width) ** 2)
                               * tl.smoothstep(half, half * 0.5, np.abs(x_rel)) * tl.smoothstep(0.3, 0.6, Nn[v, 2]))
    H -= 0.18 * crease
    tone -= 0.05 * crease
    rough += 0.04 * crease
    rep["creases"] = dict(ball_y_mm=round(ball, 1), texels=int((crease > 0.1).sum()))

    # the overlay: a double row of stitches along its edge, the step wall's painted edge, a crevice at its foot
    ov = np.flatnonzero(lc == LINE["step_top"])
    H[ov] -= 0.12 * (1 - tl.smoothstep(0.0, 0.8, ld[ov]))          # the edge rounds over onto the wall
    rows(ov, (1.5, 3.3))
    st = np.flatnonzero((piece == UPPER) & (region == REG["step"]))
    tone[st] = TONE["edge"] * (1 + 0.01 * tl.fbm(Pm[st], 3.0, 2, 41))
    rough[st] = ROUGH["edge"]
    H[st] = 0.0
    fo = np.flatnonzero(lc == LINE["step_foot"])
    tone[fo] -= 0.08 * np.exp(-(ld[fo] / 0.6) ** 2)
    # the eyestays: one row along both long edges of each top (islands at least 3 mm across)
    fc = np.flatnonzero(lc == LINE["facing"])
    wide = np.zeros(n, bool)
    for i in np.unique(island[fc]):
        s_ = fc[island[fc] == i]
        if np.nanmax(ld[s_]) >= 3.0:
            wide[s_] = True
    fw = np.flatnonzero(wide)
    H[fw] -= 0.10 * (1 - tl.smoothstep(0.0, 0.7, ld[fw]))
    rows(fw, (1.6,))
    rep["eyestay_tops"] = int(len(np.unique(island[fw])))
    # the padded tongue: the rim seam where its front and back sheets are sewn, a row 2.5 mm in
    ri = np.flatnonzero((lc == LINE["rim"]) & (group == G["leather"]))
    H[ri] -= 0.20 * np.exp(-(ld[ri] / 0.6) ** 2)
    tone[ri] -= 0.06 * np.exp(-(ld[ri] / 0.5) ** 2)
    rows(ri, (2.5,))
    # the tag: woven, a border row 1.2 mm in
    tg = np.flatnonzero((piece == TONGUE) & (region == REG["tag"]))
    weave = 0.5 + 0.25 * (np.cos(2 * np.pi * umm[tg] / 0.9) + np.cos(2 * np.pi * vmm[tg] / 0.9))
    H[tg] = 0.04 * weave + 0.02 * tl.fbm(Pm[tg], 1.5, 2, 51)
    tone[tg] = TONE["tag"] * (0.97 + 0.03 * weave)
    rough[tg] = ROUGH["tag"]
    dye[tg] = "Leather_Secondary"
    H[tg] -= 0.12 * (1 - tl.smoothstep(0.0, 0.5, ld[tg]))
    rows(tg, (1.2,), pitch=1.8, width=0.5)
    H += 0.14 * thread - 0.10 * hole
    tone += 0.02 * thread - 0.22 * hole
    rough = np.where(thread > 0.3, ROUGH["thread"], rough)
    rep["stitch_texels"] = int((thread > 0.3).sum())

    # ---- sole: white cupsole with its groove, light grey outsole band and dotted tread, the footbed inside
    S = np.flatnonzero(piece == SOLE)
    rub = tl.box_blur(scan("ambientcg_Rubber004/Rubber004_2K-PNG_Displacement.png", "r"), 1)
    rub /= rub.std()
    speck_src = scan("ambientcg_Rubber004/Rubber004_2K-PNG_Color.png", "rgb")
    kr = rub.shape[1] / RUBBER_MM
    rmicro = tl.bilinear(rub, umm[S] * kr, vmm[S] * kr)
    speck = tl.bilinear(speck_src, umm[S] * kr, vmm[S] * kr)
    del rub, speck_src
    reg = region[S]
    kk = cb[S]
    cup = reg == REG["cupsole"]
    tone[S[cup]] = TONE["cupsole"] * (1 + 0.012 * speck[cup])
    rough[S[cup]] = ROUGH["cupsole"]
    H[S[cup]] = 0.010 * rmicro[cup]
    gr = reg == REG["groove"]
    tone[S[gr]] = TONE["groove"] * (1 + 0.02 * speck[gr])
    rough[S[gr]] = ROUGH["outsole"]
    H[S[gr]] = 0.010 * rmicro[gr]
    band = (reg == REG["outsole"]) & (group[S] == G["sole"])
    tone[S[band]] = TONE["outsole"] * (1 + 0.04 * speck[band])
    rough[S[band]] = ROUGH["outsole"]
    H[S[band]] = 0.012 * rmicro[band]
    # the tread: round nubs on a hex lattice, a smooth border with a groove inside it, a plain arch with fine ribs
    T = np.flatnonzero((piece == SOLE) & (group == G["tread"]))
    x, y = Pm[T, 0], Pm[T, 1]
    pitch, r_nub = 3.4, 1.15
    ry = pitch * math.sqrt(3) / 2
    j = np.round(y / ry)
    i = np.round((x - (j % 2) * pitch / 2) / pitch)
    best = np.full(len(T), np.inf, np.float32)
    for dj in (-1, 0, 1):
        for di in (-1, 0, 1):
            jj, ii = j + dj, i + di
            cx, cy = ii * pitch + (jj % 2) * pitch / 2, jj * ry
            best = np.minimum(best, np.hypot(x - cx, y - cy))
    nub = np.sqrt(np.clip(1 - (best / r_nub) ** 2, 0, 1))
    ed = edge_d[T]
    yT0, yT1 = float(y.min()), float(y.max())
    heel_end, fore_start = yT0 + 0.30 * (yT1 - yT0), yT0 + 0.48 * (yT1 - yT0)
    arch = tl.smoothstep(heel_end - 2, heel_end + 2, y) * tl.smoothstep(fore_start + 2, fore_start - 2, y)
    field = tl.smoothstep(6.5, 8.0, ed) * (1 - arch)
    ribs = (0.5 + 0.5 * np.cos(2 * np.pi * y / 2.2)) * arch * tl.smoothstep(6.5, 8.0, ed)
    border_groove = np.exp(-((ed - 5.2) / 0.5) ** 2)
    H[T] = 0.45 * nub * field + 0.12 * ribs - 0.30 * border_groove + 0.012 * tl.fbm(Pm[T], 0.8, 2, 61)
    tone[T] = TONE["outsole"] * (1 - 0.06 * (1 - nub) * field - 0.08 * border_groove) * (1 + 0.03 * tl.fbm(Pm[T], 2.0, 2, 62))
    rough[T] = ROUGH["outsole"]
    rep["tread"] = dict(nub_pitch_mm=pitch, nub_radius_mm=r_nub, heel_end_y=round(heel_end, 1),
                        fore_start_y=round(fore_start, 1))
    fb = np.flatnonzero((piece == SOLE) & (group == G["footbed"]))
    tone[fb], rough[fb], H[fb] = TONE["footbed"], ROUGH["footbed"], 0.0
    dye[S] = "Leather_Secondary"
    rep["sole"] = meta.get("sole")

    # ---- laces: flat cotton, a herringbone of strands at +-45 deg; the edges roll under
    C = np.flatnonzero(piece == LACES)
    ok = np.isfinite(ca[C])
    s_, x_ = np.where(ok, ca[C], 0.0), np.where(ok, cb[C], 0.0)
    phA, phB = (s_ + x_) / 1.6, (s_ - x_) / 1.6
    braid = np.where(x_ >= 0, 0.5 + 0.5 * np.cos(2 * np.pi * phA), 0.5 + 0.5 * np.cos(2 * np.pi * phB)) ** 0.8
    braid = np.where(ok, braid, 0.5)
    roll = tl.smoothstep(LACE_W_MM, LACE_W_MM * 0.6, np.abs(x_))
    H[C] = 0.10 * braid * roll
    tone[C] = TONE["lace"] * (0.90 + 0.10 * braid) * (1 + 0.03 * tl.fbm(Pm[C], 0.6, 2, 71))
    rough[C] = ROUGH["lace"]
    dye[C] = "Cloth_Secondary"
    rep["laces"] = dict(texels=len(C), with_coordinates=int(ok.sum()), note=meta.get("laces"))

    # ---- eyelets: plated metal
    M_ = np.flatnonzero(piece == EYELETS)
    tone[M_] = TONE["metal"] * (1 + 0.04 * tl.fbm(Pm[M_], 1.5, 2, 81))
    rough[M_] = ROUGH["metal"] + 0.05 * (tl.fbm(Pm[M_], 0.8, 2, 82) + 1) + 0.12 * (1 - ao[M_])
    metal[M_] = 1.0
    H[M_] = 0.008 * tl.fbm(Pm[M_], 0.3, 1, 83)
    dye[M_] = "Metal_Primary"

    # ---- leg warmers: the knit
    W = np.flatnonzero(piece == WARMER)
    f031 = tl.box_blur(scan("ambientcg_Fabric031/Fabric031_2K-JPG_Displacement.jpg", "r"), 1)
    f031 /= f031.std()
    c_ref = meta["warmer"]["cuff_circumference_mm"]
    seam_col = meta["warmer"]["seam_column"]
    hk, shade, kinfo = knit_relief(ca[W], cb[W], Pm[W], c_ref, seam_col, f031)
    del f031
    sd = np.minimum(np.abs(ca[W] - seam_col), np.abs(ca[W] - seam_col - WARMER_COLS)) * c_ref / WARMER_COLS
    hk = hk - 0.6 * np.exp(-(sd / 1.4) ** 2)                        # the back seam, sewn flat
    shade = shade * (1 - 0.10 * np.exp(-(sd / 1.2) ** 2))
    fuzz = tl.fbm(Pm[W], 0.7, 2, 91)
    tone[W] = TONE["knit"] * (0.82 + 0.18 * shade) * (1 + 0.025 * fuzz)
    rough[W] = ROUGH["knit"] + 0.06 * (1 - shade)
    dye[W] = "Cloth_Primary"
    # the knit's height is scaled so its mean NM slope is KNIT["tilt"] (tilt is near-linear in height at these angles)
    base = H.copy()
    knit_px = np.zeros(n, bool)
    knit_px[W] = True
    scale = 0.5
    for it in range(3):
        H = base.copy()
        H[W] += scale * hk
        nrm = tl.height_to_normal(SIZE, idx, H, P, 1 / (tpmm * 1000))
        got = float(tl.tilt_degrees(nrm)[knit_px & (group == G["knit"])].mean())
        log(f"  knit scale {scale:.3f} mm: tilt {got:.2f} deg (target {KNIT['tilt']})")
        if abs(got - KNIT["tilt"]) < 0.15:
            break
        scale *= math.tan(math.radians(KNIT["tilt"])) / math.tan(math.radians(max(got, 0.1)))
    rep["knit"] = dict(KNIT, height_scale_mm=round(scale, 4), **kinfo, seam_column=seam_col,
                       cuff_circumference_mm=c_ref)

    # ---- ambient occlusion in the base colour
    occl = np.where(piece == EYELETS, 0.45, 0.78)
    tone = np.clip(tone * (1 - occl * (1 - ao)), 0.02, 1)
    rough = np.clip(rough, 0.08, 1)
    tl.check_finite(height=H, tone=tone, roughness=rough)
    tilt = tl.tilt_degrees(nrm)
    mats = dict(leather=leather & (group == G["leather"]), cupsole=(piece == SOLE) & (region == REG["cupsole"]),
                tread=(piece == SOLE) & (group == G["tread"]), laces=piece == LACES, eyelets=piece == EYELETS,
                tag=(piece == TONGUE) & (region == REG["tag"]), knit=(piece == WARMER) & (group == G["knit"]))
    rep["nm_tilt_deg"] = {name: round(float(tilt[sel].mean()), 2) for name, sel in mats.items()}
    steps = tl.height_steps(SIZE, idx, H, P)
    rep["height_steps"] = {PIECES[p]: int((piece[steps] == p).sum()) for p in range(len(PIECES))
                           if (piece[steps] == p).any()}
    if "debug-steps" in OPTS:                   # each step texel with its U and V neighbours
        pos = np.full(SIZE * SIZE, -1, np.int64)
        pos[idx] = np.arange(n)
        for s_ in steps[:40]:
            for nb in (pos[min(idx[s_] + 1, SIZE * SIZE - 1)], pos[min(idx[s_] + SIZE, SIZE * SIZE - 1)]):
                if nb < 0:
                    continue
                dist = float(np.linalg.norm(P[s_] - P[nb]) * 1000)
                log(f"  step {PIECES[piece[s_]]} reg {region[s_]}/{region[nb]} grp {GROUPS[group[s_]]}/{GROUPS[group[nb]]} "
                    f"P {np.round(Pm[s_], 1).tolist()} dist {dist:.3f} mm H {H[s_]:.3f}/{H[nb]:.3f} "
                    f"a {ca[s_]:.3f}/{ca[nb]:.3f} b {cb[s_]:.2f}/{cb[nb]:.2f}")
    log(f"  normals {time.time() - t0:.0f} s, tilt {rep['nm_tilt_deg']}, steps {rep['height_steps']}")

    # ---- dye colours: solved over what shows (the cupsole and tag for the soles' channel), the warmers fixed
    seen = ~np.isin(group, [G["hidden"], G["footbed"], G["tread"]]) & ~((piece == SOLE) & (region == REG["outsole"]))
    colours, stats = tl.solve_dye_colours(tone, dye, seen, TARGET)
    colours.update(DYE_FIXED)
    rep["regions"] = {name: dict(texels=st["texels"], bm_mean_srgb=st["bm_mean_srgb"],
                                 roughness_mean=round(float(rough[(dye == name) & seen].mean()), 3),
                                 cone_weight_bc1=st["cone_weight_bc1"]) for name, st in stats.items()}
    W_seen = (dye == "Cloth_Primary") & seen
    rep["regions"]["Cloth_Primary"] = dict(texels=int((dye == "Cloth_Primary").sum()),
                                           bm_mean_srgb=round(float(tone[W_seen].mean()), 3),
                                           roughness_mean=round(float(rough[W_seen].mean()), 3), fixed=True)
    rep["colours_linear"] = colours
    rep["targets_srgb"] = TARGET
    rep["clipped"] = [k for k, c in colours.items() if k in TARGET and max(c) >= 0.9999]

    # the cut-out shader needs some see-through texels (the builder's check wants 0.1%, a 65 px square at 2048):
    # clear_block finds none on this densely packed atlas (its far mask is beyond the fill's reach, texlib.free_block),
    # so a 128 px block at least 24 texels from every island
    atlas = tl.Atlas(SIZE, idx, 24)
    block = 128
    clear = atlas.clear_block(block, 16) or tl.free_block(SIZE, idx, block, 24)
    if clear is None:
        raise RuntimeError(f"no free {block} px block for the cut-out shader's required see-through area")
    rep["clear_block_px"] = dict(x=clear[0], y_from_bottom=clear[1], size=block,
                                 percent=round(100 * block * block / SIZE ** 2, 3))
    maps = tl.encode_maps(atlas, tone, nrm, rough, metal, dye, clear, "Leather_Secondary", block)
    preview = tl.preview_maps(atlas, tone, nrm, dye, colours)
    log(f"  maps {time.time() - t0:.0f} s")
    return maps, preview, colours, rep


def main():
    data = load_bake()
    log(f"compose, knit {KNIT_NAME}")
    maps, preview, colours, rep = compose(data)
    folder = OUT or PROJECT / "art/textures"
    folder.mkdir(parents=True, exist_ok=True)
    for kind, arr in maps.items():
        tl.write_png(folder / f"{kind}.png", arr)
        log("wrote", folder / f"{kind}.png")
    for kind, arr in preview.items():
        tl.write_png((OUT or CACHE) / f"preview_{kind}.png", arr)
    material = {"shader": "CHAR_BASE_AlphaTest_2S", "normal_encoding": "bg3-ag",
                "mask_slots": ["feet", "shins"],         # plan §5.5: the sneakers cover the feet; the warmers the shins
                "colors": colours}
    (OUT / "material.json" if OUT else PROJECT / "art/material.json").write_text(
        json.dumps(material, indent=2) + "\n", encoding="utf-8")
    rep["meta"] = json.loads(str(data["meta"]))
    (OUT / "texture-report.json" if OUT else REPORT).write_text(json.dumps(rep, indent=2), encoding="utf-8")
    log("report", json.dumps(rep))


if __name__ == "__main__":
    main()
