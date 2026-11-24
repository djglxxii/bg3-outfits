"""Dorothy clothes v2, stage 3c: strapless satin corset with moulded cups, a busk, piped edges and side lace.

Redo of v1 (review/stage1-redo-plan.md, approved 2026-11-18; v1 is in commit 4aa7f9d). From the photo, the
turnaround and its craft tile (art/source/reference/):
- a sweetheart neckline: a small V notch at the busk's top, the cups' inner edges rising steeply from it,
  then a nearly level top across the outer two thirds of each cup
- moulded cups, each bounded below by a U seam with a raised channel: it leaves the busk 1 cm under the
  notch, curves out and down to the underbust and runs level to the side
- a flat busk down the centre front, 2 cm wide
- a wide centre panel whose hem is a straight V from the point up to the panel seams, then rises more gently
  to the sides; a diagonal side-front seam (texture, like the boning channels)
- piping on the neckline and the hem
- white eyelet lace showing under the hem from the panel seams round the sides (the vest covers the back)

Heights from the photo, mapped by two body anchors: its underbust seam under the cup (y 655) to HUM_F's
underbust 1.315, and its hem point (y 790) to 1.240, the turnaround's placement 2.5 cm over the belt (v1).
That is 0.556 mm per photo pixel below the underbust. The cups above it use 0.71 mm per pixel, the scale at
which the photo solve matches the body's width (the shorts' buttons give 0.75): at 0.556 the neckline
peaked at 1.387, under HUM_F's nipple (0.089, 0.157, 1.390), where the photo's cups cover it by about as
much again (2026-11-18 solve). Horizontal positions are fractions of the photo's half-width at the same
height, put on HUM_F's own front view (x on its section hull): HUM_F's torso is wider for its height than
the photo model's, so one scale can't serve both.

Shell, as v1: a tube from the neckline (row 0) to the hem, columns at front-weighted arc length round the
bust, rows neckline -> underbust seam row -> hem. Every vertex keeps its height and angle about the torso
axis and moves only along its horizontal ray: a radial height field, relaxed as a taut membrane against the
body (it bridges the cleavage and the spine). The busk's columns are pinned to a flat strip, 4 mm off the
sternum at the hem and 10 mm at the notch. The underbust seam row is held in the fold under each breast.
Cups stand 5 mm off, the band 4 mm.

New in v2:
- 96 columns, 25 rows; left first, the right half mirrored face for face (uvlib.mirror_uvs)
- piped edges: the neckline and hem roll over a 2.3 mm bead into a facing
- the cups' U seams as cords (ml.tube) laid on the shell
- the side lace gathered every 18 mm, from the panel seam to past the side seam, in flutes in and out of its
  mean surface (0.4-3.1 mm, LACE_FLUTE; v3, 2026-11-19), at least 1 mm off the shorts and belt under it
- region tags for the UV and texture stages
- --landmarks=<json> writes model points for photo_match.py solve

Objects (DOR_Garment): DOR_Corset (Cloth_Secondary; embroidery Accent_Color at stage 6), DOR_CorsetLace
(Cloth_Secondary). DOR_Region: corset cups 1, centre panel 2, side-front panel 3, side and back 4, busk 5,
piping 6, facings 7, cup cords 8; lace hidden top 1, lace 2.

Other bodies (Body Type 2, 2026-11-20): the design is keyed to HUM_F, so on another body it is laid out again by
the same rules rather than carried by the vertex map, which moves the breast's inner half out from under the cups
(body-type-2-plan.md §13). Widths are already fractions of the target's own section (x_max); every HUM_F height
goes through H, read off the vertex map (tools/body_map.py) down the front midline; the point landmarks (the
nipple, the side under the arm, the back) go through the map itself. Absolute sizes stay: the busk, offsets,
piping, cords and lace lengths are the garment's own. --keep-mesh writes the positions into the corset and lace
already in the file (the refit's, with their UVs, tags and weights) and refuses unless the faces are the same;
it takes the cord's station count and the lace's column count from them.

The gnome (GNO_F, 2026-11-21; gnome-plan.md §11) takes the same rules, her own torso limit (XLIM) and --scale=0.90:
under option b (§7) the trim shrinks evenly with the body round it, one scale per piece, and the map's even shrink
under the corset is x0.90 (median square root of the area ratio, HUM_F z 1.24-1.39).
The halfling (HFL_F, 2026-11-22; halfling-plan.md §12) the same way: her limit, and x0.97, the carried corset's own
shrink measured as the gnome's (median square root of its faces' area ratio, HUM_F z 1.24-1.39: gnome 0.899), and
--neck-by-breast: by the midline heights her neckline would end 6 mm over her nipple, under the cover test.
The dwarf (DWR_F, 2026-11-23; dwarf-plan.md §14): her limit, the trim at Body Type 1's size (no --scale; the plan's
answer 4, her hardware keeps its size) and --neck-by-breast, the plan's default: 16.7 mm over her nipple (by the
midline heights, 24.0).
The half-orc (HRC_F, 2026-11-23; halforc-plan.md §14): Body Type 2's mesh reshaped, so Body Type 2's settings (no
--scale, midline neckline) and her limit; the map is HUM_F -> HRC_F, as for every body.

  blender.cmd --background reference/game/workbench/dorothy.blend --python-exit-code 1
      --python tools/create_dorothy_corset.py -- [--save] [--landmarks=<json>]
  blender.cmd --background reference/game/workbench/dorothy-fs.blend --python-exit-code 1
      --python tools/create_dorothy_corset.py -- --body=HUM_FS --map=reference/game/bodies/map_HUM_F_HUM_FS.npz
      --keep-mesh [--save]
  blender.cmd --background reference/game/workbench/dorothy-gno.blend --python-exit-code 1
      --python tools/create_dorothy_corset.py -- --body=GNO_F --map=reference/game/bodies/map_HUM_F_GNO_F.npz
      --keep-mesh --scale=0.90 [--save]
  blender.cmd --background reference/game/workbench/dorothy-hfl.blend --python-exit-code 1
      --python tools/create_dorothy_corset.py -- --body=HFL_F --map=reference/game/bodies/map_HUM_F_HFL_F.npz
      --keep-mesh --scale=0.97 --neck-by-breast [--save]
  blender.cmd --background reference/game/workbench/dorothy-dwr-c2-test.blend --python-exit-code 1
      --python tools/create_dorothy_corset.py -- --body=DWR_F --map=reference/game/bodies/map_HUM_F_DWR_F.npz
      --keep-mesh --neck-by-breast [--save]
  blender.cmd --background reference/game/workbench/dorothy-hrc-c2-rebuild.blend --python-exit-code 1
      --python tools/create_dorothy_corset.py -- --body=HRC_F --map=reference/game/bodies/map_HUM_F_HRC_F.npz
      --keep-mesh [--save]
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
# drop scale; offsets and gaps don't, nor the lace's gathers along the hem. Default 1: Body Types 1 and 2 unchanged.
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
BUSK_HALF = 10 * MM * SCALE   # the photo's gore edges are 22 px apart at y 600: 0.08 of the half-width [photo]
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

REGION = dict(cup=1, centre=2, side_front=3, side_back=4, busk=5, piping=6, facing=7, cord=8)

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


archived = [n for n in ("DOR_Corset", "DOR_CorsetLace") if archive_v1(n)]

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
Z_NECK_SIDE = 1.385      # under the arm: 2 cm below the armpit (z 1.405, docs body landmarks) [mine]
Z_NECK_BACK = 1.340      # across the back, under the vest (v1 1.335) [mine]
Z_BACK_HEM = 1.280       # level round the back, under the vest (v1 1.270)
if BODY != "HUM_F":      # the same spots of the base mesh: the torso's side and the back midline
    Z_NECK_SIDE = land(_hum_f_side(Z_NECK_SIDE)).z
    Z_NECK_BACK, Z_BACK_HEM = (land(_hum_f_skin((0.0, -0.5, z), (0, 1, 0))).z for z in (Z_NECK_BACK, Z_BACK_HEM))


def neck_key(frac, y):
    z = photo_z_cup(y)
    return s_at_x(frac * x_max(z), z), z


NECK_KEYS = [(0.0, photo_z_cup(583)), (BUSK_HALF, photo_z_cup(582)),
             neck_key(0.20, 560), neck_key(0.39, 541), neck_key(0.55, 529), neck_key(0.80, 526),
             (S_SIDE, Z_NECK_SIDE), (S_BACK, Z_NECK_BACK)]
if NECK_BY_BREAST:   # the front keys keep their arc positions and move up or down with her nipple
    _dz = NIPPLE.z - H(1.390)
    print(f"OUT neckline by the breast: front keys moved {_dz / MM:+.1f} mm")
    NECK_KEYS = [(s, z + _dz) for s, z in NECK_KEYS[:6]] + NECK_KEYS[6:]
# The mirrored side key past the centre back makes the spline level there (pchip zeroes the slope where it
# turns). Without it the two halves met in a 5 mm V at the spine (2026-11-18 review).
z_top = ml.pchip(NECK_KEYS + [(2 * S_BACK - S_SIDE, Z_NECK_SIDE)])

# Hem: a straight V from the point (y 790) to the panel seams (y 735), then rising gently to the sides (y 712)
# and level round the back (under the vest; v1's back was 1.270).
Z_POINT, Z_PANEL_HEM, Z_SIDE_HEM = photo_z(790), photo_z(735), photo_z(712)


def z_bot(s):
    if s <= S_PANEL_HEM:
        return Z_POINT + (Z_PANEL_HEM - Z_POINT) * s / S_PANEL_HEM
    if s <= S_SIDE:                      # the photo's straight, gentler rise from the panel seam to the side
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


covered = [p for p in BVN[(BVN[:, 2] > H(1.22)) & (BVN[:, 2] < H(1.41)) & (np.abs(BVN[:, 0]) < XLIM)]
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
# (Body Type 2's back neckline into the spine, 2026-11-20; none on HUM_F), its inner ring goes further in,
# toward the body, both halves alike.
facing_ring = set(top_rings[-1]) | set(hem_rings[-1])
facing_pushed = 0
for _ in range(20):
    both, tags2 = left + mirrored(left), left_tags * 2
    sh = [f for f, t in zip(both, tags2) if t in (1, 2, 3, 4, 5)]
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

# =============================================================================== cup cords
shell_tree, _ = ml.tree_any(verts, shell)


def shell_point(s, z):
    """The shell's outer surface and its outward normal at chart (s, z), left side."""
    a = torso_axis(z)
    d = ml.pdir(psi_of_s(s))
    return ml.from_outside(shell_tree, a, d)


def u_path():
    """The cup's seam on the chart, left side: down the straight inner branch from just under the neckline's
    bead, round the corner, out along the underbust to the side seam."""
    pts = list(INNER)
    for s in np.linspace(S_I, S_CUP_OUT - 3 * MM, 60)[1:]:
        pts.append((float(s), z_ub(float(s))))
    surf = [shell_point(s, z) for s, z in pts]
    return [p for p, _ in surf], [n for _, n in surf]


def lay_cord(path, normals, others):
    """A cord along a surface path: stations every CORD_STEP, CORD_R + CORD_GAP off the surface, lifted where
    it still cuts the surface or `others` (ml.tube; cords as in modelling.md)."""
    at, length = ml.polyline(path)
    n_st = CORD_STATIONS - 1 if CORD_STATIONS else max(2, round(length / CORD_STEP))
    cs = [length * i / n_st for i in range(n_st + 1)]
    cum = np.concatenate([[0.0], np.cumsum([(b - a).length for a, b in zip(path, path[1:])])])
    base = []
    for s in cs:
        p, tan = at(s)
        k = int(min(len(path) - 1, np.searchsorted(cum, s)))
        nrm = normals[k]
        tan = (tan - nrm * tan.dot(nrm)).normalized()
        base.append((p, nrm, tan))
    lifts = [CORD_R + CORD_GAP] * len(base)
    for _ in range(12):
        sts = [dict(c=p + nrm * lf, out=nrm, side=tan.cross(nrm).normalized(), along=tan)
               for (p, nrm, tan), lf in zip(base, lifts)]
        V, F = ml.tube(sts, CORD_R, CORD_SIDES)
        t, owner = ml.tree_any(V, F)
        bad = {owner[i] for tr in others for i, _ in t.overlap(tr)}
        # The right cord is this one mirrored (ml.pair), but the shell's right half is laid on the body's own right
        # side: test the mirror image too, and lift both where either cuts (the gnome's right cup, 2026-11-21).
        tm, owner_m = ml.tree_any([Vector((-p.x, p.y, p.z)) for p in V], F)
        bad |= {owner_m[i] for tr in others for i, _ in tm.overlap(tr)}
        if not bad:
            break
        for fi in bad:
            s = min(fi // CORD_SIDES, len(base) - 2) if fi < (len(base) - 1) * CORD_SIDES else (
                0 if fi < (len(base) - 1) * CORD_SIDES + CORD_SIDES else len(base) - 2)
            lifts[s] += 0.15 * MM
            lifts[s + 1] += 0.15 * MM
    return V, F, (max(lifts) - CORD_R) / MM


def source_u_path():
    """On another body (--keep-mesh): the cords where Body Type 1 has them on the shell, so they stay on the
    texture's painted seam: each station's foot as a point of the same shell triangle (barycentric) in the
    source workbench's corset, which has this mesh. The cup's shape still comes from this body's chart."""
    with bpy.data.libraries.load(str(ROOT / SOURCE), link=False) as (_, into):
        into.objects = ["DOR_Corset"]
    so = into.objects[0]
    SV = [so.matrix_world @ v.co for v in so.data.vertices]
    n_ring = CORD_STATIONS * CORD_SIDES + 2
    base = len(verts)                                    # the cords follow the shell and piping in the mesh
    centres = [sum(SV[base + k * CORD_SIDES:base + (k + 1) * CORD_SIDES], Vector()) / CORD_SIDES
               for k in range(CORD_STATIONS)]
    assert len(SV) == base + 2 * n_ring, f"the source corset has {len(SV)} vertices, not {base + 2 * n_ring}"
    tris = [(f[0], f[k], f[k + 1]) for f in shell for k in range(1, len(f) - 1)]
    src_tree = BVHTree.FromPolygons(SV, tris, all_triangles=True)
    path, normals = [], []
    for c in centres:
        loc, _, t, _ = src_tree.find_nearest(c)
        a, b, cc = (SV[i] for i in tris[t])
        v0, v1, v2 = b - a, cc - a, loc - a
        d00, d01, d11, d20, d21 = v0.dot(v0), v0.dot(v1), v1.dot(v1), v2.dot(v0), v2.dot(v1)
        den = d00 * d11 - d01 * d01
        wv, ww = (d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den
        w = (1 - wv - ww, wv, ww)
        i, j, k = tris[t]
        path.append(verts[i] * w[0] + verts[j] * w[1] + verts[k] * w[2])
        normals.append((vnorm[i] * w[0] + vnorm[j] * w[1] + vnorm[k] * w[2]).normalized())
    bpy.data.objects.remove(so, do_unlink=True)
    return path, normals


SOURCE = next((a.split("=", 1)[1] for a in ARGS if a.startswith("--source=")), "reference/game/workbench/dorothy.blend")
cpath, cnorm = source_u_path() if KEEP_MESH and BODY != "HUM_F" else u_path()
cord_v, cord_f, cord_lift = lay_cord(cpath, cnorm, [ml.tree_any(corset.verts, corset.faces)[0]])
cords = ml.Part()
cords.add(cord_v, cord_f, [REGION["cord"]] * len(cord_f))
n_left_cords = len(cords.faces)
cords = ml.pair(cords)
corset.extend(cords)

# =============================================================================== side lace
# As the shorts' frill: two lace columns per hem column; the hidden top under the hem facing, the first
# visible ring LACE_PAST under the bead, then rows hanging LACE_LEN, flaring and gathering.


def skin_off(p):
    loc, nrm, _, _ = bvh.find_nearest(p)
    return (p - loc).dot(nrm), nrm


def at_least(p, n_min):
    off, nrm = skin_off(p)
    return p + nrm * (n_min - off) if off < n_min else p


span = [c for c in range(NH + 1) if S_PANEL_HEM - 6 * MM <= col_s[c] <= S_SIDE + LACE_PAST_SIDE]
if LACE_M:                           # the lace in the file: (LACE_M + 1) / 2 hem columns from the same first one
    span = list(range(span[0], span[0] + (LACE_M + 1) // 2))
hem_cols = []
for c in span:
    col = [grid[r][c] for r in range(R - 1, -1, -1)]
    s_pt, sn = walk(col, LACE_UP)
    top = at_least(s_pt - sn * (TURN_THICK + 1.7 * MM), LACE_MIN_HIDDEN)
    h = verts[col[0]]
    down = (h - verts[col[1]]).normalized()
    edge = at_least(h + down * (LACE_PAST + BEAD_R) - vnorm[col[0]] * (TURN_THICK + 1.2 * MM), LACE_MIN)
    hem_cols.append((col_psi[c], col_s[c], top, edge))
lc = []
for a, b in zip(hem_cols, hem_cols[1:]):
    lc.append(a)
    pm = a[0] + math.remainder(b[0] - a[0], math.tau) / 2
    lc.append((pm, (a[1] + b[1]) / 2, at_least((a[2] + b[2]) / 2, LACE_MIN_HIDDEN),
               at_least((a[3] + b[3]) / 2, LACE_MIN)))
lc.append(hem_cols[-1])
m = len(lc)
cum = [0.0]
for k in range(m - 1):
    cum.append(cum[-1] + (lc[k + 1][3] - lc[k][3]).length)
waves = max(1, round(cum[-1] / LACE_WAVE))
rings = [[] for _ in range(2 + len(LACE_ROWS))]
lace_bottom = []
_under = [bpy.data.objects[n] for n in ("DOR_Shorts", "DOR_Belt", "DOR_BeltLoops", "DOR_Buckle") if bpy.data.objects.get(n)]
_uv, _uf = [], []
for o in _under:
    V_, F_ = ml.world_mesh(o, triangles=True)
    _uf += [tuple(i + len(_uv) for i in f) for f in F_]
    _uv += V_
under_tree = BVHTree.FromPolygons(_uv, _uf, all_triangles=True) if _uv else None


def floor_off(z, d):
    """How far off the skin (along d from the torso axis at z) a lace trough may come: LACE_MIN, or
    LACE_UNDER_GAP outside the shorts and belt where they lie under it."""
    a = torso_axis(z)
    hit, dist = skin(a, d)
    best = LACE_MIN
    if under_tree is not None:
        origin, left = a.copy(), 0.4
        while left > 0:
            h = under_tree.ray_cast(origin, d, left)
            if h[0] is None:
                break
            best = max(best, (h[0] - a).length - dist + LACE_UNDER_GAP)
            left -= h[3] + 1e-5
            origin = h[0] + d * 1e-5
    return best


for k, (psi, s, top, edge) in enumerate(lc):
    u = cum[k] / cum[-1]
    w = math.sin(math.tau * waves * u)
    vary = 1 + LACE_FLUTE_VARY * (0.7 * math.sin(math.tau * 2 * u + 0.6) + 0.3 * math.sin(math.tau * 5 * u + 2.0))
    s0, s1 = lc[0][1], lc[-1][1]
    taper = ml.smoothstep(0.0, LACE_TAPER, s - s0) * ml.smoothstep(0.0, LACE_TAPER, s1 - s)
    length = LACE_LEN_SEAM + (LACE_LEN_SIDE - LACE_LEN_SEAM) * ml.smoothstep(S_PANEL_HEM, S_SIDE, s)
    # The ends taper to 3 mm below the first visible ring. Below LACE_PAST the rows would climb back over
    # the edge ring and fold (2026-11-18: 6 folded UV triangles per end column).
    floor = LACE_PAST + 3 * MM
    length = floor + (length - floor) * taper
    d = ml.pdir(psi)
    ae = torso_axis(edge.z)
    n0 = max(LACE_MIN, Vector((edge.x - ae.x, edge.y - ae.y, 0.0)).length - skin(ae, d)[1])
    pts = [top, at_least(edge + d * (LACE_FLUTE[0] * w * taper * vary), LACE_MIN)]
    zs = [edge.z - (length - LACE_PAST) * f for f in LACE_ROWS]
    hits = [skin(torso_axis(z), d) for z in zs]
    amps = [amp * taper * vary for amp in LACE_FLUTE[1:]]
    bases = [max(n0 + LACE_FLARE * f ** 1.5 * taper, floor_off(z, d) + a) for f, z, a in zip(LACE_ROWS, zs, amps)]
    # The strip between two rows must clear what lies under it too, not just the rows: where the shorts or belt top
    # out between them (the gnome's short waist puts the belt's top edge between the last two rows, 2026-11-21;
    # nothing reaches there on Body Types 1 and 2), the upper row stands out just far enough that the straight strip
    # down to the row below, at its troughs, passes over them. Bottom-up, radii from the torso axis.
    for k in range(len(zs) - 2, -1, -1):
        low = hits[k + 1][1] + bases[k + 1] - amps[k + 1]
        for zz in np.linspace(zs[k + 1], zs[k], 7)[1:-1]:
            fo = floor_off(zz, d)
            if fo > LACE_MIN:
                t = (zs[k] - zz) / (zs[k] - zs[k + 1])
                need = (skin(torso_axis(zz), d)[1] + fo - t * low) / (1 - t)
                bases[k] = max(bases[k], need - hits[k][1] + amps[k])
    for (hit, _), base, a in zip(hits, bases, amps):
        pts.append(at_least(hit + d * (base + a * w), LACE_MIN))
    for ring, pt in zip(rings, pts):
        ring.append(pt)
    lace_bottom.append(pts[-1].z)
lace_left = ml.Part()
flat = [p for ring in rings for p in ring]
lf, ltags = [], []
for b in range(len(rings) - 1):
    for k in range(m - 1):
        lf.append((b * m + k, b * m + k + 1, (b + 1) * m + k + 1, (b + 1) * m + k))
        ltags.append(1 if b == 0 else 2)
probe = lf[m + m // 2]
cen = sum((flat[i] for i in probe), Vector()) / 4
radial_out = cen - torso_axis(cen.z)
radial_out.z = 0.0
if ml.newell(flat, probe).dot(radial_out) < 0:
    lf = [tuple(reversed(f)) for f in lf]
lace_left.add(flat, lf, ltags)
n_left_lace = len(lace_left.faces)
lace = ml.pair(lace_left)
# Where the rows end at the belt's top edge (the halfling's front ends, 2026-11-22; none on Body Types 1 and 2 or the
# gnome), the rays across from the torso axis miss the belt's top: a face between two rows that each clear the belt
# can cut its rim, and a row's vertex can rest on top of it. Those vertices (a crossing face's, or one nearer than
# LACE_UNDER_GAP to a surface facing up) move out from the torso axis 0.5 mm a round, on both halves alike, until none.
lace_pushed = 0
for _ in range(20):
    if under_tree is None:
        break
    t_l, own_l = ml.tree_any(lace.verts, lace.faces)
    hit = {v for i, _j in t_l.overlap(under_tree) for v in lace.faces[own_l[i]]}
    for v, p in enumerate(lace.verts):
        loc, nrm, _i, dist = under_tree.find_nearest(p, LACE_UNDER_GAP)
        if loc is not None and nrm.z > 0.5:
            hit.add(v)
    if not hit:
        break
    for v in {v % len(lace_left.verts) for v in hit}:
        p = lace_left.verts[v]
        d = p - torso_axis(p.z)
        d.z = 0.0
        lace_left.verts[v] = p + d.normalized() * (0.5 * MM)
    lace = ml.pair(lace_left)
    lace_pushed = _ + 1


# =============================================================================== objects and checks
def check_mirror(part, n_left, name, first=0):
    bad = []
    for f in range(first, first + n_left):
        a, b = ml.newell(part.verts, part.faces[f]), ml.newell(part.verts, part.faces[f + n_left])
        if a.length > 1e-14 and b.length > 1e-14 and Vector((-b.x, b.y, b.z)).dot(a) <= 0:
            bad.append(f)
    assert not bad, f"{name}: {len(bad)} right faces don't mirror the left (faces {bad[:12]})"


check_mirror(corset, n_left_corset, "corset shell")
check_mirror(corset, n_left_cords, "cup cords", first=2 * n_left_corset)
check_mirror(lace, n_left_lace, "lace")
def keep_mesh(name, part):
    """Write the part's positions into the object already in the file, keeping its UVs, tags, groups and
    modifiers; refuse unless its faces and tags are the part's."""
    o = bpy.data.objects[name]
    me = o.data
    faces = [tuple(p.vertices) for p in me.polygons]
    if len(me.vertices) != len(part.verts) or faces != [tuple(f) for f in part.faces]:
        raise SystemExit(f"{name}: the rebuilt mesh isn't the one in the file ({len(part.verts)} vs {len(me.vertices)} "
                         f"vertices, faces same {faces == [tuple(f) for f in part.faces]}); nothing written")
    # The file's tags stay (the texture is painted to them); this body's chart may draw a boundary a face over.
    tags = [d.value for d in me.attributes["DOR_Region"].data]
    moved = {}
    for a, b in zip(tags, part.tags):
        if a != b:
            moved[(a, b)] = moved.get((a, b), 0) + 1
    print(f"OUT {name}: tags kept; this body's chart would retag {sum(moved.values())} faces "
          f"{dict(sorted(moved.items())) or ''}")
    inv = o.matrix_world.inverted()
    for v, p in zip(me.vertices, part.verts):
        v.co = inv @ Vector(p)
    me.update()
    return o, sum(len(f) - 2 for f in faces)


if KEEP_MESH:
    o1, t1 = keep_mesh("DOR_Corset", corset)
    o2, t2 = keep_mesh("DOR_CorsetLace", lace)
    print("OUT kept the meshes in the file: positions written into DOR_Corset and DOR_CorsetLace")
else:
    o1, t1 = ml.make_object("DOR_Corset", corset, "DOR_Garment", "DOR_Outfit", tag_attr="DOR_Region")
    o2, t2 = ml.make_object("DOR_CorsetLace", lace, "DOR_Garment", "DOR_Outfit", tag_attr="DOR_Region")
o1["dor_v2"] = o2["dor_v2"] = True

NAMES = ["DOR_Corset", "DOR_CorsetLace", "DOR_Shorts", "DOR_ShortsLace", "DOR_Belt", "DOR_BeltLoops", "DOR_Buckle",
         "DOR_Buttons", "DOR_Vest", "DOR_VestBows", "DOR_Studs"]
meshes = {n: ml.world_mesh(bpy.data.objects[n], triangles=True) for n in NAMES if bpy.data.objects.get(n)}
own, pairs = ml.crossings({n: meshes[n] for n in ("DOR_Corset", "DOR_CorsetLace")})
_, more = ml.crossings(meshes, against=["DOR_Corset", "DOR_CorsetLace"])
pairs.update({k: v for k, v in more.items() if k[0] not in ("DOR_Corset", "DOR_CorsetLace")})
v1_names = ("DOR_Vest", "DOR_VestBows", "DOR_Studs")     # stage 3d rebuilds these outside the new corset
gate_pairs = {k: v for k, v in pairs.items() if not (set(k) & set(v1_names))}
v1_pairs = {k: v for k, v in pairs.items() if set(k) & set(v1_names)}
cV, cF = meshes["DOR_Corset"]
lV, lF = meshes["DOR_CorsetLace"]
shell_offs = ml.skin_offsets(verts[:nv], bvh)
lace_offs = ml.skin_offsets(lV, bvh)
c_tree = BVHTree.FromPolygons(cV, cF, all_triangles=True)
lace_corset, lat = ml.clearance([p for p in lV], c_tree)
sV, sF = meshes["DOR_Shorts"]
bV, bF = meshes["DOR_Belt"]
lace_belt, lbt = ml.clearance(lV, BVHTree.FromPolygons(bV, bF, all_triangles=True))
hem_belt = min(v.z for v in cV) - max(v.z for v in bV if abs(v.x) < 0.02 and v.y > 0)
# Cover: the corset must be in front of the nipple, with its top edge well above it.
cover_hit = c_tree.ray_cast(NIPPLE + Vector((0, 0.2, 0)), Vector((0, -1, 0)))[0]
top_over_nipple = z_top(s_at_x(NIPPLE.x, NIPPLE.z)) - NIPPLE.z
assert cover_hit is not None and top_over_nipple > 8 * MM, \
    f"the corset doesn't cover the nipple: hit {cover_hit}, top edge {top_over_nipple * 1000:.1f} mm above it"

if LANDMARKS:
    def row_point(r, s, side=1):
        """The shell row r at chart s (interpolated between columns), on side +1 (left) or -1."""
        cs = half_s
        k = max(0, min(NH - 1, int(np.searchsorted(cs, s)) - 1))
        t = (s - cs[k]) / (cs[k + 1] - cs[k])
        a, b = (verts[grid[r][k]], verts[grid[r][k + 1]]) if side > 0 else (
            verts[grid[r][(C2 - k) % C2]], verts[grid[r][(C2 - k - 1) % C2]])
        return a.lerp(b, t)

    lm = {"corset_dip": verts[top_rings[1][0]], "corset_v_point": verts[hem_rings[1][0]]}
    for side, tag in ((1, "L"), (-1, "R")):
        for name, s in (("neck_x55", NECK_KEYS[4][0]), ("neck_x80", NECK_KEYS[5][0])):
            lm[f"{name}_{tag}"] = row_point(0, s, side)
        # ub_panel: where the panel seam meets the cup seam, a point read off the photo (ub_inner and
        # ub_apex come from the chart and only check it against itself).
        for name, s, z in (("ub_inner", S_I, z_ub(S_I)), ("ub_apex", S_APEX, z_ub(S_APEX)),
                           ("ub_panel", S_PANEL_UB, z_ub(S_PANEL_UB))):
            p, _ = shell_point(s, z)
            lm[f"{name}_{tag}"] = Vector((side * p.x, p.y, p.z))
        p = row_point(R - 1, S_PANEL_HEM, side)
        lm[f"panel_hem_{tag}"] = p
    bk = bpy.data.objects["DOR_Buckle"]
    bkV = [bk.matrix_world @ v.co for v in bk.data.vertices]
    lm["buckle"] = sum(bkV, Vector()) / len(bkV)
    Path(LANDMARKS).write_text(json.dumps({k: [round(c, 5) for c in v] for k, v in lm.items()}, indent=1),
                               encoding="utf-8")
    print("OUT landmarks", LANDMARKS, len(lm))

print("OUT v1 archived:", archived or "none (already)")
print(f"OUT chart: S_SIDE {S_SIDE * 1000:.0f} S_BACK {S_BACK * 1000:.0f} mm; S_I {S_I * 1000:.0f}, apex {S_APEX * 1000:.0f}, "
      f"panel seam {S_PANEL_UB * 1000:.0f}/{S_PANEL_HEM * 1000:.0f}, diagonal at the hem {S_DIAG_HEM * 1000:.0f}")
print(f"OUT neckline z: centre {z_top(0):.3f} peak {max(z_top(s) for s in half_s):.3f} side {z_top(S_SIDE):.3f} "
      f"back {z_top(S_BACK):.3f}; hem z: point {Z_POINT:.3f} panel {Z_PANEL_HEM:.3f} side {Z_SIDE_HEM:.3f} "
      f"back {Z_BACK_HEM:.3f}")
print(f"OUT tris corset {t1} (cords {2 * sum(1 if len(f) == 3 else 2 for f in cord_f)}) lace {t2}; "
      f"verts corset {len(corset.verts)} lace {len(lace.verts)}; cord lift {cord_lift:.2f} mm")
print(f"OUT shell skin offset mm min {shell_offs.min():.2f} p5 {np.percentile(shell_offs, 5):.1f} median "
      f"{np.median(shell_offs):.1f} p95 {np.percentile(shell_offs, 95):.1f} max {shell_offs.max():.1f}; "
      f"body pokes per round {poke_rounds}")
print(f"OUT lace: {waves} gathers per side, {m} columns, bottom z {min(lace_bottom):.3f}-{max(lace_bottom):.3f}; "
      f"skin offset min {lace_offs.min():.2f}; to the corset {lace_corset:.2f} mm at "
      f"{tuple(round(c, 3) for c in lat)}; to the belt {lace_belt:.1f} mm; hem point over the belt "
      f"{hem_belt * 1000:.1f} mm; pushed off what lies under it for {lace_pushed} rounds of 0.5 mm")
print(f"OUT nipple covered: top edge {top_over_nipple * 1000:.1f} mm above it; cup surface "
      f"{(cover_hit - NIPPLE).length * 1000:.1f} mm in front")
print(f"OUT self crossings {own}; pairs {gate_pairs or 'none'}; with the v1 vest pieces (rebuilt in 3d) "
      f"{v1_pairs or 'none'}; facing rings pushed in for {facing_pushed} rounds of 0.5 mm")
print(f"OUT done in {time.time() - T0:.0f} s")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
