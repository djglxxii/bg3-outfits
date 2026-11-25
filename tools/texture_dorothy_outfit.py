"""Dorothy clothes, stage 6: BM, NM, PM and MSK at 4096 on the stage-5 UVs (tools/uv_dorothy_outfit.py).

Run headless on the workbench. It never saves the .blend:
  tools\\bin\\blender.cmd --background reference\\game\\workbench\\dorothy.blend --python-exit-code 1 \\
      --python tools\\texture_dorothy_outfit.py -- [--rebake] [--bake-only] [--refold] [--wear=x] \\
      [--leather-srgb=r,g,b] [--leather-rough=x] [--as-built] [--out=<dir>]

Method: the skill's texlib (references/texturing.md); tools/texture_dorothy_boots.py is the first worked
example. This one adds what layered clothes need:
- pieces with a unique tail after their mirrored halves (the placket, the belt tip, the buckle; the split
  spec is derived from the face centres as in the UV script)
- lines measured in 3D per piece and labelled by what they are: a boundary between two region tags
  (10 * a + b), the mirror line, a same-region UV seam, a sharp edge, a free edge (100 + region). Each
  "field" below measures, for the texels of some regions, the distance to the nearest of a set of lines and
  the arc length along it, so stitching, scallops, lace and embroidery are drawn in mm along real lines
- cut-outs: per-texel alpha for the lace eyelets and scallops and the stocking welt (CHAR_BASE_AlphaTest_2S)
- AO baked with the mirrored halves present as occluders
- folds (v3, 2026-11-19; references/folds.md): crease curves traced from foldlib's body field on the shorts,
  stocking knit and vest (TEX_FOLDS), cached in folds.npz (traced again when bake.npz is newer, the trace
  settings change, or with --refold), and the garter clip's pull on the welt (PULL): ridges fanning down from
  the clip on the knit, the net's holes stretched toward it on the welt
- worn denim (v5, 2026-11-20; DENIM): a quieter cloth, heavy double topstitching, welts, panels puffed between
  the seams, roped hems and worn edges, after the jean shorts in the Sugewa mod (measured, not copied)

1. Bake, cached in reference/game/workbench/build-dorothy-outfit-tex/bake.npz (redone when the workbench is
   newer, or with --rebake).
2. Compose height (mm), tone (sRGB grey), roughness, metalness, alpha and dye region per texel.
3. Write projects/dorothy-outfit/art/textures/{BM,NM,PM,MSK}.png, the default dye colours in
   art/material.json and review/texture-report.json; preview albedo and normal go to the cache folder.
   With --out=<dir> all of it goes to <dir> instead, for a preview. --wear, --leather-srgb (the belt's
   Leather_Primary target) and --leather-rough (the belt's base roughness) override the defaults.
   --as-built draws the preview albedo, and nothing else, as the built DDS reaches the game
   (texlib.preview_maps); without --out it replaces the cached preview, which the icon references and
   review renders read.

Dye channels (stage-1 plan §4.4): Cloth_Primary denim; Cloth_Secondary the whites; Accent_Color the thigh
ribbons and the embroidery (darker by tone); Leather_Primary the belt; Metal_Primary the hardware. Colour
targets come from the turnaround's palette and the images' blues; amplitudes, pitches and pattern sizes are
my choices [mine], matched by eye to art/source/reference/.
"""
import json
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import foldlib as fl  # noqa: E402  (references/folds.md)
import texlib as tl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPTS = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in ARGS if a.startswith("--"))
SLUG = "dorothy-outfit"
PROJECT = ROOT / "projects" / SLUG
CACHE = ROOT / "reference/game/workbench/build-dorothy-outfit-tex"
CC0 = ROOT / "reference/cc0"
WORKBENCH = Path(bpy.data.filepath)

SIZE, AO_SIZE, AO_DISTANCE, AO_SAMPLES = 4096, 2048, 0.04, 128      # as the boots [mine]
PIECES = ["DOR_Stockings", "DOR_StockingBows", "DOR_Garters", "DOR_GarterHardware", "DOR_Shorts",
          "DOR_ShortsLace", "DOR_Belt", "DOR_BeltLoops", "DOR_Buckle", "DOR_Buttons", "DOR_Corset",
          "DOR_CorsetLace", "DOR_Vest", "DOR_VestBows", "DOR_Studs"]
PI = {n: i for i, n in enumerate(PIECES)}
GROUPS = ["cloth", "corset_front", "stocking", "metal", "hidden"]       # uv_dorothy_outfit.GROUPS
G = {g: i for i, g in enumerate(GROUPS)}
MIRROR, SEAM, SHARP = 90, 91, 92
SHARP_DEG = 30.0


def FREE(r):
    return 100 + r


def PAIR(a, b):
    return 10 * min(a, b) + max(a, b)


# Fields: name -> (piece, lines, regions of the texels measured; None = all). A line key is a label, "free"
# (every free edge), or (label, "bottom"/"top"): free edges whose face lies above / below them.
FIELDS = {
    "welt_top": ("DOR_Stockings", [FREE(2)], [2]),
    "welt_join": ("DOR_Stockings", [PAIR(1, 2)], [1, 2]),
    "sbow_edge": ("DOR_StockingBows", ["free"], None),
    "vbow_edge": ("DOR_VestBows", ["free"], None),
    "garter_edge": ("DOR_Garters", ["free"], None),
    "shorts": ("DOR_Shorts", [PAIR(1, 2), PAIR(1, 4), PAIR(3, 5), MIRROR, SEAM], [1, 2, 3, 4, 5]),
    "placket": ("DOR_Shorts", [FREE(6)], [6]),
    "frill_edge": ("DOR_ShortsLace", [(FREE(2), "bottom")], [2]),
    "belt_edge": ("DOR_Belt", [SHARP], None),
    "loop_edge": ("DOR_BeltLoops", ["free"], None),
    "corset": ("DOR_Corset", [PAIR(1, 2), PAIR(1, 3), PAIR(1, 4), PAIR(2, 3), PAIR(2, 5), PAIR(3, 4),
                              PAIR(1, 6), PAIR(2, 6), PAIR(3, 6), PAIR(4, 6), PAIR(5, 6), MIRROR], [1, 2, 3, 4, 5]),
    "neckline": ("DOR_Corset", [PAIR(1, 6)], [1]),
    "busk_edge": ("DOR_Corset", [PAIR(2, 5)], [1, 2, 3]),
    "clace_edge": ("DOR_CorsetLace", [(FREE(2), "bottom")], [2]),
    "vest": ("DOR_Vest", [PAIR(1, 2), PAIR(1, 3), PAIR(1, 4), PAIR(2, 3), PAIR(2, 4), PAIR(3, 4), MIRROR],
             [1, 2, 3, 4]),
    "tab": ("DOR_Vest", [FREE(6)], [6]),
}

# v3 fold pass (2026-11-19): creases in the NM where the body bunches the cloth (foldlib.body_field), finer than
# the 30 mm folds the create scripts put in the mesh (references/folds.md). Per piece: the regions it covers, fold
# spacing (mm), the compression where a fold starts and stops (these four are traced at bake time and cached in
# folds.npz), the compression for full depth, depth (mm, ridge to valley), bias (the valleys' share of it) and
# tone (ridge lighter, valley darker). [all mine: spacing from the pitch of the creases in the photo and the
# turnaround (denim 10-15 mm, the stocking's knit 5-8 mm); depth so that the fold zones' NM tilt comes near the
# vanilla pants' ~15 deg (review/crease-field-v2.png); the vest's compression is about 10x weaker, as in
# create_dorothy_vest.py VFOLD.] Region tags: create_dorothy_shorts.py (waistband 1, seat and front 2, legs 3),
# create_dorothy_stockings.py (knit 1), create_dorothy_vest.py (back 1, front 2).
# v4 shorts (2026-11-19): in game the 12 mm creases with sharp valleys (and the modelled 30 mm folds) read as
# contour lines banked at the hip crease, with the cloth above untouched (the user: "the shorts still have an odd
# look"). The user's model, Skirbie's Dolphin Shorts (docs/third-party-mod-study.md "Soft cloth folds"), has a
# few broad soft drag folds sweeping from the crotch toward the hips (front: median wavelength 48 mm, heights
# -2.4..+2.1 mm; back +-0.7 mm) and faint wrinkles over every panel. So the shorts take drag folds 48 mm apart
# [the study's front], soft (profile "soft": round valleys), seeded lower and stopped later than v3 so they run
# long, 12 mm off the waistband seam and hems (edge), each fold's depth varied (jitter) and its width wobbling
# (wobble, mm), plus drape wrinkles everywhere (SHORTS_WRINKLES). depth (ridge to valley) is tuned so the
# front measures near the study's (scripts/nm_bands.py) [the rest mine]. The stockings and vest keep v3's
# creases (profile "crease": sharp valleys), now drawn from the two nearest curves like the shorts' folds; from
# the nearest curve alone they stepped at 148 and 788 texels (texlib.height_steps).
TEX_FOLDS = {
    "DOR_Shorts": dict(regions=[2, 3], spacing=48.0, seed=0.04, stop=0.01, full=0.08, depth=7.0, bias=0.5,
                       tone=(0.06, 0.08), profile="soft", edge=12.0, jitter=(0.55, 1.15), wobble=4.0,
                       back=0.3, side_mm=(0.0, 60.0), taper=0.15),
    "DOR_Stockings": dict(regions=[1], spacing=7.0, seed=0.06, stop=0.035, full=0.15, depth=1.4, bias=0.3,
                          tone=(0.0, 0.08), profile="crease"),
    "DOR_Vest": dict(regions=[1, 2], spacing=12.0, seed=0.008, stop=0.003, full=0.014, depth=2.2, bias=0.3,
                     tone=(0.06, 0.10), profile="crease"),
}
FOLD_TRACE_KEYS = ("regions", "spacing", "seed", "stop", "edge", "taper", "profile")
# Drape wrinkles on the shorts (texlib.drape_wrinkles): amp mm (95 % under it), lengths round (along) and up
# (across) the body, the warp; per region a share of amp (the waistband and placket are stiffer, the facings
# hidden); tone lighter on the crests, darker in the troughs [amp from the study's back panel and waistband,
# the lengths from its NM, the rest mine].
SHORTS_WRINKLES = dict(amp=0.7, along=90.0, across=28.0, warp=30.0, warp_scale=150.0, seed=181,
                       share={1: 0.5, 2: 1.0, 3: 1.0, 6: 0.5}, tone=(0.04, 0.05))
# Drag folds on the shorts' front (texlib.fan_folds): soft folds from the crotch (anchor, mm) curving up and out
# toward the hips over the whole front, where the compression folds only fill the hip crease; faded to nothing
# toward the back over side_mm of y (front y > 0) [the pattern and spacing from the Dolphin front
# (reference/game/mods-gltf/slgerie/, git-ignored); depth, bend, length and fade mine, tuned with
# scripts/nm_bands.py].
SHORTS_DRAG = dict(anchor_mm=(0.0, 0.0, 950.0), axis=(0.0, 1.0, 0.0), depth=5.5, spacing=48.0, r0=100.0,
                   bend=0.3, length=120.0, start=(40.0, 80.0), warp=8.0, seed=191, side_mm=(0.0, 60.0),
                   tone=(0.05, 0.05))
# v5 worn denim (2026-11-20): the ridges' tone lifts above (folds 0.03 -> 0.06 shorts, 0.04 -> 0.06 vest; wrinkles
# 0.02 -> 0.04; drag 0.02 -> 0.05) fade the crests the way worn denim fades (whiskers) [mine].
# Welt pull lines (v3, 2026-11-19): the garter clip pulls the welt up to a peak (create_dorothy_stockings.py
# welt_pull) and the knit under it into fine tension ridges that fan down from the clip. Ridges every `angle`
# degrees out to +-`fan`, `height` mm high and `width` mm wide (Gaussian), from `start` mm below the clip, gone by
# `reach` mm; tone darker on the ridges by `tone` [all mine].
PULL = dict(angle=10.0, fan=(35.0, 50.0), height=0.45, width=1.0, start=(2.0, 6.0), reach=(40.0, 65.0), tone=0.07,
            strain=0.8, strain_reach=(8.0, 50.0), strain_fan=(40.0, 65.0))
# The welt is open net, so the ridges barely show on it: there the pull stretches the net's holes along the rays
# from the clip, up to 1 + strain long and 1 - strain / 2 wide at the clip, fading over strain_reach mm and
# strain_fan degrees [mine].


def clip_frame(Pm, welt):
    """The garter clip (the welt's highest texel, mm), the unit vector out from the leg's axis there and the one
    around the leg (z x out), from the welt texels of one leg."""
    clip = Pm[welt[np.argmax(Pm[welt, 2])]]
    out = clip[:2] - Pm[welt, :2].mean(0)
    out = np.array([out[0], out[1], 0.0]) / np.linalg.norm(out)
    return clip, out, np.array([-out[1], out[0], 0.0])


def log(*a):
    print("OUT", *a, flush=True)


# ----------------------------------------------------------------------------------------------- bake

def split_spec(o):
    """uvlib.split_faces spec from the face order, as uv_dorothy_outfit.split_spec: left faces first, then
    their mirrors (centres within 3 mm), then a unique tail; a piece not built that way is all unique."""
    P = o.data.polygons
    nl = 0
    while nl < len(P) and P[nl].center.x > 0:
        nl += 1
    k = 0
    while (k < nl and nl + k < len(P) and len(P[k].vertices) == len(P[nl + k].vertices)
           and (Vector((-P[k].center.x, P[k].center.y, P[k].center.z)) - P[nl + k].center).length < 0.003):
        k += 1
    if nl == 0 or k < nl:
        return (0, 0)
    return nl if 2 * nl == len(P) else (nl, 2 * nl)


def piece_lines(obj, m):
    """Labelled edges of the whole mesh (both halves): {label: [(a, b)]}, plus (FREE(r), "bottom"/"top")."""
    me = obj.data
    n_poly, n_e = len(m["ls"]), len(me.edges)
    lt, ls = m["lt"], m["ls"]
    loops = np.repeat(ls, lt) + (np.arange(lt.sum()) - np.repeat(np.cumsum(lt) - lt, lt))
    poly_of = np.empty(len(m["lv"]), np.int64)
    poly_of[loops] = np.repeat(np.arange(n_poly), lt)
    e_of = m["le"]
    order = np.argsort(e_of, kind="stable")
    cnt = np.bincount(e_of, minlength=n_e)
    first = np.full(n_e, -1, np.int64)
    second = np.full(n_e, -1, np.int64)
    start = np.concatenate([[0], np.cumsum(cnt)[:-1]])
    has = cnt >= 1
    first[has] = poly_of[order[start[has]]]
    two = cnt == 2
    second[two] = poly_of[order[start[two] + 1]]
    nrm = np.empty(n_poly * 3)
    me.polygons.foreach_get("normal", nrm)
    nrm = nrm.reshape(-1, 3)
    ctr = np.empty(n_poly * 3)
    me.polygons.foreach_get("center", ctr)
    ctr = ctr.reshape(-1, 3)
    seam = np.zeros(n_e, bool)
    me.edges.foreach_get("use_seam", seam)
    reg = m["region"]
    ev, co = m["ev"], m["co"]
    out = {}
    for e in range(n_e):
        a, b = int(ev[e, 0]), int(ev[e, 1])
        f1, f2 = int(first[e]), int(second[e])
        if cnt[e] == 2 and reg[f1] != reg[f2]:
            key = PAIR(int(reg[f1]), int(reg[f2]))
        elif cnt[e] == 1:
            key = FREE(int(reg[f1]))
            mid = (co[a] + co[b]) / 2
            t = co[b] - co[a]
            t /= max(np.linalg.norm(t), 1e-12)
            p = ctr[f1] - mid
            p -= p.dot(t) * t
            pn = max(np.linalg.norm(p), 1e-12)
            if p[2] > 0.5 * pn:
                out.setdefault((key, "bottom"), []).append((a, b))
            elif p[2] < -0.5 * pn:
                out.setdefault((key, "top"), []).append((a, b))
        elif abs(co[a, 0]) < 1e-5 and abs(co[b, 0]) < 1e-5:
            key = MIRROR
        elif cnt[e] == 2 and seam[e]:
            key = SEAM
        elif cnt[e] == 2 and math.degrees(math.acos(np.clip(nrm[f1].dot(nrm[f2]), -1, 1))) > SHARP_DEG:
            key = SHARP
        else:
            continue
        out.setdefault(key, []).append((a, b))
    return out


def measure(name, m, lines, keys, pts):
    """Distance (mm), arc length (mm) and chain index to the nearest of the lines; the chain table."""
    polys, table = [], []
    for key in keys:
        if key == "free":
            edges = [e for k, v in lines.items() if isinstance(k, int) and k >= 100 for e in v]
        else:
            edges = lines.get(key, [])
        for p in tl.chains(edges):
            if len(p) < 2:
                continue
            pts3 = m["co"][p]
            polys.append(p)
            table.append(dict(label=key if isinstance(key, (int, str)) else f"{key[0]}_{key[1]}",
                              closed=bool(p[0] == p[-1]),
                              length_mm=round(float(np.linalg.norm(np.diff(pts3, axis=0), axis=1).sum() * 1000), 1),
                              start_mm=[round(float(v), 1) for v in pts3[0] * 1000],
                              end_mm=[round(float(v), 1) for v in pts3[-1] * 1000],
                              edges=len(p) - 1))
    if not polys:
        raise RuntimeError(f"field {name}: no lines for {keys}")
    samples = tl.merge_samples(*[tl.sample_chains([p], m["co"], i) for i, p in enumerate(polys)])
    d, s, c = tl.kd_query(samples, pts)
    return (d * 1000).astype(np.float32), (s * 1000).astype(np.float32), c.astype(np.int16), table


def bake():
    t0 = time.time()
    objs = [bpy.data.objects[n] for n in PIECES]
    specs = {o.name: split_spec(o) for o in objs}
    meshes = [tl.mesh_arrays(o, {"group": "DOR_UVGroup", "region": "DOR_Region"}, split=specs[o.name]) for o in objs]
    log("split specs", specs)
    tex = tl.bake_texels(meshes, SIZE)
    idx, piece, face, P, N = tex["idx"], tex["piece"], tex["face"], tex["P"], tex["N"]
    n = len(idx)
    log(f"{n} texels covered ({100 * n / SIZE ** 2:.1f}%), {time.time() - t0:.0f} s")
    group = np.zeros(n, np.uint8)
    region = np.zeros(n, np.uint8)
    for p, m in enumerate(meshes):
        sel = np.flatnonzero(piece == p)
        group[sel] = m["group"][face[sel]]
        region[sel] = m["region"][face[sel]]

    lines = {o.name: piece_lines(o, m) for o, m in zip(objs, meshes)}
    meta = {"split": {k: v for k, v in specs.items()},
            "lines": {name: {str(k): len(v) for k, v in ln.items()} for name, ln in lines.items()}}
    arrays, tables = {}, {}
    for name, (pname, keys, regions) in FIELDS.items():
        p = PI[pname]
        sel = np.flatnonzero((piece == p) & (np.isin(region, regions) if regions else True))
        d, s, c, table = measure(name, meshes[p], lines[pname], keys, P[sel])
        arrays[f"f_{name}_i"] = sel.astype(np.int32)
        arrays[f"f_{name}_d"], arrays[f"f_{name}_s"], arrays[f"f_{name}_c"] = d, s, c
        tables[name] = table
        log(f"field {name}: {len(sel)} texels, {len(table)} chains, {time.time() - t0:.0f} s")
    meta["chains"] = tables

    log(f"bake ambient occlusion at {AO_SIZE}, {AO_SAMPLES} samples, distance {AO_DISTANCE} m, mirrored halves occluding")
    ao_img = tl.bake_ao(meshes, AO_SIZE, AO_DISTANCE, AO_SAMPLES, "DOR_OutfitTexBake", occlude_mirrored=True)
    log(f"  ao done {time.time() - t0:.0f} s")
    CACHE.mkdir(parents=True, exist_ok=True)
    np.savez(CACHE / "bake.npz", idx=idx.astype(np.int32), P=P.astype(np.float32), N=N.astype(np.float16),
             piece=piece.astype(np.uint8), group=group, region=region, ao_img=ao_img.astype(np.float16),
             meta=json.dumps(meta), **arrays)
    log(f"cached {CACHE / 'bake.npz'} {time.time() - t0:.0f} s")


def load_bake():
    cache = CACHE / "bake.npz"
    if "rebake" in OPTS or not cache.is_file() or cache.stat().st_mtime < WORKBENCH.stat().st_mtime:
        bake()
    z = np.load(cache)
    return {k: z[k] for k in z.files}


class Fields:
    """Per-texel access to the cached fields: f.get(name) -> (texel positions, d mm, s mm, chain)."""

    def __init__(self, d, meta):
        self.d, self.meta = d, meta

    def get(self, name):
        return (self.d[f"f_{name}_i"].astype(np.int64), self.d[f"f_{name}_d"], self.d[f"f_{name}_s"],
                self.d[f"f_{name}_c"].astype(np.int64))

    def chains(self, name):
        return self.meta["chains"][name]


# --------------------------------------------------------------------------------------------- patterns

def sd_ellipse(p, q, a, b):
    """Approximate signed distance (mm) to the ellipse (p/a)^2 + (q/b)^2 = 1: its value over its gradient."""
    r = np.sqrt((p / a) ** 2 + (q / b) ** 2)
    g = np.sqrt((p / a ** 2) ** 2 + (q / b ** 2) ** 2) / np.maximum(r, 1e-6)
    return np.where(r > 1e-4, (r - 1) / np.maximum(g, 1e-6), -min(a, b)).astype(np.float32)


def rotate(p, q, ang):
    c, s = math.cos(ang), math.sin(ang)
    return c * p + s * q, -s * p + c * q


class Canvas:
    """Shapes drawn in a 2D chart (a, b in mm) over a set of texels: the union's signed distance (mm,
    negative inside), a dome per shape (0 at its edge, 1 on its spine) and the kind of the shape on top."""

    def __init__(self, a, b):
        self.a, self.b = a.astype(np.float32), b.astype(np.float32)
        self.sd = np.full(len(a), 1e3, np.float32)
        self.dome = np.zeros(len(a), np.float32)
        self.kind = np.zeros(len(a), np.uint8)

    def box(self, a0, a1, b0, b1):
        return np.flatnonzero((self.a > a0) & (self.a < a1) & (self.b > b0) & (self.b < b1))

    def put(self, sel, sd, half, kind):
        dome = np.sqrt(np.clip(-sd / half, 0, 1))
        k = self.kind[sel]
        k[(sd < self.sd[sel]) & (sd < 0)] = kind
        self.kind[sel] = k
        self.sd[sel] = np.minimum(self.sd[sel], sd)
        self.dome[sel] = np.maximum(self.dome[sel], dome)

    def disc(self, a0, b0, r, kind=1):
        sel = self.box(a0 - r - 1, a0 + r + 1, b0 - r - 1, b0 + r + 1)
        self.put(sel, np.hypot(self.a[sel] - a0, self.b[sel] - b0) - r, r, kind)

    def ellipse(self, a0, b0, ra, rb, ang, kind=1):
        R = max(ra, rb) + 1
        sel = self.box(a0 - R, a0 + R, b0 - R, b0 + R)
        p, q = rotate(self.a[sel] - a0, self.b[sel] - b0, ang)
        self.put(sel, sd_ellipse(p, q, ra, rb), min(ra, rb), kind)

    def leaf(self, a0, b0, ang, length, width, kind=2):
        """A pointed leaf from its base (a0, b0) along ang (radians from +a), widest 40% along."""
        R = length + width + 1
        sel = self.box(a0 - R, a0 + R, b0 - R, b0 + R)
        p, q = rotate(self.a[sel] - a0, self.b[sel] - b0, ang)
        t = np.clip(p / length, 0, 1)
        w = 0.5 * width * np.sin(np.pi * t ** 0.85)
        sd = np.where(p <= 0, np.hypot(p, q), np.where(p >= length, np.hypot(p - length, q), np.abs(q) - w))
        self.put(sel, sd.astype(np.float32), np.maximum(w, 0.3), kind)
        vein = (np.abs(q) < 0.22) & (t > 0.08) & (t < 0.85)
        k = self.kind[sel]
        k[vein & (sd < 0)] = 5
        self.kind[sel] = k

    def curve(self, pts, width, kind=3):
        """A stem along a polyline of (a, b) points."""
        pts = np.asarray(pts, np.float32)
        lo, hi = pts.min(axis=0) - width - 1, pts.max(axis=0) + width + 1
        sel = self.box(lo[0], hi[0], lo[1], hi[1])
        a, b = self.a[sel], self.b[sel]
        best = np.full(len(sel), 1e3, np.float32)
        for (a0, b0), (a1, b1) in zip(pts[:-1], pts[1:]):
            da, db = a1 - a0, b1 - b0
            L2 = max(da * da + db * db, 1e-9)
            t = np.clip(((a - a0) * da + (b - b0) * db) / L2, 0, 1)
            best = np.minimum(best, np.hypot(a - a0 - t * da, b - b0 - t * db))
        self.put(sel, best - width / 2, width / 2, kind)

    def flower(self, a0, b0, R, rot=0.0, petals=5):
        """Round petals touching round a raised centre (a French-knot cluster)."""
        for i in range(petals):
            ang = rot + 2 * math.pi * i / petals
            self.disc(a0 + 0.52 * R * math.cos(ang), b0 + 0.52 * R * math.sin(ang), 0.46 * R, kind=1)
        self.disc(a0, b0, 0.24 * R, kind=4)


def wave(a0, a1, b0, amp, period, phase, step=1.0):
    """Polyline points of a wavy stem b = b0 + amp sin(2 pi a / period + phase), a0..a1."""
    a = np.arange(a0, a1 + step, step)
    return np.stack([a, b0 + amp * np.sin(2 * np.pi * a / period + phase)], axis=1)


def bezier(p0, p1, p2, p3, n=24):
    t = np.linspace(0, 1, n)[:, None]
    p0, p1, p2, p3 = (np.asarray(p, np.float32) for p in (p0, p1, p2, p3))
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3


def scallop(d, u, pitch, depth):
    """Distance (mm) inside a scalloped edge: d mm in from the straight edge, u mm from a scallop's centre.
    Each scallop is a half ellipse reaching the edge at its centre; between them a notch `depth` deep."""
    x = np.clip(2 * u / pitch, -1, 1)
    root = np.sqrt(np.clip(1 - x * x, 1e-3, 1))
    edge = depth * (1 - root)
    slope = np.minimum(depth * np.abs(x) / root * 2 / pitch, 6.0)
    return ((d - edge) / np.sqrt(1 + slope * slope)).astype(np.float32)


def eyelet_holes(cv, P):
    """Broderie anglaise holes for one repeat (u from -P/2 to P/2, d up from the edge): a six-petal flower
    eyelet over each scallop, round eyelets up the notch columns, leaf eyelets, a beading row. [mine]"""
    cv.disc(0, 8.8, 0.95)
    for k in range(6):
        ang = math.radians(30 + 60 * k)
        cv.ellipse(3.6 * math.cos(ang), 8.8 + 3.6 * math.sin(ang), 1.9, 0.95, ang)
    for u0 in (-P / 2, P / 2):
        cv.disc(u0, 7.6, 0.95)
        cv.disc(u0, 13.2, 0.95)
    for s in (-1, 1):
        cv.ellipse(s * P / 4, 16.6, 1.6, 0.9, math.radians(90 - 45 * s))
    for u0 in (-P / 2, 0, P / 2):
        cv.disc(u0, 21.0, 0.95)


def welt_motifs(cv, P):
    """The stocking welt's solid lace motifs for one repeat (d down from the scalloped top). [mine]"""
    cv.flower(0, 11.0, 4.2, rot=math.pi / 2)            # d runs down the leg: +b is down
    for s in (-1, 1):
        cv.leaf(s * 1.6, 16.0, math.radians(90 - 40 * s), 6.5, 2.8)
    for u0 in (-P / 2, P / 2):
        cv.flower(u0, 33.0, 3.5, rot=-math.pi / 2)
        for s in (-1, 1):
            cv.leaf(u0 + s * 1.2, 28.5, math.radians(-90 + 40 * s), 5.5, 2.4)


def hex_holes(s, d, pitch, r, ray=None, along=None, across=None):
    """Signed distance (mm) to the nearest hole of a hexagonal net. With ray (n, 2: unit direction in s, d) each
    hole is stretched `along` times along the ray and `across` times across it (per point; distances in the
    hole's own scaled frame, so near the edge they are mm only roughly)."""
    row_h = pitch * math.sqrt(3) / 2
    j0 = np.floor(d / row_h)
    best = np.full(len(s), 1e3, np.float32)
    rows = (j0, j0 + 1) if ray is None else (j0 - 1, j0, j0 + 1, j0 + 2)
    for j in rows:
        off = np.where(np.mod(j, 2) == 1, pitch / 2, 0.0)
        i0 = np.round((s - off) / pitch)
        for di in ((0,) if ray is None else (-1, 0, 1)):
            ds, dd = s - ((i0 + di) * pitch + off), d - j * row_h
            if ray is None:
                dist = np.hypot(ds, dd)
            else:
                a = ds * ray[:, 0] + dd * ray[:, 1]
                c = -ds * ray[:, 1] + dd * ray[:, 0]
                dist = np.hypot(a / along, c / across)
            best = np.minimum(best, dist)
    return best - r


# ----------------------------------------------------------------------------------------------- folds

def fold_curves(obj, cfg, field):
    """foldlib curves on the piece's left half (its cfg regions), stopping half a spacing from the free edges,
    mirrored to the right half."""
    from collections import defaultdict
    from mathutils.bvhtree import BVHTree
    from mathutils.kdtree import KDTree
    me = obj.data
    W = obj.matrix_world
    V = [W @ v.co for v in me.vertices]
    reg = np.zeros(len(me.polygons), np.int32)
    me.attributes["DOR_Region"].data.foreach_get("value", reg)
    keep = [f for f in me.polygons if reg[f.index] in cfg["regions"] and (W @ f.center).x > 0]
    bvh = BVHTree.FromPolygons(V, [tuple(f.vertices) for f in keep], all_triangles=False)
    uses = defaultdict(int)
    for f in keep:
        for e in f.edge_keys:
            uses[e] += 1
    edge_pts = []
    for (a, b), k in uses.items():
        pa, pb = V[a], V[b]
        if k != 1 or (abs(pa.x) < 1e-5 and abs(pb.x) < 1e-5):      # the mirror line is not an edge
            continue
        n = max(1, int((pb - pa).length / 0.001))
        edge_pts += [pa.lerp(pb, i / n) for i in range(n + 1)]
    ekd = KDTree(max(1, len(edge_pts)))
    for i, q in enumerate(edge_pts):
        ekd.insert(q, i)
    ekd.balance()
    sp = cfg["spacing"] / 1000
    edge = cfg.get("edge", 0.5 * cfg["spacing"]) / 1000
    allowed = (lambda q: q.x >= 0 and ekd.find(q)[2] >= edge) if edge_pts else (lambda q: q.x >= 0)
    seeds = [V[i] for i in sorted({i for f in keep for i in f.vertices})]
    curves = fl.trace(bvh, lambda q, n: field.sample(q, n, side=1), seeds, sp, cfg["seed"], cfg["stop"],
                      allowed=allowed)
    return curves + fl.mirror_curves(curves)


def curve_samples(curves, step=0.00025, taper=0.3):
    """Dense samples along fold curves: position, arc length (m), tangent, compression, end taper, curve."""
    P, S, T, Cm, Tp, K = [], [], [], [], [], []
    for k, curve in enumerate(curves):
        pts = np.array([tuple(q) for q, _ in curve], np.float64)
        cs = np.array([c for _, c in curve], np.float64)
        seg = np.diff(pts, axis=0)
        ln = np.linalg.norm(seg, axis=1)
        cum = np.concatenate([[0], np.cumsum(ln)])
        n = max(2, int(cum[-1] / step) + 1)
        s = np.linspace(0, cum[-1], n)
        i = np.clip(np.searchsorted(cum, s, side="right") - 1, 0, len(seg) - 1)
        t = (s - cum[i]) / np.maximum(ln[i], 1e-12)
        P.append(pts[i] + seg[i] * t[:, None])
        S.append(s)
        T.append(seg[i] / np.maximum(ln[i], 1e-12)[:, None])
        Cm.append(cs[i] + (cs[i + 1] - cs[i]) * t)
        e = np.clip(np.minimum(s, cum[-1] - s) / (taper * max(cum[-1], 1e-9)), 0, 1)
        Tp.append(e * e * (3 - 2 * e))
        K.append(np.full(n, k))
    return [np.concatenate(x) for x in (P, S, T, Cm, Tp, K)]


def pair_fields(SP, SK, SC, ST, Q, kA, reach, twin, sigma=0.010, step=8, chunk=40000):
    """For soft folds, per point Q (m) with nearest curve kA: that curve's compression and end taper averaged
    along it (Gaussian, sigma m, round the nearest point), and the distance (m) to the nearest other curve (not
    kA, nor its mirror twin[kA], which continues the same fold across the centre seam); inf where none lies
    within `reach` m. Taken at the nearest point alone, compression and taper jump where that point jumps along
    a bent curve (its inside), and the fold's depth steps there. Brute force on every `step`th sample (2 mm at
    0.25 mm steps), each curve against the points in its bounding box grown by reach."""
    n = len(Q)
    cA, tA = np.zeros(n, np.float32), np.zeros(n, np.float32)
    d2 = np.full(n, np.inf)
    Q = Q.astype(np.float32)
    for kc in np.unique(SK):
        m = np.flatnonzero(SK == kc)
        m = np.concatenate([m[::step], m[-1:]])
        cp = SP[m].astype(np.float32)
        cv, tv = SC[m].astype(np.float32), ST[m].astype(np.float32)
        lo, hi = cp.min(0) - reach, cp.max(0) + reach
        ii = np.flatnonzero(np.all((Q >= lo) & (Q <= hi), axis=1) & ((kA == kc) | (twin[kA] != kc)))
        for a in range(0, len(ii), chunk):
            b = ii[a:a + chunk]
            dd = ((Q[b, None, :] - cp[None]) ** 2).sum(2)
            dmin = dd.min(1)
            own = kA[b] == kc
            if own.any():
                w = np.exp(-(dd[own] - dmin[own, None]) / (2 * sigma * sigma))
                ws = w.sum(1)
                cA[b[own]], tA[b[own]] = (w * cv).sum(1) / ws, (w * tv).sum(1) / ws
            d2[b[~own]] = np.minimum(d2[b[~own]], np.sqrt(dmin[~own]))
    return cA, tA, d2


def bake_folds(d):
    """Per fold piece: the texels near its fold curves, with distance (mm) and arc length (mm) to the nearest
    curve point, that point's compression and end taper, and its curve. Cached in folds.npz."""
    t0 = time.time()
    body, rig = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"], bpy.data.objects["Armature"]
    field = fl.body_field(body, rig)
    log(f"fold field {time.time() - t0:.0f} s")
    P, piece, region = d["P"].astype(np.float64), d["piece"], d["region"]
    arrays, meta = {}, {"config": {}, "curves": {}}
    for name, cfg in TEX_FOLDS.items():
        k = name[4:]
        curves = fold_curves(bpy.data.objects[name], cfg, field)
        meta["config"][k] = {key: cfg.get(key) for key in FOLD_TRACE_KEYS}
        meta["curves"][k] = [round(sum((b[0] - a[0]).length for a, b in zip(c, c[1:])) * 1000) for c in curves]
        sel = np.flatnonzero((piece == PI[name]) & np.isin(region, cfg["regions"]))
        if curves:
            SP, SS, ST, SC, STp, SK = curve_samples(curves, taper=cfg.get("taper", 0.3))
            cell = 2 * cfg["spacing"] / 1000                     # texels within a cell of a curve point
            near = set()
            for key in map(tuple, np.unique(np.floor(SP / cell).astype(np.int64), axis=0).tolist()):
                near.update((key[0] + a, key[1] + b, key[2] + c) for a in (-1, 0, 1) for b in (-1, 0, 1)
                            for c in (-1, 0, 1))
            tk = np.floor(P[sel] / cell).astype(np.int64)
            hit = np.array([tuple(q) in near for q in tk.tolist()], bool)
            sel = sel[hit]
            dist, s, j = tl.kd_query((SP, SS, ST, np.arange(len(SP)), SK), P[sel])
            j = j.astype(np.int64)
        else:
            sel = sel[:0]
            dist = s = np.zeros(0)
            j = np.zeros(0, np.int64)
            SC = STp = SK = np.zeros(0)
        arrays[f"fold_{k}_i"] = sel.astype(np.int32)
        arrays[f"fold_{k}_d"] = (dist * 1000).astype(np.float32)
        arrays[f"fold_{k}_s"] = (s * 1000).astype(np.float32)
        arrays[f"fold_{k}_c"] = SC[j].astype(np.float32)
        arrays[f"fold_{k}_t"] = STp[j].astype(np.float32)
        arrays[f"fold_{k}_k"] = SK[j].astype(np.int16)
        n_c = len(curves)                                                # the valleys need the other curve
        twin = np.array([(c_ + n_c // 2) % n_c for c_ in range(n_c)], np.int64)       # curves + mirror_curves
        if curves:
            cA, tA, d2 = pair_fields(SP, SK, SC, STp, P[sel], SK[j], 2 * cfg["spacing"] / 1000, twin)
        else:
            cA = tA = d2 = np.zeros(0)
        arrays[f"fold_{k}_c"], arrays[f"fold_{k}_t"] = cA.astype(np.float32), tA.astype(np.float32)
        arrays[f"fold_{k}_d2"] = np.minimum(d2 * 1000, 1e6).astype(np.float32)
        log(f"folds {k}: {len(curves)} curves, {sum(meta['curves'][k])} mm, {len(sel)} texels near, "
            f"{time.time() - t0:.0f} s")
    np.savez(CACHE / "folds.npz", fold_meta=json.dumps(meta), **arrays)
    log(f"cached {CACHE / 'folds.npz'}")


def load_folds(d):
    """The cached fold texels, traced again when the bake is newer, the trace settings changed or --refold."""
    cache = CACHE / "folds.npz"
    want = {name[4:]: {key: cfg.get(key) for key in FOLD_TRACE_KEYS} for name, cfg in TEX_FOLDS.items()}
    fresh = cache.is_file() and cache.stat().st_mtime >= (CACHE / "bake.npz").stat().st_mtime
    if fresh:
        z = np.load(cache)
        fresh = json.loads(str(z["fold_meta"]))["config"] == want
    if "refold" in OPTS or not fresh:
        bake_folds(d)
    z = np.load(cache)
    return {k: z[k] for k in z.files}


# --------------------------------------------------------------------------------------------- compose

# Default look, sRGB, per dye channel: the turnaround's palette swatches (cream, denim blue, brown, silver)
# and the thigh ribbon's blue from the turnaround's craft tile (review: scratchpad sample_palette.py,
# sample_blues.py, 2026-11-18). The embroidery shares Accent_Color with the ribbons and is darker by tone:
# EMBROIDERY_TONE x the ribbon's dye gives about (0.25, 0.33, 0.41) sRGB, the images' embroidery blue.
# Leather_Primary (the belt) matches the boots (tools/texture_dorothy_boots.py TARGET): the turnaround's boot
# brown. The turnaround's belt measures about the same, (0.28, 0.20, 0.18) over its 8 views. Up to 1.0.0.14
# it was the palette's mid-brown swatch (0.463, 0.306, 0.239), about 1.5x brighter than the boots.
TARGET = {"Cloth_Primary": (0.275, 0.408, 0.576), "Cloth_Secondary": (0.906, 0.871, 0.835),
          "Leather_Primary": (0.27, 0.165, 0.13), "Metal_Primary": (0.712, 0.702, 0.712),
          "Accent_Color": (0.431, 0.565, 0.678)}
EMBROIDERY_TARGET = (0.247, 0.318, 0.431)
RIBBON_TONE, EMBROIDERY_TONE = 0.86, 0.52
WHITE_TONE = 0.975
# Mean surface tilt of each scanned relief in the NM, degrees [mine]; leather_red_03 measures 2.1, and the
# boots wear 3.0 at twice this density.
TILT = dict(denim=3.5, satin=1.0, ribbon=0.6, knit=2.0, leather=3.0)
DENIM_MM, SATIN_MM, JERSEY_MM, GRAIN_MM = 272.9, 263.2, 263.6, 300.0      # tile widths (cc0-materials.md)
# v5 worn denim (2026-11-20). The user wanted the shorts and vest to look like the worn jean shorts in Ayuro's
# Sugewa mod (AYU_BDO_Sugewa; extract and measurements in reference/game/mods/, git-ignored; the study is in
# docs/third-party-mod-study.md, "Worn denim"). Measured, not copied (its art is ported from another game). At
# nearly our density (4818 texels/m on its colour map, ours 4544) its colour map is bright and quiet: luminance
# spread relative to the mean (robust) 2.0 % finer than 0.5 mm, 0.8 % at 0.5-2.5 mm, 1.1 % at 2.5-12 mm, 1.2 % at
# 12-50 mm; ours at 1.0.0.13 had 1.6-3.0 % and 2.1-3.2 % in the first two (the grain that read as felt). Its
# character is in the construction: heavy pale topstitching (often double), raised welts beside the seams,
# panels that puff between them, roped hems, pale worn edges, and a NM with about three times our tilt (17.4 deg
# mean; ours 5.9 shorts, 5.1 vest). So: slub, twill, mottle and wash are tone per sd of the source (the grain cut
# to near Sugewa's); fade the thigh and seat lightening; thread (mm) pitch, width, the second row's gauge,
# height and tone; seam: the groove on the line (depth, width, tone) and the welt over the allowances (height,
# centre, width, tone), faded over `zone` mm where the nearest line changes kind; cushion: the cloth sinks
# `height` mm toward each seam over `reach` mm (smoothed `sigma` mm), darker by `tone`; roping: ridges every
# `pitch` mm slanted `angle` deg across the hem band, gone between `reach` mm, `height` mm peak to peak, phase
# wobble `jitter` turns, lighter by `tone` on top; edge: worn edges lighter by `tone`, patchy over `patch` mm.
# wear scales how worn it looks: the wash, the thigh and seat fade, the welts', roping's and edges' lightening
# (--wear=<x> overrides it for a preview). The user chose 1.8 over 1.0 from the preview (2026-11-20, review/
# denim-worn-stage6-compare.png). [targets from Sugewa as above; every value mine]
DENIM = dict(slub=0.015, twill=0.02, mottle=0.010, wash=0.03, fade=0.06, wear=1.8,
             thread=dict(pitch=4.0, width=1.2, gauge=3.6, height=0.22, tone=0.15),
             seam=dict(groove_d=0.35, groove_w=0.6, groove_tone=0.08, welt_h=0.45, welt_at=3.5, welt_w=2.2,
                       welt_tone=0.07, zone=3.0),
             cushion=dict(height=0.7, reach=14.0, sigma=4.0, tone=0.04),
             roping=dict(pitch=7.0, angle=35.0, height=0.3, reach=(4.5, 7.0), jitter=0.15, tone=0.07),
             edge=dict(tone=0.16, patch=8.0, patchy=0.5))
# Roughness (stage-1 plan §4.1). Leather is the belt, satin 0.60 as the boots (2026-11-20; it was 0.33,
# which the user found too shiny on the boots); its burnished chamfers are 0.05 lower.
ROUGH = dict(knit=0.62, ribbon=0.40, elastic=0.60, denim=0.85, lace=0.75, satin=0.38, embroidery=0.55,
             leather=0.60, silver=0.32)
if "leather-srgb" in OPTS:
    TARGET["Leather_Primary"] = tuple(float(c) for c in OPTS["leather-srgb"].split(","))
ROUGH["leather"] = float(OPTS.get("leather-rough", ROUGH["leather"]))
OUT = Path(OPTS["out"]).resolve() if "out" in OPTS else None


def compose(d, meta):
    t0 = time.time()
    rep = {}
    F = Fields(d, meta)
    idx = d["idx"].astype(np.int64)
    n = len(idx)
    row, col = idx // SIZE, idx % SIZE
    P = d["P"].astype(np.float64)
    Pm = (P * 1000).astype(np.float32)
    Nn = d["N"].astype(np.float32)
    piece, group, region = d["piece"], d["group"], d["region"]
    uvrep = json.loads((PROJECT / "review/uv-report.json").read_text(encoding="utf-8"))["groups"]
    tpmm = np.array([uvrep[g]["texels_per_m"] / 1000 for g in GROUPS], np.float32)[group]
    umm, vmm = col / tpmm, row / tpmm
    ao = tl.sample_ao(d["ao_img"].astype(np.float32), idx, SIZE)

    H = np.zeros(n, np.float32)                 # height, mm
    tone = np.full(n, WHITE_TONE, np.float32)   # base colour, sRGB grey
    rough = np.full(n, 0.6, np.float32)
    metal = np.zeros(n, np.float32)
    alpha = np.ones(n, np.float32)
    dye = np.full(n, "Cloth_Secondary", object)
    emb = np.zeros(n, bool)                     # embroidery texels (left out of the Accent solve)
    thread = np.zeros(n, np.float32)
    hole = np.zeros(n, np.float32)
    denim = np.zeros(n, bool)                   # denim texels: heavier topstitching (DENIM)

    def on(name, *regions):
        m = piece == PI[name]
        return np.flatnonzero(m & np.isin(region, regions)) if regions else np.flatnonzero(m)

    def src(path, blur, lum=False):
        img = tl.load_png(path)
        a = img[..., :3].mean(axis=2) if lum else img[..., 0]
        a = tl.box_blur(a - a.mean(), blur)
        return (a / max(float(a.std()), 1e-6)).astype(np.float32)

    def at(img, tile_mm, sel):
        k = img.shape[1] / tile_mm
        return tl.bilinear(img, umm[sel] * k, vmm[sel] * k).astype(np.float32)

    def rows(sel, dd, ss, offsets, pitch=3.0, width=0.6):
        for off in offsets:
            t_, h_ = tl.stitch(dd, ss, off, pitch, width)
            thread[sel] = np.maximum(thread[sel], t_)
            hole[sel] = np.maximum(hole[sel], h_)

    def labels(name, c):
        tab = F.chains(name)
        return np.array([t["label"] if isinstance(t["label"], int) else -1 for t in tab])[c]

    def chain_len(name, c):
        return np.array([t["length_mm"] for t in F.chains(name)], np.float32)[c]

    def pitch_for(name, c, p):
        """A repeat that fits each closed chain a whole number of times (open chains keep p)."""
        tab = F.chains(name)
        fit = np.array([t["length_mm"] / max(1, round(t["length_mm"] / p)) if t["closed"] else p for t in tab],
                       np.float32)
        return fit[c], {i: round(float(f), 3) for i, f in enumerate(fit)}

    # ================================================================= denim: shorts, belt loops, vest
    # v5 worn denim (2026-11-20, DENIM): a quiet cloth; heavy pale topstitching, welts over the seam allowances,
    # panels that puff between the seams, roped hems and patchy worn edges carry the look.
    dn, th, sm, ew = DENIM, DENIM["thread"], DENIM["seam"], DENIM["edge"]
    wear = float(OPTS.get("wear", dn["wear"]))
    dh = src(CC0 / "polyhaven_denim_fabric_04/denim_fabric_04_disp_2k.png", 1)
    dc = src(CC0 / "polyhaven_denim_fabric_04/denim_fabric_04_diff_2k.jpg", 1, lum=True)
    dr = src(CC0 / "polyhaven_denim_fabric_04/denim_fabric_04_rough_2k.jpg", 1)
    amp = tl.tile_slope_amplitude(dh, DENIM_MM, TILT["denim"])
    D = np.concatenate([on("DOR_Shorts"), on("DOR_BeltLoops"), on("DOR_Vest")])
    denim[D] = True
    back = np.where(piece[D] == PI["DOR_Shorts"], np.isin(region[D], [4, 5]),       # facings: the paler back
                    (piece[D] == PI["DOR_Vest"]) & (region[D] == 5))               # of the twill
    tw = at(dh, DENIM_MM, D)
    H[D] = amp * tw * np.where(back, 0.5, 1.0)
    slub = at(dc, DENIM_MM, D)
    tone[D] = np.where(back, 0.88 + 0.015 * slub, 0.74 + dn["slub"] * slub + dn["twill"] * tw)
    tone[D] *= 1 + wear * dn["wash"] * tl.fbm(Pm[D], 60.0, 2, 101) + dn["mottle"] * tl.fbm(Pm[D], 12.0, 2, 102)
    rough[D] = ROUGH["denim"] + 0.03 * np.clip(at(dr, DENIM_MM, D), -2, 2)
    dye[D] = "Cloth_Primary"
    del dh, dc, dr
    rep["denim"] = dict(amplitude_mm_per_sd=round(amp, 4), texels=len(D), wear=wear)
    # fading where denim wears: the front thighs and the seat [mine]
    S = on("DOR_Shorts", 2, 3)
    z = Pm[S, 2]
    tone[S] += wear * dn["fade"] * tl.smoothstep(0.25, 0.75, np.abs(Nn[S, 1])) * tl.smoothstep(935, 965, z) \
        * tl.smoothstep(1110, 1040, z) * (0.6 + 0.4 * tl.fbm(Pm[S], 25.0, 2, 103))

    def drows(sel_, dd_, ss_, offsets):
        """Denim topstitching: thicker thread at a longer stitch."""
        rows(sel_, dd_, ss_, offsets, th["pitch"], th["width"])

    def worn(sel_, w_):
        """A pale worn edge, patchy along its length."""
        tone[sel_] += wear * ew["tone"] * w_ * (1 - ew["patchy"] * (0.5 + 0.5 * tl.fbm(Pm[sel_], ew["patch"], 2, 105)))

    def seam(dd_):
        """The groove on a seam line and the welt over the allowances beside it (0..1 each)."""
        return np.exp(-(dd_ / sm["groove_w"]) ** 2), np.exp(-((dd_ - sm["welt_at"]) / sm["welt_w"]) ** 2)

    def zones(sel_, member):
        """Where the nearest line is a seam (member) or not, each 1 well inside its own texels and 0 where the
        nearest line changes kind: what is drawn from either line's distance fades out there instead of stepping."""
        f = tl.smooth3d(Pm[sel_], member.astype(np.float32), cell=sm["zone"] / 2, sigma=sm["zone"])
        return np.clip(2 * f - 1, 0, 1).astype(np.float32), np.clip(1 - 2 * f, 0, 1).astype(np.float32)

    def cushion(sel_, dd_, sink):
        """Panels puff between the seams: the cloth sinks toward each seam line (sink) over `reach` mm."""
        cu = dn["cushion"]
        c = np.where(sink, tl.smoothstep(0.0, cu["reach"], dd_), 1.0).astype(np.float32)
        c = tl.smooth3d(Pm[sel_], c, cell=cu["sigma"] / 2, sigma=cu["sigma"])
        H[sel_] += cu["height"] * (c - 1)
        tone[sel_] -= cu["tone"] * (1 - c)
        return c

    def roping(sel_, dd_, ss_, cc_, name_, k_, w_, scale=1.0):
        """Roped hem: ridges slanting across the band beside a folded edge, lighter on top (k_: the texels)."""
        rp = dn["roping"]
        pitch, _ = pitch_for(name_, cc_[k_], rp["pitch"])
        ph = (ss_[k_] + dd_[k_] * math.tan(math.radians(rp["angle"]))) / pitch \
            + rp["jitter"] * tl.fbm(Pm[sel_[k_]], 20.0, 2, 106)
        ridge = np.cos(2 * np.pi * ph) * (1 - tl.smoothstep(*rp["reach"], dd_[k_])) * w_ * scale
        H[sel_[k_]] += 0.5 * rp["height"] * ridge
        tone[sel_[k_]] += wear * rp["tone"] * ridge

    # shorts: waistband seam, waist fold, hem fold, centre back and crotch, side seam and inseam
    sel, dd, ss, cc = F.get("shorts")
    lab = labels("shorts", cc)
    ln = chain_len("shorts", cc)
    reg = region[sel]
    seams = np.isin(lab, [12, 90, 91])
    zone, other = zones(sel, seams)
    g_, w_ = seam(dd)
    groove = np.where(seams, g_ * zone, 0).astype(np.float32)
    welt = np.where(seams & np.isin(reg, [1, 2, 3]), w_ * zone, 0).astype(np.float32)
    k = np.flatnonzero((lab == 12) & (reg == 1))
    drows(sel[k], dd[k], ss[k], (1.8, 1.8 + th["gauge"]))
    k = np.flatnonzero((lab == 14) & (reg == 1))
    drows(sel[k], dd[k], ss[k], (1.8, 1.8 + th["gauge"]))
    worn(sel[k], 1 - tl.smoothstep(0.0, 1.6, dd[k]))
    roping(sel, dd, ss, cc, "shorts", k, other[k], scale=0.5)
    k = np.flatnonzero((lab == 35) & (reg == 3))
    drows(sel[k], dd[k], ss[k], (5.0,))
    worn(sel[k], 1 - tl.smoothstep(0.0, 1.8, dd[k]))
    roping(sel, dd, ss, cc, "shorts", k, other[k])
    k = np.flatnonzero((lab == 90) & (Pm[sel, 1] < 40) & np.isin(reg, [1, 2, 3]))   # back and crotch; the front is under the placket
    drows(sel[k], dd[k], ss[k], (3.2,))
    k = np.flatnonzero((lab == 91) & (ln < 100) & np.isin(reg, [2, 3]))              # the short inseam is felled
    drows(sel[k], dd[k], ss[k], (3.2,))
    H[sel] += sm["welt_h"] * welt - sm["groove_d"] * groove
    tone[sel] += wear * sm["welt_tone"] * welt - sm["groove_tone"] * groove
    c = cushion(sel, dd, seams)
    rep["denim"]["shorts_cushion_p5"] = round(float(np.percentile(c, 5)), 3)
    sel, dd, ss, cc = F.get("placket")
    drows(sel, dd, ss, (2.2, 2.2 + th["gauge"]))
    worn(sel, 1 - tl.smoothstep(0.0, 1.2, dd))
    H[sel] -= 0.10 * (1 - tl.smoothstep(0.0, 0.8, dd))
    rep["shorts_lines"] = meta["lines"]["DOR_Shorts"]

    # belt loops: a row down each edge
    sel, dd, ss, cc = F.get("loop_edge")
    rows(sel, dd, ss, (1.3,), pitch=3.2, width=0.8)
    worn(sel, 1 - tl.smoothstep(0.0, 0.9, dd))

    # vest: double rows beside the bound edges, single rows beside the seams; every line a seam with a welt on
    # the panels (so no kind changes between them); the binding's bead stays up and wears pale; the tab
    sel, dd, ss, cc = F.get("vest")
    lab = labels("vest", cc)
    reg = region[sel]
    panel = np.isin(reg, [1, 2, 3])
    g_, w_ = seam(dd)
    groove = g_.astype(np.float32)
    welt = np.where(panel, w_, 0).astype(np.float32)
    bind = np.isin(lab, [14, 24, 34])
    k = np.flatnonzero(bind & panel)
    drows(sel[k], dd[k], ss[k], (1.6, 1.6 + th["gauge"]))
    k = np.flatnonzero(bind & (reg == 4))                      # the rolled edge itself wears pale
    worn(sel[k], np.full(len(k), 0.8, np.float32))
    k = np.flatnonzero((lab == 13) & np.isin(reg, [1, 3]))
    drows(sel[k], dd[k], ss[k], (1.6,))
    k = np.flatnonzero((lab == 12) & (reg == 1))               # allowances pressed to the back
    drows(sel[k], dd[k], ss[k], (3.0,))
    k = np.flatnonzero(lab == 90)
    drows(sel[k], dd[k], ss[k], (3.2,))
    H[sel] += sm["welt_h"] * welt - sm["groove_d"] * groove
    tone[sel] += wear * sm["welt_tone"] * welt - sm["groove_tone"] * groove
    cushion(sel, dd, panel)                                    # the bead (region 4) stays up
    B = on("DOR_Vest", 4)
    H[B] += 0.05 * tl.fbm(Pm[B], 2.0, 2, 104)
    sel, dd, ss, cc = F.get("tab")
    drows(sel, dd, ss, (1.8,))
    worn(sel, 1 - tl.smoothstep(0.0, 1.0, dd))
    H[sel] -= 0.08 * (1 - tl.smoothstep(0.0, 0.8, dd))

    # ================================================================= belt: smooth leather, creased edges
    L = on("DOR_Belt")
    grain = src(CC0 / "polyhaven_leather_red_03/leather_red_03_disp_4k.png", 2)
    gamp = tl.tile_slope_amplitude(grain, GRAIN_MM, TILT["leather"])
    gr = at(grain, GRAIN_MM, L)
    del grain
    rsrc = src(CC0 / "polyhaven_leather_red_03/leather_red_03_rough_4k.png", 2)
    rv = at(rsrc, GRAIN_MM, L)
    del rsrc
    H[L] = gamp * gr
    tone[L] = 0.70 + 0.025 * gr
    tone[L] *= 1 + 0.035 * tl.fbm(Pm[L], 20.0, 3, 111)
    rough[L] = ROUGH["leather"] + 0.035 * np.clip(rv, -2, 2)
    sel, dd, ss, cc = F.get("belt_edge")
    nz = np.abs(Nn[sel, 2])
    flat = nz < 0.5
    crease = np.exp(-((dd - 1.6) / 0.3) ** 2) * flat
    H[sel] -= 0.12 * crease
    tone[sel] -= 0.06 * crease
    edge = (nz > 0.35) & (nz < 0.95)                           # the 45 deg chamfers: burnished
    tone[sel[edge]] *= 0.78
    rough[sel[edge]] = ROUGH["leather"] - 0.05
    dye[L] = "Leather_Primary"
    rep["belt"] = dict(grain_amplitude_mm_per_sd=round(gamp, 4), chamfer_texels=int(edge.sum()))

    # ================================================================= metal
    M_ = np.concatenate([on(n_) for n_ in ("DOR_GarterHardware", "DOR_Buckle", "DOR_Buttons", "DOR_Studs")])
    tone[M_] = 0.92 * (1 + 0.04 * tl.fbm(Pm[M_], 1.5, 2, 121))
    rough[M_] = ROUGH["silver"] + 0.05 * tl.fbm(Pm[M_], 0.8, 2, 122) + 0.10 * (1 - ao[M_])
    metal[M_] = 1.0
    H[M_] = 0.008 * tl.fbm(Pm[M_], 0.3, 1, 123)
    dye[M_] = "Metal_Primary"

    # ================================================================= satin: corset, ribbons, bows
    sh = src(CC0 / "polyhaven_crepe_satin/crepe_satin_disp_2k.png", 1)
    sr = src(CC0 / "polyhaven_crepe_satin/crepe_satin_rough_2k.jpg", 1)
    camp = tl.tile_slope_amplitude(sh, SATIN_MM, TILT["satin"])
    ramp = tl.tile_slope_amplitude(sh, SATIN_MM, TILT["ribbon"])
    C = on("DOR_Corset")
    H[C] = camp * at(sh, SATIN_MM, C)
    rough[C] = ROUGH["satin"] + 0.03 * np.clip(at(sr, SATIN_MM, C), -2, 2)
    tone[C] = WHITE_TONE * (1 + 0.012 * tl.fbm(Pm[C], 15.0, 2, 131))
    for name, tone0, chan in (("sbow", RIBBON_TONE, "Accent_Color"), ("vbow", WHITE_TONE, "Cloth_Secondary")):
        sel, dd, ss, cc = F.get(f"{name}_edge")
        H[sel] = ramp * at(sh, SATIN_MM, sel) + 0.012 * tl.fbm(np.stack([dd * 4, cc * 7.0, cc * 3.0], 1), 1.0, 2, 132)
        selv = 1 - tl.smoothstep(0.5, 0.9, dd)                 # the woven selvedge
        H[sel] += 0.05 * selv
        tone[sel] = tone0 * (1 - 0.03 * selv) * (1 + 0.01 * tl.fbm(Pm[sel], 8.0, 2, 133))
        rough[sel] = ROUGH["ribbon"] + 0.02 * np.clip(at(sr, SATIN_MM, sel), -2, 2) + 0.05 * selv
        dye[sel] = chan
    del sh, sr
    rep["satin"] = dict(corset_amplitude=round(camp, 4), ribbon_amplitude=round(ramp, 4))

    # corset construction: seams, boning channels over the side seams and the side-front seam, the busk
    sel, dd, ss, cc = F.get("corset")
    lab = labels("corset", cc)
    reg = region[sel]
    groove = np.zeros(len(sel), np.float32)
    k = np.flatnonzero(np.isin(lab, [12, 13, 14]))
    groove[k] = np.exp(-(dd[k] / 0.45) ** 2)
    k = np.flatnonzero(np.isin(lab, [23, 34]))                  # boning channel centred on the seam
    rows(sel[k], dd[k], ss[k], (3.2,), pitch=2.4, width=0.45)
    H[sel[k]] += 0.22 * (1 - tl.smoothstep(1.4, 3.0, dd[k]))
    groove[k] = np.maximum(groove[k], 0.6 * np.exp(-(dd[k] / 0.4) ** 2))
    k = np.flatnonzero(lab == 25)                               # busk edges, stitched both sides
    rows(sel[k], dd[k], ss[k], (2.2,), pitch=2.4, width=0.45)
    groove[k] = np.exp(-(dd[k] / 0.45) ** 2)
    k = np.flatnonzero(np.isin(lab, [16, 26, 36, 46, 56]))      # stitched in the ditch beside the piping
    groove[k] = np.exp(-(dd[k] / 0.55) ** 2)
    k = np.flatnonzero((lab == 90) & (reg == 5))                # the split busk's centre
    groove[k] = np.maximum(groove[k], np.exp(-(dd[k] / 0.3) ** 2))
    H[sel] -= 0.18 * groove
    tone[sel] -= 0.05 * groove
    # more channels round the side and back, every 38 mm of arc from the side seam [mine]
    S4 = on("DOR_Corset", 4)
    z4 = Pm[S4, 2]
    ring = Pm[C]
    zb = np.round(ring[:, 2] / 5).astype(int)
    yc = {b_: 0.5 * (ring[zb == b_, 1].max() + ring[zb == b_, 1].min()) for b_ in np.unique(zb)}
    keys = np.array(sorted(yc))
    yc4 = np.interp(z4 / 5, keys, [yc[k_] for k_ in keys])
    r4 = np.hypot(Pm[S4, 0], Pm[S4, 1] - yc4)
    arc = np.arctan2(Pm[S4, 0], Pm[S4, 1] - yc4) * r4          # mm round from the centre front
    side = (labels("corset", cc) == 34) & (dd < 1.0)
    s34 = sel[side]
    a34 = float(np.median(np.arctan2(Pm[s34, 0], Pm[s34, 1] - np.interp(Pm[s34, 2] / 5, keys, [yc[k_] for k_ in keys]))
                          * np.hypot(Pm[s34, 0], Pm[s34, 1] - np.interp(Pm[s34, 2] / 5, keys, [yc[k_] for k_ in keys]))))
    rel = arc - a34
    phase = np.mod(rel, 38.0)
    dch = np.minimum(phase, 38.0 - phase)
    ok = rel > 19
    rows(S4[ok], dch[ok], z4[ok], (3.2,), pitch=2.4, width=0.45)
    H[S4[ok]] += 0.20 * (1 - tl.smoothstep(1.4, 3.0, dch[ok]))
    rep["corset"] = dict(side_seam_arc_mm=round(a34, 1), channel_pitch_mm=38.0)
    # piping and cords: smooth satin; facings: the matt back
    for r_, t_, ro in ((6, 0.965, 0.34), (8, 0.955, 0.36), (7, 0.90, 0.60)):
        k = on("DOR_Corset", r_)
        tone[k] = t_ * (1 + 0.01 * tl.fbm(Pm[k], 6.0, 2, 134))
        rough[k] = ro

    # embroidery (my own motif in the reference's layout): a vine up each side of the busk with a branch
    # along the hem, and a spray across each cup under the neckline. Charts are mm along and away from
    # the busk edge and the neckline; the right half mirrors the left.
    def oriented(name, sel_, ss_, cc_, axis, sign):
        """Arc length running from the chain end with the lower |coordinate| (axis 0: x, 2: z)."""
        tab = F.chains(name)
        flip = np.array([abs(t["start_mm"][axis]) * sign > abs(t["end_mm"][axis]) * sign for t in tab])[cc_]
        return np.where(flip, chain_len(name, cc_) - ss_, ss_)

    sel, dd, ss, cc = F.get("busk_edge")
    up = oriented("busk_edge", sel, ss, cc, 2, 1)
    vine = Canvas(up, dd)
    V0, VA, VP, VPH = 6.8, 2.4, 30.0, 0.4                          # the vine's stem: b = V0 + VA sin(...)

    def vb(a_):
        return V0 + VA * math.sin(2 * math.pi * a_ / VP + VPH)
    vine.curve(wave(4, 121, V0, VA, VP, VPH), 1.3)
    for i, a_ in enumerate(np.arange(9, 118, 13.0)):
        if i % 2 == 0:
            vine.leaf(a_, vb(a_), math.radians(40), 9.5, 4.4)
        else:
            vine.leaf(a_, vb(a_), math.radians(-30), 6.0, 3.0)
    for a_ in (22.0, 48.0, 74.0, 100.0):
        vine.curve([(a_, vb(a_)), (a_ + 2.5, vb(a_) + 4.5)], 0.9)
        vine.flower(a_ + 3.5, vb(a_) + 9.0, 5.6, rot=math.radians(18 + a_))
    vine.flower(117.0, 7.2, 4.4, rot=math.radians(-10))
    hem = bezier((10, 6.5), (14, 16), (20, 26), (31, 36))           # the branch along the hem
    vine.curve(hem, 1.2)
    vine.flower(34.0, 39.5, 6.2, rot=math.radians(5))
    vine.leaf(15.0, 15.0, math.radians(100), 9.0, 4.2)
    vine.leaf(21.5, 27.0, math.radians(-15), 8.5, 3.8)
    vine.leaf(27.0, 32.0, math.radians(120), 7.5, 3.4)
    vine.leaf(31.0, 36.0, math.radians(-40), 6.5, 3.0)
    mid = bezier((60, 7.5), (64, 15), (67, 23), (72, 31))            # a shorter branch at mid-height
    vine.curve(mid, 1.1)
    vine.flower(74.5, 34.0, 4.6, rot=math.radians(30))
    vine.leaf(63.5, 15.5, math.radians(-25), 8.0, 3.6)
    vine.leaf(66.5, 23.0, math.radians(110), 7.5, 3.4)
    for a_, b_ in ((40, 19), (45, 14), (88, 20), (93, 25), (58, 26), (26, 19), (110, 18), (82, 30)):
        vine.disc(a_, b_, 0.95, kind=4)
    sel_n, dn, sn, cn = F.get("neckline")
    along = oriented("neckline", sel_n, sn, cn, 0, 1)
    cup = Canvas(along, dn)
    C0, CA, CP, CPH = 11.5, 2.6, 34.0, 1.0

    def cb(a_):
        return C0 + CA * math.sin(2 * math.pi * a_ / CP + CPH)
    cup.curve(wave(6, 100, C0, CA, CP, CPH), 1.2)
    for a_, R_, rot_ in ((21, 5.8, 10), (48, 7.0, -8), (75, 5.6, 20), (98, 4.6, 40)):
        cup.flower(a_, cb(a_) + 1.0, R_, rot=math.radians(rot_))
    for a_, ang, L_, W_ in ((10, -60, 8.5, 3.8), (31, 70, 9.0, 4.0), (35, -65, 8.0, 3.6), (60, 65, 9.0, 4.0),
                            (63, -70, 8.0, 3.6), (86, 60, 8.0, 3.6), (89, -55, 7.0, 3.2)):
        cup.leaf(a_, cb(a_), math.radians(ang), L_, W_)
    sprig = bezier((48, cb(48) + 7.0), (50, 20), (53, 27), (57, 34))  # a sprig down from the middle flower
    cup.curve(sprig, 1.0)
    cup.leaf(51.0, 22.0, math.radians(20), 7.5, 3.4)
    cup.leaf(53.5, 28.0, math.radians(160), 7.0, 3.2)
    cup.flower(58.0, 36.5, 3.6, rot=math.radians(15))
    for a_, b_ in ((28, 4.5), (41, 25.0), (56, 4.5), (69, 22.0), (92, 18.0), (15, 20.0), (80, 3.5), (64, 32.0)):
        cup.disc(a_, b_, 0.95, kind=4)
    sel_all = np.concatenate([sel, sel_n])
    sd_all = np.concatenate([vine.sd, cup.sd])
    dome_all = np.concatenate([vine.dome, cup.dome])
    kind_all = np.concatenate([vine.kind, cup.kind])
    keep = np.isin(region[sel_all], [1, 2, 3])
    sel_all, sd_all, dome_all, kind_all = sel_all[keep], sd_all[keep], dome_all[keep], kind_all[keep]
    order = np.argsort(sd_all)                                     # where the charts overlap, the deeper wins
    sel_all, sd_all, dome_all, kind_all = sel_all[order], sd_all[order], dome_all[order], kind_all[order]
    first = np.unique(sel_all, return_index=True)[1]
    E, esd, edome, ekind = sel_all[first], sd_all[first], dome_all[first], kind_all[first]
    cover = tl.smoothstep(0.25, -0.25, esd)
    inside = cover > 0.5
    Ei = E[inside]
    e_t = np.where(ekind[inside] == 4, 0.66, EMBROIDERY_TONE)       # knots catch the light: paler
    e_t = e_t * (1 - 0.10 * tl.smoothstep(-0.45, -0.1, esd[inside]))   # a defined outline
    e_t = np.where(ekind[inside] == 5, e_t * 0.85, e_t)              # the split at a leaf's vein
    tone[Ei] = e_t * (1 + 0.03 * tl.fbm(Pm[Ei], 0.6, 2, 135))
    H[Ei] += 0.24 * edome[inside] - np.where(ekind[inside] == 5, 0.06, 0)
    H[E] += 0.03 * cover * (1 - inside)                             # the satin pulled up round the stitches
    rough[Ei] = ROUGH["embroidery"]
    dye[Ei] = "Accent_Color"
    emb[Ei] = True
    rep["embroidery"] = dict(texels=int(len(Ei)), knots=int((ekind[inside] == 4).sum()))

    # ================================================================= lace: leg frill and corset side lace
    lace_rep = {}
    for name, fname in (("DOR_ShortsLace", "frill_edge"), ("DOR_CorsetLace", "clace_edge")):
        sel, dd, ss, cc = F.get(fname)
        Pp, fit = pitch_for(fname, cc, 16.0 if name == "DOR_ShortsLace" else 14.0)
        u = np.mod(ss, Pp) - Pp / 2
        g = scallop(dd, u, Pp, 3.2)
        holes = np.full(len(sel), 1e3, np.float32)
        for p_ in np.unique(Pp):
            k = np.flatnonzero(Pp == p_)
            cv = Canvas(u[k], dd[k])
            eyelet_holes(cv, float(p_))
            holes[k] = cv.sd
        a_ = tl.smoothstep(-0.22, 0.22, g) * tl.smoothstep(-0.22, 0.22, holes)
        alpha[sel] = a_
        band = (1 - tl.smoothstep(1.0, 1.5, g)) * (g > -0.3)            # buttonhole-stitched scallops
        rim = np.exp(-((holes - 0.28) / 0.28) ** 2) * (holes > -0.3)    # satin-stitched eyelet rims
        cord = np.exp(-((dd - 24.5) / 0.45) ** 2)
        purl = 0.5 + 0.5 * np.cos(2 * np.pi * ss / 0.9)
        H[sel] = 0.015 * tl.fbm(Pm[sel], 0.7, 2, 141) + band * (0.16 + 0.03 * purl) + 0.15 * rim + 0.12 * cord
        tone[sel] = WHITE_TONE * (1 + 0.012 * tl.fbm(Pm[sel], 5.0, 2, 142)) + 0.012 * (band + rim)
        rough[sel] = ROUGH["lace"]
        k = on(name, 1)
        tone[k], rough[k] = WHITE_TONE, ROUGH["lace"]
        lace_rep[name] = dict(repeats=fit, cut_percent=round(100 * float((a_ < 0.5).mean()), 1))
    rep["lace"] = lace_rep

    # ================================================================= stockings: lace welt, knit with a net
    sel, dt, st, ct = F.get("welt_top")
    Pp, fit = pitch_for("welt_top", ct, 14.0)
    u = np.mod(st, Pp) - Pp / 2
    g = scallop(dt, u, Pp, 4.5)
    jsel, jd, _, _ = F.get("welt_join")
    jmap = np.full(n, np.nan, np.float32)
    jmap[jsel] = jd
    dj = jmap[sel]
    motif = np.full(len(sel), 1e3, np.float32)
    mdome = np.zeros(len(sel), np.float32)
    eyes = np.full(len(sel), 1e3, np.float32)
    for p_ in np.unique(Pp):
        k = np.flatnonzero(Pp == p_)
        cv = Canvas(u[k], dt[k])
        welt_motifs(cv, float(p_))
        motif[k], mdome[k] = cv.sd, cv.dome
        ev = Canvas(u[k], dt[k])
        for u0, d0, r0 in ((0, 11.0, 0.85), (-p_ / 2, 33.0, 0.8), (p_ / 2, 33.0, 0.8)):
            ev.disc(u0, d0, r0)
        eyes[k] = ev.sd
    gimp = np.abs(dt - (23.0 + 1.6 * np.sin(2 * np.pi * st / Pp))) - 0.5
    solid = np.minimum(motif, gimp)
    # the garter clip's pull: the net's holes stretch along the rays from the clip (PULL strain)
    clip, out, around = clip_frame(Pm, sel)
    v = Pm[sel] - clip
    u_, w_ = v @ around, -v[:, 2]
    rho = np.linalg.norm(v, axis=1)
    th = np.arctan2(u_, w_)
    strain = (PULL["strain"] * (1 - tl.smoothstep(*PULL["strain_reach"], rho))
              * (1 - tl.smoothstep(*PULL["strain_fan"], np.degrees(np.abs(th)))) * (np.abs(v @ out) < 15))
    ray = np.stack([np.sin(th), np.cos(th)], 1)                  # (around, down) ~ (s, d) on the welt
    net = hex_holes(st, dt, Pp / 5, 0.95, ray, 1 + strain, 1 - strain / 2)
    rep_pull_net = dict(clip_mm=[round(float(c), 1) for c in clip], texels=int((strain > 0.05).sum()))
    edge_band = g < 1.4
    foot = dj < 6.0                                               # the welt's solid knitted-in hem, under the ribbon
    net_open = (solid > 0.5) & ~edge_band & ~foot & (g > 2.2)
    holes = np.where(net_open, net, 1e3)
    holes = np.minimum(holes, eyes)
    a_ = tl.smoothstep(-0.22, 0.22, g) * tl.smoothstep(-0.22, 0.22, holes)
    alpha[sel] = a_
    H[sel] = (0.14 * (1 - tl.smoothstep(0.9, 1.4, g)) + 0.11 * mdome + 0.14 * np.exp(-(gimp + 0.5) ** 2 / 0.12)
              + 0.04 * net_open + 0.10 * np.exp(-((eyes - 0.25) / 0.25) ** 2))
    tone[sel] = WHITE_TONE * (1 + 0.01 * tl.fbm(Pm[sel], 4.0, 2, 151)) + 0.01 * (solid < 0)
    rough[sel] = ROUGH["lace"] - 0.05 * (solid < 0)
    rep["welt"] = dict(repeats=fit, cut_percent=round(100 * float((a_ < 0.5).mean()), 1),
                       net_pitch_mm=round(float(np.median(Pp)) / 5, 3), pull_stretch=rep_pull_net)
    # the knit leg: jersey loops, a diamond net in relief whose cells sit a little deeper and darker [mine]
    K = on("DOR_Stockings", 1, 3)
    js = src(CC0 / "polyhaven_cotton_jersey/cotton_jersey_disp_2k.png", 2)
    kamp = tl.tile_slope_amplitude(js, JERSEY_MM, TILT["knit"])
    kn = at(js, JERSEY_MM, K)
    del js
    p1 = (umm[K] * math.cos(math.radians(58)) + vmm[K] * math.sin(math.radians(58))) / 3.0
    p2 = (-umm[K] * math.cos(math.radians(58)) + vmm[K] * math.sin(math.radians(58))) / 3.0
    f1 = np.abs(np.mod(p1 + 0.5, 1.0) - 0.5)                  # cell-widths to the nearest thread line
    f2 = np.abs(np.mod(p2 + 0.5, 1.0) - 0.5)
    line = 1 - tl.smoothstep(0.0, 0.16, np.minimum(f1, f2))
    H[K] = kamp * kn + 0.07 * line - 0.035
    tone[K] = (0.885 + 0.075 * line) * (1 + 0.01 * tl.fbm(Pm[K], 10.0, 2, 152))
    rough[K] = ROUGH["knit"] + 0.04 * (1 - line)
    jsel, jd, js_, _ = F.get("welt_join")
    k = np.flatnonzero(region[jsel] == 1)
    H[jsel[k]] += 0.08 * np.exp(-((jd[k] - 1.5) / 1.0) ** 2)
    rep["knit"] = dict(amplitude=round(kamp, 4), net_pitch_mm=3.0)

    # ================================================================= garters: ribbed elastic
    sel, dd, ss, cc = F.get("garter_edge")
    rib = 0.5 + 0.5 * np.cos(2 * np.pi * dd / 1.1)
    H[sel] = 0.07 * rib * tl.smoothstep(0.3, 0.7, dd)
    tone[sel] = WHITE_TONE * (0.95 + 0.04 * rib)
    rough[sel] = ROUGH["elastic"]

    # ================================================================= folds (v3 2026-11-19; v4 shorts)
    # Ridges on the fold curves, valleys between them. Depth follows the compression at the nearest curve point
    # and tapers at curve ends, varies a little along the fold, and per fold by jitter; wobble (mm) bends each
    # fold's width with low-frequency noise, so neighbours aren't parallel. Every piece takes the two nearest
    # curves (foldlib.fold_heights): valleys midway between them, sunk by the depth smoothed in 3D
    # (texlib.smooth3d, sigma a quarter spacing and at least 3 mm), so nothing steps however close the curves
    # or however different neighbouring folds' depths. "soft" (the v4 shorts) has round valleys; "crease" (the
    # stockings and vest, v3's look) sharp ones. Where no curve follows, the valley fades over half a spacing.
    rep["folds"] = {}
    fold_zone = {}
    meta_f = json.loads(str(d["fold_meta"]))
    for name, cfg in TEX_FOLDS.items():
        k = name[4:]
        sel = d[f"fold_{k}_i"].astype(np.int64)
        dd = d[f"fold_{k}_d"].astype(np.float32)
        n_half = max(1, len(meta_f["curves"][k]) // 2)                # a curve and its mirror share a depth
        jit = np.random.default_rng(171).uniform(*cfg.get("jitter", (1.0, 1.0)), n_half).astype(np.float32)
        along = np.clip(1 + 0.3 * tl.fbm(Pm[sel], 40.0, 2, 161), 0.4, 1.4)
        side = 1.0
        if "back" in cfg:                                              # the back's folds fainter (front y > 0)
            side = cfg["back"] + (1 - cfg["back"]) * tl.smoothstep(*cfg["side_mm"], Pm[sel, 1])

        def depth_at(cc, tt, kk):
            return (cfg["depth"] * tl.smoothstep(cfg["stop"], cfg["full"], cc.astype(np.float32)) * tt * along
                    * side * jit[kk.astype(np.int64) % n_half]).astype(np.float32)
        a = depth_at(d[f"fold_{k}_c"], d[f"fold_{k}_t"], d[f"fold_{k}_k"])
        wob = cfg["wobble"] * tl.fbm(Pm[sel], 30.0, 2, 163) if cfg.get("wobble") else 0.0
        sig = max(cfg["spacing"] / 4, 3.0)                                            # [mine]
        abar = tl.smooth3d(Pm[sel], a, cell=sig / 2, sigma=sig) if len(sel) else a
        h = fl.fold_heights(np.abs(dd + wob), np.abs(d[f"fold_{k}_d2"] + wob), a, abar, cfg["spacing"],
                            cfg["bias"], soft=cfg["profile"] == "soft").astype(np.float32)
        H[sel] += h
        rel = h / cfg["depth"]
        lift, sink = cfg["tone"]
        tone[sel] *= 1 + lift * np.clip(rel, 0, None) / (1 - cfg["bias"]) - sink * np.clip(-rel, 0, None) / cfg["bias"]
        fold_zone[k] = sel[a > 0.5 * cfg["depth"]]
        rep["folds"][k] = dict(curves=len(meta_f["curves"][k]), length_mm=int(sum(meta_f["curves"][k])),
                               texels_near=len(sel), texels_half_depth=len(fold_zone[k]),
                               profile=cfg["profile"],
                               height_mm_p5_p95=[round(float(np.percentile(h, q)), 2) for q in (5, 95)]
                               if len(sel) else None)

    # drape wrinkles over the whole of the shorts (v4, SHORTS_WRINKLES)
    wc = SHORTS_WRINKLES
    ws = on("DOR_Shorts", *wc["share"])
    share = np.zeros(256, np.float32)
    for reg_, f_ in wc["share"].items():
        share[reg_] = f_
    wr = tl.drape_wrinkles(Pm[ws], wc["amp"], wc["along"], wc["across"], wc["warp"], wc["warp_scale"], wc["seed"])
    wr = (wr * share[region[ws]]).astype(np.float32)
    H[ws] += wr
    rel = wr / wc["amp"]
    tone[ws] *= 1 + wc["tone"][0] * np.clip(rel, 0, 1) - wc["tone"][1] * np.clip(-rel, 0, 1)
    rep["wrinkles"] = dict(texels=len(ws), height_mm_p5_p95=[round(float(np.percentile(wr, q)), 2) for q in (5, 95)])

    # drag folds on the front of the shorts (v4, SHORTS_DRAG)
    gc = SHORTS_DRAG
    gs = on("DOR_Shorts", 2, 3)
    gf = tl.smoothstep(*gc["side_mm"], Pm[gs, 1])
    gs, gf = gs[gf > 0], gf[gf > 0]
    gq = Pm[gs].copy()
    gq[:, 0] = np.abs(gq[:, 0])                                          # one fan per leg
    gr = tl.fan_folds(gq, gc["anchor_mm"], gc["axis"], gc["depth"], gc["spacing"], gc["r0"], gc["bend"],
                      gc["length"], gc["start"], gc["warp"], gc["seed"]) * gf
    H[gs] += gr
    rel = gr / (0.5 * gc["depth"])
    tone[gs] *= 1 + gc["tone"][0] * np.clip(rel, 0, 1) - gc["tone"][1] * np.clip(-rel, 0, 1)
    rep["drag"] = dict(texels=len(gs), height_mm_p5_p95=[round(float(np.percentile(gr, q)), 2) for q in (5, 95)])

    # welt pull lines: the clip sits on the welt's highest point (create_dorothy_garters.py welt_lift); around
    # it, u runs around the leg and w down it, and the ridges are the rays of constant angle atan2(u, w). Only the
    # left leg has texels (the right one shares them through its mirrored UVs), so one fan serves both clips.
    rep["welt_pull"] = {}
    for side in (1, -1):
        ws = on("DOR_Stockings", 2)
        ws = ws[np.sign(Pm[ws, 0]) == side]
        if not len(ws):
            continue
        clip, out, around = clip_frame(Pm, ws)
        k = on("DOR_Stockings", 1, 2)
        k = k[np.sign(Pm[k, 0]) == side]
        v = Pm[k] - clip
        k, v = k[np.linalg.norm(v, axis=1) < PULL["reach"][1]], v[np.linalg.norm(v, axis=1) < PULL["reach"][1]]
        u, w = v @ around, -v[:, 2]
        rho = np.hypot(u, w)
        th = np.degrees(np.arctan2(u, w))
        env = (tl.smoothstep(*PULL["start"], rho) * (1 - tl.smoothstep(*PULL["reach"], np.linalg.norm(v, axis=1)))
               * (1 - tl.smoothstep(*PULL["fan"], np.abs(th))) * (w > 0) * (np.abs(v @ out) < 15))
        f = th / PULL["angle"] - np.round(th / PULL["angle"])
        ridge = np.exp(-((np.abs(f) * np.radians(PULL["angle"]) * rho) / PULL["width"]) ** 2)
        amp = PULL["height"] * np.clip(1 + 0.3 * tl.fbm(Pm[k], 6.0, 2, 171), 0.4, 1.4) * env
        H[k] += amp * ridge
        tone[k] *= 1 - PULL["tone"] * env * ridge
        rep["welt_pull"]["L" if side > 0 else "R"] = dict(clip_mm=[round(float(c), 1) for c in clip],
                                                         texels=int((env > 0.05).sum()))

    # ================================================================= stitch threads, AO
    # the cloth's own fields (folds, wrinkles, welts, cushions, roping) before the stitching: these must not step
    st_ = tl.height_steps(SIZE, idx, H, P)
    rep["height_steps_without_stitching"] = {n_: int((piece[st_] == i_).sum()) for n_, i_ in PI.items()
                                             if (piece[st_] == i_).any()}
    H += np.where(denim, DENIM["thread"]["height"], 0.12) * thread - 0.07 * hole
    tone += np.where(denim, DENIM["thread"]["tone"], 0.06) * thread - 0.18 * hole
    rough = np.where(thread > 0.3, np.minimum(rough, 0.7), rough)
    rep["stitch_texels"] = int((thread > 0.3).sum())
    occl = np.where(metal > 0.5, 0.45, 0.70)
    tone = np.clip(tone * (1 - occl * (1 - ao)), 0.02, 1)
    rough = np.clip(rough, 0.08, 1)
    tl.check_finite(height=H, tone=tone, roughness=rough, alpha=alpha)
    log(f"  detail {time.time() - t0:.0f} s")

    # ================================================================= normals, dye, maps
    nrm = tl.height_to_normal(SIZE, idx, H, P, 1 / (tpmm * 1000))
    # steps in the height field draw thin hard lines in the NM (texlib.height_steps); the fold and wrinkle
    # fields must have none, so watch the cloth regions they cover (stitch rows and cut-outs are steep on purpose)
    st_ = tl.height_steps(SIZE, idx, H, P)
    rep["height_steps"] = {n_: int((piece[st_] == i_).sum()) for n_, i_ in PI.items() if (piece[st_] == i_).any()}
    rep["height_steps_fold_regions"] = {
        n_[4:]: int(((piece[st_] == PI[n_]) & np.isin(region[st_], c_["regions"])).sum()) for n_, c_ in TEX_FOLDS.items()}
    tilt = tl.tilt_degrees(nrm)
    mats = {"denim": np.isin(piece, [PI["DOR_Shorts"], PI["DOR_Vest"], PI["DOR_BeltLoops"]]),
            "corset": (piece == PI["DOR_Corset"]) & ~emb, "embroidery": emb,
            "ribbons": np.isin(piece, [PI["DOR_StockingBows"], PI["DOR_VestBows"]]),
            "lace": np.isin(piece, [PI["DOR_ShortsLace"], PI["DOR_CorsetLace"]]),
            "welt": (piece == PI["DOR_Stockings"]) & (region == 2), "knit": (piece == PI["DOR_Stockings"]) & (region == 1),
            "garters": piece == PI["DOR_Garters"], "belt": piece == PI["DOR_Belt"], "metal": metal > 0.5}
    rep["nm_tilt_deg"] = {k_: round(float(tilt[m_].mean()), 2) for k_, m_ in mats.items() if m_.any()}
    for k_, z_ in fold_zone.items():
        rep["folds"][k_]["tilt_deg_half_depth"] = round(float(tilt[z_].mean()), 2) if len(z_) else None
    log(f"  normals {time.time() - t0:.0f} s, tilt {rep['nm_tilt_deg']}")

    # what shows: not a hidden UV group, and not deep in occlusion (the belt's back on the shorts, the side
    # lace under the vest: AO under 0.3 within 4 cm) [mine]
    seen = (group != G["hidden"]) & (ao > 0.3)
    colours, stats = tl.solve_dye_colours(tone, dye, seen & ~emb, TARGET)
    raw = {}
    for name_, target in TARGET.items():
        m_ = (dye == name_) & seen & ~emb
        raw[name_] = [round(float(c), 4) for c in tl.lin(target) / (float(tl.lin(tone[m_]).mean()) * tl.cone_weight(tl.CONES[name_]))]
    e_lin = tl.lin(tone[emb & seen]).mean() * np.array(colours["Accent_Color"]) * tl.cone_weight(tl.CONES["Accent_Color"])
    rep["embroidery"]["mean_srgb"] = [round(float(c), 3) for c in tl.srgb(e_lin)]
    rep["embroidery"]["target_srgb"] = list(EMBROIDERY_TARGET)
    rep["regions"] = {name_: dict(texels=st_["texels"], bm_mean_srgb=st_["bm_mean_srgb"],
                                  roughness_mean=round(float(rough[(dye == name_) & seen].mean()), 3),
                                  dye_unclipped=raw[name_], clipped=bool(max(raw[name_]) > 1.0))
                      for name_, st_ in stats.items()}
    rep["colours_linear"] = colours
    rep["undyed_texels"] = int((~np.isin(dye, list(tl.CONES))).sum())
    rep["alpha"] = {n_: round(100 * float((alpha[piece == i] < 0.5).mean()), 2) for n_, i in PI.items()
                    if (alpha[piece == i] < 0.5).any()}

    atlas = tl.Atlas(SIZE, idx, 24)
    clear = atlas.clear_block(160)
    if clear is None:
        raise RuntimeError("no free 160 px block for the cut-out shader's required see-through area")
    rep["clear_block_px"] = dict(x=clear[0], y_from_bottom=clear[1], size=160)
    maps = tl.encode_maps(atlas, tone, nrm, rough, metal, dye, clear, "Cloth_Secondary", 160, alpha=alpha)
    log(f"  maps filled {time.time() - t0:.0f} s")
    preview = tl.preview_maps(atlas, tone, nrm, dye, colours, alpha=alpha, as_built="as-built" in OPTS)
    return maps, preview, colours, rep


def main():
    data = load_bake()
    meta = json.loads(str(data["meta"]))
    data.update(load_folds(data))
    if "bake-only" in OPTS:
        log("lines", json.dumps(meta["lines"]))
        for name, table in meta["chains"].items():
            log(name, json.dumps(table))
        return
    log("compose")
    maps, preview, colours, rep = compose(data, meta)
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
    (OUT / "texture-report.json" if OUT else PROJECT / "review/texture-report.json").write_text(
        json.dumps(rep, indent=2), encoding="utf-8")
    log("report", json.dumps(rep))


if __name__ == "__main__":
    main()
