"""Dorothy's Red Boots, stage 6: BM, NM, PM and MSK at 2048 on the stage-5 UVs (tools/uv_dorothy_red_boots.py).

Run headless on the workbench. It never saves the .blend:
  tools\\bin\\blender.cmd --background reference\\game\\workbench\\dorothy.blend --python-exit-code 1 \\
      --python tools\\texture_dorothy_red_boots.py -- [--rebake | --keep-bake] [--patent-srgb=r,g,b] \\
      [--patent-rough=x] [--as-built] [--out=<dir>]

The same steps as the lace-ups (tools/texture_dorothy_boots.py, the worked example; the shared steps are
in the skill's texlib, walk-through in references/texturing.md). What is particular to these boots:

1. Bake, cached in reference/game/workbench/build-dorothy-redboots-tex/bake.npz (redone when the
   workbench is newer, or with --rebake; --keep-bake uses it anyway).
   - The left boot's triangles are rasterised at 2048 with the rest position, corner normal, piece, UV
     group (DOR_UVGroup) and region (DOR_Region) of each texel. The right boot shares the UVs.
   - The upper's two real seams are found from its UV seams: the centre back (outer to outer) and the
     collar fold (outer to lining). Each outer texel gets its distance to the nearest one and the arc
     length along it, in 3D, so stitching runs on across islands.
   - Cycles bakes ambient occlusion at 2048.
2. Compose height, tone, roughness and dye region per texel, then the tangent-space normal from height.
3. Write projects/dorothy-red-boots/art/textures/{BM,NM,PM,MSK}.png, the default dye colours into
   art/material.json and review/texture-report.json; the preview albedo and normal go to the cache.
   --out=<dir> sends all of it to <dir> instead, for a preview. --as-built draws the preview albedo, and
   nothing else, as the built DDS reaches the game (texlib.preview_maps); without --out it replaces the
   cached preview, which the icon references and review renders read.

The material (agreed in the stage-1 plan, 2026-11-20): glossy patent leather on the upper, the block heel
cover and the sole edge behind the heel breast, dyed Leather_Primary; a black sole edge, outsole and
top-lift, dyed Leather_Secondary. The references (art/source/reference/) show a smooth, mirror-like
upper with soft ripples where the ankle bends and no visible stitching; the stitch rows below (a back
seam and a collar topstitch) are my choice, as on real pull-on boots, kept quiet. Amplitudes, pitches,
tones and roughness values are mine unless a comment says otherwise.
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

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPTS = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in ARGS if a.startswith("--"))
SLUG = "dorothy-red-boots"
PROJECT = ROOT / "projects" / SLUG
CACHE = ROOT / "reference/game/workbench/build-dorothy-redboots-tex"
CC0 = ROOT / "reference/cc0"
WORKBENCH = Path(bpy.data.filepath)

SIZE, AO_SIZE, AO_DISTANCE, AO_SAMPLES = 2048, 2048, 0.04, 128
PIECES = ["DOR_RedBootUpper", "DOR_RedBootSole"]
UPPER, SOLE = range(2)
GROUPS = ["upper", "lining", "edge", "edge_heel", "footbed", "underside", "heel", "toplift", "heel_top"]
G = {g: i for i, g in enumerate(GROUPS)}
SEAM = dict(none=0, back=1, collar=2)
RIG = "Armature"
# The alpha-tested shader needs some see-through texels: the builder wants 0.1% of the map
# (bg3outfits/assets.py check_cutout), 65 px square at 2048; 96 px is 0.22%.
CLEAR_PX = 96

# Default look, sRGB, per dye region. Leather_Primary is the turnaround sheet's cherry red (the median of its
# boot pixels, stage 1, 2026-11-20); the user chose it over the photo's darker oxblood. It is a lit colour,
# glossy highlights included, so as a base colour it renders a little darker than the sheet. The black of the
# sole is mine (the sheet's bottom view and the photo show a near-black sole edge).
TARGET = {"Leather_Primary": (0.365, 0.082, 0.09), "Leather_Secondary": (0.04, 0.035, 0.035)}
# Patent leather's base roughness: 0.10 (stage-1 plan [mine]); creases, stitching and toe scuffs add to it.
PATENT_ROUGH = 0.10
if "patent-srgb" in OPTS:
    TARGET["Leather_Primary"] = tuple(float(c) for c in OPTS["patent-srgb"].split(","))
PATENT_ROUGH = float(OPTS.get("patent-rough", PATENT_ROUGH))
OUT = Path(OPTS["out"]).resolve() if "out" in OPTS else None


def log(*a):
    print("OUT", *a, flush=True)


# ----------------------------------------------------------------------------------------------- bake

def upper_seams(m):
    """The upper's UV seams among its left faces, as vertex pairs: back (outer to outer: the centre-back cut)
    and collar (outer to lining: the fold at the collar top). Lining-to-lining cuts are left out."""
    corner, by_edge = {}, {}
    for f in range(m["nl"]):
        for L in range(m["ls"][f], m["ls"][f] + m["lt"][f]):
            corner[(f, int(m["lv"][L]))] = m["uv"][L]
            by_edge.setdefault(int(m["le"][L]), []).append(f)
    pairs = {"back": [], "collar": []}
    for e, fs in by_edge.items():
        if len(fs) != 2:
            continue
        a, b = (int(v) for v in m["ev"][e])
        f, g = fs
        if (np.abs(corner[(f, a)] - corner[(g, a)]).max() < 1e-6
                and np.abs(corner[(f, b)] - corner[(g, b)]).max() < 1e-6):
            continue
        lining = int(m["group"][f] == G["lining"]) + int(m["group"][g] == G["lining"])
        if lining == 0:
            pairs["back"].append((a, b))
        elif lining == 1:
            pairs["collar"].append((a, b))
    return pairs


def bake():
    t0 = time.time()
    meshes = [tl.mesh_arrays(bpy.data.objects[n], {"group": "DOR_UVGroup", "region": "DOR_Region"}, mirrored=True)
              for n in PIECES]
    log(f"raster {sum(int((m['tp'] < m['nl']).sum()) for m in meshes)} triangles at {SIZE}")
    tex = tl.bake_texels(meshes, SIZE)
    idx, piece, face, P, N = tex["idx"], tex["piece"], tex["face"], tex["P"], tex["N"]
    n = len(idx)
    log(f"  {n} texels covered ({100 * n / SIZE ** 2:.1f}%), {time.time() - t0:.0f} s")
    group = np.zeros(n, np.uint8)
    region = np.zeros(n, np.uint8)
    for p, m in enumerate(meshes):
        sel = np.flatnonzero(piece == p)
        group[sel] = m["group"][face[sel]]
        region[sel] = m["region"][face[sel]]

    up = meshes[UPPER]
    pairs = upper_seams(up)
    polys = {k: tl.chains(v) for k, v in pairs.items() if v}
    meta = {"seam_edges": {k: len(v) for k, v in pairs.items()},
            "seam_chains": {k: len(v) for k, v in polys.items()}}
    for k, chains in polys.items():
        pts = up["co"][np.concatenate(chains)] * 1000
        meta[f"{k}_seam_range_mm"] = dict(y=[round(float(pts[:, 1].min()), 1), round(float(pts[:, 1].max()), 1)],
                                          z=[round(float(pts[:, 2].min()), 1), round(float(pts[:, 2].max()), 1)])
    samples = tl.merge_samples(*[tl.sample_chains(polys[k], up["co"], SEAM[k]) for k in ("back", "collar") if k in polys])
    st_d = np.full(n, np.inf, np.float32)
    st_s = np.zeros(n, np.float32)
    st_c = np.zeros(n, np.uint8)
    q = np.flatnonzero((piece == UPPER) & (group == G["upper"]))
    d, s, c = tl.kd_query(samples, P[q])
    st_d[q], st_s[q], st_c[q] = d * 1000, s * 1000, c
    rig = bpy.data.objects[RIG]
    meta["toes_y_mm"] = round(float((rig.matrix_world @ rig.data.bones["Toes_L"].head_local).y) * 1000, 2)
    log(f"  seams {meta}, {len(q)} texels measured, {time.time() - t0:.0f} s")

    log(f"bake ambient occlusion at {AO_SIZE}, {AO_SAMPLES} samples, distance {AO_DISTANCE} m")
    ao_img = tl.bake_ao(meshes, AO_SIZE, AO_DISTANCE, AO_SAMPLES, "DOR_RedTexBake")
    log(f"  ao done {time.time() - t0:.0f} s")
    CACHE.mkdir(parents=True, exist_ok=True)
    np.savez(CACHE / "bake.npz", idx=idx.astype(np.int32), P=P.astype(np.float32), N=N.astype(np.float16),
             piece=piece.astype(np.uint8), group=group, region=region, st_d=st_d, st_s=st_s, st_c=st_c,
             ao_img=ao_img.astype(np.float16), meta=json.dumps(meta))
    log(f"cached {CACHE / 'bake.npz'} {time.time() - t0:.0f} s")


def load_bake():
    cache = CACHE / "bake.npz"
    stale = cache.is_file() and cache.stat().st_mtime < WORKBENCH.stat().st_mtime and "keep-bake" not in OPTS
    if "rebake" in OPTS or not cache.is_file() or stale:
        bake()
    z = np.load(cache)
    return {k: z[k] for k in z.files}


# --------------------------------------------------------------------------------------------- compose

RUBBER_TILE_MM = 75.0     # ambientcg Rubber004, as listed


def compose(d):
    t0 = time.time()
    rep = {}
    idx = d["idx"].astype(np.int64)
    n = len(idx)
    row, col = idx // SIZE, idx % SIZE
    P = d["P"].astype(np.float64)
    Pm = (P * 1000).astype(np.float32)
    Nn = d["N"].astype(np.float32)
    piece, group = d["piece"], d["group"]
    st_d, st_s, st_c = d["st_d"], d["st_s"], d["st_c"]
    meta = json.loads(str(d["meta"]))

    uvrep = json.loads((PROJECT / "review/uv-report.json").read_text(encoding="utf-8"))["groups"]
    tpmm = np.array([uvrep[g]["texels_per_m"] / 1000 for g in GROUPS], np.float32)[group]
    umm, vmm = col / tpmm, row / tpmm
    ao = tl.sample_ao(d["ao_img"].astype(np.float32), idx, SIZE)

    H = np.zeros(n, np.float32)                 # height, mm
    tone = np.full(n, 0.5, np.float32)          # base colour, sRGB value (greyscale)
    rough = np.full(n, 0.8, np.float32)
    metal = np.zeros(n, np.float32)
    dye = np.full(n, "Leather_Secondary", object)

    outer = (piece == UPPER) & (group == G["upper"])
    patent = outer | np.isin(group, [G["heel"], G["edge_heel"]])
    lining = group == G["lining"]

    # ---- patent leather: a mirror finish whose reflections wobble a little (a faint orange peel and a
    # slow waviness of the formed leather), creases where the foot flexes, quiet seams
    A = np.flatnonzero(patent)
    pA = Pm[A]
    H[A] = 0.006 * tl.fbm(pA, 1.6, 2, 101) + 0.10 * tl.fbm(pA, 22.0, 2, 102)
    tone[A] = 0.78 * (1 + 0.012 * tl.fbm(pA, 30.0, 2, 103))
    rough[A] = PATENT_ROUGH + 0.012 * tl.fbm(pA, 9.0, 2, 104)
    dye[A] = "Leather_Primary"

    # flex creases across the vamp at the ball: few, broad and soft, as patent creases
    y_heel, y_toe = float(Pm[outer, 1].min()), float(Pm[outer, 1].max())
    ball = meta["toes_y_mm"] + 5.0                       # the skin's ball blend centre (BALL_SHIFT 5 mm)
    vamp = np.flatnonzero(outer & (Pm[:, 1] > ball - 35) & (Nn[:, 2] > 0.25))
    top = vamp[Nn[vamp, 2] > 0.6]
    bins = np.round(Pm[top, 1] / 5).astype(int)
    keys = np.unique(bins)
    vals = np.array([float(np.median(Pm[top[bins == b], 0])) for b in keys])
    x_rel = Pm[vamp, 0] - np.interp(Pm[vamp, 1] / 5, keys, vals)
    crease = np.zeros(n, np.float32)
    rng = np.random.default_rng(17)
    for i, dy in enumerate((-9.0, 0.0, 8.5)):
        y_i = ball + dy + rng.uniform(-1, 1)
        half = rng.uniform(22, 30)
        depth, width = rng.uniform(0.6, 1.0), rng.uniform(1.1, 1.6)
        y_eff = Pm[vamp, 1] + 2.0 * np.sin(x_rel / 10 + rng.uniform(0, 6.3)) + 1.2 * tl.fbm(Pm[vamp], 14.0, 2, 110 + i)
        along = tl.smoothstep(half, half * 0.5, np.abs(x_rel + rng.uniform(-4, 4)))
        crease[vamp] = np.maximum(crease[vamp], depth * np.exp(-((y_eff - y_i) / width) ** 2) * along)
    n_crease = int((crease > 0.1).sum())

    # ankle ripples: soft rings across the front and sides where the vamp meets the shaft (the photo's
    # curved highlights at the ankle), fading round to the back
    front = np.flatnonzero(outer & (Pm[:, 2] > 100) & (Pm[:, 2] < 185) & (Nn[:, 1] > -0.2))
    ripple = np.zeros(n, np.float32)
    for i, (z_i, a_i) in enumerate(((122, 1.0), (133, 0.9), (146, 0.7), (160, 0.45))):
        z_eff = Pm[front, 2] + 1.8 * np.sin(Pm[front, 0] / 8 + 1.7 * i) + 1.6 * tl.fbm(Pm[front], 12.0, 2, 120 + i)
        ripple[front] = np.maximum(ripple[front], a_i * np.exp(-((z_eff - z_i) / 2.2) ** 2)
                                   * tl.smoothstep(-0.2, 0.45, Nn[front, 1]))
    H -= 0.20 * crease + 0.22 * ripple
    tone -= 0.03 * crease + 0.015 * ripple
    rough += 0.05 * crease + 0.02 * ripple
    rep["creases"] = dict(ball_y_mm=round(ball, 1), crease_texels=n_crease, ripple_texels=int((ripple > 0.1).sum()))

    # seams: a closed centre-back seam with a stitch row each side, and a topstitch 4 mm under the collar fold.
    # The thread is matt against the patent and a shade darker.
    thread = np.zeros(n, np.float32)
    hole = np.zeros(n, np.float32)

    def rows(sel, offsets, pitch=2.8, width=0.5):
        for off in offsets:
            t_, h_ = tl.stitch(st_d[sel], st_s[sel], off, pitch, width)
            thread[sel] = np.maximum(thread[sel], t_)
            hole[sel] = np.maximum(hole[sel], h_)
    back = np.flatnonzero(st_c == SEAM["back"])
    H[back] -= 0.18 * np.exp(-(st_d[back] / 0.35) ** 2)
    tone[back] -= 0.12 * np.exp(-(st_d[back] / 0.3) ** 2)
    rough[back] += 0.10 * np.exp(-(st_d[back] / 0.35) ** 2)
    rows(back, (1.8,))
    coll = np.flatnonzero(st_c == SEAM["collar"])
    tone[coll] -= 0.05 * (1 - tl.smoothstep(0.0, 1.0, st_d[coll]))
    rows(coll, (4.0,))
    H += 0.10 * thread - 0.08 * hole
    tone += -0.06 * thread - 0.25 * hole
    rough = np.where(thread > 0.3, 0.55, rough)
    rep["stitch_texels"] = int((thread > 0.3).sum())

    # wear: the patent dulls a little at the toe tip and the heel's back edge
    toe = tl.smoothstep(y_toe - 18, y_toe - 2, Pm[A, 1]) * tl.smoothstep(45, 15, Pm[A, 2])
    heel_back = tl.smoothstep(y_heel + 10, y_heel + 1, Pm[A, 1]) * tl.smoothstep(25, 6, Pm[A, 2])
    rough[A] += 0.10 * toe + 0.08 * heel_back
    tone[A] += 0.02 * toe

    # lining: a soft matt leather, darker, the same dye
    Li = np.flatnonzero(lining)
    tone[Li] = 0.42 * (1 + 0.06 * tl.fbm(Pm[Li], 2.0, 2, 130))
    rough[Li] = 0.85
    H[Li] = 0.03 * tl.fbm(Pm[Li], 0.8, 2, 131)
    dye[Li] = "Leather_Primary"

    # ---- black sole: a smooth painted edge, rubber outsole and top-lift
    rub = tl.load_png(CC0 / "ambientcg_Rubber004/Rubber004_2K-PNG_Displacement.png")[..., 0]
    rub = tl.box_blur(rub - rub.mean(), 1)
    rub /= max(rub.std(), 1e-6)
    rcol = tl.load_png(CC0 / "ambientcg_Rubber004/Rubber004_2K-PNG_Color.png")[..., :3].mean(axis=2)
    rcol = (rcol - rcol.mean()) / max(rcol.std(), 1e-6)
    kr = rub.shape[1] / RUBBER_TILE_MM
    E = np.flatnonzero(group == G["edge"])
    tone[E] = 0.55 * (1 + 0.02 * tl.fbm(Pm[E], 6.0, 2, 140))
    rough[E] = 0.38 + 0.03 * tl.fbm(Pm[E], 4.0, 2, 141)
    H[E] = 0.004 * tl.fbm(Pm[E], 1.2, 2, 142)
    for name, base, r0, amp in (("underside", 0.48, 0.85, 0.012), ("toplift", 0.42, 0.88, 0.015)):
        S = np.flatnonzero(group == G[name])
        tone[S] = base * (1 + 0.05 * tl.bilinear(rcol, umm[S] * kr, vmm[S] * kr))
        rough[S] = r0
        H[S] = amp * tl.bilinear(rub, umm[S] * kr, vmm[S] * kr)
    del rub, rcol
    for name in ("footbed", "heel_top"):
        S = np.flatnonzero(group == G[name])
        tone[S], rough[S], H[S] = 0.40, 0.9, 0.0
    sole_black = np.isin(group, [G["edge"], G["underside"], G["toplift"], G["footbed"], G["heel_top"]])
    dye[sole_black] = "Leather_Secondary"

    # ambient occlusion in the base colour
    tone = np.clip(tone * (1 - 0.75 * (1 - ao)), 0.02, 1)
    rough = np.clip(rough, 0.08, 1)
    tl.check_finite(height=H, tone=tone, roughness=rough)
    log(f"  detail {time.time() - t0:.0f} s")

    # ---- height to tangent-space normal
    nrm = tl.height_to_normal(SIZE, idx, H, P, 1 / (tpmm * 1000))
    tilt = tl.tilt_degrees(nrm)
    plain = patent & (crease < 0.05) & (ripple < 0.05) & (thread < 0.05) & (hole < 0.05) & (st_d > 1.0)
    rep["nm_tilt_deg"] = {name: round(float(tilt[sel].mean()), 2) for name, sel in
                          (("patent", patent), ("patent_plain", plain), ("creases", crease > 0.3),
                           ("ripples", ripple > 0.3), ("edge", group == G["edge"]),
                           ("outsole", np.isin(group, [G["underside"], G["toplift"]])), ("lining", lining))}
    steps = tl.height_steps(SIZE, idx, H, P)
    rep["height_steps"] = {name: int(sel[steps].sum()) for name, sel in
                           (("patent", patent), ("stitched", patent & ((thread > 0.05) | (hole > 0.05))),
                            ("sole", ~patent & ~lining), ("lining", lining))}
    log(f"  normals {time.time() - t0:.0f} s, tilt {rep['nm_tilt_deg']}, steps {rep['height_steps']}")

    # ---- dye colours: base colour x dye = TARGET on average over the texels that show
    seen = ~np.isin(group, [G["footbed"], G["lining"], G["underside"], G["toplift"], G["heel_top"]])
    colours, stats = tl.solve_dye_colours(tone, dye, seen, TARGET)
    rep["regions"] = {name: dict(texels=st["texels"], bm_mean_srgb=st["bm_mean_srgb"],
                                 roughness_mean=round(float(rough[(dye == name) & seen].mean()), 3),
                                 cone_weight_bc1=st["cone_weight_bc1"]) for name, st in stats.items()}
    rep["patent_roughness"] = dict(base=PATENT_ROUGH, mean=round(float(rough[patent].mean()), 3),
                                   p95=round(float(np.percentile(rough[patent], 95)), 3))
    rep["colours_linear"] = colours

    atlas = tl.Atlas(SIZE, idx, 24)
    clear = atlas.clear_block(CLEAR_PX)
    if clear is None:
        raise RuntimeError(f"no free {CLEAR_PX} px block for the cut-out shader's required see-through area")
    rep["clear_block_px"] = dict(x=clear[0], y_from_bottom=clear[1], size=CLEAR_PX)
    maps = tl.encode_maps(atlas, tone, nrm, rough, metal, dye, clear, "Leather_Secondary", CLEAR_PX)
    log(f"  maps filled {time.time() - t0:.0f} s")
    preview = tl.preview_maps(atlas, tone, nrm, dye, colours, as_built="as-built" in OPTS)
    return maps, preview, colours, rep


def main():
    data = load_bake()
    log("compose")
    maps, preview, colours, rep = compose(data)
    folder = OUT or PROJECT / "art/textures"
    folder.mkdir(parents=True, exist_ok=True)
    for kind, arr in maps.items():
        tl.write_png(folder / f"{kind}.png", arr)
        log("wrote", folder / f"{kind}.png")
    for kind, arr in preview.items():
        tl.write_png((OUT or CACHE) / f"preview_{kind}.png", arr)
    mat_path = PROJECT / "art/material.json"
    material = json.loads(mat_path.read_text(encoding="utf-8"))
    material["colors"] = colours
    (OUT / "material.json" if OUT else mat_path).write_text(json.dumps(material, indent=2) + "\n", encoding="utf-8")
    rep["meta"] = json.loads(str(data["meta"]))
    (OUT / "texture-report.json" if OUT else PROJECT / "review/texture-report.json").write_text(
        json.dumps(rep, indent=2), encoding="utf-8")
    log("report", json.dumps(rep))


if __name__ == "__main__":
    main()
