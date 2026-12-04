"""Kunoichi Outfit, stage 6: the maps of each item, on the stage-5 layout (tools/uv_kunoichi.py).

  blender.cmd --background reference/game/workbench/kunoichi.blend --python-exit-code 1
      --python tools/texture_kunoichi.py -- --item=clothes|footwear|accessories [--rebake] [--out=<dir>]
      [--satin-rough=0.55] [--stretch-rough=0.80]

A fork of tools/texture_harlequin.py (its world-space reading, AO, badge and encoding). It never saves the .blend. Writes
projects/kunoichi-<item>/art/textures/{BM,NM,PM,MSK}.png, art/material.json (shader, masks, dye defaults) and
projects/kunoichi/review/stage6-texture-<item>.json; previews and caches go to reference/game/workbench/build-kunoichi-tex-<item>/.

Where the look comes from (CC0 scans only, read at their size in the world, triplanar):
- the red satin (top, skirt, headband, tails) and the white trim: Poly Haven crepe_satin (CC0, 263.2 mm a tile), drawn at
  twice its size, 2.5 degrees of tilt, as the Sock Hop scarf that passed in game (references/texturing.md section 2);
- the leggings: Poly Haven bi_stretch (CC0, 264.6 mm a tile), a matte stretch cloth, as the source's leggings read;
- drawn: the fan (lacquered wooden guards, red leaves and wooden ribs on its edges, a brass rivet at the pivot), the
  sandals' soles and footbed (plain, a little grain), the eyelets of the side lacing (metal rings, painted: the user,
  2026-12-03, small hardware is painted) and the maker's badge (her right side panel, under the belt).
Channels (the plan, 2026-12-03: "dyes are fine"): Cloth_Primary red (satin, leggings, footbed, the fan's leaves),
Cloth_Secondary white (bands, piping, cords, belt, bow, tassels, brief, thong and strap), Leather_Primary the sandals'
soles and the fan's wood, Metal_Primary the eyelets and the fan's rivet.
Targets: linear medians of the source's masked parts [measured, 2026-12-04]: red (top 0.168/0.0056/0.0091, skirt
0.110/0.0033/0.0056, leggings the skirt's), one red for every item so they match under every dye; white (collar band
0.617/0.571/0.578, piping 0.552/0.479/0.485, sole 0.578/0.491/0.479); the fan's wood 0.067/0.0097/0.0065.
BM values reach the game as linear (references/texturing.md section 3). Every number without a source is [mine].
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
OPT = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in ARGS if a.startswith("--"))
ITEM = OPT.get("item", "clothes")
SIZE = dict(clothes=4096, footwear=4096, accessories=2048)[ITEM]
COLL = dict(clothes="KN_Clothes", footwear="KN_Footwear", accessories="KN_Accessories")[ITEM]
PROJECT = ROOT / f"projects/kunoichi-{ITEM}"
CACHE = ROOT / f"reference/game/workbench/build-kunoichi-tex-{ITEM}"
CC0 = ROOT / "reference/cc0"
OUT = Path(OPT["out"]).resolve() if "out" in OPT else None
TEX, MATJSON = (OUT, OUT / "material.json") if OUT else (PROJECT / "art/textures", PROJECT / "art/material.json")
REPORT = (OUT or ROOT / "projects/kunoichi/review") / f"stage6-texture-{ITEM}.json"
for d in (TEX, CACHE, REPORT.parent):
    d.mkdir(parents=True, exist_ok=True)
T0 = time.time()
LUM = np.array([0.2126, 0.7152, 0.0722])
AO_SIZE, AO_DISTANCE, AO_SAMPLES, AO_FLOOR = 2048, 0.02, 64, 0.45
SHADER = "CHAR_BASE_AlphaTest_2S"           # the plan: two-sided (the skirt's and the tails' backs show)
MASKS = dict(clothes=["Underwear_Bra", "Nipple Covers", "Underwear_Panties", "Underwear_Panties_Tail", "Private_Parts",
                      "ModestyLeaf"],                                    # the plan: the underwear the top and thong cover
             footwear=["feet", "shins", "knees"],                        # the leggings hide the legs; toes and heels are a skin piece
             accessories=[])[ITEM]
RED, WHITE, WOOD = (0.14, 0.0045, 0.0075), (0.60, 0.56, 0.56), (0.067, 0.0097, 0.0065)
BRASS = (0.55, 0.42, 0.20)                                               # the eyelets and the rivet [mine]
SCANS = dict(satin=("polyhaven_crepe_satin/crepe_satin", 263.2 * 2, 2.5),     # stem, tile mm as drawn, tilt degrees
             stretch=("polyhaven_bi_stretch/bi_stretch", 264.6, 3.0))
# material: scan, dye, mean tone (BM, linear), roughness, target (linear), metal
MATS = {
    "satin":   dict(scan="satin", dye="Cloth_Primary", tone=0.55, rough=float(OPT.get("satin-rough", 0.55)), target=RED),
    "white":   dict(scan="satin", dye="Cloth_Secondary", tone=0.85, rough=0.62, target=WHITE),
    "stretch": dict(scan="stretch", dye="Cloth_Primary", tone=0.55, rough=float(OPT.get("stretch-rough", 0.80)), target=RED),
    "footbed": dict(scan=None, dye="Cloth_Primary", tone=0.50, rough=0.85, target=RED),
    "sole":    dict(scan=None, dye="Leather_Primary", tone=0.85, rough=0.70, target=WHITE),
    "wood":    dict(scan=None, dye="Leather_Primary", tone=0.55, rough=0.42, target=WOOD),
    "leaf":    dict(scan=None, dye="Cloth_Primary", tone=0.50, rough=0.60, target=RED),
    "metal":   dict(scan=None, dye="Metal_Primary", tone=0.80, rough=0.30, target=BRASS, metal=1.0),
}
SETS = dict(clothes={"satin", "white"}, footwear={"stretch", "sole", "footbed"}, accessories={"satin", "wood"})[ITEM]
PIECE_MAT = {"KN_Skirt": "satin", "KN_Top": "satin", "KN_TopCords": "satin", "KN_Headband": "satin",
             "KN_HeadbandTails": "satin", "KN_Legging": "stretch", "KN_Fan": "wood"}       # the rest is white
REGION_MAT = {("KN_Sandals", 3): "sole", ("KN_Sandals", 4): "footbed"}


def log(*a):
    print("OUT", *a, flush=True)


def scan(stem, kind):
    """A scan's map, normalised to mean 0 and unit standard deviation."""
    path = next(p for p in (CC0 / f"{stem}_{kind}_2k.png", CC0 / f"{stem}_{kind}_2k.jpg") if p.is_file())
    a = tl.load_png(path)[..., :3].mean(axis=2)
    return ((a - a.mean()) / a.std()).astype(np.float32)


def triplanar(img, mm, N, tile_mm):
    """A (h, w) map read at world points mm (n, 3) from the side each normal faces."""
    s = img.shape[1] / tile_mm
    out = np.zeros(len(mm), np.float32)
    for a in range(0, len(mm), 1500000):
        p, n = mm[a:a + 1500000] * s, np.abs(N[a:a + 1500000]).astype(np.float64) ** 8
        n /= n.sum(1, keepdims=True)
        acc = 0
        for ax, (i, j) in enumerate(((1, 2), (0, 2), (0, 1))):
            acc = acc + n[:, ax] * tl.bilinear(img[..., None], p[:, i], p[:, j])[:, 0]
        out[a:a + 1500000] = acc
    return out


# ---------------------------------------------------------------------------------------------------- the bake
objs = sorted((o for o in bpy.data.collections[COLL].objects if o.type == "MESH" and o.name != "KN_FootSkin"),
              key=lambda o: o.name)
names = [o.name for o in objs]
meshes = [tl.mesh_arrays(o, {"region": "KN_Region"}, split=(0, 0)) for o in objs]
bake = tl.bake_texels(meshes, SIZE)
idx, piece, face, P, N = (bake[k] for k in ("idx", "piece", "face", "P", "N"))
n = len(idx)
mm = P * 1000.0
log("pieces", names, "texels", n, "fill %.1f%%" % (100 * n / SIZE ** 2), "bake %.0f s" % (time.time() - T0))


def face_tpm(m):
    uv, co = m["uv"][m["tl"]].astype(np.float64), m["co"][m["lv"][m["tl"]]]
    e1, e2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
    a_uv = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) / 2
    a_3d = np.linalg.norm(np.cross(co[:, 1] - co[:, 0], co[:, 2] - co[:, 0]), axis=1) / 2
    k = len(m["ls"])
    return np.sqrt(np.bincount(m["tp"], a_uv, k) / np.maximum(np.bincount(m["tp"], a_3d, k), 1e-12)) * SIZE


tpm = np.zeros(n)
region = np.zeros(n, np.int32)
for p, m in enumerate(meshes):
    sel = piece == p
    tpm[sel] = face_tpm(m)[face[sel]]
    region[sel] = m["region"][face[sel]]
tpm = np.clip(tpm, 300, 20000)
mat = np.empty(n, "U8")
for p, name in enumerate(names):
    sel = piece == p
    mat[sel] = PIECE_MAT.get(name, "white")
    for (nm_, reg), key in REGION_MAT.items():
        if nm_ == name:
            mat[sel & (region == reg)] = key

PAINT_H, PAINT_TONE = np.zeros(n, np.float32), np.ones(n, np.float32)
drawn = {}

# ---------------------------------------------------------------------------------------------------- the fan
# A closed folding fan (tools/create_kunoichi_accessories.py): a solid of stadium section, its faces toward and away from
# the back the outer guards, its edges the stacked leaves with a rib between each pair (about 12 ribs: objects.md #14).
FAN_RIBS, RIVET_R, RIVET_Z = 12, 3.2, 0.016 + 0.0                 # rivet mm across; its centre the pivot's round end's centre
if "KN_Fan" in names:
    fo = bpy.data.objects["KN_Fan"]
    FV = np.array([tuple(fo.matrix_world @ v.co) for v in fo.data.vertices])
    fz0, fz1 = FV[:, 2].min(), FV[:, 2].max()
    bins = np.linspace(fz0, fz1, 40)
    cy = np.array([FV[np.abs(FV[:, 2] - z) < (fz1 - fz0) / 40 + 1e-3][:, 1].mean() for z in bins])
    half = np.array([np.ptp(FV[np.abs(FV[:, 2] - z) < (fz1 - fz0) / 40 + 1e-3][:, 1]) / 2 for z in bins])
    fs = np.flatnonzero(piece == names.index("KN_Fan"))
    Pf, Nf = P[fs], N[fs]
    d = (Pf[:, 1] - np.interp(Pf[:, 2], bins, cy)) / np.maximum(np.interp(Pf[:, 2], bins, half), 1e-4)   # -1 front .. 1 back
    guard = np.abs(Nf[:, 1]) > 0.75
    k = (d * 0.5 + 0.5) * FAN_RIBS
    rib = (~guard) & (np.abs(k - np.round(k)) < 0.22)
    mat[fs[~guard & ~rib]] = "leaf"
    PAINT_H[fs[~guard]] = (0.10 * np.cos(np.pi * 2 * k[~guard]) * 0.5).astype(np.float32)        # the leaves' folds
    PAINT_TONE[fs[~guard & ~rib]] *= (0.80 + 0.20 * np.abs(np.cos(np.pi * k[~guard & ~rib])))[:]
    piv = np.array([0.0, 0.0, fz0 + RIVET_Z])
    rr = np.hypot(Pf[:, 0] * 1000.0, (Pf[:, 2] - piv[2]) * 1000.0)
    rivet = guard & (rr < RIVET_R)
    mat[fs[rivet]] = "metal"
    PAINT_H[fs[rivet]] += (0.35 * np.sqrt(np.clip(1 - (rr[rivet] / RIVET_R) ** 2, 0, 1))).astype(np.float32)
    drawn["fan"] = dict(guard=int(guard.sum()), leaves=int((~guard & ~rib).sum()), ribs=int(rib.sum()), rivet=int(rivet.sum()))

# ---------------------------------------------------------------------------------------------------- the eyelets
# Where the side lacing's cords end on the top's panel (tools/create_kunoichi_top.py, eyelet()): cord vertices within
# 2.5 mm of the panel, gathered into holes 8 mm apart. Each is a brass ring 1.6-2.8 mm round a dark hole [mine].
EYE_IN, EYE_OUT = 1.6, 2.8
if "KN_Top" in names and "KN_TopCords" in names:
    top = bpy.data.objects["KN_Top"]
    tv = [top.matrix_world @ v.co for v in top.data.vertices]
    tt = BVHTree.FromPolygons(tv, [tuple(p.vertices) for p in top.data.polygons])
    cords = bpy.data.objects["KN_TopCords"]
    near = []
    for v in cords.data.vertices:
        q = tt.find_nearest(cords.matrix_world @ v.co, .0025)
        if q[0] is not None:
            near.append(np.array(q[0]))
    holes = []
    for q in near:
        for h in holes:
            if np.linalg.norm(h[0] / h[1] - q) < .008:
                h[0] += q
                h[1] += 1
                break
        else:
            holes.append([q.copy(), 1])
    centres = np.array([h[0] / h[1] for h in holes]) if holes else np.zeros((0, 3))
    ts = np.flatnonzero(piece == names.index("KN_Top"))
    if len(centres):
        dd = np.min(np.linalg.norm(P[ts][:, None, :] - centres[None], axis=2), axis=1) * 1000.0
        ring = (dd >= EYE_IN) & (dd < EYE_OUT)
        hole = dd < EYE_IN
        mat[ts[ring]] = "metal"
        PAINT_H[ts[ring]] += (0.30 * np.sin(np.pi * (dd[ring] - EYE_IN) / (EYE_OUT - EYE_IN))).astype(np.float32)
        PAINT_TONE[ts[hole]] *= 0.25
        sh = (dd >= EYE_OUT) & (dd < EYE_OUT + 2.0)
        PAINT_TONE[ts[sh]] *= (1 - 0.30 * (1 - (dd[sh] - EYE_OUT) / 2.0)).astype(np.float32)
    drawn["eyelets"] = dict(holes=len(centres), at_mm=[[round(float(c), 1) for c in x * 1000] for x in centres])

# ---------------------------------------------------------------------------------------------------- the badge
UVREP = json.loads((ROOT / f"projects/kunoichi/review/stage5-uv-{ITEM}.json").read_text(encoding="utf-8"))
BADGE_AT = None
if "badge" in UVREP and "KN_Skirt" in names:
    mv = UVREP["badge"]
    sk = np.flatnonzero(piece == names.index("KN_Skirt"))
    # the patch's faces as tools/uv_kunoichi.py chose them (BADGE: x -0.30..-0.15, facing her right side)
    in_patch = (P[sk, 0] > -0.30) & (P[sk, 0] < -0.15) & (N[sk, 0] < -0.5)
    yc, zc = (mv["y"][0] + mv["y"][1]) / 2 * 1000.0, (mv["z"][0] + mv["z"][1]) / 2 * 1000.0
    # read by someone facing her right side: left to right is from her front to her back (workbench -y)
    BX, BY = -(P[sk, 1] * 1000.0 - yc), P[sk, 2] * 1000.0 - zc
    label = in_patch & (np.abs(BX) < 57.0 / 2 + 2.5) & (np.abs(BY) < 23.5 / 2 + 2.5)
    BADGE_AT = (sk[label], BX[label], BY[label])

ao_file = CACHE / "ao.npy"
if "rebake" in OPT or not ao_file.exists() or ao_file.stat().st_mtime < Path(bpy.data.filepath).stat().st_mtime:
    np.save(ao_file, tl.bake_ao(meshes, AO_SIZE, AO_DISTANCE, AO_SAMPLES))
    log("AO baked, %.0f s" % (time.time() - T0))
ao = tl.sample_ao(np.load(ao_file), idx, SIZE).astype(np.float32)

# ---------------------------------------------------------------------------------------------------- materials
tone = np.zeros(n, np.float32)
rough = np.zeros(n, np.float32)
metal = np.zeros(n, np.float32)
H = np.zeros(n, np.float32)
dye = np.empty(n, "U17")
target = {}
grain = tl.fbm(mm / 6.0, 1.0, 3, seed=5).astype(np.float32)
fine = tl.fbm(mm / 0.8, 1.0, 2, seed=6).astype(np.float32)
scan_rep = {}
for key in sorted(set(mat.tolist())):
    M = MATS[key]
    sel = np.flatnonzero(mat == key)
    dye[sel] = M["dye"]
    rough[sel] = M["rough"]
    metal[sel] = M.get("metal", 0.0)
    if M["scan"]:
        stem, tile, tilt = SCANS[M["scan"]]
        disp, rmap, diff = (scan(stem, k) for k in ("disp", "rough", "diff"))
        amp = tl.tile_slope_amplitude(disp, tile, tilt)
        H[sel] = amp * triplanar(disp, mm[sel], N[sel], tile)
        rough[sel] += 0.06 * np.clip(triplanar(rmap, mm[sel], N[sel], tile), -2, 2)
        tone[sel] = M["tone"] * (1 + 0.04 * np.clip(triplanar(diff, mm[sel], N[sel], tile), -2.5, 2.5))
        scan_rep[M["scan"]] = dict(stem=stem, tile_mm=tile, tilt_deg=tilt, amplitude_mm=round(float(amp), 4))
    elif key == "wood":
        # lacquered wood: a grain along the fan's length (fbm stretched 12 times along z), a little darker in its lines
        g = tl.fbm(mm * np.array([1.0, 1.0, 1 / 12.0]), 0.6, 3, seed=31).astype(np.float32)
        tone[sel] = M["tone"] * (1 + 0.16 * g[sel])
        H[sel] = 0.015 * g[sel]
        rough[sel] += 0.05 * g[sel]
    elif key == "metal":
        tone[sel] = M["tone"] * (1 + 0.06 * fine[sel])
        rough[sel] += 0.04 * grain[sel]
    else:
        tone[sel] = M["tone"] * (1 + 0.05 * grain[sel])
        rough[sel] += 0.06 * grain[sel] + 0.03 * fine[sel]
        H[sel] = 0.02 * grain[sel] + 0.010 * fine[sel]
    if M["dye"] not in target or key in ("satin", "stretch", "white", "sole", "wood", "metal"):
        if not (M["dye"] in target and target[M["dye"]][1] in ("satin", "stretch") and key not in ("satin", "stretch")):
            target[M["dye"]] = (np.asarray(M["target"], np.float64), key)
H += PAINT_H
tone *= PAINT_TONE
log("materials", {k: int((mat == k).sum()) for k in sorted(set(mat.tolist()))}, "%.0f s" % (time.time() - T0))

# The badge: a woven label, tone on tone, a little lighter and more matte than the satin, a stitched border, the
# lettering paler and standing proud, as on the Harlequin brief (shared/badge/README.md).
BADGE_ART, BADGE_PX = ROOT / "shared/badge/badge-natural20.png", 40.0
badge_rep = None
if BADGE_AT is not None:
    pb, X, Y = BADGE_AT
    ink, deep, _ = tl.decal(BADGE_ART, BADGE_PX, X, Y)
    edge_d = np.minimum(57.0 / 2 + 2.5 - np.abs(X), 23.5 / 2 + 2.5 - np.abs(Y))
    tone[pb] *= 1.25
    rough[pb] = np.clip(rough[pb] + 0.18, 0, 0.95)
    H[pb] += 0.06 * tl.smoothstep(0.0, 0.5, edge_d)
    th, hole = tl.stitch(edge_d, np.where(np.abs(X) > np.abs(Y) * 57.0 / 23.5, Y, X), 1.2, 2.6, 0.5)
    tone[pb] = tone[pb] * (1 - 0.6 * th) + 0.9 * 0.6 * th
    H[pb] += 0.08 * th - 0.05 * hole
    tone[pb] = tone[pb] * (1 - ink) + np.minimum(1.0, tone[pb] * 2.6 + 0.12) * ink
    H[pb] += (0.07 * deep).astype(np.float32)
    rough[pb] -= 0.10 * ink
    badge_rep = dict(texels=int(len(pb)), letters_texels=int((ink > 0.5).sum()), px_per_mm=round(float(np.median(tpm[pb])) / 1000, 2),
                     span_mm=[round(float(np.ptp(X)), 1), round(float(np.ptp(Y)), 1)])
if ITEM == "clothes":
    log("badge", json.dumps(badge_rep) if badge_rep else "none: run tools/uv_kunoichi.py --item=clothes --badge")

# ---------------------------------------------------------------------------------------------------- shade, encode
shade = AO_FLOOR + (1 - AO_FLOOR) * ao
tone *= np.where(mat == "metal", 0.6 + 0.4 * ao, shade)
rough += 0.10 * (1 - ao)
tl.check_finite(tone=tone, rough=rough, H=H)
clipped = {k: round(float((tone[mat == k] > 1).mean()), 4) for k in sorted(set(mat.tolist()))}
tone, rough = np.clip(tone, 0.02, 1).astype(np.float32), np.clip(rough, 0.15, 0.97).astype(np.float32)
nrm = tl.height_to_normal(SIZE, idx, H, P, (1.0 / tpm).astype(np.float32))
tilt = tl.tilt_degrees(nrm)
steps = len(tl.height_steps(SIZE, idx, H, P))
log("normals %.0f s" % (time.time() - T0))

seen = ao > 0.3
colours, solved = {}, {}
for name, (tgt, key) in sorted(target.items()):
    sel = (dye == name) & seen & (mat == key)
    mean_tone = float(tone[sel].mean()) if sel.any() else 1.0
    c = tgt / (mean_tone * tl.cone_weight(tl.CONES[name]))
    solved[name] = dict(sets=key, target_linear=[round(float(x), 4) for x in tgt], mean_tone=round(mean_tone, 3),
                        texels=int((dye == name).sum()), over_1=bool((c > 1).any()))
    colours[name] = [round(float(x), 4) for x in np.clip(c, 0, 1)]
assert not sorted(set(dye.tolist()) - set(colours)), "undyed texels"

atlas = tl.Atlas(SIZE, idx, 24)
clear = atlas.clear_block(160) or tl.free_block(SIZE, idx, 160)
assert clear is not None, "no room for the see-through block"
maps = tl.encode_maps(atlas, tone, nrm, rough, metal, dye, clear, "Cloth_Primary", 160)
prev = tl.preview_maps(atlas, tone, nrm, dye, colours, as_built=True)
for k, arr in maps.items():
    tl.write_png(TEX / f"{k}.png", arr)
for k, arr in prev.items():
    tl.write_png(CACHE / f"preview_{k}.png", arr)
tl.write_png(CACHE / "preview_pm.png", maps["PM"])
MATJSON.write_text(json.dumps(dict(shader=SHADER, normal_encoding="bg3-ag", mask_slots=MASKS, colors=colours), indent=2) + "\n",
                   encoding="utf-8", newline="\n")


def stats(sel):
    return dict(texels=int(sel.sum()), tone=[round(float(x), 3) for x in np.percentile(tone[sel], (5, 50, 95))],
                rough=[round(float(x), 3) for x in np.percentile(rough[sel], (5, 50, 95))],
                tilt_deg=round(float(tilt[sel].mean()), 2), tilt_p99=round(float(np.percentile(tilt[sel], 99)), 1))


rep = dict(item=ITEM, size=SIZE, texels=n, fill=round(n / SIZE ** 2, 3), clear_block=list(clear), scans=scan_rep, drawn=drawn,
           badge=badge_rep, colours=colours, solved=solved, tone_over_1_share=clipped, height_steps=steps,
           materials={k: stats(mat == k) for k in sorted(set(mat.tolist()))}, seconds=round(time.time() - T0))
REPORT.write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8", newline="\n")
log(json.dumps({k: rep[k] for k in ("colours", "drawn", "tone_over_1_share", "height_steps", "seconds")}))
log(json.dumps(rep["materials"]))
