"""Sock Hop Outfit, stage 6: the dress's textures, on the stage-5 UVs (tools/uv_sock_hop_dress.py). Work in progress: the bake
and the skirt's design (dots, the poodle appliqué, its leash, the lace band), drawn as a colour preview for review.

Run headless on the workbench; it never saves the .blend:
  tools\\bin\\blender.cmd --background reference\\game\\workbench\\sock-hop.blend --python-exit-code 1
      --python tools\\texture_sock_hop_dress.py -- [--size=4096] [--rebake] [--bake-only] [--design] [--poodle-only] [--out=<dir>]

1. Bake, cached in reference/game/workbench/build-sock-hop-tex/bake-<size>.npz (redone when the workbench is newer, or with
   --rebake): per texel its piece, region, UV group, position and normal.
2. The skirt's design lives in the skirt's own flat pattern: its UV island is one piece, cut only at the centre back, laid out at
   an even density (face density p5-p95 0.98-1.05, stage 5), so millimetres on the map are millimetres of cloth. Positions
   on the dress (the poodle's centre, the leash's end under the belt) are placed in 3D and found on the map; the poodle stands
   upright along the skirt's own vertical there.
   - The dots: one square lattice turned 45 degrees to the pattern's middle line, 29 mm between neighbours, 14 mm across (the
     sheet: neighbours 5.8 px apart at the skirt's 5.02 mm a pixel, front and back views alike; the detail panel's dots are 0.49
     of their spacing across), bent round the pattern's centre so it closes whole at the centre back (tl.closing_dots).
   - The poodle: on her left front, centred 150 mm left of the middle at z 0.914 in the front view, 240 mm tall on the cloth
     (the sheet's front view: from 40 to 83 % of the way down the skirt, about 8 dot spacings tall). Its shapes are drawn after
     the sheet's detail panel (POODLE, in that panel's 4x pixels), facing the centre front: felt for the head, neck, body,
     legs and feet; curly pile for the topknot, ear, chest, tail tip and the four anklets; a black studded collar.
   - The leash: a pink cord from the collar's front up to the waist 25 mm left of the middle, where it goes under the belt.
   - The lace: the skirt's last 28 mm (the sheet: 5-6 px of white under the black at 5.02 mm a pixel), scalloped at the hem.
3. --design writes the design as a colour preview (sRGB) to the cache folder, or --out: preview_design.png, for
   tools/render_sock_hop_poses.py albedo=<png>.
4. The maps (BM, NM, PM, MSK) into art/textures, or --out. The top is angora (ANGORA: a looser knit under stray hairs) and the
   collar long-pile fur (FUR: tufts lying round the roll, texlib.fur_tufts), both since the user on 1.0.0.15 (2026-11-25):
   "the collar texture looks like plaster and the main shirt is probbaly too smooth". The collar's fur cards
   (tools/create_sock_hop_collar_fur.py) take their strands from a sprite block drawn here (fur_sprites).
   The neck scarf (uv_sock_hop_dress.py --scarf) is black crepe satin printed with the sheet's pink dots, smaller and closer
   than the skirt's, with soft folds fanning from its knot (SCARF) and creases along its band (SATIN).

Colours are the sheet's (median sRGB of its parts, temp/poodle colour sample 2026-11-25): top pink (0.94, 0.78, 0.73), skirt
black (0.13, 0.12, 0.13), dots (0.91, 0.63, 0.73), poodle (0.96, 0.67, 0.74), belt (0.10, 0.10, 0.10). Every size here is read off
the sheet as noted, or mine.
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
import meshlib as ml  # noqa: E402
import texlib as tl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPTS = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in ARGS if a.startswith("--"))
PROJECT = ROOT / "projects/sock-hop-dress"
REVIEW = PROJECT / "review"
CACHE = ROOT / "reference/game/workbench/build-sock-hop-tex"
WORKBENCH = Path(bpy.data.filepath)
OUT = Path(OPTS["out"]).resolve() if "out" in OPTS else None
SIZE = int(OPTS.get("size", 4096))
PIECES = ["SH_Top", "SH_Collar", "SH_Belt", "SH_Buckle", "SH_Skirt", "SH_Bloomers",
          "SH_ScarfBand", "SH_ScarfKnot", "SH_ScarfEnds"]                                    # uv_sock_hop_dress.py (the scarf: --scarf)
GROUPS = ["top", "collar", "belt", "buckle", "skirt", "petticoat", "bloomers", "badge", "scarf"]   # badge, scarf: uv_sock_hop_dress.py --badge, --scarf
R = dict(front=70, back=71, sleeve=72, sleeve_in=73, collar=74, band=75, tip=76, frame=77, prong=78, skirt=79, petticoat=80,
         bloomers=81, bloomers_edge=82, scarf_band=120, scarf_knot=121, scarf_end_r=122, scarf_end_l=123)   # SH_Region, the create scripts
UV = json.loads((REVIEW / "stage5-uv.json").read_text(encoding="utf-8"))
TPM = {g: UV["groups"][g]["texels_per_m"] / 1000 * SIZE / UV["size"] for g in GROUPS}         # texels a mm, per group
TPM["scarf"] = UV["scarf"]["texels_per_m_target"] / 1000 * SIZE / UV["size"]   # as laid out: the band's mean is higher, where it gathers

SRGB = dict(top=(0.94, 0.78, 0.73), black=(0.13, 0.12, 0.13), dots=(0.91, 0.63, 0.73), poodle=(0.96, 0.67, 0.74),
            belt=(0.10, 0.10, 0.10), white=(0.93, 0.93, 0.92), collar_black=(0.05, 0.05, 0.05))

DOT_SPACING, DOT_D = 29.0, 14.0                 # mm, the sheet
POODLE_CENTRE = dict(x=0.150, z=0.914)          # m, front view: where its middle shows
POODLE_H = 240.0                                # mm on the cloth
LEASH_END = dict(x=0.025, z=1.215)              # m: under the belt's lower edge (z 1.206), 25 mm left of the middle
LEASH_W = 5.0                                   # mm, the sheet's 1 px at 5.02 mm a pixel
LACE = 28.0                                     # mm, the skirt's last


def log(*a):
    print("OUT", *a, flush=True)


# ----------------------------------------------------------------------------------------------- bake

def bake():
    t0 = time.time()
    meshes = [tl.mesh_arrays(bpy.data.objects[n], {"group": "SH_UVGroup", "region": "SH_Region"}, split=(0, 0)) for n in PIECES]
    tex = tl.bake_texels(meshes, SIZE)
    piece, face = tex["piece"], tex["face"]
    region = np.zeros(len(face), np.uint8)
    group = np.zeros(len(face), np.uint8)
    for p, m in enumerate(meshes):
        sel = piece == p
        region[sel] = m["region"][face[sel]]
        group[sel] = m["group"][face[sel]]
    CACHE.mkdir(parents=True, exist_ok=True)
    np.savez(CACHE / f"bake-{SIZE}.npz", idx=tex["idx"].astype(np.int32), P=tex["P"].astype(np.float32),
             N=tex["N"].astype(np.float16), piece=piece.astype(np.int8), region=region, group=group)
    log(f"baked {len(tex['idx'])} texels ({100 * len(tex['idx']) / SIZE ** 2:.1f}%) in {time.time() - t0:.0f} s")


def load_bake():
    c = CACHE / f"bake-{SIZE}.npz"
    if "rebake" in OPTS or not c.is_file() or c.stat().st_mtime < WORKBENCH.stat().st_mtime:
        bake()
    z = np.load(c)
    return {k: z[k] for k in z.files}


# ----------------------------------------------------------------------------------------------- the skirt's flat pattern

class Skirt:
    """The skirt's outside: rays to find places on it, and their texel coordinates (px) on the map."""

    def __init__(self, d):
        o = bpy.data.objects["SH_Skirt"]
        me = o.data
        tags = me.attributes["SH_Region"]
        vs = [o.matrix_world @ v.co for v in me.vertices]
        fs = [list(p.vertices) for p in me.polygons if tags.data[p.index].value == R["skirt"]]
        self.tree = BVHTree.FromPolygons(vs, fs)
        V = np.array([tuple(v) for v in vs])
        self.V = V
        sel = d["region"] == R["skirt"]
        self.P = d["P"][sel].astype(np.float64)
        self.px = np.stack([d["idx"][sel] % SIZE, d["idx"][sel] // SIZE], 1).astype(np.float64) + 0.5

    def at(self, phi, z):
        """The outside's point at height z, phi degrees round from the centre front toward her left (+x)."""
        near = self.V[np.abs(self.V[:, 2] - z) < 0.02]
        o = Vector((0.0, float(near[:, 1].mean()), z))
        d = Vector((math.sin(math.radians(phi)), math.cos(math.radians(phi)), 0.0))
        hit = self.tree.ray_cast(o, d, 1.0)
        assert hit[0] is not None, (phi, z)
        return np.array(tuple(hit[0]))

    def phi_for_x(self, x, z):
        best = min(np.arange(0.0, 80.0, 0.25), key=lambda f: abs(self.at(f, z)[0] - x))
        return float(best)

    def uv_px(self, uv):
        return np.asarray(uv, np.float64) * SIZE                # bake_texels: px = uv * size (texel centres at +0.5)

    def texel(self, p):
        """The map position (px) of a point on the outside: the nearest texel's centre, within 2 mm."""
        dd = np.einsum("ij,ij->i", self.P - p, self.P - p)
        k = int(np.argmin(dd))
        assert dd[k] < 0.002 ** 2, math.sqrt(dd[k])
        return self.px[k]

    def frame(self, phi, z, toward=-2.0, front_upright=False):
        """At (phi, z): the map position (px) and two unit directions on the map, `up` (toward the waist along the cloth) and
        `side` (toward the centre front, square to up), so (side, up) is the cloth's own frame seen from outside.
        front_upright: `up` is the cloth's direction that the front view shows straight up (square to x on the surface), not
        the skirt's own vertical, which leans out with the flare away from the middle."""
        p = self.at(phi, z)
        c = self.texel(p)
        if front_upright:
            _, n, _, _ = self.tree.find_nearest(Vector(p))
            t = n.cross(Vector((1, 0, 0))).normalized()
            t = t if t.z > 0 else -t
            q, _, _, _ = self.tree.find_nearest(Vector(p) + t * 0.016)
            up = self.texel(np.array(tuple(q))) - c
        else:
            up = self.texel(self.at(phi, z + 0.016)) - c
        up /= np.linalg.norm(up)
        s = self.texel(self.at(phi + toward, z)) - c
        s -= up * s.dot(up)
        s /= np.linalg.norm(s)
        return c, up, s


def seam_pairs(sk):
    """The centre back seam's matched points on the map (px): per seam vertex of the outside, its UV on her left's edge (+x) and
    on her right's, from waist to hem."""
    o = bpy.data.objects["SH_Skirt"]
    me = o.data
    tags = me.attributes["SH_Region"]
    uvl = me.uv_layers.active.data
    vuv = {}
    for p in me.polygons:
        if tags.data[p.index].value == R["skirt"]:
            for li in p.loop_indices:
                vuv.setdefault(me.loops[li].vertex_index, set()).add(tuple(round(c, 7) for c in uvl[li].uv))
    left, right = [], []
    for v, uvs in vuv.items():
        if len(uvs) != 2:
            continue
        p = np.array(tuple(o.matrix_world @ me.vertices[v].co))
        near = np.flatnonzero(np.einsum("ij,ij->i", sk.P - p, sk.P - p) < 0.004 ** 2)
        side = near[sk.P[near, 0] > p[0]]                        # texels on her left of the seam
        a, b = (sk.uv_px(w) for w in sorted(uvs))
        cl = sk.px[side].mean(0)
        if np.linalg.norm(cl - a) > np.linalg.norm(cl - b):
            a, b = b, a
        left.append(a)
        right.append(b)
    assert len(left) >= 10, len(left)
    return np.array(left), np.array(right)


# ----------------------------------------------------------------------------------------------- shapes (mm)

def sd_circle(x, y, cx, cy, r):
    return np.hypot(x - cx, y - cy) - r


def sd_ellipse(x, y, cx, cy, rx, ry):
    """Approximate signed distance (exact on the axes): the circle's, scaled by the smaller radius."""
    q = np.hypot((x - cx) / rx, (y - cy) / ry)
    return (q - 1) * min(rx, ry)


def sd_capsule(x, y, ax, ay, bx, by, r):
    px, py, vx, vy = x - ax, y - ay, bx - ax, by - ay
    h = np.clip((px * vx + py * vy) / (vx * vx + vy * vy), 0, 1)
    return np.hypot(px - vx * h, py - vy * h) - r


def sd_bezier(x, y, p0, p1, p2, r, n=96):
    """Distance to a quadratic Bezier cord of radius r (by its polyline), and the position along it (mm)."""
    t = np.linspace(0, 1, n)
    pts = ((1 - t) ** 2)[:, None] * np.array(p0) + (2 * (1 - t) * t)[:, None] * np.array(p1) + (t ** 2)[:, None] * np.array(p2)
    best = np.full(x.shape, np.inf)
    along = np.zeros(x.shape)
    cum = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    for k in range(n - 1):
        ax, ay = pts[k]
        bx, by = pts[k + 1]
        vx, vy = bx - ax, by - ay
        h = np.clip(((x - ax) * vx + (y - ay) * vy) / (vx * vx + vy * vy), 0, 1)
        dk = np.hypot(x - ax - vx * h, y - ay - vy * h)
        better = dk < best
        best = np.where(better, dk, best)
        along = np.where(better, cum[k] + h * math.hypot(vx, vy), along)
    return best - r, along


# The poodle, in the sheet's detail panel (4x pixels of its 181 x 163 crop at (912, 832)); facing left there, toward the centre
# front on her. Each shape: (kind, part, args); felt parts are smooth, pile parts curly; drawn in this order, later on top.
POODLE_PX = dict(snout_x=168, tail_x=603, top_y=22, feet_y=592)
POODLE = [
    ("capsule", "felt", (420, 355, 485, 362, 42)),          # body, slim behind the chest's pile
    ("ellipse", "felt", (495, 375, 60, 71)),                # hindquarters
    ("capsule", "felt", (530, 322, 548, 292, 9)),           # tail
    ("capsule", "felt", (470, 420, 500, 478, 19)),          # far hind leg: thigh to hock, then down
    ("capsule", "felt", (500, 478, 552, 548, 15)),
    ("capsule", "felt", (430, 425, 462, 488, 19)),          # near hind leg
    ("capsule", "felt", (462, 488, 478, 548, 15)),
    ("capsule", "felt", (262, 445, 252, 560, 15)),          # front legs
    ("capsule", "felt", (316, 445, 318, 568, 15)),
    ("ellipse", "felt", (240, 574, 25, 11)),                # feet, pointing forward
    ("ellipse", "felt", (306, 584, 25, 11)),
    ("ellipse", "felt", (470, 578, 25, 11)),
    ("ellipse", "felt", (545, 584, 25, 11)),
    ("capsule", "felt", (299, 217, 288, 262, 24)),          # neck
    ("ellipse", "felt", (276, 168, 56, 48)),                # head
    ("capsule", "felt", (252, 182, 202, 168, 22)),          # snout, tapering to the nose, and its jaw
    ("capsule", "felt", (250, 196, 206, 182, 16)),
    ("capsule", "felt", (204, 169, 181, 158, 13)),
    ("circle", "pile", (326, 359, 114)),                    # chest
    ("circle", "pile", (250, 533, 36)),                     # anklets
    ("circle", "pile", (315, 538, 36)),
    ("circle", "pile", (484, 533, 36)),
    ("circle", "pile", (560, 538, 36)),
    ("circle", "pile", (554, 285, 46)),                     # tail tip
    ("ellipse", "pile", (353, 201, 49, 65)),                # ear
    ("ellipse", "pile", (296, 98, 80, 63)),                 # topknot
    ("capsule", "collar", (245, 266, 326, 260, 10)),        # collar
    ("circle", "black", (179, 158, 12)),                    # nose
    ("circle", "black", (261, 152, 9)),                     # eye
]
STUDS = [(x, 266 - (x - 245) * 6 / 81) for x in (256, 273, 290, 307, 321)]   # the collar's studs, r 3.5 px
HIGHLIGHT = (258, 149, 3.2)                                 # the eye's
MOUTH = ((196, 190), (234, 207), (266, 196))                # a smile, 3 px
LEASH_AT_PX = (252, 264)                                     # the collar's front end
PILE_EDGE = 1.6                                              # mm: the pile's outline in and out with its curls
CURL = 8.5                                                   # mm, one curl (the sheet: 8-12 across the chest's 96 mm)


def poodle_mm():
    """The panel's pixels to the poodle's own mm: x toward its snout (the centre front), y up from its feet, (0, H/2) its middle."""
    s = POODLE_H / (POODLE_PX["feet_y"] - POODLE_PX["top_y"])
    xc = 0.5 * (POODLE_PX["snout_x"] + POODLE_PX["tail_x"])
    return lambda px, py: ((xc - px) * s, (POODLE_PX["feet_y"] - py) * s), s


def poodle_fields(x, y):
    """The poodle at its own mm (x, y): part per point (0 none, 1 felt, 2 pile, 3 collar, 4 black, 5 stud, 6 the eye's highlight), the
    signed distance to its felt and pile outline (mm), the mouth's line's signed distance (mm), and each kind's own signed distance
    (pile, collar, black, stud; mm), for the relief."""
    conv, s = poodle_mm()
    part = np.zeros(len(x), np.uint8)
    sdf_all = np.full(len(x), np.inf)
    kinds = {k: np.full(len(x), np.inf) for k in ("pile", "collar", "black", "stud")}
    code = dict(felt=1, pile=2, collar=3, black=4)
    for kind, what, args in POODLE:
        if kind == "circle":
            (cx, cy), r = conv(args[0], args[1]), args[2] * s
            sd = sd_circle(x, y, cx, cy, r)
        elif kind == "ellipse":
            (cx, cy) = conv(args[0], args[1])
            sd = sd_ellipse(x, y, cx, cy, args[2] * s, args[3] * s)
        else:
            (ax, ay), (bx, by) = conv(args[0], args[1]), conv(args[2], args[3])
            sd = sd_capsule(x, y, ax, ay, bx, by, args[4] * s)
        if what == "pile":                                    # a curly outline
            sd = sd - PILE_EDGE * (curls(x, y, CURL * 1.3, seed=11) - 0.5) * 2
        part[sd < 0] = code[what]
        if what in ("felt", "pile"):
            sdf_all = np.minimum(sdf_all, sd)
        if what in kinds:
            kinds[what] = np.minimum(kinds[what], sd)
    for sx, sy in STUDS:
        cx, cy = conv(sx, sy)
        sd = sd_circle(x, y, cx, cy, 3.5 * s)
        part[sd < 0] = 5
        kinds["stud"] = np.minimum(kinds["stud"], sd)
    cx, cy = conv(HIGHLIGHT[0], HIGHLIGHT[1])
    part[sd_circle(x, y, cx, cy, HIGHLIGHT[2] * s) < 0] = 6
    m0, m1, m2 = (conv(*p) for p in MOUTH)
    mouth, _ = sd_bezier(x, y, m0, m1, m2, 1.5 * s)
    return part, sdf_all, mouth, kinds


def poodle_sheet(path, mm_px=0.5):
    """The poodle alone, flat, on the skirt's black with its dots' size, as an sRGB PNG at mm_px mm a pixel (for review beside
    the sheet's panel)."""
    xs = np.arange(-120, 120, mm_px)
    ys = np.arange(-15, POODLE_H + 15, mm_px)
    gx, gy = np.meshgrid(xs, ys)
    x, y = gx.ravel(), gy.ravel()
    part, sd, mouth, _ = poodle_fields(x, y)
    lin = {k: np.array(tl.lin(np.array(v)), np.float32) for k, v in SRGB.items()}
    col = np.tile(lin["black"], (len(x), 1))
    shade = np.ones(len(x), np.float32)
    pile = part == 2
    shade[pile] = 0.62 + 0.38 * curls(x[pile], y[pile], CURL)
    shade[(part == 1) & (sd > -1.2)] = 0.85
    pood = (part == 1) | (part == 2)
    col[pood] = lin["poodle"] * shade[pood, None]
    col[(part == 3) | (part == 4)] = lin["collar_black"]
    col[part >= 5] = lin["white"]
    m = np.clip(0.5 - mouth / 0.4, 0, 1)[:, None] * pood[:, None]
    col = col * (1 - 0.45 * m)
    img = np.ones((len(ys), len(xs), 4), np.float32)
    img[..., :3] = np.array(tl.srgb(col), np.float32).reshape(len(ys), len(xs), 3)
    tl.write_png(path, img[:, ::-1])                            # seen from outside: the centre front (+x) on the left


def curls(x, y, cell=4.5, seed=7):
    """A bouclé pile: one round curl per jittered cell, 1 on its crown and 0 in the crevices round it (a dome on the distance to
    the nearest curl's centre, darkened where two curls meet: Worley F1 and F2 - F1)."""
    gx, gy = np.floor(x / cell), np.floor(y / cell)
    f1 = np.full(x.shape, np.inf)
    f2 = np.full(x.shape, np.inf)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            cx, cy = gx + dx, gy + dy
            h = np.sin(cx * 127.1 + cy * 311.7 + seed) * 43758.5453
            jx = h - np.floor(h)
            h = np.sin(cx * 269.5 + cy * 183.3 + seed) * 43758.5453
            jy = h - np.floor(h)
            d = np.hypot(x - (cx + 0.15 + 0.7 * jx) * cell, y - (cy + 0.15 + 0.7 * jy) * cell)
            f2 = np.where(d < f1, f1, np.minimum(f2, d))
            f1 = np.minimum(f1, d)
    dome = np.clip(1 - (f1 / (0.62 * cell)) ** 2, 0, 1)
    gap = np.clip((f2 - f1) / (0.25 * cell), 0, 1)
    return dome * (0.4 + 0.6 * gap)


def design(d):
    """The skirt's design per texel of the outside: a dict of masks and fields over d's texels (zeros elsewhere)."""
    t0 = time.time()
    n = len(d["idx"])
    sk = Skirt(d)
    sel = np.flatnonzero(d["region"] == R["skirt"])
    px = sk.px
    tpm = TPM["skirt"]
    info = {}

    # the dots: whole and in step all the way round (user, 2026-11-25: "make the dots uniform across the entire dress"). Flat, the
    # skirt is a 166-degree slice of a ring, and one straight lattice met itself at the centre back turned by that angle: cut or
    # doubled dots there (textures v2). tl.closing_dots bends the lattice round the slice's centre by one factor (to 180 degrees,
    # 8 % closer round than down), so the seam's two edges carry the same dots.
    ea, eb = seam_pairs(sk)
    dots, info["dots"] = tl.closing_dots(px, ea, eb, tpm, DOT_SPACING, DOT_D)

    # the poodle
    phi = sk.phi_for_x(POODLE_CENTRE["x"], POODLE_CENTRE["z"])
    c, up, side = sk.frame(phi, POODLE_CENTRE["z"], toward=-2.0, front_upright=True)
    rel = (px - c) / tpm
    X, Y = rel @ side, rel @ up + POODLE_H / 2
    conv, s = poodle_mm()
    near = np.flatnonzero((np.abs(X) < 160) & (Y > -30) & (Y < POODLE_H + 30))
    x, y = X[near], Y[near]
    part, sdf_all, mouth, kinds = poodle_fields(x, y)
    info["poodle"] = dict(phi_deg=phi, centre_px=[round(v, 1) for v in c], size_mm=[round(float(x[part > 0].max() - x[part > 0].min()), 1),
                                                                                     round(float(y[part > 0].max() - y[part > 0].min()), 1)])

    # the leash: from the collar's front end to the waist, hanging a little
    w = sk.texel(sk.at(sk.phi_for_x(LEASH_END["x"], LEASH_END["z"]), LEASH_END["z"]))
    wl = (w - c) / tpm
    p2 = (float(wl @ side), float(wl @ up + POODLE_H / 2))
    p0 = conv(*LEASH_AT_PX)
    p1 = (p2[0], p0[1])                 # out of the collar's front under the snout, then up to the waist: it never crosses the face
    near_l = np.flatnonzero((X > min(p0[0], p2[0]) - 20) & (X < max(p0[0], p2[0]) + 20) & (Y > p0[1] - 20) & (Y < p2[1] + 30))
    leash, along = sd_bezier(X[near_l], Y[near_l], p0, p1, p2, LEASH_W / 2)
    info["leash"] = dict(from_mm=[round(v, 1) for v in p0], to_mm=[round(v, 1) for v in p2], length_mm=round(float(along.max()), 1))

    # the lace: the last LACE mm above the hem, along the cloth (3D distance to the hem's edge)
    o = bpy.data.objects["SH_Skirt"]
    me = o.data
    tags = me.attributes["SH_Region"]
    edge_faces = {}
    for p in me.polygons:
        if tags.data[p.index].value == R["skirt"]:
            for k in p.edge_keys:
                edge_faces[k] = edge_faces.get(k, 0) + 1
    hem = [k for k, cnt in edge_faces.items() if cnt == 1 and sk.V[k[0], 2] < 0.9]
    chains = tl.chains(hem)
    samples = tl.sample_chains(chains, sk.V, 0)
    dist_hem, arc, _ = tl.kd_query(samples, sk.P)
    info["hem_mm"] = round(float(samples[1].max() * 1000), 1)
    inner = np.flatnonzero(d["region"] == R["petticoat"])          # the petticoat: the same places, wound inward
    dist_in, arc_in, _ = tl.kd_query(samples, d["P"][inner].astype(np.float64))

    out = dict(dots=np.zeros(n, np.float32), part=np.zeros(n, np.uint8), mouth=np.zeros(n, np.float32), poodle_sd=np.full(n, 99.0, np.float32),
               leash=np.zeros(n, np.float32), leash_along=np.zeros(n, np.float32), hem_mm=np.full(n, 999.0, np.float32),
               hem_arc_mm=np.zeros(n, np.float32), pile=np.zeros(n, np.float32), X=np.zeros(n, np.float32), Y=np.zeros(n, np.float32),
               leash_r=np.full(n, 99.0, np.float32), **{k + "_sd": np.full(n, 99.0, np.float32) for k in kinds})
    out["dots"][sel] = dots
    out["X"][sel], out["Y"][sel] = X, Y
    g = sel[near]
    out["part"][g] = part
    out["poodle_sd"][g] = sdf_all
    out["mouth"][g] = np.clip(0.5 - mouth / 0.4, 0, 1)
    out["pile"][g] = curls(x, y, CURL)
    for k, v in kinds.items():
        out[k + "_sd"][g] = np.minimum(v, 99.0)
    gl = sel[near_l]
    out["leash"][gl] = np.clip(0.5 - leash / 0.4, 0, 1)
    out["leash_along"][gl] = along
    out["leash_r"][gl] = leash + LEASH_W / 2
    out["hem_mm"][sel] = dist_hem * 1000
    out["hem_arc_mm"][sel] = arc * 1000
    out["hem_mm"][inner] = dist_in * 1000
    out["hem_arc_mm"][inner] = arc_in * 1000
    log(f"design in {time.time() - t0:.0f} s", json.dumps(info))
    return out, info


def preview_design(d, ds):
    """The design as an sRGB colour atlas: the skirt's black, dots, poodle, leash and lace; every other part in its flat colour."""
    n = len(d["idx"])
    lin = {k: np.array(tl.lin(np.array(v)), np.float32) for k, v in SRGB.items()}
    col = np.zeros((n, 3), np.float32)
    reg = d["region"]
    flat = {R["front"]: "top", R["back"]: "top", R["sleeve"]: "top", R["sleeve_in"]: "top", R["collar"]: "white",
            R["band"]: "belt", R["tip"]: "belt", R["frame"]: "collar_black", R["prong"]: "collar_black", R["petticoat"]: "white",
            R["bloomers"]: "black", R["bloomers_edge"]: "black", R["skirt"]: "black", R["scarf_band"]: "black",
            R["scarf_knot"]: "black", R["scarf_end_r"]: "black", R["scarf_end_l"]: "black"}
    for r, k in flat.items():
        col[reg == r] = lin[k]
    sk = reg == R["skirt"]
    dots = ds["dots"][:, None]
    col = np.where(sk[:, None], col * (1 - dots) + lin["dots"] * dots, col)
    part = ds["part"]
    shade = np.ones(n, np.float32)
    shade[part == 2] = 0.62 + 0.38 * ds["pile"][part == 2]                   # curls: crowns light, crevices darker
    edge = (part == 1) & (ds["poodle_sd"] > -1.2)                             # a felt edge, a touch darker
    shade[edge] = 0.85
    pood = (part == 1) | (part == 2)
    col[pood] = lin["poodle"] * shade[pood, None]
    col[part == 3] = lin["collar_black"]
    col[part == 4] = lin["collar_black"]
    col[part >= 5] = lin["white"]
    m = ds["mouth"][:, None]
    col = np.where(pood[:, None], col * (1 - 0.45 * m), col)
    lw = ds["leash"][:, None] * (part == 0)[:, None]
    twist = 0.85 + 0.15 * np.cos(ds["leash_along"] * 2 * math.pi / 3.0)[:, None]   # a twisted cord, 3 mm a turn
    col = col * (1 - lw) + lin["poodle"] * twist * lw
    lace = sk & (ds["hem_mm"] < LACE)
    col[lace] = lin["white"] * (0.9 + 0.1 * np.cos(ds["hem_arc_mm"][lace] * 2 * math.pi / 6.0))[:, None]
    rgba = np.zeros((SIZE * SIZE, 4), np.float32)
    rgba[d["idx"], :3] = np.array(tl.srgb(col), np.float32)
    rgba[d["idx"], 3] = 1
    return rgba.reshape(SIZE, SIZE, 4)


# ----------------------------------------------------------------------------------------------- shadows and seam lines (cached)

AO_SIZE, AO_DISTANCE, AO_SAMPLES = 2048, 0.04, 96             # the tee's 3 cm, a little more for the loose skirt [mine]
TOP_LINES = {"seam": ((70, 71),), "armhole": ((70, 72), (71, 72)), "fold": ((72, 73),)}    # region pairs on SH_Top


def bake_extra(d):
    """AO of every piece together, and the top's seam lines' distance (mm) and arc (mm) for the top's texels. The skirt's outside and
    the petticoat are the same places (the petticoat wound inward), so each shades the other at random, in blocks: bake the outside
    without the petticoat (ao) and the petticoat without the outside (ao_in)."""
    t0 = time.time()
    meshes = [tl.mesh_arrays(bpy.data.objects[n], {"group": "SH_UVGroup", "region": "SH_Region"}, split=(0, 0)) for n in PIECES]
    k = PIECES.index("SH_Skirt")
    bakes = {}
    for name, keep in (("ao", R["skirt"]), ("ao_in", R["petticoat"])):
        ms = list(meshes)
        ms[k] = dict(meshes[k], laid=np.flatnonzero(meshes[k]["region"] == keep))
        bakes[name] = tl.bake_ao(ms, AO_SIZE, AO_DISTANCE, AO_SAMPLES, "SH_DressTexBake").astype(np.float16)
    log(f"ao {time.time() - t0:.0f} s")
    o = bpy.data.objects["SH_Top"]
    me = o.data
    tags = me.attributes["SH_Region"]
    V = np.array([tuple(o.matrix_world @ v.co) for v in me.vertices])
    faces_of = {}
    for p in me.polygons:
        for k in p.edge_keys:
            faces_of.setdefault(k, []).append(tags.data[p.index].value)
    top = np.flatnonzero(np.isin(d["region"], (70, 71, 72, 73)))
    arrays = {}
    for name, pairs in TOP_LINES.items():
        want = {frozenset(p) for p in pairs}
        edges = [k for k, f in faces_of.items() if len(f) == 2 and frozenset(f) in want]
        samples = tl.sample_chains(tl.chains(edges, split_junctions=True), V, 0)
        dist, arc, _ = tl.kd_query(samples, d["P"][top].astype(np.float64))
        ok = dist < 0.030
        arrays[name + "_i"] = top[ok].astype(np.int32)
        arrays[name + "_d"] = (dist[ok] * 1000).astype(np.float32)
        arrays[name + "_s"] = (arc[ok] * 1000).astype(np.float32)
        log(f"  {name}: {len(edges)} edges, {int(ok.sum())} texels")
    np.savez(CACHE / f"extra-{SIZE}.npz", **bakes, **arrays)
    log(f"extra cached {time.time() - t0:.0f} s")


def load_extra(d):
    c = CACHE / f"extra-{SIZE}.npz"
    if "rebake" in OPTS or "reshadow" in OPTS or not c.is_file() or c.stat().st_mtime < WORKBENCH.stat().st_mtime:
        bake_extra(d)
    z = np.load(c)
    return {k: z[k] for k in z.files}


# ----------------------------------------------------------------------------------------------- the maps

# Scans (reference/cc0, CC0; each folder's SOURCE.txt has the licence and md5), at their physical tile size in mm:
CC0 = ROOT / "reference/cc0"
FELT = dict(stem="ambientcg_Fabric034/Fabric034_2K-JPG", tile=200.0, tilt=3.0, tone=0.035)   # felt; size not listed, my estimate
TEDDY = dict(stem="polyhaven_curly_teddy_natural/curly_teddy_natural", tile=335.8)            # Poly Haven info "dimensions"
LEATHER = dict(stem="polyhaven_leather_white/leather_white", tile=300.0, tilt=2.5)             # Poly Haven info "dimensions"
COTTON = dict(stem="polyhaven_cotton_jersey/cotton_jersey", tile=263.6 * 2, tilt=3.0)          # x2, as the leotard's x3 read in game
KNIT = dict(wale=1.6, row=1.28, tilt=5.0, tone=0.006)          # the Y2K tee's drawn jersey, approved in game ("keep A++")
# The top in 1.0.0.15 with KNIT: "the main shirt is probbaly too smooth" (the user, 2026-11-25), who asked for fuzz, the period's
# angora: a looser knit (about 11 stitches an inch), its stitches shaded, under a haze of stray hairs [all mine]
ANGORA = dict(wale=2.3, row=1.84, tilt=6.0, tone=0.08, haze_cell=2.5, haze_per_cell=2, haze_len=(1.5, 4.5), haze_w=0.30,
              haze_tone=0.20, haze_h=0.05, fuzz=0.035)
# The collar in 1.0.0.15 with PLUSH (the teddy scan): "looks like plaster" (the user). Long-pile faux fur instead, its tufts
# lying round the roll from the neck edge over the top and down the outer edge [all mine; the sheet's close-ups show a white
# pile with a soft, wispy outline]
FUR = dict(across=2.6, along=4.2, length=(6.0, 14.0), width=(1.1, 2.4), bend=2.0, rise=0.04, dome=0.18, fibres=3.0,
           turn=30.0, clump=12.0, jitter=6.0, ridge=0.06, gap=0.70, shade=0.85, streak=0.06, seed=17)
NC, NX = 110, 24              # tools/create_sock_hop_top.py: the collar's sections along its half ring, and points round each
PILE = dict(scale=1.6, lift=1.6, rise=3.5, tilt=16.0, shade=0.30)   # the teddy x1.6: curls about 8 mm, as the sheet's 8-12 [mine]
PLUSH = dict(scale=1.0, tilt=12.0, shade=0.22)                  # the collar's teddy at its own size [mine]
APPLIQUE = dict(felt=1.2, edge=1.6, rim=0.35, rim_mm=1.4)       # felt 1.2 mm thick, its edge rounded over 1.6 mm, a shadow round it
BADGE_ART, BADGE_PX = ROOT / "shared/badge/badge-natural20.png", 40.0      # 57 x 23.5 mm at 40 px a mm
BADGE_ = dict(press=0.17, rough=0.14, darker=0.20)            # the jeans' pressed depth and matte letters; darker [mine]
LACE_ = dict(pitch=12.0, depth=4.0, eyelet_at=9.0, eyelet_r=1.4, ring=0.35, cord_at=25.5, net=1.3, felt_over=0.4)
# The scarf (tools/create_sock_hop_scarf.py): black silk printed with pink dots, the sheet's close-up read at 0.97 mm a pixel
# (24 dots: flat-on ones 7.3-8 px across their pink, about 8.5 mm with the rim; nearest neighbours 15.3-16.6 px, median 15.8)
# [measured]; the dots on a square lattice turned 45 degrees to the cloth, as the skirt's. Silk is smoother and glossier than the
# felt (rough 0.55) and drapes in soft folds fanning from the knot (fan_folds round the knot, fading out 50-85 mm from it):
# depth, spacing and gloss are mine. Its black is the felt's tone, so the dye solve doesn't move. Rough 0.55 (0.48-0.64 with the
# satin's spread) until 2026-11-27, when the user found it too shiny ("it should not be reflecting light like it does"): 0.85
# [mine], near the bloomers' cotton (0.88); --scarf_rough=<r> to try others.
SCARF = dict(dot_d=8.5, spacing=15.5, soft=0.35, rough=float(OPTS.get("scarf_rough", 0.85)), fold_depth=0.7, fold_spacing=9.0, fold_r0=21 * 9.0 / (2 * math.pi),
             fold_len=60.0, fold_start=(4.0, 14.0), fold_reach=(85.0, 50.0),       # r0: 21 whole folds round the knot
             seed=int(OPTS.get("scarf_seed", 661)))
# 1.0.0.26 had none of that but the folds, and the user in game: "the material itself is too smooth". Since 1.0.0.27 the
# scarf is crepe satin (Poly Haven crepe_satin, CC0, 263.2 mm a tile; Derethee's corset and ribbons): its pebble is 0.47 mm
# across [measured, the scan's spectrum], little more than the scarf's 0.37 mm texel, and box-filtered to it keeps a quarter
# of its slope; drawn at twice its size it keeps 70 %, so tile x2 [mine]. Tilt, roughness and tone spread from its maps,
# and soft creases along the band (texlib.drape_wrinkles: long round the neck, close across it), fading where the knot's
# folds take over: all mine.
SATIN = dict(stem="polyhaven_crepe_satin/crepe_satin", tile=263.2 * 2, tilt=float(OPTS.get("satin_tilt", 2.5)),
             rough=0.07, tone=0.03, crease=float(OPTS.get("crease", 0.5)), crease_along=45.0, crease_across=9.0, seed=671)
# Tones are BM values, which the game reads as linear (references/texturing.md section 3). Pink is one channel: the poodle's felt
# sets it, the dots and the top differ by tone only (the dots darker, the top lighter as the sheet's; the top tops out at 0.98).
TONE = dict(felt_black=0.55, pink_poodle=0.95, white=0.90, leather=0.45, metal=0.40, stud=0.85, highlight=0.95)
ROUGH = dict(felt=0.92, knit=0.90, angora=0.95, plush=0.95, leather=0.50, metal=0.32, stud=0.28, black=0.30, lace=0.85, cotton=0.88, net=0.80)
TARGET = dict(Cloth_Primary=SRGB["poodle"], Cloth_Secondary=SRGB["black"], Cloth_Tertiary=SRGB["white"],
              Leather_Primary=SRGB["belt"], Metal_Primary=(0.12, 0.12, 0.13))        # the buckle's black [mine]


def lum(c):
    c = np.asarray(tl.lin(np.array(c)))
    return float(0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2])


def scan(stem, kind, blur=1):
    """A scan's map normalised to mean 0 and unit standard deviation (`kind`: disp, rough, ao, diff, Color...)."""
    path = next(p for p in (CC0 / f"{stem}_{kind}_2k.jpg", CC0 / f"{stem}_{kind}_2k.png", CC0 / f"{stem}_{kind}.jpg") if p.is_file())
    a = tl.load_png(path)[..., :3].mean(axis=2)
    if blur:
        a = tl.box_blur(a, blur)
    return ((a - a.mean()) / a.std()).astype(np.float32)


def at(img, tile_mm, x, y):
    k = img.shape[1] / tile_mm
    return tl.bilinear(img, x * k, y * k).astype(np.float32)


def collar_coords(d, cl):
    """For the collar's texels cl (positions in d): X, mm along the ring all the way round (the left half from the front
    middle to the back middle, then the right half back again; it repeats every `period` mm), and A, mm round the roll's
    section in the pile's direction: from under the roll, round the neck edge, over the top and down the outer edge, its
    seam under the roll (meshlib.tube_grid and roll_frame on the create script's grid: NC sections of NX points, the left
    half then its mirror; point 0 on one edge of the band, NX/4 on top, NX/2 on the other edge, 3NX/4 under it)."""
    m = tl.mesh_arrays(bpy.data.objects["SH_Collar"], split=(0, 0))
    vid, corner = ml.tube_grid(m["ls"], m["lt"], m["lv"], len(m["co"]), NC, NX)
    under = 3 * NX // 4
    flow, A_tab, X_tab, half_len = ml.roll_frame(m["co"][vid[0]], under)
    tex = tl.bake_texels([m], SIZE)
    pos = np.searchsorted(tex["idx"], d["idx"][cl])
    if (pos >= len(tex["idx"])).any() or (tex["idx"][np.minimum(pos, len(tex["idx"]) - 1)] != d["idx"][cl]).any():
        raise RuntimeError("SH_Collar: its texels differ from the dress's bake; rerun with --rebake")
    tri, bary = tex["tri"][pos], tex["bary"][pos]
    face = m["tp"][tri]
    half, g = face // (NC * NX), face % (NC * NX)
    fi, fj = g // NX, g % NX
    step = corner[half[:, None], m["tl"][tri] - m["ls"][face][:, None]]      # (n, 3, 2): each corner's (section, point) step
    I = fi[:, None] + step[..., 0]
    J = (fj[:, None] + step[..., 1]) % NX
    F = ((flow * (fj - under)) % NX)[:, None] + flow * step[..., 1]
    X = X_tab[I, J]
    X = np.where((half == 1)[:, None], 2 * half_len - X, X)
    A = A_tab[I, F + 1]
    return (np.einsum("nk,nk->n", bary, X), np.einsum("nk,nk->n", bary, A), 2 * half_len,
            dict(flow=flow, half_ring_mm=round(half_len, 1), round_mm=[round(float(A_tab[:, NX + 1].min()), 1),
                                                                       round(float(A_tab[:, NX + 1].max()), 1)]))


FUR_CARDS = PROJECT / "review/collar-fur.json"           # tools/create_sock_hop_collar_fur.py: the cards' sprite block
STRANDS = dict(count=14, width=1.45, length=11.5, root_r=0.20, tip_r=0.04, ends=(0.45, 0.98), tone=(0.86, 1.0), tilt=0.5,
               seed=31)  # [mine]


def fur_sprites():
    """The fur cards' sprites in their block (FUR_CARDS): each cell a tuft as the card lays it out (u across, 0.5 its
    ridge; v from root to tip; its outline tapering as the card does), drawn as STRANDS fibres in mm of a typical tuft
    (width x 2 across, length along), the gaps between them cut out. Returns the block's texels (map indexes) and per
    texel tone, tangent-space normal, roughness and alpha; None without cards."""
    if not FUR_CARDS.is_file():
        return None
    info = json.loads(FUR_CARDS.read_text(encoding="utf-8"))
    x0, y0 = info["block"]
    B, nvar, (cw, ch), mg = info["size"], info["variants"], info["cell"], info["margin"]
    st = STRANDS
    ys, xs = np.mgrid[0:B, 0:B]
    ys, xs = ys.ravel(), xs.ravel()
    idx = (y0 + ys) * SIZE + x0 + xs
    cell = np.minimum(xs // cw, nvar - 1)
    u = ((xs % cw) + 0.5 - mg) / (cw - 2 * mg)
    v = (ys + 0.5 - mg) / (ch - 2 * mg)
    um, vm = (u - 0.5) * 2 * st["width"], v * st["length"]          # mm
    best = np.full(len(idx), np.inf)
    tone_s = np.zeros(len(idx))
    side = np.zeros(len(idx))
    rad = np.ones(len(idx))
    s_ = np.linspace(0, 1, 33)
    for c in range(nvar):
        sel = np.flatnonzero(cell == c)
        for k in range(st["count"]):
            r = [tl.hash01(st["seed"], c, k, q) for q in range(6)]
            ur = 0.08 + 0.84 * (k + 0.5 + 0.6 * (r[0] - 0.5)) / st["count"]
            vr = 0.10 * r[1]
            ve = st["ends"][0] + (st["ends"][1] - st["ends"][0]) * r[2]
            room = 0.5 * (1 - ve ** 1.5) ** 0.7
            ue = 0.5 + np.clip((ur - 0.5) * 0.55 + 0.12 * (r[3] - 0.5), -0.85 * room, 0.85 * room)
            uc = 0.6 * ur + 0.4 * ue + 0.16 * (r[4] - 0.5)
            pu = (1 - s_) ** 2 * ur + 2 * (1 - s_) * s_ * uc + s_ ** 2 * ue
            pv = (1 - s_) ** 2 * vr + 2 * (1 - s_) * s_ * (vr + ve) / 2 + s_ ** 2 * ve
            px, py = (pu - 0.5) * 2 * st["width"], pv * st["length"]
            dx = um[sel, None] - px[None]
            dy = vm[sel, None] - py[None]
            dist = np.hypot(dx, dy)
            j = dist.argmin(1)
            dmin = dist[np.arange(len(sel)), j]
            rr = st["root_r"] * (1 - s_[j]) ** 0.7 + st["tip_r"]
            q = dmin / rr
            win = q < best[sel] / 1.0
            win &= q < 1
            w_ = sel[win]
            best[w_] = q[win]
            tone_s[w_] = (st["tone"][0] + (st["tone"][1] - st["tone"][0]) * s_[j[win]]) * (0.95 + 0.1 * r[5])
            side[w_] = np.sign(dx[np.arange(len(sel)), j][win])
            rad[w_] = rr[win]
    inside = np.isfinite(best) & (best < 1)
    outline = np.abs(u - 0.5) < 0.5 * np.clip(1 - np.clip(v, 0, 1) ** 1.5, 0, 1) ** 0.7
    alpha = (inside & outline & (v >= 0) & (v <= 1)).astype(np.float32)
    nx_ = np.where(inside, side * st["tilt"] * np.clip(best, 0, 1), 0)
    nrm = np.stack([nx_, np.zeros_like(nx_), np.sqrt(np.clip(1 - nx_ ** 2, 0, 1))], 1).astype(np.float32)
    tone = np.where(inside, tone_s, st["tone"][0]).astype(np.float32)
    return dict(idx=idx.astype(np.int64), tone=tone * TONE["white"], nrm=nrm, alpha=alpha,
                info=dict(block=[x0, y0], size=B, covered=round(float(alpha.mean()), 3)))


def compose(d, ds, ex, hem_mm):
    t0 = time.time()
    rep = {"size": SIZE}
    idx = d["idx"].astype(np.int64)
    n = len(idx)
    P = d["P"].astype(np.float64)
    Pm = (P * 1000).astype(np.float32)
    N = d["N"].astype(np.float32)
    region, group = d["region"], d["group"]
    tpmm = np.array([TPM[g] for g in GROUPS], np.float32)[group]
    umm, vmm = (idx % SIZE) / tpmm, (idx // SIZE) / tpmm
    ao = tl.sample_ao(ex["ao"].astype(np.float32), idx, SIZE)
    inn = np.flatnonzero(region == R["petticoat"])
    ao[inn] = tl.sample_ao(ex["ao_in"].astype(np.float32), idx[inn], SIZE)
    H = np.zeros(n, np.float32)
    tone = np.ones(n, np.float32)
    rough = np.full(n, ROUGH["felt"], np.float32)
    metal = np.zeros(n, np.float32)
    alpha = np.ones(n, np.float32)
    dye = np.full(n, "Cloth_Secondary", object)

    def on(*names):
        return np.isin(region, [R[k] for k in names])

    def field(k, fill=1e3):
        dist, arc = np.full(n, fill, np.float32), np.zeros(n, np.float32)
        dist[ex[k + "_i"]], arc[ex[k + "_i"]] = ex[k + "_d"], ex[k + "_s"]
        return dist, arc

    # pink: one channel, the tones from the sheet's luminances
    t_pink = TONE["pink_poodle"]
    t_dots = t_pink * lum(SRGB["dots"]) / lum(SRGB["poodle"])
    t_top = min(0.98, t_pink * lum(SRGB["top"]) / lum(SRGB["poodle"]))
    rep["pink_tones"] = dict(poodle=t_pink, dots=round(t_dots, 3), top=round(t_top, 3),
                             top_wanted=round(t_pink * lum(SRGB["top"]) / lum(SRGB["poodle"]), 3))

    # ================================================================= the skirt: felt, dots, the appliqué, the leash, the lace
    sk = np.flatnonzero(on("skirt"))
    felt_h = scan(FELT["stem"], "Displacement", blur=2)
    felt_c = scan(FELT["stem"], "Color", blur=2)
    felt_amp = tl.tile_slope_amplitude(felt_h, FELT["tile"], FELT["tilt"])
    fh = at(felt_h, FELT["tile"], umm[sk], vmm[sk])
    fc = at(felt_c, FELT["tile"], umm[sk], vmm[sk])
    H[sk] += felt_amp * fh
    tone[sk] = TONE["felt_black"] * (1 + FELT["tone"] * np.clip(fc, -2.5, 2.5)) * (1 + 0.025 * tl.fbm(Pm[sk], 60.0, 2, 601))
    rough[sk] = ROUGH["felt"] + 0.02 * np.clip(fc, -2, 2)
    dots = ds["dots"][sk]
    tone[sk] = tone[sk] * (1 - dots) + t_dots * (1 + 0.5 * FELT["tone"] * np.clip(fc, -2.5, 2.5)) * dots
    dye[sk[dots > 0.5]] = "Cloth_Primary"
    rep["felt"] = dict(FELT, amplitude_mm_per_sd=round(float(felt_amp), 4))
    # the centre back seam (the grid column at x = 0): pressed open, a groove with the allowances a little proud either side
    cb_ = sk[(P[sk, 1] < 0) & (np.abs(Pm[sk, 0]) < 8)]
    xx = np.abs(Pm[cb_, 0])
    g = np.exp(-(xx / 0.6) ** 2)
    H[cb_] += (-0.30 * g + 0.12 * np.exp(-((xx - 3.0) / 1.4) ** 2)).astype(np.float32)
    tone[cb_] *= 1 - 0.18 * g

    part = ds["part"]
    psd = ds["poodle_sd"]
    pood = np.flatnonzero((part > 0) & on("skirt"))
    near_p = np.flatnonzero(on("skirt") & (psd < 8))
    # the felt: raised, its edge rounded, a shadow round it on the skirt
    a_ = APPLIQUE
    H[near_p] += a_["felt"] * tl.smoothstep(0.0, a_["edge"], -psd[near_p])
    out_ = near_p[psd[near_p] > 0]
    tone[out_] *= 1 - a_["rim"] * np.exp(-psd[out_] / a_["rim_mm"])
    fe = np.flatnonzero(part == 1)
    tone[fe] = t_pink * (1 + FELT["tone"] * np.clip(at(felt_c, FELT["tile"], umm[fe], vmm[fe]), -2.5, 2.5))
    tone[fe] *= 1 - 0.10 * (1 - tl.smoothstep(0.0, 1.4, -psd[fe]))           # the cut edge, a touch darker
    rough[fe] = ROUGH["felt"]
    dye[pood] = "Cloth_Primary"
    # the pile: the teddy at x1.6 in the poodle's own frame, domed up from the felt
    X, Y = ds["X"], ds["Y"]
    pl = np.flatnonzero((ds["pile_sd"] < 2.0) & on("skirt"))
    tdisp = scan(TEDDY["stem"], "disp", blur=1)
    tao = scan(TEDDY["stem"], "ao", blur=1)
    pile_tile = TEDDY["tile"] * PILE["scale"]
    pile_amp = tl.tile_slope_amplitude(tdisp, pile_tile, PILE["tilt"])
    inside = tl.smoothstep(0.0, PILE["rise"], -ds["pile_sd"][pl])
    td = at(tdisp, pile_tile, X[pl], Y[pl])
    H[pl] += PILE["lift"] * inside + pile_amp * td * tl.smoothstep(-1.0, 1.5, -ds["pile_sd"][pl])
    pp = np.flatnonzero(part == 2)
    ta = at(tao, pile_tile, X[pp], Y[pp])
    tone[pp] = t_pink * np.clip(1 + PILE["shade"] * 0.5 * np.clip(ta, -2, 1.5) / 1.5, 0.55, 1.0)
    rough[pp] = ROUGH["plush"]
    rep["pile"] = dict(PILE, tile_mm=round(pile_tile, 1), amplitude_mm_per_sd=round(float(pile_amp), 4))
    # the collar, nose, eye (black leather), studs and the eye's highlight
    for name, sd_, hh, ww in (("collar", "collar_sd", 0.7, 0.8), ("black", "black_sd", 0.6, 1.0), ("stud", "stud_sd", 0.8, 0.9)):
        k = np.flatnonzero((ds[sd_] < 1.0) & on("skirt"))
        q = np.clip(-ds[sd_][k] / ww, 0, 1)
        H[k] += hh * np.sqrt(np.clip(q * (2 - q), 0, 1)) if name == "stud" else hh * tl.smoothstep(0.0, 1.0, q)
    c_ = np.flatnonzero((part == 3) | (part == 4))
    tone[c_], rough[c_], dye[c_] = TONE["leather"], np.where(part[c_] == 4, ROUGH["black"], ROUGH["leather"]), "Leather_Primary"
    s_ = np.flatnonzero(part == 5)
    tone[s_], rough[s_], metal[s_], dye[s_] = TONE["stud"], ROUGH["stud"], 1.0, "Cloth_Tertiary"
    h_ = np.flatnonzero(part == 6)
    tone[h_], rough[h_], dye[h_] = TONE["highlight"], ROUGH["black"], "Cloth_Tertiary"
    m_ = np.flatnonzero(ds["mouth"] > 0)
    H[m_] -= 0.35 * ds["mouth"][m_]
    tone[m_] *= 1 - 0.45 * ds["mouth"][m_]
    # the leash: a twisted cord on the skirt (never over the poodle)
    lr = ds["leash_r"]
    lk = np.flatnonzero((lr < LEASH_W / 2 + 0.6) & (part == 0) & on("skirt"))
    q = np.clip(1 - (lr[lk] / (LEASH_W / 2)) ** 2, 0, 1)
    twist = np.cos(2 * np.pi * (ds["leash_along"][lk] / 3.0 + 0.35 * lr[lk] / LEASH_W))
    H[lk] += (1.3 * q ** 0.75 + 0.15 * twist * q).astype(np.float32)
    w = ds["leash"][lk]
    tone[lk] = tone[lk] * (1 - w) + t_pink * (0.88 + 0.12 * twist) * w
    tone[lk] *= 1 - 0.25 * np.exp(-np.maximum(lr[lk] - LEASH_W / 2, 0) / 0.6) * (1 - w)
    rough[lk] = np.where(w > 0.5, ROUGH["felt"] - 0.07, rough[lk])
    dye[lk[w > 0.5]] = "Cloth_Primary"

    # ================================================================= the petticoat (the skirt's inside): tulle
    pt = np.flatnonzero(on("petticoat"))
    net = np.cos(2 * np.pi * umm[pt] / LACE_["net"]) * np.cos(2 * np.pi * vmm[pt] / (LACE_["net"] * 0.866))
    H[pt] = 0.10 * net + 0.6 * tl.fbm(Pm[pt], 25.0, 2, 611)
    tone[pt] = TONE["white"] * (1 + 0.03 * net)
    rough[pt], dye[pt] = ROUGH["net"], "Cloth_Tertiary"

    # ================================================================= the lace: the hem's last LACE mm, outside and in
    hm, ha = ds["hem_mm"], ds["hem_arc_mm"]
    pitch = hem_mm / round(hem_mm / LACE_["pitch"])                    # whole lobes round the hem
    lc = np.flatnonzero(on("skirt", "petticoat") & (hm < LACE + 3))
    h, s = hm[lc], ha[lc]
    ph = (s / pitch) % 1.0 - 0.5                                       # -0.5..0.5 across a lobe
    edge = LACE_["depth"] * (1 - np.sqrt(np.clip(1 - (2 * ph) ** 2, 0, 1)))       # the scallop: 0 mid-lobe, depth at the cusps
    eye = np.hypot(ph * pitch, h - LACE_["eyelet_at"]) - LACE_["eyelet_r"]
    lace = h < LACE
    hole = (h < edge) | (eye < 0)
    alpha[lc] = np.where(lace & hole, 0.0, alpha[lc])
    cord = np.exp(-((h - edge - 1.1) / 0.6) ** 2) + np.exp(-(np.maximum(eye, 0) / 0.5) ** 2) * (eye > -0.2) \
        + np.exp(-((h - LACE_["cord_at"]) / 0.7) ** 2)
    leaf = np.exp(-(((ph * pitch) ** 2) / 6.0 + ((h - 17.5) ** 2) / 10.0))      # a raised petal above each eyelet
    netl = np.cos(2 * np.pi * s / 1.1) * np.cos(2 * np.pi * h / 0.95)
    lh = (LACE_["ring"] * np.clip(cord, 0, 1) + 0.30 * leaf + 0.05 * netl).astype(np.float32)
    outside = on("skirt")[lc]
    H[lc] = np.where(lace, lh, H[lc]) + np.where(outside, LACE_["felt_over"] * tl.smoothstep(LACE - 0.6, LACE + 0.8, h), 0.0).astype(np.float32)
    tone[lc] = np.where(lace, TONE["white"] * (1 + 0.04 * np.clip(cord, 0, 1) + 0.03 * leaf - 0.025 * (1 - netl)), tone[lc])
    rough[lc] = np.where(lace, ROUGH["lace"], rough[lc])
    dye[lc[lace]] = "Cloth_Tertiary"
    rep["lace"] = dict(LACE_, band_mm=LACE, lobes=int(round(hem_mm / LACE_["pitch"])), pitch_mm=round(pitch, 3))

    # ================================================================= the top: angora knit, seams, the sleeves' turned hems
    tp = np.flatnonzero(on("front", "back", "sleeve", "sleeve_in"))
    K = ANGORA
    wmm, rmm = K["wale"], K["row"]
    g_ = np.arange(int(round(40 * wmm / 0.1907))) * 0.1907
    gu, gv = np.meshgrid(g_, g_)
    grid = tl.v_stitches(gu.ravel() / wmm, gv.ravel() / rmm, wmm, rmm).reshape(gu.shape)
    mid, sdv = float(grid.mean()), float(grid.std())
    kamp = tl.tile_slope_amplitude((grid - mid) / sdv, len(g_) * 0.1907, K["tilt"])
    kn = ((tl.v_stitches(umm[tp] / wmm, vmm[tp] / rmm, wmm, rmm) - mid) / sdv).astype(np.float32)
    haze = tl.fibre_haze(umm[tp], vmm[tp], K["haze_cell"], K["haze_per_cell"], K["haze_len"], K["haze_w"], seed=623)
    H[tp] += kamp * kn + K["haze_h"] * haze
    tone[tp] = t_top * (1 + K["tone"] * np.clip(kn, -2.5, 2.5)) * (1 + K["haze_tone"] * haze) \
        * (1 + K["fuzz"] * tl.fbm(Pm[tp], 2.0, 2, 622)) * (1 + 0.010 * tl.fbm(Pm[tp], 40.0, 2, 621))
    tone[np.flatnonzero(on("sleeve_in"))] *= 0.95
    rough[tp], dye[tp] = ROUGH["angora"], "Cloth_Primary"
    for name in ("seam", "armhole"):
        dist, arc = field(name)
        k = tp[dist[tp] < 6]
        g = np.exp(-(dist[k] / 0.55) ** 2)
        H[k] += (-0.16 * g + 0.10 * np.exp(-((dist[k] - 2.6) / 1.4) ** 2)).astype(np.float32)
        tone[k] *= 1 - 0.06 * g
    dist, arc = field("fold")
    k = tp[(dist[tp] < 20) & on("sleeve")[tp]]
    H[k] += (0.18 * (1 - tl.smoothstep(9.5, 11.5, dist[k])) * tl.smoothstep(0.0, 1.2, dist[k])).astype(np.float32)   # the turned-up double layer
    t_, ho_ = tl.stitch(dist[k], arc[k], 8.5, 2.6, 0.5)
    H[k] += (0.06 * t_ - 0.05 * ho_).astype(np.float32)
    tone[k] *= 1 - 0.02 * t_ - 0.12 * ho_
    rep["knit"] = dict(K, amp_mm_per_sd=round(float(kamp), 4), haze_share=round(float((haze > 0.5).mean()), 3))

    # ================================================================= the collar: white long-pile faux fur
    cl = np.flatnonzero(on("collar"))
    cx, ca, period, info_c = collar_coords(d, cl)
    fh, fv, fc, fs = tl.fur_tufts(cx, ca, period, **{k: FUR[k] for k in ("across", "along", "length", "width", "bend", "rise",
                                                                       "dome", "fibres", "turn", "clump", "jitter", "seed")})
    H[cl] += fh + FUR["ridge"] * fs * fc
    lit = np.where(fv >= 0, FUR["shade"] + (1 - FUR["shade"]) * fv, 0)   # roots in the shade of the tufts over them, tips lit
    tone[cl] = TONE["white"] * (FUR["gap"] + (1 - FUR["gap"]) * fc * lit) * (1 + FUR["streak"] * fs * fc)
    rough[cl], dye[cl] = ROUGH["plush"] - 0.05 * fc * np.clip(fv, 0, 1), "Cloth_Tertiary"
    rep["fur"] = dict(FUR, coords=info_c, bare_share=round(float((fv < 0).mean()), 3), height_max_mm=round(float(fh.max()), 2))

    # ================================================================= the belt: black leather, stitched near both edges
    # Its island is laid out straight (stage 5), so the map's axes are along and across it. The badge's patch was moved out of it
    # at 4x the density (--badge): its texels go back to their place on the straight belt by the recorded move.
    bl = np.flatnonzero(on("band"))
    pxy = np.stack([idx[bl] % SIZE, idx[bl] // SIZE], 1).astype(np.float64) + 0.5
    mv = UV["badge"]
    patch = group[bl] == GROUPS.index("badge")
    pxy[patch] = (pxy[patch] - np.array(mv["to_centre_px"])) / mv["scale"] + np.array(mv["from_centre_px"])
    cen = pxy.mean(0)
    _, _, vt = np.linalg.svd(pxy - cen, full_matrices=False)
    t_b = float(TPM["belt"])
    along, across = (pxy - cen) @ vt[0] / t_b, (pxy - cen) @ vt[1] / t_b
    cy = float(P[bl, 1].mean())
    rad = np.stack([P[bl, 0], P[bl, 1] - cy, np.zeros(len(bl))], 1)
    rad /= np.linalg.norm(rad, axis=1, keepdims=True)
    outer = np.einsum("ij,ij->i", N[bl], rad) > 0.85
    a0, a1 = np.percentile(across[outer], [0.5, 99.5])
    lth = scan(LEATHER["stem"], "disp", blur=1)
    lamp = tl.tile_slope_amplitude(lth, LEATHER["tile"], LEATHER["tilt"])
    H[bl] += lamp * at(lth, LEATHER["tile"], along, across)
    tone[bl] = TONE["leather"] * (1 + 0.02 * tl.fbm(Pm[bl], 30.0, 2, 631))
    rough[bl], dye[bl] = ROUGH["leather"], "Leather_Primary"
    for edge_ in (a0, a1):
        dd = np.abs(across - edge_)
        t_, ho_ = tl.stitch(np.where(outer, dd, 99.0), along, 3.5, 3.4, 0.9)
        H[bl] += (0.07 * t_ - 0.06 * ho_ - 0.05 * np.exp(-((dd - 3.5) / 0.7) ** 2) * outer).astype(np.float32)
        tone[bl] *= 1 + 0.25 * t_ - 0.15 * ho_
        tone[bl] *= 1 + 0.10 * np.exp(-(dd / 0.8) ** 2) * outer                 # burnished edges
    # the maker's badge, pressed into the back middle, black on black (shared/badge/README.md): sunk, matte, a touch darker
    pb = np.flatnonzero(patch)
    back_mid = pb[np.abs(P[bl[pb], 0]) < 0.001]
    rd = np.corrcoef(along[pb], -P[bl[pb], 0])[0, 1]                # reading towards -x at the back: the workbench is mirror-handed
    upc = np.corrcoef(across[pb], P[bl[pb], 2])[0, 1]
    X = np.sign(rd) * (along[pb] - along[back_mid].mean())
    Y = np.sign(upc) * (across[pb] - 0.5 * (a0 + a1))
    ink, deep, _ = tl.decal(BADGE_ART, BADGE_PX, X, Y)
    k = bl[pb]
    H[k] -= (BADGE_["press"] * deep).astype(np.float32)
    rough[k] += BADGE_["rough"] * ink
    tone[k] *= 1 - BADGE_["darker"] * ink
    rep["badge"] = dict(BADGE_, texels=len(pb), reading_corr=round(float(abs(rd)), 3), up_corr=round(float(abs(upc)), 3),
                        letters_texels=int((ink > 0.5).sum()), px_per_mm=round(float(TPM["badge"]), 2))
    tip = np.flatnonzero(on("tip"))
    H[tip] += lamp * at(lth, LEATHER["tile"], umm[tip], vmm[tip])
    tone[tip], rough[tip], dye[tip] = TONE["leather"], ROUGH["leather"], "Leather_Primary"
    rep["belt"] = dict(LEATHER, amplitude_mm_per_sd=round(float(lamp), 4), outer_face_mm=[round(float(a0), 1), round(float(a1), 1)],
                       length_mm=round(float(along.max() - along.min()), 1))

    # ================================================================= the buckle: black metal
    bk = np.flatnonzero(on("frame", "prong"))
    tone[bk] = TONE["metal"] * (1 + 0.05 * tl.fbm(Pm[bk], 6.0, 2, 641))
    rough[bk], metal[bk], dye[bk] = ROUGH["metal"] + 0.04 * tl.fbm(Pm[bk], 3.0, 2, 642), 0.7, "Metal_Primary"

    # ================================================================= the bloomers: black cotton, the skirt's dye
    # White (Cloth_Tertiary, with the lace) until 2026-11-27: in crouches they come through the skirt (the user's screenshot),
    # and the bare thigh under them by as much, so the user picked "Black bloomers": a poke takes the skirt's colour and dye.
    bm = np.flatnonzero(on("bloomers", "bloomers_edge"))
    ch = scan(COTTON["stem"], "disp", blur=1)
    camp2 = tl.tile_slope_amplitude(ch, COTTON["tile"], COTTON["tilt"])
    H[bm] += camp2 * at(ch, COTTON["tile"], umm[bm], vmm[bm])
    tone[bm], rough[bm], dye[bm] = TONE["felt_black"] * (1 + 0.01 * tl.fbm(Pm[bm], 30.0, 2, 651)), ROUGH["cotton"], "Cloth_Secondary"

    # ================================================================= the scarf: black silk, pink dots, soft folds from the knot
    sc = np.flatnonzero(on("scarf_band", "scarf_knot", "scarf_end_r", "scarf_end_l"))
    if len(sc):
        sp, rad = SCARF["spacing"], SCARF["dot_d"] / 2
        a_ = (umm[sc] + vmm[sc]) / math.sqrt(2)              # the lattice turned 45 degrees, in mm of the laid-out cloth
        b_ = (umm[sc] - vmm[sc]) / math.sqrt(2)
        dd = np.hypot(a_ - sp * np.round(a_ / sp), b_ - sp * np.round(b_ / sp))
        sdots = tl.smoothstep(rad + SCARF["soft"], rad - SCARF["soft"], dd).astype(np.float32)
        knot = Pm[on("scarf_knot")].mean(0)
        rel = Pm[sc] - knot                                  # turned a quarter about y: fan_folds' angle wraps along -x, which
        turned = np.stack([-rel[:, 2], rel[:, 1], rel[:, 0]], 1) + knot   # would run along her right band; turned, it points up
        fold = tl.fan_folds(turned, knot, (0.0, 1.0, 0.0), SCARF["fold_depth"], spacing=SCARF["fold_spacing"], r0=SCARF["fold_r0"],
                            bend=0.0, length=SCARF["fold_len"], start=SCARF["fold_start"], warp=2.0, seed=SCARF["seed"])
        reach = tl.smoothstep(*SCARF["fold_reach"], np.linalg.norm(Pm[sc] - knot, axis=1)).astype(np.float32)
        fold = fold * reach
        bd = region[sc] == R["scarf_band"]                   # creases along the band, where the knot's folds fade
        crease = np.zeros(len(sc), np.float32)
        crease[bd] = tl.drape_wrinkles(Pm[sc[bd]], SATIN["crease"], along=SATIN["crease_along"], across=SATIN["crease_across"],
                                       warp=12.0, warp_scale=60.0, seed=SATIN["seed"]) * (1 - reach[bd])
        sat_h = scan(SATIN["stem"], "disp", blur=0)
        sat_r = scan(SATIN["stem"], "rough", blur=0)
        sat_c = scan(SATIN["stem"], "diff", blur=0)
        sat_amp = tl.tile_slope_amplitude(sat_h, SATIN["tile"], SATIN["tilt"])
        grain = sat_amp * at(sat_h, SATIN["tile"], umm[sc], vmm[sc])
        H[sc] += fold + crease + grain
        base = TONE["felt_black"] * (1 - sdots) + t_dots * sdots
        tone[sc] = (base * (1 + 0.02 * tl.fbm(Pm[sc], 20.0, 2, 662)) * (1 + 0.10 * (fold + crease) / SCARF["fold_depth"])
                    * (1 + SATIN["tone"] * np.clip(at(sat_c, SATIN["tile"], umm[sc], vmm[sc]), -2.5, 2.5)))
        rough[sc] = np.clip(SCARF["rough"] + 0.03 * tl.fbm(Pm[sc], 15.0, 2, 663)
                            + SATIN["rough"] * np.clip(at(sat_r, SATIN["tile"], umm[sc], vmm[sc]), -2.5, 2.5), 0.0, 0.98)
        del sat_h, sat_r, sat_c
        dye[sc] = np.where(sdots > 0.5, "Cloth_Primary", "Cloth_Secondary")
        rep["scarf"] = dict(SCARF, knot_mm=[round(float(c), 1) for c in knot], texels=len(sc), dot_share=round(float((sdots > 0.5).mean()), 3),
                            fold_mm=[round(float(fold.min()), 2), round(float(fold.max()), 2)], px_per_mm=round(float(TPM["scarf"]), 3),
                            fold_rms_mm={k: round(float(np.sqrt((fold[region[sc] == R[k]] ** 2).mean())), 3)
                                         for k in ("scarf_band", "scarf_knot", "scarf_end_r", "scarf_end_l")},
                            satin=dict(SATIN, amplitude_mm_per_sd=round(float(sat_amp), 4),
                                       grain_rms_mm=round(float(np.sqrt((grain ** 2).mean())), 4),
                                       crease_rms_mm_band=round(float(np.sqrt((crease[bd] ** 2).mean())), 3),
                                       rough_p5_p95=[round(float(np.percentile(rough[sc], q)), 3) for q in (5, 95)]))

    # ================================================================= shadow, normals, dyes, maps
    st = tl.height_steps(SIZE, idx, H, P)
    names = {v: k_ for k_, v in R.items()}
    rep["height_steps"] = {names[int(r_)]: int((region[st] == r_).sum()) for r_ in np.unique(region[st])}
    tone = np.clip(tone * (1 - 0.55 * (1 - ao)), 0.02, 1).astype(np.float32)
    rough = np.clip(rough, 0.08, 1).astype(np.float32)
    tl.check_finite(height=H, tone=tone, roughness=rough)
    nrm = tl.height_to_normal(SIZE, idx, H, P, 1 / (tpmm * 1000))
    tilt = tl.tilt_degrees(nrm)
    rep["nm_tilt_deg"] = {k_: round(float(tilt[region == v].mean()), 2) for k_, v in R.items() if (region == v).any()}
    rep["nm_tilt_deg"]["poodle_pile"] = round(float(tilt[part == 2].mean()), 2)
    # defaults from the linear means (the Y2K way): pink from the poodle's felt, the others from all their texels that show
    seen = (ao > 0.7) & (alpha > 0.5) & ~on("petticoat", "sleeve_in")
    colours = {}
    for name, target in TARGET.items():
        sel = seen & (dye == name)
        if name == "Cloth_Primary":
            sel = sel & (part == 1)
        mean = float(tone[sel].mean())
        colours[name] = [round(float(v), 4) for v in np.clip(tl.lin(np.array(target)) / (mean * tl.cone_weight(tl.CONES[name])), 0, 1)]
        rep.setdefault("dye_solve", {})[name] = dict(texels=int((dye == name).sum()), tone_mean=round(mean, 3), target_srgb=list(target))
    rep["colours_linear"] = colours
    rep["clear_share"] = {k_: round(float((alpha[region == v] < 0.5).mean()), 4) for k_, v in R.items() if (region == v).any()}
    sp = fur_sprites()                       # the collar's fur cards: their sprites join the atlas as one more island
    if sp is not None:
        if np.isin(sp["idx"], idx).any():
            raise RuntimeError("the fur sprites' block overlaps an island; rerun tools/create_sock_hop_collar_fur.py")
        m_ = len(sp["idx"])
        idx = np.concatenate([idx, sp["idx"]])
        tone = np.concatenate([tone, sp["tone"]])
        nrm = np.concatenate([nrm, sp["nrm"]])
        rough = np.concatenate([rough, np.full(m_, ROUGH["plush"], np.float32)])
        metal = np.concatenate([metal, np.zeros(m_, np.float32)])
        dye = np.concatenate([dye, np.full(m_, "Cloth_Tertiary", object)])
        alpha = np.concatenate([alpha, sp["alpha"]])
        rep["fur_sprites"] = sp["info"]
    atlas = tl.Atlas(SIZE, idx, 24)
    block = 160 * SIZE // 4096
    clear = atlas.clear_block(block) or tl.free_block(SIZE, idx, block, 24)
    if clear is None:
        raise RuntimeError(f"no free {block} px block for the cut-out shader's see-through area")
    rep["clear_block_px"] = dict(x=clear[0], y_from_bottom=clear[1], size=block)
    maps = tl.encode_maps(atlas, tone, nrm, rough, metal, dye, clear, "Cloth_Secondary", block, alpha=alpha)
    preview = tl.preview_maps(atlas, tone, nrm, dye, colours, alpha=alpha, as_built=True)
    preview["pm"] = maps["PM"]
    log(f"composed in {time.time() - t0:.0f} s, tilt {json.dumps(rep['nm_tilt_deg'])}, steps {rep['height_steps']}")
    return maps, preview, colours, rep


def main():
    if "poodle-only" in OPTS:                                   # the flat drawing alone, quickly
        folder = OUT or CACHE
        folder.mkdir(parents=True, exist_ok=True)
        poodle_sheet(folder / "poodle_flat.png")
        log("poodle", folder / "poodle_flat.png")
        return
    d = load_bake()
    if "bake-only" in OPTS:
        load_extra(d)
        return
    ds, info = design(d)
    folder = OUT or CACHE
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "design-info.json").write_text(json.dumps(info, indent=1) + "\n", encoding="utf-8")
    if "design" in OPTS:
        tl.write_png(folder / "preview_design.png", preview_design(d, ds))
        poodle_sheet(folder / "poodle_flat.png")
        log("design preview", folder / "preview_design.png")
        return
    ex = load_extra(d)
    maps, preview, colours, rep = compose(d, ds, ex, info["hem_mm"])
    rep["design"] = info
    for kind, arr in preview.items():
        tl.write_png(folder / f"preview_{kind}.png", arr)
    textures = OUT or PROJECT / "art/textures"
    for kind, arr in maps.items():
        tl.write_png(textures / f"{kind}.png", arr)
    mpath = OUT / "material.json" if OUT else PROJECT / "art/material.json"
    material = json.loads((PROJECT / "art/material.json").read_text(encoding="utf-8"))
    material["shader"] = "CHAR_BASE_AlphaTest"                 # one-sided: the petticoat is the skirt's faces wound inward (stage 3)
    material["colors"] = colours
    mpath.write_text(json.dumps(material, indent=2) + "\n", encoding="utf-8")
    (OUT / "texture-report.json" if OUT else REVIEW / "stage6-texture-report.json").write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8")
    log("report", json.dumps({k: rep[k] for k in ("colours_linear", "clear_share", "height_steps")}))


if __name__ == "__main__":
    main()
