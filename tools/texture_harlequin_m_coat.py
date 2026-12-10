"""Harlequin Outfit, Body Type 2 (HUM_M): the coat's FIRST maps, plain, for a look at its shape in game. HQM_Coat is
Larian's HUM_M_CLT_Jacket_C refitted and keeps Larian's UVs, so the maps are laid on that layout: 2048 px, BM/NM/PM/MSK,
written to projects/harlequin-glove/art/textures/HUM_M_<map>.png (the Finery's Body Type 2 visual; its Body Type 1 glove
keeps its own maps), and the colours to art/material.json's "bodies" "HUM_M" block (Body Type 1's "colors" stay).

  blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/texture_harlequin_m_coat.py -- [--out=<dir>]

The conventions are tools/texture_harlequin_m_painted.py's (the suit's), through the same texlib calls (bake_texels,
Atlas, encode_maps: greyscale BM tone, bg3-ag NM, PM R metal / G roughness, MSK dye cones), so the coat dyes as the suit does:

  Cloth_Primary   the whole coat cloth    default: the Harlequin Costume's purple (projects/harlequin-motley/art/material.json)
  Metal_Primary   the 14 buttons          default: the Costume's gold metal (the same file)

Cloth: BM tone 0.42 as the suit's satin, roughness 0.60 (a satin; the main session's choice for a first look [mine]),
metal 0. Buttons: the suit's goldmetal (tone 0.82, roughness 0.28, metal 1.0). Normals flat. No painted detail, piping,
wrinkles or ambient occlusion yet. The buttons are the mesh's small separate parts (under 25 mm across); the button/cloth
split is rasterised from the UV triangles of each class, and the atlas's gutter fill (24 texels) carries each island's own
value past its border, so no seam bleeds. Previews for tools/render_harlequin_m_textured.py go to
reference/game/workbench/build-harlequin-m-tex-coat/. The workbench is never saved.
"""
import json
import sys
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import texlib as tl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in ARGS if a.startswith("--"))
PROJECT = ROOT / "projects/harlequin-glove"
OUT = Path(OPT["out"]).resolve() if "out" in OPT else None
TEX, MATJSON = (OUT, OUT / "material.json") if OUT else (PROJECT / "art/textures", PROJECT / "art/material.json")
CACHE = ROOT / "reference/game/workbench/build-harlequin-m-tex-coat"
for d in (TEX, CACHE):
    d.mkdir(parents=True, exist_ok=True)
SIZE = 2048
BUTTON_MM = 25.0                       # a separate part under this across is a button
CLOTH = dict(dye="Cloth_Primary", tone=0.42, rough=0.60, metal=0.0)        # the suit's satin tone; roughness [mine]
BUTTON = dict(dye="Metal_Primary", tone=0.82, rough=0.28, metal=1.0)       # the suit's "goldmetal"
BT1 = json.loads((ROOT / "projects/harlequin-motley/art/material.json").read_text(encoding="utf-8"))["colors"]
COLOURS = {k: BT1[k] for k in ("Cloth_Primary", "Metal_Primary")}

obj = bpy.data.objects["HQM_Coat"]
m = tl.mesh_arrays(obj)
# the separate parts: union-find over the mesh's edges
parent = np.arange(len(m["co"]))


def find(a):
    while parent[a] != a:
        parent[a] = parent[parent[a]]
        a = parent[a]
    return a


for a, b in m["ev"]:
    ra, rb = find(a), find(b)
    if ra != rb:
        parent[ra] = rb
root = np.array([find(v) for v in range(len(parent))])
small = {}
for r in np.unique(root):
    pts = m["co"][root == r]
    if float((pts.max(0) - pts.min(0)).max()) * 1000.0 < BUTTON_MM:
        small[r] = pts.shape[0]
print("OUT parts under %g mm across: %d, vertices %s" % (BUTTON_MM, len(small), sorted(set(small.values()))), flush=True)
assert len(small) == 14, f"expected 14 buttons, found {len(small)}"
poly_button = np.array([root[m["lv"][m["ls"][p]]] in small for p in range(len(m["ls"]))])
tri_button = poly_button[m["tp"]]

# each class rasterised on its own: a texel two classes both cover is reported (none expected), the button wins
tri_uv = m["uv"][m["tl"]]
tb, _ = tl.raster(tri_uv[tri_button], SIZE)
tc, _ = tl.raster(tri_uv[~tri_button], SIZE)
overlap = int(((tb >= 0) & (tc >= 0)).sum())
print("OUT texels: buttons %d, cloth %d, covered by both %d" % ((tb >= 0).sum(), (tc >= 0).sum(), overlap), flush=True)
is_button = (tb >= 0)
covered = (tb >= 0) | (tc >= 0)
idx = np.flatnonzero(covered)
btn = is_button[idx]
n = len(idx)

tone = np.where(btn, BUTTON["tone"], CLOTH["tone"]).astype(np.float32)
rough = np.where(btn, BUTTON["rough"], CLOTH["rough"]).astype(np.float32)
metal = np.where(btn, BUTTON["metal"], CLOTH["metal"]).astype(np.float32)
dye = np.where(btn, BUTTON["dye"], CLOTH["dye"])
nrm = np.tile(np.array([0, 0, 1], np.float32), (n, 1))                   # flat

atlas = tl.Atlas(SIZE, idx, 24)
clear, block = None, 0
for block in (160, 128, 96, 80, 72):
    clear = atlas.clear_block(block) or tl.free_block(SIZE, idx, block, gutter=24)
    if clear:
        break
assert clear is not None, "no room for the see-through block"
print("OUT see-through block %d px at %s = %.3f%% of the map" % (block, clear, 100.0 * block * block / SIZE ** 2), flush=True)
maps = tl.encode_maps(atlas, tone, nrm, rough, metal, dye, clear, "Cloth_Primary", block)
prev = tl.preview_maps(atlas, tone, nrm, dye, COLOURS, as_built=True)
for k, arr in maps.items():
    tl.write_png(TEX / f"{'' if OUT else 'HUM_M_'}{k}.png", arr)
for k, arr in prev.items():
    tl.write_png(CACHE / f"preview_{k}.png", arr)
tl.write_png(CACHE / "preview_pm.png", maps["PM"])
mj = json.loads((PROJECT / "art/material.json").read_text(encoding="utf-8"))
body = mj.setdefault("bodies", {}).setdefault("HUM_M", {})
body["mask_slots"] = []                  # the suit under the coat already hides the body
body["colors"] = COLOURS                 # Body Type 1's "colors" (Cloth_Secondary, Leather_Primary) stay
MATJSON.write_text(json.dumps(mj, indent=2) + "\n", encoding="utf-8", newline="\n")
print("OUT", json.dumps(dict(texels=n, fill=round(n / SIZE ** 2, 3), buttons=int(btn.sum()), colours=COLOURS)), flush=True)
