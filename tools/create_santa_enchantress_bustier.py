"""Santa's Enchantress bustier (SE_Bustier; HUM_F, camp clothes item projects/santa-enchantress-clothes). Stage 3.

Route (pieces.json bustier_body): our Derethee corset (tools/create_dorothy_corset.py, passed in game), copied: the same
chart round the bust, radial shell relaxed as a taut membrane (it bridges the cleavage and the spine), moulded cups
with the underbust seam row held in the fold, piped neckline and hem, left half mirrored. Changed for this outfit:
- heights from the reference pack (front-readings.md, cm above the sole + SOLE): the top edge 15 mm under the fur's top
  (the fur band is 30 mm, half above the edge): a V at the centre front at 138.6 cm, sweetheart peaks over the cups at
  145.2; under the arm 139.0 and across the back 138.2 [mine: the painted 146.7 at the sides is above the armpit,
  about 141, where a strapless top would cut the arms]; the hem a point at 117.5 at the centre front, 118.5 at the
  panel seams, 120.2 at the sides and level round the back;
- the busk becomes the modesty panel behind the 10 mm centre-front gap (BUSK_HALF 5 mm; the gap's edges, the zip line
  and the frogs' anchors are painted or modelled on it later);
- no cup cords (the cup seams are painted, pieces.json bustier_surface) and no side lace;
- objects SE_Bustier in SE_ClothesItem, material SE_Clothes, SE_Region: cups 60, centre 61, side front 62, side and
  back 63, centre-front panel 64, piping 65, facings 66.

  tools\\bin\\blender.cmd --background reference/game/workbench/santa-enchantress.blend --python-exit-code 1
      --python tools/create_santa_enchantress_bustier.py -- [--save]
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

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
LANDMARKS = next((a.split("=", 1)[1] for a in ARGS if a.startswith("--landmarks=")), None)
BODY = next((a.split("=", 1)[1] for a in ARGS if a.startswith("--body=")), "HUM_F")
MAP = next((a.split("=", 1)[1] for a in ARGS if a.startswith("--map=")), None)
KEEP_MESH = "--keep-mesh" in ARGS
# --scale=<f>: the trim's sizes on another body (the gnome's option b, 2026-11-21: each part shrinks evenly by as much
# as the body round it, one scale per piece). The busk, the piping bead and its facing, the cup cords and the lace's
# drop scale; offsets and gaps don't, nor the lace's gathers along the hem. Default 1: Body Types 1 and 3 unchanged.
SCALE = float(next((a.split("=", 1)[1] for a in ARGS if a.startswith("--scale=")), 1.0))
# --neck-by-breast: the six front neckline keys follow this body's nipple, not the midline heights: they move by its
# height against H(1.390), HUM_F's nipple height. The gnome keeps the midline heights (25 mm over her nipple;
# gnome-plan.md §11). On the halfling they leave the top edge 6 mm over hers, under the cover test's 8 mm, so she
# takes this (halfling-plan.md §12) [2026-11-22].
NECK_BY_BREAST = "--neck-by-breast" in ARGS
MM = 0.001
T0 = time.time()

# --- the body: HUM_F heights -> this body's ---------------------------------------------------------
if BODY == "HUM_F":
    def H(z):
        return z

    def land(p):
        return Vector(p)
else:
    if not MAP:
        raise SystemExit(f"--body={BODY} needs --map=<HUM_F -> {BODY} vertex map>")
    _m = np.load(ROOT / MAP)
    _tb = lambda p: np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1)        # glTF (Y up) -> Blender
    _MA, _MB, _MT = _tb(_m["pos_a"]), _tb(_m["pos_b"]), _m["tris"]
    _ta = BVHTree.FromPolygons([Vector(p) for p in _MA], [tuple(map(int, t)) for t in _MT], all_triangles=True)

    def land(p):
        """A HUM_F skin point on this body: the same spot of the shared base mesh."""
        loc, _, f, _ = _ta.find_nearest(Vector(p))
        a, b, c = (_MA[i] for i in _MT[f])
        v0, v1, v2 = b - a, c - a, np.array(loc) - a
        d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1
        den = d00 * d11 - d01 * d01
        v, w = (d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den
        return Vector((1 - v - w) * _MB[_MT[f][0]] + v * _MB[_MT[f][1]] + w * _MB[_MT[f][2]])

    def _hum_f_skin(o, d):
        return _ta.ray_cast(Vector(o), Vector(d))[0]

    # Heights down the front midline: the sternum and belly, where the map is smooth (HUM_F 1.24 -> HUM_FS 1.323,
    # 1.32 -> 1.424, 1.40 -> 1.532; 2026-11-20). The breast is not: its inner half moves out by up to 40 mm.
    H = ml.pchip([(z, land(_hum_f_skin((0.0, 0.5, z), (0, -1, 0))).z) for z in np.arange(1.16, 1.501, 0.02)])

    def _hum_f_side(z):
        """HUM_F's torso side at height z: the outermost point of its section inside the arms."""
        e = np.unique(np.sort(np.concatenate([_MT[:, [0, 1]], _MT[:, [1, 2]], _MT[:, [0, 2]]]), axis=1), axis=0)
        a, b = _MA[e[:, 0]], _MA[e[:, 1]]
        m = (a[:, 2] - z) * (b[:, 2] - z) < 0
        p = a[m] + (b[m] - a[m]) * ((z - a[m, 2]) / (b[m, 2] - a[m, 2]))[:, None]
        p = p[(p[:, 0] > 0) & (p[:, 0] < 0.16)]
        return p[np.argmax(p[:, 0])]

# --- shell ----------------------------------------------------------------------------------------
# Torso sections stop short of the arms: HUM_F's inner arm x >= 0.174 below z 1.40 [v1]; HUM_FS's torso reaches
# 0.189 and its arm starts at 0.228 at z 1.53, the corset's side top (gap 0.184-0.257 at 1.51) [2026-11-20]; GNO_F's
# torso reaches 0.131-0.136 at z 0.885-0.910 and its arm starts at 0.196 there, 0.152 at 0.910 (H(1.41), the top of
# the cover test) [2026-11-21]; HFL_F's torso reaches 0.122-0.144 at z 0.775-0.898 and its arm starts at 0.165 at
# 0.898, 0.159 at 0.901 (torso 0.150); from 0.903 her armpit joins the section, just under H(1.41) = 0.909, so her
# limit is the middle of that gap [2026-11-22]; DWR_F's torso reaches 0.155-0.182 at z 0.950-1.007 and her arm
# starts at 0.289 -> 0.191 there; from 1.009 her armpit joins, under H(1.40) = 1.018: the middle of the last gap
# [2026-11-23, dwarf-plan.md §14]; HRC_F's torso reaches 0.191-0.197 at z 1.50-1.53 and her arm starts at 0.272 -> 0.234
# there; from 1.54 her armpit joins: the middle of the last gap [2026-11-23, halforc-plan.md §14].
XLIM = {"HUM_F": 0.16, "HUM_FS": 0.205, "GNO_F": 0.145, "HFL_F": 0.155, "DWR_F": 0.186, "HRC_F": 0.215}[BODY]
Z_REF = H(1.37)          # columns are spaced along the bust's section [v1]
NH = 48                 # columns per half, front centre .. back centre
FRONT_WEIGHT = 0.5       # columns 1.5x as dense at the front as on average, 0.5x at the back [mine]
BUSK_HALF = 5 * MM * SCALE    # the 10 mm centre-front gap [pieces.json bustier_body]
ROWS_UPPER = 12          # neckline .. underbust seam row (intervals): about 6 mm on the cups
ROWS_LOWER = 12          # underbust seam row .. hem
OFF = 4.0 * MM           # the band [v1]
CUP_OFF = 5.0 * MM       # moulded cups stand a little prouder [mine]
TOP_OFF, TOP_MAX = 5.0 * MM, 6.5 * MM     # the neckline sits on the breast, not gaping [v1]
HEM_OFF, HEM_MAX = 5.0 * MM, 6.5 * MM     # the boned hem hugs the waist, with room for the lace [v1]
UB_OFF = 5.0 * MM        # the underbust seam, held into the fold [v1]
UB_DROP = 6.0 * MM       # ... just under it, on the ribs [v1]
ITERS = 900              # 1.7x v1's density per axis needs ~3x its 300 steps (the shorts' lesson)
LAM = 0.5
TURN_THICK, TURN_DEPTH = 1.5 * MM, 8 * MM * SCALE
BEAD_R = 1.15 * MM * SCALE    # piping bead: the photo's neckline edge reads about 2 mm thick [prelim]
CORD_R, CORD_SIDES, CORD_STEP, CORD_GAP = 0.9 * MM * SCALE, 6, 4.5 * MM, 0.3 * MM   # the cups' U-seam channel
PX = 0.556 * MM          # photo pixel -> height (see the docstring)


PX_CUP = 0.71 * MM       # ... and above the underbust: the solve's body-width scale (2026-11-18) [photo]
Y_UB = 657               # the photo's underbust seam at the panel seams, where the two scales meet [photo]


def photo_zf(y):
    """HUM_F height of a photo row, by the two anchors (underbust y 655 -> 1.315, hem point y 790 -> 1.240)."""
    return 1.240 + (790 - y) * PX


def photo_z(y):
    """Height of a photo row on this body."""
    return H(photo_zf(y))


def photo_z_cup(y):
    """Height of a photo row on the cups (above the underbust seam), continuous with photo_z there."""
    return H(photo_zf(Y_UB) + (Y_UB - y) * PX_CUP)


# --- lace -----------------------------------------------------------------------------------------
LACE_PAST_SIDE = 0.05    # the lace runs this far (arc length) past the side seam, under the vest [v1]
LACE_LEN_SIDE = 36 * MM * SCALE   # showing under the hem at the side: photo hem y 712, lace bottom y 777 [photo]
LACE_LEN_SEAM = 12 * MM * SCALE   # where it starts at the panel seam [photo, tapering in]
LACE_TAPER = 12 * MM
LACE_UP, LACE_PAST = 6 * MM * SCALE, 4.5 * MM * SCALE   # hidden top inside the hem; first visible ring past the bead
LACE_ROWS = (0.3, 0.6, 1.0)
# Flutes in and out of the lace's mean surface (2026-11-19; until 1.0.0.5 an outward-only ruffle up to 2.6 mm):
# the edge ring, then the rows. A strip gathered to ~1.3x in flutes every 18 mm has an amplitude of about
# 18/pi * sqrt(0.3) = 3.1 mm (the shorts' frill has the derivation). Troughs stay LACE_MIN off the skin and
# LACE_UNDER_GAP off the shorts and belt where the lace hangs over them [3.1 from that physics, taper mine].
LACE_FLUTE = (0.4 * MM, 1.4 * MM, 2.4 * MM, 3.1 * MM)
LACE_FLUTE_VARY = 0.2
LACE_UNDER_GAP = 1.0 * MM
LACE_FLARE = 3.0 * MM
LACE_WAVE = 18 * MM      # a gather about every 1.8 cm [plan: lace gathers]
LACE_MIN = 2.5 * MM      # nearest the skin where it shows
LACE_MIN_HIDDEN = 1.8 * MM   # its hidden top, 1.7 mm under the hem facing

REGION = dict(cup=60, centre=61, side_front=62, side_back=63, busk=64, piping=65, facing=66, cord=67)

body = bpy.data.objects[f"{BODY}_NKD_Body_A_Mesh"]
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
BV, BF = ml.world_mesh(body, triangles=True)
bvh = BVHTree.FromPolygons(BV, BF, all_triangles=True)
BVN = np.array([tuple(v) for v in BV])
SECTIONS = ml.BodySections(body)


def archive_v1(name):
    obj = bpy.data.objects.get(name)
    if obj is None or obj.get("dor_v2"):
        return False
    coll = bpy.data.collections.get("DOR_Garment_v1") or bpy.data.collections.new("DOR_Garment_v1")
    if coll.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(coll)
    mw = obj.matrix_world.copy()
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    coll.objects.link(obj)
    for m in [m for m in obj.modifiers if m.type == "ARMATURE"]:
        obj.modifiers.remove(m)
    obj.parent = None
    obj.matrix_world = mw
    obj.name = obj.data.name = "v1_" + name
    obj.hide_render = obj.hide_viewport = True
    return True


archived = []

# --keep-mesh: the corset and lace in the file fix the cords' stations and the lace's columns (on another body
# the lengths they come from differ, and the mesh must not).
CORD_STATIONS = LACE_M = None
if KEEP_MESH:
    _c = bpy.data.objects["DOR_Corset"].data
    _tags = [d.value for d in _c.attributes["DOR_Region"].data]
    _cv = {v for p, t in zip(_c.polygons, _tags) if t == REGION["cord"] for v in p.vertices}
    CORD_STATIONS = (len(_cv) // 2 - 2) // CORD_SIDES       # ml.tube: stations x sides + 2 tips, per cup
    LACE_M = len(bpy.data.objects["DOR_CorsetLace"].data.vertices) // 2 // (2 + len(LACE_ROWS))

_hulls = {}


def hull_at(z):
    key = round(z, 3)
    if key not in _hulls:
        hull = SECTIONS.hull(key, XLIM)
        _hulls[key] = (hull, ml.poly_centroid(hull)[1])
    return _hulls[key]


def torso_axis(z):
    return Vector((0.0, hull_at(z)[1], z))


def skin(origin, d, maxd=0.4):
    hit = bvh.ray_cast(origin, d, maxd)
    if hit[0] is None:
        raise RuntimeError(f"no skin from {tuple(round(c, 3) for c in origin)} toward {tuple(round(c, 2) for c in d)}")
    return hit[0], hit[3]


# =============================================================================== chart: s round the bust
# Arc length s from the front centre round the left side to the back centre, on the bust's hull at Z_REF.
# A column keeps one angle psi about the torso axis at every height; s is only its name on the chart.
ref_hull, ref_y = hull_at(Z_REF)
trace_psi = np.linspace(math.pi, 0.0, 1441)
trace = [Vector((0.0, ref_y, 0.0)) + ml.pdir(p) * ml.ray_poly((0.0, ref_y), tuple(ml.pdir(p))[:2], ref_hull)
         for p in trace_psi]
arc = np.concatenate([[0.0], np.cumsum([(b - a).length for a, b in zip(trace, trace[1:])])])
S_BACK = float(arc[-1])
S_SIDE = float(np.interp(math.pi / 2, trace_psi[::-1], arc[::-1]))


def psi_of_s(s):
    return float(np.interp(s, arc, trace_psi))


def s_of_psi(psi):
    a = abs(math.remainder(psi, math.tau))
    return float(np.interp(a, trace_psi[::-1], arc[::-1]))


def s_at_x(x, z):
    """Chart position of the front point at height z whose x (front view) is x: the hull ray crossing x."""
    hull, ay = hull_at(z)
    lo, hi = math.pi / 2, math.pi            # psi 90 (side) .. 180 (front centre): x falls monotonically
    for _ in range(50):
        mid = (lo + hi) / 2
        d = ml.pdir(mid)
        px = d.x * ml.ray_poly((0.0, ay), (d.x, d.y), hull)
        lo, hi = (mid, hi) if px > x else (lo, mid)
    return s_of_psi((lo + hi) / 2)


def x_max(z):
    return max(p[0] for p in hull_at(z)[0])


# Feature positions: photo x fractions of the half-width at their height (photo centre x 372.5; half-width
# 142 px at the bust, 140 at the underbust, 127 at the hem sides), placed on HUM_F's front view.
S_GORE_TOP = BUSK_HALF + 4 * MM                         # the cup meets the neckline 4 mm out from the busk edge
# The cup's inner seam: a straight diagonal from the gore top (photo +-10 px at y 580) out and down, read on
# a 6x crop: (352, 603) (342, 620) (330, 637) on the image left, (393, 600) (403, 620) (417, 640) on the
# right. Extended, both lines meet the underbust level (y 655) at +-53.5 px: 0.38 of the half-width. The seam
# turns onto the underbust in a rounded corner (+-45 px at y 640 to +-65 px at y 652) [photo, 2026-11-18].
S_K = s_at_x(0.38 * x_max(H(1.315)), H(1.315))         # the corner, where the two straight seams would meet
K_ROUND = 0.3                                          # the rounded turn: the last 30 % of the diagonal ...
S_I = S_K + K_ROUND * (S_K - S_GORE_TOP)               # ... and as far again along the underbust
NIPPLE = land((0.089, 0.157, 1.390))   # HUM_F's nipple: a 2.7 mm bump on the flat front of the breast (its most
S_APEX = s_at_x(NIPPLE.x, NIPPLE.z)    # forward point, 0.065 at 1.369, isn't it); HUM_FS (0.123, 0.176, 1.526)
S_PANEL_UB = s_at_x(0.52 * x_max(H(1.317)), H(1.317))  # panel seam at the underbust: 73/140 [photo]
S_PANEL_HEM = s_at_x(0.59 * x_max(H(1.271)), H(1.271))  # ... and at the hem: 75/127 [photo]
S_DIAG_HEM = s_at_x(0.80 * x_max(H(1.283)), H(1.283))  # the diagonal seam meets the hem: 101/127 [photo]
S_CUP_OUT = S_SIDE                                    # the cups end at the side seam (photo: the silhouette)

# Neckline: the notch at the busk (photo y 580-585), the cup's inner edge rising steeply, then nearly level
# from 0.55 of the half-width out to 0.8 (y 520-532), then (unseen) under the arm and across the back.
SOLE = -0.00676


def cm(v):
    return SOLE + v / 100


Z_NECK_V, Z_NECK_PEAK = cm(138.6), cm(145.2)       # [pack: fur V bottom 137.1, fur top 146.7, the fur 30 mm]
Z_NECK_SIDE = cm(137.6)  # under the arm [mine, see the docstring]
Z_NECK_BACK = cm(138.2)  # level across the back [mine]
Z_BACK_HEM = cm(120.2)   # level round the back [pack: the hem at the sides]


def neck_key(frac, z):
    return s_at_x(frac * x_max(z), z), z


NECK_KEYS = [(0.0, Z_NECK_V), (BUSK_HALF, Z_NECK_V),
             neck_key(0.20, cm(141.6)), neck_key(0.39, cm(144.2)), neck_key(0.55, Z_NECK_PEAK), neck_key(0.70, cm(144.0)),
             ((neck_key(0.70, cm(144.0))[0] + S_SIDE) / 2, cm(140.2)),      # a smooth scoop from the cup down to the side
             (S_SIDE, Z_NECK_SIDE), (S_BACK, Z_NECK_BACK)]                   # (review 1: a square step bunched the fur)
z_top = ml.pchip(NECK_KEYS + [(2 * S_BACK - S_SIDE, Z_NECK_SIDE)])

# Hem: a straight V from the point to the panel seams, then rising gently to the sides, level round the back
Z_POINT, Z_PANEL_HEM, Z_SIDE_HEM = cm(117.5), cm(118.5), cm(120.2)


def z_bot(s):
    if s <= S_PANEL_HEM:
        return Z_POINT + (Z_PANEL_HEM - Z_POINT) * s / S_PANEL_HEM
    if s <= S_SIDE:
        return Z_PANEL_HEM + (Z_SIDE_HEM - Z_PANEL_HEM) * (s - S_PANEL_HEM) / (S_SIDE - S_PANEL_HEM)
    t = (s - S_SIDE) / (S_BACK - S_SIDE)
    return Z_SIDE_HEM + (Z_BACK_HEM - Z_SIDE_HEM) * (1 - math.cos(math.pi * t)) / 2


# =============================================================================== underbust
def radial(psi, z):
    return skin(torso_axis(z), ml.pdir(psi))[1]


def crease(psi):
    """(fold height, weight) under the breast along this column: the first height where the skin leaves the
    ribcage's slope by 2 mm. Weight 0 where there is no breast (side, cleavage, back) [v1]."""
    z27, z29 = H(1.27), H(1.29)
    r27, r29 = radial(psi, z27), radial(psi, z29)
    slope = (r29 - r27) / (z29 - z27)
    bulge = max(radial(psi, z) for z in np.arange(H(1.33), H(1.401), 0.005)) - r29
    w = min(1.0, max(0.0, (bulge - 0.012) / 0.012))
    if w == 0.0:
        return None, 0.0
    for z in np.arange(z29, H(1.36), 0.0025):
        if radial(psi, z) - (r29 + slope * (z - z29)) > 0.002:
            return z - 0.00125, w
    return None, 0.0


# The U seam's photo heights (y 650 at the inner branch's foot, 655 under the cup, 646 at the side), each
# kept at or under HUM_F's own fold minus UB_DROP where there is a breast, so the cup covers its underside.
U_KEYS = ml.pchip([(S_I, photo_z(650)), (S_APEX, photo_z(655)), (S_SIDE, photo_z(646))])


def z_ub(s):
    return U_KEYS(min(max(s, S_I), S_SIDE))


def inner_branch(n=40):
    """The cup's inner seam on the chart (s, z), from just under the neckline's bead at the gore top to S_I
    on the underbust: straight toward the corner (S_K, z_ub(S_I)), then a quadratic turn onto the seam."""
    a = np.array([S_GORE_TOP, z_top(S_GORE_TOP) - 4 * MM])
    k = np.array([S_K, z_ub(S_I)])
    b = a + (1 - K_ROUND) * (k - a)
    c = np.array([S_I, z_ub(S_I)])
    n1 = int(round(n * (1 - K_ROUND)))
    pts = [a + (b - a) * (i / n1) for i in range(n1)]
    n2 = n - n1
    pts += [(1 - t) ** 2 * b + 2 * (1 - t) * t * k + t * t * c for t in (i / n2 for i in range(n2 + 1))]
    return [(float(p[0]), float(p[1])) for p in pts]


INNER = inner_branch()
_inner_z = np.array([p[1] for p in INNER][::-1])        # increasing z for np.interp
_inner_s = np.array([p[0] for p in INNER][::-1])


def s_inner(z):
    """The inner seam's s at height z (the busk-side edge of the cup); S_GORE_TOP above the branch."""
    return float(np.interp(z, _inner_z, _inner_s))


# =============================================================================== columns
def columns():
    """Left half, c = 0 (front centre) .. NH (back centre): the busk's centre, middle and edge, then
    front-weighted arc length to the back."""
    fine = np.linspace(BUSK_HALF, S_BACK, 2001)
    w = 1 + FRONT_WEIGHT * np.cos(math.pi * fine / S_BACK)
    cum = np.concatenate([[0.0], np.cumsum(0.5 * (w[1:] + w[:-1]) * np.diff(fine))])
    rest = np.interp(np.linspace(0.0, cum[-1], NH - 1), cum, fine)
    return [0.0, BUSK_HALF / 2] + [float(s) for s in rest]


half_s = columns()
C2 = 2 * NH
col_s = half_s + [half_s[C2 - c] for c in range(NH + 1, C2)]
col_psi = [psi_of_s(s) for s in half_s] + [-psi_of_s(half_s[C2 - c]) for c in range(NH + 1, C2)]
BUSK_COLS = (0, 1, 2, C2 - 2, C2 - 1)

fold = {}
for c in range(NH + 1):
    s = half_s[c]
    fold[c] = crease(col_psi[c]) if S_GORE_TOP < s < S_SIDE else (None, 0.0)


def seam_row_z(c):
    s = col_s[c]
    z = z_ub(s)
    zf, w = fold[c if c <= NH else C2 - c]
    if zf is not None:
        z = min(z, w * (zf - UB_DROP) + (1 - w) * z)
    if s > S_SIDE:                       # round the back, toward the middle of the band
        t = (s - S_SIDE) / (S_BACK - S_SIDE)
        z = z + (0.5 * (z_top(s) + z_bot(s)) - z) * (1 - math.cos(math.pi * t)) / 2
    return z


seam_z = [seam_row_z(c) for c in range(C2)]
seam_z = [seam_z[0]] + [(seam_z[c - 1] + 2 * seam_z[c] + seam_z[(c + 1) % C2]) / 4 for c in range(1, C2)]
print("OUT underbust seam row (s mm: z / fold, weight)", " ".join(
    f"{half_s[c] * 1000:.0f}:{seam_z[c]:.3f}/{fold[c][0] or 0:.3f},{fold[c][1]:.1f}" for c in range(0, NH + 1, 4)))

# =============================================================================== shell topology
verts = []
MIR = {}


def add(p):
    verts.append(Vector(p))
    return len(verts) - 1


K = ROWS_UPPER
R = ROWS_UPPER + ROWS_LOWER + 1
row_z = [[0.0] * C2 for _ in range(R)]
for c in range(C2):
    s = col_s[c]
    for r in range(R):
        if r <= K:
            row_z[r][c] = z_top(s) + (seam_z[c] - z_top(s)) * r / K
        else:
            row_z[r][c] = seam_z[c] + (z_bot(s) - seam_z[c]) * (r - K) / (R - 1 - K)


def busk_off(z):
    """4 mm off the sternum at the hem, 10 mm at the notch (the cleavage bridged) [v1]."""
    return 4 * MM + 6 * MM * ml.smoothstep(H(1.320), z_top(0.0), z)


def busk_point(c, z):
    """The busk is a flat strip: one y for its three columns at each height, clear of the skin under each."""
    y = max(skin(Vector((x, 0.4, z)), Vector((0, -1, 0)))[0].y for x in (0.0, BUSK_HALF / 2, BUSK_HALF))
    side = 1 if c <= NH else -1
    x = side * (0.0 if c in (0,) else (BUSK_HALF / 2 if c in (1, C2 - 1) else BUSK_HALF))
    return Vector((x, y + busk_off(z), z))


grid = [[None] * C2 for _ in range(R)]
for r in range(R):
    for c in range(C2):
        z = row_z[r][c]
        if c in BUSK_COLS:
            p = busk_point(c, z)
        else:
            a = torso_axis(z)
            d = ml.pdir(col_psi[c])
            p = a + d * (ml.ray_poly((0.0, a.y), (d.x, d.y), hull_at(z)[0]) + OFF)
        if c in (0, NH):
            p.x = 0.0
        grid[r][c] = add(p)
for r in range(R):
    for c in range(C2):
        MIR[grid[r][c]] = grid[r][(C2 - c) % C2]

left = []
for r in range(R - 1):
    for c in range(NH):
        left.append((grid[r][c], grid[r][c + 1], grid[r + 1][c + 1], grid[r + 1][c]))


def mirrored(faces):
    return [tuple(reversed([MIR[i] for i in f])) for f in faces]


shell = left + mirrored(left)

# =============================================================================== relaxation
nv = len(verts)
fixed = np.zeros(nv, bool)
xlock = np.zeros(nv, bool)
tmin = np.full(nv, OFF)
tmax = np.full(nv, np.inf)
for r in range(R):
    for c in BUSK_COLS:
        fixed[grid[r][c]] = True
    xlock[grid[r][0]] = xlock[grid[r][NH]] = True


def in_cup(s, z):
    """Inside a cup on the chart: above the U seam, outside the busk and the inner branch's gore."""
    if s >= S_CUP_OUT or s <= S_GORE_TOP or z <= z_ub(s) + 1 * MM:
        return False
    return s > s_inner(z)


for r in range(R):
    for c in range(C2):
        v = grid[r][c]
        if in_cup(col_s[c], row_z[r][c]):
            tmin[v] = CUP_OFF
for c in range(C2):
    # Within the facing's depth (and 2 mm more) of each edge the shell stands off as the edge does, so the
    # facing, TURN_THICK inside, keeps room under it (at the hem for the lace's hidden top); then back to the
    # body offset over 8 mm. By height from the edge: the rows are 3 mm apart at the sides, 6 mm on the cups.
    for r in range(R):
        v = grid[r][c]
        for edge_off, dist in ((TOP_OFF, row_z[0][c] - row_z[r][c]), (HEM_OFF, row_z[r][c] - row_z[R - 1][c])):
            f = min(1.0, max(0.0, (dist - TURN_DEPTH - 2 * MM) / (8 * MM)))
            tmin[v] = max(tmin[v], edge_off + (tmin[v] - edge_off) * f)
    tmax[grid[0][c]] = TOP_MAX
    tmax[grid[R - 1][c]] = HEM_MAX
P = np.array([tuple(v) for v in verts])
AX = np.array([tuple(torso_axis(v.z)) for v in verts])
HOR = P - AX
HOR[:, 2] = 0.0
HOR[xlock, 0] = 0.0
RAD = np.linalg.norm(HOR, axis=1)
U = HOR / np.maximum(RAD, 1e-9)[:, None]
RADMAX = np.full(nv, np.inf)
for c in range(C2):
    zf, w = fold[c if c <= NH else C2 - c]
    if w > 0 and c not in BUSK_COLS:
        i = grid[K][c]
        RADMAX[i] = skin(Vector(AX[i]), Vector(U[i]))[1] + UB_OFF + (1 - w) * 30 * MM
movable = np.flatnonzero(~fixed)
edges = set()
for f in shell:
    for a, b in zip(f, f[1:] + f[:1]):
        edges.add((min(a, b), max(a, b)))
E = np.array(sorted(edges))
deg = np.bincount(E.ravel(), minlength=nv).astype(float)


def radial_step(i, amount, nrm):
    """Radius change that moves vertex i by `amount` along the skin normal, at most 3 mm a step (the shorts:
    a ray nearly tangent to the skin jumps far for a small deficit)."""
    return max(-0.003, min(0.003, amount / max(0.2, Vector(U[i]).dot(nrm))))


for it in range(ITERS):
    avg = np.zeros_like(P)
    np.add.at(avg, E[:, 0], P[E[:, 1]])
    np.add.at(avg, E[:, 1], P[E[:, 0]])
    avg /= deg[:, None]
    RAD[movable] += LAM * np.einsum("ij,ij->i", avg[movable] - P[movable], U[movable])
    np.minimum(RAD, RADMAX, out=RAD)
    for i in movable:
        p = Vector(AX[i] + U[i] * RAD[i])
        loc, nrm, _, _ = bvh.find_nearest(p)
        dd = (p - loc).dot(nrm)
        if dd > tmax[i]:
            RAD[i] -= radial_step(i, dd - tmax[i], nrm)
        elif dd < tmin[i]:
            RAD[i] += radial_step(i, tmin[i] - dd, nrm)
    P[movable] = AX[movable] + U[movable] * RAD[movable, None]
# The last umbrella step leaves vertices up to 0.2 mm under their offset: settle the offsets alone. Each
# step is exact only on a flat skin; a few rounds converge on the curved one.
for it in range(30):
    for i in movable:
        p = Vector(AX[i] + U[i] * RAD[i])
        loc, nrm, _, _ = bvh.find_nearest(p)
        dd = (p - loc).dot(nrm)
        if dd < tmin[i]:
            RAD[i] = min(RADMAX[i], RAD[i] + radial_step(i, tmin[i] - dd, nrm))
    P[movable] = AX[movable] + U[movable] * RAD[movable, None]
verts = [Vector(p) for p in P]
print(f"OUT relaxed {ITERS} steps in {time.time() - T0:.0f} s")


def under_corset(p):
    x, y, z = p
    s = s_of_psi(math.atan2(x, -(y - torso_axis(z).y)))
    return z_bot(s) + 2 * MM < z < z_top(s) - 2 * MM


covered = [p for p in BVN[(BVN[:, 2] > H(1.15)) & (BVN[:, 2] < H(1.46)) & (np.abs(BVN[:, 0]) < XLIM)]
           if under_corset(p)]
face_side = [int(np.sign(round(sum(verts[i].x for i in f) / len(f), 4))) for f in shell]
poke_rounds = []
for _ in range(8):
    trees = {}
    for sd in (1, -1):
        keep = [k for k, fs in enumerate(face_side) if fs != -sd]
        trees[sd] = (ml.tree_any(verts, [shell[k] for k in keep]), keep)
    shift = {}
    pokes = 0
    for p in covered:
        point = Vector(p)
        (tree, owner), keep = trees[1 if point.x >= 0 else -1]
        hit, normal, tri, dist = tree.find_nearest(point)
        if hit is None or dist > 0.03:
            continue
        out = (point - hit).dot(normal)
        if out > -0.0015:
            pokes += 1
            for vi in shell[keep[owner[tri]]]:
                shift[vi] = max(shift.get(vi, 0.0), out + 0.0025)
    poke_rounds.append(pokes)
    if not pokes:
        break
    for vi, amount in shift.items():
        if fixed[vi]:
            continue
        RAD[vi] += radial_step(vi, amount, bvh.find_nearest(verts[vi])[1])
        verts[vi] = Vector(AX[vi] + U[vi] * RAD[vi])

# =============================================================================== piped edges
vnorm = [Vector() for _ in verts]
for f in shell:
    fn = ml.newell(verts, f)
    for i in f:
        vnorm[i] += fn
vnorm = [n.normalized() for n in vnorm]
BEAD_ANGLES = (90, 35, -20, -90)    # round the bead from its top (out) over the edge to its inner side


def walk(column, depth):
    """Point and interpolated surface normal at arc length `depth` along a polyline of vertex indices."""
    pts = [verts[i] for i in column]
    total = sum((b - a).length for a, b in zip(pts, pts[1:]))
    depth = min(depth, 0.5 * total)
    for (a, b), (i, j) in zip(zip(pts, pts[1:]), zip(column, column[1:])):
        seg = (b - a).length
        if depth <= seg:
            t = depth / max(seg, 1e-12)
            return a.lerp(b, t), vnorm[i].lerp(vnorm[j], t).normalized()
        depth -= seg
    return pts[-1], vnorm[column[-1]]


def piped(edge, columns):
    """Rings of a piped edge: the bead's four rings round a circle of BEAD_R centred 0.55 mm beyond the
    edge and 0.35 mm inside the shell, then the facing ring TURN_DEPTH back, TURN_THICK inside."""
    rings = [[] for _ in range(len(BEAD_ANGLES) + 1)]
    for e, col in zip(edge, columns):
        p, n = verts[e], vnorm[e]
        along = (verts[col[1]] - p)
        along = (along - n * along.dot(n)).normalized()
        beyond = -along
        c0 = p + beyond * (0.55 * MM * SCALE) - n * (0.35 * MM * SCALE)
        pts = [c0 + (n * math.sin(math.radians(a)) + beyond * math.cos(math.radians(a))) * BEAD_R for a in BEAD_ANGLES]
        w, wn = walk(col, TURN_DEPTH)
        pts.append(w - wn * TURN_THICK)
        for ring, q in zip(rings, pts):
            if xlock[e]:
                q.x = 0.0
            elif p.x > 0 and q.x < 0.6 * MM:     # the spine's hollow turns the facing across the midline: keep it on its side
                q.x = 0.6 * MM
            ring.append(add(q))
    return rings


left_tags = []


def chart_region(s, z):
    if s <= BUSK_HALF + 1e-9:
        return REGION["busk"]
    if s >= S_SIDE:
        return REGION["side_back"]
    if in_cup(s, z):
        return REGION["cup"]
    if z > z_ub(s) and s < S_I:          # the gore between the busk and the cup
        return REGION["centre"]
    t = min(1.0, max(0.0, (z_ub(s) - z) / max(z_ub(s) - z_bot(s), 1e-6)))
    s_panel = S_PANEL_UB + (S_PANEL_HEM - S_PANEL_UB) * t
    s_diag = S_SIDE + (S_DIAG_HEM - S_SIDE) * t
    return REGION["centre"] if s < s_panel else (REGION["side_front"] if s < s_diag else REGION["side_back"])


for r in range(R - 1):
    for c in range(NH):
        sm = 0.5 * (col_s[c] + col_s[c + 1])
        left_tags.append(chart_region(sm, 0.25 * (row_z[r][c] + row_z[r][c + 1] + row_z[r + 1][c] + row_z[r + 1][c + 1])))

top_rings = piped([grid[0][c] for c in range(C2)], [[grid[r][c] for r in range(R)] for c in range(C2)])
hem_rings = piped([grid[R - 1][c] for c in range(C2)], [[grid[r][c] for r in range(R - 1, -1, -1)] for c in range(C2)])
for rings in (top_rings, hem_rings):
    for ring in rings:
        for c in range(C2):
            MIR[ring[c]] = ring[(C2 - c) % C2]
# Neckline: shell row 0 -> bead rings -> facing, the same winding as the tube (a ring beyond row 0 plays row -1).
prev = [grid[0][c] for c in range(C2)]
for k, ring in enumerate(top_rings):
    for c in range(NH):
        left.append((ring[c], ring[c + 1], prev[c + 1], prev[c]))
        left_tags.append(REGION["piping"] if k < len(BEAD_ANGLES) else REGION["facing"])
    prev = ring
prev = [grid[R - 1][c] for c in range(C2)]
for k, ring in enumerate(hem_rings):
    for c in range(NH):
        left.append((prev[c], prev[c + 1], ring[c + 1], ring[c]))
        left_tags.append(REGION["piping"] if k < len(BEAD_ANGLES) else REGION["facing"])
    prev = ring
# A facing that cuts the shell: where the edge dips into a hollow by more than TURN_THICK within TURN_DEPTH
# (Body Type 3's back neckline into the spine, 2026-11-20; none on HUM_F), its inner ring goes further in,
# toward the body, both halves alike.
facing_ring = set(top_rings[-1]) | set(hem_rings[-1])
facing_pushed = 0
for _ in range(20):
    both, tags2 = left + mirrored(left), left_tags * 2
    sh = [f for f, t in zip(both, tags2) if t in (60, 61, 62, 63, 64)]
    fc = [f for f, t in zip(both, tags2) if t == REGION["facing"]]
    (t_sh, own_sh), (t_fc, own_fc) = ml.tree_any(verts, sh), ml.tree_any(verts, fc)
    hit = {own_fc[j] for i, j in t_sh.overlap(t_fc) if not set(sh[own_sh[i]]) & set(fc[own_fc[j]])}
    if not hit:
        break
    push = {v for k in hit for v in fc[k] if v in facing_ring}
    push |= {MIR[v] for v in push}
    for v in push:
        p = verts[v]
        d = torso_axis(p.z) - p
        d.z = 0.0
        verts[v] = p + d.normalized() * (0.5 * MM)
    facing_pushed = max(facing_pushed, _ + 1)
n_left_corset = len(left)
corset = ml.Part()
corset.add(verts, left + mirrored(left), left_tags * 2)
assert ml.newell(verts, left[(R // 2) * NH]).y > 0, "corset winding is inverted"

# =============================================================================== objects and checks
for n_ in ("SE_Bustier",):
    if n_ in bpy.data.objects:
        bpy.data.objects.remove(bpy.data.objects[n_], do_unlink=True)
o1, t1 = ml.make_object("SE_Bustier", corset, "SE_ClothesItem", "SE_Clothes", tag_attr="SE_Region")
names = ["SE_Bustier", f"{BODY}_NKD_Body_A_Mesh", "SE_Skirt", "SE_Belt"]
meshes = {n: ml.world_mesh(bpy.data.objects[n], triangles=True) for n in names if bpy.data.objects.get(n)}
own, pairs = ml.crossings(meshes, against=["SE_Bustier"])
cV, cF = meshes["SE_Bustier"]
c_tree = BVHTree.FromPolygons(cV, cF, all_triangles=True)
shell_offs = ml.skin_offsets(verts[:nv], bvh)
cover_hit = c_tree.ray_cast(NIPPLE + Vector((0, 0.2, 0)), Vector((0, -1, 0)))[0]
top_over_nipple = z_top(s_at_x(NIPPLE.x, NIPPLE.z)) - NIPPLE.z
# the arms: nothing of the bustier within 5 mm of the arm (x beyond the torso limit) at rest
arm_v = [v for v in BV if abs(v.x) > XLIM and 1.30 < v.z < 1.50]

near_arm = min((min((Vector(p) - q).length for q in arm_v[::7]) for p in cV[::11]), default=1.0) if arm_v else None
print(f"OUT chart: S_SIDE {S_SIDE * 1000:.0f} S_BACK {S_BACK * 1000:.0f} mm; neckline z: centre {(z_top(0) - SOLE) * 100:.1f} "
      f"peak {(max(z_top(s) for s in half_s) - SOLE) * 100:.1f} side {(z_top(S_SIDE) - SOLE) * 100:.1f} back "
      f"{(z_top(S_BACK) - SOLE) * 100:.1f} cm; hem point {(z_bot(0) - SOLE) * 100:.1f} side {(z_bot(S_SIDE) - SOLE) * 100:.1f}")
print(f"OUT tris {t1}; skin offset mm min {shell_offs.min() / MM if shell_offs.max() < 1 else shell_offs.min():.2f} "
      f"median {np.median(shell_offs):.2f}; nipple covered {cover_hit is not None}, top edge {top_over_nipple / MM:.1f} mm above it; "
      f"nearest the arm {near_arm * 1000 if near_arm is not None else -1:.1f} mm")
print(f"OUT crossings own {own}; pairs {pairs or 'none'}; piped {facing_pushed} facing rounds; pokes {poke_rounds}")
REPORT = ROOT / "projects/santa-enchantress-clothes/review/stage3-bustier.json"
REPORT.write_text(json.dumps(dict(tris=t1, crossings_self=own, pairs={"%s/%s" % k: v for k, v in pairs.items()},
                                  skin_mm=[float(shell_offs.min()), float(np.median(shell_offs))],
                                  top_over_nipple_mm=top_over_nipple / MM), indent=1), encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
