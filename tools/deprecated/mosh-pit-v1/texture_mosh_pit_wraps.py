"""Mosh Pit Wraps and Glove, stage 6: BM, NM, PM and MSK at 2048 on the stage-5 UVs (tools/uv_mosh_pit_wraps.py;
projects/mosh-pit-wraps). Plan: projects/mosh-pit/review/stage1-plan.md sections 4.3, 5.4 and 5.8.

Run headless on the workbench. It never saves the .blend:
  tools\\bin\\blender.cmd --background reference\\game\\workbench\\mosh-pit.blend --python-exit-code 1 \\
      --python tools\\texture_mosh_pit_wraps.py -- [--rebake] [--out=<dir>]

texlib (.claude/skills/bg3-outfit-blender/scripts/texlib.py, references/texturing.md) has the steps that don't depend on
the garment; the boots (tools/texture_mosh_pit_boots.py) are the model for the leather and the buckle. What is here:
1. Bake, cached in reference/game/workbench/build-mosh-pit-wraps-tex/bake.npz (redone when the workbench is newer, or with
   --rebake): the texels, their piece, UV group, region and island; for each texel on a band or strip whether another
   layer lies over it (a ray out along its normal meets the wraps within 6 mm) and that layer's region; Cycles AO at 2048.
   Nothing is mirrored (stage 5).
2. Compose height (mm), tone, roughness, metal and dye channel per texel. The bands and strips were laid straight at
   stage 5, so each island's long axis is the band's length (a) and its short axis runs across it (b, from the inner
   face's edge round the rounded edge, over the outer face and round the other edge).
   - Leather (glove, strap, bracer): the boots' grain, tone and finish; cracks, flecks and scuffs (texlib.leather_wear)
     where each piece rubs, the pale wear on Leather_Tertiary as the boots' wear A.
     - glove: soft folds round the cuff, creases across each finger joint, the side seams (the stage-5 UV cut, which
       runs where a glove's fourchette seams do) and a row under the rolled lip, rubbed gloss on the knuckles, the
       fingertips and the folds' crests (plan 5.8);
     - strap: the boots' strap rows and edge wear, two holes beside the buckle (image 16), the keeper;
     - bracer: each turn's free edge worn pale, soft creases, the rims.
   - Striped wrap: a plain weave (texlib.plain_weave), soft creases, dust; each crossing's free edge frayed (the weft's
     ends standing out from the last warp thread), loose threads from it lying on the crossing below (plan 5.8:
     "weave, ragged edges, raised overlaps").
   - Tapes and crossed wrap: herringbone twill tape (texlib.herringbone) with a bound edge and a row each side; soil on
     the crossed wrap (image 11).
   - Hardware: the buckle the boots' aged silver; the bracer's arcs, staple and ring oxidized brass.
3. Write art/textures/{BM,NM,PM,MSK}.png, art/material.json and review/stage6-texture-report.json; the previews
   (preview_albedo as built, preview_normal, preview_pm) go to the cache folder for tools/render_sock_hop_poses.py
   textured=<dir> atlas=item item=MP_Wraps. --out=<dir> writes all of it to <dir> instead.

Ragged edges: the plan (5.4) put them in BM alpha. Every strip's inner face is its own island at a tenth of the density
(stage 5), right under the outer face, so a cut in the outer face's edge only shows that inner face, whose edge stays
straight, a layer down; a cut into the round alone is under 0.6 mm (two texels). The fray is drawn instead, and the
cut-out shader keeps only its required see-through block.

Dye channels (plan 5.4): Leather_Primary the glove, strap and bracer (the boots' default, so they match undyed);
Leather_Tertiary their pale wear and the strap's thread (the boots' wear A and default); Cloth_Primary the ivory strip,
the tapes and the crossed wrap; Cloth_Secondary the dark strip and the wrap's top turn; Metal_Primary the buckle (the
boots' default); Metal_Secondary the brass. Left and right are the wearer's: +x is her left. Every size, tone, amplitude
and placement is mine unless a comment says where it comes from.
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
PROJECT = ROOT / "projects/mosh-pit-wraps"
REVIEW = PROJECT / "review"
CACHE = ROOT / "reference/game/workbench/build-mosh-pit-wraps-tex"
CC0 = ROOT / "reference/cc0"
BOOTS = ROOT / "projects/mosh-pit-boots/art/material.json"
WORKBENCH = Path(bpy.data.filepath)
OUT = Path(OPTS["out"]).resolve() if "out" in OPTS else None
ss = tl.smoothstep

UV = json.loads((REVIEW / "stage5-uv.json").read_text(encoding="utf-8"))
SIZE = int(UV["size"])
AO_SIZE, AO_DISTANCE, AO_SAMPLES = 2048, 0.04, 128          # the boots'
COLL = "MP_Wraps"
PIECES = ["MP_ThighTapes", "MP_CrossWrap", "MP_ArmStrap", "MP_ArmBuckle", "MP_ArmWrap", "MP_Bracer", "MP_BracerRing",
          "MP_Glove"]                                       # uv_mosh_pit_wraps.PIECES
PI = {n[3:]: i for i, n in enumerate(PIECES)}
GROUPS = ["leather", "cloth", "metal", "end", "hidden"]     # uv_mosh_pit_wraps.GROUPS
G = {g: i for i, g in enumerate(GROUPS)}
TPM = np.array([UV["groups"][g]["texels_per_m"] / 1000 for g in GROUPS], np.float32)       # texels a mm
R = dict(tape_r=80, tape_l=81, wrap_under=82, wrap_over=83, band=84, tail=85, keeper=86, frame=87, prong=88, dark=89,
         ivory=90, top=91, strip=92, top_rim=93, hand_rim=94, arcs=95, staple=96, ring=97, shell=98, lip=99)
STRAIGHT = [80, 81, 82, 83, 84, 85, 86, 89, 90, 91, 92, 93, 94, 99]       # laid straight at stage 5
THICK = {80: 0.8, 81: 0.8, 82: 1.2, 83: 1.2, 84: 3.5, 85: 3.5, 86: 1.0, 89: 1.2, 90: 1.2, 91: 1.2, 92: 1.8, 93: 2.0,
         94: 2.0, 99: 1.5}             # mm: the create scripts' (the lip's is the glove's rolled edge, about 1.5)
CLEAR_PX = 128                         # the cut-out shader's see-through block at 2048 (the Aerobics footwear's)

# ------------------------------------------------------------------------------------- colours, tones, finishes
# Measured on the reference renders (plan 5.4: "to be measured again on the reference at stage 6"): the mean of the
# middle half (by luminance) of each part's pixels, a metal's brightest quarter.
TARGET = dict(
    Cloth_Primary=(0.819, 0.765, 0.722),     # #D1C3B8: the wrap's ivory (images 18 and 10: #D5C3B6, #CEC0B6) and the tapes
    #                                          (image 20: #D0C4B9, #D1C5BB) are the same lightness, so one default and
    #                                          one tone (the plan's "tapes a shade darker", #C9BEAB, isn't in the renders)
    Cloth_Secondary=(0.155, 0.154, 0.167),   # #28272B: the wrap's dark strip, images 18 and 10 (#272629, #28282C; spec
    #                                          #202033)
    Metal_Secondary=(0.780, 0.655, 0.512))   # #C7A783: the bracer's brass, image 19's front, brightest quarter (the ring's
#                                              #CAAB86; spec #9A835D)
SHARED = ("Leather_Primary", "Metal_Primary", "Leather_Tertiary")   # the boots' material.json, with the boots' tones: the
#   glove and strap leather measure #393838-#3B3A3A (images 09, 17), the bracer #2E2D2D (image 19), the boots #252527;
#   the strap's buckle #C0B5AE (image 09) against the boots' #BFB3A8; the glove's palest 1% #ABA7A2 against the boots'
#   pale cracks #B8AFA8
TONE = dict(leather=0.40, wear=0.90, thread=0.78, ivory=0.85, dark=0.50, metal=0.85, brass=0.85, hidden=0.30,
            edge=0.30)                 # leather, wear, thread, metal: the boots'; ivory: the top's pocket bags; dark: the
#                                        top's crop top (0.48)
WEAR_FROM, WEAR_EDGE = 0.2, 0.04       # the boots' wear A: past WEAR_FROM the pale wear takes Leather_Tertiary
ROUGH = dict(leather=0.55, wear=0.75, thread=0.70, gloss=0.42, ivory=0.90, dark=0.90, tape=0.88, metal=0.30, brass=0.36,
             hidden=0.90, hole=0.90)   # leather, wear, thread, metal: the boots'; cloth: the top's bags
GRAIN_TILE_MM, GRAIN_TILT = 300.0, 3.0                 # leather_red_02 as the boots'
CRACK = dict(half=0.30, fine_cell=7.0, fine_half=0.20, depth=0.04)      # the boots'
CELLS = dict(glove=8.0, strap=12.0, bracer=12.0)       # crack cells: image 17's glove about 8-10 across the 80 mm back of
#                                                        the hand; images 16 and 19 about 10-14 mm
WEAVE = 4 / TPM[G["cloth"]]            # 1.41 mm: four texels a thread, the finest that draws (image 10 reads about 1.2)
WEAVE_H = 0.14                         # mm
TWILL = dict(pitch=2.0, column=4.2, h=0.08)          # the tapes' herringbone
STRAP_STITCH = dict(pitch=3.5, width=0.7)            # the boots' straps
STRAP_ROW = 2.5                        # mm in from the strap's side (image 16: 12 px at 4.9 px/mm)
HOLES = (8.5, 29.0)                    # mm past the frame's edge (image 16: 39 and 135 px at 4.6 px/mm)
HOLE_AB = (1.5, 1.1)                   # half-axes, along and across (image 16: 14 x 10 px)
GLOVE_STITCH = dict(pitch=2.4, width=0.55)
GLOVE_ROW = 1.2                        # mm each side of a glove seam


def log(*a):
    print("OUT", *a, flush=True)


def gauss(x, w):
    return np.exp(-(x / w) ** 2)


# ----------------------------------------------------------------------------------------------- bake

def world_tris(meshes):
    """All pieces' loop triangles in world space, with each triangle's region, for the cover test."""
    V, T, reg, off = [], [], [], 0
    for m in meshes:
        V.append(m["co"])
        T.append(m["lv"][m["tl"]] + off)
        reg.append(m["region"][m["tp"]])
        off += len(m["co"])
    return np.concatenate(V), np.concatenate(T), np.concatenate(reg)


def bake():
    t0 = time.time()
    listed = {o.name for o in bpy.data.collections[COLL].objects if o.type == "MESH"}
    if listed != set(PIECES):
        raise RuntimeError(f"{COLL} holds {sorted(listed)}, the script's list is {sorted(PIECES)}")
    meshes = [tl.mesh_arrays(bpy.data.objects[n], {"group": "MP_UVGroup", "region": "MP_Region"}) for n in PIECES]
    tex = tl.bake_texels(meshes, SIZE)
    idx, piece, face, P, N = (tex[k] for k in ("idx", "piece", "face", "P", "N"))
    n = len(idx)
    log(f"raster: {n} texels ({100 * n / SIZE ** 2:.1f}%), {time.time() - t0:.0f} s")
    group, region, isl = np.zeros(n, np.uint8), np.zeros(n, np.uint8), np.full(n, -1, np.int32)
    base = 0
    for p, m in enumerate(meshes):
        sel = np.flatnonzero(piece == p)
        group[sel] = m["group"][face[sel]]
        region[sel] = m["region"][face[sel]]
        fi, _ = tl.face_islands(m, list(range(len(m["ls"]))))
        ids = np.array([fi[f] for f in range(len(m["ls"]))])
        isl[sel] = base + ids[face[sel]]
        base += int(ids.max()) + 1
    # what lies over each texel of a band or strip: a ray out along its normal
    V, T, treg = world_tris(meshes)
    tree = BVHTree.FromPolygons([tuple(v) for v in V], [tuple(int(i) for i in t) for t in T], all_triangles=True)
    cover = np.zeros(n, np.uint8)
    probe = np.flatnonzero(np.isin(region, STRAIGHT) & (group != G["hidden"]))
    Nn = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    O = P + Nn * 0.0002
    ray = tree.ray_cast
    for i, o, d in zip(probe.tolist(), O[probe].tolist(), Nn[probe].tolist()):
        hit = ray(Vector(o), Vector(d), 0.006)
        if hit[0] is not None:
            cover[i] = treg[hit[2]]
    log(f"cover: {len(probe)} texels probed, {int((cover > 0).sum())} under another layer, {time.time() - t0:.0f} s")
    ao_img = tl.bake_ao(meshes, AO_SIZE, AO_DISTANCE, AO_SAMPLES, "MP_WrapsTexBake")
    log(f"ao {time.time() - t0:.0f} s")
    CACHE.mkdir(parents=True, exist_ok=True)
    np.savez(CACHE / "bake.npz", idx=idx.astype(np.int32), P=P.astype(np.float32), N=N.astype(np.float16),
             piece=piece.astype(np.uint8), face=face.astype(np.int32), group=group, region=region, isl=isl,
             cover=cover, ao_img=ao_img.astype(np.float16))
    log(f"cached {CACHE / 'bake.npz'}, {time.time() - t0:.0f} s")


def load_bake():
    cache = CACHE / "bake.npz"
    if "rebake" in OPTS or not cache.is_file() or cache.stat().st_mtime < WORKBENCH.stat().st_mtime:
        bake()
    z = np.load(cache)
    return {k: z[k] for k in z.files}


# ----------------------------------------------------------------------------------------------- helpers

def bone(name):
    rig = bpy.data.objects["Armature"]
    return np.array(rig.matrix_world @ rig.data.bones[name].head_local) * 1000


def unit(v):
    return v / np.linalg.norm(v)


def fibres(s, a, cell, reach, seed, share=0.5, width=0.32):
    """Loose fibres across an edge (a: mm from it, s: mm along it): at most one in each `cell` mm, 1.5 to `reach` mm long,
    slanting and wavy (tools/texture_mosh_pit_top.py's frayed hems)."""
    k = np.floor(s / cell).astype(np.int64)
    h1, h2, h3 = tl.hash01(seed, k), tl.hash01(seed + 1, k), tl.hash01(seed + 2, k)
    L = 1.5 + (reach - 1.5) * h2
    s0 = (k + 0.2 + 0.6 * h3) * cell + (h1 - 0.5) * 0.9 * a + 0.3 * np.sin(a * 1.7 + 6.3 * h1)
    return (ss(width, width * 0.4, np.abs(s - s0)) * (h1 < share) * ss(L, L - 0.8, a)).astype(np.float32)


class Canvas:
    """The per-texel layers the steps write into: H (mm), tone, rough, metal, dye; pale (the leather's wear, 0..1, onto
    Leather_Tertiary), thread and needle holes (Leather_Tertiary rows), tonal (rows in the part's own dye)."""

    def __init__(self, d):
        self.d = d
        self.idx = d["idx"].astype(np.int64)
        n = self.n = len(self.idx)
        row, col = self.idx // SIZE, self.idx % SIZE
        self.P = d["P"].astype(np.float64)
        self.Pm = (self.P * 1000).astype(np.float32)
        Nn = d["N"].astype(np.float32)
        self.Nn = Nn / np.maximum(np.linalg.norm(Nn, axis=1, keepdims=True), 1e-6)
        self.piece, self.group, self.region, self.isl, self.cover = d["piece"], d["group"], d["region"], d["isl"], d["cover"]
        self.tpmm = TPM[self.group]
        self.umm, self.vmm = (col / self.tpmm).astype(np.float32), (row / self.tpmm).astype(np.float32)
        self.ao = tl.sample_ao(d["ao_img"].astype(np.float32), self.idx, SIZE).astype(np.float32)
        z = lambda v=0.0: np.full(n, v, np.float32)                  # noqa: E731
        self.H, self.tone, self.rough, self.metal = z(), z(TONE["hidden"]), z(ROUGH["hidden"]), z()
        self.pale, self.thread, self.hole, self.tonal = z(), z(), z(), z()
        self.cut = z()                # height steps on purpose: the strap's holes, the wrap's frayed edges
        self.dye = np.full(n, "Cloth_Primary", object)
        # each band's and strip's frame (a along, b across from one long edge, W its width), and the free edge
        self.a, self.b, self.W = z(np.nan), z(np.nan), z(np.nan)
        self.efree = z(np.inf)        # mm from the nearest long edge that no layer lies over
        self.dcov = z(np.inf)         # mm from where the layer over this one begins (on the uncovered side)
        self.covreg = np.zeros(n, np.uint8)     # that layer's region
        self.frames()

    def regions(self, *codes, groups=None):
        m = np.isin(self.region, codes)
        if groups is not None:
            m &= np.isin(self.group, [G[g] for g in groups])
        return np.flatnonzero(m)

    def fbm(self, sel, scale, octaves, seed):
        return tl.fbm(self.Pm[sel], scale, octaves, seed)

    def frames(self):
        """Straight islands (stage 5 laid them axis-aligned): a along the longer side, b across; which long edge is
        free and, on the free part, how far the layer over it begins."""
        sel = np.flatnonzero(np.isin(self.region, STRAIGHT) & np.isin(self.group, [G["leather"], G["cloth"]]))
        isl = self.isl[sel]
        order = np.argsort(isl, kind="stable")
        cuts = np.flatnonzero(np.diff(isl[order])) + 1
        self.info = []
        for part in np.split(order, cuts):
            t = sel[part]
            u, v = self.umm[t], self.vmm[t]
            if np.ptp(u) >= np.ptp(v):
                a, b = u, v
            else:
                a, b = v, u
            b = b - b.min()
            W = float(b.max())
            self.a[t], self.b[t], self.W[t] = a, b, W
            cov = self.cover[t] > 0
            side = 0
            if cov.sum() > 30:
                side = 1 if b[cov].mean() > W / 2 else -1
            if side == 0:
                self.efree[t] = np.minimum(b, W - b)
            else:
                self.efree[t] = b if side > 0 else W - b
                # where the layer over it begins, along a in 1.5 mm bins: the covered texel nearest the free edge
                x = b if side > 0 else W - b               # from the free edge
                k = np.floor((a - a.min()) / 1.5).astype(np.int64)
                nb = int(k.max()) + 1
                edge = np.full(nb, np.inf)
                np.minimum.at(edge, k[cov & (x > 0.25 * W)], x[cov & (x > 0.25 * W)])
                reg = np.zeros(nb, np.int64)
                ok = np.flatnonzero(cov & (x > 0.25 * W))
                first = np.full(nb, np.inf)
                np.minimum.at(first, k[ok], x[ok])
                at = ok[np.isclose(x[ok], first[k[ok]])]
                reg[k[at]] = self.cover[t][at]
                have = np.isfinite(edge)
                if have.sum() >= 3:
                    j = np.flatnonzero(have)
                    edge = np.interp(np.arange(nb), j, edge[j])
                    reg = reg[j][np.clip(np.searchsorted(j, np.arange(nb)), 0, len(j) - 1)]
                    pad = np.pad(edge, 2, mode="edge")
                    edge = np.median(np.stack([pad[i:i + nb] for i in range(5)]), axis=0)
                    d = edge[k] - x
                    up = (d >= 0) & ~cov
                    self.dcov[t[up]] = d[up]
                    self.covreg[t[up]] = reg[k][up]
            self.info.append(dict(island=int(isl[part[0]]), region=int(self.region[t[0]]), texels=len(t),
                                  length_mm=round(float(np.ptp(a)), 1), width_mm=round(W, 1), covered_side=side))

    def rows(self, sel, d, s, offsets, pitch, width, target="thread", groove=0.10):
        for off in offsets:
            t_, h_ = tl.stitch(d, s, off, pitch, width)
            arr = self.thread if target == "thread" else self.tonal
            arr[sel] = np.maximum(arr[sel], t_)
            self.hole[sel] = np.maximum(self.hole[sel], h_)
            self.H[sel] -= groove * gauss(d - off, 1.2)


def edge_lines(m, pick):
    """Mesh edges between two faces for which pick(region_f, region_g, cut) holds (cut: the corner UVs differ), as
    vertex chains."""
    corner, by_edge = {}, {}
    for f in range(len(m["ls"])):
        for L in range(m["ls"][f], m["ls"][f] + m["lt"][f]):
            corner[(f, int(m["lv"][L]))] = m["uv"][L]
            by_edge.setdefault(int(m["le"][L]), []).append(f)
    out = []
    for e, fs in by_edge.items():
        if len(fs) != 2:
            continue
        f, g = fs
        a, b = (int(v) for v in m["ev"][e])
        cut = not (np.abs(corner[(f, a)] - corner[(g, a)]).max() < 1e-6 and np.abs(corner[(f, b)] - corner[(g, b)]).max() < 1e-6)
        if pick(int(m["region"][f]), int(m["region"][g]), cut):
            out.append((a, b))
    return tl.chains(out)


# ----------------------------------------------------------------------------------------------- leather

def leather_base(c, rep):
    L = c.regions(84, 85, 86, 92, 93, 94, 98, 99, groups=["leather", "end"])
    src = tl.load_png(CC0 / "polyhaven_leather_red_02/leather_red_02_disp_4k.png")[..., 0]
    src = tl.box_blur(src - src.mean(), 1)
    src /= src.std()
    amp = tl.tile_slope_amplitude(src, GRAIN_TILE_MM, GRAIN_TILT)
    kg = src.shape[1] / GRAIN_TILE_MM
    grain = tl.bilinear(src, c.umm[L] * kg, c.vmm[L] * kg)
    rsrc = tl.load_png(CC0 / "polyhaven_leather_red_02/leather_red_02_rough_4k.png")[..., 0]
    rvar = tl.bilinear((rsrc - rsrc.mean()) / max(rsrc.std(), 1e-6), c.umm[L] * kg, c.vmm[L] * kg)
    del src, rsrc
    c.H[L] = amp * grain
    c.tone[L] = TONE["leather"] * (1 + 0.04 * grain) * (1 + 0.05 * c.fbm(L, 30.0, 2, 11))
    c.rough[L] = ROUGH["leather"] + 0.04 * np.clip(rvar, -2, 2)
    c.dye[L] = "Leather_Primary"
    hid = c.regions(84, 85, 86, 92, 93, 94, 98, 99, groups=["hidden"])
    c.tone[hid], c.rough[hid], c.dye[hid] = 0.8 * TONE["leather"], ROUGH["leather"], "Leather_Primary"
    rep["grain_amplitude_mm_per_sd"] = round(float(amp), 4)


def wear(c, sel, zone, cell, seed, crack_seed, weights=(0.85, 0.6, 0.8), keep=None):
    crack, scuff = tl.leather_wear(c.Pm[sel], zone, cell, seed=seed, crack_seed=crack_seed, half=CRACK["half"],
                                   fine_cell=CRACK["fine_cell"], fine_half=CRACK["fine_half"], weights=weights)
    if keep is not None:
        crack, scuff = crack * keep, scuff * keep
    c.H[sel] -= CRACK["depth"] * crack
    c.pale[sel] = np.maximum(c.pale[sel], np.maximum(crack, scuff))
    return crack, scuff


def round_len(reg):
    return np.array([math.pi * THICK.get(int(r), 1.0) / 2 for r in reg], np.float32)


def band_edges(c, sel, worn=0.55, seed=0):
    """A leather band's rounded edges: the edge rounds down (height), wears pale on its crest; returns the distance (mm)
    in from the band's side (negative on the round)."""
    rl = round_len(c.region[sel])
    e = np.minimum(c.b[sel], c.W[sel] - c.b[sel])
    x = e - rl                                       # mm across the outer face from where the round meets it
    crest = gauss(e - 0.5 * rl, 0.45 * rl + 0.6)
    c.H[sel] -= 0.25 * (1 - ss(-0.5 * rl, 0.8, x))
    c.pale[sel] = np.maximum(c.pale[sel], worn * crest * (0.5 + 0.5 * c.fbm(sel, 4.0, 2, seed)))
    return x + 0.5 * np.array([THICK.get(int(r), 1.0) for r in c.region[sel]], np.float32)


def glove(c, rep):
    t0 = time.time()
    S = c.regions(98, groups=["leather"])
    lip = c.regions(99, groups=["leather"])
    GL = np.concatenate([S, lip])
    p = c.Pm[GL]
    E, Wr = bone("Elbow_R"), bone("Wrist_R")
    A = unit(E - Wr)                                 # up the forearm
    k1 = {f: bone(f"{f}Finger1_R") for f in ("Index", "Middle", "Ring", "Pinky")}
    al, radial = unit(k1["Middle"] - Wr), unit(k1["Index"] - k1["Pinky"])
    pa = unit(np.cross(al, radial))
    pa = pa if pa[2] < 0 else -pa                    # out of the palm (uv_mosh_pit_wraps.hand_segments)
    back = -pa
    rig = bpy.data.objects["Armature"]
    joints, tips = [], []
    for f in ("Index", "Middle", "Ring", "Pinky", "Thumb"):
        js = [bone(f"{f}Finger{k}_R") for k in (1, 2, 3)]
        tip = js[2] + unit(js[2] - js[1]) * rig.data.bones[f"{f}Finger3_R"].length * 1000
        js.append(tip)
        tips.append(tip)
        for k in range(3):
            joints.append((f, k + 1, js[k], unit(js[k + 1] - js[k])))
    tw = (p - Wr) @ A                                # mm up the forearm from the wrist joint
    side = (p - Wr) @ back                           # > 0 toward the back of the hand (rough: the palm's plane)

    # the cuff's soft folds, rings round the forearm wandering into diagonals (images 09, 17: four to six from the wrist
    # to the lip), and the crests rubbed glossy
    cuff = ss(4.0, 25.0, tw)
    wr = tl.drape_wrinkles(p, 0.55, along=45.0, across=10.0, warp=14.0, warp_scale=60.0, seed=901, axis=A)
    c.H[GL] += cuff * wr
    crest = cuff * np.clip(wr / 0.55, 0, 1)
    # creases across each finger joint, three lines, on both faces of the finger (images 09 and 17)
    crease = np.zeros(len(GL), np.float32)
    knuck = np.zeros(len(GL), np.float32)
    wig = 0.5 * c.fbm(GL, 6.0, 2, 902)
    for f, k, J, u in joints:
        v = p - J
        t = v @ u
        r = np.linalg.norm(v - np.outer(t, u), axis=1)
        reach = 13.0 if k == 1 and f != "Thumb" else 10.0
        near = (r < reach) & (np.abs(t) < 6.0)
        if not near.any():
            continue
        lines = sum(gauss(t[near] - o + wig[near], 0.35) for o in (-1.7, 0.0, 1.7))
        strength = (1.0 if k > 1 else 0.6) * (1 - ss(0.7 * reach, reach, r[near]))
        crease[near] = np.maximum(crease[near], lines * strength)
        if k == 1 and f != "Thumb":                  # the knuckles: a band across each, on the back of the hand
            up = (p[near] - J) @ back
            knuck[near] = np.maximum(knuck[near], (1 - ss(2.0, 8.0, np.abs(t[near]))) * ss(1.0, 5.0, up))
    c.H[GL] -= 0.16 * np.clip(crease, 0, 1.5)
    tipz = np.zeros(len(GL), np.float32)
    for tip in tips:
        tipz = np.maximum(tipz, 1 - ss(4.0, 11.0, np.linalg.norm(p - tip, axis=1)))
    # the side seams (the UV cut between the back and palm halves, stage 5) and the lip's join
    m = tl.mesh_arrays(bpy.data.objects["MP_Glove"], {"group": "MP_UVGroup", "region": "MP_Region"})
    sides = edge_lines(m, lambda a, b, cut: a == b == R["shell"] and cut)
    joint = edge_lines(m, lambda a, b, cut: {a, b} == {R["shell"], R["lip"]})
    on = c.regions(98, groups=["leather"])
    dd, sa, _ = tl.kd_near(tl.sample_chains(sides, m["co"], 1), c.P[on], 0.006)
    dd, sa = dd * 1000, sa * 1000
    ok = np.isfinite(dd)
    q, dq, sq = on[ok], dd[ok], sa[ok]
    c.H[q] += 0.10 * gauss(dq - 0.9, 0.5) - 0.22 * gauss(dq, 0.3)          # a closed seam: two puffs and the crease
    c.tone[q] *= 1 - 0.18 * gauss(dq, 0.35)
    c.rows(q, dq, sq, (GLOVE_ROW,), **GLOVE_STITCH, target="tonal", groove=0.06)
    rep_seams = dict(side_chains=len(sides), side_texels=int(ok.sum()))
    dd, sa, _ = tl.kd_near(tl.sample_chains(joint, m["co"], 2), c.P[on], 0.006)
    dd, sa = dd * 1000, sa * 1000
    ok = np.isfinite(dd)
    c.rows(on[ok], dd[ok], sa[ok], (2.5,), **GLOVE_STITCH, target="tonal", groove=0.06)
    c.H[on[ok]] -= 0.12 * gauss(dd[ok], 0.5)
    rep_seams.update(lip_chains=len(joint), lip_texels=int(ok.sum()))
    # the rolled lip: a smoother, darker finish, worn on its crest
    lp = np.flatnonzero(c.region[GL] == R["lip"])
    c.tone[GL[lp]] = TONE["edge"] * (1 + 0.05 * c.fbm(GL[lp], 3.0, 2, 903))
    c.rough[GL[lp]] = 0.50
    # wear: everywhere a little (image 17's crackle covers the glove), more on the knuckles, the fingertips, the joints,
    # the folds' crests and the lip; a little less on the palm
    zone = np.clip(0.25 + 0.45 * knuck + 0.45 * tipz + 0.20 * np.clip(crease, 0, 1) + 0.30 * crest
                   + 0.35 * (c.region[GL] == R["lip"]) - 0.10 * (side < 0), 0, 1)
    # calmer than the boots' network (at their strength it drew bright veins over the whole glove, first renders
    # 2026-11-28): image 17's lines are thin and tan, the lighter patches broad
    wear(c, GL, zone, CELLS["glove"], seed=900, crack_seed=11, weights=(0.6, 0.45, 0.6))
    gloss = np.clip(0.8 * knuck + 0.7 * tipz + 0.8 * crest, 0, 1)
    c.rough[GL] += (ROUGH["gloss"] - c.rough[GL]) * gloss
    rep["glove"] = dict(texels=len(GL), seams=rep_seams, knuckle_texels=int((knuck > 0.5).sum()),
                        fold_crest_texels=int((crest > 0.5).sum()), seconds=round(time.time() - t0, 1))


def strap(c, rep):
    B = c.regions(84, 85, 86, groups=["leather"])
    x = band_edges(c, B, seed=910)                   # mm in from the strap's side
    band = np.flatnonzero(np.isin(c.region[B], [R["band"], R["tail"]]))
    q = B[band]
    c.rows(q, x[band], c.a[q], (STRAP_ROW,), **STRAP_STITCH)
    # holes: two on the band beside the buckle, on the side away from the keeper (image 16). Where the frame and the
    # keeper lie along the band: the band texels nearest their texels (the tail lies between them and the band)
    from mathutils.kdtree import KDTree
    same = B[c.region[B] == R["band"]]
    kd = KDTree(len(same))
    for j, q_ in enumerate(c.Pm[same].tolist()):
        kd.insert(q_, j)
    kd.balance()

    def along(texels):
        pts = c.Pm[texels[::max(1, len(texels) // 400)]].tolist()
        return np.array([c.a[same[kd.find(q_)[1]]] for q_ in pts])
    fr = along(np.flatnonzero(c.piece == PI["ArmBuckle"]))
    kp = along(c.regions(86, groups=["leather"]))
    lo, hi = float(fr.min()), float(fr.max())
    sgn = 1.0 if kp.mean() < lo else -1.0
    start = hi if sgn > 0 else lo
    bm = 0.5 * float(c.W[same[0]])
    punched = np.zeros(len(same), np.float32)
    for h in HOLES:
        at = start + sgn * h
        r = np.hypot((c.a[same] - at) / HOLE_AB[0], (c.b[same] - bm) / HOLE_AB[1])
        punched = np.maximum(punched, 1 - ss(0.85, 1.15, r))
    ph = same[punched > 0]
    pv = punched[punched > 0]
    c.H[ph] -= 0.6 * pv
    c.tone[ph] *= 1 - 0.85 * pv
    c.rough[ph] = np.maximum(c.rough[ph], ROUGH["hole"] * pv)
    keep = np.ones(len(B), np.float32)
    keep[np.searchsorted(B, ph)] = 1 - pv
    zone = np.clip(0.30 + 0.6 * ss(4.0, 0.0, x) + 0.3 * (c.region[B] != R["band"]), 0, 1)
    wear(c, B, zone, CELLS["strap"], seed=920, crack_seed=21, weights=(0.85, 0.65, 0.8), keep=keep)
    rim = np.zeros(len(same), np.float32)
    for h in HOLES:
        r = np.hypot((c.a[same] - (start + sgn * h)) / HOLE_AB[0], (c.b[same] - bm) / HOLE_AB[1])
        rim = np.maximum(rim, (r < 1.6).astype(np.float32))
    c.cut[same] = np.maximum(c.cut[same], rim)
    centres = []
    for h in HOLES:
        r = np.hypot((c.a[same] - (start + sgn * h)) / HOLE_AB[0], (c.b[same] - bm) / HOLE_AB[1])
        centres.append(np.round(c.Pm[same[r < 1]].mean(0), 1).tolist() if (r < 1).any() else None)
    c.cut[ph] = np.maximum(c.cut[ph], pv)
    rep["strap"] = dict(texels=len(B), holes=len(HOLES), hole_texels=int((pv > 0.5).sum()), hole_centres_mm=centres,
                        frame_along_mm=[round(lo, 1), round(hi, 1)], frame_length_mm=round(hi - lo, 1),
                        keeper_side=-int(sgn))


def bracer(c, rep):
    S = c.regions(92, 93, 94, groups=["leather"])
    reg = c.region[S]
    rl = round_len(reg)
    # each turn's free edge (the one no turn lies over) rounds down onto the turn below and wears pale (image 19); the
    # rims both edges
    e = c.efree[S]
    c.H[S] -= 0.30 * (1 - ss(0.0, rl + 1.2, e))
    crest = gauss(e - 0.5 * rl, 0.5 * rl + 0.7)
    c.pale[S] = np.maximum(c.pale[S], 0.7 * crest * (0.5 + 0.5 * c.fbm(S, 4.0, 2, 930)))
    # soft creases between the ridges (image 19)
    A = unit(bone("Elbow_L") - bone("Wrist_L"))
    c.H[S] += tl.drape_wrinkles(c.Pm[S], 0.30, along=30.0, across=8.0, warp=10.0, warp_scale=50.0, seed=931, axis=A)
    zone = np.clip(0.30 + 0.55 * ss(rl + 4.0, 0.5 * rl, e), 0, 1)
    wear(c, S, zone, CELLS["bracer"], seed=940, crack_seed=31, weights=(0.8, 0.6, 0.7))
    rep["bracer"] = dict(texels=len(S))


# ----------------------------------------------------------------------------------------------- cloth

def wrap(c, rep):
    t0 = time.time()
    S = c.regions(89, 90, 91, groups=["cloth"])
    reg = c.region[S]
    ivory = reg == R["ivory"]
    a, b = c.a[S], c.b[S]
    h, gap = tl.plain_weave(a, b, WEAVE)
    slub = c.fbm(S, 3.0, 2, 951)
    c.H[S] = WEAVE_H * h * (1 + 0.25 * slub)
    base = np.where(ivory, TONE["ivory"], TONE["dark"]).astype(np.float32)
    c.tone[S] = base * (0.86 + 0.14 * h) * (1 - 0.30 * gap) * (1 + 0.05 * slub) * (1 + 0.05 * c.fbm(S, 25.0, 2, 952))
    c.rough[S] = np.where(ivory, ROUGH["ivory"], ROUGH["dark"])
    c.dye[S] = np.where(ivory, "Cloth_Primary", "Cloth_Secondary")
    # creases, rings round the arm through the elbow, wandering into diagonals (images 10 and 18)
    E, Wl, Sh = bone("Elbow_L"), bone("Wrist_L"), bone("Shoulder_L")
    fore, upper = unit(E - Wl), unit(Sh - E)
    bis = unit(fore + upper)
    w = ss(-30.0, 30.0, (c.Pm[S] - E) @ bis)[:, None]
    A = (1 - w) * fore + w * upper
    A /= np.linalg.norm(A, axis=1, keepdims=True)
    c.H[S] += tl.drape_wrinkles(c.Pm[S], 0.35, along=25.0, across=6.0, warp=8.0, warp_scale=40.0, seed=953, axis=A)
    # dust: dark specks on the ivory; ivory lint on the dark (image 18)
    speck = ss(0.55, 0.80, c.fbm(S, 0.9, 2, 954)) * ss(-0.2, 0.3, c.fbm(S, 20.0, 2, 955))
    c.tone[S] *= np.where(ivory, 1 - 0.45 * speck, 1.0)
    lint = np.flatnonzero(~ivory & (speck > 0.4))
    c.tone[S[lint]], c.dye[S[lint]] = 0.30 + 0.25 * speck[lint], "Cloth_Primary"
    # the free edge, frayed: the last warp thread 0.2-1.6 mm in from the round, the weft's ends standing past it by up
    # to 2 mm (a third gone), and between them the crossing under it in their shadow: dark under the ivory, ivory under
    # the dark strip (each crossing laps over one of the other colour; the top turn lies over both)
    rl = round_len(reg)
    x = c.efree[S] - rl
    fin = np.isfinite(x)
    i = np.floor(a / WEAVE).astype(np.int64)
    key = c.isl[S].astype(np.int64) * 100003 + i
    last = 0.2 + 1.2 * (0.5 + 0.5 * tl.fbm(np.stack([a, np.zeros_like(a), c.isl[S] * 37.0], 1).astype(np.float32),
                                           5.0, 2, 961)) + 0.2 * tl.hash01(964, key)
    reach = np.where(tl.hash01(963, key) < 0.3, 0.0, 0.2 + 1.8 * tl.hash01(962, key) ** 2)   # some ends gone, most short
    fa = np.abs((a / WEAVE - i - 0.5) * WEAVE)
    on_weft = ss(0.34, 0.16, fa)
    beyond = fin & (x < last)
    stub = beyond & (x > last - reach)
    edge_dark = beyond * (1 - on_weft * stub)
    c.tone[S] *= 1 - 0.6 * edge_dark * (reg != R["dark"])
    lit = np.flatnonzero((reg == R["dark"]) & (edge_dark > 0.5))
    c.tone[S[lit]], c.dye[S[lit]] = 0.45 * TONE["ivory"], "Cloth_Primary"
    c.cut[S] = np.maximum(c.cut[S], ss(0.0, 0.3, (fin & (x < last + 0.5)).astype(np.float32)))
    c.H[S] -= 0.20 * edge_dark
    c.H[S] -= 0.15 * (fin * (1 - ss(-rl, 0.8, x)))
    # loose threads from the layer over it, lying on this one below its edge (image 18: ivory loops on the dark)
    dc = c.dcov[S]
    near = np.isfinite(dc) & (dc < 3.5)
    k = np.flatnonzero(near)
    fib = fibres(a[k], dc[k], cell=2.2, reach=4.0, seed=965, share=0.35, width=0.28)
    over = c.covreg[S[k]]
    take = (fib > 0.35) & np.isin(over, [R["dark"], R["ivory"], R["top"]])
    q = S[k[take]]
    col_ivory = over[take] == R["ivory"]
    c.tone[q] = np.where(col_ivory, TONE["ivory"] * 0.92, TONE["dark"] * 0.95) * (0.8 + 0.2 * fib[take])
    c.dye[q] = np.where(col_ivory, "Cloth_Primary", "Cloth_Secondary")
    c.H[q] += 0.10 * fib[take]
    # the inner faces and the end caps: the strip's own colour, in shadow
    rest = c.regions(89, 90, 91, groups=["hidden", "end"])
    iv = c.region[rest] == R["ivory"]
    c.tone[rest] = np.where(iv, 0.7 * TONE["ivory"], 0.8 * TONE["dark"])
    c.dye[rest] = np.where(iv, "Cloth_Primary", "Cloth_Secondary")
    c.rough[rest] = ROUGH["ivory"]
    rep["wrap"] = dict(texels=len(S), weave_mm=round(float(WEAVE), 3), frayed_texels=int((edge_dark > 0.5).sum()),
                       loose_thread_texels=int(len(q)), lint_texels=int(len(lint)), seconds=round(time.time() - t0, 1))


def tapes(c, rep):
    S = c.regions(80, 81, 82, 83, groups=["cloth"])
    reg = c.region[S]
    a, b = c.a[S], c.b[S]
    rl = round_len(reg)
    e = np.minimum(b, c.W[S] - b)
    x = e - rl                                       # mm across the face from the round
    hb = tl.herringbone(a, b, TWILL["pitch"], TWILL["column"])
    slub = c.fbm(S, 2.5, 2, 971)
    c.H[S] = TWILL["h"] * hb * (1 + 0.3 * slub)
    c.tone[S] = TONE["ivory"] * (0.92 + 0.08 * hb) * (1 + 0.04 * slub) * (1 + 0.04 * c.fbm(S, 25.0, 2, 972))
    c.rough[S], c.dye[S] = ROUGH["tape"], "Cloth_Primary"
    # the bound edge: a bead along each side, then a row in its own colour (image 20)
    c.H[S] += 0.12 * ss(-0.6 * rl, 0.2, x) * ss(1.6, 1.0, x)
    c.rows(S, x, a, (2.0,), pitch=2.6, width=0.55, target="tonal", groove=0.05)
    # soil: grey-brown smudges on the crossed wrap, faint on the tapes (image 11), more toward the edges
    cross = np.isin(reg, [R["wrap_under"], R["wrap_over"]])
    soil = ss(0.35, 0.75, c.fbm(S, 6.0, 3, 973) + 0.35 * c.fbm(S, 2.0, 2, 974)) * np.where(cross, 1.0, 0.4)
    soil = np.clip(soil + 0.2 * ss(2.5, 0.0, x) * ss(-0.1, 0.4, c.fbm(S, 3.0, 2, 975)), 0, 1)
    c.tone[S] *= 1 - 0.16 * soil
    c.rough[S] += 0.04 * soil
    c.H[S] += tl.drape_wrinkles(c.Pm[S], 0.18, along=40.0, across=10.0, warp=10.0, warp_scale=60.0, seed=976)
    rest = c.regions(80, 81, 82, 83, groups=["hidden", "end"])
    c.tone[rest], c.dye[rest], c.rough[rest] = 0.75 * TONE["ivory"], "Cloth_Primary", ROUGH["tape"]
    rep["tapes"] = dict(texels=len(S), soil_texels=int((soil > 0.5).sum()))


# ----------------------------------------------------------------------------------------------- hardware

def hardware(c, rep):
    K = c.regions(87, 88)
    c.tone[K], c.H[K], c.metal[K], c.rough[K], grime = tl.aged_metal(c.Pm[K], c.ao[K], TONE["metal"], ROUGH["metal"],
                                                                      980)
    c.dye[K] = "Metal_Primary"
    Bz = c.regions(95, 96, 97)
    t, H, mt, r, g2 = tl.aged_metal(c.Pm[Bz], c.ao[Bz], TONE["brass"], ROUGH["brass"], 985)
    spots = ss(0.50, 0.72, c.fbm(Bz, 1.1, 2, 989))           # image 19: dark spots along the arcs
    c.tone[Bz] = t * (1 - 0.55 * spots)
    c.H[Bz], c.metal[Bz], c.rough[Bz] = H - 0.02 * spots, mt * (1 - 0.4 * spots), r + 0.25 * spots
    c.dye[Bz] = "Metal_Secondary"
    rep["hardware"] = dict(buckle_texels=len(K), brass_texels=len(Bz), buckle_grime=round(float(grime.mean()), 3),
                           brass_grime=round(float(g2.mean()), 3))


# ----------------------------------------------------------------------------------------------- assemble

def boots_colours():
    have = json.loads(BOOTS.read_text(encoding="utf-8"))["colors"]
    return {k: have[k] for k in SHARED}


def compose(d):
    t0 = time.time()
    rep = {}
    c = Canvas(d)
    log(f"frames: {len(c.info)} straight islands, {int(np.isfinite(c.dcov).sum())} texels below a layer's edge, "
        f"{time.time() - t0:.0f} s")
    leather_base(c, rep)
    for step in (glove, strap, bracer, wrap, tapes, hardware):
        step(c, rep)
        log(f"{step.__name__} {time.time() - t0:.0f} s")
    n = c.n
    # thread and the leather's pale wear (the boots' wear A)
    stitched = c.thread > 0.35
    c.H += 0.14 * c.thread + 0.06 * c.tonal - 0.10 * c.hole
    c.tone *= 1 - 0.5 * c.hole
    leather = np.isin(c.group, [G["leather"]]) & (c.dye == "Leather_Primary")
    worn = leather & (c.pale > WEAR_FROM)
    ramp = ss(WEAR_FROM, 1.0, c.pale[worn])
    c.tone[worn] = WEAR_EDGE + (TONE["wear"] - WEAR_EDGE) * ramp * (0.9 + 0.1 * tl.fbm(c.Pm[worn], 1.5, 2, 81))
    c.rough[worn] += (ROUGH["wear"] - c.rough[worn]) * ramp
    c.dye[worn] = "Leather_Tertiary"
    c.tone[stitched], c.dye[stitched], c.rough[stitched] = TONE["thread"], "Leather_Tertiary", ROUGH["thread"]
    ton = (c.tonal > 0.35) & ~stitched
    c.tone[ton] = np.where(c.dye[ton] == "Leather_Primary", 0.55, c.tone[ton] * 0.92)
    c.rough[ton] = ROUGH["thread"]
    rep["thread_texels"] = int(stitched.sum())
    rep["tonal_row_texels"] = int(ton.sum())
    rep["wear_texels"] = int(worn.sum())
    # ambient occlusion, normals
    occl = np.where(c.group == G["metal"], 0.35, 0.6)
    tone = np.clip(c.tone * (1 - occl * (1 - c.ao)), 0.02, 1).astype(np.float32)
    rough = np.clip(c.rough, 0.08, 1).astype(np.float32)
    tl.check_finite(height=c.H, tone=tone, roughness=rough)
    nrm = tl.height_to_normal(SIZE, c.idx, c.H, c.P, 1 / (c.tpmm * 1000))
    tilt = tl.tilt_degrees(nrm)
    parts = dict(glove=np.isin(c.region, [98, 99]), strap=np.isin(c.region, [84, 85, 86]),
                 bracer=np.isin(c.region, [92, 93, 94]), wrap=np.isin(c.region, [89, 90, 91]),
                 tapes=np.isin(c.region, [80, 81, 82, 83]), metal=c.group == G["metal"])
    vis = c.group != G["hidden"]
    rep["nm_tilt_deg"] = {k: round(float(tilt[v & vis].mean()), 2) for k, v in parts.items() if (v & vis).any()}
    steps = tl.height_steps(SIZE, c.idx, c.H, c.P)
    rep["height_steps"] = {k: int(v[steps].sum()) for k, v in parts.items()}
    purpose = (c.cut[steps] > 0.01) | (c.thread[steps] > 0.05) | (c.hole[steps] > 0.05) | (c.tonal[steps] > 0.05)
    rep["height_steps_on_purpose"] = int(purpose.sum())
    log(f"composed {time.time() - t0:.0f} s, tilt {rep['nm_tilt_deg']}, steps {rep['height_steps']} "
        f"({rep['height_steps_on_purpose']} on purpose: holes, frayed edges, rows)")
    other = steps[~purpose]
    for k, v in parts.items():
        for i in other[v[other]][:4]:
            log(f"  step {k}: region {int(c.region[i])}, xyz mm {np.round(c.Pm[i], 1).tolist()}, H {c.H[i]:.3f}")
    # default colours: the shared ones from the boots; the rest each channel's mean tone over its texels that show (lit,
    # not under another layer, not an inner face), the game reading BM as linear (references/texturing.md section 3)
    colours = boots_colours()
    seen = (c.ao > 0.7) & (c.group != G["hidden"]) & (c.group != G["end"]) & (c.cover == 0)
    solve = {}
    for name, target in TARGET.items():
        sel = seen & (c.dye == name)
        if name == "Cloth_Primary":
            sel &= np.isin(c.region, [80, 81, 82, 83, 90])      # the ivory parts set it, not the lint and threads
        if name == "Cloth_Secondary":
            sel &= np.isin(c.region, [89, 91])
        mean = float(tone[sel].mean())
        colours[name] = [round(float(v), 4) for v in
                         np.clip(tl.lin(np.array(target)) / (mean * tl.cone_weight(tl.CONES[name])), 0, 1)]
        solve[name] = dict(texels=int((c.dye == name).sum()), tone_mean=round(mean, 3), target_srgb=target)
    rep["dye"] = solve
    rep["colours_linear"] = colours
    rep["shared_from"] = str(BOOTS.relative_to(ROOT))
    rep["dye_texels"] = {k: int((c.dye == k).sum()) for k in sorted(set(c.dye.tolist()))}
    rep["islands"] = c.info
    atlas = tl.Atlas(SIZE, c.idx, 24)
    clear = atlas.clear_block(CLEAR_PX, 16) or tl.free_block(SIZE, c.idx, CLEAR_PX, 24)
    if clear is None:
        raise RuntimeError(f"no free {CLEAR_PX} px block for the cut-out shader's see-through area")
    rep["clear_block_px"] = dict(x=clear[0], y_from_bottom=clear[1], size=CLEAR_PX)
    maps = tl.encode_maps(atlas, tone, nrm, rough, c.metal, c.dye, clear, "Cloth_Primary", CLEAR_PX)
    preview = tl.preview_maps(atlas, tone, nrm, c.dye, colours, as_built=True)
    preview["pm"] = maps["PM"]
    log(f"maps {time.time() - t0:.0f} s")
    return maps, preview, colours, rep


def material_json():
    path = PROJECT / "art/material.json"
    if path.is_file():
        return json.loads(path.read_text(encoding="utf-8"))
    # plan 5.3 and 5.4: the cut-out two-sided shader on all three items; the wraps mask nothing (skin shows between
    # every piece)
    return {"shader": "CHAR_BASE_AlphaTest_2S", "normal_encoding": "bg3-ag", "mask_slots": [], "colors": {}}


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
    (OUT / "texture-report.json" if OUT else REVIEW / "stage6-texture-report.json").write_text(
        json.dumps(rep, indent=1) + "\n", encoding="utf-8")
    log("report", json.dumps({k: rep[k] for k in ("colours_linear", "nm_tilt_deg", "height_steps", "dye")}))


if __name__ == "__main__":
    main()
