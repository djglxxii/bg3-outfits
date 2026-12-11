"""Harlequin Outfit, stage 6: the maps of the heels and stockings item, on the stage-5 layout
(tools/uv_harlequin.py --item=boots).

  blender.cmd --background reference/game/workbench/harlequin.blend --python-exit-code 1
      --python tools/texture_harlequin_boots.py -- [--size=4096] [--rebake] [--out=<dir>]
      [--wear=<dir of painted_<view>.png>]  (the 1.0.0.52 test maps; depths --wear-depth-patent/knit)
      [--matte]  (1.0.0.53 test maps: matte tights; --matte-rough, --matte-stretch, --matte-grain-mm, --matte-debug)
      [--silk]   (1.0.0.54 test maps: smooth silk-satin tights; --silk-rough, default 0.60; implies --matte's knit)
      [--wear=<dir> --wear-boots-only]  (1.0.0.55, shipped: crinkled patent; the stockings the original satin with only
                                         the ankle's gathering as relief; --ankle-full/--ankle-zero, m)
      [--diag=grain,stretch,wtone,wrelief,ao,ctone]  (look-dev: turn those stocking layers off, one by one)

A fork of tools/texture_harlequin.py (the Motley's: its swatches, world-space reading and encoding), without the Motley's
pattern. Materials by piece: the boot and its sole and heel gold patent, the strap and the stockings' bands the Motley's
gold leather, the buckle and zip its gold metal, the outsole and top-lift black rubber, her right stocking purple and
her left black. Channels as the Motley's, so one dye changes both items alike: Cloth_Primary purple, Cloth_Secondary
black, Leather_Primary gold leather and patent, Metal_Primary gold hardware. Every number without a source is [mine].
"""
import json
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import texlib as tl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in ARGS if a.startswith("--"))
ITEM, SIZE = "boots", int(OPT.get("size", "4096"))
COLL, PROJECT = "HQ_BootsItem", "harlequin-boots"
PROJECT = ROOT / "projects" / PROJECT
CACHE = ROOT / f"reference/game/workbench/build-harlequin-tex-{ITEM}"
SWATCH = ROOT / "reference/game/harlequin/refpack/out"
OUT = Path(OPT["out"]).resolve() if "out" in OPT else None
TEX, MATJSON = (OUT, OUT / "material.json") if OUT else (PROJECT / "art/textures", PROJECT / "art/material.json")
REPORT = (OUT or ROOT / "projects/harlequin/review") / f"stage6-texture-{ITEM}.json"
for d in (TEX, CACHE, REPORT.parent):
    d.mkdir(parents=True, exist_ok=True)
T0 = time.time()
H0 = 0.0068
LUM = np.array([0.2126, 0.7152, 0.0722])
AO_SIZE, AO_DISTANCE, AO_SAMPLES, AO_FLOOR = 2048, 0.02, 64, 0.45
CAST = float(OPT.get("cast", 0.12))                              # how far a texel's colour may leave its dye's, each way
TILE_MM = dict(satin=150.0, gold=150.0)          # [prompt]
FLAT_PX, FADE_PX, RELIEF_PX = 96, 96, 10
# material: swatch, dye channel, mean tone, roughness, relief (mm for one standard deviation of the swatch's fine detail,
# set so the normal's mean tilt is 3 to 5 degrees: at 0.09 mm the leather's was 12, far past fine leather's 2 to 4)
MATS = {
    "purple":    dict(sw="satin", dye="Cloth_Primary", tone=0.42, rough=0.52, relief=0.012),
    "black":     dict(sw="satin", dye="Cloth_Secondary", tone=0.42, rough=0.52, relief=0.012, target=(0.010, 0.010, 0.013)),
    "goldleath": dict(sw="gold", dye="Leather_Primary", tone=0.50, rough=0.34, relief=0.022, metal=0.85),
    # the boots' patent: the Motley's gold leather with a mirror finish (the source's boots are the shiniest thing on her):
    # the grain almost gone and the roughness near the encoder's floor [mine]
    "patent":    dict(sw="gold", dye="Leather_Primary", tone=0.55, rough=0.19, relief=0.004, metal=0.85),
    "goldmetal": dict(sw=None, dye="Metal_Primary", tone=0.82, rough=0.28, metal=1.0, target=(0.72, 0.47, 0.13)),
    "rubber":    dict(sw=None, dye="Cloth_Secondary", tone=0.40, rough=0.78, target=(0.010, 0.010, 0.013)),
}
# --matte (1.0.0.53 test item "Harlequin Heels and Stockings (test)"; the user, 2026-12-11, in game: the stockings in the
# bodysuit's satin read as thick leather or latex, "go ahead with matte stockings"): opaque matte tights, as the source
# picture's. The stocking cloth (purple and black: the knit and the stocking over the garter's button) leaves the satin
# swatch for a plain knit: roughness MATTE_ROUGH, no swatch colour cast, a faint knit grain (MATTE_GRAIN) and a lightening
# where tights thin as they stretch (MATTE_STRETCH), both below. The gold bands, garters and boots are as before; the dye
# targets stay the satin's, so the solve keeps each channel's colour and MSK stays the same.
MATTE = OPT.get("matte") == "1" or OPT.get("silk") == "1"
MATTE_ROUGH = float(OPT.get("matte-rough", 0.80))                # with the grain and the AO's roughening: median 0.80
# --silk (1.0.0.54 test item; the user, 2026-12-11, in game on the matte: "the matte looks good but there is this slightly
# splotchiness to the texturing ... I'm kind of picturing a very smooth silk-like appearance"): the matte tights with every
# layer that put blotches on the thigh taken off, found by turning each off in game-size renders (--diag, 1.0.0.54
# diagnosis in the handbook): no knit grain, no stretch lightening, no tone from the painted wear and the knee creases (their
# relief is kept, the painted relief only at the knee and the ankle), the AO's shade and roughening on the stocking
# smoothed to a broad gradient; one even roughness SILK_ROUGH for a soft, continuous highlight (satin silk: between the
# bodysuit's 0.52 satin and the matte's 0.80) [mine].
SILK = OPT.get("silk") == "1"
SILK_ROUGH = float(OPT.get("silk-rough", 0.60))
DIAG = set(OPT.get("diag", "").split(",")) - {""}
# --wear-boots-only (1.0.0.55; the user, 2026-12-11, in game on the 1.0.0.54 test items: the boots look great, the
# stockings not: "revert the stockings back to the pre-model painting ... I do like the slight creasing around the boots
# if we can retain that", too much splotchiness at the front of the knees and odd bulges at the top). With --wear=<dir>:
# the patent's painted crinkles as the test item's; the stockings the original satin (no matte, silk or knit), and of
# the painted wear only the ankle's gathering above the boot, as relief (no tone, no roughness change), full below
# ANKLE_FULL and gone by ANKLE_ZERO (the boot's collar tops out at z 0.259 m; heights in m) [mine]. The knit's relief
# keeps the test item's scale (p95 0.5 mm over the whole stocking), so the ankle creases are the ones seen in game.
BOOTS_ONLY = OPT.get("wear-boots-only") == "1"
ANKLE_FULL, ANKLE_ZERO = float(OPT.get("ankle-full", 0.275)), float(OPT.get("ankle-zero", 0.305))
assert not (BOOTS_ONLY and (OPT.get("matte") or OPT.get("silk") or not OPT.get("wear"))), "--wear-boots-only: with --wear, without --matte/--silk"
if BOOTS_ONLY:
    DIAG |= {"wtone"}
if SILK:
    DIAG |= {"grain", "stretch", "wtone", "ctone"}
    MATTE_ROUGH = SILK_ROUGH
if MATTE:
    for k_ in ("purple", "black"):
        MATS[k_] = dict(MATS[k_], sw=None, knit=True, tone=0.42, rough=MATTE_ROUGH)
PIECE_MAT = {"HQ_BootUpper": "patent", "HQ_BootSole": "patent", "HQ_BootStrap": "goldleath", "HQ_BootBuckle": "goldmetal",
             "HQ_BootZip": "goldmetal", "HQ_Stocking": "purple", "HQ_Garter": "goldleath"}
# the outsole and the heel's top-lift are black rubber; the stocking's band is the Motley's gold leather
REGION_MAT = {("HQ_BootSole", 95): "rubber", ("HQ_BootSole", 97): "rubber", ("HQ_Stocking", 107): "goldleath",
              ("HQ_Garter", 11): "goldmetal", ("HQ_Garter", 14): "purple"}     # the garter (since 1.0.0.20): strap, wire, the stocking over the button
XLIM = 0.16


def log(*a):
    print("OUT", *a, flush=True)


# ---------------------------------------------------------------------------------------------------- swatches
def swatch(name):
    """(h, w, 4) float32: linear RGB over the swatch's mean luminance (so its luminance averages 1), and its relief in
    standard deviations; and the swatch's mean linear colour. Flattened, then cross-faded at the edges so it tiles."""
    f = CACHE.parent / f"build-harlequin-swatch-{name}.npz"
    src = SWATCH / f"swatch-{name}.png"
    if f.exists() and f.stat().st_mtime > src.stat().st_mtime and "rebake" not in OPT:
        z = np.load(f)
        return z["img"], z["mean"]
    rgb = tl.lin(tl.load_png(src)[..., :3]).astype(np.float32)
    mean = rgb.reshape(-1, 3).mean(0)
    rgb = rgb / np.maximum(tl.box_blur(rgb, FLAT_PX), 1e-4) * mean            # the slow drift out; box_blur wraps
    lum = np.sqrt(np.clip(rgb @ LUM.astype(np.float32), 0, None))             # a perceptual-ish scale for the relief
    hgt = lum - tl.box_blur(lum, RELIEF_PX)
    hgt = np.clip(hgt / max(float(hgt.std()), 1e-6), -3, 3)
    img = np.concatenate([rgb / float(mean @ LUM), hgt[..., None]], 2)
    for axis in (0, 1):                                                       # cross-fade the last FADE_PX into the first
        n = img.shape[axis]
        w = np.linspace(0, 1, FADE_PX, dtype=np.float32).reshape((-1, 1, 1) if axis == 0 else (1, -1, 1))
        head, tail = np.take(img, range(FADE_PX), axis), np.take(img, range(n - FADE_PX, n), axis)
        body = np.take(img, range(FADE_PX, n - FADE_PX), axis)
        img = np.concatenate([w * head + (1 - w) * tail, body], axis)
    np.savez(f, img=img.astype(np.float32), mean=mean)
    return img.astype(np.float32), mean


def triplanar(img, mm, N, tile_mm, full_px):
    """img read at world points mm (n, 3) from the side each normal faces. full_px: the swatch's size before the cross-fade
    cropped it, which is what tile_mm measured."""
    s = full_px / tile_mm
    out = np.zeros((len(mm), img.shape[2]), np.float32)
    for a in range(0, len(mm), 1500000):
        p, n = mm[a:a + 1500000] * s, np.abs(N[a:a + 1500000]).astype(np.float64) ** 8
        n /= n.sum(1, keepdims=True)
        acc = 0
        for ax, (i, j) in enumerate(((1, 2), (0, 2), (0, 1))):
            acc = acc + n[:, ax, None] * tl.bilinear(img, p[:, i], p[:, j])
        out[a:a + 1500000] = acc
    return out


# ---------------------------------------------------------------------------------------------------- the bake
objs = sorted((o for o in bpy.data.collections[COLL].objects if o.name != "HQ_Leg_Form"), key=lambda o: o.name)
names = [o.name for o in objs]
attrs = {"region": "HQ_Region"}
meshes = [tl.mesh_arrays(o, attrs, split=(0, 0)) for o in objs]
bake = tl.bake_texels(meshes, SIZE)
idx, piece, face, P, N, btri, bary = (bake[k] for k in ("idx", "piece", "face", "P", "N", "tri", "bary"))
n = len(idx)
mm = P * 1000.0
log("pieces", len(objs), "texels", n, "fill %.1f%%" % (100 * n / SIZE ** 2), "bake %.0f s" % (time.time() - T0))


def face_tpm(m):
    uv, co = m["uv"][m["tl"]].astype(np.float64), m["co"][m["lv"][m["tl"]]]
    e1, e2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
    a_uv = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) / 2
    a_3d = np.linalg.norm(np.cross(co[:, 1] - co[:, 0], co[:, 2] - co[:, 0]), axis=1) / 2
    k = len(m["ls"])
    return np.sqrt(np.bincount(m["tp"], a_uv, k) / np.maximum(np.bincount(m["tp"], a_3d, k), 1e-12)) * SIZE


tpm = np.zeros(n)                                                # texels a metre, per texel
region = np.zeros(n, np.int32)
for p, m in enumerate(meshes):
    sel = piece == p
    tpm[sel] = face_tpm(m)[face[sel]]
    region[sel] = m["region"][face[sel]]
tpm = np.clip(tpm, 300, 20000)
mat = np.empty(n, "U10")
for p, name in enumerate(names):
    sel = piece == p
    mat[sel] = PIECE_MAT[name]
    for (nm_, reg), key in REGION_MAT.items():
        if nm_ == name:
            mat[sel & (region == reg)] = key

# her left stocking is black (workbench +x is her left), her right purple [source]
ist = names.index("HQ_Stocking")
mat[(piece == ist) & (region == 106) & (P[:, 0] > 0)] = "black"
if "HQ_Garter" in names:                                         # the stocking over the clip's button, by side as the stocking
    mat[(piece == names.index("HQ_Garter")) & (region == 14) & (P[:, 0] > 0)] = "black"
log("stocking texels", {k: int(((piece == ist) & (mat == k)).sum()) for k in ("purple", "black", "goldleath")})

# The zip set into its slit, painted (garment review fault 3; the user, 2026-12-06: "go ahead with your picks"): across the
# tape, the outer ZIP_LIP mm each side is the boot's patent, the two leather edges meeting over the tape; then a dark
# groove ZIP_GROOVE mm wide; the teeth in the middle. The pull at the top stays gold. Measured across from the tape's own
# centre line, found per millimetre of height on each boot. Sizes [mine], after a 5 mm coil zip's 2.5 mm chain.
# Since the reviewer's look at 1.0.0.19's first renders (a tape 0.35 mm proud still read as laid on) the chain is painted
# into the upper itself along the centre line tools/create_harlequin_boots.py saves (no tape mesh; HQ_BootZip is the pull):
# the teeth gold metal, a dark groove, the leather's edges rounding down into it, and a bottom stop at the low end.
ZIP_TEETH, ZIP_GROOVE, ZIP_LIP, ZIP_STOP = 1.25, 0.55, 1.0, 2.5   # half the teeth; groove; lip; the stop's height (mm)
from mathutils import kdtree as _kd                              # noqa: E402
_zj = json.loads((ROOT / "reference/game/workbench/build-harlequin/boots-zip.json").read_text(encoding="utf-8"))
_zc, _za = np.array(_zj["centre"]) * 1000.0, np.array(_zj["across"])
iup = names.index("HQ_BootUpper")
zip_across = np.full(n, 99.0, np.float32)                         # mm across the chain from its centre line
zip_from_low = np.zeros(n, np.float32)                            # mm above the chain's low end
for sgn in (1, -1):
    c_ = _zc * [sgn, 1, 1]
    a_ = _za * [sgn, 1, 1]
    lo_, hi_ = c_.min(0) - 6, c_.max(0) + 6
    cand = np.flatnonzero((piece == iup) & np.all((mm > lo_) & (mm < hi_), 1) & (N[:, 0] * -sgn > 0.3))
    tr = _kd.KDTree(len(c_))
    for i_, p_ in enumerate(c_):
        tr.insert(p_, i_)
    tr.balance()
    for t_ in cand:
        _, j_, _ = tr.find(mm[t_])
        d_ = mm[t_] - c_[j_]
        zip_across[t_] = abs(float(d_ @ a_[j_]))
        zip_from_low[t_] = mm[t_, 2] - c_[0, 2]
on_zip = (zip_across < ZIP_TEETH + ZIP_GROOVE + ZIP_LIP) & (zip_from_low > -0.5) & (zip_from_low < (_zc[-1, 2] - _zc[0, 2]) + 0.5)
is_stop = on_zip & (zip_from_low < ZIP_STOP) & (zip_across < ZIP_TEETH + 0.4)
mat[on_zip & (zip_across <= ZIP_TEETH)] = "goldmetal"
mat[is_stop] = "goldmetal"
zip_pull = np.zeros(n, bool)                                     # kept for the height-step log
on_tape = on_zip
log("zip texels", dict(teeth=int((on_zip & (zip_across <= ZIP_TEETH)).sum()),
                       groove=int((on_zip & (zip_across > ZIP_TEETH) & (zip_across <= ZIP_TEETH + ZIP_GROOVE)).sum()),
                       lips=int((on_zip & (zip_across > ZIP_TEETH + ZIP_GROOVE)).sum()), stop=int(is_stop.sum()),
                       pull=int((piece == names.index("HQ_BootZip")).sum())))

ao_file = CACHE / "ao.npy"
if "rebake" in OPT or not ao_file.exists() or ao_file.stat().st_mtime < Path(bpy.data.filepath).stat().st_mtime:
    np.save(ao_file, tl.bake_ao(meshes, AO_SIZE, AO_DISTANCE, AO_SAMPLES))
    log("AO baked, %.0f s" % (time.time() - T0))
ao = tl.sample_ao(np.load(ao_file), idx, SIZE).astype(np.float32)

tone = np.zeros(n, np.float32)
rough = np.zeros(n, np.float32)
metal = np.zeros(n, np.float32)
H = np.zeros(n, np.float32)                                      # mm
alpha = np.ones(n, np.float32)
cast = np.ones((n, 3), np.float32)
dye = np.empty(n, "U17")
target = {}                                                      # dye -> (linear colour wanted, the material that sets it)
grain = tl.fbm(mm / 6.0, 1.0, 3, seed=5).astype(np.float32)
fine = tl.fbm(mm / 0.8, 1.0, 2, seed=6).astype(np.float32)

for key in sorted(set(mat.tolist())):
    M = MATS[key]
    sel = np.flatnonzero(mat == key)
    dye[sel] = M["dye"]
    rough[sel] = M["rough"]
    metal[sel] = M.get("metal", 0.0)
    if M["sw"]:
        img, mean = swatch(M["sw"])
        s = triplanar(img, mm[sel], N[sel], TILE_MM[M["sw"]], img.shape[0] + FADE_PX)
        rel = np.clip(s[:, :3], 0, None)
        l = rel @ LUM.astype(np.float32)
        tone[sel] = M["tone"] * l
        chroma = mean / float(mean @ LUM)
        cast[sel] = np.clip(rel / np.maximum(l, 1e-4)[:, None] / chroma, 1 - CAST, 1 + CAST)
        H[sel] = M["relief"] * s[:, 3]
        rough[sel] += 0.05 * np.clip(-s[:, 3], -2, 2) * (M["relief"] > 0)      # hollows a little rougher
        tgt = np.array(M["target"]) if "target" in M else mean
    elif M.get("knit"):                                          # --matte: flat tone; grain and stretch come below
        tone[sel] = M["tone"]
        tgt = np.array(M["target"]) if "target" in M else swatch("satin")[1]
    elif M.get("metal"):
        # Aged hardware (the user, 2026-11-29, of the belt buckle: "it looks too perfect as it is now"): grime in the
        # recesses and in patches, pits, and scratches drawn as fine lines across it (texlib.aged_metal).
        t_, h_, m_, r_, grime_ = tl.aged_metal(mm[sel], ao[sel], M["tone"], M["rough"], seed=70)
        scratch = tl.smoothstep(0.62, 0.80, tl.fbm(mm[sel] * np.array([0.25, 3.0, 3.0]), 1.0, 2, seed=77)).astype(np.float32)
        tone[sel] = t_ * (1 + 0.18 * scratch * (1 - grime_))
        rough[sel] = r_ - 0.06 * scratch
        metal[sel] = m_
        H[sel] = h_ - 0.012 * scratch
        tgt = np.array(M["target"])
    else:
        tone[sel] = M["tone"] * (1 + 0.07 * grain[sel])
        rough[sel] += 0.07 * grain[sel] + 0.04 * fine[sel]
        H[sel] = 0.004 * fine[sel] if M.get("metal") else 0.03 * grain[sel] + 0.012 * fine[sel]
        tgt = np.array(M["target"])
    if M["dye"] not in target or key in ("purple", "black", "dots", "goldleath", "goldmetal", "stripe"):
        target[M["dye"]] = (np.asarray(tgt, np.float64), key)
log("materials", {k: int((mat == k).sum()) for k in sorted(set(mat.tolist()))}, "%.0f s" % (time.time() - T0))

# ---------------------------------------------------------------------------------------------------- matte tights
# --matte only. Every number [mine].
# - Grain: value noise stretched up the leg (wales run up a stocking), two octaves, the finer one's lattice MATTE_GRAIN[0]
#   mm across and MATTE_GRAIN[1] mm up. Nothing finer than about 3 texels at the knit's density (about 3.3 texels a mm):
#   a weave sampled below the texel spacing moires (the Body Type 2 sleeve lesson, handbook 2026-12-11). The report gives
#   the share of the grain's variance that a texel grid cannot hold (above its Nyquist), measured on a flat patch.
# - Stretch: tights thin and lighten where the leg pushes them out. A share 0..1 from the knit's facing forward
#   (normal's +y) and its local bulges (the kneecap, the shin's ridge, the calf: the surface's offset from its own 8 mm
#   smoothing along the normal, less that offset's 25 mm smoothing, so the leg's plain roundness doesn't count), full
#   below the knee and half by the top of the thigh. Tone only: tone x (1 + MATTE_STRETCH x share).
MATTE_GRAIN = (float(OPT.get("matte-grain-mm", 1.0)), float(OPT.get("matte-grain-up-mm", 3.0)))
MATTE_GRAIN_TONE, MATTE_GRAIN_H, MATTE_GRAIN_ROUGH = (0.025, 0.006, 0.03) if "grain" not in DIAG else (0.0, 0.0, 0.0)
MATTE_STRETCH = float(OPT.get("matte-stretch", 0.06)) if "stretch" not in DIAG else 0.0
matte_rep = None
if MATTE:
    kn = np.flatnonzero(np.isin(mat, ("purple", "black")))
    gscale = np.array([2 * MATTE_GRAIN[0], 2 * MATTE_GRAIN[0], 2 * MATTE_GRAIN[1]])
    g_ = tl.fbm(mm[kn] / gscale, 1.0, 2, seed=91).astype(np.float32)
    g_ = g_ / max(float(g_.std()), 1e-6)
    tone[kn] *= (1 + MATTE_GRAIN_TONE * np.clip(g_, -2.5, 2.5)).astype(np.float32)
    H[kn] += (MATTE_GRAIN_H * np.clip(g_, -2.5, 2.5)).astype(np.float32)
    rough[kn] += (MATTE_GRAIN_ROUGH * np.clip(g_, -2.5, 2.5)).astype(np.float32)
    # what a texel grid can hold of that grain: a flat patch sampled 4 times finer than the knit's p5 density
    tpmm_lo = float(np.percentile(tpm[kn], 5)) / 1000
    step_ = 1 / (4 * tpmm_lo)
    xs_ = np.arange(256) * step_
    gx_, gz_ = np.meshgrid(xs_, xs_)
    pat_ = tl.fbm(np.stack([gx_.ravel(), np.zeros(gx_.size), gz_.ravel()], 1) / gscale, 1.0, 2, seed=91).reshape(256, 256)
    F_ = np.abs(np.fft.fft2(pat_ - pat_.mean())) ** 2
    f_ = np.abs(np.fft.fftfreq(256, d=0.25))                    # cycles a texel
    over_ = (f_[None, :] > 0.5) | (f_[:, None] > 0.5)
    under4_ = (np.hypot(f_[None, :], f_[:, None]) > 0.25)
    # stretch
    nrm_ = N[kn]
    off_ = np.zeros(len(kn), np.float32)
    for ax_ in range(3):
        off_ += (mm[kn, ax_] - tl.smooth3d(mm[kn], mm[kn, ax_], cell=3.0, sigma=8.0)) * nrm_[:, ax_]
    bulge_ = off_ - tl.smooth3d(mm[kn], off_, cell=6.0, sigma=25.0)
    bulge_n = np.clip(bulge_ / max(float(np.percentile(bulge_, 95)), 1e-6), 0, 1)
    front_ = tl.smoothstep(0.15, 0.85, nrm_[:, 1])
    zone_ = 1 - 0.5 * tl.smoothstep(0.60, 0.78, P[kn, 2])
    share_ = np.clip(0.65 * front_ + 0.6 * bulge_n, 0, 1) * zone_
    share_ = tl.smooth3d(mm[kn], share_, cell=3.0, sigma=6.0)   # no edge where the parts meet
    tone[kn] *= (1 + MATTE_STRETCH * share_).astype(np.float32)
    matte_rep = dict(rough_base=MATTE_ROUGH, grain_lattice_mm=dict(across=MATTE_GRAIN[0], up=MATTE_GRAIN[1]),
                     knit_texels_per_mm_p5_50_95=[round(float(v_) / 1000, 2) for v_ in np.percentile(tpm[kn], (5, 50, 95))],
                     grain_lattice_texels_across_at_p5=round(MATTE_GRAIN[0] * tpmm_lo, 2),
                     grain_variance_above_texel_nyquist=round(float(F_[over_].sum() / F_.sum()), 4),
                     grain_variance_finer_than_4_texels=round(float(F_[under4_].sum() / F_.sum()), 4),
                     grain=dict(tone=MATTE_GRAIN_TONE, height_mm=MATTE_GRAIN_H, rough=MATTE_GRAIN_ROUGH),
                     stretch=MATTE_STRETCH, stretch_share_p5_50_95=[round(float(v_), 3) for v_ in np.percentile(share_, (5, 50, 95))],
                     bulge_p95_mm=round(float(np.percentile(bulge_, 95)), 2))
    log("matte", json.dumps(matte_rep))
    if OPT.get("matte-debug"):                                   # look-dev: the stretch share alone as tone
        tone[kn] = (0.15 + 0.8 * share_).astype(np.float32)

# the zip's teeth: ridges across the chain every 2 mm, 0.08 mm high, between two grooves 0.15 mm deep and dark, the leather's
# edges rounding down into them; every change eased over ZIP_EASE mm so the height never steps (2718 steps with hard
# edges; 304 at 0.12 and 0.25 mm; 1 now) [mine]
ZIP_EASE = 0.45
zo = np.flatnonzero(on_tape)
a_ = zip_across[zo]
teeth_w = 1 - tl.smoothstep(ZIP_TEETH - ZIP_EASE / 2, ZIP_TEETH + ZIP_EASE / 2, a_)
lip_w = tl.smoothstep(ZIP_TEETH + ZIP_GROOVE - ZIP_EASE / 2, ZIP_TEETH + ZIP_GROOVE + ZIP_EASE, a_)
groove_w = (1 - teeth_w) * (1 - lip_w)
edge = 1 - tl.smoothstep(ZIP_TEETH + ZIP_GROOVE, ZIP_TEETH + ZIP_GROOVE + ZIP_LIP, a_)   # the leather rounding down
f_ = zip_from_low[zo]
end_w = tl.smoothstep(-0.5, ZIP_EASE, f_)                        # the slit ends at the stop
stop_w = (1 - tl.smoothstep(ZIP_STOP - ZIP_EASE / 2, ZIP_STOP + ZIP_EASE / 2, f_)) * teeth_w
ridge = 0.5 + 0.5 * np.sin(mm[zo, 2] * (math.tau / 2.0))
H[zo] += (end_w * (0.08 * ridge * teeth_w * (1 - stop_w) + 0.10 * stop_w - 0.15 * groove_w - 0.06 * lip_w * edge)).astype(np.float32)
tone[zo] *= (1 - 0.75 * groove_w * end_w).astype(np.float32)
rough[zo] += (0.7 - rough[zo]) * groove_w * end_w
pattern_rep = badge_rep = pend_rep = None

# ---------------------------------------------------------------------------------------------------- knit creases
# The stockings' creases behind the knee (the user, 2026-12-06: "use the Kunoichi Outfit 'wrinkle' painting effect for
# the stockings behind the knee"; "yes, go ahead with both"). The Kunoichi leggings' knee creases, ported as they passed
# in game (tools/texture_kunoichi.py "knit creases"; the user picked their 1x depth over 1.8x): placed by the body's bend
# field (foldlib.body_field), traced on the stocking's knit (HQ_Region 106) behind the knee only. The ankle is inside the
# boot, so it gets none. Painted creases do not move with the leg, so they stay shallow. Numbers are Kunoichi's [mine].
CREASE_WEIGHTS = dict(ankle_up_20=2.0, toe_off=1.0, ankle_down_30=0.5)
CREASES = {"knee": dict(z=(0.48, 0.64), back=True, spacing=8.0, seed=0.10, stop=0.04, full=0.15, depth=0.9)}
CREASE_BIAS, CREASE_TONE = 0.4, ((0.02, 0.08) if "ctone" not in DIAG else (0.0, 0.0))
CREASE_SCALE = float(OPT.get("crease-scale", 1.0))
crease_rep = {}
if OPT.get("creases", "1") == "1":
    import foldlib as fl
    from mathutils import Vector
    so_ = bpy.data.objects["HQ_Stocking"]
    cfg_key = json.dumps(dict(c=CREASES, w=CREASE_WEIGHTS))
    cache = CACHE / "creases.json"
    blend_t = Path(bpy.data.filepath).stat().st_mtime
    old = json.loads(cache.read_text()) if cache.is_file() else None
    if old and old["key"] == cfg_key and old["blend_mtime"] == blend_t and "recrease" not in OPT:
        traced = {k: [[(Vector(p[:3]), p[3]) for p in c] for c in cs] for k, cs in old["curves"].items()}
    else:
        field = fl.body_field(bpy.data.objects["HUM_F_NKD_Body_A_Mesh"], bpy.data.objects["Armature"],
                              {**fl.POSE_WEIGHTS, **{k.replace("_", "-"): w for k, w in CREASE_WEIGHTS.items()}})
        me_ = so_.data
        reg_ = np.zeros(len(me_.polygons), np.int64)
        me_.attributes["HQ_Region"].data.foreach_get("value", reg_)
        W_, R_ = so_.matrix_world, so_.matrix_world.to_3x3()
        cen = np.array([tuple(W_ @ f.center) for f in me_.polygons])
        nrm_ = np.array([tuple((R_ @ f.normal).normalized()) for f in me_.polygons])
        traced = {}
        for k, c in CREASES.items():
            faces_ = (reg_ == 106) & (cen[:, 2] > c["z"][0]) & (cen[:, 2] < c["z"][1]) & ((nrm_[:, 1] < 0.25) if c["back"] else True)
            traced[k] = fl.piece_curves(so_, field, c["spacing"] / 1000, c["seed"], c["stop"], faces=faces_,
                                        allowed=lambda q, c=c: c["z"][0] < q.z < c["z"][1])
        cache.write_text(json.dumps(dict(key=cfg_key, blend_mtime=blend_t, curves={
            k: [[list(map(float, p)) + [float(cv)] for p, cv in cs] for cs in v] for k, v in traced.items()})))
    st_ = np.flatnonzero((piece == ist) & (region == 106))
    for k, c in CREASES.items():
        f_ = fl.texel_folds(P, st_[(P[st_, 2] > c["z"][0] - .02) & (P[st_, 2] < c["z"][1] + .02)], traced[k], c["spacing"] / 1000)
        sel = f_["i"]
        if not len(sel):
            crease_rep[k] = dict(curves=len(traced[k]), texels=0)
            continue
        along = np.clip(1 + 0.3 * tl.fbm(mm[sel], 30.0, 2, 361 + len(k)), 0.5, 1.4)
        a = (c["depth"] * CREASE_SCALE * tl.smoothstep(c["stop"], c["full"], f_["c"]) * f_["t"] * along).astype(np.float32)
        sig = max(c["spacing"] / 4, 3.0)
        abar = tl.smooth3d(mm[sel], a, cell=sig / 2, sigma=sig)
        h = fl.fold_heights(f_["d"], f_["d2"], a, abar, c["spacing"], CREASE_BIAS, soft=True).astype(np.float32)
        H[sel] += h
        rel = h / (c["depth"] * CREASE_SCALE)
        tone[sel] *= (1 + CREASE_TONE[0] * np.clip(rel, 0, None) / (1 - CREASE_BIAS)
                      - CREASE_TONE[1] * np.clip(-rel, 0, None) / CREASE_BIAS).astype(np.float32)
        lens = [round(sum((b[0] - a_[0]).length for a_, b in zip(cv, cv[1:])) * 1000) for cv in traced[k]]
        crease_rep[k] = dict(curves=len(traced[k]), length_mm=lens, texels=int(len(sel)),
                             height_mm_p5_p95=[round(float(np.percentile(h, q)), 2) for q in (5, 95)],
                             texels_per_spacing=round(float(np.median(tpm[sel])) * c["spacing"] / 1000, 1))
    log("creases", json.dumps(crease_rep))

# ---------------------------------------------------------------------------------------------------- painted creases
# --wear=<dir> (1.0.0.52 test item "Harlequin Heels and Stockings (test)"; the user, 2026-12-11, plan approved): the
# image model's paint-overs of tools/render_harlequin_bt1_wear.py's lit renders, read back as relief by
# tools/harlequin_bt1_wear.py (references/painted-textures.md section 6).
# - Heels: crinkled patent (the source's boots) on the upper only: creases across the ankle and the toe and small
#   crinkles that break the reflections up; the sole, heel, strap and zip stay smooth (the zip's chain and a few mm
#   round it are left out). Painted as matte shading (a glossy first painting put its highlights in as bumps).
# - Stockings: soft wrinkles behind the knee and a slight gathering at the ankle above the boot, over the knit creases
#   above, which are kept.
# Without --wear nothing here runs and the maps are as before.
wear_rep = None
if OPT.get("wear"):
    sys.path.insert(0, str(ROOT / "tools"))
    import harlequin_bt1_wear as bw
    wear_rep = {}
    GROUPS_W = {
        "patent": dict(sel=(piece == iup) & (mat == "patent") & ~on_zip, depth=float(OPT.get("wear-depth-patent", 0.5)),
                       smooth=float(OPT.get("wear-smooth-patent", 1.2)), broad=25.0, dark=(float(OPT.get("wear-tone-patent", 0.5)), 0.85), rough=0.04,
                       views="boots_front,boots_back,boot_l_outer,boot_r_outer,boot_l_inner,boot_r_inner"),
        "knit": dict(sel=(piece == ist) & (region == 106), depth=float(OPT.get("wear-depth-knit", 0.5)) * ("wrelief" not in DIAG),
                     smooth=float(OPT.get("wear-smooth-knit", 1.5)), broad=40.0,
                     dark=(float(OPT.get("wear-tone-knit", 1.5)) * ("wtone" not in DIAG), 0.75), rough=0.0,
                     views=OPT.get("wear-views-knit", "legs_front,legs_back,boots_front,boots_back")),
    }
    for g, c in GROUPS_W.items():
        ts_ = np.flatnonzero(c["sel"])
        band_, wsum_, r_ = bw.read(P, N, ts_, OPT["wear"], g, c["views"].split(","), c["smooth"], c["broad"])
        if g == "patent":                                        # eased out over 3 mm round the zip's chain
            band_ = band_ * tl.smoothstep(ZIP_TEETH + ZIP_GROOVE + ZIP_LIP, ZIP_TEETH + ZIP_GROOVE + ZIP_LIP + 3.0, zip_across[ts_])
        painted_ = np.abs(band_) > 1e-6
        scale_ = c["depth"] / max(float(np.percentile(np.abs(band_[painted_]), 95)), 1e-6)
        h_ = (scale_ * band_).astype(np.float32)
        if g == "knit" and SILK:
            # --silk: the painted relief kept only where the leg bends, behind and over the knee (z 0.44-0.66 m, eased over
            # 30 mm) and the ankle's gathering above the boot (below z 0.34, eased to 0.37); the thigh and shin smooth [mine]
            z_ = P[ts_, 2]
            keep_ = np.maximum(tl.smoothstep(0.41, 0.44, z_) * (1 - tl.smoothstep(0.66, 0.69, z_)),
                               1 - tl.smoothstep(0.34, 0.37, z_)).astype(np.float32)
            h_ *= keep_
            band_ = band_ * keep_
            r_["silk_relief_kept_share"] = round(float((keep_ > 0.5).mean()), 3)
        if g == "knit" and BOOTS_ONLY:
            z_ = P[ts_, 2]
            keep_ = (1 - tl.smoothstep(ANKLE_FULL, ANKLE_ZERO, z_)).astype(np.float32)
            zb_ = np.floor(z_ * 100).astype(int)
            r_["band_abs_p95_by_cm_before"] = {int(b_): round(float(np.percentile(np.abs(band_[zb_ == b_]), 95)), 4)
                                                for b_ in np.unique(zb_) if b_ < 45}
            h_ *= keep_
            band_ = band_ * keep_
            r_["ankle_only"] = dict(full_below_m=ANKLE_FULL, zero_above_m=ANKLE_ZERO, texels_kept=int((keep_ > 0).sum()),
                                    relief_mm_p5_50_95_kept=[round(float(v_), 3) for v_ in np.percentile(h_[keep_ > 0], (5, 50, 95))],
                                    max_abs_relief_above_zero_mm=float(np.abs(h_[z_ >= ANKLE_ZERO]).max()) if (z_ >= ANKLE_ZERO).any() else 0.0)
        H[ts_] += h_
        # the painting's own shade of each fold kept as tone (the Motley's lesson: relief alone barely shows)
        tone[ts_] *= np.clip(np.exp(c["dark"][0] * band_), c["dark"][1], 1.06).astype(np.float32)
        rough[ts_] -= (c["rough"] * np.clip(h_ / max(c["depth"], 1e-6), -1.5, 1.5)).astype(np.float32)
        r_.update(depth_p95_mm=c["depth"], mm_per_log=round(scale_, 3), smooth_mm=c["smooth"], broad_mm=c["broad"],
                  height_p5_50_95_mm=[round(float(v_), 3) for v_ in np.percentile(h_[painted_], (5, 50, 95))],
                  texels_per_mm_p5_50_95=[round(float(v_) / 1000, 2) for v_ in np.percentile(tpm[ts_], (5, 50, 95))])
        wear_rep[g] = r_
        log("painted creases", g, json.dumps({k: v for k, v in r_.items() if k != "views"}))

# ---------------------------------------------------------------------------------------------------- shade, encode
shade = AO_FLOOR + (1 - AO_FLOOR) * ao
knit_ = np.flatnonzero(np.isin(mat, ("purple", "black")))
ao_knit = ao[knit_].copy()
if "ao" in DIAG:                                                 # look-dev: the stocking unshaded by the AO
    shade[knit_] = 1.0
    ao[knit_] = 1.0
elif SILK:                                                       # the AO's grain off the stocking: a broad gradient only
    ao[knit_] = tl.smooth3d(mm[knit_], ao[knit_], cell=6.0, sigma=15.0).astype(np.float32)
    shade[knit_] = AO_FLOOR + (1 - AO_FLOOR) * ao[knit_]
flat = np.zeros(n, bool)
is_metal = mat == "goldmetal"                    # their grime is already in (aged_metal)
tone *= np.where(flat, 0.8 + 0.2 * ao, np.where(is_metal, 1.0, shade))
rough += 0.10 * (1 - ao)
if SILK:                                                         # one even roughness on the silk, but where the AO is deep
    rough[knit_] = (SILK_ROUGH + 0.10 * np.clip(1 - ao[knit_] - 0.15, 0, None)).astype(np.float32)
tl.check_finite(tone=tone, rough=rough, H=H, cast=cast)
clipped = {k: round(float((tone[mat == k] > 1).mean()), 4) for k in sorted(set(mat.tolist()))}
tone, rough = np.clip(tone, 0.02, 1).astype(np.float32), np.clip(rough, 0.15, 0.97).astype(np.float32)
nrm = tl.height_to_normal(SIZE, idx, H, P, (1.0 / tpm).astype(np.float32))
tilt = tl.tilt_degrees(nrm)
step_i = tl.height_steps(SIZE, idx, H, P)
steps = len(step_i)
if steps:
    log("height steps by piece", {names[k]: int((piece[step_i] == k).sum()) for k in np.unique(piece[step_i])},
        "zip: teeth/groove/lips/pull", [int(x.sum()) for x in (on_tape[step_i] & (zip_across[step_i] <= ZIP_TEETH),
                                                                on_tape[step_i] & (zip_across[step_i] > ZIP_TEETH) & (zip_across[step_i] <= ZIP_TEETH + ZIP_GROOVE),
                                                                on_tape[step_i] & (zip_across[step_i] > ZIP_TEETH + ZIP_GROOVE), zip_pull[step_i])])
if steps and OPT.get("wear"):
    log("height steps: wear texels", int(np.isin(step_i, np.flatnonzero((piece == iup) & (mat == "patent") & ~on_zip)).sum()),
        "materials", {m_: int((mat[step_i] == m_).sum()) for m_ in sorted(set(mat[step_i].tolist()))},
        "z mm", [round(float(v_) * 1000) for v_ in np.percentile(P[step_i, 2], (0, 50, 100))])
log("normals %.0f s" % (time.time() - T0))

seen = (ao > 0.3) & (alpha > 0.5)
colours, solved = {}, {}
for name, (tgt, key) in sorted(target.items()):
    sel = (dye == name) & seen & ((mat == key) if key != "stitch" else True)
    mean_tone = float(tone[sel].mean()) if sel.any() else 1.0
    c = tgt / (mean_tone * tl.cone_weight(tl.CONES[name]))
    solved[name] = dict(sets=key, target_linear=[round(float(x), 4) for x in tgt], mean_tone=round(mean_tone, 3),
                        texels=int((dye == name).sum()), over_1=bool((c > 1).any()))
    colours[name] = [round(float(x), 4) for x in np.clip(c, 0, 1)]
undyed = sorted(set(dye.tolist()) - set(colours))
assert not undyed, undyed

atlas = tl.Atlas(SIZE, idx, 24)
clear = atlas.clear_block(160) or tl.free_block(SIZE, idx, 160)
assert clear is not None, "no room for the see-through block"
maps = tl.encode_maps(atlas, tone, nrm, rough, metal, dye, clear, "Leather_Primary", 160, alpha=alpha, cast=cast)
prev = tl.preview_maps(atlas, tone, nrm, dye, colours, alpha=alpha, cast=cast, as_built=True)
for k, arr in maps.items():
    tl.write_png(TEX / f"{k}.png", arr)
for k, arr in prev.items():
    tl.write_png((OUT or CACHE) / f"preview_{k}.png", arr)
tl.write_png((OUT or CACHE) / "preview_pm.png", maps["PM"])

mj = json.loads((PROJECT / "art/material.json").read_text(encoding="utf-8"))
mj["colors"] = colours
MATJSON.write_text(json.dumps(mj, indent=2) + "\n", encoding="utf-8", newline="\n")


def stats(sel):
    return dict(texels=int(sel.sum()), tone=[round(float(x), 3) for x in np.percentile(tone[sel], (5, 50, 95))],
                rough=[round(float(x), 3) for x in np.percentile(rough[sel], (5, 50, 95))],
                tilt_deg=round(float(tilt[sel].mean()), 2), tilt_p99=round(float(np.percentile(tilt[sel], 99)), 1))


rep = dict(item=ITEM, size=SIZE, texels=n, fill=round(n / SIZE ** 2, 3), clear_block=list(clear), cast=CAST,
           swatches={k: dict(file=f"reference/game/harlequin/refpack/out/swatch-{k}.png", tile_mm=v) for k, v in TILE_MM.items()},
           pattern=pattern_rep, badge=badge_rep, pendant=pend_rep, creases=crease_rep, wear=wear_rep, matte=matte_rep,
           silk=dict(rough=SILK_ROUGH) if SILK else None, diag=sorted(DIAG),
           ao_knit_p5_50_95=[round(float(v_), 3) for v_ in np.percentile(ao_knit, (5, 50, 95))], colours=colours, solved=solved, tone_over_1_share=clipped, height_steps=steps,
           materials={k: stats(mat == k) for k in sorted(set(mat.tolist()))}, seconds=round(time.time() - T0))
REPORT.write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8", newline="\n")
log(json.dumps({k: rep[k] for k in ("colours", "tone_over_1_share", "height_steps", "seconds")}))
log(json.dumps(rep["materials"]))
