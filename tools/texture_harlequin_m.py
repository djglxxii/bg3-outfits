"""Harlequin Outfit, Body Type 2 (HUM_M), stage 6 for a first look in game: placeholder maps for the Harlequin Suit and
the Harlequin Riding Boots (the user, 2026-12-08: a quick look before the painted textures; the greatcoat held).

Like tools/texture_kunoichi.py --flat: each material one tone and roughness, a flat normal map, no AO, scans, folds or
wrinkles; the dye channels and their default colours are the design's (projects/harlequin/reference/bt2/source):
- suit: shirt Cloth_Secondary (black), collar (the cravat's stock since r2) and cravat Cloth_Tertiary (black silk),
  waistcoat Accent_Color (gold),
  trousers and waistband Cloth_Primary (purple) with diamonds in Custom_1 (black), belt Leather_Secondary (black),
  buttons and buckle Metal_Primary (gold);
- boots: shell and strap Leather_Secondary (black), sole Leather_Tertiary (dark brown), buckle Metal_Primary (gold).
The diamonds: on each leg's cylinder round its own axis, DIAMOND_W round by DIAMOND_H high [mine].

  blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/texture_harlequin_m.py -- --item=suit|boots --out=<dir>

Superseded by tools/texture_harlequin_m_painted.py, and since the merge (2026-12-10, build 1.0.0.33: the suit is the Harlequin
Costume's Body Type 2 version, the riding boots the Harlequin Boots') it writes only to --out: its dye scheme (the cravat on
Cloth_Tertiary) clashes with Body Type 1's defaults in the merged items' one dye preset.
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
opt = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
ITEM = opt.get("item", "suit")
if "out" not in opt:
    raise SystemExit("texture_harlequin_m.py writes only to --out=<dir>; the merged items' maps come from "
                     "tools/texture_harlequin_m_painted.py")
OUT = Path(opt["out"]).resolve()
SIZE = dict(suit=4096, boots=2048)[ITEM]
COLLS = dict(suit=("HQM_Top", "HQM_Neck", "HQM_Suit"), boots=("HQM_Boots",))[ITEM]
objs = [o for c in COLLS for o in bpy.data.collections[c].objects if o.type == "MESH"]
DIAMOND_W, DIAMOND_H = 0.075, 0.12            # [mine]

# (piece, region) -> (dye, tone sRGB, roughness, metal) [all mine]; region None: every region of the piece
MATS = {
    ("HQM_Shirt", None): ("Cloth_Secondary", 0.80, 0.80, 0.0),
    ("HQM_Collar", None): ("Cloth_Tertiary", 0.80, 0.50, 0.0),   # r2 (the user, 2026-12-09): the collar is the cravat's stock
    ("HQM_Cravat", None): ("Cloth_Tertiary", 0.80, 0.50, 0.0),
    ("HQM_Waistcoat", None): ("Accent_Color", 0.80, 0.55, 0.0),
    ("HQM_Trousers", None): ("Cloth_Primary", 0.80, 0.70, 0.0),
    ("HQM_Waistband", None): ("Cloth_Primary", 0.80, 0.70, 0.0),
    ("HQM_Belt", None): ("Leather_Secondary", 0.80, 0.45, 0.0),
    ("HQM_Buttons", None): ("Metal_Primary", 0.80, 0.35, 1.0),
    ("HQM_Buckle", None): ("Metal_Primary", 0.80, 0.35, 1.0),
    ("HQM_BootShell", None): ("Leather_Secondary", 0.80, 0.40, 0.0),
    ("HQM_BootStrap", None): ("Leather_Secondary", 0.80, 0.45, 0.0),
    ("HQM_BootSole", None): ("Leather_Tertiary", 0.80, 0.70, 0.0),
    ("HQM_BootBuckle", None): ("Metal_Primary", 0.80, 0.35, 1.0),
}
TARGETS = {"Cloth_Primary": (0.40, 0.13, 0.62), "Custom_1": (0.05, 0.05, 0.06), "Cloth_Secondary": (0.06, 0.06, 0.07),
           "Cloth_Tertiary": (0.04, 0.04, 0.05), "Accent_Color": (0.86, 0.66, 0.24), "Leather_Secondary": (0.05, 0.05, 0.05),
           "Leather_Tertiary": (0.16, 0.10, 0.07), "Metal_Primary": (0.93, 0.74, 0.32)}
MASKS = dict(suit=["Torso", "Shoulders", "upperarm", "lowerarm", "decolletage_01", "decolletage_02", "Thighs", "knees",
                   "shins", "Underwear_Panties", "Underwear_Panties_Tail", "Private_Parts", "ModestyLeaf"],
             boots=["feet"])[ITEM]

meshes = [tl.mesh_arrays(o, {"region": "HQM_Region"}, split=(0, 0)) for o in objs]
bake = tl.bake_texels(meshes, SIZE)
idx, piece, face, P = bake["idx"], bake["piece"], bake["face"], bake["P"]
n = len(idx)
names = [o.name for o in objs]
region = np.zeros(n, np.int32)
for p, m in enumerate(meshes):
    sel = piece == p
    region[sel] = m["region"][face[sel]]
dye = np.empty(n, object)
tone = np.zeros(n, np.float32)
rough = np.zeros(n, np.float32)
metal = np.zeros(n, np.float32)
for p, nm in enumerate(names):
    sel = piece == p
    d, t, r, mt = MATS[(nm, None)]
    dye[sel], tone[sel], rough[sel], metal[sel] = d, t, r, mt
# a little variation in the tone, 6 mm and finer [mine], so flat cloth isn't one value
mm = (P * 1000.0).astype(np.float32)
tone = np.clip(tone + 0.03 * tl.fbm(mm / 6.0, 1.0, 3, seed=5).astype(np.float32), 0, 1)

diamonds = 0
if "HQM_Trousers" in names:
    sel = np.flatnonzero((piece == names.index("HQM_Trousers")) & (region == 10))
    x, y, z = P[sel, 0], P[sel, 1], P[sel, 2]
    x0 = np.where(x > 0, 0.095, -0.095)
    ang = np.arctan2(x - x0, y - 0.0)
    s = ang * 0.08                                # round the leg, metres (a radius of about 8 cm) [mine]
    par = (np.floor(s / DIAMOND_W + z / DIAMOND_H) + np.floor(s / DIAMOND_W - z / DIAMOND_H)).astype(np.int64) % 2
    par = np.where(x > 0, 1 - par, par)           # the legs counterchanged
    dye[sel[par == 1]] = "Custom_1"
    diamonds = int((par == 1).sum())

atlas = tl.Atlas(SIZE, idx, 24)
clear = atlas.clear_block(160) or tl.free_block(SIZE, idx, 160)
nrm = np.tile(np.array([0.0, 0.0, 1.0], np.float32), (n, 1))
maps = tl.encode_maps(atlas, tone, nrm, rough, metal, list(dye), clear, "Cloth_Primary" if ITEM == "suit" else "Leather_Secondary", 160)
tex = OUT
tex.mkdir(parents=True, exist_ok=True)
for k, arr in maps.items():
    tl.write_png(tex / f"{k}.png", arr)
seen = np.ones(n, bool)
colours, stats = tl.solve_dye_colours(tone, dye.astype(str), seen, {k: v for k, v in TARGETS.items() if (dye == k).any()})
mat = dict(shader="CHAR_BASE_AlphaTest_2S", normal_encoding="bg3-ag", mask_slots=MASKS, colors=colours)
(OUT / "material.json").write_text(json.dumps(mat, indent=2) + "\n", encoding="utf-8")
print("OUT", json.dumps(dict(item=ITEM, size=SIZE, texels=n, fill=round(n / SIZE ** 2, 3), clear=list(clear),
                             diamond_texels=diamonds, colours=colours)))
