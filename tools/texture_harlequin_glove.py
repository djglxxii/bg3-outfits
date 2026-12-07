"""Harlequin Outfit, stage 6: the maps of the glove item, on the stage-5 layout (tools/uv_harlequin.py --item=glove).

  blender.cmd --background reference/game/workbench/harlequin.blend --python-exit-code 1
      --python tools/texture_harlequin_glove.py -- [--size=2048] [--rebake] [--out=<dir>]

A fork of tools/texture_harlequin_boots.py. The glove is the Motley's black satin (Cloth_Secondary, so one dye changes the
black of all three items) and its top band the Motley's gold leather (Leather_Primary); soft creases at the elbow and
the wrist are drawn in the normal map. One small piece, so the sheet is 2048 [mine].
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
ITEM, SIZE = "glove", int(OPT.get("size", "2048"))
COLL, PROJECT = "HQ_GloveItem", "harlequin-glove"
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
PIECE_MAT = {"HQ_Glove": "black"}
REGION_MAT = {("HQ_Glove", 71): "goldleath"}                     # the band at its top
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

# The gold band: everything within GOLD_W of the top cut, by place (the mesh's own band faces, tag 71, follow its triangles
# and gave a ragged sliver). The cut is tools/create_harlequin_glove.py's: square to the upper arm, TOP_T from the shoulder.
TOP_T, GOLD_W = 0.47, 9.0
_rg = bpy.data.objects["Armature"]
_Jm = lambda b: np.array(_rg.matrix_world @ _rg.data.bones[b].head_local)      # noqa: E731
_sh, _el = _Jm("Shoulder_R"), _Jm("Elbow_R")
_axu = (_el - _sh) / np.linalg.norm(_el - _sh)
top_mm = (P - (_sh + _axu * TOP_T * np.linalg.norm(_el - _sh))) @ _axu * 1000.0
mat[:] = "black"
mat[top_mm < GOLD_W] = "goldleath"
BAND_EDGE = np.abs(top_mm - GOLD_W)                             # mm from the band's lower edge, for its painted shadow
log("gold band texels", int((mat == "goldleath").sum()))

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

# soft creases where a long glove gathers, at the elbow and the wrist: rings round the arm about 6 mm apart, 0.12 mm
# high, wandering, fading out within a few centimetres of each joint [source: the glove's wrinkles; sizes mine]
_rig = bpy.data.objects["Armature"]
_J = lambda b: np.array(_rig.matrix_world @ _rig.data.bones[b].head_local) * 1000.0      # noqa: E731
_e, _w = _J("Elbow_R"), _J("Wrist_R")
_ax = (_w - _e) / np.linalg.norm(_w - _e)
_s = (mm - _e) @ _ax                                             # mm along the forearm from the elbow
_len = float(np.linalg.norm(_w - _e))
_env = np.exp(-(_s / 28.0) ** 2) + 0.8 * np.exp(-((_s - _len) / 20.0) ** 2)
_wob = tl.fbm(mm / 18.0, 1.0, 2, seed=11)
crease = (np.sin((_s + 7.0 * _wob) * (math.tau / 6.0)) * _env).astype(np.float32)
PAINT = "" if OPT.get("paint") == "0" else OPT.get("paint", "front,back,upper,lower")   # the user picked B, 2026-12-06
if PAINT:
    crease[:] = 0                                                # the painted wrinkles replace these rings
H += 0.12 * crease
# the band's own thickness, in the normal map: 0.3 mm, flat on top, eased over 1.2 mm at its lower edge (the mesh is flat there)
H += np.where(mat == "goldleath", 0.30 * tl.smoothstep(0.0, 1.2, BAND_EDGE), 0.0).astype(np.float32)
# the band stands a little proud: a shadow on the satin just under it [painted depth, as on the Motley]
tone *= np.where(mat == "black", 1 - 0.35 * np.exp(-BAND_EDGE / 1.8), 1.0).astype(np.float32)
tone *= (1 + 0.05 * crease).astype(np.float32)
pattern_rep = badge_rep = pend_rep = None

# ---------------------------------------------------------------------------------------------------- painted wrinkles
# Painted by default since 1.0.0.18 (the user, 2026-12-06, of the A/B: "B looks better, use it for the glove");
# --paint=0 for the old rings. The image model's paint-over of the glove (the user, 2026-12-06: the Kunoichi
# "wrinkle" painting "for the stockings behind the knee and perhaps the glove too"; "yes, go ahead with both"). The
# renders and their cameras are tools/render_harlequin_glove_paint.py's: each looks across the arm, so the read-back
# uses each camera's own frame (centre, right, up) instead of the Kunoichi top's turn round the vertical axis. The rest
# is the Kunoichi top's method (tools/texture_kunoichi.py "painted wrinkles", references/painted-textures.md §6):
# log(painting / render) on the glove's own pixels (the mask render), the broad part dropped (box PAINT_BROAD px,
# twice), smoothed (PAINT_SMOOTH px, twice), each texel taking the views it faces (cos^2), scaled to a p95 of
# PAINT_DEPTH mm, the creases a little darker. The satin's roughness stays the glove's 0.52, which passed in game, so
# the A/B shows the wrinkles alone. The gold band at the top is left as it is. Numbers are the Kunoichi top's [mine].
PAINT_DIR = ROOT / "reference/game/harlequin/refpack"
PAINT_BROAD, PAINT_SMOOTH = 30, int(OPT.get("paint-smooth", 4))
PAINT_DEPTH = float(OPT.get("paint-depth", 0.5))
paint_rep = None
if PAINT:
    cams = json.loads((PAINT_DIR / "paint" / "cameras.json").read_text(encoding="utf-8"))["views"]
    ts_ = np.flatnonzero(mat == "black")
    num, wsum = np.zeros(len(ts_)), np.zeros(len(ts_))
    paint_rep = dict(views={})
    near = lambda a_, r_: tl.box_blur(a_, r_)                    # noqa: E731
    for view in PAINT.split(","):
        cam_ = cams[view]
        base = tl.load_png(PAINT_DIR / "paint" / f"paint_glove_{view}.png")[..., :3].astype(np.float64)
        pnt = tl.load_png(PAINT_DIR / "out" / f"paint-glove-{view}.png")[..., :3].astype(np.float64)
        msk = tl.load_png(PAINT_DIR / "paint" / f"paint_glove_{view}_mask.png")[..., 0].astype(np.float64)
        assert base.shape == pnt.shape, (base.shape, pnt.shape)
        lb, lp = tl.lin(base) @ LUM, tl.lin(pnt) @ LUM
        is_k = (msk > 0.5).astype(np.float64)
        L = np.log(np.clip(lp, 1e-4, None) / np.clip(lb, 1e-4, None)) * is_k
        cov2 = near(near(is_k, PAINT_BROAD), PAINT_BROAD)
        covs = near(near(is_k, PAINT_SMOOTH), PAINT_SMOOTH) if PAINT_SMOOTH else near(is_k, 1)
        fine_ = (near(near(L, PAINT_SMOOTH), PAINT_SMOOTH) if PAINT_SMOOTH else near(L, 1)) / np.maximum(covs, 1e-5)
        broad = near(near(L, PAINT_BROAD), PAINT_BROAD) / np.maximum(cov2, 1e-5)
        wr = (fine_ - broad) * tl.smoothstep(0.5, 0.9, covs) * tl.smoothstep(0.15, 0.35, cov2)
        hgt, wid = lb.shape
        c_, r_, u_, d_ = (np.array(cam_[k]) for k in ("centre", "right", "up", "toward"))
        pxm = cam_["px_per_mm"] * 1000
        x = wid / 2 - 0.5 + ((P[ts_] - c_) @ r_) * pxm
        y = hgt / 2 - 0.5 + ((P[ts_] - c_) @ u_) * pxm              # load_png's rows run from the bottom
        inside = (x > 0) & (x < wid - 1) & (y > 0) & (y < hgt - 1)
        w = np.clip(N[ts_].astype(np.float64) @ d_, 0, 1) ** 2 * inside
        num += w * tl.bilinear(wr, x, y, wrap=False)
        wsum += w
        paint_rep["views"][view] = dict(pixels=int(is_k.sum()),
                                        wrinkle_log_p5_50_95=[round(float(v), 3) for v in np.percentile(wr[is_k > 0], (5, 50, 95))])
    band = np.zeros(n, np.float64)
    band[ts_] = num / (wsum + 0.15)
    # faded out over the 20 mm under the gold band: the source's upper arm is smooth there, and at the rolled top hem the
    # cloth turns 180 degrees within a millimetre, so neighbouring texels read opposite views (429 height steps unfaded)
    band *= tl.smoothstep(GOLD_W, GOLD_W + 20.0, top_mm)
    painted = np.abs(band) > 0
    scale = PAINT_DEPTH / max(float(np.percentile(np.abs(band[painted]), 95)), 1e-6)
    H[ts_] += (scale * band[ts_]).astype(np.float32)
    tone[ts_] *= np.clip(np.exp(0.5 * np.minimum(band[ts_], 0)), 0.80, 1.0).astype(np.float32)    # creases a little darker
    paint_rep.update(depth_p95_mm=PAINT_DEPTH, mm_per_log=round(scale, 3), painted_texels=int(painted.sum()),
                     unpainted_satin=int(len(ts_) - painted[ts_].sum()),
                     height_p5_50_95_mm=[round(float(v), 3) for v in np.percentile(scale * band[painted], (5, 50, 95))])
    log("painted wrinkles", json.dumps(paint_rep))

# ---------------------------------------------------------------------------------------------------- shade, encode
shade = AO_FLOOR + (1 - AO_FLOOR) * ao
flat = np.zeros(n, bool)
is_metal = mat == "goldmetal"                    # their grime is already in (aged_metal)
tone *= np.where(flat, 0.8 + 0.2 * ao, np.where(is_metal, 1.0, shade))
rough += 0.10 * (1 - ao)
tl.check_finite(tone=tone, rough=rough, H=H, cast=cast)
clipped = {k: round(float((tone[mat == k] > 1).mean()), 4) for k in sorted(set(mat.tolist()))}
tone, rough = np.clip(tone, 0.02, 1).astype(np.float32), np.clip(rough, 0.15, 0.97).astype(np.float32)
nrm = tl.height_to_normal(SIZE, idx, H, P, (1.0 / tpm).astype(np.float32))
tilt = tl.tilt_degrees(nrm)
step_i = tl.height_steps(SIZE, idx, H, P)
steps = len(step_i)
if steps:                                                        # where they are: mm along the forearm from the elbow
    log("height steps along the arm (mm from the elbow, p5 50 95)", [round(float(v)) for v in np.percentile(_s[step_i], (5, 50, 95))],
        "z", [round(float(v), 3) for v in np.percentile(P[step_i, 2], (5, 50, 95))], "y", [round(float(v), 3) for v in np.percentile(P[step_i, 1], (5, 50, 95))])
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
    tl.write_png(CACHE / f"preview_{k}.png", arr)
tl.write_png(CACHE / "preview_pm.png", maps["PM"])

mj = json.loads((PROJECT / "art/material.json").read_text(encoding="utf-8"))
mj["colors"] = colours
MATJSON.write_text(json.dumps(mj, indent=2) + "\n", encoding="utf-8", newline="\n")


def stats(sel):
    return dict(texels=int(sel.sum()), tone=[round(float(x), 3) for x in np.percentile(tone[sel], (5, 50, 95))],
                rough=[round(float(x), 3) for x in np.percentile(rough[sel], (5, 50, 95))],
                tilt_deg=round(float(tilt[sel].mean()), 2), tilt_p99=round(float(np.percentile(tilt[sel], 99)), 1))


rep = dict(item=ITEM, size=SIZE, texels=n, fill=round(n / SIZE ** 2, 3), clear_block=list(clear), cast=CAST,
           swatches={k: dict(file=f"reference/game/harlequin/refpack/out/swatch-{k}.png", tile_mm=v) for k, v in TILE_MM.items()},
           pattern=pattern_rep, badge=badge_rep, pendant=pend_rep, paint=paint_rep, colours=colours, solved=solved, tone_over_1_share=clipped, height_steps=steps,
           materials={k: stats(mat == k) for k in sorted(set(mat.tolist()))}, seconds=round(time.time() - T0))
REPORT.write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8", newline="\n")
log(json.dumps({k: rep[k] for k in ("colours", "tone_over_1_share", "height_steps", "seconds")}))
log(json.dumps(rep["materials"]))
