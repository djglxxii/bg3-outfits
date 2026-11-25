"""Y2K, stage 6: BM, NM, PM and MSK for the cropped tee, on the stage-5 UVs (tools/uv_y2k_tee.py).
Plan: projects/y2k/review/stage1-plan.md section 23.

Run headless on the workbench; it never saves the .blend:
  tools\\bin\\blender.cmd --background reference\\game\\workbench\\y2k.blend --python-exit-code 1
      --python tools\\texture_y2k_tee.py -- [--size=4096] [--rebake] [--bake-only] [--off=<layer,...>] [--out=<dir>]
      [--knit=<wale mm>] [--knit-tilt=<deg>] [--folds=<x>] [--fold-min=<mm>] [--rough=<x>]

Method: the skill's texlib (references/texturing.md).
1. Bake, cached in reference/game/workbench/build-y2k-tee-tex/bake-<size>.npz (redone when the workbench is newer, or with
   --rebake): per texel the position, normal, UV group and region, AO, and distance and arc length to the sewn lines.
2. The folds' relief comes from the sheet's own shading, recovered by tools/relief_y2k_tee.py (relief.npz in the same folder,
   one height map a view) and projected onto the texels the view faces.
3. Compose height (mm), tone, roughness and dye; height becomes a tangent-space normal. --off= drops layers (folds, crinkle,
   knit, rib, seams, hem, stitch, vee, tone) to find what draws a line.
4. Write projects/y2k-tee/art/textures/{BM,NM,PM,MSK}.png, art/material.json and
   projects/y2k/review/stage6-tee-texture-report.json; previews go to the cache folder. --out=<dir> writes everything there
   instead (candidates).

The whole tee has its own texels, left and right apart. One dye channel, Cloth_Secondary: the sneakers' soles and laces use it
too, so one dye colours both items' whites alike. Every size, tone and amplitude is mine unless marked; they were set by eye to
the sheet (projects/y2k-jeans/art/source/reference/y2k-turnaround.png).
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
OFF = set(filter(None, OPTS.get("off", "").split(",")))
PROJECT = ROOT / "projects/y2k-tee"
REVIEW = ROOT / "projects/y2k/review"
REPORT = REVIEW / "stage6-tee-texture-report.json"
CACHE = ROOT / "reference/game/workbench/build-y2k-tee-tex"
WORKBENCH = Path(bpy.data.filepath)
OUT = Path(OPTS["out"]).resolve() if "out" in OPTS else None
SIZE = int(OPTS.get("size", 4096))
AO_SIZE, AO_DISTANCE, AO_SAMPLES = 2048, 0.03, 128
NAME = "Y2K_Tee"
R = dict(front=60, back=61, sleeve=62, band=63, band_in=64, sleeve_in=65, bead=66)          # create_y2k_tee.py
GROUPS = ["front", "back", "sleeve", "band", "bead"]                                         # uv_y2k_tee.py
MM = 0.001


def log(*a):
    print("OUT", *a, flush=True)


# ----------------------------------------------------------------------------------------------- bake

def smooth_chain(pts, closed, step=0.0005, sigma=0.003):
    """A polyline resampled every `step` m and Gaussian-smoothed along its length, an open line's ends held."""
    if closed:
        pts = np.concatenate([pts, pts[:1]]) if np.linalg.norm(pts[0] - pts[-1]) > 1e-9 else pts
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    cum = np.concatenate([[0], np.cumsum(seg)])
    n = max(3, int(cum[-1] / step) + 1)
    s = np.linspace(0, cum[-1], n)
    q = np.stack([np.interp(s, cum, pts[:, k]) for k in range(3)], 1)
    k = min(int(3 * sigma / step), n - 2)
    x = np.arange(-k, k + 1) * step
    w = np.exp(-x * x / (2 * sigma * sigma))
    w /= w.sum()
    if closed:
        qq = np.concatenate([q[-k - 1:-1], q, q[1:k + 1]])
    else:
        qq = np.concatenate([2 * q[0] - q[k:0:-1], q, 2 * q[-1] - q[-2:-k - 2:-1]])
    return np.stack([np.convolve(qq[:, j], w, mode="valid") for j in range(3)], 1)


def samples_of(lines, step=0.00025):
    """tl.sample_chains on explicit polylines, labelled by line."""
    out = []
    for k, pts in enumerate(lines):
        out.append(tl.sample_chains([np.arange(len(pts))], pts, k, step))
    return tl.merge_samples(*out)


def near(P, S, reach):
    """Points within about `reach` m of the samples S (voxel hash): a superset."""
    def key(c):
        return (c[:, 0] + 4096) * (1 << 26) + (c[:, 1] + 4096) * (1 << 13) + c[:, 2] + 4096
    cells = np.unique(np.floor(S / reach).astype(np.int64), axis=0)
    grow = np.unique(np.concatenate([key(cells + np.array([a, b, c])) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1)]))
    return np.isin(key(np.floor(P / reach).astype(np.int64)), grow)


def bake():
    t0 = time.time()
    o = bpy.data.objects[NAME]
    m = tl.mesh_arrays(o, {"group": "Y2K_UVGroup", "region": "Y2K_Region"}, split=(0, 0))
    tex = tl.bake_texels([m], SIZE)
    idx, face, P, N = tex["idx"], tex["face"], tex["P"], tex["N"]
    region, group = m["region"][face].astype(np.uint8), m["group"][face].astype(np.uint8)
    log(f"{len(idx)} texels covered ({100 * len(idx) / SIZE ** 2:.1f}%), {time.time() - t0:.0f} s")

    # the lines: edges by the regions (and UV break) of their two faces
    n_e = len(m["ev"])
    poly_of = np.repeat(np.arange(len(m["ls"])), m["lt"])
    order = np.argsort(m["le"], kind="stable")
    cnt = np.bincount(m["le"], minlength=n_e)
    start = np.concatenate([[0], np.cumsum(cnt)[:-1]])
    f1 = np.where(cnt >= 1, poly_of[order[np.minimum(start, len(order) - 1)]], -1)
    f2 = np.where(cnt == 2, poly_of[order[np.minimum(start + 1, len(order) - 1)]], -1)
    reg = m["region"]
    corner = {(int(poly_of[l_]), int(m["lv"][l_])): l_ for l_ in range(len(m["lv"]))}
    pick = {k: [] for k in ("hem", "neck", "side", "shoulder", "armhole", "cuff", "cuff_raw", "underarm", "bandtop")}
    for e in range(n_e):
        a, b = int(m["ev"][e, 0]), int(m["ev"][e, 1])
        if cnt[e] == 1:
            if reg[f1[e]] == R["sleeve_in"]:
                pick["cuff_raw"].append((a, b))
            continue
        if cnt[e] != 2:
            continue
        s = {int(reg[f1[e]]), int(reg[f2[e]])}
        z = 0.5 * (m["co"][a, 2] + m["co"][b, 2])
        if s == {R["bead"], R["front"]} or s == {R["bead"], R["back"]}:
            pick["hem"].append((a, b))
        elif s == {R["band"], R["front"]} or s == {R["band"], R["back"]}:
            pick["neck"].append((a, b))
        elif s == {R["front"], R["back"]}:
            pick["side" if z < 1.43 else "shoulder"].append((a, b))
        elif s == {R["sleeve"], R["front"]} or s == {R["sleeve"], R["back"]}:
            pick["armhole"].append((a, b))
        elif s == {R["sleeve"], R["sleeve_in"]}:
            pick["cuff"].append((a, b))
        elif s == {R["band"], R["band_in"]}:
            pick["bandtop"].append((a, b))
        elif s == {R["sleeve"]} and any(np.abs(m["uv"][corner[(int(f1[e]), v)]] - m["uv"][corner[(int(f2[e]), v)]]).max() > 1e-6 for v in (a, b)):
            pick["underarm"].append((a, b))
    outer = np.isin(reg[m["tp"]], (R["front"], R["back"], R["sleeve"], R["band"]))
    shell = BVHTree.FromPolygons([tuple(v) for v in m["co"]], m["lv"][m["tl"][outer]].tolist())
    lines, meta = {}, {}
    for k, edges in pick.items():
        out = []
        for c in tl.chains(edges, split_junctions=True):
            pts = m["co"][c]
            if len(pts) < 2:
                continue
            closed = len(c) > 3 and c[0] == c[-1]
            if k != "cuff_raw":
                pts = smooth_chain(pts, closed, sigma=0.004 if k in ("side", "shoulder", "armhole", "underarm") else 0.002)
                if k not in ("bandtop", "cuff"):
                    pts = np.array([shell.find_nearest(Vector(q))[0] for q in pts])
            out.append(pts)
        lines[k] = out
        meta[k] = [dict(mm=round(float(np.linalg.norm(np.diff(q, axis=0), axis=1).sum() * 1000), 1), mid=[round(float(x) * 1000) for x in q[len(q) // 2]])
                   for q in out]
    log("lines", json.dumps(meta))
    want = {                         # line: (the regions that read it, how far, m)
        "hem": (("front", "back", "bead"), 0.030), "neck": (("front", "back", "band", "band_in"), 0.030), "side": (("front", "back", "bead"), 0.016),
        "shoulder": (("front", "back"), 0.016), "armhole": (("front", "back", "sleeve"), 0.020), "cuff": (("sleeve", "sleeve_in"), 0.030),
        "cuff_raw": (("sleeve_in", "sleeve"), 0.020), "underarm": (("sleeve",), 0.016), "bandtop": (("band", "band_in"), 0.030)}
    arrays = {}
    for k, (regs, reach) in want.items():
        S = samples_of(lines[k])
        sel = np.flatnonzero(np.isin(region, [R[r] for r in regs]))
        sel = sel[near(P[sel], S[0], reach)]
        d, s, lab = tl.kd_query(S, P[sel])
        ok = d < reach
        arrays[k + "_i"] = sel[ok].astype(np.int32)
        arrays[k + "_d"] = (d[ok] * 1000).astype(np.float32)
        arrays[k + "_s"] = (s[ok] * 1000).astype(np.float32)
        arrays[k + "_c"] = lab[ok].astype(np.int8)
        log(f"  {k}: {int(ok.sum())} texels, {time.time() - t0:.0f} s")
    # how far up each panel texel is from the underarm seam line in y, for its allowance's side
    ao = tl.bake_ao([m], AO_SIZE, AO_DISTANCE, AO_SAMPLES, "Y2K_TeeTexBake")
    log(f"  ao {time.time() - t0:.0f} s")
    CACHE.mkdir(parents=True, exist_ok=True)
    np.savez(CACHE / f"bake-{SIZE}.npz", idx=idx.astype(np.int32), P=P.astype(np.float32), N=N.astype(np.float16), region=region, group=group,
             ao=ao.astype(np.float16), meta=json.dumps(meta), **arrays)
    np.savez(CACHE / "lines.npz", **{f"{k}_{i}": q for k, v in lines.items() for i, q in enumerate(v)})
    log(f"cached {time.time() - t0:.0f} s")


def load_bake():
    c = CACHE / f"bake-{SIZE}.npz"
    if "rebake" in OPTS or not c.is_file() or c.stat().st_mtime < WORKBENCH.stat().st_mtime:
        bake()
    z = np.load(c)
    return {k: z[k] for k in z.files}


# ------------------------------------------------------------------------------------------- the look
# Tones are BM values. The game takes them as linear (docs/developer-handbook.md 2026-11-24), so a 10% step is a 10% step.
TARGET = (230, 229, 233)                 # the sheet's lit tee: mean sRGB of the tile's cloth [measured]; the default dye is solved from it
TONE = dict(cloth=0.93, inside=0.91, bead=0.97, thread=0.97)
ROUGH = dict(cloth=float(OPTS.get("rough", 0.92)), thread=0.74)
KNIT = dict(wale=float(OPTS.get("knit", 1.6)), row=0.8 * float(OPTS.get("knit", 1.6)), tilt=float(OPTS.get("knit-tilt", 5.0)), tone=0.006, rough=0.0)
FOLDS = dict(gain=float(OPTS.get("folds", 0.8)), least=float(OPTS.get("fold-min", 1.6)), sleeve=1.3, lift=0.03, sink=0.10, at=0.8)        # tone: lifted on crests, sunk in valleys, at `at` mm
CRINKLE = dict(fine=float(OPTS.get("crinkle", 0.0)), fine_along=16.0, fine_across=5.0, amp=0.16, along=26.0, across=8.0, drape=0.55, drape_along=120.0, drape_across=45.0)
RIB = dict(pitch=1.9, height=0.17, tone=0.035)                      # neckband, 1x1
SEAM = dict(groove_w=0.5, groove_d=0.17, groove_tone=0.07, ridge_h=0.13, ridge_at=3.0, ridge_w=2.0, pucker=0.07, pucker_mm=7.0, pucker_out=7.0)
ARMHOLE = dict(height=0.30, half=1.9, groove_d=0.06, groove_at=2.4, groove_w=0.5, tone=0.02, lift=0.03)      # the sheet's raised line, 3 mm wide
CUFF = dict(rows=(7.8, 10.4), pitch=2.5, width=0.5, height=0.16, rope=0.06, rope_mm=6.0)   # the hem's band is 10-11 mm on the sheet
BAND = dict(row=5.2, proud=0.22, seam_d=0.12, seam_tone=0.04)                       # the sheet's neckband: a line 5 mm under its top edge, the seam at 13
NECK_ROW = dict(at=2.0, pitch=2.5, width=0.45)                      # topstitching on the shell, just under the seam
VEE = dict(half=24.0, deep=27.0, rows=1.5)                          # the sheet's back: a V 48 mm wide and 26-28 mm deep under the neckband
HEM = dict(pitch=1.5, thread=0.12, slant=0.9, groove_d=0.18, chain=1.3)
THREAD = dict(height=0.07, hole=0.05, tone=-0.02, hole_tone=-0.14)


def blur_texels(v, idx, sigma):
    """A Gaussian over the map's covered texels (sigma in texels), normalised by what is covered."""
    k = np.fft.rfftfreq(SIZE)[None] ** 2 + np.fft.fftfreq(SIZE)[:, None] ** 2
    g = np.exp(-2 * (np.pi * sigma) ** 2 * k)
    out = []
    for values in (v, np.ones_like(v)):
        a = np.zeros(SIZE * SIZE, np.float32)
        a[idx] = values
        out.append(np.fft.irfft2(np.fft.rfft2(a.reshape(SIZE, SIZE)) * g, (SIZE, SIZE)).ravel()[idx])
    return (out[0] / np.maximum(out[1], 1e-3)).astype(np.float32)


def compose(d):
    t0 = time.time()
    rep = {"off": sorted(OFF), "size": SIZE}
    idx = d["idx"].astype(np.int64)
    n = len(idx)
    P = d["P"].astype(np.float64)
    Pm = (P * 1000).astype(np.float32)
    region, group = d["region"], d["group"]
    uvrep = json.loads((REVIEW / "stage5-tee-uv.json").read_text(encoding="utf-8"))["groups"]
    tpmm = np.array([uvrep[g]["texels_per_m"] / 1000 * SIZE / 4096 for g in GROUPS], np.float32)[group]
    umm, vmm = (idx % SIZE) / tpmm, (idx // SIZE) / tpmm
    ao = tl.sample_ao(d["ao"].astype(np.float32), idx, SIZE)
    H = np.zeros(n, np.float32)
    tone = np.full(n, TONE["cloth"], np.float32)
    rough = np.full(n, ROUGH["cloth"], np.float32)
    thread, hole = np.zeros(n, np.float32), np.zeros(n, np.float32)
    layers = {}

    def on(*names):
        return np.isin(region, [R[k] for k in names])

    def add(name, sel, h):
        if name in OFF:
            return False
        H[sel] += h
        layers.setdefault(name, []).append(np.asarray(h, np.float32))
        return True

    def field(k, fill=1e3):
        """A line's distance and arc over all texels (fill where it is farther than its reach)."""
        dist, arc = np.full(n, fill, np.float32), np.zeros(n, np.float32)
        dist[d[k + "_i"]], arc[d[k + "_i"]] = d[k + "_d"], d[k + "_s"]
        return dist, arc

    shell = on("front", "back", "sleeve")
    inside = on("band_in", "sleeve_in")
    tone[inside] = TONE["inside"]
    L = {k: field(k) for k in ("hem", "neck", "side", "shoulder", "armhole", "cuff", "cuff_raw", "underarm", "bandtop")}

    # ================================================================= the sheet's folds
    rel = np.load(CACHE / f"relief-{SIZE}.npz")
    fold, seen = rel["h"], rel["w"]
    if FOLDS["least"] > 0:                                          # the sheet's own picture noise: no fold is that narrow
        fold = blur_texels(fold.astype(np.float32), idx, FOLDS["least"] * float(tpmm[0]))
    quiet = tl.smoothstep(0.5, 8.0, L["hem"][0]) * tl.smoothstep(0.5, 4.0, L["neck"][0])      # stitched flat there
    quiet *= 0.45 + 0.55 * tl.smoothstep(0.5, 5.0, L["armhole"][0])
    quiet *= tl.smoothstep(0.0, 2.0, L["cuff"][0]) * (0.35 + 0.65 * tl.smoothstep(8.0, 13.0, L["cuff"][0]))
    quiet *= 0.6 + 0.4 * tl.smoothstep(0.5, 4.0, np.minimum(L["side"][0], L["shoulder"][0]))
    quiet *= np.where(on("back"), 0.25 + 0.75 * tl.smoothstep(3.0, 15.0, L["side"][0]), 1.0)      # the sheet's puckers behind the side seam read as dirt
    sel = np.flatnonzero(shell)
    f = (FOLDS["gain"] * np.where(on("sleeve")[sel], FOLDS["sleeve"], 1.0) * fold[sel] * quiet[sel]).astype(np.float32)   # the sheet's sleeve is narrower than hers
    if add("folds", sel, f):
        q = f / (FOLDS["at"] * max(FOLDS["gain"], 1e-6))
        if "tone" not in OFF:
            tone[sel] *= 1 + FOLDS["lift"] * np.clip(q, 0, 1) - FOLDS["sink"] * np.clip(-q, 0, 1.3)
    # where the sheet shows nothing (under the arms, the shoulders' tops): the same cloth, invented
    c = CRINKLE
    k = np.flatnonzero(shell & (seen < 0.98))
    g = (1 - seen[k]) * quiet[k]
    cr = tl.drape_wrinkles(Pm[k], c["amp"], c["along"], c["across"], 12.0, 60.0, 501) + tl.drape_wrinkles(Pm[k], c["drape"], c["drape_along"], c["drape_across"], 30.0, 150.0, 502)
    add("crinkle", k, (cr * g).astype(np.float32))
    fine = tl.drape_wrinkles(Pm[sel], c["fine"], c["fine_along"], c["fine_across"], 6.0, 30.0, 503)        # the sheet's cotton crinkles all over
    add("crinkle", sel, (fine * (0.35 + 0.65 * quiet[sel])).astype(np.float32))
    rep["folds"] = dict(shown_share=round(float((seen[sel] > 0.5).mean()), 3), height_mm_p1_p99=[round(float(np.percentile(f, q_)), 2) for q_ in (1, 99)])

    # ================================================================= the knit
    # a drawn jersey, every stitch alike: a cotton scan's uneven yarn (slubs of 1-3 mm) read as leather grain in game (plan section 34)
    wmm, rmm = KNIT["wale"], KNIT["row"]
    g_ = np.arange(int(round(40 * wmm / 0.1907))) * 0.1907                   # the amplitude that gives the tilt, at this map's texel
    gu, gv = np.meshgrid(g_, g_)
    grid = tl.v_stitches(gu.ravel() / wmm, gv.ravel() / rmm, wmm, rmm).reshape(gu.shape)
    mid, sd = float(grid.mean()), float(grid.std())
    amp = tl.tile_slope_amplitude((grid - mid) / sd, len(g_) * 0.1907, KNIT["tilt"]) if KNIT["tilt"] > 0 else 0.0
    kn = ((tl.v_stitches(umm / wmm, vmm / rmm, wmm, rmm) - mid) / sd).astype(np.float32)
    cloth = np.flatnonzero(~on("bead"))
    kn_amp = np.where(on("band", "band_in"), 0.45, 1.0)[cloth].astype(np.float32)
    if add("knit", cloth, amp * kn[cloth] * kn_amp):
        tone[cloth] *= 1 + KNIT["tone"] * np.clip(kn[cloth], -2.5, 2.5)
        rough[cloth] += KNIT["rough"] * np.clip(-kn[cloth], -2, 2) * 0.5
    tone *= 1 + 0.010 * tl.fbm(Pm, 40.0, 2, 511)
    rep["knit"] = dict(KNIT, texels_per_wale=round(wmm * float(tpmm[0]), 1), amp_mm_per_sd=round(float(amp), 4))
    del kn

    # ================================================================= neckband: rib, seam, rows
    nd, ns = L["neck"]
    bd, bs = L["bandtop"]
    B = np.flatnonzero(on("band", "band_in"))
    total = float(ns[on("band")].max())
    pitch = total / round(total / RIB["pitch"])
    rib = 0.5 + 0.5 * np.cos(2 * np.pi * ns[B] / pitch)
    flat = tl.smoothstep(0.2, 1.6, nd[B]) * (0.3 + 0.7 * tl.smoothstep(0.0, 1.5, bd[B]))
    if add("rib", B, (RIB["height"] * (rib - 0.5) * flat).astype(np.float32)):
        tone[B] *= 1 - RIB["tone"] * (1 - rib) * flat
    b = np.flatnonzero(on("band"))
    add("band", b, (BAND["proud"] * (tl.smoothstep(0.0, 1.4, nd[b]) - 1)).astype(np.float32))
    pn = np.flatnonzero(on("front", "back") & (nd < 30))
    add("band", pn, (-BAND["proud"] * (1 - tl.smoothstep(0.0, 1.2, nd[pn]))).astype(np.float32))
    if "seams" not in OFF:
        a = np.exp(-(nd / SEAM["groove_w"]) ** 2)
        H -= BAND["seam_d"] * a * (nd < 30)
        tone *= 1 - BAND["seam_tone"] * a * (nd < 30)
        al = np.flatnonzero(on("front", "back") & (nd < 12))         # the seam allowance under the shell
        H[al] += (0.14 * tl.smoothstep(0.4, 1.4, nd[al]) * (1 - tl.smoothstep(4.0, 5.2, nd[al]))).astype(np.float32)
    if "stitch" not in OFF:
        m_ = on("front", "back")
        t_, h_ = tl.stitch(nd, ns, NECK_ROW["at"], NECK_ROW["pitch"], NECK_ROW["width"])
        thread[m_], hole[m_] = np.maximum(thread[m_], t_[m_]), np.maximum(hole[m_], h_[m_])
        line = np.exp(-((bd - BAND["row"]) / 0.45) ** 2) * on("band")
        H -= (0.12 * line).astype(np.float32)
        tone *= 1 - 0.05 * line

    # ================================================================= seams: side, shoulder, underarm
    pk_noise = tl.fbm(Pm, 14.0, 2, 521)
    for name, back_ in (("side", on("back")), ("shoulder", on("back")), ("underarm", Pm[:, 1] < 0)):
        dist, arc = L[name]
        k = np.flatnonzero((dist < 16) & shell)
        dd, ss_ = dist[k], arc[k]
        end = tl.smoothstep(0.5, 3.0, L["hem"][0][k]) * tl.smoothstep(0.5, 3.0, nd[k])
        if name == "underarm":
            end = end * tl.smoothstep(0.5, 3.0, L["cuff"][0][k])
        groove = np.exp(-(dd / SEAM["groove_w"]) ** 2) * end
        ridge = np.exp(-((dd - SEAM["ridge_at"]) / SEAM["ridge_w"]) ** 2) * end * back_[k] * tl.smoothstep(0.0, 1.5, dd)
        puck = np.cos(2 * np.pi * (ss_ / SEAM["pucker_mm"] + 0.8 * pk_noise[k])) * np.exp(-(dd / SEAM["pucker_out"]) ** 2) * end
        if add("seams", k, (SEAM["ridge_h"] * ridge - SEAM["groove_d"] * groove + SEAM["pucker"] * puck).astype(np.float32)):
            tone[k] *= 1 - SEAM["groove_tone"] * groove + 0.012 * ridge
    # the armhole: a raised line with the sleeve's edge beside it
    dist, arc = L["armhole"]
    k = np.flatnonzero((dist < 20) & shell)
    dd = dist[k]
    sd = np.where(~on("sleeve")[k], -dd, dd)                        # + on the sleeve
    end = tl.smoothstep(-0.5, 2.0, np.minimum(L["side"][0][k], L["shoulder"][0][k]))
    ridge = np.exp(-(np.maximum(np.abs(sd) - 0.4, 0) / ARMHOLE["half"] * 1.5) ** 2) * (0.4 + 0.6 * end)
    groove = np.exp(-((sd - ARMHOLE["groove_at"]) / ARMHOLE["groove_w"]) ** 2)
    puck = np.cos(2 * np.pi * (arc[k] / 8.0 + 0.8 * pk_noise[k])) * np.exp(-((np.abs(sd) - 3) / 6.0) ** 2) * tl.smoothstep(0.0, 1.0, np.abs(sd))
    if add("seams", k, (ARMHOLE["height"] * ridge - ARMHOLE["groove_d"] * groove + 0.06 * puck).astype(np.float32)):
        tone[k] *= 1 - ARMHOLE["tone"] * groove + ARMHOLE["lift"] * ridge

    # ================================================================= sleeve hems
    cd, cs = L["cuff"]
    k = np.flatnonzero(on("sleeve") & (cd < 30))
    over = 1 - tl.smoothstep(10.6, 12.4, cd[k])                      # the turned-up double layer
    over_ = over * tl.smoothstep(0.0, 1.0, cd[k])
    rope = np.cos(2 * np.pi * (cs[k] + 0.9 * cd[k]) / CUFF["rope_mm"] + 2.0 * pk_noise[k]) * np.exp(-((cd[k] - 5.0) / 4.0) ** 2) * tl.smoothstep(0.0, 1.5, cd[k])
    pk = np.cos(2 * np.pi * cs[k] / 7.5 + 4.0 * pk_noise[k]) * np.exp(-((cd[k] - 13.5) / 3.5) ** 2)
    add("cuff", k, (CUFF["height"] * over_ + CUFF["rope"] * rope + 0.05 * pk).astype(np.float32))
    if "stitch" not in OFF:
        for r_ in CUFF["rows"]:
            t_, h_ = tl.stitch(cd[k], cs[k], r_, CUFF["pitch"], CUFF["width"])
            dip = np.exp(-((cd[k] - r_) / 0.8) ** 2)
            H[k] -= (0.07 * dip).astype(np.float32)
            tone[k] *= 1 - 0.03 * dip
            thread[k], hole[k] = np.maximum(thread[k], t_), np.maximum(hole[k], h_)

    # ================================================================= the rolled, overlocked hem
    hd, hs = L["hem"]
    k = np.flatnonzero(on("bead"))
    ph = hs[k] / HEM["pitch"] + HEM["slant"] * hd[k] / 3.0
    wrap = np.abs(np.cos(np.pi * ph)) ** 0.7
    fade = tl.smoothstep(0.0, 0.6, hd[k])
    if add("hem", k, (HEM["thread"] * (wrap - 0.6) * fade).astype(np.float32)):
        tone[k] = TONE["bead"] * (1 - 0.10 * (1 - wrap))
        rough[k] = ROUGH["thread"]
    k = np.flatnonzero(on("front", "back", "bead") & (hd < 30))
    groove = np.exp(-(hd[k] / 0.7) ** 2)
    loop = np.exp(-((hd[k] - HEM["chain"]) / 0.5) ** 2) * (0.5 + 0.5 * np.cos(2 * np.pi * hs[k] / HEM["pitch"])) * ~on("bead")[k]      # the needle thread's loops
    if add("hem", k, (-HEM["groove_d"] * groove + 0.06 * loop).astype(np.float32)):
        tone[k] *= 1 - 0.06 * groove

    # ================================================================= the V under the back of the neckband
    if "vee" not in OFF:
        neck_line = np.load(CACHE / "lines.npz")["neck_0"] * 1000
        z0 = float(neck_line[(np.abs(neck_line[:, 0]) < 2) & (neck_line[:, 1] < 0)][:, 2].mean())
        k = np.flatnonzero(on("back") & (np.abs(Pm[:, 0]) < 40) & (Pm[:, 2] > z0 - 45))
        x, z = np.abs(Pm[k, 0]), Pm[k, 2]
        apex, top_ = np.array([0.0, z0 - VEE["deep"]]), np.array([VEE["half"], z0 + 2.0])
        u = (top_ - apex) / np.linalg.norm(top_ - apex)
        along = (x - apex[0]) * u[0] + (z - apex[1]) * u[1]
        out_ = (x - apex[0]) * u[1] - (z - apex[1]) * u[0]            # + outside the V
        ln = float(np.linalg.norm(top_ - apex))
        use = tl.smoothstep(ln + 3, ln, along) * tl.smoothstep(0.2, 1.2, nd[k])
        dist_ = np.where(along < 0, np.hypot(out_, along), np.abs(out_))
        line = np.exp(-(dist_ / 0.9) ** 2) * use
        H[k] += (-0.20 * line + 0.10 * tl.smoothstep(0.0, 1.5, -out_) * use).astype(np.float32)
        tone[k] *= 1 - 0.10 * line
        for off_ in (-VEE["rows"], VEE["rows"]):
            t_, h_ = tl.stitch(np.abs(out_ - off_) + np.where(along < 0.5, 9.0, 0.0), along, 0.0, 2.4, 0.5)
            t_, h_ = t_ * use, h_ * use
            thread[k], hole[k] = np.maximum(thread[k], t_), np.maximum(hole[k], h_)
        rep["vee"] = dict(top_z_mm=round(z0, 1), apex_z_mm=round(z0 - VEE["deep"], 1))

    # ================================================================= threads, AO, maps
    st = tl.height_steps(SIZE, idx, H, P)
    names = {v: k_ for k_, v in R.items()}
    rep["height_steps_without_stitching"] = {names[int(r_)]: int((region[st] == r_).sum()) for r_ in np.unique(region[st])}
    if len(st):
        cells, count = np.unique(np.round(Pm[st] / 20).astype(int) * 20, axis=0, return_counts=True)
        log("steps near (mm)", [(cells[i].tolist(), int(count[i])) for i in np.argsort(-count)[:12]])
    H += THREAD["height"] * thread - THREAD["hole"] * hole
    tone *= 1 + THREAD["tone"] * thread + THREAD["hole_tone"] * hole
    rough = np.where(thread > 0.3, ROUGH["thread"], rough)
    tone = np.clip(tone * (1 - 0.60 * (1 - ao)), 0.02, 1).astype(np.float32)
    rough = np.clip(rough, 0.08, 1).astype(np.float32)
    tl.check_finite(height=H, tone=tone, roughness=rough)
    nrm = tl.height_to_normal(SIZE, idx, H, P, 1 / (tpmm * 1000))
    tilt = tl.tilt_degrees(nrm)
    rep["nm_tilt_deg"] = {k_: round(float(tilt[region == v].mean()), 2) for k_, v in R.items()}
    rep["layer_height_mm_p5_p95"] = {k_: [round(float(np.percentile(np.concatenate(v), q_)), 3) for q_ in (5, 95)] for k_, v in layers.items()}
    dye = np.full(n, "Cloth_Secondary", object)
    vis = ~inside
    mean = float(tone[vis & (ao > 0.7)].mean())
    colours = {"Cloth_Secondary": [round(float(v), 4) for v in np.clip(tl.lin(np.array(TARGET) / 255) / (mean * tl.cone_weight(tl.CONES["Cloth_Secondary"])), 0, 1)]}
    rep["colours_linear"], rep["tone_mean"], rep["roughness_mean"] = colours, round(mean, 3), round(float(rough[vis].mean()), 3)
    rep["undyed_texels"] = 0
    atlas = tl.Atlas(SIZE, idx, 24 if SIZE > 2048 else 12)
    block = 160 * SIZE // 4096
    clear = atlas.clear_block(block) or tl.free_block(SIZE, idx, block, 24)
    if clear is None:
        raise RuntimeError(f"no free {block} px block for the cut-out shader's see-through area")
    rep["clear_block_px"] = dict(x=clear[0], y_from_bottom=clear[1], size=block, percent=round(100 * block * block / SIZE ** 2, 3))
    maps = tl.encode_maps(atlas, tone, nrm, rough, np.zeros(n, np.float32), dye, clear, "Cloth_Secondary", block)
    preview = tl.preview_maps(atlas, tone, nrm, dye, colours, as_built=True)                        # as the game shows the built BM
    preview["pm"] = maps["PM"]
    log(f"composed in {time.time() - t0:.0f} s, tilt {rep['nm_tilt_deg']}, steps {rep['height_steps_without_stitching']}")
    return maps, preview, colours, rep


def main():
    d = load_bake()
    if "bake-only" in OPTS:
        return
    maps, preview, colours, rep = compose(d)
    folder = OUT or PROJECT / "art/textures"
    folder.mkdir(parents=True, exist_ok=True)
    for kind, arr in preview.items():
        tl.write_png((OUT or CACHE) / f"preview_{kind}.png", arr)
    if "preview-only" not in OPTS:
        for kind, arr in maps.items():
            tl.write_png(folder / f"{kind}.png", arr)
        material = {"shader": "CHAR_BASE_AlphaTest_2S", "normal_encoding": "bg3-ag", "mask_slots": ["Underwear_Bra", "Nipple Covers"], "colors": colours}
        (OUT / "material.json" if OUT else PROJECT / "art/material.json").write_text(json.dumps(material, indent=2) + "\n", encoding="utf-8")
    (OUT / "texture-report.json" if OUT else REPORT).write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8")
    log("report", json.dumps(rep))


if __name__ == "__main__":
    main()
