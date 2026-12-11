"""Hello Owlie stage 6: the maps of one item, on the stage-5 layout (after tools/texture_mosh_pit.py, whose swatch,
world-space reading, construction-line and encoding code this keeps; references/painted-textures.md).

  blender.cmd --background reference/game/workbench/hello-owlie.blend --python-exit-code 1
      --python tools/texture_hello_owlie.py -- --item=top|jacket|boots [--size=4096] [--rebake] [--out=<dir>]
  Boots only, the fur paint trial of 2026-12-11 (all off by default; see "fur paint trial" below): [--fur-swatch=<png>]
      [--fur-fibres=<inner.png|none>,<outer.png|none>] [--fur-map=ring|tri] [--fur-ao-floor=0.92] [--fur-report]

It never saves the .blend. Writes projects/<item>/art/textures/{BM,NM,PM,MSK}.png, the dye defaults into art/material.json
and projects/hello-owlie/review/stage6-texture-<item>.json; previews and caches go to
reference/game/workbench/build-hello-owlie-tex-<item>/.

Where the look comes from:
- Eight material swatches painted from the source picture by the image model (reference/game/hello-owlie/refpack/out/
  swatch-*.png, prompts beside them): pink jersey, white denim, pink faux leather, the boots' pink shell, the jacket's
  pink fleece and white panel cloth, pink rib, white fur. Each is flattened, made to tile and read in world space.
- The mascot is one drawing per patch (projects/hello-owlie/art/mascot/), laid on each patch by its place in the
  build report, in its own colours.
- The jacket's colours are by place [source]: pink sleeves with a white panel down the outer arm, a pink yoke over the
  shoulders, white body panels with small pink hearts, pink rib at the hem and cuffs, a pink collar and lining.
- Construction is drawn from the mesh: stitching along raised pieces and seams, grooves, ambient occlusion.
Channels are the same on all three items, so matching parts take a dye alike: Cloth_Primary pink cloth, Cloth_Secondary
white cloth, Cloth_Tertiary white fur (cuffs, collar trim and, since 1.0.0.6, the pom-poms: the user, "let's make the pink pom poms white like the
fur lining"), Leather_Primary pink faux leather, Leather_Secondary the sole, Leather_Tertiary
the glossy hearts, Metal_Primary steel, Metal_Tertiary the mascot's artwork (white: its own colours), Accent_Color the
printed hearts and the rips' backing. BM values reach the game as linear (references/texturing.md section 3). Every number
without a source is [mine].
"""
import json
import os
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
# HO_JACKET_PROJECT: the project the jacket's maps and stage-3 record belong to; hello-owlie-jacket-md for the Marvelous
# Designer test item, run on its own workbench copy (tools/make_hello_owlie_mdtest_workbench.py, 2026-12-07)
JPROJ = os.environ.get("HO_JACKET_PROJECT", "hello-owlie-jacket")
COLL, PROJECT = dict(top=("HO_Top", "hello-owlie-top"), jacket=("HO_Jacket", JPROJ), boots=("HO_Boots", "hello-owlie-boots"))[ITEM]
PROJECT = ROOT / "projects" / PROJECT
CACHE = ROOT / f"reference/game/workbench/build-hello-owlie-tex-{ITEM}"
SWCACHE = CACHE.parent                                          # the swatches' prepared caches, shared by the items
# --cache=<dir>: previews, AO and the wear trial's extra outputs go there instead (the 2026-12-11 wear trial: the shared
# cache is left alone). Copy ao.npy in first to reuse the bake the maps were made with.
CACHE = Path(OPT["cache"]).resolve() if "cache" in OPT else CACHE
SWATCH = ROOT / "reference/game/hello-owlie/refpack/out"
OUT = Path(OPT["out"]).resolve() if "out" in OPT else None
TEX, MATJSON = (OUT, OUT / "material.json") if OUT else (PROJECT / "art/textures", PROJECT / "art/material.json")
# Since 2026-11-30 the jacket is the second garment of the item "top, shorts and jacket" (the user: "remove the jacket as
# a underwear item and instead have a combined top and jacket and then top only"): its maps are that item's Jacket_
# set (material.json layer_suffix "_Jacket"), drawn with the TOP's dye colours, so this stage leaves that item's
# material.json alone, and the printed hearts take Leather_Primary (the top's 1.00 0.56 0.69; the jacket's own accent
# was 1.00 0.61 0.76, and the top's Accent_Color is a much lighter pink).
PRE = "Jacket_" if ITEM == "jacket" and not OUT else ""
REPORT = (OUT or ROOT / "projects/hello-owlie/review") / f"stage6-texture-{ITEM}.json"
for d in (TEX, CACHE, REPORT.parent):
    d.mkdir(parents=True, exist_ok=True)
T0 = time.time()
H0 = 0.0068
LUM = np.array([0.2126, 0.7152, 0.0722])
AO_SIZE, AO_DISTANCE, AO_SAMPLES, AO_FLOOR = 2048, 0.02, 64, 0.55
CAST = float(OPT.get("cast", 0.10))
TILE_MM = dict(knit=150.0, denim=200.0, leather=150.0, nylon=150.0, fleece=150.0, panel=150.0, rib=100.0, fur=120.0)   # [prompt]
FLAT_PX, FADE_PX, RELIEF_PX = 96, 96, 10
ART_DIR = ROOT / "projects/hello-owlie/art/mascot"
rig = bpy.data.objects["Armature"]
J = lambda n_: np.array(rig.matrix_world @ rig.data.bones[n_].head_local)

# material: swatch, dye channel, mean tone, roughness, relief (mm for one standard deviation of the swatch's fine detail)
MATS = {
    "knit":    dict(sw="knit", dye="Cloth_Primary", tone=0.90, rough=0.88, relief=0.020),
    "bag":     dict(sw="knit", dye="Accent_Color", tone=0.90, rough=0.90, relief=0.015),
    "denim":   dict(sw="denim", dye="Cloth_Secondary", tone=0.90, rough=0.88, relief=0.035),
    "leather": dict(sw="leather", dye="Leather_Primary", tone=0.90, rough=0.52, relief=0.018),
    "nylon":   dict(sw="nylon", dye="Cloth_Primary", tone=0.90, rough=0.62, relief=0.030),
    "fleece":  dict(sw="fleece", dye="Cloth_Primary", tone=0.90, rough=0.90, relief=0.022),
    "collarin": dict(sw="fleece", dye="Cloth_Primary", tone=0.90, rough=0.90, relief=0.022),      # the collar's lining: turned down, it is what shows
    "lining":  dict(sw="fleece", dye="Cloth_Primary", tone=0.74, rough=0.92, relief=0.015),
    "panel":   dict(sw="panel", dye="Cloth_Secondary", tone=0.90, rough=0.86, relief=0.020),
    "rib":     dict(sw="rib", dye="Cloth_Primary", tone=0.92, rough=0.90, relief=0.10),
    "fur":     dict(sw="fur", dye="Cloth_Tertiary", tone=0.90, rough=0.95, relief=0.07),
    "pom":     dict(sw="fur", dye="Cloth_Tertiary", tone=0.90, rough=0.95, relief=0.09),
    "shell":   dict(sw="fur", dye="Cloth_Tertiary", tone=0.92, rough=0.95, relief=0.0),
    "pshell":  dict(sw="fur", dye="Cloth_Tertiary", tone=0.92, rough=0.95, relief=0.0),
    "cord":    dict(sw=None, dye="Cloth_Primary", tone=0.9, rough=0.80, target=None),
    "rubber":  dict(sw=None, dye="Leather_Secondary", tone=0.80, rough=0.62, target=(0.83, 0.62, 0.66)),
    "gloss":   dict(sw=None, dye="Leather_Tertiary", tone=0.95, rough=0.22, target=(0.78, 0.20, 0.33)),
    "steel":   dict(sw=None, dye="Metal_Primary", tone=0.80, rough=0.32, metal=1.0, target=(0.62, 0.62, 0.64)),
    "hole":    dict(sw=None, dye="Metal_Primary", tone=0.05, rough=0.90, target=(0.62, 0.62, 0.64)),
    "fringe":  dict(sw="denim", dye="Cloth_Secondary", tone=0.97, rough=0.92, relief=0.0),
    "art":     dict(sw=None, dye="Metal_Tertiary", tone=1.0, rough=0.86, target=(1.0, 1.0, 1.0)),
}
if ITEM == "jacket":
    MATS["bag"] = dict(MATS["bag"], dye="Leather_Primary")
PIECE_MAT = {"HO_Cutoffs": "denim", "HO_Yoke": "denim", "HO_BackPockets": "denim", "HO_PocketEdges": "denim", "HO_CoinPocket": "denim",
             "HO_Fly": "denim", "HO_Loops": "denim", "HO_Belt": "leather", "HO_Garters": "leather", "HO_Buckle": "steel",
             "HO_Eyelets": "steel", "HO_GarterMetal": "steel", "HO_Hearts": "gloss", "HO_PocketBags": "bag", "HO_Fringe": "fringe",
             "HO_RipThreads": "fringe", "HO_CropTop": "knit", "HO_Mascot": "art",
             "HO_Jacket": "fleece", "HO_JacketFur": "fur", "HO_JacketMascot": "art", "HO_Zip": "steel",
             "HO_BootUpper": "nylon", "HO_BootSole": "rubber", "HO_BootFur": "fur", "HO_BootCord": "cord", "HO_PomPoms": "pom",
             "HO_BootMascot": "art"}
REGION_MAT = {("HO_Eyelets", 36): "hole", ("HO_BootUpper", 82): "lining", ("HO_Jacket", 101): "lining", ("HO_Jacket", 106): "collarin",
              ("HO_BootFur", 93): "shell", ("HO_BootFur", 94): "shell", ("HO_JacketFur", 111): "shell", ("HO_JacketFur", 112): "shell",
              ("HO_PomPoms", 95): "pshell", ("HO_PomPoms", 96): "pshell",
              ("HO_CropTop", 42): "rib", ("HO_CropTop", 43): "rib", ("HO_CropTop", 46): "rib", ("HO_CropTop", 47): "rib", ("HO_Garters", 46): "denim"}   # the top's binding and hem band; the belt-loop tab
EDGE_STITCH = {"HO_Yoke": (2.5, 4.0, 1.1, None), "HO_BackPockets": (2.5, 4.0, 1.1, None), "HO_PocketEdges": (2.5, 4.0, 1.1, None),
               "HO_CoinPocket": (2.2, 4.0, 1.0, None), "HO_Fly": (2.5, 4.0, 1.1, None), "HO_Loops": (2.0, 4.0, 1.0, None),
               "HO_Belt": (3.0, 3.4, 0.9, None), "HO_Garters": (2.2, 3.2, 0.8, None)}
EDGE_WEAR = {"denim": 0.06, "leather": 0.10}                     # new clothes: only enough to find an edge


def log(*a):
    print("OUT", *a, flush=True)


# ---------------------------------------------------------------------------------------------------- swatches
def swatch(name):
    """(h, w, 4) float32: linear RGB over the swatch's mean luminance (so its luminance averages 1), and its relief in
    standard deviations; and the swatch's mean linear colour. Flattened, then cross-faded at the edges so it tiles."""
    f = SWCACHE / f"build-hello-owlie-swatch-{name}.npz"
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
attrs = {"region": "HO_Region", "panel": "HO_Panel", "mdpiece": "HO_MDPiece"}     # HO_MDPiece: a Marvelous Designer drape's pattern piece (0 elsewhere)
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
mdpiece = np.zeros(n, np.int32)
for p, m in enumerate(meshes):
    sel = piece == p
    tpm[sel] = face_tpm(m)[face[sel]]
    region[sel] = m["region"][face[sel]]
    mdpiece[sel] = m["mdpiece"][face[sel]]
tpm = np.clip(tpm, 300, 20000)
mat = np.empty(n, "U10")
for p, name in enumerate(names):
    sel = piece == p
    mat[sel] = PIECE_MAT[name]
    for (nm_, reg), key in REGION_MAT.items():
        if nm_ == name:
            mat[sel & (region == reg)] = key


# ---------------------------------------------------------------------------------------------------- materials by place
art_layers = []                                                  # (texel indices, picture, u, v) per mascot patch
if ITEM == "jacket" and "HO_Jacket" in names:
    pj = names.index("HO_Jacket")
    BASE_J = bool(objs[pj].get("base"))                           # built on Larian's coat: band 103 and cuffs 107 are tagged
    out_ = (piece == pj) & np.isin(region, (100, 102, 103, 107) if BASE_J else (100, 102))
    # sleeves: past 3.5 cm down the arm from the shoulder joint (the layout's own split)
    arm = {}
    for s_ in ("_L", "_R"):
        arm[s_] = (J("Shoulder" + s_), J("Elbow" + s_), J("Wrist" + s_))
    side_L = P[:, 0] > 0
    # Sleeve or body: by the jacket's own weights (more than half on the arm's bones), read per texel. A test by place
    # ("down the arm and near its axis") left ragged blocks of the wrong colour round each armhole.
    oj, mj_ = objs[pj], meshes[pj]
    gname = {g.index: g.name for g in oj.vertex_groups}
    vshare = np.array([sum(g.weight for g in v.groups if any(k_ in gname[g.group] for k_ in ("Shoulder", "Elbow", "Wrist", "Finger")))
                       for v in oj.data.vertices])
    tsel = np.flatnonzero(piece == pj)
    arm_share = np.zeros(n)
    arm_share[tsel] = np.einsum("nk,nk->n", bary[tsel], vshare[mj_["lv"][mj_["tl"][btri[tsel]]]])
    # A Marvelous Designer drape (tools/create_hello_owlie_jacket_md.py) knows its pattern pieces: sleeve, cuff and band
    # are those pieces, not a guess from weights (its 50 mm smoothed weights would blur the armhole) or heights.
    md_names = json.loads(oj["md_pieces"]) if "md_pieces" in oj else None
    if md_names:
        is_md = lambda *pre: (piece == pj) & np.isin(mdpiece, [i_ for i_, nm_ in enumerate(md_names) if nm_.startswith(pre)])
        md_sleeve, md_cuff, md_band = is_md("Sleeve", "Cuff"), is_md("Cuff"), is_md("Band")
        md_collar = is_md("Collar")         # the MD jacket's stand collar is rib all round (garment review, 2026-12-07)
        arm_share = np.where(md_sleeve, 1.0, 0.0)
    # The sleeve's white panel is a band of angle round the arm. Read at each texel's own place, on a drape of 18 mm
    # triangles, that angle jumps at every fold and the panel's edge came out jagged (the MD test jacket, 2026-12-07); so
    # it is read on the cloth smoothed (40 passes over its edges, a fold's few cm evened out, the tube kept).
    Pang = P
    if md_names:
        co_s = mj_["co"].copy()
        ev_ = mj_["ev"].reshape(-1, 2) if "ev" in mj_ else np.array([[e.vertices[0], e.vertices[1]] for e in oj.data.edges])
        deg_ = np.bincount(ev_.ravel(), minlength=len(co_s)).astype(float)[:, None]
        for _ in range(40):
            acc_ = np.zeros_like(co_s)
            np.add.at(acc_, ev_[:, 0], co_s[ev_[:, 1]])
            np.add.at(acc_, ev_[:, 1], co_s[ev_[:, 0]])
            co_s = 0.5 * co_s + 0.5 * acc_ / np.maximum(deg_, 1)
        Pang = P.copy()
        Pang[tsel] = np.einsum("nk,nkj->nj", bary[tsel], co_s[mj_["lv"][mj_["tl"][btri[tsel]]]])
    # On the jacket built on Larian's coat the white runs right round the torso as one band, level at armpit height
    # (the user, 2026-11-30: "lower the white heart pattern so that it wraps aroud the torso, under the arms and around
    # the back? I don't like how it just cuts off"). Larian's shoulder weights reach down the body's sides, so below
    # that line the torso (within 17.2 cm of the middle: the sleeve's underside is further out there) is body, whatever
    # its weights. WRAP_CM is mine: the armpit is at about 140 cm.
    WRAP_CM = 139.5
    torso_low = (np.abs(P[:, 0]) < 0.172) & ((P[:, 2] + H0) * 100.0 < WRAP_CM) if BASE_J else np.zeros(n, bool)
    YOKE = np.full(n, WRAP_CM) if BASE_J else np.where(P[:, 1] > -0.012, 144.5, 146.0)   # [source: front; pack back-jacket: back]
    sleeve = np.zeros(n, bool)
    panel_arm = np.zeros(n, bool)
    cuff = np.zeros(n, bool)
    arm_s, arm_a, arm_r = np.zeros(n), np.zeros(n), np.zeros(n)   # along the arm (m), round it (rad), its radius (m)
    # Along and round each sleeve in the frame the sleeve was BUILT in (tools/create_hello_owlie_jacket.py: a tube round
    # mp_objlib.Limb's smoothed line through shoulder, elbow and wrist), so the white panel is one band of that tube.
    # Two earlier ways stepped or wavered at the elbow: the bones' two straight axes, each with its own frame ("the
    # white strips that run the length of the arm don't line up. it's broken around the elbow": the user, in game,
    # 1.0.0.2), and the mean of the sleeve's own texels (uneven, by the atlas's own densities).
    from mathutils import Vector as _Vec
    sys.path.insert(0, str(ROOT / "tools"))
    import mp_objlib as _ob
    for s_, sel_side in (("_L", side_L), ("_R", ~side_L)):
        sh, el, wr = arm[s_]
        limb = _ob.Limb(None, [_Vec(sh), _Vec(el), _Vec(wr)])
        pts_ = np.array([tuple(q) for q in limb.pts])
        cum_ = np.asarray(limb.cum)
        frames = [limb.frame(min(float(c_), limb.length - 1e-6)) for c_ in cum_]
        A_ = np.array([tuple(f[1]) for f in frames]); E1 = np.array([tuple(f[2]) for f in frames]); E2 = np.array([tuple(f[3]) for f in frames])
        mine_ = np.flatnonzero(sel_side & (arm_share > 0.5) & out_ & ~torso_low)
        Q = Pang[mine_]
        best_d, best_s, best_i, best_f = np.full(len(Q), np.inf), np.zeros(len(Q)), np.zeros(len(Q), int), np.zeros(len(Q))
        for i_ in range(len(pts_) - 1):
            seg = pts_[i_ + 1] - pts_[i_]
            L_ = float(np.linalg.norm(seg))
            f_ = np.clip(((Q - pts_[i_]) @ seg) / (L_ * L_), -3.0 if i_ == 0 else 0.0, 1.0 if i_ < len(pts_) - 2 else 3.0)
            d_ = np.linalg.norm(Q - (pts_[i_] + f_[:, None] * seg), axis=1)
            take = d_ < best_d
            best_d[take], best_s[take], best_i[take], best_f[take] = d_[take], (cum_[i_] + f_ * L_)[take], i_, np.clip(f_, 0, 1)[take]
        o_ = pts_[best_i] + best_f[:, None] * (pts_[best_i + 1] - pts_[best_i])
        lerp_ = lambda M_: M_[best_i] * (1 - best_f[:, None]) + M_[best_i + 1] * best_f[:, None]
        a_, e1_, e2_ = lerp_(A_), lerp_(E1), lerp_(E2)
        rad_ = Q - o_
        rad_ = rad_ - a_ * (rad_ * a_).sum(1)[:, None]
        phi = np.arctan2((rad_ * e2_).sum(1), (rad_ * e1_).sum(1))
        upv = np.array([0.0, 0.0, 1.0])
        upp = upv[None] - a_ * (a_ @ upv)[:, None]
        phi_up = np.arctan2((upp * e2_).sum(1), (upp * e1_).sum(1))      # the sleeve's top side in that frame
        ang_ = (phi - phi_up + math.pi) % math.tau - math.pi
        total = float(limb.length)
        is_s = np.zeros(n, bool)
        is_s[mine_] = True
        sleeve |= is_s
        cuff_ = md_cuff[mine_] if md_names else (region[mine_] == 107) if BASE_J else best_s > total - 0.080
        cuff[mine_] = cuff_
        panel_arm[mine_] = (np.abs(ang_) < math.radians(50.0)) & (best_s > 0.03) & ~cuff_
        arm_s[mine_], arm_a[mine_], arm_r[mine_] = best_s, ang_, np.linalg.norm(rad_, axis=1)
    zc = (P[:, 2] + H0) * 100.0                                   # cm above the sole
    body_ = out_ & ~sleeve
    front = P[:, 1] > -0.012
    band = (out_ & md_band) if md_names else (out_ & (region == 103)) if BASE_J else body_ & (zc < 122.3)
    if BASE_J:
        cuff |= out_ & (region == 107)
        body_ &= ~(region == 107)
    yoke = body_ & (zc > YOKE)
    white = (body_ & ~band & ~yoke) | panel_arm
    mat[out_ & (white)] = "panel"
    mat[band | cuff] = "rib"
    if md_names:
        mat[md_collar & np.isin(region, (100, 101, 102))] = "rib"
    if not BASE_J:
        mat[(piece == pj) & (region == 103)] = "fleece"
    if md_names:
        # the shawl collar turned down shows its lining: lining texels high up that face away from the body
        radial = np.stack([P[:, 0], P[:, 1] + 0.012, np.zeros(n)], 1)
        radial /= np.maximum(np.linalg.norm(radial, axis=1), 1e-9)[:, None]
        turned = (piece == pj) & (region == 101) & (zc > 138.0) & ((N * radial).sum(1) > 0.2) & ~md_collar   # the stand collar is rib inside too
        mat[turned] = "collarin"
        log("MD pieces: sleeve %d cuff %d band %d turned collar %d texels" % (md_sleeve.sum(), md_cuff.sum(), md_band.sum(), turned.sum()))
    # Small pink hearts scattered on the white. Only WHOLE hearts: the first print (1.0.0.1) was cut at every edge of a
    # panel and where the body's two ways of laying it met (the user: "you'll have half hearts or bits of them at the top
    # and bottom"). So the body is laid as one sheet round it (the angle round the body times its mean radius, by
    # height; the sheet's own join is at the open front), each heart is first measured over all its texels, and a heart
    # is printed only if its whole area lies on white cloth. None under or beside the back patch.
    ang_b = np.arctan2(P[:, 0], -(P[:, 1] - (-0.012)))            # round the body, 0 at the middle of the back
    R_BODY = 0.165
    hx = np.where(sleeve, arm_s, ang_b * R_BODY) * 1000.0
    hy = np.where(sleeve, arm_a * arm_r, P[:, 2]) * 1000.0
    CELL_H, HEART = 52.0, 17.0                                    # mm [source: about 1.5 cm hearts, 5 cm apart]
    zone = np.where(sleeve, np.where(side_L, 1, 2), 0)
    cand = np.flatnonzero((piece == pj) & (region == 100))
    eligible = (mat[cand] == "panel")
    gx, gy = np.floor(hx[cand] / CELL_H), np.floor(hy[cand] / CELL_H)
    area_t = 1.0 / tpm[cand] ** 2 * 1e6                           # mm2 a texel
    gg = np.linspace(-1.6, 1.6, 321)
    X_, Y_ = np.meshgrid(gg, gg)
    UNIT = float(((X_ * X_ + (1.15 * Y_ - np.sqrt(np.abs(X_))) ** 2) < 1.0).sum()) * (gg[1] - gg[0]) ** 2     # the heart's area, in half-sizes squared
    rj = json.loads((ROOT / "projects" / JPROJ / "review/stage3-jacket.json").read_text(encoding="utf-8"))["mascot_patch"]
    inside_all, keys_all, sizes_all = [], [], []
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            cx_, cy_ = gx + dx, gy + dy
            ox = (cx_ + 0.25 + 0.5 * tl.hash01(11, cx_, cy_)) * CELL_H
            oy = (cy_ + 0.25 + 0.5 * tl.hash01(12, cx_, cy_)) * CELL_H
            there = tl.hash01(13, cx_, cy_) < 0.8
            sz = HEART * (0.8 + 0.4 * tl.hash01(14, cx_, cy_))
            x_, y_ = (hx[cand] - ox) / (sz / 2), (hy[cand] - oy) / (sz / 2) + 0.25
            sl_ = sleeve[cand]
            x_, y_ = np.where(sl_, y_ - 0.25, x_), np.where(sl_, -x_ + 0.25, y_)      # on a sleeve the heart points to the cuff
            ins = ((x_ * x_ + (1.15 * y_ - np.sqrt(np.abs(x_))) ** 2) < 1.0) & there
            # not under or beside the back patch
            at_patch = (zone[cand] == 0) & (np.abs(ox) < rj["width_mm"] / 2 + sz) & (np.abs(oy - (rj["centre_cm"][1] * 10.0 - H0 * 1000.0)) < rj["height_mm"] / 2 + sz)
            ins &= ~at_patch
            inside_all.append(ins)
            keys_all.append((zone[cand].astype(np.int64) * 4000003 + (cx_.astype(np.int64) + 2000) * 4001 + (cy_.astype(np.int64) + 2000)))
            sizes_all.append(sz)
    K = np.concatenate([k_[i_] for k_, i_ in zip(keys_all, inside_all)])
    A_ = np.concatenate([area_t[i_] for i_ in inside_all])
    G_ = np.concatenate([(area_t * eligible)[i_] for i_ in inside_all])
    S_ = np.concatenate([s_[i_] for s_, i_ in zip(sizes_all, inside_all)])
    uk, inv = np.unique(K, return_inverse=True)
    tot, good = np.bincount(inv, A_, len(uk)), np.bincount(inv, G_, len(uk))
    size_k = np.zeros(len(uk))
    size_k[inv] = S_
    whole = (good > 0.97 * tot) & (tot > 0.90 * UNIT * (size_k / 2) ** 2)
    ok_keys = set(uk[whole].tolist())
    is_heart = np.zeros(len(cand), bool)
    for k_, i_ in zip(keys_all, inside_all):
        is_heart |= i_ & np.isin(k_, uk[whole])
    mat[cand[is_heart & eligible]] = "bag"                        # the printed hearts: the accent pink on the panel's cloth
    log("hearts", json.dumps(dict(candidates=int(len(uk)), printed_whole=int(whole.sum()))))
# The jacket's zip, painted (the user on 1.0.0.10: "Having the zipper tape and teeth as a separate object isn't working.
# it's not following the coat edge correctly and there are gaps and open space. I am thinking can we simply 'paint it
# on'?"). Its path is the jacket's own edge (stage 3's zip_path: up each front edge, out along the lapel's lower edge),
# so it cannot leave the cloth: within ZIP_TEETH mm of the edge the teeth (steel, one every ZIP_PITCH mm), from there to
# ZIP_TAPE mm the tape (the rib cloth). Sizes mine, from the source's zip: teeth about 2.5 mm, tape about 4.
ZIP_TEETH, ZIP_TAPE, ZIP_PITCH = 2.6, 6.6, 2.4
zip_sel = None
if ITEM == "jacket" and "HO_Jacket" in names and (BASE_J or md_names):
    zpath = json.loads((ROOT / "projects" / JPROJ / "review/stage3-jacket.json").read_text(encoding="utf-8")).get("zip_path")
    if zpath:
        cz = np.flatnonzero((piece == pj) & (P[:, 1] > 0.02) & (np.abs(P[:, 0]) < 0.17))
        best_d, best_s, best_side = np.full(len(cz), np.inf), np.zeros(len(cz)), np.empty(len(cz), "U1")
        Q = P[cz]
        for side_, parts in zpath.items():
            s0 = 0.0
            for key_ in ("front", "lapel"):
                if not parts.get(key_):
                    continue                                   # the MD test jacket: a stand collar, no lapel (2026-12-07)
                pts_ = np.array(parts[key_], float)
                # The user on 1.0.0.11 (a screenshot from under the lapel): "the zipper is running up the chest and not
                # the edge of the lappel". In the front view the chest under the flap has the same x and z as the flap,
                # and a 3 cm window in depth took both. So: the front edge's length stops 4 mm under the lapel's
                # corner; the lapel's length ends 6 mm short of the tip (past it the path runs onto the chest) and
                # takes only texels no more than 3.5 mm behind the flap's own face.
                if key_ == "front" and parts.get("lapel"):
                    pts_ = pts_[pts_[:, 2] <= float(parts["lapel"][0][2]) - 0.004]
                elif key_ == "lapel":
                    pts_ = pts_[:-2]
                for i_ in range(len(pts_) - 1):
                    seg = pts_[i_ + 1] - pts_[i_]
                    L_ = float(np.linalg.norm(seg))
                    if L_ < 1e-9:
                        continue
                    # Distance in the FRONT VIEW (x and z), within 3 cm of the edge in depth: the padded outside stands
                    # 8 mm and more in front of the edge's own line, so in 3D the tape's band missed the front panel
                    # and the zip showed on the lapels only.
                    seg2 = seg[[0, 2]]
                    L2 = float(seg2 @ seg2)
                    if L2 < 1e-12:
                        continue
                    f_ = np.clip(((Q[:, [0, 2]] - pts_[i_][[0, 2]]) @ seg2) / L2, 0.0, 1.0)
                    near_ = pts_[i_] + f_[:, None] * seg
                    d_ = np.linalg.norm((Q - near_)[:, [0, 2]], axis=1)
                    d_ = np.where(np.abs(Q[:, 1] - near_[:, 1]) > 0.03, np.inf, d_)
                    if key_ == "lapel":                               # only the flap's own face, at or above its edge
                        d_ = np.where(Q[:, 2] < (pts_[i_] + f_[:, None] * seg)[:, 2] - 0.001, np.inf, d_)
                        d_ = np.where(Q[:, 1] < near_[:, 1] - 0.0035, np.inf, d_)
                    take = d_ < best_d
                    best_d[take], best_s[take], best_side[take] = d_[take], (s0 + f_ * L_)[take], side_
                    s0 += L_
        if md_names:
            # The MD jacket: the distance is to the cloth's own front edge, not to the smoothed path. The user, in game
            # (2026-12-07): "The zip disappears around the bust area and then resume ... I think you mis-judged where
            # the edge is. The zipper as it goes up the collar also looks off": the path, smoothed and measured across
            # (x, z) only, drifted off the edge where it curves over the bust and up the collar's end. The edge is
            # every edge between the outside (100) and the rim (102), kept where it lies within 10 mm of the path
            # (the front opening: not the hem band's foot or the collar's top); the path still gives the length
            # along it, for the teeth.
            regf = np.zeros(len(oj.data.polygons), np.int32)
            oj.data.attributes["HO_Region"].data.foreach_get("value", regf)
            e_reg = {}
            for poly in oj.data.polygons:
                for ek in poly.edge_keys:
                    e_reg.setdefault(ek, set()).add(int(regf[poly.index]))
            Mw = np.array(oj.matrix_world)
            cw = np.array([tuple(v.co) for v in oj.data.vertices]) @ Mw[:3, :3].T + Mw[:3, 3]
            E_ = np.array([ek for ek, rs in e_reg.items() if rs >= {100, 102}])
            # each side's front edge: the shortest way along that boundary from the corner at the hem band's foot to the
            # collar's top corner (the path's two ends), so it is the front opening and nothing else (a filter by
            # distance to the path lost the edge over the bust, where the path is 10+ mm off it)
            import heapq
            segs = []
            for side_, parts in zpath.items():
                pts_ = np.array(parts["front"], float)
                # only this side's front (the shortest way once ran round the hem band to the other side, 1274 mm, where
                # the collar's end met the front edge through a gap), and gaps along the edge bridged up to 8 mm, at
                # three times their length (2026-12-07)
                sg_ = 1.0 if np.mean(pts_[:, 0]) > 0 else -1.0
                mid_ = (cw[E_[:, 0]] + cw[E_[:, 1]]) / 2
                Es_ = E_[(sg_ * mid_[:, 0] > -0.005) & (np.abs(mid_[:, 0]) < 0.10)]
                adj = {}
                for a_, b_ in Es_:
                    w_ = float(np.linalg.norm(cw[a_] - cw[b_]))
                    adj.setdefault(int(a_), []).append((int(b_), w_))
                    adj.setdefault(int(b_), []).append((int(a_), w_))
                bv = np.array(sorted(adj))
                Dv_ = np.linalg.norm(cw[bv][:, None] - cw[bv][None], axis=2)
                for i_, j_ in zip(*np.nonzero(np.triu(Dv_ < 0.008, 1))):
                    a_, b_ = int(bv[i_]), int(bv[j_])
                    if all(v_ != b_ for v_, _ in adj[a_]):
                        w_ = 3.0 * float(np.linalg.norm(cw[a_] - cw[b_]))
                        adj[a_].append((b_, w_))
                        adj[b_].append((a_, w_))
                s_, e_ = (int(bv[np.argmin(np.linalg.norm(cw[bv] - q_, axis=1))]) for q_ in (pts_[0], pts_[-1]))
                def walk_(src_, stop_):
                    dist_, prev_, heap_ = {src_: 0.0}, {}, [(0.0, src_)]
                    while heap_:
                        d0, u_ = heapq.heappop(heap_)
                        if u_ == stop_:
                            break
                        if d0 > dist_.get(u_, np.inf):
                            continue
                        for v_, w_ in adj[u_]:
                            if d0 + w_ < dist_.get(v_, np.inf):
                                dist_[v_], prev_[v_] = d0 + w_, u_
                                heapq.heappush(heap_, (d0 + w_, v_))
                    return dist_, prev_

                def back_(prev_, src_, v_):
                    c_ = [v_]
                    while c_[-1] != src_:
                        c_.append(prev_[c_[-1]])
                    return c_

                dist_, prev_ = walk_(s_, e_)
                if e_ in dist_:
                    chain = back_(prev_, s_, e_)
                    gap_ = 0.0
                else:
                    # the edge broken somewhere (where the collar's end meets the front): walk from both ends and join
                    # the two at their nearest points with a straight piece
                    dist2_, prev2_ = walk_(e_, -1)
                    r1_, r2_ = np.array(list(dist_)), np.array(list(dist2_))
                    D_ = np.linalg.norm(cw[r1_][:, None] - cw[r2_][None], axis=2)
                    i_, j_ = np.unravel_index(np.argmin(D_), D_.shape)
                    gap_ = float(D_[i_, j_])
                    chain = back_(prev2_, e_, int(r2_[j_]))[::-1] + back_(prev_, s_, int(r1_[i_]))
                segs += [(chain[k_], chain[k_ + 1]) for k_ in range(len(chain) - 1)]
                log("zip edge", side_, "%.0f mm, joined over %.1f mm" % (1000 * float(np.linalg.norm(np.diff(cw[chain], axis=0), axis=1).sum()), 1000 * gap_), "x %.0f..%.0f mm, z %.0f..%.0f mm" % (1000 * cw[chain, 0].min(), 1000 * cw[chain, 0].max(), 1000 * cw[chain, 2].min(), 1000 * cw[chain, 2].max()))
            segs = np.array(segs)
            Aa, Bb = cw[segs[:, 0]], cw[segs[:, 1]]
            ed = np.full(len(cz), np.inf)
            for a_, b_ in zip(Aa, Bb):
                sg = b_ - a_
                f_ = np.clip(((Q - a_) @ sg) / max(float(sg @ sg), 1e-12), 0, 1)
                ed = np.minimum(ed, np.linalg.norm(Q - (a_ + f_[:, None] * sg), axis=1))
            log("zip edge", json.dumps(dict(edge_segments=int(len(Aa)), texels_within_tape=int((ed < ZIP_TAPE / 1000).sum()))))
            best_d = ed
            # the length along the zip and its side, by the nearest point of each side's path in 3D
            pd_ = np.full(len(cz), np.inf)
            for side_, parts in zpath.items():
                pts_ = np.array(parts["front"], float)
                cum = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(pts_, axis=0), axis=1))])
                for i_ in range(len(pts_) - 1):
                    sg = pts_[i_ + 1] - pts_[i_]
                    L2 = max(float(sg @ sg), 1e-12)
                    f_ = np.clip(((Q - pts_[i_]) @ sg) / L2, 0, 1)
                    d3 = np.linalg.norm(Q - (pts_[i_] + f_[:, None] * sg), axis=1)
                    take = d3 < pd_
                    pd_[take], best_s[take], best_side[take] = d3[take], (cum[i_] + f_ * np.sqrt(L2))[take], side_
        dmm, smm = best_d * 1000.0, best_s * 1000.0
        teeth_zone = dmm < ZIP_TEETH
        tape_zone = (dmm >= ZIP_TEETH) & (dmm < ZIP_TAPE) & (N[cz, 1] > 0.1)
        tooth = teeth_zone & ((smm / ZIP_PITCH) % 1.0 < 0.62)
        mat[cz[teeth_zone]] = "steel"
        mat[cz[tape_zone]] = "rib"
        # The MD jacket's zip is open-ended (garment review, 2026-12-07: "an open-ended zip needs a slider on one side and
        # a pin and box at the hem"): at the foot of the path, across teeth and tape, her left side the box with the
        # slider parked on it (ZIP_BOX mm), her right the pin (ZIP_PIN mm). Plain steel, no teeth. Sizes mine.
        stop = np.zeros(len(cz), bool)
        if md_names:
            ZIP_BOX, ZIP_PIN = 26.0, 10.0
            stop = (dmm < ZIP_TAPE) & (((best_side == "L") & (smm < ZIP_BOX)) | ((best_side == "R") & (smm < ZIP_PIN)))
            mat[cz[stop]] = "steel"
            teeth_zone &= ~stop
            tape_zone &= ~stop
            tooth &= ~stop
        zip_sel = dict(teeth=cz[tooth], gaps=cz[teeth_zone & ~tooth], tape=cz[tape_zone], tape_d=dmm[tape_zone], tooth_s=smm[tooth], tooth_d=dmm[tooth])
        log("zip painted", json.dumps(dict(teeth_texels=int(tooth.sum()), gap_texels=int((teeth_zone & ~tooth).sum()), tape_texels=int(tape_zone.sum()))))
ART_AT = []
rep_dir = ROOT / "projects"
if ITEM == "top" and "HO_Mascot" in names:
    r_ = json.loads((ROOT / "projects/hello-owlie-top/review/stage3-crop-top.json").read_text(encoding="utf-8"))["mascot_patch"]
    ART_AT.append(("HO_Mascot", r_, np.array([1.0, 0, 0]), r_["centre_cm"][0] / 100.0, None))
if ITEM == "jacket" and "HO_JacketMascot" in names:
    r_ = json.loads((ROOT / "projects" / JPROJ / "review/stage3-jacket.json").read_text(encoding="utf-8"))["mascot_patch"]
    ART_AT.append(("HO_JacketMascot", r_, np.array([-1.0, 0, 0]), r_["centre_cm"][0] / 100.0, None))
if ITEM == "boots" and "HO_BootMascot" in names:
    r_ = json.loads((ROOT / "projects/hello-owlie-boots/review/stage3-boots.json").read_text(encoding="utf-8"))["mascot_patch"]
    for sg in (1, -1):
        ART_AT.append(("HO_BootMascot", r_, np.array([1.0, 0, 0]), sg * r_["centre_cm"][0] / 100.0, sg))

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
        tgt = np.array(M["target"]) if M["target"] is not None else None
    if tgt is not None and (M["dye"] not in target or key in ("denim", "knit", "fleece", "nylon", "leather", "panel", "fur")):
        target[M["dye"]] = (np.asarray(tgt, np.float64), key)
log("materials", {k: int((mat == k).sum()) for k in sorted(set(mat.tolist()))}, "%.0f s" % (time.time() - T0))


# ---------------------------------------------------------------------------------------------------- fur: fibres and shells
# The fur reads as fibres, not as a cast surface: on the roll itself, streaks of light and dark along the pile and a
# little relief; on the two see-through shells round it, fibres drawn into the alpha (more gaps on the outer shell), so
# the outline is soft. The pile hangs: fibres run downward, a little askew. All numbers [mine].
streak = tl.fbm(mm * np.array([1 / 1.0, 1 / 1.0, 1 / 10.0]), 1.0, 3, seed=21).astype(np.float32)
clump = tl.fbm(mm / 9.0, 1.0, 2, seed=22).astype(np.float32)
for key in ("fur", "pom"):
    f_ = np.flatnonzero(mat == key)
    if len(f_):
        tone[f_] *= (1 + 0.05 * streak[f_] + 0.03 * clump[f_])
        H[f_] += 0.07 * streak[f_] + 0.10 * clump[f_]
for key, cut_by_tag in (("shell", {93: -0.25, 94: 0.08, 111: -0.25, 112: 0.08}), ("pshell", {95: -0.25, 96: 0.08})):
    f_ = np.flatnonzero(mat == key)
    if len(f_):
        thr = np.zeros(len(f_), np.float32)
        for t_, v_ in cut_by_tag.items():
            thr[region[f_] == t_] = v_
        fib = tl.fbm(mm[f_] * np.array([1 / 0.9, 1 / 0.9, 1 / 12.0]), 1.0, 2, seed=23).astype(np.float32) + 0.35 * clump[f_]
        alpha[f_] = (fib > thr).astype(np.float32)
        tone[f_] *= 1 + 0.08 * streak[f_]
        dye[f_] = MATS[key]["dye"]

# ---------------------------------------------------------------------------------------------------- fur paint trial
# The boots only, opt-in (2026-12-11: the user, of the "styrofoam" cuff, "do an image model paint on it instead"; the
# mesh stays as shipped). With none of these options the maps are byte-identical to the ones before (sha256).
#   --fur-swatch=<png>        an image-model fur swatch for the roll, the pom-pom cores and the shells' colour (its tone,
#                             cast, default dye and a small relief); the code-drawn streak and clump are dropped
#   --fur-tile-mm=120         the swatch's frame as asked in its prompt
#   --fur-fibres=<inner.png>,<outer.png>   painted fibre tiles keyed off green (tools/hello_owlie_fur_paint.py prep:
#                             RGB the fibre value, A its cover) for the inner and outer shells' alpha and tone
#   --fur-fibre-px-mm=0.0781  the tiles' mm a pixel (as painted: an 8 cm frame in 1024 px)
#   --fur-map=ring|tri        the cuff read in its own frame (round the ring x round the roll's section, the pile running
#                             from the mouth over the top and down the outside) or from three sides as before
#   --fur-tone=0.94 --fur-relief=0.03 (mm, one std of the swatch's 0.7-6 mm band) --fur-shell-tone=0.94
#   --fur-ao-floor=0.8        the fur's baked-AO floor (0.8 as before: 0.8 + 0.2 AO)
# Every number is [mine].
FUR_TRIAL = ITEM == "boots" and any(k_ in OPT for k_ in ("fur-swatch", "fur-fibres"))
fur_trial_rep = None
if FUR_TRIAL:
    sys.path.insert(0, str(ROOT / "tools"))
    import hello_owlie_fur_paint as fp
    rpath = lambda s_: Path(s_) if Path(s_).is_absolute() else ROOT / s_
    FT_TONE, FT_SHELL_TONE = float(OPT.get("fur-tone", 0.94)), float(OPT.get("fur-shell-tone", 0.94))
    FT_RELIEF, FT_MAP = float(OPT.get("fur-relief", 0.03)), OPT.get("fur-map", "ring")
    ft_all = np.flatnonzero(np.isin(mat, ("fur", "pom", "shell", "pshell")))
    fur_trial_rep = dict(map=FT_MAP, tone=FT_TONE, shell_tone=FT_SHELL_TONE, relief_mm=FT_RELIEF)
    # where each fur texel reads its tiles: ring (cuff) or three sides (pom-poms, and the cuff with --fur-map=tri)
    pcuff = names.index("HO_BootFur") if "HO_BootFur" in names else -1
    cuff_ = (piece == pcuff) & np.isin(mat, ("fur", "shell"))
    ring_phi, ring_th = np.zeros(n), np.zeros(n)                  # angle round the ring, angle round the section (rad)
    if FT_MAP == "ring" and cuff_.any():
        rings = {}
        for sg_ in (1, -1):
            sel_ = np.flatnonzero(cuff_ & (np.sign(P[:, 0]) == sg_))
            phi_, th_, R_, hh_ = fp.ring_coords(P[sel_], region[sel_] == 90)
            ring_phi[sel_], ring_th[sel_] = phi_, th_
            rings["L" if sg_ > 0 else "R"] = dict(ring_radius_mm=round(R_ * 1000, 1), section_half_height_mm=round(hh_ * 1000, 1),
                                                   theta_deg_p1_p99=[round(float(x), 1) for x in np.degrees(np.percentile(th_, (1, 99)))])
        fur_trial_rep["rings"] = rings
        R_mm = float(np.mean([r_["ring_radius_mm"] for r_ in rings.values()]))
        r0_mm = float(np.mean([r_["section_half_height_mm"] for r_ in rings.values()]))

    def ring_read(img, px_mm, sel_, offset=(0.0, 0.0)):
        """img (rows from the bottom) at the cuff texels sel_: across the image is round the ring (a whole number of
        tiles round it, so it closes), down the image is round the section from the mouth over the top and down the
        outside (theta increasing), so the pile hangs on the outside face."""
        w_mm = img.shape[1] * px_mm
        k_ = max(1, int(round(2 * math.pi * R_mm / w_mm)))
        x_ = (ring_phi[sel_] + math.pi) / (2 * math.pi) * k_ * img.shape[1] + offset[0]
        y_ = -(ring_th[sel_] * r0_mm) / px_mm + offset[1]
        return tl.bilinear(img, x_, y_), k_

    # the swatch: flattened and made to tile as swatch() does; then a texel-wide box to keep sub-texel fibres from
    # aliasing, and relief from its 0.7-6 mm band only (tufts, not single fibres: the old 7 deg mean tilt read as grit)
    if "fur-swatch" in OPT:
        sw_src = rpath(OPT["fur-swatch"])
        TILE_MM["fur_trial"] = float(OPT.get("fur-tile-mm", 120.0))
        rgb_ = tl.lin(tl.load_png(sw_src)[..., :3]).astype(np.float32)
        mean_ = rgb_.reshape(-1, 3).mean(0)
        rgb_ = rgb_ / np.maximum(tl.box_blur(rgb_, FLAT_PX), 1e-4) * mean_
        sw_px_mm = TILE_MM["fur_trial"] / rgb_.shape[1]
        l_ = rgb_ @ LUM.astype(np.float32)
        hgt_ = tl.box_blur(l_[..., None], max(1, round(0.35 / sw_px_mm)))[..., 0] - tl.box_blur(l_[..., None], round(3.0 / sw_px_mm))[..., 0]
        hgt_ = np.clip(hgt_ / max(float(hgt_.std()), 1e-6), -3, 3)
        rgb_ = tl.box_blur(rgb_, max(1, round(0.18 / sw_px_mm)))
        img_ = np.concatenate([rgb_ / float(mean_ @ LUM), hgt_[..., None]], 2)
        for axis in (0, 1):                                       # cross-fade the last FADE_PX into the first (as swatch())
            n_ = img_.shape[axis]
            w_ = np.linspace(0, 1, FADE_PX, dtype=np.float32).reshape((-1, 1, 1) if axis == 0 else (1, -1, 1))
            head_, tail_ = np.take(img_, range(FADE_PX), axis), np.take(img_, range(n_ - FADE_PX, n_), axis)
            img_ = np.concatenate([w_ * head_ + (1 - w_) * tail_, np.take(img_, range(FADE_PX, n_ - FADE_PX), axis)], axis)
        img_ = img_.astype(np.float32)
        s_all = np.zeros((n, 4), np.float32)
        tri_ = np.setdiff1d(ft_all, np.flatnonzero(cuff_)) if FT_MAP == "ring" else ft_all
        if len(tri_):
            s_all[tri_] = triplanar(img_, mm[tri_], N[tri_], img_.shape[1] * sw_px_mm, img_.shape[1])
        if FT_MAP == "ring":
            cs_ = np.flatnonzero(cuff_)
            s_all[cs_], k_sw = ring_read(img_, sw_px_mm, cs_)
            fur_trial_rep["swatch_tiles_round_ring"] = k_sw
        rel_ = np.clip(s_all[ft_all, :3], 0, None)
        l_rel = rel_ @ LUM.astype(np.float32)
        chroma_ = mean_ / float(mean_ @ LUM)
        cast[ft_all] = np.clip(rel_ / np.maximum(l_rel, 1e-4)[:, None] / chroma_, 1 - CAST, 1 + CAST)
        is_shell = np.isin(mat[ft_all], ("shell", "pshell"))
        tone[ft_all] = np.where(is_shell, FT_SHELL_TONE, FT_TONE) * l_rel
        H[ft_all] = np.where(is_shell, 0.0, FT_RELIEF * s_all[ft_all, 3])
        rough[ft_all] = 0.95 + 0.02 * np.clip(-s_all[ft_all, 3], -1, 1) * ~is_shell
        target["Cloth_Tertiary"] = (np.asarray(mean_, np.float64), "fur")
        fur_trial_rep["swatch"] = dict(file=str(sw_src.relative_to(ROOT)) if sw_src.is_relative_to(ROOT) else str(sw_src),
                                       tile_mm=TILE_MM["fur_trial"], mean_linear=[round(float(x), 4) for x in mean_],
                                       relief_band_mm=[0.7, 6.0], prefilter_mm=round(2 * max(1, round(0.18 / sw_px_mm)) * sw_px_mm + sw_px_mm, 2))
    # the fibres: painted tiles keyed to cover; cover blurred about a texel; under clear texels the fibre colour
    if "fur-fibres" in OPT:
        # "none" for a shell: wholly clear (it draws nothing and casts no shadow; the mesh is unchanged)
        f_in, f_out = (None if s_ == "none" else rpath(s_) for s_ in OPT["fur-fibres"].split(","))
        fpx = float(OPT.get("fur-fibre-px-mm", 0.0781))
        tex_px = 0.36 / fpx
        fur_trial_rep["fibres"] = dict(inner=str(f_in.relative_to(ROOT)) if f_in else "none", outer=str(f_out.relative_to(ROOT)) if f_out else "none", px_mm=fpx)
        for tile_path, tags_, offs_ in ((f_in, (93, 95), (0.0, 0.0)), (f_out, (94, 96), (311.0, 177.0))):
            if tile_path is None:
                alpha[np.isin(mat, ("shell", "pshell")) & np.isin(region, tags_)] = 0.0
                continue
            t_img = tl.load_png(tile_path).astype(np.float32)          # RGB the fibre value, A the cover; rows from the bottom
            r_b = max(1, int(round(tex_px / 2 - 0.5)))
            t_img = tl.box_blur(t_img, r_b)
            for tag_ in tags_:
                sel_ = np.flatnonzero(np.isin(mat, ("shell", "pshell")) & (region == tag_))
                if not len(sel_):
                    continue
                on_ring = cuff_[sel_] if FT_MAP == "ring" else np.zeros(len(sel_), bool)
                got = np.zeros((len(sel_), 4), np.float32)
                if on_ring.any():
                    got[on_ring], k_f = ring_read(t_img, fpx, sel_[on_ring], offs_)
                    fur_trial_rep["fibres"][f"tiles_round_ring_{tag_}"] = k_f
                if (~on_ring).any():
                    got[~on_ring] = triplanar(t_img, mm[sel_[~on_ring]] + np.array(offs_[:1] * 3) * fpx, N[sel_[~on_ring]],
                                              t_img.shape[1] * fpx, t_img.shape[1])
                alpha[sel_] = np.clip(got[:, 3], 0, 1)
                vmean = float(np.median(got[got[:, 3] > 0.5, 0])) if (got[:, 3] > 0.5).any() else 1.0
                tone[sel_] *= np.clip(got[:, 0] / max(vmean, 1e-3), 0.90, 1.05)
            fur_trial_rep["fibres"][f"blur_px_{tags_[0]}"] = r_b

# ---------------------------------------------------------------------------------------------------- the jacket's quilting and seams
if ITEM == "jacket" and "HO_Jacket" in names:
    # the white panels are quilted in diamonds [source]: a soft pillow between stitched lines 48 mm apart
    q_ = np.flatnonzero(np.isin(mat, ("panel", "bag")) & (piece == pj) & (region == 100))
    QUILT, Q_DEEP = 48.0, 0.9
    da = np.abs(((hx[q_] + hy[q_]) / math.sqrt(2) / QUILT + 0.5) % 1.0 - 0.5) * QUILT
    db = np.abs(((hx[q_] - hy[q_]) / math.sqrt(2) / QUILT + 0.5) % 1.0 - 0.5) * QUILT
    dq = np.minimum(da, db)
    H[q_] += Q_DEEP * (1 - np.exp(-(dq / 7.0) ** 2)) - Q_DEEP * 0.6
    tone[q_] *= 1 - 0.10 * np.exp(-(dq / 1.2) ** 2)
    # seams where the colours meet: a groove and a row of stitches either side
    def seam(sel_, d_, s_):
        th, hole = tl.stitch(np.abs(d_), s_, 2.6, 3.4, 0.8)
        tone[sel_] = tone[sel_] * (1 - 0.6 * th) + np.minimum(1.0, tone[sel_] * 1.15) * 0.6 * th
        tone[sel_] *= 1 - 0.35 * hole
        H[sel_] += 0.18 * th - 0.15 * hole - 0.45 * np.exp(-(d_ / 0.9) ** 2)
    bod = np.flatnonzero(body_ & (piece == pj) & (region == 100))
    for line_cm in (None, 122.3):
        zl = YOKE[bod] if line_cm is None else np.full(len(bod), line_cm)
        seam(bod, (zc[bod] - zl) * 10.0, hx[bod])
    slv = np.flatnonzero(sleeve)
    seam(slv, (np.abs(arm_a[slv]) - math.radians(50.0)) * arm_r[slv] * 1000.0, arm_s[slv] * 1000.0)
    log("quilting", json.dumps(dict(texels=int(len(q_)), pitch_mm=QUILT, deep_mm=Q_DEEP)))
    if zip_sel is not None:                                       # the painted zip's relief: rounded teeth, dark between them, a stitched tape
        zs = zip_sel
        along = np.abs((zs["tooth_s"] / ZIP_PITCH) % 1.0 / 0.62 - 0.5) * 2          # 0 at a tooth's middle, 1 at its end
        H[zs["teeth"]] += 0.55 * np.sqrt(np.clip(1 - along ** 2, 0, 1)) * np.clip(1.2 - zs["tooth_d"] / ZIP_TEETH, 0.3, 1.0)
        tone[zs["teeth"]] *= 1.0
        H[zs["gaps"]] -= 0.25
        tone[zs["gaps"]] *= 0.35
        tone[zs["tape"]] *= 0.90
        H[zs["tape"]] += 0.12 - 0.35 * np.exp(-((zs["tape_d"] - ZIP_TAPE) / 0.6) ** 2) - 0.2 * np.exp(-((zs["tape_d"] - (ZIP_TAPE - 1.2)) / 0.35) ** 2)

# ---------------------------------------------------------------------------------------------------- the mascot's artwork
art_used = {}
BORDER = np.array([0.105, 0.045, 0.020], np.float32)              # the patch's rim and anything outside the drawing: its dark brown border
for name, r_, right, cx, sg in ART_AT:
    p_ = names.index(name)
    e = np.flatnonzero((piece == p_) & ((P[:, 0] > 0) == (sg > 0) if sg else True))
    img = tl.load_png(ROOT / r_["art"])                           # rows from the bottom
    x0, y0, x1, y1 = r_["art_crop_px"]
    hgt = img.shape[0]
    u = ((P[e] @ right) - cx * right[0]) / (r_["width_mm"] / 1000.0) + 0.5
    v = ((r_["centre_cm"][1] / 100.0 - H0) + r_["height_mm"] / 2000.0 - P[e, 2]) / (r_["height_mm"] / 1000.0)   # 0 at the top
    px = x0 + u * (x1 - x0) - 0.5
    py = (hgt - 1) - (y0 + v * (y1 - y0) - 0.5)
    rgba = tl.bilinear(img.astype(np.float32), px, py, wrap=False)
    rgb = tl.lin(np.clip(rgba[:, :3], 0, 1)).astype(np.float32)
    a_ = np.clip(rgba[:, 3], 0, 1)[:, None] * ((u > 0) & (u < 1) & (v > 0) & (v < 1))[:, None]
    face_ = region[e] == 50
    col = np.where(face_[:, None], rgb * a_ + BORDER[None] * (1 - a_), BORDER[None])
    cast[e] = np.clip(col, 0, 1)
    tone[e] = 1.0
    dye[e] = "Metal_Tertiary"
    lum = col @ LUM.astype(np.float32)
    H[e] = 0.10 * (np.sqrt(np.clip(lum, 0, 1)) - 0.45) + 0.03 * fine[e]          # embroidery: the stitches' own light and dark as relief
    rough[e] = 0.86
    target["Metal_Tertiary"] = (np.array([1.0, 1.0, 1.0]), "art")
    art_used[f"{name}{'' if not sg else ('_L' if sg > 0 else '_R')}"] = dict(file=r_["art"], texels=int(len(e)), covered=round(float((a_[face_] > 0.5).mean()), 3))
log("mascot art", json.dumps(art_used))
# the cord takes the pink cloth's own colour
if "Cloth_Primary" not in target and (mat == "cord").any():
    target["Cloth_Primary"] = (np.asarray(swatch("nylon")[1], np.float64), "cord")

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


stitch_mark = np.zeros(n, bool)                                  # the stitches' texels (the wear trial's flat guide render)


def sew(sel, d, s, offset, pitch, width, thread, groove=0.0):
    """A row of stitches at `offset` mm either side of a line, on the texels sel."""
    th, hole = tl.stitch(d, s, offset, pitch, width)
    stitch_mark[sel[th > 0.35]] = True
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
    edge = sharp_lines(o, m) if key in EDGE_WEAR and name not in ("HO_Cutoffs", "HO_CropTop", "HO_BootUpper") else []
    if edge:
        d, s = near(edge, sel, 8.0)
        if name in EDGE_STITCH:
            off, pitch, width, thread = EDGE_STITCH[name]
            sew(sel, d, s, off, pitch, width, thread)
        w = np.exp(-(np.where(np.isfinite(d), d, 99.0) / 1.1) ** 2) * (0.6 + 0.4 * np.clip(grain[sel] + 0.5, 0, 1))
        tone[sel] *= 1 + EDGE_WEAR[key] * w
        rough[sel] += 0.08 * w
        lines_drawn[name] = dict(edges=len(edge), length_m=round(float(sum(np.linalg.norm(np.diff(c, axis=0), axis=1).sum() for c in edge)), 2))
    seams = []
    if name == "HO_Cutoffs":                                     # panel seams, the waistband's lower edge and its top
        reg, pan = m["region"], m["panel"]
        k = np.where(reg == 4, 900, np.where(np.isin(reg, (1, 2, 3)), pan * 10 + (reg == 1), -1))
        seams = border_lines(m, k, np.flatnonzero(k >= 0))
        thread, rows = None, (3.0, 4.0, 1.1)
    elif name == "HO_CropTop":                                   # side and shoulder seams: front from back
        ctr = np.add.reduceat(m["co"][m["lv"]], m["ls"]) / m["lt"][:, None]
        main = np.flatnonzero(np.isin(m["region"], (40, 42, 43)))
        seams = border_lines(m, (ctr[:, 1] > -0.012).astype(np.int32), main)
        thread, rows = None, (2.5, 3.6, 0.8)
    elif name == "HO_BootUpper":                                 # where the upper's parts are sewn: its UV seams
        mk = dict(m, region=np.where(m["region"] == 82, 82, 80))
        edges = tl.edge_kinds(mk, np.flatnonzero(m["region"] != 82), tl.edge_seams(o))
        seams = tl.lines_of(mk, edges, lambda kind, r1, r2, mid, d: kind == "seam")
        seams = [c for c in seams if np.linalg.norm(np.diff(c, axis=0), axis=1).sum() > 0.03]
        thread, rows = None, (2.6, 3.4, 0.9)
    # Off since 1.0.0.20 (--collar-stitching turns it on). In game it had gaps and differed side to side (the user:
    # "the stitching on the collar isn't consistent. there are gaps and isn't symmetrical on both sides... We can drop
    # this if you feel it will be problematic"): the rim comes out as 27 separate lines, each with its own stitch phase,
    # on a layout of 290 islands that is not the same on both sides, though the mesh is.
    if name == "HO_Jacket" and objs[p].get("base") and "--collar-stitching" in ARGS:
        # A row of stitching round the collar's and lapels' edges (the user on 1.0.0.18: "add some light stitching
        # around the edges of the collar so it doesn't look so plain"): 5 mm in from where the outside meets the
        # underside, above 144 cm (the collar and the lapels; the fronts below have the zip). Only on the pink cloth,
        # so the painted zip's tape along each lapel's lower edge keeps its own look. Light: no groove.
        ctr = np.add.reduceat(m["co"][m["lv"]], m["ls"]) / m["lt"][:, None]
        high = np.flatnonzero((ctr[:, 2] + H0 > 1.44) & np.isin(m["region"], (100, 101)))
        collar = border_lines(m, np.where(m["region"] == 101, 101, 100), high)
        if collar:
            # Only on the faces that ARE the collar's and lapels' edge: the outside faces at the rim and their
            # neighbours. By distance alone the chest under each lapel's tip took the stitches too (the flap's edge
            # hovers a few mm over it): the layered-part lesson of the painted zip, again.
            import bmesh as _bmesh
            _bm = _bmesh.new()
            _bm.from_mesh(objs[p].data)
            _bm.faces.ensure_lookup_table()
            _rg = _bm.faces.layers.int["HO_Region"]
            ring = set()
            for e_ in _bm.edges:
                fs_ = e_.link_faces
                if len(fs_) == 2 and {fs_[0][_rg], fs_[1][_rg]} == {100, 101} and (e_.verts[0].co.z + e_.verts[1].co.z) / 2 + H0 > 1.44:
                    ring.update(f_.index for f_ in fs_ if f_[_rg] == 100)
            ring |= {g_.index for i_ in list(ring) for e_ in _bm.faces[i_].edges for g_ in e_.link_faces if g_[_rg] == 100}
            _bm.free()
            sel_c = sel[np.isin(face[sel], np.fromiter(ring, int))]
            d, s = near(collar, sel_c, 8.0)
            sew(sel_c, d, s, 5.0, 3.2, 0.8, None)
            lines_drawn[name + " collar stitching"] = dict(lines=len(collar), length_m=round(float(sum(np.linalg.norm(np.diff(c, axis=0), axis=1).sum() for c in collar)), 2))
    if seams:
        d, s = near(seams, sel, 8.0)
        sew(sel, d, s, *rows, thread, groove=0.30)
        lines_drawn[name + " seams"] = dict(lines=len(seams), length_m=round(float(sum(np.linalg.norm(np.diff(c, axis=0), axis=1).sum() for c in seams)), 2))
if ITEM == "jacket" and "HO_Jacket" in names:
    # The MD jacket's stand collar: rib wales straight up from the neckline seam, spaced along the collar, and a stitched
    # seam where it is sewn on. Read in world space the rib "fans and crosses" on the curved band, and the collar faded
    # into the body with no seam (garment review of 1.0.0.28, 2026-12-07). Along the collar: the angle round a vertical
    # axis through the neck (0 at the centre back, the open front at +-pi) times the band's mean radius. Pitch [mine].
    if md_names and "Collar" in md_names:
        cs_ = np.flatnonzero(md_collar & (mat == "rib") & np.isin(region, (100, 101, 102)))     # outside, inside and fold: rib folded double
        zs_ = globals().get("zip_sel")
        if zs_:
            cs_ = np.setdiff1d(cs_, np.concatenate([zs_["tape"], zs_["teeth"], zs_["gaps"]]))
        yc_ = (P[cs_, 1].min() + P[cs_, 1].max()) / 2
        r_ = float(np.median(np.hypot(P[cs_, 0], P[cs_, 1] - yc_)))
        s_ = np.arctan2(P[cs_, 0], -(P[cs_, 1] - yc_)) * r_ * 1000.0
        WALE = 3.0
        c_ = np.cos(2 * math.pi * s_ / WALE).astype(np.float32)
        tone[cs_] = float(np.mean(tone[cs_])) * (1 + 0.12 * c_) * (1 + 0.03 * fine[cs_])
        H[cs_] = MATS["rib"]["relief"] * c_
        cast[cs_] = cast[cs_].mean(0)
        m_j = meshes[pj]
        ci_ = md_names.index("Collar")
        f100 = np.flatnonzero(m_j["region"] == 100)
        neck_seam = border_lines(m_j, np.where(m_j["mdpiece"] == ci_, 1, 0).astype(np.int32), f100)
        if neck_seam:
            sel_ = np.flatnonzero((piece == pj) & (region == 100) & (mat != "steel"))
            d_, s2_ = near(neck_seam, sel_, 8.0)
            sew(sel_, d_, s2_, 2.6, 3.4, 0.8, None, groove=0.30)
            lines_drawn["HO_Jacket collar seam"] = dict(lines=len(neck_seam), length_m=round(float(sum(
                np.linalg.norm(np.diff(c, axis=0), axis=1).sum() for c in neck_seam)), 2))
        log("md collar rib", json.dumps(dict(texels=int(len(cs_)), radius_mm=round(r_ * 1000, 1), wale_mm=WALE)))
log("lines", json.dumps(lines_drawn), "%.0f s" % (time.time() - T0))

# ---------------------------------------------------------------------------------------------------- the maker's badge
# Pressed into the belt's back, beside the centre loop, black on black (shared/badge/README.md; the user, 2026-11-29: "put
# the maker's badge on the belt on the backside. as always, make it discreet"): sunk, matte, a touch darker, in the belt's
# own dye. Its patch of the belt was moved to free room at 10 texels a mm (tools/uv_hello_owlie.py --badge; the move is in
# the stage-5 report). The leather, stitching and wear are read by place in the world, so they run on across the patch;
# only the lettering needs the patch's own coordinates: each texel goes back through the move onto the belt's straight
# island, whose axes are along and across the belt. It reads towards the workbench's -X at the back (mirror-handed).
BADGE_ART, BADGE_PX = ROOT / "shared/badge/badge-natural20.png", 40.0      # 57 x 23.5 mm at 40 px a mm
BADGE_ = dict(press=0.17, rough=0.14, darker=0.14)               # a pale pink belt: lighter than on black leather [mine]
badge_rep = None
badge_ink = np.zeros(n, bool)                                    # the lettering's texels (kept out of the wear trial)
UVREP = json.loads((ROOT / f"projects/hello-owlie/review/stage5-uv-{ITEM}.json").read_text(encoding="utf-8"))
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
    badge_ink[pb[(ink > 0.05) | (deep > 0.05)]] = True
    H[pb] -= (BADGE_["press"] * deep).astype(np.float32)
    rough[pb] += BADGE_["rough"] * ink
    tone[pb] *= 1 - BADGE_["darker"] * ink
    badge_rep = dict(BADGE_, texels=int(len(pb)), reading_corr=round(float(abs(rd)), 3), up_corr=round(float(abs(upc)), 3),
                     letters_texels=int((ink > 0.5).sum()), px_per_mm=round(float(np.median(tpm[pb])) / 1000, 2),
                     span_mm=[round(float(np.ptp(X)), 1), round(float(np.ptp(Y)), 1)])
log("badge", json.dumps(badge_rep) if badge_rep else "none: no \"badge\" in the stage-5 report (run tools/uv_hello_owlie.py --item=top --badge --save)")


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



card_stats = {"HO_Fringe": cards("HO_Fringe", "HO_Cutoffs", 1.5, 1.0, 0.08, (0.25, 1.0), 31)}
log("cards", json.dumps(card_stats))
DEFAULT_MATERIAL = dict(shader="CHAR_BASE_AlphaTest_2S", normal_encoding="bg3-ag", mask_slots=[], colors={})

# ---------------------------------------------------------------------------------------------------- painted wear trial
# The jacket only, opt-in (2026-12-11, the user approved a trial at LIGHT wear; references/painted-textures.md sections 2
# and 6, the Harlequin lessons of 2026-12-11 in the handbook). --wear-prep writes what tools/render_hello_owlie_wear.py
# renders from (a flat feature albedo and a group mask, in the atlas); --wear=<dir> reads the paintings in <dir> back:
# lit ones as relief, flat ones as tone and roughness. Groups (the outside cloth only, region 100): 1 the pink fleece,
# 2 the white quilted panels (with the printed hearts), 3 the rib (cuffs, hem band, collar). Left out: the zip (teeth,
# gaps, tape and stop), the mascot patch, the lining. The hearts take relief (the print puckers with its cloth) but no
# tone, so the print stays exact. The code-drawn relief (quilting, seams, zip, wales) stays in H; the painted relief goes
# into its own height field and its slopes are added to the code-drawn normals, so a texel with no painted relief keeps
# its normal exactly. Every number below is [mine].
WEAR_DIR = OPT.get("wear")
WEAR_PREP = "wear-prep" in OPT
wear_rep, H_wear = None, None
if ITEM == "jacket" and (WEAR_DIR or WEAR_PREP):
    zipm = np.zeros(n, bool)
    if zip_sel is not None:
        for k_ in ("teeth", "gaps", "tape"):
            zipm[zip_sel[k_]] = True
    zipm |= (piece == pj) & (mat == "steel")
    out100 = (piece == pj) & (region == 100)
    wgrp = np.zeros(n, np.int8)
    wgrp[out100 & (mat == "fleece")] = 1
    wgrp[out100 & np.isin(mat, ("panel", "bag"))] = 2
    wgrp[out100 & (mat == "rib")] = 3
    wgrp[zipm] = 0
    qline = np.zeros(n, bool)
    qline[q_[dq < 1.5]] = True
    # mm from each texel of the jacket to where its outside meets the rim or the lining (a turned edge: the front opening,
    # the hem band's foot, the cuffs' ends, the collar's top); 1e3 beyond 40 mm
    mJ = meshes[pj]
    f100 = np.flatnonzero(mJ["region"] == 100)
    ekJ = tl.edge_kinds(mJ, faces=np.flatnonzero(np.isin(mJ["region"], (100, 101, 102))))
    turn_lines = tl.lines_of(mJ, ekJ, lambda kind, r1, r2, mid, d: kind == "border" and 100 in (r1, r2))
    free_lines = tl.lines_of(mJ, tl.edge_kinds(mJ, faces=f100), lambda kind, r1, r2, mid, d: kind == "free")
    edge_mm = np.full(n, 1e3, np.float32)
    selJ = np.flatnonzero(piece == pj)
    if turn_lines:
        d_, _, _ = tl.kd_near(tl.line_samples(turn_lines, 0.001), P[selJ], 0.04)
        edge_mm[selJ] = np.where(np.isfinite(d_), d_ * 1000.0, 1e3)
    log("wear groups", json.dumps(dict(fleece=int((wgrp == 1).sum()), panel=int((wgrp == 2).sum()), rib=int((wgrp == 3).sum()),
                                       zip=int(zipm.sum()), turned_edge_lines=len(turn_lines), free_lines_of_outside=len(free_lines))))

if ITEM == "jacket" and WEAR_DIR:
    import hello_owlie_wear as hw
    WDIR_ = Path(WEAR_DIR) if Path(WEAR_DIR).is_absolute() else ROOT / WEAR_DIR
    TV_ = ("torso_front", "torso_back", "torso_left", "torso_right")
    AV_ = ("arm_l_front", "arm_l_back", "arm_r_front", "arm_r_back")
    CODE_ = {1: (1, 0, 0), 2: (0, 1, 0), 3: (0, 0, 1)}
    GNAME = {1: "fleece", 2: "panel", 3: "rib"}
    # the sleeves are read from the arm views past the armhole and from the torso views at it: a ramp along the arm
    slv_s = np.where(sleeve, arm_s, 0.0)

    def handover(view, ts_):
        on_sleeve = sleeve[ts_]
        if view.startswith("arm_"):
            side_ok = (P[ts_, 0] > 0) if view.startswith("arm_l") else (P[ts_, 0] < 0)
            return on_sleeve * side_ok * tl.smoothstep(0.02, 0.08, slv_s[ts_])
        return np.where(on_sleeve, 1 - tl.smoothstep(0.02, 0.08, slv_s[ts_]), 1.0)
    # relief: group: (smooth mm, broad mm, depth p95 mm, crease darkening (k, floor), fade from a turned edge (mm: none,
    # all)). Smoothing near the texel spacing keeps a crease's shape (the BT1 bodysuit lesson: smooth to the texel
    # density, not past it); the panels' 3 mm because the front painting's quilting grooves sit up to about 5 mm off the
    # drawn ones (tile shifts p90 18 px on the panel), and a sharper read-back would draw a second line beside each.
    W_RELIEF = {1: (float(OPT.get("fleece-smooth", 1.8)), float(OPT.get("fleece-broad", 60.0)), float(OPT.get("fleece-depth", 0.8)), (0.6, 0.85), (8.0, 18.0)),
                2: (float(OPT.get("panel-smooth", 3.0)), 60.0, float(OPT.get("panel-depth", 0.4)), (0.5, 0.88), (8.0, 18.0)),
                3: (1.5, 40.0, float(OPT.get("rib-depth", 0.3)), (0.5, 0.88), (4.0, 10.0))}
    # tone: group: (amplitude on the log ratio, roughness change a log unit (paler = rubbed = smoother), clip of the
    # factor). LIGHT wear: the white held to 0.94-1.04 (the brief's starting limit)
    W_TONE = {1: (float(OPT.get("fleece-amp", 0.6)), 0.10, (0.93, 1.05)),
              2: (float(OPT.get("panel-amp", 0.5)), 0.08, (0.94, 1.04)),
              3: (0.5, 0.08, (0.93, 1.05))}
    # the tone read-back's band (smooth, broad mm); the fleece's broad can be cut (--fleece-tone-broad) so only the nap's
    # fine variation stays, not blotches a few cm across (2026-12-11, "could read as blotchy")
    W_TONE_BAND = {1: (0.5, float(OPT.get("fleece-tone-broad", 120.0))), 2: (0.5, 120.0), 3: (0.5, 120.0)}
    # scales each group's crease darkening k (1: the light trial's) and its floor
    W_CREASE = {1: float(OPT.get("fleece-crease-k", 1.0)), 2: float(OPT.get("panel-crease-k", 1.0)), 3: float(OPT.get("rib-crease-k", 1.0))}
    W_CREASE_LO = {1: float(OPT.get("fleece-crease-floor", 0.85)), 2: float(OPT.get("panel-crease-floor", 0.88)),
                   3: float(OPT.get("rib-crease-floor", 0.88))}
    # 2026-12-11 fixes, defaults off so the first trial's maps can be remade: fill the outlier test's small holes
    # (--wear-fill=<mm>), fade texels seen only edge-on (--wear-graze=lo,hi on the summed view weight)
    W_FILL = float(OPT.get("wear-fill", 0.0))
    # spots left out of the lit read-back (--wear-blank=group:x,y,z,radius_mm,ramp_mm[;...], metres for the centre): a
    # smear one view's soft painted shading made, 2026-12-11; the spot keeps the code-drawn surface, faded over the ramp
    W_BLANK = []
    for b_ in [b_ for b_ in OPT.get("wear-blank", "").split(";") if b_]:
        gname_, nums_ = b_.split(":")
        x_, y_, z_, r_b, ramp_b = (float(v_) for v_ in nums_.split(","))
        W_BLANK.append((gname_, np.array([x_, y_, z_]), r_b, ramp_b))
    # the lit read-back's outlier ramp on |log ratio - broad mean| (--lit-outlier=lo,hi; 0.5,0.9 = the first trial's). At
    # 0.5 it cut the dark cores of the deepest painted creases (their log ratio reaches -0.5 to -1 in a lit render), and
    # each cut left a raised island ringed by its crease: the pinched dimple at her right elbow
    W_LIT_OUT = tuple(float(v_) for v_ in OPT.get("lit-outlier", "0.5,0.9").split(","))
    W_GRAZE = tuple(float(v_) for v_ in OPT["wear-graze"].split(",")) if "wear-graze" in OPT else None
    H_wear = np.zeros(n, np.float32)
    tone_f = np.ones(n, np.float32)
    wear_tone = np.ones(n, np.float32)          # crease darkening x flat tone: the whole change of tone the wear makes
    wear_rep = dict(folder=str(WDIR_.relative_to(ROOT)) if WDIR_.is_relative_to(ROOT) else str(WDIR_), relief={}, tone={})
    for g, (sm, broad_mm, depth, (k_, lo_), fade) in W_RELIEF.items():
        ts_ = np.flatnonzero(wgrp == g)
        keep_ = {} if "wear-debug" in OPT else None
        band, wsum, r_ = hw.read(P, N, ts_, WDIR_, CODE_[g], TV_ + AV_, "lit", sm, broad_mm, handover, keep=keep_,
                                 fill_mm=W_FILL, grazing=W_GRAZE, outlier=W_LIT_OUT)
        if keep_ is not None:
            np.savez_compressed(CACHE / f"wear_debug_{GNAME[g]}.npz", ts=ts_, band=band, wsum=wsum, edge_mm=edge_mm[ts_],
                                P=P[ts_].astype(np.float32), N=N[ts_].astype(np.float32),
                                **{f"{v}__{k}": a for v, d in keep_.items() for k, a in d.items()})
        band = band * tl.smoothstep(*fade, edge_mm[ts_])
        for (bg_, bc_, br_, bramp_) in W_BLANK:
            if bg_ == GNAME[g]:
                band = band * tl.smoothstep(br_, br_ + bramp_, np.linalg.norm(P[ts_] - bc_, axis=1) * 1000.0)
        painted = np.abs(band) > 1e-6
        if not painted.any():
            continue
        scale = depth / max(float(np.percentile(np.abs(band[painted]), 95)), 1e-6)
        # the white quilted strip down each sleeve (panel texels on the sleeves) can take less than the body panels
        # (--panel-sleeve-scale): at the body panels' 1.55 mm it read lumpy (2026-12-11)
        sscale_ = np.where(sleeve[ts_], float(OPT.get("panel-sleeve-scale", 1.0)), 1.0) if g == 2 else 1.0
        H_wear[ts_] = (scale * band * sscale_).astype(np.float32)
        lo_ = W_CREASE_LO[g]
        crease_ = np.clip(np.exp(W_CREASE[g] * k_ * np.minimum(band, 0)), lo_, 1.0)
        tone[ts_] *= np.where(mat[ts_] == "bag", 1.0, crease_).astype(np.float32)     # the printed hearts' colour stays exact
        wear_tone[ts_] *= np.where(mat[ts_] == "bag", 1.0, crease_).astype(np.float32)
        r_.update(texels_per_mm_p50=round(float(np.median(tpm[ts_])) / 1000, 2), smooth_mm=sm, broad_mm=broad_mm, edge_fade_mm=list(fade),
                  depth_p95_mm=depth, mm_per_log=round(scale, 3), crease_k=round(W_CREASE[g] * k_, 3), crease_floor=lo_,
                  crease_tone_p01_1_5=[round(float(v_), 3) for v_ in np.percentile(crease_[mat[ts_] != "bag"], (0.1, 1, 5))], height_p5_50_95_mm=[round(float(v_), 3) for v_ in np.percentile(scale * band[painted], (5, 50, 95))])
        wear_rep["relief"][GNAME[g]] = r_
        log("wear relief", GNAME[g], json.dumps({k: v for k, v in r_.items() if k != "views"}), "%.0f s" % (time.time() - T0))
    for g, (amp, ramp, clip_) in W_TONE.items():
        ts_ = np.flatnonzero(wgrp == g)
        band, wsum, r_ = hw.read(P, N, ts_, WDIR_, CODE_[g], TV_ + AV_, "flat", *W_TONE_BAND[g], handover)
        band = band * tl.smoothstep(0.5, 2.0, edge_mm[ts_])
        f_ = np.clip(np.exp(amp * band), *clip_).astype(np.float32)
        f_ = np.where(mat[ts_] == "bag", 1.0, f_).astype(np.float32)     # the printed hearts stay exact
        tone[ts_] *= f_
        tone_f[ts_] = f_
        wear_tone[ts_] *= f_
        rough[ts_] -= (ramp * np.log(f_) / max(amp, 1e-6)).astype(np.float32)
        r_.update(amp=amp, clip=list(clip_), tone_factor_p1_5_50_95_99=[round(float(v_), 3) for v_ in np.percentile(f_, (1, 5, 50, 95, 99))])
        wear_rep["tone"][GNAME[g]] = r_
        log("wear tone", GNAME[g], json.dumps({k: v for k, v in r_.items() if k != "views"}), "%.0f s" % (time.time() - T0))
    wear_rep["wear_tone_p1_p99_by_material"] = {k: [round(float(v_), 3) for v_ in np.percentile(wear_tone[(mat == k) & (wgrp > 0)], (1, 99))]
                                                for k in ("fleece", "panel", "bag", "rib")}
    np.savez_compressed(CACHE / "wear_fields.npz", H_wear=H_wear, tone_f=tone_f, wear_tone=wear_tone)

# ---------------------------------------------------------------------------------------------------- painted wear: shorts, top, boots
# The jacket's method on the other two items, opt-in (2026-12-11, the user after the jacket's 1.0.0.33: "go ahead with the
# shorts, boots and top wear"; LIGHT wear). --wear-prep writes the guide atlases for tools/render_hello_owlie_wear_items.py,
# --wear=<dir> reads its paintings back. Groups: top 1 the shorts' white denim (outside only: not the waist facing, the hem
# lip or the rips' lips), 2 the crop top's knit (its outside), 3 its binding and hem band (rib), 4 the belt and garter
# straps' faux leather (tone only, from the shorts' flat paintings; the badge's lettering and 1-4 mm round it stay
# exact); boots 1 the padded shell (HO_BootUpper's outside, not its seam strip, turned top or inside). Everything else
# (metal, hearts, eyelets, pocket bags, fringe, rip threads, mascots, fur, pom-poms, cord, sole) is left out and keeps
# its texels exactly. The boots are exact mirrors (vertex for vertex, 0.0 mm): the paintings show her left boot, and the
# right boot's texels are read at their mirrored place. Per-group overrides: --<group>-depth, -smooth, -broad,
# -crease-k, -crease-floor, -amp, -tone-broad, -clip=lo,hi, -fade=a,b. Every number is [mine].
if ITEM in ("top", "boots") and (WEAR_DIR or WEAR_PREP):
    assert OUT is not None, "the wear trial writes only with --out (never into art/)"
    if ITEM == "top":
        SHORTS = ("HO_Cutoffs", "HO_Yoke", "HO_BackPockets", "HO_PocketEdges", "HO_CoinPocket", "HO_Fly", "HO_Loops")
        # group: (name, mask code, {piece: regions or None for all}, lit views or None, flat views,
        #         relief (smooth, broad, depth p95, (crease k, floor), fade mm) or None, tone (amp, rough a log unit, clip, broad, fade))
        SV_ = ("shorts_front", "shorts_back", "shorts_left", "shorts_right")
        TPV_ = ("top_front", "top_back")
        WGROUPS = {1: ("denim", (1, 0, 0), {**{p_: None for p_ in SHORTS}, "HO_Cutoffs": (1, 2, 3)}, SV_, SV_,
                       (1.8, 40.0, 0.75, (0.5, 0.93), (2.0, 6.0)), (0.5, 0.08, (0.95, 1.03), 30.0, (0.5, 2.0))),
                   2: ("knit", (0, 1, 0), {"HO_CropTop": (40,)}, TPV_, TPV_,
                       (2.5, 30.0, 0.5, (1.8, 0.88), (3.0, 8.0)), (0.5, 0.08, (0.93, 1.04), 30.0, (0.5, 2.0))),
                   3: ("rib", (0, 0, 1), {"HO_CropTop": (42, 43)}, TPV_, TPV_,
                       (0.8, 15.0, 0.3, (0.5, 0.90), (0.5, 2.0)), (0.5, 0.08, (0.93, 1.04), 30.0, (0.5, 2.0))),
                   4: ("leather", (1, 1, 0), {"HO_Belt": None, "HO_Garters": (40, 41)}, None, SV_,
                       None, (0.5, 0.10, (0.92, 1.04), 30.0, (0.5, 2.0)))}
    else:
        BV_ = ("boot_front", "boot_back", "boot_outer", "boot_inner")
        WGROUPS = {1: ("nylon", (1, 0, 0), {"HO_BootUpper": (80,)}, BV_, BV_,
                       (3.0, 50.0, 1.2, (0.6, 0.88), (3.0, 8.0)), (0.5, 0.08, (0.92, 1.04), 30.0, (0.5, 2.0)))}
    pair_ = lambda s_: tuple(float(v_) for v_ in s_.split(","))           # noqa: E731
    for g_, (gn_, code_, parts_, lv_, fv_, rel_, ton_) in list(WGROUPS.items()):
        if rel_ is not None:
            sm_, br_, dp_, (ck_, cf_), fd_ = rel_
            rel_ = (float(OPT.get(f"{gn_}-smooth", sm_)), float(OPT.get(f"{gn_}-broad", br_)), float(OPT.get(f"{gn_}-depth", dp_)),
                    (float(OPT.get(f"{gn_}-crease-k", ck_)), float(OPT.get(f"{gn_}-crease-floor", cf_))),
                    pair_(OPT[f"{gn_}-fade"]) if f"{gn_}-fade" in OPT else fd_)
        am_, rr_, cl_, tb_, tf_ = ton_
        ton_ = (float(OPT.get(f"{gn_}-amp", am_)), rr_, pair_(OPT[f"{gn_}-clip"]) if f"{gn_}-clip" in OPT else cl_,
                float(OPT.get(f"{gn_}-tone-broad", tb_)), tf_)
        WGROUPS[g_] = (gn_, code_, parts_, lv_, fv_, rel_, ton_)
    wgrp = np.zeros(n, np.int8)
    edge_mm = np.full(n, 1e3, np.float32)                        # mm to the group's own outline on its piece (turned edges, rips, borders)
    for g_, (gn_, code_, parts_, *_r) in WGROUPS.items():
        for pn_, regs_ in parts_.items():
            if pn_ not in names:
                continue
            p_ = names.index(pn_)
            m_ = meshes[p_]
            fin_ = np.ones(len(m_["ls"]), bool) if regs_ is None else np.isin(m_["region"], regs_)
            tin_ = (piece == p_) & (np.ones(n, bool) if regs_ is None else np.isin(region, regs_)) & np.isin(mat, ("denim", "knit", "rib", "leather", "nylon"))
            wgrp[tin_] = g_
            lines_ = border_lines(m_, fin_.astype(np.int32), np.arange(len(fin_))) if not fin_.all() else []
            lines_ += tl.lines_of(m_, tl.edge_kinds(m_, faces=np.flatnonzero(fin_)), lambda kind, r1, r2, mid, d: kind == "free")
            ts0_ = np.flatnonzero(tin_)
            if lines_ and len(ts0_):
                d_, _, _ = tl.kd_near(tl.line_samples(lines_, 0.001), P[ts0_], 0.04)
                edge_mm[ts0_] = np.minimum(edge_mm[ts0_], np.where(np.isfinite(d_), d_ * 1000.0, 1e3))
    # the badge's lettering: out, with a ramp from 1 to 4 mm round it
    badge_keep = np.ones(n, np.float32)
    if badge_ink.any():
        lt_ = np.flatnonzero(wgrp == 4)
        pb_ = P[badge_ink]
        k_b = len(pb_)
        d_, _, _ = tl.kd_near((pb_, np.zeros(k_b), np.zeros((k_b, 3)), np.zeros(k_b, np.int64), np.zeros(k_b, np.int64)), P[lt_], 0.01)
        badge_keep[lt_] = tl.smoothstep(1.0, 4.0, np.where(np.isfinite(d_), d_ * 1000.0, 1e3))
        wgrp[badge_ink] = 0
    # the shorts under and beside the belt, garters and hearts: the painted field fades out over 3-9 mm toward them (cut
    # off at the strap's own edge, the raised band beside a garter ended in a step that shaded as a groove; 2026-12-11)
    strap_keep = np.ones(n, np.float32)
    if ITEM == "top":
        on_ = np.flatnonzero(np.isin(piece, [names.index(p_) for p_ in ("HO_Belt", "HO_Garters", "HO_GarterMetal", "HO_Hearts", "HO_Buckle")
                                             if p_ in names]))[::3]
        sh_ = np.flatnonzero(wgrp == 1)
        if len(on_) and len(sh_):
            k_o = len(on_)
            d_, _, _ = tl.kd_near((P[on_], np.zeros(k_o), np.zeros((k_o, 3)), np.zeros(k_o, np.int64), np.zeros(k_o, np.int64)), P[sh_], 0.012)
            strap_keep[sh_] = tl.smoothstep(*pair_(OPT.get("wear-strap-fade", "3,9")), np.where(np.isfinite(d_), d_ * 1000.0, 1e3))
    # the boots: each texel read at her left boot's place
    Pw, Nw = P, N
    if ITEM == "boots":
        flip_ = P[:, 0] < 0
        Pw, Nw = P.copy(), N.copy()
        Pw[flip_, 0] *= -1
        Nw[flip_, 0] *= -1
    log("wear groups", json.dumps({gn_: int((wgrp == g_).sum()) for g_, (gn_, *_r) in WGROUPS.items()}), "badge lettering texels", int(badge_ink.sum()))

if ITEM in ("top", "boots") and WEAR_DIR:
    sys.path.insert(0, str(ROOT / "tools"))
    import hello_owlie_wear as hw
    WDIR_ = Path(WEAR_DIR) if Path(WEAR_DIR).is_absolute() else ROOT / WEAR_DIR
    W_LIT_OUT = pair_(OPT.get("lit-outlier", "1.0,1.6"))            # the jacket's fix from the start
    W_GRAZE = pair_(OPT.get("wear-graze", "0.08,0.25"))
    W_MARGIN = float(OPT.get("wear-margin", 2.0))                   # mm off the garters and belt (hw.read margin_mm)
    H_wear = np.zeros(n, np.float32)
    tone_f = np.ones(n, np.float32)
    wear_tone = np.ones(n, np.float32)
    wear_rep = dict(folder=str(WDIR_.relative_to(ROOT)) if WDIR_.is_relative_to(ROOT) else str(WDIR_), relief={}, tone={},
                    lit_outlier=list(W_LIT_OUT), graze=list(W_GRAZE), margin_mm=W_MARGIN)
    for g_, (gn_, code_, parts_, lv_, fv_, rel_, ton_) in WGROUPS.items():
        ts_ = np.flatnonzero(wgrp == g_)
        if rel_ is not None and lv_:
            sm, broad_mm, depth, (k_, lo_), fade = rel_
            keep_ = {} if "wear-debug" in OPT else None
            band, wsum, r_ = hw.read(Pw, Nw, ts_, WDIR_, code_, lv_, "lit", sm, broad_mm, None, keep=keep_, grazing=W_GRAZE, outlier=W_LIT_OUT,
                                     margin_mm=W_MARGIN)
            if keep_ is not None:
                np.savez_compressed(CACHE / f"wear_debug_{gn_}.npz", ts=ts_, band=band, wsum=wsum, edge_mm=edge_mm[ts_],
                                    P=Pw[ts_].astype(np.float32), N=Nw[ts_].astype(np.float32),
                                    **{f"{v}__{k}": a for v, d in keep_.items() for k, a in d.items()})
            band = band * tl.smoothstep(*fade, edge_mm[ts_]) * strap_keep[ts_]
            painted = np.abs(band) > 1e-6
            if painted.any():
                scale = depth / max(float(np.percentile(np.abs(band[painted]), 95)), 1e-6)
                H_wear[ts_] = (scale * band).astype(np.float32)
                crease_ = np.clip(np.exp(k_ * np.minimum(band, 0)), lo_, 1.0).astype(np.float32)
                tone[ts_] *= crease_
                wear_tone[ts_] *= crease_
                r_.update(texels_per_mm_p50=round(float(np.median(tpm[ts_])) / 1000, 2), smooth_mm=sm, broad_mm=broad_mm, edge_fade_mm=list(fade),
                          depth_p95_mm=depth, mm_per_log=round(scale, 3), crease_k=k_, crease_floor=lo_,
                          crease_tone_p01_1_5=[round(float(v_), 3) for v_ in np.percentile(crease_, (0.1, 1, 5))],
                          height_p5_50_95_mm=[round(float(v_), 3) for v_ in np.percentile(scale * band[painted], (5, 50, 95))])
                wear_rep["relief"][gn_] = r_
                log("wear relief", gn_, json.dumps({k: v for k, v in r_.items() if k != "views"}), "%.0f s" % (time.time() - T0))
        amp, ramp, clip_, tbroad, tfade = ton_
        band, wsum, r_ = hw.read(Pw, Nw, ts_, WDIR_, code_, fv_, "flat", 0.5, tbroad, None, segments="wear-no-segments" not in OPT,
                                 margin_mm=W_MARGIN)
        # the code-drawn stitches keep their own tone (the flat paintings redrew some dashes a little off ours)
        band = band * tl.smoothstep(*tfade, edge_mm[ts_]) * badge_keep[ts_] * strap_keep[ts_] * ~stitch_mark[ts_]
        f_ = np.clip(np.exp(amp * band), *clip_).astype(np.float32)
        tone[ts_] *= f_
        tone_f[ts_] = f_
        wear_tone[ts_] *= f_
        rough[ts_] -= (ramp * np.log(f_) / max(amp, 1e-6)).astype(np.float32)
        r_.update(amp=amp, clip=list(clip_), broad_mm=tbroad, tone_factor_p1_5_50_95_99=[round(float(v_), 3) for v_ in np.percentile(f_, (1, 5, 50, 95, 99))])
        wear_rep["tone"][gn_] = r_
        log("wear tone", gn_, json.dumps({k: v for k, v in r_.items() if k != "views"}), "%.0f s" % (time.time() - T0))
    wear_rep["wear_tone_p1_p99_by_group"] = {gn_: [round(float(v_), 3) for v_ in np.percentile(wear_tone[wgrp == g_], (1, 99))]
                                             for g_, (gn_, *_r) in WGROUPS.items() if (wgrp == g_).any()}
    np.savez_compressed(CACHE / "wear_fields.npz", H_wear=H_wear, tone_f=tone_f, wear_tone=wear_tone, wgrp=wgrp)

# ---------------------------------------------------------------------------------------------------- shade, encode
shade = AO_FLOOR + (1 - AO_FLOOR) * ao
flat = np.isin(mat, ("fringe", "art", "shell", "pshell", "fur", "pom"))    # fur under its own shells is not in shadow
is_metal = np.isin(mat, ("steel",))                    # their grime is already in (aged_metal)
tone *= np.where(flat, 0.8 + 0.2 * ao, np.where(is_metal, 1.0, shade))
if FUR_TRIAL and "fur-ao-floor" in OPT:
    # the trial: the fur's own layers less apart in tone (the AO bake counts the shells as occluders, so the roll read
    # darker than the inner shell and that darker than the outer one: bright cut-outs over a grey ground)
    fl_ = float(OPT["fur-ao-floor"])
    ff_ = np.isin(mat, ("shell", "pshell", "fur", "pom"))
    tone[ff_] *= ((fl_ + (1 - fl_) * ao[ff_]) / (0.8 + 0.2 * ao[ff_])).astype(np.float32)
rough += 0.10 * (1 - ao)
# the top's turned cut edge: 1.8 mm of cloth seen edge-on. Left at the cloth's tone it caught the light as a pale line
# along every armhole and the neck (first textured renders, 2026-11-29): it is the shaded inside of a cut.
turned = (mat == "knit") & (region == 41)
tone[turned] *= 0.7
rough[turned] = 0.97
tl.check_finite(tone=tone, rough=rough, H=H, cast=cast)
clipped = {k: round(float((tone[mat == k] > 1).mean()), 4) for k in sorted(set(mat.tolist()))}
tone, rough = np.clip(tone, 0.02, 1).astype(np.float32), np.clip(rough, 0.15, 0.97).astype(np.float32)
nrm = tl.height_to_normal(SIZE, idx, H, P, (1.0 / tpm).astype(np.float32))
steps = len(tl.height_steps(SIZE, idx, H, P))
if H_wear is not None:
    # the painted relief's slopes in an orthogonal tangent frame (the Harlequin 1.0.0.49 lesson), added to the code-drawn
    # normals' slopes; where the painted field is flat the normal is left exactly as it was
    sw_, frame_ = hw.height_to_normal_ortho(SIZE, idx, H_wear, P, (1.0 / tpm), N)
    has_ = np.abs(sw_).sum(1) > 0
    sb_ = nrm[:, :2].astype(np.float64) / np.maximum(nrm[:, 2:3].astype(np.float64), 1e-6)
    nn_ = np.concatenate([sb_ + sw_, np.ones((n, 1))], 1)
    nn_ /= np.linalg.norm(nn_, axis=1, keepdims=True)
    nrm = np.where(has_[:, None], nn_, nrm).astype(np.float32)
    st_all = tl.height_steps(SIZE, idx, H + H_wear, P)
    st_w = tl.height_steps(SIZE, idx, H_wear, P)
    wear_rep["normal_frame"] = frame_
    st_b = tl.height_steps(SIZE, idx, H, P)
    wear_rep["height_steps"] = dict(before=steps, after=int(len(st_all)), painted_field_alone=int(len(st_w)),
                                    painted_field_alone_near_1mm=int(len(tl.height_steps(SIZE, idx, H_wear, P, near_mm=1.0))),
                                    painted_field_alone_slope_half=int(len(tl.height_steps(SIZE, idx, H_wear, P, max_slope=0.5))),
                                    painted_slope_deg_p99_max=[round(float(v_), 1) for v_ in np.degrees(np.arctan(np.percentile(np.linalg.norm(sw_[has_], axis=1), (99, 100))))],
                                    before_by_material={k: int((mat[st_b] == k).sum()) for k in sorted(set(mat[st_b].tolist()))},
                                    after_by_material={k: int((mat[st_all] == k).sum()) for k in sorted(set(mat[st_all].tolist()))})
    wear_rep["relief_p95_mm_by_material"] = {k: round(float(np.percentile(np.abs(H_wear[(mat == k) & (H_wear != 0)]), 95)), 3)
                                             for k in sorted(set(mat.tolist())) if ((mat == k) & (H_wear != 0)).sum() > 100}
    wear_rep["tone_factor_p1_p99_by_material"] = {k: [round(float(v_), 3) for v_ in np.percentile(tone_f[(mat == k) & (wgrp > 0)], (1, 99))]
                                                  for k in sorted(set(mat.tolist())) if ((mat == k) & (wgrp > 0)).sum() > 100}
    log("wear", json.dumps({k: wear_rep[k] for k in ("height_steps", "relief_p95_mm_by_material", "tone_factor_p1_p99_by_material", "normal_frame")}))
tilt = tl.tilt_degrees(nrm)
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
if "colours-from" in OPT:
    # the wear trial: the dye colours of another run's report, so its previews compare like for like (worn tone would
    # move the solve; in game the jacket takes the item's shared colours from material.json either way)
    colours = json.loads(Path(OPT["colours-from"]).read_text(encoding="utf-8"))["colours"]
undyed = sorted(set(dye.tolist()) - set(colours))
assert not undyed, undyed

atlas = tl.Atlas(SIZE, idx, 24)
clear = atlas.clear_block(160) or tl.free_block(SIZE, idx, 160)
assert clear is not None, "no room for the see-through block"
maps = tl.encode_maps(atlas, tone, nrm, rough, metal, dye, clear, "Leather_Primary", 160, alpha=alpha, cast=cast)
prev = tl.preview_maps(atlas, tone, nrm, dye, colours, alpha=alpha, cast=cast, as_built=True)
for k, arr in maps.items():
    tl.write_png(TEX / f"{PRE}{k}.png", arr)
for k, arr in prev.items():
    tl.write_png(CACHE / f"preview_{k}.png", arr)
tl.write_png(CACHE / "preview_pm.png", maps["PM"])

mj = json.loads((PROJECT / "art/material.json").read_text(encoding="utf-8")) if (PROJECT / "art/material.json").exists() else dict(DEFAULT_MATERIAL)
mj["colors"] = colours
if not PRE:
    MATJSON.write_text(json.dumps(mj, indent=2) + "\n", encoding="utf-8", newline="\n")


def stats(sel):
    return dict(texels=int(sel.sum()), tone=[round(float(x), 3) for x in np.percentile(tone[sel], (5, 50, 95))],
                rough=[round(float(x), 3) for x in np.percentile(rough[sel], (5, 50, 95))],
                tilt_deg=round(float(tilt[sel].mean()), 2), tilt_p99=round(float(np.percentile(tilt[sel], 99)), 1))


rep = dict(item=ITEM, size=SIZE, texels=n, fill=round(n / SIZE ** 2, 3), clear_block=list(clear), cast=CAST, 
           swatches={k: dict(file=f"reference/game/hello-owlie/refpack/out/swatch-{k}.png", tile_mm=v) for k, v in TILE_MM.items()},
           mascot_art=art_used, colours=colours, solved=solved, tone_over_1_share=clipped, height_steps=steps, lines=lines_drawn, cards=card_stats, badge=badge_rep,
           materials={k: stats(mat == k) for k in sorted(set(mat.tolist()))}, seconds=round(time.time() - T0))
if wear_rep is not None:
    rep["painted_wear"] = wear_rep
if ITEM == "boots" and (FUR_TRIAL or "fur-report" in OPT):
    # the fur's alpha as stored (8 bit): clear / graded / solid and the share opaque at a 0.5 cut, per shell; and the fur
    # texels as a mask in the atlas (gutters included, as the maps fill them) for the texel-by-texel comparison
    q8 = np.round(np.clip(alpha, 0, 1) * 255)
    shares = {}
    for nm_, tag_ in (("cuff_inner_93", 93), ("cuff_outer_94", 94), ("pom_inner_95", 95), ("pom_outer_96", 96)):
        s_ = np.isin(mat, ("shell", "pshell")) & (region == tag_)
        if s_.any():
            shares[nm_] = dict(texels=int(s_.sum()), clear=round(float((q8[s_] == 0).mean()) * 100, 1),
                               graded=round(float(((q8[s_] > 0) & (q8[s_] < 255)).mean()) * 100, 1),
                               solid=round(float((q8[s_] == 255).mean()) * 100, 1),
                               opaque_at_cut={str(c_): round(float((alpha[s_] > c_).mean()) * 100, 1) for c_ in (0.3, 0.5, 0.7)})
    fmask = np.isin(mat, ("fur", "pom", "shell", "pshell")).astype(np.float32)
    tl.write_png(CACHE / "fur_mask.png", atlas.full(np.stack([fmask] * 3 + [np.ones(n, np.float32)], 1), (0, 0, 0, 1)))
    rep["fur_paint_trial"] = dict(fur_trial_rep or {}, alpha_shares_percent=shares, fur_mask=str(CACHE / "fur_mask.png"))
    log("fur trial", json.dumps(rep["fur_paint_trial"]))
REPORT.write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8", newline="\n")
log(json.dumps({k: rep[k] for k in ("colours", "tone_over_1_share", "height_steps", "seconds")}))
if ITEM == "jacket" and WEAR_PREP:
    # what the wear renders are made from: a flat albedo with every real feature in its own flat tone (the Harlequin
    # 1.0.0.51 brief lesson: on one flat colour the model draws what it cannot see), and the groups' mask
    FLAT_TONE = dict(fleece=0.90, panel=0.90, bag=0.90, rib=0.80, lining=0.70, collarin=0.90, steel=0.62, art=1.0)
    keys_, inv_ = np.unique(mat, return_inverse=True)
    tone_fl = np.array([FLAT_TONE.get(k, 0.9) for k in keys_], np.float32)[inv_]
    tone_fl[qline] *= 0.84                                        # the quilting's stitched lines
    if zip_sel is not None:
        tone_fl[zip_sel["gaps"]] = 0.25
        tone_fl[zip_sel["tape"]] = 0.72
    cast_fl = np.ones((n, 3), np.float32)
    cast_fl[mat == "art"] = cast[mat == "art"]
    prev_fl = tl.preview_maps(atlas, tone_fl, nrm, dye, colours, alpha=alpha, cast=cast_fl, as_built=True)
    tl.write_png(CACHE / "preview_flat.png", prev_fl["albedo"])
    gim = np.zeros((n, 4), np.float32)
    gim[:, 3] = 1
    for g_, c_ in {1: (1, 0, 0), 2: (0, 1, 0), 3: (0, 0, 1)}.items():
        gim[wgrp == g_, :3] = c_
    tl.write_png(CACHE / "preview_group.png", atlas.full(gim, (0, 0, 0, 1)))
    np.savez_compressed(CACHE / "wear_features.npz", idx=idx, wgrp=wgrp, qline=qline, heart=(mat == "bag"), zip=zipm, art=(mat == "art"),
                        mat=mat)
    log("wear prep", CACHE)
if ITEM in ("top", "boots") and WEAR_PREP:
    # every real feature its own flat tone (the Harlequin 1.0.0.51 lesson): each pocket, the yoke, fly, loops and
    # waistband a different white; the stitching, the badge's letters and the boot's seam strip darker
    FLAT_TONE = dict(denim=0.90, knit=0.90, rib=0.80, leather=0.90, steel=0.62, hole=0.05, gloss=0.95, bag=0.90, fringe=0.97,
                     art=1.0, nylon=0.90, lining=0.70, rubber=0.80, fur=0.90, pom=0.90, shell=0.92, pshell=0.92, cord=0.90)
    keys_, inv_ = np.unique(mat, return_inverse=True)
    tone_fl = np.array([FLAT_TONE.get(k, 0.9) for k in keys_], np.float32)[inv_]
    for pn_, f_ in dict(HO_Yoke=0.95, HO_BackPockets=0.92, HO_PocketEdges=0.92, HO_CoinPocket=0.89, HO_Fly=0.93, HO_Loops=0.87).items():
        if pn_ in names:
            tone_fl[(piece == names.index(pn_)) & (mat == "denim")] *= f_
    if "HO_Cutoffs" in names:
        pc_ = piece == names.index("HO_Cutoffs")
        tone_fl[pc_ & (region == 1)] *= 0.95                      # the waistband
        tone_fl[pc_ & np.isin(region, (4, 5, 23))] *= 0.85         # the facing, the hem's lip, the rips' lips
    if "HO_BootUpper" in names:
        tone_fl[(piece == names.index("HO_BootUpper")) & (region == 88)] *= 0.86      # the seam strip
    tone_fl[stitch_mark] *= 0.82
    tone_fl[badge_ink] *= 0.80
    cast_fl = np.ones((n, 3), np.float32)
    cast_fl[mat == "art"] = cast[mat == "art"]
    # solid: the guide render's emission ignores alpha, and the fur shells' clear texels read as black noise
    prev_fl = tl.preview_maps(atlas, tone_fl, nrm, dye, colours, alpha=np.ones(n, np.float32), cast=cast_fl, as_built=True)
    tl.write_png(CACHE / "preview_flat.png", prev_fl["albedo"])
    gim = np.zeros((n, 4), np.float32)
    gim[:, 3] = 1
    for g_, (gn_, code_, *_r) in WGROUPS.items():
        gim[wgrp == g_, :3] = code_
    tl.write_png(CACHE / "preview_group.png", atlas.full(gim, (0, 0, 0, 1)))
    np.savez_compressed(CACHE / "wear_features.npz", idx=idx, wgrp=wgrp, mat=mat, piece=piece, region=region, stitch=stitch_mark,
                        badge=badge_ink, edge_mm=edge_mm)
    log("wear prep", CACHE)
log(json.dumps(rep["materials"]))
