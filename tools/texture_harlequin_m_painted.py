"""Harlequin Outfit, Body Type 2 (HUM_M), stage 6: the painted maps (BM/NM/PM/MSK) of the suit and the riding boots, on
the stage-5 layout (tools/uv_harlequin_m.py). Since build 1.0.0.33 (2026-12-10) they are the Body Type 2 versions of the
Harlequin Costume (projects/harlequin-motley) and the Harlequin Boots (projects/harlequin-boots): the maps go to
art/textures/HUM_M_<map>.png beside Body Type 1's <map>.png, and the colours to material.json's "bodies" "HUM_M" block,
leaving Body Type 1's own (bg3outfits/material.py; the builder refuses a channel the two bodies give different defaults). tools/texture_harlequin_m.py stays as the flat
placeholder it was for the first look in game; this script replaces its output.

  blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/texture_harlequin_m_painted.py -- --item=suit|boots [--rebake] [--paint=0] [--out=<dir>] [--report=<dir>]

1.0.0.48: the suit's top is Lady Whitburn's frock coat (HQM_WBCoat, HQM_WBShell, HQM_WBCollar, HQM_WBJabot; painted by
part, see "the Whitburn frock coat" below); 1.0.0.47's shirt, waistcoat and cravat blocks run only while those objects
are in the item's collections, and their painted wrinkles with them. Cloth proxies (*_Proxy) are left out.

The house style is the Body Type 1 items' (tools/texture_harlequin.py, texture_harlequin_boots.py,
texture_harlequin_glove.py): the same swatches, tones, painted-line depth and aged hardware, and their dye channels, so a
dye behaves alike on both bodies once the items merge (one item, one visual per body):

  Cloth_Primary    the purple diamonds                      (the Motley's purple satin)
  Cloth_Secondary  shirt, black diamonds, waistband, trouser facing (the Motley's black)
  Custom_1         the cravat: stock and jabot              (new, 1.0.0.28; default the shirt's black)
  Custom_2         the waistcoat's back and lining          (new, 1.0.0.35; default the same black)
  Leather_Primary  the gold waistcoat fronts                (the Motley's gold leather)
  Accent_Color     the trousers' gold lines                 (the Motley's gold stripes)
  Metal_Primary    buttons, buckles, the stock's hooks      (the gold metal)
  Leather_Secondary the belt; the boots' black leather      (new on this body; no Body Type 1 piece uses it)
  Leather_Tertiary the boots' soles                         (new on this body)

The shared channels keep the Body Type 1 items' default colours exactly (projects/harlequin-motley/art/material.json and
harlequin-boots); the two new ones are fixed here [mine]. Satin is at Body Type 1's roughness 0.52 since 1.0.0.28 (the
user asked for more shine; 1.0.0.27 used painted-textures.md section 6's 0.85), with no weave.

Painted wrinkles (painted-textures.md section 6): the image model's paint-overs of tools/render_harlequin_m_paint.py's
renders, read back onto the shirt (suit_front/back), the waistcoat (vest_front/back) and the trousers (legs_*), each
texel taking the views that see it (the position pass: a texel counts where it is the surface the pixel shows) and face
it (cos^2). Everything else (lines, seams, darts, buttonholes, welts, hooks, the boots' zip, seams, stitching and
creases) is drawn here from the mesh and the rig. Every number is [mine] unless it says otherwise.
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
ITEM = OPT.get("item", "suit")
SLUG = dict(suit="harlequin-motley", boots="harlequin-boots")[ITEM]      # the merged items (1.0.0.33)
PROJECT = ROOT / "projects" / SLUG
SIZE = dict(suit=4096, boots=2048)[ITEM]
COLLS = dict(suit=("HQM_Top", "HQM_Neck", "HQM_Suit"), boots=("HQM_Boots",))[ITEM]
CACHE = Path(OPT["cache"]).resolve() if "cache" in OPT else ROOT / f"reference/game/workbench/build-harlequin-m-tex-{ITEM}"
SWATCH = ROOT / "reference/game/harlequin/refpack/out"
WRINKLES = ROOT / "projects/harlequin/reference/bt2/wrinkles"
# 1.0.0.49: the image model's swatches and paint-overs of the Whitburn coat, the trousers and the boots
# (tools/render_harlequin_m_wear.py; the user, 2026-12-11: "it's too clean ... can't we use our image API to create the
# necessary texturing and patterns?"). --wear=0 leaves them out (1.0.0.48's look).
WEAR = ROOT / "projects/harlequin/reference/bt2/wear-1049"
USE_WEAR = OPT.get("wear") != "0"
# 1.0.0.51: the paintings of 1.0.0.47's suit (tools/render_harlequin_m_suit_wear.py) and the trousers' lit paintings
# (relief), shared by both versions: the trousers are the same mesh in both workbenches, so they were painted over
# 1.0.0.49's legs renders. --set=suit1051 runs on the suit's workbench copy (harlequin-m-suit-test.blend) for the test
# item; --legs-relief=0 leaves the trousers' new relief out (then 1.0.0.30's painted wrinkles stay on them, as before).
WEAR51 = ROOT / "projects/harlequin/reference/bt2/wear-1051"
SET = OPT.get("set", "")
assert SET in ("", "suit1051"), SET
LEGS_RELIEF = USE_WEAR and ITEM == "suit" and OPT.get("legs-relief") != "0"
# Body Type 2's own swatches (painted-textures.md section 1): name: (tile mm, tone amplitude, relief mm a std, roughness
# a std). The amplitudes set each swatch's tone spread to about 5% [mine; measured spreads 9-40%, the lame's widest, so
# it is cut hardest: a crinkled gold read as foil in 1.0.0.28]
BT2_SW = dict(coat=(200.0, 0.40, 0.012, 0.05), trouser=(200.0, 0.50, 0.010, 0.04), lame=(150.0, 0.12, 0.003, 0.03),
              cotton=(150.0, 0.25, 0.008, 0.04), leather=(150.0, 0.30, 0.010, 0.05), metal=(100.0, 0.50, 0.004, 0.06))
OUT = Path(OPT["out"]).resolve() if "out" in OPT else None
TEX, MATJSON = (OUT, OUT / "material.json") if OUT else (PROJECT / "art/textures", PROJECT / "art/material.json")
REPORT = (Path(OPT["report"]).resolve() if "report" in OPT else OUT or ROOT / "projects/harlequin/review/bt2/tex-r1") / f"texture-{ITEM}.json"
for d in (TEX, CACHE, REPORT.parent):
    d.mkdir(parents=True, exist_ok=True)
T0 = time.time()
LUM = np.array([0.2126, 0.7152, 0.0722])
AO_SIZE, AO_DISTANCE, AO_SAMPLES, AO_FLOOR = 2048, 0.02, 64, 0.45          # Body Type 1's
CAST = 0.12
TILE_MM = dict(satin=150.0, gold=150.0)
FLAT_PX, FADE_PX, RELIEF_PX = 96, 96, 10
# 1.0.0.28: the user, 2026-12-09, after 1.0.0.27 in game: "raise the satin shine". Body Type 1's satin, so the two bodies
# match once the items merge (tools/texture_harlequin.py "black": 0.52). 1.0.0.27 was 0.85 [painted-textures.md section 6].
SATIN_ROUGH = 0.52
# 1.0.0.30: the shirt and stock between the two: at 0.52 the user found the shirt "like plastic ... the texture needs to
# be rougher" (2026-12-10); 0.85 had read matte. A silk shirt's soft sheen [0.70 mine]. The trousers stay at 0.52.
SHIRT_ROUGH = 0.70
MATS = {
    # Body Type 1's materials (tools/texture_harlequin.py), the satin at 0.85
    "purple":    dict(sw="satin", dye="Cloth_Primary", tone=0.42, rough=SATIN_ROUGH, relief=0.012),
    "black":     dict(sw="satin", dye="Cloth_Secondary", tone=0.42, rough=SATIN_ROUGH, relief=0.012),
    # the cravat (stock and jabot) on its own channel, so players can dye it apart from the shirt (the user, 2026-12-09).
    # Custom_1: no Body Type 1 piece uses it (Cloth_Tertiary is the Motley's white dots, a clashing default once the items
    # merge), and all 108 vanilla dyes set it (reference/game/dyes/DYE_Colors.lsx). Default: the shirt's black.
    "shirt":     dict(sw="satin", dye="Cloth_Secondary", tone=0.42, rough=SHIRT_ROUGH, relief=0.012),
    "cravat":    dict(sw="satin", dye="Custom_1", tone=0.42, rough=SHIRT_ROUGH, relief=0.012),
    # the jabot: the same channel, but matte (a cotton or silk-crepe frill) against the satin shirt and stock (the user,
    # 2026-12-10: "can we have the jabot not be shiny at all to create some contrast") [0.90 mine]
    "jabot":     dict(sw="satin", dye="Custom_1", tone=0.42, rough=0.90, relief=0.012),
    # the waistcoat's back and lining on their own channel, so players can dye them apart from the shirt (the user,
    # 2026-12-10: "I don't like it strictly matching the shirt. keep it black as the default"). Custom_2: no Body Type 1
    # piece uses it, and all 108 vanilla dyes set it (reference/game/dyes/DYE_Colors.lsx).
    "vestback":  dict(sw="satin", dye="Custom_2", tone=0.42, rough=SATIN_ROUGH, relief=0.012),
    # 1.0.0.29: the user, 2026-12-10, after 1.0.0.28 in game: the waistcoat "looking like foil ... hard creases". The
    # crinkled-gold tile (relief 0.022) is gone: a smooth gold cloth, a touch rougher so its highlight spreads [mine].
    # 1.0.0.32: gold lame (metal 0.35, roughness 0.60), the user's pick from the in-game A/B of 1.0.0.31 (2026-12-10: "go
    # with the gold lame"; against metal 0.85 / 0.42, silk satin 0 / 0.55 and rougher gold 0.85 / 0.60)
    "goldleath": dict(sw=None, dye="Leather_Primary", tone=0.50, rough=0.60, relief=0.0, metal=0.35),
    "stripe":    dict(sw=None, dye="Accent_Color", tone=0.52, rough=0.36, metal=0.85),
    "goldmetal": dict(sw=None, dye="Metal_Primary", tone=0.82, rough=0.28, metal=1.0),
    # new on this body [mine]: black leather (the belt, the boots) with the gold leather's grain much reduced, and the sole
    "blackleath": dict(sw="gold", dye="Leather_Secondary", tone=0.40, rough=0.42, relief=0.007),
    "sole":      dict(sw=None, dye="Leather_Tertiary", tone=0.45, rough=0.62),
}
# default colours: Body Type 1's for the shared channels (projects/harlequin-motley and harlequin-boots material.json);
# the two new channels [mine]: a near-black like the Motley's black, a dark brown sole
BT1 = json.loads((ROOT / "projects/harlequin-motley/art/material.json").read_text(encoding="utf-8"))["colors"]
BT1_BOOTS = json.loads((ROOT / "projects/harlequin-boots/art/material.json").read_text(encoding="utf-8"))["colors"]
DEFAULTS = {k: BT1[k] for k in ("Cloth_Primary", "Cloth_Secondary", "Leather_Primary", "Accent_Color", "Metal_Primary")}
if ITEM == "boots":
    DEFAULTS["Metal_Primary"] = BT1_BOOTS["Metal_Primary"]
DEFAULTS.update(Leather_Secondary=[0.025, 0.025, 0.027], Leather_Tertiary=[0.09, 0.045, 0.027])
if ITEM == "suit":
    DEFAULTS["Custom_1"] = list(BT1["Cloth_Secondary"])                     # the cravat: the shirt's black
    DEFAULTS["Custom_2"] = list(BT1["Cloth_Secondary"])                     # the waistcoat's back and lining: the same black


# --gold=<variant>: the waistcoat's gold for a side-by-side (2026-12-10, the user: "it comes off looking metallic") [mine]
GOLD_VARIANTS = dict(satin=dict(metal=0.0, rough=0.55), lame=dict(metal=0.35, rough=0.60), rough=dict(metal=0.85, rough=0.60))
if OPT.get("gold"):
    MATS["goldleath"].update(GOLD_VARIANTS[OPT["gold"]])


def log(*a):
    print("OUT", *a, flush=True)


# ---------------------------------------------------------------------------------------------------- swatches
def swatch(name, src=None):
    """Body Type 1's swatch reader (tools/texture_harlequin_glove.py): linear RGB over its mean luminance, relief in
    standard deviations, cross-faded so it tiles. src: another picture (Body Type 2's own, 1.0.0.49)."""
    f = ROOT / f"reference/game/workbench/build-harlequin-swatch-{name}.npz"
    src = src or SWATCH / f"swatch-{name}.png"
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


LP_SIGMA = float(OPT.get("lp-sigma", 0.6))       # --lp-sigma=0 leaves the swatches as they were (1.0.0.51)


def lowpass_tile(img, sigma_px):
    """A Gaussian low-pass of a tiling swatch (wraps round, so the tile stays seamless) with sigma sigma_px swatch px,
    done in the frequency domain on every channel. Returns the image and its before/after spread (tone = luminance of
    the first three channels, relief = the fourth) for the report."""
    if sigma_px <= 0.05:
        return img, dict(sigma_px=0.0)
    fy, fx = np.fft.fftfreq(img.shape[0])[:, None], np.fft.rfftfreq(img.shape[1])[None]
    g = np.exp(-2 * math.pi ** 2 * sigma_px ** 2 * (fy ** 2 + fx ** 2)).astype(np.float32)
    out = np.stack([np.fft.irfft2(np.fft.rfft2(img[..., c]) * g, s=img.shape[:2]) for c in range(img.shape[2])], 2)
    out = out.astype(np.float32)
    lum = lambda a: np.clip(a[..., :3], 0, None) @ LUM.astype(np.float32)           # noqa: E731
    rep = dict(sigma_px=round(float(sigma_px), 2), tone_std=[round(float(lum(img).std()), 4), round(float(lum(out).std()), 4)],
               relief_std=[round(float(img[..., 3].std()), 3), round(float(out[..., 3].std()), 3)])
    return out, rep


def triplanar(img, mm_, N_, tile_mm, full_px):
    s = full_px / tile_mm
    out = np.zeros((len(mm_), img.shape[2]), np.float32)
    for a in range(0, len(mm_), 1500000):
        p, nn = mm_[a:a + 1500000] * s, np.abs(N_[a:a + 1500000]).astype(np.float64) ** 8
        nn /= nn.sum(1, keepdims=True)
        acc = 0
        for ax, (i, j) in enumerate(((1, 2), (0, 2), (0, 1))):
            acc = acc + nn[:, ax, None] * tl.bilinear(img, p[:, i], p[:, j])
        out[a:a + 1500000] = acc
    return out


# ---------------------------------------------------------------------------------------------------- the bake
# a cloth proxy (*_Proxy: the Whitburn skirt's simulation cage, 1.0.0.48) is never drawn and has no laid-out UVs
objs = sorted((o for c in COLLS for o in bpy.data.collections[c].objects if o.type == "MESH" and not o.name.endswith("_Proxy")),
              key=lambda o: o.name)
names = [o.name for o in objs]
meshes = [tl.mesh_arrays(o, {"region": "HQM_Region", "mdpiece": "HQM_MDPiece", "mdlayer": "HQM_MDLayer"}, split=(0, 0))
          for o in objs]
bake = tl.bake_texels(meshes, SIZE)
idx, piece, face, P, N, TRI, BARY = (bake[k] for k in ("idx", "piece", "face", "P", "N", "tri", "bary"))
n = len(idx)
mm = P * 1000.0
log("pieces", names, "texels", n, "fill %.1f%%" % (100 * n / SIZE ** 2), "bake %.0f s" % (time.time() - T0))


def face_tpm(m):
    uv, co = m["uv"][m["tl"]].astype(np.float64), m["co"][m["lv"][m["tl"]]]
    e1, e2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
    a_uv = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) / 2
    a_3d = np.linalg.norm(np.cross(co[:, 1] - co[:, 0], co[:, 2] - co[:, 0]), axis=1) / 2
    k = len(m["ls"])
    return np.sqrt(np.bincount(m["tp"], a_uv, k) / np.maximum(np.bincount(m["tp"], a_3d, k), 1e-12)) * SIZE


tpm = np.zeros(n)
region, mdpiece, mdlayer = (np.zeros(n, np.int32) for _ in range(3))
for p, m in enumerate(meshes):
    sel = piece == p
    tpm[sel] = face_tpm(m)[face[sel]]
    region[sel], mdpiece[sel], mdlayer[sel] = (m[k][face[sel]] for k in ("region", "mdpiece", "mdlayer"))
tpm = np.clip(tpm, 300, 20000)


def is_(name):
    return (piece == names.index(name)) if name in names else np.zeros(n, bool)


def free_edge_dist(name, faces=None, radius=0.02, pick=None):
    """mm from each texel of the piece to the nearest free edge (an outline) of the given faces; 1e3 beyond radius."""
    m = meshes[names.index(name)]
    edges = tl.edge_kinds(m, faces=faces)
    polys = tl.lines_of(m, edges, pick or (lambda kind, r1, r2, mid, d: kind == "free"))
    out = np.full(n, 1e3, np.float32)
    if not polys:
        return out, None
    smp = tl.line_samples(polys, 0.001)
    sel = np.flatnonzero(is_(name))
    d, s, _ = tl.kd_near(smp, P[sel], radius)
    out[sel] = np.where(np.isfinite(d), d * 1000.0, 1e3)
    return out, smp


# per-texel painted-detail accumulators: relief (mm) and a factor on the tone; metal and roughness set by a painted
# detail (NaN: the material's own)
PH, PT = np.zeros(n, np.float32), np.ones(n, np.float32)
MO, RO = np.full(n, np.nan, np.float32), np.full(n, np.nan, np.float32)
RADD = np.zeros(n, np.float32)                                   # added to the roughness after everything else (the badge)
mat = np.empty(n, "U10")
part = np.full(n, "", "U20")                                     # the Whitburn pieces' part names ("" elsewhere)
rig = bpy.data.objects["Armature"]
J = lambda b: np.array(rig.matrix_world @ rig.data.bones[b].head_local)          # noqa: E731
rep = dict(item=ITEM, size=SIZE, texels=n, fill=round(n / SIZE ** 2, 3), tpm_p5_50_95=[round(float(v)) for v in np.percentile(tpm, (5, 50, 95))])


def groove(d, depth, width, shade):
    """A sewn line at distance d (mm): a rounded groove depth mm deep, width mm across (1/e), the tone darker in it."""
    g = np.exp(-(d / width) ** 2)
    return -depth * g, 1 - shade * g


def motley(t_, u, v, g_mm, line_w, lift=0.30, shade_mm=1.6, parity=None):
    """The motley's diamonds on texels t_ (the trousers' lattice, 1.0.0.33; shared with the Whitburn coat's lapels, cuffs
    and shoulder flaps since 1.0.0.48): u, v in diamonds (columns round, rows along; a diamond's middle at u = 0.5),
    g_mm the lattice's gradient (diamonds a mm, |grad(u + v)|). Lines on u + v and u - v whole, line_w mm wide, Accent_Color;
    the diamonds one parity black (Cloth_Secondary), the other left as they are (purple, Cloth_Primary). BT1's painted
    depth on its lines: a rounded ridge `lift` mm high, a soft shadow beside it (1/e at shade_mm), the crest a little
    lighter. Returns (black, line, mm to the nearest line)."""
    a_, b_ = u + v, u - v
    d_line = np.minimum(np.abs(a_ - np.round(a_)), np.abs(b_ - np.round(b_))) / g_mm      # mm to the nearest line
    par = (np.floor(a_) + np.floor(b_)).astype(np.int64) % 2
    blk = par == (int(OPT.get("parity", 1)) if parity is None else parity)
    mat[t_[blk]] = "black"
    line = d_line < line_w / 2
    mat[t_[line]] = "stripe"
    ridge = np.clip(1 - (d_line / (line_w / 2)) ** 2, 0, 1)
    shadow = np.where(line, 0.0, np.exp(-np.clip(d_line - line_w / 2, 0, None) / shade_mm))
    PH[t_] += (lift * ridge).astype(np.float32)
    PT[t_] *= ((1 - 0.38 * shadow) * (1 + 0.10 * ridge)).astype(np.float32)
    return blk, line, d_line


def face_centres(m):
    return np.add.reduceat(m["co"][m["lv"]], m["ls"]) / m["lt"][:, None]


def flat_frame(nm, faces, tall, across):
    """A piece's own surface frame (1.0.0.48): the given faces of object nm unwrapped on their own, as one sheet (a
    temporary copy with every seam cleared, angle-based; the workbench's UVs are not touched), scaled to mm by area,
    turned so the 3D direction `tall` runs up the sheet (+v) and flipped so +u runs along `across`. Returns per-vertex
    (u, v) mm (NaN off the faces) and a dict of how true it is: the scale's spread over the triangles (a sheet that
    bends without stretching keeps 1.0)."""
    import bmesh
    o = bpy.data.objects[nm]
    m = meshes[names.index(nm)]
    keep = set(int(f) for f in faces)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index not in keep], context="FACES_ONLY")
    for e in bm.edges:
        e.seam = False
    me = bpy.data.meshes.new("tmp_flat")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("tmp_flat", me)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    for x in bpy.context.view_layer.objects:
        x.select_set(x is ob)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.unwrap(method="ANGLE_BASED", fill_holes=False, correct_aspect=True, margin=0.0)
    bpy.ops.object.mode_set(mode="OBJECT")
    nl_ = len(me.loops)
    uv = np.empty(nl_ * 2)
    me.uv_layers.active.data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    lv = np.empty(nl_, np.int32)
    me.loops.foreach_get("vertex_index", lv)
    F = np.full((len(me.vertices), 2), np.nan)
    F[lv] = uv
    split_ = float(np.abs(F[lv] - uv).max())                 # > 0: the unwrap cut the sheet somewhere
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    tri = np.flatnonzero(np.isin(m["tp"], list(keep)))
    vt = m["lv"][m["tl"][tri]]
    Pa, Pb, Pc = (m["co"][vt[:, k]] for k in range(3))
    Fa, Fb, Fc = (F[vt[:, k]] for k in range(3))
    E = np.stack([Pb - Pa, Pc - Pa], 2)                      # (t, 3, 2)
    D = np.stack([Fb - Fa, Fc - Fa], 2)                      # (t, 2, 2)
    a3 = np.linalg.norm(np.cross(Pb - Pa, Pc - Pa), axis=1) / 2
    af = np.abs(np.linalg.det(D)) / 2
    ok = (af > 1e-14) & (a3 > 1e-12)
    scale = math.sqrt(a3[ok].sum() / af[ok].sum())           # m a flat unit
    Jm = E[ok] @ np.linalg.inv(D[ok])                         # flat -> 3D, (t, 3, 2)
    d2 = np.einsum("tij,j->ti", np.linalg.pinv(Jm), np.asarray(tall, np.float64))
    d2 /= np.maximum(np.linalg.norm(d2, axis=1, keepdims=True), 1e-12)
    dv = (d2 * a3[ok, None]).sum(0)
    th = math.atan2(dv[0], dv[1])                            # turn dv onto +v
    R = np.array([[math.cos(th), -math.sin(th)], [math.sin(th), math.cos(th)]])
    X = (F @ R.T) * scale * 1000.0
    ux = (Jm @ np.linalg.inv(R)[:, 0] * a3[ok, None]).sum(0)  # the 3D direction of +u
    flip = float(ux @ np.asarray(across, np.float64)) < 0
    if flip:
        X[:, 0] *= -1
    ratio = np.sqrt(a3[ok] / af[ok]) / scale
    return X, dict(faces=len(keep), split=round(split_, 6), flipped=bool(flip),
                   scale_p5_50_95=[round(float(q), 3) for q in np.percentile(ratio, (5, 50, 95))],
                   tall_agreement=round(float(np.linalg.norm(dv) / a3[ok].sum()), 3))


def at_texels(nm, sel, X):
    """Per-vertex values X (n_verts, k) of object nm at texels sel, by the bake's barycentrics."""
    m = meshes[names.index(nm)]
    vt = m["lv"][m["tl"][TRI[sel]]]
    return np.einsum("nk,nkj->nj", BARY[sel].astype(np.float64), X[vt])


# ================================================================================================= the suit
if ITEM == "suit":
    for nm, key in dict(HQM_Shirt="shirt", HQM_Collar="cravat", HQM_Cravat="jabot", HQM_Waistcoat="goldleath",
                        HQM_Buttons="goldmetal", HQM_Trousers="purple", HQM_Waistband="black", HQM_Belt="blackleath",
                        HQM_Buckle="goldmetal").items():
        mat[is_(nm)] = key
    if "HQM_Waistcoat" in names:                       # 1.0.0.47's top (moved to v1_1047_HQM_Top for 1.0.0.48)
        wc = is_("HQM_Waistcoat")
        mat[wc & (mdlayer == 1)] = "vestback"                        # the lining
        # the back: black satin, as a waistcoat's back is the lining fabric (the user, 2026-12-09: "paint the waistcoat back
        # black"). The MD pieces whose outer texels lie behind the body's mid-plane (y < 0) are the back panels.
        w_out = np.flatnonzero(wc & (mdlayer == 0))
        back_pieces = [int(pc) for pc in np.unique(mdpiece[w_out]) if P[w_out[mdpiece[w_out] == pc], 1].mean() < 0]
        assert len(back_pieces) in (1, 2), f"waistcoat back pieces: {back_pieces}"
        mat[w_out[np.isin(mdpiece[w_out], back_pieces)]] = "vestback"
        log("waistcoat back pieces (black):", back_pieces)
        # the bound edge (MD layer 2) of the back panels is the back's cloth too, not the fronts' gold (the user, 2026-12-10,
        # from behind in game: gold lines round the back's armholes and neck "should match the back panel")
        w_edge = np.flatnonzero(wc & (mdlayer == 2))
        log("waistcoat edge band pieces:", {int(pc): int((mdpiece[w_edge] == pc).sum()) for pc in np.unique(mdpiece[w_edge])})
        mat[w_edge[np.isin(mdpiece[w_edge], back_pieces)]] = "vestback"
    tr = is_("HQM_Trousers")
    mat[tr & (region == 11)] = "black"                           # the facing at the waist and the hems

    # ---- the trousers' diamonds: a lattice on each leg, round its own axis (the rig's hip, knee, ankle), a fixed number
    # of columns round the leg so the diamonds narrow toward the ankle as the source's do, each NCOL wide by ASPECT tall
    # [pack: 6 x 10 cm on the thigh]. Mirrored legs, so the lines meet at the centre seams; computed in 3D, so they run on
    # across every seam of the mesh.
    NCOL, ASPECT, LINE_W, CROTCH = 8, 10.0 / 6.0, float(OPT.get("line-w", 3.0)), 0.875
    hip, knee, ank = J("Hip_L"), J("Knee_L"), J("Ankle_L")
    zj, yj = np.array([ank[2], knee[2], hip[2]]), np.array([ank[1], knee[1], hip[1]])
    t_ = np.flatnonzero(tr & (region == 10))
    x, y, z = P[t_, 0], P[t_, 1], P[t_, 2]
    side = np.where(x >= 0, 1.0, -1.0)
    # the leg's axis: a parabola through the ankle, knee and hip (r1 joined them with straight lines, and the lattice
    # kinked at the knee where the line turned); straight on above the hip
    cyfit = np.polyfit(zj, yj, 2)
    cx, cy = side * hip[0], np.polyval(cyfit, np.minimum(z, hip[2]))
    phi = np.arctan2(side * (x - cx), y - cy)                      # 0 at the front, + outward, -pi/2 the inseam
    rad = np.hypot(x - cx, y - cy)
    # each leg's girth by height, from the mesh itself (texels' mean radius, 1 cm bands, below the crotch)
    zb = np.arange(0.10, CROTCH + 1e-6, 0.01)
    leg = z < CROTCH
    girth = np.array([2 * math.pi * float(np.median(rad[leg & (np.abs(z - zz) < 0.006)])) if (leg & (np.abs(z - zz) < 0.006)).any() else np.nan for zz in zb])
    ok = np.isfinite(girth)
    girth = np.interp(zb, zb[ok], girth[ok])
    hgt = ASPECT * girth / NCOL                                    # a diamond's height there (m)
    vz = np.concatenate([[0], np.cumsum((1 / hgt[1:] + 1 / hgt[:-1]) / 2 * np.diff(zb))])
    vz -= np.interp(CROTCH, zb, vz)                                # v = 0 at the crotch
    v = np.where(z < zb[-1], np.interp(z, zb, vz), vz[-1] + (z - zb[-1]) / hgt[-1])
    u = NCOL * phi / (2 * math.pi) + 0.5                           # a diamond's middle on the front of each leg
    a_, b_ = u + v, u - v
    gu = NCOL / (2 * math.pi * np.maximum(rad, 0.03))              # per metre
    gv = 1 / np.where(z < zb[-1], np.interp(z, zb, hgt), hgt[-1])
    ga = np.sqrt(gu ** 2 + gv ** 2)
    blk, line, d_line = motley(t_, u, v, ga / 1000.0, LINE_W)
    # the seams: centre front (below the fly) and centre back, the outseams and inseams; a fine groove each
    # the fly: his left front laps over his right (pieces.json), its edge on the centre front from the waist down to
    # FLY_LOW, a J of topstitching FLY_W in from it whose foot curves (radius FLY_R) into the centre front
    FLY_TOP, FLY_LOW, FLY_W, FLY_R = 1.17, 0.975, 0.032, 0.022
    xs = np.abs(x) * 1000.0
    d_cf = np.where((y > 0) & (z > 0.86) & (z < FLY_LOW), xs, 1e3)
    d_cb = np.where((y < 0) & (z > 0.86), xs, 1e3)
    d_side = np.where(z < 1.16, rad * np.abs(phi - math.pi / 2) * 1000.0, 1e3)
    d_in = np.where(z < CROTCH, rad * np.abs(phi + math.pi / 2) * 1000.0, 1e3)
    g_h, g_t = groove(np.minimum.reduce([d_cf, d_cb, d_side, d_in]), 0.22, 0.8, 0.22)
    PH[t_] += g_h
    PT[t_] *= g_t
    X_, Z_ = x * 1000.0, (z - FLY_LOW) * 1000.0                    # mm: his left of the centre front, above the fly's foot
    W_, R_ = FLY_W * 1000.0, FLY_R * 1000.0
    front = (y > 0.02) & (z > FLY_LOW - 0.01) & (z < FLY_TOP)
    d_v = np.where(Z_ > R_, np.abs(X_ - W_), 1e3)                                     # the J's upright
    cxr, czr = W_ - R_, R_
    ang_ok = (X_ > cxr) & (Z_ < czr)
    d_arc = np.where(ang_ok, np.abs(np.hypot(X_ - cxr, Z_ - czr) - R_), 1e3)          # its curve
    d_h = np.where((X_ >= 0) & (X_ <= cxr), np.abs(Z_), 1e3)                           # its foot into the centre front
    d_j = np.where(front & (x > 0), np.minimum.reduce([d_v, d_arc, d_h]), 1e3)
    s_j = np.where(Z_ > R_, Z_, np.where(ang_ok, R_ * np.arctan2(X_ - cxr, czr - Z_), X_))
    th, hole = tl.stitch(d_j, s_j, 0.0, 3.0, 0.6)
    # the row sinks into a channel (r1: thread alone on the black did not show), the thread lighter than the cloth
    PH[t_] += 0.06 * th - 0.04 * hole - 0.35 * np.exp(-(d_j / 1.6) ** 2) * (1 - th)
    PT[t_] *= (1 - 0.30 * hole) * (1 + 1.6 * th) * (1 - 0.40 * np.exp(-(d_j / 1.8) ** 2) * (1 - th))
    # the fly's edge: the left front's fold, a rounded lip on his left, its shadow on his right
    edge = front & (z > FLY_LOW) & (np.abs(X_) < 12.0)
    lip = (tl.smoothstep(-0.8, 0.8, X_) - tl.smoothstep(1.5, 8.0, X_)) * tl.smoothstep(0.0, 8.0, Z_)
    PH[t_] += np.where(edge, 0.25 * lip, 0.0).astype(np.float32)
    PT[t_] *= np.where(edge & (X_ < 0), 1 - 0.30 * np.exp(X_ / 1.2) * tl.smoothstep(0.0, 8.0, Z_), 1.0).astype(np.float32)
    rep["diamonds"] = dict(columns=NCOL, aspect=round(ASPECT, 3), line_w_mm=LINE_W, black_parity=int(OPT.get("parity", 1)),
                           width_cm_at=dict(thigh_z70=round(float(np.interp(0.70, zb, girth)) / NCOL * 100, 1),
                                            knee_z57=round(float(np.interp(0.57, zb, girth)) / NCOL * 100, 1),
                                            calf_z35=round(float(np.interp(0.35, zb, girth)) / NCOL * 100, 1),
                                            ankle_z15=round(float(np.interp(0.15, zb, girth)) / NCOL * 100, 1)),
                           texels=dict(purple=int((~blk & ~line).sum()), black=int((blk & ~line).sum()), lines=int(line.sum())))
    log("diamonds", json.dumps(rep["diamonds"]), "%.0f s" % (time.time() - T0))
    TR_T, TR_PHI, TR_RAD, TR_Z = t_, phi, rad, z

    if "HQM_Waistcoat" in names:                       # 1.0.0.47's top (moved to v1_1047_HQM_Top for 1.0.0.48)
        # ---- the waistcoat: seams where its MD pieces meet (sides, shoulders, centre back), a dart down each front, bound
        # buttonholes on his left front, the welt pockets' openings and bar tacks
        wm = meshes[names.index("HQM_Waistcoat")]
        outer = np.flatnonzero(wm["mdlayer"] == 0)
        smp = {}
        for pc in range(4):
            fs = outer[wm["mdpiece"][outer] == pc]
            polys = tl.lines_of(wm, tl.edge_kinds(wm, faces=fs), lambda kind, r1, r2, mid, d: kind == "free")
            smp[pc] = tl.line_samples(polys, 0.001)
        # no centre-back seam: the back is cut on the fold (the user, 2026-12-10); pieces 2 and 3 meet there unmarked
        PART = {0: (2,), 1: (3,), 2: (0,), 3: (1,)}
        w_ = np.flatnonzero(wc & (mdlayer == 0))
        d_seam = np.full(len(w_), 1e3)
        for pc, qs in PART.items():
            s_ = np.flatnonzero(mdpiece[w_] == pc)
            for q in qs:
                d, _, _ = tl.kd_near(smp[q], P[w_[s_]], 0.01)
                d_seam[s_] = np.minimum(d_seam[s_], np.where(np.isfinite(d), d * 1000.0, 1e3))
        wx, wy, wz = P[w_, 0], P[w_, 1], P[w_, 2]
        # darts: one down each front from the hem, through the pocket, fading out at DART_TOP [pieces.json: one per front]
        DART_X0, DART_X1, DART_TOP = 0.098, 0.090, 1.33
        dart_x = DART_X0 + (DART_X1 - DART_X0) * np.clip((wz - 1.10) / (DART_TOP - 1.10), 0, 1)
        fade = 1 - tl.smoothstep(DART_TOP - 0.05, DART_TOP, wz)
        d_dart = np.where((wy > 0.04) & (wz < DART_TOP), np.abs(np.abs(wx) - dart_x) * 1000.0 / np.maximum(fade, 1e-3), 1e3)
        g_h, g_t = groove(np.minimum(d_seam, d_dart), 0.28, 0.9, 0.30)
        PH[w_] += g_h
        PT[w_] *= g_t
        # bound buttonholes on his left front (MD piece 0), one at each button: horizontal, from BH_IN mm toward the edge
        # past the button's middle to BH_LEN beyond, BH_H tall: a dark slit between two piped lips, bar-tacked ends
        bm_ = meshes[names.index("HQM_Buttons")]
        bco = bm_["co"]
        bz = np.unique(np.round(bco[:, 2], 3))
        centres = []
        for zz in np.sort(bco[:, 2]):
            if not centres or zz - centres[-1][-1] > 0.02:
                centres.append([zz])
            else:
                centres[-1].append(zz)
        btn = []
        for grp in centres:
            sel = (bco[:, 2] >= min(grp) - 1e-4) & (bco[:, 2] <= max(grp) + 1e-4)
            btn.append(bco[sel].mean(0))
        BH_IN, BH_LEN, BH_H, BH_SLIT = 3.0, 22.0, 4.4, 0.8              # r2: 19 mm read as a pin beside the button
        lf = np.flatnonzero((mdpiece[w_] == 0) & (wy > 0.10))
        bh_any = np.zeros(len(w_), bool)
        for c in btn:
            X = (wx[lf] - c[0]) * 1000.0 + BH_IN                       # mm from the hole's edge-side end, toward his left
            Y = (wz[lf] - c[2]) * 1000.0
            inside = (X > -1.5) & (X < BH_LEN + 1.5) & (np.abs(Y) < BH_H / 2 + 1.5)
            k = lf[inside]
            Xi, Yi = X[inside], Y[inside]
            bh_any[k] = True
            ends = np.minimum(Xi, BH_LEN - Xi)                         # mm in from the nearer end
            slit = np.exp(-(Yi / BH_SLIT) ** 2) * tl.smoothstep(0.0, 1.2, ends)
            lips = np.clip(1 - ((np.abs(Yi) - BH_H / 4) / (BH_H / 4)) ** 2, 0, 1) * tl.smoothstep(-1.0, 0.5, ends)
            rim = np.exp(-(np.clip(np.abs(Yi) - BH_H / 2, 0, None) / 0.6) ** 2) * (np.abs(Yi) > BH_H / 2)
            tack = np.exp(-(np.minimum(np.abs(Xi), np.abs(BH_LEN - Xi)) / 0.5) ** 2) * (np.abs(Yi) < BH_H / 2)
            PH[w_[k]] += (0.25 * lips - 0.40 * slit + 0.08 * tack).astype(np.float32)
            PT[w_[k]] *= ((1 - 0.88 * slit) * (1 - 0.45 * rim) * (1 + 0.12 * lips)).astype(np.float32)
        # the welts (MD layer 3) are real pieces; their openings are painted: a dark slit along each welt's top on the front,
        # the welt's own top edge a little proud, and a bar tack at each end
        welt_faces = np.flatnonzero(wm["mdlayer"] == 3)
        wv = np.unique(wm["lv"][np.concatenate([wm["tl"][np.isin(wm["tp"], welt_faces)].ravel()])])
        wco = wm["co"][wv]
        welt_rep, welt_top = [], {}
        for sgn in (1, -1):
            c_ = wco[np.sign(wco[:, 0]) == sgn]
            if not len(c_):
                continue
            x0, x1 = np.abs(c_[:, 0]).min(), np.abs(c_[:, 0]).max()
            bins = np.linspace(x0, x1, 9)
            mids, tops, bots = [], [], []
            for b0, b1 in zip(bins[:-1], bins[1:]):
                s_ = (np.abs(c_[:, 0]) >= b0) & (np.abs(c_[:, 0]) <= b1)
                if s_.any():
                    mids.append((b0 + b1) / 2)
                    tops.append(c_[s_, 2].max())
                    bots.append(c_[s_, 2].min())
            welt_top[sgn] = (mids, tops)
            sel = np.flatnonzero((np.sign(wx) == sgn) & (wy > 0.05) & (np.abs(wx) > x0 - 0.004) & (np.abs(wx) < x1 + 0.004))
            ax = np.abs(wx[sel])
            zt, zb_ = np.interp(ax, mids, tops), np.interp(ax, mids, bots)
            along = np.minimum(ax - x0, x1 - ax) * 1000.0               # mm in from the nearer end
            dz = (wz[sel] - zt) * 1000.0                                  # mm above the welt's top
            on_body = mdlayer[w_[sel]] == 0
            slit = np.exp(-((dz - 0.6) / 0.7) ** 2) * tl.smoothstep(0.0, 1.5, along)
            tack = np.exp(-(np.abs(along) / 0.6) ** 2) * (wz[sel] > zb_ - 0.001) * (wz[sel] < zt + 0.002)
            PH[w_[sel]] += (-0.30 * slit + 0.08 * tack).astype(np.float32)
            PT[w_[sel]] *= ((1 - 0.75 * slit) * (1 + 0.20 * tack)).astype(np.float32)
            welt_rep.append(dict(side="his left" if sgn > 0 else "his right", x_mm=[round(x0 * 1000), round(x1 * 1000)],
                                 top_z=[round(float(min(tops)), 4), round(float(max(tops)), 4)]))
        # the welt pieces themselves: their top edge rolled, a little lighter
        wl = np.flatnonzero(wc & (mdlayer == 3))
        if len(wl):
            zt_w = np.zeros(len(wl))
            for sgn, (mids, tops) in welt_top.items():
                s_ = np.sign(P[wl, 0]) == sgn
                zt_w[s_] = np.interp(np.abs(P[wl[s_], 0]), mids, tops)
            top = np.exp(-(((zt_w - P[wl, 2]) * 1000.0 - 0.8) / 0.8) ** 2)
            PH[wl] += (0.15 * top).astype(np.float32)
            PT[wl] *= (1 + 0.12 * top).astype(np.float32)
        # the piped edges (the MD edge band, layer 2) a little deeper in tone than the cloth, so they read as a separate
        # piping as the source's do, and a row of stitching 3 mm inside them on the fronts and back
        eb = np.flatnonzero(wc & (mdlayer == 2))
        PT[eb] *= 0.82
        d_out, _ = free_edge_dist("HQM_Waistcoat", faces=np.flatnonzero(wm["mdlayer"] == 0), radius=0.012)
        d_e = np.where(d_seam > 3.0, d_out[w_], 1e3)                  # the outline, not the seams between pieces
        th, ho = tl.stitch(d_e, (wx + wz) * 1000.0 + np.abs(wy) * 1000.0, 3.0, 2.8, 0.5)
        PH[w_] += 0.05 * th - 0.03 * ho - 0.08 * np.exp(-((d_e - 3.0) / 0.9) ** 2) * (1 - th)
        PT[w_] *= (1 + 0.30 * th) * (1 - 0.30 * ho)
        rep["waistcoat"] = dict(buttons=[[round(float(v), 4) for v in c] for c in btn], buttonholes=int(bh_any.sum()),
                                seam_texels=int((d_seam < 1.5).sum()), dart_texels=int((d_dart < 1.5).sum()), welts=welt_rep)
        log("waistcoat", json.dumps(rep["waistcoat"]), "%.0f s" % (time.time() - T0))

    if "HQM_Shirt" in names:                       # 1.0.0.47's top (moved to v1_1047_HQM_Top for 1.0.0.48)
        # ---- the shirt: every outline a soft fold (a seam or a turned edge), the cuffs topstitched; the free edges also
        # fade the painted wrinkles (below)
        d_shirt, _ = free_edge_dist("HQM_Shirt")
        s_ = np.flatnonzero(is_("HQM_Shirt"))
        ax_ = np.abs(P[s_, 0])
        keep = (ax_ > 0.60) | (ax_ < 0.22)        # r2: not where Larian's upper and lower sleeve meet mid-forearm ("no shirt has a seam there")
        g_h, g_t = groove(d_shirt[s_], 0.20, 0.9, 0.25)
        PH[s_] += g_h * keep
        PT[s_] *= np.where(keep, g_t, 1.0).astype(np.float32)
        cuff = np.abs(P[s_, 0]) > 0.61
        th, hole = tl.stitch(d_shirt[s_], (P[s_, 1] + P[s_, 2]) * 1000.0, 4.0, 2.6, 0.45)
        th, hole = th * cuff, hole * cuff
        PH[s_] += 0.05 * th - 0.03 * hole
        PT[s_] *= (1 + 0.30 * th) * (1 - 0.25 * hole)
    if "HQM_Collar" in names:                       # 1.0.0.47's top (moved to v1_1047_HQM_Top for 1.0.0.48)
        # ---- the stock: opens at the back (the jabot is sewn to its front ends), closed by two hooks and bars, painted:
        # the slit at the centre back and two hooks across it [the brief, 2026-12-09; sizes mine]. r2: black japanned
        # hooks, as period stocks used, in relief and gloss on the black (no dye change): in gold at 1.4 texels a mm their
        # outlines stair-stepped ("gold blocks ... read as stickers", the reviewer)
        st = np.flatnonzero(is_("HQM_Collar"))
        sx, sy, sz = P[st, 0] * 1000.0, P[st, 1], P[st, 2] * 1000.0
        back = (sy < -0.05) & (N[st, 1] < -0.3)                        # the outside at the back
        z_lo, z_hi = float(sz[back].min()), float(sz[back].max())
        HOOK_W, HOOK_H = 10.0, 3.4
        hooks = np.zeros(len(st), bool)
        hook_z = [z_lo + (z_hi - z_lo) * f for f in (0.32, 0.70)]
        for hz in hook_z:
            # the hook's bar across the slit, rounded ends, and its bill turned back at his left end
            r_ = np.hypot(np.clip(np.abs(sx) - (HOOK_W / 2 - HOOK_H / 2), 0, None), sz - hz) / (HOOK_H / 2)
            bill = np.hypot(sx - (HOOK_W / 2 - 0.6), (sz - hz) - 0.9) / 1.3
            e = np.minimum(r_, bill)
            on = back & (e < 1.15)
            hooks |= on
            dome = tl.smoothstep(1.15, 0.6, e)
            PH[st[on]] += (0.30 * dome[on]).astype(np.float32)
            MO[st[on]] = (0.85 * dome[on]).astype(np.float32)
            RO[st[on]] = (0.85 - 0.50 * dome[on]).astype(np.float32)
            hs = back & ~on & (sz < hz) & (np.abs(sx) < HOOK_W / 2 + 1) & (sz > hz - HOOK_H / 2 - 2.0)
            PT[st[hs]] *= 0.65                                         # its shadow below it
        slit = np.exp(-(sx / 0.45) ** 2) * back * ~hooks
        PH[st] += (-0.25 * slit).astype(np.float32)
        PT[st] *= (1 - 0.70 * slit).astype(np.float32)
        rep["stock"] = dict(z_mm=[round(z_lo, 1), round(z_hi, 1)], hook_z_mm=[round(v, 1) for v in hook_z], hook_texels=int(hooks.sum()),
                            slit_texels=int((slit > 0.5).sum()))
    if "HQM_Cravat" in names:                       # 1.0.0.47's top (moved to v1_1047_HQM_Top for 1.0.0.48)
        # ---- the jabot: its free edges a narrow rolled hem, a little proud and lighter
        d_jab, _ = free_edge_dist("HQM_Cravat")
        j_ = np.flatnonzero(is_("HQM_Cravat"))
        hem = np.exp(-((d_jab[j_] - 0.8) / 0.9) ** 2)
        PH[j_] += (0.20 * hem).astype(np.float32)
        PT[j_] *= (1 + 0.30 * hem).astype(np.float32)
    # 1.0.0.29: no glossy hem; the jabot is matte all over (the user, 2026-12-10). Was SATIN_ROUGH - 0.12.
    # ---- the belt (as modelled): its punched holes on the tip, from the prong's toward the first loop [pieces.json:
    # 35 mm belt, 5 holes; pitch mine], measured round the waist (arc length about the vertical axis) and across
    tip = np.flatnonzero(is_("HQM_Belt") & (region == 14) & (N[:, 1] > 0.5))
    frm = np.flatnonzero(is_("HQM_Buckle") & (region == 17))
    belt_rep = None
    if len(tip) and len(frm):
        R0 = float(np.median(np.hypot(P[tip, 0], P[tip, 1])))
        al = np.arctan2(P[tip, 0], P[tip, 1]) * R0 * 1000.0            # mm round from the centre front, + to his left
        a_f = float(np.median(np.arctan2(P[frm, 0], P[frm, 1]))) * R0 * 1000.0
        far = al.max() if abs(al.max() - a_f) > abs(al.min() - a_f) else al.min()
        dirn = 1.0 if far > a_f else -1.0
        bins = np.arange(al.min(), al.max() + 4, 4.0)
        zc = np.array([np.median(P[tip[np.abs(al - b0) < 3], 2]) if (np.abs(al - b0) < 3).any() else np.nan for b0 in bins])
        ok_ = np.isfinite(zc)
        ac = (P[tip, 2] - np.interp(al, bins[ok_], zc[ok_])) * 1000.0
        BH_PITCH, BH_R = 22.0, 1.9
        holes = np.zeros(len(tip), np.float32)
        made = []
        for k in range(0, 5):
            ah = a_f + dirn * BH_PITCH * k
            if dirn * (far - ah) > 8.0:
                holes = np.maximum(holes, 1 - tl.smoothstep(BH_R - 0.5, BH_R + 0.5, np.hypot(al - ah, ac)))
                made.append(round(ah, 1))
        PH[tip] += (-0.35 * holes).astype(np.float32)
        PT[tip] *= (1 - 0.85 * holes).astype(np.float32)
        belt_rep = dict(tip_arc_mm=[round(float(al.min()), 1), round(float(al.max()), 1)], frame_arc_mm=round(a_f, 1),
                        holes_at_mm=made, hole_texels=int((holes > 0.5).sum()))
    rep["belt"] = belt_rep
    log("belt", json.dumps(belt_rep))
    # ---- the maker's badge (shared/badge/README.md): pressed into the belt on his right, just behind the side loop,
    # black on black in the belt's own dye (the user, 2026-12-10: "discretely on the belt, on the character's right
    # side for BT2"; Body Type 1 carries none). Its faces have their own 8 texels a mm (tools/uv_harlequin_m_badge.py).
    # Laid by position: along the belt is arc length round the waist, reading toward the front (seen from his right
    # in game, the front is on the viewer's right; the workbench is mirror-handed, so it reads backwards here), and
    # across is height off the belt's own middle line, which slopes. Press, roughness and darkening are the Mosh Pit
    # belt's, black leather too (passed in game); 0.85 of full size [mine: discreet; letters 40 x 12.6 mm on a 35 mm belt].
    badge_rep = None
    bj = ROOT / "projects/harlequin/review/bt2/badge-uv.json"
    if bj.exists():
        mv = json.loads(bj.read_text(encoding="utf-8"))
        pb = np.flatnonzero(is_(mv["piece"]) & np.isin(face, mv["faces"]))
        assert len(pb), "the badge's faces hold no texels"
        a_ = np.degrees(np.arctan2(P[pb, 0], P[pb, 1]))
        Xb = np.radians(a_ - mv["centre_deg"]) * mv["radius_mm"]
        zb = P[pb, 2] * 1000.0
        bins = np.linspace(Xb.min(), Xb.max(), 9)
        mid = np.array([(zb[(Xb >= b0) & (Xb <= b1)].min() + zb[(Xb >= b0) & (Xb <= b1)].max()) / 2 for b0, b1 in zip(bins[:-1], bins[1:])])
        s1, s0 = np.polyfit((bins[:-1] + bins[1:]) / 2, mid, 1)
        Yb = (zb - (s0 + s1 * Xb)) / math.sqrt(1 + s1 * s1)
        BSCALE = 0.85
        ink, deep, _ = tl.decal(ROOT / "shared/badge/badge-natural20.png", 40.0, Xb, -Yb if "--badge-flip-y" in ARGS else Yb, scale=BSCALE)
        PH[pb] -= (0.17 * deep).astype(np.float32)
        PT[pb] *= (1 - 0.20 * ink).astype(np.float32)
        RADD[pb] += (0.14 * ink).astype(np.float32)
        badge_rep = dict(texels=int(len(pb)), ink_texels=int((ink > 0.5).sum()), scale=BSCALE, slope=round(float(s1), 4),
                         x_mm=[round(float(Xb.min()), 1), round(float(Xb.max()), 1)], y_mm=[round(float(Yb.min()), 1), round(float(Yb.max()), 1)],
                         ink_x_mm=[round(float(Xb[ink > 0.5].min()), 1), round(float(Xb[ink > 0.5].max()), 1)] if (ink > 0.5).any() else None)
    rep["badge"] = badge_rep
    log("badge", json.dumps(badge_rep))

    # ---- 1.0.0.48: Lady Whitburn's frock coat (Larian's HUM_M_CLT_MiddleClass_Body_A_2, lengthened to the knee), worn
    # over the trousers in place of 1.0.0.47's shirt, waistcoat and cravat: HQM_WBCoat (the top, sleeves, cuffs, flaps,
    # lapels, the waistcoat fronts and shirt front, the belt), HQM_WBShell (the skirt: shell, lining, vent underlap and
    # bindings), HQM_WBCollar (the shirt's stand collar), HQM_WBJabot. Each piece's FACE attribute HQM_Region is its part's
    # index into the object's "part_names". The coat is the Motley's purple satin, every edge bound in its gold, the
    # motley's diamonds (0.6 of the trousers') on the lapels, cuffs and shoulder flaps, the waistcoat in the gold lame.
    # No painted wrinkles yet: there are no paint-overs of the coat.
    WB = [nm for nm in names if "part_names" in bpy.data.objects[nm]]
    wb_rep = None
    if WB:
        PART_MAT = dict(
            coat_shell="purple", sleeve="purple", back_yoke="purple", collar="purple", lapel="purple",
            shoulder_flap="purple", cuff="purple", coat_vent_underlap="purple",       # self fabric, both faces
            front_edge_binding="stripe", hem_binding="stripe", side_slit_binding="stripe", vent_binding="stripe",
            lapel_binding="stripe", cuff_binding="stripe", back_yoke_binding="stripe", shoulder_flap_trim="stripe",
            waistcoat_binding="stripe", waistcoat="goldleath", waistcoat_button="goldmetal", cuff_button="goldmetal",
            buckle="goldmetal", shirt_front="shirt", shirt_collar_band="shirt", stand_collar="shirt", jabot="jabot",
            belt="blackleath", belt_loop="blackleath", coat_lining="vestback")
        tside = np.zeros(n, np.int8)                             # his left (+1) or right (-1), by the face's centre
        for nm in WB:
            m = meshes[names.index(nm)]
            sel = np.flatnonzero(is_(nm))
            part[sel] = np.array(list(bpy.data.objects[nm]["part_names"]))[region[sel]]
            tside[sel] = np.where(face_centres(m)[face[sel], 0] >= 0, 1, -1)
        missing = sorted(set(part[part != ""].tolist()) - set(PART_MAT))
        assert not missing, f"Whitburn parts with no material: {missing}"
        for k, key in PART_MAT.items():
            mat[part == k] = key

        def pfaces(nm, pt, sgn):
            m = meshes[names.index(nm)]
            fs = m["region"] == list(bpy.data.objects[nm]["part_names"]).index(pt)
            return np.flatnonzero(fs & ((face_centres(m)[:, 0] >= 0) == (sgn > 0)))

        # the diamonds: the trousers' [pack: 6 x 10 cm] at 0.6 (the brief, 2026-12-10), lines, ridge and shadow likewise
        DW, DH = 0.6 * 60.0, 0.6 * 100.0
        D_LINE, D_LIFT, D_SHADE = 0.6 * LINE_W, 0.6 * 0.30, 0.6 * 1.6
        wb_rep = dict(diamond_mm=[DW, DH], line_mm=round(D_LINE, 2), frames={})
        co_ = "HQM_WBCoat"
        arm = J("Elbow_L") - J("Shoulder_L")
        # lapels and shoulder flaps: each side's piece unwrapped on its own (its own surface frame), the lapel's length
        # up its sheet, the flap's along the arm (it hangs down the arm in game); a diamond's middle on the piece's middle
        for pt, tall, across in (("lapel", lambda s: (0.0, 0.0, 1.0), lambda s: (float(s), 0.0, 0.0)),
                                 ("shoulder_flap", lambda s: (s * arm[0], arm[1], arm[2]), lambda s: (0.0, 1.0, 0.0))):
            for sgn in (1, -1):
                fs = pfaces(co_, pt, sgn)
                sel = np.flatnonzero(is_(co_) & (part == pt) & (tside == sgn))
                if not len(fs) or not len(sel):
                    continue
                X, info = flat_frame(co_, fs, tall(sgn), across(sgn))
                uv_ = at_texels(co_, sel, X)
                assert np.isfinite(uv_).all(), (pt, sgn)
                u0, v0 = np.median(uv_, 0)
                blk, ln, _ = motley(sel, (uv_[:, 0] - u0) / DW + 0.5, (uv_[:, 1] - v0) / DH, math.hypot(1 / DW, 1 / DH),
                                    D_LINE, D_LIFT, D_SHADE)
                info.update(size_mm=[round(float(np.ptp(uv_[:, 0])), 1), round(float(np.ptp(uv_[:, 1])), 1)],
                            texels=dict(purple=int((~blk & ~ln).sum()), black=int((blk & ~ln).sum()), lines=int(ln.sum())))
                wb_rep["frames"][f"{pt} {'his left' if sgn > 0 else 'his right'}"] = info
        # the cuffs: rings round the forearm (the rig's elbow to wrist), a whole number of diamonds round, as the trousers
        elb, wri = J("Elbow_L"), J("Wrist_L")
        mc = meshes[names.index(co_)]
        for sgn in (1, -1):
            fs = pfaces(co_, "cuff", sgn)
            sel = np.flatnonzero(is_(co_) & (part == "cuff") & (tside == sgn))
            if not len(fs) or not len(sel):
                continue
            vs = np.unique(np.concatenate([mc["lv"][mc["ls"][f]:mc["ls"][f] + mc["lt"][f]] for f in fs]))
            c0 = mc["co"][vs].mean(0)
            ax = (wri - elb) * np.array([sgn, 1, 1])
            ax /= np.linalg.norm(ax)
            q = P[sel] - c0
            along = q @ ax
            rr = q - along[:, None] * ax
            e1 = np.array([0.0, 1.0, 0.0]) - ax[1] * ax
            e1 /= np.linalg.norm(e1)
            e2 = np.cross(ax, e1)
            phi = np.arctan2(sgn * (rr @ e2), rr @ e1)              # 0 at the front, mirrored on his right
            rad = np.linalg.norm(rr, axis=1)
            R0 = float(np.median(rad)) * 1000.0
            NC = max(4, int(round(2 * math.pi * R0 / DW)))
            Wc = 2 * math.pi * R0 / NC
            Hc = Wc * DH / DW
            g = np.hypot(NC / (2 * math.pi * np.maximum(rad, 0.01) * 1000.0), 1 / Hc)
            blk, ln, _ = motley(sel, NC * phi / (2 * math.pi) + 0.5, along * 1000.0 / Hc, g, D_LINE, D_LIFT, D_SHADE)
            wb_rep["frames"][f"cuff {'his left' if sgn > 0 else 'his right'}"] = dict(
                radius_mm=round(R0, 1), columns=NC, diamond_mm=[round(Wc, 1), round(Hc, 1)],
                length_mm=round(float(np.ptp(along)) * 1000.0, 1),
                texels=dict(purple=int((~blk & ~ln).sum()), black=int((blk & ~ln).sum()), lines=int(ln.sum())))
        # where two parts meet (a binding on the cloth, the collar on the lapel): a fine sewn line
        for nm in WB:
            m = meshes[names.index(nm)]
            polys = tl.lines_of(m, tl.edge_kinds(m), lambda kind, r1, r2, mid, d: kind == "border")
            if not polys:
                continue
            sel = np.flatnonzero(is_(nm) & (mat != "goldmetal"))
            d, s_arc, _ = tl.kd_near(tl.line_samples(polys, 0.001), P[sel], 0.006)
            dmm_ = np.where(np.isfinite(d), d * 1000.0, 1e3)
            g_h, g_t = groove(dmm_, 0.15, 0.7, 0.20)
            PH[sel] += g_h.astype(np.float32)
            PT[sel] *= g_t.astype(np.float32)
            if USE_WEAR and OPT.get("stitch") != "0":
                # 1.0.0.49: a row of topstitching on the coat's plain cloth beside each binding, the thread a self colour
                # a little lighter, sunk in a faint channel (the black-shirt lesson: thread alone barely shows) [2.4 mm
                # in, 3.0 mm pitch: mine]. Measured from the bindings' own edges only (r1 ran it along every border of
                # the mesh, and a row of dots showed mid-panel); not on the diamond pieces, so their lines stay whole.
                pn_ = list(bpy.data.objects[nm]["part_names"])
                bnd = [i for i, p_ in enumerate(pn_) if "binding" in p_ or "trim" in p_]
                bf_ = np.flatnonzero(np.isin(m["region"], bnd))
                spolys = tl.lines_of(m, tl.edge_kinds(m, faces=bf_), lambda kind, r1, r2, mid, d: kind == "free") if len(bf_) else []
                plain = np.isin(part[sel], ("coat_shell", "sleeve", "back_yoke", "collar", "coat_vent_underlap")) & (mat[sel] == "purple")
                if not spolys or not plain.any():
                    continue
                d2, s_arc, _ = tl.kd_near(tl.line_samples(spolys, 0.001), P[sel], 0.006)
                d2 = np.where(np.isfinite(d2) & plain, d2 * 1000.0, 1e3)
                th, ho = tl.stitch(d2, s_arc * 1000.0, 2.4, 3.0, 0.5)
                dmm_ = d2
                PH[sel] += (0.04 * th - 0.03 * ho - 0.06 * np.exp(-((dmm_ - 2.4) / 0.8) ** 2) * plain * (1 - th)).astype(np.float32)
                PT[sel] *= ((1 + 0.45 * th) * (1 - 0.30 * ho)).astype(np.float32)
        # the lining: black (Custom_2, the old waistcoat back's channel) but for a self-fabric purple facing FACING mm wide
        # along its edges at the fronts, the side slits and the vent, so no dark wedge shows where they open [60 mm: the
        # brief]; the facing's seam onto the lining a fine sewn line. r2: the hem too (a turned-up hem, as a tailor faces
        # it): in r1 the lining showed black at the hem's corners, where the hem binding runs up the slits' and the
        # fronts' curved corners (whitburn-1048 wb_slit_q, wb_hem_low). Every lining edge but its top at the waist.
        FACING = 60.0
        sh = "HQM_WBShell"
        if sh in names:
            ms = meshes[names.index(sh)]
            pns = list(bpy.data.objects[sh]["part_names"])
            lf = np.flatnonzero(ms["region"] == pns.index("coat_lining"))
            smp = tl.line_samples(tl.lines_of(ms, tl.edge_kinds(ms, faces=lf), lambda kind, r1, r2, mid, d: kind == "free"), 0.001)
            bf = np.flatnonzero(np.isin(ms["region"], [pns.index(k) for k in ("front_edge_binding", "side_slit_binding", "vent_binding", "hem_binding")]))
            bv = np.unique(np.concatenate([ms["lv"][ms["ls"][f]:ms["ls"][f] + ms["lt"][f]] for f in bf]))
            bco = ms["co"][bv]
            bsmp = (bco, np.zeros(len(bco)), np.zeros_like(bco), np.zeros(len(bco), np.int64), np.zeros(len(bco), np.int64))
            db, _, _ = tl.kd_near(bsmp, smp[0], 0.012)
            keep_ = np.isfinite(db)
            smp = tuple(x[keep_] for x in smp)
            li = np.flatnonzero(part == "coat_lining")
            d, _, _ = tl.kd_near(smp, P[li], FACING / 1000.0 + 0.01)
            dmm = np.where(np.isfinite(d), d * 1000.0, 1e3)
            mat[li[dmm < FACING]] = "purple"
            g_h, g_t = groove(np.abs(dmm - FACING), 0.15, 0.7, 0.20)
            PH[li] += g_h.astype(np.float32)
            PT[li] *= g_t.astype(np.float32)
            wb_rep["lining"] = dict(edge_samples=int(keep_.sum()), of=int(len(keep_)), facing_mm=FACING,
                                    facing_texels=int((dmm < FACING).sum()), black_texels=int((dmm >= FACING).sum()))
        wb_rep["parts"] = {k: dict(texels=int((part == k).sum()), mats={mm_: int(((part == k) & (mat == mm_)).sum()) for mm_ in sorted(set(mat[part == k].tolist()))})
                           for k in sorted(set(part[part != ""].tolist()))}
        log("whitburn", json.dumps({k: v for k, v in wb_rep.items() if k != "parts"}), "%.0f s" % (time.time() - T0))
    rep["whitburn"] = wb_rep

# ================================================================================================= the boots
if ITEM == "boots":
    for nm, key in dict(HQM_BootShell="blackleath", HQM_BootSole="sole", HQM_BootStrap="blackleath",
                        HQM_BootBuckle="goldmetal").items():
        mat[is_(nm)] = key
    sh = np.flatnonzero(is_("HQM_BootShell"))
    so = np.flatnonzero(is_("HQM_BootSole"))
    sm = meshes[names.index("HQM_BootShell")]
    ank = J("Ankle_L")
    boot_rep = {}
    for sgn in (1, -1):
        b_ = sh[np.sign(P[sh, 0]) == sgn]
        co = sm["co"][np.sign(sm["co"][:, 0]) == sgn]
        top_z = float(co[:, 2].max())
        # the shaft's axis by height: each 1 cm band's ring centre above the ankle, the ankle's below
        zb = np.arange(0.06, top_z, 0.01)
        cxs = [float(co[np.abs(co[:, 2] - zz) < 0.005, 0].mean()) if (np.abs(co[:, 2] - zz) < 0.005).any() else sgn * ank[0] for zz in zb]
        cys = [float(co[np.abs(co[:, 2] - zz) < 0.005, 1].mean()) if (np.abs(co[:, 2] - zz) < 0.005).any() else ank[1] for zz in zb]
        # a straight axis fitted through the shaft's ring centres (r1: the band centres themselves wandered a few mm,
        # and the zip and the side seam drawn round them zigzagged)
        shaft_b = zb > 0.085
        fx_, fy_ = np.polyfit(zb[shaft_b], np.array(cxs)[shaft_b], 1), np.polyfit(zb[shaft_b], np.array(cys)[shaft_b], 1)
        x, y, z = P[b_, 0], P[b_, 1], P[b_, 2]
        cx, cy = np.polyval(fx_, np.maximum(z, 0.085)), np.polyval(fy_, np.maximum(z, 0.085))
        phi = np.arctan2(sgn * (x - cx), y - cy)                    # 0 front, + outward, -pi/2 the inner side
        rad = np.hypot(x - cx, y - cy)
        zmm = z * 1000.0
        shaft = z > 0.075
        # the inner zip [pieces.json boot_zip: phi -90, from the top edge to the ankle]: BT1's painted zip, teeth in the
        # middle, a dark groove each side, the leather's two edges meeting over it
        ZIP_TEETH, ZIP_GROOVE, ZIP_LIP, ZIP_LOW, ZIP_EASE = 1.25, 0.55, 1.0, 0.075, 0.45
        across = rad * np.abs(phi + math.pi / 2) * 1000.0
        on_zip = shaft & (across < ZIP_TEETH + ZIP_GROOVE + ZIP_LIP) & (np.abs(phi + math.pi / 2) < 0.6)
        zo = np.flatnonzero(on_zip)
        a_ = across[zo]
        teeth_w = 1 - tl.smoothstep(ZIP_TEETH - ZIP_EASE / 2, ZIP_TEETH + ZIP_EASE / 2, a_)
        lip_w = tl.smoothstep(ZIP_TEETH + ZIP_GROOVE - ZIP_EASE / 2, ZIP_TEETH + ZIP_GROOVE + ZIP_EASE, a_)
        end_w = tl.smoothstep(ZIP_LOW * 1000.0, ZIP_LOW * 1000.0 + 1.5, zmm[zo])
        ridge = 0.5 + 0.5 * np.cos(zmm[zo] * math.tau / 2.0)
        h_ = (teeth_w * (0.08 * ridge - 0.05) + (1 - teeth_w) * (1 - lip_w) * -0.15 + lip_w * 0.0) * end_w
        PH[b_[zo]] += h_.astype(np.float32)
        PT[b_[zo]] *= (1 - end_w * ((1 - teeth_w) * (1 - lip_w) * 0.75)).astype(np.float32)
        mat[b_[zo[(a_ <= ZIP_TEETH) & (end_w > 0.5)]]] = "goldmetal"
        # its pull at the top: a small gold tab hanging from the slider, PULL_W by PULL_L mm [mine]
        PULL_W, PULL_L = 5.0, 13.0
        dn = (top_z - z) * 1000.0 - 3.0                              # mm below the slider's top
        pull = (np.abs(phi + math.pi / 2) < 0.6) & (np.abs(across) < PULL_W / 2) & (dn > 0) & (dn < PULL_L)
        edge_p = np.minimum(PULL_W / 2 - np.abs(across), np.minimum(dn, PULL_L - dn))
        PH[b_[pull]] += (0.35 * tl.smoothstep(0.0, 0.8, edge_p[pull])).astype(np.float32)
        mat[b_[pull]] = "goldmetal"
        # the shaft's outer side seam, top to heel; the toe cap's seam across the vamp with a stitch row behind it; the
        # top edge's stitch row; the stitching along the welt
        d_side = np.where(z > 0.025, rad * np.abs(phi - math.pi / 2) * 1000.0, 1e3)
        y_toe = float(co[:, 1].max())
        CAP = 0.045
        d_cap = np.where((y > y_toe - 0.08) & (z < 0.07), np.abs(y - (y_toe - CAP)) * 1000.0, 1e3)
        g_h, g_t = groove(np.minimum(d_side, d_cap), 0.25, 0.8, 0.30)
        PH[b_] += g_h
        PT[b_] *= g_t
        arc = rad * phi * 1000.0
        th1, ho1 = tl.stitch(np.where(d_cap < 1e3, (y_toe - CAP - y) * 1000.0, 1e3), x * 1000.0, 2.5, 3.0, 0.55)
        th2, ho2 = tl.stitch((top_z - z) * 1000.0, arc, 6.0, 3.2, 0.55)
        d_sole = np.full(len(b_), 1e3)
        sco = meshes[names.index("HQM_BootSole")]["co"]
        sco = sco[np.sign(sco[:, 0]) == sgn]
        samples = (sco, np.zeros(len(sco)), np.zeros_like(sco), np.zeros(len(sco), np.int64), np.zeros(len(sco), np.int64))
        dd, _, _ = tl.kd_near(samples, P[b_], 0.012)
        d_sole = np.where(np.isfinite(dd), dd * 1000.0, 1e3)
        th3, ho3 = tl.stitch(d_sole, arc + (y * 1000.0) * (z < 0.04), 3.5, 3.0, 0.55)
        th, ho = np.maximum.reduce([th1, th2, th3]), np.maximum.reduce([ho1, ho2, ho3])
        PH[b_] += 0.06 * th - 0.04 * ho
        PT[b_] *= (1 + 1.10 * th) * (1 - 0.35 * ho)                # r2: at +35% the rows did not show on the black
        # creases where the boot bends: over the instep and the outer ankle, wavering rings, a few mm apart, fading out
        # [the riding boots' audit: creases over the instep and the outer ankle]
        wob = tl.fbm(mm[b_] / 14.0, 1.0, 2, seed=31 + sgn)
        rings = np.sin((zmm + 6.0 * wob) * math.tau / 7.0)
        env_i = np.exp(-((zmm - 92.0) / 14.0) ** 2) * np.exp(-(phi / 0.75) ** 2)
        env_o = np.exp(-((zmm - 88.0) / 11.0) ** 2) * np.exp(-((phi - math.pi / 2) / 0.5) ** 2)
        crease = (rings * (env_i + 0.7 * env_o)).astype(np.float32)
        PH[b_] += 0.14 * crease
        PT[b_] *= (1 + 0.06 * crease).astype(np.float32)
        boot_rep["his left" if sgn > 0 else "his right"] = dict(top_z=round(top_z, 4), toe_y=round(y_toe, 4),
                                                              zip_texels=int(len(zo)), cap_texels=int((d_cap < 1.5).sum()),
                                                              side_seam_texels=int((d_side < 1.5).sum()))
        # the sole: a stacked heel, its lifts every 5 mm round the heel's sides
        s_ = so[np.sign(P[so, 0]) == sgn]
        heel = (P[s_, 1] < ank[1] + 0.01) & (P[s_, 2] > 0.003) & (np.abs(N[s_, 2]) < 0.6)
        lifts = np.exp(-(((P[s_, 2] * 1000.0) % 5.0 - 2.5) / 0.4) ** 2) * heel
        PH[s_] += (-0.08 * lifts).astype(np.float32)
        PT[s_] *= (1 - 0.25 * lifts).astype(np.float32)
    # the strap: its punched holes beyond the buckle and the box of stitching that holds its inner end [riding boots
    # audit], measured round the shaft: arc length round the ankle's axis (mm) and height about the strap's middle
    st_rep = {}
    ss = np.flatnonzero(is_("HQM_BootStrap") & (region == 23))
    fr = np.flatnonzero(is_("HQM_BootBuckle") & (region == 26))
    kp = np.flatnonzero(is_("HQM_BootStrap") & (region == 25))
    for sgn in (1, -1):
        key_ = "his left" if sgn > 0 else "his right"
        s_ = ss[np.sign(P[ss, 0]) == sgn]
        axis_ = np.array([sgn * ank[0], ank[1]])
        rxy = P[s_, :2] - axis_
        s_ = s_[np.einsum("ij,ij->i", N[s_, :2], rxy / np.linalg.norm(rxy, axis=1, keepdims=True)) > 0.5]   # its outer face
        if not len(s_):
            continue
        ang = lambda q: np.arctan2(sgn * (q[:, 0] - axis_[0]), q[:, 1] - axis_[1])      # noqa: E731
        R0 = float(np.median(np.linalg.norm(P[s_, :2] - axis_, axis=1)))
        al = ang(P[s_]) * R0 * 1000.0                              # mm round the shaft from the front, + outward
        bins = np.arange(al.min(), al.max() + 5, 5.0)
        zc = np.array([np.median(P[s_[np.abs(al - b0) < 3], 2]) if (np.abs(al - b0) < 3).any() else np.nan for b0 in bins])
        ok_ = np.isfinite(zc)
        ac = (P[s_, 2] - np.interp(al, bins[ok_], zc[ok_])) * 1000.0
        half = float(np.percentile(np.abs(ac), 99))
        st_rep[key_] = dict(arc_mm=[round(float(al.min()), 1), round(float(al.max()), 1)], width_mm=round(2 * half, 1))
        f_, k_ = fr[np.sign(P[fr, 0]) == sgn], kp[np.sign(P[kp, 0]) == sgn]
        holes = np.zeros(len(s_), np.float32)
        if len(f_):
            a_f = float(np.median(ang(P[f_]))) * R0 * 1000.0       # the frame's middle
            a_k = float(np.median(ang(P[k_]))) * R0 * 1000.0 if len(k_) else a_f + 1
            tail = 1.0 if a_k > a_f else -1.0
            HOLE_PITCH, HOLE_R = 12.0, 1.4
            made = []
            for k in (1, 2):
                ah = a_f + tail * HOLE_PITCH * k
                if np.abs(al - ah).min() < 1.0 and (np.abs(al - ah) < 3).sum() > 4:
                    holes = np.maximum(holes, 1 - tl.smoothstep(HOLE_R - 0.4, HOLE_R + 0.4, np.hypot(al - ah, ac)))
                    made.append(round(ah, 1))
            st_rep[key_].update(frame_arc_mm=round(a_f, 1), keeper_arc_mm=round(a_k, 1), holes_at_mm=made)
        PH[s_] += (-0.30 * holes).astype(np.float32)
        PT[s_] *= (1 - 0.85 * holes).astype(np.float32)
        # the stitched end on the inner side: a box of stitching 4 to 15 mm from the end, 3 mm in from the edges
        from_end = al - al.min()
        from_edge = half - np.abs(ac)
        ends_ = np.where(from_edge > 2.6, np.minimum(np.abs(from_end - 4.0), np.abs(from_end - 15.0)), 1e3)
        ends_ = np.where(from_end < 16.0, ends_, 1e3)
        sides_ = np.where((from_end > 3.6) & (from_end < 15.4), np.abs(from_edge - 3.0), 1e3)
        box = np.minimum(ends_, sides_)
        th, ho = tl.stitch(box, from_end + np.abs(ac), 0.0, 2.6, 0.5)
        PH[s_] += 0.06 * th - 0.04 * ho
        PT[s_] *= (1 + 1.10 * th) * (1 - 0.35 * ho)
        st_rep[key_].update(holes_texels=int((holes > 0.5).sum()), box_texels=int((box < 0.4).sum()))
    rep["boots"] = boot_rep
    rep["strap"] = st_rep
    log("boots", json.dumps(boot_rep), json.dumps(st_rep), "%.0f s" % (time.time() - T0))

# ---------------------------------------------------------------------------------------------------- AO, materials
ao_file = CACHE / "ao.npy"
if "rebake" in OPT or not ao_file.exists() or ao_file.stat().st_mtime < Path(bpy.data.filepath).stat().st_mtime:
    np.save(ao_file, tl.bake_ao(meshes, AO_SIZE, AO_DISTANCE, AO_SAMPLES))
    log("AO baked, %.0f s" % (time.time() - T0))
ao = tl.sample_ao(np.load(ao_file), idx, SIZE).astype(np.float32)
tone = np.zeros(n, np.float32)
rough = np.zeros(n, np.float32)
metal = np.zeros(n, np.float32)
H = np.zeros(n, np.float32)
cast = np.ones((n, 3), np.float32)
dye = np.empty(n, "U17")
grain = tl.fbm(mm / 6.0, 1.0, 3, seed=5).astype(np.float32)
fine = tl.fbm(mm / 0.8, 1.0, 2, seed=6).astype(np.float32)
assert not (mat == "").any(), "texels with no material"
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
        l_ = rel @ LUM.astype(np.float32)
        if key == "blackleath":                                    # the gold leather's grain, its tone variation halved
            l_ = 1 + 0.5 * (l_ - 1)
        tone[sel] = M["tone"] * l_
        if key == "goldleath":
            chroma = mean / float(mean @ LUM)
            cast[sel] = np.clip(rel / np.maximum(l_, 1e-4)[:, None] / chroma, 1 - CAST, 1 + CAST)
        H[sel] = M["relief"] * s[:, 3]
        rough[sel] += 0.05 * np.clip(-s[:, 3], -2, 2) * (M["relief"] > 0)
    elif M.get("metal") == 1.0:
        t_, h_, m_, r_, grime_ = tl.aged_metal(mm[sel], ao[sel], M["tone"], M["rough"], seed=70)
        scratch = tl.smoothstep(0.62, 0.80, tl.fbm(mm[sel] * np.array([0.25, 3.0, 3.0]), 1.0, 2, seed=77)).astype(np.float32)
        tone[sel] = t_ * (1 + 0.18 * scratch * (1 - grime_))
        rough[sel] = r_ - 0.06 * scratch
        metal[sel] = m_
        H[sel] = h_ - 0.012 * scratch
    else:
        tone[sel] = M["tone"] * (1 + 0.07 * grain[sel])
        rough[sel] += 0.07 * grain[sel] + 0.04 * fine[sel]
        H[sel] = 0.004 * fine[sel] if M.get("metal") else 0.03 * grain[sel] + 0.012 * fine[sel]
log("materials", {k: int((mat == k).sum()) for k in sorted(set(mat.tolist()))}, "%.0f s" % (time.time() - T0))

# 1.0.0.49: Body Type 2's own swatches (BT2_SW) in place of the shared ones: the coat's wool-silk satin, the trousers'
# silk satin (and the lining's), the shirt's and jabot's cotton lawn, the waistcoat's lame, the black leather, and the
# hardware's gilded brass over its aged metal. Each gives luminance only (its colour is the dye's), relief and a little
# roughness, read in world space from three sides.
sw_rep = {}
if USE_WEAR:
    on_tr = is_("HQM_Trousers")
    SW_USE = [("trouser", np.isin(mat, ("purple", "black")) & on_tr), ("coat", np.isin(mat, ("purple", "black")) & ~on_tr),
              ("trouser", mat == "vestback"), ("cotton", np.isin(mat, ("shirt", "cravat", "jabot"))),
              ("lame", mat == "goldleath"), ("leather", mat == "blackleath"), ("metal", mat == "goldmetal")]
    for k, s_ in SW_USE:
        sel = np.flatnonzero(s_)
        if not len(sel):
            continue
        tile, amp, relief, ramp = BT2_SW[k]
        img, mean = swatch("bt2-" + k, WEAR / f"swatch-{k}.png")
        # 2026-12-11 (1.0.0.52): the user in game on 1.0.0.51, "an odd moire pattern or something on the arms". The
        # swatches' weave has a period of 2-5 swatch px (0.3-0.7 mm), well under two texels of this map (1.3-1.7 texels
        # a mm), so reading them point-wise aliased into moire in tone, relief and roughness. Low-pass each swatch to the
        # density of the coarsest texels it lands on (p5 of the texels a metre) before it is read; the broader grain stays.
        px_mm = (img.shape[0] + FADE_PX) / tile                              # swatch px a mm
        tex_mm = float(np.percentile(tpm[sel], 5)) / 1000.0                  # texels a mm, the coarsest 5%
        sig = LP_SIGMA * px_mm / tex_mm                                      # px: 0.6 of a texel
        img, lp_rep = lowpass_tile(img, sig)
        lp_rep.update(swatch_px_mm=round(px_mm, 2), texels_mm_p5=round(tex_mm, 3))
        s = triplanar(img, mm[sel], N[sel], tile, img.shape[0] + FADE_PX)
        l_ = np.clip(s[:, :3], 0, None) @ LUM.astype(np.float32)
        if k == "metal":                                         # over the aged metal: its tone and roughness vary
            tone[sel] *= (1 + amp * (l_ - 1)).astype(np.float32)
            rough[sel] += (ramp * np.clip(-s[:, 3], -2, 2)).astype(np.float32)
            H[sel] += (relief * s[:, 3]).astype(np.float32)
        else:
            base = np.array([MATS[x]["tone"] for x in mat[sel]], np.float32)
            tone[sel] = base * (1 + amp * (l_ - 1))
            H[sel] = relief * s[:, 3]
            rough[sel] = np.array([MATS[x]["rough"] for x in mat[sel]], np.float32) + ramp * np.clip(-s[:, 3], -2, 2)
        sw_rep[k] = dict(lowpass=lp_rep, texels=int(len(sel)),tone_factor_p5_95=[round(float(v), 3) for v in np.percentile(1 + amp * (l_ - 1), (5, 95))])
    log("bt2 swatches", json.dumps(sw_rep), "%.0f s" % (time.time() - T0))
H += PH
tone *= PT
metal = np.where(np.isfinite(MO), MO, metal).astype(np.float32)
rough = np.where(np.isfinite(RO), RO, rough).astype(np.float32)
rough = np.clip(rough + RADD, 0.0, 1.0).astype(np.float32)

# ---------------------------------------------------------------------------------------------------- painted wrinkles
# painted-textures.md section 6 (tools/texture_harlequin_glove.py's read-back): log(painting / render) on the piece's own
# pixels, the broad part dropped (PAINT_BROAD mm), smoothed (PAINT_SMOOTH mm), each texel taking the views that see it
# and face it, scaled to a p95 of the group's depth, the creases a little darker, faded out near every free edge
# (where the cloth turns, neighbouring texels read opposite views).
PAINT = "" if OPT.get("paint") == "0" or ITEM != "suit" else "1"
# 1.0.0.29: the waistcoat's painted folds smoothed (1.0 -> 4.0 mm) and halved (0.45 -> 0.22) [mine]: at 1.0 mm they kept
# the image model's sharp creases, which read as crumpled foil on the gold in game (the user, 2026-12-10)
PAINT_BROAD, PAINT_SMOOTH = 60.0, dict(shirt=3.0, vest=4.0, legs=3.0)
PAINT_FADE = dict(shirt=(1.5, 6.0), vest=(2.0, 8.0), legs=(3.0, 12.0))      # mm from a free edge: none, then all
GROUPS = {
    "shirt": (is_("HQM_Shirt"), ("suit_front", "suit_back"), 0, 0.6),
    "vest": (is_("HQM_Waistcoat") & (mdlayer == 0), ("vest_front", "vest_back"), 1, 0.22),
    "legs": (is_("HQM_Trousers") & (region == 10), ("legs_front", "legs_back", "legs_left", "legs_right"), 2, 0.7),
}
GROUPS = {g: v for g, v in GROUPS.items() if v[0].any()}        # 1.0.0.48: the shirt and waistcoat are gone (the coat)
if LEGS_RELIEF:                                                  # 1.0.0.51: the trousers' new lit paintings replace these
    GROUPS.pop("legs", None)
if SET == "suit1051" and USE_WEAR:                               # and the suit's own replace the shirt's and waistcoat's
    GROUPS.pop("shirt", None)
    GROUPS.pop("vest", None)
paint_rep = None


def load_exr(path):
    im = bpy.data.images.load(str(path))
    im.colorspace_settings.name = "Non-Color"
    w, h = im.size
    px = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(px)
    bpy.data.images.remove(im)
    return px.reshape(h, w, 4)[..., :3]


if PAINT:
    cams = json.loads((WRINKLES / "cameras.json").read_text(encoding="utf-8"))["views"]
    paint_rep = dict(groups={})
    near = lambda a_, r_: tl.box_blur(a_, max(1, int(round(r_))))    # noqa: E731
    fade_edges = {}
    for nm in ("HQM_Shirt", "HQM_Trousers"):
        if nm in names:
            fade_edges[nm] = free_edge_dist(nm, radius=0.02)[0]
    if "HQM_Waistcoat" in names:
        wcm = meshes[names.index("HQM_Waistcoat")]
        fade_edges["HQM_Waistcoat"] = free_edge_dist("HQM_Waistcoat", faces=np.flatnonzero(wcm["mdlayer"] == 0), radius=0.02)[0]
    for g, (gsel, views, ch, depth) in GROUPS.items():
        ts_ = np.flatnonzero(gsel)
        num, wsum = np.zeros(len(ts_)), np.zeros(len(ts_))
        vrep = {}
        for view in views:
            cam_ = cams[view]
            pxmm = cam_["px_per_mm"]
            base = tl.load_png(WRINKLES / f"paint_{view}.png")[..., :3].astype(np.float64)
            pnt = tl.load_png(WRINKLES / f"painted_{view}.png")[..., :3].astype(np.float64)
            msk = tl.load_png(WRINKLES / f"paint_{view}_mask.png")[..., :3].astype(np.float64)
            pos = load_exr(WRINKLES / f"paint_{view}_pos.exr")
            assert base.shape == pnt.shape == msk.shape, (view, base.shape, pnt.shape, msk.shape)
            lb, lp = tl.lin(base) @ LUM, tl.lin(pnt) @ LUM
            mine = np.ones(3, bool)
            mine[ch] = False
            is_k = ((msk[..., ch] > 0.5) & (msk[..., mine] < 0.5).all(-1)).astype(np.float64)
            L = np.log(np.clip(lp, 1e-4, None) / np.clip(lb, 1e-4, None)) * is_k
            rb, rs = PAINT_BROAD * pxmm, PAINT_SMOOTH[g] * pxmm
            cov2 = near(near(is_k, rb), rb)
            covs = near(near(is_k, rs), rs)
            fine_ = near(near(L, rs), rs) / np.maximum(covs, 1e-5)
            broad = near(near(L, rb), rb) / np.maximum(cov2, 1e-5)
            wr = (fine_ - broad) * tl.smoothstep(0.5, 0.9, covs) * tl.smoothstep(0.15, 0.35, cov2)
            hgt, wid = lb.shape
            c_, r_, u_, d_ = (np.array(cam_[k]) for k in ("centre", "right", "up", "toward"))
            pxm = pxmm * 1000
            xx = wid / 2 - 0.5 + ((P[ts_] - c_) @ r_) * pxm
            yy = hgt / 2 - 0.5 + ((P[ts_] - c_) @ u_) * pxm
            inside = (xx > 0) & (xx < wid - 1) & (yy > 0) & (yy < hgt - 1)
            xi, yi = np.clip(np.round(xx).astype(int), 0, wid - 1), np.clip(np.round(yy).astype(int), 0, hgt - 1)
            seen_ = 1 - tl.smoothstep(0.004, 0.010, np.linalg.norm(pos[yi, xi] - P[ts_], axis=1))           # this texel is what the pixel shows
            w = np.clip(N[ts_].astype(np.float64) @ d_, 0, 1) ** 2 * inside * seen_
            num += w * tl.bilinear(wr, xx, yy, wrap=False)
            wsum += w
            vrep[view] = dict(pixels=int(is_k.sum()), texels_seen=int((w > 0.05).sum()),
                              wrinkle_log_p5_50_95=[round(float(v_), 3) for v_ in np.percentile(wr[is_k > 0], (5, 50, 95))])
        band = num / (wsum + 0.15)
        nm = names[int(piece[ts_[0]])]
        band *= tl.smoothstep(*PAINT_FADE[g], fade_edges[nm][ts_])
        painted = np.abs(band) > 1e-6
        scale = depth / max(float(np.percentile(np.abs(band[painted]), 95)), 1e-6)
        H[ts_] += (scale * band).astype(np.float32)
        # creases darker (the glove: 0.5, 0.80). 1.0.0.29: the vest's 0.8 / 0.72 left dark horizontal streaks on the smooth
        # gold (tex-r3 waistcoat_q); a fold on metallic cloth shows by its highlight, not by darkening [0.3 / 0.90 mine]
        k_, lo_ = dict(shirt=(0.8, 0.72), vest=(0.3, 0.90), legs=(1.3, 0.60))[g]
        tone[ts_] *= np.clip(np.exp(k_ * np.minimum(band, 0)), lo_, 1.0).astype(np.float32)
        paint_rep["groups"][g] = dict(views=vrep, depth_p95_mm=depth, mm_per_log=round(scale, 3),
                                      painted_texels=int(painted.sum()), unpainted=int(len(ts_) - painted.sum()),
                                      height_p5_50_95_mm=[round(float(v_), 3) for v_ in np.percentile(scale * band[painted], (5, 50, 95))])
        log("painted", g, json.dumps(paint_rep["groups"][g]), "%.0f s" % (time.time() - T0))

# ---------------------------------------------------------------------------------------------------- 1.0.0.49 painted wear
# The image model's paint-overs of tools/render_harlequin_m_wear.py's renders (painted-textures.md sections 2 and 6):
# the lit ones read back as relief (folds and creases, as the trousers' above), the flat ones as tone (rubbing, grime,
# uneven dye: wear). Each group's pixels are picked by the mask's bit code, and only where the painting still shows cloth
# (a pixel whose ratio to the render is past e^0.9 is the background or a moved outline; then the pick is eroded 2 px).
# Each texel takes the views that see it (the position pass) and face it (cos^2). The drawn lines, diamonds and bindings
# are not in any group, so they stay as drawn. Every number is [mine] unless it says otherwise.
WEAR_CODE = dict(coat=(1, 0, 0), vest=(0, 1, 0), shirt=(0, 0, 1), jabot=(1, 1, 0), belt=(1, 0, 1), legs=(0, 1, 1), boots=(1, 1, 1),
                 stock=(1, 0, 0))                               # stock: 1.0.0.51's suit renders (no coat in them)
WEAR_PARTS = dict(coat=("coat_shell", "sleeve", "back_yoke", "collar", "lapel", "shoulder_flap", "cuff", "coat_vent_underlap"),
                  vest=("waistcoat",), shirt=("shirt_front", "shirt_collar_band", "stand_collar"), belt=("belt", "belt_loop"))
CV = ("coat_front", "coat_back", "coat_left", "coat_right")
AV = ("arm_l_front", "arm_l_back", "arm_r_front", "arm_r_back")
# relief: group: (views, smooth mm, broad mm, depth p95 mm, crease darkening (k, floor), edge fade mm). The coat's folds
# smoothed to 4 mm so the skirt's folds of hang stay soft when the cloth swings (the brief), and only what is broader
# than 150 mm dropped: its folds of hang are 60-100 mm apart, and r1's 60 mm (the trousers') took most of them out. Its
# depth is set for slope, not height: wide folds need mm of depth to tilt the normals a few degrees. The waistcoat at
# the 1.0.0.29 depth (0.22, smoothed 4 mm: sharper read as foil on the gold)
RELIEF = dict(suit=dict(coat=(CV + AV + ("arms_top",), float(OPT.get("coat-smooth", 5.0)), 150.0, float(OPT.get("coat-depth", 1.6)), (0.8, 0.75), None),
                        vest=(("coat_front", "coat_left", "coat_right"), 4.0, 60.0, 0.22, (0.3, 0.90), (2.0, 8.0)),
                        shirt=(("coat_front", "coat_left", "coat_right", "arms_top"), 3.0, 60.0, 0.40, (0.8, 0.72), (1.5, 6.0)),
                        belt=(CV, 2.0, 60.0, 0.25, (0.6, 0.80), (1.0, 4.0))),
              boots=dict(boots=(("boots_front", "boots_left", "boots_right"), 1.5, 60.0, 0.25, (0.8, 0.75), (1.0, 4.0))))
# wear: group: (views, tone amplitude, roughness change a log unit (paler = rubbed = smoother), clip of the log ratio).
# The jabot is in none: the flat front view redrew its outline.
WEARS = dict(suit=dict(coat=(CV + AV, 1.0, 0.15), vest=(("coat_front", "coat_left", "coat_right"), 0.6, 0.10),
                       shirt=(("coat_front", "coat_left", "coat_right"), 0.6, 0.10), belt=(CV, 0.8, 0.15),
                       legs=(("legs_front", "legs_back", "legs_left", "legs_right"), 1.0, 0.15)),
             boots=dict(boots=(("boots_front", "boots_back", "boots_left", "boots_right", "boots_inner_l", "boots_inner_r"), 0.8, 0.15)))
if OPT.get("wear-part") == "relief":                            # look-dev: one half alone
    WEARS = {k: {} for k in WEARS}
elif OPT.get("wear-part") == "tone":
    RELIEF = {k: {} for k in RELIEF}
# 1.0.0.51: the trousers' relief from their lit paintings, on both versions: 1.0.0.30's depth, smoothing and crease
# darkening for the trousers (PAINT_SMOOTH, PAINT_FADE above), the broad part over 60 mm
LV = ("legs_front", "legs_back", "legs_left", "legs_right")
RDIR, WDIR = {}, {}                                              # group: the paintings' folder (default WEAR)
if LEGS_RELIEF:
    RELIEF["suit"]["legs"] = (LV, 3.0, 60.0, 0.7, (1.3, 0.60), (3.0, 12.0))
    RDIR["legs"] = WEAR51
# 1.0.0.51 test item: 1.0.0.47's suit, painted from its own renders: the shirt from the torso's and the arms' views (each
# texel's views by how far out it is: SHIRT_XW), the waistcoat, stock and belt from the torso's, the trousers as above,
# their tone from 1.0.0.49's flat paintings (same mesh). Depths as 1.0.0.47's painted wrinkles (shirt 0.6, waistcoat
# 0.22 smoothed 4 mm: sharper read as foil); the stock and belt a little wear only (the user's plan, 2026-12-11).
TV = ("torso_front", "torso_back")
SUIT_OBJ = dict(shirt="HQM_Shirt", stock="HQM_Collar", jabot="HQM_Cravat", belt="HQM_Belt", vest="HQM_Waistcoat")
SHIRT_XW = {v: (0.19, 0.24, True) for v in TV} | {v: (0.15, 0.21, False) for v in AV}    # |x| m: ramp, fade out past it
if SET == "suit1051":
    RELIEF["suit"] = dict(shirt=(TV + AV, 3.0, 60.0, 0.6, (0.8, 0.72), (1.5, 6.0)),
                          vest=(TV, 4.0, 60.0, 0.22, (0.3, 0.90), (2.0, 8.0)),
                          stock=(TV, 2.0, 40.0, 0.15, (0.6, 0.85), (1.0, 4.0)),
                          belt=(TV, 2.0, 60.0, 0.25, (0.6, 0.80), (1.0, 4.0)))
    WEARS["suit"] = dict(shirt=(TV, 0.6, 0.10), vest=(TV, 0.6, 0.10), stock=(TV, 0.5, 0.10), belt=(TV, 0.8, 0.15),
                         legs=(LV, 1.0, 0.15))
    # the jabot: tone from the flat front only (its r2, with the jabot drawn dark grey, kept its outline); the lit front
    # redrew it (the 1.0.0.49 Brief note again), so it takes no painted relief
    WEARS["suit"]["jabot"] = (("torso_front",), 0.4, 0.08)
    if LEGS_RELIEF:
        RELIEF["suit"]["legs"] = (LV, 3.0, 60.0, 0.7, (1.3, 0.60), (3.0, 12.0))
    RDIR.update({g: WEAR51 for g in ("shirt", "vest", "stock", "belt", "jabot", "legs")})
    WDIR.update({g: WEAR51 for g in ("shirt", "vest", "stock", "belt", "jabot")})
    if OPT.get("arms-flat") == "1":                              # the arms' flat paintings, if made
        WEARS["suit"]["shirt"] = (TV + AV, 0.6, 0.10)
if OPT.get("wear-part") == "relief":                            # look-dev: one half alone
    WEARS = {k: {} for k in WEARS}
elif OPT.get("wear-part") == "tone":
    RELIEF = {k: {} for k in RELIEF}
WEAR_FINE, WEAR_BROAD, WEAR_CLIP = 0.5, 120.0, (-0.5, 0.4)
OCC_JUMP, OCC_MM = 0.005, 6.0                                    # a depth jump (m) between pixels; the fade beside it (mm)
wear_rep = None


def suit_faces(g, kind, m):
    """1.0.0.51's suit: the faces of group g's object; the waistcoat's outer cloth (MD layer 0) for relief, everything
    but its lining for wear"""
    if g != "vest":
        return np.arange(len(m["ls"]))
    return np.flatnonzero(m["mdlayer"] == 0) if kind == "lit" else np.flatnonzero(m["mdlayer"] != 1)


def group_texels(g, kind="lit"):
    if SET == "suit1051" and g in SUIT_OBJ:
        t = is_(SUIT_OBJ[g])
        if g == "vest":
            t &= (mdlayer == 0) if kind == "lit" else (mdlayer != 1)
        return t
    if g in WEAR_PARTS:
        return np.isin(part, WEAR_PARTS[g])
    return is_(dict(legs="HQM_Trousers", boots="HQM_BootShell")[g])


def group_edge_mm(g, kind="lit"):
    """mm from each texel to the outline of the group's own faces, per object (where the group meets anything else)."""
    out = np.full(n, 1e3, np.float32)
    if SET == "suit1051" and g in SUIT_OBJ:
        nm = SUIT_OBJ[g]
        return free_edge_dist(nm, faces=suit_faces(g, kind, meshes[names.index(nm)]), radius=0.02)[0]
    for nm in names:
        m = meshes[names.index(nm)]
        if g in WEAR_PARTS:
            if "part_names" not in bpy.data.objects[nm]:
                continue
            pn = np.array(list(bpy.data.objects[nm]["part_names"]))
            fs = np.flatnonzero(np.isin(pn[m["region"]], WEAR_PARTS[g]))
        else:
            if nm != dict(legs="HQM_Trousers", boots="HQM_BootShell")[g]:
                continue
            fs = np.arange(len(m["ls"]))
        if len(fs):
            out = np.minimum(out, free_edge_dist(nm, faces=fs, radius=0.02)[0])
    return out


def read_group(g, views, kind, smooth_mm, broad_mm):
    """Per texel of group g: the weighted mean over the views of the painting's log ratio to the render, its fine part
    (smoothed smooth_mm, less the broad_mm mean); and per view its values and weights (for the agreement check)."""
    wdir = (RDIR if kind == "lit" else WDIR).get(g, WEAR)
    cams_ = json.loads((wdir / "cameras.json").read_text(encoding="utf-8"))["views"]
    ts_ = np.flatnonzero(group_texels(g, kind))
    num, wsum = np.zeros(len(ts_)), np.zeros(len(ts_))
    per, vrep = {}, {}

    def near(a_, r_):
        """tl.box_blur (wrapping, 2r + 1 wide) by running sums: its cost does not grow with r"""
        r_ = max(1, int(round(r_)))
        for ax in (0, 1):
            c = np.cumsum(np.concatenate([np.take(a_, range(-r_ - 1, 0), ax), a_, np.take(a_, range(0, r_), ax)], ax), ax)
            a_ = (np.take(c, range(2 * r_ + 1, c.shape[ax]), ax) - np.take(c, range(0, c.shape[ax] - 2 * r_ - 1), ax)) / (2 * r_ + 1)
        return a_
    for view in views:
        cam_ = cams_[view]
        pxmm = cam_["px_per_mm"]
        pre = "paint" if kind == "lit" else "flat"
        base = tl.load_png(wdir / f"{pre}_{view}.png")[..., :3].astype(np.float64)
        pnt = tl.load_png(wdir / f"painted_{'' if kind == 'lit' else 'flat_'}{view}.png")[..., :3].astype(np.float64)
        msk = tl.load_png(wdir / f"paint_{view}_mask.png")[..., :3].astype(np.float64)
        pos = load_exr(wdir / f"paint_{view}_pos.exr")
        assert base.shape == pnt.shape == msk.shape, (view, base.shape, pnt.shape, msk.shape)
        lb, lp = tl.lin(base) @ LUM, tl.lin(pnt) @ LUM
        is_k = (np.abs(msk - np.array(WEAR_CODE[g])) < 0.5).all(-1)
        L = np.log(np.clip(lp, 1e-4, None) / np.clip(lb, 1e-4, None))
        # r6: every weight soft, so the views' blend can't step between neighbouring texels (a step of 0.02 in the band
        # is invisible as tone but a hard line in the normals at these depths): the outlier cut, the erosion, the
        # position test and the coverage below are all ramps
        ok = is_k * (1 - tl.smoothstep(0.7, 1.0, np.abs(L)))
        ok = tl.smoothstep(0.6, 1.0, near(ok, 2))                         # eroded about 2 px, softly
        L = L * ok
        rb, rs = broad_mm * pxmm, smooth_mm * pxmm
        cov2, covs = near(near(ok, rb), rb), near(near(ok, rs), rs)
        fine_ = near(near(L, rs), rs) / np.maximum(covs, 1e-5)
        broad = near(near(L, rb), rb) / np.maximum(cov2, 1e-5)
        # the broad mean is a mean over the group's own pixels, so a small piece (the belt, the waistcoat's strip) only
        # needs a few percent of the window (the trousers' 0.15-0.35 zeroed them)
        wr = (fine_ - broad) * tl.smoothstep(0.5, 0.9, covs) * tl.smoothstep(0.005, 0.03, cov2)
        hgt, wid = lb.shape
        c_, r_, u_, d_ = (np.array(cam_[k]) for k in ("centre", "right", "up", "toward"))
        pxm = pxmm * 1000
        xx = wid / 2 - 0.5 + ((P[ts_] - c_) @ r_) * pxm
        yy = hgt / 2 - 0.5 + ((P[ts_] - c_) @ u_) * pxm                 # load_png's rows run from the bottom
        inside = (xx > 0) & (xx < wid - 1) & (yy > 0) & (yy < hgt - 1)
        xi, yi = np.clip(np.round(xx).astype(int), 0, wid - 1), np.clip(np.round(yy).astype(int), 0, hgt - 1)
        seen_ = 1 - tl.smoothstep(0.004, 0.010, np.linalg.norm(pos[yi, xi] - P[ts_], axis=1))
        # r1: where a view's occlusion boundary (a jump in depth: the shell's edge over the vent, the cuff over the sleeve,
        # the arm over the chest) crossed the cloth, texels on one side took the painting and those on the other did not,
        # a hard-edged patch; and the painting's outlines had moved most there. So each view fades out within OCC_MM of
        # its own depth jumps, and the next view (or nothing) takes over gradually [4 mm jump, 6 mm fade: mine].
        jump = np.zeros(pos.shape[:2], bool)
        dv = np.linalg.norm(np.diff(pos, axis=0), axis=-1) > OCC_JUMP
        dh = np.linalg.norm(np.diff(pos, axis=1), axis=-1) > OCC_JUMP
        jump[:-1] |= dv
        jump[1:] |= dv
        jump[:, :-1] |= dh
        jump[:, 1:] |= dh
        occ = 1 - tl.smoothstep(0.0, 0.02, near(jump.astype(np.float64), OCC_MM * pxmm))
        occ = near(occ, OCC_MM * pxmm / 2)
        w = (np.clip(N[ts_].astype(np.float64) @ d_, 0, 1) ** 2 * inside * seen_ * np.clip(tl.bilinear(near(ok, 1), xx, yy, wrap=False), 0, 1)
             * np.clip(tl.bilinear(occ, xx, yy, wrap=False), 0, 1))
        if wdir == WEAR51:
            # 1.0.0.51: no view ends in a hard line: each fades out over its frame's outer 30 px, and the shirt's torso
            # and arm views hand over to each other across the shoulder (SHIRT_XW)
            FF = 30.0
            w = w * tl.smoothstep(0, FF, xx) * tl.smoothstep(0, FF, wid - 1 - xx) * tl.smoothstep(0, FF, yy) * tl.smoothstep(0, FF, hgt - 1 - yy)
            if SET == "suit1051" and g == "shirt" and view in SHIRT_XW:
                lo, hi, out_ = SHIRT_XW[view]
                r_x = tl.smoothstep(lo, hi, np.abs(P[ts_, 0]))
                w = w * ((1 - r_x) if out_ else r_x)
        v_ = tl.bilinear(wr, xx, yy, wrap=False)
        num += w * v_
        wsum += w
        per[view] = (v_, w)
        vrep[view] = dict(pixels=int(is_k.sum()), kept=round(float(ok.sum() / max(is_k.sum(), 1)), 3), texels_seen=int((w > 0.05).sum()),
                          log_p5_50_95=[round(float(q), 3) for q in np.percentile(wr[ok > 0], (5, 50, 95))] if ok.any() else None)
    # agreement: where two views both see a texel well, the correlation of what they read
    agree = {}
    vs = list(per)
    for i in range(len(vs)):
        for j in range(i + 1, len(vs)):
            (a, wa), (b, wb) = per[vs[i]], per[vs[j]]
            both = (wa > 0.25) & (wb > 0.25)
            if both.sum() > 2000:
                agree[f"{vs[i]}~{vs[j]}"] = dict(texels=int(both.sum()), r=round(float(np.corrcoef(a[both], b[both])[0, 1]), 3))
    return ts_, num / (wsum + 0.15), wsum, dict(views=vrep, agreement=agree, unseen=int((wsum < 0.05).sum()), of=int(len(ts_)))


if USE_WEAR:
    wear_rep = dict(relief={}, wear={})
    for g, (views, sm, broad_mm, depth, (k_, lo_), fade) in RELIEF[ITEM].items():
        ts_, band, wsum, r_ = read_group(g, views, "lit", sm, broad_mm)
        if fade:                                                 # r3: not on the coat: Larian's mesh is split in pieces,
            band = band * tl.smoothstep(*fade, group_edge_mm(g, "lit")[ts_])   # and fading at every split drew a valley line
        if g == "coat":
            # r7: no relief on the vent's underlap. Its layers lie within a few mm of the shell's flaps, and four tries
            # (occlusion fade, no edge fade, an orthogonal normal frame, soft weights) left faint straight lines on it;
            # its edges are hidden under the flaps, so it is left out (the brief: where the views don't agree, leave
            # it out). It keeps its painted wear.
            band = np.where(part[ts_] == "coat_vent_underlap", 0.0, band)
        painted = np.abs(band) > 1e-6
        scale = depth / max(float(np.percentile(np.abs(band[painted]), 95)), 1e-6)
        H[ts_] += (scale * band).astype(np.float32)
        tone[ts_] *= np.clip(np.exp(k_ * np.minimum(band, 0)), lo_, 1.0).astype(np.float32)
        if OPT.get("debug-band") == g:                           # look-dev: the band as tone, no relief
            H[ts_] -= (scale * band).astype(np.float32)
            tone[ts_] = (0.40 * np.exp(3.0 * band)).astype(np.float32)
        r_.update(depth_p95_mm=depth, mm_per_log=round(scale, 3), height_p5_50_95_mm=[round(float(v_), 3) for v_ in np.percentile(scale * band[painted], (5, 50, 95))])
        wear_rep["relief"][g] = r_
        log("relief", g, json.dumps({k: v for k, v in r_.items() if k != "views"}), "%.0f s" % (time.time() - T0))
    for g, (views, amp, ramp) in WEARS[ITEM].items():
        ts_, band, wsum, r_ = read_group(g, views, "flat", WEAR_FINE, WEAR_BROAD)
        band = np.clip(band, *WEAR_CLIP) * tl.smoothstep(0.5, 2.0, group_edge_mm(g, "flat")[ts_])
        f_ = np.exp(amp * band).astype(np.float32)
        tone[ts_] *= f_
        rough[ts_] -= (ramp * band).astype(np.float32)
        r_.update(amp=amp, tone_factor_p1_5_50_95_99=[round(float(v_), 3) for v_ in np.percentile(f_, (1, 5, 50, 95, 99))])
        wear_rep["wear"][g] = r_
        log("wear", g, json.dumps({k: v for k, v in r_.items() if k != "views"}), "%.0f s" % (time.time() - T0))

# ---------------------------------------------------------------------------------------------------- shade, encode
shade = AO_FLOOR + (1 - AO_FLOOR) * ao
is_metal = mat == "goldmetal"
tone *= np.where(is_metal, 1.0, shade)
rough += 0.10 * (1 - ao)
tl.check_finite(tone=tone, rough=rough, H=H, cast=cast)
clipped = {k: round(float((tone[mat == k] > 1).mean()), 4) for k in sorted(set(mat.tolist()))}
tone, rough = np.clip(tone, 0.02, 1).astype(np.float32), np.clip(rough, 0.15, 0.97).astype(np.float32)


def height_to_normal_ortho(size, idx, H, P, texel_m, Nw):
    """tl.height_to_normal with the slope resolved into an orthogonal tangent frame (1.0.0.49). The library reads the
    slope along +U and along +V and writes them as the tangent and bitangent components; where an island is sheared
    (+U and +V not at right angles on the surface) that is wrong, by a different amount on each island, and broad
    painted folds drew a line along every island border (r3 to r5, the vent and the back). Here the tangent T is +U's
    direction in the surface, the bitangent B the surface direction at right angles to it on +V's side (what a
    MikkTSpace frame is), and the slope along B is solved from the two measured ones. Neighbours as the library's: the
    next texel along the row or column, if it is laid and within 3 texels in 3D."""
    n_ = len(idx)
    pos = np.full(size * size, -1, np.int64)
    pos[idx] = np.arange(n_)
    Hm = H.astype(np.float64) / 1000.0
    col = idx % size
    out = {}
    for name, step, lo_ok, hi_ok in (("u", 1, col > 0, col < size - 1), ("v", size, idx >= size, idx < size * size - size)):
        nf = np.where(hi_ok, pos[np.clip(idx + step, 0, size * size - 1)], -1)
        nb = np.where(lo_ok, pos[np.clip(idx - step, 0, size * size - 1)], -1)
        vf = np.where((nf >= 0)[:, None], P[np.maximum(nf, 0)] - P, 0.0)
        vb = np.where((nb >= 0)[:, None], P - P[np.maximum(nb, 0)], 0.0)
        df, db = np.linalg.norm(vf, axis=1), np.linalg.norm(vb, axis=1)
        f = (nf >= 0) & (df < 3 * texel_m) & (df > 0)
        b = (nb >= 0) & (db < 3 * texel_m) & (db > 0)
        hf = np.where(f, Hm[np.maximum(nf, 0)] - Hm, 0.0)
        hb = np.where(b, Hm - Hm[np.maximum(nb, 0)], 0.0)
        num = np.where(f & b, hf + hb, np.where(f, hf, np.where(b, hb, 0.0)))
        den = np.where(f & b, df + db, np.where(f, df, np.where(b, db, 1.0)))
        vec = np.where((f & b)[:, None], vf + vb, np.where(f[:, None], vf, np.where(b[:, None], vb, 0.0)))
        out[name] = (num / den, vec)
    (su, vu), (sv, vv) = out["u"], out["v"]
    n3 = Nw.astype(np.float64)
    n3 /= np.maximum(np.linalg.norm(n3, axis=1, keepdims=True), 1e-9)
    T = vu - (vu * n3).sum(1, keepdims=True) * n3
    tl_ = np.linalg.norm(T, axis=1)
    T /= np.maximum(tl_, 1e-12)[:, None]
    Bp = np.cross(n3, T)
    vvn = vv / np.maximum(np.linalg.norm(vv, axis=1, keepdims=True), 1e-12)
    cos_, sin_ = (vvn * T).sum(1), (vvn * Bp).sum(1)
    ok = (tl_ > 0) & (np.abs(sin_) > 0.25) & (np.linalg.norm(vv, axis=1) > 0)
    gB = np.where(ok, (sv - cos_ * su) / np.where(ok, np.abs(sin_), 1.0), sv)
    nrm_ = np.stack([-su, -gB, np.ones_like(su)], axis=1)
    nrm_ /= np.linalg.norm(nrm_, axis=1, keepdims=True)
    rep["normal_frame"] = dict(sheared_over_10deg=round(float((np.abs(cos_[ok]) > math.sin(math.radians(10))).mean()), 3),
                               no_frame=int((~ok).sum()))
    return nrm_.astype(np.float32)


if USE_WEAR:
    nrm = height_to_normal_ortho(SIZE, idx, H, P, (1.0 / tpm), N)
    log("normal frame", json.dumps(rep["normal_frame"]))
else:
    nrm = tl.height_to_normal(SIZE, idx, H, P, (1.0 / tpm).astype(np.float32))
tilt = tl.tilt_degrees(nrm)
step_i = tl.height_steps(SIZE, idx, H, P)
steps = {k: int((mat[step_i] == k).sum()) for k in sorted(set(mat[step_i].tolist()))} if len(step_i) else {}
steps_by_piece = {names[k]: int((piece[step_i] == k).sum()) for k in sorted(set(piece[step_i].tolist()))} if len(step_i) else {}
log("normals, height steps", len(step_i), steps, steps_by_piece, "%.0f s" % (time.time() - T0))

seen = ao > 0.3
colours = {k: DEFAULTS[k] for k in sorted(set(dye.tolist()))}
mean_tones = {k: round(float(tone[(dye == k) & seen].mean()), 3) for k in colours}
atlas = tl.Atlas(SIZE, idx, 24)
clear = atlas.clear_block(160) or tl.free_block(SIZE, idx, 160)
assert clear is not None, "no room for the see-through block"
fallback = "Cloth_Secondary" if ITEM == "suit" else "Leather_Secondary"
maps = tl.encode_maps(atlas, tone, nrm, rough, metal, dye, clear, fallback, 160, cast=cast)
prev = tl.preview_maps(atlas, tone, nrm, dye, colours, cast=cast, as_built=True)
for k, arr in maps.items():
    tl.write_png(TEX / f"{'' if OUT else 'HUM_M_'}{k}.png", arr)     # in the project, beside Body Type 1's maps
for k, arr in prev.items():
    tl.write_png(CACHE / f"preview_{k}.png", arr)
tl.write_png(CACHE / "preview_pm.png", maps["PM"])
mj = json.loads((PROJECT / "art/material.json").read_text(encoding="utf-8"))
mj.setdefault("bodies", {}).setdefault("HUM_M", {})["colors"] = colours      # Body Type 1's "colors" stay
MATJSON.write_text(json.dumps(mj, indent=2) + "\n", encoding="utf-8", newline="\n")


def stats(sel):
    return dict(texels=int(sel.sum()), tone=[round(float(x), 3) for x in np.percentile(tone[sel], (5, 50, 95))],
                rough=[round(float(x), 3) for x in np.percentile(rough[sel], (5, 50, 95))],
                tilt_deg=round(float(tilt[sel].mean()), 2), tilt_p99=round(float(np.percentile(tilt[sel], 99)), 1))


rep.update(clear_block=list(clear), paint=paint_rep, bt2_swatches=sw_rep, painted_wear=wear_rep, colours=colours, mean_tone_by_dye=mean_tones, tone_over_1_share=clipped,
           height_steps=dict(total=int(len(step_i)), by_material=steps, by_piece=steps_by_piece),
           materials={k: stats(mat == k) for k in sorted(set(mat.tolist()))},
           tpm_by_piece={nm: [round(float(v)) for v in np.percentile(tpm[piece == k], (5, 50, 95))] for k, nm in enumerate(names)},
           seconds=round(time.time() - T0))
REPORT.write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8", newline="\n")
log(json.dumps({k: rep[k] for k in ("colours", "mean_tone_by_dye", "tone_over_1_share", "height_steps", "seconds")}))
log(json.dumps(rep["materials"]))
