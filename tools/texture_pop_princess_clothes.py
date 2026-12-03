"""Pop Princess Outfit, stage 6: BM, NM, PM and MSK for the camp body item (projects/pop-princess-clothes): the crop tee
(PP_Top), the pleated mini (PP_Skirt) and the briefs (PP_Briefs) on one 4096 atlas (tools/uv_pop_princess_clothes.py).

Run headless on the workbench; it never saves the .blend:
  tools\\bin\\blender.cmd --background reference\\game\\workbench\\pop-princess.blend --python-exit-code 1
      --python tools\\texture_pop_princess_clothes.py -- [--rebake] [--bake-only] [--off=<layer,...>] [--out=<dir>]
      [--folds=<x>] [--fold-min=<mm>] [--knit-tilt=<deg>] [--tee=PP_TeeCovered]
  python tools\\relief_pop_princess_top.py        (between the bake and the composition: the tee's folds from the views)

Method: the skill's texlib (references/texturing.md), the Y2K tee's way (tools/texture_y2k_tee.py, passed in game).
1. Bake, cached in reference/game/workbench/build-pop-princess-clothes-tex/bake-4096.npz (redone when the workbench is
   newer, or with --rebake): per texel the piece, position, normal, UV group and region, AO, and the distance and arc
   length to the sewn lines (the tee's seams, folds and hems; the skirt's waistband seam, top edge and hem; the briefs'
   edges).
2. The tee's folds, above all round the arms (the user, 2026-12-02: "would it be possible to use painted textures to
   simulate the wrinkles around the arm area?"), come from the approved views' own shading (pack/front, back, left,
   right; tools/relief_pop_princess_top.py writes relief-4096.npz), kept soft.
3. Compose height (mm), tone, roughness and dye; height becomes a tangent-space normal. --off= drops layers (folds,
   crinkle, knit, band, seams, cuff, hem, stitch, weave, shirring, skirthem, tone) to find what draws a line.
4. Write projects/pop-princess-clothes/art/textures/{BM,NM,PM,MSK}.png, art/material.json and
   projects/pop-princess/review/stage6-clothes-texture-report.json; previews go to the cache folder. --out=<dir> writes
   everything there instead.

--tee=PP_TeeCovered (2026-12-03): the covered item (projects/pop-princess-covered): the Y2K-length tee with the copies of
the skirt and briefs on its own atlas (uv_pop_princess_clothes.py --tee=PP_TeeCovered), the same look. Its own cache
(build-pop-princess-covered-tex; run tools/relief_pop_princess_top.py --cache=<it> after the bake) and report
(stage6-covered-texture-report.json). Two things differ: the views painted the crop tee, so the folds read from them
hold only where the covered tee lies within FROM_VIEWS mm of the crop tee (below its hem the views show skin; there the
invented crinkle takes over); and the chest badge is placed at the crop tee's height, not measured from this tee's hem.

Dyes (objects.md, "Masks and dyes"): the tee Cloth_Primary (pink), the skirt and briefs Cloth_Secondary (white). The
default colours are solved from the approved views' own cloth [measured]. Shader: the item is CHAR_BASE_AlphaTest with
the tee and briefs on its two-sided twin (meshes named ..._2S at export): the tee's inside shows from below between the
breasts (objects.md row 4; the Y2K tee is two-sided, passed in game), the briefs were two-sided on every rough test, and
the skirt is the 3 mm one-sided skirt the user picked (test 1.0.0.5 B). Every size, tone and amplitude is mine unless
marked; they were set by eye to the approved views.
"""
import json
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
TEE = OPTS.get("tee", "PP_Top")
COVERED = TEE != "PP_Top"
PROJECT = ROOT / ("projects/pop-princess-covered" if COVERED else "projects/pop-princess-clothes")
REVIEW = ROOT / "projects/pop-princess/review"
REPORT = REVIEW / ("stage6-covered-texture-report.json" if COVERED else "stage6-clothes-texture-report.json")
UV_REPORT = REVIEW / ("stage5-covered-tee-uv.json" if COVERED else "stage5-clothes-uv.json")
CACHE = ROOT / ("reference/game/workbench/build-pop-princess-covered-tex" if COVERED else
                "reference/game/workbench/build-pop-princess-clothes-tex")
CROP_HEM = (10.0, 25.0)    # mm from the crop tee's turned hem: neither the views' folds nor the crinkle within the first [mine]
CROP_NECK = (10.0, 25.0)   # mm from the crop tee's scoop neckband, the same (the user, 2026-12-03: an arc across the Modest
                           # Tee's chest, "it doesn't look natural": the views' band edge read as a fold) [mine]
FROM_VIEWS = (6.0, 15.0)   # mm off the crop tee: the views' folds in full within the first, none past the second [mine]
WORKBENCH = Path(bpy.data.filepath)
OUT = Path(OPTS["out"]).resolve() if "out" in OPTS else None
SIZE = 4096
AO_SIZE, AO_DISTANCE, AO_SAMPLES = 2048, 0.03, 128
PIECES = [TEE, "PP_SkirtCovered", "PP_BriefsCovered"] if COVERED else ["PP_Top", "PP_Skirt", "PP_Briefs"]
TOP, SKIRT, BRIEFS = 0, 1, 2
GROUPS = ["front", "back", "sleeve", "band", "hem", "waistband", "pleats", "lining", "skirt_edge", "briefs"]   # uv_pop_princess_clothes.py
R = dict(front=60, back=61, sleeve=62, band=63, band_in=64, sleeve_in=65, hem_in=66,                         # create_pop_princess_top.py
         waistband=70, pleats=71, lining=72, edge=73, briefs=99)                                              # create_pop_princess_skirt.py; briefs: here
SIDE_Z = 1.42            # m: a front/back seam below this is the side seam, above it the shoulder (armpit 1.396-1.409)


def log(*a):
    print("OUT", *a, flush=True)


# ----------------------------------------------------------------------------------------------- bake

def smooth_chain(pts, closed, step=0.0005, sigma=0.003):
    """A polyline resampled every `step` m and Gaussian-smoothed along its length, an open line's ends held
    (tools/texture_y2k_tee.py)."""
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
    out = [tl.sample_chains([np.arange(len(pts))], pts, k, step) for k, pts in enumerate(lines)]
    return tl.merge_samples(*out)


def near(P, S, reach):
    """Points within about `reach` m of the samples S (voxel hash): a superset."""
    def key(c):
        return (c[:, 0] + 4096) * (1 << 26) + (c[:, 1] + 4096) * (1 << 13) + c[:, 2] + 4096
    cells = np.unique(np.floor(S / reach).astype(np.int64), axis=0)
    grow = np.unique(np.concatenate([key(cells + np.array([a, b, c])) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1)]))
    return np.isin(key(np.floor(P / reach).astype(np.int64)), grow)


def edge_faces(m):
    """Per edge: its first and second face (-1 if none) and how many faces use it."""
    n_e = len(m["ev"])
    poly_of = np.repeat(np.arange(len(m["ls"])), m["lt"])
    order = np.argsort(m["le"], kind="stable")
    cnt = np.bincount(m["le"], minlength=n_e)
    start = np.concatenate([[0], np.cumsum(cnt)[:-1]])
    f1 = np.where(cnt >= 1, poly_of[order[np.minimum(start, len(order) - 1)]], -1)
    f2 = np.where(cnt == 2, poly_of[order[np.minimum(start + 1, len(order) - 1)]], -1)
    return f1, f2, cnt, poly_of


def pick_top(m):
    f1, f2, cnt, poly_of = edge_faces(m)
    reg = m["region"]
    corner = {(int(poly_of[l_]), int(m["lv"][l_])): l_ for l_ in range(len(m["lv"]))}
    pick = {k: [] for k in ("hem", "neck", "side", "shoulder", "armhole", "cuff", "underarm", "bandtop")}
    for e in np.flatnonzero(cnt == 2):
        a, b = int(m["ev"][e, 0]), int(m["ev"][e, 1])
        s = {int(reg[f1[e]]), int(reg[f2[e]])}
        z = 0.5 * (m["co"][a, 2] + m["co"][b, 2])
        if s in ({R["hem_in"], R["front"]}, {R["hem_in"], R["back"]}):
            pick["hem"].append((a, b))
        elif s in ({R["band"], R["front"]}, {R["band"], R["back"]}):
            pick["neck"].append((a, b))
        elif s == {R["front"], R["back"]}:
            pick["side" if z < SIDE_Z else "shoulder"].append((a, b))
        elif s in ({R["sleeve"], R["front"]}, {R["sleeve"], R["back"]}):
            pick["armhole"].append((a, b))
        elif s == {R["sleeve"], R["sleeve_in"]}:
            pick["cuff"].append((a, b))
        elif s == {R["band"], R["band_in"]}:
            pick["bandtop"].append((a, b))
        elif s == {R["sleeve"]} and any(np.abs(m["uv"][corner[(int(f1[e]), v)]] - m["uv"][corner[(int(f2[e]), v)]]).max() > 1e-6 for v in (a, b)):
            pick["underarm"].append((a, b))
    return pick


def pick_skirt(m):
    f1, f2, cnt, _ = edge_faces(m)
    reg = m["region"]
    pick = {k: [] for k in ("skirt_hem", "wb_seam", "wb_top")}
    for e in np.flatnonzero(cnt == 2):
        a, b = int(m["ev"][e, 0]), int(m["ev"][e, 1])
        s = {int(reg[f1[e]]), int(reg[f2[e]])}
        z = 0.5 * (m["co"][a, 2] + m["co"][b, 2])
        if s == {R["pleats"], R["edge"]} and z < 1.0:
            pick["skirt_hem"].append((a, b))
        elif s == {R["waistband"], R["pleats"]}:
            pick["wb_seam"].append((a, b))
        elif s == {R["waistband"], R["edge"]} and z > 1.0:
            pick["wb_top"].append((a, b))
    return pick


def pick_briefs(m):
    f1, f2, cnt, _ = edge_faces(m)
    return {"bedge": [(int(m["ev"][e, 0]), int(m["ev"][e, 1])) for e in np.flatnonzero(cnt == 1)]}


def bake():
    t0 = time.time()
    objs = [bpy.data.objects[n] for n in PIECES]
    ms = [tl.mesh_arrays(o, {"group": "PP_UVGroup", "region": "PP_Region"}) for o in objs]
    ms[BRIEFS]["region"][:] = R["briefs"]
    tex = tl.bake_texels(ms, SIZE)
    idx, piece, face, P, N = tex["idx"], tex["piece"], tex["face"], tex["P"], tex["N"]
    n = len(idx)
    region, group = np.zeros(n, np.uint8), np.zeros(n, np.uint8)
    for p, m in enumerate(ms):
        s = piece == p
        region[s], group[s] = m["region"][face[s]], m["group"][face[s]]
    log(f"{n} texels covered ({100 * n / SIZE ** 2:.1f}%), {time.time() - t0:.0f} s")

    shell_top = np.isin(ms[TOP]["region"][ms[TOP]["tp"]], (R["front"], R["back"], R["sleeve"], R["band"]))
    shell = BVHTree.FromPolygons([tuple(v) for v in ms[TOP]["co"]], ms[TOP]["lv"][ms[TOP]["tl"][shell_top]].tolist())
    lines, meta = {}, {}
    for p, pick in ((TOP, pick_top(ms[TOP])), (SKIRT, pick_skirt(ms[SKIRT])), (BRIEFS, pick_briefs(ms[BRIEFS]))):
        m = ms[p]
        for k, edges in pick.items():
            out = []
            for c in tl.chains(edges, split_junctions=True):
                pts = m["co"][c]
                if len(pts) < 2:
                    continue
                closed = len(c) > 3 and c[0] == c[-1]
                if p == TOP:
                    pts = smooth_chain(pts, closed, sigma=0.004 if k in ("side", "shoulder", "armhole", "underarm") else 0.002)
                    if k not in ("bandtop", "cuff", "hem"):
                        pts = np.array([shell.find_nearest(Vector(q))[0] for q in pts])
                out.append(pts)
            lines[k] = out
            meta[k] = [dict(mm=round(float(np.linalg.norm(np.diff(q, axis=0), axis=1).sum() * 1000), 1),
                            mid=[round(float(x) * 1000) for x in q[len(q) // 2]]) for q in out]
    log("lines", json.dumps({k: [(v["mm"], v["mid"]) for v in vs] for k, vs in meta.items()}))
    want = {                     # line: (piece, the regions that read it, how far, m)
        "hem": (TOP, ("front", "back", "hem_in"), 0.030), "neck": (TOP, ("front", "back", "band", "band_in"), 0.030),
        "side": (TOP, ("front", "back"), 0.030), "shoulder": (TOP, ("front", "back"), 0.030),
        "armhole": (TOP, ("front", "back", "sleeve"), 0.030), "cuff": (TOP, ("sleeve", "sleeve_in"), 0.030),
        "underarm": (TOP, ("sleeve", "sleeve_in"), 0.016), "bandtop": (TOP, ("band", "band_in"), 0.030),
        "skirt_hem": (SKIRT, ("pleats", "edge", "lining"), 0.040), "wb_seam": (SKIRT, ("waistband", "pleats"), 0.040),
        "wb_top": (SKIRT, ("waistband", "edge"), 0.040), "bedge": (BRIEFS, ("briefs",), 0.010)}
    arrays = {}
    for k, (p, regs, reach) in want.items():
        src = lines.get(k, [])
        if not src:
            raise RuntimeError(f"no {k} line")
        S = samples_of(src)
        sel = np.flatnonzero((piece == p) & np.isin(region, [R[r] for r in regs]))
        sel = sel[near(P[sel], S[0], reach)]
        d, s, lab = tl.kd_query(S, P[sel])
        ok = d < reach
        arrays[k + "_i"] = sel[ok].astype(np.int32)
        arrays[k + "_d"] = (d[ok] * 1000).astype(np.float32)
        arrays[k + "_s"] = (s[ok] * 1000).astype(np.float32)
        arrays[k + "_c"] = lab[ok].astype(np.int16)
        log(f"  {k}: {int(ok.sum())} texels, {time.time() - t0:.0f} s")
    # the bust points: the body's most forward vertex each side (the relief leaves them out: "no nipple", objects.md)
    body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
    bv = np.array([body.matrix_world @ v.co for v in body.data.vertices])
    band = bv[(bv[:, 2] > 1.30) & (bv[:, 2] < 1.42) & (np.abs(bv[:, 0]) > 0.03)]
    apex = np.array([band[band[:, 0] * sg > 0][np.argmax(band[band[:, 0] * sg > 0, 1])] for sg in (1, -1)])
    log("bust points (mm)", (apex * 1000).round(1).tolist())
    extra = {}
    if COVERED:                  # how far each tee texel lies from the crop tee the views painted; where the badge sat
        crop = bpy.data.objects["PP_Top"]
        cm = tl.mesh_arrays(crop, {"region": "PP_Region"})
        ct = BVHTree.FromPolygons([tuple(v) for v in cm["co"]], cm["lv"][cm["tl"]].tolist())
        cd = np.full(n, 1e3, np.float32)
        ti = np.flatnonzero(piece == TOP)
        cells, inv = np.unique(np.round(P[ti] / 0.002).astype(np.int32), axis=0, return_inverse=True)   # 2 mm cells
        dc = np.array([(Vector(c * 0.002) - ct.find_nearest(Vector(c * 0.002))[0]).length for c in cells.astype(float)])
        cd[ti] = dc[inv.ravel()] * 1000
        hem_tris = cm["tl"][cm["region"][cm["tp"]] == R["hem_in"]]          # the crop tee's turned hem: its painted band
        ht = BVHTree.FromPolygons([tuple(v) for v in cm["co"]], cm["lv"][hem_tris].tolist())
        hd = np.full(n, 1e3, np.float32)
        hd[ti] = np.array([(Vector(c * 0.002) - ht.find_nearest(Vector(c * 0.002))[0]).length
                           for c in cells.astype(float)])[inv.ravel()] * 1000
        band_tris = cm["tl"][np.isin(cm["region"][cm["tp"]], (R["band"], R["band_in"]))]   # its scoop neckband
        bt = BVHTree.FromPolygons([tuple(v) for v in cm["co"]], cm["lv"][band_tris].tolist())
        nd = np.full(n, 1e3, np.float32)
        nd[ti] = np.array([(Vector(c * 0.002) - bt.find_nearest(Vector(c * 0.002))[0]).length
                           for c in cells.astype(float)])[inv.ravel()] * 1000
        front = cm["co"][np.unique(cm["lv"][cm["tl"][cm["region"][cm["tp"]] == R["front"]]])]
        cl = front[(np.abs(front[:, 0]) < 0.015) & (front[:, 1] > 0)]
        extra = dict(crop_d=cd, crop_hem_d=hd, crop_neck_d=nd, crop_bottom_z=float(cl[:, 2].min()), crop_cl=cl.astype(np.float32))
        log(f"crop tee: centre line from z {extra['crop_bottom_z'] * 1000:.1f} mm; tee texels within "
            f"{FROM_VIEWS[0]} mm of it {(cd[piece == TOP] < FROM_VIEWS[0]).mean() * 100:.0f}%")
    ao = tl.bake_ao(ms, AO_SIZE, AO_DISTANCE, AO_SAMPLES, "PP_ClothesTexBake")
    log(f"  ao {time.time() - t0:.0f} s")
    CACHE.mkdir(parents=True, exist_ok=True)
    np.savez(CACHE / f"bake-{SIZE}.npz", idx=idx.astype(np.int32), piece=piece.astype(np.uint8), P=P.astype(np.float32),
             N=N.astype(np.float16), region=region, group=group, ao=ao.astype(np.float16), apex=apex, meta=json.dumps(meta), **arrays, **extra)
    log(f"cached {time.time() - t0:.0f} s")


def load_bake():
    c = CACHE / f"bake-{SIZE}.npz"
    if "rebake" in OPTS or not c.is_file() or c.stat().st_mtime < WORKBENCH.stat().st_mtime:
        bake()
    z = np.load(c)
    return {k: z[k] for k in z.files}


# ------------------------------------------------------------------------------------------- the look
# Tones are BM values. The game takes them as linear (docs/developer-handbook.md 2026-11-24), so a 10% step is a 10% step.
PINK, WHITE = (241, 120, 171), (231, 230, 229)    # the views' tee and the front view's skirt, mean sRGB [measured]
# Swapped by the user, 2026-12-03: "make the skirt pink and tee white" (the tee carries the full-colour badge); the
# briefs share the skirt's channel and turn pink with it. --swap=0 restores the views' colours.
SWAP = OPTS.get("swap", "1") != "0"
TARGET = {"Cloth_Primary": WHITE if SWAP else PINK,          # the tee
          "Cloth_Secondary": PINK if SWAP else WHITE}        # the skirt and briefs
# The user, 2026-12-03: "Look for a color called `Wonderbringer` in the `Colors of Faerun` mod and apply that to the top
# piece." The tee's dye is that dye's own Cloth_Primary (DYE_FC_Wonderbringer, read from the mod's MaterialPresetBank),
# as the game would set it, not solved from a target. --tee-dye=none goes back to TARGET's white.
TEE_DYE = None if OPTS.get("tee-dye") == "none" else [0.21, 0.1008, 0.184302]
# Then: "oh I want the skirt colored changed too according to the Wonderbringer scheme": the skirt (and the briefs, on
# the same channel) take its Cloth_Secondary. --skirt-dye=none goes back to TARGET's pink.
SKIRT_DYE = None if OPTS.get("skirt-dye") == "none" else [0.075913, 0.053, 0.1]
# The chest print (the user, 2026-12-03: "Charisma 20"; artwork tools/pop_princess_tee_print.py). --print=A white puff
# print, B the same with gold foil on the topper's mask, C silver glitter letters with it; none for a plain tee. The user
# picked B on 2026-12-03 ("go ahead and build it"): "CHA 20" with a gold tiara resting on the C. Letters on
# Cloth_Secondary (the skirt's white, so the print follows the skirt's dye), the tiara on Metal_Primary.
# 1.0.0.2 showed it mirrored in game: the art's column was read from x1 - x. The picture's right is the workbench's +X
# (references/painted-textures.md §3; the workbench is mirror-handed), so it is now read from x - x0.
# The user then, 2026-12-03: "instead can you use this graphic and place it on the center of the tee" (a full-colour
# "Charisma 20" badge, projects/pop-princess-clothes/art/print/charisma20-badge.png). --print=badge, the default: its
# own colours in BM on Metal_Tertiary, whose dye is white (Hello Owlie's mascot method, passed in game 1.0.0.21).
PRINT = OPTS.get("print", "badge")
PRINT_FILE = ROOT / "projects/pop-princess-clothes/art/print/charisma20.npz"
BADGE = dict(file=ROOT / "projects/pop-princess-clothes/art/print/charisma20-badge.png",
             size=float(OPTS.get("badge-mm", 115.0)),     # mm across and down the cloth [mine]
             s_mid=float(OPTS.get("badge-s", 70.0)))      # its centre, mm up the cloth from the hem at the centre line [mine]
# The maker's badge on the waistband's back (the user, 2026-12-03: "place the marker's badge on the back of the skirt,
# like discretely stitched in"): sizes from shared/badge (57 x 23.5 mm), the rest [mine]. --maker=0 leaves it off.
# x: its centre, mm from the centre back; -X is her right (the workbench is mirror-handed). First at +45, her left; the
# user, 2026-12-03: "I believe you have it on the model's left. let's move it to the right" -> -45.
MAKER = {"on": OPTS.get("maker", "1") != "0", "x": float(OPTS.get("maker-x", -45.0)), "w": 57.0, "h": 23.5, "corner": 2.0,
         "raise": 0.08, "row": 1.8, "emb_h": 0.10, "emb_tone": 0.18, "emb_rough": 0.18, "label_tone": 0.03}
GOLD = (238, 200, 105)                                # the crown's foil, sRGB [mine]
TONE = dict(cloth=0.93, inside=0.90, thread=0.97, skirt=0.95, lining=0.86, edge=0.92, briefs=0.93)
ROUGH = dict(cloth=0.92, thread=0.74, skirt=0.86, lining=0.90, briefs=0.90)
KNIT = dict(wale=1.6, row=1.28, tilt=float(OPTS.get("knit-tilt", 5.0)), tone=0.006)      # the Y2K tee's jersey (passed in game)
FOLDS = dict(gain=float(OPTS.get("folds", 1.4)), least=float(OPTS.get("fold-min", 1.6)), lift=0.03, sink=0.10, at=0.8)
# gain 1.4: the folds' p1-p99 about +-0.55 mm, the Y2K tee's (passed in game); at its 0.8 they didn't read in a render
NIPPLE = (14.0, 30.0)    # mm round each bump the views paint through the jersey (found as the relief's peaks); "no nipple"
# SIDE_WORK: the three changes of 1.0.0.16-17 below. The user, 2026-12-03, on 1.0.0.17: a faint splotch beside the
# nipple remained, absent on the Y2K tee (the same mesh there); "revert everything back to before we started messing with
# the side wrinkles". So none by default: --side=edge,troughs,crinkle turns them on one by one.
SIDE_WORK = set(filter(None, OPTS.get("side", "").split(",")))
VIEW_EDGE = (6.0, 0.55, 0.97)  # the views' folds taper where the views stop seeing the cloth: their coverage blurred over
                                # 6 mm, faded between 0.55 and 0.97 (the user, 2026-12-03, on 1.0.0.16: "a dark dimple or
                                # splotch" outward of each nipple; the relief ended there in a -0.4 mm trough) [mine]
BUST_TROUGHS = (65.0, 90.0, 0.25)   # mm from the body's bust point (full within, faded by the second): the views' troughs kept at 0.25 (cloth stretched
                                    # over the bust doesn't dent; a -0.28 mm trough 58 mm out from it read in game as "a dark
                                    # dimple or splotch", the user, 2026-12-03, on 1.0.0.16); ridges stay [mine]
CRINKLE_SIDE = (15.0, 28.0)   # mm from the armhole: on the body panels the crinkle fades out between (the user, 2026-12-03,
                              # on 1.0.0.15: the side below the armpit "looks like clothing that has been crumpled"; the
                              # wrinkles right under the armpit "are fine and look natural") [mine]
CRINKLE = dict(amp=0.16, along=26.0, across=8.0, drape=0.30, drape_along=120.0, drape_across=45.0)
SEAM = dict(groove_w=0.5, groove_d=0.17, groove_tone=0.07, ridge_h=0.13, ridge_at=3.0, ridge_w=2.0, pucker=0.07, pucker_mm=7.0, pucker_out=7.0)
ARMHOLE = dict(height=0.30, half=1.9, groove_d=0.06, groove_at=2.4, groove_w=0.5, tone=0.02, lift=0.03)
TURNED = dict(gap=(3.5, 1.5), pitch=2.5, width=0.5, height=0.16, rope=0.06, rope_mm=6.0)   # cover stitch near the facing's edge;
                                                                                         # the views' bands are 10-12 mm
BINDING = dict(proud=0.25, round=0.15, seam_d=0.14, seam_tone=0.05, row=2.2, pitch=2.5, width=0.45)   # the views' neckband
WEAVE = dict(pitch=1.05, tilt=3.0, tone=0.012)     # a plain weave at four texels a thread, the finest texlib draws cleanly
SHIRR = dict(pitch=3.2, height=0.22, rows=(8.0, 16.0, 24.0), top=2.5)   # the front view's waistband: gathers about 3 mm apart
SKIRT_HEM = dict(depth=25.0, row=22.0, pitch=2.8, width=0.45, step=0.10)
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
    region, group, piece = d["region"], d["group"], d["piece"]
    uvrep = json.loads(UV_REPORT.read_text(encoding="utf-8"))["groups"]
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
        dist, arc = np.full(n, fill, np.float32), np.zeros(n, np.float32)
        dist[d[k + "_i"]], arc[d[k + "_i"]] = d[k + "_d"], d[k + "_s"]
        return dist, arc

    def sew(rows, dist, arc, sel, pitch, width):
        for r_ in rows:
            t_, h_ = tl.stitch(dist[sel], arc[sel], r_, pitch, width)
            dip = np.exp(-((dist[sel] - r_) / 0.8) ** 2)
            H[sel] -= (0.07 * dip).astype(np.float32)
            tone[sel] *= 1 - 0.03 * dip
            thread[sel], hole[sel] = np.maximum(thread[sel], t_), np.maximum(hole[sel], h_)

    L = {k: field(k) for k in ("hem", "neck", "side", "shoulder", "armhole", "cuff", "underarm", "bandtop", "skirt_hem", "wb_seam", "wb_top", "bedge")}
    top, skirt, briefs = piece == TOP, piece == SKIRT, piece == BRIEFS
    rep["pieces"] = PIECES
    shell = on("front", "back", "sleeve")
    inside = on("band_in", "sleeve_in", "hem_in")
    tone[inside] = TONE["inside"]
    pk_noise = tl.fbm(Pm, 14.0, 2, 521)
    tpm_top = float(uvrep["front"]["texels_per_m"])

    # ================================================================= the tee: the views' folds
    rel = np.load(CACHE / f"relief-{SIZE}.npz")
    fold, seen = rel["h"], rel["w"]
    if COVERED:                                                     # the views painted the crop tee, not this one
        m_ = 1 - tl.smoothstep(*FROM_VIEWS, d["crop_d"]).astype(np.float32)
        on_crop = m_.copy()                                         # the crop tee's own area: the crinkle stays there
        m_ *= tl.smoothstep(*CROP_HEM, d["crop_hem_d"]).astype(np.float32)   # the views' hem band read as a fold line
        m_ *= tl.smoothstep(*CROP_NECK, d["crop_neck_d"]).astype(np.float32)  # and their neckband as an arc
        fold, seen = fold * m_, seen * m_
        rep["from_views"] = dict(mm=FROM_VIEWS, tee_share=round(float(m_[top].mean()), 3))
    if "edge" in SIDE_WORK:
        fold = fold * tl.smoothstep(VIEW_EDGE[1], VIEW_EDGE[2], blur_texels(seen.astype(np.float32), idx, VIEW_EDGE[0] * tpm_top / 1000))
    if "troughs" in SIDE_WORK:
        cup = 1 - tl.smoothstep(BUST_TROUGHS[0], BUST_TROUGHS[1],
                                np.min([np.linalg.norm(Pm - a_ * 1000, axis=1) for a_ in d["apex"]], axis=0)).astype(np.float32)
        fold = np.where(fold < 0, fold * (1 - (1 - BUST_TROUGHS[2]) * cup), fold).astype(np.float32)
    if FOLDS["least"] > 0:                                          # the views' own picture noise: no fold is that narrow
        fold = blur_texels(fold.astype(np.float32), idx, FOLDS["least"] * tpm_top / 1000)
    bumps = []                                                      # the views' painted nipples: the relief's peak each side
    if COVERED:                                                     # the views' spots, as the crop tee found them
        bumps = [np.array(b_, np.float32) for b_ in json.loads((REVIEW / "stage6-clothes-texture-report.json")
                                                               .read_text(encoding="utf-8"))["folds"]["painted_bumps_mm"]]
    for sg in (1, -1) if not COVERED else ():
        c_ = np.flatnonzero(on("front") & (Pm[:, 2] > 1340) & (Pm[:, 2] < 1410) & (Pm[:, 0] * sg > 40) & (Pm[:, 0] * sg < 140))
        bumps.append(Pm[c_[np.argmax(fold[c_])]])
    nip = np.min([np.linalg.norm(Pm - b_, axis=1) for b_ in bumps], axis=0)
    hem_d, cuff_d = L["hem"][0], L["cuff"][0]
    quiet = tl.smoothstep(14.0, 20.0, hem_d) * tl.smoothstep(3.0, 8.0, L["neck"][0])                 # stitched flat there
    quiet *= 0.45 + 0.55 * tl.smoothstep(0.5, 5.0, L["armhole"][0])
    quiet *= 0.35 + 0.65 * tl.smoothstep(12.0, 16.0, cuff_d)
    quiet *= 0.6 + 0.4 * tl.smoothstep(0.5, 4.0, np.minimum(L["side"][0], L["shoulder"][0]))
    quiet *= tl.smoothstep(*NIPPLE, nip)
    sel = np.flatnonzero(shell)
    f = (FOLDS["gain"] * fold[sel] * quiet[sel]).astype(np.float32)
    ob = on("front")[sel] & (Pm[sel, 1] > 0) & (np.abs(Pm[sel, 0]) > 95) & (Pm[sel, 2] > 1340) & (Pm[sel, 2] < 1430)
    if ob.any():                     # the deepest 6 mm cell of the folds outward of the bust (the dimple of 1.0.0.16)
        key_ = np.floor(Pm[sel][ob][:, [0, 2]] / 6).astype(np.int64)
        _, inv_ = np.unique(key_, axis=0, return_inverse=True)
        means = np.bincount(inv_.ravel(), f[ob]) / np.bincount(inv_.ravel())
        rep["outer_bust_deepest_cell_mm"] = round(float(means.min()), 3)
        cell_at = np.unique(key_, axis=0)
        rep["outer_bust_deepest_cells"] = [[round(float(means[j]), 3), (cell_at[j] * 6 + 3).tolist()] for j in np.argsort(means)[:8]]
    if add("folds", sel, f):
        q = f / (FOLDS["at"] * max(FOLDS["gain"], 1e-6))
        if "tone" not in OFF:
            tone[sel] *= 1 + FOLDS["lift"] * np.clip(q, 0, 1) - FOLDS["sink"] * np.clip(-q, 0, 1.3)
    # where the views show nothing (under the arms, the shoulders' tops, the sides): the same cloth, invented
    c = CRINKLE
    unseen = blur_texels(((1 - seen) * shell).astype(np.float32), idx, 2.5 * tpm_top / 1000)   # the views' edges (an arm in front,
    k = np.flatnonzero(shell & (unseen > 0.02))                                                  # the depth test) are abrupt
    g = unseen[k] * quiet[k]
    if COVERED:     # the user, 2026-12-03, on 1.0.0.13: the crinkle on the new cloth under the bust read as "rib-like marks"
        g = g * on_crop[k] * tl.smoothstep(*CROP_HEM, d["crop_hem_d"][k]) * tl.smoothstep(*CROP_NECK, d["crop_neck_d"][k])
    if "crinkle" in SIDE_WORK:
        g = g * np.where(on("sleeve", "sleeve_in")[k], 1.0, 1 - tl.smoothstep(*CRINKLE_SIDE, L["armhole"][0][k]))
    cr = tl.drape_wrinkles(Pm[k], c["amp"], c["along"], c["across"], 12.0, 60.0, 501) + tl.drape_wrinkles(Pm[k], c["drape"], c["drape_along"], c["drape_across"], 30.0, 150.0, 502)
    add("crinkle", k, (cr * g).astype(np.float32))
    rep["folds"] = dict(shown_share=round(float((seen[sel] > 0.5).mean()), 3), height_mm_p1_p99=[round(float(np.percentile(f, q_)), 2) for q_ in (1, 99)],
                        painted_bumps_mm=np.round(bumps, 1).tolist(), body_bust_points_mm=(d["apex"] * 1000).round(1).tolist())

    # ================================================================= the tee: the knit
    tmm = 1000.0 / tpm_top
    wmm, rmm = KNIT["wale"], KNIT["row"]
    g_ = np.arange(int(round(40 * wmm / tmm))) * tmm
    gu, gv = np.meshgrid(g_, g_)
    grid = tl.v_stitches(gu.ravel() / wmm, gv.ravel() / rmm, wmm, rmm).reshape(gu.shape)
    mid, sd = float(grid.mean()), float(grid.std())
    amp = tl.tile_slope_amplitude((grid - mid) / sd, len(g_) * tmm, KNIT["tilt"]) if KNIT["tilt"] > 0 else 0.0
    cloth = np.flatnonzero(top)
    kn = ((tl.v_stitches(umm[cloth] / wmm, vmm[cloth] / rmm, wmm, rmm) - mid) / sd).astype(np.float32)
    kn_amp = np.where(on("band", "band_in")[cloth], 0.45, 1.0).astype(np.float32)
    if add("knit", cloth, amp * kn * kn_amp):
        tone[cloth] *= 1 + KNIT["tone"] * np.clip(kn, -2.5, 2.5)
    tone[top] *= 1 + 0.010 * tl.fbm(Pm[top], 40.0, 2, 511)
    rep["knit"] = dict(KNIT, texels_per_wale=round(wmm / tmm, 1), amp_mm_per_sd=round(float(amp), 4))
    del kn

    # ================================================================= the tee: the neckband's binding
    nd, ns = L["neck"]
    bd, bs = L["bandtop"]
    b = np.flatnonzero(on("band"))
    add("band", b, (BINDING["proud"] * (tl.smoothstep(0.0, 1.4, nd[b]) - 1) - BINDING["round"] * (1 - tl.smoothstep(0.0, 2.5, bd[b]))).astype(np.float32))
    pn = np.flatnonzero(on("front", "back") & (nd < 30))
    add("band", pn, (-BINDING["proud"] * (1 - tl.smoothstep(0.0, 1.2, nd[pn]))).astype(np.float32))
    if "seams" not in OFF:
        a = np.exp(-(nd / SEAM["groove_w"]) ** 2) * (nd < 30) * top
        H -= (BINDING["seam_d"] * a).astype(np.float32)
        tone *= 1 - BINDING["seam_tone"] * a
        al = np.flatnonzero(on("front", "back") & (nd < 12))         # the seam allowance under the shell
        H[al] += (0.14 * tl.smoothstep(0.4, 1.4, nd[al]) * (1 - tl.smoothstep(4.0, 5.2, nd[al]))).astype(np.float32)
    if "stitch" not in OFF:
        sew([BINDING["row"]], nd, ns, b, BINDING["pitch"], BINDING["width"])

    # ================================================================= the tee: side, shoulder and underarm seams
    for name, back_ in (("side", on("back")), ("shoulder", on("back")), ("underarm", Pm[:, 1] < 0)):
        dist, arc = L[name]
        k = np.flatnonzero((dist < 16) & shell)
        dd, ss_ = dist[k], arc[k]
        end = tl.smoothstep(0.5, 3.0, hem_d[k]) * tl.smoothstep(0.5, 3.0, nd[k])
        if name == "underarm":
            end = end * tl.smoothstep(0.5, 3.0, cuff_d[k])
        groove = np.exp(-(dd / SEAM["groove_w"]) ** 2) * end
        ridge = np.exp(-((dd - SEAM["ridge_at"]) / SEAM["ridge_w"]) ** 2) * end * back_[k] * tl.smoothstep(0.0, 1.5, dd)
        puck = np.cos(2 * np.pi * (ss_ / SEAM["pucker_mm"] + 0.8 * pk_noise[k])) * np.exp(-(dd / SEAM["pucker_out"]) ** 2) * end
        if add("seams", k, (SEAM["ridge_h"] * ridge - SEAM["groove_d"] * groove + SEAM["pucker"] * puck).astype(np.float32)):
            tone[k] *= 1 - SEAM["groove_tone"] * groove + 0.012 * ridge
    dist, arc = L["armhole"]                                         # a raised line with the sleeve's edge beside it
    k = np.flatnonzero((dist < 20) & shell)
    dd = dist[k]
    sd_ = np.where(~on("sleeve")[k], -dd, dd)
    end = tl.smoothstep(-0.5, 2.0, np.minimum(L["side"][0][k], L["shoulder"][0][k]))
    ridge = np.exp(-(np.maximum(np.abs(sd_) - 0.4, 0) / ARMHOLE["half"] * 1.5) ** 2) * (0.4 + 0.6 * end)
    groove = np.exp(-((sd_ - ARMHOLE["groove_at"]) / ARMHOLE["groove_w"]) ** 2)
    puck = np.cos(2 * np.pi * (arc[k] / 8.0 + 0.8 * pk_noise[k])) * np.exp(-((np.abs(sd_) - 3) / 6.0) ** 2) * tl.smoothstep(0.0, 1.0, np.abs(sd_))
    if add("seams", k, (ARMHOLE["height"] * ridge - ARMHOLE["groove_d"] * groove + 0.06 * puck).astype(np.float32)):
        tone[k] *= 1 - ARMHOLE["tone"] * groove + ARMHOLE["lift"] * ridge

    # ================================================================= the tee: the sleeves' and the hem's turned bands
    facing = {}
    for name, outer, inner in (("cuff", "sleeve", "sleeve_in"), ("hem", ("front", "back"), "hem_in")):
        cd, cs = L[name]
        wide = float(np.percentile(cd[on(inner) & (cd < 100)], 99.5))
        facing[name] = round(wide, 1)
        outer = (outer,) if isinstance(outer, str) else outer
        k = np.flatnonzero(on(*outer) & (cd < 30))
        over = (1 - tl.smoothstep(wide - 0.9, wide + 0.9, cd[k])) * tl.smoothstep(0.0, 1.0, cd[k])     # the double layer
        rope = np.cos(2 * np.pi * (cs[k] + 0.9 * cd[k]) / TURNED["rope_mm"] + 2.0 * pk_noise[k]) * np.exp(-((cd[k] - wide / 2) / 4.0) ** 2) * tl.smoothstep(0.0, 1.5, cd[k])
        pk = np.cos(2 * np.pi * cs[k] / 7.5 + 4.0 * pk_noise[k]) * np.exp(-((cd[k] - wide - 1.5) / 3.0) ** 2)
        roll = 1 - tl.smoothstep(0.0, 1.8, cd[k])                      # the fold rounds away
        add("cuff", k, (TURNED["height"] * over + TURNED["rope"] * rope + 0.05 * pk - 0.12 * roll).astype(np.float32))
        if "stitch" not in OFF:
            sew([wide - TURNED["gap"][0], wide - TURNED["gap"][1]], cd, cs, k, TURNED["pitch"], TURNED["width"])
    rep["facings_mm"] = facing

    # ================================================================= the skirt: a plain weave, the waistband's gathers, the hem
    sk = np.flatnonzero(skirt & ~on("lining"))
    tone[skirt] = TONE["skirt"]
    tone[on("lining")] = TONE["lining"]
    tone[on("edge")] = TONE["edge"]
    rough[skirt] = ROUGH["skirt"]
    rough[on("lining")] = ROUGH["lining"]
    g2 = np.arange(int(round(30 * WEAVE["pitch"] / tmm))) * tmm
    gu, gv = np.meshgrid(g2, g2)
    wg, _ = tl.plain_weave(gu.ravel(), gv.ravel(), WEAVE["pitch"])
    wmid, wsd = float(wg.mean()), float(wg.std())
    wamp = tl.tile_slope_amplitude(((wg - wmid) / wsd).reshape(gu.shape), len(g2) * tmm, WEAVE["tilt"])
    wv, _ = tl.plain_weave(umm[sk], vmm[sk], WEAVE["pitch"])
    wv = (wv - wmid) / wsd
    if add("weave", sk, (wamp * wv).astype(np.float32)):
        tone[sk] *= 1 + WEAVE["tone"] * np.clip(wv, -2.5, 2.5)
    tone[skirt] *= 1 + 0.012 * tl.fbm(Pm[skirt], 30.0, 2, 531)
    rep["weave"] = dict(WEAVE, amp_mm_per_sd=round(float(wamp), 4))
    wd, ws = L["wb_seam"]
    td, _ = L["wb_top"]
    wb = np.flatnonzero(on("waistband"))
    if "shirring" not in OFF:
        ph = ws[wb] / SHIRR["pitch"] + 0.9 * tl.fbm(Pm[wb] * np.float32([1, 1, 0.2]), 10.0, 2, 541)
        ridge = (0.5 + 0.5 * np.cos(2 * np.pi * ph)) ** 1.5 - 0.42
        strength = (0.65 + 0.35 * tl.fbm(Pm[wb], 18.0, 2, 542)) * tl.smoothstep(0.5, 3.0, wd[wb]) * tl.smoothstep(0.5, SHIRR["top"] + 1.0, td[wb])
        pinch = 1 - 0.55 * np.max([np.exp(-((wd[wb] - r_) / 1.2) ** 2) for r_ in SHIRR["rows"]], axis=0)
        h = SHIRR["height"] * ridge * strength * pinch
        add("shirring", wb, (h - 0.15 * (1 - tl.smoothstep(0.0, SHIRR["top"], td[wb]))).astype(np.float32))
        tone[wb] *= (1 + 0.05 * ridge * strength).astype(np.float32)
        if "stitch" not in OFF:
            sew(SHIRR["rows"], wd, ws, wb, 2.4, 0.45)
    if "seams" not in OFF:
        k = np.flatnonzero(on("waistband", "pleats") & (wd < 10))
        a = np.exp(-(wd[k] / 0.6) ** 2)
        H[k] -= (0.16 * a).astype(np.float32)
        tone[k] *= 1 - 0.05 * a
    # the maker's badge, "discreetly stitched in" on the back of the skirt (the user, 2026-12-03): a flat woven label on
    # the waistband (its one flat part), the lettering embroidered tone on tone, on the skirt's own channel so it
    # follows any dye (shared/badge/README.md; the Aerobics keeper's way). Off the centre back, where the band's UVs are cut.
    if MAKER["on"] and "badge" not in OFF:
        lw, lh = MAKER["w"], MAKER["h"]
        back = wb[Pm[wb, 1] < 0]
        near = back[np.abs(Pm[back, 0] - MAKER["x"]) < 2.0]
        ws_c = float(np.median(ws[near]))
        sgn = -np.sign(np.corrcoef(ws[back[np.abs(Pm[back, 0] - MAKER["x"]) < 40]], Pm[back[np.abs(Pm[back, 0] - MAKER["x"]) < 40], 0])[0, 1])
        a_all = sgn * (ws[back] - ws_c)                              # mm along, read from behind: + toward -X, her right
        b_all = (wd[back] - td[back]) / 2                            # mm up from the band's middle
        sel = back[(np.abs(a_all) < lw / 2 + 2) & (np.abs(b_all) < lh / 2 + 2)]
        a_ = sgn * (ws[sel] - ws_c)
        b_ = (wd[sel] - td[sel]) / 2
        r_ = MAKER["corner"]
        qx, qy = np.maximum(np.abs(a_) - (lw / 2 - r_), 0), np.maximum(np.abs(b_) - (lh / 2 - r_), 0)
        edge = np.where((qx > 0) | (qy > 0), r_ - np.hypot(qx, qy), np.minimum(lw / 2 - np.abs(a_), lh / 2 - np.abs(b_)))  # mm inside
        cover = tl.smoothstep(-0.3, 0.3, edge).astype(np.float32)
        H[sel] = H[sel] * (1 - cover) + cover * (MAKER["raise"] + 0.02 * tl.fbm(Pm[sel], 3.0, 2, 561))   # flat: no gathers or weave under it
        tone[sel] *= (1 - MAKER["label_tone"] * cover).astype(np.float32)
        img = tl.load_png(ROOT / "shared/badge/badge-natural20.png")
        hgt, wid = img.shape[:2]
        u_ = (a_ + 57.0 / 2) / 57.0
        v_ = (b_ + 23.5 / 2) / 23.5                                  # 0 at the bottom: load_png's rows run from the bottom
        m_ = tl.bilinear(img[..., :1].astype(np.float32), u_ * wid - 0.5, v_ * hgt - 0.5, wrap=False)[:, 0]
        m_ = np.where((u_ > 0) & (u_ < 1) & (v_ > 0) & (v_ < 1), np.clip(m_, 0, 1), 0) * cover
        H[sel] += (MAKER["emb_h"] * m_).astype(np.float32)
        tone[sel] *= (1 - MAKER["emb_tone"] * m_).astype(np.float32)
        rough[sel] = np.clip(rough[sel] - MAKER["emb_rough"] * m_, 0.08, 1)
        # its stitch row, MAKER["row"] in from the edge, along the edge's own length
        per = np.where(np.abs(b_) / lh > np.abs(a_) / lw, a_ + np.where(b_ > 0, 0, 2 * lw), b_ + np.where(a_ > 0, lw, 3 * lw))
        dfield = np.full(n, 1e3, np.float32)
        afield = np.zeros(n, np.float32)
        dfield[sel], afield[sel] = edge, per
        if "stitch" not in OFF:
            sew([MAKER["row"]], dfield, afield, sel, 2.0, 0.40)
        rep["makers_badge"] = dict(MAKER, centre_x_mm=MAKER["x"], texels=int((cover > 0.5).sum()),
                                   letters_texels=int((m_ > 0.5).sum()), texels_per_mm=round(float(np.median(tpmm[sel])), 2))

    hd, hs = L["skirt_hem"]
    k = np.flatnonzero(on("pleats") & (hd < 40))
    if add("skirthem", k, (SKIRT_HEM["step"] * (1 - tl.smoothstep(SKIRT_HEM["depth"] - 1.0, SKIRT_HEM["depth"] + 1.5, hd[k]))
                           - 0.12 * (1 - tl.smoothstep(0.0, 2.0, hd[k]))).astype(np.float32)):
        if "stitch" not in OFF:
            sew([SKIRT_HEM["row"]], hd, hs, k, SKIRT_HEM["pitch"], SKIRT_HEM["width"])

    # ================================================================= the briefs: plain, a bound edge
    tone[briefs] = TONE["briefs"]
    rough[briefs] = ROUGH["briefs"]
    tone[briefs] *= 1 + 0.015 * tl.fbm(Pm[briefs], 12.0, 2, 551)
    be, _ = L["bedge"]
    k = np.flatnonzero(briefs & (be < 10))
    add("briefs", k, (0.10 * (1 - tl.smoothstep(4.0, 5.5, be[k])) - 0.08 * (1 - tl.smoothstep(0.0, 1.2, be[k]))).astype(np.float32))

    # ================================================================= the chest print, laid on by front projection
    metal = np.zeros(n, np.float32)
    cast = np.ones((n, 3), np.float32)
    ink = np.zeros(n, np.float32)
    foil = np.zeros(n, np.float32)
    art_tex = np.zeros(n, bool)
    if PRINT == "badge":
        # rows by distance up the cloth along the centre line (the front slopes 66 mm back over the top 58 mm of height,
        # where a flat front projection would stretch the art twice over), columns by x
        # the covered tee: the crop tee's centre line (its vertices), so the badge lands at the same heights
        cz = d["crop_cl"].astype(np.float64) * 1000 if COVERED else Pm[np.flatnonzero(top & on("front") & (Pm[:, 1] > 0) & (np.abs(Pm[:, 0]) < 15))]
        zs = np.arange(np.floor(cz[:, 2].min()), np.ceil(cz[:, 2].max()) + 1, 1.0)
        yz = np.array([np.median(cz[np.abs(cz[:, 2] - z_) < 2.5, 1]) if (np.abs(cz[:, 2] - z_) < 2.5).any() else np.nan for z_ in zs])
        ok_ = ~np.isnan(yz)
        zs, yz = zs[ok_], yz[ok_]
        s_of_z = np.concatenate([[0], np.cumsum(np.hypot(np.diff(zs), np.diff(yz)))])
        half = BADGE["size"] / 2
        sel = np.flatnonzero(top & on("front") & (Pm[:, 1] > 0) & (np.abs(Pm[:, 0]) < half + 1))
        s_ = np.interp(Pm[sel, 2], zs, s_of_z)
        u_ = (Pm[sel, 0] + half) / BADGE["size"]                     # 0 at -X: the picture's left
        v_ = (BADGE["s_mid"] + half - s_) / BADGE["size"]           # 0 at the top
        img = tl.load_png(BADGE["file"])                             # rows from the bottom
        hgt, wid = img.shape[:2]
        pre = np.concatenate([img[..., :3] * img[..., 3:4], img[..., 3:4]], 2)
        smp = tl.bilinear(pre.astype(np.float32), u_ * wid - 0.5, (hgt - 1) - (v_ * hgt - 0.5), wrap=False)
        inside_ = (u_ > 0) & (u_ < 1) & (v_ > 0) & (v_ < 1)
        a_ = np.where(inside_, np.clip(smp[:, 3], 0, 1), 0)
        on_ = a_ > 0.5
        rgb = np.clip(smp[:, :3] / np.maximum(smp[:, 3:4], 1e-4), 0, 1)
        e = sel[on_]
        knit_rel = tone[e] / TONE["cloth"]
        cast[e] = tl.lin(rgb[on_]).astype(np.float32)
        tone[e] = 1.0 + 0.25 * (knit_rel - 1)                         # a smooth transfer: the knit shows faintly through
        H[sel] += 0.04 * a_                                          # a thin film, its edge a slight step
        rough[e] = 0.55
        art_tex[e] = True
        rep["print"] = dict(variant="badge", file=str(BADGE["file"].relative_to(ROOT)), size_mm=BADGE["size"], s_mid_mm=BADGE["s_mid"],
                            cloth_mm_centre_line=round(float(s_of_z[-1]), 1), texels=int(on_.sum()),
                            z_mm=[round(float(Pm[e, 2].min()), 1), round(float(Pm[e, 2].max()), 1)] if len(e) else None,
                            texels_per_mm=round(float(np.median(tpmm[e])), 2) if len(e) else None)
    elif PRINT != "none":
        art = np.load(PRINT_FILE)
        x0, x1, z0, z1, ppm = art["extent"]
        sel = np.flatnonzero(top & on("front") & (Pm[:, 1] > 0) & (Pm[:, 0] > x0 - 1) & (Pm[:, 0] < x1 + 1)
                             & (Pm[:, 2] > z0 - 1) & (Pm[:, 2] < z1 + 1))

        def sample(img):
            a = img.astype(np.float32) / 255
            c = (Pm[sel, 0] - x0) * ppm - 0.5                       # the picture's right on +X (painted-textures.md §3)
            r = (z1 - Pm[sel, 2]) * ppm - 0.5
            c0, r0 = np.floor(c).astype(int), np.floor(r).astype(int)
            fc, fr = c - c0, r - r0
            out = np.zeros(len(sel), np.float32)
            for dr, dc, w_ in ((0, 0, (1 - fr) * (1 - fc)), (0, 1, (1 - fr) * fc), (1, 0, fr * (1 - fc)), (1, 1, fr * fc)):
                rr, cc_ = r0 + dr, c0 + dc
                ok = (rr >= 0) & (rr < a.shape[0]) & (cc_ >= 0) & (cc_ < a.shape[1])
                out[ok] += (a[rr[ok], cc_[ok]] * w_[ok]).astype(np.float32)
            return out
        m = sample(art["fill"])
        cr = sample(art["crown"]) if PRINT in ("B", "C") else np.zeros(len(sel), np.float32)
        m = m * (1 - cr)
        ink[sel], foil[sel] = m, cr
        knit_rel = tone[sel] / TONE["cloth"]                          # the knit and the folds' shading show through
        if PRINT in ("A", "B"):                                       # plastisol puff: raised, a slight sheen
            H[sel] += 0.08 * m
            tone[sel] = tone[sel] * (1 - m) + 0.95 * (1 + 0.35 * (knit_rel - 1)) * m
            rough[sel] = rough[sel] * (1 - m) + 0.62 * m
        else:                                                         # glitter: flat ink full of flakes
            fl = tl.fbm(Pm[sel] * 4.0, 1.0, 1, 931)
            flake = tl.smoothstep(0.35, 0.55, fl) * m
            H[sel] += 0.04 * m
            tone[sel] = tone[sel] * (1 - m) + (0.80 + 0.18 * flake) * m
            rough[sel] = rough[sel] * (1 - m) + (0.45 - 0.30 * flake) * m
            metal[sel] = np.maximum(metal[sel], 0.85 * flake)
        H[sel] += 0.06 * cr                                           # foil: thin, smooth, metal
        tone[sel] = tone[sel] * (1 - cr) + 0.92 * cr
        rough[sel] = rough[sel] * (1 - cr) + 0.32 * cr
        metal[sel] = np.maximum(metal[sel], cr)
        rep["print"] = dict(variant=PRINT, texels=int((m > 0.5).sum()), crown_texels=int((cr > 0.5).sum()),
                            extent_mm=[round(float(v), 1) for v in (x0, x1, z0, z1)],
                            texels_per_mm=round(float(np.median(tpmm[sel])), 2) if len(sel) else None)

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
    rep["nm_tilt_deg"] = {k_: round(float(tilt[region == v].mean()), 2) for k_, v in R.items() if (region == v).any()}
    rep["layer_height_mm_p5_p95"] = {k_: [round(float(np.percentile(np.concatenate(v), q_)), 3) for q_ in (5, 95)] for k_, v in layers.items()}
    dye = np.where(top, "Cloth_Primary", "Cloth_Secondary").astype(object)
    dye[ink > 0.5] = "Cloth_Secondary"
    dye[foil > 0.5] = "Metal_Primary"
    dye[art_tex] = "Metal_Tertiary"
    colours, means = {}, {}
    chans = [("Cloth_Primary", shell & (ink < 0.5) & (foil < 0.5) & ~art_tex), ("Cloth_Secondary", on("pleats", "waistband"))]
    if (foil > 0.5).any():
        TARGET["Metal_Primary"] = GOLD
        chans.append(("Metal_Primary", foil > 0.5))
    for ch, sel_ in chans:
        mean = float(tone[sel_ & (ao > 0.7)].mean())
        means[ch] = round(mean, 3)
        colours[ch] = [round(float(v), 4) for v in np.clip(tl.lin(np.array(TARGET[ch]) / 255) / (mean * tl.cone_weight(tl.CONES[ch])), 0, 1)]
    if art_tex.any():
        colours["Metal_Tertiary"] = [1.0, 1.0, 1.0]                  # white: the art's own colours
    if TEE_DYE is not None:
        colours["Cloth_Primary"] = list(TEE_DYE)
    if SKIRT_DYE is not None:
        colours["Cloth_Secondary"] = list(SKIRT_DYE)
    rep["colours_linear"], rep["tone_mean"] = colours, means
    rep["roughness_mean"] = round(float(rough[~inside].mean()), 3)
    atlas = tl.Atlas(SIZE, idx, 24)
    block = 160
    clear = atlas.clear_block(block) or tl.free_block(SIZE, idx, block, 24)
    if clear is None:
        raise RuntimeError(f"no free {block} px block for the cut-out shader's see-through area")
    rep["clear_block_px"] = dict(x=clear[0], y_from_bottom=clear[1], size=block)
    maps = tl.encode_maps(atlas, tone, nrm, rough, metal, dye, clear, "Cloth_Secondary", block, cast=cast)
    preview = tl.preview_maps(atlas, tone, nrm, dye, colours, cast=cast, as_built=True)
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
        material = {"shader": "CHAR_BASE_AlphaTest", "two_sided_suffix": "_2S", "normal_encoding": "bg3-ag",
                    "mask_slots": ["Underwear_Bra", "Nipple Covers", "Underwear_Panties", "Underwear_Panties_Tail", "Private_Parts", "ModestyLeaf"],
                    "colors": colours}
        if "Metal_Tertiary" in colours:
            # the logo's own colours, locked against dyes (the user, 2026-12-03: "leave the logo out. have it's colors
            # locked"): the builder turns ExportAsPreset off for it. Untested in game when added.
            material["locked_colors"] = ["Metal_Tertiary"]
        (OUT / "material.json" if OUT else PROJECT / "art/material.json").write_text(json.dumps(material, indent=2) + "\n", encoding="utf-8")
    (OUT / "texture-report.json" if OUT else REPORT).write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8")
    log("report", json.dumps(rep))


if __name__ == "__main__":
    main()
