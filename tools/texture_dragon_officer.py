"""Dragon Officer stage 6: the maps of one item, on the stage-5 layout (tools/uv_dragon_officer.py). Base maps first.

  blender.cmd --background reference/game/workbench/dragon-officer.blend --python-exit-code 1
      --python tools/texture_dragon_officer.py -- --item=tunic|boots [--size=4096] [--rebake] [--out=<dir>]

It never saves the .blend. Writes projects/<item>/art/textures/{BM,NM,PM,MSK}.png, the dye defaults into
art/material.json and projects/dragon-officer/review/stage6-texture-<item>.json; previews and caches go to
reference/game/workbench/build-dragon-officer-tex-<item>/.

A fork of tools/texture_mosh_pit.py (references/painted-textures.md), without its wear paintings, artwork and thread cards:
- the two materials are swatches painted from the source picture by the image model
  (reference/game/dragon-officer/refpack/out/swatch-cloth.png, swatch-leather.png, prompts beside them), each asked for at
  20 cm a frame [prompt]; flattened, cross-faded so it tiles, and read in world space from three sides;
- a swatch gives the tone, a slight cast inside the dye and the relief; a channel's default dye is its swatch's mean colour;
- gold (the dress's edge cord, studs, buckle, rings, eyelets, the ankle stud) is aged metal drawn by script;
- construction from the mesh: wear and a stitch row along the leather pieces' own edges, ambient occlusion.
The painted detail (embroidery, tooling, filigree) is the next pass.
Channels, the same on both items: Cloth_Primary the red cloth, Leather_Primary the brown leather, Leather_Secondary the
boot's sole and heel, Metal_Primary gold, Cloth_Secondary the laces.
BM values reach the game as linear (references/texturing.md section 3): tones here are linear. Numbers without a source are
[mine], set by eye to the source picture.
"""
import json
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import texlib as tl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in ARGS if a.startswith("--"))
ITEM, SIZE = OPT.get("item", "tunic"), int(OPT.get("size", "4096"))
COLL, PROJECT = dict(tunic=("DO_Tunic", "dragon-officer-tunic"), boots=("DO_BootsItem", "dragon-officer-boots"))[ITEM]
PROJECT = ROOT / "projects" / PROJECT
CACHE = ROOT / f"reference/game/workbench/build-dragon-officer-tex-{ITEM}"
SWATCH = ROOT / "reference/game/dragon-officer/refpack/out"
OUT = Path(OPT["out"]).resolve() if "out" in OPT else None
TEX, MATJSON = (OUT, OUT / "material.json") if OUT else (PROJECT / "art/textures", PROJECT / "art/material.json")
REPORT = (OUT or ROOT / "projects/dragon-officer/review") / f"stage6-texture-{ITEM}.json"
for d in (TEX, CACHE, REPORT.parent):
    d.mkdir(parents=True, exist_ok=True)
T0 = time.time()
LUM = np.array([0.2126, 0.7152, 0.0722])
AO_SIZE, AO_DISTANCE, AO_SAMPLES, AO_FLOOR = 2048, 0.02, 64, 0.45
CAST = float(OPT.get("cast", 0.12))
TILE_MM = dict(cloth=200.0, leather=200.0)                       # [prompt]
FLAT_PX, FADE_PX, RELIEF_PX = 96, 96, 10

# material: swatch, dye channel, mean tone, roughness, relief (mm for one standard deviation of the swatch's fine detail)
MATS = {
    # deepen: the user, 2026-12-02, of the first render ("deepen the red"): the BM reaches the game as linear, so the swatch's
    # own mean read lighter and more brick than the source's crimson; 0.55 of it [mine]
    "cloth":   dict(sw="cloth", dye="Cloth_Primary", tone=0.45, rough=0.90, relief=0.030, deepen=0.55),
    "leather": dict(sw="leather", dye="Leather_Primary", tone=0.40, rough=0.62, relief=0.030),
    "sole":    dict(sw=None, dye="Leather_Secondary", tone=0.50, rough=0.78, target=(0.035, 0.022, 0.015)),
    "gold":    dict(sw=None, dye="Metal_Primary", tone=0.80, rough=0.34, metal=1.0, target=(0.70, 0.45, 0.12)),
    "lace":    dict(sw=None, dye="Cloth_Secondary", tone=0.70, rough=0.85, target=(0.38, 0.24, 0.12)),
    # the ring keepers: the strap's leather under its own key, so the paintings (made before the keepers were) leave it alone
    "keeper":  dict(sw="leather", dye="Leather_Primary", tone=0.40, rough=0.62, relief=0.030),
    # the vials' bulbs: a filled potion, glossy, each on a dye channel of its own (the user, 2026-12-02: "two vials, a
    # different color for each -- like red and blue"); her left is the source's red; the colours and the gloss are mine
    "potionl": dict(sw=None, dye="Custom_1", tone=0.62, rough=0.15, target=(0.55, 0.012, 0.02), potion=True),
    "potionr": dict(sw=None, dye="Custom_2", tone=0.62, rough=0.15, target=(0.02, 0.10, 0.60), potion=True),
}
PIECE_MAT = {"DO_Dress": "cloth", "DO_Belt": "leather", "DO_HipStrap": "leather", "DO_Pauldrons": "leather",
             "DO_Buckle": "gold", "DO_Rings": "gold", "DO_Studs": "gold", "DO_RingKeepers": "keeper", "DO_VialL": "gold", "DO_VialR": "gold",
             "DO_BootUpper": "leather", "DO_BootCuff": "leather", "DO_BootSole": "sole", "DO_BootEyelets": "gold", "DO_BootLaces": "lace"}
REGION_MAT = {("DO_Dress", 4): "gold", ("DO_VialL", 5): "potionl", ("DO_VialR", 5): "potionr"}                           # the edge cord
EDGE_STITCH = {"DO_Belt": (3.5, 3.6, 0.9), "DO_HipStrap": (2.6, 3.2, 0.8), "DO_Pauldrons": (3.0, 3.6, 0.9), "DO_BootCuff": (3.0, 3.6, 0.9)}
EDGE_WEAR = 0.40                                                 # leather paler on an edge


def log(*a):
    print("OUT", *a, flush=True)


def swatch(name):
    """(h, w, 4) float32: linear RGB over the swatch's mean luminance and its relief in standard deviations; and the
    swatch's mean linear colour. Flattened, then cross-faded at the edges so it tiles (texture_mosh_pit.py's)."""
    f = CACHE.parent / f"build-dragon-officer-swatch-{name}.npz"
    src = SWATCH / f"swatch-{name}.png"
    if f.exists() and f.stat().st_mtime > src.stat().st_mtime and "rebake" not in OPT:
        z = np.load(f)
        return z["img"], z["mean"]
    rgb = tl.lin(tl.load_png(src)[..., :3]).astype(np.float32)
    mean = rgb.reshape(-1, 3).mean(0)
    rgb = rgb / np.maximum(tl.box_blur(rgb, FLAT_PX), 1e-4) * mean
    lum = np.sqrt(np.clip(rgb @ LUM.astype(np.float32), 0, None))
    hgt = lum - tl.box_blur(lum, RELIEF_PX)
    hgt = np.clip(hgt / max(float(hgt.std()), 1e-6), -3, 3)
    img = np.concatenate([rgb / float(mean @ LUM), hgt[..., None]], 2)
    for axis in (0, 1):
        n_ = img.shape[axis]
        w = np.linspace(0, 1, FADE_PX, dtype=np.float32).reshape((-1, 1, 1) if axis == 0 else (1, -1, 1))
        head, tail = np.take(img, range(FADE_PX), axis), np.take(img, range(n_ - FADE_PX, n_), axis)
        body = np.take(img, range(FADE_PX, n_ - FADE_PX), axis)
        img = np.concatenate([w * head + (1 - w) * tail, body], axis)
    np.savez(f, img=img.astype(np.float32), mean=mean)
    return img.astype(np.float32), mean


def triplanar(img, mm, N, tile_mm, full_px):
    s = full_px / tile_mm
    out = np.zeros((len(mm), img.shape[2]), np.float32)
    for a in range(0, len(mm), 1500000):
        p, n_ = mm[a:a + 1500000] * s, np.abs(N[a:a + 1500000]).astype(np.float64) ** 8
        n_ /= n_.sum(1, keepdims=True)
        acc = 0
        for ax, (i, j) in enumerate(((1, 2), (0, 2), (0, 1))):
            acc = acc + n_[:, ax, None] * tl.bilinear(img, p[:, i], p[:, j])
        out[a:a + 1500000] = acc
    return out


# ---------------------------------------------------------------------------------------------------- the bake
objs = sorted((o for o in bpy.data.collections[COLL].objects if o.type == "MESH" and o.name not in ("DO_Leg_Skin", "DO_Thigh_Skin")), key=lambda o: o.name)
names = [o.name for o in objs]
meshes = [tl.mesh_arrays(o, {"region": "DO_Region"}, split=(0, 0)) for o in objs]
bake = tl.bake_texels(meshes, SIZE)
idx, piece, face, P, N = (bake[k] for k in ("idx", "piece", "face", "P", "N"))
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


tpm = np.zeros(n)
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
target = {}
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
        rough[sel] += 0.05 * np.clip(-s[:, 3], -2, 2)
        tgt = mean * M.get("deepen", 1.0)
    elif M.get("metal"):
        t_, h_, m_, r_, grime_ = tl.aged_metal(mm[sel], ao[sel], M["tone"], M["rough"], seed=70)
        tone[sel], rough[sel], metal[sel], H[sel] = t_, r_, m_, h_
        tgt = np.array(M["target"])
    elif M.get("potion"):
        # smooth glass over a liquid: no grain; deep under the cap, where the neck shades it, brightest low on the bulb, where light gathers in a liquid
        z_ = P[sel, 2]
        v_ = (z_ - z_.min()) / max(float(z_.max() - z_.min()), 1e-6)
        tone[sel] = M["tone"] * np.interp(v_, [0.0, 0.12, 0.38, 0.75, 1.0], [0.95, 1.30, 1.12, 0.72, 0.42])
        tgt = np.array(M["target"])
    else:
        tone[sel] = M["tone"] * (1 + 0.07 * grain[sel])
        rough[sel] += 0.07 * grain[sel] + 0.04 * fine[sel]
        H[sel] = 0.03 * grain[sel] + 0.012 * fine[sel]
        tgt = np.array(M["target"])
    target[M["dye"]] = (np.asarray(tgt, np.float64), key)
log("materials", {k: int((mat == k).sum()) for k in sorted(set(mat.tolist()))}, "%.0f s" % (time.time() - T0))


def loop_faces(m):
    return np.repeat(np.arange(len(m["ls"])), m["lt"])


def face_normals(o):
    a = np.empty(len(o.data.polygons) * 3)
    o.data.polygons.foreach_get("normal", a)
    return a.reshape(-1, 3) @ np.array(o.matrix_world, np.float64)[:3, :3].T


def sharp_lines(o, m, angle=50.0):
    fn = face_normals(o)
    order = np.argsort(m["le"], kind="stable")
    e, f = m["le"][order], loop_faces(m)[order]
    i = np.flatnonzero(e[1:] == e[:-1])
    pick = (fn[f[i]] * fn[f[i + 1]]).sum(1) < math.cos(math.radians(angle))
    pairs = [tuple(int(v) for v in m["ev"][k]) for k in np.unique(e[i[pick]])]
    return [m["co"][c] for c in tl.chains(pairs, split_junctions=True) if len(c) >= 2]


# ---------------------------------------------------------------------------------------------------- painted detail
# The image model paints the gold work and the leather's tooling onto flat renders of the item
# (tools/render_dragon_officer_textured.py --flat, shots paint_*; prompts reference/game/dragon-officer/refpack/prompts/
# paint-*.txt), keeping every outline; it is read back here by 3D position (references/painted-textures.md section 2).
# Per texel of cloth or leather, over the views it faces (weighted by how squarely):
# - gold: how gold the painting is there (bright, yellow: green over red and blue over red in a band). Past GOLD_CUT the
#   texel becomes gold thread: the gold channel, part metal, raised GOLD_H mm;
# - tooling, on leather that stays leather: the painting's brightness over the render's local mean, as tone and as relief.
# Not tested for what hides what: a texel behind another piece takes that piece's paint (the cloth under a plate).
PAINT = float(OPT.get("paint", 1.0))
PAINT_PXMM, PAINT_BLUR, GOLD_CUT, GOLD_H = 2.4, 3, 0.45, 0.22
# A view paints only what faces it within about 50 degrees: in game (1.0.0.3) the tunic's sides, which neither the front nor
# the back painting faces, carried stretched fragments of both ("all over the place").
FACING = 0.64
PAINT_SETS = {
    "tunic": {"front": (0, 1.21, "paint_tunic_front", "paint-tunic-front"), "back": (180, 1.21, "paint_tunic_back", "paint-tunic-back")},
    "boots": {"front": (0, 0.24, "paint_boots_front", "paint-boots-front"), "left": (90, 0.24, "paint_boots_left", "paint-boots-left"),
              "back": (180, 0.24, "paint_boots_back", "paint-boots-back"), "right": (270, 0.24, "paint_boots_right", "paint-boots-right")},
}
paint_stats = {}
views = PAINT_SETS.get(ITEM, {}) if PAINT > 0 else {}
if views and all((SWATCH / f"{v[3]}.png").exists() for v in views.values()):
    body_ = next(o for o in bpy.context.scene.objects if o.type == "MESH" and o.name.endswith("_NKD_Body_A_Mesh"))
    floor = min((body_.matrix_world @ v.co).z for v in body_.data.vertices)
    den = np.flatnonzero(np.isin(mat, ("cloth", "leather")))
    numg, numr, wsum = np.zeros(len(den)), np.zeros(len(den)), np.zeros(len(den))
    numa, wall = np.zeros(len(den)), np.zeros(len(den))        # the same without the facing limit, for the free-form windows
    sm = lambda a_, lo, hi: np.clip((a_ - lo) / (hi - lo), 0, 1)                     # noqa: E731
    VIEW = {}
    L32 = LUM.astype(np.float32)
    for view, (deg, centre_h, base_name, paint_name) in views.items():
        base = tl.lin(tl.load_png(SWATCH.parent / "wear" / f"{base_name}.png")[..., :3]).astype(np.float32)
        paint = tl.lin(tl.load_png(SWATCH / f"{paint_name}.png")[..., :3]).astype(np.float32)
        assert base.shape == paint.shape, (base.shape, paint.shape)
        lb, lp = base @ L32, paint @ L32

        def goldness(im, lum):
            r_ = np.maximum(im[..., 0], 1e-4)
            return sm(lum, 0.10, 0.20) * sm(im[..., 1] / r_, 0.33, 0.48) * sm(0.55 - im[..., 2] / r_, 0.0, 0.2)
        gold_img = goldness(paint, lp)
        brown = ((base[..., 0] > 1.3 * base[..., 2]) & (base[..., 1] / np.maximum(base[..., 0], 1e-4) > 0.22) & (lb > 0.006) & (lb < 0.25)
                 & (goldness(base, lb) < 0.3)).astype(np.float32)
        keep = brown * (gold_img < 0.3)
        blur = lambda a_: tl.box_blur(tl.box_blur(a_, PAINT_BLUR * 2), PAINT_BLUR * 2)   # noqa: E731
        cover = blur(brown)
        local = blur(lb * brown) / np.maximum(cover, 1e-5)
        ratio = np.where((cover > 0.5) & (keep > 0.5), tl.box_blur(lp, 1) / np.maximum(local, 1e-5), 1.0)
        ratio = np.clip(ratio, 0.4, 2.2)
        hgt, wid = lb.shape
        r_ = math.radians(deg)
        toward = np.array([math.sin(r_), math.cos(r_), 0.0])
        right = np.array([math.cos(r_), -math.sin(r_), 0.0])     # the picture's right (renders are flipped)
        x = wid / 2 - 0.5 + (P[den] @ right) * 1000 * PAINT_PXMM
        y = hgt / 2 - 0.5 + (P[den, 2] - floor - centre_h) * 1000 * PAINT_PXMM
        facing = N[den].astype(np.float64) @ toward
        w = np.clip(facing, 0, 1) ** 2 * ((x > 0) & (x < wid - 1) & (y > 0) & (y < hgt - 1)) * (facing > FACING)
        g_here = tl.bilinear(gold_img, x, y, wrap=False)
        VIEW[view] = (gold_img, right, centre_h)
        w_all = np.clip(facing, 0, 1) ** 2 * ((x > 0) & (x < wid - 1) & (y > 0) & (y < hgt - 1))
        numa += w_all * g_here
        wall += w_all
        numg += w * g_here
        numr += w * np.log(tl.bilinear(ratio, x, y, wrap=False))
        wsum += w
        paint_stats[view] = dict(render=f"reference/game/dragon-officer/refpack/wear/{base_name}.png",
                                 painting=f"reference/game/dragon-officer/refpack/out/{paint_name}.png",
                                 gold_share_of_picture=round(float((gold_img > 0.5).mean()), 4))
    g = numg / (wsum + 0.15)
    r = np.exp(PAINT * numr / (wsum + 0.15))
    gold = np.zeros(n, bool)
    gold[den] = g > GOLD_CUT
    gold_all = np.zeros(n, bool)                             # as painted from every view that sees the texel at all
    gold_all[den] = numa / (wall + 0.15) > GOLD_CUT
    # ---- stray specks out of the painted gold, before anything is drawn: a gold texel with almost no gold round it (under
    # 12% of a 15-texel box, or 7% of a 27-texel one) is a speck of paint, not part of a motif (in game, 1.0.0.4: a gold dot by
    # the collar). Run after the drawn lines it ate their ends at the corners of texture islands, where a box is mostly empty:
    # the seam piping stopped 8 mm short of each slit.
    removed = 0
    for gm in (gold, gold_all):
        img_ = np.zeros(SIZE * SIZE, np.float32)
        img_[idx] = gm
        img_ = img_.reshape(SIZE, SIZE)
        lone = (tl.box_blur(img_, 7).reshape(-1)[idx] < 0.12) | (tl.box_blur(img_, 13).reshape(-1)[idx] < 0.07)
        # and a blob up to 4 mm across with nothing round it: no gold in the ring between an 11- and a 27-texel box
        ring_ = (tl.box_blur(img_, 13) * 729 - tl.box_blur(img_, 5) * 121) / 608
        lone |= ring_.reshape(-1)[idx] < 0.01
        removed += int((gm & lone).sum())
        gm &= ~lone
    paint_stats["specks_removed_texels"] = removed
    gs = np.zeros(n, np.float32)
    gs[den] = g
    can = np.isin(mat, ("cloth", "leather"))

    # ---- borders drawn from the mesh. In game (1.0.0.1) the painted gold round the boots' tops, heels and toe tips, the
    # collar and the dress's lower edges was "inconsistent and broken in places": a border is a line of one width along an
    # edge, and two paintings of it from two sides never agree where they meet. So every such border is cleared of paint
    # and drawn here at one distance from its edge; the free-form work (dragons, scrolls, filigree, the key bands) stays painted.
    def open_edges(m, faces_ok):
        """Polylines along the edges that have one face among faces_ok (a free edge of that cloth)."""
        lf = np.repeat(np.arange(len(m["ls"])), m["lt"])
        ok = faces_ok[lf]
        cnt = np.bincount(m["le"][ok], minlength=len(m["ev"]))
        pairs = [tuple(int(v) for v in m["ev"][k]) for k in np.flatnonzero(cnt == 1)]
        return [m["co"][c] for c in tl.chains(pairs, split_junctions=True) if len(c) >= 2]

    def dist(lines, sel, radius_mm, arc=False):
        if not lines or not len(sel):
            return (np.full(len(sel), np.inf), np.zeros(len(sel))) if arc else np.full(len(sel), np.inf)
        d_, s_arc, _ = tl.kd_near(tl.line_samples(lines, 0.0005), P[sel], radius_mm / 1000.0)
        d_ = np.where(np.isfinite(d_), d_ * 1000.0, np.inf)
        return (d_, s_arc * 1000.0) if arc else d_

    drawn = {}
    for p, (o, m, name) in enumerate(zip(objs, meshes, names)):
        if name == "DO_Dress":
            sel = np.flatnonzero((piece == p) & can)
            lines = open_edges(m, np.isin(m["region"], (1, 2, 3)))
            mid = [np.asarray(c).mean(0) for c in lines]
            groups = {"hem": [c for c, q in zip(lines, mid) if q[2] < 1.05], "collar": [c for c, q in zip(lines, mid) if q[2] > 1.50],
                      "sleeve": [c for c, q in zip(lines, mid) if 1.05 <= q[2] <= 1.50]}
            # name: (cleared out to, [(line from, to)]) in mm from the edge [mine, after the painted front]
            spec = {"hem": (10.5, [(6.5, 9.5)]), "collar": (7.0, [(3.5, 6.0)]), "sleeve": (8.0, [(5.0, 7.5)])}
            for key, (clear_to, bands) in spec.items():
                d_ = dist(groups[key], sel, 40.0)
                gold[sel[d_ < clear_to]] = False
                for lo, hi in bands:
                    gold[sel[(d_ >= lo) & (d_ <= hi)]] = True
                drawn[key] = dict(edges=len(groups[key]), line_mm=bands)
            # The princess seams' piping: one line of one width down each seam, where the layout cuts the panels
            # (tools/uv_dragon_officer.py, PRINCESS: the seam's distance from the centre by height), in front from the
            # armhole to the slit's apex and behind to the hem. The painted piping broke wherever the cloth turned from
            # its view (over the bust). Painted gold within 6 mm of the seam is cleared first.
            PR = ((0.81, 0.094), (0.85, 0.092), (1.09, 0.075), (1.20, 0.070), (1.33, 0.090), (1.42, 0.135), (1.44, 0.150))
            zs_ = np.arange(0.80, 1.4401, 0.002)
            xs_ = np.interp(zs_, [q[0] for q in PR], [q[1] for q in PR])
            for _ in range(3):                                   # the table's corners rounded: a drawn curve, not a polyline
                xs_ = np.convolve(np.pad(xs_, 15, mode="edge"), np.ones(31) / 31, mode="valid")
            q = P[sel]
            body_ = m["region"][face[sel]] != 2
            painted = gold_all[sel].copy()
            # Painted gold is kept on the dress only inside the windows of its free-form work; everywhere else on the body
            # it is cleared (the painted seam piping broke over the bust and ran beside any drawn line). Windows, in the
            # body's own frame (+x her left) [mine, read off the renders]: the chest's scrollwork, the small dragon, the
            # back's dragon, the collar, and the hem's scrolls.
            front = q[:, 1] > 0
            # the small dragon's window holds a length of painted piping too: only its largest connected patch of gold is
            # the dragon (flood fill on a 1.5 mm grid in front view), the rest of the window is cleared
            # measured in the painting: the dragon spans x 46-113 mm, z 1.435-1.50 (my first window, read off a render, cut it)
            dragon_w = front & (q[:, 0] > 0.036) & (q[:, 0] < 0.125) & (q[:, 2] > 1.422) & (q[:, 2] < 1.515) & body_
            # found in the front painting itself, where the dragon is one crisp shape: inside the window's rectangle of the
            # picture, the largest connected patch of gold (the seam's painted piping crosses the window as a thin line)
            gimg, right_, ch_ = VIEW["front"]
            hgt_, wid_ = gimg.shape
            px = wid_ / 2 - 0.5 + (q @ right_) * 1000 * PAINT_PXMM
            py = hgt_ / 2 - 0.5 + (q[:, 2] - floor - ch_) * 1000 * PAINT_PXMM
            x0, x1 = int(px[dragon_w].min()) - 2, int(px[dragon_w].max()) + 3
            y0, y1 = int(py[dragon_w].min()) - 2, int(py[dragon_w].max()) + 3
            crop = gimg[max(y0, 0):y1, max(x0, 0):x1] > 0.2      # the dragon is a darker, redder gold than the piping
            lab = np.zeros(crop.shape, int)
            sizes, cur = {}, 0
            for i0, j0 in zip(*np.nonzero(crop)):
                if lab[i0, j0]:
                    continue
                cur += 1
                stack, cnt = [(i0, j0)], 0
                lab[i0, j0] = cur
                lo_, hi_ = [i0, j0], [i0, j0]
                while stack:
                    a_, b_ = stack.pop()
                    cnt += 1
                    lo_, hi_ = [min(lo_[0], a_), min(lo_[1], b_)], [max(hi_[0], a_), max(hi_[1], b_)]
                    for da in (-1, 0, 1):
                        for db in (-1, 0, 1):
                            u2, v2 = a_ + da, b_ + db
                            if 0 <= u2 < crop.shape[0] and 0 <= v2 < crop.shape[1] and crop[u2, v2] and not lab[u2, v2]:
                                lab[u2, v2] = cur
                                stack.append((u2, v2))
                # The dragon is painted in several separate shapes (horns, head, body). All of them lie inside the window;
                # the seam's piping and a plate's edge run through it and out. So a patch is the dragon's when it touches
                # none of the window's sides.
                edge_ = lo_[0] <= 1 or lo_[1] <= 1 or hi_[0] >= crop.shape[0] - 2 or hi_[1] >= crop.shape[1] - 2
                sizes[cur] = 0 if edge_ else cnt
            keep_ids = [k for k, v in sizes.items() if v >= 12]
            only = np.zeros(gimg.shape, np.float32)
            only[max(y0, 0):y1, max(x0, 0):x1] = np.isin(lab, keep_ids)
            is_dragon = np.zeros(len(q), bool)
            is_dragon[dragon_w] = tl.bilinear(only, px[dragon_w], py[dragon_w], wrap=False) > 0.5
            gold[sel[dragon_w]] = is_dragon[dragon_w]
            drawn["small_dragon"] = dict(patches=len(sizes), kept=len(keep_ids), kept_px=int(sum(sizes[k] for k in keep_ids)))
            back_w = ~front & (np.abs(q[:, 0]) < 0.03 + 0.06 * np.clip((q[:, 2] - 1.30) / 0.08, 0, 1)) & (q[:, 2] > 1.19)
            chest_w = front & (np.abs(q[:, 0]) < 0.045) & (q[:, 2] > 1.22) & (q[:, 2] <= 1.49)
            for w_ in (chest_w, back_w & (q[:, 2] <= 1.49)):       # free-form work on open cloth: as painted, whatever its slope
                gold[sel[w_ & body_]] = painted[w_ & body_]
            # the collar's own band only: at this height the shoulders beside it lie behind the plates and took their
            # painted edges as stray marks on the back (in game, 1.0.0.4)
            collar_w = (q[:, 2] > 1.49) & (np.abs(q[:, 0]) < 0.085)
            keepw = collar_w | (q[:, 2] < 0.925) | chest_w | dragon_w | back_w
            gold[sel[body_ & ~keepw]] = False
            # The piping: the layout's seam curve; behind, moved sideways as a whole to where the painted seam meets the
            # hem's scrolls (read at 93-95 cm), so the drawn line runs into them.
            pr_q = np.interp(q[:, 2], zs_, xs_)
            near_ = body_ & ~front & painted & (q[:, 2] > 0.93) & (q[:, 2] < 0.95) & (np.abs(np.abs(q[:, 0]) - pr_q) < 0.035)
            back_off = float(np.median(np.abs(q[near_, 0]) - pr_q[near_])) if near_.sum() > 50 else 0.0
            dx = (np.abs(q[:, 0]) - pr_q - np.where(front, 0.0, back_off)) * 1000.0
            # In front the line runs down into the border round each slit (in game, 1.0.0.4, it stopped short and beside
            # it: "they should join with the lower lines"). Each slit's apex is read from the hem's own edge; the curve is
            # moved sideways to pass through it, by the full difference at the apex and none 12 cm above, and the line
            # ends where the border's band begins (8 mm over the apex).
            hp = np.concatenate([np.asarray(c) for c in groups["hem"]])
            join = {}
            for sgn in (1, -1):
                cand = hp[(hp[:, 1] > 0) & (hp[:, 0] * sgn > 0.03) & (hp[:, 0] * sgn < 0.14)]
                apex = cand[np.argmax(cand[:, 2])]
                s_ = front & (q[:, 0] * sgn > 0)
                shift = (abs(apex[0]) - float(np.interp(apex[2], zs_, xs_))) * np.clip(1 - (q[:, 2] - apex[2]) / 0.12, 0, 1)
                dx = np.where(s_, (np.abs(q[:, 0]) - pr_q - shift) * 1000.0, dx)
                keepw = keepw & ~(s_ & (q[:, 2] < apex[2] + 0.03) & (q[:, 2] > apex[2] + 0.004) & (np.abs(np.abs(q[:, 0]) - abs(apex[0])) < 0.004))
                join["L" if sgn > 0 else "R"] = dict(apex_x_mm=round(float(apex[0]) * 1000, 1), apex_z=round(float(apex[2]), 3))
            apex_z = {1: join["L"]["apex_z"], -1: join["R"]["apex_z"]}
            z_end = np.where(q[:, 0] > 0, apex_z[1], apex_z[-1]) + 0.001      # right down to the apex: ended 8 mm over it, the line still stopped short
            on = body_ & ~keepw & (q[:, 2] < 1.435) & np.where(front, q[:, 2] > z_end, True)
            gold[sel[on & (np.abs(dx) < 1.7)]] = True
            drawn["princess_joins_slit"] = join
            # Small lone patches of gold round the collar and the top of the chest, out. In game (1.0.0.5) a gold dot still sat
            # under the collar's edge: too big for the texel filter, and lying beside the scrollwork, so not alone in a
            # box. Here the gold is grouped in front view on a 1 mm grid (touching cells, corners too) and any group under
            # SMALL cells goes; the motifs there are hundreds to thousands of cells.
            # (grouped in front view first, the dot stayed: there the collar stands in front of the cloth under it and
            # the dot read as part of the collar's scroll. The groups are taken in space, on a 1.5 mm grid of cells that
            # touch, corners too.)
            SMALL = 30
            zone = body_ & (q[:, 2] > 1.44) & (np.abs(q[:, 0]) < 0.10) & gold[sel]
            vox = np.floor(q[zone] / 0.0015).astype(int)
            keys = [tuple(v_) for v_ in vox.tolist()]
            occ = set(keys)
            lab, comp = {}, {}
            cur = 0
            for k0 in occ:
                if k0 in lab:
                    continue
                cur += 1
                stack, cells = [k0], 0
                lab[k0] = cur
                while stack:
                    a_ = stack.pop()
                    cells += 1
                    for da in (-1, 0, 1):
                        for db in (-1, 0, 1):
                            for dc in (-1, 0, 1):
                                nb_ = (a_[0] + da, a_[1] + db, a_[2] + dc)
                                if nb_ in occ and nb_ not in lab:
                                    lab[nb_] = cur
                                    stack.append(nb_)
                comp[cur] = cells
            small = {k_ for k_, c_ in comp.items() if c_ < SMALL}
            kill = np.zeros(len(q), bool)
            kill[zone] = np.array([lab[k_] in small for k_ in keys])
            gold[sel[kill]] = False
            removed_at = {}
            for k_, hit in zip(keys, kill[zone]):
                if hit:
                    removed_at.setdefault(lab[k_], []).append(k_)
            drawn["collar_patches"] = dict(groups=sorted(comp.values()),
                                           removed=[dict(cells=comp[g_], x_mm=round(float(np.mean([c_[0] for c_ in v_])) * 1.5, 1),
                                                         y_mm=round(float(np.mean([c_[1] for c_ in v_])) * 1.5, 1),
                                                         z=round(float(np.mean([c_[2] for c_ in v_])) * 0.0015, 3)) for g_, v_ in removed_at.items()])
            # The sleeve bands: nothing painted is kept on the sleeves (the paintings see them at a slant and under the
            # shoulder plates). The key pattern is drawn in the band's own coordinates, along the sleeve's edge and up from
            # it: two border lines and a meander of 2 mm lines repeating every 14 mm [mine, after the painted bands].
            d_, s_ = dist(groups["sleeve"], sel, 60.0, arc=True)
            slv = m["region"][face[sel]] == 2
            gold[sel[slv]] = False
            u_, v_ = np.mod(s_, 14.0), d_ - 8.5
            key = ((v_ >= 0) & (v_ < 2) & (u_ < 12)) | ((u_ >= 10) & (u_ < 12) & (v_ >= 0) & (v_ < 10)) | ((v_ >= 8) & (v_ < 10) & (u_ >= 4) & (u_ < 12))                 | ((u_ >= 4) & (u_ < 6) & (v_ >= 4) & (v_ < 10)) | ((v_ >= 4) & (v_ < 6) & (u_ >= 4) & (u_ < 8)) | ((u_ < 2) & (v_ >= 0) & (v_ < 14))                 | ((v_ >= 12) & (v_ < 14))
            lines_ = ((d_ >= 5.0) & (d_ <= 7.5)) | ((d_ >= 23.5) & (d_ <= 26.0))
            gold[sel[slv & (key | lines_)]] = True
            drawn["sleeve_key_band"] = dict(period_mm=14, from_edge_mm=[8.5, 22.5])
        elif name == "DO_Pauldrons":
            # The plates: nothing painted is kept as gold (a plate's edge line painted from the front ended half way round
            # it); every plate's outline carries one gold edge of one width, drawn from its own sharp edges.
            sel = np.flatnonzero((piece == p) & can)
            d_ = dist(sharp_lines(o, m), sel, 20.0)
            gold[sel] = False
            gold[sel[d_ < 2.2]] = True
            drawn["plate_edges_mm"] = 2.2
        elif name == "DO_BootCuff":
            sel = np.flatnonzero((piece == p) & can)
            d_ = dist(sharp_lines(o, m), sel, 20.0)
            gold[sel[d_ < 7.0]] = False
            gold[sel[d_ < 2.6]] = True
            drawn["cuff"] = dict(line_mm=2.6)
        elif name == "DO_BootUpper":
            sel = np.flatnonzero((piece == p) & can)
            q = P[sel]
            for sgn in (1, -1):
                s_ = q[:, 0] * sgn > 0
                tip = q[s_][np.argmax(q[s_][:, 1])]
                dt = np.linalg.norm(q - tip, axis=1) * 1000.0
                # The cap's tooling: from the front painting alone, whatever way a texel faces. Front and side paintings
                # each drew their own cap, and where they met one side read "more painted than the other" (in game,
                # 1.0.0.4). One picture gives one design, the same on both sides of the toe.
                gimg, right_, ch_ = VIEW["front"]
                hgt_, wid_ = gimg.shape
                cap = s_ & (dt <= 40.0)
                px = wid_ / 2 - 0.5 + (q[cap] @ right_) * 1000 * PAINT_PXMM
                py = hgt_ / 2 - 0.5 + (q[cap, 2] - floor - ch_) * 1000 * PAINT_PXMM
                gold[sel[cap]] = tl.bilinear(gimg, px, py, wrap=False) > GOLD_CUT
                ring = s_ & (dt > 40.0) & (dt < 56.0)
                gold[sel[ring]] = False
                gold[sel[s_ & (dt >= 46.0) & (dt <= 49.0)]] = True                 # the toe cap's edge: one arc at one distance from the tip
            heel = (q[:, 1] < -0.03) & (q[:, 2] < 0.17)                            # the heel counter's painted arcs differ view to view: left plain
            gold[sel[heel]] = False
            drawn["toe_cap_edge_mm"] = [46.0, 49.0]
    # ---- close small breaks in the painted gold: a 2-texel dilate then erode in the atlas [mine]
    img = np.zeros(SIZE * SIZE, np.float32)
    img[idx] = gold
    img = img.reshape(SIZE, SIZE)
    grown = (tl.box_blur(img, 2) > 0.22).astype(np.float32)
    closed = tl.box_blur(grown, 2) > 0.62
    before = int(gold.sum())
    gold = (gold | closed.reshape(-1)[idx]) & can
    paint_stats["borders_drawn"] = drawn
    paint_stats["closing_added_texels"] = int(gold.sum()) - before

    # The hip strap at its rings takes no paint: the paintings were made with each ring lying higher on the strap, and
    # read back they left a gold ring and its shadow on the leather beside the ring's new place (render, 2026-12-02).
    # (the tunic's pieces only: the boots have neither)
    at_ring = np.zeros(n, bool)
    if "DO_HipStrap" in names:
        at_ring |= (piece == names.index("DO_HipStrap")) & (P[:, 1] > 0) & (np.abs(np.abs(P[:, 0]) - 0.093) < 0.045)
    # and the belt at the back's middle, where the studs were taken out for the maker's badge: the paintings still had them,
    # and read back they left two flat gold discs on the lettering
    if "DO_Belt" in names:
        at_ring |= (piece == names.index("DO_Belt")) & (P[:, 1] < 0) & (np.abs(P[:, 0]) < 0.045)
    gold &= ~at_ring
    paint_stats["strap_at_rings_unpainted_texels"] = int(at_ring.sum())
    lea = (mat == "leather") & ~gold
    rr = np.ones(n, np.float32)
    rr[den] = np.clip(r, 0.55, 1.6)
    rr[at_ring] = 1.0
    tone[lea] *= rr[lea]
    H[lea] += 0.10 * np.log(rr[lea])
    gi = np.flatnonzero(gold)
    paint_stats["gold_texels"] = dict(on_cloth=int((mat[gi] == "cloth").sum()), on_leather=int((mat[gi] == "leather").sum()))
    mat[gi] = "thread"
    dye[gi] = MATS["gold"]["dye"]
    tone[gi] = 0.80 * (0.86 + 0.14 * np.clip(grain[gi] + 0.5, 0, 1))
    rough[gi] = 0.46 + 0.05 * fine[gi]
    metal[gi] = 0.6
    cast[gi] = 1.0
    H[gi] += GOLD_H
    paint_stats["tooling_tone_p5_50_95"] = [round(float(v), 2) for v in np.percentile(rr[lea], (5, 50, 95))] if lea.any() else None
    log("painted detail", json.dumps(paint_stats))

# ---------------------------------------------------------------------------------------------------- construction lines
lines_drawn = {}
for p, (o, m, name) in enumerate(zip(objs, meshes, names)):
    if name not in EDGE_STITCH:
        continue
    sel = np.flatnonzero((piece == p) & (mat == "leather"))
    edge = sharp_lines(o, m)
    if not len(sel) or not edge:
        continue
    d, s, _ = tl.kd_near(tl.line_samples(edge, 0.0005), P[sel], 0.008)
    d, s = d * 1000.0, s * 1000.0
    off, pitch, width = EDGE_STITCH[name]
    th, hole = tl.stitch(d, s, off, pitch, width)
    tone[sel] = tone[sel] * (1 - 0.8 * th) + np.minimum(1.0, tone[sel] * 2.2 + 0.08) * 0.8 * th
    tone[sel] *= 1 - 0.5 * hole
    H[sel] += 0.22 * th - 0.18 * hole
    w = np.exp(-(np.where(np.isfinite(d), d, 99.0) / 1.1) ** 2) * (0.6 + 0.4 * np.clip(grain[sel] + 0.5, 0, 1))
    tone[sel] *= 1 + EDGE_WEAR * w
    rough[sel] += 0.08 * w
    lines_drawn[name] = dict(edges=len(edge), length_m=round(float(sum(np.linalg.norm(np.diff(c, axis=0), axis=1).sum() for c in edge)), 2))
log("lines", json.dumps(lines_drawn), "%.0f s" % (time.time() - T0))

# ---------------------------------------------------------------------------------------------------- wear (option A)
# The user, 2026-12-03, "let's try A": light scripted wear, brightness and gloss only, so the dyes work as before.
# - leather (belt, hip strap, pauldrons, boot cuff and upper): texlib.leather_wear's scuffs, flecks and cracks, strongest
#   where leather rubs: within a few mm of its own edges, on the boot's toe and heel counter, on a pauldron's top;
# - cloth: rubbed paler and a little rougher in mottled patches near its free edges (hem, cuffs, collar, slits) and in a
#   band below the belt, where the belt rides on it.
# --wear=0 leaves it out; --wear=0.5 halves it. Every number here is [mine], set by eye.
WEAR = float(OPT.get("wear", 1.0))
# 1.0.0.16 (scuff 0.80, crack 0.45, edge 6 mm, base 0.30; cloth 0.35 within 35 mm) was invisible in game (the user, 2026-12-03:
# "I can see no difference"); 1.0.0.17 is exaggerated on purpose, to be dialled back from what shows
LEATHER_WEAR = dict(scuff=2.2, crack=1.2, crack_h=0.08, rough=0.25, base=0.45, edge_mm=12.0)
CLOTH_WEAR = dict(pale=1.1, rough=0.15, edge_mm=70.0, belt_band_mm=100.0, base=0.25)
wear_rep = dict(strength=WEAR)


def free_lines(m, faces_ok=None):
    """Polylines along the mesh's open edges (an edge with one face), of faces_ok's faces if given."""
    lf = loop_faces(m)
    keep = np.ones(len(lf), bool) if faces_ok is None else faces_ok[lf]
    e = m["le"][keep]
    cnt = np.bincount(e, minlength=len(m["ev"]))
    pairs = [tuple(int(v) for v in m["ev"][k]) for k in np.flatnonzero(cnt == 1)]
    return [m["co"][c] for c in tl.chains(pairs, split_junctions=True) if len(c) >= 2]


if WEAR > 0:
    zone = np.zeros(n, np.float32)
    lea_w = np.zeros(n, bool)
    cloth_w = np.zeros(n, bool)
    for p, (o, m, name) in enumerate(zip(objs, meshes, names)):
        sel = np.flatnonzero((piece == p) & np.isin(mat, ("leather", "cloth")))
        if not len(sel):
            continue
        is_cloth = PIECE_MAT[name] == "cloth"
        lines_ = free_lines(m) + ([] if is_cloth else sharp_lines(o, m))
        if lines_:
            d, _, _ = tl.kd_near(tl.line_samples(lines_, 0.001), P[sel], 0.08)
            d = np.where(np.isfinite(d), d * 1000.0, 999.0)
        else:
            d = np.full(len(sel), 999.0)
        if is_cloth:
            cloth_w[sel] = True
            zone[sel] = np.maximum(CLOTH_WEAR["base"], np.exp(-(d / CLOTH_WEAR["edge_mm"]) ** 2))
            continue
        lea_w[sel] = True
        z_ = LEATHER_WEAR["base"] + (1 - LEATHER_WEAR["base"]) * np.exp(-d / LEATHER_WEAR["edge_mm"])
        if name == "DO_Pauldrons":
            z_ = np.maximum(z_, 0.55 * tl.smoothstep(0.4, 0.9, N[sel, 2]))
        if name == "DO_BootUpper":
            # the toe and the heel counter: the far ends of the boot's footprint along its length, low down
            q = P[sel]
            low = q[:, 2] < q[:, 2].min() + 0.06
            fwd = np.zeros(len(sel))
            for side in (q[:, 0] < 0, q[:, 0] >= 0):
                s_ = side & low
                if not s_.any():
                    continue
                y = q[side, 1]
                ys = q[s_, 1]
                fwd[side] = np.maximum(tl.smoothstep(ys.max() - 0.05, ys.max(), y), tl.smoothstep(ys.min() + 0.04, ys.min(), y))
            z_ = np.maximum(z_, 0.8 * fwd * tl.smoothstep(0.10, 0.04, q[:, 2] - q[:, 2].min()))
            # the crease across the front of the ankle, where the boot folds as the foot bends (the front faces +y)
            h_ = q[:, 2] - q[:, 2].min()
            z_ = np.maximum(z_, 0.75 * tl.smoothstep(0.2, 0.7, N[sel, 1]) * tl.smoothstep(0.06, 0.10, h_) * tl.smoothstep(0.17, 0.12, h_))
        zone[sel] = np.clip(z_, 0, 1)
    belt_ = np.flatnonzero(piece == names.index("DO_Belt")) if "DO_Belt" in names else []
    if len(belt_) and cloth_w.any():
        bz = float(P[belt_, 2].min())
        under = tl.smoothstep(CLOTH_WEAR["belt_band_mm"] / 1000.0, 0.0, bz - P[:, 2]) * (P[:, 2] < bz + 0.005)
        zone[cloth_w] = np.maximum(zone[cloth_w], 0.7 * under[cloth_w])
    li = np.flatnonzero(lea_w & (mat == "leather"))
    if len(li):
        crack, scuff = tl.leather_wear(mm[li], zone[li], 20.0, seed=90, crack_seed=91)
        tone[li] *= 1 + WEAR * (LEATHER_WEAR["scuff"] * scuff + LEATHER_WEAR["crack"] * crack)
        H[li] -= WEAR * LEATHER_WEAR["crack_h"] * crack
        rough[li] += WEAR * LEATHER_WEAR["rough"] * scuff
        wear_rep["leather"] = dict(LEATHER_WEAR, texels=int(len(li)), zone_p50_95=[round(float(v), 2) for v in np.percentile(zone[li], (50, 95))],
                                   scuff_p95=round(float(np.percentile(scuff, 95)), 3), crack_p95=round(float(np.percentile(crack, 95)), 3))
    ci = np.flatnonzero(cloth_w & (mat == "cloth"))
    if len(ci):
        blot = tl.smoothstep(0.0, 0.5, tl.fbm(mm[ci], 6.0, 3, 95) + 0.5 * tl.fbm(mm[ci], 25.0, 2, 96) + 0.6 * (zone[ci] - 0.5))
        rub = zone[ci] * blot
        tone[ci] *= 1 + WEAR * CLOTH_WEAR["pale"] * rub
        rough[ci] += WEAR * CLOTH_WEAR["rough"] * rub
        wear_rep["cloth"] = dict(CLOTH_WEAR, texels=int(len(ci)), rubbed_share=round(float((rub > 0.3).mean()), 3))
log("wear", json.dumps(wear_rep), "%.0f s" % (time.time() - T0))

# ---------------------------------------------------------------------------------------------------- shade, encode
shade = AO_FLOOR + (1 - AO_FLOOR) * ao
# ---------------------------------------------------------------------------------------------------- the maker's badge
# Pressed into the belt's back, beside the centre, on her right (shared/badge/README.md; as on the Mosh Pit belt, passed in
# game): sunk, matte, darker, in the belt's own dye. Its patch of the belt was moved to free room at 10 texels a mm
# (tools/uv_dragon_officer.py; the move is in the stage-5 report). Only the lettering needs the patch's own coordinates:
# each texel goes back through the move onto the belt's straight island, whose axes are along and across the belt.
BADGE_ART, BADGE_PX = ROOT / "shared/badge/badge-natural20.png", 40.0      # 57 x 23.5 mm at 40 px a mm
BADGE_ = dict(press=0.17, rough=0.14, darker=0.30)               # the jeans' burned patch's press and roughness; darker is mine for brown leather
badge_rep = None
UVREP = json.loads((ROOT / f"projects/dragon-officer/review/stage5-uv-{ITEM}.json").read_text(encoding="utf-8"))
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
log("badge", json.dumps(badge_rep) if badge_rep else "none")

tone *= np.where(mat == "gold", 1.0, shade)                      # the metal's grime is already in (aged_metal)
rough += 0.10 * (1 - ao)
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
    sel = (dye == name) & seen & (mat == key)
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

mj_file = PROJECT / "art/material.json"
MASKS = dict(tunic=["Underwear_Bra", "Nipple Covers", "Underwear_Panties", "Underwear_Panties_Tail", "Private_Parts", "ModestyLeaf"],
             boots=["feet", "shins", "knees"])
mj = json.loads(mj_file.read_text(encoding="utf-8")) if mj_file.exists() else dict(
    shader="CHAR_BASE_AlphaTest_2S", normal_encoding="bg3-ag", mask_slots=MASKS[ITEM])
mj["colors"] = colours
MATJSON.write_text(json.dumps(mj, indent=2) + "\n", encoding="utf-8", newline="\n")


def stats(sel):
    return dict(texels=int(sel.sum()), tone=[round(float(x), 3) for x in np.percentile(tone[sel], (5, 50, 95))],
                rough=[round(float(x), 3) for x in np.percentile(rough[sel], (5, 50, 95))],
                tilt_deg=round(float(tilt[sel].mean()), 2), tilt_p99=round(float(np.percentile(tilt[sel], 99)), 1))


rep = dict(painted_detail=paint_stats, wear=wear_rep, item=ITEM, size=SIZE, texels=n, fill=round(n / SIZE ** 2, 3), clear_block=list(clear), cast=CAST,
           swatches={k: dict(file=f"reference/game/dragon-officer/refpack/out/swatch-{k}.png", tile_mm=v) for k, v in TILE_MM.items()},
           colours=colours, solved=solved, tone_over_1_share=clipped, height_steps=steps, lines=lines_drawn,
           materials={k: stats(mat == k) for k in sorted(set(mat.tolist()))}, seconds=round(time.time() - T0))
REPORT.write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8", newline="\n")
log(json.dumps({k: rep[k] for k in ("colours", "tone_over_1_share", "height_steps", "seconds")}))
log(json.dumps(rep["materials"]))
