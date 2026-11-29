"""Aerobics Instructor Outfit, stage 6: the leotard item's BM, NM, PM and MSK at 2048 on the stage-5 UVs
(tools/uv_aerobics_leotard.py).

Run headless on the workbench. It never saves the .blend:
  tools\\bin\\blender.cmd --background reference\\game\\workbench\\aerobics.blend --python-exit-code 1 \\
      --python tools\\texture_aerobics_leotard.py -- [--rebake] [--refold] [--bake-only] [--off=<layer,...>] \\
      [--as-built] [--out=<dir>]

Method: the skill's texlib (references/texturing.md) and foldlib (references/folds.md); tools/texture_dorothy_outfit.py
is the worked example this one follows (its line fields, fold tracing and compose order).

The look (stage-1 plan §5.1, §5.8, Q7, Q9; projects/aerobics/review/stage1-plan.md):
- stretch cloth with a soft sheen: roughness 0.65 [agreed 2026-11-23; 0.45 (Q7) through 1.0.0.4 read wet in game]
  with a visible knit: Poly Haven cotton_jersey at 3x its real size (WEAVE; 1.0.0.1-1.0.0.6 had bi_stretch at its
  real size, finer than a texel, and the cloth read as plastic in game);
  a sparse fine sparkle as the sheet's fabric tile shows [mine]
- Shadowheart's soft folds [agreed, Q9]: her leggings measure 3.87 deg mean fold tilt (p90 7.2, heights -1.6..+1.5 mm,
  wavelength 63 mm; scripts/nm_bands.py, 2026-11-22). Three layers as folds.md §5: compression folds traced from the
  body's field (FOLDS), a drag fan from the crotch (DRAG) and wrinkles over everything (WRINKLES), tuned to her numbers.
  On the torso only the faint wrinkles stay: FOLDS found nothing to trace, and DRAG drew patterns in game (1.0.0.3)
- the turned edges: the elastic binding stands a little proud over its facing, with a twin-needle coverstitch row pair
  (TWIN) and the facing's raw edge as a faint line where it ends
- side, shoulder and gusset seams: a fine groove on a smoothed seam line and the allowance pressed to the back
  (SEAM). The waist UV seam lies under the belt and is not a garment seam, so nothing is drawn there
- the belt's cinch: small gathers just above and below the belt (CINCH) and its AO
- the belt, buckle and slider: pebbled vinyl as the sheet's belt detail panel shows (PEBBLE), roughness 0.25
  [agreed 2026-11-23; 0.45 through 1.0.0.5]
- the maker's badge pressed into the back keeper's face, finish A (BADGE_, plan §27; since 1.0.0.27)
- dye: Cloth_Primary the leotard; until 1.0.0.11 Cloth_Secondary the belt, buckle and slider (plan §5.4, Q6). The
  leotard's default is the Faerun Colors mod's Heartwarder dye (DYE_FIXED, the user's pick 2026-11-23; 1.0.0.1-1.0.0.9
  solved it from the sheet's palette swatches, TARGET). Since 1.0.0.12 each part shares its channel with the footwear part it
  matches, so one dye colours both items alike: the belt is Leather_Primary in the uppers' white (BELT), the buckle's
  frame and the slider Leather_Secondary in the soles' off-white (HARDWARE)

1. Bake, cached in reference/game/workbench/build-aerobics-tex/bake.npz (redone when the workbench is newer, or with
   --rebake): texels, AO (mirrored halves occluding), and per leotard texel the distance and arc to the turned edge's
   fold, to the facing's raw edge and to the seams.
2. Folds: foldlib curves on the shell's left half, cached in folds.npz (traced again when bake.npz is newer, the
   trace settings change, or with --refold).
3. Compose height (mm), tone (sRGB grey), roughness, metalness and dye region per texel; --off= drops layers
   (weave, sparkle, wrinkles, folds, drag, cinch, band, twin, seams, pebble, badge) to find what draws a line.
4. Write projects/aerobics-leotard/art/textures/{BM,NM,PM,MSK}.png, art/material.json and
   projects/aerobics/review/texture-report.json; the preview albedo and normal and the nm_bands masks go to the cache
   folder. With --out=<dir> all of it goes to <dir> instead, for a preview. --as-built draws the preview albedo, and
   nothing else, as the built DDS reaches the game (texlib.preview_maps); without --out it replaces the cached preview,
   which the icon references and review renders read.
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
import foldlib as fl  # noqa: E402  (references/folds.md)
import texlib as tl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPTS = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in ARGS if a.startswith("--"))
OFF = set(filter(None, OPTS.get("off", "").split(",")))
OUT = Path(OPTS["out"]).resolve() if "out" in OPTS else None
PROJECT = ROOT / "projects/aerobics-leotard"
REVIEW = ROOT / "projects/aerobics/review"
CACHE = ROOT / "reference/game/workbench/build-aerobics-tex"
CC0 = ROOT / "reference/cc0"
WORKBENCH = Path(bpy.data.filepath)

SIZE, AO_SIZE, AO_DISTANCE, AO_SAMPLES = 2048, 2048, 0.03, 128   # AO 3 cm: skin-tight cloth [mine]
PIECES = ["AER_Leotard", "AER_Belt", "AER_Buckle", "AER_Slider"]   # the AER_Leotard collection
PI = {n: i for i, n in enumerate(PIECES)}
GROUPS = ["cloth", "vinyl", "hidden", "badge"]                     # uv_aerobics_leotard.GROUPS + the keeper face
                                                                   # (uv_aerobics_keeper.py, since 1.0.0.27)
G = {g: i for i, g in enumerate(GROUPS)}
SHELL, BAND, RIM, FACING = 1, 2, 3, 4                              # create_aerobics_leotard.REGION
CLOTH = (SHELL, BAND)
FACING_THICK = 2.0          # mm: the facing lies this far under the shell (create_aerobics_leotard TURN_THICK; 1.0 through 1.0.0.8)
FACING_THIN = (1.0, (980.0, 1020.0))   # mm: between the thighs the facing is 1 mm under the shell, eased up to
                                      # FACING_THICK between these heights (create_aerobics_leotard THIN_R, THIN_Z)
BELT_Z = (1190.0, 1215.0)   # mm, the belt's band (create_aerobics_belt.BELT_Z)
WAIST_SEAM_Z = (1185.0, 1220.0)   # a UV seam whose points all lie in this band is the waist cut under the belt
SEAM_KINDS = {1: "side", 2: "shoulder", 3: "gusset"}

# ----------------------------------------------------------------------------------------------- look
# Default dye colours, sRGB: the sheet's palette swatches for the leotard (#E22382) and the belt (#712D8E)
# (sampled 2026-11-22). Worn, the sheet's views read lighter (#E1487B, #774597) from the gloss, which the game's
# lighting adds by itself [mine until the user confirms].
TARGET = {"Cloth_Primary": (0.886, 0.137, 0.510), "Cloth_Secondary": (0.443, 0.176, 0.557)}
# The defaults the item ships with: the Heartwarder dye of the Faerun Colors mod (FaerunColors_a669cf0b, preset
# 2fed1fa7 DYE_FC_HeartWarder), the user, 2026-11-23: "I think I prefer that dye color scheme", "more of a pale
# pink". An item's default preset and a dye preset are the same Vector3Parameters, so these values make the
# undyed item look as it did with that dye on. --dye=sheet ships the solved swatches (1.0.0.1-1.0.0.9) instead.
DYE_FIXED = {"heartwarder": {"Cloth_Primary": [1.0, 0.5205047, 0.62460566],
                             "Cloth_Secondary": [1.0, 0.7387771, 0.7387771]},
             "sheet": None}[OPTS.get("dye", "heartwarder")]
# BM tones: near white for the hot pink, so its red doesn't clip in the dye solve (texturing.md); the vinyl lighter
# than its target so its dye stays under 1 [mine].
CLOTH_TONE, FACING_TONE, VINYL_TONE = 0.95, 0.93, 0.86
# The belt, buckle and slider in the shoes' white (the user, 2026-11-23: "change the color of the belt to match the
# same color as the shoes"): the high-tops' upper, Leather_Primary 1, 1, 1 (projects/aerobics-footwear/art/
# material.json) over its BM tone 0.97 (texture_aerobics_footwear.py, TONE["leather"]). The vinyl keeps its own
# gloss and pebble grain. It is keyed to the upper's channel, Leather_Primary, so a dye colours the belt and the
# shoes alike (the user: "make sure these components are keyed the same so that if a user dyes the top and then the
# bottom they are consistent"). --belt=heartwarder ships 1.0.0.10-1.0.0.11's pale pink belt in Cloth_Secondary
# (Heartwarder's over tone 0.86) instead.
BELT = OPTS.get("belt", "shoes")
SHOE_WHITE = dict(dye=[1.0, 1.0, 1.0], tone=0.97)
BELT_CHANNEL = "Leather_Primary" if BELT == "shoes" else "Cloth_Secondary"
if BELT == "shoes":
    VINYL_TONE = SHOE_WHITE["tone"]
elif BELT != "heartwarder":
    raise SystemExit(f"--belt={BELT}: expected shoes or heartwarder")
# The buckle's frame and the slider in the soles' off-white (the user, 2026-11-23: "color the belt buckle outer ring
# and the slider the same white as the shoe sole"): their own channel, Leather_Secondary, the soles' channel, so a
# dye that recolours the soles recolours them too. The soles' default dye is read from the footwear's material.json
# (0.9579, 0.9095, 0.817 since stage 6) over the cupsole's BM tone 0.96 (texture_aerobics_footwear.py,
# TONE["cupsole"]). The buckle's panel (region 2, the belt's face in its opening) stays with the belt.
# --hardware=belt keeps them in the belt's channel and colour.
HARDWARE = OPTS.get("hardware", "sole")
if HARDWARE not in ("sole", "belt"):
    raise SystemExit(f"--hardware={HARDWARE}: expected sole or belt")
SOLE = dict(tone=0.96, dye=json.loads((ROOT / "projects/aerobics-footwear/art/material.json")
                                      .read_text(encoding="utf-8"))["colors"]["Leather_Secondary"])
# Cloth 0.65: the user, 2026-11-23 ("I want it less shiny"; picked from review/gloss-candidates.png: 0.45, 0.57,
# 0.65, 0.75). 1.0.0.1-1.0.0.4 had 0.45 (Q7), facing 0.62, thread 0.60. The facing (the cloth's matt back) and the
# stitch thread keep their step above the cloth (+0.17, +0.15), so neither is glossier than it [mine].
# Vinyl 0.25 (belt, buckle and slider outer faces): the user, 2026-11-23 ("Perhaps make the belt shinier", then "let's
# try .25"; picked from review/belt-gloss-candidates.png: 0.45, 0.35, 0.25, 0.15). 1.0.0.1-1.0.0.5 had 0.45 [mine].
# The belt's inside (vinyl_back) stays matt [mine].
ROUGH = dict(cloth=0.65, facing=0.82, thread=0.80, vinyl=0.25, vinyl_back=0.60)
# --cloth-rough=<v> previews another leotard gloss; the facing and thread move with it. --vinyl-rough=<v> another
# belt, buckle and slider gloss (their outer faces; the belt's inside stays vinyl_back).
if "vinyl-rough" in OPTS:
    ROUGH["vinyl"] = float(OPTS["vinyl-rough"])
if "cloth-rough" in OPTS:
    _step = float(OPTS["cloth-rough"]) - ROUGH["cloth"]
    ROUGH.update(cloth=ROUGH["cloth"] + _step, facing=min(ROUGH["facing"] + _step, 1.0),
                 thread=min(ROUGH["thread"] + _step, 1.0))
BI_MM, SATIN_MM = 264.6, 263.2          # tile widths (art/source/cc0-materials.md)
WEAVE_TILT = 1.2                        # deg at the scan's own resolution (handbook 2026-11-22: 0.19 deg at 2,700/m)
# The leotard's fabric scan. 1.0.0.1-1.0.0.6: bi_stretch at its real size, whose weave is below a texel, so in game
# the cloth had no fabric texture and read as plastic (the user, 2026-11-23: "add some texturing to the leotard so it
# doesn't look like plastic"). Mods scale theirs up past real size: the Dolphin Shorts' knit is 5.8 deg of tilt
# (third-party-mod-study.md). Since 1.0.0.7: Poly Haven cotton_jersey (263.6 mm tile, loop rows 0.69 mm apart
# [measured]) at x3 (loops 2.1 mm), 6 deg (the Dolphin's 5.8), tone 2 % and roughness 0.05 per SD (Deathstalker's BM
# weave band is 2.0 %) [mine; the scale is the user's pick from review/knit-candidates.png, x2/x3/x4, 2026-11-23].
# The trial options override: --weave=jersey|bi --weave-scale=<x> --weave-tilt=<deg> --weave-tone=<per SD>
# --weave-rough=<per SD>. The old look is --weave=bi --weave-scale=1 --weave-tilt=1.2 --weave-tone=0.012
# --weave-rough=0.03.
WEAVES = {"bi": ("polyhaven_bi_stretch/bi_stretch", BI_MM), "jersey": ("polyhaven_cotton_jersey/cotton_jersey", 263.6)}
WEAVE = dict(scan=OPTS.get("weave", "jersey"), scale=float(OPTS.get("weave-scale", 3.0)),
             tilt=float(OPTS.get("weave-tilt", 6.0)), tone=float(OPTS.get("weave-tone", 0.02)),
             rough=float(OPTS.get("weave-rough", 0.05)))
SPARKLE = dict(share=0.025, rough=-0.10, tone=0.035)   # the sheet's fabric tile glints [mine]
# Wrinkles over the whole leotard (tl.drape_wrinkles): amp mm (95 % under it), lengths round and up the body, warp.
# The binding is stiffer: the share eases from `edge_share` at the fold to 1 over `edge_mm` of distance from it. By
# region tag (shell 1, band 0.35) it stepped along the band's zigzag triangle boundary: 5,321 stepped texels
# (2026-11-22). 1.0.0.1 had amp 2.6 mm, 120 x 55 mm, tuned to Shadowheart's leggings' fold tilt (3.7 deg front): in
# game the torso showed horizontal lumps ("extreme lumpiness in the abdominal area", the user, 2026-11-22; the
# mesh alone is smooth: review/abdomen-diagnosis.png). Her folds are on her legs, where the body bends; spandex
# stretched over the torso stays nearly smooth, and a glossy surface shows every undulation. So: faint and less
# banded [mine].
WRINKLES = dict(amp=0.5, along=100.0, across=70.0, warp=40.0, warp_scale=200.0, seed=301,
                edge_share=0.35, edge_mm=(6.0, 14.0), tone=(0.025, 0.035))
# Patterns computed from 3D position (wrinkles, cinch, drag) read tl.mirror_safe points, flat across x = 0 over this
# many mm, so they don't crease on the mirror line where the halves share texels (1.0.0.3) [mine].
MIRROR_BAND = 12.0
# Compression folds traced from the body's field (folds.md §5): OFF (use=False). The field's torso is under 0.02
# everywhere (median 0.005 overall, p90 0.073, p99 0.188; the crotch 0.14-0.17; handbook 2026-11-22), and the high-cut
# leg line leaves the hip crease bare. Traced at 48 or 40 mm, seed 0.05 or 0.04, the only curve was one 165-184 mm
# fold down the seat's centre line, where the cloth bridges the cleft and shouldn't fold, and paired with its own
# mirror it stepped (309 texels). The drag fan (DRAG) gives the groin and seat their folds instead. The tracing
# stays for a body or cut where the field reaches the cloth [mine].
FOLDS = dict(use=False, regions=[SHELL], spacing=40.0, seed=0.04, stop=0.012, full=0.11, depth=3.0, bias=0.5,
             tone=(0.03, 0.05), profile="soft", edge=4.0, jitter=(0.55, 1.15), wobble=4.0, taper=0.15)
FOLD_TRACE_KEYS = ("regions", "spacing", "seed", "stop", "edge", "taper", "profile")
# Drag folds fanning from the crotch up and out over the front and the seat (tl.fan_folds; the fan lies in the x-z
# plane, so one serves both), the back at `back` of the front's depth (Shadowheart's leggings fold about as much behind
# as in front), gone above `top_mm`. 1.0.0.1 had depth 4.5 mm (tuned with the wrinkles to Shadowheart's tilt); 2.0 in
# 1.0.0.2. OFF (use=False) since 1.0.0.3: in game on 1.0.0.2 the groin showed "odd patterns" and the seat "a line
# running vertically" (the user, 2026-11-22). Only this layer drew them (review/groin-seat-diagnosis.png: the mesh
# alone and the maps without it are smooth). Its folds made the V streaks over the groin, and its abs(x) met its own
# mirror on the shared UVs in a 7-9 deg crease down the seat's centre (tl.mirror_safe). The sheet's groin is smooth
# spandex, pulled taut [mine].
DRAG = dict(use=False, anchor_mm=(0.0, 0.0, 950.0), axis=(0.0, 1.0, 0.0), depth=2.0, spacing=44.0, r0=90.0, bend=0.3,
            length=110.0, start=(35.0, 70.0), warp=8.0, seed=311, side_mm=(-30.0, 30.0), back=0.7,
            top_mm=(1180.0, 1120.0), tone=(0.03, 0.04))
# The belt's cinch: gathers `spacing` mm apart round the waist, `depth` mm, from the belt's edge out to `reach` mm,
# each a different length (noise) [mine]. Softened in 1.0.0.4 at the user's request ("soften the gathers", 2026-11-22):
# 1.0.0.1-1.0.0.3 had depth 0.45, reach (4, 14), tone 0.03, which read as streaks along both belt edges in game.
CINCH = dict(spacing=11.0, depth=0.2, reach=(3.0, 9.0), seed=321, tone=0.015)
# The binding: over its facing the cloth is doubled with the elastic inside, `height` mm proud, easing down over
# `ease` mm where the facing's raw edge ends; the twin-needle coverstitch: rows at `rows` of the facing's depth
# (2 and 6 mm on the usual 8 mm facing: a 4 mm twin needle), `pitch` mm stitches of `width` mm thread [mine].
BAND_LOOK = dict(height=0.18, ease=0.7, tone=-0.015)
TWIN = dict(rows=(0.25, 0.75), pitch=2.6, width=0.45, height=0.06, hole=0.05, tone=-0.05, nominal=8.0)
# Seams: a groove `groove_w` mm wide and `groove_d` deep on the seam line, the allowance a ridge `ridge_h` high
# centred `ridge_at` mm toward the back, `ridge_w` wide [mine]. The line is the UV seam's edge path, which zigzags
# along the triangles (8 mm edges, so about a 16 mm period), Gaussian-smoothed along `smooth` mm and pressed back
# onto the shell. 1.0.0.1-1.0.0.7 smoothed 3 mm, which keeps about half of a 16 mm zigzag: in game "a slight zigzag
# seam running down both sides underneath the arms" (the user, 2026-11-23; review/side-seam-diagnosis.png: only this
# layer draws it). 10 mm keeps under 1 % of it [mine].
SEAM = dict(groove_w=0.45, groove_d=0.16, groove_tone=0.04, ridge_h=0.10, ridge_at=2.4, ridge_w=1.3,
            ridge_tone=0.01, smooth=float(OPTS.get("seam-smooth", 10.0)))   # --seam-smooth=<mm>: a trial
# Pebbled vinyl (the sheet's belt detail): cells about `cell` mm, domes `height` mm, grooves between them darker and
# a little rougher; the inside of the belt smooth and matt [mine].
PEBBLE = dict(cell=1.3, height=0.07, groove=0.22, tone=0.04, rough=0.05)
# the maker's badge on the back keeper (plan §27): finish A, the user 2026-11-29 ("go with A"), pressed in and a touch darker
# as Sock Hop's and Y2K's (shared/badge/README.md); the face nearly smooth, as A's preview showed it [mine]. A's preview
# (keeper-badge-finishes.png) drew the letters at 0.79 of the face; the game reads BM as linear (references/texturing.md
# §3), so 0.20 darker showed as 0.90 as built and the letters all but vanished. 0.40 shows as 0.79: 1 - 0.79 ** 2.2
BADGE_ART, BADGE_PX = ROOT / "shared/badge/badge-natural20.png", 40.0      # 57 x 23.5 mm at 40 px a mm
BADGE_ = dict(press=0.17, rough=0.14, darker=0.40, pebble=0.15)


def log(*a):
    print("OUT", *a, flush=True)


# ----------------------------------------------------------------------------------------------- bake

def split_spec(o):
    """uvlib.split_faces spec from the face order, as uv_aerobics_leotard.split_spec."""
    P = o.data.polygons
    nl = 0
    while nl < len(P) and P[nl].center.x > 0:
        nl += 1
    k = 0
    while (k < nl and nl + k < len(P) and len(P[k].vertices) == len(P[nl + k].vertices)
           and (Vector((-P[k].center.x, P[k].center.y, P[k].center.z)) - P[nl + k].center).length < 0.003):
        k += 1
    if nl == 0 or k < nl:
        return (0, 0)
    return nl if 2 * nl == len(P) else (nl, 2 * nl)


def edge_table(m):
    """Per edge: use count and its first and second face; and per (face, vertex) the face's loop there."""
    lt, ls = m["lt"], m["ls"]
    n_poly, n_e = len(ls), len(m["ev"])
    loops = np.repeat(ls, lt) + (np.arange(lt.sum()) - np.repeat(np.cumsum(lt) - lt, lt))
    poly_of = np.empty(len(m["lv"]), np.int64)
    poly_of[loops] = np.repeat(np.arange(n_poly), lt)
    e_of = m["le"]
    order = np.argsort(e_of, kind="stable")
    cnt = np.bincount(e_of, minlength=n_e)
    start = np.concatenate([[0], np.cumsum(cnt)[:-1]])
    first = np.full(n_e, -1, np.int64)
    second = np.full(n_e, -1, np.int64)
    first[cnt >= 1] = poly_of[order[start[cnt >= 1]]]
    second[cnt == 2] = poly_of[order[start[cnt == 2] + 1]]
    corner = {(int(poly_of[l_]), int(m["lv"][l_])): int(l_) for l_ in range(len(m["lv"]))}
    return cnt, first, second, corner


def leotard_lines(m):
    """The leotard's lines as vertex-pair lists: the turned edge's fold (shell or band against the rim), the facing's
    raw edge (its free edges) and the UV seams between cloth faces (the midline excluded)."""
    cnt, f1, f2, corner = edge_table(m)
    reg, ev, co, uv = m["region"], m["ev"], m["co"], m["uv"]
    fold, raw, seam = [], [], []
    for e in range(len(ev)):
        a, b = int(ev[e, 0]), int(ev[e, 1])
        if cnt[e] == 1:
            if reg[f1[e]] == FACING:
                raw.append((a, b))
            continue
        if cnt[e] != 2:
            continue
        r1, r2 = int(reg[f1[e]]), int(reg[f2[e]])
        if (r1 == RIM) != (r2 == RIM) and RIM in (r1, r2) and ({r1, r2} - {RIM}) <= set(CLOTH):
            fold.append((a, b))
        elif r1 in CLOTH and r2 in CLOTH and not (abs(co[a, 0]) < 1e-5 and abs(co[b, 0]) < 1e-5):
            p, q = int(f1[e]), int(f2[e])
            if any(np.abs(uv[corner[(p, v)]] - uv[corner[(q, v)]]).max() > 1e-6 for v in (a, b)):
                seam.append((a, b))
    return fold, raw, seam


def smooth_chain(pts, step=0.0005, sigma=0.003):
    """A polyline resampled every `step` m and Gaussian-smoothed along its length (sigma m), its ends held (point
    reflection), so a seam drawn along it doesn't zigzag with the triangle edges the UV seam follows."""
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    cum = np.concatenate([[0], np.cumsum(seg)])
    n = max(2, int(cum[-1] / step) + 1)
    s = np.linspace(0, cum[-1], n)
    q = np.stack([np.interp(s, cum, pts[:, k]) for k in range(3)], 1)
    k = int(3 * sigma / step)
    if n < 3 or k < 1:
        return q
    k = min(k, n - 2)
    x = np.arange(-k, k + 1) * step
    w = np.exp(-x * x / (2 * sigma * sigma))
    w /= w.sum()
    qq = np.concatenate([2 * q[0] - q[k:0:-1], q, 2 * q[-1] - q[-2:-k - 2:-1]])
    return np.stack([np.convolve(qq[:, j], w, mode="valid") for j in range(3)], 1)


def polyline_samples(polys, labels, step=0.00025):
    """Dense samples along explicit polylines (point arrays): positions, arc length, tangents, sample id, chain id;
    with the per-chain labels."""
    P, S, T, C = [], [], [], []
    for cid, pts in enumerate(polys):
        seg = np.diff(pts, axis=0)
        ln = np.linalg.norm(seg, axis=1)
        cum = np.concatenate([[0], np.cumsum(ln)])
        n = max(2, int(cum[-1] / step) + 1)
        s = np.linspace(0, cum[-1], n)
        i = np.clip(np.searchsorted(cum, s, side="right") - 1, 0, len(seg) - 1)
        t = ((s - cum[i]) / np.maximum(ln[i], 1e-12))[:, None]
        P.append(pts[i] + seg[i] * t)
        S.append(s)
        T.append(seg[i] / np.maximum(ln[i], 1e-12)[:, None])
        C.append(np.full(n, cid))
    P, S, T, C = (np.concatenate(x) for x in (P, S, T, C))
    return (P, S, T, np.arange(len(P)), C), np.asarray(labels)[C]


def bake():
    t0 = time.time()
    objs = [bpy.data.objects[n] for n in PIECES]
    coll = {o.name for o in bpy.data.collections["AER_Leotard"].objects if o.type == "MESH"}
    if coll != set(PIECES):
        raise RuntimeError(f"the AER_Leotard collection holds {sorted(coll)}, this script {PIECES}")
    specs = {o.name: split_spec(o) for o in objs}
    meshes = [tl.mesh_arrays(o, {"group": "AER_UVGroup", "region": "AER_Region"}, split=specs[o.name]) for o in objs]
    log("split specs", specs)
    tex = tl.bake_texels(meshes, SIZE)
    idx, piece, face, P, N = tex["idx"], tex["piece"], tex["face"], tex["P"], tex["N"]
    n = len(idx)
    log(f"{n} texels covered ({100 * n / SIZE ** 2:.1f}%), {time.time() - t0:.0f} s")
    group = np.zeros(n, np.uint8)
    region = np.zeros(n, np.uint8)
    for p, m in enumerate(meshes):
        sel = np.flatnonzero(piece == p)
        group[sel] = m["group"][face[sel]]
        region[sel] = m["region"][face[sel]]

    m = meshes[PI["AER_Leotard"]]
    fold, raw, seam = leotard_lines(m)
    meta = {"split": specs, "lines": {"fold_edges": len(fold), "raw_edges": len(raw), "seam_edges": len(seam)}}
    L = np.flatnonzero((piece == PI["AER_Leotard"]) & np.isin(region, CLOTH))
    arrays = {"L_i": L.astype(np.int32)}
    # the turned edge's fold line: distance, arc and chain
    fchains = [m["co"][c] for c in tl.chains(fold) if len(c) > 1]
    samp, lab = polyline_samples(fchains, np.arange(len(fchains)))
    d, s, j = tl.kd_query(samp, P[L])
    arrays["fold_d"], arrays["fold_s"] = (d * 1000).astype(np.float32), (s * 1000).astype(np.float32)
    arrays["fold_c"] = lab[j.astype(np.int64)].astype(np.int16)
    meta["fold_chains"] = [round(float(np.linalg.norm(np.diff(c, axis=0), axis=1).sum() * 1000), 1) for c in fchains]
    # the facing's raw edge
    rchains = [m["co"][c] for c in tl.chains(raw) if len(c) > 1]
    samp, _ = polyline_samples(rchains, np.arange(len(rchains)))
    d, _, _ = tl.kd_query(samp, P[L])
    arrays["raw_d"] = (d * 1000).astype(np.float32)
    meta["raw_chains"] = [round(float(np.linalg.norm(np.diff(c, axis=0), axis=1).sum() * 1000), 1) for c in rchains]
    # the seams: smoothed chains, classified by height; the waist cut under the belt is left out
    keep = np.isin(m["region"][m["tp"]], CLOTH)                   # the outer cloth only, not the facing 1 mm under it
    shell_tree = BVHTree.FromPolygons([tuple(v) for v in m["co"]], m["lv"][m["tl"][keep]].tolist())
    schains, kinds, table = [], [], []
    for c in tl.chains(seam, split_junctions=True):     # the waist cut crosses the side seams
        pts = m["co"][c]
        if len(pts) < 2:
            continue
        zmm = pts[:, 2] * 1000
        kind = 0 if (zmm.min() > WAIST_SEAM_Z[0] and zmm.max() < WAIST_SEAM_Z[1]) else \
            2 if zmm.mean() > 1420 else 3 if zmm.mean() < 1000 else 1
        table.append(dict(kind=SEAM_KINDS.get(kind, "waist (not drawn)"), edges=len(pts) - 1,
                          length_mm=round(float(np.linalg.norm(np.diff(pts, axis=0), axis=1).sum() * 1000), 1),
                          z_mm=[round(float(zmm.min()), 1), round(float(zmm.max()), 1)]))
        if kind:
            line = smooth_chain(pts, sigma=SEAM["smooth"] / 1000)
            line = np.array([shell_tree.find_nearest(Vector(q))[0] for q in line])   # back onto the cloth
            # how far the edge path zigzags off the drawn line, and how much the drawn line still wobbles: its p95
            # distance from a 25 mm smoothing of itself, 15 mm clear of its ends
            dist_ = [np.min(np.linalg.norm(line - v, axis=1)) for v in pts]
            calm = smooth_chain(line, sigma=0.025)
            arc_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
            mid_ = (arc_ > 0.015) & (arc_ < arc_[-1] - 0.015)
            wob_ = [np.min(np.linalg.norm(calm - v, axis=1)) for v in line[mid_]]
            table[-1].update(edge_path_off_line_mm=round(float(np.max(dist_)) * 1000, 2),
                             line_wobble_mm_p95=round(float(np.percentile(wob_, 95)) * 1000, 2) if wob_ else None)
            schains.append(line)
            kinds.append(kind)
    meta["seam_chains"] = table
    samp, lab = polyline_samples(schains, kinds)
    d, s, j = tl.kd_query(samp, P[L])
    j = j.astype(np.int64)
    side = np.sign(P[L, 1] - samp[0][j, 1])                     # +1 in front of the line, -1 behind it
    arrays["seam_d"] = (d * 1000 * np.where(side < 0, -1, 1)).astype(np.float32)   # signed: < 0 toward the back
    arrays["seam_k"] = lab[j].astype(np.int8)
    log(f"lines: {len(fchains)} fold chains, {len(rchains)} raw-edge chains, seams {table}, {time.time() - t0:.0f} s")

    # the belt: distance to its outer face's edges (where the vinyl group meets the inside)
    bm_ = meshes[PI["AER_Belt"]]
    cnt, f1, f2, _ = edge_table(bm_)
    bedges = [(int(bm_["ev"][e, 0]), int(bm_["ev"][e, 1])) for e in range(len(bm_["ev"]))
              if cnt[e] == 1 or (cnt[e] == 2 and bm_["group"][f1[e]] != bm_["group"][f2[e]])]
    B = np.flatnonzero(piece == PI["AER_Belt"])
    bchains = [bm_["co"][c] for c in tl.chains(bedges) if len(c) > 1]
    samp, _ = polyline_samples(bchains, np.zeros(len(bchains), np.int64))
    meta["belt_edge_chains"] = len(bchains)
    d, _, _ = tl.kd_query(samp, P[B])
    arrays["B_i"], arrays["belt_d"] = B.astype(np.int32), (d * 1000).astype(np.float32)

    log(f"bake ambient occlusion at {AO_SIZE}, {AO_SAMPLES} samples, distance {AO_DISTANCE} m, mirrored halves occluding")
    ao_img = tl.bake_ao(meshes, AO_SIZE, AO_DISTANCE, AO_SAMPLES, "AER_LeotardTexBake", occlude_mirrored=True)
    log(f"  ao done {time.time() - t0:.0f} s")
    CACHE.mkdir(parents=True, exist_ok=True)
    np.savez(CACHE / "bake.npz", idx=idx.astype(np.int32), P=P.astype(np.float32), N=N.astype(np.float16),
             piece=piece.astype(np.uint8), group=group, region=region, ao_img=ao_img.astype(np.float16),
             meta=json.dumps(meta), **arrays)
    log(f"cached {CACHE / 'bake.npz'} {time.time() - t0:.0f} s")


def load_bake():
    cache = CACHE / "bake.npz"
    if "rebake" in OPTS or not cache.is_file() or cache.stat().st_mtime < WORKBENCH.stat().st_mtime:
        bake()
    z = np.load(cache)
    return {k: z[k] for k in z.files}


# ----------------------------------------------------------------------------------------------- folds
# As tools/texture_dorothy_outfit.py (fold_curves, curve_samples, pair_fields, bake_folds, load_folds), for one piece.

def fold_curves(obj, cfg, field):
    """foldlib curves on the piece's left half (its cfg regions), stopping `edge` mm from the free edges of those
    regions (the binding), mirrored to the right half."""
    from collections import defaultdict
    from mathutils.bvhtree import BVHTree
    from mathutils.kdtree import KDTree
    me = obj.data
    W = obj.matrix_world
    V = [W @ v.co for v in me.vertices]
    reg = np.zeros(len(me.polygons), np.int32)
    me.attributes["AER_Region"].data.foreach_get("value", reg)
    keep = [f for f in me.polygons if reg[f.index] in cfg["regions"] and (W @ f.center).x > 0]
    bvh = BVHTree.FromPolygons(V, [tuple(f.vertices) for f in keep], all_triangles=False)
    uses = defaultdict(int)
    for f in keep:
        for e in f.edge_keys:
            uses[e] += 1
    edge_pts = []
    for (a, b), k in uses.items():
        pa, pb = V[a], V[b]
        if k != 1 or (abs(pa.x) < 1e-5 and abs(pb.x) < 1e-5):      # the mirror line is not an edge
            continue
        n = max(1, int((pb - pa).length / 0.001))
        edge_pts += [pa.lerp(pb, i / n) for i in range(n + 1)]
    ekd = KDTree(max(1, len(edge_pts)))
    for i, q in enumerate(edge_pts):
        ekd.insert(q, i)
    ekd.balance()
    sp = cfg["spacing"] / 1000
    edge = cfg.get("edge", 0.5 * cfg["spacing"]) / 1000
    allowed = (lambda q: q.x >= 0 and ekd.find(q)[2] >= edge) if edge_pts else (lambda q: q.x >= 0)
    seeds = [V[i] for i in sorted({i for f in keep for i in f.vertices})]
    curves = fl.trace(bvh, lambda q, n: field.sample(q, n, side=1), seeds, sp, cfg["seed"], cfg["stop"],
                      allowed=allowed)
    return curves + fl.mirror_curves(curves)


def curve_samples(curves, step=0.00025, taper=0.3):
    """Dense samples along fold curves: position, arc length (m), tangent, compression, end taper, curve."""
    P, S, T, Cm, Tp, K = [], [], [], [], [], []
    for k, curve in enumerate(curves):
        pts = np.array([tuple(q) for q, _ in curve], np.float64)
        cs = np.array([c for _, c in curve], np.float64)
        seg = np.diff(pts, axis=0)
        ln = np.linalg.norm(seg, axis=1)
        cum = np.concatenate([[0], np.cumsum(ln)])
        n = max(2, int(cum[-1] / step) + 1)
        s = np.linspace(0, cum[-1], n)
        i = np.clip(np.searchsorted(cum, s, side="right") - 1, 0, len(seg) - 1)
        t = (s - cum[i]) / np.maximum(ln[i], 1e-12)
        P.append(pts[i] + seg[i] * t[:, None])
        S.append(s)
        T.append(seg[i] / np.maximum(ln[i], 1e-12)[:, None])
        Cm.append(cs[i] + (cs[i + 1] - cs[i]) * t)
        e = np.clip(np.minimum(s, cum[-1] - s) / (taper * max(cum[-1], 1e-9)), 0, 1)
        Tp.append(e * e * (3 - 2 * e))
        K.append(np.full(n, k))
    return [np.concatenate(x) for x in (P, S, T, Cm, Tp, K)]


def pair_fields(SP, SK, SC, ST, Q, kA, reach, twin, sigma=0.010, step=8, chunk=40000):
    """Per point Q (m) with nearest curve kA: that curve's compression and end taper averaged along it (Gaussian,
    sigma m, round the nearest point), and the distance (m) to the nearest other curve (not kA, nor its mirror
    twin[kA]); inf where none lies within `reach` m. texture_dorothy_outfit.pair_fields."""
    n = len(Q)
    cA, tA = np.zeros(n, np.float32), np.zeros(n, np.float32)
    d2 = np.full(n, np.inf)
    Q = Q.astype(np.float32)
    for kc in np.unique(SK):
        m = np.flatnonzero(SK == kc)
        m = np.concatenate([m[::step], m[-1:]])
        cp = SP[m].astype(np.float32)
        cv, tv = SC[m].astype(np.float32), ST[m].astype(np.float32)
        lo, hi = cp.min(0) - reach, cp.max(0) + reach
        ii = np.flatnonzero(np.all((Q >= lo) & (Q <= hi), axis=1) & ((kA == kc) | (twin[kA] != kc)))
        for a in range(0, len(ii), chunk):
            b = ii[a:a + chunk]
            dd = ((Q[b, None, :] - cp[None]) ** 2).sum(2)
            dmin = dd.min(1)
            own = kA[b] == kc
            if own.any():
                w = np.exp(-(dd[own] - dmin[own, None]) / (2 * sigma * sigma))
                ws = w.sum(1)
                cA[b[own]], tA[b[own]] = (w * cv).sum(1) / ws, (w * tv).sum(1) / ws
            d2[b[~own]] = np.minimum(d2[b[~own]], np.sqrt(dmin[~own]))
    return cA, tA, d2


def bake_folds(d):
    t0 = time.time()
    body, rig = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"], bpy.data.objects["Armature"]
    field = fl.body_field(body, rig)
    log(f"fold field {time.time() - t0:.0f} s")
    P, piece, region = d["P"].astype(np.float64), d["piece"], d["region"]
    cfg = FOLDS
    curves = fold_curves(bpy.data.objects["AER_Leotard"], cfg, field)
    meta = {"config": {key: cfg.get(key) for key in FOLD_TRACE_KEYS},
            "curves": [round(sum((b[0] - a[0]).length for a, b in zip(c, c[1:])) * 1000) for c in curves],
            "curve_mid_mm": [[round(float(v) * 1000) for v in c[len(c) // 2][0]] for c in curves]}
    sel = np.flatnonzero((piece == PI["AER_Leotard"]) & np.isin(region, cfg["regions"]))
    arrays = {}
    if curves:
        SP, SS, ST, SC, STp, SK = curve_samples(curves, taper=cfg.get("taper", 0.3))
        cell = 2 * cfg["spacing"] / 1000
        near = set()
        for key in map(tuple, np.unique(np.floor(SP / cell).astype(np.int64), axis=0).tolist()):
            near.update((key[0] + a, key[1] + b, key[2] + c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1))
        tk = np.floor(P[sel] / cell).astype(np.int64)
        sel = sel[np.array([tuple(q) in near for q in tk.tolist()], bool)]
        dist, s, j = tl.kd_query((SP, SS, ST, np.arange(len(SP)), SK), P[sel])
        j = j.astype(np.int64)
        n_c = len(curves)
        twin = np.array([(c_ + n_c // 2) % n_c for c_ in range(n_c)], np.int64)
        cA, tA, d2 = pair_fields(SP, SK, SC, STp, P[sel], SK[j], 2 * cfg["spacing"] / 1000, twin)
        arrays.update(crease_i=sel.astype(np.int32), crease_d=(dist * 1000).astype(np.float32),
                      crease_c=cA.astype(np.float32), crease_t=tA.astype(np.float32), crease_k=SK[j].astype(np.int16),
                      crease_d2=np.minimum(d2 * 1000, 1e6).astype(np.float32))
    else:
        z = np.zeros(0, np.float32)
        arrays.update(crease_i=np.zeros(0, np.int32), crease_d=z, crease_c=z, crease_t=z, crease_k=np.zeros(0, np.int16), crease_d2=z)
    np.savez(CACHE / "folds.npz", crease_meta=json.dumps(meta), **arrays)
    log(f"folds: {len(curves)} curves {meta['curves']} mm, mid points {meta['curve_mid_mm']}, "
        f"{len(arrays['crease_i'])} texels near, {time.time() - t0:.0f} s")


def load_folds(d):
    cache = CACHE / "folds.npz"
    want = {key: FOLDS.get(key) for key in FOLD_TRACE_KEYS}
    fresh = cache.is_file() and cache.stat().st_mtime >= (CACHE / "bake.npz").stat().st_mtime
    if fresh:
        z = np.load(cache)
        fresh = "crease_meta" in z.files and json.loads(str(z["crease_meta"]))["config"] == want
    if "refold" in OPTS or not fresh:
        bake_folds(d)
    z = np.load(cache)
    return {k: z[k] for k in z.files}


# --------------------------------------------------------------------------------------------- compose

def worley(p, cell, seed):
    """Distances (same units as p) to the nearest and second-nearest of one jittered point per `cell` cube."""
    g = np.floor(p / cell).astype(np.int64)
    f1 = np.full(len(p), np.inf, np.float32)
    f2 = np.full(len(p), np.inf, np.float32)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                c = g + np.array([dx, dy, dz])
                cu = c.astype(np.uint64)
                h = (cu[:, 0] * np.uint64(73856093)) ^ (cu[:, 1] * np.uint64(19349663)) ^ \
                    (cu[:, 2] * np.uint64(83492791)) ^ np.uint64(seed)
                rnd = []
                for k in (0x9E3779B97F4A7C15, 0xBF58476D1CE4E5B9, 0x94D049BB133111EB):   # splitmix-style mixing
                    v = h * np.uint64(k)
                    v ^= v >> np.uint64(31)
                    v *= np.uint64(0xD6E8FEB86659FD93)
                    rnd.append((v >> np.uint64(40)).astype(np.float64) / 2.0 ** 24)
                q = (c + 0.15 + 0.7 * np.stack(rnd, 1)) * cell
                dd = np.linalg.norm(p - q, axis=1).astype(np.float32)
                f2 = np.where(dd < f1, f1, np.minimum(f2, dd))
                f1 = np.minimum(f1, dd)
    return f1, f2


def compose(d, meta):
    t0 = time.time()
    rep = {"off": sorted(OFF)}
    idx = d["idx"].astype(np.int64)
    n = len(idx)
    row, col = idx // SIZE, idx % SIZE
    P = d["P"].astype(np.float64)
    Pm = (P * 1000).astype(np.float32)
    Nn = d["N"].astype(np.float32)
    piece, group, region = d["piece"], d["group"], d["region"]
    uvrep = json.loads((REVIEW / "stage5-uv.json").read_text(encoding="utf-8"))["groups"]
    tpmm = np.array([uvrep[g]["texels_per_m"] / 1000 for g in GROUPS], np.float32)[group]
    umm, vmm = col / tpmm, row / tpmm
    ao = tl.sample_ao(d["ao_img"].astype(np.float32), idx, SIZE)

    H = np.zeros(n, np.float32)
    tone = np.full(n, CLOTH_TONE, np.float32)
    rough = np.full(n, ROUGH["cloth"], np.float32)
    metal = np.zeros(n, np.float32)
    dye = np.full(n, "Cloth_Primary", object)
    thread = np.zeros(n, np.float32)
    hole = np.zeros(n, np.float32)
    layers = {}                                   # per-layer height, for the report

    def add(name, sel, h):
        if name in OFF:
            return False
        H[sel] += h
        layers.setdefault(name, []).append(np.asarray(h, np.float32))
        return True

    def on(name, *regions):
        m_ = piece == PI[name]
        return np.flatnonzero(m_ & np.isin(region, regions)) if regions else np.flatnonzero(m_)

    def src(path, blur, lum=False):
        img = tl.load_png(path)
        a = img[..., :3].mean(axis=2) if lum else img[..., 0]
        a = tl.box_blur(a - a.mean(), blur)
        return (a / max(float(a.std()), 1e-6)).astype(np.float32)

    def at(img, tile_mm, sel):
        k = img.shape[1] / tile_mm
        return tl.bilinear(img, umm[sel] * k, vmm[sel] * k).astype(np.float32)

    def toned(sel, h, scale, lift_sink):
        rel = h / max(scale, 1e-6)
        tone[sel] *= 1 + lift_sink[0] * np.clip(rel, 0, 1) - lift_sink[1] * np.clip(-rel, 0, 1)

    # ================================================================= leotard cloth: weave, roughness, sparkle
    C = on("AER_Leotard", SHELL, BAND, RIM)
    F = on("AER_Leotard", FACING)
    LT = np.concatenate([C, F])
    stem, tile_mm = WEAVES[WEAVE["scan"]]
    tile_mm *= WEAVE["scale"]
    wh = src(CC0 / f"{stem}_disp_2k.png", 1)
    wd = src(CC0 / f"{stem}_diff_2k.jpg", 1, lum=True)
    wr = src(CC0 / f"{stem}_rough_2k.jpg", 1)
    amp = tl.tile_slope_amplitude(wh, tile_mm, WEAVE["tilt"])
    if "weave" not in OFF:
        add("weave", LT, amp * at(wh, tile_mm, LT))
        tone[LT] *= 1 + WEAVE["tone"] * at(wd, tile_mm, LT)
        rough[LT] += WEAVE["rough"] * np.clip(at(wr, tile_mm, LT), -2, 2)
    del wh, wd, wr
    tone[C] *= 1 + 0.010 * tl.fbm(Pm[C], 25.0, 2, 331)              # a faint unevenness in the dyeing [mine]
    tone[F] = FACING_TONE * (1 + 0.010 * tl.fbm(Pm[F], 25.0, 2, 332))  # the facing: the cloth's matt back
    rough[F] = ROUGH["facing"] + (rough[F] - ROUGH["cloth"])
    rep["weave"] = dict(WEAVE, tile_mm=round(tile_mm, 1), amplitude_mm_per_sd=round(float(amp), 4), texels=len(LT))
    if "sparkle" not in OFF:
        rng = np.random.default_rng(341)
        sp_ = C[rng.random(len(C)) < SPARKLE["share"]]
        rough[sp_] += SPARKLE["rough"]
        tone[sp_] *= 1 + SPARKLE["tone"]
        rep["sparkle_texels"] = len(sp_)

    # ================================================================= the binding and its twin-needle rows
    Li = d["L_i"].astype(np.int64)
    fd, fs, fc, rd = d["fold_d"], d["fold_s"], d["fold_c"].astype(np.int64), d["raw_d"]
    thick = FACING_THIN[0] + (FACING_THICK - FACING_THIN[0]) * tl.smoothstep(*FACING_THIN[1], d["P"][Li, 2] * 1000)
    rdf = np.sqrt(np.maximum(rd * rd - thick ** 2, 0))                    # along the cloth, not through it
    # the facing's local depth: the least fold + raw distance along each 2 mm of the fold line (exact over the facing,
    # larger beyond it), so the narrow gusset's shallower facing is found too
    near = fd < 14
    key = fc[near] * 100000 + np.floor(fs[near] / 2.0).astype(np.int64)
    uk, inv = np.unique(key, return_inverse=True)
    dmin = np.full(len(uk), np.inf)
    np.minimum.at(dmin, inv, (fd[near] + rdf[near]).astype(np.float64))
    depth = np.full(len(Li), np.inf, np.float32)
    depth[near] = dmin[inv]
    depth = np.minimum(depth, 9.0)
    over = 1 - tl.smoothstep(-BAND_LOOK["ease"], BAND_LOOK["ease"], fd - depth)     # 1 over the facing
    # The rise fades out over the last 1.5 mm to the fold, as the seams do: the rim carries no band field, and a rise
    # that stopped dead at the fold stepped 0.18 mm into the rim (under the check's 45 deg until the x3 jersey knit
    # added its own slope: 9 texels at the neckline and front armhole, 2026-11-23, --debug-steps).
    rise = over * tl.smoothstep(0.2, 1.5, fd)
    if add("band", Li, BAND_LOOK["height"] * rise):
        tone[Li] *= 1 + BAND_LOOK["tone"] * over
    rep["facing_depth_mm"] = dict(p5=round(float(np.percentile(depth[near & (fd < 3)], 5)), 2),
                                  median=round(float(np.median(depth[near & (fd < 3)])), 2))
    if "twin" not in OFF:
        dn = fd * TWIN["nominal"] / np.maximum(depth, 1.0)                 # rows at fractions of the local depth
        for r_ in TWIN["rows"]:
            t_, h_ = tl.stitch(dn, fs, r_ * TWIN["nominal"], TWIN["pitch"], TWIN["width"])
            t_ = np.where(fd < depth + 1.0, t_, 0)
            thread[Li] = np.maximum(thread[Li], t_)
            hole[Li] = np.maximum(hole[Li], np.where(fd < depth + 1.0, h_, 0))

    # ================================================================= seams: side, shoulder, gusset
    sd, sk = d["seam_d"], d["seam_k"]
    ad = np.abs(sd)
    # both fade out over the last 1.5 mm to the turned edge's fold: the rim carries no seam field, and a groove that
    # stopped dead there stepped (18 texels at the underarm, the leg opening, the strap edges and the gusset)
    end = tl.smoothstep(0.2, 1.5, fd)
    groove = np.exp(-(ad / SEAM["groove_w"]) ** 2) * end
    ridge = np.exp(-((-sd - SEAM["ridge_at"]) / SEAM["ridge_w"]) ** 2) * end      # toward the back (sd < 0)
    if add("seams", Li, SEAM["ridge_h"] * ridge - SEAM["groove_d"] * groove):
        tone[Li] *= 1 - SEAM["groove_tone"] * groove + SEAM["ridge_tone"] * ridge
    rep["seams"] = {SEAM_KINDS[k_]: int(((sk == k_) & (ad < 3)).sum()) for k_ in SEAM_KINDS}

    # ================================================================= folds (FOLDS, folds.md §5)
    meta_f = json.loads(str(d["crease_meta"]))
    sel = d["crease_i"].astype(np.int64)
    cfg = FOLDS
    rep["folds"] = dict(curves=len(meta_f["curves"]), length_mm=int(sum(meta_f["curves"])), texels_near=len(sel))
    if len(sel) and cfg["use"] and "folds" not in OFF:
        n_half = max(1, len(meta_f["curves"]) // 2)
        jit = np.random.default_rng(351).uniform(*cfg["jitter"], n_half).astype(np.float32)
        along = np.clip(1 + 0.3 * tl.fbm(Pm[sel], 40.0, 2, 352), 0.4, 1.4)
        a = (cfg["depth"] * tl.smoothstep(cfg["stop"], cfg["full"], d["crease_c"]) * d["crease_t"] * along
             * jit[d["crease_k"].astype(np.int64) % n_half]).astype(np.float32)
        # fade toward the binding: its doubled cloth doesn't fold (folds.md, pitfalls)
        pos = np.full(n, -1, np.int64)
        pos[Li] = np.arange(len(Li))
        fdl = fd[pos[sel]]
        a *= tl.smoothstep(9.0, 16.0, fdl)
        wob = cfg["wobble"] * tl.fbm(Pm[sel], 30.0, 2, 353)
        sig = max(cfg["spacing"] / 4, 3.0)
        abar = tl.smooth3d(Pm[sel], a, cell=sig / 2, sigma=sig)
        h = fl.fold_heights(np.abs(d["crease_d"] + wob), np.abs(d["crease_d2"] + wob), a, abar, cfg["spacing"],
                            cfg["bias"], soft=cfg["profile"] == "soft").astype(np.float32)
        add("folds", sel, h)
        rel = h / cfg["depth"]
        lift, sink = cfg["tone"]
        tone[sel] *= 1 + lift * np.clip(rel, 0, None) / (1 - cfg["bias"]) - sink * np.clip(-rel, 0, None) / cfg["bias"]
        rep["folds"]["height_mm_p5_p95"] = [round(float(np.percentile(h, q)), 2) for q in (5, 95)]

    # ================================================================= drag fan from the crotch (DRAG)
    gc = DRAG
    gs = on("AER_Leotard", SHELL, BAND)
    gf = (gc["back"] + (1 - gc["back"]) * tl.smoothstep(*gc["side_mm"], Pm[gs, 1])) * tl.smoothstep(*gc["top_mm"], Pm[gs, 2])
    gs, gf = gs[gf > 0], gf[gf > 0]
    if len(gs) and gc["use"]:
        gq = tl.mirror_safe(Pm[gs], MIRROR_BAND)                      # one fan per side, flat across the mirror
        pos = np.full(n, -1, np.int64)
        pos[Li] = np.arange(len(Li))
        gf *= tl.smoothstep(6.0, 14.0, fd[pos[gs]])                   # not on the binding
        gr = tl.fan_folds(gq, gc["anchor_mm"], gc["axis"], gc["depth"], gc["spacing"], gc["r0"], gc["bend"],
                          gc["length"], gc["start"], gc["warp"], gc["seed"]) * gf
        if add("drag", gs, gr):
            toned(gs, gr, 0.5 * gc["depth"], gc["tone"])
        rep["drag"] = dict(texels=int((gf > 0.05).sum()), height_mm_p5_p95=[round(float(np.percentile(gr, q)), 2)
                                                                           for q in (5, 95)])

    # ================================================================= wrinkles everywhere (WRINKLES)
    wc = WRINKLES
    ws = on("AER_Leotard", SHELL, BAND, RIM)
    share = np.full(len(ws), wc["edge_share"], np.float32)                 # the rim: as the binding at the fold
    pos = np.full(n, -1, np.int64)
    pos[Li] = np.arange(len(Li))
    k = pos[ws] >= 0
    share[k] = wc["edge_share"] + (1 - wc["edge_share"]) * tl.smoothstep(*wc["edge_mm"], fd[pos[ws[k]]])
    wrk = tl.drape_wrinkles(tl.mirror_safe(Pm[ws], MIRROR_BAND), wc["amp"], wc["along"], wc["across"], wc["warp"],
                            wc["warp_scale"], wc["seed"])
    wrk = (wrk * share).astype(np.float32)
    if add("wrinkles", ws, wrk):
        toned(ws, wrk, wc["amp"], wc["tone"])
    rep["wrinkles"] = dict(texels=len(ws), height_mm_p5_p95=[round(float(np.percentile(wrk, q)), 2) for q in (5, 95)])

    # ================================================================= the belt's cinch (CINCH)
    cs_ = on("AER_Leotard", SHELL, BAND)
    z = Pm[cs_, 2]
    dz = np.where(z > BELT_Z[1], z - BELT_Z[1], np.where(z < BELT_Z[0], BELT_Z[0] - z, 0.0))
    cq = tl.mirror_safe(Pm[cs_], MIRROR_BAND)
    env = (1 - tl.smoothstep(*CINCH["reach"], dz * np.clip(1 + 0.5 * tl.fbm(cq, 25.0, 2, CINCH["seed"]), 0.3, 1.7)))
    env *= tl.smoothstep(1100.0, 1150.0, z) * tl.smoothstep(1300.0, 1260.0, z)
    k = env > 0.01
    cs_, env, cq = cs_[k], env[k], cq[k]
    if len(cs_):
        ring = Pm[on("AER_Leotard", SHELL, BAND)]
        band = np.abs(ring[:, 2] - 1202.5) < 15
        yc = 0.5 * (ring[band, 1].max() + ring[band, 1].min())
        r = np.hypot(cq[:, 0], cq[:, 1] - yc)
        arc = np.arctan2(cq[:, 0], cq[:, 1] - yc) * r                 # flat across the mirror, front and back
        ph = arc / CINCH["spacing"] + 0.35 * tl.fbm(cq * np.array([1, 1, 0.2], np.float32), 30.0, 2, CINCH["seed"] + 1)
        cr = (0.5 * CINCH["depth"] * np.cos(2 * np.pi * ph) * env).astype(np.float32)
        if add("cinch", cs_, cr):
            toned(cs_, cr, 0.5 * CINCH["depth"], (CINCH["tone"], CINCH["tone"]))
        rep["cinch"] = dict(texels=len(cs_), waist_centre_y_mm=round(float(yc), 1))

    # ================================================================= belt, buckle, slider: pebbled vinyl
    V = np.concatenate([on("AER_Belt"), on("AER_Buckle"), on("AER_Slider")])
    dye[V] = BELT_CHANNEL
    tone[V] = VINYL_TONE
    if HARDWARE == "sole":
        hw = np.concatenate([on("AER_Buckle", 1), on("AER_Slider")])   # the buckle's frame and the slider
        dye[hw] = "Leather_Secondary"
        tone[hw] = SOLE["tone"]
        rep["hardware"] = dict(look="sole", texels=len(hw), tone=SOLE["tone"], dye=SOLE["dye"])
    rough[V] = ROUGH["vinyl"]
    f1, f2 = worley(Pm[V], PEBBLE["cell"], 361)
    edge = (f2 - f1) / PEBBLE["cell"]
    dome = tl.smoothstep(0.0, PEBBLE["groove"], edge)
    inside = group[V] == G["hidden"]
    pv = np.where(inside, 0.15, 1.0)                                   # the inside of the belt: nearly smooth
    pv[group[V] == G["badge"]] = BADGE_["pebble"]                      # the keeper's face, for the badge
    if add("pebble", V, (PEBBLE["height"] * pv * (dome - 0.5)).astype(np.float32)):
        tone[V] *= 1 - PEBBLE["tone"] * pv * (1 - dome)
        rough[V] += PEBBLE["rough"] * pv * (1 - dome)
    tone[V] *= 1 + 0.015 * tl.fbm(Pm[V], 20.0, 2, 362)
    rough[V[inside]] = ROUGH["vinyl_back"]
    bi, bd = d["B_i"].astype(np.int64), d["belt_d"]
    tone[bi] *= 1 - 0.04 * (1 - tl.smoothstep(0.0, 0.8, bd))           # the cut edges a little darker [mine]
    rep["vinyl"] = dict(texels=len(V), inside=int(inside.sum()))
    # the maker's badge, pressed into the keeper's outer face (AER_Region 2): in the face's own frame, X along it from the
    # wearer's left to her right as seen from behind in game (towards -x: the workbench is mirror-handed, as Sock Hop's
    # and Mosh Pit's belts), Y up the face; the face curves 0.04 mm off its chord over 30 mm, so the frame is flat
    K = on("AER_Slider", 2)
    if len(K) and "badge" not in OFF:
        q = Pm[K].astype(np.float64)
        c_ = 0.5 * (q.min(0) + q.max(0))
        n_ = Nn[K].astype(np.float64).mean(0)
        n_ /= np.linalg.norm(n_)
        ax = np.cross(n_, [0.0, 0.0, 1.0])
        ax /= np.linalg.norm(ax)
        ax = -ax if ax[0] > 0 else ax
        ay = np.cross(ax, n_)
        ay = -ay if ay[2] < 0 else ay
        X, Y = (q - c_) @ ax, (q - c_) @ ay
        ink, deep, _ = tl.decal(BADGE_ART, BADGE_PX, X, Y)
        H[K] -= (BADGE_["press"] * deep).astype(np.float32)
        rough[K] += BADGE_["rough"] * ink
        tone[K] *= 1 - BADGE_["darker"] * ink
        rep["badge"] = dict(BADGE_, texels=len(K), face_mm=[round(float(np.ptp(X)), 1), round(float(np.ptp(Y)), 1)],
                            normal=[round(float(v_), 3) for v_ in n_], letters_texels=int((ink > 0.5).sum()),
                            px_per_mm=round(float(uvrep["badge"]["texels_per_m"]) / 1000, 2))

    # ================================================================= threads, AO
    st_ = tl.height_steps(SIZE, idx, H, P)
    rep["height_steps_without_stitching"] = {n_: int((piece[st_] == i_).sum()) for n_, i_ in PI.items()
                                             if (piece[st_] == i_).any()}
    H += TWIN["height"] * thread - TWIN["hole"] * hole
    tone *= 1 + TWIN["tone"] * thread - 0.10 * hole
    rough = np.where(thread > 0.3, ROUGH["thread"], rough)
    rep["stitch_texels"] = int((thread > 0.3).sum())
    tone = np.clip(tone * (1 - 0.65 * (1 - ao)), 0.02, 1)
    rough = np.clip(rough, 0.08, 1)
    tl.check_finite(height=H, tone=tone, roughness=rough)
    log(f"  detail {time.time() - t0:.0f} s")

    # ================================================================= normals, dye, maps
    nrm = tl.height_to_normal(SIZE, idx, H, P, 1 / (tpmm * 1000))
    st_ = tl.height_steps(SIZE, idx, H, P)
    rep["height_steps"] = {n_: int((piece[st_] == i_).sum()) for n_, i_ in PI.items() if (piece[st_] == i_).any()}
    rep["height_steps_where"] = [dict(piece=PIECES[int(piece[i_])][4:], region=int(region[i_]),
                                      mm=[round(float(v_)) for v_ in Pm[i_]]) for i_ in st_[:: max(1, len(st_) // 12)]]
    if "debug-steps" in OPTS and len(st_):
        # each step texel against its 4 texture neighbours: heights, 3D distance, the band's fields and the layers
        posd = np.full(SIZE * SIZE, -1, np.int64)
        posd[idx] = np.arange(n)
        inL = np.full(n, -1, np.int64)
        inL[Li] = np.arange(len(Li))
        dbg = []
        for i_ in st_[:12]:
            for s_ in (1, -1, SIZE, -SIZE):
                j_ = posd[min(max(idx[i_] + s_, 0), SIZE * SIZE - 1)]
                if j_ < 0:
                    continue
                dist_ = float(np.linalg.norm(Pm[i_] - Pm[j_]))
                if dist_ >= 0.5 or abs(float(H[i_] - H[j_])) <= dist_:
                    continue
                e_ = dict(step=int(s_), dist=round(dist_, 3), H=[round(float(H[i_]), 3), round(float(H[j_]), 3)],
                          region=[int(region[i_]), int(region[j_])], uv=[int(idx[i_]), int(idx[j_])])
                for name_, a_ in (("fd", fd), ("fs", fs), ("fc", fc), ("depth", depth), ("rd", rd)):
                    e_[name_] = [None if inL[k_] < 0 else round(float(a_[inL[k_]]), 3) for k_ in (i_, j_)]
                dbg.append(e_)
        rep["debug_steps"] = dbg
    tilt = tl.tilt_degrees(nrm)
    shell = (piece == PI["AER_Leotard"]) & (region == SHELL)
    mats = {"shell": shell, "shell_front": shell & (Nn[:, 1] > 0.3), "shell_back": shell & (Nn[:, 1] < -0.3),
            "band": (piece == PI["AER_Leotard"]) & (region == BAND), "facing": (piece == PI["AER_Leotard"]) & (region == FACING),
            "belt": piece == PI["AER_Belt"], "buckle": piece == PI["AER_Buckle"], "slider": piece == PI["AER_Slider"]}
    rep["nm_tilt_deg"] = {k_: round(float(tilt[m_].mean()), 2) for k_, m_ in mats.items() if m_.any()}
    rep["layer_height_mm_p5_p95"] = {k_: [round(float(np.percentile(np.concatenate(v_), q)), 3) for q in (5, 95)]
                                     for k_, v_ in layers.items()}
    log(f"  normals {time.time() - t0:.0f} s, tilt {rep['nm_tilt_deg']}")

    seen = (group != G["hidden"]) & (ao > 0.3)
    targets = {k_: v_ for k_, v_ in TARGET.items() if ((dye == k_) & seen).any()}   # Cloth_Secondary is unused now
    colours, stats = tl.solve_dye_colours(tone, dye, seen, targets)
    rep["colours_solved_from_targets"] = colours
    if DYE_FIXED:
        colours = {name_: list(DYE_FIXED[name_]) for name_ in colours}
    if BELT == "shoes":
        colours[BELT_CHANNEL] = list(SHOE_WHITE["dye"])
    if HARDWARE == "sole":
        colours["Leather_Secondary"] = list(SOLE["dye"])
    rep["belt"] = dict(look=BELT, channel=BELT_CHANNEL, tone=VINYL_TONE, dye=colours[BELT_CHANNEL])
    raw = {}
    for name_, target in targets.items():
        m_ = (dye == name_) & seen
        raw[name_] = [round(float(c), 4) for c in tl.lin(target) / (float(tl.lin(tone[m_]).mean()) * tl.cone_weight(tl.CONES[name_]))]
    rep["regions"] = {name_: dict(texels=s_["texels"], bm_mean_srgb=s_["bm_mean_srgb"],
                                  roughness_mean=round(float(rough[(dye == name_) & seen].mean()), 3),
                                  dye_unclipped=raw[name_], clipped=bool(max(raw[name_]) > 1.0))
                      for name_, s_ in stats.items()}
    rep["colours_linear"] = colours
    rep["targets_srgb"] = targets
    rep["channels"] = {k_: int((dye == k_).sum()) for k_ in tl.CONES if (dye == k_).any()}
    rep["undyed_texels"] = int((~np.isin(dye, list(tl.CONES))).sum())

    atlas = tl.Atlas(SIZE, idx, 24)
    clear = atlas.clear_block(160)
    if clear is None:
        raise RuntimeError("no free 160 px block for the cut-out shader's required see-through area")
    rep["clear_block_px"] = dict(x=clear[0], y_from_bottom=clear[1], size=160)
    maps = tl.encode_maps(atlas, tone, nrm, rough, metal, dye, clear, "Cloth_Primary", 160)
    preview = tl.preview_maps(atlas, tone, nrm, dye, colours, as_built="as-built" in OPTS)
    masks = {}
    for k_ in ("shell_front", "shell_back"):
        a_ = np.zeros((SIZE * SIZE, 4), np.float32)
        a_[:, 3] = 1
        a_[idx[mats[k_]], :3] = 1
        masks[k_] = a_.reshape(SIZE, SIZE, 4)
    log(f"  maps filled {time.time() - t0:.0f} s")
    return maps, preview, masks, colours, rep


def main():
    data = load_bake()
    meta = json.loads(str(data["meta"]))
    data.update(load_folds(data))
    if "bake-only" in OPTS:
        log("meta", json.dumps(meta))
        return
    log("compose")
    maps, preview, masks, colours, rep = compose(data, meta)
    rep["lines"] = meta
    folder = OUT or PROJECT / "art/textures"
    folder.mkdir(parents=True, exist_ok=True)
    for kind, arr in maps.items():
        tl.write_png(folder / f"{kind}.png", arr)
        log("wrote", folder / f"{kind}.png")
    side = OUT or CACHE
    for kind, arr in preview.items():
        tl.write_png(side / f"preview_{kind}.png", arr)
    for kind, arr in masks.items():
        tl.write_png(side / f"mask_{kind}.png", arr)
    material = {"shader": "CHAR_BASE_AlphaTest_2S", "normal_encoding": "bg3-ag",
                "mask_slots": ["Underwear_Bra", "Nipple Covers", "Underwear_Panties", "Underwear_Panties_Tail",
                               "Private_Parts", "ModestyLeaf"],
                "colors": colours}
    mat_path = PROJECT / "art/material.json"
    (OUT / "material.json" if OUT else mat_path).write_text(json.dumps(material, indent=2) + "\n", encoding="utf-8")
    (OUT / "texture-report.json" if OUT else REVIEW / "texture-report.json").write_text(
        json.dumps(rep, indent=2), encoding="utf-8")
    log("report", json.dumps(rep))


if __name__ == "__main__":
    main()
