"""Tangerine Tide Outfit, stage 6: BM, NM, PM and MSK for the camp clothes (projects/tangerine-tide-clothes): the untucked
striped tee (TT_Tee), the 16-pleat leather skirt (TT_Skirt), the briefs (Study_Briefs), the hip rings (TT_Rings) and
their tabs (TT_RingTabs), on one 4096 atlas (tools/uv_tangerine_tide.py --item=clothes).

  tools\\bin\\blender.cmd --background reference\\game\\workbench\\tangerine-tide-copper-study.blend --python-exit-code 1
      --python tools\\texture_tangerine_tide_clothes.py -- [--rebake] [--out=<dir>] [--off=<layer,...>]
      The approved maps (2026-12-14) need the wear: --wear=reference/game/tangerine-tide/refpack/wear-skirt
      --wear-tee=reference/game/tangerine-tide/refpack/wear-tee (without them the painted wear is left out).

Method: references/painted-textures.md §1 (image-model swatches read in world space from three sides, Mosh Pit's
swatch() and triplanar()) and texturing.md (lines from the mesh). The user, 2026-12-14: "go with the image-model
textures as proposed": cotton jersey on the tee, soft orange leather on the skirt; stripes, bands, stitching and the
skirt's zip drawn by code so they stay exact. Swatches: reference/game/tangerine-tide/refpack/out/swatch-*.png, from
the source's close-ups (prompts beside them). Painted wear (§2/§7) is a later pass.

Dyes: the tee white Cloth_Primary; its blue V band, stripes, cuffs and hem band Cloth_Tertiary; the skirt and briefs
orange Cloth_Secondary; the ring tabs brown Leather_Primary; the rings Metal_Primary. Default colours from the source's
palette panel [picture]. Heights are cm above the sole from the pieces file's stations; every other size, tone and
amplitude is [mine], set by eye.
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
OPT = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in ARGS if a.startswith("--"))
OFF = set(filter(None, OPT.get("off", "").split(",")))
WEAR_PREP = "wear-prep" in OPT        # write the wear guides' atlases (preview_flat, preview_group) to CACHE
WEAR_DIR = OPT.get("wear")            # read the image model's paint-overs of tools/render_tangerine_tide_wear.py back
# the skirt's leather, as Hello Owlie's belt and denim (tools/texture_hello_owlie.py WGROUPS) [mine]:
# relief (smooth mm, broad mm, depth p95 mm, crease (k, floor), edge fade mm); tone (amp, roughness ramp, clip, broad mm, fade mm)
W_RELIEF = (1.8, 40.0, float(OPT.get("wear-depth", 0.6)), (0.5, 0.93), (2.0, 6.0))
W_TONE = (0.5, 0.10, (0.92, 1.04), 30.0, (0.5, 2.0))
W_VIEWS = ("skirt_front", "skirt_back")
WEAR_TEE = OPT.get("wear-tee")        # the tee's paint-overs (tools/render_tangerine_tide_wear.py --item=tee)
# the tee: tone only, no relief (painted relief on skin-tight tops read as melted wax in game, Hello Owlie 2026-12-11):
# the lit paintings' creases kept as shade, exp(k * band) clipped (k 1.5 knit, painted-textures.md §7); the flat ones' wear
T_CREASE = (2.5, 30.0, 1.5, (0.86, 1.05))   # smooth mm, broad mm, k, clip [mine]
T_TONE = (0.5, (0.93, 1.04), 30.0)          # amp, clip, broad mm
T_VIEWS = ("tee_front", "tee_back")
W_MARGIN = float(OPT.get("wear-margin", 6.0))   # mm kept off the rings and tabs: at 2 mm a ring's outline printed into the leather (review/wear1)
W_FILL = float(OPT.get("wear-fill", 0.0))       # mm: the wear left off round the rings is filled from the wear round it (the user,
# 2026-12-15, Body Type 3: the rings sit elsewhere on that body's skirt, and the bare patches showed as ring-shaped marks); 0: off


def fill_ring_holes(band, P, ts_, ring_pts, margin_mm, reach_mm, cell_mm=3.0):
    """band per texel ts_ (P in metres): within 3 x margin_mm of the rings and tabs (ring_pts) the reading was cut or faded
    out; there it is replaced, by how close the texel is, with a Gaussian mean (sigma reach_mm / 2) of the reading on the
    texels just beyond that zone, in 3D. Vectorised: distances by chunked brute force against the ring points, the mean
    by normalised convolution on a grid of cell_mm, sampled trilinearly."""
    Q = P[ts_].astype(np.float64)
    R = np.asarray(ring_pts, np.float64)
    R = R[::max(1, len(R) // 4000)]              # about 4,000 points: the rings' texels are dense, 1-2 mm apart
    z_in, z_out = 0.9 * margin_mm, 3.0 * margin_mm
    pad = (z_out + reach_mm) / 1000.0
    lo, hi = R.min(0) - pad, R.max(0) + pad
    near = np.flatnonzero(np.all((Q >= lo) & (Q <= hi), axis=1))
    d = np.full(len(Q), 1e9)
    if len(near):
        R2 = (R ** 2).sum(1)
        ch = max(256, 8_000_000 // len(R))
        for c in range(0, len(near), ch):
            q = Q[near[c:c + ch]]
            d2 = (q ** 2).sum(1)[:, None] + R2[None, :] - 2 * q @ R.T
            d[near[c:c + ch]] = np.sqrt(np.maximum(d2.min(1), 0)) * 1000.0
    hole = np.flatnonzero(d < z_out)
    src = np.flatnonzero((d >= z_out) & (d < z_out + reach_mm))
    if not len(hole) or not len(src):
        return band, dict(hole_texels=int(len(hole)), sources=int(len(src)))
    cell = cell_mm / 1000.0
    g0 = Q[np.concatenate([hole, src])].min(0) - 2 * cell
    shape = tuple((np.ceil((Q[np.concatenate([hole, src])].max(0) + 2 * cell - g0) / cell)).astype(int) + 1)
    num = np.zeros(shape); den = np.zeros(shape)
    ij = np.round((Q[src] - g0) / cell).astype(int)
    np.add.at(num, tuple(ij.T), band[src]); np.add.at(den, tuple(ij.T), 1.0)
    sig = reach_mm / 2.0 / cell_mm
    r = int(np.ceil(3 * sig)); k = np.exp(-0.5 * (np.arange(-r, r + 1) / sig) ** 2)
    def blur(a):
        for ax in range(3):
            pw = [(0, 0)] * 3; pw[ax] = (r, r)
            ap = np.pad(a, pw); o = np.zeros_like(a)
            for t, kv in enumerate(k):
                sl = [slice(None)] * 3; sl[ax] = slice(t, t + a.shape[ax])
                o += kv * ap[tuple(sl)]
            a = o
        return a
    num, den = blur(num), blur(den)
    f = (Q[hole] - g0) / cell
    i0 = np.clip(np.floor(f).astype(int), 0, np.array(shape) - 2); w = f - i0
    nv = np.zeros(len(hole)); dv = np.zeros(len(hole))
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                ww = (w[:, 0] if dx else 1 - w[:, 0]) * (w[:, 1] if dy else 1 - w[:, 1]) * (w[:, 2] if dz else 1 - w[:, 2])
                idx = (i0[:, 0] + dx, i0[:, 1] + dy, i0[:, 2] + dz)
                nv += ww * num[idx]; dv += ww * den[idx]
    ok = dv > 1e-6
    fill = np.where(ok, nv / np.maximum(dv, 1e-9), band[hole])
    t = np.clip((z_out - d[hole]) / (z_out - z_in), 0.0, 1.0); t = t * t * (3 - 2 * t)
    out = band.copy()
    out[hole] = band[hole] * (1 - t) + fill * t
    return out, dict(hole_texels=int(len(hole)), sources=int(len(src)), unfilled=int((~ok).sum()), grid=[int(v) for v in shape])
PROJECT = ROOT / "projects/tangerine-tide-clothes"
OUT = Path(OPT["out"]).resolve() if "out" in OPT else None
TEX, MATJSON = (OUT, OUT / "material.json") if OUT else (PROJECT / "art/textures", PROJECT / "art/material.json")
REPORT = (OUT or PROJECT / "review") / "stage6-texture-clothes.json"
CACHE = ROOT / "reference/game/workbench/build-tangerine-tide-tex-clothes"
SWATCH = ROOT / "reference/game/tangerine-tide/refpack/out"
UVREP = json.loads((PROJECT / "review/stage5-uv-clothes.json").read_text(encoding="utf-8"))
for d_ in (TEX, CACHE, REPORT.parent):
    d_.mkdir(parents=True, exist_ok=True)
SIZE = 4096
PIECES = ["TT_Tee", "TT_Skirt", "Study_Briefs", "TT_Rings", "TT_RingTabs", "TT_Belt", "TT_Buckle", "TT_BeltLoops"]
TEE, SKIRT, BRIEFS, RINGS, TABS, BELT, BUCKLE, LOOPS = range(8)
INNER = {(TEE, 70), (TEE, 71), (SKIRT, 72), (BRIEFS, 0)}          # uv_tangerine_tide.py's INNER (+ the briefs)
LUM = np.array([0.2126, 0.7152, 0.0722])
FLAT_PX, FADE_PX, RELIEF_PX = 96, 96, 10
AO_SIZE, AO_DISTANCE, AO_SAMPLES = 2048, 0.02, 64
T0 = time.time()

# ---- the look [mine unless marked]
STRIPES = [(126.5, 129.5), (132.5, 135.5), (139.0, 142.0)]       # cm above the sole [pieces.json stations]
HEM_BAND_TOP = 120.7                                             # cm: the tee's hem band top (create_tangerine_tide_tee --hem-paint)
NECK_W, CUFF_W = 20.0, 20.0                                      # mm: the V band inside the neck edge, the sleeves' cuffs [pieces.json]
COLOUR = {"Cloth_Primary": (234, 232, 228),                       # white shirt base [source palette, read by eye]
          "Cloth_Tertiary": (32, 62, 160),                        # royal blue trim and stripes
          "Cloth_Secondary": (226, 104, 36),                      # orange skirt
          "Leather_Primary": (104, 66, 40),                       # brown tabs
          "Leather_Secondary": (150, 108, 64),                    # the braided belt, tan [the user's belt picture, by eye]
          "Metal_Primary": (200, 200, 204)}                       # the rings: plain steel
MAT = {   # swatch, tile mm, tone, roughness, relief mm per standard deviation, tone contrast (1 = the swatch's own)
    # jersey smoothed 2026-12-14 (the user, test 1.0.0.3: "It looks a little rougher than I would like"): contrast and
    # knit relief cut from 1.0 / 0.025 mm [mine]
    "jersey": ("jersey", 150.0, 0.92, 0.90, float(OPT.get("jersey-relief", 0.010)), float(OPT.get("jersey-contrast", 0.4))),
    "leather": ("leather", 200.0, 0.88, 0.58, 0.040, 1.0),
    "tab": ("leather", 200.0, 0.80, 0.62, 0.040, 1.0),
}
CAST = 0.10                                                       # a texel's colour may leave its dye's by this, each way


def log(*a):
    print("OUT", *a, flush=True)


def swatch(name):
    """Mosh Pit's swatch(): linear RGB over its mean luminance, relief in standard deviations; flattened and tiling."""
    f = CACHE / f"swatch-{name}.npz"
    src = SWATCH / f"swatch-{name}.png"
    if f.exists() and f.stat().st_mtime > src.stat().st_mtime and "rebake" not in OPT:
        z = np.load(f)
        return z["img"], z["mean"]
    rgb = tl.lin(tl.load_png(src)[..., :3]).astype(np.float32)
    mean = rgb.reshape(-1, 3).mean(0)
    rgb = rgb / np.maximum(tl.box_blur(rgb, FLAT_PX), 1e-4) * mean
    lum = np.sqrt(np.clip(rgb @ LUM.astype(np.float32), 0, None))
    hgt = lum - tl.box_blur(lum, RELIEF_PX)
    hgt = np.clip(hgt / max(float(hgt.std()), 1e-6), -3, 3)
    img = np.concatenate([rgb / float(mean @ LUM), hgt[..., None]], 2)
    for axis in (0, 1):
        n_ = img.shape[axis]
        w = np.linspace(0, 1, FADE_PX, dtype=np.float32).reshape((-1, 1, 1) if axis == 0 else (1, -1, 1))
        head, tail = np.take(img, range(FADE_PX), axis), np.take(img, range(n_ - FADE_PX, n_), axis)
        body = np.take(img, range(FADE_PX, n_ - FADE_PX), axis)
        img = np.concatenate([w * head + (1 - w) * tail, body], axis)
    np.savez(f, img=img.astype(np.float32), mean=mean)
    return img.astype(np.float32), mean


def triplanar(img, mm, N, tile_mm, full_px=1024):
    s = full_px / tile_mm
    out = np.zeros((len(mm), img.shape[2]), np.float32)
    for a in range(0, len(mm), 1500000):
        p, nn = mm[a:a + 1500000] * s, np.abs(N[a:a + 1500000]).astype(np.float64) ** 8
        nn /= nn.sum(1, keepdims=True)
        acc = 0
        for ax, (i, j) in enumerate(((1, 2), (0, 2), (0, 1))):
            acc = acc + nn[:, ax, None] * tl.bilinear(img, p[:, i], p[:, j])
        out[a:a + 1500000] = acc
    return out


# ---------------------------------------------------------------------------------------------------- the bake
def bake():
    objs = [bpy.data.objects[n_] for n_ in PIECES]
    ms = [tl.mesh_arrays(o, {"region": "TT_Region"}) for o in objs]
    tex = tl.bake_texels(ms, SIZE)
    idx, piece, face = tex["idx"], tex["piece"], tex["face"]
    region = np.zeros(len(idx), np.int16)
    for p, m in enumerate(ms):
        s = piece == p
        region[s] = m["region"][face[s]]
    log(f"{len(idx)} texels ({100 * len(idx) / SIZE ** 2:.1f}%), {time.time() - T0:.0f} s")
    # the tee's folded edges (region 71): their face centres, sorted into neck, cuffs and hem
    m = ms[TEE]
    fc = np.array([m["co"][m["lv"][m["ls"][f]:m["ls"][f] + m["lt"][f]]].mean(0) for f in np.flatnonzero(m["region"] == 71)])
    # the skirt's lines: the waistband's lower seam and top, the hem (the edge strip's faces)
    k = ms[SKIRT]
    def centres(mm_, sel):
        return np.array([mm_["co"][mm_["lv"][mm_["ls"][f]:mm_["ls"][f] + mm_["lt"][f]]].mean(0) for f in np.flatnonzero(sel)])
    wb = centres(k, k["region"] == 70)
    edge = centres(k, k["region"] == 73)
    body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
    sole = min((body.matrix_world @ v.co).z for v in body.data.vertices)
    ao = tl.bake_ao(ms, AO_SIZE, AO_DISTANCE, AO_SAMPLES, "TT_ClothesTexBake")
    np.savez(CACHE / f"bake-{SIZE}.npz", idx=idx.astype(np.int32), piece=piece.astype(np.uint8), P=tex["P"].astype(np.float32),
             N=tex["N"].astype(np.float32), region=region, ao=ao.astype(np.float16), folds=fc.astype(np.float32),
             wb=wb.astype(np.float32), edge=edge.astype(np.float32), sole=np.float32(sole))
    log(f"baked {time.time() - T0:.0f} s, sole z {sole:.4f}")


def load_bake():
    c = CACHE / f"bake-{SIZE}.npz"
    if "rebake" in OPT or not c.is_file() or c.stat().st_mtime < Path(bpy.data.filepath).stat().st_mtime:
        bake()
    z = np.load(c)
    return {k: z[k] for k in z.files}


def dist_to(points, P, reach):
    """Distance (mm) from each of P (m) to the nearest of points (m), capped at reach (mm)."""
    out = np.full(len(P), reach, np.float32)
    if not len(points):
        return out
    from mathutils.kdtree import KDTree
    kd = KDTree(len(points))
    for i, q in enumerate(points):
        kd.insert(q.tolist(), i)
    kd.balance()
    lo, hi = points.min(0) - reach / 1000, points.max(0) + reach / 1000
    sel = np.flatnonzero(np.all((P >= lo) & (P <= hi), axis=1))
    for i in sel:
        out[i] = min(kd.find(P[i].tolist())[2] * 1000, reach)
    return out


# ---------------------------------------------------------------------------------------------------- the look
def compose(d):
    idx = d["idx"].astype(np.int64)
    n = len(idx)
    P = d["P"].astype(np.float64)
    N = d["N"].astype(np.float32)
    Pm = (P * 1000).astype(np.float32)
    piece, region = d["piece"], d["region"]
    zc = (P[:, 2] - float(d["sole"])) * 100                       # cm above the sole
    grp = np.array(["inner" if (int(p), int(r)) in INNER else ("metal" if p in (RINGS, BUCKLE) else "main")
                    for p, r in zip(*np.unique(np.stack([piece, region]), axis=1))])
    keys = np.unique(np.stack([piece, region]), axis=1)
    tpm = np.zeros(n, np.float32)
    for (p, r), g in zip(keys.T, grp):
        tpm[(piece == p) & (region == r)] = UVREP["groups"][g]["texels_per_m"] / 1000 * SIZE / 4096
    ao = tl.sample_ao(d["ao"].astype(np.float32), idx, SIZE)
    if "ao" in OFF:
        ao = np.ones(n, np.float32)
    # the rings and tabs hang where they sit on each body, but the skirt's texture is shared: their shadow on the skirt
    # (2 cm rays) printed ring-shaped marks on Body Type 3, whose rings sit elsewhere (2026-12-15). The skirt's AO round
    # them is filled from the AO beyond, as the wear is (fill_ring_holes); the rings keep their own
    ao_fill = None
    if W_FILL > 0:
        sko = np.flatnonzero(piece == SKIRT)
        ao[sko], ao_fill = fill_ring_holes(ao[sko].astype(np.float64), P, sko, P[np.isin(piece, (RINGS, TABS))], 8.0, W_FILL)
    H = np.zeros(n, np.float32)
    tone = np.ones(n, np.float32)
    rough = np.full(n, 0.9, np.float32)
    metal = np.zeros(n, np.float32)
    cast = np.ones((n, 3), np.float32)
    thread, hole = np.zeros(n, np.float32), np.zeros(n, np.float32)
    neck_thread = np.zeros(n, np.float32)      # the V band's coverstitch, drawn a lighter thread (the user, 2026-12-14)
    mitre = np.zeros(n, np.float32)
    dye = np.full(n, "Cloth_Primary", object)
    rep = {"off": sorted(OFF)}
    if ao_fill:
        rep["ao_ring_fill"] = ao_fill

    def material(sel, key):
        name, tile, t, r, relief, contrast = MAT[key]
        img, mean = swatch(name)
        s = triplanar(img, Pm[sel], N[sel], tile)
        lum = s[:, :3] @ LUM.astype(np.float32)
        tone[sel] = t * (1 + contrast * (lum - 1))
        c_ = s[:, :3] / np.maximum(lum[:, None], 1e-4)
        cast[sel] = np.clip(c_ / (c_.mean(0) + 1e-6), 1 - CAST, 1 + CAST)
        rough[sel] = r
        if "relief" not in OFF:
            H[sel] += relief * s[:, 3]
        return mean

    def stitch_row(sel, dmm, smm, offset, pitch=2.6, width=0.45):
        t_, h_ = tl.stitch(dmm, smm, offset, pitch, width)
        thread[sel], hole[sel] = np.maximum(thread[sel], t_), np.maximum(hole[sel], h_)

    arc = np.arctan2(Pm[:, 0], Pm[:, 1]) * 170.0                   # mm round the body at a 170 mm radius [mine]

    # ================================================================= the tee
    tee = piece == TEE
    material(np.flatnonzero(tee), "jersey")
    t = np.flatnonzero(tee)
    folds = d["folds"]
    fz = (folds[:, 2] - float(d["sole"])) * 100
    neck_f = folds[(fz > 140) & (np.abs(folds[:, 0]) < 0.14)]
    cuff_f = folds[(fz > 125) & (np.abs(folds[:, 0]) >= 0.14)]
    hem_f = folds[fz < 125]
    dn = dist_to(neck_f, P[t], 60.0)
    dc = dist_to(cuff_f, P[t], 60.0)
    dh = dist_to(hem_f, P[t], 60.0)
    blue = np.zeros(len(t), np.float32)
    aa = 0.6                                                     # mm: the bands' edges, a little soft
    blue = np.maximum(blue, 1 - tl.smoothstep(NECK_W - aa, NECK_W + aa, dn))
    blue = np.maximum(blue, (1 - tl.smoothstep(CUFF_W - aa, CUFF_W + aa, dc)) * (region[t] != 60) * (region[t] != 61))
    zt = zc[t]
    body_panel = np.isin(region[t], (60, 61, 70, 71))
    for z0, z1 in STRIPES:
        blue = np.maximum(blue, (tl.smoothstep(z0 - 0.06, z0 + 0.06, zt) * (1 - tl.smoothstep(z1 - 0.06, z1 + 0.06, zt))
                                 * body_panel * (dc > 8.0)))
    blue = np.maximum(blue, (1 - tl.smoothstep(HEM_BAND_TOP - 0.06, HEM_BAND_TOP + 0.06, zt)) * (dh < 60.0) * body_panel)
    on_blue = blue > 0.5
    dye[t[on_blue]] = "Cloth_Tertiary"
    tone[t] *= np.where(on_blue, 0.94, 1.0)                     # dyed bands a touch denser in tone
    rep["tee"] = dict(blue_texels=int(on_blue.sum()), neck_fold_pts=len(neck_f), cuff_fold_pts=len(cuff_f), hem_fold_pts=len(hem_f))
    # coverstitch: twin rows along the V band's inner edge, the cuffs and the hem band [garment-details.md]
    if "stitch" not in OFF:
        outer = np.isin(region[t], (60, 61, 62))
        for dist_, rows in ((dn, (NECK_W - 1.5, NECK_W - 4.5)), (dh, (6.0, 9.0)), (dc, (6.0, 9.0))):
            k_ = np.flatnonzero(outer & (dist_ < max(rows) + 3.0))     # was < 14 mm: the neck's rows (15.5, 18.5) were never drawn
            for r_ in rows:
                stitch_row(t[k_], dist_[k_], arc[t[k_]] if dist_ is not dc else Pm[t[k_], 2] * 3.0 + Pm[t[k_], 1] * 3.0, r_)
                if dist_ is dn:
                    t_, _ = tl.stitch(dist_[k_], arc[t[k_]], r_, 3.2, 1.1)
                    neck_thread[t[k_]] = np.maximum(neck_thread[t[k_]], t_)
        # the V's mitre (measured, not drawn: two tries left it invisible in the renders; 2026-12-14)
        front_ = neck_f[neck_f[:, 1] < np.median(neck_f[:, 1])] if len(neck_f) else neck_f
        if len(front_):
            vp = front_[np.argmin(front_[:, 2])]
            near_ = (np.abs(P[t, 0]) < 0.0015) & (np.linalg.norm(P[t] - vp, axis=1) < NECK_W * 1.9 / 1000) & (P[t, 1] < vp[1] + 0.01) & (blue > 0.5) & np.isin(region[t], (60, 61, 62)) & (P[t, 2] < vp[2] + 0.002)
            mitre[t[near_]] = np.exp(-(P[t[near_], 0] * 1000 / 0.9) ** 2)
            rep["mitre_z"] = [round(float(P[t[near_], 2].min()), 4), round(float(P[t[near_], 2].max()), 4)] if near_.any() else None
            rep["v_point"] = [round(float(x), 4) for x in vp]
        rep["neck_stitch"] = dict(texels=int((neck_thread > 0.3).sum()), mitre=int((mitre > 0.3).sum()), mm_per_texel=round(float(UVREP.get('mm_per_texel', 0) or 0), 3) if isinstance(UVREP, dict) else None)
        # the band's seam: a soft groove at the neck band's inner edge
        g_ = np.exp(-((dn - NECK_W) / 0.6) ** 2) * outer
        H[t] -= (0.12 * g_).astype(np.float32)
        tone[t] *= 1 - 0.05 * g_

    # ================================================================= the skirt
    sk = np.flatnonzero(piece == SKIRT)
    material(sk, "leather")
    dye[sk] = "Cloth_Secondary"
    lining = sk[region[sk] == 72]
    # the lining keeps the skirt's own tone: near the waistband it crosses the outer leather in places (the Pop Princess
    # recipe's, hidden under clay). (The ragged patches in review/tex1-2/close-hip-left.png were the briefs through the
    # leather, not the lining: tools/fit_tangerine_tide_briefs_under.py.)
    H[lining] *= 0.3
    wb_bottom = d["wb"][d["wb"][:, 2] < np.percentile(d["wb"][:, 2], 20)]
    wb_top = d["wb"][d["wb"][:, 2] > np.percentile(d["wb"][:, 2], 80)]
    hem_e = d["edge"][d["edge"][:, 2] < 1.0]
    outer = sk[np.isin(region[sk], (70, 71))]
    dwb = dist_to(wb_bottom, P[outer], 40.0)
    dwt = dist_to(wb_top, P[outer], 40.0)
    dhm = dist_to(hem_e, P[outer], 40.0)
    if "seams" not in OFF:
        g_ = np.exp(-(dwb / 0.7) ** 2)                           # the waistband's lower seam
        H[outer] -= (0.18 * g_).astype(np.float32)
        tone[outer] *= 1 - 0.10 * g_
    if "stitch" not in OFF:
        on_wb = region[outer] == 70
        k_ = np.flatnonzero(on_wb)
        stitch_row(outer[k_], dwt[k_], arc[outer[k_]], 3.0, 3.0, 0.5)        # topstitch round the band's top
        stitch_row(outer[k_], dwb[k_], arc[outer[k_]], 3.0, 3.0, 0.5)        # and above its seam
        k_ = np.flatnonzero(~on_wb & (dhm < 20))
        stitch_row(outer[k_], dhm[k_], arc[outer[k_]], 12.0, 3.0, 0.5)       # the hem's stitching, 12 mm up
    # the right side's concealed zip (her right is -X; the workbench is mirror-handed): a lapped seam from the band's
    # top down 150 mm [pieces.json closure], a stitch row 8 mm beside it, a bar tack at its foot; the hook on the band
    zp = sk[np.isin(region[sk], (70, 71))]
    ang = np.degrees(np.arctan2(Pm[zp, 1], -Pm[zp, 0]))         # 0 at her right side, + toward the front
    x_ = ang / 180 * math.pi * 170.0                             # mm along the girth from the side line
    ztop = float(wb_top[:, 2].mean() * 1000)
    down = ztop - Pm[zp, 2]
    zipz = (down > 0) & (down < 150) & (np.abs(x_) < 20)
    zip_mark = np.zeros(n, bool)
    if "zip" not in OFF and zipz.any():
        k_ = np.flatnonzero(zipz)
        zip_mark[zp[k_][np.abs(x_[k_]) < 1.5]] = True
        lap = np.exp(-(x_[k_] / 0.6) ** 2)
        H[zp[k_]] -= (0.22 * lap).astype(np.float32)
        tone[zp[k_]] *= 1 - 0.18 * lap
        stitch_row(zp[k_], np.abs(x_[k_] - 8.0) + 0.0, down[k_], 0.0, 2.6, 0.5)
        tack = np.exp(-(((down[k_] - 150) / 1.2) ** 2 + ((x_[k_] - 4) / 4.0) ** 2))
        H[zp[k_]] += (0.12 * tack).astype(np.float32)
        tone[zp[k_]] *= 1 - 0.12 * tack
        hk = np.flatnonzero(zipz & (down < 14) & (np.abs(x_ - 6) < 6))      # the hook and bar on the band's top corner
        hook = (1 - tl.smoothstep(2.5, 3.5, np.hypot(down[hk] - 6, x_[hk] - 6))).astype(np.float32)
        H[zp[hk]] += 0.15 * hook
        metal[zp[hk]] = np.maximum(metal[zp[hk]], hook)
        rough[zp[hk]] = np.where(hook > 0.5, 0.35, rough[zp[hk]])
        tone[zp[hk]] = np.where(hook > 0.5, 0.70, tone[zp[hk]])
        dye[zp[hk][hook > 0.5]] = "Metal_Primary"
        rep["zip"] = dict(texels=int(len(k_)), side="her right (-X)", length_mm=150)

    # ================================================================= the briefs, the tabs, the rings
    br = np.flatnonzero(piece == BRIEFS)
    material(br, "jersey")
    dye[br] = "Cloth_Secondary"
    tb = np.flatnonzero(piece == TABS)
    material(tb, "tab")
    dye[tb] = "Leather_Primary"
    rg = np.flatnonzero(piece == RINGS)
    tone[rg] = 0.78 * (1 + 0.04 * tl.fbm(Pm[rg], 6.0, 2, 71))
    rough[rg] = 0.30 + 0.10 * tl.smoothstep(-0.3, 0.6, tl.fbm(Pm[rg], 4.0, 2, 72))
    metal[rg] = 1.0
    dye[rg] = "Metal_Primary"

    # ================================================================= the belt (2026-12-14: "add the belt with code-drawn
    # braid"): a flat braid of strands at +-45 deg drawn on the band and the end over the buckle, tan; loops of the tabs'
    # leather; the buckle steel. Pitch, depth and tones [mine].
    lp_ = np.flatnonzero(piece == LOOPS)
    material(lp_, "tab")
    dye[lp_] = "Leather_Primary"
    bk = np.flatnonzero((piece == BUCKLE) & (region == 81))     # the frame, centre bar and prong; the tip (80) is braid
    tone[bk] = 0.80 * (1 + 0.04 * tl.fbm(Pm[bk], 6.0, 2, 73))
    rough[bk] = 0.28 + 0.10 * tl.smoothstep(-0.3, 0.6, tl.fbm(Pm[bk], 4.0, 2, 74))
    metal[bk] = 1.0
    dye[bk] = "Metal_Primary"
    bt_ = np.flatnonzero((piece == BELT) | ((piece == BUCKLE) & (region == 80)))
    material(bt_, "tab")
    dye[bt_] = "Leather_Secondary"
    BRAID_PITCH, BRAID_DEPTH = 5.0, 0.35                           # mm between strands; strand relief mm
    u_ = arc[bt_]
    v_ = Pm[bt_, 2] - 1139.5                                       # mm from the band's middle (BELT_Z 1128.5-1150.5)
    s1, s2 = (u_ + v_) / BRAID_PITCH, (u_ - v_) / BRAID_PITCH
    top = (np.floor(s1) + np.floor(s2)) % 2 == 0                   # over-under: which strand is on top in each cell
    f_top = np.where(top, s1 - np.floor(s1), s2 - np.floor(s2))
    f_low = np.where(top, s2 - np.floor(s2), s1 - np.floor(s1))
    prof = np.sin(np.pi * f_top) ** 0.6                            # the top strand's rounded section
    edge_ = np.minimum(np.abs(f_low - 0.0), np.abs(1.0 - f_low))   # where the strand dives under its neighbour
    dive = tl.smoothstep(0.0, 0.18, edge_)
    hb = prof * dive
    if "relief" not in OFF:
        H[bt_] += BRAID_DEPTH * (hb - 0.5)
    tone[bt_] *= (0.70 + 0.30 * hb) * (1 + 0.06 * tl.fbm(Pm[bt_], 1.5, 2, 75))
    rough[bt_] = 0.55 + 0.15 * (1 - hb)
    # ---- the maker's badge (shared/badge/README.md): pressed into the belt's back on her right, midway between the two
    # loops there (the user, 2026-12-14: "on the back of the belt, on the character's right side, spaced evenly between
    # the two belt loops ... discrete and not obvious"). Her right is x < 0 here, as on Harlequin's Body Type 2 belt
    # (approved "his right", centre -139 deg). The braid is pressed flat under a small rounded plate and the badge
    # pressed into it in the belt's own dye, Harlequin's press and roughness, a little lighter darkening [mine: discreet].
    # The belt has about 3.7 texels a mm (the Pop Princess label had 3.8), so it is drawn at 0.62 size [mine: fits the
    # 22 mm band with a margin; letters about 29 x 9 mm].
    badge_rep = None
    if "badge" not in OFF:
        lpa = np.degrees(np.arctan2(Pm[lp_, 0], Pm[lp_, 1]))
        right = lpa[Pm[lp_, 0] < 0]
        hist, edges = np.histogram(right, bins=72, range=(-180, 0))
        peaks = []
        for k in np.argsort(hist)[::-1]:
            c = (edges[k] + edges[k + 1]) / 2
            if hist[k] and all(abs(c - q) > 15 for q in peaks):
                peaks.append(c)
        cands = sorted(q for q in peaks if q < -60)[:4]
        centres = [float(np.mean(right[np.abs(right - q) < 10])) for q in cands]
        centres = sorted(centres)[:2] if len(centres) >= 2 else centres
        bt_only = np.flatnonzero(piece == BELT)
        ang = np.degrees(np.arctan2(Pm[bt_only, 0], Pm[bt_only, 1]))
        rad = np.stack([Pm[bt_only, 0], Pm[bt_only, 1]], 1)
        rad /= np.maximum(np.linalg.norm(rad, axis=1, keepdims=True), 1e-9)
        outer_b = (N[bt_only, 0] * rad[:, 0] + N[bt_only, 1] * rad[:, 1]) > 0.5
        if len(centres) == 2:
            centre = (centres[0] + centres[1]) / 2
            radius = float(np.median(np.linalg.norm(Pm[bt_only][:, :2][np.abs(ang - centre) < 3], axis=1)))
            Xb = np.radians(ang - centre) * radius
            Yb = Pm[bt_only, 2] - 1139.5
            BSCALE = 0.62
            ink, deep, _ = tl.decal(ROOT / "shared/badge/badge-natural20.png", 40.0, Xb, Yb, scale=BSCALE)
            plate = (1 - tl.smoothstep(16.5, 18.5, np.abs(Xb))) * (1 - tl.smoothstep(7.0, 8.5, np.abs(Yb))) * outer_b
            sel = plate > 0
            k = bt_only[sel]
            pl, ik, dp = plate[sel], ink[sel] * plate[sel], deep[sel] * plate[sel]
            if "relief" not in OFF:
                H[k] = H[k] * (1 - pl) + (-0.10) * pl - 0.17 * dp      # the braid pressed flat, the letters into it
            hb_full = np.zeros(n, np.float32); hb_full[bt_] = hb
            tone[k] = tone[k] * (1 - pl) + (tone[k] / (0.70 + 0.30 * hb_full[k]) * 0.56) * pl   # the braid's shading pressed out
            tone[k] *= 1 - 0.22 * ik
            rough[k] = rough[k] * (1 - pl) + 0.50 * pl + 0.14 * ik
            badge_rep = dict(loops_deg=[round(c, 1) for c in centres], centre_deg=round(centre, 1), radius_mm=round(radius, 1),
                             scale=BSCALE, plate_texels=int(sel.sum()), ink_texels=int((ik > 0.5).sum()))
    rep["badge"] = badge_rep
    # the belt's end over the buckle reads as its own piece (fresh eyes, belt2: "nothing shows where the belt ends"; the
    # user: "fix 3 in the texture"): a little darker, its cut edges dark, and a dark line along its outline on top [mine]
    tp_ = np.flatnonzero((piece == BUCKLE) & (region == 80))
    if len(tp_):
        rad = np.stack([P[tp_, 0], P[tp_, 1] - 0.025], 1)
        rad /= np.maximum(np.linalg.norm(rad, axis=1, keepdims=True), 1e-9)
        on_top = (N[tp_, 0] * rad[:, 0] + N[tp_, 1] * rad[:, 1]) > 0.75
        tone[tp_] *= 0.85
        tone[tp_[~on_top]] *= 0.45
        d_edge = dist_to(P[tp_[~on_top]], P[tp_[on_top]], 1.5)
        tone[tp_[on_top]] *= 0.55 + 0.45 * tl.smoothstep(0.3, 1.2, d_edge)
        rep["belt_end"] = dict(texels=int(len(tp_)), top=int(on_top.sum()))

    # ================================================================= painted wear on the skirt's leather
    stitch_mark = (thread > 0.3) | (hole > 0.3)
    skirt_outer = sk[np.isin(region[sk], (70, 71))]
    edge_mm = np.full(n, 99.0, np.float32)
    edge_mm[outer] = np.minimum(dwt, dhm)
    if WEAR_DIR:
        sys.path.insert(0, str(ROOT / "tools"))
        import hello_owlie_wear as hw
        wdir = Path(WEAR_DIR) if Path(WEAR_DIR).is_absolute() else ROOT / WEAR_DIR
        ts_ = skirt_outer
        wr_ = dict(folder=str(wdir))
        sm, broad_mm, depth, (k_c, lo_c), fade = W_RELIEF
        if any((wdir / f"painted_{v}.png").exists() for v in W_VIEWS) and "wear-relief" not in OFF:
            band, wsum, r_ = hw.read(P, N, ts_, wdir, (1, 0, 0), W_VIEWS, "lit", sm, broad_mm, None, grazing=(0.08, 0.25),
                                     outlier=(1.0, 1.6), margin_mm=W_MARGIN)
            if W_FILL > 0:
                band, r_["ring_fill"] = fill_ring_holes(band, P, ts_, P[np.isin(piece, (RINGS, TABS))][::4], W_MARGIN, W_FILL)
            band = band * tl.smoothstep(*fade, edge_mm[ts_])
            painted = np.abs(band) > 1e-6
            if painted.any():
                scale = depth / max(float(np.percentile(np.abs(band[painted]), 95)), 1e-6)
                H[ts_] += (scale * band).astype(np.float32)
                crease_ = np.clip(np.exp(k_c * np.minimum(band, 0)), lo_c, 1.0).astype(np.float32)
                tone[ts_] *= crease_
                r_.update(depth_p95_mm=depth, mm_per_log=round(scale, 3),
                          height_p5_50_95_mm=[round(float(v_), 3) for v_ in np.percentile(scale * band[painted], (5, 50, 95))])
            wr_["relief"] = r_
        amp, ramp, clip_, tbroad, tfade = W_TONE
        if any((wdir / f"painted_flat_{v}.png").exists() for v in W_VIEWS) and "wear-tone" not in OFF:
            band, wsum, r_ = hw.read(P, N, ts_, wdir, (1, 0, 0), W_VIEWS, "flat", 0.5, tbroad, None, segments=True, margin_mm=W_MARGIN)
            if W_FILL > 0:
                band, r_["ring_fill"] = fill_ring_holes(band, P, ts_, P[np.isin(piece, (RINGS, TABS))][::4], W_MARGIN, W_FILL)
            band = band * tl.smoothstep(*tfade, edge_mm[ts_]) * ~stitch_mark[ts_] * ~zip_mark[ts_]
            f_ = np.clip(np.exp(amp * band), *clip_).astype(np.float32)
            tone[ts_] *= f_
            rough[ts_] -= (ramp * np.log(f_) / max(amp, 1e-6)).astype(np.float32)
            r_.update(tone_factor_p1_5_50_95_99=[round(float(v_), 3) for v_ in np.percentile(f_, (1, 5, 50, 95, 99))])
            wr_["tone"] = r_
        rep["wear"] = wr_
        log("wear", json.dumps({k: ({kk: vv for kk, vv in v.items() if kk != "views"} if isinstance(v, dict) else v) for k, v in wr_.items()}))

    if WEAR_TEE:
        sys.path.insert(0, str(ROOT / "tools"))
        import hello_owlie_wear as hw
        wdir = Path(WEAR_TEE) if Path(WEAR_TEE).is_absolute() else ROOT / WEAR_TEE
        ts_ = t[np.isin(region[t], (60, 61, 62))]
        keep_ = ~stitch_mark[ts_]
        wt_ = {}
        sm, broad_mm, k_, clip_ = T_CREASE
        if any((wdir / f"painted_{v}.png").exists() for v in T_VIEWS):
            band, wsum, r_ = hw.read(P, N, ts_, wdir, (0, 1, 0), T_VIEWS, "lit", sm, broad_mm, None, grazing=(0.08, 0.25),
                                     outlier=(1.0, 1.6), margin_mm=2.0)
            f_ = np.clip(np.exp(k_ * band * keep_), *clip_).astype(np.float32)
            tone[ts_] *= f_
            r_.update(crease_factor_p1_5_50_95_99=[round(float(v_), 3) for v_ in np.percentile(f_, (1, 5, 50, 95, 99))])
            wt_["crease"] = r_
        amp, clip_, tbroad = T_TONE
        if any((wdir / f"painted_flat_{v}.png").exists() for v in T_VIEWS):
            band, wsum, r_ = hw.read(P, N, ts_, wdir, (0, 1, 0), T_VIEWS, "flat", 0.5, tbroad, None, segments=True, margin_mm=2.0)
            f_ = np.clip(np.exp(amp * band * keep_), *clip_).astype(np.float32)
            tone[ts_] *= f_
            r_.update(tone_factor_p1_5_50_95_99=[round(float(v_), 3) for v_ in np.percentile(f_, (1, 5, 50, 95, 99))])
            wt_["tone"] = r_
        rep["wear_tee"] = wt_
        log("wear tee", json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "views"} for k, v in wt_.items()}))

    # ================================================================= threads, AO, maps
    H += 0.07 * thread - 0.05 * hole
    H += 0.06 * neck_thread
    tone *= 1 + 0.30 * neck_thread           # a lighter thread on the band: visible but light [mine]
    tone *= 1 - 0.03 * thread - 0.14 * hole
    rough = np.where(thread > 0.3, 0.70, rough)
    tone = np.clip(tone * (0.45 + 0.55 * ao), 0.02, 1).astype(np.float32)
    rough = np.clip(rough, 0.08, 1).astype(np.float32)
    tl.check_finite(height=H, tone=tone, roughness=rough)
    nrm = tl.height_to_normal(SIZE, idx, H, P, 1 / (tpm * 1000))
    tilt = tl.tilt_degrees(nrm)
    rep["nm_tilt_deg"] = {PIECES[p]: round(float(tilt[piece == p].mean()), 2) for p in range(len(PIECES))}
    colours = {}
    for ch, rgb in COLOUR.items():
        sel_ = (dye == ch) & (ao > 0.7)
        mean = float(tone[sel_].mean()) if sel_.any() else 0.8
        colours[ch] = [round(float(v), 4) for v in np.clip(tl.lin(np.array(rgb) / 255) / (mean * tl.cone_weight(tl.CONES[ch])), 0, 1)]
    rep["colours_linear"] = colours
    atlas = tl.Atlas(SIZE, idx, 24)
    block = 160
    clear = atlas.clear_block(block) or tl.free_block(SIZE, idx, block, 24)
    maps = tl.encode_maps(atlas, tone, nrm, rough, metal, dye, clear, "Cloth_Secondary", block, cast=cast)
    preview = tl.preview_maps(atlas, tone, nrm, dye, colours, cast=cast, as_built=True)
    if WEAR_PREP:
        # every real feature its own flat tone (painted-textures.md §7): the skirt's body, the waistband, the stitching,
        # the zip's lapped seam, the lining; the other pieces plain in their dyes
        tone_fl = np.full(n, 0.90, np.float32)
        tone_fl[sk[region[sk] == 70]] = 0.95
        tone_fl[lining] = 0.70
        tone_fl[stitch_mark & np.isin(piece, (SKIRT, TEE))] *= 0.82
        tone_fl[zip_mark] = 0.72
        prev_fl = tl.preview_maps(atlas, tone_fl, nrm, dye, colours, cast=np.ones((n, 3), np.float32), as_built=True)
        tl.write_png(CACHE / "preview_flat.png", prev_fl["albedo"])
        gim = np.zeros((n, 4), np.float32)
        gim[:, 3] = 1
        gim[skirt_outer, :3] = (1, 0, 0)
        gim[t[np.isin(region[t], (60, 61, 62))], :3] = (0, 1, 0)
        gim[np.isin(piece, (RINGS, TABS, BELT, BUCKLE, LOOPS)), :3] = (0, 0, 1)
        tl.write_png(CACHE / "preview_group.png", atlas.full(gim, (0, 0, 0, 1)))
        log("wear prep", CACHE)
    return maps, preview, colours, rep


def main():
    d = load_bake()
    maps, preview, colours, rep = compose(d)
    for kind, arr in preview.items():
        tl.write_png((OUT or CACHE) / f"preview_{kind}.png", arr)
    for kind, arr in maps.items():
        tl.write_png(TEX / f"{kind}.png", arr)
    material = {"shader": "CHAR_BASE_AlphaTest", "two_sided_suffix": "_Briefs", "normal_encoding": "bg3-ag",
                "mask_slots": ["Underwear_Bra", "Nipple Covers", "Underwear_Panties", "Underwear_Panties_Tail", "Private_Parts", "ModestyLeaf"],
                "colors": colours}
    MATJSON.write_text(json.dumps(material, indent=2) + "\n", encoding="utf-8")
    REPORT.write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8")
    log("report", json.dumps(rep))
    log(f"done {time.time() - T0:.0f} s")


main()
