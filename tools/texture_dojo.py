"""Dojo Outfit, stage 6, test-build textures (2026-12-16, the user: "go ahead with UV, textures and export for a test
build"): BM, NM, PM and MSK of the dress item (DJ_Dress, DJ_Panels, DJ_Obi) on its 4096 atlas (tools/uv_dojo.py),
and its material.json.

Flat, code-drawn colour regions only, for the cloth panels' test in game: no image-model swatches and no painted
wear (those are asked for first, AGENTS.md), no relief (the normal map is flat). Drawn by code, from the build sheet's
bins: the dress red, the collar bands white (DJ_Region 2), the armhole binding white 10 mm on the edge, the panel
bands white 15 mm along every panel edge below the obi (both faces: one layer), the obi black with two gold cords
round it. Dyes (the user's channels): Cloth_Primary the red, Cloth_Secondary the white, Leather_Primary the obi black,
Metal_Primary the gold. Colours, tones, widths and roughness are [mine], by eye from the source.

  tools\\bin\\blender.cmd --background reference\\game\\workbench\\dojo.blend --python-exit-code 1
      --python tools\\texture_dojo.py
"""
import json
import sys
import time
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import texlib as tl  # noqa: E402

PROJECT = ROOT / "projects/dojo-clothes"
TEX = PROJECT / "art/textures"
CACHE = ROOT / "reference/game/workbench/build-dojo-tex"
REPORT = PROJECT / "review/stage6-texture.json"
MD = ROOT / "projects/dojo/md"
TAG = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("tag=")), "bench-ctl")
for d_ in (TEX, CACHE):
    d_.mkdir(parents=True, exist_ok=True)
SIZE = 4096
PIECES = ["DJ_Dress", "DJ_Panels", "DJ_Obi"]
COLOUR = {"Cloth_Primary": (168, 22, 30),       # the dress red [source, by eye]
          "Cloth_Secondary": (238, 234, 226),   # the white trim
          "Leather_Primary": (26, 24, 26),      # the obi black
          "Metal_Primary": (222, 176, 82)}      # gold
LOOK = {  # tone, roughness, metal, dye
    "red": (0.55, 0.45, 0.0, "Cloth_Primary"),
    "white": (0.85, 0.70, 0.0, "Cloth_Secondary"),
    "obi": (0.40, 0.62, 0.0, "Leather_Primary"),
    "gold": (0.80, 0.32, 1.0, "Metal_Primary"),
}
ARMHOLE_MM, PANEL_BAND_MM = 10.0, 15.0
CORD_Z, CORD_HALF_MM = (1.2275, 1.2575), 2.5       # two cords round the obi (z 1.185-1.300) [mine]
T0 = time.time()


def log(*a):
    print("OUT", *a, flush=True)


# the edges the bindings run along: open edges of the brought-in sheet
sheet = np.array([[float(t) for t in ln.split()[1:4]] for ln in open(MD / f"dress-{TAG}-sheet.obj") if ln.startswith("v ")])
sfaces = [[int(x) - 1 for x in ln.split()[1:]] for ln in open(MD / f"dress-{TAG}-sheet.obj") if ln.startswith("f ")]
fown = json.loads((MD / f"dress-{TAG}-face-owners.json").read_text())
cnt, epiece = {}, {}
for f, n in zip(sfaces, fown):
    for k in range(len(f)):
        e = tuple(sorted((f[k], f[(k + 1) % len(f)])))
        cnt[e] = cnt.get(e, 0) + 1
        epiece[e] = n


def edge_points(pick, step=0.001):
    pts = []
    for e, c in cnt.items():
        if c != 1 or not pick(epiece[e], sheet[e[0]], sheet[e[1]]):
            continue
        a, b = sheet[e[0]], sheet[e[1]]
        k = max(1, int(np.linalg.norm(b - a) / step))
        pts += [a + (b - a) * (i + .5) / k for i in range(k)]
    return np.array(pts).reshape(-1, 3)


armhole = edge_points(lambda n, a, b: n[:2] in ("SF", "Ba", "IF") and min(a[2], b[2]) > 1.28)
panel_edge = edge_points(lambda n, a, b: "Panel" in n and max(a[2], b[2]) < 1.16)
log(f"lines: armhole {len(armhole)} points, panel edges {len(panel_edge)}")

objs = [bpy.data.objects[n] for n in PIECES]
ms = [tl.mesh_arrays(o, {"region": "DJ_Region"}) for o in objs]
tex = tl.bake_texels(ms, SIZE)
idx, piece, face, P = tex["idx"], tex["piece"], tex["face"], tex["P"]
region = np.zeros(len(idx), np.int16)
for p, m in enumerate(ms):
    s = piece == p
    region[s] = m["region"][face[s]]
n = len(idx)
log(f"{n} texels ({100 * n / SIZE ** 2:.1f}%), {time.time() - T0:.0f} s")

look = np.full(n, "red", object)
look[(piece == 0) & (region == 2)] = "white"
look[piece == 2] = "obi"
d_arm = tl.kd_index((armhole,), P[piece == 0])[1] * 1000
sel = np.flatnonzero(piece == 0)
look[sel[d_arm < ARMHOLE_MM]] = "white"
d_pan = tl.kd_index((panel_edge,), P[piece == 1])[1] * 1000
sel = np.flatnonzero(piece == 1)
look[sel[d_pan < PANEL_BAND_MM]] = "white"
ob = np.flatnonzero(piece == 2)
for z in CORD_Z:
    look[ob[np.abs(P[ob, 2] - z) * 1000 < CORD_HALF_MM]] = "gold"

tone = np.array([LOOK[k][0] for k in look], np.float32)
rough = np.array([LOOK[k][1] for k in look], np.float32)
metal = np.array([LOOK[k][2] for k in look], np.float32)
dye = np.array([LOOK[k][3] for k in look], object)
tone *= 1 + 0.04 * tl.fbm(P * 1000, 6.0, 2, seed=7).astype(np.float32)          # a faint grain [mine]
tone = np.clip(tone, 0.02, 1).astype(np.float32)
nrm = np.tile(np.array([0, 0, 1], np.float32), (n, 1))
tl.check_finite(tone=tone, roughness=rough)

colours = {}
for ch, rgb in COLOUR.items():
    s = dye == ch
    if s.any():
        colours[ch] = [round(float(v), 4) for v in np.clip(tl.lin(np.array(rgb) / 255) / (float(tone[s].mean()) * tl.cone_weight(tl.CONES[ch])), 0, 1)]
atlas = tl.Atlas(SIZE, idx, 24)
block = 160
clear = atlas.clear_block(block) or tl.free_block(SIZE, idx, block, 24)
maps = tl.encode_maps(atlas, tone, nrm, rough, metal, dye, clear, "Cloth_Primary", block)
preview = tl.preview_maps(atlas, tone, nrm, dye, colours, as_built=True)
for kind, arr in preview.items():
    tl.write_png(CACHE / f"preview_{kind}.png", arr)
for kind, arr in maps.items():
    tl.write_png(TEX / f"{kind}.png", arr)
m = {"shader": "CHAR_BASE_AlphaTest", "normal_encoding": "bg3-ag",
     "mask_slots": ["Underwear_Bra", "Nipple Covers", "Underwear_Panties", "Underwear_Panties_Tail", "Private_Parts",
                    "ModestyLeaf"],
     "colors": colours, "two_sided_suffix": "_Skirt"}
(PROJECT / "art/material.json").write_text(json.dumps(m, indent=2) + "\n", encoding="utf-8")
rep = dict(texels=n, fill_percent=round(100 * n / SIZE ** 2, 1), looks={k: int((look == k).sum()) for k in LOOK},
           colours_linear=colours, clear_block=clear)
REPORT.write_text(json.dumps(rep, indent=1, default=str) + "\n", encoding="utf-8")
log("report", json.dumps(rep, default=str))
log(f"done {time.time() - T0:.0f} s")
for p_, nm_ in enumerate(PIECES):
    s_ = piece == p_
    log(nm_, {k: round(float((look[s_] == k).mean()), 3) for k in LOOK})
