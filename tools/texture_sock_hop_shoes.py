"""Sock Hop Outfit, stage 6: the shoes and socks item's BM, NM, PM and MSK at 2048 on the stage-5 UVs
(tools/uv_sock_hop_shoes.py; projects/sock-hop-shoes).

Run headless on the workbench. It never saves the .blend:
  tools\\bin\\blender.cmd --background reference\\game\\workbench\\sock-hop.blend --python-exit-code 1 \\
      --python tools\\texture_sock_hop_shoes.py -- [--rebake] [--out=<dir>]

The garment-independent steps are texlib's (.claude/skills/bg3-outfit-blender/scripts/texlib.py, walk-through in
references/texturing.md). The patent and the sole follow Dorothy's red boots (tools/texture_dorothy_red_boots.py, passed in
game), the knits the Y2K tee's jersey and the Aerobics warmers' rib (texlib.v_stitches, rib_knit), the lace the dress's
(tools/texture_sock_hop_dress.py). What is particular here:

1. Bake, cached in reference/game/workbench/build-sock-hop-shoes-tex/bake.npz (redone when the workbench is newer, or with
   --rebake). Left halves only: the right foot shares the UVs (stage 5).
   - Every texel gets the rest position, corner normal, piece, UV group and region of the face it lies on.
   - The upper's centre-back seam (its outer-to-outer UV cut): each patent texel's 3D distance to it and arc length along it.
   - The cuff's and the ruffle's islands are laid straight (stage 5), so their UV boxes are the coordinates: across the box
     round the leg (closing at the back cut), up the box across the band. The sock's foot is laid flat and turned upright, so
     its map millimetres are the knit's wales and rows.
   - Cycles AO at 2048 (4 cm rays): the strap shades the sock, the ruffle the sock under it, the cuff the ruffle's top.
2. Compose height (mm), tone, roughness, metalness, alpha and dye channel per texel; height becomes a tangent-space normal.
3. Write art/textures/{BM,NM,PM,MSK}.png, art/material.json's default colours and review/stage6-texture-report.json; the
   previews (preview_albedo as built, preview_normal, preview_pm) go to the cache folder for
   tools/render_sock_hop_poses.py textured=<dir>. --out=<dir> writes all of it to <dir> instead.

Dye channels, keyed to the dress where the parts match (the plan's defaults, 2026-11-25: "one pink channel, then black cloth,
white trim, black leather, metal"):
- Leather_Primary: the patent upper and strap, and the lining: the dress's belt (its black default, its tone 0.45).
- Cloth_Tertiary: the sock, cuff and lace ruffle: the dress's white trim (its white default, its tone 0.90).
- Leather_Secondary: the platform, heel, top-lift and outsole, black [mine: a dye can give the sole its own colour, as
  Dorothy's red boots and the Aerobics sneakers do].
- Metal_Primary: the buckle, the close-up's gold (its brightest gold pixels, temp/poodle/shoe8.png) [the channel is mine; the
  dress's belt buckle is black on the same channel, so one dye turns both buckles one colour].
Every amplitude, pitch, tone and roughness below is mine unless a comment says where it comes from.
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
OPTS = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in ARGS if a.startswith("--"))
PROJECT = ROOT / "projects/sock-hop-shoes"
REVIEW = PROJECT / "review"
DRESS_MATERIAL = ROOT / "projects/sock-hop-dress/art/material.json"
CACHE = ROOT / "reference/game/workbench/build-sock-hop-shoes-tex"
CC0 = ROOT / "reference/cc0"
WORKBENCH = Path(bpy.data.filepath)
OUT = Path(OPTS["out"]).resolve() if "out" in OPTS else None

UV = json.loads((REVIEW / "stage5-uv.json").read_text(encoding="utf-8"))
SIZE = int(UV["size"])
AO_DISTANCE, AO_SAMPLES = 0.04, 128                  # Dorothy's red boots
PIECES = ["SH_ShoeUpper", "SH_ShoeSole", "SH_ShoeStrap", "SH_ShoeBuckle", "SH_Sock"]       # uv_sock_hop_shoes.py
UPPER, SOLE, STRAP, BUCKLE, SOCK = range(5)
COLL, SKIN = "SH_ShoesItem", "SH_Leg_Skin"
GROUPS = ["patent", "lining", "sole", "tread", "metal", "knit", "lace", "hidden"]
G = {g: i for i, g in enumerate(GROUPS)}
R = dict(upper=90, collar=91, facing=92, edge=93, footbed=94, outsole=95, heel=96, toplift=97, strap=98, buckle=99,
         sock=100, cuff=101, lace=102, welt=103, keeper=104, sidewall=105)              # create_sock_hop_shoes.py
TPM = {g: UV["groups"][g]["texels_per_m"] / 1000 for g in GROUPS}                       # texels a mm, per group
STRAIGHT = {s["region"]: s for s in UV["pieces"]["SH_Sock"]["straightened"]}             # the cuff's and the ruffle's
STRAP_N = np.array([0.0, -0.30, 1.0]) / math.hypot(0.30, 1.0)    # the strap's plane (create_sock_hop_shoes.py STRAP_K .30)
CLEAR_PX = 96                                        # the cut-out shader's see-through block, as Dorothy's red boots at 2048

# Colours (sRGB). Shared channels take the dress's defaults outright, so the two items dye alike; the others are solved.
SRGB = dict(black=(0.10, 0.10, 0.10),                # the dress's belt black (texture_sock_hop_dress.py SRGB["belt"])
            gold=(0.80, 0.72, 0.64))                 # shoe8.png: the brightest quarter of the buckle's 7,585 gold pixels
# (a metal's colour is what its highlights show: the median of all of them, 0.62 0.54 0.47, rendered dark bronze)
SHARED = ("Leather_Primary", "Cloth_Tertiary")
TARGET = dict(Leather_Secondary=SRGB["black"], Metal_Primary=SRGB["gold"])
# Tones are BM values, which the game reads as linear (references/texturing.md section 3).
TONE = dict(patent=0.45, lining=0.30, sole=0.45, rubber=0.40, hidden=0.30, metal=0.85, white=0.90)   # 0.45, 0.90: the dress's
# Roughness: the patent is Dorothy's red boots' 0.10 (passed in game); the sole's sides a satin moulding, as the close-up's
# soft reflections on the platform and heel; knit and lace as the dress's.
ROUGH = dict(patent=0.10, edge=0.35, lining=0.85, sole=0.32, heel=0.28, toplift=0.70, rubber=0.86, hidden=0.90,
             metal=0.30, knit=0.90, lace=0.85)
JERSEY = dict(wale=1.6, row=1.28, tilt=5.0, tone=0.05)   # the sock's foot: the Y2K tee's drawn jersey ("keep A++" in game)
# The cuff: a 1x1 rib. The close-up's ribs repeat every 22 px at 0.2146 mm a pixel, 4.7 mm a pair of wales: 102 wales round
# the cuff's 240 mm (even, so the rib closes at the back cut). Rows 0.8 of a wale, as the jersey's; tilt 9 deg (the Aerobics
# warmers' worsted rib wore 11 in game; a sock's finer yarn less) [mine].
CUFF = dict(wales=102, row=1.9, rib_share=0.45, tilt=9.0, shade=0.15)
# The lace ruffle: the close-up shows a crochet-like edging, its scallops about 13 mm apart across the front, round holes in
# rows above them and a solid heading under the cuff. Pitch 14 mm on the hem's 419 mm (30 lobes); the rest [mine], the
# dress lace's relief (LACE_ there).
LACE = dict(pitch=14.0, depth=3.0, eye_at=6.0, eye_r=1.5, eye2_at=10.5, eye2_r=1.0, mesh_from=13.5, mesh_to=18.5,
            mesh=3.2, mesh_r=0.65, heading=19.5, ring=0.35, cord=0.7)


def log(*a):
    print("OUT", *a, flush=True)


# ----------------------------------------------------------------------------------------------- bake

def back_seam(m):
    """The upper's UV seams among its left faces between two patent faces (the centre-back cut), as vertex pairs."""
    corner, by_edge = {}, {}
    for f in range(m["nl"]):
        for L in range(m["ls"][f], m["ls"][f] + m["lt"][f]):
            corner[(f, int(m["lv"][L]))] = m["uv"][L]
            by_edge.setdefault(int(m["le"][L]), []).append(f)
    pairs = []
    for e, fs in by_edge.items():
        if len(fs) != 2:
            continue
        a, b = (int(v) for v in m["ev"][e])
        f, g = fs
        if (np.abs(corner[(f, a)] - corner[(g, a)]).max() < 1e-6
                and np.abs(corner[(f, b)] - corner[(g, b)]).max() < 1e-6):
            continue
        if m["group"][f] == G["patent"] and m["group"][g] == G["patent"]:
            pairs.append((a, b))
    return pairs


def uv_box(m, region):
    """The UV bounding box (u0, v0, u1, v1) of a region's left faces."""
    faces = np.flatnonzero(m["region"][:m["nl"]] == region)
    loops = np.concatenate([np.arange(m["ls"][f], m["ls"][f] + m["lt"][f]) for f in faces])
    uv = m["uv"][loops]
    return [float(uv[:, 0].min()), float(uv[:, 1].min()), float(uv[:, 0].max()), float(uv[:, 1].max())]


def bake():
    t0 = time.time()
    listed = {o.name for o in bpy.data.collections[COLL].objects if o.type == "MESH"}
    if listed != set(PIECES) | {SKIN}:
        raise RuntimeError(f"{COLL} holds {sorted(listed)}, the script's list is {sorted(PIECES + [SKIN])}")
    meshes = [tl.mesh_arrays(bpy.data.objects[n], {"group": "SH_UVGroup", "region": "SH_Region"}, mirrored=True)
              for n in PIECES]
    tex = tl.bake_texels(meshes, SIZE)
    idx, piece, face, P = tex["idx"], tex["piece"], tex["face"], tex["P"]
    n = len(idx)
    log(f"raster: {n} texels ({100 * n / SIZE ** 2:.1f}%), {time.time() - t0:.0f} s")
    group = np.zeros(n, np.uint8)
    region = np.zeros(n, np.uint8)
    for p, m in enumerate(meshes):
        sel = np.flatnonzero(piece == p)
        group[sel] = m["group"][face[sel]]
        region[sel] = m["region"][face[sel]]

    up = meshes[UPPER]
    polys = tl.chains(back_seam(up))
    pts = up["co"][np.concatenate(polys)] * 1000
    meta = dict(back_seam_chains=len(polys), back_seam_x_mm=[round(float(pts[:, 0].min()), 1), round(float(pts[:, 0].max()), 1)],
                back_seam_z_mm=[round(float(pts[:, 2].min()), 1), round(float(pts[:, 2].max()), 1)],
                boxes={k: uv_box(meshes[SOCK], R[k]) for k in ("sock", "cuff", "lace")})
    st_d = np.full(n, np.inf, np.float32)
    st_s = np.zeros(n, np.float32)
    q = np.flatnonzero((piece == UPPER) & (group == G["patent"]))
    d, s, _ = tl.kd_query(tl.sample_chains(polys, up["co"], 1), P[q])
    st_d[q], st_s[q] = d * 1000, s * 1000
    log(f"back seam {meta}, {time.time() - t0:.0f} s")

    ao_img = tl.bake_ao(meshes, SIZE, AO_DISTANCE, AO_SAMPLES, "SH_ShoeTexBake")
    log(f"ao {time.time() - t0:.0f} s")
    CACHE.mkdir(parents=True, exist_ok=True)
    np.savez(CACHE / "bake.npz", idx=idx.astype(np.int32), P=P.astype(np.float32), N=tex["N"].astype(np.float16),
             piece=piece.astype(np.uint8), group=group, region=region, st_d=st_d, st_s=st_s,
             ao_img=ao_img.astype(np.float16), meta=json.dumps(meta))
    log(f"cached {CACHE / 'bake.npz'}, {time.time() - t0:.0f} s")


def load_bake():
    cache = CACHE / "bake.npz"
    if "rebake" in OPTS or not cache.is_file() or cache.stat().st_mtime < WORKBENCH.stat().st_mtime:
        bake()
    z = np.load(cache)
    return {k: z[k] for k in z.files}


# --------------------------------------------------------------------------------------------- compose

def tile_amp(fn, wmm, rmm, tilt):
    """The height scale (mm per unit of standard deviation) that gives a drawn knit `fn(w, r)` a mean slope of `tilt` deg,
    measured on a sample tile of 40 wales, and the tile's mean and standard deviation (the dress's way)."""
    step = 0.1
    g_ = np.arange(int(round(40 * wmm / step))) * step
    gu, gv = np.meshgrid(g_, g_)
    grid = np.asarray(fn(gu.ravel() / wmm, gv.ravel() / rmm), np.float32).reshape(gu.shape)
    mid, sdv = float(grid.mean()), float(grid.std())
    return tl.tile_slope_amplitude((grid - mid) / sdv, len(g_) * step, tilt), mid, sdv


def compose(d):
    t0 = time.time()
    rep = {}
    idx = d["idx"].astype(np.int64)
    n = len(idx)
    row, col = idx // SIZE, idx % SIZE
    P = d["P"].astype(np.float64)
    Pm = (P * 1000).astype(np.float32)
    Nn = d["N"].astype(np.float32)
    piece, group, region = d["piece"], d["group"], d["region"]
    st_d, st_s = d["st_d"], d["st_s"]
    meta = json.loads(str(d["meta"]))
    tpmm = np.array([TPM[g] for g in GROUPS], np.float32)[group]
    umm, vmm = col / tpmm, row / tpmm
    ao = tl.sample_ao(d["ao_img"].astype(np.float32), idx, SIZE)

    H = np.zeros(n, np.float32)
    tone = np.full(n, TONE["hidden"], np.float32)
    rough = np.full(n, ROUGH["hidden"], np.float32)
    metal = np.zeros(n, np.float32)
    alpha = np.ones(n, np.float32)
    dye = np.full(n, "Leather_Secondary", object)

    def on(*names):
        return np.isin(region, [R[k] for k in names])

    # ================================================================= patent: the upper and the strap
    # A mirror finish whose reflections wobble a little: a faint orange peel and the formed leather's slow waviness (Dorothy's
    # red boots, 0.28 deg mean tilt in game); the close-up's toe shows the same soft, wavy highlights and no stitching on top.
    pat = np.flatnonzero(group == G["patent"])
    pA = Pm[pat]
    H[pat] = 0.006 * tl.fbm(pA, 1.6, 2, 101) + 0.10 * tl.fbm(pA, 22.0, 2, 102)
    tone[pat] = TONE["patent"] * (1 + 0.012 * tl.fbm(pA, 30.0, 2, 103))
    rough[pat] = ROUGH["patent"] + 0.012 * tl.fbm(pA, 9.0, 2, 104)
    dye[pat] = "Leather_Primary"
    # the strap's walls and end caps: a painted edge, satin rather than mirror
    sp = np.flatnonzero(piece == STRAP)
    wall = sp[np.abs(Nn[sp] @ STRAP_N.astype(np.float32)) > 0.6]
    tone[wall], rough[wall] = TONE["patent"] * 0.9, ROUGH["edge"]
    rep["strap_wall_texels"] = int(len(wall))
    # the centre-back seam of the quarters: a closed seam, a stitch row each side (Dorothy's red boots' back seam)
    back = np.flatnonzero(st_d < 6.0)
    H[back] -= 0.18 * np.exp(-(st_d[back] / 0.35) ** 2)
    tone[back] *= 1 - 0.12 * np.exp(-(st_d[back] / 0.3) ** 2)
    rough[back] += 0.10 * np.exp(-(st_d[back] / 0.35) ** 2)
    thread, hole = tl.stitch(st_d[back], st_s[back], 1.8, 2.8, 0.5)
    H[back] += 0.10 * thread - 0.08 * hole
    tone[back] *= 1 - 0.06 * thread - 0.25 * hole
    rough[back] = np.where(thread > 0.3, 0.55, rough[back])
    rep["back_seam"] = dict(texels=int(len(back)), stitch_texels=int((thread > 0.3).sum()))
    # the toe's tip dulls a little where it scuffs
    outer = np.flatnonzero(on("upper"))
    y_toe = float(Pm[outer, 1].max())
    toe = tl.smoothstep(y_toe - 18, y_toe - 2, Pm[outer, 1]) * tl.smoothstep(55, 25, Pm[outer, 2])
    rough[outer] += 0.06 * toe
    # the lining (the facing turned in under the bound edge): soft matt leather, darker, the same dye
    li = np.flatnonzero(group == G["lining"])
    tone[li] = TONE["lining"] * (1 + 0.06 * tl.fbm(Pm[li], 2.0, 2, 130))
    rough[li], H[li] = ROUGH["lining"], 0.03 * tl.fbm(Pm[li], 0.8, 2, 131)
    dye[li] = "Leather_Primary"

    # ================================================================= the sole: a satin moulding, rubber underneath
    sd = np.flatnonzero(group == G["sole"])
    tone[sd] = TONE["sole"] * (1 + 0.015 * tl.fbm(Pm[sd], 6.0, 2, 140))
    H[sd] = 0.004 * tl.fbm(Pm[sd], 1.2, 2, 142)
    rough[sd] = np.select([region[sd] == R["heel"], region[sd] == R["toplift"]], [ROUGH["heel"], ROUGH["toplift"]],
                          ROUGH["sole"]) + 0.03 * tl.fbm(Pm[sd], 4.0, 2, 141)
    tl_side = sd[region[sd] == R["toplift"]]
    tone[tl_side] = TONE["rubber"]
    rub = tl.load_png(CC0 / "ambientcg_Rubber004/Rubber004_2K-PNG_Displacement.png")[..., 0]
    rub = tl.box_blur(rub - rub.mean(), 1)
    rub /= max(rub.std(), 1e-6)
    rcol = tl.load_png(CC0 / "ambientcg_Rubber004/Rubber004_2K-PNG_Color.png")[..., :3].mean(axis=2)
    rcol = (rcol - rcol.mean()) / max(rcol.std(), 1e-6)
    kr = rub.shape[1] / 75.0                             # ambientcg Rubber004's 75 mm tile, as listed (Dorothy's)
    tr = np.flatnonzero(group == G["tread"])
    tone[tr] = TONE["rubber"] * (1 + 0.05 * tl.bilinear(rcol, umm[tr] * kr, vmm[tr] * kr))
    H[tr] = 0.015 * tl.bilinear(rub, umm[tr] * kr, vmm[tr] * kr)
    rough[tr] = ROUGH["rubber"]
    del rub, rcol
    hid = np.flatnonzero(group == G["hidden"])
    tone[hid], rough[hid], H[hid] = TONE["hidden"], ROUGH["hidden"], 0.0
    dye[np.isin(group, [G["sole"], G["tread"], G["hidden"]])] = "Leather_Secondary"

    # ================================================================= the buckle: gold
    bk = np.flatnonzero(group == G["metal"])
    tone[bk] = TONE["metal"] * (1 + 0.03 * tl.fbm(Pm[bk], 1.5, 2, 150))
    H[bk] = 0.004 * tl.fbm(Pm[bk], 0.6, 2, 151)
    metal[bk] = 1.0
    rough[bk] = ROUGH["metal"] + 0.05 * (tl.fbm(Pm[bk], 0.8, 2, 152) + 1) + 0.12 * (1 - ao[bk])
    dye[bk] = "Metal_Primary"

    # ================================================================= the sock's foot: a fine jersey
    sk = np.flatnonzero(on("sock"))
    K = JERSEY
    kamp, kmid, ksd = tile_amp(lambda w, r: tl.v_stitches(w, r, K["wale"], K["row"]), K["wale"], K["row"], K["tilt"])
    kn = ((tl.v_stitches(umm[sk] / K["wale"], vmm[sk] / K["row"], K["wale"], K["row"]) - kmid) / ksd).astype(np.float32)
    H[sk] = kamp * kn
    tone[sk] = TONE["white"] * (1 + K["tone"] * np.clip(kn, -2.5, 2.5)) * (1 + 0.010 * tl.fbm(Pm[sk], 40.0, 2, 160))
    rough[sk] = ROUGH["knit"]
    dye[sk] = "Cloth_Tertiary"
    rep["jersey"] = dict(K, amp_mm_per_sd=round(float(kamp), 4))

    # ================================================================= the cuff: a 1x1 rib, its wales round the box
    cf = np.flatnonzero(on("cuff"))
    u0, v0, u1, v1 = meta["boxes"]["cuff"]
    cu = (col[cf] + 0.5) / SIZE
    cv = (row[cf] + 0.5) / SIZE
    st = STRAIGHT[R["cuff"]]
    w = (cu - u0) / (u1 - u0) * CUFF["wales"]
    r = (cv - v0) / (v1 - v0) * st["width_mm"] / CUFF["row"]
    wale_mm = st["length_mm"] / CUFF["wales"]
    ramp, rmid, rsd = tile_amp(lambda w_, r_: tl.rib_knit(w_, r_, wale_mm, CUFF["row"], CUFF["rib_share"])[0],
                               wale_mm, CUFF["row"], CUFF["tilt"])
    rh, shade = tl.rib_knit(w, r, wale_mm, CUFF["row"], CUFF["rib_share"])
    H[cf] = ramp * (rh - rmid) / rsd
    tone[cf] = TONE["white"] * (1 - CUFF["shade"] + CUFF["shade"] * shade) * (1 + 0.010 * tl.fbm(Pm[cf], 40.0, 2, 170))
    rough[cf] = ROUGH["knit"] + 0.04 * (1 - shade)
    dye[cf] = "Cloth_Tertiary"
    aspect = (u1 - u0) / (v1 - v0)
    rep["cuff"] = dict(CUFF, wale_mm=round(wale_mm, 3), amp_mm_per_sd=round(float(ramp), 4), box_aspect=round(aspect, 2),
                       band_aspect=round(st["length_mm"] / st["width_mm"], 2))

    # ================================================================= the lace ruffle: scallops and holes cut out
    lc = np.flatnonzero(on("lace"))
    u0, v0, u1, v1 = meta["boxes"]["lace"]
    lu = (col[lc] + 0.5) / SIZE
    lv = (row[lc] + 0.5) / SIZE
    st = STRAIGHT[R["lace"]]
    hem_len, band = st["length_mm"], st["width_mm"]
    up_v = float(np.corrcoef(lv, Pm[lc, 2])[0, 1])               # the island is turned upright: the hem at the box's bottom
    if abs(up_v) < 0.5:
        raise RuntimeError(f"the ruffle's island isn't upright (V against height: {up_v:.2f})")
    h = ((lv - v0) if up_v > 0 else (v1 - lv)) / (v1 - v0) * band       # mm up from the hem, across the band
    s = (lu - u0) / (u1 - u0) * hem_len                                # mm along the hem, round to the back cut
    lobes = int(round(hem_len / LACE["pitch"]))
    pitch = hem_len / lobes
    ph = (s / pitch) % 1.0 - 0.5                                       # -0.5..0.5 across a lobe
    x = ph * pitch                                                     # mm from the lobe's middle
    # the scallop: a circular arc through the lobe's bottom (h 0) and its cusps (h depth), so the distance to it is true
    rc = ((pitch / 2) ** 2 + LACE["depth"] ** 2) / (2 * LACE["depth"])
    edge = rc - np.hypot(x, h - rc)                                              # mm inside the lace (< 0 below the arc)
    eye = np.hypot(x, h - LACE["eye_at"]) - LACE["eye_r"]                       # one round hole a lobe
    x2 = (ph + 0.5) % 0.5 - 0.25                                               # two smaller ones a lobe, a row higher
    eye2 = np.hypot(x2 * pitch, h - LACE["eye2_at"]) - LACE["eye2_r"]
    mp = LACE["mesh"]                                                           # a diamond mesh under the heading
    mu, mv = s / mp, (h - LACE["mesh_from"]) / (mp * 0.866)
    mesh_d = np.full(len(lc), 9.0)
    for k in (-1.0, 0.0, 1.0):                                                  # the nearest hole of three rows: no seams
        mrow = np.floor(mv + 0.5) + k
        mx = (mu + 0.5 * (mrow % 2)) % 1.0 - 0.5
        mrow_h = LACE["mesh_from"] + mrow * mp * 0.866
        live = (mrow >= 0) & (mrow_h <= LACE["mesh_to"] + 1e-6)
        mesh_d = np.where(live, np.minimum(mesh_d, np.hypot(mx * mp, h - mrow_h) - LACE["mesh_r"]), mesh_d)
    hole = ((edge < 0) & (h < rc)) | (eye < 0) | (eye2 < 0) | (mesh_d < 0)
    alpha[lc] = np.where(hole, 0.0, 1.0)
    lace_sh = np.full((n, 2), np.nan, np.float32)                               # (along, up) mm, for the step report
    lace_sh[lc] = np.stack([s, h], 1)

    def ring(dist):
        return np.exp(-(dist / LACE["cord"]) ** 2)
    cord = np.maximum.reduce([ring(np.abs(edge)), ring(np.abs(eye)), ring(np.abs(eye2)), ring(np.abs(mesh_d)),
                              np.exp(-((h - LACE["heading"]) / 0.7) ** 2)])
    petal = np.exp(-((x ** 2) / 5.0 + ((h - 8.3) ** 2) / 3.0))
    netl = np.cos(2 * np.pi * s / 1.1) * np.cos(2 * np.pi * h / 0.95)
    H[lc] = (LACE["ring"] * np.clip(cord, 0, 1) + 0.25 * petal + 0.03 * netl).astype(np.float32)
    tone[lc] = TONE["white"] * (1 + 0.04 * np.clip(cord, 0, 1) + 0.03 * petal - 0.025 * (1 - netl))
    rough[lc] = ROUGH["lace"]
    dye[lc] = "Cloth_Tertiary"
    rep["lace"] = dict(LACE, lobes=lobes, pitch_mm=round(pitch, 3), hem_mm=hem_len, band_mm=band, upright=round(up_v, 3),
                       box_aspect=round((u1 - u0) / (v1 - v0), 2), band_aspect=round(hem_len / band, 2),
                       clear_share=round(float((alpha[lc] < 0.5).mean()), 4))

    # ================================================================= ambient occlusion, normals
    tone = np.clip(tone * (1 - 0.6 * (1 - ao)), 0.02, 1).astype(np.float32)
    rough = np.clip(rough, 0.08, 1).astype(np.float32)
    tl.check_finite(height=H, tone=tone, roughness=rough)
    nrm = tl.height_to_normal(SIZE, idx, H, P, 1 / (tpmm * 1000))
    tilt = tl.tilt_degrees(nrm)
    parts = dict(patent=group == G["patent"], strap_top=(piece == STRAP) & ~np.isin(np.arange(n), wall),
                 lining=group == G["lining"], sole=group == G["sole"], tread=group == G["tread"], buckle=group == G["metal"],
                 sock=on("sock"), cuff=on("cuff"), lace=on("lace") & (alpha > 0.5))
    rep["nm_tilt_deg"] = {k: round(float(tilt[v].mean()), 2) for k, v in parts.items() if v.any()}
    steps = tl.height_steps(SIZE, idx, H, P)
    rep["height_steps"] = {k: int(v[steps].sum()) for k, v in parts.items()}
    log(f"composed {time.time() - t0:.0f} s, tilt {rep['nm_tilt_deg']}, steps {rep['height_steps']}")
    for k, v in parts.items():                       # where they are: read them against the features there (texlib)
        for i in steps[v[steps]][:6]:
            at = f"lace along {lace_sh[i, 0]:.2f} up {lace_sh[i, 1]:.2f} mm, " if k == "lace" else ""
            log(f"  step {k}: {at}xyz mm {np.round(P[i] * 1000, 1).tolist()}, H {H[i]:.3f}")

    # ================================================================= default colours
    dress = json.loads(DRESS_MATERIAL.read_text(encoding="utf-8"))["colors"]
    seen = (ao > 0.7) & (alpha > 0.5) & ~np.isin(group, [G["hidden"], G["lining"], G["tread"]])
    colours, solve = {}, {}
    for name in sorted(set(dye.tolist())):
        sel = seen & (dye == name)
        mean = float(tone[sel].mean())
        target = TARGET.get(name)
        solved = None
        if target is not None:
            solved = [round(float(v), 4) for v in np.clip(tl.lin(np.array(target)) / (mean * tl.cone_weight(tl.CONES[name])), 0, 1)]
        colours[name] = dress[name] if name in SHARED else solved
        solve[name] = dict(texels=int((dye == name).sum()), tone_mean=round(mean, 3), target_srgb=target,
                           source="the dress's default" if name in SHARED else "solved")
    rep["dye"] = solve
    rep["colours_linear"] = colours
    if any(v is None for v in colours.values()):
        raise RuntimeError(f"a dye channel without a colour: {colours}")

    atlas = tl.Atlas(SIZE, idx, 24)
    clear = atlas.clear_block(CLEAR_PX) or tl.free_block(SIZE, idx, CLEAR_PX, 24)
    if clear is None:
        raise RuntimeError(f"no free {CLEAR_PX} px block for the cut-out shader's see-through area")
    rep["clear_block_px"] = dict(x=clear[0], y_from_bottom=clear[1], size=CLEAR_PX)
    maps = tl.encode_maps(atlas, tone, nrm, rough, metal, dye, clear, "Leather_Secondary", CLEAR_PX, alpha=alpha)
    preview = tl.preview_maps(atlas, tone, nrm, dye, colours, alpha=alpha, as_built=True)
    preview["pm"] = maps["PM"]
    log(f"maps {time.time() - t0:.0f} s")
    return maps, preview, colours, rep


def main():
    d = load_bake()
    maps, preview, colours, rep = compose(d)
    folder = OUT or CACHE
    folder.mkdir(parents=True, exist_ok=True)
    for kind, arr in preview.items():
        tl.write_png(folder / f"preview_{kind}.png", arr)
    textures = OUT or PROJECT / "art/textures"
    textures.mkdir(parents=True, exist_ok=True)
    for kind, arr in maps.items():
        tl.write_png(textures / f"{kind}.png", arr)
        log("wrote", textures / f"{kind}.png")
    material = json.loads((PROJECT / "art/material.json").read_text(encoding="utf-8"))
    material["colors"] = colours
    (OUT / "material.json" if OUT else PROJECT / "art/material.json").write_text(json.dumps(material, indent=2) + "\n",
                                                                               encoding="utf-8")
    rep["meta"] = json.loads(str(d["meta"]))
    (OUT / "texture-report.json" if OUT else REVIEW / "stage6-texture-report.json").write_text(json.dumps(rep, indent=1) + "\n",
                                                                                            encoding="utf-8")
    log("report", json.dumps({k: rep[k] for k in ("colours_linear", "nm_tilt_deg", "height_steps", "lace", "cuff")}))


if __name__ == "__main__":
    main()
