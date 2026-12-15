"""Santa's Enchantress Outfit, stage 6: BM, NM, PM and MSK of the three texture sets (tools/uv_santa_enchantress.py),
each on one 4096 atlas, and the material.json of every item that wears it.

  tools\\bin\\blender.cmd --background reference\\game\\workbench\\santa-enchantress.blend --python-exit-code 1
      --python tools\\texture_santa_enchantress.py -- --item=clothes|boots|gloves [--rebake] [--out=<dir>] [--off=<a,b>]

A fork of tools/texture_tangerine_tide_clothes.py. Method: references/painted-textures.md §1 (image-model swatches read
in world space from three sides) and texturing.md (lines from the mesh). The user, 2026-12-15: "go ahead with the plan":
image-model swatches of red velvet, red satin, black patent leather, black velvet and white fur, and a sheet of four
fur tufts for the fur cards (reference/game/santa-enchantress/refpack/out, prompts beside them); seams, stitching, the
gold line in the bustier's front gap, the bustier's centre-back zip, the belt's holes and the gloves' gathers drawn by
code so they stay exact. Painted wear is a later pass. The stockings are see-through: the boots item wears
CHAR_BASE_AlphaTest_2S_Dither, the stockings' alpha STOCKING_ALPHA [mine, to test in game] and the rest of it solid.

Items that share a set name it in material.json "textures_from": the Bustier and the Skirt read the Clothes' maps; the
Choker and the Gloves and Choker read the Gloves'.

Dyes, the same channel for the same material on every item: Cloth_Primary the red velvet, Cloth_Secondary the white fur,
Cloth_Tertiary the red satin of the bows, Leather_Primary the black patent and the black velvet choker,
Leather_Secondary the stockings, Metal_Primary the gold. Default colours read by eye from the source; every size, tone
and amplitude is [mine], set by eye.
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
OFF = set(filter(None, OPT.get("off", "").split(",")))
ITEM = OPT.get("item", "clothes")
SET = {   # set: (project, [baked pieces], [card pieces], shader, items that read the set's maps, mask slots per item)
    "clothes": ("santa-enchantress-clothes",
                ["SE_Bustier", "SE_Frogs", "SE_BustierBows", "SE_BustierFur", "SE_Skirt", "SE_SkirtFur", "SE_SkirtPom",
                 "SE_SkirtBow", "SE_SkirtBell", "SE_BeltLoops", "SE_Belt", "SE_Buckle", "SE_Briefs"],
                ["SE_BustierFurCards", "SE_SkirtFurCards"], "CHAR_BASE_AlphaTest",
                {"santa-enchantress-clothes": ["Underwear_Bra", "Nipple Covers", "Underwear_Panties", "Underwear_Panties_Tail",
                                               "Private_Parts", "ModestyLeaf"],
                 "santa-enchantress-bustier": ["Underwear_Bra", "Nipple Covers"],
                 "santa-enchantress-skirt": ["Underwear_Panties", "Underwear_Panties_Tail", "Private_Parts", "ModestyLeaf"]}),
    "boots": ("santa-enchantress-boots",
              ["SE_BootUpper", "SE_BootSole", "SE_BootStrap", "SE_BootBuckle", "SE_BootZip", "SE_BootFur", "SE_Stocking",
               "SE_StockingBows", "SE_StockingBells"],
              ["SE_BootFurCards"], "CHAR_BASE_AlphaTest_2S_Dither",
              {"santa-enchantress-boots": ["feet", "shins", "knees"]}),   # the leg form drawn instead (skin_suffix)
    "gloves": ("santa-enchantress-gloves", ["SE_Gloves", "SE_GloveFur", "SE_Choker"], ["SE_GloveFurCards"],
               "CHAR_BASE_AlphaTest",
               {"santa-enchantress-gloves": [], "santa-enchantress-choker": [], "santa-enchantress-gloves-choker": []}),
}[ITEM]
PROJECT = ROOT / "projects" / SET[0]
PIECES, CARDS, SHADER, ITEMS = SET[1], SET[2], SET[3], SET[4]
OUT = Path(OPT["out"]).resolve() if "out" in OPT else None
TEX = OUT or PROJECT / "art/textures"
REPORT = (OUT or PROJECT / "review") / f"stage6-texture-{ITEM}.json"
CACHE = ROOT / f"reference/game/workbench/build-santa-enchantress-tex-{ITEM}"
SWATCH = ROOT / "reference/game/santa-enchantress/refpack/out"
UVREP = json.loads((PROJECT / f"review/stage5-uv-{ITEM}.json").read_text(encoding="utf-8"))
for d_ in (TEX, CACHE, REPORT.parent):
    d_.mkdir(parents=True, exist_ok=True)
SIZE = 4096
LUM = np.array([0.2126, 0.7152, 0.0722])
FLAT_PX, FADE_PX, RELIEF_PX = 96, 96, 10
AO_SIZE, AO_DISTANCE, AO_SAMPLES = 2048, 0.02, 64
T0 = time.time()

# the UV script's density groups (tools/uv_santa_enchantress.py PIECE, TAG_GROUP)
UV_PIECE = {"SE_SkirtBow": "trim", "SE_BustierBows": "trim", "SE_StockingBows": "trim", "SE_BeltLoops": "trim",
            "SE_Stocking": "trim", "SE_Frogs": "metal", "SE_Buckle": "metal", "SE_SkirtBell": "metal",
            "SE_StockingBells": "metal", "SE_BootBuckle": "metal", "SE_BootZip": "metal", "SE_BootSole": "metal",
            "SE_SkirtPom": "main", "SE_Briefs": "trim"}
UV_TAG = {("SE_Choker", t): "metal" for t in (132, 133, 134, 135)}

# ---- the look [mine unless marked]
COLOUR = {"Cloth_Primary": (150, 12, 22),          # red velvet [source, by eye]
          "Cloth_Secondary": (240, 234, 222),      # warm white fur
          "Cloth_Tertiary": (186, 18, 26),         # red satin bows
          "Leather_Primary": (22, 21, 23),         # black patent, black velvet
          "Leather_Secondary": (26, 22, 24),       # the stockings' black
          "Metal_Primary": (222, 176, 82)}         # gold
MAT = {   # swatch, tile mm, tone, roughness, relief mm per standard deviation, contrast, dye
    "velvet": ("velvet", 150.0, 0.50, 0.86, 0.020, 0.8, "Cloth_Primary"),
    "lining": ("velvet", 150.0, 0.32, 0.90, 0.010, 0.5, "Cloth_Primary"),
    "satin": ("satin", 80.0, 0.62, 0.38, 0.006, 0.6, "Cloth_Tertiary"),
    "fur": ("fur", 100.0, 0.86, 0.96, 0.060, 1.0, "Cloth_Secondary"),
    "patent": ("patent", 200.0, 0.40, 0.16, 0.004, 0.6, "Leather_Primary"),
    "belt": ("patent", 200.0, 0.40, 0.34, 0.010, 0.8, "Leather_Primary"),
    "sole": ("patent", 200.0, 0.30, 0.62, 0.010, 0.4, "Leather_Primary"),
    "bvelvet": ("black-velvet", 60.0, 0.45, 0.88, 0.012, 0.8, "Leather_Primary"),
    "stocking": ("black-velvet", 40.0, 0.42, 0.55, 0.002, 0.3, "Leather_Secondary"),
}
# (piece, tag) -> look; a piece's None is every tag of it not named
LOOK = {
    ("SE_Bustier", None): "velvet", ("SE_Bustier", 66): "lining", ("SE_Bustier", 64): "velvet",
    ("SE_Frogs", None): "gold_cord", ("SE_BustierBows", None): "satin", ("SE_BustierBows", 56): "gold",
    ("SE_BustierFur", None): "fur",
    ("SE_Skirt", None): "velvet", ("SE_Skirt", 82): "lining", ("SE_SkirtFur", None): "fur",
    ("SE_SkirtPom", None): "fur", ("SE_SkirtPom", 95): "shell", ("SE_SkirtPom", 96): "shell",
    ("SE_SkirtBow", None): "satin", ("SE_SkirtBell", None): "gold", ("SE_BeltLoops", None): "velvet",
    ("SE_Belt", None): "belt", ("SE_Buckle", None): "gold", ("SE_Briefs", None): "velvet",
    ("SE_BootUpper", None): "patent", ("SE_BootSole", None): "patent", ("SE_BootSole", 94): "sole",
    ("SE_BootSole", 95): "sole", ("SE_BootSole", 97): "sole", ("SE_BootStrap", None): "patent",
    ("SE_BootBuckle", None): "gold", ("SE_BootZip", None): "gold", ("SE_BootFur", None): "fur",
    ("SE_Stocking", None): "stocking", ("SE_StockingBows", None): "satin", ("SE_StockingBells", None): "gold",
    ("SE_Gloves", None): "velvet", ("SE_GloveFur", None): "fur",
    ("SE_Choker", None): "gold", ("SE_Choker", 130): "bvelvet", ("SE_Choker", 131): "bvelvet",
}
STOCKING_ALPHA = float(OPT.get("stocking-alpha", 0.55))   # the sheer leg; the band (107) solid
GOLD = dict(tone=0.80, rough=(0.26, 0.40))
CAST = 0.10


def log(*a):
    print("OUT", *a, flush=True)


def swatch(name):
    """Mosh Pit's swatch(): linear RGB over its mean luminance, relief in standard deviations; flattened and tiling."""
    f = CACHE / f"swatch-{name}.npz"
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


def triplanar(img, mm, N, tile_mm, full_px=1024):
    s = full_px / tile_mm
    out = np.zeros((len(mm), img.shape[2]), np.float32)
    for a in range(0, len(mm), 1500000):
        p, nn = mm[a:a + 1500000] * s, np.abs(N[a:a + 1500000]).astype(np.float64) ** 8
        nn /= nn.sum(1, keepdims=True)
        acc = 0
        for ax, (i, j) in enumerate(((1, 2), (0, 2), (0, 1))):
            acc = acc + nn[:, ax, None] * tl.bilinear(img, p[:, i], p[:, j])
        out[a:a + 1500000] = acc
    return out


def boundary_points(o, pairs, step=0.0008):
    """Points (world, m) along the edges between faces of the region pairs (a, b) of mesh o, every `step` m."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(o.data)
    lay = bm.faces.layers.int.get("SE_Region")
    want = {frozenset(p) for p in pairs}
    pts = []
    M = o.matrix_world
    for e in bm.edges:
        if len(e.link_faces) != 2:
            continue
        a, b = (f[lay] for f in e.link_faces)
        if a != b and frozenset((a, b)) in want:
            p0, p1 = M @ e.verts[0].co, M @ e.verts[1].co
            k = max(1, int((p1 - p0).length / step))
            pts += [tuple(p0.lerp(p1, (i + 0.5) / k)) for i in range(k)]
    bm.free()
    return np.array(pts, np.float32).reshape(-1, 3)


# ---------------------------------------------------------------------------------------------------- the bake
def bake():
    objs = [bpy.data.objects[n_] for n_ in PIECES]
    ms = [tl.mesh_arrays(o, {"region": "SE_Region"}) for o in objs]
    tex = tl.bake_texels(ms, SIZE)
    idx, piece, face = tex["idx"], tex["piece"], tex["face"]
    region = np.zeros(len(idx), np.int16)
    for p, m in enumerate(ms):
        s = piece == p
        region[s] = m["region"][face[s]]
    log(f"{len(idx)} texels ({100 * len(idx) / SIZE ** 2:.1f}%), {time.time() - T0:.0f} s")
    lines = {}
    if ITEM == "clothes":
        b = bpy.data.objects["SE_Bustier"]
        lines["bustier_seams"] = boundary_points(b, [(60, 61), (61, 62), (62, 63), (60, 62), (60, 63), (61, 63)])
        lines["bustier_piping"] = boundary_points(b, [(65, t) for t in (60, 61, 62, 63, 64)])
        lines["skirt_band"] = boundary_points(bpy.data.objects["SE_Skirt"], [(84, 80), (84, 81)])
        lines["skirt_top"] = boundary_points(bpy.data.objects["SE_Skirt"], [(84, 82), (84, 83)])
    if ITEM == "boots":
        lines["boot_collar"] = boundary_points(bpy.data.objects["SE_BootUpper"], [(90, 91)])
        lines["boot_welt"] = boundary_points(bpy.data.objects["SE_BootSole"], [(103, 105), (103, 96), (103, 94)])
    body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
    sole = min((body.matrix_world @ v.co).z for v in body.data.vertices)
    arm = bpy.data.objects["Armature"]
    bones = {k: np.array(arm.matrix_world @ arm.data.bones[k].head_local, np.float32)
             for k in ("Elbow_L", "Wrist_L", "Elbow_R", "Wrist_R") if k in arm.data.bones}
    ao = tl.bake_ao(ms, AO_SIZE, AO_DISTANCE, AO_SAMPLES, f"SE_TexBake_{ITEM}")
    np.savez(CACHE / f"bake-{SIZE}.npz", idx=idx.astype(np.int32), piece=piece.astype(np.uint8), P=tex["P"].astype(np.float32),
             N=tex["N"].astype(np.float32), region=region, ao=ao.astype(np.float16), sole=np.float32(sole),
             **{f"line_{k}": v for k, v in lines.items()}, **{f"bone_{k}": v for k, v in bones.items()})
    log(f"baked {time.time() - T0:.0f} s, sole z {sole:.4f}")


def load_bake():
    c = CACHE / f"bake-{SIZE}.npz"
    if "rebake" in OPT or not c.is_file() or c.stat().st_mtime < Path(bpy.data.filepath).stat().st_mtime:
        bake()
    z = np.load(c)
    return {k: z[k] for k in z.files}


def dist_to(points, P, reach):
    """Distance (mm) from each of P (m) to the nearest of points (m), capped at reach (mm)."""
    out = np.full(len(P), reach, np.float32)
    if not len(points):
        return out
    from mathutils.kdtree import KDTree
    kd = KDTree(len(points))
    for i, q in enumerate(points):
        kd.insert(q.tolist(), i)
    kd.balance()
    lo, hi = points.min(0) - reach / 1000, points.max(0) + reach / 1000
    sel = np.flatnonzero(np.all((P >= lo) & (P <= hi), axis=1))
    for i in sel:
        out[i] = min(kd.find(P[i].tolist())[2] * 1000, reach)
    return out


# ---------------------------------------------------------------------------------------------------- the fur cards
def fur_sprites():
    """The fur cards' block (the UV report's sprite_block): each of its four cells one tuft of the image model's sheet
    (fur-tufts.png, four tufts side by side, roots at the bottom), its u across the card, v from root (0) to tip (1), as
    tools/uv_santa_enchantress.py lays the cards' corners. Tone from the tuft's luminance, alpha its own, cut at 0.5."""
    info = UVREP.get("sprite_block")
    if not info or not CARDS:
        return None
    x0, y0 = info["px"]
    B, nvar = info["side_px"], info["variants"]
    cw, mg = B / nvar, 2.0
    img = tl.load_png(SWATCH / "fur-tufts.png")
    H_, W_ = img.shape[:2]
    lum_img = tl.lin(img[..., :3]) @ LUM
    solid = img[..., 3] > 0.5
    ref = float(np.percentile(lum_img[solid], 70))
    ys, xs = np.mgrid[0:B, 0:B]
    ys, xs = ys.ravel(), xs.ravel()
    idx = (y0 + ys) * SIZE + x0 + xs
    k = np.minimum((xs // cw).astype(int), nvar - 1)
    u = np.clip((xs + 0.5 - k * cw - mg) / (cw - 2 * mg), 0, 1)
    v = np.clip((ys + 0.5 - mg) / (B - 2 * mg), 0, 1)
    # tl.load_png rows run from V = 0 (the image's bottom), as the atlas's: v = 0 the root, at the sheet's bottom
    px = (k + u) / nvar * (W_ - 1)
    py = v * (H_ - 1)
    s = tl.bilinear(np.concatenate([lum_img[..., None], img[..., 3:4]], 2).astype(np.float32), px, py, wrap=False)
    alpha = (s[:, 1] > 0.5).astype(np.float32)
    tone = np.clip(s[:, 0] / ref, 0.25, 1.15).astype(np.float32) * MAT["fur"][2]
    nx_ = (u - 0.5) * 0.7 * alpha
    nrm = np.stack([nx_, np.zeros_like(nx_), np.sqrt(np.clip(1 - nx_ ** 2, 0, 1))], 1).astype(np.float32)
    return dict(idx=idx.astype(np.int64), tone=tone, nrm=nrm, alpha=alpha,
                info=dict(block=[x0, y0], size=B, covered=round(float(alpha.mean()), 3)))


# ---------------------------------------------------------------------------------------------------- the look
def compose(d):
    idx = d["idx"].astype(np.int64)
    n = len(idx)
    P = d["P"].astype(np.float64)
    N = d["N"].astype(np.float32)
    Pm = (P * 1000).astype(np.float32)
    piece, region = d["piece"], d["region"]
    name = np.array(PIECES)[piece]
    ao = tl.sample_ao(d["ao"].astype(np.float32), idx, SIZE)
    if "ao" in OFF:
        ao = np.ones(n, np.float32)
    ao[name == "SE_SkirtPom"] = np.maximum(ao[name == "SE_SkirtPom"], 0.85)   # the shells shade the core grey (review tex1)
    H = np.zeros(n, np.float32)
    tone = np.ones(n, np.float32)
    rough = np.full(n, 0.9, np.float32)
    metal = np.zeros(n, np.float32)
    alpha = np.ones(n, np.float32)
    cast = np.ones((n, 3), np.float32)
    thread, hole = np.zeros(n, np.float32), np.zeros(n, np.float32)
    dye = np.full(n, "Cloth_Primary", object)
    look = np.empty(n, object)
    tpm = np.zeros(n, np.float32)
    rep = {"off": sorted(OFF), "item": ITEM}
    keys = np.unique(np.stack([piece, region]), axis=1)
    for p, r in keys.T:
        sel = (piece == p) & (region == r)
        nm = PIECES[p]
        look[sel] = LOOK.get((nm, int(r)), LOOK.get((nm, None), "velvet"))
        g = UV_TAG.get((nm, int(r)), UV_PIECE.get(nm, "main"))
        tpm[sel] = UVREP["groups"][g]["texels_per_m"] / 1000 * SIZE / 4096
    rep["looks"] = {k: int((look == k).sum()) for k in np.unique(look.astype(str))}

    def material(sel, key):
        sw, tile, t, r, relief, contrast, dy = MAT[key]
        img, mean = swatch(sw)
        s = triplanar(img, Pm[sel], N[sel], tile)
        lum = s[:, :3] @ LUM.astype(np.float32)
        tone[sel] = t * (1 + contrast * (lum - 1))
        c_ = s[:, :3] / np.maximum(lum[:, None], 1e-4)
        cast[sel] = np.clip(c_ / (c_.mean(0) + 1e-6), 1 - CAST, 1 + CAST)
        rough[sel] = r
        dye[sel] = dy
        if "relief" not in OFF:
            H[sel] += relief * s[:, 3]

    def gold(sel, seed=71):
        tone[sel] = GOLD["tone"] * (1 + 0.05 * tl.fbm(Pm[sel], 6.0, 2, seed))
        rough[sel] = GOLD["rough"][0] + (GOLD["rough"][1] - GOLD["rough"][0]) * tl.smoothstep(-0.3, 0.6, tl.fbm(Pm[sel], 4.0, 2, seed + 1))
        metal[sel] = 1.0
        dye[sel] = "Metal_Primary"
        cast[sel] = 1.0

    def stitch_row(sel, dmm, smm, offset, pitch=2.6, width=0.45):
        t_, h_ = tl.stitch(dmm, smm, offset, pitch, width)
        thread[sel], hole[sel] = np.maximum(thread[sel], t_), np.maximum(hole[sel], h_)

    def groove(sel, dmm, depth=0.16, width=0.7, shade=0.12):
        g_ = np.exp(-(dmm / width) ** 2)
        H[sel] -= (depth * g_).astype(np.float32)
        tone[sel] *= 1 - shade * g_

    arc = np.arctan2(Pm[:, 0], Pm[:, 1]) * 160.0          # mm round the body at a 160 mm radius
    for key in MAT:
        s_ = np.flatnonzero(look == key)
        if len(s_):
            material(s_, key)
    gs = np.flatnonzero(np.isin(look, ("gold", "gold_cord")))
    gold(gs)
    # the frogs are gold cord: a twist along the cord, a little less shine than the cast metal
    gc = np.flatnonzero(look == "gold_cord")
    if len(gc):
        tw = np.sin((Pm[gc] @ np.array([0.7, 0.4, 0.6], np.float32)) * 2 * np.pi / 1.6)
        H[gc] += 0.05 * tw
        tone[gc] *= 0.92 + 0.08 * tw
        rough[gc] = 0.45
    # fur: streaks along the pile (it hangs) and soft clumps, as Hello Owlie's
    fu = np.flatnonzero(np.isin(look, ("fur", "shell")))
    if len(fu):
        streak = tl.fbm(Pm[fu] * np.array([1.0, 1.0, 0.1], np.float32), 1.0, 3, seed=21).astype(np.float32)
        clump = tl.fbm(Pm[fu] / 9.0, 1.0, 2, seed=22).astype(np.float32)
        tone[fu] *= 1 + 0.05 * streak + 0.03 * clump
        sh = look[fu] == "shell"
        if sh.any():
            thr = np.where(region[fu][sh] == 95, -0.25, 0.08).astype(np.float32)
            fib = tl.fbm(Pm[fu][sh] * np.array([1 / 0.9, 1 / 0.9, 1 / 12.0], np.float32), 1.0, 2, seed=23) + 0.35 * clump[sh]
            alpha[fu[sh]] = (fib > thr).astype(np.float32)
            material(fu[sh], "fur")
            tone[fu[sh]] *= 1.02

    # ================================================================= clothes: seams, piping, the gold line, the zip, holes
    if ITEM == "clothes":
        bu = np.flatnonzero((name == "SE_Bustier") & (region != 66))
        if "seams" not in OFF and len(d["line_bustier_seams"]):
            ds = dist_to(d["line_bustier_seams"], P[bu], 12.0)
            groove(bu, ds)
            k_ = np.flatnonzero(ds < 6.0)
            for off_ in (-3.0, 3.0):        # topstitch either side of each boned seam (the source's panel lines)
                stitch_row(bu[k_], np.abs(ds[k_]) - abs(off_), Pm[bu[k_], 2] * 1.0, 0.0, 2.4, 0.4)
            dp = dist_to(d["line_bustier_piping"], P[bu], 8.0)
            groove(bu, dp, 0.12, 0.6, 0.10)
            rep["bustier_seam_pts"] = len(d["line_bustier_seams"])
        pp = np.flatnonzero((name == "SE_Bustier") & (region == 65))
        tone[pp] *= 0.85                                  # the piping a touch darker, as the source's hem edge
        # the gold line in the front gap: a chain-like line of small links down x = 0 on the modesty panel (busk 64)
        bk = np.flatnonzero((name == "SE_Bustier") & (region == 64))
        if len(bk) and "gold-line" not in OFF:
            x_ = Pm[bk, 0]
            link = 0.5 + 0.5 * np.cos(2 * np.pi * Pm[bk, 2] / 4.0)
            on = (np.abs(x_) < 1.4 + 0.5 * link) & (N[bk, 1] > 0.3)
            gold(bk[on], 81)
            H[bk[on]] += 0.10 * link[on]
            rep["gold_line_texels"] = int(on.sum())
        # the plain back's centre-back zip [objects.md: plain back, centre-back zip painted]: the tape's two lapped edges,
        # gold teeth between, a pull at the top
        bb = np.flatnonzero((name == "SE_Bustier") & (region != 66) & (P[:, 1] < -0.02))
        if len(bb) and "zip" not in OFF:
            x_ = Pm[bb, 0]
            ztop = float(Pm[bb, 2].max())
            down = ztop - Pm[bb, 2]
            teeth = (np.abs(x_) < 2.2) & (down > 4.0)
            row = (np.floor(Pm[bb, 2] / 1.6) % 2 == 0)
            tz = teeth & ((x_ < 0) == row)
            gold(bb[teeth], 82)
            tone[bb[teeth & ~tz]] *= 0.6
            H[bb[teeth]] += np.where(tz[teeth], 0.10, 0.02).astype(np.float32)
            lap = np.exp(-((np.abs(x_) - 2.6) / 0.6) ** 2)
            H[bb] -= (0.15 * lap).astype(np.float32)
            tone[bb] *= 1 - 0.15 * lap
            stitch_row(bb, np.abs(np.abs(x_) - 7.0), Pm[bb, 2], 0.0, 2.4, 0.4)
            pull = (np.abs(x_) < 2.0) & (down > 4.0) & (down < 16.0)
            gold(bb[pull], 83)
            H[bb[pull]] += 0.15
            rep["zip_texels"] = int(teeth.sum())
        sk = np.flatnonzero((name == "SE_Skirt") & np.isin(region, (80, 81, 84)))
        if len(sk) and "seams" not in OFF and len(d["line_skirt_band"]):
            db = dist_to(d["line_skirt_band"], P[sk], 12.0)
            groove(sk, db, 0.18, 0.8, 0.14)
            dt = dist_to(d["line_skirt_top"], P[sk], 12.0)
            on_b = region[sk] == 84
            k_ = np.flatnonzero(on_b)
            stitch_row(sk[k_], dt[k_], arc[sk[k_]], 3.0, 2.8, 0.45)
            stitch_row(sk[k_], db[k_], arc[sk[k_]], 3.0, 2.8, 0.45)
        # the skirt's concealed centre-back zip (pattern: 180 mm from the band's old top, so its stop at z 93 cm above the
        # sole), seen as a closed seam from the band's top to its stop, a stitched lap beside it and a small gold pull
        # at the band's top; drawn since 1.0.0.3 (the fresh-eyes reviewer: no opening could be seen below the belt; the
        # user: "draw the zip")
        zk = np.flatnonzero((name == "SE_Skirt") & np.isin(region, (80, 81, 84)) & (P[:, 1] < -0.02))
        if len(zk) and "zip" not in OFF:
            x_ = Pm[zk, 0]
            zstop = (0.930 - 0.00676) * 1000.0               # the workbench sole at z -6.76 mm
            on = Pm[zk, 2] > zstop
            seam = np.exp(-(x_ / 0.5) ** 2) * on
            H[zk] -= (0.25 * seam).astype(np.float32)
            tone[zk] *= 1 - 0.30 * seam
            lap = np.exp(-((x_ - 1.2) / 0.7) ** 2) * on        # the lap's fold on her left of the seam
            H[zk] += (0.08 * lap).astype(np.float32)
            stitch_row(zk[on], np.abs(np.abs(x_[on]) - 8.0), Pm[zk[on], 2], 0.0, 2.6, 0.4)
            bottom = (np.abs(x_) < 9.0) & (np.abs(Pm[zk, 2] - zstop) < 0.5)    # the bar tack across the stop
            H[zk[bottom]] -= 0.1
            ztop_ = float(Pm[zk, 2].max())
            pull = (np.abs(x_ + 0.3) < 1.6) & (ztop_ - Pm[zk, 2] > 3.0) & (ztop_ - Pm[zk, 2] < 14.0)
            gold(zk[pull], 84)
            H[zk[pull]] += 0.15
            rep["skirt_zip"] = dict(stop_z_mm=round(zstop, 1), texels=int((seam > 0.5).sum()), pull=int(pull.sum()))
        # the belt's holes: five on the tip, 25 mm apart, on the band's middle line [objects.md "holes"]
        tp = np.flatnonzero((name == "SE_Belt") & (region == 75))
        if len(tp) and "holes" not in OFF:
            zm = float(np.median(Pm[tp, 2]))
            a_ = arc[tp]
            a0 = float(np.percentile(a_, 50))
            hl = np.zeros(len(tp), np.float32)
            for j in range(-2, 3):
                r_ = np.hypot(a_ - (a0 + 25.0 * j), Pm[tp, 2] - zm)
                hl = np.maximum(hl, 1 - tl.smoothstep(1.6, 2.2, r_))
            H[tp] -= 0.35 * hl
            tone[tp] *= 1 - 0.85 * hl
            rep["belt_holes"] = dict(z_mm=round(zm, 1), texels=int((hl > 0.5).sum()))
        bt = np.flatnonzero(name == "SE_Belt")
        if len(bt) and "stitch" not in OFF:
            zm_ = float(np.median(Pm[bt, 2]))
            dz = np.abs(Pm[bt, 2] - zm_)
            stitch_row(bt, np.abs(dz - 16.0), arc[bt], 0.0, 3.0, 0.5)
        # the satin bows: a soft sheen streak along each loop's length
        for nm in ("SE_BustierBows", "SE_SkirtBow"):
            sb = np.flatnonzero((name == nm) & (look == "satin"))
            if len(sb):
                tone[sb] *= 1 + 0.10 * tl.fbm(Pm[sb] / 3.0, 1.0, 2, seed=31)

    # ================================================================= boots: the stockings' sheer, the collar, the welt
    if ITEM == "boots":
        st = np.flatnonzero((name == "SE_Stocking") & (region == 106))
        alpha[st] = STOCKING_ALPHA
        band = np.flatnonzero((name == "SE_Stocking") & (region == 107))
        tone[band] *= 0.85
        # the knit's fine courses, faint
        H[st] += 0.004 * np.sin(2 * np.pi * Pm[st, 2] / 0.6)
        up = np.flatnonzero(name == "SE_BootUpper")
        if "seams" not in OFF and len(d["line_boot_collar"]):
            dc = dist_to(d["line_boot_collar"], P[up], 10.0)
            groove(up, dc, 0.14, 0.6, 0.10)
            stitch_row(up, dc, Pm[up, 2] * 0 + arc[up], 4.0, 2.6, 0.45)
        # the back seam of each shaft, from the heel to the collar (the source's boot has one; it reads as made)
        bs_ = up[(P[up, 1] < 0) & (np.abs(np.abs(P[up, 0]) - np.median(np.abs(P[up, 0]))) < 0.05)]
        if len(bs_):
            for side in (1, -1):
                s_ = bs_[np.sign(P[bs_, 0]) == side]
                if not len(s_):
                    continue
                cx = float(np.median(P[s_, 0]))
                dxm = np.abs(P[s_, 0] - cx) * 1000
                back = (N[s_, 1] < -0.6) & (dxm < 6.0)
                groove(s_[back], dxm[back], 0.14, 0.6, 0.10)
        sl = np.flatnonzero(name == "SE_BootSole")
        if len(sl) and len(d["line_boot_welt"]):
            dw = dist_to(d["line_boot_welt"], P[sl], 6.0)
            stitch_row(sl, dw, arc[sl], 2.5, 2.4, 0.4)

    # ================================================================= gloves: gathers on the forearm (normal map)
    if ITEM == "gloves":
        gl = np.flatnonzero((name == "SE_Gloves") & (region == 120))
        if len(gl) and "gathers" not in OFF and "bone_Elbow_L" in d:
            gat = np.zeros(len(gl), np.float32)
            for s in ("L", "R"):
                e, w = d[f"bone_Elbow_{s}"], d[f"bone_Wrist_{s}"]
                ax = (w - e) / np.linalg.norm(w - e)
                t_ = ((P[gl] - e) @ ax) / np.linalg.norm(w - e)
                rad = np.linalg.norm((P[gl] - e) - np.outer(t_ * np.linalg.norm(w - e), ax), axis=1)
                mine = (rad < 0.06) & (t_ > -0.15) & (t_ < 1.0)
                along = t_ * np.linalg.norm(w - e) * 1000                       # mm from the elbow
                wob = 4.0 * tl.fbm(Pm[gl] / 25.0, 1.0, 2, seed=41 if s == "L" else 42)
                ring = np.sin(2 * np.pi * (along + wob) / 16.0)
                env = tl.smoothstep(-0.05, 0.15, t_) * (1 - tl.smoothstep(0.80, 0.95, t_))
                gat = np.where(mine, ring * env, gat)
            H[gl] += 0.30 * gat
            tone[gl] *= 1 + 0.06 * gat
            rep["gathers_texels"] = int((np.abs(gat) > 0.1).sum())
        ch = np.flatnonzero((name == "SE_Choker") & np.isin(region, (130, 131)))
        if len(ch):
            zm_ = float(np.median(Pm[ch, 2]))
            stitch_row(ch, np.abs(np.abs(Pm[ch, 2] - zm_) - 7.5), arc[ch], 0.0, 2.0, 0.35)

    # ================================================================= threads, AO, maps
    H += 0.05 * thread - 0.04 * hole
    tone *= 1 - 0.06 * thread - 0.14 * hole
    rough = np.where(thread > 0.3, 0.70, rough)
    tone = np.clip(tone * (0.45 + 0.55 * ao), 0.02, 1).astype(np.float32)
    rough = np.clip(rough, 0.08, 1).astype(np.float32)
    tl.check_finite(height=H, tone=tone, roughness=rough)
    nrm = tl.height_to_normal(SIZE, idx, H, P, 1 / (tpm * 1000))
    tilt = tl.tilt_degrees(nrm)
    rep["nm_tilt_deg"] = {PIECES[p]: round(float(tilt[piece == p].mean()), 2) for p in range(len(PIECES)) if (piece == p).any()}
    colours = {}
    for ch_, rgb in COLOUR.items():
        sel_ = (dye == ch_) & (ao > 0.7) & (alpha > 0.4)
        if not sel_.any():
            continue
        mean = float(tone[sel_].mean())
        colours[ch_] = [round(float(v), 4) for v in np.clip(tl.lin(np.array(rgb) / 255) / (mean * tl.cone_weight(tl.CONES[ch_])), 0, 1)]
    rep["colours_linear"] = colours
    sp = fur_sprites()
    if sp is not None:
        if np.isin(sp["idx"], idx).any():
            raise RuntimeError("the fur sprites' block overlaps an island; rerun tools/uv_santa_enchantress.py")
        m_ = len(sp["idx"])
        idx = np.concatenate([idx, sp["idx"]])
        tone = np.concatenate([tone, sp["tone"]])
        nrm = np.concatenate([nrm, sp["nrm"]])
        rough = np.concatenate([rough, np.full(m_, 0.95, np.float32)])
        metal = np.concatenate([metal, np.zeros(m_, np.float32)])
        dye = np.concatenate([dye, np.full(m_, "Cloth_Secondary", object)])
        alpha = np.concatenate([alpha, sp["alpha"]])
        cast = np.concatenate([cast, np.ones((m_, 3), np.float32)])
        rep["fur_sprites"] = sp["info"]
    atlas = tl.Atlas(SIZE, idx, 24)
    block = 160
    clear = atlas.clear_block(block) or tl.free_block(SIZE, idx, block, 24)
    maps = tl.encode_maps(atlas, tone, nrm, rough, metal, dye, clear, "Cloth_Primary", block, alpha=alpha, cast=cast)
    preview = tl.preview_maps(atlas, tone, nrm, dye, colours, alpha=alpha, cast=cast, as_built=True)
    return maps, preview, colours, rep


def main():
    d = load_bake()
    maps, preview, colours, rep = compose(d)
    for kind, arr in preview.items():
        tl.write_png((OUT or CACHE) / f"preview_{kind}.png", arr)
    for kind, arr in maps.items():
        tl.write_png(TEX / f"{kind}.png", arr)
    for slug, masks in ITEMS.items():
        m = {"shader": SHADER, "normal_encoding": "bg3-ag", "mask_slots": masks, "colors": colours}
        if ITEM == "boots":
            m["skin_suffix"] = "_Skin"      # the leg form under the sheer stockings, on her own skin
        if slug != SET[0]:
            m["textures_from"] = SET[0]
        path = (OUT / f"material-{slug}.json") if OUT else ROOT / "projects" / slug / "art/material.json"
        path.write_text(json.dumps(m, indent=2) + "\n", encoding="utf-8")
    REPORT.write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8")
    log("report", json.dumps(rep))
    log(f"done {time.time() - T0:.0f} s")


main()
