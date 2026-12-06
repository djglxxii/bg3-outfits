"""Kunoichi Outfit, stage 6: the maps of each item, on the stage-5 layout (tools/uv_kunoichi.py).

  blender.cmd --background reference/game/workbench/kunoichi.blend --python-exit-code 1
      --python tools/texture_kunoichi.py -- --item=clothes|footwear|accessories [--rebake] [--out=<dir>]
      [--satin-rough=0.55] [--stretch-rough=0.80] [--flat] [--paint=front,...] [--paint-depth=0.5] [--paint-rough=0.85]
      [--weave=<mm> --weave-deg=45 --weave-amp=0.06 --weave-tone=0.20] [--creases=0] [--recrease] [--crease-scale=1.0]

--creases=0 leaves out the leggings' knee and ankle creases (see "knit creases"); their curves are cached in the cache
folder's creases.json and traced again when the .blend or the settings change, or with --recrease; --crease-scale
multiplies their depth for a trial (1.8 was test item B, 2026-12-06).

--flat: placeholder maps for a fit test (the user, 2026-12-04, while the look is undecided: "Go with option 1"): each
material one flat tone and roughness, a flat normal map, no AO, no scans, folds or wrinkles; the eyelets stay as flat
brass rings and the colour areas and dye channels are as below.

--paint=<views>: the top's satin wrinkles painted by the image model over a lit render of the drape (the user, 2026-12-04:
"using the painted texture technique from the Image API to create those folds and wrinkles"; references/painted-textures.md)
and read back here as relief, a little crease darkening and a smoother satin: see "painted wrinkles" below. With --flat,
everything else stays as the placeholder build, so the top can be judged alone.

A fork of tools/texture_harlequin.py (its world-space reading, AO, badge and encoding). It never saves the .blend. Writes
projects/kunoichi-<item>/art/textures/{BM,NM,PM,MSK}.png, art/material.json (shader, masks, dye defaults) and
projects/kunoichi/review/stage6-texture-<item>.json; previews and caches go to reference/game/workbench/build-kunoichi-tex-<item>/.

Where the look comes from (CC0 scans only, read at their size in the world, triplanar):
- the red satin (top, skirt, headband, tails) and the white trim: Poly Haven crepe_satin (CC0, 263.2 mm a tile), drawn at
  twice its size, 2.5 degrees of tilt, as the Sock Hop scarf that passed in game (references/texturing.md section 2);
- the leggings: Poly Haven bi_stretch (CC0, 264.6 mm a tile), a matte stretch cloth, as the source's leggings read;
- drawn: the fan (lacquered wooden guards, red leaves and wooden ribs on its edges, a brass rivet at the pivot), the
  sandals' soles and footbed (plain, a little grain), the eyelets of the side lacing (metal rings, painted: the user,
  2026-12-03, small hardware is painted) and the maker's badge (the back of her right hip, under the belt, discreet).
Channels (the plan, 2026-12-03: "dyes are fine"): Cloth_Primary red (satin, leggings, footbed, the fan's leaves),
Cloth_Secondary white (bands, piping, cords, belt, bow, tassels, brief, thong and strap), Leather_Primary the sandals'
soles and the fan's wood, Metal_Primary the eyelets and the fan's rivet.
Targets: linear medians of the source's masked parts [measured, 2026-12-04]: red (top 0.168/0.0056/0.0091, skirt
0.110/0.0033/0.0056, leggings the skirt's), one red for every item so they match under every dye; white (collar band
0.617/0.571/0.578, piping 0.552/0.479/0.485, sole 0.578/0.491/0.479); the fan's wood dark walnut (WOOD, [mine]).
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
RED, WHITE, WOOD = (0.14, 0.0045, 0.0075), (0.60, 0.56, 0.56), (0.030, 0.0144, 0.0080)
# WOOD: dark walnut, sRGB about 48/32/22 [mine], since 1.0.0.26 (the user, 2026-12-06: "make the sticks dark wood so the
# leaf stands out"). The source's measured 0.067/0.0097/0.0065 was a red-brown that read as the leaf's red.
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
    "leaf":    dict(scan=None, dye="Cloth_Primary", tone=0.55, rough=0.55, target=RED),     # the satin's red, so leaves and ribs part
    "metal":   dict(scan=None, dye="Metal_Primary", tone=0.80, rough=0.30, target=BRASS, metal=1.0),
}
SETS = dict(clothes={"satin", "white"}, footwear={"stretch", "sole", "footbed", "metal"}, accessories={"satin", "wood"})[ITEM]
PIECE_MAT = {"KN_Skirt": "satin", "KN_Top": "satin", "KN_TopCords": "satin", "KN_Headband": "satin",
             "KN_HeadbandTails": "satin", "KN_Legging": "stretch", "KN_Fan": "wood"}       # the rest is white
FLAT = "flat" in OPT
# The headband's satin as the Top, Skirt and Fan's (the user, 2026-12-06: "paint it the same silk-like texture as the lower
# pieces"): those ship with --flat (one tone, roughness 0.80, no scan, no drawn folds, no AO), the top with its painted
# wrinkles over that. On the accessories the satin and white take that treatment by default; the fan's wood, leaf and
# rivet (painted here, shipped in the clothes item's Fan_* maps) keep theirs. --satin-scan brings back the crepe scan.
SATIN_FLAT = FLAT or (ITEM == "accessories" and "satin-scan" not in OPT)
FLAT_MATS = {"satin", "white"}
REGION_MAT = {("KN_Sandals", 3): "sole", ("KN_Sandals", 4): "footbed", ("KN_Sandals", 6): "metal",   # the ankle strap's buckle (2026-12-05)
              ("KN_TopBow", 6): "metal",   # the nape bow's tips
              ("KN_Top", 7): "white",           # the collar facing by face; redrawn per texel below ("the collar facing")
              ("KN_Skirt", 2): "white"}         # the skirt's channels (2026-12-05); its panels' bound edges per texel below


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

# ---------------------------------------------------------------------------------------------------- the skirt's bindings
# The skirt since 2026-12-05 (tools/import_kunoichi_md_skirt.py): each panel's open edges (sides and hem) are bound in
# white, BIND_W wide on both faces, round the rounded edge (its lip faces, KN_Side 2). Per texel: each vertex's distance
# to the nearest open edge (the lips' edges), carried across the drape's triangles by their barycentric weights, so the
# binding's inner edge is a smooth line and not the faces' steps. At that line a stitched seam, as the collar facing's.
BIND_W, BIND_SEAM = 8.0, 0.8                         # mm [mine]
if "KN_Skirt" in names and "KN_Side" in bpy.data.objects["KN_Skirt"].data.attributes:
    sko = bpy.data.objects["KN_Skirt"]
    me = sko.data
    nf = len(me.polygons)
    SD, RG = np.zeros(nf, np.int64), np.zeros(nf, np.int64)
    me.attributes["KN_Side"].data.foreach_get("value", SD)
    me.attributes["KN_Region"].data.foreach_get("value", RG)
    VW = np.array([tuple(sko.matrix_world @ v.co) for v in me.vertices]) * 1000.0
    lip = [pl for pl in me.polygons if SD[pl.index] == 2 and RG[pl.index] == 1]
    segs = np.array([(VW[a], VW[b]) for pl in lip for a, b in pl.edge_keys])
    a_, ab = segs[:, 0], segs[:, 1] - segs[:, 0]
    VD = np.zeros(len(VW))
    for s0 in range(0, len(VW), 400):
        q = VW[s0:s0 + 400][:, None, :] - a_[None]
        t = np.clip((q * ab[None]).sum(2) / np.maximum((ab * ab).sum(1), 1e-12)[None], 0, 1)
        VD[s0:s0 + 400] = np.linalg.norm(q - ab[None] * t[..., None], axis=2).min(1)
    LS = np.zeros(nf, np.int64)
    me.polygons.foreach_get("loop_start", LS)
    LT = np.zeros(nf, np.int64)
    me.polygons.foreach_get("loop_total", LT)
    LV = np.zeros(len(me.loops), np.int64)
    me.loops.foreach_get("vertex_index", LV)
    ts = np.flatnonzero((piece == names.index("KN_Skirt")) & (region == 1))
    f_ = face[ts]
    d = np.full(len(ts), 1e9)
    tri = LT[f_] == 3
    c0, c1, c2 = LV[LS[f_]], LV[LS[f_] + 1], LV[LS[f_] + np.minimum(2, LT[f_] - 1)]
    A, B, C = VW[c0], VW[c1], VW[c2]
    v0, v1, v2 = B - A, C - A, mm[ts] - A
    d00, d01, d11 = (v0 * v0).sum(1), (v0 * v1).sum(1), (v1 * v1).sum(1)
    d20, d21 = (v2 * v0).sum(1), (v2 * v1).sum(1)
    den = np.maximum(d00 * d11 - d01 * d01, 1e-20)
    wb, wc = (d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den
    d = np.where(tri, (1 - wb - wc) * VD[c0] + wb * VD[c1] + wc * VD[c2], d)
    d = np.where(SD[f_] == 2, 0.0, d)                  # the rounded edge itself
    white = d < BIND_W
    mat[ts[white]] = "white"
    sm = np.abs(d - BIND_W) < BIND_SEAM
    PAINT_TONE[ts[sm]] *= (0.82 + 0.18 * np.abs(d[sm] - BIND_W) / BIND_SEAM).astype(np.float32)
    PAINT_H[ts[sm]] -= (0.12 * (1 - np.abs(d[sm] - BIND_W) / BIND_SEAM)).astype(np.float32)
    drawn["skirt_binding"] = dict(width_mm=BIND_W, texels=int(white.sum()), of=len(ts), edge_segments=len(segs))

# ---------------------------------------------------------------------------------------------------- the collar facing
# KN_Top is the Marvelous Designer drape (2026-12-04): every corner carries its place in its panel's flat pattern
# (KN_MDUV, metres; KN_Piece 0 PanelR, 1 PanelL: tools/import_kunoichi_md_top.py). The white facing is the cloth within
# the collar band's width of the panel's inner edge, measured in the pattern, per texel: the faces' own tag 7 (the
# same rule, per face) drew a stepped edge. Where it ends, a stitched line: a faint groove and shade 0.8 mm wide [mine].
FACING_SEAM = 0.8
if "KN_Top" in names and "KN_MDUV" in bpy.data.objects["KN_Top"].data.attributes:
    top = bpy.data.objects["KN_Top"]
    me = top.data
    prep = json.loads((ROOT / "reference/game/kunoichi/md-top/prep.json").read_text())
    edge = np.array(prep["facing_edge_left"])
    umax = prep["panel_uv_max"][0]
    LUV = np.zeros(len(me.loops) * 3)
    me.attributes["KN_MDUV"].data.foreach_get("vector", LUV)
    LUV = LUV.reshape(-1, 3)[:, :2]
    LV = np.zeros(len(me.loops), np.int64)
    me.loops.foreach_get("vertex_index", LV)
    VW = np.array([tuple(top.matrix_world @ v.co) for v in me.vertices])
    LS = np.zeros(len(me.polygons), np.int64)
    me.polygons.foreach_get("loop_start", LS)
    PC = np.zeros(len(me.polygons), np.int64)
    me.attributes["KN_Piece"].data.foreach_get("value", PC)
    ts = np.flatnonzero(piece == names.index("KN_Top"))
    f_ = face[ts]
    c0, c1, c2 = LS[f_], LS[f_] + 1, LS[f_] + 2          # the drape's faces are triangles
    A, B, C = VW[LV[c0]], VW[LV[c1]], VW[LV[c2]]
    v0, v1, v2 = B - A, C - A, P[ts] - A
    d00, d01, d11 = (v0 * v0).sum(1), (v0 * v1).sum(1), (v1 * v1).sum(1)
    d20, d21 = (v2 * v0).sum(1), (v2 * v1).sum(1)
    den = np.maximum(d00 * d11 - d01 * d01, 1e-20)
    wb, wc = (d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den
    uvp = (1 - wb - wc)[:, None] * LUV[c0] + wb[:, None] * LUV[c1] + wc[:, None] * LUV[c2]
    width = np.interp(edge[:-1, 2], [z / 100 - .0068 for z in (150, 157, 158.5)], [.022, .016, .014])   # COLLAR_W
    dist = np.full(len(ts), 1.0)
    for k in (0, 1):
        E = edge[:, :2].copy()
        if k == 0:                                         # PanelR: the left's pattern mirrored
            E[:, 0] = umax - E[:, 0]
        a_, ab = E[:-1], E[1:] - E[:-1]
        sel = np.flatnonzero(PC[f_] == k)
        for s0 in range(0, len(sel), 200000):
            ii = sel[s0:s0 + 200000]
            q = uvp[ii][:, None, :] - a_[None]
            t = np.clip((q * ab[None]).sum(2) / np.maximum((ab * ab).sum(1), 1e-12)[None], 0, 1)
            dd = np.linalg.norm(q - ab[None] * t[..., None], axis=2) - width[None]
            dist[ii] = dd.min(1)                           # < 0 inside the facing, metres
    white = dist < 0
    mat[ts] = np.where(white, "white", "satin")
    sm = np.abs(dist * 1000.0) < FACING_SEAM
    PAINT_TONE[ts[sm]] *= (0.82 + 0.18 * np.abs(dist[sm] * 1000.0) / FACING_SEAM).astype(np.float32)
    PAINT_H[ts[sm]] -= (0.12 * (1 - np.abs(dist[sm] * 1000.0) / FACING_SEAM)).astype(np.float32)
    drawn["facing"] = dict(texels=int(white.sum()), of=len(ts), by_face_tag=int((region[ts] == 7).sum()))

# ---------------------------------------------------------------------------------------------------- the fan
# An opened folding fan since 2026-12-06 (tools/create_kunoichi_accessories.py): its parts are real, so each is drawn by
# its region: the sticks and guards lacquered wood (7), the pleated leaf red (13), the rivet brass (14). The leaf's folds
# and the sticks' steps are geometry: the ambient occlusion shades them. (Closed, 2026-12-03 to 12-06, its ribs, leaves
# and rivet were painted on one solid, which in game read as "a textureless brown triangle".)
FAN_REGION = {7: "wood", 13: "leaf", 14: "metal"}
if "KN_Fan" in names:
    fs = np.flatnonzero(piece == names.index("KN_Fan"))
    for tag_, m_ in FAN_REGION.items():
        mat[fs[region[fs] == tag_]] = m_
    drawn["fan"] = {m_: int((region[fs] == t_).sum()) for t_, m_ in FAN_REGION.items()}

# ---------------------------------------------------------------------------------------------------- the eyelets
# Where the side lacing's cords go in through the top's panel (tools/create_kunoichi_top_cords.py, into_eyelet(),
# KN_Eyelets). Each is a brass ring round a dark hole that clears the 2.2 mm cord: hole 2.4 mm, ring to 3.6 mm [mine].
# (1.6-2.8 mm while the cords stopped on the cloth; a cord going through needs a hole wider than itself, 2026-12-04.)
EYE_IN, EYE_OUT = 2.4, 3.6
if "KN_Top" in names and "KN_TopCords" in names:
    # each eyelet is painted on the piece it goes through: the panel, or (the lowest on her right, since 1.0.0.11) her
    # left band's lapped end, which the lace holds closed there (tools/create_kunoichi_top_cords.py, lap_end)
    holders = [n for n in ("KN_Top", "KN_TopBands") if n in names]
    trees = {}
    for hn in holders:
        o_ = bpy.data.objects[hn]
        trees[hn] = BVHTree.FromPolygons([o_.matrix_world @ v.co for v in o_.data.vertices], [tuple(p.vertices) for p in o_.data.polygons])
    cords = bpy.data.objects["KN_TopCords"]
    # since the drape (2026-12-04) the cords are held CORD_CLEAR off the panels, so they end further than 4.5 mm from
    # them: tools/create_kunoichi_top.py records the six eyelets (KN_Eyelets); each is painted where it meets the panel.
    eyes = np.array(cords["KN_Eyelets"]).reshape(-1, 3)
    centres, on = [], []
    for q in eyes:
        hits = [(trees[hn].find_nearest(Vector(q)), hn) for hn in holders]
        h, hn = min(hits, key=lambda t: t[0][3])
        centres.append(tuple(h[0]))
        on.append(hn)
    centres = np.array(centres)
    for hn in holders:
        cs = centres[[k for k, m in enumerate(on) if m == hn]]
        ts = np.flatnonzero(piece == names.index(hn))
        if not len(cs):
            continue
        dd = np.min(np.linalg.norm(P[ts][:, None, :] - cs[None], axis=2), axis=1) * 1000.0
        ring = (dd >= EYE_IN) & (dd < EYE_OUT)
        hole = dd < EYE_IN
        mat[ts[ring]] = "metal"
        PAINT_H[ts[ring]] += (0.30 * np.sin(np.pi * (dd[ring] - EYE_IN) / (EYE_OUT - EYE_IN))).astype(np.float32)
        PAINT_TONE[ts[hole]] *= 0.25
        sh = (dd >= EYE_OUT) & (dd < EYE_OUT + 2.0)
        PAINT_TONE[ts[sh]] *= (1 - 0.30 * (1 - (dd[sh] - EYE_OUT) / 2.0)).astype(np.float32)
    drawn["eyelets"] = dict(holes=len(centres), on=on, at_mm=[[round(float(c), 1) for c in x * 1000] for x in centres])

# ---------------------------------------------------------------------------------------------------- the badge
UVREP = json.loads((ROOT / f"projects/kunoichi/review/stage5-uv-{ITEM}.json").read_text(encoding="utf-8"))
BADGE_AT = None
# Off for now (the user, 2026-12-04: "remove the badge for now. I'll look for a better location once I see the outfit in
# game"); the UV patch stays laid out, so --badge=1 puts it back where it was.
if OPT.get("badge", "0") == "1" and "badge" in UVREP and "KN_Skirt" in names:
    mv = UVREP["badge"]
    sk = np.flatnonzero(piece == names.index("KN_Skirt"))
    # the patch's faces as tools/uv_kunoichi.py chose them (BADGE: the back of her right hip, under the belt)
    m_ = 0.003
    in_patch = ((P[sk, 0] > mv["x"][0] - m_) & (P[sk, 0] < mv["x"][1] + m_) & (P[sk, 2] > mv["z"][0] - m_)
                & (P[sk, 2] < mv["z"][1] + m_) & (P[sk, 1] < 0) & (N[sk, 1] < -0.5))
    xc, zc = (mv["x"][0] + mv["x"][1]) / 2 * 1000.0, (mv["z"][0] + mv["z"][1]) / 2 * 1000.0
    # read in game from behind her, left to right toward her right (the game's +x is the workbench's -x: mirror-handed,
    # references/painted-textures.md section 3), so here it runs toward -x
    BX, BY = -(P[sk, 0] * 1000.0 - xc), P[sk, 2] * 1000.0 - zc
    label = in_patch & (np.abs(BX) < 57.0 / 2 + 1.5) & (np.abs(BY) < 23.5 / 2 + 1.5)
    BADGE_AT = (sk[label], BX[label], BY[label])

ao_file = CACHE / "ao.npy"
if FLAT:
    ao = np.ones(n, np.float32)
elif "rebake" in OPT or not ao_file.exists() or ao_file.stat().st_mtime < Path(bpy.data.filepath).stat().st_mtime:
    np.save(ao_file, tl.bake_ao(meshes, AO_SIZE, AO_DISTANCE, AO_SAMPLES))
    log("AO baked, %.0f s" % (time.time() - T0))
if not FLAT:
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
    if FLAT or (SATIN_FLAT and key in FLAT_MATS):    # matte cloth: no sheen to read as satin or leather [mine]
        tone[sel] = M["tone"]
        rough[sel] = M["rough"] if M.get("metal") else max(M["rough"], 0.80)
    elif M["scan"]:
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
# ---------------------------------------------------------------------------------------------------- folds
# The satin's look is its highlights on soft drape folds (the user, 2026-12-04: "the satin look on its own looks plain";
# "use the source and the Sock Hop scarf"). Where the folds fan from: the source and the pack's views (the wrap's
# crossover, the belt knot, the halter neck, the hips; the back panel hangs from the belt's centre). How deep for their
# spacing: the Sock Hop scarf's satin folds, 0.7 mm over 9 mm (passed in game), so depth = 0.078 x spacing; its satin
# wrinkles, 0.5 mm (texlib.drape_wrinkles). Spacings, reach and anchors' exact places are [mine], measured on the model
# 2026-12-04 (mm, workbench): knot (0, 135, 1021), the wrap's low corner (-98, 105, 1293), the bust +-73 x at 1385.
FOLD_RATIO = 0.7 / 9.0
FOLD_SCALE = float(OPT.get("folds", 1.0))
FANS = {  # piece: [(anchor mm, axis, spacing mm, radius mm, reach (full, gone) mm, sector, away)]
    # radius: the folds are `spacing` apart there and start from half of it (closer in they crowd and step); away: the
    # direction off the cloth, where the fan's angle wraps (texlib.fan_folds wraps it along -(axis x z))
    # KN_Top: none since the Marvelous Designer drape (2026-12-04): its folds are in the mesh. The 1.0.0.1 shell had
    # three painted fans (from the wrap's corner over the cups; the halter's gathers at each side of the neck).
    # KN_Skirt: none since the Marvelous Designer drape (2026-12-05): its folds are in the mesh. The first skirt had
    # four painted fans (from the belt knot down the apron, round each side, down the back).
}


def turn_to(pm, anc, axis, away):
    """Points turned about `axis` through `anc` so that fan_folds' wrap direction, -(axis x z), lands on `away`."""
    ax = np.asarray(axis, np.float64) / np.linalg.norm(axis)
    e1 = np.cross(ax, [0.0, 0.0, 1.0] if abs(ax[2]) < 0.9 else [1.0, 0.0, 0.0])
    e1 /= np.linalg.norm(e1)
    a = np.asarray(away, np.float64) - ax * np.dot(away, ax)
    a /= np.linalg.norm(a)
    phi = math.atan2(np.dot(np.cross(-e1, a), ax), np.dot(-e1, a))      # turn -e1 onto a; turn the points the other way
    c, s_ = math.cos(-phi), math.sin(-phi)
    v = pm - np.asarray(anc, np.float32)
    v = v * c + np.cross(ax, v) * s_ + np.outer(v @ ax, ax) * (1 - c)
    return (v + np.asarray(anc, np.float32)).astype(np.float32)


# Round 2 (2026-12-04): round 1's wrinkles (0.5 mm, 12-15 mm across, the scarf's) crumpled the panels like crinkled
# leather and drew wood grain on the tails; the panels' drape folds were too faint at 40 mm. Now the folds are 58 mm
# apart on the skirt, 30 on the top (still 0.078 deep for their spacing) and the wrinkles faint and long [mine].
WRINKLE = dict(KN_Top=(0.10, 80.0, 30.0, None),   # KN_Top: 0.22 before the drape's real folds [mine]
               KN_Skirt=(0.25, 90.0, 35.0, None), KN_TopCords=None,
               KN_Headband=(0.2, 60.0, 14.0, None), KN_HeadbandTails=(0.35, 90.0, 16.0, (1.0, 0.0, 0.0)))   # tails: along them
FOLD_H = np.zeros(n, np.float32)
fold_rep = {}
for name in names:
    if FLAT or (name not in FANS and not WRINKLE.get(name)) or (SATIN_FLAT and PIECE_MAT.get(name) in FLAT_MATS):
        continue
    ps = np.flatnonzero(piece == names.index(name))
    pm = mm[ps].astype(np.float32)
    h = np.zeros(len(ps), np.float32)
    for k, (anc, axis, sp, rad, reach, sector, away) in enumerate(FANS.get(name, [])):
        w = 1.0 - tl.smoothstep(reach[0], reach[1], np.linalg.norm(pm - np.array(anc, np.float32), axis=1))
        if sector:
            ang = np.degrees(np.arctan2(pm[:, 0], pm[:, 1]))                          # 0 front, +90 her left (+x), 180 back
            centre = dict(front=0.0, left=90.0, right=-90.0, back=180.0)[sector]
            off = np.abs((ang - centre + 180.0) % 360.0 - 180.0)
            w = w * (1.0 - tl.smoothstep(35.0, 55.0, off))
        whole = max(4, round(2 * math.pi * rad / sp))                                  # whole folds round: no seam at the wrap
        h += w * tl.fan_folds(turn_to(pm, anc, axis, away), anc, axis, FOLD_RATIO * sp * FOLD_SCALE, spacing=sp,
                              r0=whole * sp / (2 * math.pi), bend=0.0, length=sp * 4, start=(rad * 0.5, rad),
                              warp=sp * 0.2, seed=900 + 17 * k + len(name))
    if WRINKLE.get(name):
        amp, along, across, ax = WRINKLE[name]
        h += tl.drape_wrinkles(pm, amp * FOLD_SCALE, along=along, across=across, warp=12.0, warp_scale=60.0,
                               seed=671 + len(name), axis=ax)
    FOLD_H[ps] = h
    fold_rep[name] = dict(p95_mm=round(float(np.percentile(np.abs(h), 95)), 2), max_mm=round(float(np.abs(h).max()), 2))
H += FOLD_H

# ---------------------------------------------------------------------------------------------------- knit creases
# The leggings' creases where the leg bends (the user, 2026-12-06: "giving the leggings some creasings where the legs
# bend, like behind the knee"; "go ahead with the knee and ankle creases"), in the normal map as Derethee's stockings
# (references/folds.md, the stockings' 7 mm / 1.4 mm). Placed by the body's bend field (foldlib.body_field) with the
# ankle's flexion weighted in (CREASE_WEIGHTS), traced on the legging's outer face (KN_Side 0) within each window,
# soft (the shorts' lesson: sharp valleys read as contour lines). Neither reference shows creases there: the source is
# a front view, straight legs; the pack's back view is smooth. Measured on the outer face 2026-12-06 (x > 0, these
# weights): behind the knee (z 0.52-0.60) compression p50 0.085, p90 0.138, max 0.179, ridges across the leg; the front
# of the ankle (z 0.08-0.12) p50 0.039, max 0.046; above the ankle strap and along the shin 0. The knee's front and
# sides (0.03-0.08, ridges running up the leg) are left out: the user asked for behind the knee. Painted creases do not
# move with the leg, so they stay shallow (depth below Derethee's). Spacing, depth, thresholds and weights are [mine].
CREASE_WEIGHTS = dict(ankle_up_20=2.0, toe_off=1.0, ankle_down_30=0.5)
CREASES = {   # z window (m), back-facing faces only, spacing mm, seed / stop / full compression, depth mm (ridge to valley)
    "knee": dict(z=(0.48, 0.64), back=True, spacing=8.0, seed=0.10, stop=0.04, full=0.15, depth=0.9),
    "ankle": dict(z=(0.05, 0.20), back=False, spacing=6.0, seed=0.035, stop=0.02, full=0.045, depth=0.6),
}
CREASE_BIAS, CREASE_TONE = 0.4, (0.02, 0.08)          # valleys' share of the depth; ridge lighter, valley darker [mine]
CREASE_SCALE = float(OPT.get("crease-scale", 1.0))     # --crease-scale: every crease's depth times this, for a trial
crease_rep = {}
if "KN_Legging" in names and not FLAT and OPT.get("creases", "1") == "1":
    import foldlib as fl
    lo_ = bpy.data.objects["KN_Legging"]
    cfg_key = json.dumps(dict(c=CREASES, w=CREASE_WEIGHTS))
    cache = CACHE / "creases.json"
    blend_t = Path(bpy.data.filepath).stat().st_mtime
    old = json.loads(cache.read_text()) if cache.is_file() else None
    if old and old["key"] == cfg_key and old["blend_mtime"] == blend_t and "recrease" not in OPT:
        traced = {k: [[(Vector(p[:3]), p[3]) for p in c] for c in cs] for k, cs in old["curves"].items()}
    else:
        field = fl.body_field(bpy.data.objects["HUM_F_NKD_Body_A_Mesh"], bpy.data.objects["Armature"],
                              {**fl.POSE_WEIGHTS, **{k.replace("_", "-"): w for k, w in CREASE_WEIGHTS.items()}})
        me_ = lo_.data
        side_ = np.zeros(len(me_.polygons), np.int64)
        me_.attributes["KN_Side"].data.foreach_get("value", side_)
        W_, R_ = lo_.matrix_world, lo_.matrix_world.to_3x3()
        cen = np.array([tuple(W_ @ f.center) for f in me_.polygons])
        nrm_ = np.array([tuple((R_ @ f.normal).normalized()) for f in me_.polygons])
        traced = {}
        for k, c in CREASES.items():
            faces_ = (side_ == 0) & (cen[:, 2] > c["z"][0]) & (cen[:, 2] < c["z"][1]) & ((nrm_[:, 1] < 0.25) if c["back"] else True)
            traced[k] = fl.piece_curves(lo_, field, c["spacing"] / 1000, c["seed"], c["stop"], faces=faces_,
                                        allowed=lambda q, c=c: c["z"][0] < q.z < c["z"][1])
        cache.write_text(json.dumps(dict(key=cfg_key, blend_mtime=blend_t, curves={
            k: [[list(map(float, p)) + [float(cv)] for p, cv in cs] for cs in v] for k, v in traced.items()})))
    lg = np.flatnonzero(piece == names.index("KN_Legging"))
    for k, c in CREASES.items():
        f_ = fl.texel_folds(P, lg[(P[lg, 2] > c["z"][0] - .02) & (P[lg, 2] < c["z"][1] + .02)], traced[k], c["spacing"] / 1000)
        sel = f_["i"]
        if not len(sel):
            crease_rep[k] = dict(curves=len(traced[k]), texels=0)
            continue
        along = np.clip(1 + 0.3 * tl.fbm(mm[sel], 30.0, 2, 361 + len(k)), 0.5, 1.4)      # each crease's depth varies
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

# Crests a little lighter and glossier, valleys darker and more matte (folds.md section 5: +3 % / -8 %), so the highlight
# breaks along the folds the way satin's does; only on the satin.
sat = (mat == "satin")
fh = np.clip(FOLD_H / 1.5, -1, 1)
tone[sat] *= (1 + np.where(fh[sat] > 0, 0.03, 0.08) * fh[sat])
rough[sat] -= 0.06 * fh[sat]
log("folds", json.dumps(fold_rep))
if FLAT:
    PAINT_H[:] = 0
H += PAINT_H
tone *= PAINT_TONE

# ---------------------------------------------------------------------------------------------------- painted wrinkles
# The image model repaints a lit render of the top (tools/render_kunoichi_textured.py, shot paint_top_front) as the
# source's satin, keeping every outline (reference/game/kunoichi/refpack/prompts/paint-top-*.txt). Read back per pixel,
# per kind of cloth (red, white): log(painting / render), each averaged over its own kind's pixels only, so a band's
# edge doesn't bleed into the red. The broad part (box blur PAINT_BROAD px, twice: about 25 mm) is dropped: the sheen
# across the bust is the game's light on the drape's real shape, and baked in it would read as painted on when she
# turns. What is left, the wrinkles, becomes height (luminance as height: a lit crest high, a crease low), scaled so its
# p95 is PAINT_DEPTH mm, and a little darkening in the creases. Each texel takes the views it faces (weight cos^2).
# Numbers are [mine], 2026-12-04, for the first trial.
PAINT_VIEWS = {"front": (0, 1.44, "paint_top_front", "paint-top-front"),     # the back is bare: the sides are the rest
               "90": (90, 1.44, "paint_top_90", "paint-top-90"), "270": (270, 1.44, "paint_top_270", "paint-top-270")}   # name: (degrees, centre height, render, painting)
PAINT_PIECES = ("KN_Top", "KN_TopBands")
PAINT_DIR = ROOT / "reference/game/kunoichi/refpack"
PAINT_PXMM, PAINT_BROAD = 2.4, 30
# Trial a (2026-12-04) read as glossy vinyl: the model's faint grain over the bust became pebbles, and roughness 0.40
# was a wet highlight. The wrinkles are smoothed over PAINT_SMOOTH px (box, twice: about 1.5 mm) and fade out at the
# cloth's edge instead of stopping there (a hard stop drew height steps).
PAINT_SMOOTH = int(OPT.get("paint-smooth", 4))
PAINT_DEPTH = float(OPT.get("paint-depth", 0.5))     # trial b and 1.0.0.4 D
paint_rep = None
if OPT.get("paint"):
    views = {k: PAINT_VIEWS[k] for k in OPT["paint"].split(",")}
    body_ = next(o for o in bpy.context.scene.objects if o.type == "MESH" and o.name.endswith("_NKD_Body_A_Mesh"))
    floor = min((body_.matrix_world @ v.co).z for v in body_.data.vertices)
    on = np.isin(piece, [names.index(nm_) for nm_ in PAINT_PIECES if nm_ in names])
    kinds = dict(red=on & (mat == "satin"), white=on & (mat == "white"))
    band = np.zeros(n, np.float64)
    paint_rep = dict(views={}, pieces=PAINT_PIECES)
    for kind, tsel in kinds.items():
        ts_ = np.flatnonzero(tsel)
        num, wsum = np.zeros(len(ts_)), np.zeros(len(ts_))
        for view, (deg, centre_h, base_name, paint_name) in views.items():
            base = tl.load_png(PAINT_DIR / "paint" / f"{base_name}.png")[..., :3].astype(np.float64)
            pnt = tl.load_png(PAINT_DIR / "out" / f"{paint_name}.png")[..., :3].astype(np.float64)
            assert base.shape == pnt.shape, (base.shape, pnt.shape)
            lb, lp = tl.lin(base) @ LUM, tl.lin(pnt) @ LUM
            if kind == "red":
                is_k = (base[..., 0] > 1.6 * base[..., 1]) & (base[..., 0] > 1.3 * base[..., 2])
            else:
                is_k = (lb > 0.30) & (base[..., 0] < 1.15 * base[..., 1])
            is_k = is_k.astype(np.float64)
            L = np.log(np.clip(lp, 1e-4, None) / np.clip(lb, 1e-4, None)) * is_k
            near = lambda a_, r_: tl.box_blur(a_, r_)
            cov1, cov2 = near(is_k, 1), near(near(is_k, PAINT_BROAD), PAINT_BROAD)
            covs = near(near(is_k, PAINT_SMOOTH), PAINT_SMOOTH) if PAINT_SMOOTH else cov1
            fine_ = (near(near(L, PAINT_SMOOTH), PAINT_SMOOTH) if PAINT_SMOOTH else near(L, 1)) / np.maximum(covs, 1e-5)
            broad = near(near(L, PAINT_BROAD), PAINT_BROAD) / np.maximum(cov2, 1e-5)
            wr = (fine_ - broad) * tl.smoothstep(0.5, 0.9, covs) * tl.smoothstep(0.15, 0.35, cov2)
            hgt, wid = lb.shape
            r_ = math.radians(deg)
            toward = np.array([math.sin(r_), math.cos(r_), 0.0])
            right = np.array([math.cos(r_), -math.sin(r_), 0.0])
            x = wid / 2 - 0.5 + (P[ts_] @ right) * 1000 * PAINT_PXMM
            y = hgt / 2 - 0.5 + (P[ts_, 2] - floor - centre_h) * 1000 * PAINT_PXMM
            inside = (x > 0) & (x < wid - 1) & (y > 0) & (y < hgt - 1)
            w = np.clip(N[ts_].astype(np.float64) @ toward, 0, 1) ** 2 * inside
            num += w * tl.bilinear(wr, x, y, wrap=False)
            wsum += w
            paint_rep["views"].setdefault(view, {})[kind] = dict(
                pixels=int(is_k.sum()), wrinkle_log_p5_50_95=[round(float(v), 3) for v in np.percentile(wr[is_k > 0], (5, 50, 95))])
        band[ts_] = num / (wsum + 0.15)
    painted = on & (np.abs(band) > 0)
    scale = PAINT_DEPTH / max(float(np.percentile(np.abs(band[painted]), 95)), 1e-6)
    H[on] += (scale * band[on]).astype(np.float32)
    tone[on] *= np.clip(np.exp(0.5 * np.minimum(band[on], 0)), 0.80, 1.0).astype(np.float32)    # creases a little darker
    rough[kinds["red"]] = float(OPT.get("paint-rough", 0.85))       # the user picked 0.85 in game (1.0.0.4 test D)
    rough[kinds["white"]] = float(OPT.get("paint-rough", 0.85)) + 0.05
    paint_rep.update(depth_p95_mm=PAINT_DEPTH, mm_per_log=round(scale, 3), painted_texels=int(painted.sum()),
                     height_p5_50_95_mm=[round(float(v), 3) for v in np.percentile(scale * band[painted], (5, 50, 95))])
    log("painted wrinkles", json.dumps(paint_rep))

# Trial b (2026-12-04): "the wrinkles look great. but the material itself looks, again, like leather." It was smooth (the
# flat build) at roughness 0.40-0.55. The satin camisole of SLGerie (a well-made mod, CHAR_BASE_AlphaTest, no special
# shader) carries its look in the maps alone [measured, CMS_Cami_v2 over HUM_F's upper abdomen at 2.66 texels/mm]: a
# diagonal twill of 0.82 mm in the BM (fine luminance spread 53 % of the mean) and the NM (24 deg median tilt), and
# roughness 0.89 (p5-p95 0.83-0.95). --weave=<mm> draws such a twill on the painted pieces' satin and white: ridges at
# --weave-deg off the weft [mine, 45], round the body as a cylinder (the weft runs round it, the warp up it; on faces
# turned up or down the warp runs out from the axis instead, blended by the normal), height --weave-amp mm and tone
# spread --weave-tone [mine]. The seam of the angle is at the back's centre.
weave_rep = None
if OPT.get("weave"):
    period = float(OPT["weave"])
    w_deg, w_amp, w_tone = (float(OPT.get(k, d)) for k, d in (("weave-deg", 45), ("weave-amp", 0.06), ("weave-tone", 0.20)))
    on_w = np.isin(piece, [names.index(nm_) for nm_ in PAINT_PIECES if nm_ in names]) & np.isin(mat, ("satin", "white"))
    ws = np.flatnonzero(on_w)
    Pm = mm[ws].astype(np.float64)
    cx, cy = np.median(Pm[:, 0]), np.median(Pm[:, 1])
    r = np.hypot(Pm[:, 0] - cx, Pm[:, 1] - cy)
    s = np.arctan2(Pm[:, 0] - cx, Pm[:, 1] - cy) * r                     # along the weft, round the body
    nz2 = np.clip(N[ws, 2].astype(np.float64), -1, 1) ** 2
    ca, sa = math.cos(math.radians(w_deg)), math.sin(math.radians(w_deg))
    ridge = lambda u_, v_: np.sin(2 * math.pi * (u_ * ca + v_ * sa) / period)
    h = (1 - nz2) * ridge(s, Pm[:, 2]) + nz2 * ridge(s, -np.sign(N[ws, 2]) * r)
    H[ws] += (w_amp * h).astype(np.float32)
    tone[ws] *= (1 + w_tone * 0.5 * h).astype(np.float32)
    weave_rep = dict(period_mm=period, deg=w_deg, amp_mm=w_amp, tone=w_tone, texels=int(len(ws)),
                     texels_per_period_median=round(float(np.median(tpm[ws])) * period / 1000, 2))
    log("weave", json.dumps(weave_rep))
log("materials", {k: int((mat == k).sum()) for k in sorted(set(mat.tolist()))}, "%.0f s" % (time.time() - T0))

# The badge: discreet, as on Pop Princess (the user, 2026-12-04): a woven label in the satin's own red, a little darker and
# more matte, a darker stitched border, the lettering darker still and pressed in, flat under the folds.
BADGE_ART, BADGE_PX = ROOT / "shared/badge/badge-natural20.png", 40.0
badge_rep = None
if BADGE_AT is not None:
    pb, X, Y = BADGE_AT
    ink, deep, _ = tl.decal(BADGE_ART, BADGE_PX, X, Y)
    edge_d = np.minimum(57.0 / 2 - np.abs(X), 23.5 / 2 - np.abs(Y))
    cover = tl.smoothstep(-0.4, 0.4, edge_d).astype(np.float32)
    H[pb] = H[pb] * (1 - cover) + cover * 0.04                      # the label lies flat: no folds or weave under it
    FOLD_H[pb] *= (1 - cover)
    tone[pb] *= (1 - 0.08 * cover)
    rough[pb] = np.clip(rough[pb] + 0.12 * cover, 0, 0.95)
    th, hole = tl.stitch(edge_d - 1.2, np.where(np.abs(X) > np.abs(Y) * 57.0 / 23.5, Y, X), 0.0, 2.6, 0.5)
    th, hole = th * cover, hole * cover
    tone[pb] *= (1 - 0.15 * th)
    H[pb] += 0.05 * th - 0.04 * hole
    tone[pb] *= (1 - 0.30 * ink)
    H[pb] -= (0.05 * deep).astype(np.float32)
    rough[pb] -= 0.08 * ink
    badge_rep = dict(texels=int(len(pb)), letters_texels=int((ink > 0.5).sum()), px_per_mm=round(float(np.median(tpm[pb])) / 1000, 2),
                     span_mm=[round(float(np.ptp(X)), 1), round(float(np.ptp(Y)), 1)])
if ITEM == "clothes":
    log("badge", json.dumps(badge_rep) if badge_rep else "off (--badge=1 to draw it)")

# ---------------------------------------------------------------------------------------------------- shade, encode
if SATIN_FLAT:                                   # the flat cloth has no baked shadow, as the clothes
    ao = np.where(np.isin(mat, list(FLAT_MATS)), 1.0, ao).astype(np.float32)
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
PREV = OUT or CACHE                                                    # a trial (--out) keeps its previews beside its maps
for k, arr in prev.items():
    tl.write_png(PREV / f"preview_{k}.png", arr)
tl.write_png(PREV / "preview_pm.png", maps["PM"])
# the footwear's lifted feet are a bare-skin mesh (KN_FootSkin, exported ..._Skin): without skin_suffix they took the
# item's red dye in game (1.0.0.17); the builder refuses that since 2026-12-06
SKIN = dict(skin_suffix="_Skin") if ITEM == "footwear" else {}
# the Top, Skirt and Fan carries the fan on a second set, the Headband's maps (tools/export_kunoichi.py, 2026-12-06): its
# layer_suffix, and the fan wood's Leather_Primary from that item
if ITEM == "clothes":
    SKIN = dict(layer_suffix="_Fan")
    colours["Leather_Primary"] = json.loads((ROOT / "projects/kunoichi-accessories/art/material.json")
                                            .read_text(encoding="utf-8"))["colors"]["Leather_Primary"]
MATJSON.write_text(json.dumps(dict(shader=SHADER, normal_encoding="bg3-ag", mask_slots=MASKS, **SKIN, colors=colours), indent=2)
                   + "\n", encoding="utf-8", newline="\n")


def stats(sel):
    return dict(texels=int(sel.sum()), tone=[round(float(x), 3) for x in np.percentile(tone[sel], (5, 50, 95))],
                rough=[round(float(x), 3) for x in np.percentile(rough[sel], (5, 50, 95))],
                tilt_deg=round(float(tilt[sel].mean()), 2), tilt_p99=round(float(np.percentile(tilt[sel], 99)), 1))


rep = dict(item=ITEM, size=SIZE, texels=n, fill=round(n / SIZE ** 2, 3), clear_block=list(clear), scans=scan_rep, drawn=drawn,
           badge=badge_rep, folds=fold_rep, creases=crease_rep, painted=paint_rep, weave=weave_rep, colours=colours, solved=solved, tone_over_1_share=clipped, height_steps=steps,
           materials={k: stats(mat == k) for k in sorted(set(mat.tolist()))}, seconds=round(time.time() - T0))
REPORT.write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8", newline="\n")
log(json.dumps({k: rep[k] for k in ("colours", "drawn", "tone_over_1_share", "height_steps", "seconds")}))
log(json.dumps(rep["materials"]))
