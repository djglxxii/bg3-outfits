"""Plain maps for Pattern Test Skirt (tools/pouch_skirt_item.py): leather with a faint grain on Leather_Primary (skirt
and band, face tags 1 and 2), the pocket face on Leather_Secondary (3), the rings on Metal_Primary (4), flat normals.

  python tools/texture_pattern_skirt.py [size=2048]
"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
from texlib import CONES  # noqa: E402
opt = dict(a.split("=", 1) for a in sys.argv[1:]); N = int(opt.get("size", 2048))
d = np.load(ROOT / "reference/game/workbench/build-pattern-skirt/uv.npz"); UV, G = d["uv"], d["group"]
PART = {1: ("Leather_Primary", 0, 0.55), 2: ("Leather_Primary", 0, 0.55), 3: ("Leather_Secondary", 0, 0.6), 4: ("Metal_Primary", 1, 0.3)}
idx = np.zeros((N, N), np.uint8)
for g in (1, 2, 3, 4):
    im = Image.new("L", (N, N), 0); dr = ImageDraw.Draw(im)
    for t in UV[G == g]:
        dr.polygon([(float(u) * N, (1 - float(v)) * N) for u, v in t], fill=255, outline=255)
    m = np.asarray(im.filter(ImageFilter.MaxFilter(9))) > 0
    idx[m & (idx == 0)] = g
    idx[np.asarray(im) > 0] = g
cover = idx > 0                                       # see-through outside the islands (the alpha-tested shader)
idx[idx == 0] = 1
rng = np.random.default_rng(11)
grain = np.asarray(Image.fromarray((rng.random((N, N)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)), float) / 255
tone = np.where(idx == 4, 215, 200 + (grain - 0.5) * 18)
bm = np.dstack([np.clip(tone, 0, 255)] * 3 + [np.where(cover, 255, 0)]).astype(np.uint8)
msk = np.zeros((N, N, 4), np.uint8); pm = np.zeros((N, N, 4), np.uint8)
for g, (dye, metal, rough) in PART.items():
    msk[idx == g] = [round(c * 255) for c in CONES[dye]] + [255]
    pm[idx == g] = (round(metal * 255), round(rough * 255), 255, 255)
nm = np.zeros((N, N, 4), np.uint8); nm[..., :] = (0, 128, 255, 128)
out = ROOT / "projects/pattern-skirt/art/textures"
for name, a in (("BM", bm), ("MSK", msk), ("NM", nm), ("PM", pm)):
    Image.fromarray(a, "RGBA").save(out / f"{name}.png")
(ROOT / "projects/pattern-skirt/art/material.json").write_text(json.dumps({
    "shader": "CHAR_BASE_AlphaTest_2S", "normal_encoding": "bg3-ag", "mask_slots": [],
    "colors": {"Leather_Primary": [1.0, 0.33, 0.035], "Leather_Secondary": [0.27, 0.078, 0.029],
               "Metal_Primary": [0.85, 0.86, 0.88]}}, indent=2) + "\n", encoding="utf-8")
print("maps", N, {g: round(float((idx == g).mean()) * 100, 1) for g in (1, 2, 3, 4)})
