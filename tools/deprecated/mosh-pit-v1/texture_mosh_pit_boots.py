"""Mosh Pit Buckle Boots, stage 6: BM, NM, PM and MSK at 4096 on the stage-5 UVs (tools/uv_mosh_pit_boots.py;
projects/mosh-pit-boots).

Run headless on the workbench. It never saves the .blend:
  tools\\bin\\blender.cmd --background reference\\game\\workbench\\mosh-pit.blend --python-exit-code 1 \\
      --python tools\\texture_mosh_pit_boots.py -- [--rebake] [--wear=tan|grey] [--out=<dir>]

The garment-independent steps are texlib's (.claude/skills/bg3-outfit-blender/scripts/texlib.py, walk-through in
references/texturing.md); Derethee's boots (tools/texture_dorothy_boots.py) are the model. What is particular here:

1. Bake, cached in reference/game/workbench/build-mosh-pit-boots-tex/bake.npz (redone when the workbench is newer, or with
   --rebake). Left boot only: the right one shares the UVs (stage 5). Every texel gets the rest position, corner normal,
   piece, face, UV group and region of the face it lies on; sole texels their place in the sole's station x profile grid
   (texlib.sole_grid); Cycles AO at 2048 (4 cm rays: the straps shade the shaft).
2. Compose. The construction lines are found each run, so they can be moved without a rebake:
   - the rim (where the shaft meets the rolled rim), the centre back (the shell's UV cut) and each strap's outline, from
     mesh edges;
   - the toe cap's and the vamp's seams (planes across the foot) and the heel counter's (a circle in side view), as
     iso-lines on the upper (texlib.level_chains).
   Leather: leather_red_02's pebble grain at its 300 mm tile, a crack network (texlib.crackle), pale scuffs where a boot
   rubs, lapped seams with two stitch rows, the shaft's soft wrinkles, holes punched in the strap tails. Sole: rubber
   (Rubber004 at its 75 mm tile), a stitched welt, the stacked layers' lines and pale scratches. Buckles: aged silver,
   grime in the recesses, pitting. Lining: plain dark cloth.
3. Write art/textures/{BM,NM,PM,MSK}.png, art/material.json's default colours and review/stage6-texture-report.json; the
   previews (preview_albedo as built, preview_normal, preview_pm) go to the cache folder for
   tools/render_sock_hop_poses.py textured=<dir> atlas=item item=MP_Boots. --out=<dir> writes all of it to <dir> instead.

The pale wear (--wear). The user picked tan on 2026-11-28, with grey as the way back if it doesn't look right in game:
- tan (default): the crack lines, the scuffs and the thread on a channel of their own, Leather_Tertiary, its default the
  reference's pale crack colour. A dye can't lighten a texel past its own colour, so under the soot-black leather dye the
  reference's pale crackle needs a channel that is pale. The top item's topstitching is Leather_Tertiary too (plan 5.4), so
  one dye recolours both items' thread.
- grey: the plan 5.4 as written: the wear greyscale on each part's own channel (it comes out dark grey under the black
  dye), the topstitch on Cloth_Secondary with the lining, dark as the spec says.

Dye channels (plan 5.4): Leather_Primary the upper, Leather_Secondary the straps, Metal_Primary the buckles, Cloth_Primary
the sole, Cloth_Secondary the lining (and in grey the thread). Every amplitude, pitch, tone and roughness below is mine
unless a comment says where it comes from.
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
PROJECT = ROOT / "projects/mosh-pit-boots"
REVIEW = PROJECT / "review"
CACHE = ROOT / "reference/game/workbench/build-mosh-pit-boots-tex"
CC0 = ROOT / "reference/cc0"
WORKBENCH = Path(bpy.data.filepath)
OUT = Path(OPTS["out"]).resolve() if "out" in OPTS else None
WEAR = OPTS.get("wear", "tan")
if WEAR not in ("tan", "grey"):
    raise SystemExit(f"--wear=tan or grey, not {WEAR}")

UV = json.loads((REVIEW / "stage5-uv.json").read_text(encoding="utf-8"))
SIZE = int(UV["size"])
AO_SIZE, AO_DISTANCE, AO_SAMPLES = 2048, 0.04, 128          # Derethee's boots
PIECES = ["MP_BootUpper", "MP_BootSole", "MP_BootStraps", "MP_BootBuckles"]        # uv_mosh_pit_boots.py
UPPER, SOLE, STRAPS, BUCKLES = range(4)
COLL = "MP_Boots"
GROUPS = ["leather", "strap", "lining", "sole", "tread", "metal", "hidden"]       # uv_mosh_pit_boots.py
G = {g: i for i, g in enumerate(GROUPS)}
R = dict(upper=60, collar=61, welt=62, midsole=63, outsole=64, footbed=65, strap=66, tail=67, buckle=68, prong=69)
TPM = {g: UV["groups"][g]["texels_per_m"] / 1000 for g in GROUPS}                 # texels a mm, per group
K_SOLE = 12                    # create_mosh_pit_boots.sole_profile's points: spans 0-4 welt, 5-7 midsole, 8-10 outsole
STATIONS = UV["pieces"]["MP_BootSole"]["ring_stations"]
CLEAR_PX = 160                 # the cut-out shader's see-through block, as Derethee's boots at 4096

# ------------------------------------------------------------------------------------- the upper's construction lines
# (y, z) in m, the workbench frame (+y to the toe, z up). Read off image 14's left view (1.75 px/mm: the sole's 278 mm
# over 487 px) and image 13's inner side; the toe at y 0.165 (stage5-uv.json toe_y_mm).
CAP = ((0.098, 0.075), (0.092, 0.030))      # the toe cap: 67 mm behind the toe at the top, 6 mm further back at the welt
VAMP = ((0.078, 0.085), (0.072, 0.030))     # the vamp: 87 mm behind; it crosses the instep 30-40 mm ahead of the low strap
COUNTER = ((-0.130, 0.045), 0.075)          # the heel counter: a circle; it meets the welt 55 mm ahead of the heel (images
#                                             13 and 14: 72 and 49 mm) and the back 125 mm over the bare sole
RIM_ROW = 2.5                  # mm under the rim: the shaft's row (image 14's crop, about 3 mm under the roll's top edge)
LAP_ROWS = (1.8, 4.2)          # a lapped seam's two rows on the upper piece (Derethee's quarter over vamp)
BACK_ROWS = (2.0,)             # the closed centre-back seam: a row each side
STRAP_ROW = 2.5                # mm in from a strap's edge (image 14's crop: 13 px at 5.25 px/mm)
STITCH = dict(pitch=3.5, width=0.7)          # the uppers' and straps' thread (image 14: dashes about 2 mm, pitch 3.5)
WELT_STITCH = dict(pitch=4.8, width=1.0)     # image 14's toe crop: dashes 2.9 mm, pitch 4.8 mm
HOLES = (8.0, 18.0, 28.0)      # mm past the buckle's back edge along each tail (image 14: 7.6 and 17, then the pitch)
HOLE_R = 1.2                   # image 14: holes about 2.5 mm across

# ------------------------------------------------------------------------------------- colours (sRGB) and tones
# The defaults are measured on the reference (plan 5.4: "to be measured again on the reference at stage 6"):
TARGET = dict(
    Leather_Primary=(0.145, 0.145, 0.153),   # #252527: image 12's shaft panel, the middle half of its leather pixels
    Leather_Secondary=(0.145, 0.145, 0.153),  # the straps: the same leather (spec #222223)
    Cloth_Primary=(0.227, 0.224, 0.224),     # #3A3939: image 12's sole panel, the middle half (spec #292929)
    Cloth_Secondary=(0.118, 0.118, 0.118),   # #1E1E1E [mine]: the inside, in shadow in image 13's top view (#0C0C0B)
    Metal_Primary=(0.749, 0.702, 0.659),     # #BFB3A8: the brightest quarter of the buckles' pixels, image 12 panels 2
    #                                          and 4 (a metal's colour is what its highlights show; spec pewter #9E9686)
    Leather_Tertiary=(0.722, 0.686, 0.659))  # #B8AFA8: the pale cracks, between image 12's palest 1% on the leather
#                                              (#A69F99 to #CEC5BB); solved at the crack's core tone, WEAR_CORE
TONE = dict(leather=0.40, wall=0.32, lining=0.35, sole=0.40, tread=0.34, hidden=0.30, metal=0.85, thread=0.78,
            wear=0.90)                       # thread: image 14's rows are a duller tan than its palest cracks
WEAR_FROM, WEAR_EDGE, WEAR_CORE = 0.2, 0.04, 0.85   # tan: wear past WEAR_FROM takes the wear channel; its tone there
#                                              (dark: no step from the leather round it) and at a crack's core, where the
#                                              dye is solved
ROUGH = dict(leather=0.55, wear=0.75, wall=0.60, lining=0.85, sole=0.70, tread=0.86, hidden=0.90, metal=0.30,
             thread=0.70, hole=0.90)         # leather: soft gloss (Derethee's satin 0.60 passed in game; the spec's
#                                              "scuffed soft-gloss" a little less)
GRAIN_TILE_MM, GRAIN_TILT = 300.0, 3.0       # leather_red_02 as listed; Derethee's tilt (leather_red_03 measures 2.1)
RUBBER_TILE_MM = 75.0                        # Rubber004, as listed
CRACK = dict(cell=20.0, half=0.30, fine_cell=7.0, fine_half=0.20, depth=0.04)   # image 14: cells 20-40 mm, lines
#                                              0.6-1.1 mm (1-2 px at 1.75 px/mm)


def log(*a):
    print("OUT", *a, flush=True)


# ----------------------------------------------------------------------------------------------- bake

def bake():
    t0 = time.time()
    listed = {o.name for o in bpy.data.collections[COLL].objects if o.type == "MESH"}
    if listed != set(PIECES):
        raise RuntimeError(f"{COLL} holds {sorted(listed)}, the script's list is {sorted(PIECES)}")
    meshes = [tl.mesh_arrays(bpy.data.objects[n], {"group": "MP_UVGroup", "region": "MP_Region"}, mirrored=True)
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

    sel = np.flatnonzero(piece == SOLE)
    lt, w = tex["tri"][sel], tex["bary"][sel]
    uniq, inv = np.unique(lt, return_inverse=True)
    s, k, prof, j, cum, length = tl.sole_grid(meshes[SOLE], uniq, K_SOLE, STATIONS, ref_k=3)   # 3: the welt's outer edge
    sole_s = np.full(n, np.nan, np.float32)
    sole_k = np.full(n, np.nan, np.float32)
    sole_p = np.full(n, np.nan, np.float32)
    sole_j = np.full(n, -1, np.int16)
    sole_s[sel] = np.einsum("nk,nk->n", w, s[inv])
    sole_k[sel] = np.einsum("nk,nk->n", w, k[inv])
    sole_p[sel] = np.einsum("nk,nk->n", w, prof[inv])
    sole_j[sel] = j[inv][np.arange(len(sel)), np.argmax(w, axis=1)]
    meta = dict(sole_length_mm=round(length, 1), sole_stations=STATIONS,
                sole_profile_mm=[round(float(v), 2) for v in np.median(cum, axis=0)])
    log(f"sole grid {meta}, {time.time() - t0:.0f} s")

    ao_img = tl.bake_ao(meshes, AO_SIZE, AO_DISTANCE, AO_SAMPLES, "MP_BootTexBake", occlude_mirrored=True)
    log(f"ao {time.time() - t0:.0f} s")
    CACHE.mkdir(parents=True, exist_ok=True)
    np.savez(CACHE / "bake.npz", idx=idx.astype(np.int32), P=P.astype(np.float32), N=tex["N"].astype(np.float16),
             piece=piece.astype(np.uint8), face=face.astype(np.int32), group=group, region=region,
             sole_s=sole_s, sole_k=sole_k, sole_p=sole_p, sole_j=sole_j, sole_cum=cum,
             sole_z=meshes[SOLE]["co"][:STATIONS * K_SOLE, 2].reshape(STATIONS, K_SOLE).astype(np.float32),
             ao_img=ao_img.astype(np.float16), meta=json.dumps(meta))
    log(f"cached {CACHE / 'bake.npz'}, {time.time() - t0:.0f} s")


def load_bake():
    cache = CACHE / "bake.npz"
    if "rebake" in OPTS or not cache.is_file() or cache.stat().st_mtime < WORKBENCH.stat().st_mtime:
        bake()
    z = np.load(cache)
    if "sole_z" not in z.files:                       # a cache from before the sole's station heights
        bake()
        z = np.load(cache)
    return {k: z[k] for k in z.files}


# ----------------------------------------------------------------------------------------------- lines

def edge_faces(m):
    """{edge: [left faces]} and each left face's corner UVs by vertex."""
    corner, by_edge = {}, {}
    for f in range(m["nl"]):
        for L in range(m["ls"][f], m["ls"][f] + m["lt"][f]):
            corner[(f, int(m["lv"][L]))] = m["uv"][L]
            by_edge.setdefault(int(m["le"][L]), []).append(f)
    return corner, by_edge


def upper_lines(m):
    """The rim (shaft against rolled rim) and the centre back (a UV cut between two leather faces), as vertex chains."""
    corner, by_edge = edge_faces(m)
    rim, back = [], []
    for e, fs in by_edge.items():
        if len(fs) != 2:
            continue
        f, g = fs
        a, b = (int(v) for v in m["ev"][e])
        if {int(m["region"][f]), int(m["region"][g])} == {R["upper"], R["collar"]} \
                and m["group"][f] == G["leather"] and m["group"][g] == G["leather"]:
            rim.append((a, b))
        cut = not (np.abs(corner[(f, a)] - corner[(g, a)]).max() < 1e-6 and np.abs(corner[(f, b)] - corner[(g, b)]).max() < 1e-6)
        if cut and m["group"][f] == G["leather"] and m["group"][g] == G["leather"]:
            back.append((a, b))
    return tl.chains(rim), tl.chains(back)


def plane_field(line, p):
    """Signed distance (mm) of points p (n, 3; m) from the plane through a seam's two (y, z) points, across x;
    positive toward the toe."""
    (ya, za), (yb, zb) = line
    dy, dz = ya - yb, za - zb
    nrm = np.array([0.0, dz, -dy]) / np.hypot(dy, dz)
    if nrm[1] < 0:
        nrm = -nrm
    return ((p - np.array([0.0, ya, za])) @ nrm) * 1000


def circle_field(circle, p):
    """Signed distance (mm) from a circle in side view (a cylinder along x); positive inside."""
    (yc, zc), r = circle
    return (r - np.hypot(p[:, 1] - yc, p[:, 2] - zc)) * 1000


def face_centres(m, faces):
    return np.array([m["co"][m["lv"][m["ls"][f]:m["ls"][f] + m["lt"][f]]].mean(axis=0) for f in faces])


def level_seam(m, field, keep):
    """An iso-line of field (applied to the mesh's vertices) over the left faces whose centres pass keep(centre)."""
    faces = np.arange(m["nl"])
    faces = faces[keep(face_centres(m, faces))]
    pts, polys = tl.level_chains(m, field(m["co"]), faces)
    return pts, polys


def strap_tops(m):
    """The straps' top islands (the largest: each strap's top and tail, rows x 6 columns; the walls and end caps are
    islands of their own) and the top islands' outlines as vertex chains."""
    faces = list(range(m["nl"]))
    isl, by_edge = tl.face_islands(m, faces)
    count = np.bincount([isl[f] for f in faces])
    tops = set(np.flatnonzero(count > 150).tolist())
    outline = []
    for e, fs in by_edge.items():
        if len(fs) == 2 and isl[fs[0]] == isl[fs[1]]:
            continue
        if any(isl[f] in tops for f in fs):
            outline.append(tuple(int(v) for v in m["ev"][e]))
    return isl, tops, tl.chains(outline)


def poly_info(polys, co):
    out = []
    for p in polys:
        pts = co[p] * 1000
        out.append(dict(points=len(p), length_mm=round(float(np.linalg.norm(np.diff(pts, axis=0), axis=1).sum()), 1),
                        y_mm=[round(float(pts[:, 1].min()), 1), round(float(pts[:, 1].max()), 1)],
                        z_mm=[round(float(pts[:, 2].min()), 1), round(float(pts[:, 2].max()), 1)]))
    return out


# --------------------------------------------------------------------------------------------- compose

def compose(d):
    t0 = time.time()
    rep = {"wear": WEAR}
    idx = d["idx"].astype(np.int64)
    n = len(idx)
    row, col = idx // SIZE, idx % SIZE
    P = d["P"].astype(np.float64)
    Pm = (P * 1000).astype(np.float32)
    Nn = d["N"].astype(np.float32)
    piece, face, group, region = d["piece"], d["face"], d["group"], d["region"]
    tpmm = np.array([TPM[g] for g in GROUPS], np.float32)[group]
    umm, vmm = col / tpmm, row / tpmm
    ao = tl.sample_ao(d["ao_img"].astype(np.float32), idx, SIZE)

    H = np.zeros(n, np.float32)
    tone = np.full(n, TONE["hidden"], np.float32)
    rough = np.full(n, ROUGH["hidden"], np.float32)
    metal = np.zeros(n, np.float32)
    dye = np.full(n, "Cloth_Primary", object)
    pale = np.zeros(n, np.float32)           # 0..1: how far the black finish is worn through to the pale under it
    thread = np.zeros(n, np.float32)
    hole = np.zeros(n, np.float32)

    def rows(sel, dist, arc, offsets, pitch, width):
        for off in offsets:
            t_, h_ = tl.stitch(dist, arc, off, pitch, width)
            thread[sel] = np.maximum(thread[sel], t_)
            hole[sel] = np.maximum(hole[sel], h_)

    up = tl.mesh_arrays(bpy.data.objects["MP_BootUpper"], {"group": "MP_UVGroup", "region": "MP_Region"}, mirrored=True)
    sm = tl.mesh_arrays(bpy.data.objects["MP_BootStraps"], {"group": "MP_UVGroup", "region": "MP_Region"}, mirrored=True)
    shell = np.flatnonzero(group == G["leather"])
    straps = np.flatnonzero(piece == STRAPS)
    leather = np.flatnonzero(np.isin(group, [G["leather"], G["strap"]]))
    y_tip, y_heel = float(Pm[shell, 1].max()), float(Pm[shell, 1].min())
    rep["upper_y_mm"] = [round(y_heel, 1), round(y_tip, 1)]

    # ================================================================= leather: grain, tone, the shaft's wrinkles
    src = tl.load_png(CC0 / "polyhaven_leather_red_02/leather_red_02_disp_4k.png")[..., 0]
    src = tl.box_blur(src - src.mean(), 1)
    src /= src.std()
    amp = tl.tile_slope_amplitude(src, GRAIN_TILE_MM, GRAIN_TILT)
    kg = src.shape[1] / GRAIN_TILE_MM
    grain = tl.bilinear(src, umm[leather] * kg, vmm[leather] * kg)
    rsrc = tl.load_png(CC0 / "polyhaven_leather_red_02/leather_red_02_rough_4k.png")[..., 0]
    rvar = tl.bilinear((rsrc - rsrc.mean()) / max(rsrc.std(), 1e-6), umm[leather] * kg, vmm[leather] * kg)
    del src, rsrc
    pL = Pm[leather]
    H[leather] = amp * grain
    tone[leather] = TONE["leather"] * (1 + 0.04 * grain) * (1 + 0.05 * tl.fbm(pL, 30.0, 2, 11))
    rough[leather] = ROUGH["leather"] + 0.04 * np.clip(rvar, -2, 2)
    dye[shell] = "Leather_Primary"
    dye[straps] = "Leather_Secondary"
    rep["grain_amplitude_mm_per_sd"] = round(float(amp), 4)
    # soft horizontal wrinkles on the shaft above the ankle (images 13-14: a padded, wrinkled shaft) and flex creases
    # across the vamp behind the cap
    sh = shell[Pm[shell, 2] > 120]
    wr = tl.fbm(Pm[sh] * np.array([1.0, 1.0, 3.0], np.float32), 36.0, 2, 12)
    H[sh] += 0.30 * wr * tl.smoothstep(120, 165, Pm[sh, 2])
    vf = shell[(Pm[shell, 1] > 35) & (Pm[shell, 1] < 80) & (Nn[shell, 2] > 0.3)]
    cr = tl.fbm(Pm[vf] * np.array([0.35, 3.0, 1.0], np.float32), 30.0, 2, 13)
    H[vf] -= 0.22 * np.clip(cr, 0, 1) * tl.smoothstep(0.3, 0.6, Nn[vf, 2])

    # ================================================================= the seams of the upper
    rim, back = upper_lines(up)
    cap_pts, cap = level_seam(up, lambda p: plane_field(CAP, p), lambda c: (c[:, 1] > 0.03) & (c[:, 2] < 0.15))
    vamp_pts, vamp = level_seam(up, lambda p: plane_field(VAMP, p), lambda c: (c[:, 1] > 0.03) & (c[:, 2] < 0.15))
    ctr_pts, ctr = level_seam(up, lambda p: circle_field(COUNTER, p), lambda c: (c[:, 1] < -0.02) & (c[:, 2] < 0.20))
    rep["lines"] = dict(rim=poly_info(rim, up["co"]), back=poly_info(back, up["co"]), cap=poly_info(cap, cap_pts),
                        vamp=poly_info(vamp, vamp_pts), counter=poly_info(ctr, ctr_pts))
    log("lines", json.dumps({k: [(p["length_mm"], p["y_mm"], p["z_mm"]) for p in v] for k, v in rep["lines"].items()}))
    on_upper = shell[region[shell] == R["upper"]]
    pU = P[on_upper]

    def near(polys, co, radius=0.012):
        d_, s_, _ = tl.kd_near(tl.sample_chains(polys, co, 1), pU, radius)
        return d_ * 1000, s_ * 1000

    # lapped seams: the rear piece lies over the front one (the cap under the vamp, the vamp under the quarter; image 14's
    # toe crop: each ridge has its rows behind it); the counter over the quarter. Positive sd: on the upper piece.
    in_counter = circle_field(COUNTER, pU) > 0
    for name, polys, co, side in (("cap", cap, cap_pts, -plane_field(CAP, pU)),
                                  ("vamp", vamp, vamp_pts, -plane_field(VAMP, pU)),
                                  ("counter", ctr, ctr_pts, circle_field(COUNTER, pU))):
        dd, ss = near(polys, co)
        over = np.isfinite(dd) & (side > 0)
        under = np.isfinite(dd) & (side <= 0)
        o, u = on_upper[over], on_upper[under]
        H[o] -= 0.32 * (1 - tl.smoothstep(0.0, 1.0, dd[over]))       # the upper piece's edge rounds down onto the other,
        tone[o] *= 1 - 0.15 * (1 - tl.smoothstep(0.0, 0.6, dd[over]))
        H[u] -= 0.32 * np.exp(-(dd[under] / 0.6) ** 2)                # which meets it in a tight crease (no step at d 0)
        pale[o] = np.maximum(pale[o], 0.55 * np.exp(-(dd[over] / 1.0) ** 2) * (0.6 + 0.4 * tl.fbm(Pm[o], 5.0, 2, 41)))
        rows(o, dd[over], ss[over], LAP_ROWS, **STITCH)
        rep.setdefault("seams", {})[name] = dict(texels=int(over.sum() + under.sum()))
    # the centre back: closed, a row each side, only above the counter (it covers the seam below)
    dd, ss = near(back, up["co"])
    ok = np.isfinite(dd) & ~in_counter
    b = on_upper[ok]
    H[b] -= 0.20 * np.exp(-(dd[ok] / 0.4) ** 2)
    tone[b] *= 1 - 0.15 * np.exp(-(dd[ok] / 0.35) ** 2)
    rows(b, dd[ok], ss[ok], BACK_ROWS, **STITCH)
    rep["seams"]["back"] = dict(texels=int(ok.sum()))
    # the rim: a row on the shaft under the roll
    dd, ss = near(rim, up["co"])
    ok = np.isfinite(dd)
    b = on_upper[ok]
    rows(b, dd[ok], ss[ok], (RIM_ROW,), **STITCH)
    rep["seams"]["rim"] = dict(texels=int(ok.sum()))

    # ================================================================= the straps: edges, rows, walls, holes
    isl, tops, outline = strap_tops(sm)
    s_isl = np.array([isl[f] for f in range(sm["nl"])])[face[straps]]
    top = straps[np.isin(s_isl, list(tops))]
    wall = straps[~np.isin(s_isl, list(tops))]
    d_, s_, _ = tl.kd_near(tl.sample_chains(outline, sm["co"], 1), P[top], 0.008)
    dd, ss = d_ * 1000, s_ * 1000
    ok = np.isfinite(dd)
    t = top[ok]
    H[t] -= 0.25 * (1 - tl.smoothstep(0.0, 0.8, dd[ok]))
    pale[t] = np.maximum(pale[t], 0.6 * np.exp(-(dd[ok] / 0.9) ** 2) * (0.5 + 0.5 * tl.fbm(Pm[t], 4.0, 2, 42)))
    rows(t, dd[ok], ss[ok], (STRAP_ROW,), **STITCH)
    tone[wall] = TONE["wall"] * (1 + 0.04 * tl.fbm(Pm[wall], 3.0, 2, 43))
    rough[wall] = ROUGH["wall"]
    pale[wall] = np.maximum(pale[wall], 0.7 * tl.smoothstep(-0.2, 0.5, tl.fbm(Pm[wall], 6.0, 2, 44)))
    # holes on each tail: along the island's long axis in UV (the tops are laid straight, stage 5), on its middle line
    punched = np.zeros(n, np.float32)
    tops_info = []
    tpm_s = TPM["strap"]
    for i in sorted(tops):
        sel = straps[s_isl == i]
        uv = np.stack([col[sel], row[sel]], 1).astype(np.float64) / tpm_s
        c0 = uv.mean(0)
        evals, evecs = np.linalg.eigh(np.cov((uv - c0).T))
        a, b = (uv - c0) @ evecs[:, 1], (uv - c0) @ evecs[:, 0]
        tail = region[sel] == R["tail"]
        if a[tail].mean() < a[~tail].mean():
            a = -a
        a0, a1, bm = float(a[tail].min()), float(a[tail].max()), 0.5 * float(b.min() + b.max())
        made = 0
        for at in HOLES:
            if a0 + at > a1 - 6.0:
                break
            r_ = np.hypot(a - (a0 + at), b - bm)
            punched[sel] = np.maximum(punched[sel], 1 - tl.smoothstep(HOLE_R - 0.25, HOLE_R + 0.25, r_))
            made += 1
        tops_info.append(dict(island=int(i), length_mm=round(float(a.max() - a.min()), 1), tail_mm=round(a1 - a0, 1),
                              width_mm=round(float(b.max() - b.min()), 1), holes=made))
    ph = np.flatnonzero(punched > 0)
    H[ph] -= 0.6 * punched[ph]
    tone[ph] *= 1 - 0.85 * punched[ph]
    rough[ph] = np.maximum(rough[ph], ROUGH["hole"] * punched[ph])
    rep["straps"] = dict(tops=tops_info, walls=int(len(wall)), outline_chains=len(outline))

    # ================================================================= crackle and scuffs
    # Where a boot rubs: the toe cap, the back of the heel, the rolled rim, the vamp's flex [images 12-14]; everywhere a
    # little.
    zone = np.full(n, 0.12, np.float32)
    yz = Pm[leather]
    toe = tl.smoothstep(y_tip - 55, y_tip - 8, yz[:, 1])
    heel = tl.smoothstep(y_heel + 30, y_heel + 4, yz[:, 1]) * tl.smoothstep(130, 70, yz[:, 2])
    roll = (region[leather] == R["collar"]).astype(np.float32)
    flex = tl.smoothstep(30, 45, yz[:, 1]) * tl.smoothstep(85, 70, yz[:, 1]) * (piece[leather] == UPPER)
    zone[leather] = np.clip(0.12 + 0.95 * toe + 0.55 * heel + 0.55 * roll + 0.25 * flex, 0, 1)
    # cracks, flecks and scuffs (texlib.leather_wear, these boots' recipe): scuffs the finish rubbed off in small mottled
    # patches (image 14's toe: pale over dark, dark spots left in it); flecks, fine pale dust in the grain everywhere
    # (images 12-14: the leather reads grey-flecked); a main crack network, broken in places, and a finer one off it
    crack, scuff = tl.leather_wear(pL, zone[leather], CRACK["cell"], half=CRACK["half"], fine_cell=CRACK["fine_cell"],
                                   fine_half=CRACK["fine_half"])
    crack = crack * (1 - punched[leather])
    H[leather] -= CRACK["depth"] * crack
    pale[leather] = np.maximum(pale[leather], np.maximum(crack, scuff)) * (1 - punched[leather])
    rep["crack_texels"] = int((crack > 0.5).sum())
    rep["scuff_texels"] = int((scuff > 0.5).sum())
    log(f"leather {time.time() - t0:.0f} s")

    # ================================================================= the lining: plain dark cloth
    li = np.flatnonzero(group == G["lining"])
    tone[li] = TONE["lining"] * (1 + 0.06 * tl.fbm(Pm[li], 2.0, 2, 50))
    rough[li], H[li] = ROUGH["lining"], 0.03 * tl.fbm(Pm[li], 0.8, 2, 51)
    dye[li] = "Cloth_Secondary"

    # ================================================================= the sole
    so = np.flatnonzero(group == G["sole"])
    tr = np.flatnonzero(group == G["tread"])
    hid = np.flatnonzero(group == G["hidden"])
    rub = tl.load_png(CC0 / "ambientcg_Rubber004/Rubber004_2K-PNG_Displacement.png")[..., 0]
    rub = tl.box_blur(rub - rub.mean(), 1)
    rub /= max(rub.std(), 1e-6)
    rcol = tl.load_png(CC0 / "ambientcg_Rubber004/Rubber004_2K-PNG_Color.png")[..., :3].mean(axis=2)
    rcol = (rcol - rcol.mean()) / max(rcol.std(), 1e-6)
    kr = rub.shape[1] / RUBBER_TILE_MM
    for sel, tone0, rough0 in ((so, TONE["sole"], ROUGH["sole"]), (tr, TONE["tread"], ROUGH["tread"])):
        tone[sel] = tone0 * (1 + 0.05 * tl.bilinear(rcol, umm[sel] * kr, vmm[sel] * kr))
        H[sel] = 0.012 * tl.bilinear(rub, umm[sel] * kr, vmm[sel] * kr)
        rough[sel] = rough0
    del rub, rcol
    tone[hid], rough[hid], H[hid] = TONE["hidden"], ROUGH["hidden"], 0.0
    dye[np.concatenate([so, tr, hid])] = "Cloth_Primary"
    # the side: profile position (mm from the footbed's edge round the profile) at each texel's station
    ks, ps, ss = d["sole_k"][so], d["sole_p"][so], d["sole_s"][so]
    cum = d["sole_cum"][np.clip(d["sole_j"][so], 0, STATIONS - 1)]
    # the welt: a channel on its top, the stitch row over its outer corner (span 2), a little pale wear on its edge
    welt = so[ks < 5]
    wk = ks < 5
    groove = np.exp(-((ps[wk] - 0.5 * (cum[wk, 1] + cum[wk, 2])) / 0.35) ** 2)
    H[welt] -= 0.12 * groove
    tone[welt] *= 1 - 0.15 * groove
    across = ps[wk] - 0.5 * (cum[wk, 2] + cum[wk, 3])
    t_, h_ = tl.stitch(np.abs(across), ss[wk], 0.0, **WELT_STITCH)
    thread[welt] = np.maximum(thread[welt], t_)
    hole[welt] = np.maximum(hole[welt], h_)
    pale[welt] = np.maximum(pale[welt], 0.45 * np.exp(-((ps[wk] - cum[wk, 3]) / 0.8) ** 2)
                            * tl.smoothstep(0.0, 0.5, tl.fbm(Pm[welt], 5.0, 2, 61)))
    rough[welt] = 0.60
    # the stacked midsole and the outsole's wall: layer lines across, pale scratches along
    walls = so[(ks >= 6) & (ks <= 10)]
    wk = (ks >= 6) & (ks <= 10)
    pw, cw = ps[wk], cum[wk]
    lines = np.zeros(len(walls), np.float32)
    for c in (1 / 3, 2 / 3):                                         # the midsole: three layers
        at = cw[:, 6] + c * (cw[:, 7] - cw[:, 6])
        lines = np.maximum(lines, np.exp(-((pw - at) / 0.30) ** 2))
    # the outsole: one level line 4 mm under its top edge (profile point 8), round the lugs and into the grooves alike.
    # Placed by height: its wall is 1 mm at every station before the lugs part (a line at a share of a span jumped
    # between stations and drew steps)
    z8 = d["sole_z"][np.clip(d["sole_j"][walls], 0, STATIONS - 1), 8] * 1000
    upright = tl.smoothstep(0.7, 0.4, np.abs(Nn[walls, 2]))          # not the lug grooves' floors, which lie at that height
    lines = np.maximum(lines, np.where(ks[wk] >= 8, np.exp(-((Pm[walls, 2] - (z8 - 4.0)) / 0.30) ** 2) * upright, 0))
    H[walls] -= 0.15 * lines
    tone[walls] *= 1 - 0.18 * lines
    streak = tl.fbm(np.stack([ss[wk], pw * 8.0, np.zeros_like(pw)], 1).astype(np.float32), 12.0, 3, 62)
    pale[walls] = np.maximum(pale[walls], 0.6 * tl.smoothstep(0.35, 0.65, streak))
    # each layer's lower edge catches the light: a thin pale line under every groove, broken (image 12's sole panel)
    edge = np.zeros(len(walls), np.float32)
    for c in (1 / 3, 2 / 3):
        at = cw[:, 6] + c * (cw[:, 7] - cw[:, 6]) + 0.55
        edge = np.maximum(edge, np.exp(-((pw - at) / 0.22) ** 2))
    pale[walls] = np.maximum(pale[walls], 0.6 * edge * tl.smoothstep(-0.2, 0.3, tl.fbm(Pm[walls], 8.0, 2, 64)))
    # the outsole's bottom edges rub pale
    low = so[ks >= 9]
    pale[low] = np.maximum(pale[low], 0.5 * tl.smoothstep(0.1, 0.6, tl.fbm(Pm[low], 4.0, 2, 63)))
    rep["sole"] = dict(welt_texels=int(len(welt)), wall_texels=int(len(walls)),
                       welt_stitch_texels=int((thread[welt] > 0.3).sum()))

    # ================================================================= the buckles: aged silver
    bk = np.flatnonzero(group == G["metal"])
    tone[bk], H[bk], metal[bk], rough[bk], grime = tl.aged_metal(Pm[bk], ao[bk], TONE["metal"], ROUGH["metal"], 70)
    dye[bk] = "Metal_Primary"
    rep["buckles"] = dict(texels=int(len(bk)), grime_mean=round(float(grime.mean()), 3))

    # ================================================================= thread and the pale wear, by channel
    stitched = thread > 0.35
    H += 0.14 * thread - 0.10 * hole
    tone *= 1 - 0.5 * hole
    if WEAR == "tan":
        worn = (pale > WEAR_FROM) & ~np.isin(group, [G["lining"], G["metal"], G["hidden"], G["tread"]])
        ramp = tl.smoothstep(WEAR_FROM, 1.0, pale[worn])
        tone[worn] = WEAR_EDGE + (TONE["wear"] - WEAR_EDGE) * ramp * (0.9 + 0.1 * tl.fbm(Pm[worn], 1.5, 2, 81))
        rough[worn] += (ROUGH["wear"] - rough[worn]) * ramp
        dye[worn] = "Leather_Tertiary"
        tone[stitched] = TONE["thread"]
        dye[stitched] = "Leather_Tertiary"
    else:
        worn = pale > 0.02
        tone[worn] += (TONE["wear"] - tone[worn]) * pale[worn]
        rough[worn] += (ROUGH["wear"] - rough[worn]) * pale[worn]
        tone[stitched] = 0.90
        dye[stitched] = "Cloth_Secondary"
    rough[stitched] = ROUGH["thread"]
    rep["thread_texels"] = int(stitched.sum())
    rep["wear_texels"] = int(worn.sum())

    # ================================================================= ambient occlusion, normals
    occl = np.where(group == G["metal"], 0.35, 0.6)
    tone = np.clip(tone * (1 - occl * (1 - ao)), 0.02, 1).astype(np.float32)
    rough = np.clip(rough, 0.08, 1).astype(np.float32)
    tl.check_finite(height=H, tone=tone, roughness=rough)
    nrm = tl.height_to_normal(SIZE, idx, H, P, 1 / (tpmm * 1000))
    tilt = tl.tilt_degrees(nrm)
    parts = dict(upper=group == G["leather"], strap=group == G["strap"], lining=group == G["lining"],
                 sole=group == G["sole"], tread=group == G["tread"], buckle=group == G["metal"])
    rep["nm_tilt_deg"] = {k: round(float(tilt[v].mean()), 2) for k, v in parts.items() if v.any()}
    steps = tl.height_steps(SIZE, idx, H, P)
    rep["height_steps"] = {k: int(v[steps].sum()) for k, v in parts.items()}
    rep["height_steps_on_purpose"] = dict(strap_holes=int((punched[steps] > 0.01).sum()),
                                          thread_or_needle_holes=int(((thread[steps] > 0.05) | (hole[steps] > 0.05)).sum()))
    log(f"composed {time.time() - t0:.0f} s, tilt {rep['nm_tilt_deg']}, steps {rep['height_steps']} "
        f"({rep['height_steps_on_purpose']})")
    other = steps[(punched[steps] <= 0.01) & (thread[steps] <= 0.05) & (hole[steps] <= 0.05)]
    for k, v in parts.items():                       # where the rest are: read them against the features there (texlib)
        for i in other[v[other]][:5]:
            at = f"sole k {d['sole_k'][i]:.2f}, " if k == "sole" else ""
            log(f"  step {k}: {at}xyz mm {np.round(P[i] * 1000, 1).tolist()}, H {H[i]:.3f}")

    # ================================================================= default colours
    # Each channel's mean tone over its texels that show (lit, no hidden faces), the game reading BM as linear (references/
    # texturing.md section 3); the pale wear at its core tone instead, so a crack's core is the reference's pale.
    seen = (ao > 0.7) & ~np.isin(group, [G["hidden"], G["tread"]])
    colours, solve = {}, {}
    for name in sorted(set(dye.tolist())):
        sel = seen & (dye == name)
        if name == "Cloth_Secondary":
            sel = sel & (group == G["lining"])          # the lining sets it; in grey the thread is that dye at 0.90
        mean = WEAR_CORE if name == "Leather_Tertiary" else float(tone[sel].mean())
        target = TARGET[name]
        colours[name] = [round(float(v), 4) for v in
                         np.clip(tl.lin(np.array(target)) / (mean * tl.cone_weight(tl.CONES[name])), 0, 1)]
        solve[name] = dict(texels=int((dye == name).sum()), tone_mean=round(mean, 3), target_srgb=target)
    rep["dye"] = solve
    rep["colours_linear"] = colours

    atlas = tl.Atlas(SIZE, idx, 24)
    clear = atlas.clear_block(CLEAR_PX) or tl.free_block(SIZE, idx, CLEAR_PX, 24)
    if clear is None:
        raise RuntimeError(f"no free {CLEAR_PX} px block for the cut-out shader's see-through area")
    rep["clear_block_px"] = dict(x=clear[0], y_from_bottom=clear[1], size=CLEAR_PX)
    maps = tl.encode_maps(atlas, tone, nrm, rough, metal, dye, clear, "Cloth_Primary", CLEAR_PX)
    preview = tl.preview_maps(atlas, tone, nrm, dye, colours, as_built=True)
    preview["pm"] = maps["PM"]
    log(f"maps {time.time() - t0:.0f} s")
    return maps, preview, colours, rep


def material_json():
    path = PROJECT / "art/material.json"
    if path.is_file():
        return json.loads(path.read_text(encoding="utf-8"))
    # plan 5.3 and 5.4: the cut-out two-sided shader on all three items; the boots hide the feet only
    return {"shader": "CHAR_BASE_AlphaTest_2S", "normal_encoding": "bg3-ag", "mask_slots": ["feet"], "colors": {}}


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
    material = material_json()
    material["colors"] = colours
    (OUT / "material.json" if OUT else PROJECT / "art/material.json").write_text(json.dumps(material, indent=2) + "\n",
                                                                               encoding="utf-8")
    rep["meta"] = json.loads(str(d["meta"]))
    (OUT / "texture-report.json" if OUT else REVIEW / "stage6-texture-report.json").write_text(
        json.dumps(rep, indent=1) + "\n", encoding="utf-8")
    log("report", json.dumps({k: rep[k] for k in ("colours_linear", "nm_tilt_deg", "height_steps", "seams", "straps")}))


if __name__ == "__main__":
    main()
