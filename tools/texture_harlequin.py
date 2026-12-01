"""Harlequin Outfit, stage 6: the maps of the Motley item, on the stage-5 layout (tools/uv_harlequin.py).

  blender.cmd --background reference/game/workbench/harlequin.blend --python-exit-code 1
      --python tools/texture_harlequin.py -- --item=motley [--size=4096] [--rebake] [--out=<dir>]

A fork of tools/texture_mosh_pit.py (its swatch, world-space reading and encoding code; references/painted-textures.md).
It never saves the .blend. Writes projects/<item>/art/textures/{BM,NM,PM,MSK}.png, the dye defaults into
art/material.json and projects/harlequin/review/stage6-texture-<item>.json; previews and caches go to
reference/game/workbench/build-harlequin-tex-<item>/.

Where the look comes from:
- Two material swatches painted from the source picture by the image model (reference/game/harlequin/refpack/out/
  swatch-satin.png, swatch-gold.png, prompts beside them; 15 cm a frame [prompt]): the bodysuit's stretch satin and the
  gold metallic leather. Each is flattened, made to tile and read in world space.
- The pattern is drawn by place on the body, from the approved front (reference/game/harlequin/refpack/out/front.png):
  her left half (workbench +x) purple with white dots, her right half black with gold pinstripes, the plain black panel
  under the overlaid band, the band's own stripes along its length, the hip band and the rim gold.
  Dots are discs on the cloth round a staggered lattice of points (DOT_PITCH between centres along the body's section,
  rows DOT_ROW apart), so they stay round where the cloth slopes. Stripes are lines of equal distance from the front
  (or back) midline along the body's section.
Channels (the user's plan, 2026-12-01: purple, black and gold each on a channel, the dots on one too):
Cloth_Primary purple, Cloth_Secondary black, Cloth_Tertiary the white dots, Leather_Primary gold leather (piping,
straps, hip band, rim), Metal_Primary gold hardware and the choker, Accent_Color the gold pinstripes.
BM values reach the game as linear (references/texturing.md section 3). Every number without a source is [mine].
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
ITEM, SIZE = OPT.get("item", "motley"), int(OPT.get("size", "4096"))
COLL, PROJECT = dict(motley=("HQ_Motley", "harlequin-motley"))[ITEM]
PROJECT = ROOT / "projects" / PROJECT
CACHE = ROOT / f"reference/game/workbench/build-harlequin-tex-{ITEM}"
SWATCH = ROOT / "reference/game/harlequin/refpack/out"
OUT = Path(OPT["out"]).resolve() if "out" in OPT else None
TEX, MATJSON = (OUT, OUT / "material.json") if OUT else (PROJECT / "art/textures", PROJECT / "art/material.json")
REPORT = (OUT or ROOT / "projects/harlequin/review") / f"stage6-texture-{ITEM}.json"
for d in (TEX, CACHE, REPORT.parent):
    d.mkdir(parents=True, exist_ok=True)
T0 = time.time()
H0 = 0.0068
LUM = np.array([0.2126, 0.7152, 0.0722])
AO_SIZE, AO_DISTANCE, AO_SAMPLES, AO_FLOOR = 2048, 0.02, 64, 0.45
CAST = float(OPT.get("cast", 0.12))                              # how far a texel's colour may leave its dye's, each way
TILE_MM = dict(satin=150.0, gold=150.0)          # [prompt]
FLAT_PX, FADE_PX, RELIEF_PX = 96, 96, 10
# material: swatch, dye channel, mean tone, roughness, relief (mm for one standard deviation of the swatch's fine detail,
# set so the normal's mean tilt is 3 to 5 degrees: at 0.09 mm the leather's was 12, far past fine leather's 2 to 4)
MATS = {
    "purple":    dict(sw="satin", dye="Cloth_Primary", tone=0.42, rough=0.52, relief=0.012),
    "black":     dict(sw="satin", dye="Cloth_Secondary", tone=0.42, rough=0.52, relief=0.012, target=(0.010, 0.010, 0.013)),
    "lining":    dict(sw="satin", dye="Cloth_Secondary", tone=0.36, rough=0.80, relief=0.008, target=(0.010, 0.010, 0.013)),
    "dots":      dict(sw="satin", dye="Cloth_Tertiary", tone=0.70, rough=0.50, relief=0.012, target=(0.80, 0.78, 0.82)),
    "goldleath": dict(sw="gold", dye="Leather_Primary", tone=0.50, rough=0.34, relief=0.022, metal=0.85),
    "stripe":    dict(sw="gold", dye="Accent_Color", tone=0.52, rough=0.36, relief=0.006, metal=0.85),
    "goldmetal": dict(sw=None, dye="Metal_Primary", tone=0.82, rough=0.28, metal=1.0, target=(0.72, 0.47, 0.13)),
}
PIECE_MAT = {"HQ_Motley": "purple", "HQ_Band": "black", "HQ_Piping": "goldleath", "HQ_Straps": "goldleath",
             "HQ_Hardware": "goldmetal", "HQ_Choker": "goldmetal"}
REGION_MAT = {("HQ_Motley", 4): "lining", ("HQ_Motley", 3): "goldleath"}
# the pattern [measured on the approved front at 1.3 px/mm unless marked]
DOT_D, DOT_PITCH, DOT_ROW = 11.5, 23.0, 20.0                     # mm: a dot across, centre to centre along a row, row to row
STRIPE_PITCH, STRIPE_W = 13.0, 0.9                               # mm
BAND_DEG, BAND_D, BAND_A, BAND_STRIPES = 40.0, (27.0, 1155.0), (20.0, 1250.0), 6     # tools/create_harlequin_motley_details.py
HIP_BAND = 26.0                                                  # cloth narrower than this between the neck and leg edges is the gold hip band (mm)
XLIM = 0.16


def log(*a):
    print("OUT", *a, flush=True)


# ---------------------------------------------------------------------------------------------------- swatches
def swatch(name):
    """(h, w, 4) float32: linear RGB over the swatch's mean luminance (so its luminance averages 1), and its relief in
    standard deviations; and the swatch's mean linear colour. Flattened, then cross-faded at the edges so it tiles."""
    f = CACHE.parent / f"build-harlequin-swatch-{name}.npz"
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
attrs = {"region": "HQ_Region"}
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

# ---------------------------------------------------------------------------------------------------- the pattern by place
import meshlib as ml  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.kdtree import KDTree  # noqa: E402

body = next(o for o in bpy.context.scene.objects if o.type == "MESH" and o.name.endswith("_NKD_Body_A_Mesh"))
SECT = ml.BodySections(body)
_bv, _bf = ml.world_mesh(body, triangles=True)
SKIN = BVHTree.FromPolygons([tuple(v) for v in _bv], _bf, all_triangles=True)
Z_STEP = 0.0025
Z_ROWS = np.arange(0.93, 1.5001, Z_STEP)
PSI = np.radians(np.arange(180.0, -0.01, -0.5))                 # from the front midline round her left side to the back
AX_Y = np.array([ml.poly_centroid(SECT.hull(round(float(z), 3), XLIM))[1] for z in Z_ROWS])
ARC = np.zeros((len(Z_ROWS), len(PSI)))                         # mm along the skin's section from the front midline
for i, z in enumerate(Z_ROWS):
    o = Vector((0.0, float(AX_Y[i]), float(z)))
    prev, acc = None, 0.0
    for j, a in enumerate(PSI):
        loc = SKIN.ray_cast(o, ml.pdir(float(a)), 0.6)[0]
        if loc is not None and prev is not None:
            acc += (loc - prev).length * 1000.0
        if loc is not None:
            prev = loc
        ARC[i, j] = acc
log("arc table", ARC.shape, "round at z 1.25: %.0f mm" % ARC[int(np.argmin(np.abs(Z_ROWS - 1.25))), -1], "%.0f s" % (time.time() - T0))


def arcs(pts):
    """(mm from the front midline, mm from the back midline, degrees round: 180 front, 0 back) of points, by height."""
    z = np.clip(pts[:, 2], Z_ROWS[0], Z_ROWS[-1])
    fi = (z - Z_ROWS[0]) / Z_STEP
    i0 = np.clip(np.floor(fi).astype(int), 0, len(Z_ROWS) - 2)
    ti = fi - i0
    ay = AX_Y[i0] * (1 - ti) + AX_Y[i0 + 1] * ti
    deg = np.degrees(np.arctan2(np.abs(pts[:, 0]), -(pts[:, 1] - ay)))
    fj = (180.0 - deg) / 0.5
    j0 = np.clip(np.floor(fj).astype(int), 0, len(PSI) - 2)
    tj = fj - j0
    a = ((ARC[i0, j0] * (1 - tj) + ARC[i0, j0 + 1] * tj) * (1 - ti) + (ARC[i0 + 1, j0] * (1 - tj) + ARC[i0 + 1, j0 + 1] * tj) * ti)
    tot = ARC[i0, -1] * (1 - ti) + ARC[i0 + 1, -1] * ti
    return a, tot - a, deg


OUTLINE = json.loads((ROOT / "reference/game/workbench/build-harlequin/motley-outline.json").read_text(encoding="utf-8"))


def edge_dist(key, pts, radius=0.04):
    line = np.array(OUTLINE[key])
    both = [line, line * np.array([-1.0, 1.0, 1.0])]
    d = tl.kd_near(tl.line_samples(both, 0.001), pts, radius)[0] * 1000.0
    return np.where(np.isfinite(d), d, 1e3)


ip = names.index("HQ_Motley")
shell = np.flatnonzero((piece == ip) & np.isin(region, (1, 2)))
Ps = P[shell]
a_f, a_b, deg = arcs(Ps)
right = Ps[:, 0] < 0                                             # her right: workbench -x
mat[shell[right]] = "black"
hip = (edge_dist("neck", Ps) + edge_dist("leg", Ps) < HIP_BAND) & (Ps[:, 2] > 1.12)
mat[shell[hip]] = "goldleath"
# pinstripes on the black half: lines of equal distance from the front midline (in front) or the back midline (behind);
# none on the plain panel under the overlaid band's lower edge
K_ = math.tan(math.radians(BAND_DEG))
front = deg > 90
a_signed = np.where(right, -a_f, a_f)
plain = front & right & (Ps[:, 2] * 1000.0 < BAND_D[1] + K_ * (a_signed - BAND_D[0]))
ref = np.where(front, a_f, a_b)
line_d = np.abs((ref + STRIPE_PITCH / 2) % STRIPE_PITCH - STRIPE_PITCH / 2)
stripe = right & ~hip & ~plain & (line_d < STRIPE_W / 2)
mat[shell[stripe]] = "stripe"
# dots on the purple half: discs round lattice points set on the cloth itself
SHELL_M = meshes[ip]
_tris = SHELL_M["lv"][SHELL_M["tl"]]
_keep = np.isin(SHELL_M["region"][SHELL_M["tp"]], (1, 2))
SHELL_T = BVHTree.FromPolygons(SHELL_M["co"].tolist(), _tris[_keep].tolist(), all_triangles=True)
centres = []
for r, z in enumerate(np.arange(0.94, 1.49, DOT_ROW / 1000.0)):
    i = int(np.argmin(np.abs(Z_ROWS - z)))
    o = Vector((0.0, float(AX_Y[i]), float(Z_ROWS[i])))
    want = DOT_PITCH * (0.5 * (r % 2)) + DOT_PITCH / 2
    for j in range(1, len(PSI)):
        while ARC[i, j] >= want > ARC[i, j - 1]:
            t = (want - ARC[i, j - 1]) / max(ARC[i, j] - ARC[i, j - 1], 1e-9)
            a = float(PSI[j - 1] + (PSI[j] - PSI[j - 1]) * t)
            loc = SHELL_T.ray_cast(o, ml.pdir(a), 0.6)[0]
            if loc is not None:
                centres.append(tuple(loc))
            want += DOT_PITCH
kd = KDTree(len(centres))
for k, c in enumerate(centres):
    kd.insert(c, k)
kd.balance()
purple = shell[~right & ~hip]
r_dot = DOT_D / 2000.0
on = np.fromiter((kd.find(p)[2] < r_dot for p in P[purple].tolist()), bool, len(purple))
mat[purple[on]] = "dots"
# the overlaid band: black, its stripes along its length (equal distance across it)
ib = names.index("HQ_Band")
bt = np.flatnonzero((piece == ib) & (region == 1))
a_fb, _, _ = arcs(P[bt])
a_sb = np.where(P[bt, 0] < 0, -a_fb, a_fb)
CSb, SNb = math.cos(math.radians(BAND_DEG)), math.sin(math.radians(BAND_DEG))
q = -(a_sb - BAND_D[0]) * SNb + (P[bt, 2] * 1000.0 - BAND_D[1]) * CSb
BAND_W = -(BAND_A[0] - BAND_D[0]) * SNb + (BAND_A[1] - BAND_D[1]) * CSb
bp = BAND_W / BAND_STRIPES
mat[bt[np.abs((q % bp) - bp / 2) < STRIPE_W / 2]] = "stripe"
# the maker's badge: a label on the back brief (tools/uv_harlequin.py --badge moved its faces to 10 texels a mm). No
# stripes run through the label; its lettering is drawn after the materials, below.
UVREP = json.loads((ROOT / f"projects/harlequin/review/stage5-uv-{ITEM}.json").read_text(encoding="utf-8"))
BADGE_AT = None
if "badge" in UVREP:
    mv = UVREP["badge"]
    in_patch = np.isin(face[shell], mv["faces"])
    ab_c, z_c = (-mv["x"][0] - mv["x"][1]) / 2 * 1000.0, (mv["z"][0] + mv["z"][1]) / 2 * 1000.0   # the label's middle: mm from the back midline, height
    ab0 = float(np.median(a_b[in_patch & (np.abs(Ps[:, 0] + ab_c / 1000.0) < 0.002)])) if in_patch.any() else ab_c
    BX, BY = a_b - ab0, Ps[:, 2] * 1000.0 - z_c                  # mm along the reading direction (outward from the seam) and up
    label = in_patch & (np.abs(BX) < 57.0 / 2 + 2.5) & (np.abs(BY) < 23.5 / 2 + 2.5)
    mat[shell[label & (mat[shell] == "stripe")]] = "black"
    BADGE_AT = (shell[label], BX[label], BY[label])
pattern_rep = dict(dot_centres=len(centres), dots_texels=int(on.sum()), stripe_texels=int((mat == "stripe").sum()),
                   hip_band_texels=int(hip.sum()), plain_panel_texels=int(plain.sum()), band_width_mm=round(float(BAND_W), 1))
log("pattern", json.dumps(pattern_rep), "%.0f s" % (time.time() - T0))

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
        tgt = np.array(M["target"]) if "target" in M else mean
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
    if M["dye"] not in target or key in ("purple", "black", "dots", "goldleath", "goldmetal", "stripe"):
        target[M["dye"]] = (np.asarray(tgt, np.float64), key)
log("materials", {k: int((mat == k).sum()) for k in sorted(set(mat.tolist()))}, "%.0f s" % (time.time() - T0))

# ---------------------------------------------------------------------------------------------------- badge, pendant
# The badge: a woven label, tone on tone (discreet, as on every outfit): the label's ground a little lighter and more
# matte than the satin, a stitched border, the lettering paler and standing a little proud, as embroidery does.
BADGE_ART, BADGE_PX = ROOT / "shared/badge/badge-natural20.png", 40.0      # 57 x 23.5 mm at 40 px a mm
badge_rep = None
if BADGE_AT is not None:
    pb, X, Y = BADGE_AT
    ink, deep, _ = tl.decal(BADGE_ART, BADGE_PX, X, Y)
    edge_d = np.minimum(57.0 / 2 + 2.5 - np.abs(X), 23.5 / 2 + 2.5 - np.abs(Y))            # mm inside the label's edge
    tone[pb] *= 1.25
    rough[pb] = np.clip(rough[pb] + 0.18, 0, 0.95)
    H[pb] += 0.06 * tl.smoothstep(0.0, 0.5, edge_d)                                         # the label's thickness
    th, hole = tl.stitch(edge_d, np.where(np.abs(X) > np.abs(Y) * 57.0 / 23.5, Y, X), 1.2, 2.6, 0.5)
    tone[pb] = tone[pb] * (1 - 0.6 * th) + 0.9 * 0.6 * th
    H[pb] += 0.08 * th - 0.05 * hole
    tone[pb] = tone[pb] * (1 - ink) + np.minimum(1.0, tone[pb] * 2.6 + 0.12) * ink
    H[pb] += (0.07 * deep).astype(np.float32)
    rough[pb] -= 0.10 * ink
    badge_rep = dict(texels=int(len(pb)), letters_texels=int((ink > 0.5).sum()), px_per_mm=round(float(np.median(tpm[pb])) / 1000, 2),
                     span_mm=[round(float(np.ptp(X)), 1), round(float(np.ptp(Y)), 1)])
log("badge", json.dumps(badge_rep) if badge_rep else "none: run tools/uv_harlequin.py --item=motley --badge --save")

D20_SCALE = 0.9
pend_rep = None
if "HQ_Choker" in names:
    CH = json.loads((ROOT / "projects/harlequin/review/stage3d-choker.json").read_text(encoding="utf-8"))
    zb, zt = CH["pendant_z"]
    tilt = math.radians(CH["pendant_tilt_deg"])
    up = np.array([0.0, -math.sin(tilt), math.cos(tilt)])
    out = np.array([0.0, math.cos(tilt), math.sin(tilt)])
    cen = np.array([0.0, CH["pendant_y_mm"] / 1000.0, (zb + zt) / 2])
    pc = np.flatnonzero((piece == names.index("HQ_Choker")) & (region == 13))
    rel = P[pc] - cen
    u, v, w_ = rel[:, 0] * 1000.0, rel @ up * 1000.0, rel @ out * 1000.0
    gem = (np.abs(u) / 13.5 + np.abs(v) / 15.0 < 1.02) & (w_ > 0.3) & (np.abs(rel[:, 2]) < 0.02)
    g = pc[gem]
    # The maker's mark: the d20 alone, engraved in the pendant's flat front (the user, 2026-12-01: "let's do a simple d20
    # on the pendant's front and that's it"; shared/badge/badge-d20.png, the die 12.8 x 14.8 mm, drawn at D20_SCALE so
    # it sits inside the flat). It reads from her right to her left, as someone facing her reads (workbench -x to +x).
    ink, deep, _ = tl.decal(ROOT / "shared/badge/badge-d20.png", 40.0, u[gem], v[gem], scale=D20_SCALE)
    rim = np.exp(-(((1.0 - (np.abs(u[gem]) / 13.5 + np.abs(v[gem]) / 15.0)) * 9.0 - 1.2) / 0.8) ** 2).astype(np.float32)
    H[g] += 0.20 * rim - (0.22 * deep).astype(np.float32)
    tone[g] *= (1 - 0.45 * ink)
    rough[g] += 0.16 * ink
    pend_rep = dict(texels=int(len(g)), d20_texels=int((ink > 0.5).sum()), px_per_mm=round(float(np.median(tpm[g])) / 1000, 2), scale=D20_SCALE)
log("pendant", json.dumps(pend_rep))

# ---------------------------------------------------------------------------------------------------- shade, encode
shade = AO_FLOOR + (1 - AO_FLOOR) * ao
flat = np.zeros(n, bool)
is_metal = mat == "goldmetal"                    # their grime is already in (aged_metal)
tone *= np.where(flat, 0.8 + 0.2 * ao, np.where(is_metal, 1.0, shade))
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


rep = dict(item=ITEM, size=SIZE, texels=n, fill=round(n / SIZE ** 2, 3), clear_block=list(clear), cast=CAST,
           swatches={k: dict(file=f"reference/game/harlequin/refpack/out/swatch-{k}.png", tile_mm=v) for k, v in TILE_MM.items()},
           pattern=pattern_rep, badge=badge_rep, pendant=pend_rep, colours=colours, solved=solved, tone_over_1_share=clipped, height_steps=steps,
           materials={k: stats(mat == k) for k in sorted(set(mat.tolist()))}, seconds=round(time.time() - T0))
REPORT.write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8", newline="\n")
log(json.dumps({k: rep[k] for k in ("colours", "tone_over_1_share", "height_steps", "seconds")}))
log(json.dumps(rep["materials"]))
