"""Dorothy boots, stage 6: BM, NM, PM and MSK at 4096 on the stage-5 UVs (tools/uv_dorothy_boots.py).

Run headless on the workbench. It never saves the .blend:
  tools\\bin\\blender.cmd --background reference\\game\\workbench\\dorothy.blend --python-exit-code 1 \\
      --python tools\\texture_dorothy_boots.py -- [--rebake | --keep-bake] [--leather-srgb=r,g,b] \\
      [--leather-rough=x] [--as-built] [--out=<dir>]

The garment-independent steps are in the skill's texlib (.claude/skills/bg3-outfit-blender/scripts/
texlib.py, walk-through in references/texturing.md). This script is the worked example: what is left
here is what only these boots have (the sole's station x profile grid, the lace tubes, the upper's seam
roles) and the material recipes.

1. Bake. The result is cached in reference/game/workbench/build-dorothy-tex/bake.npz. It is redone when
   the workbench is newer than the cache, or with --rebake.
   - The left boot's triangles are rasterised into the UV square. Each texel gets the rest position, the
     corner normal, the piece, the UV group and the sole band of the face it lies on.
   - Stitch lines are measured in 3D: per texel, the distance to the nearest real seam and the arc length
     along it. Sole and lace texels get coordinates around and across the part.
   - Cycles bakes ambient occlusion at 2048.
   --keep-bake uses the cache even when the workbench is newer (saved for the clothes only).
   The right boot shares the left boot's UVs (stage 5), so it gets the same maps.
2. Compose. Height, tone, roughness, metalness and dye region are built per texel. Height becomes a
   tangent-space normal from the 3D distances between neighbouring texels, as in the Neon pipeline.
3. Write projects/dorothy-boots/art/textures/{BM,NM,PM,MSK}.png and the default dye colours in
   art/material.json. The preview albedo and normal maps go to the cache folder. With --out=<dir> all of
   it (maps, previews, material.json, texture-report.json) goes to <dir> instead, for a preview;
   --leather-srgb and --leather-rough change the leather's colour target and roughness. --as-built draws
   the preview albedo, and nothing else, as the built DDS reaches the game (texlib.preview_maps); without
   --out it replaces the cached preview, which the icon references and review renders read.

Dye regions come from the game's own decode, read from CHAR_BASE_AlphaTest_2S's compiled pixel shader
(docs/outfit-art-workflow.md, "Dye masks"). The amplitudes, pitches and tones below are my choices,
matched by eye to projects/dorothy-boots/art/source/reference/combat-boot-style.webp.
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
SLUG = "dorothy-boots"
PROJECT = ROOT / "projects" / SLUG
CACHE = ROOT / "reference/game/workbench/build-dorothy-tex"
CC0 = ROOT / "reference/cc0"
WORKBENCH = Path(bpy.data.filepath)

SIZE, AO_SIZE, AO_DISTANCE, AO_SAMPLES = 4096, 2048, 0.04, 128
PIECES = ["DOR_BootUpper", "DOR_BootSole", "DOR_BootFacings", "DOR_BootEyelets", "DOR_BootLaces"]
UPPER, SOLE, FACINGS, METAL, LACES = range(5)
GROUPS = ["upper", "lining", "band", "footbed", "underside", "facings", "facings_under", "metal", "laces"]
G = {g: i for i, g in enumerate(GROUPS)}
K_SOLE = 16                    # sole profile points (create_dorothy_boots.sole_profile); 15 spans
LACE_SIDES = 8                 # create_dorothy_boots.LACE_SIDES
ROLE = dict(none=0, vamp=1, quarter=2, tongue=3, lining=4)
SEAM = dict(none=0, back=1, vamp=2, collar=3, edge=4)

# Default look, sRGB, per dye region (texlib.CONES names): a taupe stripe and antique brass as in the
# photo. The dye colours are solved so that base colour x dye matches these on average.
# Leather_Primary is the turnaround's boot brown: the median of its boot pixels over the 8 views (15.5k
# pixels, 2026-11-20). It is a lit colour, so as a base colour it renders a little darker than the sheet;
# the clothes' belt uses the same target. Up to 1.0.0.14 it was (0.40, 0.24, 0.13), from the brown
# placeholder tiles, which the user found too light in game.
TARGET = {"Leather_Primary": (0.27, 0.165, 0.13), "Leather_Secondary": (0.20, 0.13, 0.08),
          "Leather_Tertiary": (0.45, 0.41, 0.36), "Metal_Primary": (0.70, 0.62, 0.45)}
# Base roughness of the upper's leather (creases, stitching and wear add to it). Satin, 0.60 [mine; between
# the studied mods' cloth at about 0.5 and vanilla leather at 0.88-0.95]; the user chose it over 0.80 from
# the preview (2026-11-20, review/leather-options-compare.png). Up to 1.0.0.14 it was 0.32, leather_red_03's
# glossy finish, which the user found too shiny in game. For a preview, --leather-srgb=r,g,b and
# --leather-rough=x override the Leather_Primary target and this, and --out=<dir> writes every output there
# instead of the project and the cache.
LEATHER_ROUGH = 0.60
if "leather-srgb" in OPTS:
    TARGET["Leather_Primary"] = tuple(float(c) for c in OPTS["leather-srgb"].split(","))
LEATHER_ROUGH = float(OPTS.get("leather-rough", LEATHER_ROUGH))
OUT = Path(OPTS["out"]).resolve() if "out" in OPTS else None


def log(*a):
    print("OUT", *a, flush=True)


# ----------------------------------------------------------------------------------------------- bake

def sole_corners(m, tris):
    """Per triangle corner: around-the-sole arc length (mm) and profile index k (0..15) for side faces."""
    band = np.array([1 if b == "rope" else 2 if b == "stripe" else 3 if b == "outsole" else 4 if b == "welt" else 0
                     for b in ["none", "welt", "welt"] + ["rope"] * 7 + ["stripe"] + ["outsole"] * 4])
    R = 0                                       # stations: blocks of 15 side faces tagged with the profile bands
    while (R + 1) * (K_SOLE - 1) <= m["nl"] and (m["region"][R * (K_SOLE - 1):(R + 1) * (K_SOLE - 1)] == band).all():
        R += 1
    n_side = R * (K_SOLE - 1)
    for f in (0, (R - 1) * (K_SOLE - 1) + 3):                     # spot-check the station x span order
        j, k = divmod(f, K_SOLE - 1)
        want = {j * K_SOLE + k, j * K_SOLE + k + 1, ((j + 1) % R) * K_SOLE + k + 1, ((j + 1) % R) * K_SOLE + k}
        got = set(m["lv"][m["ls"][f]:m["ls"][f] + 4].tolist())
        if got != want:
            raise RuntimeError(f"sole face {f}: vertices {got}, expected the station x profile grid {want}")
    welt = m["co"][np.arange(R) * K_SOLE + 2]                        # welt outer edge, one point per station
    step = np.linalg.norm(np.roll(welt, -1, axis=0) - welt, axis=1)
    s_station = np.concatenate([[0], np.cumsum(step)[:-1]]) * 1000
    length = float(step.sum() * 1000)
    side = m["tp"][tris] < n_side
    v = m["lv"][m["tl"][tris]]
    j, k = v // K_SOLE, (v % K_SOLE).astype(np.float32)
    s = np.where(v < R * K_SOLE, s_station[np.minimum(j, R - 1)], np.nan)
    hi = np.nanmax(s, axis=1, keepdims=True)
    s = np.where(hi - s > length / 2, s + length, s)                 # the station loop closes at j = 0
    s[~side] = np.nan
    k[~side] = np.nan
    return s.astype(np.float32), k, length, R


def lace_corners(m, tris):
    """Per triangle corner: arc length along the lace (mm) and the side index around it (0..8)."""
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
    vs_k = np.full(len(m["co"]), np.nan)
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
        vs_k[a:a + rings * LACE_SIDES] = np.tile(np.arange(LACE_SIDES), rings)
        vs_s[a + rings * LACE_SIDES] = s[0] - 1.0
        vs_s[a + rings * LACE_SIDES + 1] = s[-1] + 1.0
        ok += 1
    v = lv[m["tl"][tris]]
    s, k = vs_s[v], vs_k[v]
    with np.errstate(invalid="ignore"):
        lo = np.nanmin(np.where(np.isnan(k), np.inf, k), axis=1, keepdims=True)
        hi = np.nanmax(np.where(np.isnan(k), -np.inf, k), axis=1, keepdims=True)
        k = np.where((hi - lo > LACE_SIDES / 2) & (k < LACE_SIDES / 2), k + LACE_SIDES, k)   # around the seam
        known = ~np.isnan(k)
        tipk = np.where(known, k, 0).sum(axis=1, keepdims=True) / np.maximum(known.sum(axis=1, keepdims=True), 1)
    k = np.where(np.isnan(k), tipk, k)
    return s.astype(np.float32), k.astype(np.float32), ok, len(comps)


def upper_seams(m):
    """Island roles of the upper and its labelled seam polylines (back, vamp, collar)."""
    faces = list(range(m["nl"]))
    isl, by_edge = tl.face_islands(m, faces)
    n_isl = max(isl.values()) + 1
    cen = np.array([m["co"][m["lv"][m["ls"][f]:m["ls"][f] + m["lt"][f]]].mean(axis=0) for f in faces])
    fis = np.array([isl[f] for f in faces])
    grp = m["group"][:m["nl"]]
    role = np.full(n_isl, ROLE["quarter"])
    for i in range(n_isl):
        if (grp[fis == i] == G["lining"]).all():
            role[i] = ROLE["lining"]
    outer = np.flatnonzero(role[fis] != ROLE["lining"])
    role[fis[outer[np.argmax(cen[outer, 1])]]] = ROLE["vamp"]
    front = outer[cen[outer, 1] > 0.02]
    role[fis[front[np.argmax(cen[front, 2])]]] = ROLE["tongue"]
    pairs = {}
    for e, fs in by_edge.items():
        roles = sorted(role[isl[f]] for f in fs)
        if len(fs) == 2 and isl[fs[0]] == isl[fs[1]]:
            continue
        if len(fs) == 2:
            r = tuple(roles)
            if r == (ROLE["quarter"], ROLE["quarter"]):
                pairs.setdefault("back", []).append(m["ev"][e])
            elif r == (ROLE["vamp"], ROLE["quarter"]):
                pairs.setdefault("vamp", []).append(m["ev"][e])
            elif ROLE["lining"] in r and r != (ROLE["lining"], ROLE["lining"]):
                pairs.setdefault("collar", []).append(m["ev"][e])
    info = {"islands": {k: int((role == v).sum()) for k, v in ROLE.items() if (role == v).any()},
            "seam_edges": {k: len(v) for k, v in pairs.items()}}
    return isl, role, pairs, info


def facing_edges(m):
    """Facings and straps: islands, and the outline edges of each facings-group island."""
    faces = list(range(m["nl"]))
    isl, by_edge = tl.face_islands(m, faces)
    out = []
    for e, fs in by_edge.items():
        if len(fs) == 2 and isl[fs[0]] == isl[fs[1]]:
            continue
        for f in fs:
            if m["group"][f] == G["facings"]:
                out.append(m["ev"][e])
                break
    return isl, out


def bake():
    t0 = time.time()
    meshes = [tl.mesh_arrays(bpy.data.objects[n], {"group": "DOR_UVGroup", "region": "DOR_Region"}, mirrored=True)
              for n in PIECES]
    log(f"raster {sum(int((m['tp'] < m['nl']).sum()) for m in meshes)} triangles at {SIZE}")
    tex = tl.bake_texels(meshes, SIZE)
    idx, piece, face, P, N = tex["idx"], tex["piece"], tex["face"], tex["P"], tex["N"]
    n = len(idx)
    log(f"  {n} texels covered ({100 * n / SIZE ** 2:.1f}%), {time.time() - t0:.0f} s")

    group = np.zeros(n, np.uint8)
    region = np.zeros(n, np.uint8)
    sole_s = np.full(n, np.nan, np.float32)
    sole_k = np.full(n, np.nan, np.float32)
    lace_s = np.full(n, np.nan, np.float32)
    lace_k = np.full(n, np.nan, np.float32)
    meta = {}
    for p, m in enumerate(meshes):
        sel = np.flatnonzero(piece == p)
        f = face[sel]
        group[sel] = m["group"][f]
        region[sel] = m["region"][f]
        lt, w = tex["tri"][sel], tex["bary"][sel]
        if p == SOLE:
            uniq, inv = np.unique(lt, return_inverse=True)
            s, k, length, R = sole_corners(m, uniq)
            sole_s[sel] = np.einsum("nk,nk->n", w, s[inv])
            sole_k[sel] = np.einsum("nk,nk->n", w, k[inv])
            meta["sole_length_mm"], meta["sole_stations"] = round(length, 1), R
        if p == LACES:
            uniq, inv = np.unique(lt, return_inverse=True)
            s, k, ok, comps = lace_corners(m, uniq)
            lace_s[sel] = np.einsum("nk,nk->n", w, s[inv])
            lace_k[sel] = np.einsum("nk,nk->n", w, k[inv])
            meta["lace_tubes"] = f"{ok} of {comps} components read as tubes"
    log(f"  attributes {time.time() - t0:.0f} s")

    # seams of the upper
    up = meshes[UPPER]
    isl, role_of, pairs, info = upper_seams(up)
    meta["upper"] = info
    role = np.zeros(n, np.uint8)
    island = np.full(n, -1, np.int16)
    sel = np.flatnonzero(piece == UPPER)
    island[sel] = [isl[f] for f in face[sel]]
    role[sel] = role_of[island[sel]]
    st_d = np.full(n, np.inf, np.float32)
    st_s = np.zeros(n, np.float32)
    st_c = np.zeros(n, np.uint8)
    samples = tl.merge_samples(*[tl.sample_chains(tl.chains([tuple(e) for e in pairs[k]]), up["co"], SEAM[k])
                                 for k in ("back", "vamp", "collar") if k in pairs])
    q = sel[(role[sel] == ROLE["vamp"]) | (role[sel] == ROLE["quarter"]) | (role[sel] == ROLE["tongue"])]
    d, s, c = tl.kd_query(samples, P[q])
    st_d[q], st_s[q], st_c[q] = d * 1000, s * 1000, c
    log(f"  upper seams: {info}, {len(q)} texels measured, {time.time() - t0:.0f} s")

    # outlines of the facings and straps
    fa = meshes[FACINGS]
    f_isl, edges = facing_edges(fa)
    sel = np.flatnonzero(piece == FACINGS)
    island[sel] = [f_isl[f] for f in face[sel]]
    polys = tl.chains([tuple(e) for e in edges])
    closed_small = [p for p in polys if p[0] == p[-1] and np.linalg.norm(np.diff(fa["co"][p], axis=0), axis=1).sum() < 0.03]
    polys = [p for p in polys if p not in closed_small]
    q = sel[group[sel] == G["facings"]]
    d, s, c = tl.kd_query(tl.sample_chains(polys, fa["co"], SEAM["edge"]), P[q])
    st_d[q], st_s[q], st_c[q] = d * 1000, s * 1000, c
    meta["facing_outlines"] = dict(chains=len(polys), small_loops_dropped=len(closed_small))
    log(f"  facing outlines: {meta['facing_outlines']}, {time.time() - t0:.0f} s")

    log(f"bake ambient occlusion at {AO_SIZE}, {AO_SAMPLES} samples, distance {AO_DISTANCE} m")
    ao_img = tl.bake_ao(meshes, AO_SIZE, AO_DISTANCE, AO_SAMPLES, "DOR_TexBake")
    log(f"  ao done {time.time() - t0:.0f} s")
    CACHE.mkdir(parents=True, exist_ok=True)
    np.savez(CACHE / "bake.npz", idx=idx.astype(np.int32), P=P.astype(np.float32), N=N.astype(np.float16),
             piece=piece.astype(np.uint8), group=group, region=region, island=island, role=role,
             st_d=st_d, st_s=st_s, st_c=st_c, sole_s=sole_s, sole_k=sole_k, lace_s=lace_s, lace_k=lace_k,
             ao_img=ao_img.astype(np.float16), meta=json.dumps(meta))
    log(f"cached {CACHE / 'bake.npz'} {time.time() - t0:.0f} s; meta {meta}")


def load_bake():
    cache = CACHE / "bake.npz"
    # --keep-bake uses an older cache: the workbench is also saved for the clothes, which leaves the boot
    # pieces as they were. Check it by reproducing the committed maps with no other options.
    stale = cache.is_file() and cache.stat().st_mtime < WORKBENCH.stat().st_mtime and "keep-bake" not in OPTS
    if "rebake" in OPTS or not cache.is_file() or stale:
        bake()
    z = np.load(cache)
    return {k: z[k] for k in z.files}


# --------------------------------------------------------------------------------------------- compose

GRAIN_TILT = 3.0          # degrees, mean slope of the leather grain in the NM (leather_red_03 measures 2.1)
WEAR_TILE_MM = 180.0      # Leather014's physical size is not listed: an assumption
RUBBER_TILE_MM = 75.0     # Rubber004, as listed
GRAIN_TILE_MM = 300.0     # leather_red_03, as listed


def compose(d):
    t0 = time.time()
    rep = {}
    idx = d["idx"].astype(np.int64)
    n = len(idx)
    row, col = idx // SIZE, idx % SIZE
    P = d["P"].astype(np.float64)
    Pm = (P * 1000).astype(np.float32)
    Nn = d["N"].astype(np.float32)
    piece, group, region, role = d["piece"], d["group"], d["region"], d["role"]
    st_d, st_s, st_c, island = d["st_d"], d["st_s"], d["st_c"], d["island"]
    sole_s, sole_k, lace_s, lace_k = d["sole_s"], d["sole_k"], d["lace_s"], d["lace_k"]
    meta = json.loads(str(d["meta"]))

    # texel density per UV group, from the stage-5 report: real-world mm along the UVs
    uvrep = json.loads((PROJECT / "review/uv-report.json").read_text(encoding="utf-8"))["groups"]
    tpmm = np.array([uvrep[g]["texels_per_m"] / 1000 for g in GROUPS], np.float32)[group]
    umm, vmm = col / tpmm, row / tpmm
    ao = tl.sample_ao(d["ao_img"].astype(np.float32), idx, SIZE)

    H = np.zeros(n, np.float32)                 # height, mm
    tone = np.full(n, 0.6, np.float32)          # base colour, sRGB value (greyscale)
    rough = np.full(n, 0.6, np.float32)
    metal = np.zeros(n, np.float32)
    dye = np.full(n, "Leather_Secondary", object)

    leather = ((piece == UPPER) & (group != G["lining"])) | (piece == FACINGS)
    lining = group == G["lining"]
    sole = piece == SOLE
    laces = piece == LACES
    hard = piece == METAL

    # ---- leather: grain, mottling, creases, seams, stitching, wear
    src = tl.load_png(CC0 / "polyhaven_leather_red_03/leather_red_03_disp_4k.png")[..., 0]
    src = tl.box_blur(src - src.mean(), 1)
    src /= src.std()
    amp = tl.tile_slope_amplitude(src, GRAIN_TILE_MM, GRAIN_TILT)
    L = np.flatnonzero(leather)
    k = src.shape[1] / GRAIN_TILE_MM
    grain = tl.bilinear(src, umm[L] * k, vmm[L] * k) * amp
    rsrc = tl.load_png(CC0 / "polyhaven_leather_red_03/leather_red_03_rough_4k.png")[..., 0]
    rvar = tl.bilinear((rsrc - rsrc.mean()) / max(rsrc.std(), 1e-6), umm[L] * k, vmm[L] * k)
    del src, rsrc
    w = tl.load_png(CC0 / "ambientcg_Leather014/Leather014_2K-PNG_Color.png")[..., :3].mean(axis=2)
    w = (w - w.mean()) / w.std()
    kw = w.shape[1] / WEAR_TILE_MM
    scuff = np.clip(tl.bilinear(w, umm[L] * kw, vmm[L] * kw) * 0.5, 0, 1)
    del w
    pL = Pm[L]
    H[L] = grain
    tone[L] = 0.74 + 0.025 * grain / amp
    tone[L] *= 1 + 0.035 * tl.fbm(pL, 28.0, 3, 11) + 0.015 * tl.fbm(pL, 6.0, 2, 12)
    rough[L] = LEATHER_ROUGH + 0.035 * np.clip(rvar, -2, 2)
    rep["grain_amplitude_mm_per_sd"] = round(amp, 4)

    # flex creases across the vamp at the ball, and soft wrinkles on the shaft front
    up = piece == UPPER
    y_heel, y_toe = float(Pm[up, 1].min()), float(Pm[up, 1].max())
    ball = y_heel + 0.70 * (y_toe - y_heel)
    vamp = np.flatnonzero(role == ROLE["vamp"])
    top = vamp[Nn[vamp, 2] > 0.6]
    bins = np.round(Pm[top, 1] / 5).astype(int)
    xc = {b: float(np.median(Pm[top[bins == b], 0])) for b in np.unique(bins)}
    keys = np.array(sorted(xc))
    vals = np.array([xc[b] for b in keys])
    crease = np.zeros(n, np.float32)
    v = vamp[Nn[vamp, 2] > 0.25]
    x_rel = Pm[v, 0] - np.interp(Pm[v, 1] / 5, keys, vals)
    rng = np.random.default_rng(7)
    for i, dy in enumerate((-13, -6.5, 0, 6, 12.5)):
        y_i = ball + dy + rng.uniform(-1, 1)
        half = rng.uniform(24, 36)
        depth, width = rng.uniform(0.18, 0.30), rng.uniform(0.6, 0.85)
        y_eff = Pm[v, 1] + 1.6 * np.sin(x_rel / 9 + rng.uniform(0, 6.3)) + 1.3 * tl.fbm(Pm[v], 14.0, 2, 30 + i)
        along = tl.smoothstep(half, half * 0.55, np.abs(x_rel + rng.uniform(-4, 4)))
        crease[v] = np.maximum(crease[v], depth / 0.3 * np.exp(-((y_eff - y_i) / width) ** 2) * along)
    front = np.flatnonzero(((role == ROLE["quarter"]) | (role == ROLE["tongue"])) & (Nn[:, 1] > 0.15))
    for i, z_i in enumerate((97, 105, 114, 124)):
        z_eff = Pm[front, 2] + 1.4 * np.sin(Pm[front, 0] / 7 + i) + 1.5 * tl.fbm(Pm[front], 12.0, 2, 40 + i)
        crease[front] = np.maximum(crease[front], 0.45 * np.exp(-((z_eff - z_i) / 0.9) ** 2)
                                   * tl.smoothstep(-0.2, 0.5, Nn[front, 1]))
    H -= 0.3 * crease
    tone -= 0.09 * crease
    rough += 0.05 * crease
    rep["creases"] = dict(ball_y_mm=round(ball, 1), vamp_texels=int((crease[vamp] > 0.1).sum()))

    # seams and stitch rows (distances and arc lengths in mm from the bake)
    thread = np.zeros(n, np.float32)
    hole = np.zeros(n, np.float32)

    def rows(sel, offsets, pitch=3.2, width=0.55):
        for off in offsets:
            t_, h_ = tl.stitch(st_d[sel], st_s[sel], off, pitch, width)
            thread[sel] = np.maximum(thread[sel], t_)
            hole[sel] = np.maximum(hole[sel], h_)
    back = np.flatnonzero(st_c == SEAM["back"])
    H[back] -= 0.22 * np.exp(-(st_d[back] / 0.4) ** 2)
    tone[back] -= 0.18 * np.exp(-(st_d[back] / 0.35) ** 2)
    rows(back, (1.7,))
    vq = np.flatnonzero((st_c == SEAM["vamp"]) & (role == ROLE["quarter"]))
    vv = np.flatnonzero((st_c == SEAM["vamp"]) & (role == ROLE["vamp"]))
    H[vq] -= 0.32 * (1 - tl.smoothstep(0.0, 1.0, st_d[vq]))           # the quarter's edge lies over the vamp
    tone[vq] -= 0.12 * (1 - tl.smoothstep(0.0, 0.6, st_d[vq]))
    H[vv] -= 0.15 * np.exp(-(st_d[vv] / 0.5) ** 2)
    tone[vv] -= 0.15 * np.exp(-(st_d[vv] / 0.4) ** 2)
    rows(vq, (1.8, 4.2))
    col_ = np.flatnonzero(st_c == SEAM["collar"])
    tone[col_] -= 0.08 * (1 - tl.smoothstep(0.0, 1.2, st_d[col_]))
    rows(col_, (4.0,))
    fac = np.flatnonzero(st_c == SEAM["edge"])
    wide = np.zeros(n, bool)
    for i in np.unique(island[fac]):
        sel = fac[island[fac] == i]
        if np.nanmax(st_d[sel]) >= 3.0:
            wide[sel] = True
    fw = np.flatnonzero(wide)
    H[fw] -= 0.25 * (1 - tl.smoothstep(0.0, 0.7, st_d[fw]))            # burnished, rounded edge
    tone[fw] -= 0.12 * (1 - tl.smoothstep(0.0, 0.6, st_d[fw]))
    rows(fw, (2.0,))
    H += 0.16 * thread - 0.10 * hole
    tone += 0.05 * thread - 0.25 * hole
    rough = np.where(thread > 0.3, 0.62, rough)
    rep["stitch_texels"] = int((thread > 0.3).sum())
    rep["wide_facing_islands"] = int(len(np.unique(island[fw])))

    # wear: toe and heel scuffs, a light all-over scuffing
    wear = np.zeros(n, np.float32)
    toe = tl.smoothstep(y_toe - 30, y_toe - 4, Pm[L, 1])
    heel = tl.smoothstep(y_heel + 22, y_heel + 3, Pm[L, 1]) * tl.smoothstep(85, 55, Pm[L, 2])
    edge = np.where(wide[L], 1 - tl.smoothstep(0.0, 0.9, st_d[L]), 0)
    wear[L] = np.clip(0.85 * toe + 0.6 * heel + 0.5 * edge + 0.12, 0, 1) * scuff
    tone += 0.12 * wear
    rough += 0.22 * wear
    H -= 0.02 * wear

    # lining at the collar: soft, matt
    Li = np.flatnonzero(lining)
    tone[Li] = 0.52 * (1 + 0.06 * tl.fbm(Pm[Li], 2.0, 2, 50))
    rough[Li] = 0.85
    H[Li] = 0.03 * tl.fbm(Pm[Li], 0.8, 2, 51)
    dye[L] = "Leather_Primary"
    dye[Li] = "Leather_Primary"

    # ---- sole: welt with a stitch row, the ribbed rope bead, the stripe, rubber outsole
    S = np.flatnonzero(sole)
    rub = tl.load_png(CC0 / "ambientcg_Rubber004/Rubber004_2K-PNG_Displacement.png")[..., 0]
    rub = tl.box_blur(rub - rub.mean(), 1)                  # source texels are 1/3 of the atlas's: avoid aliasing
    rub /= max(rub.std(), 1e-6)
    rcol = tl.load_png(CC0 / "ambientcg_Rubber004/Rubber004_2K-PNG_Color.png")[..., :3].mean(axis=2)
    rcol = (rcol - rcol.mean()) / max(rcol.std(), 1e-6)
    kr = rub.shape[1] / RUBBER_TILE_MM
    rmicro = tl.bilinear(rub, umm[S] * kr, vmm[S] * kr)
    speck = tl.bilinear(rcol, umm[S] * kr, vmm[S] * kr)
    del rub, rcol
    kk = sole_k[S]
    reg = region[S]
    g_s = group[S]
    tone[S], rough[S], H[S] = 0.5, 0.85, 0.012 * rmicro
    welt = (reg == 4) | ((kk < 1) & ~np.isnan(kk))
    tone[S[welt]], rough[S[welt]] = 0.55, 0.55
    side = welt & (kk >= 2) & (kk <= 3)
    across = (kk[side] - 2.5) * 5.0                                   # welt side: 5 mm tall
    t_, h_ = tl.stitch(np.abs(across), sole_s[S[side]], 0.0, 3.6, 0.75)
    H[S[side]] += 0.2 * t_ - 0.12 * h_ - 0.05 * np.exp(-(across / 0.4) ** 2)
    tone[S[side]] += 0.06 * t_ - 0.2 * h_
    length = meta.get("sole_length_mm", 1.0)
    pitch = length / round(length / 2.6)
    rope = reg == 1
    u = np.clip((kk[rope] - 3) / 7, 0, 1)
    rib = 0.5 + 0.5 * np.cos(2 * np.pi * (sole_s[S[rope]] / pitch + 0.6 * u))
    H[S[rope]] = 0.45 * rib ** 1.5 + 0.008 * rmicro[rope]
    tone[S[rope]] = 0.5 + 0.10 * (rib - 0.5)
    rough[S[rope]] = 0.62 - 0.06 * rib
    stripe = reg == 2
    tone[S[stripe]] = 0.80 + 0.025 * speck[stripe]
    rough[S[stripe]] = 0.72
    H[S[stripe]] = 0.008 * rmicro[stripe]
    out = (reg == 3)
    tone[S[out]] = 0.50 * (1 + 0.06 * speck[out])
    rough[S[out]] = 0.86
    H[S[out]] = 0.012 * rmicro[out]
    bed = g_s == G["footbed"]
    tone[S[bed]], rough[S[bed]], H[S[bed]] = 0.40, 0.9, 0.0
    dye[S] = "Leather_Secondary"
    dye[S[stripe]] = "Leather_Tertiary"
    rep["sole"] = dict(rope_pitch_mm=round(pitch, 3), length_mm=length, welt_stitch_texels=int((t_ > 0.3).sum()))

    # ---- laces: a braid of three strands each way
    C = np.flatnonzero(laces)
    ok = ~np.isnan(lace_s[C])
    q = lace_k[C] / LACE_SIDES
    phA = lace_s[C] / 2.2 + 3 * q
    phB = lace_s[C] / 2.2 - 3 * q
    braid = np.maximum(0.5 + 0.5 * np.cos(2 * np.pi * phA), 0.5 + 0.5 * np.cos(2 * np.pi * phB)) ** 0.7
    braid = np.where(ok, braid, 0.5 + 0.5 * tl.fbm(Pm[C], 0.8, 2, 60))
    H[C] = 0.14 * braid
    tone[C] = 0.60 * (0.82 + 0.18 * braid) * (1 + 0.05 * tl.fbm(Pm[C], 0.5, 2, 61))
    rough[C] = 0.74
    dye[C] = "Leather_Secondary"
    rep["laces"] = dict(texels=len(C), braided=int(ok.sum()))

    # ---- hardware: eyelets, hooks, rivets
    M_ = np.flatnonzero(hard)
    tone[M_] = 0.92 * (1 + 0.05 * tl.fbm(Pm[M_], 1.5, 2, 70))
    rough[M_] = 0.30 + 0.06 * (tl.fbm(Pm[M_], 0.8, 2, 71) + 1) + 0.12 * (1 - ao[M_])
    metal[M_] = 1.0
    H[M_] = 0.01 * tl.fbm(Pm[M_], 0.3, 1, 72)
    dye[M_] = "Metal_Primary"

    # ambient occlusion in the base colour
    occl = np.where(hard, 0.45, 0.78)
    tone = np.clip(tone * (1 - occl * (1 - ao)), 0.02, 1)
    rough = np.clip(rough, 0.08, 1)
    tl.check_finite(height=H, tone=tone, roughness=rough)
    log(f"  detail {time.time() - t0:.0f} s")

    # ---- height to tangent-space normal (3D distances between neighbouring texels)
    nrm = tl.height_to_normal(SIZE, idx, H, P, 1 / (tpmm * 1000))
    tilt = tl.tilt_degrees(nrm)
    rep["nm_tilt_deg"] = {name: round(float(tilt[sel].mean()), 2) for name, sel in
                          (("leather", leather), ("sole", sole), ("laces", laces), ("metal", hard))}
    log(f"  normals {time.time() - t0:.0f} s, tilt {rep['nm_tilt_deg']}")

    # ---- dye colours: base colour x dye = TARGET on average over the visible texels of each region
    seen = ~np.isin(group, [G["footbed"], G["facings_under"], G["lining"], G["underside"]])
    colours, stats = tl.solve_dye_colours(tone, dye, seen, TARGET)
    rep["regions"] = {name: dict(texels=st["texels"], bm_mean_srgb=st["bm_mean_srgb"],
                                 roughness_mean=round(float(rough[(dye == name) & seen].mean()), 3),
                                 cone_weight_bc1=st["cone_weight_bc1"]) for name, st in stats.items()}
    rep["colours_linear"] = colours

    # ---- fill the gutters from the nearest island texel; keep one far corner see-through
    atlas = tl.Atlas(SIZE, idx, 24)
    clear = atlas.clear_block(160)
    if clear is None:
        raise RuntimeError("no free 160 px block for the cut-out shader's required see-through area")
    rep["clear_block_px"] = dict(x=clear[0], y_from_bottom=clear[1], size=160)
    maps = tl.encode_maps(atlas, tone, nrm, rough, metal, dye, clear, "Leather_Secondary", 160)
    log(f"  maps filled {time.time() - t0:.0f} s")
    preview = tl.preview_maps(atlas, tone, nrm, dye, colours, as_built="as-built" in OPTS)
    return maps, preview, colours, rep


def main():
    data = load_bake()
    log("compose")
    maps, preview, colours, rep = compose(data)
    folder = OUT or PROJECT / "art/textures"
    folder.mkdir(parents=True, exist_ok=True)
    for kind, arr in maps.items():
        tl.write_png(folder / f"{kind}.png", arr)
        log("wrote", folder / f"{kind}.png")
    for kind, arr in preview.items():
        tl.write_png((OUT or CACHE) / f"preview_{kind}.png", arr)
    mat_path = PROJECT / "art/material.json"
    material = json.loads(mat_path.read_text(encoding="utf-8"))
    material["colors"] = colours
    (OUT / "material.json" if OUT else mat_path).write_text(json.dumps(material, indent=2) + "\n", encoding="utf-8")
    rep["meta"] = json.loads(str(data["meta"]))
    (OUT / "texture-report.json" if OUT else PROJECT / "review/texture-report.json").write_text(
        json.dumps(rep, indent=2), encoding="utf-8")
    log("report", json.dumps(rep))


if __name__ == "__main__":
    main()
