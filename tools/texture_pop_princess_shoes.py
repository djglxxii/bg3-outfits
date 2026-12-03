"""Pop Princess Outfit, stage 6: the shoes item's BM, NM, PM and MSK (4096 since 2026-12-03) on the stage-5 UVs
(tools/uv_pop_princess_shoes.py; projects/pop-princess-shoes): the slim white high-tops and the pink leg warmers.

Run headless on the workbench. It never saves the .blend:
  tools\\bin\\blender.cmd --background reference\\game\\workbench\\pop-princess.blend --python-exit-code 1 \\
      --python tools\\texture_pop_princess_shoes.py -- [--rebake] [--knit-tilt=<deg>] [--out=<dir>]

The garment-independent steps are texlib's (.claude/skills/bg3-outfit-blender/scripts/texlib.py, walk-through in
references/texturing.md). tools/texture_aerobics_footwear.py is the model (passed in game): its leather, rubber, laces and
eyelets. What is new here:
- The warmers' knit is a painted swatch (references/painted-textures.md §1): reference/game/pop-princess/refpack/out/
  swatch-knit.png, prompt beside it in prompts/, from the source's warmers. Its ribs are measured (FFT), the tile is
  resampled to hold a whole number of ribs and stitch rows so it repeats without a seam, and it is read along the
  warmer's own grid (column round the leg, arc length down the column), not in world space: a knit tube keeps its
  wale count, so the ribs follow the columns through the rolls. The rib count round the leg is a whole multiple of the
  tile's, so the knit closes round the leg; the tile's join falls on the back UV seam.
- The vamp's edge: a line on each side below the lacing, read off the approved side view
  (projects/pop-princess/reference/pack/left.png, 1.3 px/mm): it runs from y 91 mm at z 56 mm to y 97 mm at z 38 mm.
  The quarter laps over the vamp there: a small step, a shadow in front of it, two stitch rows behind it.
- The toe bumper's cross-hatch, between the foxing's groove (21 mm) and the outsole's step (11 mm), from the toe back
  80 mm each side (create_pop_princess_hightops.py's docstring, measured on the same view).
- Painted lacing and a canvas upper (the user, 2026-12-03, after 1.0.0.0 in game: match the source's lacing, "could this
  be a simple painting texture? And can the shoes be of a canvas texture and not leather?"). The modelled eyestays,
  eyelets and laces are off the shoe (tools/pop_princess_shoes_paint_lacing.py; the old pieces hidden in the workbench
  as v1_PP_ShoeEyelets and v1_PP_ShoeLaces). The lacing keeps the old eyelets' 8 stations along the throat (about 16 mm
  apart, as the source's), and moves the rows out to the approved front view's spacing (projects/pop-princess/reference/
  pack/front.png, 1.3 px/mm: the pairs 59.8, 61.0 and 65.0 mm apart across, so 31 mm each side of the centreline; the
  eyestays' inner edges 37 mm apart, so 18.6 mm each side; the lace about 1.9 mm wide). Painted: criss-crossed laces
  (a bar across the bottom pair, then an X between each pair and the next, each lace over the one before), metal rings
  with the lace going into them, the tongue a step below the eyestays with a stitch row round the throat. Canvas is a
  drawn plain weave, 0.8 mm a thread, which needs the 4096 atlas (5.1 texels a mm on the upper; texlib draws a weave no
  finer than 4 texels a thread).

1. Bake, cached in reference/game/workbench/build-pop-princess-shoes-tex/bake.npz (redone when the workbench is newer
   than the cache, or with --rebake). Left halves, and the right shoe's badge patch (its own UVs, stage 5).
2. Compose height (mm), tone, roughness, metalness, dye and colour cast per texel; height becomes a tangent-space normal.
3. Write projects/pop-princess-shoes/art/textures/{BM,NM,PM,MSK}.png, art/material.json and
   projects/pop-princess/review/stage6-shoes-texture-report.json; previews to the cache folder.

Dye channels and masks as the inventory the user went ahead with (projects/pop-princess/reference/pack/objects.md,
"Masks and dyes"): Cloth_Primary the warmers (pink, the tee's channel, so one dye colours both pinks); Leather_Primary
the upper and the painted laces; Leather_Secondary the sole; Metal_Primary the painted eyelets; masks feet, shins and
Pants. The badge patches are plain canvas for now (the user's call at stage 6). Every amplitude, pitch, tone and roughness below
is mine unless marked.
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
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import texlib as tl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPTS = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in ARGS if a.startswith("--"))
PROJECT = ROOT / "projects/pop-princess-shoes"
REVIEW = ROOT / "projects/pop-princess/review"
UV = json.loads((REVIEW / "stage5-shoes-uv.json").read_text(encoding="utf-8"))
REPORT = REVIEW / "stage6-shoes-texture-report.json"
CACHE = ROOT / "reference/game/workbench/build-pop-princess-shoes-tex"
CC0 = ROOT / "reference/cc0"
SWATCH = ROOT / "reference/game/pop-princess/refpack/out/swatch-knit.png"
WORKBENCH = Path(bpy.data.filepath)
OUT = Path(OPTS["out"]).resolve() if "out" in OPTS else None

SIZE = int(OPTS.get("size", 4096))
UV_SCALE = SIZE / int(UV["size"])                    # the stage-5 report's texels_per_m are at its own size
AO_DISTANCE, AO_SAMPLES = 0.04, 128                  # the Aerobics footwear's
COLLECTION = "PP_ShoesItem"
PIECES = ["PP_ShoeUpper", "PP_ShoeSole", "PP_Warmer"]


def _ob(name):
    """The workbench object, or its retired v1_ copy (the high-tops went to v1_PP_ShoesHighTops on 2026-12-03)."""
    return bpy.data.objects.get(name) or bpy.data.objects["v1_" + name]
UPPER, SOLE, WARMER = range(len(PIECES))
COLLAR_FRONT_Z = 0.142                               # create_pop_princess_hightops COLLAR_FRONT
OLD_EYELETS = "v1_PP_ShoeEyelets"                    # the modelled eyelets, hidden: their centres give the stations
GROUPS = ["canvas", "rubber", "tread", "metal", "laces", "knit", "lining", "inner", "badge"]   # uv_pop_princess_shoes
G = {g: i for i, g in enumerate(GROUPS)}
REG = dict(upper=80, collar=81, midsole=82, outsole=83, footbed=84, inside=85, eyestay=86, eyelet=87, lace=88,
           knit=89, turned=90)                       # create_pop_princess_hightops / _warmers REGIONS
# the sole (create_pop_princess_hightops.sole_profile): 26 profile points, BANDS' 25 spans; EDGE_OUT the wall's widest
K_SOLE, EDGE_OUT = 26, 20
SOLE_BANDS = [REG["footbed"]] + [REG["inside"]] * 4 + [REG["midsole"]] * 15 + [REG["outsole"]] * 5
K_GROOVE = (17, 18, 19)                              # the groove's top edge, middle and lower edge (LINE_Z 21 mm)
K_BUMPER = (19, 20)                                  # the band from the groove's lower edge to the outsole's step (11 mm)
# The painted lacing (docstring): half spacings across, measured on the front view (x, mm); the rest mine
LACING = dict(eyelet_x=31.0, edge_x=18.6, lace_half=0.95, lace_h=0.40, braid=1.3, shadow=0.30, shadow_mm=0.8,
              ring_in=1.15, ring_out=2.2, ring_h=0.30, hole_tone=0.18, tongue_drop=0.30, tongue_shade=0.93,
              edge_shadow=0.28, throat_below=9.0, throat_r=10.0, stitch_off=1.6, extend_top=40.0)
# The canvas: a plain weave 0.8 mm a thread [mine; duck canvas's threads are about 0.5-0.8 mm]
CANVAS = dict(pitch=0.8, height=0.07, tone=0.035, gap_tone=0.05, slub=0.02)
WARMER_COLS = 80                                     # pop_princess_warmer_tube.N_COLS; column 0 at the front
LINE = dict(none=0, vamp=2)
VAMP = ((0.091, 0.056), (0.097, 0.038))              # (y, z) m: the vamp's edge on the approved side view (docstring)
BUMPER = dict(back_mm=80.0, pitch=3.2, groove=0.35, depth=0.16, margin=0.8)

# Default colours, sRGB, solved so that base colour x dye matches on average (BM reaches the game as linear,
# references/texturing.md §3). The whites are the Aerobics sneakers' (passed in game); the eyelets' silver Derethee's.
# The user, 2026-12-03 (with the tee white and the skirt pink): "change the leg warmers to be white and shoes a cream
# color". The upper and its painted laces (one channel) cream, sRGB (234, 220, 190) [mine; (240, 228, 200) clipped red in the solve and read lemony]; the sole stays white; the
# warmers take the clothes' white (231, 230, 229), the skirt's from the front view [measured], in place of the knit
# swatch's pink. --swap=0 restores the views' colours.
SWAP = OPTS.get("swap", "1") != "0"
CREAM, WHITE = (234 / 255, 220 / 255, 190 / 255), (231 / 255, 230 / 255, 229 / 255)
TARGET = {"Leather_Primary": CREAM if SWAP else (0.90, 0.895, 0.88), "Leather_Secondary": (0.89, 0.88, 0.86),
          "Metal_Primary": (0.712, 0.702, 0.712)}
TONE = dict(canvas=0.95, sole=0.95, groove=0.86, outsole=0.93, tread=0.80, footbed=0.55, inside=0.80, lace=0.96,
            metal=0.92, knit=0.93)
ROUGH = dict(canvas=0.88, sole=0.82, outsole=0.86, tread=0.88, footbed=0.90, inside=0.88, lace=0.75, metal=0.30,
             knit=0.82, thread=0.62)
RUBBER_MM = 75.0                                     # the Rubber004 tile (the Aerobics sole's)
# The knit (painted swatch). RIB_MM: the swatch's rib pitch at the 12 cm frame the prompt asked for (measured 2026-12-02:
# 14.80 ribs across 1024 px; the source's ribs measured about 8 mm). The tilt is the knit's mean NM slope: the Aerobics
# warmers' worsted rib wore 11 deg ("decent" in game, the user); the source's rib is deeper [mine].
FRAME_MM = 120.0
KNIT = dict(tilt=float(OPTS.get("knit-tilt", 13.0)), fine_share=0.45, cast=0.12, flat_px=96, fine_px=6,
            tile_counts=(14, 13, 12))
LUM = np.array([0.2126, 0.7152, 0.0722], np.float32)


def log(*a):
    print("OUT", *a, flush=True)


# ----------------------------------------------------------------------------------------------- bake

def face_verts(m, f):
    return m["lv"][m["ls"][f]:m["ls"][f] + m["lt"][f]]


def face_normals(m, faces):
    out = np.zeros((len(faces), 3))
    for k, f in enumerate(faces):
        p = m["co"][face_verts(m, f)]
        n = np.zeros(3)
        for a in range(len(p)):                                       # Newell
            b = p[(a + 1) % len(p)]
            n += np.array([(p[a, 1] - b[1]) * (p[a, 2] + b[2]), (p[a, 2] - b[2]) * (p[a, 0] + b[0]),
                           (p[a, 0] - b[0]) * (p[a, 1] + b[1])])
        out[k] = n / max(np.linalg.norm(n), 1e-12)
    return out


def sole_stations(m):
    span = K_SOLE - 1
    band = np.array(SOLE_BANDS)
    R = 0
    while (R + 1) * span <= m["nl"] and (m["region"][R * span:(R + 1) * span] == band).all():
        R += 1
    return R


def warmer_grid(m):
    """create_pop_princess_warmers' vertex order: the outer grid (rows top to bottom, WARMER_COLS columns, vertex
    i * C + j), then the cuff's turned rows (two lip rows and n_cuff + 1 rows inside), then the hem's (two lip rows and
    three inside), each C vertices. Per vertex: the column and the arc length down the knit from the top edge (mm),
    continued round each lip and inside (negative up in the cuff, past the hem's length in the hem's turn)."""
    C = WARMER_COLS
    reg = m["region"][:m["nl"]]
    n_out, n_in = int((reg == REG["knit"]).sum()), int((reg == REG["turned"]).sum())
    if n_out % C or n_in % C or n_out + n_in != m["nl"]:
        raise RuntimeError(f"warmer: {n_out} knit + {n_in} turned faces is not {C} columns")
    NR, n_cuff = n_out // C + 1, n_in // C - 8
    base, hb = NR * C, (NR + n_cuff + 3) * C
    checks = [(0, {0, C, C + 1, 1}), (n_out - 1, {(NR - 2) * C + C - 1, (NR - 1) * C + C - 1, (NR - 2) * C, (NR - 1) * C}),
              (n_out, {0, 1, base, base + 1}), (n_out + (n_cuff + 3) * C, {(NR - 1) * C, (NR - 1) * C + 1, hb, hb + 1})]
    for f, want in checks:
        if set(face_verts(m, f).tolist()) != want:
            raise RuntimeError(f"warmer face {f}: {sorted(face_verts(m, f).tolist())}, expected the grid's {sorted(want)}")
    co = m["co"]
    if not (co[:hb + 5 * C, 0] > 0).all():
        raise RuntimeError("warmer: the left half's vertices aren't first")
    outer = co[:base].reshape(NR, C, 3)
    S = np.concatenate([np.zeros((1, C)), np.cumsum(np.linalg.norm(np.diff(outer, axis=0), axis=2), 0)], 0) * 1000
    s_v = np.full(len(co), np.nan)
    s_v[:base] = S.ravel()

    def turned(first, start, rows, sign, s0):
        seq = np.array([first] + [co[start + r * C:start + (r + 1) * C] for r in range(rows)])
        arc = np.cumsum(np.linalg.norm(np.diff(seq, axis=0), axis=2), 0) * 1000
        for r in range(rows):
            s_v[start + r * C:start + (r + 1) * C] = s0 + sign * arc[r]
    turned(outer[0], base, n_cuff + 3, -1.0, 0.0)
    turned(outer[-1], hb, 5, 1.0, S[-1])
    circ = np.linalg.norm(np.roll(outer, -1, axis=1) - outer, axis=2).sum(axis=1) * 1000
    z_row = outer[:, :, 2].mean(axis=1)
    return dict(NR=NR, n_cuff=n_cuff, s_v=s_v, circ=circ, z_row=z_row, length_mm=S[-1])


def bake():
    t0 = time.time()
    coll = bpy.data.collections.get(COLLECTION)
    names = sorted(o.name for o in coll.all_objects if o.type == "MESH") if coll else []
    if names != sorted(PIECES):
        raise RuntimeError(f"{COLLECTION} holds {names}; this script's piece list is {sorted(PIECES)}")
    meshes = [tl.mesh_arrays(_ob(n], {"group": "PP_UVGroup", "region": "PP_Region"}, mirrored=True)
              for n in PIECES]
    up = meshes[UPPER]                     # the right shoe's badge faces have their own UVs (stage 5); the eyestays'
    right_badge = np.flatnonzero(up["group"] == G["badge"])               # deletion moved their indices, so find them
    right_badge = right_badge[right_badge >= up["nl"]]
    if len(right_badge) != len(UV["badge"]["right_faces"]):
        raise RuntimeError(f"{len(right_badge)} right badge faces, the stage-5 report has {len(UV['badge']['right_faces'])}")
    up["laid"] = np.concatenate([up["laid"], right_badge])
    tex = tl.bake_texels(meshes, SIZE)
    idx, piece, face, P = tex["idx"], tex["piece"], tex["face"], tex["P"]
    n = len(idx)
    log(f"raster {n} texels ({100 * n / SIZE ** 2:.1f}%), {time.time() - t0:.0f} s")
    group = np.zeros(n, np.uint8)
    region = np.zeros(n, np.uint8)
    ca = np.full(n, np.nan, np.float32)      # sole: round the sole (mm); warmer: column from the seam
    cb = np.full(n, np.nan, np.float32)      # sole: profile point k; warmer: down the knit (mm)
    cc = np.full(n, np.nan, np.float32)      # sole: profile arc length (mm)
    meta = {}

    def interp(w, vals):
        return np.einsum("nk,nk->n", w, vals)
    for p, m in enumerate(meshes):
        sel = np.flatnonzero(piece == p)
        group[sel] = m["group"][face[sel]]
        region[sel] = m["region"][face[sel]]
        lt, w = tex["tri"][sel], tex["bary"][sel]
        uniq, inv = np.unique(lt, return_inverse=True)
        if p == SOLE:
            R = sole_stations(m)
            s, k, prof, j, cum, length = tl.sole_grid(m, uniq, K_SOLE, R, ref_k=EDGE_OUT)
            ca[sel], cb[sel], cc[sel] = interp(w, s[inv]), interp(w, k[inv]), interp(w, prof[inv])
            ring = m["co"][np.arange(R) * K_SOLE + EDGE_OUT]
            step = np.linalg.norm(np.roll(ring, -1, axis=0) - ring, axis=1)
            s_station = np.concatenate([[0], np.cumsum(step)[:-1]]) * 1000
            toe = int(np.argmax(ring[:, 1]))
            meta["sole"] = dict(stations=R, length_mm=round(length, 1), toe_station=toe, toe_s_mm=round(float(s_station[toe]), 1),
                                under=[j_ * K_SOLE + K_SOLE - 1 for j_ in range(R)])
        if p == WARMER:
            wg = warmer_grid(m)
            C = WARMER_COLS
            w_isl, by_edge = tl.face_islands(m, list(range(m["nl"])))
            base = wg["NR"] * C
            cut_cols = [int(m["ev"][e][0] % C) for e, fs in by_edge.items() if len(fs) == 2 and w_isl[fs[0]] != w_isl[fs[1]]
                        and all(m["group"][f] == G["knit"] for f in fs) and max(m["ev"][e]) < base
                        and m["ev"][e][0] % C == m["ev"][e][1] % C]
            seam = int(np.bincount(cut_cols).argmax()) if cut_cols else C // 2
            v = m["lv"][m["tl"][uniq]]
            col = ((v % C) - seam) % C
            col = np.where((col.max(axis=1, keepdims=True) - col.min(axis=1, keepdims=True) > C / 2) & (col < C / 2),
                           col + C, col).astype(np.float32)
            ca[sel], cb[sel] = interp(w, col[inv]), interp(w, wg["s_v"][v].astype(np.float32)[inv])
            calf = wg["z_row"] > 0.38
            meta["warmer"] = dict(rows=wg["NR"], n_cuff=wg["n_cuff"], seam_column=seam, seam_cut_edges=len(cut_cols),
                                  length_mm=round(float(np.median(wg["length_mm"])), 1),
                                  calf_circumference_mm=round(float(np.median(wg["circ"][calf])), 1),
                                  circumference_mm=dict(min=round(float(wg["circ"].min()), 1),
                                                        max=round(float(wg["circ"].max()), 1)),
                                  calf_rows=int(calf.sum()))
    log(f"coordinates {time.time() - t0:.0f} s: { {k: v for k, v in meta.items() if k != 'sole'} }, sole "
        f"{ {k: v for k, v in meta['sole'].items() if k != 'under'} }")

    # lines, measured in 3D
    ld = np.full(n, np.inf, np.float32)
    ls_ = np.zeros(n, np.float32)
    lc = np.zeros(n, np.uint8)
    up = meshes[UPPER]
    left = np.arange(up["nl"])
    body = left[np.isin(up["region"][left], (REG["upper"], REG["collar"]))]
    cen = np.array([up["co"][face_verts(up, f)].mean(axis=0) for f in body])
    nb = face_normals(up, body)
    # the vamp's edge: where the plane through VAMP's two points crosses the upper's sides below the lacing
    (y0, z0), (y1, z1) = VAMP
    slope = (y0 - y1) / (z0 - z1)
    field = up["co"][:, 1] - (y1 + slope * (up["co"][:, 2] - z1))
    nrm_b = nb
    sides = body[(np.abs(nrm_b[:, 0]) > 0.25) & (cen[:, 2] < 0.080) & (cen[:, 2] > 0.030)]
    pts, paths = tl.level_chains(up, field, sides)
    vs = np.flatnonzero((piece == UPPER) & np.isin(region, (REG["upper"], REG["collar"])))
    d, s, _ = tl.kd_query(tl.sample_chains(paths, pts, LINE["vamp"]), P[vs])
    near = d * 1000 < 8.0
    ld[vs[near]], ls_[vs[near]], lc[vs[near]] = d[near] * 1000, s[near] * 1000, LINE["vamp"]
    meta["vamp"] = dict(chains=len(paths), points=len(pts), slope_dy_dz=round(slope, 3),
                        z_mm=[round(float(pts[:, 2].min()) * 1000, 1), round(float(pts[:, 2].max()) * 1000, 1)] if len(pts) else None)
    log(f"lines {time.time() - t0:.0f} s: {meta['vamp']}")

    log(f"bake ambient occlusion at {SIZE}, {AO_SAMPLES} samples, distance {AO_DISTANCE} m")
    ao_img = tl.bake_ao(meshes, SIZE, AO_DISTANCE, AO_SAMPLES, "PP_ShoesTexBake")
    log(f"ao {time.time() - t0:.0f} s")
    CACHE.mkdir(parents=True, exist_ok=True)
    np.savez(CACHE / "bake.npz", idx=idx.astype(np.int32), P=P.astype(np.float32), N=tex["N"].astype(np.float16),
             piece=piece.astype(np.uint8), group=group, region=region, ca=ca, cb=cb, cc=cc, ld=ld, ls=ls_, lc=lc,
             ao_img=ao_img.astype(np.float16), meta=json.dumps(meta))
    log(f"cached {CACHE / 'bake.npz'} {time.time() - t0:.0f} s")


def load_bake():
    cache = CACHE / "bake.npz"
    if "rebake" in OPTS or not cache.is_file() or cache.stat().st_mtime < WORKBENCH.stat().st_mtime:
        bake()
    z = np.load(cache)
    return {k: z[k] for k in z.files}


# --------------------------------------------------------------------------------------------- the knit swatch

def period(profile, lo, hi):
    """The dominant period (px) of a 1-D profile between lo and hi cycles a frame, refined by a parabola."""
    p = (profile - profile.mean()) * np.hanning(len(profile))
    F = np.abs(np.fft.rfft(p))
    k = int(np.argmax(F[lo:hi])) + lo
    a, b, c = F[k - 1], F[k], F[k + 1]
    return len(profile) / (k + 0.5 * (a - c) / (a - 2 * b + c))


def wrap_resample(img, per, count, axis):
    """img resampled along axis so its length holds exactly `count` periods of `per` px, and repeats without a seam:
    within a margin of each end it blends toward the same picture one span (count x per) further in, which is in phase."""
    n = img.shape[axis]
    span = count * per
    x0 = (n - span) / 2
    fade = max(4.0, min(x0 - 1.0, 0.6 * per)) * n / span           # in output px
    xo = np.arange(n) + 0.5
    xs = x0 + xo * span / n - 0.5

    def take(x):
        x = np.clip(x, 0, n - 1.001)
        i = np.floor(x).astype(int)
        t = (x - i).astype(np.float32)
        a, b = np.take(img, i, axis), np.take(img, i + 1, axis)
        shape = [1] * img.ndim
        shape[axis] = n
        t = t.reshape(shape)
        return a * (1 - t) + b * t
    wr = 0.5 * tl.smoothstep(n - fade, n, xo)
    wl = 0.5 * tl.smoothstep(fade, 0, xo)
    shape = [1] * img.ndim
    shape[axis] = n
    wr, wl = wr.reshape(shape).astype(np.float32), wl.reshape(shape).astype(np.float32)
    return take(xs) * (1 - wr - wl) + take(xs - span) * wr + take(xs + span) * wl


def knit_tile(n_rib_hint):
    """The swatch as a seamless tile: (rgb relative to its mean luminance, rib height (x only), fine height), its mean
    linear colour, and its measurements."""
    rgb = tl.lin(tl.load_png(SWATCH)[..., :3]).astype(np.float32)
    mean = rgb.reshape(-1, 3).mean(0)
    rgb = rgb / np.maximum(tl.box_blur(rgb, KNIT["flat_px"]), 1e-4) * mean        # the slow drift out
    lum = np.sqrt(np.clip(rgb @ LUM, 0, None))
    p_rib = period(lum.mean(axis=0), 4, 60)
    # stitch rows: the strongest vertical frequency of the image with the ribs taken out, averaged over columns
    detr = lum - lum.mean(axis=0, keepdims=True)
    spec = np.abs(np.fft.rfft(detr * np.hanning(detr.shape[0])[:, None], axis=0)).mean(axis=1)
    k = int(np.argmax(spec[20:200])) + 20
    p_row = detr.shape[0] / (k + 0.5 * (spec[k - 1] - spec[k + 1]) / (spec[k - 1] - 2 * spec[k] + spec[k + 1]))
    m = n_rib_hint
    rows = int((rgb.shape[0] - 2 * 0.6 * p_rib) // p_row)
    img = np.concatenate([rgb, lum[..., None]], 2)
    img = wrap_resample(img, p_rib, m, 1)
    img = wrap_resample(img, p_row, rows, 0)
    rgb, lum = img[..., :3], img[..., 3]
    rel = rgb / float(mean @ LUM)
    # The rib's height: the swatch's own section is a flat top with a groove 1.3 mm wide and 2.8 SD deep (measured), a
    # one-texel cliff at 2.6 texels a mm; the source's ribs read rounded. So a rounded rib (a cosine) with a softer
    # groove (sigma 0.09 of the pitch [mine]), both placed at the swatch's own grooves; the painted groove stays in the tone.
    tw = lum.shape[1]
    ph = ((np.arange(tw) + 0.5) / (tw / m)) % 1.0
    folded = np.array([lum.mean(axis=0)[(ph * 64).astype(int) == b].mean() for b in range(64)])
    ph_g = (int(np.argmin(folded)) + 0.5) / 64
    dg = (ph - ph_g + 0.5) % 1.0 - 0.5
    rib = -np.cos(2 * np.pi * dg) * 0.5 - np.exp(-(dg / 0.09) ** 2)
    rib = (rib - rib.mean()) / rib.std()
    detr = lum - lum.mean(axis=0, keepdims=True)                 # the stitches only: the rib's section (and groove) out
    fine = detr - tl.box_blur(detr, KNIT["fine_px"])
    fine = np.clip(fine / fine.std(), -2.5, 2.5)
    rel = tl.box_blur(rel, 1)                                                      # a texel spans 3-4 tile px
    fine = tl.box_blur(fine, 2)                                                    # its relief a little more: no cliffs
    info = dict(rib_px=round(p_rib, 2), row_px=round(p_row, 2), ribs_in_tile=m, rows_in_tile=rows,
                rib_mm_at_frame=round(p_rib * FRAME_MM / 1024, 2), row_mm_at_frame=round(p_row * FRAME_MM / 1024, 2),
                mean_linear=[round(float(c), 4) for c in mean], mean_srgb=[round(float(c), 3) for c in tl.srgb(mean)])
    return rel.astype(np.float32), rib.astype(np.float32), fine.astype(np.float32), mean, info


def rib_count(circ_mm, rib_mm):
    """A rib count near circ / rib that a tile of 12 to 14 ribs divides, so the knit closes round the leg."""
    best = None
    for n in range(12, 120):
        m = next((t for t in KNIT["tile_counts"] if n % t == 0), None)
        if m and (best is None or abs(n - circ_mm / rib_mm) < abs(best[0] - circ_mm / rib_mm)):
            best = (n, m)
    return best


# --------------------------------------------------------------------------------------------- the painted lacing

def lacing_frame():
    """The lacing's frame on the left shoe's upper, from the modelled eyelets' centres (hidden in the workbench): the
    throat's centreline through the middle of each old pair, projected on the upper, extended up under the warmer and
    down past the bottom pair; stations every 2 mm along it, each with its surface profile across (marched over the
    upper both ways: the chord offset along the station's lateral direction, the arc length, and x). Returns the frame
    and the eyelets' and the eyestays' edges' (s, u): s mm along the centreline, u mm of arc across it (+ outward)."""
    ob = _ob(OLD_EYELETS]
    m = tl.mesh_arrays(ob)
    co = m["co"]
    parent = list(range(len(co)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for f in range(len(m["ls"])):
        vs = m["lv"][m["ls"][f]:m["ls"][f] + m["lt"][f]].tolist()
        for a in vs[1:]:
            parent[find(a)] = find(vs[0])
    comps = {}
    for v in range(len(co)):
        comps.setdefault(find(v), []).append(v)
    cents = np.array([co[vs].mean(axis=0) for vs in comps.values()])
    cents = cents[cents[:, 0] > 0]
    if len(cents) != 16:
        raise RuntimeError(f"{len(cents)} modelled eyelets on the left shoe, expected 16")
    # two rows of 8: split by x (the rows run along y and z, 18-28 mm apart across), each sorted along the throat
    axis = np.linalg.svd(cents - cents.mean(axis=0))[2][0]
    rows_ = [cents[cents[:, 0] <= np.median(cents[:, 0])], cents[cents[:, 0] > np.median(cents[:, 0])]]
    rows_ = [r[np.argsort(r @ axis * np.sign(axis[2]))] for r in rows_]
    cents = np.stack(rows_, axis=1)                                        # (8, inner/outer, 3), bottom first
    up = tl.mesh_arrays(_ob("PP_ShoeUpper"], mirrored=True)
    polys = [up["lv"][up["ls"][f]:up["ls"][f] + up["lt"][f]].tolist() for f in range(up["nl"])]
    bvh = BVHTree.FromPolygons([Vector(c) for c in up["co"]], polys)

    def surf(p):
        loc, nrm, _, _ = bvh.find_nearest(Vector(p))
        return np.array(loc), np.array(nrm)
    mids = np.array([surf(c.mean(axis=0))[0] for c in cents])
    # extend: down along the first span, up along the last, each point put on the surface
    t_lo = (mids[0] - mids[1]) / np.linalg.norm(mids[0] - mids[1])
    t_hi = (mids[-1] - mids[-2]) / np.linalg.norm(mids[-1] - mids[-2])
    lo = [surf(mids[0] + t_lo * k * 0.004)[0] for k in range(6, 0, -1)]
    hi = []
    for k in range(1, int(LACING["extend_top"] / 4) + 1):                 # up to the collar's front, not over it
        q = mids[-1] + t_hi * k * 0.004
        p_, _ = surf(q)
        if np.linalg.norm(p_ - q) > 0.003 or p_[2] > COLLAR_FRONT_Z - 0.003:
            break
        hi.append(p_)
    line = np.array(lo + list(mids) + hi)
    seg = np.linalg.norm(np.diff(line, axis=0), axis=1)
    S_line = np.concatenate([[0], np.cumsum(seg)])
    s_st = np.arange(0, S_line[-1], 0.002)
    C = np.array([surf([np.interp(s, S_line, line[:, k]) for k in range(3)])[0] for s in s_st])
    for _ in range(4):                                                      # smooth it a little, keep it on the surface
        C[1:-1] = [surf(q)[0] for q in (C[:-2] + 2 * C[1:-1] + C[2:]) / 4]
    S = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    Nc = np.array([surf(c)[1] for c in C])
    Lat = np.cross(T, Nc)
    Lat *= np.sign(Lat[:, :1])                                              # + toward +x, the outer side
    Lat /= np.linalg.norm(Lat, axis=1, keepdims=True)
    step = 0.00025
    prof = []
    grid = []                                    # every marched point: x, y, z, s, u, the march's direction (+u)
    for i_st, (c, l) in enumerate(zip(C, Lat)):
        rows = {}
        for sign in (1, -1):
            p, dirn, arc = c.copy(), sign * l, 0.0
            pts = [(0.0, 0.0, 0.0)]
            while arc < 0.050:
                q, nq = surf(p + dirn * step)
                arc += float(np.linalg.norm(q - p))
                dn = q - p
                dn -= nq * (dn @ nq)
                if np.linalg.norm(dn) < 1e-9:
                    break
                dirn = dn / np.linalg.norm(dn)
                p = q
                pts.append((float((q - c) @ l), sign * arc, float(q[0] - c[0])))
                grid.append((*q, S[i_st], sign * arc, *(sign * dirn)))
            r_ = np.array(pts)
            a_ = np.abs(r_[:, 0])
            run = np.maximum.accumulate(a_)
            back = np.flatnonzero(a_ < run - 0.0005)                  # the surface has turned away: stop there
            r_ = r_[:back[0]] if len(back) else r_
            r_[:, 0] = sign * (np.maximum.accumulate(np.abs(r_[:, 0])) + np.arange(len(r_)) * 1e-9)   # monotone for interp
            rows[sign] = r_
        both = np.concatenate([rows[-1][::-1], rows[1][1:]])
        prof.append(both)
        grid.append((*c, S[i_st], 0.0, *l))
    s_eye = np.array([S[np.argmin(np.linalg.norm(C - mm, axis=1))] for mm in mids])

    def side_of(i, sign):
        pr = prof[i]
        side = pr[pr[:, 1] * sign >= 0]
        return side[np.argsort(np.abs(side[:, 1]))]

    def u_at(i, dx):                                     # arc (mm) where |x - x_c| first reaches dx, (outer, inner)
        out = []
        for sign in (1, -1):
            side = side_of(i, sign)
            k = np.flatnonzero(np.abs(side[:, 2]) >= dx / 1000)
            out.append(float(np.interp(dx / 1000, np.abs(side[:k[0] + 1, 2]), np.abs(side[:k[0] + 1, 1]))) * 1000
                       if len(k) else np.nan)
        return out

    def x_at(i, uu):                                     # |x - x_c| (mm) at arc uu each side
        return [float(np.interp(uu[k] / 1000, np.abs(side_of(i, sg)[:, 1]), np.abs(side_of(i, sg)[:, 2]))) * 1000
                for k, sg in enumerate((1, -1))]
    # The front view's pairs are the ones below the warmer (z 65-107 mm); higher up the shaft narrows. Eyestays are cut
    # with their rows parallel to the throat, so each row keeps one arc from the centreline: the mean arc that puts the
    # pairs below 110 mm at the measured x, held all the way up.
    st_eye = [int(np.argmin(np.abs(S - s))) for s in s_eye]
    low = [i for i in st_eye if C[i][2] < 0.110]
    u_row = np.nanmean([u_at(i, LACING["eyelet_x"]) for i in low], axis=0)
    u_edge_row = np.nanmean([u_at(i, LACING["edge_x"]) for i in low], axis=0)
    u_eye = np.tile(u_row, (len(s_eye), 1))
    u_edge = np.tile(u_edge_row, (len(S), 1))
    x_eye = [[round(v, 1) for v in x_at(i, u_row)] for i in st_eye]
    return dict(S=S * 1000, C=C, T=T, Lat=Lat, Nc=Nc, prof=prof, grid=np.array(grid), s_eye=s_eye * 1000, u_eye=u_eye, u_edge=u_edge, x_eye=x_eye,
                z_eye=[round(float(C[i][2]) * 1000, 1) for i in st_eye], low_pairs=len(low),
                old_pairs_mm=[round(float(np.linalg.norm(c[1] - c[0])) * 1000, 1) for c in cents])


def lacing_coords(fr, Pm, Nn):
    """(s, u) mm per point (mm): the nearest point of the marched grid (stations 2 mm apart, each marched across the
    upper in 0.25 mm steps), refined along its station's tangent and its march's direction. Points more than 3 mm
    from the grid are outside it (u NaN)."""
    from mathutils.kdtree import KDTree as KD
    g = fr["grid"]
    G = g[:, :3] * 1000
    kd = KD(len(G))
    for i, c in enumerate(G):
        kd.insert(c, i)
    kd.balance()
    hit = [kd.find(p) for p in Pm.tolist()]
    near = np.array([h[1] for h in hit], np.int64)
    dist = np.array([h[2] for h in hit])
    rel = Pm - G[near]
    st = np.clip(np.searchsorted(fr["S"], g[near, 3] * 1000 - 1e-6), 0, len(fr["S"]) - 1)
    s = g[near, 3] * 1000 + np.einsum("ij,ij->i", rel, fr["T"][st])
    u = g[near, 4] * 1000 + np.einsum("ij,ij->i", rel, g[near, 5:8])
    u[dist > 3.0] = np.nan
    return s, u, np.zeros(len(Pm))


def seg_dist(s, u, a, b):
    """Distance (mm) from points (s, u) to the segment a-b, the position along it (mm) and the signed offset across."""
    d = np.array(b) - np.array(a)
    L = float(np.hypot(*d))
    e = d / L
    rs, ru = s - a[0], u - a[1]
    along = rs * e[0] + ru * e[1]
    across = -rs * e[1] + ru * e[0]
    t = np.clip(along, 0, L)
    dist = np.hypot(rs - t * e[0], ru - t * e[1])
    return dist, along, across, L


# --------------------------------------------------------------------------------------------- compose

def scan(name, kind):
    a = tl.load_png(CC0 / name)[..., :3].mean(axis=2) if kind == "rgb" else tl.load_png(CC0 / name)[..., 0]
    a = a - a.mean()
    return a / max(float(a.std()), 1e-6)


def compose(d):
    t0 = time.time()
    rep = {}
    idx = d["idx"].astype(np.int64)
    n = len(idx)
    row, col = idx // SIZE, idx % SIZE
    P = d["P"].astype(np.float64)
    Pm = (P * 1000).astype(np.float32)
    Nn = d["N"].astype(np.float32)
    piece, group, region = d["piece"], d["group"], d["region"]
    ca, cb, cc, ld, ls_, lc = d["ca"], d["cb"], d["cc"], d["ld"], d["ls"], d["lc"]
    meta = json.loads(str(d["meta"]))
    tpmm = np.array([UV["groups"][g]["texels_per_m"] * UV_SCALE / 1000 for g in GROUPS], np.float32)[group]
    umm, vmm = col / tpmm, row / tpmm
    ao = tl.sample_ao(d["ao_img"].astype(np.float32), idx, SIZE)

    H = np.zeros(n, np.float32)
    tone = np.full(n, 0.8, np.float32)
    rough = np.full(n, 0.8, np.float32)
    metal = np.zeros(n, np.float32)
    cast = np.ones((n, 3), np.float32)
    dye = np.full(n, "Leather_Secondary", object)
    thread = np.zeros(n, np.float32)
    hole = np.zeros(n, np.float32)

    def rows(sel, offsets, pitch=3.0, width=0.6):
        for off in offsets:
            t_, h_ = tl.stitch(ld[sel], ls_[sel], off, pitch, width)
            thread[sel] = np.maximum(thread[sel], t_)
            hole[sel] = np.maximum(hole[sel], h_)

    # ================================================================= canvas: the upper, collar, badge patches
    L = np.flatnonzero(piece == UPPER)
    cv = CANVAS
    wh, gap = tl.plain_weave(umm[L], vmm[L], cv["pitch"])
    slub = tl.fbm(np.stack([umm[L] * 0.12, vmm[L] * 2.5, np.zeros(len(L))], 1).astype(np.float32), 1.0, 2, 13)
    H[L] = cv["height"] * (wh - float(wh.mean()))
    tone[L] = TONE["canvas"] * (1 + cv["tone"] * (wh - 0.5) - cv["gap_tone"] * gap + cv["slub"] * slub
                                + 0.006 * tl.fbm(Pm[L], 25.0, 3, 11))
    rough[L] = ROUGH["canvas"] + 0.03 * gap
    dye[L] = "Leather_Primary"
    rep["canvas"] = dict(cv, texels_per_thread=round(float(np.median(tpmm[L])) * cv["pitch"], 2))
    # faint flex creases across the vamp behind the toe, where a sneaker bends at the ball (the Aerobics sneakers')
    up = L[region[L] == REG["upper"]]
    y_heel, y_toe = float(Pm[up, 1].min()), float(Pm[up, 1].max())
    ball = y_heel + 0.66 * (y_toe - y_heel)
    v = up[Nn[up, 2] > 0.3]
    xc = float(np.median(Pm[v, 0]))
    crease = np.zeros(n, np.float32)
    rng = np.random.default_rng(17)
    for i, dy in enumerate((-12.0, -6.0, 0.5, 6.5)):
        y_i = ball + dy + rng.uniform(-1, 1)
        half = rng.uniform(18, 26)
        depth, width = rng.uniform(0.6, 1.0), rng.uniform(0.7, 0.95)
        x_rel = Pm[v, 0] - xc + rng.uniform(-4, 4)
        y_eff = Pm[v, 1] + 1.4 * np.sin(x_rel / 8 + rng.uniform(0, 6.3)) + 1.2 * tl.fbm(Pm[v], 14.0, 2, 30 + i)
        crease[v] = np.maximum(crease[v], depth * np.exp(-((y_eff - y_i) / width) ** 2)
                               * tl.smoothstep(half, half * 0.5, np.abs(x_rel)) * tl.smoothstep(0.3, 0.6, Nn[v, 2]))
    H -= 0.15 * crease
    tone -= 0.04 * crease
    rough += 0.04 * crease
    rep["creases"] = dict(ball_y_mm=round(ball, 1), texels=int((crease > 0.1).sum()))
    # the vamp's edge: the quarter (behind) laps over the vamp, a 0.25 mm step, its edge rounded, a shadow in front,
    # two rows of stitches behind it; the doubled canvas thins out again 5 to 8 mm behind the edge, where the lap ends
    vm = np.flatnonzero(lc == LINE["vamp"])
    (y0, z0), (y1, z1) = VAMP
    slope = (y0 - y1) / (z0 - z1)
    behind = (Pm[vm, 1] - 1000 * (y1 + slope * (P[vm, 2] - z1))) < 0
    dist = ld[vm]
    H[vm] += np.where(behind, 0.25 * tl.smoothstep(0.0, 0.8, dist) * tl.smoothstep(8.0, 5.0, dist), 0.0)
    tone[vm] *= np.where(behind, 1.0, 1 - 0.10 * np.exp(-(dist / 0.7) ** 2))
    bk = vm[behind]
    rows(bk, (1.5, 3.2), pitch=2.6, width=0.5)
    rep["vamp"] = dict(texels=len(vm), behind=int(behind.sum()), **meta["vamp"])

    # ================================================================= the painted lacing (docstring)
    lc_ = LACING
    fr = lacing_frame()
    Z = L[(P[L, 0] > 0)]
    s_all, u_all, near_mm = lacing_coords(fr, Pm[Z].astype(np.float64), Nn[Z].astype(np.float64))
    keep = np.isfinite(u_all) & (near_mm < 55) & (s_all > fr["S"][0] - 1) & (s_all < fr["S"][-1] + 1)
    Z, s, u = Z[keep], s_all[keep], u_all[keep]
    st = np.clip(np.searchsorted(fr["S"], s), 1, len(fr["S"]) - 1)
    w_ = (s - fr["S"][st - 1]) / (fr["S"][st] - fr["S"][st - 1])
    ue = fr["u_edge"]
    edge = np.where(u >= 0, ue[st - 1, 0] * (1 - w_) + ue[st, 0] * w_, ue[st - 1, 1] * (1 - w_) + ue[st, 1] * w_)
    # the tongue: a rounded U, open at the top, its bottom throat_below mm under the bottom pair; sdf > 0 on the eyestays
    s_end = fr["s_eye"][0] - lc_["throat_below"]
    r_ = lc_["throat_r"]
    qx = np.abs(u) - (edge - r_)
    qy = (s_end + r_) - s
    sdf = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r_
    inside = 1 - tl.smoothstep(-0.2, 0.6, sdf)
    if "debug" in OPTS:
        np.savez(CACHE / "lacing-debug.npz", idx=idx[Z], s=s, u=u, sdf=sdf, P=Pm[Z], allZ=idx[L[P[L, 0] > 0]],
                 s_all=s_all, u_all=u_all, near=near_mm, C=fr["C"], Nc=fr["Nc"], grid=fr["grid"], S=fr["S"])
    H[Z] -= lc_["tongue_drop"] * inside
    tone[Z] *= 1 - (1 - lc_["tongue_shade"]) * inside
    tone[Z] *= 1 - lc_["edge_shadow"] * np.exp(-(np.maximum(-sdf, 0) / 1.2) ** 2) * inside
    along = np.where(qy > 0, s_end + r_ - np.maximum(edge - np.abs(u), 0), s)      # along the edge, round the U (mm)
    t_, h_ = tl.stitch(sdf.astype(np.float32), along.astype(np.float32), lc_["stitch_off"], 2.6, 0.5)
    thread[Z] = np.maximum(thread[Z], t_)
    hole[Z] = np.maximum(hole[Z], h_)
    H += 0.12 * thread - 0.09 * hole
    tone += 0.015 * thread - 0.20 * hole
    rough = np.where(thread > 0.3, ROUGH["thread"], rough)
    rep["stitch_texels"] = int((thread > 0.3).sum())
    # the eyelets: metal rings on the eyestays, a dark hole in each
    eyes = [(float(se), sg * float(ue_[0 if sg > 0 else 1])) for se, ue_ in zip(fr["s_eye"], fr["u_eye"]) for sg in (1, -1)]
    ring = np.zeros(len(Z), np.float32)
    ring_h = np.zeros(len(Z), np.float32)
    in_hole = np.zeros(len(Z), np.float32)
    for (se, ue_) in eyes:
        r = np.hypot(s - se, u - ue_)
        mk = tl.smoothstep(lc_["ring_in"] - 0.15, lc_["ring_in"] + 0.10, r) * tl.smoothstep(lc_["ring_out"] + 0.12,
                                                                                           lc_["ring_out"] - 0.12, r)
        ring = np.maximum(ring, mk)
        ring_h = np.maximum(ring_h, lc_["ring_h"] * np.sin(np.pi * np.clip((r - lc_["ring_in"]) / (lc_["ring_out"] - lc_["ring_in"]), 0, 1)))
        in_hole = np.maximum(in_hole, tl.smoothstep(lc_["ring_in"] + 0.05, lc_["ring_in"] - 0.25, r))
    Hz, tz, rz = H[Z].copy(), tone[Z].copy(), rough[Z].copy()
    Hz = Hz + ring_h - 0.25 * in_hole
    tz = tz * (1 - ring) + TONE["metal"] * (1 + 0.04 * tl.fbm(Pm[Z], 1.5, 2, 81)) * ring
    tz = tz * (1 - in_hole) + lc_["hole_tone"] * in_hole
    rz = rz * (1 - ring) + (ROUGH["metal"] + 0.05 * (tl.fbm(Pm[Z], 0.8, 2, 82) + 1)) * ring
    # the laces: a bar across the bottom pair, then an X from each pair to the next, each lace over the one before; a lace
    # rides over the one under it, shades what it lies on, and goes into the eyelet's hole at each end
    E = lambda e, sg: (float(fr["s_eye"][e]), sg * float(fr["u_eye"][e][0 if sg > 0 else 1]))   # noqa: E731
    laces = [(E(0, -1), E(0, 1))]
    for e in range(7):
        a_, b_ = ((E(e, -1), E(e + 1, 1)), (E(e, 1), E(e + 1, -1)))
        laces += [a_, b_] if e % 2 == 0 else [b_, a_]
    hw = lc_["lace_half"]
    lace_any = np.zeros(len(Z), np.float32)
    lens = []
    for a_, b_ in laces:
        dist, al, ac, Ln = seg_dist(s, u, a_, b_)
        lens.append(round(Ln, 1))
        ends = tl.smoothstep(0.2, 0.9, al) * tl.smoothstep(Ln - 0.2, Ln - 0.9, al)    # into the holes (0.2-0.9 mm in)
        cov = tl.smoothstep(hw + 0.12, hw - 0.12, dist) * ends
        prof_ = np.clip(1 - (dist / hw) ** 2, 0, 1)
        braid = 0.5 + 0.5 * np.cos(2 * np.pi * (al + 0.8 * ac * np.sign(ac + 1e-6)) / lc_["braid"])
        sh = lc_["shadow"] * np.exp(-(np.maximum(dist - hw, 0) / lc_["shadow_mm"]) ** 2) * (1 - cov) * ends
        tz *= 1 - sh * (1 - in_hole)
        lace_tone = TONE["lace"] * (0.93 + 0.07 * braid)
        lift = np.where(in_hole > 0.5, -0.15, 0.0)
        Hz = Hz * (1 - cov) + (Hz + lc_["lace_h"] * prof_ + 0.02 * braid * prof_ + lift) * cov
        tz = tz * (1 - cov) + lace_tone * np.where(in_hole > 0.3, 0.55, 1.0) * cov
        rz = rz * (1 - cov) + ROUGH["lace"] * cov
        lace_any = np.maximum(lace_any, cov)
    H[Z], tone[Z], rough[Z] = Hz, tz, rz
    metal[Z] = np.where(lace_any > 0.5, 0.0, ring)
    dye[Z[(ring > 0.5) & (lace_any < 0.5)]] = "Metal_Primary"
    lace_px = np.zeros(n, bool)
    lace_px[Z[lace_any > 0.5]] = True
    ring_px = np.zeros(n, bool)
    ring_px[Z[(ring > 0.5) & (lace_any < 0.5)]] = True
    rep["lacing"] = dict(LACING, frame_texels=len(Z), old_pair_spacing_mm=fr["old_pairs_mm"],
                         s_eyelets_mm=[round(float(x), 1) for x in fr["s_eye"]],
                         eyelet_spacing_mm=[round(float(x), 1) for x in np.diff(fr["s_eye"])],
                         u_eyelets_mm=[[round(float(a), 1) for a in x] for x in fr["u_eye"]],
                         u_edge_mm=[round(float(np.median(ue[:, 0])), 1), round(float(np.median(ue[:, 1])), 1)],
                         x_eyelets_mm=fr["x_eye"], z_eyelets_mm=fr["z_eye"], pairs_below_110mm=fr["low_pairs"],
                         lace_lengths_mm=lens, lace_texels=int(lace_px.sum()), ring_texels=int(ring_px.sum()))
    log(f"  lacing {time.time() - t0:.0f} s: {len(Z)} texels, eyelets s {rep['lacing']['s_eyelets_mm']} "
        f"u {rep['lacing']['u_eyelets_mm']}")


    # ================================================================= sole: white rubber foxing, the groove, the bumper
    S = np.flatnonzero(piece == SOLE)
    rub = tl.box_blur(scan("ambientcg_Rubber004/Rubber004_2K-PNG_Displacement.png", "r"), 1)
    rub /= rub.std()
    speck_src = scan("ambientcg_Rubber004/Rubber004_2K-PNG_Color.png", "rgb")
    kr = rub.shape[1] / RUBBER_MM
    rmicro = tl.bilinear(rub, umm[S] * kr, vmm[S] * kr)
    speck = tl.bilinear(speck_src, umm[S] * kr, vmm[S] * kr)
    del rub, speck_src
    kk = cb[S]
    side = np.isfinite(kk)
    tone[S] = TONE["sole"] * (1 + 0.010 * speck)
    rough[S] = ROUGH["sole"]
    H[S] = 0.008 * rmicro
    dye[S] = "Leather_Secondary"
    gr = side & (kk > K_GROOVE[0]) & (kk < K_GROOVE[2])
    tone[S[gr]] *= 1 - (1 - TONE["groove"] / TONE["sole"]) * (1 - np.abs(kk[gr] - K_GROOVE[1]))
    low = side & (kk >= K_BUMPER[1])
    tone[S[low]] = TONE["outsole"] * (1 + 0.012 * speck[low])
    rough[S[low]] = ROUGH["outsole"]
    # the cross-hatched bumper: diamonds between the groove and the outsole's step, BUMPER back_mm each side of the toe
    sm = meta["sole"]
    length = sm["length_mm"]
    band = side & (kk >= K_BUMPER[0]) & (kk <= K_BUMPER[1])
    B = S[band]
    ds = (ca[B] - sm["toe_s_mm"] + length / 2) % length - length / 2                 # mm along the ring from the toe
    up_mm = cc[B]                                                     # arc length down the profile (mm)
    bp = BUMPER["pitch"]
    g1 = np.abs(((ds + up_mm) / bp) % 1.0 - 0.5) * bp                 # mm from the nearest diagonal, each way
    g2 = np.abs(((ds - up_mm) / bp) % 1.0 - 0.5) * bp
    groove = np.maximum(np.exp(-((bp / 2 - g1) / BUMPER["groove"]) ** 2),
                        np.exp(-((bp / 2 - g2) / BUMPER["groove"]) ** 2))
    kf = kk[band]
    inside_band = tl.smoothstep(K_BUMPER[0], K_BUMPER[0] + 0.12, kf) * tl.smoothstep(K_BUMPER[1], K_BUMPER[1] - 0.08, kf)
    along = tl.smoothstep(BUMPER["back_mm"] + 1.0, BUMPER["back_mm"] - 1.0, np.abs(ds))
    hatch = groove * inside_band * along
    H[B] -= BUMPER["depth"] * hatch
    tone[B] *= 1 - 0.10 * hatch
    rep["bumper"] = dict(BUMPER, texels=int((hatch > 0.3).sum()), sole_length_mm=length, toe_s_mm=sm["toe_s_mm"])
    # the tread: a cross-hatched sole with a plain border (a vulcanised sneaker's), rubber micro on it
    T = np.flatnonzero((piece == SOLE) & (group == G["tread"]))
    x, y = Pm[T, 0], Pm[T, 1]
    tp = 4.0
    t1 = np.abs(((x + y) / tp) % 1.0 - 0.5)
    t2 = np.abs(((x - y) / tp) % 1.0 - 0.5)
    H[T] = 0.25 * tl.smoothstep(0.30, 0.42, np.maximum(t1, t2)) * -1 + 0.012 * tl.fbm(Pm[T], 0.8, 2, 61)
    tone[T] = TONE["tread"] * (1 + 0.03 * tl.fbm(Pm[T], 2.0, 2, 62))
    rough[T] = ROUGH["tread"]
    fb = np.flatnonzero((piece == SOLE) & (region == REG["footbed"]))
    tone[fb], rough[fb], H[fb] = TONE["footbed"], ROUGH["footbed"], 0.0
    ins = np.flatnonzero((piece == SOLE) & (region == REG["inside"]))
    tone[ins], rough[ins] = TONE["inside"], ROUGH["inside"]
    rep["sole"] = {k_: v_ for k_, v_ in sm.items() if k_ != "under"}

    # ================================================================= the warmers: the painted rib knit
    W = np.flatnonzero(piece == WARMER)
    wm = meta["warmer"]
    c_ref = wm["calf_circumference_mm"]
    rib0 = 8.1                                                                     # swatch rib at the frame, measured
    n_rib, m = rib_count(c_ref, rib0)
    rel, rib1d, fine, kmean, kinfo = knit_tile(m)
    rib_mm = c_ref / n_rib
    row_mm = rib_mm * kinfo["row_px"] / kinfo["rib_px"]
    tw, th_ = rel.shape[1], rel.shape[0]
    xr = ca[W] / WARMER_COLS * n_rib * (tw / m)                                    # tile px across
    yr = cb[W] / row_mm * (th_ / kinfo["rows_in_tile"])                            # tile px down
    sw = tl.bilinear(np.concatenate([rel, fine[..., None]], 2), xr, yr)
    ribh = np.interp(xr % tw, np.arange(tw) + 0.5, rib1d, period=tw)
    l = np.clip(sw[:, :3] @ LUM, 0.2, 2.0)
    tone[W] = TONE["knit"] * l
    chroma = kmean / float(kmean @ LUM)
    cast[W] = np.clip(sw[:, :3] / l[:, None] / chroma, 1 - KNIT["cast"], 1 + KNIT["cast"])
    if SWAP:                                   # white warmers: the pink swatch's tint showed as pink rib grooves
        cast[W] = 1.0
    hk = ribh + KNIT["fine_share"] * sw[:, 3]
    rough[W] = ROUGH["knit"] + 0.04 * np.clip(-sw[:, 3], -2, 2)
    dye[W] = "Cloth_Primary"
    base = H.copy()
    scale = 0.3
    knit_px = np.zeros(n, bool)
    knit_px[W] = True
    for it in range(4):
        H = base.copy()
        H[W] += scale * hk
        nrm = tl.height_to_normal(SIZE, idx, H, P, 1 / (tpmm * 1000))
        got = float(tl.tilt_degrees(nrm)[knit_px & (group == G["knit"])].mean())
        log(f"  knit scale {scale:.3f} mm: tilt {got:.2f} deg (target {KNIT['tilt']})")
        if abs(got - KNIT["tilt"]) < 0.15:
            break
        scale *= math.tan(math.radians(KNIT["tilt"])) / math.tan(math.radians(max(got, 0.1)))
    rep["knit"] = dict(KNIT, **kinfo, n_rib_round=n_rib, rib_mm=round(rib_mm, 2), row_mm=round(row_mm, 2),
                       height_scale_mm=round(scale, 4), swatch="reference/game/pop-princess/refpack/out/swatch-knit.png",
                       prompt="reference/game/pop-princess/refpack/prompts/swatch-knit.txt", **wm)

    # ================================================================= ambient occlusion, normals
    occl = np.where(piece == WARMER, 0.70, 0.78)
    tone = np.clip(tone * (1 - occl * (1 - ao)), 0.02, 1).astype(np.float32)
    rough = np.clip(rough, 0.08, 1).astype(np.float32)
    tl.check_finite(height=H, tone=tone, roughness=rough, cast=cast)
    tilt = tl.tilt_degrees(nrm)
    mats = dict(canvas=(piece == UPPER) & (group == G["canvas"]) & ~lace_px & ~ring_px, badge=group == G["badge"],
                sole=(piece == SOLE) & (group == G["rubber"]), tread=group == G["tread"], laces=lace_px, eyelets=ring_px,
                knit=(piece == WARMER) & (group == G["knit"]), lining=(piece == WARMER) & (group == G["lining"]))
    rep["nm_tilt_deg"] = {name: round(float(tilt[sel].mean()), 2) for name, sel in mats.items() if sel.any()}
    steps = tl.height_steps(SIZE, idx, H, P)
    rep["height_steps"] = {PIECES[p]: int((piece[steps] == p).sum()) for p in range(len(PIECES)) if (piece[steps] == p).any()}
    pos = np.full(SIZE * SIZE, -1, np.int64)
    pos[idx] = np.arange(n)
    for i in steps[:: max(1, len(steps) // 12)][:12]:
        for nb in (pos[min(idx[i] + 1, SIZE * SIZE - 1)], pos[min(idx[i] + SIZE, SIZE * SIZE - 1)]):
            if nb < 0:
                continue
            log(f"  step {PIECES[piece[i]]} reg {region[i]}/{region[nb]} grp {GROUPS[group[i]]}/{GROUPS[group[nb]]} "
                f"xyz {np.round(Pm[i], 1).tolist()} dist {np.linalg.norm(Pm[i] - Pm[nb]):.3f} mm H {H[i]:.3f}/{H[nb]:.3f} "
                f"a {ca[i]:.3f}/{ca[nb]:.3f} b {cb[i]:.2f}/{cb[nb]:.2f} uv {idx[i] % SIZE},{idx[i] // SIZE}")
    log(f"  normals {time.time() - t0:.0f} s, tilt {rep['nm_tilt_deg']}, steps {rep['height_steps']}")

    # ================================================================= default colours (linear): target / mean tone
    seen = (ao > 0.3) & ~np.isin(group, [G["inner"], G["tread"]])
    targets = {k_: (tl.lin(np.array(v_)), "set") for k_, v_ in TARGET.items()}
    targets["Cloth_Primary"] = (tl.lin(np.array(WHITE)), "white (the user, 2026-12-03)") if SWAP else         (kmean.astype(np.float64), "the swatch's mean colour")
    colours, solved = {}, {}
    for name, (tgt, src_) in sorted(targets.items()):
        sel = (dye == name) & seen
        mt = float(tone[sel].mean())
        c = tgt / (mt * tl.cone_weight(tl.CONES[name]))
        colours[name] = [round(float(v_), 4) for v_ in np.clip(c, 0, 1)]
        solved[name] = dict(source=src_, target_srgb=[round(float(v_), 3) for v_ in tl.srgb(tgt)], mean_tone=round(mt, 3),
                            texels=int((dye == name).sum()), clipped=bool((c > 1).any()))
    if set(dye.tolist()) - set(colours):
        raise RuntimeError(f"dye channels without a colour: {set(dye.tolist()) - set(colours)}")
    rep["dye"] = solved
    rep["colours_linear"] = colours

    atlas = tl.Atlas(SIZE, idx, 24)
    block = 128 * SIZE // 2048                       # the builder wants about 0.4% see-through (128 px at 2048)
    clear = atlas.clear_block(block, 16) or tl.free_block(SIZE, idx, block, 24)
    if clear is None:
        raise RuntimeError(f"no free {block} px block for the cut-out shader's see-through area")
    rep["clear_block_px"] = dict(x=clear[0], y_from_bottom=clear[1], size=block)
    maps = tl.encode_maps(atlas, tone, nrm, rough, metal, dye, clear, "Leather_Secondary", block, cast=cast)
    preview = tl.preview_maps(atlas, tone, nrm, dye, colours, cast=cast, as_built=True)
    preview["pm"] = maps["PM"]
    log(f"  maps {time.time() - t0:.0f} s")
    return maps, preview, colours, rep


def main():
    data = load_bake()
    maps, preview, colours, rep = compose(data)
    folder = OUT or PROJECT / "art/textures"
    folder.mkdir(parents=True, exist_ok=True)
    # Since 2026-12-03 the item is the Sock Hop Mary Janes (their own maps, BM/NM/PM/MSK copied from
    # projects/sock-hop-shoes) with the warmers on a second material (art/material.json layer_suffix "_Warmer"): these
    # maps are the warmers' layer, Warmer_<kind>.png. Only the warmer's part of the atlas is drawn; the high-tops' part
    # stays painted (its bake reads the retired v1_ pieces). The item's material.json is merged, not replaced: the
    # warmer's Cloth_Primary from here, the rest the Mary Janes'.
    for kind, arr in maps.items():
        tl.write_png(folder / f"Warmer_{kind}.png", arr)
        log("wrote", folder / f"Warmer_{kind}.png")
    (OUT or CACHE).mkdir(parents=True, exist_ok=True)
    for kind, arr in preview.items():
        tl.write_png((OUT or CACHE) / f"preview_{kind}.png", arr)
    mat_path = OUT / "material.json" if OUT else PROJECT / "art/material.json"
    material = json.loads(mat_path.read_text(encoding="utf-8")) if mat_path.exists() else {}
    material.setdefault("colors", {})["Cloth_Primary"] = colours["Cloth_Primary"]
    mat_path.write_text(json.dumps(material, indent=2) + "
", encoding="utf-8")
    rep["meta"] = {k: v for k, v in json.loads(str(data["meta"])).items() if k != "sole"}
    (OUT / "texture-report.json" if OUT else REPORT).write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8")
    log("report", json.dumps({k: rep[k] for k in ("colours_linear", "nm_tilt_deg", "height_steps", "knit", "dye")}))


if __name__ == "__main__":
    main()
