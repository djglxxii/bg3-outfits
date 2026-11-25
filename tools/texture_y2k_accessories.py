"""Y2K Street Outfit, stage 6: the maps of the sunglasses and waist chain, on the stage-5 UVs (tools/uv_y2k_accessories.py; plan section 30).

  blender.cmd --background reference/game/workbench/y2k.blend --python-exit-code 1 --python tools/texture_y2k_accessories.py
      -- [--out=<dir>] [--rebake] [--links=1] [--knob=1] [--alpha=0.80]

It never saves the .blend. Writes projects/y2k-accessories/art/textures/{BM,NM,PM,MSK,Glass_BM,Glass_NM,Glass_PM}.png,
art/material.json and review/stage6-texture.json; the previews and the AO bake go to
reference/game/workbench/build-y2k-accessories-tex/. --out=<dir> writes everything there instead (candidates).

No scans: the parts are plain metal, 1.5 to 3.4 mm thick, and everything on them is drawn from the model itself.
- Frame: dark gunmetal, metal 1, smooth, with a little unevenness in its roughness; the knobs brighter and smoother [sheet]; AO where
  the wires meet. Pads and arm sleeves dark plastic. All in Metal_Primary, so a dye colours the whole frame.
- Chain: gold, in Metal_Secondary. The rope's two strands are modelled; the maps add the wire links across each strand and darken
  the grooves. The strip repeats every 16 mm, so everything on it is a function that repeats too, and its ends' gutters are wrapped.
- Lenses: their own set (the glass shader's): flat brown, alpha 0.80 [agreed], a soft darker edge where the lens sits in the rim.
BM values reach the game as linear, so tones here are linear, and the colours in material.json are the metals' own reflectances.
Every number without a source is [mine], set by eye to the sheet.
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
PROJECT = ROOT / "projects/y2k-accessories"
CACHE = ROOT / "reference/game/workbench/build-y2k-accessories-tex"
OUT = Path(OPT["out"]).resolve() if "out" in OPT else None
TEX, MATJSON = (OUT, OUT / "material.json") if OUT else (PROJECT / "art/textures", PROJECT / "art/material.json")
REPORT = (OUT or PROJECT / "review") / "stage6-texture.json"
PREVIEW = OUT or CACHE
for d in (TEX, PREVIEW, REPORT.parent, CACHE):
    d.mkdir(parents=True, exist_ok=True)
SIZE, LENS_SIZE = 1024, 512
DENSITY = 14.0                                                       # texels a mm [uv script]
UNIT_FACES, SIDES, UNIT_MM = 16 * 12, 12, 16.0
AO_DISTANCE, AO_SAMPLES = 0.003, 256
R = dict(rim=80, bridge=81, knob=83, arm=84, tip=85, padarm=86, pad=87, lens=90, lens_back=91, chain=95)
LENS_LIN = tuple(float(x) for x in OPT.get("tint", ".070,.024,.011").split(","))
LENS_ALPHA, LENS_ROUGH = float(OPT.get("alpha", 0.80)), .12
GUNMETAL, GOLD = np.array([.145, .128, .120]), np.array([.86, .62, .30])         # reflectance wanted, linear
FRAME_TONE, GOLD_TONE = .34, .92                                     # so the knobs can be brighter than the frame in one channel
KNOB, LINKS = float(OPT.get("knob", 1)), float(OPT.get("links", 1))
LINK_PITCH, LINK_MM = UNIT_MM / 20, .055                             # the links' spacing along the rope and height


def log(*a):
    print("OUT", *a, flush=True)


frame, chain, lenses = (bpy.data.objects[n] for n in ("Y2K_GlassesFrame", "Y2K_WaistChain", "Y2K_GlassesLenses"))
attrs = {"region": "Y2K_Region", "group": "Y2K_UVGroup"}
mf = tl.mesh_arrays(frame, attrs, split=len(frame.data.polygons) // 2)
mc = tl.mesh_arrays(chain, attrs)
mc["laid"] = np.arange(UNIT_FACES)
bake = tl.bake_texels([mf, mc], SIZE)
idx, piece, face, P, N = (bake[k] for k in ("idx", "piece", "face", "P", "N"))
n = len(idx)
isf, isc = piece == 0, piece == 1
log("texels", n, "frame", int(isf.sum()), "chain", int(isc.sum()))

ao_file = CACHE / "ao.npy"
if "rebake" in OPT or not ao_file.exists() or ao_file.stat().st_mtime < Path(bpy.data.filepath).stat().st_mtime:
    np.save(ao_file, tl.bake_ao([mf, mc], SIZE, AO_DISTANCE, AO_SAMPLES, occlude_mirrored=True))
ao = tl.sample_ao(np.load(ao_file), idx, SIZE)

region = np.where(isf, mf["region"][np.minimum(face, len(mf["region"]) - 1)], R["chain"])
tone = np.full(n, FRAME_TONE, np.float32)
rough = np.full(n, .28, np.float32)
metal = np.ones(n, np.float32)
H = np.zeros(n, np.float32)                                          # mm
nrm = np.zeros((n, 3), np.float32)
nrm[:, 2] = 1
mm = P * 1000

# ------------------------------------------------------------------------------------------------ the frame
grain = tl.fbm(mm / 5.0, 1.0, 3, seed=11)                            # unevenness over 5 mm
fine = tl.fbm(mm / .9, 1.0, 2, seed=12)
grain, fine = grain - grain[isf].mean(), fine - fine[isf].mean()
log("noise spread", round(float(grain[isf].std()), 3), round(float(fine[isf].std()), 3))
tone[isf] *= 1 + .10 * grain[isf]
rough[isf] += .09 * grain[isf] + .05 * fine[isf]
H[isf] = .0025 * fine[isf]

# the knobs: the end piece's two beads, not its neck. Distance along it, from the rim.
kf = np.flatnonzero(mf["region"][:mf["nl"]] == R["knob"])
kv = np.unique(np.concatenate([mf["lv"][mf["ls"][f]:mf["ls"][f] + mf["lt"][f]] for f in kf]))
K = mf["co"][kv]
kc = K.mean(0)
axis = np.linalg.svd(K - kc)[2][0]
axis *= np.sign(axis[0])
lo, hi = ((K - kc) @ axis).min(), ((K - kc) @ axis).max()
d = ((P - kc) @ axis - lo) / (hi - lo) * 8.1                         # mm of the profile, -0.2..7.9 as 0..8.1
bead = np.maximum(tl.smoothstep(.2, .7, d) * (1 - tl.smoothstep(2.75, 3.15, d)), tl.smoothstep(4.1, 4.55, d) * (1 - tl.smoothstep(7.7, 8.1, d)))
bead = np.where(isf & (region == R["knob"]), bead, 0).astype(np.float32) * KNOB
log("end piece %.2f mm long; bead texels %d" % ((hi - lo) * 1000, int((bead > .5).sum())))
tone = tone + bead * (1.0 - tone)
rough = rough + bead * (.16 + .04 * fine - rough)

plastic = isf & np.isin(region, [R["pad"], R["tip"]])
tone[plastic] = .095 * (1 + .15 * grain[plastic])
metal[plastic] = 0
rough[plastic] = .38 + .06 * fine[plastic]
tone[isf] *= (.45 + .55 * ao[isf])                                   # joints and where the pads' wires meet the rim
rough[isf] = rough[isf] + .10 * (1 - ao[isf])

# ------------------------------------------------------------------------------------------------ the chain
uv = np.stack([(idx % SIZE) + .5, (idx // SIZE) + .5], 1) / SIZE
cu = mc["uv"][:UNIT_FACES * 4]
u0, u1, v0, v1 = cu[:, 0].min(), cu[:, 0].max(), cu[:, 1].min(), cu[:, 1].max()
per_mm = (v1 - v0) * SIZE / DENSITY
s = (uv[isc, 0] - u0) / (u1 - u0) * UNIT_MM                          # mm along the rope, repeats at 16
c = (uv[isc, 1] - v0) / (v1 - v0) * SIDES                            # columns round it; the grooves are at 3 and 9


def across(col):
    """-1..1 across a strand: 0 on its crown, 1 either way in the groove."""
    return (np.mod(col + 3, 6) - 3) / 3


def links(s_, c_):
    """The wires a rope chain is made of: round ridges across each strand, 0..1 (1 on a wire's crown)."""
    w_ = across(c_)
    x = np.mod(s_ / LINK_PITCH + .30 * w_, 1) * 2 - 1
    return (1 - x ** 2) * (1 - tl.smoothstep(.72, 1.0, np.abs(w_)))


def rope_height(s_, c_):
    return LINKS * LINK_MM * links(s_, c_) - .10 * tl.smoothstep(.80, 1.0, np.abs(across(c_)))


E = .03                                                              # mm, the difference step
dc = E / per_mm * SIDES
hu = (rope_height(s + E, c) - rope_height(s - E, c)) / (2 * E)
hv = (rope_height(s, c + dc) - rope_height(s, c - dc)) / (2 * E)
w = np.abs(across(c))
nc = np.stack([-hu, -hv, np.ones_like(hu)], 1)
nc /= np.linalg.norm(nc, axis=1, keepdims=True)
bins = np.clip((w * 12).astype(int), 0, 11)                          # AO by place across the strand: the same on every twist, so it repeats
by = np.array([ao[isc][bins == b].mean() if (bins == b).any() else 1.0 for b in range(12)])
aoc = np.interp(w * 12 - .5, np.arange(12), by)
gap = (1 - links(s, c)) * (1 - tl.smoothstep(.72, 1.0, w)) * LINKS
tone[isc] = GOLD_TONE * (.35 + .65 * aoc) * (1 - .22 * gap ** 2)
rough[isc] = .24 + .10 * (1 - aoc) + .06 * gap ** 2

# ------------------------------------------------------------------------------------------------ normals, dyes, files
fi = np.flatnonzero(isf)
nrm[isf] = tl.height_to_normal(SIZE, idx[fi], H[isf], P[isf], np.full(len(fi), 1 / (DENSITY * 1000), np.float32))
nrm[isc] = nc
tilt = tl.tilt_degrees(nrm)
dye = np.where(isf, "Metal_Primary", "Metal_Secondary")
tl.check_finite(tone=tone, rough=rough, nrm=nrm)
tone, rough = np.clip(tone, .02, 1).astype(np.float32), np.clip(rough, .10, .85).astype(np.float32)
colours = {"Metal_Primary": [round(float(x), 4) for x in GUNMETAL / FRAME_TONE / tl.cone_weight(tl.CONES["Metal_Primary"])],
           "Metal_Secondary": [round(float(x), 4) for x in GOLD / GOLD_TONE / tl.cone_weight(tl.CONES["Metal_Secondary"])]}
assert max(max(v) for v in colours.values()) <= 1, colours
atlas = tl.Atlas(SIZE, idx, 24)
maps = tl.encode_maps(atlas, tone, nrm, rough, metal, dye, None, "Metal_Primary")
prev = tl.preview_maps(atlas, tone, nrm, dye, colours, as_built=True)
prev["pm"] = maps["PM"]
px0, px1, py0, py1 = (int(round(x * SIZE)) for x in (u0, u1, v0, v1))
for arr in [maps[k] for k in maps] + [prev[k] for k in prev if k != "pm"]:       # the strip's ends run on into each other
    rows = slice(py0 - 3, py1 + 3)
    arr[rows, px0 - 3:px0] = arr[rows, px1 - 3:px1].copy()
    arr[rows, px1:px1 + 3] = arr[rows, px0:px0 + 3].copy()
for k, arr in maps.items():
    tl.write_png(TEX / f"{k}.png", arr)
for k, arr in prev.items():
    tl.write_png(PREVIEW / f"preview_{k}.png", arr)

# ------------------------------------------------------------------------------------------------ the lenses
ml_ = tl.mesh_arrays(lenses, attrs)
front = np.flatnonzero(ml_["region"] == R["lens"])
ml_["laid"] = front[:len(front) // 2]
lb = tl.bake_texels([ml_], LENS_SIZE)
li = lb["idx"]
luv = np.stack([(li % LENS_SIZE) + .5, (li // LENS_SIZE) + .5], 1) / LENS_SIZE
c_uv, half = (luv.max(0) + luv.min(0)) / 2, (luv.max(0) - luv.min(0)) / 2
rr = np.linalg.norm((luv - c_uv) / half, axis=1)                     # 0 centre, 1 edge (a little past it on the superellipse's shoulders)
edge = tl.smoothstep(.91, .985, rr)                                   # the last 2% is inside the wire
latlas = tl.Atlas(LENS_SIZE, li, 24)
rgb = np.array(LENS_LIN)[None] * (1 - .45 * edge)[:, None]
gbm = latlas.full(np.concatenate([rgb, np.full((len(li), 1), LENS_ALPHA)], 1), (*[x * .55 for x in LENS_LIN], LENS_ALPHA))
gnm = latlas.full(np.tile(np.array([0, .5, 1, .5], np.float32), (len(li), 1)), (0, .5, 1, .5))
gpm = latlas.full(np.tile(np.array([0, LENS_ROUGH, 1, 1], np.float32), (len(li), 1)), (0, LENS_ROUGH, 1, 1))
for k, arr in (("Glass_BM", gbm), ("Glass_NM", gnm), ("Glass_PM", gpm)):
    tl.write_png(TEX / f"{k}.png", arr)
glass_prev = gbm.copy()
glass_prev[..., :3] = tl.srgb(gbm[..., :3])
tl.write_png(PREVIEW / "preview_glass.png", glass_prev)

mat = json.loads((PROJECT / "art/material.json").read_text(encoding="utf-8"))
mat["colors"] = colours
MATJSON.write_text(json.dumps(mat, indent=2) + "\n", encoding="utf-8", newline="\n")


def stats(sel):
    return dict(texels=int(sel.sum()), tone=[round(float(x), 3) for x in np.percentile(tone[sel], (5, 50, 95))],
                rough=[round(float(x), 3) for x in np.percentile(rough[sel], (5, 50, 95))], metal=round(float(metal[sel].mean()), 2),
                tilt_deg=round(float(tilt[sel].mean()), 2), tilt_max=round(float(tilt[sel].max()), 1))


rep = dict(size=SIZE, lens_size=LENS_SIZE, colours=colours, lens=dict(linear=LENS_LIN, alpha=LENS_ALPHA, alpha_png=int(round(LENS_ALPHA * 255)), rough=LENS_ROUGH),
           frame=stats(isf & ~plastic & (bead < .1)), knobs=stats(bead > .9), plastic=stats(plastic), chain=stats(isc),
           chain_ao_crown_to_groove=[round(float(x), 3) for x in by])
REPORT.write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8", newline="\n")
log(json.dumps(rep))
