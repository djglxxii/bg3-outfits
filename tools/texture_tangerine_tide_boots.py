"""Tangerine Tide Outfit, stage 6: BM, NM, PM and MSK for the boots (projects/tangerine-tide-boots): the Harlequin boot
re-run at mid-calf on a block heel (tools/create_tangerine_tide_boots.py), on its stage-5 atlas
(tools/uv_tangerine_tide.py --item=boots). TT_Leg_Skin takes the wearer's own skin (skin_suffix) and no texels here.

  tools\\bin\\blender.cmd --background reference\\game\\workbench\\tangerine-tide-boots-hq.blend --python-exit-code 1
      --python tools\\texture_tangerine_tide_boots.py -- [--rebake] [--out=<dir>] [--off=<layer,...>]

Method as tools/texture_tangerine_tide_clothes.py: the image-model suede swatch (refpack/out/swatch-suede.png, from the
source's boot close-up) read in world space from three sides; the zip, the welt's stitching and the strap's edge
stitching drawn from the mesh. Painted wear is a later pass. Dyes: the suede upper, collar, strap and keepers
Leather_Primary (brown); the welt, sole and heel Leather_Secondary (dark brown); the buckle and zip Metal_Primary.
The user, 2026-12-14: the texture of the boots "brown suede"; the zip painted down the inner side to the welt (the
fresh-eyes review). Every number without a source is [mine].
"""
import json
import sys
import time
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import texlib as tl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in ARGS if a.startswith("--"))
OFF = set(filter(None, OPT.get("off", "").split(",")))
WEAR_PREP = "wear-prep" in OPT
WEAR_DIR = OPT.get("wear")
# suede, as Hello Owlie's nylon boot shell (tools/texture_hello_owlie.py WGROUPS) [mine]: relief (smooth mm, broad mm, depth
# p95 mm, crease (k, floor), edge fade mm); tone (amp, roughness ramp, clip, broad mm, fade mm)
W_RELIEF = (3.0, 50.0, float(OPT.get("wear-depth", 0.9)), (0.6, 0.88), (3.0, 8.0))
W_TONE = (0.5, 0.08, (0.92, 1.05), 30.0, (0.5, 2.0))
W_VIEWS = ("boot_front", "boot_back", "boot_outer", "boot_inner")
PROJECT = ROOT / "projects/tangerine-tide-boots"
OUT = Path(OPT["out"]).resolve() if "out" in OPT else None
TEX, MATJSON = (OUT, OUT / "material.json") if OUT else (PROJECT / "art/textures", PROJECT / "art/material.json")
REPORT = (OUT or PROJECT / "review") / "stage6-texture-boots.json"
CACHE = ROOT / "reference/game/workbench/build-tangerine-tide-tex-boots"
SWATCH = ROOT / "reference/game/tangerine-tide/refpack/out"
UVREP = json.loads((PROJECT / "review/stage5-uv-boots.json").read_text(encoding="utf-8"))
for d_ in (TEX, CACHE, REPORT.parent):
    d_.mkdir(parents=True, exist_ok=True)
SIZE = 4096
PIECES = ["TT_BootUpper", "TT_BootSole", "TT_BootStrap", "TT_BootBuckle", "TT_BootZip"]
UPPER, SOLE, STRAP, BUCKLE, ZIP = range(5)
GROUP = {UPPER: "main", SOLE: "metal", STRAP: "main", BUCKLE: "metal", ZIP: "main"}       # uv_tangerine_tide.py's PIECE
LUM = np.array([0.2126, 0.7152, 0.0722])
FLAT_PX, FADE_PX, RELIEF_PX = 96, 96, 10
T0 = time.time()
COLOUR = {"Leather_Primary": (122, 80, 46),           # brown suede [source palette, read by eye]
          "Leather_Secondary": (52, 34, 22),          # the sole and heel, darker
          "Metal_Primary": (176, 170, 160)}           # old steel buckle and zip
SUEDE = ("suede", 200.0, 0.86, 0.95, 0.030)           # swatch, tile mm [prompt], tone, roughness, relief mm per sd
SOLE_LOOK = ("suede", 200.0, 0.80, 0.70, 0.012)       # the sole: the suede's tone variation only, smoother
CAST = 0.10
ZIP_LOW, ZIP_HALF = 0.104, 3.0                        # m: the painted zip runs down to the welt's top; its half width mm


def log(*a):
    print("OUT", *a, flush=True)


def swatch(name):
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


def bake():
    objs = [bpy.data.objects[n_] for n_ in PIECES]
    ms = [tl.mesh_arrays(o, {"region": "TT_Region"}) for o in objs]
    tex = tl.bake_texels(ms, SIZE)
    idx, piece, face = tex["idx"], tex["piece"], tex["face"]
    region = np.zeros(len(idx), np.int16)
    for p, m in enumerate(ms):
        s = piece == p
        region[s] = m["region"][face[s]]
    k = ms[SOLE]
    welt = np.array([k["co"][k["lv"][k["ls"][f]:k["ls"][f] + k["lt"][f]]].mean(0) for f in np.flatnonzero(k["region"] == 103)])
    ao = tl.bake_ao(ms, 2048, 0.02, 64, "TT_BootsTexBake")
    np.savez(CACHE / f"bake-{SIZE}.npz", idx=idx.astype(np.int32), piece=piece.astype(np.uint8), P=tex["P"].astype(np.float32),
             N=tex["N"].astype(np.float32), region=region, ao=ao.astype(np.float16), welt=welt.astype(np.float32))
    log(f"baked {len(idx)} texels, {time.time() - T0:.0f} s")


def load_bake():
    c = CACHE / f"bake-{SIZE}.npz"
    if "rebake" in OPT or not c.is_file() or c.stat().st_mtime < Path(bpy.data.filepath).stat().st_mtime:
        bake()
    z = np.load(c)
    return {k: z[k] for k in z.files}


def dist_to(points, P, reach):
    out = np.full(len(P), reach, np.float32)
    from mathutils.kdtree import KDTree
    kd = KDTree(len(points))
    for i, q in enumerate(points):
        kd.insert(q.tolist(), i)
    kd.balance()
    for i in range(len(P)):
        out[i] = min(kd.find(P[i].tolist())[2] * 1000, reach)
    return out


def compose(d):
    idx = d["idx"].astype(np.int64)
    n = len(idx)
    P = d["P"].astype(np.float64)
    N = d["N"].astype(np.float32)
    Pm = (P * 1000).astype(np.float32)
    piece, region = d["piece"], d["region"]
    tpm = np.array([UVREP["groups"][GROUP[int(p)]]["texels_per_m"] / 1000 for p in range(5)], np.float32)[piece]
    ao = tl.sample_ao(d["ao"].astype(np.float32), idx, SIZE)
    if "ao" in OFF:
        ao = np.ones(n, np.float32)
    H = np.zeros(n, np.float32)
    tone = np.ones(n, np.float32)
    rough = np.full(n, 0.9, np.float32)
    metal = np.zeros(n, np.float32)
    cast = np.ones((n, 3), np.float32)
    thread, hole = np.zeros(n, np.float32), np.zeros(n, np.float32)
    dye = np.full(n, "Leather_Primary", object)
    rep = {"off": sorted(OFF)}

    def material(sel, look):
        name, tile, t, r, relief = look
        img, _ = swatch(name)
        s = triplanar(img, Pm[sel], N[sel], tile)
        lum = s[:, :3] @ LUM.astype(np.float32)
        tone[sel] = t * lum
        c_ = s[:, :3] / np.maximum(lum[:, None], 1e-4)
        cast[sel] = np.clip(c_ / (c_.mean(0) + 1e-6), 1 - CAST, 1 + CAST)
        rough[sel] = r
        if "relief" not in OFF:
            H[sel] += relief * s[:, 3]

    def stitch_row(sel, dmm, smm, offset, pitch=3.0, width=0.5):
        t_, h_ = tl.stitch(dmm, smm, offset, pitch, width)
        thread[sel], hole[sel] = np.maximum(thread[sel], t_), np.maximum(hole[sel], h_)

    suede = np.flatnonzero(np.isin(piece, (UPPER, STRAP)) | ((piece == ZIP) & False))
    material(suede, SUEDE)
    so = np.flatnonzero(piece == SOLE)
    material(so, SOLE_LOOK)
    dye[so] = "Leather_Secondary"
    tread = so[np.isin(region[so], (95, 97))]
    rough[tread] = 0.85
    # the suede's nap: a little paler and rougher where it rubs (the toe, the collar, the strap's edges) [mine]
    up = np.flatnonzero(piece == UPPER)
    col = up[region[up] == 91]
    tone[col] *= 0.92                                   # the collar's turned edge: the suede's back side, darker
    # the welt's stitching: a row 3 mm above the welt on the upper, round the boot
    if "stitch" not in OFF:
        dw = dist_to(d["welt"], P[up], 30.0)
        k_ = np.flatnonzero(dw < 12)
        arc = np.arctan2(Pm[up, 1], Pm[up, 0] - np.sign(Pm[up, 0]) * 95.0) * 60.0
        stitch_row(up[k_], dw[k_], arc[k_], 4.0)
        rep["welt_stitch_texels"] = int(len(k_))
    # the zip, painted down the inner side to the welt: per boot and height, the upper's innermost line
    if "zip" not in OFF:
        zt = np.zeros(n, np.float32)
        for side in (1, -1):
            s_ = up[(np.sign(Pm[up, 0]) == side) & (region[up] == 90) & (P[up, 2] > ZIP_LOW) & (P[up, 2] < 0.30)]
            if not len(s_):
                continue
            zb = np.round(P[s_, 2] / 0.004).astype(int)
            bins = np.unique(zb)
            cys = np.array([np.median(Pm[s_[zb == b], 1]) for b in bins])
            cxs = np.array([np.median(Pm[s_[zb == b], 0]) for b in bins])
            fy = np.polyfit(bins * 4.0, cys, 3)                            # the zip's line, smooth in height (a median a
            fx = np.polyfit(bins * 4.0, cxs, 3)                            # 4 mm band stepped, review/tex1)
            q = s_
            cy, cx = np.polyval(fy, Pm[q, 2]), np.polyval(fx, Pm[q, 2])
            inner = q[(Pm[q, 0] - cx) * side < 0]                          # the side toward the other leg
            if len(inner):
                w = np.abs(Pm[inner, 1] - np.polyval(fy, Pm[inner, 2]))
                z_ = 1 - tl.smoothstep(ZIP_HALF - 0.4, ZIP_HALF + 0.4, w)
                zt[inner] = np.maximum(zt[inner], z_)
        zk = np.flatnonzero(zt > 0.01)
        teeth = 0.5 + 0.5 * np.cos(2 * np.pi * Pm[zk, 2] / 2.2)
        H[zk] += (0.12 * zt[zk] * teeth).astype(np.float32)
        tone[zk] = tone[zk] * (1 - zt[zk]) + zt[zk] * (0.55 + 0.15 * teeth)
        metal[zk] = np.maximum(metal[zk], zt[zk] * teeth)
        rough[zk] = rough[zk] * (1 - zt[zk]) + zt[zk] * 0.45
        dye[zk[zt[zk] > 0.5]] = "Metal_Primary"
        rep["zip_texels"] = int((zt > 0.5).sum())
    for p in (BUCKLE, ZIP):
        k_ = np.flatnonzero(piece == p)
        tone[k_] = 0.72 * (1 + 0.05 * tl.fbm(Pm[k_], 3.0, 2, 81))
        rough[k_] = 0.38
        metal[k_] = 1.0
        dye[k_] = "Metal_Primary"

    # ---- painted wear on the suede upper: her left boot painted, the right boot reads it mirrored
    stitch_mark = (thread > 0.3) | (hole > 0.3)
    ts_ = up[region[up] == 90]
    Pw, Nw = P.copy(), N.astype(np.float64).copy()
    fl_ = Pw[:, 0] < 0
    Pw[fl_, 0] *= -1
    Nw[fl_, 0] *= -1
    edge_mm = np.full(n, 99.0, np.float32)
    top_ = float(P[up, 2].max())
    edge_mm[up] = np.minimum(dw if "stitch" not in OFF else 99.0, (top_ - P[up, 2]) * 1000) if "stitch" not in OFF else (top_ - P[up, 2]) * 1000
    zipm_ = np.zeros(n, bool)
    if "zip" not in OFF:
        zipm_[zk] = zt[zk] > 0.05
    if WEAR_DIR:
        sys.path.insert(0, str(ROOT / "tools"))
        import hello_owlie_wear as hw
        wdir = Path(WEAR_DIR) if Path(WEAR_DIR).is_absolute() else ROOT / WEAR_DIR
        wr_ = {}
        sm, broad_mm, depth, (k_c, lo_c), fade = W_RELIEF
        if any((wdir / f"painted_{v}.png").exists() for v in W_VIEWS):
            band, wsum, r_ = hw.read(Pw, Nw, ts_, wdir, (1, 0, 0), W_VIEWS, "lit", sm, broad_mm, None, grazing=(0.08, 0.25),
                                     outlier=(1.0, 1.6), margin_mm=3.0)
            band = band * tl.smoothstep(*fade, edge_mm[ts_]) * ~zipm_[ts_]
            painted = np.abs(band) > 1e-6
            if painted.any():
                scale = depth / max(float(np.percentile(np.abs(band[painted]), 95)), 1e-6)
                H[ts_] += (scale * band).astype(np.float32)
                crease_ = np.clip(np.exp(k_c * np.minimum(band, 0)), lo_c, 1.0).astype(np.float32)
                tone[ts_] *= crease_
                r_.update(mm_per_log=round(scale, 3), height_p5_50_95_mm=[round(float(v_), 3) for v_ in np.percentile(scale * band[painted], (5, 50, 95))])
            wr_["relief"] = r_
        amp, ramp, clip_, tbroad, tfade = W_TONE
        if any((wdir / f"painted_flat_{v}.png").exists() for v in W_VIEWS):
            band, wsum, r_ = hw.read(Pw, Nw, ts_, wdir, (1, 0, 0), W_VIEWS, "flat", 0.5, tbroad, None, segments=True, margin_mm=3.0)
            band = band * tl.smoothstep(*tfade, edge_mm[ts_]) * ~stitch_mark[ts_] * ~zipm_[ts_]
            f_ = np.clip(np.exp(amp * band), *clip_).astype(np.float32)
            tone[ts_] *= f_
            rough[ts_] -= (ramp * np.log(f_) / max(amp, 1e-6)).astype(np.float32)
            r_.update(tone_factor_p1_5_50_95_99=[round(float(v_), 3) for v_ in np.percentile(f_, (1, 5, 50, 95, 99))])
            wr_["tone"] = r_
        rep["wear"] = wr_
        log("wear", json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "views"} for k, v in wr_.items()}))

    H += 0.07 * thread - 0.05 * hole
    tone *= 1 - 0.05 * thread - 0.16 * hole
    tone = np.clip(tone * (0.45 + 0.55 * ao), 0.02, 1).astype(np.float32)
    rough = np.clip(rough, 0.08, 1).astype(np.float32)
    tl.check_finite(height=H, tone=tone, roughness=rough)
    nrm = tl.height_to_normal(SIZE, idx, H, P, 1 / (tpm * 1000))
    tilt = tl.tilt_degrees(nrm)
    rep["nm_tilt_deg"] = {PIECES[p]: round(float(tilt[piece == p].mean()), 2) for p in range(5) if (piece == p).any()}
    colours = {}
    for ch, rgb in COLOUR.items():
        sel_ = (dye == ch) & (ao > 0.7)
        mean = float(tone[sel_].mean()) if sel_.any() else 0.7
        colours[ch] = [round(float(v), 4) for v in np.clip(tl.lin(np.array(rgb) / 255) / (mean * tl.cone_weight(tl.CONES[ch])), 0, 1)]
    rep["colours_linear"] = colours
    atlas = tl.Atlas(SIZE, idx, 24)
    block = 160
    clear = atlas.clear_block(block) or tl.free_block(SIZE, idx, block, 24)
    maps = tl.encode_maps(atlas, tone, nrm, rough, metal, dye, clear, "Leather_Primary", block, cast=cast)
    preview = tl.preview_maps(atlas, tone, nrm, dye, colours, cast=cast, as_built=True)
    if WEAR_PREP:
        tone_fl = np.full(n, 0.90, np.float32)
        tone_fl[up[region[up] == 91]] = 0.80                  # the collar's turned edge
        tone_fl[stitch_mark] *= 0.82
        tone_fl[zipm_] = 0.60
        tone_fl[piece == SOLE] = 0.85
        prev_fl = tl.preview_maps(atlas, tone_fl, nrm, dye, colours, cast=np.ones((n, 3), np.float32), as_built=True)
        tl.write_png(CACHE / "preview_flat.png", prev_fl["albedo"])
        gim = np.zeros((n, 4), np.float32)
        gim[:, 3] = 1
        gim[ts_, :3] = (1, 0, 0)
        gim[np.isin(piece, (STRAP, BUCKLE, ZIP)), :3] = (0, 0, 1)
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
    m = json.loads(MATJSON.read_text(encoding="utf-8")) if MATJSON.is_file() else {}
    m.update({"shader": m.get("shader", "CHAR_BASE_AlphaTest"), "normal_encoding": "bg3-ag", "colors": colours})
    MATJSON.write_text(json.dumps(m, indent=2) + "\n", encoding="utf-8")
    REPORT.write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8")
    log("report", json.dumps(rep))
    log(f"done {time.time() - T0:.0f} s")


main()
