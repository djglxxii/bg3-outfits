"""Mosh Pit Crop Top and Cutoffs, stage 6: BM, NM, PM and MSK at 4096 on the stage-5 UVs (tools/uv_mosh_pit_top.py;
projects/mosh-pit-top). Plan: projects/mosh-pit/review/stage1-plan.md sections 4.1, 4.2, 5.4, 5.7 and 5.8.

Run headless on the workbench. It never saves the .blend:
  tools\\bin\\blender.cmd --background reference\\game\\workbench\\mosh-pit.blend --python-exit-code 1 \\
      --python tools\\texture_mosh_pit_top.py -- [--rebake] [--reshadow] [--wear=<x>] [--out=<dir>]

texlib (.claude/skills/bg3-outfit-blender/scripts/texlib.py, references/texturing.md) has the steps that don't depend on
the garment. The Y2K jeans (tools/texture_y2k_jeans.py, "absolutely perfect" in game) are the model for the denim, the
boots (tools/texture_mosh_pit_boots.py) for the belt's leather and the buckle. What is here:
1. Bake, cached in reference/game/workbench/build-mosh-pit-top-tex/: bake.npz (the texels, their regions, the fringe's and
   belt's UV islands, the construction lines' distance fields; redone when the workbench is newer, or with --rebake) and
   shadow.npz (Cycles AO at 2048; --reshadow). Every face has texels of its own (stage 5 laid everything out whole).
2. Compose height (mm), tone, roughness, metal, dye channel and alpha per texel:
   - crop top: Denim Fabric 06's twill, dark; worn highs and level creases; pale scratches and worn patches where the white
     weft shows; turned edges with their rows, worn folds and loose fibres; the side and shoulder seams, two shaping seams
     under the bust and the line on the left front;
   - cutoffs: Denim Fabric 04, washed as the Y2K jeans; seams, waistband, pockets, fly, yoke and loops with their rows; the
     raw cut; rips with the weft left standing across them (cut out); horizontal abrasions;
   - pocket bags: plain ivory cotton with a row round the edge; the fringe: free threads cut out of its cards;
   - belt: the boots' leather (grain, crackle, scuffs), tonal rows, a dark edge finish, the maker's badge pressed into the
     back; buckle: the boots' aged silver;
   - pins: the spec's artwork (projects/mosh-pit/reference/images/22-badge-artwork.png) as enamel faces, silver rims.
3. Write art/textures/{BM,NM,PM,MSK}.png, art/material.json and review/stage6-texture-report.json; the previews
   (preview_albedo as built, preview_normal, preview_pm) go to the cache folder for tools/render_sock_hop_poses.py
   textured=<dir> atlas=item item=MP_Top. --out=<dir> writes all of it to <dir> instead.

Dye channels (plan 5.4): Cloth_Primary the crop top, Cloth_Secondary the denim, Cloth_Tertiary the pocket bags, the fringe's
white threads and the white weft wherever it shows, Leather_Primary the belt, Leather_Tertiary the thread and the belt's
pale wear (the boots' wear A: one dye recolours both items' pale leather and thread), Metal_Primary the buckle and the pins'
rims, Metal_Secondary the yellow pin, Metal_Tertiary the other pins' faces (white: the art's greys and colours are in BM).
The belt and the buckle take the boots' Leather_Primary and Metal_Primary defaults, so they match the boots undyed.
Left and right are the wearer's: +x is her left. Every size, tone, amplitude and placement is mine unless a comment says
where it comes from.
"""
import json
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import texlib as tl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPTS = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in ARGS if a.startswith("--"))
PROJECT = ROOT / "projects/mosh-pit-top"
REVIEW = PROJECT / "review"
CACHE = ROOT / "reference/game/workbench/build-mosh-pit-top-tex"
CC0 = ROOT / "reference/cc0"
ART = ROOT / "projects/mosh-pit/reference/images/22-badge-artwork.png"
BADGE_ART, BADGE_PX = ROOT / "shared/badge/badge-natural20.png", 40          # tools/draw_badge.py: pixels per mm
BOOTS = ROOT / "projects/mosh-pit-boots/art/material.json"
WORKBENCH = Path(bpy.data.filepath)
OUT = Path(OPTS["out"]).resolve() if "out" in OPTS else None
WEAR = float(OPTS.get("wear", 1.0))         # scales the wash, the worn edges and the scratches

UV = json.loads((REVIEW / "stage5-uv.json").read_text(encoding="utf-8"))
SIZE = int(UV["size"])
AO_SIZE, AO_DISTANCE, AO_SAMPLES = 2048, 0.04, 128
COLL = "MP_Top"
PIECES = ["MP_CropTop", "MP_Cutoffs", "MP_PocketEdges", "MP_CoinPocket", "MP_Fly", "MP_Yoke", "MP_BackPockets",
          "MP_Loops", "MP_PocketBags", "MP_Fringe", "MP_Belt", "MP_Buckle", "MP_Pins"]          # uv_mosh_pit_top.PIECES
PI = {n[3:]: i for i, n in enumerate(PIECES)}
GROUPS = ["top", "top_edge", "denim", "wall", "bag", "fringe", "belt", "badge", "metal", "pin_art", "pin_wall"]
G = {g: i for i, g in enumerate(GROUPS)}
TPM = np.array([UV["groups"][g]["texels_per_m"] / 1000 for g in GROUPS], np.float32)       # texels a mm
R = dict(band=1, body=2, leg=3, waist_facing=4, hem_lip=5, pocket=10, coin=12, fly=14, yoke=16, bpocket=18, loop=20,
         bag=21, fringe=22, belt=30, tail=31, hole=32, frame=33, prong=34, front=40, back=41, neck_rim=42, neck_facing=43,
         arm_rim=44, arm_facing=45, hem_rim=46, hem_facing=47, yellow=48, upper=49, small=50, lower=51, colour=52, rim=53,
         pin_wall=54)                         # the create scripts' MP_Region tags
TOP_OUTER = [R[k] for k in ("front", "back", "neck_rim", "arm_rim", "hem_rim")]
MM = 0.001

# ------------------------------------------------------------------------------------- colours, tones, finishes
# Each default is the mean colour of its part as the game draws it (BM read as linear, references/texturing.md section 3).
# Measured on the reference renders (plan 5.4: "to be measured again on the reference at stage 6"), the spec's palette
# where there is no clean patch:
TARGET = dict(
    Cloth_Primary=(0.137, 0.137, 0.173),     # #232330: image 06, the crop top's dark pixels under the bust and on the hem
    #                                          panel (medians #24242E, #22222A; spec #202033)
    Cloth_Secondary=(0.294, 0.360, 0.441),   # #4B5C70: image 08, the cutoffs' blue pixels, front and back (#47586C,
    #                                          #4F6075; spec #344963)
    Cloth_Tertiary=(0.812, 0.780, 0.753),    # #CFC7C0: image 08, the right pocket bag's lit pixels (spec #D8CFC0)
    Leather_Tertiary=(0.541, 0.455, 0.333),  # #8A7455: spec, the shorts' thread; solved at the thread's tone
    Metal_Secondary=(0.855, 0.733, 0.314))   # #DABB50: spec, badge gold; solved at the yellow's tone
SHARED = ("Leather_Primary", "Metal_Primary")    # from the boots' material.json, with the boots' tones below
TONE = dict(top=0.48, top_worn=0.95, top_facing=0.34, top_thread=0.34, denim_dark=0.52, denim_faded=0.95, inside=0.60,
            thread=0.50, weft=0.86, weft_edge=0.30, bag=0.85, leather=0.40, edge=0.24, hole=0.10, wear=0.62,
            wear_edge=0.05, metal=0.85, gold=0.85)
#   thread 0.50: the Leather_Tertiary default is solved there; the belt's wear at 0.62 is a little paler than the thread
#   (at the boots' 0.95 it read as gold veins)
#   leather, metal, wear_edge: the boots' (tools/texture_mosh_pit_boots.py TONE, WEAR_EDGE)
ROUGH = dict(top=0.88, denim=0.86, thread=0.75, weft=0.90, bag=0.90, leather=0.55, wear=0.75, edge=0.45, hole=0.90,
             metal=0.30, rim=0.26, enamel=0.32)          # leather, wear, metal: the boots'
TILE = dict(twill=381.0, denim=272.9, grain=300.0)       # Denim Fabric 06 at 1.5 times its 254 mm (the Y2K jeans: twill
#                                                          lines 1.2 mm, 4 texels); Denim Fabric 04 as listed (Derethee);
#                                                          leather_red_02 as listed (the boots)
TILT = dict(twill=4.5, denim=5.0, bag=2.0, leather=3.0)  # denim: the Y2K jeans'; leather: the boots'
THREAD = dict(pitch=4.6, width=1.4)                      # the shorts': the Y2K jeans' larger-than-life topstitching
TOP_THREAD = dict(pitch=3.6, width=1.0)                  # the crop top's finer rows
LOOP_THREAD = dict(pitch=4.0, width=1.1)                 # the Y2K jeans' loops
THREAD_H = 0.26
CAST = 0.045                                             # the Y2K jeans' warm fade
CRACK = dict(cell=20.0, half=0.30, fine_cell=7.0, fine_half=0.20, depth=0.04)      # the boots'
BELT_CRACK_CELL = 12.0                                   # the belt's network, smaller than the boots' on a 45 mm band

# ------------------------------------------------------------------------------------- placements
# The pins' artwork in image 22 (centre x, centre y from the top, radius; px): 5 px a mm, the spec's 7.1, 2.9, 2.2, 3.3 and
# 3.7 cm [measured, the non-white pixels of each disc]. Region tags of their faces on the left.
PIN_ART = {R["yellow"]: (480.0, 446.0, 355.5), R["upper"]: (1140.0, 446.0, 145.5), R["small"]: (1520.0, 446.0, 110.5),
           R["lower"]: (1907.0, 446.0, 165.5), R["colour"]: (2340.0, 446.0, 185.5)}
# The crop top's shaping seams (x, z mm on the front: from under the bust to the hem; image 06's front panel, the seams
# about 73 mm either side of the middle) and the line on the left front toward the side (spec)
SHAPING = [((s * 75, 1356), (s * 72, 1300), (s * 68, 1230)) for s in (1, -1)]
SIDE_LINE = [((122, 1412), (121, 1330), (120, 1230))]
# Worn patches on the crop top (x, z, half-width, half-height, mm; front): image 06's right badges and hem panels
TOP_WORN = [(-118, 1398, 13, 7), (-104, 1302, 10, 5), (66, 1304, 12, 6), (34, 1272, 9, 3.5)]
# The cutoffs' rips (x, height over the raw cut, half-length, half-height, mm; front): image 07's right and left front
# pockets and image 08's hems. Right: about 10 cm of layered tears toward the pocket; left: one lower rip above the bag,
# about 9 cm (spec).
RIPS = [(-122, 31, 38, 5.0), (-111, 20, 46, 7.0), (-97, 10, 30, 4.0), (-133, 42, 14, 2.5),
        (108, 13, 40, 6.0), (98, 24, 28, 3.5), (124, 5, 18, 2.5)]
ABRASIONS = [(-62, 46, 18, 3.0), (-78, 60, 12, 2.0), (-44, 26, 14, 2.5), (-150, 55, 10, 2.0), (-30, 62, 9, 1.8),
             (58, 46, 16, 3.0), (76, 60, 10, 2.0), (44, 32, 12, 2.0), (140, 38, 12, 2.2), (30, 66, 9, 1.8),
             (-118, 70, 9, 1.8), (110, 70, 10, 2.0)]
LOOP_XY = ((-97, 99), (97, 102), (0, -120), (-139, -69), (139, -70))    # stage5-uv.json, the loops' centres (mm)
BADGE_FROM = 0.4                    # mm off the belt's middle line: the texels that set the badge's frame


def log(*a):
    print("OUT", *a, flush=True)


ss = tl.smoothstep


def gauss(x, w):
    return np.exp(-(x / w) ** 2)


# ----------------------------------------------------------------------------------------------- bake

def faces_in(m, regions):
    return np.flatnonzero(np.isin(m["region"], regions))


def bvh(m, faces):
    return BVHTree.FromPolygons([tuple(v) for v in m["co"]],
                                [[int(m["lv"][i]) for i in range(m["ls"][f], m["ls"][f] + m["lt"][f])] for f in faces])


def snap(tree, P):
    """Points put back on the surface after smoothing (a smoothed line cuts inside a curve)."""
    return np.array([np.array(tree.find_nearest(Vector(p))[0]) for p in P])


def projected(tree, stations):
    """A line on the front of a piece: rays toward -y through (x, z) stations (mm), a ray every mm, smoothed."""
    st = np.array(stations, float) * MM
    u = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(st, axis=0), axis=1))])
    out = []
    for t in np.arange(0, u[-1], MM):
        x, z = np.interp(t, u, st[:, 0]), np.interp(t, u, st[:, 1])
        hit = tree.ray_cast(Vector((x, 0.4, z)), Vector((0, -1, 0)), 1.0)[0]
        if hit is not None:
            out.append(np.array(hit))
    return snap(tree, tl.smooth_line(np.array(out), 0.003))


def side_line(tree, cut):
    """A seam straight down her side through a traced UV cut: rays toward the middle every mm at the cut's mean depth (y)
    above z 1040 mm, from the cut's top until they miss the cloth, smoothed and put back on the surface."""
    sign = 1.0 if cut[:, 0].mean() > 0 else -1.0
    y = float(cut[cut[:, 2] > 1.040, 1].mean())
    out = []
    for z in np.arange(float(cut[:, 2].max()), float(cut[:, 2].max()) - 0.2, -MM):
        hit = tree.ray_cast(Vector((sign * 0.4, y, z)), Vector((-sign, 0, 0)), 1.0)[0]
        if hit is None or (out and abs(hit[0] - out[-1][0]) > 0.004):     # off the cloth, or onto the leg's inside
            if out:
                break
            continue
        out.append(np.array(hit))
    return snap(tree, tl.smooth_line(np.array(out), 0.003))


def downward(polys):
    return [P if P[0, 2] >= P[-1, 2] else P[::-1] for P in polys]


def line_fields(objs, meshes):
    """name -> (piece, regions it is measured on or None, polylines (m), reach m)."""
    f = {}
    # ---- crop top: the seams between front and back, the folds of the turned edges, the lines drawn on the front
    i = PI["CropTop"]
    m = meshes[i]
    ek = tl.edge_kinds(m)
    f["top_seam"] = (i, [R["front"], R["back"]],
                     tl.lines_of(m, ek, lambda k, a, b, p, d: k == "border" and (a, b) == (R["front"], R["back"])), 0.012)
    for e, (rim, facing) in dict(neck=(42, 43), arm=(44, 45), hem=(46, 47)).items():
        f[f"{e}_fold"] = (i, None, tl.lines_of(m, ek, lambda k, a, b, p, d, r=(rim, facing): k == "border" and (a, b) == r),
                          0.016)
    front = bvh(m, faces_in(m, [R["front"]]))
    f["shaping"] = (i, [R["front"]], [projected(front, s) for s in SHAPING], 0.010)
    f["side_line"] = (i, [R["front"]], [projected(front, s) for s in SIDE_LINE], 0.010)
    # ---- cutoffs: the UV cuts are the seams (rise, outseams, inseams, the waistband's seam and its cut at the back)
    i = PI["Cutoffs"]
    m = meshes[i]
    ek = tl.edge_kinds(m, seams=tl.edge_seams(objs[i]))
    shell = bvh(m, faces_in(m, [R["band"], R["body"], R["leg"]]))

    def smooth(polys, sigma):
        return [snap(shell, tl.smooth_line(P, sigma)) for P in polys]

    def body_seam(k, a, b):
        return k == "seam" and a in (2, 3, 5) and b in (2, 3, 5)
    f["rise"] = (i, [R["body"], R["leg"]], downward(smooth(tl.lines_of(
        m, ek, lambda k, a, b, p, d: body_seam(k, a, b) and abs(p[0]) < 0.004 and p[1] < 0), 0.004)), 0.014)
    # the outseams run straight down her sides: the UV cut there jogs 8 mm within 10 mm of height (it follows the mesh's
    # edges), which a smoothed trace kept and the puckers' phase broke on. Rays toward the middle at the cut's mean depth
    # over its upper part (z above 1040 mm), from its top down to where the cloth ends.
    cuts = tl.lines_of(m, ek, lambda k, a, b, p, d: body_seam(k, a, b) and abs(p[0]) > 0.12)
    f["outseam"] = (i, [R["body"], R["leg"], R["hem_lip"]], [side_line(shell, q) for q in cuts], 0.014)
    f["inseam"] = (i, [R["leg"], R["hem_lip"]], downward(smooth(tl.lines_of(
        m, ek, lambda k, a, b, p, d: body_seam(k, a, b) and 0.004 <= abs(p[0]) <= 0.12), 0.004)), 0.014)
    f["waist"] = (i, [R["band"], R["body"]], tl.lines_of(m, ek, lambda k, a, b, p, d: (a, b) == (1, 2)), 0.012)
    f["band_top"] = (i, [R["band"], R["waist_facing"]], tl.lines_of(m, ek, lambda k, a, b, p, d: (a, b) == (1, 4)), 0.012)
    f["band_cut"] = (i, [R["band"]], tl.lines_of(m, ek, lambda k, a, b, p, d: k == "seam" and a in (1, 4) and b in (1, 4)),
                     0.006)
    f["leg_edge"] = (i, [R["body"], R["leg"], R["hem_lip"]],
                     tl.lines_of(m, ek, lambda k, a, b, p, d: (a, b) in ((3, 5), (2, 5))), 0.090)
    # ---- panels: each one's outline (its own faces only, so its loose walls are left out)
    for name, piece, reg in (("pocket", "PocketEdges", 10), ("coin", "CoinPocket", 12), ("yoke", "Yoke", 16),
                             ("bag", "PocketBags", 21)):
        i = PI[piece]
        m = meshes[i]
        f[name] = (i, [reg], tl.lines_of(m, tl.edge_kinds(m, faces_in(m, [reg])), lambda k, a, b, p, d: k == "free"), 0.016)
    i = PI["Fly"]
    m = meshes[i]
    ek = tl.edge_kinds(m, faces_in(m, [R["fly"]]))
    centre = lambda p, d: p[0] < 0.004 and abs(d[2]) > 0.7           # noqa: E731 - the straight edge at the front middle
    f["fly_j"] = (i, [R["fly"]], tl.lines_of(m, ek, lambda k, a, b, p, d: k == "free" and not centre(p, d)), 0.016)
    f["fly_edge"] = (i, [R["fly"]], tl.lines_of(m, ek, lambda k, a, b, p, d: k == "free" and centre(p, d)), 0.010)
    i = PI["BackPockets"]
    m = meshes[i]
    ek = tl.edge_kinds(m, faces_in(m, [R["bpocket"]]))
    top = float(m["co"][:, 2].max())
    mouth = lambda p, d: p[2] > top - 0.006 and abs(d[2]) < 0.5      # noqa: E731
    f["bpk_mouth"] = (i, [R["bpocket"]], tl.lines_of(m, ek, lambda k, a, b, p, d: k == "free" and mouth(p, d)), 0.018)
    f["bpk_edge"] = (i, [R["bpocket"]], tl.lines_of(m, ek, lambda k, a, b, p, d: k == "free" and not mouth(p, d)), 0.016)
    return f


def bake():
    t0 = time.time()
    listed = {o.name for o in bpy.data.collections[COLL].objects if o.type == "MESH"}
    if listed != set(PIECES):
        raise RuntimeError(f"{COLL} holds {sorted(listed)}, the script's list is {sorted(PIECES)}")
    objs = [bpy.data.objects[n] for n in PIECES]
    meshes = [tl.mesh_arrays(o, {"group": "MP_UVGroup", "region": "MP_Region"}) for o in objs]
    tex = tl.bake_texels(meshes, SIZE)
    idx, piece, face, P, N = (tex[k] for k in ("idx", "piece", "face", "P", "N"))
    n = len(idx)
    log(f"raster: {n} texels ({100 * n / SIZE ** 2:.1f}%), {time.time() - t0:.0f} s")
    group, region, isl = np.zeros(n, np.uint8), np.zeros(n, np.uint8), np.full(n, -1, np.int32)
    for p, m in enumerate(meshes):
        sel = np.flatnonzero(piece == p)
        group[sel] = m["group"][face[sel]]
        region[sel] = m["region"][face[sel]]
        if PIECES[p] in ("MP_Fringe", "MP_Belt"):
            fi, _ = tl.face_islands(m, list(range(len(m["ls"]))))
            isl[sel] = np.array([fi[f] for f in range(len(m["ls"]))])[face[sel]]
    meta, arrays = {"chains": {}}, {}
    for name, (p, regions, polys, reach) in line_fields(objs, meshes).items():
        if not polys:
            raise RuntimeError(f"field {name}: no lines")
        meta["chains"][name] = [dict(length_mm=round(float(np.linalg.norm(np.diff(q, axis=0), axis=1).sum() * 1000), 1),
                                     start_mm=(q[0] * 1000).round(1).tolist(), end_mm=(q[-1] * 1000).round(1).tolist(),
                                     yz_mm=(q[::4, 1:] * 1000).round(1).tolist()) for q in polys]
        ok = piece == p
        if regions:
            ok &= np.isin(region, regions)
        sel = np.flatnonzero(ok)
        q, d, s, c = tl.kd_sided_near(tl.line_samples(polys), P[sel], N[sel], reach)
        arrays[f"f_{name}_i"] = sel[q].astype(np.int32)
        arrays[f"f_{name}_d"], arrays[f"f_{name}_s"] = (d * 1000).astype(np.float32), (s * 1000).astype(np.float32)
        arrays[f"f_{name}_c"] = c.astype(np.int16)
        log(f"field {name}: {len(q)} texels, {len(polys)} lines {[c_['length_mm'] for c_ in meta['chains'][name]][:6]}, "
            f"{time.time() - t0:.0f} s")
    CACHE.mkdir(parents=True, exist_ok=True)
    np.savez(CACHE / "bake.npz", idx=idx.astype(np.int32), P=P.astype(np.float32), N=N.astype(np.float16),
             piece=piece.astype(np.uint8), group=group, region=region, isl=isl, meta=json.dumps(meta), **arrays)
    log(f"cached {CACHE / 'bake.npz'}, {time.time() - t0:.0f} s")


def bake_shadow():
    t0 = time.time()
    meshes = [tl.mesh_arrays(bpy.data.objects[n]) for n in PIECES]
    ao = tl.bake_ao(meshes, AO_SIZE, AO_DISTANCE, AO_SAMPLES, "MP_TopTexBake")
    CACHE.mkdir(parents=True, exist_ok=True)
    np.savez(CACHE / "shadow.npz", ao_img=ao.astype(np.float16))
    log(f"ambient occlusion at {AO_SIZE}, {AO_SAMPLES} samples, {AO_DISTANCE} m: {time.time() - t0:.0f} s")


def load_bake():
    data = {}
    for name, fn in (("bake", bake), ("shadow", bake_shadow)):
        cache = CACHE / f"{name}.npz"
        if f"re{name}" in OPTS or not cache.is_file() or cache.stat().st_mtime < WORKBENCH.stat().st_mtime:
            fn()
        z = np.load(cache)
        data.update({k: z[k] for k in z.files})
    return data


# ----------------------------------------------------------------------------------------------- compose

def source(path, blur, channel=0):
    """One channel of a CC0 scan, blurred to a texel, zero mean and unit deviation."""
    img = tl.load_png(CC0 / path)
    a = img[..., :3].mean(axis=2) if channel == "rgb" else img[..., channel]
    a = tl.box_blur(a - a.mean(), blur)
    return (a / max(float(a.std()), 1e-6)).astype(np.float32)


class Canvas:
    """The per-texel layers the recipes write into: H (mm), tone, rough, metal, alpha, dye; thread and needle holes (the
    shorts' and top's thread, Leather_Tertiary) with each texel's thread tone; lthread (the belt's tonal rows); W, the
    cloth's wear (0 the dark cloth, 1 worn pale); weft, where the white weft shows (Cloth_Tertiary); wear, the leather's
    pale wear (Leather_Tertiary); stain, the soil along stitching."""

    def __init__(self, d, meta):
        self.d, self.meta = d, meta
        self.idx = d["idx"].astype(np.int64)
        n = self.n = len(self.idx)
        row, col = self.idx // SIZE, self.idx % SIZE
        self.P = d["P"].astype(np.float64)
        self.Pm = (self.P * 1000).astype(np.float32)
        self.Nn = d["N"].astype(np.float32)
        self.piece, self.group, self.region, self.isl = d["piece"], d["group"], d["region"], d["isl"]
        self.tpmm = TPM[self.group]
        self.umm, self.vmm = (col / self.tpmm).astype(np.float32), (row / self.tpmm).astype(np.float32)
        self.ao = tl.sample_ao(d["ao_img"].astype(np.float32), self.idx, SIZE).astype(np.float32)
        z = lambda v=0.0: np.full(n, v, np.float32)                  # noqa: E731
        self.H, self.tone, self.rough, self.metal, self.alpha = z(), z(0.5), z(0.85), z(), z(1.0)
        self.thread, self.hole, self.ttone, self.lthread = z(), z(), z(TONE["thread"]), z()
        self.W, self.weft, self.wear, self.stain = z(), z(), z(), z()
        self.dye = np.full(n, "Cloth_Secondary", object)
        self.cast = np.ones((n, 3), np.float32)

    def on(self, name, *regions):
        m = self.piece == PI[name]
        return np.flatnonzero(m & np.isin(self.region, regions)) if regions else np.flatnonzero(m)

    def groups(self, *names):
        return np.flatnonzero(np.isin(self.group, [G[g] for g in names]))

    def field(self, name):
        d = self.d
        return d[f"f_{name}_i"].astype(np.int64), d[f"f_{name}_d"], d[f"f_{name}_s"], d[f"f_{name}_c"].astype(np.int64)

    def length(self, name, ch):
        return np.array([q["length_mm"] for q in self.meta["chains"][name]], np.float32)[ch]

    def front_of(self, sel, dd, ch):
        """True on the side of each line that faces forward. Each line keeps one side along its whole length (a felled
        seam's welt does), the side whose texels 2 to 8 mm away lie further forward (larger y) on average: a test by height
        fails where an inseam runs level through the crotch."""
        out = np.zeros(len(sel), bool)
        y = self.Pm[sel, 1]
        for k in np.unique(ch):
            m = ch == k
            band = m & (np.abs(dd) > 2) & (np.abs(dd) < 8)
            plus = band & (dd > 0)
            minus = band & (dd < 0)
            fwd = plus.any() and minus.any() and y[plus].mean() > y[minus].mean()
            out[m] = (dd[m] > 0) == fwd
        return out

    def at(self, img, tile_mm, sel, turn=False):
        k = img.shape[1] / tile_mm
        u, v = self.umm[sel] * k, self.vmm[sel] * k
        return tl.bilinear(img, v, -u).astype(np.float32) if turn else tl.bilinear(img, u, v).astype(np.float32)

    def fbm(self, sel, scale, octaves, seed):
        return tl.fbm(self.Pm if sel is None else self.Pm[sel], scale, octaves, seed)

    def patchy(self, sel, seed, scale=9.0, lo=0.1, hi=1.2, mid=0.8, amp=0.6):
        return np.clip(mid + amp * self.fbm(sel, scale, 2, seed), lo, hi)

    def rows(self, sel, dd, s, offsets, pitch=THREAD["pitch"], width=THREAD["width"], keep=None, groove=0.15, belt=False):
        """Stitch rows at `offsets` mm from a line (dd: distance to it, mm); they lie in a shallow valley."""
        for off in offsets:
            t_, h_ = tl.stitch(dd, s, off, pitch, width)
            g_ = gauss(dd - off, 1.5)
            if keep is not None:
                t_, h_, g_ = t_ * keep, h_ * keep, g_ * keep
            target = self.lthread if belt else self.thread
            target[sel] = np.maximum(target[sel], t_)
            self.hole[sel] = np.maximum(self.hole[sel], h_)
            self.H[sel] -= groove * g_
            if not belt:
                self.stain[sel] = np.maximum(self.stain[sel], 0.6 * gauss(np.abs(dd - off) - 0.5 * width - 0.35, 0.7)
                                             * (1 if keep is None else keep))

    def puckers(self, sel, s, env, pitch, relief, wash, seed, scale=28.0):
        """Pale ridges and dark hollows across a sewn line (the Y2K jeans')."""
        ridge = np.cos(2 * np.pi * (s / pitch + 0.35 * self.fbm(sel, scale, 2, seed)))
        e = env * np.clip(0.75 + 0.9 * self.fbm(sel, 42.0, 2, seed + 1), 0.12, 1.3)
        self.H[sel] += relief * ridge * e
        self.W[sel] += WEAR * wash * ridge * e


def fibres(s, a, cell, reach, seed, share=0.5, width=0.32):
    """Loose fibres across an edge (a: mm from it, s: mm along it): at most one in each `cell` mm, 1.5 to `reach` mm long,
    slanting and wavy."""
    k = np.floor(s / cell).astype(np.int64)
    h1, h2, h3 = tl.hash01(seed, k), tl.hash01(seed + 1, k), tl.hash01(seed + 2, k)
    L = 1.5 + (reach - 1.5) * h2
    s0 = (k + 0.2 + 0.6 * h3) * cell + (h1 - 0.5) * 0.9 * a + 0.3 * np.sin(a * 1.7 + 6.3 * h1)
    return (ss(width, width * 0.4, np.abs(s - s0)) * (h1 < share) * ss(L, L - 0.8, a)).astype(np.float32)


def weft_lines(z, pitch, seed):
    """Level weft threads (0..1) every `pitch` mm up the cloth, some missing."""
    k = np.floor(z / pitch).astype(np.int64)
    t = np.abs(z / pitch - k - 0.5) * pitch
    return (ss(0.36, 0.16, t) * (tl.hash01(seed, k) < 0.8)).astype(np.float32)


# ---------------------------------------------------------------------------------------------- the crop top

def crop_top(c, rep):
    T = c.on("CropTop")
    reg = c.region[T]
    p = c.Pm[T]
    z = p[:, 2]
    outer = np.isin(reg, TOP_OUTER)
    dh = source("polyhaven_denim_fabric_06/denim_fabric_06_disp_2k.png", 1)
    dc = source("polyhaven_denim_fabric_06/denim_fabric_06_diff_2k.jpg", 1, "rgb")
    amp = tl.tile_slope_amplitude(dh, TILE["twill"], TILT["twill"])
    tw, slub = c.at(dh, TILE["twill"], T, True), c.at(dc, TILE["twill"], T, True)
    c.H[T] += amp * tw * np.where(outer, 1.0, 0.6)
    # worn highs, mottled; dry creases, level ones toward the hem (image 06's crop hem panel)
    c.W[T] = 0.20 + WEAR * (0.20 * c.fbm(T, 45.0, 3, 201) + 0.14 * c.fbm(T, 14.0, 2, 202))
    low = ss(1340, 1262, z)
    wr = tl.drape_wrinkles(p, 0.45, 50.0, 8.0, 16.0, 90.0, 205)
    wf = tl.drape_wrinkles(p, 0.22, 30.0, 18.0, 25.0, 80.0, 206)
    c.H[T] += (0.35 + 0.65 * low) * wr + wf
    c.W[T] += WEAR * (0.22 * (0.35 + 0.65 * low) * np.clip(wr / 0.45, -1, 1.5) + 0.10 * np.clip(wf / 0.22, -1, 1.5))
    del wr, wf
    # turned edges: two layers to the facing's end, the fold worn and fraying, rows (plan 5.8; create_mosh_pit_top: the V's
    # facing 6 mm, the armholes' 9, the hem's 12)
    for e, depth, offs, reach, seed in (("neck", 6.0, (4.4,), 2.5, 211), ("arm", 9.0, (6.6,), 2.5, 214),
                                        ("hem", 12.0, (6.6, 10.2), 4.0, 217)):
        sel, dd, s, ch = c.field(f"{e}_fold")
        k = np.isin(c.region[sel], TOP_OUTER)
        o, a, so = sel[k], np.abs(dd[k]), s[k]
        c.H[sel] += 0.28 * ss(depth + 1.0, depth - 1.0, np.abs(dd))     # both faces, so the fold itself doesn't step
        c.W[o] += WEAR * (0.55 * ss(2.4, 0.2, a) * c.patchy(o, seed) + 0.12 * ss(depth + 1.0, depth - 1.0, a))
        edge = 0.58 * ss(1.0, 0.25, a) * ss(-0.1, 0.35, c.fbm(o, 4.0, 2, seed + 1))
        c.weft[o] = np.maximum(c.weft[o], np.maximum(edge, 0.72 * fibres(so, a, 3.2, reach, seed + 2, 0.25, 0.26)))
        c.rows(o, a, so, offs, **TOP_THREAD)
    # seams: sides and shoulders, a row each side; the shaping seams (the left clearer: spec) and the line on the left
    sel, dd, s, ch = c.field("top_seam")
    a = np.abs(dd)
    c.H[sel] += -0.30 * gauss(dd, 0.6) + 0.22 * gauss(a - 3.2, 1.5)
    c.W[sel] += WEAR * 0.25 * gauss(a - 3.2, 1.4)
    c.rows(sel, a, s, (2.4,), **TOP_THREAD)
    for name in ("shaping", "side_line"):
        sel, dd, s, ch = c.field(name)
        L = c.length(name, ch)
        keep = (ss(0.0, 6.0, s) * ss(L, L - 6.0, s) * np.where(c.Pm[sel, 0] > 0, 1.0, 0.7)).astype(np.float32)
        a = np.abs(dd)
        c.H[sel] += keep * (-0.32 * gauss(dd, 0.6) + 0.15 * gauss(a - 2.8, 1.4))
        c.puckers(sel, s, keep * gauss(a, 6.0), 9.0, 0.12, 0.25, 221, scale=20.0)
        c.rows(sel, a, s, (2.2,), keep=keep, **TOP_THREAD)
    # pale scratches where the white weft shows: short dashes, level and slanting, denser in patches and toward the hem
    hz = p[:, 0] + p[:, 1]
    q1 = p / np.array([5.5, 5.5, 0.85], np.float32)
    q2 = np.stack([p[:, 0], p[:, 1], z * 0.82 + hz * 0.57], 1) / np.array([5.5, 5.5, 0.85], np.float32)
    dens = ss(0.05, 0.55, c.fbm(T, 30.0, 2, 223)) * (0.35 + 0.65 * low)
    sc = np.maximum(ss(0.62, 0.80, tl.vnoise(q1, 224)), 0.7 * ss(0.64, 0.82, tl.vnoise(q2, 225))) * dens * outer
    sc *= 0.25 + 0.75 * weft_lines(z, 0.9, 226)        # broken threads, not bars
    c.weft[T] = np.maximum(c.weft[T], WEAR * 0.78 * sc)
    c.H[T] -= 0.06 * sc
    # worn patches: the face rubbed through, the weft lying level across them
    front = (c.Nn[T, 1] > 0.3) & outer
    for k, (x0, z0, rx, rz) in enumerate(TOP_WORN):
        u, v = (p[:, 0] - x0) / rx, (z - z0) / rz
        near = front & (np.abs(u) < 2) & (np.abs(v) < 3)
        if not near.any():
            continue
        q = T[near]
        jag = 0.3 * c.fbm(q, 3.0, 2, 230 + k)
        inside = ss(1.0 + jag, 0.6 + jag, u[near] ** 2 + v[near] ** 2)
        c.weft[q] = np.maximum(c.weft[q], inside * (0.12 + 0.62 * weft_lines(z[near], 1.25, 231 + k)))
        c.H[q] -= 0.12 * inside
        c.W[q] += 0.4 * WEAR * ss(2.2, 1.0, u[near] ** 2 + v[near] ** 2)
    # tone
    wv = np.clip(c.W[T], -0.2, 1.1)
    tn = (TONE["top"] + (TONE["top_worn"] - TONE["top"]) * np.clip(wv, 0, 1)) \
        * (1 + 0.05 * np.clip(tw, -2.2, 2.2) + 0.03 * np.clip(slub, -2.5, 3.0))
    c.tone[T] = np.where(outer, tn, TONE["top_facing"] * (1 + 0.03 * np.clip(slub, -2.5, 3.0)))
    c.rough[T] = ROUGH["top"] - 0.05 * np.clip(wv, 0, 1)
    c.dye[T] = "Cloth_Primary"
    c.ttone[T] = TONE["top_thread"]
    rep["crop_top"] = dict(texels=len(T), twill_amplitude_mm_per_sd=round(float(amp), 4),
                           wear_percentiles={str(q_): round(float(np.percentile(c.W[T][outer], q_)), 2) for q_ in (5, 50, 95)},
                           scratch_texels=int((sc > 0.5).sum()))


# ---------------------------------------------------------------------------------------------- the cutoffs

def denim_wash(c, rep):
    """Where the denim is faded, and the soft folds the mesh doesn't carry (the Y2K jeans' recipe, shorter legs)."""
    D = c.D
    p, Nn = c.Pm[D], c.Nn[D]
    z = p[:, 2]
    front, back = ss(-10, 50, p[:, 1]), ss(10, -50, p[:, 1])
    c.W[D] = 0.36 + 0.22 * front * ss(1035, 985, z) + 0.16 * back * ss(1060, 985, z)
    cloud, fine = tl.fbm(p, 40.0, 3, 301), tl.fbm(p, 11.0, 2, 302)
    warp = p + 8.0 * np.stack([tl.fbm(p, 26.0, 2, 303 + k) for k in range(3)], 1)
    cr = tl.fbm(warp * np.array([1.0, 1.0, 1.25], np.float32), 22.0, 2, 306)
    crackle = gauss(cr, 0.055) * ss(-0.25, 0.25, tl.fbm(p, 36.0, 2, 307)) * ss(-0.25, 0.30, tl.fbm(p, 10.0, 2, 308))
    c.W[D] += WEAR * (0.16 * cloud + 0.18 * tl.fbm(p, 18.0, 2, 309) + 0.13 * fine + 0.20 * crackle)
    del cloud, fine, warp, cr, crackle
    share = np.ones(c.n, np.float32)
    share[c.on("Loops")] = 0.0
    for name in ("PocketEdges", "CoinPocket", "Fly", "Yoke", "BackPockets"):
        share[c.on(name)] = 0.5
    sh = share[D]
    wr = tl.drape_wrinkles(p, 0.55, 60.0, 20.0, 35.0, 110.0, 311)
    wf = tl.drape_wrinkles(p, 0.25, 25.0, 9.0, 18.0, 60.0, 312)
    c.H[D] += sh * (wr + wf)
    c.W[D] += sh * WEAR * (0.14 * wr / 0.55 + 0.10 * np.clip(wf / 0.25, -1.2, 1.5))
    del wr, wf
    # whiskers: pale creases fanning from the crotch over the front of the hips
    k = np.flatnonzero((z > 955) & (z < 1045) & (p[:, 1] > 20) & (np.abs(p[:, 0]) > 15))
    q = p[k]
    fan = tl.fan_folds(tl.mirror_safe(q), (0.0, 70.0, 958.0), (0.0, 1.0, 0.0), 0.9, spacing=15.0, r0=90.0, bend=0.55,
                       length=70.0, start=(25.0, 55.0), warp=6.0, seed=315)
    ring = ss(0.10, 0.45, Nn[k, 1]) * ss(962, 985, q[:, 2]) * ss(1040, 1015, q[:, 2]) * sh[k]         * ss(15, 30, np.abs(q[:, 0])) * ss(20, 40, q[:, 1])           # to zero at the patch's own edges
    c.H[D[k]] += 0.7 * fan * ring
    c.W[D[k]] += WEAR * ring * (0.40 * np.clip(fan * 2, 0, 1) ** 1.3 - 0.14 * np.clip(-fan * 2, 0, 1))
    # the panels' walls: the cut edge of a layer, pale
    wl = np.flatnonzero(c.group[D] == G["wall"])
    c.W[D[wl]] = 0.80 + 0.15 * c.fbm(D[wl], 4.0, 2, 316)


def denim_seams(c, rep):
    W, H = c.W, c.H

    def seam(name, rows=(), side=None, groove=0.35, welt=0.40, sink=0.45, pucker=0.30, reach=9.0, seed=341):
        sel, dd, s, ch = c.field(name)
        a = np.abs(dd)
        H[sel] -= groove * gauss(dd, 0.65) + sink * gauss(a, 8.0)
        W[sel] -= 0.40 * gauss(dd, 1.0) + 0.14 * gauss(dd, 4.0)
        c.stain[sel] = np.maximum(c.stain[sel], gauss(dd, 1.1))
        if side is None:
            on = np.ones(len(sel), np.float32)
        else:
            L = c.length(name, ch)                      # past a line's end the side is noise: fade out there
            on = (c.front_of(sel, dd, ch) == (side == "front")) * ss(-1.0, 1.0, s) * ss(L + 1.0, L - 1.0, s)
            on = on.astype(np.float32)
        wl = gauss(a - 3.4, 2.2) * on
        H[sel] += welt * wl
        W[sel] += WEAR * 0.34 * wl
        c.puckers(sel, s, gauss(a, reach), 13.0, 0.60 * pucker, 0.50 * pucker / 0.30, seed)
        c.rows(sel, a, s, rows, keep=on)
        return sel, dd, s, ch

    seam("outseam", (2.6,), side="back", pucker=0.34, reach=10.0, seed=341)
    seam("inseam", (2.6, 6.2), side="front", pucker=0.34, reach=10.0, seed=343)
    sel, dd, s, ch = seam("rise", (), pucker=0.26, reach=7.0, seed=345)
    c.rows(sel, np.abs(dd), s, (2.6, 6.4), keep=(c.Pm[sel, 0] > 0).astype(np.float32))      # felled toward her left
    sel, dd, s, ch = c.field("band_cut")
    H[sel] -= 0.30 * gauss(dd, 0.6)
    # waistband: a row along its seam and one under its folded top, the top worn
    for name, off, worn in (("waist", 2.8, 0.25), ("band_top", 3.2, 1.0)):
        sel, dd, s, ch = c.field(name)
        k = np.flatnonzero(c.region[sel] == R["band"])
        q, e, sk = sel[k], np.abs(dd[k]), s[k]
        c.rows(q, e, sk, (off,))
        c.puckers(q, sk, gauss(e - 3.0, 6.0), 12.0, 0.13, 0.36, 351)
        W[q] += WEAR * 0.45 * worn * ss(1.8, 0.1, e) * c.patchy(q, 353, amp=0.7)
        if name == "waist":
            H[sel] -= 0.30 * gauss(dd, 0.7)
    W[c.on("Cutoffs", R["waist_facing"])] += 0.1
    # panels: rows along their edges, the edges rubbed pale
    for name, offs, worn, seed in (("pocket", (2.2, 6.0), 0.50, 361), ("coin", (1.8, 5.0), 0.45, 363),
                                   ("fly_j", (2.4, 6.4), 0.40, 365), ("fly_edge", (3.2,), 0.40, 367),
                                   ("yoke", (2.4, 6.4), 0.35, 369), ("bpk_mouth", (2.4, 12.5), 0.50, 371),
                                   ("bpk_edge", (2.2, 6.2), 0.45, 373)):
        sel, dd, s, ch = c.field(name)
        e = np.abs(dd)
        c.rows(sel, e, s, offs)
        W[sel] += WEAR * (worn * ss(1.8, 0.1, e) * c.patchy(sel, seed, mid=0.85) + 0.18 * gauss(e - 4.2, 1.8))
        c.puckers(sel, s, gauss(e - 3.5, 7.0), 12.0, 0.18, 0.40, seed + 1, scale=26.0)
        if name == "bpk_mouth":
            H[sel] -= 0.22 * gauss(e - 14.2, 1.0)
            W[sel] += WEAR * 0.20 * ss(13.5, 11.0, e)
    # belt loops: a row along each edge, the edges pale
    L = c.on("Loops")
    centres = np.array(LOOP_XY, np.float32)
    k = np.argmin(((c.Pm[L, None, :2] - centres[None]) ** 2).sum(2), axis=1)
    cxy = centres[k]
    rad = cxy / np.linalg.norm(cxy, axis=1, keepdims=True)
    across = (c.Pm[L, 0] - cxy[:, 0]) * -rad[:, 1] + (c.Pm[L, 1] - cxy[:, 1]) * rad[:, 0]
    half = np.zeros(len(L), np.float32)
    for j in range(len(centres)):
        m = k == j
        half[m] = np.percentile(np.abs(across[m]), 98)
    e = half - np.abs(across)
    c.rows(L, e, c.Pm[L, 2], (1.8,), **LOOP_THREAD)
    W[L] += WEAR * (0.50 * ss(1.2, 0.2, e) + 0.22 * c.fbm(L, 7.0, 2, 381))
    rep["loops_half_width_mm"] = [round(float(half[k == j].mean()), 2) for j in range(len(centres))]


def tears(c, rep):
    """The raw cut, rips with the weft standing across them, and horizontal abrasions (spec: "light horizontal
    abrasions"; plan 4.2)."""
    W = c.W
    sel, dd, s, ch = c.field("leg_edge")
    h = np.abs(dd)
    W[sel] += WEAR * 0.45 * ss(7.0, 0.0, h) * c.patchy(sel, 401)
    near = h < 3.0
    q = sel[near]
    c.weft[q] = np.maximum(c.weft[q], 0.85 * ss(2.4, 0.4, h[near]) * ss(-0.2, 0.3, c.fbm(q, 3.0, 2, 402)))
    lip = c.on("Cutoffs", R["hem_lip"])
    c.weft[lip] = np.maximum(c.weft[lip], 0.55 + 0.35 * ss(-0.3, 0.3, c.fbm(lip, 2.5, 2, 403)))
    # the fronts of the legs, in (x, height over the cut)
    fr = (np.isin(c.region[sel], [R["body"], R["leg"]]) & (c.Nn[sel, 1] > 0.15) & (c.Pm[sel, 1] > 0)).astype(bool)
    F, hF, xF, zF = sel[fr], h[fr], c.Pm[sel[fr], 0], c.Pm[sel[fr], 2]
    # each tear and abrasion lies level (the weft runs round the leg), centred at its height over the cut: the cut rises
    # steeply to the outer thigh, and frames along it drew the threads slanting (first renders, 2026-11-28)

    def centre_z(x0, h0):
        m = (np.abs(xF - x0) < 3.0) & (np.abs(hF - h0) < 1.5)
        return float(np.median(zF[m])) if m.any() else None
    above = ss(1.5, 4.0, hF)                             # a strip of cloth stays above the cut
    open_ = np.zeros(len(F), np.float32)
    keep = np.zeros(len(F), np.float32)                  # threads left standing in the holes
    for k, (x0, h0, hl, hh) in enumerate(RIPS):
        zc = centre_z(x0, h0)
        if zc is None:
            continue
        u, v = (xF - x0) / hl, (zF - zc) / hh
        m = (np.abs(u) < 1.6) & (np.abs(v) < 4)
        if not m.any():
            continue
        q, um, vm = F[m], u[m], v[m]
        jag = 0.28 * c.fbm(q, 2.5, 2, 410 + k) + 0.10 * c.fbm(q, 0.9, 2, 420 + k)
        r = np.abs(um) ** 2.4 + vm ** 2
        hole = ss(1.0 + jag, 0.85 + jag, r) * above[m]
        out = np.sqrt(np.maximum(r, 0)) - 1.0 - jag      # outside the tear, in its half-heights
        border = ss(2.0 / hh, 0.0, out) * (out > -0.05)
        # weft threads across the hole, sagging, some broken; blue warp ends hanging into it from the top edge
        sag = (0.6 + 0.8 * tl.hash01(430 + k, 0)) * (1 - np.clip(um, -1, 1) ** 2)
        wz = zF[m] + sag
        wk = np.floor(wz / 1.35).astype(np.int64)
        wt = ss(0.34, 0.14, np.abs(wz / 1.35 - wk - 0.5) * 1.35)
        broken = ss(0.45, 0.62, tl.vnoise(np.stack([um * 3.0, wk.astype(np.float32), np.full(len(q), k, np.float32)], 1),
                                          440 + k))
        weft = wt * (tl.hash01(450 + k, wk) < 0.78) * (1 - broken)
        top = np.sqrt(np.maximum(1.0 + jag - np.abs(um) ** 2.4, 0))
        from_top = (top - vm) * hh                        # mm down from the tear's upper edge
        col = np.floor(xF[m] / 1.6).astype(np.int64)
        xc = (col + 0.5 + 0.4 * (tl.hash01(460 + k, col) - 0.5)) * 1.6
        warp = ss(0.30, 0.14, np.abs(xF[m] - xc)) * (tl.hash01(470 + k, col) < 0.35) \
            * ss(1.0 + 3.0 * tl.hash01(480 + k, col), 0.5, from_top)
        open_[m] = np.maximum(open_[m], hole)
        keep[m] = np.maximum(keep[m], np.maximum(weft, warp * 0.9) * hole)
        c.weft[q] = np.maximum(c.weft[q], np.maximum(0.62 * border * ss(-0.1, 0.4, c.fbm(q, 1.5, 2, 490 + k)),
                                                     weft * hole))
        W[q] += WEAR * 0.5 * border
        c.H[q] += 0.25 * weft * hole - 0.15 * border
        c.W[q] = np.where(warp * hole > 0.5, 0.9, c.W[q])
    cut = np.clip(open_ - keep, 0, 1)
    c.alpha[F] = np.minimum(c.alpha[F], 1 - cut)
    rep["rips"] = dict(open_texels=int((cut > 0.5).sum()), thread_texels=int((keep > 0.5).sum()))
    # abrasions: the face rubbed off in level bands, the weft showing
    for k, (x0, h0, hl, hh) in enumerate(ABRASIONS):
        zc = centre_z(x0, h0)
        if zc is None:
            continue
        u, v = (xF - x0) / hl, (zF - zc) / hh
        m = (np.abs(u) < 1.5) & (np.abs(v) < 3)
        if not m.any():
            continue
        q = F[m]
        jag = 0.3 * c.fbm(q, 2.0, 2, 500 + k)
        inside = ss(1.0 + jag, 0.5 + jag, np.abs(u[m]) ** 2.2 + v[m] ** 2)
        c.weft[q] = np.maximum(c.weft[q], inside * above[m] * (0.20 + 0.65 * weft_lines(zF[m], 1.3, 510 + k)))
        W[q] += WEAR * 0.35 * ss(2.5, 1.0, np.abs(u[m]) ** 2.2 + v[m] ** 2)
        c.H[q] -= 0.12 * inside


def denim_cloth(c, rep):
    """The weave, and the wash turned into tone (the Y2K jeans' recipe on Denim Fabric 04)."""
    D = c.D
    inside = np.isin(c.region[D], [R["waist_facing"]])
    dh = source("polyhaven_denim_fabric_04/denim_fabric_04_disp_2k.png", 1)
    dc = source("polyhaven_denim_fabric_04/denim_fabric_04_diff_2k.jpg", 1, "rgb")
    dr = source("polyhaven_denim_fabric_04/denim_fabric_04_rough_2k.jpg", 1)
    amp = tl.tile_slope_amplitude(dh, TILE["denim"], TILT["denim"])
    tw, slub = c.at(dh, TILE["denim"], D), c.at(dc, TILE["denim"], D)
    c.H[D] += amp * tw * np.where(inside, 0.6, 1.0)
    w = np.clip(c.W[D], -0.40, 1.22)
    bell = gauss(w - 0.55, 0.45)
    tn = (TONE["denim_dark"] + (TONE["denim_faded"] - TONE["denim_dark"]) * w) \
        * (1 + (0.034 + 0.026 * bell) * np.clip(tw, -2.2, 2.2) + (0.030 + 0.020 * bell) * np.clip(slub, -2.5, 3.0))
    c.rough[D] = ROUGH["denim"] - 0.04 * np.clip(w, 0, 1) + 0.03 * np.clip(c.at(dr, TILE["denim"], D), -2, 2)
    q = np.clip(1.15 * w - 0.40 + 0.45 * c.fbm(D, 34.0, 3, 521), -0.7, 1.0) + 0.7 * np.clip(c.stain[D], 0, 1)
    c.cast[D, 0], c.cast[D, 2] = 1 + CAST * q, 1 - CAST * q
    tn *= 1 - 0.15 * np.clip(c.stain[D], 0, 1)
    c.tone[D] = np.where(inside, TONE["inside"] * (1 + 0.03 * np.clip(slub, -2.5, 3.0)), tn)
    c.dye[D] = "Cloth_Secondary"
    rep["denim"] = dict(texels=len(D), amplitude_mm_per_sd=round(float(amp), 4),
                        wash_percentiles={str(p_): round(float(np.percentile(c.W[D], p_)), 2) for p_ in (5, 25, 50, 75, 95)})


def bags_and_fringe(c, rep):
    # pocket bags: plain cotton, crumpled, a row round the edge (image 08)
    B = c.on("PocketBags")
    weave = np.cos(2 * np.pi * c.umm[B] / 0.55) * np.cos(2 * np.pi * c.vmm[B] / 0.55)
    wr = tl.drape_wrinkles(c.Pm[B], 0.40, 18.0, 14.0, 10.0, 40.0, 531)
    c.H[B] = 0.025 * weave + wr
    c.tone[B] = TONE["bag"] * (1 + 0.03 * c.fbm(B, 6.0, 2, 532) + 0.04 * np.clip(wr / 0.4, -1, 1))
    c.rough[B] = ROUGH["bag"]
    c.dye[B] = "Cloth_Tertiary"
    sel, dd, s, ch = c.field("bag")
    c.rows(sel, np.abs(dd), s, (3.0,), pitch=3.6, width=1.1)
    c.tone[sel] *= 1 - 0.10 * ss(1.5, 0.0, np.abs(dd))
    # fringe: free threads hanging from the raw cut, each card 20 mm deep (stage 5: laid straight), longest at the inner
    # front (spec: 0.4-2.0 cm, longest near the inner front)
    F = c.on("Fringe")
    a = np.zeros(len(F), np.float32)
    down = np.zeros(len(F), np.float32)
    info = []
    for i in np.unique(c.isl[F]):
        m = c.isl[F] == i
        uv = np.stack([c.umm[F[m]], c.vmm[F[m]]], 1).astype(np.float64)
        c0 = uv.mean(0)
        evals, evecs = np.linalg.eigh(np.cov((uv - c0).T))
        along, across = (uv - c0) @ evecs[:, 1], (uv - c0) @ evecs[:, 0]
        if np.corrcoef(across, c.Pm[F[m], 2])[0, 1] < 0:
            across = -across
        a[m] = along - along.min()
        down[m] = across.max() - across
        info.append(dict(island=int(i), length_mm=round(float(np.ptp(along)), 1), depth_mm=round(float(np.ptp(across)), 1)))
    pf = c.Pm[F]
    longest = 8.0 + 11.0 * ss(-10, 40, pf[:, 1]) * ss(80, 25, np.abs(pf[:, 0]))
    pitch = 1.05
    k = np.floor(a / pitch).astype(np.int64)
    side = (pf[:, 0] > 0).astype(np.int64)
    h1, h2, h3 = tl.hash01(541, k, side), tl.hash01(542, k, side), tl.hash01(543, k, side)
    centre = (k + 0.5 + 0.5 * (h1 - 0.5)) * pitch + 0.22 * np.sin(down * 0.55 + 6.3 * h3)
    L = longest * (0.30 + 0.70 * h2)
    prof = ss(0.30, 0.12, np.abs(a - centre))
    strand = prof * ss(L, L - 1.2, down)
    band = ss(1.6, 0.9, down + 0.5 * c.fbm(F, 2.0, 2, 544))
    c.alpha[F] = np.clip(np.maximum(band, ss(0.35, 0.6, strand)), 0, 1)
    blue = h3 < 0.38
    c.H[F] = 0.25 * prof + 0.1 * band
    # the band they hang from is the cut's faded denim; the loose threads are blue warp or white weft
    faded = TONE["denim_dark"] + (TONE["denim_faded"] - TONE["denim_dark"]) * 0.85
    c.tone[F] = faded * (1 + 0.05 * c.fbm(F, 3.0, 2, 545)) * (1 - 0.12 * (1 - prof) * (band < 0.5))
    c.rough[F] = ROUGH["denim"]
    c.weft[F] = np.where(blue | (band > 0.5), 0.0, 0.95).astype(np.float32)
    c.dye[F] = "Cloth_Secondary"
    rep["fringe"] = dict(cards=info, clear_percent=round(100 * float((c.alpha[F] < 0.5).mean()), 1))


# ---------------------------------------------------------------------------------------------- the belt

def belt(c, rep):
    B = c.on("Belt")
    p, Nn = c.Pm[B], c.Nn[B]
    reg = c.region[B]
    theta = np.degrees(np.arctan2(p[:, 1], p[:, 0]))
    across = np.zeros(len(B), np.float32)
    for r_ in (R["belt"], R["tail"]):                 # the band's middle height at each angle round her, and the tail's
        m = reg == r_
        bins = np.floor(theta[m]).astype(np.int64) + 180
        lo, hi = np.full(361, np.inf), np.full(361, -np.inf)
        np.minimum.at(lo, bins, p[m, 2])
        np.maximum.at(hi, bins, p[m, 2])
        have = np.isfinite(lo)
        mid = np.interp(np.arange(361), np.flatnonzero(have), ((lo + hi) / 2)[have])
        mid = np.convolve(np.pad(mid, 3, mode="edge"), np.ones(7) / 7, mode="valid")
        across[m] = p[m, 2] - np.interp(theta[m] + 180, np.arange(361), mid)
    rad = p[:, :2] / np.maximum(np.linalg.norm(p[:, :2], axis=1, keepdims=True), 1e-6)
    out = (Nn[:, 0] * rad[:, 0] + Nn[:, 1] * rad[:, 1]) > 0.35
    along = np.radians(theta) * np.linalg.norm(p[:, :2], axis=1)
    a = np.abs(across)
    face = out & (a < 21.0)
    # leather: the boots' grain, tone and finish
    src = tl.load_png(CC0 / "polyhaven_leather_red_02/leather_red_02_disp_4k.png")[..., 0]
    src = tl.box_blur(src - src.mean(), 1)
    src /= src.std()
    amp = tl.tile_slope_amplitude(src, TILE["grain"], TILT["leather"])
    grain = c.at(src, TILE["grain"], B)
    del src
    c.H[B] = amp * grain
    c.tone[B] = TONE["leather"] * (1 + 0.04 * grain) * (1 + 0.05 * c.fbm(B, 30.0, 2, 611))
    c.rough[B] = ROUGH["leather"] + 0.03 * c.fbm(B, 8.0, 2, 612)
    c.dye[B] = "Leather_Primary"
    # the edges: a dark, smooth finish over the rounded edge (spec: "narrow dark edge finish"); tonal rows 3 mm in
    # (images 07, 08: rows along both edges; spec: no contrast sewing)
    edge = np.where(out, ss(19.6, 21.2, a), 1.0) * (reg != R["hole"])
    c.tone[B] = c.tone[B] * (1 - edge) + TONE["edge"] * edge
    c.rough[B] = c.rough[B] * (1 - edge) + ROUGH["edge"] * edge
    k = np.flatnonzero(face)
    c.rows(B[k], a[k], along[k], (18.5,), pitch=3.8, width=0.8, belt=True, groove=0.10)
    c.tone[B[~out]] *= 0.75                            # the inside, against the shorts
    hole = reg == R["hole"]
    c.tone[B[hole]], c.rough[B[hole]], c.H[B[hole]] = TONE["hole"], ROUGH["hole"], -0.3
    # crackle and scuffs, as the boots': worn where it bends round the hips and at the tail's end
    pL = p
    zone = np.clip(0.25 + 0.35 * ss(0.4, 0.9, np.abs(rad[:, 0])) + 0.3 * (reg == R["tail"]) + 0.2 * edge, 0, 1)
    # the boots' network drawn at full strength over the whole belt read as gold veins (first renders, 2026-11-28): here
    # it is smaller, only where the belt bends round her hips and at the tail, and the fine crazing is fainter
    crack, scuff = tl.leather_wear(pL, zone, BELT_CRACK_CELL, seed=600, crack_seed=3, half=CRACK["half"],
                                   fine_cell=CRACK["fine_cell"], fine_half=CRACK["fine_half"], weights=(0.7, 0.45, 0.7),
                                   fleck=(0.5, 0.45, 0.78), scuff_amp=0.7, fine_zone=(0.3, 0.7), main_zone=(0.45, 0.85))
    crack = crack * ~hole
    # the maker's badge, pressed into the back (plan 5.7; shared/badge/README.md): read from the wearer's left to her
    # right as seen from behind in game, that is from +x toward -x
    bg = np.flatnonzero(c.group[B] == G["badge"])
    X, Y, where = tl.arc_frame(c.umm[B[bg]], c.vmm[B[bg]], a[bg] < BADGE_FROM, -p[bg, 0], p[bg, 2])
    ink, deep, scorch = tl.decal(BADGE_ART, BADGE_PX, X, Y)
    ink = ink * np.clip(0.95 + 0.10 * c.fbm(B[bg], 1.6, 2, 641), 0.78, 1.0)
    q = B[bg]
    c.tone[q] = c.tone[q] * (1 - ink) * (1 - 0.15 * scorch) + 0.155 * TONE["leather"] * ink
    c.H[q] -= 0.17 * deep
    c.rough[q] = np.clip(c.rough[q] + 0.14 * ink, 0, 1)
    crack[bg] *= 1 - 0.7 * ss(0.0, 0.3, scorch)       # the stamp stays legible
    scuff[bg] *= 1 - 0.7 * ss(0.0, 0.3, scorch)
    c.H[B] -= CRACK["depth"] * crack
    c.wear[B] = np.maximum(crack, scuff) * ~hole
    rep["belt"] = dict(texels=len(B), grain_amplitude_mm_per_sd=round(float(amp), 4),
                       across_mm=[round(float(across[out].min()), 1), round(float(across[out].max()), 1)],
                       crack_texels=int((crack > 0.5).sum()), scuff_texels=int((scuff > 0.5).sum()))
    rep["badge"] = dict(texels=len(bg), burned_percent=round(100 * float((ink > 0.5).mean()), 1),
                        px_per_mm=round(float(c.tpmm[q].mean()), 2), **where)
    # buckle: the boots' aged silver
    K = c.on("Buckle")
    c.tone[K], c.H[K], c.metal[K], c.rough[K], _ = tl.aged_metal(c.Pm[K], c.ao[K], TONE["metal"], ROUGH["metal"], 650)
    c.dye[K] = "Metal_Primary"


# ---------------------------------------------------------------------------------------------- the pins

def pins(c, rep):
    art = tl.load_png(ART)[..., :3]                    # rows from the bottom
    ah = art.shape[0]
    lum = np.array([0.2126, 0.7152, 0.0722], np.float32)
    gold = float(tl.lin(np.array(TARGET["Metal_Secondary"])) @ lum)
    rims = c.on("Pins", R["rim"])
    walls = c.on("Pins", R["pin_wall"])
    info = {}
    centres = {}
    for r_, (cx, cy, rpx) in PIN_ART.items():
        F = c.on("Pins", r_)
        ctr = c.Pm[F].mean(0)
        n = c.Nn[F].mean(0)
        n /= np.linalg.norm(n)
        up = np.array([0, 0, 1.0]) - n[2] * n
        up /= np.linalg.norm(up)
        right = np.array([1.0, 0, 0]) - n[0] * n - up[0] * up      # the game's front view shows +x to the right
        right /= np.linalg.norm(right)
        centres[r_] = (ctr, n, up, right)
    # each rim and wall texel to its nearest pin
    names = list(centres)
    cs = np.array([centres[k][0] for k in names], np.float32)
    rim_of = np.array(names)[np.argmin(((c.Pm[rims, None, :] - cs[None]) ** 2).sum(2), axis=1)]
    wall_of = np.array(names)[np.argmin(((c.Pm[walls, None, :] - cs[None]) ** 2).sum(2), axis=1)]
    for r_, (cx, cy, rpx) in PIN_ART.items():
        F = c.on("Pins", r_)
        ctr, n, up, right = centres[r_]
        d = c.Pm[F] - ctr
        a, b = d @ right, d @ up
        ring = c.Pm[rims[rim_of == r_]] - ctr if r_ != R["yellow"] else d
        ra = np.hypot(ring @ right, ring @ up)
        radius = float(np.percentile(ra, 99.5))
        k = rpx / radius
        col = tl.bilinear(art, cx + a * k, (ah - 1) - (cy - b * k), wrap=False)
        lc = tl.lin(np.clip(col, 0, 1)).astype(np.float32)
        if r_ == R["yellow"]:
            c.tone[F] = np.clip(TONE["gold"] * (lc @ lum) / gold, 0.02, 1)
            c.dye[F] = "Metal_Secondary"
        else:
            t = np.clip(lc.max(1), 0.006, 1)
            c.tone[F] = t
            c.cast[F] = lc / t[:, None]
            c.dye[F] = "Metal_Tertiary"
        c.rough[F] = ROUGH["enamel"] + 0.04 * c.fbm(F, 3.0, 2, 701 + r_)
        c.H[F] = 0.004 * c.fbm(F, 0.8, 2, 711 + r_)
        info[str(r_)] = dict(texels=len(F), radius_mm=round(radius, 2), px_per_mm_art=round(k, 2),
                             centre_mm=np.round(ctr, 1).tolist())
    c.tone[rims] = TONE["metal"] * (1 + 0.04 * c.fbm(rims, 1.0, 2, 720)) * (1 - 0.35 * (1 - c.ao[rims]))
    c.metal[rims], c.rough[rims], c.dye[rims] = 1.0, ROUGH["rim"], "Metal_Primary"
    yw = walls[wall_of == R["yellow"]]
    ow = walls[wall_of != R["yellow"]]
    c.tone[yw], c.rough[yw], c.dye[yw] = 0.75 * TONE["gold"], ROUGH["enamel"], "Metal_Secondary"
    c.tone[ow], c.metal[ow], c.rough[ow], c.dye[ow] = 0.75 * TONE["metal"], 1.0, ROUGH["rim"], "Metal_Primary"
    rep["pins"] = info


# ----------------------------------------------------------------------------------------------- assemble

def boots_colours():
    have = json.loads(BOOTS.read_text(encoding="utf-8"))["colors"]
    return {k: have[k] for k in SHARED}


def compose(d, meta):
    t0 = time.time()
    rep = {"wear": WEAR}
    c = Canvas(d, meta)
    c.D = c.groups("denim", "wall")
    for step in (crop_top, denim_wash, denim_seams, tears, denim_cloth, bags_and_fringe, belt, pins):
        step(c, rep)
        log(f"  {step.__name__} {time.time() - t0:.0f} s")
    n, P, idx, piece, group, region, ao, H, tone, dye = (c.n, c.P, c.idx, c.piece, c.group, c.region, c.ao, c.H, c.tone,
                                                         c.dye)

    def steps(where=False):
        st = tl.height_steps(SIZE, idx, H, P)
        st = st[c.alpha[st] > 0.5]
        if where and len(st):
            cells, count = np.unique(np.round(c.Pm[st] / 25).astype(int) * 25, axis=0, return_counts=True)
            log("  steps near (mm)", [(cells[i].tolist(), int(count[i])) for i in np.argsort(-count)[:12]])
        return {PIECES[p_][3:]: int((piece[st] == p_).sum()) for p_ in range(len(PIECES)) if (piece[st] == p_).any()}
    rep["height_steps_without_stitching"] = steps(True)
    # thread: the shorts', the bags' and the top's on Leather_Tertiary, the belt's tonal
    H += THREAD_H * c.thread + 0.15 * c.lthread - 0.09 * c.hole
    tc = c.thread > 0.40
    k = np.flatnonzero(tc)
    tone[k] = c.ttone[k] * (0.86 + 0.14 * c.thread[k]) * (1 + 0.04 * c.fbm(k, 5.0, 2, 901))
    dye[k] = "Leather_Tertiary"
    c.cast[k] = 1.0
    c.rough[k] = np.minimum(c.rough[k], ROUGH["thread"])
    tone += 0.12 * c.lthread * TONE["leather"]
    tone -= 0.12 * c.hole * ~tc * (c.piece != PI["Belt"])
    rep["stitch_texels"] = int(tc.sum())
    # the white weft (Cloth_Tertiary) wherever it shows: dark at its edge, so it doesn't step out of the cloth round it
    wk = np.flatnonzero((c.weft > 0.45) & ~tc)
    ramp = ss(0.45, 1.0, c.weft[wk])
    tone[wk] = (TONE["weft_edge"] + (TONE["weft"] - TONE["weft_edge"]) * ramp) * (1 + 0.05 * c.fbm(wk, 1.2, 2, 911))
    dye[wk] = "Cloth_Tertiary"
    c.cast[wk] = 1.0
    c.rough[wk] = ROUGH["weft"]
    rep["weft_texels"] = int(len(wk))
    # the belt's pale wear (Leather_Tertiary, as the boots' wear A)
    lw = np.flatnonzero((c.wear > 0.2) & (c.piece == PI["Belt"]))
    ramp = ss(0.2, 1.0, c.wear[lw])
    tone[lw] = TONE["wear_edge"] + (TONE["wear"] - TONE["wear_edge"]) * ramp * (0.9 + 0.1 * c.fbm(lw, 1.5, 2, 921))
    c.rough[lw] += (ROUGH["wear"] - c.rough[lw]) * ramp
    dye[lw] = "Leather_Tertiary"
    rep["leather_wear_texels"] = int(len(lw))
    # ambient occlusion, normals
    metal_like = np.isin(group, [G["metal"]])
    occl = np.where(metal_like, 0.35, 0.62).astype(np.float32)
    tone = np.clip(tone * (1 - occl * (1 - ao)), 0.004, 1).astype(np.float32)
    rough = np.clip(c.rough, 0.08, 1).astype(np.float32)
    tl.check_finite(height=H, tone=tone, roughness=rough)
    nrm = tl.height_to_normal(SIZE, idx, H, P, 1 / (c.tpmm * 1000))
    tilt = tl.tilt_degrees(nrm)
    rep["nm_tilt_deg"] = {g: round(float(tilt[(group == G[g]) & (c.alpha > 0.5)].mean()), 2) for g in GROUPS
                          if ((group == G[g]) & (c.alpha > 0.5)).any()}
    rep["height_steps"] = steps()
    # default colours: each channel's target over its texels that show, the game reading BM as linear
    seen = (ao > 0.6) & (c.alpha > 0.5) & ~np.isin(region, [R["neck_facing"], R["arm_facing"], R["hem_facing"],
                                                             R["waist_facing"]])
    colours, solve = boots_colours(), {}
    pick = dict(Cloth_Primary=seen & (piece == PI["CropTop"]),
                Cloth_Secondary=seen & np.isin(piece, [PI[k] for k in ("Cutoffs", "PocketEdges", "CoinPocket", "Fly",
                                                                        "Yoke", "BackPockets")]),
                Cloth_Tertiary=seen & (region == R["bag"]))
    fixed = dict(Leather_Tertiary=TONE["thread"], Metal_Secondary=TONE["gold"])
    for name in sorted(set(dye.tolist())):
        cw = tl.cone_weight(tl.CONES[name])
        if name in SHARED:
            solve[name] = dict(texels=int((dye == name).sum()), source="the boots' default")
            continue
        if name == "Metal_Tertiary":
            colours[name] = [round(float(min(1.0, 1 / cw)), 4)] * 3
            solve[name] = dict(texels=int((dye == name).sum()), source="white: the art is in BM")
            continue
        sel = (dye == name) & pick.get(name, seen)
        mean = fixed.get(name, float(tone[sel].mean()) if sel.any() else 0.5)
        colours[name] = [round(float(v), 4) for v in np.clip(tl.lin(np.array(TARGET[name])) / (mean * cw), 0, 1)]
        solve[name] = dict(texels=int((dye == name).sum()), tone_mean=round(mean, 3), target_srgb=TARGET[name])
    rep["dye"], rep["colours_linear"] = solve, colours
    rep["undyed_texels"] = int((~np.isin(dye, list(tl.CONES))).sum())
    rep["clear_percent"] = {PIECES[p_][3:]: round(100 * float((c.alpha[piece == p_] < 0.5).mean()), 2)
                            for p_ in range(len(PIECES)) if (c.alpha[piece == p_] < 0.5).any()}
    log(f"  normals {time.time() - t0:.0f} s, tilt {rep['nm_tilt_deg']}, steps {rep['height_steps_without_stitching']}")
    atlas = tl.Atlas(SIZE, idx, 24)
    block = 160
    clear = atlas.clear_block(block) or tl.free_block(SIZE, idx, block, 24)
    if clear is None:
        raise RuntimeError(f"no free {block} px block for the cut-out shader's see-through area")
    rep["clear_block_px"] = dict(x=clear[0], y_from_bottom=clear[1], size=block)
    maps = tl.encode_maps(atlas, tone, nrm, rough, c.metal, dye, clear, "Cloth_Secondary", block, alpha=c.alpha,
                          cast=c.cast)
    preview = tl.preview_maps(atlas, tone, nrm, dye, colours, alpha=c.alpha, cast=c.cast, as_built=True)
    preview["pm"] = maps["PM"]
    log(f"  maps {time.time() - t0:.0f} s")
    return maps, preview, colours, rep


def material_json():
    path = PROJECT / "art/material.json"
    if path.is_file():
        return json.loads(path.read_text(encoding="utf-8"))
    # plan 5.3 and 5.4: the cut-out two-sided shader; the crop top hides the bra, the cutoffs the panties
    return {"shader": "CHAR_BASE_AlphaTest_2S", "normal_encoding": "bg3-ag",
            "mask_slots": ["Underwear_Bra", "Nipple Covers", "Underwear_Panties", "Underwear_Panties_Tail", "Private_Parts",
                           "ModestyLeaf"], "colors": {}}


def main():
    data = load_bake()
    meta = json.loads(str(data["meta"]))
    if "bake-only" in OPTS:
        log("chains", json.dumps({k: [q["length_mm"] for q in v] for k, v in meta["chains"].items()}))
        return
    maps, preview, colours, rep = compose(data, meta)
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
    rep["chains"] = {k: [dict((a, b) for a, b in q.items() if a != "yz_mm") for q in v] for k, v in meta["chains"].items()}
    (OUT / "texture-report.json" if OUT else REVIEW / "stage6-texture-report.json").write_text(
        json.dumps(rep, indent=1) + "\n", encoding="utf-8")
    rep.pop("chains")
    log("report", json.dumps(rep))


if __name__ == "__main__":
    main()
