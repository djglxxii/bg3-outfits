"""Mosh Pit stage 6 (rebuilt 2026-11-29): the maps of one item, on the stage-5 layout (tools/uv_mosh_pit.py).

  blender.cmd --background reference/game/workbench/mosh-pit.blend --python-exit-code 1
      --python tools/texture_mosh_pit.py -- --item=top|wraps|boots [--size=4096] [--rebake] [--out=<dir>] [--art=<dir>] [--paint=1] [--fray=drawn|painted]

It never saves the .blend. Writes projects/<item>/art/textures/{BM,NM,PM,MSK}.png, the dye defaults into art/material.json
and projects/mosh-pit/review/stage6-texture-<item>.json; previews and caches go to
reference/game/workbench/build-mosh-pit-tex-<item>/. --out=<dir> writes maps, material.json and report there instead.

Where the look comes from:
- The four materials are swatches painted from the source picture by the image model (docs/reference-pack-workflow.md,
  "Textures"; reference/game/mosh-pit/refpack/out/swatch-*.png, prompts beside them): denim, black leather, cream cotton and
  the top's dark cloth. Each was asked for at a known size (20 cm a frame, the cotton 15 cm) [prompt]. Here each is flattened
  (its slow light-to-dark drift divided out over 19 mm), cross-faded at its edges so it tiles, and read in world space from
  three sides (each texel takes the side its normal faces), so the weave runs up and down and carries on across UV seams.
- A swatch gives three things: the tone (its brightness against its own mean), a slight colour shift inside the dye (CAST)
  and the relief (its fine light-and-dark as height). The default dye of each channel is the swatch's own mean colour, so
  undyed the item is the picture's colour and a dye still colours all of it.
- Construction is drawn from the mesh: stitching along every raised piece's edges and the shorts' panel seams, a groove on
  each seam, wear on edges, ambient occlusion. Frayed edges, the fringe and the top's threads are see-through cards: threads
  are drawn into their alpha along each card (root to tip).
- Wear is painted: the image model paints wear onto flat renders of the shorts, the crop top (front and back) and the
  boots (four sides), and the change is read back onto the denim, the top's cloth and the boots' leather ("painted wear" below; --paint=0 leaves it out, --paint=0.5 halves it).
- Each emblem's face is a picture of that button, painted flat from the source by the image model
  (refpack/out/emblem-<name>.png, prompts beside them; --art=<dir> for others). The three small metal buttons and the
  rainbow one are too small in the source to read: their symbols are the model's own. Without a picture, a plain colour.
Channels are the same on all three items, so matching parts take a dye alike: Cloth_Primary the top's cloth,
Cloth_Secondary denim (top) / dark strip (wraps) / sole (boots), Cloth_Tertiary cream cotton, Leather_Primary black leather,
Leather_Secondary the boot's lining, Metal_Primary steel, Metal_Secondary brass, Metal_Tertiary emblem artwork (white: the
art's own colours), Accent_Color the denim's topstitching.
BM values reach the game as linear (references/texturing.md §3): tones here are linear. Every number without a source is
[mine], set by eye to the source picture.
"""
import json
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import texlib as tl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in ARGS if a.startswith("--"))
ITEM, SIZE = OPT.get("item", "top"), int(OPT.get("size", "4096"))
COLL, PROJECT = dict(top=("MP_Top", "mosh-pit-top"), wraps=("MP_Wraps", "mosh-pit-wraps"), boots=("MP_Boots", "mosh-pit-boots"))[ITEM]
PROJECT = ROOT / "projects" / PROJECT
CACHE = ROOT / f"reference/game/workbench/build-mosh-pit-tex-{ITEM}"
SWATCH = ROOT / "reference/game/mosh-pit/refpack/out"
OUT = Path(OPT["out"]).resolve() if "out" in OPT else None
TEX, MATJSON = (OUT, OUT / "material.json") if OUT else (PROJECT / "art/textures", PROJECT / "art/material.json")
REPORT = (OUT or ROOT / "projects/mosh-pit/review") / f"stage6-texture-{ITEM}.json"
for d in (TEX, CACHE, REPORT.parent):
    d.mkdir(parents=True, exist_ok=True)
T0 = time.time()
H0 = 0.0068
LUM = np.array([0.2126, 0.7152, 0.0722])
AO_SIZE, AO_DISTANCE, AO_SAMPLES, AO_FLOOR = 2048, 0.02, 64, 0.45
CAST = float(OPT.get("cast", 0.12))                              # how far a texel's colour may leave its dye's, each way
WEAR = float(OPT.get("wear", 1.0))
TILE_MM = dict(denim=200.0, leather=200.0, knit=200.0, cotton=150.0)          # [prompt]
FLAT_PX, FADE_PX, RELIEF_PX = 96, 96, 10
ART = Path(OPT["art"]).resolve() if "art" in OPT else SWATCH          # emblem-<name>.png, one a button
ART_INSET = 0.975                                                # the share of the picture's half-width that is the button [mine]

# material: swatch, dye channel, mean tone, roughness, relief (mm for one standard deviation of the swatch's fine detail,
# set so the normal's mean tilt is 3 to 5 degrees: at 0.09 mm the leather's was 12, far past fine leather's 2 to 4)
MATS = {
    "denim":     dict(sw="denim", dye="Cloth_Secondary", tone=0.30, rough=0.88, relief=0.035),
    "knit":      dict(sw="knit", dye="Cloth_Primary", tone=0.16, rough=0.92, relief=0.045),
    "cotton":    dict(sw="cotton", dye="Cloth_Tertiary", tone=0.80, rough=0.90, relief=0.018),
    "leather":   dict(sw="leather", dye="Leather_Primary", tone=0.28, rough=0.58, relief=0.030),
    "darkstrip": dict(sw="leather", dye="Cloth_Secondary", tone=0.28, rough=0.74, relief=0.022),
    "lining":    dict(sw="leather", dye="Leather_Secondary", tone=0.28, rough=0.82, relief=0.015),
    "rubber":    dict(sw=None, dye="Cloth_Secondary", tone=0.50, rough=0.80, target=(0.012, 0.012, 0.013)),
    "steel":     dict(sw=None, dye="Metal_Primary", tone=0.80, rough=0.38, metal=1.0, target=(0.56, 0.49, 0.43)),
    "brass":     dict(sw=None, dye="Metal_Secondary", tone=0.80, rough=0.34, metal=1.0, target=(0.62, 0.42, 0.16)),
    "fringe":    dict(sw="cotton", dye="Cloth_Tertiary", tone=0.80, rough=0.92, relief=0.0),
    "ripthread": dict(sw="cotton", dye="Cloth_Tertiary", tone=0.84, rough=0.92, relief=0.0),
    "fray":      dict(sw="knit", dye="Cloth_Primary", tone=0.23, rough=0.94, relief=0.0),
    "art":       dict(sw=None, dye="Metal_Tertiary", tone=1.0, rough=0.42, target=(1.0, 1.0, 1.0)),
}
PIECE_MAT = {"MP_Cutoffs": "denim", "MP_Yoke": "denim", "MP_BackPockets": "denim", "MP_PocketEdges": "denim",
             "MP_CoinPocket": "denim", "MP_Fly": "denim", "MP_Loops": "denim", "MP_Belt": "leather", "MP_Buckle": "steel",
             "MP_PocketBags": "cotton", "MP_Fringe": "fringe", "MP_RipThreads": "ripthread", "MP_CropTop": "knit",
             "MP_TopThreads": "fray", "MP_Emblems": "steel",
             "MP_ThighTapes": "cotton", "MP_CrossWrap": "cotton", "MP_ArmWrapLight": "cotton", "MP_ArmWrapDark": "darkstrip",
             "MP_ArmStrap": "leather", "MP_Bracelets": "leather", "MP_Glove": "leather", "MP_ArmBuckle": "steel",
             "MP_Bangles": "brass",
             "MP_BootUpper": "leather", "MP_BootSole": "rubber", "MP_BootStraps": "leather", "MP_BootBuckles": "steel"}
REGION_MAT = {("MP_Emblems", 50): "art", ("MP_BootUpper", 82): "lining"}
# stitching along a raised piece's own edges: offset from the edge, stitch length, thread width (mm), thread
GOLD = dict(dye="Accent_Color", tone=0.80, target=(0.52, 0.30, 0.09))        # the denim's topstitching [picture]
EDGE_STITCH = {"MP_Yoke": (2.5, 4.4, 1.3, GOLD), "MP_BackPockets": (2.5, 4.4, 1.3, GOLD), "MP_PocketEdges": (2.5, 4.4, 1.3, GOLD),
               "MP_CoinPocket": (2.2, 4.4, 1.2, GOLD), "MP_Fly": (2.5, 4.4, 1.3, GOLD), "MP_Loops": (2.0, 4.4, 1.1, GOLD),
               "MP_Belt": (3.5, 3.6, 0.9, None), "MP_ArmStrap": (2.4, 3.2, 0.8, None), "MP_Bracelets": (2.0, 3.2, 0.7, None),
               "MP_BootStraps": (2.4, 3.2, 0.8, None)}
EDGE_WEAR = {"denim": 0.45, "leather": 0.55, "darkstrip": 0.30, "cotton": -0.10, "knit": 0.25}   # tone change on an edge
EMBLEM_FLAT = {"button_a": (0.42, 0.42, 0.44), "button_b": (0.36, 0.37, 0.40), "button_c": (0.44, 0.43, 0.42),
               "rainbow": (0.55, 0.50, 0.42), "anarchy": (0.78, 0.55, 0.05)}  # placeholders until the artwork


def log(*a):
    print("OUT", *a, flush=True)


# ---------------------------------------------------------------------------------------------------- swatches
def swatch(name):
    """(h, w, 4) float32: linear RGB over the swatch's mean luminance (so its luminance averages 1), and its relief in
    standard deviations; and the swatch's mean linear colour. Flattened, then cross-faded at the edges so it tiles."""
    f = CACHE.parent / f"build-mosh-pit-swatch-{name}.npz"
    src = SWATCH / f"swatch-{name}.png"
    if f.exists() and f.stat().st_mtime > src.stat().st_mtime and "rebake" not in OPT:
        z = np.load(f)
        return z["img"], z["mean"]
    rgb = tl.lin(tl.load_png(src)[..., :3]).astype(np.float32)
    mean = rgb.reshape(-1, 3).mean(0)
    rgb = rgb / np.maximum(tl.box_blur(rgb, FLAT_PX), 1e-4) * mean            # the slow drift out; box_blur wraps
    lum = np.sqrt(np.clip(rgb @ LUM.astype(np.float32), 0, None))             # a perceptual-ish scale for the relief
    hgt = lum - tl.box_blur(lum, RELIEF_PX)
    hgt = np.clip(hgt / max(float(hgt.std()), 1e-6), -3, 3)
    img = np.concatenate([rgb / float(mean @ LUM), hgt[..., None]], 2)
    for axis in (0, 1):                                                       # cross-fade the last FADE_PX into the first
        n = img.shape[axis]
        w = np.linspace(0, 1, FADE_PX, dtype=np.float32).reshape((-1, 1, 1) if axis == 0 else (1, -1, 1))
        head, tail = np.take(img, range(FADE_PX), axis), np.take(img, range(n - FADE_PX, n), axis)
        body = np.take(img, range(FADE_PX, n - FADE_PX), axis)
        img = np.concatenate([w * head + (1 - w) * tail, body], axis)
    np.savez(f, img=img.astype(np.float32), mean=mean)
    return img.astype(np.float32), mean


def triplanar(img, mm, N, tile_mm, full_px):
    """img read at world points mm (n, 3) from the side each normal faces. full_px: the swatch's size before the cross-fade
    cropped it, which is what tile_mm measured."""
    s = full_px / tile_mm
    out = np.zeros((len(mm), img.shape[2]), np.float32)
    for a in range(0, len(mm), 1500000):
        p, n = mm[a:a + 1500000] * s, np.abs(N[a:a + 1500000]).astype(np.float64) ** 8
        n /= n.sum(1, keepdims=True)
        acc = 0
        for ax, (i, j) in enumerate(((1, 2), (0, 2), (0, 1))):
            acc = acc + n[:, ax, None] * tl.bilinear(img, p[:, i], p[:, j])
        out[a:a + 1500000] = acc
    return out


# ---------------------------------------------------------------------------------------------------- the bake
objs = sorted(bpy.data.collections[COLL].objects, key=lambda o: o.name)
names = [o.name for o in objs]
attrs = {"region": "MP_Region", "panel": "MP_Panel", "emblem": "MP_Emblem"}
meshes = [tl.mesh_arrays(o, attrs, split=(0, 0)) for o in objs]
bake = tl.bake_texels(meshes, SIZE)
idx, piece, face, P, N, btri, bary = (bake[k] for k in ("idx", "piece", "face", "P", "N", "tri", "bary"))
n = len(idx)
mm = P * 1000.0
log("pieces", len(objs), "texels", n, "fill %.1f%%" % (100 * n / SIZE ** 2), "bake %.0f s" % (time.time() - T0))


def face_tpm(m):
    uv, co = m["uv"][m["tl"]].astype(np.float64), m["co"][m["lv"][m["tl"]]]
    e1, e2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
    a_uv = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) / 2
    a_3d = np.linalg.norm(np.cross(co[:, 1] - co[:, 0], co[:, 2] - co[:, 0]), axis=1) / 2
    k = len(m["ls"])
    return np.sqrt(np.bincount(m["tp"], a_uv, k) / np.maximum(np.bincount(m["tp"], a_3d, k), 1e-12)) * SIZE


tpm = np.zeros(n)                                                # texels a metre, per texel
region = np.zeros(n, np.int32)
for p, m in enumerate(meshes):
    sel = piece == p
    tpm[sel] = face_tpm(m)[face[sel]]
    region[sel] = m["region"][face[sel]]
tpm = np.clip(tpm, 300, 20000)
mat = np.empty(n, "U10")
for p, name in enumerate(names):
    sel = piece == p
    mat[sel] = PIECE_MAT[name]
    for (nm_, reg), key in REGION_MAT.items():
        if nm_ == name:
            mat[sel & (region == reg)] = key

ao_file = CACHE / "ao.npy"
if "rebake" in OPT or not ao_file.exists() or ao_file.stat().st_mtime < Path(bpy.data.filepath).stat().st_mtime:
    np.save(ao_file, tl.bake_ao(meshes, AO_SIZE, AO_DISTANCE, AO_SAMPLES))
    log("AO baked, %.0f s" % (time.time() - T0))
ao = tl.sample_ao(np.load(ao_file), idx, SIZE).astype(np.float32)

tone = np.zeros(n, np.float32)
rough = np.zeros(n, np.float32)
metal = np.zeros(n, np.float32)
H = np.zeros(n, np.float32)                                      # mm
alpha = np.ones(n, np.float32)
cast = np.ones((n, 3), np.float32)
dye = np.empty(n, "U17")
target = {}                                                      # dye -> (linear colour wanted, the material that sets it)
grain = tl.fbm(mm / 6.0, 1.0, 3, seed=5).astype(np.float32)
fine = tl.fbm(mm / 0.8, 1.0, 2, seed=6).astype(np.float32)

for key in sorted(set(mat.tolist())):
    M = MATS[key]
    sel = np.flatnonzero(mat == key)
    dye[sel] = M["dye"]
    rough[sel] = M["rough"]
    metal[sel] = M.get("metal", 0.0)
    if M["sw"]:
        img, mean = swatch(M["sw"])
        s = triplanar(img, mm[sel], N[sel], TILE_MM[M["sw"]], img.shape[0] + FADE_PX)
        rel = np.clip(s[:, :3], 0, None)
        l = rel @ LUM.astype(np.float32)
        tone[sel] = M["tone"] * l
        chroma = mean / float(mean @ LUM)
        cast[sel] = np.clip(rel / np.maximum(l, 1e-4)[:, None] / chroma, 1 - CAST, 1 + CAST)
        H[sel] = M["relief"] * s[:, 3]
        rough[sel] += 0.05 * np.clip(-s[:, 3], -2, 2) * (M["relief"] > 0)      # hollows a little rougher
        tgt = mean
    elif M.get("metal"):
        # Aged hardware (the user, 2026-11-29, of the belt buckle: "it looks too perfect as it is now"): grime in the
        # recesses and in patches, pits, and scratches drawn as fine lines across it (texlib.aged_metal).
        t_, h_, m_, r_, grime_ = tl.aged_metal(mm[sel], ao[sel], M["tone"], M["rough"], seed=70)
        scratch = tl.smoothstep(0.62, 0.80, tl.fbm(mm[sel] * np.array([0.25, 3.0, 3.0]), 1.0, 2, seed=77)).astype(np.float32)
        tone[sel] = t_ * (1 + 0.18 * scratch * (1 - grime_))
        rough[sel] = r_ - 0.06 * scratch
        metal[sel] = m_
        H[sel] = h_ - 0.012 * scratch
        tgt = np.array(M["target"])
    else:
        tone[sel] = M["tone"] * (1 + 0.07 * grain[sel])
        rough[sel] += 0.07 * grain[sel] + 0.04 * fine[sel]
        H[sel] = 0.004 * fine[sel] if M.get("metal") else 0.03 * grain[sel] + 0.012 * fine[sel]
        tgt = np.array(M["target"])
    if M["dye"] not in target or key in ("denim", "knit", "cotton", "leather"):
        target[M["dye"]] = (np.asarray(tgt, np.float64), key)
log("materials", {k: int((mat == k).sum()) for k in sorted(set(mat.tolist()))}, "%.0f s" % (time.time() - T0))

# ---------------------------------------------------------------------------------------------------- painted wear
# The image model paints wear onto a flat render of the piece (tools/render_mosh_pit_textured.py --flat, shots wear_*), keeping every outline; what it changed is read back here. Per pixel the painting's brightness (blurred
# 0.4 mm) over the render's local mean (2.5 mm), only where the render shows that material. Both blurred 2.5 mm, the first try
# (2026-11-29), kept the broad fades and lost the scratches and whiskers that make the painting read as worn;
# each texel takes the views it faces. Light wear also loses colour, as faded cloth does: up to PAINT_PALE of the
# way to white [mine].
PAINT = float(OPT.get("paint", 1.0))
PAINT_PALE, PAINT_BLUR, PAINT_PXMM = 0.55, 3, 2.4
blue = lambda rgb, lum: (rgb[..., 2] > 1.15 * rgb[..., 0]) & (lum > 0.004)
dark = lambda rgb, lum: (lum > 0.003) & (lum < 0.10)
# per item: the material painted, which render pixels are that material, and its views: name -> (the camera's angle in
# degrees from the front toward the workbench's +X, its centre's height above the floor in m, the render, the painting).
# The shots are tools/render_mosh_pit_textured.py's of the same names. wear2-shorts: on the shorts with the back
# pockets' rips cut, asked for at the source's full strength (wear-shorts-*, the first, tamer pass, no longer fits).
PAINT_SETS = {
    "top": [dict(mat="denim", test=blue, views={"front": (0, 0.99, "wear_front", "wear2-shorts-front"),
                                                "back": (180, 0.99, "wear_back", "wear2-shorts-back")}),
            dict(mat="knit", test=blue, views={"front": (0, 1.37, "wear_top_front", "wear-top-front"),
                                               "back": (180, 1.37, "wear_top_back", "wear-top-back")})],
    "boots": [dict(mat="leather", test=dark, views={"front": (0, 0.24, "wear_boots_front", "wear-boots-front"),
                                                    "left": (90, 0.24, "wear_boots_left", "wear-boots-left"),
                                                    "back": (180, 0.24, "wear_boots_back", "wear-boots-back"),
                                                    "right": (270, 0.24, "wear_boots_right", "wear-boots-right")})],
}
paint_stats = {}
for pset in PAINT_SETS.get(ITEM, []) if PAINT > 0 else []:
    den = np.flatnonzero(mat == pset["mat"])
    if not len(den) or not all((SWATCH / f"{v[3]}.png").exists() for v in pset["views"].values()):
        continue
    body = next(o for o in bpy.context.scene.objects if o.type == "MESH" and o.name.endswith("_NKD_Body_A_Mesh"))
    floor = min((body.matrix_world @ v.co).z for v in body.data.vertices)
    num, wsum = np.zeros(len(den)), np.zeros(len(den))
    st = paint_stats.setdefault(pset["mat"], {})
    for view, (deg, centre_h, base_name, paint_name) in pset["views"].items():
        base = tl.lin(tl.load_png(SWATCH.parent / "wear" / f"{base_name}.png")[..., :3]).astype(np.float32)
        paint = tl.lin(tl.load_png(SWATCH / f"{paint_name}.png")[..., :3]).astype(np.float32)
        assert base.shape == paint.shape, (base.shape, paint.shape)
        lb, lp = base @ LUM.astype(np.float32), paint @ LUM.astype(np.float32)
        is_mat = pset["test"](base, lb).astype(np.float32)
        blur = lambda a_: tl.box_blur(tl.box_blur(a_, PAINT_BLUR), PAINT_BLUR)
        cover = blur(is_mat)
        sharp = tl.box_blur(lp * is_mat, 1) / np.maximum(tl.box_blur(is_mat, 1), 1e-5)     # the painting, nearly as painted
        ratio = np.where(cover > 0.5, sharp / np.maximum(blur(lb * is_mat) / np.maximum(cover, 1e-5), 1e-5), 1.0)
        ratio = np.clip(ratio, 0.3, 4.0)
        hgt, wid = lb.shape
        r_ = math.radians(deg)
        toward = np.array([math.sin(r_), math.cos(r_), 0.0])     # from the piece to the camera
        right = np.array([math.cos(r_), -math.sin(r_), 0.0])     # the picture's right (renders are flipped)
        x = wid / 2 - 0.5 + (P[den] @ right) * 1000 * PAINT_PXMM
        y = hgt / 2 - 0.5 + (P[den, 2] - floor - centre_h) * 1000 * PAINT_PXMM
        w = np.clip(N[den].astype(np.float64) @ toward, 0, 1) ** 2 * ((x > 0) & (x < wid - 1) & (y > 0) & (y < hgt - 1))
        num += w * np.log(tl.bilinear(ratio, x, y, wrap=False))
        wsum += w
        st[view] = dict(render=f"reference/game/mosh-pit/refpack/wear/{base_name}.png",
                        painting=f"reference/game/mosh-pit/refpack/out/{paint_name}.png",
                        ratio_p5_50_95=[round(float(v), 2) for v in np.percentile(ratio[cover > 0.5], (5, 50, 95))])
    r = np.exp(PAINT * num / (wsum + 0.15))                      # texels facing no view keep their own tone
    tone[den] *= r
    pale = PAINT_PALE * np.clip((r - 1) / 1.5, 0, 1)[:, None]
    mean_d = swatch(MATS[pset["mat"]]["sw"])[1]
    white = float(mean_d @ LUM) / mean_d                         # the cast that turns the dye grey at the same brightness
    cast[den] = cast[den] * (1 - pale) + white[None] * pale
    st["tone_change_p5_50_95"] = [round(float(v), 2) for v in np.percentile(r, (5, 50, 95))]
if paint_stats:
    log("painted wear", json.dumps(paint_stats))

# emblem faces: plain placeholders, or the artwork when it exists
if "MP_Emblems" in names:
    p = names.index("MP_Emblems")
    em = json.loads((ROOT / "projects/mosh-pit-top/review/stage3-crop-top.json").read_text(encoding="utf-8"))["emblems"]
    sel = (piece == p) & (mat == "art")
    # Which emblem a texel is on, by the nearest emblem centre in front view (the MP_Emblem face numbers did not survive
    # the weld: all 0 in the saved workbench, 2026-11-29). Centres are the build report's, in cm.
    cen = np.array([[v["centre_cm"][0] / 100.0, v["centre_cm"][1] / 100.0 - H0] for v in em.values()])
    eid = np.argmin(((P[:, None, [0, 2]] - cen[None]) ** 2).sum(2), axis=1) if sel.any() else np.zeros(n, np.int64)
    ids = list(range(len(em)))
    art_used = {}
    for k, name in zip(ids, em):
        e = sel & (eid == k)
        assert e.any(), name
        far = float(np.sqrt(((P[e][:, [0, 2]] - cen[k]) ** 2).sum(1)).max() * 1000)
        assert far < em[name]["diameter_mm"] * 0.75, (name, far)
        art = ART / f"emblem-{name}.png"
        if not art.exists():
            cast[e] = np.array(EMBLEM_FLAT[name], np.float32)
            tone[e] = 1.0
            continue
        # The artwork: a square picture of the button's face, its rim touching the frame. Laid on the disc as the
        # picture shows it: up is world up within the disc's plane, and the picture's right is the workbench's +X
        # (the workbench is mirror-handed; its renders are flipped, and so is the game).
        img = tl.lin(tl.load_png(art)[..., :3]).astype(np.float32)
        c3, nz = P[e].mean(0), N[e].astype(np.float64).mean(0)
        nz /= np.linalg.norm(nz)
        up = np.array([0, 0, 1.0]) - nz * nz[2]
        up /= np.linalg.norm(up)
        right = np.array([1.0, 0, 0]) - nz * nz[0] - up * up[0]
        right /= np.linalg.norm(right)
        q = P[e] - c3
        x, y = q @ right, q @ up
        rad = float(np.sqrt(x * x + y * y).max())
        half = img.shape[0] / 2 * ART_INSET
        rgb = tl.bilinear(img, img.shape[1] / 2 - 0.5 + x / rad * half, img.shape[0] / 2 - 0.5 + y / rad * half, wrap=False)
        cast[e] = np.clip(rgb, 0, 1)
        tone[e] = 1.0
        lum = rgb @ LUM.astype(np.float32)
        H[e] = 0.05 * (np.sqrt(np.clip(lum, 0, 1)) - float(np.sqrt(np.clip(lum, 0, 1)).mean()))
        if name.startswith("button"):                            # stamped metal [picture]
            metal[e], rough[e] = 0.85, 0.46
        else:                                                    # printed and lacquered
            rough[e] = 0.40
        art_used[name] = dict(file=str(art.relative_to(ROOT)).replace("\\", "/"), radius_mm=round(rad * 1000, 1))
    log("emblems", json.dumps(art_used) if art_used else "placeholders")


# ---------------------------------------------------------------------------------------------------- construction lines
def loop_faces(m):
    return np.repeat(np.arange(len(m["ls"])), m["lt"])


def face_normals(o):
    a = np.empty(len(o.data.polygons) * 3)
    o.data.polygons.foreach_get("normal", a)
    return a.reshape(-1, 3) @ np.array(o.matrix_world, np.float64)[:3, :3].T


def sharp_lines(o, m, angle=50.0):
    """Polylines along the edges where a piece's surface turns sharply: a strap's or a patch's own outline."""
    fn = face_normals(o)
    order = np.argsort(m["le"], kind="stable")
    e, f = m["le"][order], loop_faces(m)[order]
    i = np.flatnonzero(e[1:] == e[:-1])
    pick = (fn[f[i]] * fn[f[i + 1]]).sum(1) < math.cos(math.radians(angle))
    pairs = [tuple(int(v) for v in m["ev"][k]) for k in np.unique(e[i[pick]])]
    return [m["co"][c] for c in tl.chains(pairs, split_junctions=True) if len(c) >= 2]


def border_lines(m, key, faces):
    """Polylines between faces whose key differs (key: per face)."""
    mk = dict(m, region=key)
    edges = tl.edge_kinds(mk, faces)
    return tl.lines_of(mk, edges, lambda kind, r1, r2, mid, d: kind == "border")


def near(lines, sel, radius):
    """Distance (mm; inf beyond radius) and arc length (mm) from the texels sel to polylines."""
    if not lines:
        return np.full(len(sel), np.inf), np.zeros(len(sel))
    d, s, _ = tl.kd_near(tl.line_samples(lines, 0.0005), P[sel], radius / 1000.0)
    return d * 1000.0, s * 1000.0


def sew(sel, d, s, offset, pitch, width, thread, groove=0.0):
    """A row of stitches at `offset` mm either side of a line, on the texels sel."""
    th, hole = tl.stitch(d, s, offset, pitch, width)
    if thread:                                                   # its own dye: the denim's gold topstitching
        tone[sel] = tone[sel] * (1 - th) + thread["tone"] * th * (0.85 + 0.15 * ao[sel])
        dye[sel[th > 0.45]] = thread["dye"]
        cast[sel[th > 0.45]] = 1.0
        target.setdefault(thread["dye"], (np.array(thread["target"]), "stitch"))
    else:                                                        # the piece's own colour, a paler thread
        tone[sel] = tone[sel] * (1 - 0.8 * th) + np.minimum(1.0, tone[sel] * 2.4 + 0.10) * 0.8 * th
    tone[sel] *= 1 - 0.5 * hole
    H[sel] += 0.22 * th - 0.18 * hole
    if groove:
        H[sel] -= groove * np.exp(-(np.where(np.isfinite(d), d, 99.0) / 0.8) ** 2)
    rough[sel] += 0.06 * th


lines_drawn = {}
for p, (o, m, name) in enumerate(zip(objs, meshes, names)):
    key = PIECE_MAT[name]
    sel = np.flatnonzero((piece == p) & (mat == key))
    if not len(sel):
        continue
    edge = sharp_lines(o, m) if key in EDGE_WEAR and name not in ("MP_Cutoffs", "MP_CropTop", "MP_Glove", "MP_BootUpper") else []
    # An edge of a patch that lies over one of the shell's rips is a tear's rim (the back pockets' rips), not an
    # outline: no stitching round it; its denim is frayed pale instead.
    tears = []
    if name == "MP_BackPockets":                                 # the rims over the shell's own rips (its lip faces, tag 23)
        ms = meshes[names.index("MP_Cutoffs")]
        lf = np.flatnonzero(ms["region"] == 23)
        lip = ms["co"][np.unique(np.concatenate([ms["lv"][ms["ls"][f]:ms["ls"][f] + ms["lt"][f]] for f in lf]))]
        tears = [c for c in edge if np.sqrt(((c[:, None] - lip[None]) ** 2).sum(2)).min(1).max() < 0.012]
    edge = [c for c in edge if not any(c is t for t in tears)]
    if tears:
        d, _ = near(tears, sel, 6.0)
        w = np.exp(-(np.where(np.isfinite(d), d, 99.0) / 1.8) ** 2) * (0.5 + 0.5 * np.clip(grain[sel] + 0.6, 0, 1))
        tone[sel] *= 1 + 1.3 * w
        lines_drawn[name + " tears"] = len(tears)
    if edge:
        d, s = near(edge, sel, 8.0)
        if name in EDGE_STITCH:
            off, pitch, width, thread = EDGE_STITCH[name]
            sew(sel, d, s, off, pitch, width, thread)
        w = np.exp(-(np.where(np.isfinite(d), d, 99.0) / 1.1) ** 2) * (0.6 + 0.4 * np.clip(grain[sel] + 0.5, 0, 1))
        tone[sel] *= 1 + WEAR * EDGE_WEAR[key] * w
        rough[sel] += 0.08 * w
        lines_drawn[name] = dict(edges=len(edge), length_m=round(float(sum(np.linalg.norm(np.diff(c, axis=0), axis=1).sum() for c in edge)), 2))
    seams = []
    if name == "MP_Cutoffs":                                     # panel seams, the waistband's lower edge and its top
        reg, pan = m["region"], m["panel"]
        k = np.where(reg == 4, 900, np.where(np.isin(reg, (1, 2, 3)), pan * 10 + (reg == 1), -1))
        seams = border_lines(m, k, np.flatnonzero(k >= 0))
        thread, rows = GOLD, (3.0, 4.4, 1.3)
    elif name == "MP_CropTop":                                   # side and shoulder seams: front from back
        ctr = np.add.reduceat(m["co"][m["lv"]], m["ls"]) / m["lt"][:, None]
        main = np.flatnonzero(m["region"] == 40)
        seams = border_lines(m, (ctr[:, 1] > -0.012).astype(np.int32), main)
        thread, rows = None, (2.5, 3.6, 0.8)
    elif name == "MP_BootUpper":                                 # where the upper's parts are sewn: its UV seams
        mk = dict(m, region=np.where(m["region"] == 82, 82, 80))
        edges = tl.edge_kinds(mk, np.flatnonzero(m["region"] != 82), tl.edge_seams(o))
        seams = tl.lines_of(mk, edges, lambda kind, r1, r2, mid, d: kind == "seam")
        seams = [c for c in seams if np.linalg.norm(np.diff(c, axis=0), axis=1).sum() > 0.03]
        thread, rows = None, (2.6, 3.4, 0.9)
    if seams:
        d, s = near(seams, sel, 8.0)
        sew(sel, d, s, *rows, thread, groove=0.30)
        lines_drawn[name + " seams"] = dict(lines=len(seams), length_m=round(float(sum(np.linalg.norm(np.diff(c, axis=0), axis=1).sum() for c in seams)), 2))
log("lines", json.dumps(lines_drawn), "%.0f s" % (time.time() - T0))

# ---------------------------------------------------------------------------------------------------- the maker's badge
# Pressed into the belt's back, beside the centre loop, black on black (shared/badge/README.md; the user, 2026-11-29: "put
# the maker's badge on the belt on the backside. as always, make it discreet"): sunk, matte, a touch darker, in the belt's
# own dye. Its patch of the belt was moved to free room at 10 texels a mm (tools/uv_mosh_pit.py --badge; the move is in
# the stage-5 report). The leather, stitching and wear are read by place in the world, so they run on across the patch;
# only the lettering needs the patch's own coordinates: each texel goes back through the move onto the belt's straight
# island, whose axes are along and across the belt. It reads towards the workbench's -X at the back (mirror-handed).
BADGE_ART, BADGE_PX = ROOT / "shared/badge/badge-natural20.png", 40.0      # 57 x 23.5 mm at 40 px a mm
BADGE_ = dict(press=0.17, rough=0.14, darker=0.20)               # the Sock Hop belt's, black leather too (passed in game)
badge_rep = None
UVREP = json.loads((ROOT / f"projects/mosh-pit/review/stage5-uv-{ITEM}.json").read_text(encoding="utf-8"))
if "badge" in UVREP:
    mv = UVREP["badge"]
    pb = np.flatnonzero((piece == names.index(mv["piece"])) & np.isin(face, mv["faces"]))
    assert len(pb), "the badge's faces hold no texels"
    pxy = np.stack([idx[pb] % SIZE, idx[pb] // SIZE], 1).astype(np.float64) + 0.5
    back = (pxy - np.array(mv["to_centre_px"])) / mv["scale"] / mv["belt_texels_per_mm"]      # mm from the patch's middle, on the belt's island
    ax = int(np.argmax([abs(np.corrcoef(back[:, j], P[pb, 0])[0, 1]) for j in (0, 1)]))     # the map axis that runs along the belt
    rd = np.corrcoef(back[:, ax], -P[pb, 0])[0, 1]
    upc = np.corrcoef(back[:, 1 - ax], P[pb, 2])[0, 1]
    X, Y = np.sign(rd) * back[:, ax], np.sign(upc) * back[:, 1 - ax]
    ink, deep, _ = tl.decal(BADGE_ART, BADGE_PX, X, Y)
    H[pb] -= (BADGE_["press"] * deep).astype(np.float32)
    rough[pb] += BADGE_["rough"] * ink
    tone[pb] *= 1 - BADGE_["darker"] * ink
    badge_rep = dict(BADGE_, texels=int(len(pb)), reading_corr=round(float(abs(rd)), 3), up_corr=round(float(abs(upc)), 3),
                     letters_texels=int((ink > 0.5).sum()), px_per_mm=round(float(np.median(tpm[pb])) / 1000, 2),
                     span_mm=[round(float(np.ptp(X)), 1), round(float(np.ptp(Y)), 1)])
log("badge", json.dumps(badge_rep) if badge_rep else "none: no \"badge\" in the stage-5 report (run tools/uv_mosh_pit.py --item=top --badge --save)")


# ---------------------------------------------------------------------------------------------------- thread cards
def cards(name, cloth, cell_mm, width_mm, solid, lengths, seed, root_tone=None):
    """Threads drawn into a card piece's alpha: each card runs from the cloth's cut (root) to its tip."""
    if name not in names:
        return None
    p, c = names.index(name), meshes[names.index(cloth)]
    m = meshes[p]
    tree = BVHTree.FromPolygons(c["co"].tolist(), [c["lv"][a:a + k].tolist() for a, k in zip(c["ls"], c["lt"])])
    dist = np.array([tree.find_nearest(v.tolist())[3] for v in m["co"]])
    tip = (dist > 0.002).astype(np.float64)[m["lv"]]             # per loop: 0 at the cut, 1 at the thread's end
    sel = np.flatnonzero(piece == p)
    tri = m["tl"][btri[sel]]
    t = np.einsum("nk,nk->n", bary[sel], tip[tri])
    uv, tv = m["uv"][tri].astype(np.float64), tip[tri]
    e1, e2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
    det = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]
    det = np.where(np.abs(det) < 1e-14, 1e-14, det)
    gu = ((tv[:, 1] - tv[:, 0]) * e2[:, 1] - (tv[:, 2] - tv[:, 0]) * e1[:, 1]) / det
    gv = ((tv[:, 2] - tv[:, 0]) * e1[:, 0] - (tv[:, 1] - tv[:, 0]) * e2[:, 0]) / det
    across = np.where(np.abs(gu) > np.abs(gv), idx[sel] // SIZE, idx[sel] % SIZE) / tpm[sel] * 1000.0     # mm along the cut
    # Threads: one to a cell along the cut, each with its own length, lean and waver, thinner to its tip. A thread may
    # lean into the next cell, so each texel asks its own cell and both neighbours. (The first cards drew every
    # thread straight down its own cell and read as a comb: the user's source has ragged, leaning threads.)
    cell0 = np.floor(across / cell_mm).astype(np.int64)
    on = np.zeros(len(sel), bool)
    shade_ = np.ones(len(sel), np.float32)
    for dc in (-1, 0, 1):
        cell = cell0 + dc
        centre = cell + 0.5 + 0.5 * (tl.hash01(seed, cell) - 0.5)
        lean = 1.8 * (tl.hash01(seed + 4, cell) - 0.5)
        phase = math.tau * tl.hash01(seed + 5, cell)
        length = lengths[0] + (lengths[1] - lengths[0]) * tl.hash01(seed + 1, cell) ** 1.5
        there = tl.hash01(seed + 2, cell) < 0.85
        pos = centre + lean * t + 0.22 * np.sin(5.0 * t + phase) * t
        wide = width_mm * (1.0 - 0.35 * np.clip(t / np.maximum(length, 1e-3), 0, 1))
        hit = (np.abs(across / cell_mm - pos) * cell_mm < wide / 2) & (t < length) & there
        shade_ = np.where(hit & ~on, 0.80 + 0.40 * tl.hash01(seed + 3, cell), shade_).astype(np.float32)
        on |= hit
    alpha[sel] = np.where(on | (t < solid), 1.0, 0.0)
    tone[sel] *= shade_                                          # each thread its own shade
    if root_tone is not None:                                    # at the cut the threads are still the cloth: its tone there
        tone[sel] *= root_tone + (1 - root_tone) * np.clip(t / 0.5, 0, 1)
    return dict(texels=int(len(sel)), opaque_share=round(float(alpha[sel].mean()), 3), texel_mm=round(float(1000 / np.median(tpm[sel])), 3))


def cards_painted(name, cloth, strip, frame_mm, length_mm, base, loose=None, cut=0.38, root_mm=0.6):
    """Painted fray (--fray=painted; the user, 2026-11-29: "perhaps painted artwork might make it look less fake"): the
    image model's picture of a length of the frayed edge on pure green (refpack/out/<strip>.png, frame_mm wide, the
    cloth along its top) is laid along the cards: across the picture is along the cut (mirrored tile after tile, so
    it joins itself), down the picture is root to tip, at the picture's own scale (length_mm: the card's length).
    Green is see-through. The threads take the cloth's dye (base: its material): their tone is the picture's
    brightness against the cloth's own, and pale threads lose colour as painted wear does."""
    if name not in names:
        return None
    p, c = names.index(name), meshes[names.index(cloth)]
    m = meshes[p]
    tree = BVHTree.FromPolygons(c["co"].tolist(), [c["lv"][a:a + k].tolist() for a, k in zip(c["ls"], c["lt"])])
    dist = np.array([tree.find_nearest(v.tolist())[3] for v in m["co"]])
    tip = (dist > 0.002).astype(np.float64)[m["lv"]]
    sel = np.flatnonzero(piece == p)
    tri = m["tl"][btri[sel]]
    t = np.einsum("nk,nk->n", bary[sel], tip[tri])
    uv, tv = m["uv"][tri].astype(np.float64), tip[tri]
    e1, e2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
    det = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]
    det = np.where(np.abs(det) < 1e-14, 1e-14, det)
    gu = ((tv[:, 1] - tv[:, 0]) * e2[:, 1] - (tv[:, 2] - tv[:, 0]) * e1[:, 1]) / det
    gv = ((tv[:, 2] - tv[:, 0]) * e1[:, 0] - (tv[:, 1] - tv[:, 0]) * e2[:, 0]) / det
    across = np.where(np.abs(gu) > np.abs(gv), idx[sel] // SIZE, idx[sel] % SIZE) / tpm[sel] * 1000.0     # mm along the cut
    img = tl.load_png(SWATCH / f"{strip}.png")[..., :3]          # rows from the bottom; the cloth is at the top
    hgt, wid = img.shape[:2]
    pxmm = wid / frame_mm
    key = img[..., 1] - np.maximum(img[..., 0], img[..., 2])
    a_img = 1 - np.clip((key - 0.10) / 0.25, 0, 1)
    solid = a_img.mean(1)                                        # per row: the share that is cloth or thread
    rows_cloth = np.flatnonzero(solid > 0.9)
    edge_row = int(rows_cloth.min())                             # the lowest row that is still all cloth (rows count from the bottom)
    r_blur = max(1, int(round(pxmm / (np.median(tpm[sel]) / 1000.0) / 2.5)))    # about a texel of the atlas
    rgb = tl.lin(img).astype(np.float32)
    a_b = tl.box_blur(a_img.astype(np.float32), r_blur)
    rgb_b = tl.box_blur(rgb * a_img[..., None].astype(np.float32), r_blur) / np.maximum(a_b, 1e-3)[..., None]
    x = across * pxmm
    mcol = np.mod(x, 2 * wid)
    x = np.where(mcol >= wid, 2 * wid - 1 - mcol, mcol)
    y = edge_row + root_mm * pxmm - t * length_mm * pxmm         # the root starts root_mm inside the picture's cloth
    inside = y > 1
    al = np.where(inside, tl.bilinear(a_b, x, np.clip(y, 0, hgt - 1), wrap=False), 0.0)
    col = tl.bilinear(rgb_b, x, np.clip(y, 0, hgt - 1), wrap=False)
    alpha[sel] = (al > cut).astype(np.float32)
    M = MATS[base]
    mean = swatch(M["sw"])[1]
    lum = col @ LUM.astype(np.float32)
    rel = lum / float(mean @ LUM)
    tone[sel] = np.clip(M["tone"] * rel, 0.02, 1.0)
    pale = np.clip((rel - 1) / 2.0, 0, 1)[:, None] * 0.8
    cast[sel] = (1 - pale) + (float(mean @ LUM) / mean)[None] * pale
    dye[sel] = M["dye"]
    rough[sel] = 0.93
    if loose:
        # Threads much paler than their cloth (denim's white weft) cannot be reached inside the cloth's dye: at full tone
        # the first painted fringe came out teal, not pale. Past the cut they take `loose`'s channel (the cream cotton)
        # and the picture's own colour against that channel's, within 0.6 to 1.4 [mine].
        L_ = MATS[loose]
        lmean = swatch(L_["sw"])[1]
        out = t * length_mm > 1.0
        tone[sel[out]] = np.clip(L_["tone"] * lum[out] / float(lmean @ LUM), 0.02, 1.0)
        chroma = col[out] / np.maximum(lum[out], 1e-4)[:, None] / (lmean / float(lmean @ LUM))[None]
        cast[sel[out]] = np.clip(chroma, 0.6, 1.4)
        dye[sel[out]] = L_["dye"]
    return dict(painted=f"reference/game/mosh-pit/refpack/out/{strip}.png", px_per_mm=round(pxmm, 1), edge_row_from_top=hgt - 1 - edge_row,
                texels=int(len(sel)), opaque_share=round(float(alpha[sel].mean()), 3), tone_p5_50_95=[round(float(v), 2) for v in np.percentile(tone[sel][alpha[sel] > 0.5], (5, 50, 95))])


# The top's painted threads, first try (1.0.0.6): the strip at its own scale (60 mm a frame) and the cloth's tone at 0.32.
# The user: "the vest piece, I think, looks the same as before". Its threads were as thin as the drawn ones, and no
# paler: a thread's tone stops at 1, three times the cloth's. So the cloth's tone is halved (0.16; its dye doubles, the
# cloth looks the same) to give threads six times the cloth's brightness [mine]. Then the user: "The problem is they are
# hair-like. If possible maybe make them less frequent?" So a second strip, fray-top2: about eight short thick tufts
# of twisted yarn in 9 cm of edge, with bare gaps, and no fine threads.
FRAY = OPT.get("fray", "painted")                             # the user picked painted in game (1.0.0.7, 2026-11-29)
if FRAY == "painted":
    card_stats = {"MP_Fringe": cards_painted("MP_Fringe", "MP_Cutoffs", "fray-denim", 120.0, 20.0, "denim", loose="cotton"),
                  "MP_TopThreads": cards_painted("MP_TopThreads", "MP_CropTop", "fray-top2", 90.0, 9.0, "knit", root_mm=-0.5)}   # root_mm: no band of painted cloth along the cut
else:
    card_stats = {"MP_Fringe": cards("MP_Fringe", "MP_Cutoffs", 1.6, 1.0, 0.08, (0.25, 1.0), 31),
                  "MP_TopThreads": cards("MP_TopThreads", "MP_CropTop", 1.6, 0.95, 0.12, (0.20, 1.0), 41,
                                         root_tone=MATS["knit"]["tone"] / MATS["fray"]["tone"])}
log("cards", json.dumps(card_stats))

# ---------------------------------------------------------------------------------------------------- shade, encode
shade = AO_FLOOR + (1 - AO_FLOOR) * ao
flat = np.isin(mat, ("fringe", "fray", "ripthread", "art"))
is_metal = np.isin(mat, ("steel", "brass"))                    # their grime is already in (aged_metal)
tone *= np.where(flat, 0.8 + 0.2 * ao, np.where(is_metal, 1.0, shade))
rough += 0.10 * (1 - ao)
# the top's turned cut edge: 1.8 mm of cloth seen edge-on. Left at the cloth's tone it caught the light as a pale line
# along every armhole and the neck (first textured renders, 2026-11-29): it is the shaded inside of a cut.
turned = (mat == "knit") & (region == 41)
tone[turned] *= 0.5
rough[turned] = 0.97
tl.check_finite(tone=tone, rough=rough, H=H, cast=cast)
clipped = {k: round(float((tone[mat == k] > 1).mean()), 4) for k in sorted(set(mat.tolist()))}
tone, rough = np.clip(tone, 0.02, 1).astype(np.float32), np.clip(rough, 0.15, 0.97).astype(np.float32)
nrm = tl.height_to_normal(SIZE, idx, H, P, (1.0 / tpm).astype(np.float32))
tilt = tl.tilt_degrees(nrm)
steps = len(tl.height_steps(SIZE, idx, H, P))
log("normals %.0f s" % (time.time() - T0))

seen = (ao > 0.3) & (alpha > 0.5)
colours, solved = {}, {}
for name, (tgt, key) in sorted(target.items()):
    sel = (dye == name) & seen & ((mat == key) if key != "stitch" else True)
    mean_tone = float(tone[sel].mean()) if sel.any() else 1.0
    c = tgt / (mean_tone * tl.cone_weight(tl.CONES[name]))
    solved[name] = dict(sets=key, target_linear=[round(float(x), 4) for x in tgt], mean_tone=round(mean_tone, 3),
                        texels=int((dye == name).sum()), over_1=bool((c > 1).any()))
    colours[name] = [round(float(x), 4) for x in np.clip(c, 0, 1)]
undyed = sorted(set(dye.tolist()) - set(colours))
assert not undyed, undyed

atlas = tl.Atlas(SIZE, idx, 24)
clear = atlas.clear_block(160) or tl.free_block(SIZE, idx, 160)
assert clear is not None, "no room for the see-through block"
maps = tl.encode_maps(atlas, tone, nrm, rough, metal, dye, clear, "Leather_Primary", 160, alpha=alpha, cast=cast)
prev = tl.preview_maps(atlas, tone, nrm, dye, colours, alpha=alpha, cast=cast, as_built=True)
for k, arr in maps.items():
    tl.write_png(TEX / f"{k}.png", arr)
for k, arr in prev.items():
    tl.write_png(CACHE / f"preview_{k}.png", arr)
tl.write_png(CACHE / "preview_pm.png", maps["PM"])

mj = json.loads((PROJECT / "art/material.json").read_text(encoding="utf-8"))
mj["colors"] = colours
MATJSON.write_text(json.dumps(mj, indent=2) + "\n", encoding="utf-8", newline="\n")


def stats(sel):
    return dict(texels=int(sel.sum()), tone=[round(float(x), 3) for x in np.percentile(tone[sel], (5, 50, 95))],
                rough=[round(float(x), 3) for x in np.percentile(rough[sel], (5, 50, 95))],
                tilt_deg=round(float(tilt[sel].mean()), 2), tilt_p99=round(float(np.percentile(tilt[sel], 99)), 1))


rep = dict(item=ITEM, size=SIZE, texels=n, fill=round(n / SIZE ** 2, 3), clear_block=list(clear), cast=CAST, wear=WEAR,
           swatches={k: dict(file=f"reference/game/mosh-pit/refpack/out/swatch-{k}.png", tile_mm=v) for k, v in TILE_MM.items()},
           painted_wear=paint_stats, emblem_art=globals().get("art_used", {}), fray=FRAY, colours=colours, solved=solved, tone_over_1_share=clipped, height_steps=steps, lines=lines_drawn, cards=card_stats, badge=badge_rep,
           materials={k: stats(mat == k) for k in sorted(set(mat.tolist()))}, seconds=round(time.time() - T0))
REPORT.write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8", newline="\n")
log(json.dumps({k: rep[k] for k in ("colours", "tone_over_1_share", "height_steps", "seconds")}))
log(json.dumps(rep["materials"]))
