"""Aerobics Instructor Outfit, stage 6: the Headband and Wristbands item's BM, NM, PM and MSK at 2048 on the stage-5
UVs (tools/uv_aerobics_sweatbands.py). Plan: projects/aerobics/review/stage1-plan.md §13, §17, §19-20.

Run headless on the workbench. It never saves the .blend:
  tools\\bin\\blender.cmd --background reference\\game\\workbench\\aerobics.blend --python-exit-code 1 \\
      --python tools\\texture_aerobics_sweatbands.py -- [--out=<dir>] [--no-fold] [--material=knit|terry|terry-rib]
      [--as-built]

--material picks the surface (plan §19-20):
- terry (the default; the user picked it from the candidates sheet, "B looks best"): Poly Haven's terry_cloth scan (CC0, reference/cc0/polyhaven_terry_cloth/, a 367 mm tile), its height,
  colour, AO and roughness at real size: plush loops about 1-1.5 mm across. Matte (roughness TERRY_ROUGH).
- terry-rib: the same loops over a soft rib on the knit's wales (the sheet's tiles show a rib across the bands).
- knit (1.0.0.14): the leg warmers' worsted rib, below. In game it read "like rubber" on the bands.
The scan's tile doesn't divide the rings, so near each seam (the ring's and the cross-section's, both hidden: the
back of the head, the palm side, the inner face) it fades into the copy one ring round, keeping its contrast.

The knit is the leg warmers' worsted rib (the user: "the same texture pattern as the leg warmers"; plan §13.3),
from texlib.rib_knit with the warmers' numbers (tools/texture_aerobics_footwear.py, passed in game in 1.0.0.11):
wales about 5.16 mm, rows 3.4 mm, rib share 0.45, Fabric031's fine fuzz on top, scaled to an 11 deg mean NM tilt;
tone 0.95 with the stitch shading, roughness 0.73 [doc] + 0.06 in the valleys.
- **The rib runs across each band**, as the sheet's tiles show: wales along the band's width (v, round the
  cross-section), rows round the ring (u). The fabric turns over the rounded edges onto the inside, so the rows run
  on through the edges.
- **Each ring closes on its seam.** The rib repeats every two wales, so an even number of wales goes round each band
  (headband 114, wristbands 38: the warmers' wale is 5.16 mm), and a whole number of rows round each cross-section.
  The UVs are linear in the outer face's arc length (stage 3), so the wale coordinate is u's share of the strip.
- **The wristbands' soft fold** (the sheet: "a soft fold or two" on the wristband tile and breakdown): two soft
  creases running round the outer face, at FOLDS (share of the band's length from the hand edge, depth mm), each a
  valley with slight shoulders and a slight shade (FOLD_SHADE), wandering a few mm and fading in and out round the
  band. In the maps only: the shell stays
  smooth (close-fitting folds go in the NM, the skill's stage 3 rule). --no-fold leaves them out.
- No baked AO: nothing of the item shades another part of it, and the body isn't baked into an item's maps (the
  terry's own AO, between its loops, is in its tone).
Dye: Cloth_Primary everywhere, fixed to the leotard's default (the Faerun Colors mod's Heartwarder), as the
warmers are, so the three pinks match (plan §12.11). Every amplitude here is the warmers' unless marked [mine].

Writes projects/aerobics-sweatbands/art/textures/{BM,NM,PM,MSK}.png, art/material.json and
projects/aerobics-sweatbands/review/stage6-texture-report.json; the preview albedo and normal go to
reference/game/workbench/build-aerobics-sweatbands-tex/. --out=<dir> writes all of it to <dir> instead. --as-built
draws the preview albedo, and nothing else, as the built DDS reaches the game (texlib.preview_maps); without --out it
replaces the cached preview, which the icon references and review renders read.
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
PROJECT = ROOT / "projects/aerobics-sweatbands"
REPORT = PROJECT / "review/stage6-texture-report.json"
CACHE = ROOT / "reference/game/workbench/build-aerobics-sweatbands-tex"
CC0 = ROOT / "reference/cc0"
OUT = Path(OPTS["out"]).resolve() if "out" in OPTS else None

SIZE = 2048
TEXELS = 3300                                      # per metre at 2048, create_aerobics_sweatbands.TEXELS
PIECES = ["AER_Headband", "AER_Wristband"]
HEADBAND, WRISTBAND = range(len(PIECES))
GROUPS = ["outer", "edge", "inner"]                # uv_aerobics_sweatbands
WALE_MM, ROW_MM, RIB_SHARE, TILT = 5.16, 3.4, 0.45, 11.0   # the warmers' (texture_aerobics_footwear.KNITS["worsted"])
TONE, ROUGH = 0.95, 0.73
DYE_FIXED = {"Cloth_Primary": [1.0, 0.5205047, 0.62460566]}   # texture_aerobics_leotard.DYE_FIXED (Heartwarder)
# The wristbands' folds [mine, after the sheet]: (share of the band's length from the hand edge, depth mm)
FOLDS = [] if "no-fold" in OPTS else [(0.38, 1.30), (0.70, 0.75)]
FOLD_SIGMA, FOLD_WANDER = 2.6, 2.0                 # mm: the valley's half-width, how far its line wanders [mine]
FOLD_SHADE = 0.06                                  # the deepest valley's tone dip [mine]
BAND_LEN, BAND_PAST = 75.0, 3.0                    # mm: create_aerobics_sweatbands.WRIST_LEN, WRIST_PAST
MATERIAL = OPTS.get("material", "terry")
assert MATERIAL in ("knit", "terry", "terry-rib"), MATERIAL
TERRY_DIR, TERRY_TILE_MM = CC0 / "polyhaven_terry_cloth", 367.05   # Poly Haven info "dimensions" [doc]
TERRY_TILT = 14.0                                  # deg, the loops' mean NM slope [mine; the knit wears 11]
TERRY_AO, TERRY_ROUGH, TERRY_ROUGH_VAR = 1.0, 0.85, 0.5   # AO power into the tone; roughness, its scan spread [mine]
TERRY_RIB_TILT, TERRY_RIB_SHADE = 6.0, 0.08        # terry-rib: the rib's own slope (deg) and its valleys' shade [mine]
SEAM_BLEND_MM = 20.0                               # the scan's fade into its copy one ring round [mine]


def log(*a):
    print("OUT", *a, flush=True)


def block(m):
    """The piece's UV block (u0, v0, u1, v1) over its laid-out faces."""
    loops = np.concatenate([np.arange(m["ls"][f], m["ls"][f] + m["lt"][f]) for f in m["laid"]])
    uv = m["uv"][loops]
    return float(uv[:, 0].min()), float(uv[:, 1].min()), float(uv[:, 0].max()), float(uv[:, 1].max())


def load_terry():
    """The terry scan's channels at unit SD round their mean, box-filtered to about the bands' texel (0.30 mm)."""
    chans = {"disp": ("terry_cloth_disp_2k.png", "r"), "diff": ("terry_cloth_diff_2k.jpg", "rgb"),
             "ao": ("terry_cloth_ao_2k.jpg", "r"), "rough": ("terry_cloth_rough_2k.jpg", "r")}
    z, stats = {}, {}
    for name, (file, kind) in chans.items():
        a = tl.load_png(TERRY_DIR / file)
        a = a[..., :3].mean(axis=2) if kind == "rgb" else a[..., 0]
        a = tl.box_blur(a, 1)
        mean, sd = float(a.mean()), max(float(a.std()), 1e-6)
        z[name], stats[name] = (a - mean) / sd, (mean, sd)
    return dict(z=z, stats=stats, px_per_mm=z["disp"].shape[1] / TERRY_TILE_MM)


def terry_sample(t, u, v, around, across, off):
    """Each channel at (u, v) mm on a band, faded into the copy one ring round (u) and one cross-section round (v)
    over SEAM_BLEND_MM before each seam, so the seam's two sides match; the fade keeps the contrast."""
    k = t["px_per_mm"]
    su = tl.smoothstep(around - SEAM_BLEND_MM, around, u)
    sv = tl.smoothstep(across - SEAM_BLEND_MM, across, v)

    def mix(a, b, s):
        return (a * (1 - s) + b * s) / np.sqrt((1 - s) ** 2 + s ** 2)
    out = {}
    for name, img in t["z"].items():
        def at(du, dv):
            return tl.bilinear(img, (u - du + off[0]) * k, (v - dv + off[1]) * k)
        out[name] = mix(mix(at(0, 0), at(around, 0), su), mix(at(0, across), at(around, across), su), sv)
    return out


def main():
    t0 = time.time()
    coll = sorted(o.name for o in bpy.data.collections["AER_Sweatbands"].objects if o.type == "MESH")
    assert coll == sorted(PIECES), f"AER_Sweatbands holds {coll}"
    meshes = [tl.mesh_arrays(bpy.data.objects[PIECES[HEADBAND]], {"group": "AER_UVGroup"}),
              tl.mesh_arrays(bpy.data.objects[PIECES[WRISTBAND]], {"group": "AER_UVGroup"}, mirrored=True)]
    tex = tl.bake_texels(meshes, SIZE)
    idx, piece, face, P, N = tex["idx"].astype(np.int64), tex["piece"], tex["face"], tex["P"], tex["N"]
    n = len(idx)
    log(f"{n} texels covered ({100 * n / SIZE ** 2:.1f}%), {time.time() - t0:.0f} s")
    row, col = idx // SIZE, idx % SIZE
    U, V = (col + 0.5) / SIZE, (row + 0.5) / SIZE
    Pm = (P * 1000).astype(np.float32)
    group = np.zeros(n, np.uint8)
    w = np.zeros(n, np.float64)                    # wale coordinate (round the ring)
    r = np.zeros(n, np.float64)                    # row coordinate (round the cross-section)
    u_mm = np.zeros(n, np.float64)
    v_mm = np.zeros(n, np.float64)
    rep = {"bands": {}}
    for p, m in enumerate(meshes):
        sel = piece == p
        group[sel] = m["group"][face[sel]]
        u0, v0, u1, v1 = block(m)
        around = (u1 - u0) * SIZE / TEXELS * 1000   # mm round the outer face's middle row
        across = (v1 - v0) * SIZE / TEXELS * 1000   # mm round the cross-section
        wales = 2 * max(1, round(around / WALE_MM / 2))
        rows = max(1, round(across / ROW_MM))
        w[sel] = (U[sel] - u0) / (u1 - u0) * wales
        r[sel] = (V[sel] - v0) / (v1 - v0) * rows
        u_mm[sel] = (U[sel] - u0) / (u1 - u0) * around
        v_mm[sel] = (V[sel] - v0) / (v1 - v0) * across
        rep["bands"][PIECES[p]] = dict(around_mm=round(around, 1), across_mm=round(across, 1), wales=wales,
                                       wale_mm=round(around / wales, 3), rows=rows, row_mm=round(across / rows, 3))
    log("bands", json.dumps(rep["bands"]))

    if MATERIAL == "knit":
        # ---- the rib (texlib.rib_knit, the warmers' numbers), with the yarn's fuzz
        f031 = tl.box_blur(tl.load_png(CC0 / "ambientcg_Fabric031/Fabric031_2K-JPG_Displacement.jpg")[..., 0], 1)
        f031 = (f031 - f031.mean()) / max(float(f031.std()), 1e-6)
        hk = np.zeros(n, np.float32)
        shade = np.zeros(n, np.float32)
        for p, m in enumerate(meshes):
            sel = np.flatnonzero(piece == p)
            wmm, rmm = rep["bands"][PIECES[p]]["wale_mm"], rep["bands"][PIECES[p]]["row_mm"]
            wiggle = tl.fbm(Pm[sel], 30.0, 2, 401 + 10 * p)          # wales and rows are never quite straight
            ww = w[sel] + 0.10 * wiggle
            rr = r[sel] + 0.12 * tl.fbm(Pm[sel], 22.0, 2, 402 + 10 * p)
            rib, sh = tl.rib_knit(ww, rr, wmm, rmm, RIB_SHARE, seed=403 + 10 * p)
            sc = f031.shape[1] / 470.0
            hk[sel] = rib + 0.06 * tl.bilinear(f031, u_mm[sel] * sc, v_mm[sel] * sc)
            shade[sel] = sh
        del f031
        fuzz = tl.fbm(Pm, 0.7, 2, 91)
        tone = TONE * (0.82 + 0.18 * shade) * (1 + 0.025 * fuzz)
        rough = ROUGH + 0.06 * (1 - shade)
        layers = [("knit", hk, TILT)]
    else:
        # ---- terry loops from the scan, at real size; each band from its own place in the tile
        terry = load_terry()
        ch = {k: np.zeros(n, np.float32) for k in terry["z"]}
        for p, m in enumerate(meshes):
            sel = np.flatnonzero(piece == p)
            b = rep["bands"][PIECES[p]]
            got = terry_sample(terry, u_mm[sel], v_mm[sel], b["around_mm"], b["across_mm"], (131.0 * p, 67.0 * p))
            for k in ch:
                ch[k][sel] = got[k]
        st = terry["stats"]
        diff_rel = 1 + ch["diff"] * st["diff"][1] / st["diff"][0]
        ao = np.clip(st["ao"][0] + ch["ao"] * st["ao"][1], 0.05, 1)
        tone = TONE * diff_rel * ao ** TERRY_AO
        rough = TERRY_ROUGH + TERRY_ROUGH_VAR * ch["rough"] * st["rough"][1]
        layers = [("terry", ch["disp"], TERRY_TILT)]
        rep["terry"] = dict(scan="polyhaven terry_cloth 2k", tile_mm=TERRY_TILE_MM, tilt_target=TERRY_TILT,
                            ao_power=TERRY_AO, roughness=TERRY_ROUGH, roughness_spread=TERRY_ROUGH_VAR,
                            seam_blend_mm=SEAM_BLEND_MM)
        if MATERIAL == "terry-rib":
            # a soft rib on the knit's wales (an even count round each ring), flat-topped, never quite straight
            rib01 = np.zeros(n, np.float32)
            for p, m in enumerate(meshes):
                sel = np.flatnonzero(piece == p)
                ww = w[sel] + 0.10 * tl.fbm(Pm[sel], 30.0, 2, 401 + 10 * p)
                rib01[sel] = 0.5 + 0.5 * np.tanh(1.6 * np.cos(math.pi * ww)) / math.tanh(1.6)
            tone = tone * (1 - TERRY_RIB_SHADE * (1 - rib01))
            layers.append(("rib", rib01 - 0.5, TERRY_RIB_TILT))
            rep["terry"].update(rib_tilt_target=TERRY_RIB_TILT, rib_valley_shade=TERRY_RIB_SHADE)

    # ---- the wristbands' soft folds, round the outer face (NM only)
    rig = bpy.data.objects["Armature"]
    wrist = np.array(rig.matrix_world @ rig.data.bones["Wrist_L"].head_local)
    elbow = np.array(rig.matrix_world @ rig.data.bones["Elbow_L"].head_local)
    axis = (wrist - elbow) / np.linalg.norm(wrist - elbow)       # toward the hand
    fold = np.zeros(n, np.float32)
    valley = np.zeros(n, np.float32)
    W = np.flatnonzero(piece == WRISTBAND)
    if FOLDS:
        rel = P[W] - wrist
        t = rel @ axis * 1000                                     # mm along the forearm, + toward the hand
        out = rel - np.outer(rel @ axis, axis)
        out /= np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-9)
        facing = np.einsum("ij,ij->i", N[W].astype(np.float64), out)
        on_top = tl.smoothstep(0.2, 0.6, facing)                  # the outer face and the outer half of the edges
        for k, (share, depth) in enumerate(FOLDS):
            centre = BAND_PAST - share * BAND_LEN + FOLD_WANDER * tl.fbm(Pm[W], 28.0, 2, 501 + k)
            strength = np.clip(0.65 + 0.55 * tl.fbm(Pm[W], 35.0, 2, 511 + k), 0.15, 1.0)   # fades in and out
            x = (t - centre) / FOLD_SIGMA
            profile = -np.exp(-x ** 2) + 0.35 * np.exp(-((np.abs(x) - 2.0)) ** 2)
            fold[W] += (depth * strength * profile * on_top).astype(np.float32)
            valley[W] = np.maximum(valley[W], strength * np.exp(-x ** 2) * on_top * depth / FOLDS[0][1])
        tone[W] *= 1 - FOLD_SHADE * valley[W]                     # the valley a shade darker
        rep["folds"] = dict(at_share_from_hand_edge_and_depth_mm=FOLDS, sigma_mm=FOLD_SIGMA, wander_mm=FOLD_WANDER,
                            valley_shade=FOLD_SHADE)

    # ---- height to normal: each layer scaled to its own tilt over the outer faces, then the folds in mm
    texel_m = np.full(n, 1 / TEXELS, np.float32)
    outer = group == GROUPS.index("outer")
    scales = {}
    for name, h, target in layers:
        scale = 0.4
        for _ in range(4):
            H = (scale * h).astype(np.float32)
            nrm = tl.height_to_normal(SIZE, idx, H, P, texel_m)
            got = float(tl.tilt_degrees(nrm)[outer].mean())
            log(f"  {name} scale {scale:.4f} mm: tilt {got:.2f} deg (target {target})")
            if abs(got - target) < 0.15:
                break
            scale *= math.tan(math.radians(target)) / math.tan(math.radians(max(got, 0.1)))
        scales[name] = scale
    H = sum(scales[name] * h for name, h, _ in layers)
    H = (H + fold).astype(np.float32)
    nrm = tl.height_to_normal(SIZE, idx, H, P, texel_m)
    tl.check_finite(height=H, tone=tone, roughness=rough)
    tilt = tl.tilt_degrees(nrm)
    if MATERIAL == "knit":
        rep["knit"] = dict(wale_mm_target=WALE_MM, row_mm_target=ROW_MM, rib_share=RIB_SHARE, tilt_target=TILT,
                           height_scale_mm=round(scales["knit"], 4))
    else:
        rep["terry"]["height_scale_mm"] = {k: round(v, 4) for k, v in scales.items()}
    rep["material"] = MATERIAL
    rep["nm_tilt_deg"] = {f"{PIECES[p][4:]} {g}": round(float(tilt[(piece == p) & (group == k)].mean()), 2)
                          for p in range(len(PIECES)) for k, g in enumerate(GROUPS)}
    if FOLDS:
        band = (piece == WRISTBAND) & (np.abs(fold) > 0.05)
        rep["nm_tilt_deg"]["Wristband in the folds"] = round(float(tilt[band].mean()), 2)
    steps = tl.height_steps(SIZE, idx, H, P)
    rep["height_steps"] = {PIECES[p]: int((piece[steps] == p).sum()) for p in range(len(PIECES))}
    if len(steps):                                 # where they are: at a seam (a mismatch) or out in the cloth
        near = np.zeros(n, bool)
        for p in range(len(PIECES)):
            b = rep["bands"][PIECES[p]]
            sel = piece == p
            du = np.minimum(u_mm, b["around_mm"] - u_mm)
            dv = np.minimum(v_mm, b["across_mm"] - v_mm)
            near |= sel & ((du < 2.0) | (dv < 2.0))
        st_mask = np.zeros(n, bool)
        st_mask[steps] = True
        rep["height_steps_within_2mm_of_a_seam"] = int((st_mask & near).sum())
        rep["height_step_tilt_deg"] = round(float(tl.tilt_degrees(nrm)[st_mask].mean()), 1)
    log(f"  normals {time.time() - t0:.0f} s, tilt {rep['nm_tilt_deg']}, steps {rep['height_steps']}")

    # ---- maps
    dye = np.full(n, "Cloth_Primary", object)
    metal = np.zeros(n, np.float32)
    tone = np.clip(tone, 0.02, 1)
    rough = np.clip(rough, 0.08, 1)
    rep["regions"] = {"Cloth_Primary": dict(texels=n, bm_mean_srgb=round(float(tone[group != 2].mean()), 3),
                                            roughness_mean=round(float(rough[group != 2].mean()), 3), fixed=True)}
    atlas = tl.Atlas(SIZE, idx, 24)
    size = 128                                     # the cut-out shader needs some see-through texels (>= 0.1%)
    clear = atlas.clear_block(size, 16) or tl.free_block(SIZE, idx, size, 24)
    if clear is None:
        raise RuntimeError(f"no free {size} px block for the cut-out shader's see-through area")
    rep["clear_block_px"] = dict(x=clear[0], y_from_bottom=clear[1], size=size,
                                 percent=round(100 * size * size / SIZE ** 2, 3))
    maps = tl.encode_maps(atlas, tone, nrm, rough, metal, dye, clear, "Cloth_Primary", size)
    preview = tl.preview_maps(atlas, tone, nrm, dye, DYE_FIXED, as_built="as-built" in OPTS)
    folder = OUT or PROJECT / "art/textures"
    folder.mkdir(parents=True, exist_ok=True)
    for kind, arr in maps.items():
        tl.write_png(folder / f"{kind}.png", arr)
        log("wrote", folder / f"{kind}.png")
    (OUT or CACHE).mkdir(parents=True, exist_ok=True)
    for kind, arr in preview.items():
        tl.write_png((OUT or CACHE) / f"preview_{kind}.png", arr)
    material = {"shader": "CHAR_BASE_AlphaTest_2S", "normal_encoding": "bg3-ag", "mask_slots": [],
                "colors": DYE_FIXED}
    (OUT / "material.json" if OUT else PROJECT / "art/material.json").write_text(
        json.dumps(material, indent=2) + "\n", encoding="utf-8")
    (OUT / "texture-report.json" if OUT else REPORT).write_text(json.dumps(rep, indent=2) + "\n", encoding="utf-8")
    log("report", json.dumps(rep))
    log(f"done {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
