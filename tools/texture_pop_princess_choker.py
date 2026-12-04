"""Pop Princess Outfit, stage 6: the maps of the Choker and Navel Bar item, on the stage-5 UVs (tools/uv_pop_princess_choker.py).

  blender.cmd --background reference/game/workbench/pop-princess.blend --python-exit-code 1
      --python tools/texture_pop_princess_choker.py -- [--out=<dir>] [--pitch=10.5] [--bars=1] [--cord_h=0.25]

It never saves the .blend. Writes projects/pop-princess-choker/art/textures/{BM,NM,PM,MSK}.png, art/material.json and
review/stage6-texture.json; the previews go to reference/game/workbench/build-pop-princess-choker-tex/. --out=<dir> writes
everything there instead (candidates).

- The lace band. Its UVs are an exact linear map of the band's own coordinates (stage 5: u by arc length s round the
  middle row from the throat, v by height h up the band, at D texels a millimetre), so the lace is drawn straight from (s, h)
  per texel, gutters included: each strip's pattern runs on past its ends, so filtering at a cut samples the same lace as
  the strip beside it. The design follows the user's example (projects/pop-princess/reference/source/choker-example.png):
  solid edges and one row of diamond openwork. Every size here is [mine], read off that photo's proportions:
  - EDGE mm of solid tape top and bottom, a faint weave, its outer 0.6 mm rounded;
  - a chain of diamonds between them, PITCH mm apart (fitted to a whole number round the band, a diamond centred on
    the throat), outlined by a raised cord CORD mm wide, the cord running along the tape's inner edge too;
  - in each diamond a dot (point d'esprit) held by four bars, the rest open (alpha 0); the user picked the bars over
    the dot alone (--bars=0) on 2026-12-03 (review/stage6-sheet.png, B);
  - the triangles between the diamonds and the tape filled with a fine net (relief only, opaque).
  Alpha ramps over one texel at every hole's edge, so the cut is clean in the mips.
- The navel bar: plain polished silver, Metal_Primary at Derethee's silver (the Aerobics eyelets' target, passed in game).
Dyes: the lace Cloth_Primary, default black (the user: "choker default black"), the bar Metal_Primary. BM values reach the game
as linear, so the lace's default is solved from the linear mean tone (as the Y2K scripts do).
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import texlib as tl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in ARGS if a.startswith("--"))
PROJECT = ROOT / "projects/pop-princess-choker"
CACHE = ROOT / "reference/game/workbench/build-pop-princess-choker-tex"
OUT = Path(OPT["out"]).resolve() if "out" in OPT else None
TEX, MATJSON = (OUT, OUT / "material.json") if OUT else (PROJECT / "art/textures", PROJECT / "art/material.json")
REPORT = (OUT or PROJECT / "review") / "stage6-texture.json"
PREVIEW = OUT or CACHE
for d in (TEX, PREVIEW, REPORT.parent, CACHE):
    d.mkdir(parents=True, exist_ok=True)

UV = json.loads((PROJECT / "review/stage5-uv.json").read_text(encoding="utf-8"))
SIZE = UV["size"]
CH = UV["pieces"]["PP_Choker"]
D, L, HB = CH["texels_per_mm"], CH["round_mm"], CH["height_mm"]        # texels a mm, mm round, mm up the band
SIGN = -1.0 if CH["u_runs"] == "-s" else 1.0
MARGIN = UV["margin_px"]

# the lace [mine, see above]
EDGE = float(OPT.get("edge", 3.0))                                     # solid tape, mm
PITCH0 = float(OPT.get("pitch", 10.5))
COUNT = int(round(L / PITCH0))
PITCH = L / COUNT                                                      # whole repeats round the band
CORD, CORD_H = 1.1, float(OPT.get("cord_h", 0.25))                     # the outline cord: width, height (mm)
DOT_R, DOT_H = 1.25, 0.30
BAR_W, BAR_H = 0.55, 0.14
BARS = OPT.get("bars", "1") == "1"
NET_PITCH, NET_W, NET_H = 1.0, 0.18, 0.06
TONE = dict(tape=0.78, cord=0.92, net=0.66, dot=0.88, bar=0.82)
ROUGH = dict(tape=0.70, cord=0.55, net=0.78, dot=0.58, bar=0.65)
BLACK_LIN = 0.018                                                      # the lace's look, linear [mine]: a soft black
SILVER = (0.712, 0.702, 0.712)                                         # sRGB, Derethee's silver (tools/texture_aerobics_footwear.py)
BAR_TONE, BAR_ROUGH = 0.92, 0.20                                       # [mine: polished]


def log(*a):
    print("OUT", *a, flush=True)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def lace(S, Hh):
    """Per texel of the band, from s (mm round from the throat) and h (mm up): height (mm), tone, roughness, alpha, and
    which part it is (for the report)."""
    y = Hh - HB / 2
    ya = np.abs(y)
    ym = HB / 2 - EDGE                                                 # the diamonds' half height: their tips on the tape
    ds = np.mod(S + PITCH / 2, PITCH) - PITCH / 2                       # from the nearest diamond's centre, -P/2..P/2
    m = 2 * ym / PITCH
    k = math.sqrt(1 + m * m)
    yz = ym * (1 - 2 * np.abs(ds) / PITCH)                             # the diamond's outline at this s
    d_out = (ya - yz) / k                                              # mm outside the diamond (approx., >0 outside)
    d_cord = np.minimum(np.abs(d_out), np.abs(ya - ym))                # to the nearest cord: the outline or the tape's edge
    r = np.hypot(ds, y)
    # material where the signed distance is positive
    sd = np.maximum.reduce([d_out + CORD / 2, ya - ym + CORD / 2, DOT_R - r] +
                           ([BAR_W / 2 - np.abs(ds), BAR_W / 2 - ya] if BARS else []))
    alpha = np.clip(0.5 + sd * D, 0, 1)
    tape = ya >= ym
    net = (~tape) & (d_out > CORD / 2)
    cord = d_cord < CORD / 2
    dot = r < DOT_R
    bar = BARS & (~cord) & (~dot) & (~net) & ((np.abs(ds) < BAR_W / 2) | (ya < BAR_W / 2))
    # heights, mm
    H = np.zeros_like(S)
    weave = 0.025 * np.sin(2 * np.pi * S / 0.45) * np.sin(2 * np.pi * Hh / 0.45)
    H = np.where(tape, weave - 0.15 * smooth(HB / 2 - 0.6, HB / 2, ya), H)
    f1 = (S * 0.5 + y * 0.866) / NET_PITCH
    f2 = (S * 0.5 - y * 0.866) / NET_PITCH
    e = np.minimum(np.abs(f1 - np.round(f1)), np.abs(f2 - np.round(f2))) * NET_PITCH       # mm to the nearest net thread
    th = np.clip(1 - (e / (NET_W / 2)) ** 2, 0, 1)
    H = np.where(net, -0.05 + NET_H * th, H)
    q = np.clip(d_cord / (CORD / 2), 0, 1)
    H = np.maximum(H, CORD_H * (1 - q * q) ** 2 * (d_cord < CORD / 2))
    qd = np.clip((r / DOT_R) ** 2, 0, 1)
    H = np.maximum(H, DOT_H * (1 - qd) ** 2 * dot)
    if BARS:
        qb = np.clip(np.minimum(np.abs(ds), ya) / (BAR_W / 2), 0, 1)
        H = np.maximum(H, BAR_H * (1 - qb * qb) ** 2 * bar)
    tone = np.full_like(S, TONE["tape"])
    rough = np.full_like(S, ROUGH["tape"])
    for name, sel in (("net", net), ("bar", bar), ("dot", dot), ("cord", cord)):
        tone = np.where(sel, TONE[name], tone)
        rough = np.where(sel, ROUGH[name], rough)
    crest = np.clip(H / CORD_H, 0, 1)                                  # a lighter, glossier crest on the raised threads
    tone = tone * (0.92 + 0.08 * crest)
    part = np.select([cord, dot, bar, net, tape], [1, 2, 3, 4, 5], 0)
    return H, tone, rough, alpha, part


# ------------------------------------------------------------------------------------------------ the band, per strip
maps_band = []                                                         # (ya, yb, xa, xb, H, tone, rough, alpha, part, inside)
for st in CH["strips"]:
    x0, y0 = st["at_px"]
    wl = st["length_mm"] * D
    xa, xb = max(0, x0 - MARGIN), min(SIZE, int(math.ceil(x0 + wl)) + MARGIN)
    ya_, yb_ = max(0, y0 - MARGIN // 2), min(SIZE, int(math.ceil(y0 + HB * D)) + MARGIN // 2)
    X, Y = np.meshgrid(np.arange(xa, xb) + 0.5, np.arange(ya_, yb_) + 0.5)
    S = st["s0_mm"] + ((x0 + wl - X) if SIGN < 0 else (X - x0)) / D
    Hh = np.clip((Y - y0) / D, 0, HB)
    H, tone, rough, alpha, part = lace(S, Hh)
    inside = (X >= x0) & (X <= x0 + wl) & (Y >= y0) & (Y <= y0 + HB * D)
    maps_band.append((ya_, yb_, xa, xb, H, tone, rough, alpha, part, inside))

# ------------------------------------------------------------------------------------------------ the bar
nb = bpy.data.objects["PP_NavelBar"]
mb = tl.mesh_arrays(nb, {"group": "PP_UVGroup", "region": "PP_Region"})
bake = tl.bake_texels([mb], SIZE)
idx, P = bake["idx"], bake["P"]
n = len(idx)
fine = tl.fbm(P * 1000 / 1.5, 1.0, 2, seed=31)
fine = fine - fine.mean()
tone_b = (BAR_TONE * (1 + 0.02 * fine)).astype(np.float32)
rough_b = (BAR_ROUGH + 0.04 * fine).astype(np.float32)
metal_b = np.ones(n, np.float32)
nrm_b = np.tile(np.array([0, 0, 1], np.float32), (n, 1))
dye_b = np.array(["Metal_Primary"] * n)
log("bar texels", n)

# ------------------------------------------------------------------------------------------------ colours
opaque = np.concatenate([(b[7] > 0.5)[b[9]] for b in maps_band])
tones = np.concatenate([b[5][b[9]] for b in maps_band])
mean_lace = float(tones[opaque].mean())
w_cp, w_mp = tl.cone_weight(tl.CONES["Cloth_Primary"]), tl.cone_weight(tl.CONES["Metal_Primary"])
colours = {"Cloth_Primary": [round(BLACK_LIN / mean_lace / w_cp, 4)] * 3,
           "Metal_Primary": [round(float(x), 4) for x in np.clip(tl.lin(SILVER) / (float(tone_b.mean()) * w_mp), 0, 1)]}
assert max(max(v) for v in colours.values()) <= 1, colours

# ------------------------------------------------------------------------------------------------ encode
atlas = tl.Atlas(SIZE, idx, 24)
maps = tl.encode_maps(atlas, tone_b, nrm_b, rough_b, metal_b, dye_b, None, "Metal_Primary")
prev = tl.preview_maps(atlas, tone_b, nrm_b, dye_b, colours, as_built=True)
cp = np.array(tl.CONES["Cloth_Primary"], np.float32)
lace_rgb = np.array(colours["Cloth_Primary"], np.float32) * w_cp
tilts, parts, opens = [], [], []
for ya_, yb_, xa, xb, H, tone, rough, alpha, part, inside in maps_band:
    su = np.gradient(H, 1 / D, axis=1)                                 # mm per mm along +U (columns) and +V (rows)
    sv = np.gradient(H, 1 / D, axis=0)
    nrm = np.stack([-su, -sv, np.ones_like(su)], -1)
    nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)
    blk = (slice(ya_, yb_), slice(xa, xb))
    maps["BM"][blk] = np.stack([tone, tone, tone, alpha], -1)
    maps["NM"][blk] = np.stack([np.zeros_like(H), 0.5 - 0.5 * nrm[..., 1], nrm[..., 2], 0.5 + 0.5 * nrm[..., 0]], -1)
    maps["PM"][blk] = np.stack([np.zeros_like(H), rough, np.ones_like(H), np.ones_like(H)], -1)
    maps["MSK"][blk] = np.concatenate([np.broadcast_to(cp, H.shape + (3,)), np.ones(H.shape + (1,), np.float32)], -1)
    alb = tl.srgb(tone[..., None] * lace_rgb)
    prev["albedo"][blk] = np.concatenate([alb, alpha[..., None]], -1)
    prev["normal"][blk] = np.stack([0.5 + 0.5 * nrm[..., 0], 0.5 + 0.5 * nrm[..., 1], 0.5 + 0.5 * nrm[..., 2], np.ones_like(H)], -1)
    keep = inside & (alpha > 0.5)
    tilts.append(tl.tilt_degrees(nrm[keep].reshape(-1, 3)))
    parts.append(part[keep])
    opens.append(alpha[inside] < 0.5)
tilt_band, part_band, open_band = np.concatenate(tilts), np.concatenate(parts), np.concatenate(opens)
tilt_bar = tl.tilt_degrees(nrm_b)
prev["pm"] = maps["PM"]
tl.check_finite(**{k: v for k, v in maps.items()})
for k, arr in maps.items():
    tl.write_png(TEX / f"{k}.png", arr)
for k, arr in prev.items():
    tl.write_png(PREVIEW / f"preview_{k}.png", arr)

mat = {"shader": "CHAR_BASE_AlphaTest", "two_sided_suffix": "_2S", "normal_encoding": "bg3-ag", "mask_slots": [],
       "colors": colours}
if MATJSON.exists():
    old = json.loads(MATJSON.read_text(encoding="utf-8"))
    old["colors"] = colours
    mat = old
MATJSON.write_text(json.dumps(mat, indent=2) + "\n", encoding="utf-8", newline="\n")
names = {1: "cord", 2: "dot", 3: "bar", 4: "net", 5: "tape"}
rep = dict(size=SIZE, texels_per_mm=D, round_mm=L, height_mm=HB, edge_mm=EDGE, pitch_mm=round(PITCH, 3), repeats=COUNT,
           bars=BARS, colours=colours, black_linear=BLACK_LIN, lace_mean_tone=round(mean_lace, 3),
           open_share_of_band=round(float(open_band.mean()), 3),
           tilt_deg={**{names[p]: round(float(tilt_band[part_band == p].mean()), 2) for p in names if (part_band == p).any()},
                     "bar": round(float(tilt_bar.mean()), 2)},
           texels=dict(band_inside=int(sum(b[9].sum() for b in maps_band)), bar=n),
           sources="none: drawn from the band's own coordinates; no scans")
REPORT.write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8", newline="\n")
log("report", json.dumps(rep))
