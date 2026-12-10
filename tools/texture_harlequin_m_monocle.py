"""Harlequin Outfit, Body Type 2 (HUM_M): the monocle's maps (the Finery's Body Type 2 visual; Body Type 1's glove keeps
its own maps and colours). Our own maps on Larian's UVs (tools/create_harlequin_m_monocle.py; never Larian's textures):

  art/textures/HUM_M_BM/NM/PM/MSK.png        the rim, its galleries and lug, the knot, the frayed end and the cord
  art/textures/HUM_M_Glass_BM/NM/PM.png      the lens, on the glass material (material.json bodies.HUM_M.glass_suffix)

  blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/texture_harlequin_m_monocle.py -- [--out=<dir>]

The conventions are tools/texture_harlequin_m_painted.py's (the suit's) through the same texlib calls (bake_texels,
Atlas, encode_maps: greyscale BM tone, bg3-ag NM, PM R metal / G roughness, MSK dye cones):

  Metal_Primary    rim, galleries, lug and the knot (a gold whipping that binds the cord's two strands)
                   default: the Harlequin Costume's gold (projects/harlequin-motley/art/material.json)
  Cloth_Secondary  the cord (black silk), its loop round the lug and its frayed end
                   default: the Finery's own Cloth_Secondary (this item's art/material.json "colors", the glove's): the
                   item has one dye preset, so a channel has one default for both bodies

Gold: the suit's "goldmetal" (tone 0.82, roughness 0.28, metal 1.0). Silk: tone 0.45 [mine, near the suit's satin
0.42], roughness 0.70 (the main session's), metal 0. The cord's cards all show one tile (CORD_TILE: u across the
strand, v along it, 1.06 x 10.08 mm a card, median), so it carries one strand's relief: a round section across (a
normal tilted up to RELIEF_ROUND) and fine twisted plies along (PLY_PITCH_MM, RELIEF_PLY) [mine: light]. The rest is flat:
Larian's mesh carries the rim's shape. The knot and the end are each their own UV islands in Larian's layout.
Lens (its own small set, Larian's lens UVs, LENS_SIZE): clear glass with a faint violet tint (the main session's choice,
2026-12-10: it ties the lens to the costume's purple and sets it apart from Larian's), alpha LENS_ALPHA at the centre to
LENS_EDGE_ALPHA at the edge (the shader adds 2 x (1 - N.V)^3 toward grazing angles; Larian's lens is 0.20-0.75, 0.44
mean), roughness 0.10, metal 0 [mine]. Glass takes no dye (docs/windows-workflow.md, glass_suffix): the tint is fixed.
Previews for tools/render_harlequin_m_monocle.py go to reference/game/workbench/build-harlequin-m-tex-monocle/. The
workbench is never saved.
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import texlib as tl  # noqa: E402
from create_harlequin_m_monocle import CORD_TILE  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in ARGS if a.startswith("--"))
PROJECT = ROOT / "projects/harlequin-glove"
OUT = Path(OPT["out"]).resolve() if "out" in OPT else None
TEX, MATJSON = (OUT, OUT / "material.json") if OUT else (PROJECT / "art/textures", PROJECT / "art/material.json")
CACHE = ROOT / "reference/game/workbench/build-harlequin-m-tex-monocle"
for d in (TEX, CACHE):
    d.mkdir(parents=True, exist_ok=True)
SIZE, LENS_SIZE = 1024, 256
GOLD = dict(dye="Metal_Primary", tone=0.82, rough=0.28, metal=1.0)        # the suit's "goldmetal"
SILK = dict(dye="Cloth_Secondary", tone=0.45, rough=0.70, metal=0.0)
RELIEF_ROUND = 0.55            # the strand's section: the normal's sideways share at the card's edges [mine]
PLY_PITCH_MM, RELIEF_PLY = 2.4, 0.10     # twisted plies along the strand, a light ripple [mine]
CARD_MM = (1.06, 10.08)        # a cord card across (u) and along (v), median (create-import.json "cord_cards")
LENS_TINT = (0.62, 0.55, 0.80)            # linear, a faint violet: the costume's purple well toward white [mine]
LENS_ALPHA, LENS_EDGE_ALPHA, LENS_ROUGH = 0.16, 0.30, 0.10                # [mine]
mj = json.loads((PROJECT / "art/material.json").read_text(encoding="utf-8"))
MOTLEY = json.loads((ROOT / "projects/harlequin-motley/art/material.json").read_text(encoding="utf-8"))["colors"]
COLOURS = {"Cloth_Secondary": mj["colors"]["Cloth_Secondary"], "Metal_Primary": MOTLEY["Metal_Primary"]}

parts = [("HQM_Monocle", GOLD), ("HQM_MonocleKnot", GOLD), ("HQM_MonocleEnd", SILK), ("HQM_MonocleCord", SILK)]
meshes = [tl.mesh_arrays(bpy.data.objects[n]) for n, _ in parts]
bk = tl.bake_texels(meshes, SIZE)
idx, piece = bk["idx"], bk["piece"]
n = len(idx)
uv = np.stack([(idx % SIZE) + 0.5, (idx // SIZE) + 0.5], 1) / SIZE
(u0, v0), (u1, v1) = CORD_TILE
in_tile = (uv[:, 0] >= u0) & (uv[:, 0] <= u1) & (uv[:, 1] >= v0) & (uv[:, 1] <= v1)
cord = piece == 3
assert (cord == in_tile).all(), "a texel of the cord lies outside its tile, or another part's inside it"
cls = [parts[p][1] for p in piece]
tone = np.array([c["tone"] for c in cls], np.float32)
rough = np.array([c["rough"] for c in cls], np.float32)
metal = np.array([c["metal"] for c in cls], np.float32)
dye = np.array([c["dye"] for c in cls])
nrm = np.tile(np.array([0, 0, 1], np.float32), (n, 1))
# the strand: a = across (0-1), b = along (0-1) the card
a = (uv[cord, 0] - u0) / (u1 - u0)
b = (uv[cord, 1] - v0) / (v1 - v0)
x = (a - 0.5) * 2.0                                         # -1 .. 1 across
mm_a, mm_b = a * CARD_MM[0], b * CARD_MM[1]
phase = 2 * math.pi * (mm_b + 0.9 * mm_a) / PLY_PITCH_MM     # plies run diagonally, as a twist does
nx = RELIEF_ROUND * x + RELIEF_PLY * 0.4 * np.cos(phase)
ny = RELIEF_PLY * np.cos(phase)
nn = np.stack([nx, ny, np.ones_like(nx)], 1).astype(np.float32)
nrm[cord] = nn / np.linalg.norm(nn, axis=1, keepdims=True)
tone[cord] = SILK["tone"] * (1.0 - 0.10 * x ** 2 + 0.04 * np.cos(phase))     # a little darker at the strand's sides
rough[cord] = SILK["rough"] - 0.05 * np.clip(np.cos(phase), 0, 1)             # the plies' crowns catch a little sheen
tl.check_finite(tone=tone, rough=rough, nrm=nrm)

atlas = tl.Atlas(SIZE, idx, 24)
clear, block = None, 0
for block in (96, 80, 64, 48, 40):
    clear = atlas.clear_block(block, step=16) or tl.free_block(SIZE, idx, block, gutter=24)
    if clear:
        break
assert clear is not None, "no room for the see-through block"
print("OUT see-through block %d px at %s = %.3f%% of the map" % (block, clear, 100.0 * block * block / SIZE ** 2), flush=True)
maps = tl.encode_maps(atlas, tone, nrm, rough, metal, dye, clear, "Metal_Primary", block)
prev = tl.preview_maps(atlas, tone, nrm, dye, COLOURS, as_built=True)
prefix = "" if OUT else "HUM_M_"
for k, arr in maps.items():
    tl.write_png(TEX / f"{prefix}{k}.png", arr)
for k, arr in prev.items():
    tl.write_png(CACHE / f"preview_{k}.png", arr)
tl.write_png(CACHE / "preview_pm.png", maps["PM"])

# ---- the lens: its own set on Larian's lens UVs
lm = tl.mesh_arrays(bpy.data.objects["HQM_Monocle_Lens"])
lb = tl.bake_texels([lm], LENS_SIZE)
li = lb["idx"]
luv = np.stack([(li % LENS_SIZE) + .5, (li // LENS_SIZE) + .5], 1) / LENS_SIZE
c_uv, half = (luv.max(0) + luv.min(0)) / 2, (luv.max(0) - luv.min(0)) / 2
rr = np.linalg.norm((luv - c_uv) / half, axis=1)               # 0 centre, 1 edge
edge = tl.smoothstep(0.55, 1.0, rr)
alpha = LENS_ALPHA + (LENS_EDGE_ALPHA - LENS_ALPHA) * edge
latlas = tl.Atlas(LENS_SIZE, li, 24)
rgb = np.tile(np.array(LENS_TINT, np.float32), (len(li), 1))
gbm = latlas.full(np.concatenate([rgb, alpha[:, None]], 1), (*LENS_TINT, LENS_EDGE_ALPHA))
gnm = latlas.full(np.tile(np.array([0, .5, 1, .5], np.float32), (len(li), 1)), (0, .5, 1, .5))
gpm = latlas.full(np.tile(np.array([0, LENS_ROUGH, 1, 1], np.float32), (len(li), 1)), (0, LENS_ROUGH, 1, 1))
for k, arr in (("Glass_BM", gbm), ("Glass_NM", gnm), ("Glass_PM", gpm)):
    tl.write_png(TEX / f"{prefix}{k}.png", arr)
glass_prev = gbm.copy()
glass_prev[..., :3] = tl.srgb(gbm[..., :3])
tl.write_png(CACHE / "preview_glass.png", glass_prev)

body = mj.setdefault("bodies", {}).setdefault("HUM_M", {})
body["mask_slots"] = []                  # the monocle hides nothing; the suit under it hides what it covers
body["colors"] = COLOURS                 # the item's own "colors" (the glove's) stay as they are
body["glass_suffix"] = "_Lens"           # the lens; Body Type 1's glove has no glass
MATJSON.write_text(json.dumps(mj, indent=2) + "\n", encoding="utf-8", newline="\n")
fill = {parts[p][0]: int((piece == p).sum()) for p in range(len(parts))}
print("OUT", json.dumps(dict(size=SIZE, texels=n, fill=round(n / SIZE ** 2, 3), by_part=fill, colours=COLOURS,
                             lens=dict(size=LENS_SIZE, alpha=[LENS_ALPHA, LENS_EDGE_ALPHA], mean_alpha=round(float(alpha.mean()), 3),
                                       tint=LENS_TINT, rough=LENS_ROUGH))), flush=True)
