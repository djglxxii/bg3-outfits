"""Plain maps for an item made by tools/drape_to_item.py: a light, slightly mottled jersey base with two dye regions
(colour group 0: Cloth_Primary, group 1: Cloth_Secondary), a flat normal map, matt cloth, see-through outside the UVs.

  python tools/texture_drape_item.py <slug> [size=2048] [primary=r,g,b] [secondary=r,g,b]   (dye defaults, linear)
"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ROOT = Path(__file__).resolve().parents[1]
slug = sys.argv[1]; opt = dict(a.split("=", 1) for a in sys.argv[2:])
N = int(opt.get("size", 2048)); rgb = lambda k, d: [float(x) for x in opt.get(k, d).split(",")]
d = np.load(ROOT / f"reference/game/workbench/build-{slug}/uv.npz"); UV, G = d["uv"], d["group"]
masks = []
for g in (0, 1):
    im = Image.new("L", (N, N), 0); dr = ImageDraw.Draw(im)
    for t in UV[G == g]:
        dr.polygon([(float(u) * N, (1 - float(v)) * N) for u, v in t], fill=255, outline=255)
    masks.append(im)
grow = lambda im, px: im.filter(ImageFilter.MaxFilter(2 * px + 1))
m0, m1 = (np.asarray(grow(m, 8)) > 0 for m in masks)
cover = m0 | m1
trim = m1 & ~(np.asarray(masks[0]) > 0)                       # gutters take their own island's colour
rng = np.random.default_rng(7)
noise = np.asarray(Image.fromarray((rng.random((N, N)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)), float) / 255
streak = np.asarray(Image.fromarray((rng.random((N, N // 8)) * 255).astype(np.uint8)).resize((N, N), Image.BILINEAR), float) / 255
base = 196 + (noise - 0.5) * 34 + (streak - 0.5) * 16          # a marl: fine speckle and short crosswise streaks
bm = np.dstack([np.clip(base, 0, 255)] * 3 + [np.where(cover, 255, 0)]).astype(np.uint8)
msk = np.zeros((N, N, 4), np.uint8); msk[..., :] = (255, 128, 0, 255); msk[trim] = (255, 0, 0, 255)
nm = np.zeros((N, N, 4), np.uint8); nm[..., :] = (0, 128, 255, 128)
pm = np.zeros((N, N, 4), np.uint8); pm[..., :] = (0, 223, 255, 255)
out = ROOT / f"projects/{slug}/art/textures"
for name, a in (("BM", bm), ("MSK", msk), ("NM", nm), ("PM", pm)):
    Image.fromarray(a, "RGBA").save(out / f"{name}.png")
(ROOT / f"projects/{slug}/art/material.json").write_text(json.dumps({
    "shader": "CHAR_BASE_AlphaTest_2S", "normal_encoding": "bg3-ag", "mask_slots": ["Underwear_Bra", "Nipple Covers"],
    "colors": {"Cloth_Primary": rgb("primary", "0.72,0.72,0.74"), "Cloth_Secondary": rgb("secondary", "0.10,0.22,0.55")}}, indent=2) + "\n", encoding="utf-8")
print("maps", N, "covered %.1f%%" % (100 * cover.mean()), "trim %.1f%%" % (100 * trim.mean()))
