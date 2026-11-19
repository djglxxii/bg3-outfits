"""Dorothy boots: black platform combat boots after the user's photo, for HUM_F (camp shoes, dorothy-boots).

Reference: projects/dorothy-boots/art/source/reference/combat-boot-style.webp (2026-11-17). The first
build, an ankle boot with a long toe on a thin sole, looked like clown shoes in game; the user asked to
match this photo as closely as possible. Its features, all modelled here:
- a platform: a rope welt bead, a grey midsole stripe, a lugged outsole flaring out at the ground, a heel
  step with a notch under the arch, toe spring
- a round toe on the platform, a vamp rising to the lacing, a padded collar, a tongue standing above it
- five eyelets and three speed hooks a side, round laces criss-crossed and tied in a bow
- a pull tab at the back, a riveted strap high on the outer side, a heel strap with a rivet at each end

Proportions were read off the photo with a coordinate grid (heights compared at the same depth, the heel
and the back of the collar), then scaled to the body: the heel platform stays under the visible leg's
lowest point (0.095), which caps it at about 6.6 cm and puts the collar at 0.18. Length and width follow
Phantom of Ruins (docs/third-party-mod-study.md), which the user found close to the photo: the toe 1.7 cm
past the bare foot's toes, 11.6 cm across the ball at the outsole.

The flat foot is hidden in game, so the boot is shaped as a boot rather than around the foot: the boots
mask `feet` (the body below z 0.095-0.100), and nothing worn goes lower. The stockings are footless and
end at z 0.088 inside the shaft, as Phantom of Ruins' pantyhose does. The boot encloses all of what stays
visible: the stocking, and the bare leg (z >= Z_BODY) for boots worn without the clothes. (A stocking foot
hidden by a `Pants` code failed in game: docs/validation.md, Dorothy mask test.)

The upper is a solid: a smooth union of a shaft (the stocking's horizontal sections, offset) and a foot
(a rounded box in each upright section), cut flat at the insole line, the platform's top. Rings
perpendicular to a spine (upright shaft, an arc through the ankle, the foot line, a toe cap) find its
surface by ray marching, as the stockings' rings find the leg. The sole is a profile swept around the
upper's footprint and closed by a footbed and an underside with transverse lug bars. Trims lie on the
upper and settle until nothing crosses. Each boot is built in side-local coordinates (x mirrored for the
right leg, +x is the outer side) from that leg's own stocking, then mirrored back.

Objects (collection DOR_Footwear), each holding both boots:
  DOR_BootUpper    shaft, heel counter, vamp, toe box, tongue, padded collar (Leather_Primary)
  DOR_BootSole     platform: rope welt, midsole stripe, lugged outsole, footbed (Leather_Secondary)
  DOR_BootFacings  leather trims: eyelet facings, side strap, heel strap, pull tab (Leather_Primary)
  DOR_BootEyelets  metal: eyelets, speed hooks, rivets (Metal_Primary)
  DOR_BootLaces    round laces and a bow (Leather_Secondary)

  blender.cmd --background reference/game/workbench/dorothy.blend --python-exit-code 1
      --python tools/create_dorothy_boots.py -- [--save] [--freeze-stocking]

The stocking the boots are shaped from is the v1 stocking, frozen in
projects/dorothy-boots/art/source/stocking-under-boots.json (STOCK_FILE below), so a rebuilt stocking
doesn't change the finished boots. Its clearance report reads the live DOR_Stockings.
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
LANDMARKS = next((a.split("=", 1)[1] for a in ARGS if a.startswith("--landmarks=")), None)   # JSON out
# The shaft and the pull tab are shaped from the stocking's lower leg. That input is frozen in a data file
# (the v1 stocking, 2026-11-15), so rebuilding the stockings never changes these finished boots. Clearance
# is still reported against the live DOR_Stockings. --freeze-stocking rewrites the file from the live mesh,
# which changes the boots: only for a deliberate boot rebuild.
STOCK_FILE = Path(__file__).resolve().parents[1] / "projects/dorothy-boots/art/source/stocking-under-boots.json"
STOCK_Z_MIN_BELOW = 0.40          # keep triangles that reach below this: the shaft reads 0.105-0.225, the
FREEZE_STOCKING = "--freeze-stocking" in ARGS      # visible stocking z < 0.35
MM = 0.001
COLL = "DOR_Footwear"

# Hidden line: the body's feet region ends between 0.095 and 0.100 (docs/outfit-art-workflow.md, body hide
# regions). The whole stocking is visible.
Z_BODY = 0.095
FOOT_TOE_Y, FOOT_HEEL_Y = 0.146, -0.103     # the bare HUM_F foot's extremes (for the report)

# ------------------------------------------------------------------------------- platform
# Photo, right boot: at the heel the platform is 0.63 of the shaft above it; at the toe the toe box is
# 0.6 of the platform; the heel platform is about 1.35 x the toe's (perspective-corrected). Scaled to a
# 6.6 cm heel platform.
ZI_CTRL = ((-0.14, 0.066), (-0.060, 0.066), (-0.035, 0.065), (-0.015, 0.060), (0.005, 0.054),
           (0.030, 0.0495), (0.070, 0.049), (0.095, 0.050), (0.115, 0.053), (0.135, 0.057),
           (0.170, 0.062))                                                         # insole: platform top
ZB_CTRL = ((-0.14, 0.0), (-0.028, 0.0), (-0.023, 0.013), (-0.018, 0.0155), (-0.010, 0.014),
           (-0.002, 0.008), (0.006, 0.002), (0.011, 0.0), (0.090, 0.0), (0.110, 0.003),
           (0.130, 0.008), (0.150, 0.014), (0.170, 0.021))                         # underside
# The sole's profile, offsets outward from the upper's footprint. Photo, at the ball (102 px of platform,
# about 0.49 mm/px): a black welt ledge 10 px, the rope bead 18 px, the grey stripe 28 px, the black outsole
# 44 px; the welt, bead and stripe keep their height round the boot and the outsole takes the rest (3.7 cm at
# the heel, 2.1 cm at the ball).
WELT_BAND, WELT_OUT = 5.0 * MM, 3.0 * MM          # the welt ledge under the upper: height, how far it stands out
RB = 4.5 * MM                    # rope bead radius: 9 mm tall
LEDGE = 5.5 * MM                 # the bead's outermost point
MID, MID_BAND = 4.5 * MM, 14.0 * MM              # the grey stripe's offset and height
OUT_TOP, OUT_BOT = 5.5 * MM, 8.75 * MM           # the outsole flares to OUT_BOT at the ground: 11.6 cm ball
SOLE_BEV, SOLE_INNER, SOLE_GAP = 1.5 * MM, 2.0 * MM, 0.3 * MM
# Photo: slots in the outsole's side 42 px apart and 15 px tall at the ball, about 21 mm and 7.5 mm.
LUG_PITCH, LUG_LAND, LUG_WALL = 21 * MM, 16 * MM, 1.5 * MM  # along the edge: land, wall, groove, wall
LUG_DEPTH, LUG_INSET, LUG_NOTCH = 7 * MM, 1.5 * MM, 10 * MM  # groove height, inset at the edge, notch top
NOTCH_Y = (-0.031, 0.014)        # no lugs under the arch notch; stations every 1 mm there
TOE_ARC, HEEL_ARC = 0.030, 0.035  # the ends swept along the outline; between them, stations by y
ACROSS = 8                       # columns across the footbed and the underside

# ------------------------------------------------------------------------------- collar and tongue
# A camera solved from the photo (landmarks: lacing rows, rivets, tab, tongue, sole ends) fitted a collar at
# 0.176 badly: the lacing, tongue and straps all sat low. The photo's back-of-heel ratio (platform 0.55-0.6 of
# the shaft) allows 0.186.
COLLAR_BACK, COLLAR_FRONT = 0.186, 0.191
TONGUE, TONGUE_W = 0.020, 0.45   # the tongue stands 2 cm above the collar (photo); half-width (radians)
# The photo's tongue top stands over the top hooks: it leans back about 1.5 cm. With a leg inside, and the
# rolled top turned in by COLLAR_T, 2 mm keeps it about 3 mm off the stocking (4 mm left 1.3 mm).
TONGUE_LEAN = 2 * MM
COLLAR_FACING, COLLAR_T, COLLAR_PAD = 0.007, 3.6 * MM, 2.0 * MM   # turned-in depth, thickness, padding bulge
ROLL = ((0.3 * MM, 1.6 * MM), (-1.8 * MM, 2.6 * MM), (-COLLAR_T, 1.6 * MM))   # the rolled top: out, up
N_COLLAR_MID = 2                 # rows between the top shaft ring and the collar line (the tongue is tall)
# The shaft rings run down to Z_ARC, where an arc through the ankle bends them onto the foot line. Its
# radius must stay above SPINE_FRONT_GAP or rings cross at the instep: over a 5 cm platform the foot line
# runs about 3.5 cm higher than over the first build's thin sole, so the arc starts at 0.145, not 0.125.
Z_SPINE_TOP, Z_ARC = 0.180, 0.145

# ------------------------------------------------------------------------------- foot
# An upright rounded box per y (centre XC, half-width A at its widest, top ZT), widest HW above the insole;
# a toe ellipse from Y_TC to the tip. Photo: the toe box rises about 2.7 cm over the platform at the toe,
# the vamp climbs to about 4 cm over it at the lowest eyelet.
XC_CTRL = ((-0.10, 0.0975), (0.000, 0.1015), (0.080, 0.1045), (0.140, 0.1010), (0.170, 0.0990))
A_CTRL = ((-0.10, 0.0340), (-0.050, 0.0385), (0.000, 0.0435), (0.040, 0.0490), (0.080, 0.0515),
          (0.110, 0.0505), (0.130, 0.0470), (0.150, 0.0420))
ZT_CTRL = ((-0.10, 0.1200), (-0.020, 0.1220), (0.020, 0.1080), (0.040, 0.0935), (0.060, 0.0855),
           (0.080, 0.0835), (0.100, 0.0830), (0.120, 0.0825), (0.140, 0.0812))
Y_FOOT_BACK, Y_HC, Y_TC, Y_TIP = -0.085, -0.035, 0.125, 0.154   # the box rounds off behind Y_HC, ahead of Y_TC
PT, PT_H = 0.60, 0.30            # toe rounding exponents in plan and height (1 = elliptic; lower is blunter):
                                 # the photo's toe stands tall almost to the tip
HW, HB, NT, NB = 7 * MM, 11 * MM, 2.3, 4.0
FOOT_TOP = max(z for _, z in ZT_CTRL)
K_FILLET = 0.020                 # smooth-union radius between shaft and foot (the instep)
DROP = 0.012                     # the sampled solid runs this far below the insole line before its own cut


# The shaft: the stocking's convex section + an offset growing to 9 mm at the collar (the photo's shaft
# stands off the leg), a heel counter bulge at the back below the ankle, a padded collar. Below Z_TUBE the
# shaft is never narrower than its section there: the photo's shaft is a straight tube down to the heel
# counter and the instep, not following the leg in at the ankle.
def shaft_off(z):
    return 4.5 * MM + 4.5 * MM * min(1.0, max(0.0, (z - 0.11) / 0.06))


Z_TUBE, K_TUBE = 0.150, 0.006    # tube section height; smooth-union radius where the leg's section meets it
BULGE_BACK, BULGE_SIDE = 12 * MM, 3 * MM
SPINE_FRONT_GAP = 0.028          # shaft spine this far behind the shaft front
COLS, NR = 64, 256               # 32 columns put four across the tongue and peaked its flat top
# The arc's rings fan round the ankle, so the step is measured 0.17 m out from its centre: 0.020 left them
# 16.5 mm apart at the back of the heel, where the shaft creases when the foot points down, and the heel
# strap over that crease crossed the upper in toe-off and kneeling poses (skin_dorothy_boots.py).
RING_STEP_SHAFT, RING_STEP_FOOT, RING_STEP_ARC_OUT = 0.012, 0.011, 0.010
TOE_AXIS_DROP = 0.015            # the toe rings' hinge line lies this far under the insole line at Y_TC
TOE_STEP = 0.009                 # spacing of the toe rings at their farthest point from the hinge

# ------------------------------------------------------------------------------- lacing
LIFT = 0.25 * MM
LACE_Y0 = 0.062                  # the facings start on the vamp here (photo: just behind the toe box)
LACE_RING_AHEAD = 1.5 * MM       # a foot ring crosses the front centre line this far ahead of it (build_upper)
FACING_W, FACING_T = 12 * MM, 1.4 * MM
FACING_STATIONS = 24
FACING_TOP_GAP = 2.5 * MM        # facings stop this far below the front collar line
GAP0, GAP1 = 4.5 * MM, 9.0 * MM  # half gap between the facings at the bottom and the top
N_EYELETS, N_HOOKS = 5, 2        # photo: five eyelets, then two speed hooks, on both boots
ROWS_SPAN = (0.06, 0.93)         # the lacing rows along the facing
# Photo: eyelet rings about 17 px (8 mm) across; each speed hook is such a ring with a teardrop hook plate
# beside it, its round end toward the lacing, the lace passing under it; laces about 3.5 mm thick.
EYELET = dict(r=4.0 * MM, sides=12, profile=((0.80, 0.80), (0.55, 0.65), (0.0, 0.20)))   # grommet
EYELET_IN = 4.5 * MM             # eyelet centres from the facing's inner edge
HOOK_SHIFT = 2.0 * MM            # a hook's ring sits this much further out on the facing than an eyelet
HOOK_POST, HOOK_H = 1.3 * MM, 5.0 * MM            # post radius; the plate's underside above the facing
HOOK_L, HOOK_TIP, HOOK_PLATE_T = 5.0 * MM, 3.0 * MM, 1.0 * MM   # post to round end, its radius, thickness
LACE_R, LACE_CLEAR = 1.75 * MM, 0.3 * MM
LACE_SLACK = 2.0 * MM            # photo: the crossings stand off the tongue; each lace arches this much mid-way
LACE_SIDES = 8                   # 6 read as kinked in close-ups

# ------------------------------------------------------------------------------- straps, tab, rivets
# Ring angles: 0 back, pi/2 outer side, pi front. Heights from the photo, as fractions of the shaft at the
# back (platform top 0.066 to collar 0.176).
STRAP_T = 2.0 * MM
SIDE_STRAP = dict(a=(2.40, 1.17), z=(0.143, 0.169))    # from beside the facings round to the outer back
HEEL_STRAP = dict(a=1.75, z_back=0.094, z_end=0.117, w=0.016)   # wraps the heel counter, ends at the ankles
RIVET = dict(r=2.8 * MM, sides=12, profile=((0.92, 0.6), (0.6, 1.1), (0.0, 1.3)))
# Pull tab, photo: a loop rising 40 px (1.8 cm) above the back of the collar; its inner layer goes into the
# boot. TAB_IN: how far the inner layer runs down the collar's turned-in facing.
TAB_W, TAB_T, TAB_UP, TAB_LOW, TAB_IN = 13 * MM, 1.8 * MM, 0.018, 0.014, 0.005
TAB_CLEAR = 3.0 * MM             # the loop leans back until its inner layer is this far off the stocking


# =============================================================================== helpers
def pchip(ctrl):
    xs = np.array([c[0] for c in ctrl], float)
    ys = np.array([c[1] for c in ctrl], float)
    h = np.diff(xs)
    d = np.diff(ys) / h
    m = np.zeros_like(ys)
    m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(xs) - 1):
        if d[i - 1] * d[i] <= 0:
            m[i] = 0.0
        else:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    xs_l, ys_l, h_l, m_l = xs.tolist(), ys.tolist(), h.tolist(), m.tolist()

    def f(x):
        if x <= xs_l[0]:
            return ys_l[0]
        if x >= xs_l[-1]:
            return ys_l[-1]
        i = int(np.searchsorted(xs, x)) - 1
        t = (x - xs_l[i]) / h_l[i]
        t2, t3 = t * t, t * t * t
        return ((2 * t3 - 3 * t2 + 1) * ys_l[i] + (t3 - 2 * t2 + t) * h_l[i] * m_l[i]
                + (-2 * t3 + 3 * t2) * ys_l[i + 1] + (t3 - t2) * h_l[i] * m_l[i + 1])
    return f


z_i, z_b = pchip(ZI_CTRL), pchip(ZB_CTRL)
XC, AW, ZT = pchip(XC_CTRL), pchip(A_CTRL), pchip(ZT_CTRL)


def smoothstep(e0, e1, x):
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def convex_hull(points):
    pts = sorted(set(points))
    if len(pts) < 3:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def poly_centroid(poly):
    area = cx = cy = 0.0
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        c = x0 * y1 - x1 * y0
        area += c
        cx += (x0 + x1) * c
        cy += (y0 + y1) * c
    area *= 0.5
    return (cx / (6 * area), cy / (6 * area))


def ray_poly(o, d, poly):
    best = None
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        ex, ey = x1 - x0, y1 - y0
        den = d[0] * ey - d[1] * ex
        if abs(den) < 1e-12:
            continue
        t = ((x0 - o[0]) * ey - (y0 - o[1]) * ex) / den
        s = ((x0 - o[0]) * d[1] - (y0 - o[1]) * d[0]) / den
        if t > 0 and -1e-9 <= s <= 1 + 1e-9:
            best = t if best is None else min(best, t)
    return best


def newell(vs, face):
    n = Vector()
    for a, b in zip(face, face[1:] + face[:1]):
        p, q = vs[a], vs[b]
        n += Vector(((p.y - q.y) * (p.z + q.z), (p.z - q.z) * (p.x + q.x), (p.x - q.x) * (p.y + q.y)))
    return n


class Part:
    """A mesh under construction. Each face carries a region tag (REGIONS), written to the face attribute
    DOR_Region, so the UV and texture stages can find the sole's bands."""
    def __init__(self):
        self.verts, self.faces, self.tags = [], [], []

    def add(self, vs, fs, tags=None):
        base = len(self.verts)
        self.verts += [Vector(v) for v in vs]
        self.faces += [tuple(i + base for i in f) for f in fs]
        self.tags += list(tags) if tags is not None else [0] * len(fs)
        return base

    def extend(self, other):
        self.add(other.verts, other.faces, other.tags)


REGIONS = dict(none=0, rope=1, stripe=2, outsole=3, welt=4)
# sole_profile's spans, by the index of the point they start at: 0 the footbed edge, 1-2 the welt ledge,
# 3-9 the rope bead (under the ledge to under the bead), 10 the stripe, 11 on the outsole
PROFILE_BANDS = ["none", "welt", "welt"] + ["rope"] * 7 + ["stripe"] + ["outsole"] * 4
BEAD_OUT, EDGE_OUT = 6, 14       # profile points: the bead's outermost line, the outsole's bottom edge


def tree(part):
    return BVHTree.FromPolygons(part.verts, part.faces, all_triangles=False)


def tree_any(verts, faces):
    """A BVH holding every fan triangulation of each polygon. The export may split a non-planar quad along
    either diagonal (mirroring the right boot reverses its faces and flips the split), so clearances are
    checked against all of them."""
    tris, owner = [], []
    for i, f in enumerate(faces):
        n = len(f)
        fan = [f] if n == 3 else [(f[s], f[(s + k) % n], f[(s + k + 1) % n]) for s in range(n) for k in range(1, n - 1)]
        tris += fan
        owner += [i] * len(fan)
    return BVHTree.FromPolygons(verts, tris, all_triangles=True), owner


def any_tree(part):
    return tree_any(part.verts, part.faces)[0]


# =============================================================================== scene data
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
live_stock = bpy.data.objects.get("DOR_Stockings")
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")


def world(o):
    m = o.data
    m.calc_loop_triangles()
    V = [o.matrix_world @ v.co for v in m.vertices]
    T = [tuple(t.vertices) for t in m.loop_triangles]
    return V, T


def lower_leg(V, T):
    """The stocking triangles that reach below STOCK_Z_MIN_BELOW, in their original order, reindexed."""
    keep = [t for t in T if min(V[i].z for i in t) < STOCK_Z_MIN_BELOW]
    used = sorted({i for t in keep for i in t})
    new = {old: k for k, old in enumerate(used)}
    return [V[i] for i in used], [tuple(new[i] for i in t) for t in keep]


BODY_V, BODY_T = world(body)
if FREEZE_STOCKING:
    fv, ft = lower_leg(*world(live_stock))
    STOCK_FILE.write_text(json.dumps({
        "source": "DOR_Stockings, world space, triangles reaching below z %.2f" % STOCK_Z_MIN_BELOW,
        "verts": [[float(c) for c in v] for v in fv], "tris": [list(t) for t in ft]}) + "\n", encoding="utf-8")
    print(f"OUT froze {len(ft)} stocking triangles into {STOCK_FILE}")
_frozen = json.loads(STOCK_FILE.read_text(encoding="utf-8"))
STOCK_V = [Vector(v) for v in _frozen["verts"]]
STOCK_T = [tuple(t) for t in _frozen["tris"]]
LIVE_V, LIVE_T = lower_leg(*world(live_stock)) if live_stock else (STOCK_V, STOCK_T)
_col = body.data.color_attributes[0]
_g = np.zeros(len(BODY_V))
for loop in body.data.loops:                        # BYTE_COLOR reads back ~151 for the vanilla code 150
    _g[loop.vertex_index] = _col.data[loop.index].color[1] * 255
BODY_FEET = np.abs(_g - 150.5) < 2.5


def local(v, side):
    return Vector((v.x * side, v.y, v.z))


def side_data(side):
    """This leg's stocking and body in side-local coordinates (x mirrored for the right leg)."""
    sv = [local(v, side) for v in STOCK_V]
    st = [t for t in STOCK_T if all(sv[i].x > 0.02 for i in t)]
    bv = [local(v, side) for v in BODY_V]
    bt = [t for t in BODY_T if all(bv[i].x > 0.02 for i in t) and all(bv[i].z < 0.35 for i in t)]
    visible_st = [t for t in st if all(sv[i].z < 0.35 for i in t)]
    visible_bt = [t for t in bt if not all(BODY_FEET[i] for i in t)]
    lv = [local(v, side) for v in LIVE_V]                # the current stocking, for the clearance report
    live_vis = [t for t in LIVE_T if all(lv[i].x > 0.02 and lv[i].z < 0.35 for i in t)]
    return dict(stock=BVHTree.FromPolygons(sv, st, all_triangles=True), stock_v=sv,
                vis_stock=BVHTree.FromPolygons(sv, visible_st, all_triangles=True),
                live_vis_stock=BVHTree.FromPolygons(lv, live_vis, all_triangles=True),
                vis_body=BVHTree.FromPolygons(bv, visible_bt, all_triangles=True))


# =============================================================================== the solid
SHAFT_Z = [round(0.105 + 0.005 * i, 3) for i in range(25)]       # 0.105 .. 0.225
ANG = 360


class Solid:
    def __init__(self, data):
        self.c, self.r = [], []
        for z in SHAFT_Z:
            o = (0.0975, -0.058)
            for _ in range(2):
                pts = []
                for k in range(ANG):
                    a = math.tau * k / ANG
                    d = Vector((math.cos(a), math.sin(a), 0.0))
                    hit, _, _, _ = data["stock"].ray_cast(Vector((o[0], o[1], z)), d, 0.2)
                    if hit is not None:
                        pts.append((round(hit.x, 6), round(hit.y, 6)))
                hull = convex_hull(pts)
                o = poly_centroid(hull)
            self.c.append(o)
            self.r.append([ray_poly(o, (math.cos(math.tau * k / ANG), math.sin(math.tau * k / ANG)), hull)
                           for k in range(ANG)])

    def section(self, x, y, z):
        """Polar position about the stocking section's centre at z: (r, angle, dy from the centre, hull radius
        at that angle)."""
        zc = min(max(z, SHAFT_Z[0]), SHAFT_Z[-1])
        f = (zc - SHAFT_Z[0]) / 0.005
        i = min(int(f), len(SHAFT_Z) - 2)
        w = f - i
        cx = self.c[i][0] * (1 - w) + self.c[i + 1][0] * w
        cy = self.c[i][1] * (1 - w) + self.c[i + 1][1] * w
        dx, dy = x - cx, y - cy
        r = math.hypot(dx, dy)
        th = math.atan2(dy, dx) % math.tau
        fk = th / math.tau * ANG
        k = int(fk) % ANG
        k1 = (k + 1) % ANG
        u = fk - int(fk)
        R0 = self.r[i][k] * (1 - u) + self.r[i][k1] * u
        R1 = self.r[i + 1][k] * (1 - u) + self.r[i + 1][k1] * u
        return r, th, dy, R0 * (1 - w) + R1 * w

    def f_shaft(self, x, y, z):
        f = self.f_leg(x, y, z)
        if z < Z_TUBE:
            r, _, _, R = self.section(x, y, Z_TUBE)
            t = r - R - shaft_off(Z_TUBE)
            k = K_TUBE * smoothstep(Z_TUBE, Z_TUBE - 0.015, z)          # none at Z_TUBE: no step there
            h = max(k - abs(f - t), 0.0) / k if k > 0 else 0.0
            f = min(f, t) - h * h * k / 4
        return f

    def f_leg(self, x, y, z):
        r, th, dy, R = self.section(x, y, z)
        R += shaft_off(z)
        cb = max(0.0, -dy / r) if r > 1e-9 else 0.0          # cos of the angle from straight back
        R += (1 - smoothstep(0.075, 0.115, z)) * (BULGE_BACK * cb ** 3 + BULGE_SIDE * cb)
        pad = COLLAR_PAD * smoothstep(COLLAR_BACK - 0.024, COLLAR_BACK - 0.010, z)
        lean = TONGUE_LEAN * smoothstep(COLLAR_FRONT - 0.010, COLLAR_FRONT + TONGUE, z)
        if pad > 0 or lean > 0:
            front = math.exp(-(((th - math.pi / 2 + math.pi) % math.tau - math.pi) / 0.6) ** 4)
            R += pad * (1 - front) - lean * front     # no padding on the tongue (front, +y); it leans back
        return r - R

    @staticmethod
    def f_foot(x, y, z):
        if y <= Y_FOOT_BACK or y >= Y_TIP:
            # beyond the foot's ends: a lower bound on the distance that counts height too. Without the
            # height term this was a wall on the y = Y_FOOT_BACK plane all the way up the leg, and the fillet
            # with the shaft grew a sliver of solid wherever the collar's back crossed it (an inner-back fold).
            return max(Y_FOOT_BACK - y, y - Y_TIP, z - FOOT_TOP) + 0.001
        zb = z_i(y)
        zt, a, hb = ZT(y), AW(y), HB
        if y > Y_TC:
            # toe: the section narrows to the tip and keeps its height until close to it (PT_H < PT), so the
            # front is a tall blunt dome; its widest line comes down to the insole line at the tip, so the
            # nose never overhangs the welt
            s = math.sqrt(max(0.0, 1 - ((y - Y_TC) / (Y_TIP - Y_TC)) ** 2))
            if s < 1e-4:
                return 0.001
            a *= s ** PT
            zt = zb + (zt - zb) * s ** PT_H
        elif y < Y_HC:                   # heel: rounded in plan, tucked inside the shaft's heel counter
            s = math.sqrt(max(0.0, 1 - ((Y_HC - y) / (Y_HC - Y_FOOT_BACK)) ** 2))
            if s < 1e-4:
                return 0.001
            a *= s ** 0.5
        zw = zb + min(HW, 0.4 * (zt - zb))
        u = abs(x - XC(y)) / a
        if z >= zw:
            v = (z - zw) / (zt - zw)
            rho = (u ** NT + v ** NT) ** (1 / NT)
            return (rho - 1) * min(a, zt - zw)
        v = (zw - z) / hb
        rho = (u ** NB + v ** NB) ** (1 / NB)
        return (rho - 1) * min(a, hb)

    def f(self, p):
        """The boot's solid, open below: it runs DROP under the insole line, so the rings sample a smooth
        wall where the upper meets the welt. clip_upper then cuts the mesh exactly at the insole line."""
        x, y, z = p
        a, b = self.f_shaft(x, y, z), self.f_foot(x, y, z)
        h = max(K_FILLET - abs(a - b), 0.0) / K_FILLET
        u = min(a, b) - h * h * K_FILLET / 4
        return max(u, z_i(y) - DROP - z)

    def march(self, S, d, tmax=0.30, step=0.002):
        assert self.f(S) < 0, f"spine point {tuple(round(c, 4) for c in S)} lies outside the boot"
        t0, t = 0.0, step
        while t < tmax:
            if self.f(S + d * t) > 0:
                lo, hi = t0, t
                for _ in range(22):
                    mid = (lo + hi) / 2
                    if self.f(S + d * mid) > 0:
                        hi = mid
                    else:
                        lo = mid
                return S + d * hi
            t0, t = t, t + step
        raise RuntimeError(f"ray from {tuple(S)} along {tuple(d)} never left the boot")


# =============================================================================== upper
def frame(T):
    T = T.normalized()
    return T, Vector((0.0, T.z, -T.y)).normalized(), Vector((1.0, 0.0, 0.0))


def resample_ring(S, Bk, Xs, hits):
    """COLS points spaced evenly by length on each half (lateral 0..pi, medial pi..2pi); returns points
    and their angles."""
    out, angs = [], []
    half = NR // 2
    for lo in (0, half):
        seg = hits[lo:lo + half + 1] if lo == 0 else hits[half:] + hits[:1]
        cum = [0.0]
        for p, q in zip(seg, seg[1:]):
            cum.append(cum[-1] + (q - p).length)
        for j in range(COLS // 2):
            s = cum[-1] * j / (COLS // 2)
            k = max(0, min(len(seg) - 2, int(np.searchsorted(cum, s, side="right")) - 1))
            w = (s - cum[k]) / max(cum[k + 1] - cum[k], 1e-12)
            p = seg[k].lerp(seg[k + 1], w)
            out.append(p)
            q = p - S
            angs.append(math.atan2(q.dot(Xs), q.dot(Bk)) % math.tau)
    return out, angs


def ring_at(solid, S, T):
    T, Bk, Xs = frame(T)
    hits = [solid.march(S, Bk * math.cos(math.tau * k / NR) + Xs * math.sin(math.tau * k / NR)) for k in range(NR)]
    pts, angs = resample_ring(S, Bk, Xs, hits)
    return dict(S=S, T=T, Bk=Bk, Xs=Xs, pts=pts, angs=angs)


def collar_h(phi):
    """The collar line by ring angle (0 back, pi front): a little higher at the front, and the tongue, a
    flat-topped rise with steep sides, standing above it."""
    dphi = (phi % math.tau) - math.pi
    return (COLLAR_BACK + (COLLAR_FRONT - COLLAR_BACK) * (1 - math.cos(phi)) / 2
            + TONGUE * math.exp(-(dphi / TONGUE_W) ** 4))


def clip_upper(vs, fs, snap=0.4 * MM):
    """Keep the part of the shell above the insole line (g = z - z_i(y) >= 0). Vertices within `snap` of
    the line move onto it, so no sliver faces; edges that cross it get one vertex on it, shared by both
    faces. The result has an exact open bottom edge on the line; the sole's top closes the boot."""
    g_of = lambda p: p.z - z_i(p.y)
    vs = [v.copy() for v in vs]
    g = [g_of(v) for v in vs]
    for i, v in enumerate(vs):
        if abs(g[i]) < snap:
            v.z -= g[i]
            g[i] = 0.0
    cut = {}

    def on_edge(a, b):
        key = (min(a, b), max(a, b))
        if key not in cut:
            pa, pb, ga = vs[a], vs[b], g[a]
            lo, hi = 0.0, 1.0
            for _ in range(30):
                mid = (lo + hi) / 2
                if (g_of(pa.lerp(pb, mid)) > 0) == (ga > 0):
                    lo = mid
                else:
                    hi = mid
            p = pa.lerp(pb, (lo + hi) / 2)
            p.z -= g_of(p)
            cut[key] = len(vs)
            vs.append(p)
            g.append(0.0)
        return cut[key]
    out = []
    for f in fs:
        poly = []
        for k in range(len(f)):
            a, b = f[k], f[(k + 1) % len(f)]
            if g[a] >= 0:
                poly.append(a)
            if g[a] * g[b] < 0:
                poly.append(on_edge(a, b))
        poly = [p for k, p in enumerate(poly) if p != poly[k - 1]]
        if len(set(poly)) >= 3 and any(g[p] > 0 for p in poly):
            out.append(tuple(poly))
    used = sorted({i for f in out for i in f})
    remap = {old: new for new, old in enumerate(used)}
    return [vs[i] for i in used], [tuple(remap[i] for i in f) for f in out]


def build_upper(solid):
    # spine: upright through the shaft, SPINE_FRONT_GAP behind its front at the arc's start
    c = solid.c[SHAFT_Z.index(Z_ARC)]
    front = solid.march(Vector((c[0], c[1], Z_ARC)), Vector((0, 1, 0)))
    xs, ys = c[0], front.y - SPINE_FRONT_GAP
    rings = []
    down = Vector((0, 0, -1))
    n_sh = max(1, math.ceil((Z_SPINE_TOP - Z_ARC) / RING_STEP_SHAFT))
    for k in range(n_sh):
        rings.append(ring_at(solid, Vector((xs, ys, Z_SPINE_TOP - (Z_SPINE_TOP - Z_ARC) * k / n_sh)), down))
    # foot line through the sections' mid-heights; an arc tangent to the spine and to it
    ya, yb = 0.03, 0.115
    za, zb = (z_i(ya) + ZT(ya)) / 2, (z_i(yb) + ZT(yb)) / 2
    k = (zb - za) / (yb - ya)
    z0 = za - k * ya
    A = Vector((xs, ys, Z_ARC))
    r = (A.z - z0 - k * A.y) / (math.sqrt(1 + k * k) + k)
    assert r > SPINE_FRONT_GAP * 1.5, f"ankle arc radius {r:.4f} too small: raise Z_ARC"
    cy, cz = A.y + r, A.z
    th_end = math.acos(-k / math.sqrt(1 + k * k))
    B_y = cy - r * math.cos(th_end)
    n_arc = max(8, math.ceil((r + 0.10) * th_end / RING_STEP_ARC_OUT))
    for i in range(n_arc + 1):
        th = th_end * i / n_arc
        y = cy - r * math.cos(th)
        S = Vector((xs + (XC(y) - xs) * i / n_arc, y, cz - r * math.sin(th)))
        rings.append(ring_at(solid, S, Vector((0, math.sin(th), -math.cos(th)))))
    T_foot = Vector((0, 1, k)).normalized()
    foot_ring = lambda y: ring_at(solid, Vector((XC(y), y, z0 + k * y)), T_foot)
    # One foot ring runs across the vamp at the lacing's lower end (LACE_RING_AHEAD ahead of LACE_Y0 on the
    # front centre line, column COLS // 2), the rest evenly either side of it, so the Toes weight ramp lies
    # ahead of the facings' tip (skin_dorothy_boots.py).
    y_al = LACE_Y0 + LACE_RING_AHEAD
    for _ in range(6):
        y_al += LACE_Y0 + LACE_RING_AHEAD - foot_ring(y_al)["pts"][COLS // 2].y
    n1 = round((y_al - B_y) / RING_STEP_FOOT)
    if n1 >= 1 and Y_TC - y_al > RING_STEP_FOOT / 2:
        n2 = max(1, round((Y_TC - y_al) / RING_STEP_FOOT))
        ys_foot = ([B_y + (y_al - B_y) * i / n1 for i in range(1, n1 + 1)]
                   + [y_al + (Y_TC - y_al) * i / n2 for i in range(1, n2 + 1)])
    else:                                        # the lacing starts on the arc: even spacing
        n_foot = max(2, round((Y_TC - B_y) / RING_STEP_FOOT))
        ys_foot = [B_y + (Y_TC - B_y) * i / n_foot for i in range(1, n_foot + 1)]
    n_foot = len(ys_foot)
    for y in ys_foot:
        rings.append(foot_ring(y))
    # toe: ring planes fan forward about a lateral axis under the toe (outside the solid, below the insole
    # line), starting from the last foot ring's plane, until a ring lies wholly below the insole line.
    last = rings[-1]
    A = last["S"] + last["Bk"] * ((last["S"].z - (z_i(Y_TC) - TOE_AXIS_DROP)) / -last["Bk"].z)
    phi = math.atan2(-last["T"].z, last["T"].y)
    toe = []
    halve = 0
    while True:
        reach = max((p - A).length for p in (toe[-1] if toe else last)["pts"])
        step = TOE_STEP / reach / 2 ** halve
        phi += step
        T = Vector((0, math.cos(phi), -math.sin(phi)))
        U = Vector((0, math.sin(phi), math.cos(phi)))
        t, t_in = 0.0, None                      # the ring's centre: midway through the solid along U
        while t < 0.2:
            p = A + U * t
            p.x = XC(p.y)
            if solid.f(p) < 0:
                t_in = t if t_in is None else t_in
            elif t_in is not None:
                break
            t += 0.001
        S = A + U * ((t_in + t) / 2) if t_in is not None else A
        S.x = XC(S.y)
        if t_in is None or solid.f(S) >= 0:      # past the tip: step back with a finer step
            assert toe, "no toe rings"
            phi -= step
            halve += 1
            if halve > 6:
                break
            continue
        toe.append(ring_at(solid, S, T))
        if all(p.z < z_i(p.y) + 0.0003 for p in toe[-1]["pts"]):   # within clip_upper's snap of the line
            break
    apex = toe[-1]["S"]
    caps = [rg["pts"] for rg in toe]

    # collar: rows between the top shaft ring and the collar line (the tongue stands 1.6 cm above it),
    # a rolled, padded top, and a turned-in facing inside
    top = rings[0]
    top_pts, inner = [], []
    rims = [[] for _ in ROLL]
    mids = [[] for _ in range(N_COLLAR_MID)]
    up = Vector((0, 0, 1))
    for p, a in zip(top["pts"], top["angs"]):
        zc = collar_h(a)
        d = Vector((p.x - xs, p.y - ys, 0.0)).normalized()
        q = solid.march(Vector((xs, ys, zc)), d)
        top_pts.append(q)
        for m in range(N_COLLAR_MID):
            t = (m + 1) / (N_COLLAR_MID + 1)
            mids[m].append(solid.march(Vector((xs, ys, Z_SPINE_TOP + (zc - Z_SPINE_TOP) * t)), d))
        for m, (o, h) in enumerate(ROLL):
            rims[m].append(q + d * o + up * h)
        # the facing hangs inside the wall as it is at its own height, whichever way the wall leans
        inner.append(solid.march(Vector((xs, ys, zc - COLLAR_FACING)), d) - d * COLLAR_T)

    rows = ([inner] + list(reversed(rims)) + [top_pts] + list(reversed(mids))
            + [rg["pts"] for rg in rings] + caps)
    n_head = 1 + len(ROLL) + 1 + N_COLLAR_MID           # rows above the first shaft ring
    part = Part()
    vs = [v for row in rows for v in row] + [apex]
    fs = []
    for a in range(len(rows) - 1):
        for j in range(COLS):
            j1 = (j + 1) % COLS
            fs.append((a * COLS + j, a * COLS + j1, (a + 1) * COLS + j1, (a + 1) * COLS + j))
    ap = len(vs) - 1
    base = (len(rows) - 1) * COLS
    for j in range(COLS):
        fs.append((base + j, base + (j + 1) % COLS, ap))
    # outward winding: a shaft face must point away from the spine
    probe = fs[n_head * COLS + COLS // 4]
    cen = sum((vs[i] for i in probe), Vector()) / 4
    if newell(vs, list(probe)).dot(Vector((cen.x - xs, cen.y - ys, 0))) < 0:
        fs = [tuple(reversed(f)) for f in fs]
    part.add(*clip_upper(vs, fs))
    info = dict(spine=(round(xs, 4), round(ys, 4)), arc_r=round(r, 4), arc_deg=round(math.degrees(th_end), 1),
                arc_rings=n_arc + 1, foot_rings=n_foot, toe_rings=len(toe), rings=len(rows) + 1,
                arc_end_y=round(B_y, 4), lace_ring_y=round(y_al, 4) if n1 >= 1 else None)
    return part, rows, (xs, ys), info


# =============================================================================== sole
def footprint(solid, n=360):
    """The upper's outline just above the insole line, counter-clockwise in plan: rays in plan from a point
    inside the foot, each following the insole's height."""
    cx, cy = XC(0.02), 0.02
    g = lambda x, y: solid.f(Vector((x, y, z_i(y) + 0.0002)))
    assert g(cx, cy) < 0
    pts = []
    for k in range(n):
        a = math.tau * k / n
        dx, dy = math.cos(a), math.sin(a)
        t0, t = 0.0, 0.002
        while g(cx + dx * t, cy + dy * t) < 0:
            t0, t = t, t + 0.002
        for _ in range(24):
            mid = (t0 + t) / 2
            if g(cx + dx * mid, cy + dy * mid) < 0:
                t0 = mid
            else:
                t = mid
        pts.append((cx + dx * t, cy + dy * t))
    return pts


def smooth_closed(pts, passes):
    for _ in range(passes):
        n = len(pts)
        pts = [((pts[i - 1][0] + 2 * pts[i][0] + pts[(i + 1) % n][0]) / 4,
                (pts[i - 1][1] + 2 * pts[i][1] + pts[(i + 1) % n][1]) / 4) for i in range(n)]
    return pts


class Outline:
    """A closed counter-clockwise plan outline resampled every `step`: points, outward normals, arc length."""
    def __init__(self, pts, step=0.001):
        loop = pts + pts[:1]
        cum = [0.0]
        for a, b in zip(loop, loop[1:]):
            cum.append(cum[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        self.L = cum[-1]
        self.n = max(16, round(self.L / step))
        self.ds = self.L / self.n
        self.p = []
        k = 0
        for i in range(self.n):
            s = self.ds * i
            while cum[k + 1] < s:
                k += 1
            w = (s - cum[k]) / max(cum[k + 1] - cum[k], 1e-12)
            a, b = loop[k], loop[k + 1]
            self.p.append((a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w))
        self.nrm = []
        for i in range(self.n):
            a, b = self.p[i - 3], self.p[(i + 3) % self.n]
            tx, ty = b[0] - a[0], b[1] - a[1]
            ln = math.hypot(tx, ty)
            self.nrm.append((ty / ln, -tx / ln))

    def at(self, s):
        f = (s % self.L) / self.ds
        i = int(f) % self.n
        j = (i + 1) % self.n
        w = f - int(f)
        p = tuple(self.p[i][c] * (1 - w) + self.p[j][c] * w for c in (0, 1))
        nx, ny = (self.nrm[i][c] * (1 - w) + self.nrm[j][c] * w for c in (0, 1))
        ln = math.hypot(nx, ny)
        return p, (nx / ln, ny / ln)

    def cross(self, y, side):
        """Arc length where the outline crosses y on the side of larger (side 1) or smaller (-1) x."""
        best = None
        for i in range(self.n):
            a, b = self.p[i], self.p[(i + 1) % self.n]
            if (a[1] - y) * (b[1] - y) <= 0 and a[1] != b[1]:
                t = (y - a[1]) / (b[1] - a[1])
                x = a[0] + (b[0] - a[0]) * t
                if best is None or (x - best[0]) * side > 0:
                    best = (x, (i + t) * self.ds)
        return best[1]


def lug_pattern(u0, u1):
    """Sample positions from u0 to u1, both on a land, and their groove flag: whole lug pitches, each a
    land (three samples), a wall, a groove floor (two samples), a wall."""
    n = max(1, round((u1 - u0) / LUG_PITCH))
    p = (u1 - u0) / n
    k = p / LUG_PITCH
    land, wall = LUG_LAND * k, LUG_WALL * k
    out = []
    for i in range(n):
        b = u0 + p * i
        out += [(b, 0), (b + land / 2, 0), (b + land, 0), (b + land + wall, 1), (b + p - wall, 1)]
    out.append((u1, 0))
    return out


def edge_sag(upper):
    """How far the upper's open bottom edge, as meshed, dips under the insole line between its vertices
    (its chords cut under the curve)."""
    count = {}
    for f in upper.faces:
        for a, b in zip(f, f[1:] + f[:1]):
            k = (min(a, b), max(a, b))
            count[k] = count.get(k, 0) + 1
    on = lambda p: abs(p.z - z_i(p.y)) < 1e-5
    sag = 0.0
    for (a, b), n in count.items():
        p, q = upper.verts[a], upper.verts[b]
        if n == 1 and on(p) and on(q):
            for t in (0.25, 0.5, 0.75):
                r = p.lerp(q, t)
                sag = max(sag, z_i(r.y) - r.z)
    return sag


def sole_profile(px, py, nx, ny, g, top):
    """Points from the footbed's edge under the upper, out over the welt ledge and the rope bead, down the grey
    stripe and the flared outsole to the underside's edge (PROFILE_BANDS names each span). A groove sample
    (g) ends higher and set in: the lug notch."""
    out = []

    def P(d, z_fn):
        x, y = px + nx * d, py + ny * d
        out.append(Vector((x, y, z_fn(y))))
    P(-SOLE_INNER, top)
    P(0.8 * MM, top)
    z_w = lambda y: top(y) - WELT_BAND
    P(WELT_OUT, top)
    P(WELT_OUT, z_w)
    for ang in (75, 45, 15, -15, -45, -75):
        a = math.radians(ang)
        P(LEDGE - RB + RB * math.cos(a), lambda y, a=a: z_w(y) - RB + RB * math.sin(a))
    z_mid = lambda y: z_w(y) - 2 * RB - 0.3 * MM
    z_out = lambda y: z_mid(y) - MID_BAND
    z_lip = lambda y: z_out(y) - 0.6 * MM
    P(MID, z_mid)
    P(MID, z_out)
    P(OUT_TOP, z_lip)
    zl, zb0 = z_lip(py), z_b(py)
    flare = lambda z: OUT_TOP + (OUT_BOT - OUT_TOP) * (zl - z) / (zl - zb0 - SOLE_BEV)
    P(flare(zb0 + LUG_NOTCH), lambda y: z_b(y) + LUG_NOTCH)
    if g:
        d = flare(zb0 + LUG_DEPTH + SOLE_BEV) - LUG_INSET
        P(d, lambda y: z_b(y) + LUG_DEPTH + SOLE_BEV)
        P(d - SOLE_BEV, lambda y: z_b(y) + LUG_DEPTH)
    else:
        P(OUT_BOT, lambda y: z_b(y) + SOLE_BEV)
        P(OUT_BOT - SOLE_BEV, z_b)
    return out


def build_sole(solid, upper):
    """The platform: sole_profile swept around the upper's footprint (stations by y along the sides, so the
    lug bars run straight across; by arc length round the toe and heel), closed by the footbed and the
    underside: rows across between the sides, fans at the ends."""
    ol = Outline(smooth_closed(footprint(solid), 2))
    sag = edge_sag(upper)
    top = lambda y: z_i(y) - SOLE_GAP - sag
    ys = [p[1] for p in ol.p]
    y_h, y_t = min(ys) + HEEL_ARC, max(ys) - TOE_ARC
    st = (lug_pattern(y_h, NOTCH_Y[0])[:-1]
          + [(float(y), 0) for y in np.arange(NOTCH_Y[0], NOTCH_Y[1] - 1e-9, 0.001)]
          + lug_pattern(NOTCH_Y[1], y_t))
    n = len(st)
    sA = [ol.cross(y, 1) for y, _ in st]
    sB = [ol.cross(y, -1) for y, _ in st]

    def arc(s0, s1):
        D = (s1 - s0) % ol.L
        return [((s0 + u) % ol.L, g) for u, g in lug_pattern(0.0, D)[1:-1]]
    toe, heel = arc(sA[-1], sB[-1]), arc(sB[0], sA[0])
    ring = ([(sA[i], st[i][1]) for i in range(n)] + toe
            + [(sB[i], st[i][1]) for i in reversed(range(n))] + heel)
    iA = list(range(n))
    iB = [n + len(toe) + (n - 1 - i) for i in range(n)]
    i_toe = list(range(n, n + len(toe)))
    i_heel = list(range(2 * n + len(toe), len(ring)))
    V = []
    for s, g in ring:
        (px, py), (nx, ny) = ol.at(s)
        V += sole_profile(px, py, nx, ny, g, top)
    K = len(V) // len(ring)
    R = len(ring)
    side = [(j * K + k, j * K + k + 1, ((j + 1) % R) * K + k + 1, ((j + 1) % R) * K + k)
            for j in range(R) for k in range(K - 1)]
    j_ref = iA[n // 2]
    f_ref = side[j_ref * (K - 1) + PROFILE_BANDS.index("stripe")]     # the grey stripe on the outer side
    assert K - 1 == len(PROFILE_BANDS), "PROFILE_BANDS does not match sole_profile"
    (px, py), (nx, ny) = ol.at(ring[j_ref][0])
    if newell(V, list(f_ref)).dot(Vector((nx, ny, 0))) < 0:
        side = [tuple(reversed(f)) for f in side]

    def cap(level, z_fn, down):
        rows = []
        for i in range(n):
            a, b = iA[i] * K + level, iB[i] * K + level
            row = [a]
            for j in range(1, ACROSS):
                p = V[a].lerp(V[b], j / ACROSS)
                p.z = z_fn(p.y, st[i][1])
                row.append(len(V))
                V.append(p)
            rows.append(row + [b])
        quads = [(rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j])     # facing down
                 for i in range(n - 1) for j in range(ACROSS)]

        def fan(loop):
            cx = sum(V[k].x for k in loop) / len(loop)
            cy = sum(V[k].y for k in loop) / len(loop)
            c = len(V)
            V.append(Vector((cx, cy, z_fn(cy, 0))))
            return [(c, loop[j], loop[(j + 1) % len(loop)]) for j in range(len(loop))]   # facing up
        toe_loop = [rows[-1][0]] + [j * K + level for j in i_toe] + [rows[-1][-1]] + rows[-1][-2:0:-1]
        heel_loop = [rows[0][-1]] + [j * K + level for j in i_heel] + [rows[0][0]] + rows[0][1:-1]
        tris = fan(toe_loop) + fan(heel_loop)
        if down:
            return quads + [(a, c, b) for a, b, c in tris]
        return [tuple(reversed(q)) for q in quads] + tris
    tags = [REGIONS[PROFILE_BANDS[k]] for j in range(R) for k in range(K - 1)]
    footbed = cap(0, lambda y, g: top(y), False)
    under = cap(K - 1, lambda y, g: z_b(y) + LUG_DEPTH * g, True)
    F = side + footbed + under
    tags += [0] * len(footbed) + [REGIONS["outsole"]] * len(under)
    sole = Part()
    sole.add(V, F, tags)
    ys_v = [v.y for v in V]
    ball = 0.0
    for y in np.arange(0.045, 0.106, 0.005):
        xs_b = [v.x for v in V if abs(v.y - y) < 0.004]
        if xs_b:
            ball = max(ball, max(xs_b) - min(xs_b))
    info = dict(edge_sag_mm=round(sag / MM, 2), stations=n, ring=R, lugs_toe_heel=(len(toe) // 5, len(heel) // 5),
                toe_past_cm=round((max(ys_v) - FOOT_TOE_Y) * 100, 2),
                heel_past_cm=round((FOOT_HEEL_Y - min(ys_v)) * 100, 2), ball_cm=round(ball * 100, 2))
    y_br = NOTCH_Y[0] + 0.003                    # the heel block's front face at the ground, outer edge
    bead = [V[j * K + BEAD_OUT] for j in range(R)]
    edge = [V[j * K + EDGE_OUT] for j in range(R)]
    lm = {"toe bead": max(bead, key=lambda v: v.y), "heel bead": min(bead, key=lambda v: v.y),
          "toe bottom": max(edge, key=lambda v: v.y), "heel bottom": min(edge, key=lambda v: v.y),
          "heel breast outer": max((v for v in V if v.z < 0.002 and abs(v.y - y_br) < 0.003), key=lambda v: v.x)}
    return sole, info, lm


# =============================================================================== trims on the upper
def strap_n(sections, thick):
    """A strap lying on a surface. Each section lists (bottom point, normal) from its inner edge to its outer
    edge; the top surface shares vertices, the side walls and end caps have their own (hard edges)."""
    n, m = len(sections), len(sections[0])
    bot = [[p for p, _ in sec] for sec in sections]
    top = [[p + nrm * thick for p, nrm in sec] for sec in sections]
    V, F = [], []

    def face(q, out):
        if newell(V, q).dot(out) < 0:
            q.reverse()
        F.append(tuple(q))
    for s in range(n):
        V += top[s]
    for s in range(n - 1):
        for k in range(m - 1):
            out = sections[s][k][1] + sections[s + 1][k + 1][1]
            face([s * m + k, s * m + k + 1, (s + 1) * m + k + 1, (s + 1) * m + k], out)
    for k, k_in in ((0, 1), (m - 1, m - 2)):
        base = len(V)
        for s in range(n):
            V += [bot[s][k], top[s][k]]
        for s in range(n - 1):
            out = (bot[s][k] - bot[s][k_in]) + (bot[s + 1][k] - bot[s + 1][k_in])
            face([base + 2 * s, base + 2 * s + 1, base + 2 * s + 3, base + 2 * s + 2], out)
    for s, s_in in ((0, 1), (n - 1, n - 2)):
        base = len(V)
        V += bot[s] + list(reversed(top[s]))
        out = sum(bot[s], Vector()) - sum(bot[s_in], Vector())
        face(list(range(base, base + 2 * m)), out)
    return V, F


def lay_strap(secs, trees, thick):
    """strap_n over surface sections, each section lifted until none of its faces cuts anything in trees.
    Returns the mesh, the largest lift (mm) and the top surface as sections."""
    ns, m = len(secs), len(secs[0])
    lift = [LIFT] * ns
    n_top, n_wall = (ns - 1) * (m - 1), ns - 1
    for _ in range(12):
        lifted = [[(p + nrm * lift[s], nrm) for p, nrm in sec] for s, sec in enumerate(secs)]
        V, F = strap_n(lifted, thick)
        t, owner = tree_any(V, F)
        bad = {owner[i] for tr in trees for i, _ in t.overlap(tr)}
        if not bad:
            break
        for fi in bad:
            if fi < n_top:
                s = fi // (m - 1)
            elif fi < n_top + 2 * n_wall:
                s = (fi - n_top) % n_wall
            else:
                s = 0 if fi == n_top + 2 * n_wall else ns - 2
            lift[s] += 0.15 * MM
            lift[s + 1] += 0.15 * MM
    tops = [[(p + nrm * thick, nrm) for p, nrm in sec] for sec in lifted]
    return V, F, round(max(lift) / MM, 2), tops


def box_strap(path, side, w, t):
    """A free strap with a rectangular section along path [(centre, out normal)], side across it."""
    V, F = [], []
    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for c, nrm in path:
        V += [c + side * (sw * w / 2) + nrm * (sn * t / 2) for sw, sn in corners]
    m = len(path)
    for s in range(m - 1):
        mid = (path[s][0] + path[s + 1][0]) / 2
        for k in range(4):
            q = [4 * s + k, 4 * s + (k + 1) % 4, 4 * (s + 1) + (k + 1) % 4, 4 * (s + 1) + k]
            cen = sum((V[i] for i in q), Vector()) / 4
            if newell(V, q).dot(cen - mid) < 0:
                q.reverse()
            F.append(tuple(q))
    for s, o in ((0, 1), (m - 1, m - 2)):
        q = [4 * s + k for k in range(4)]
        if newell(V, q).dot(path[s][0] - path[o][0]) < 0:
            q.reverse()
        F.append(tuple(q))
    return V, F


def top_of(trees, p, n, above=0.02):
    """Height along n of the highest surface under p (relative to p)."""
    best = None
    for t in trees:
        hit, _, _, dist = t.ray_cast(p + n * above, -n, above + 0.02)
        if hit is not None:
            h = above - dist
            best = h if best is None else max(best, h)
    return best if best is not None else 0.0


def lathe(part, c, axis, rings, sides):
    """Rings (radius, height along axis) around c, closed by an apex when the last radius is 0."""
    axis = axis.normalized()
    e1 = (Vector((0, 0, 1)) - axis * axis.z)
    e1 = (e1 if e1.length > 1e-6 else Vector((1, 0, 0)) - axis * axis.x).normalized()
    e2 = axis.cross(e1)
    vs, fs = [], []
    for r, h in rings[:-1]:
        for k in range(sides):
            a = math.tau * k / sides
            vs.append(c + (e1 * math.cos(a) + e2 * math.sin(a)) * r + axis * h)
    vs.append(c + axis * rings[-1][1])
    nr = len(rings) - 1
    for i in range(nr - 1):
        for k in range(sides):
            k1 = (k + 1) % sides
            fs.append((i * sides + k, i * sides + k1, (i + 1) * sides + k1, (i + 1) * sides + k))
    apex, topr = len(vs) - 1, (nr - 1) * sides
    for k in range(sides):
        fs.append((topr + k, topr + (k + 1) % sides, apex))
    if newell(vs, list(fs[-1])).dot(axis) < 0:
        fs = [tuple(reversed(f)) for f in fs]
    part.add(vs, fs)


def dome(part, trees, c, n0, r, sides, profile):
    """A rigid domed piece (eyelet, rivet) on the surfaces under c: base ring LIFT above them, then the
    profile rings (radius fraction, height in mm). Returns the height of its base above c."""
    axis = n0.normalized()
    e1 = (Vector((0, 0, 1)) - axis * axis.z).normalized()
    e2 = axis.cross(e1)
    vs, hs = [], []
    for k in range(sides):
        a = math.tau * k / sides
        d = e1 * math.cos(a) + e2 * math.sin(a)
        h = top_of(trees, c + d * r, axis) + LIFT
        hs.append(h)
        vs.append(c + d * r + axis * h)
    hb = max(hs)
    for frac, hmm in profile[:-1]:
        for k in range(sides):
            a = math.tau * k / sides
            vs.append(c + (e1 * math.cos(a) + e2 * math.sin(a)) * (r * frac) + axis * (hb + hmm * MM))
    vs.append(c + axis * (hb + profile[-1][1] * MM))
    fs = []
    for i in range(len(profile) - 1):
        for k in range(sides):
            k1 = (k + 1) % sides
            fs.append((i * sides + k, i * sides + k1, (i + 1) * sides + k1, (i + 1) * sides + k))
    apex, topr = len(vs) - 1, (len(profile) - 1) * sides
    for k in range(sides):
        fs.append((topr + k, topr + (k + 1) % sides, apex))
    if newell(vs, list(fs[-1])).dot(axis) < 0:
        fs = [tuple(reversed(f)) for f in fs]
    part.add(vs, fs)
    return hb


def slab(part, outline, axis, thick, inset=0.3 * MM):
    """A closed flat plate: its underside on the outline (a convex polygon), its top `thick` above along axis,
    the top edge bevelled by `inset`."""
    cen = sum(outline, Vector()) / len(outline)
    n = len(outline)
    vs = (list(outline) + [p + (cen - p).normalized() * inset + axis * thick for p in outline]
          + [cen + axis * thick, cen])
    fs = ([(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
          + [(n + k, n + (k + 1) % n, 2 * n) for k in range(n)]
          + [((k + 1) % n, k, 2 * n + 1) for k in range(n)])
    if newell(vs, list(fs[n])).dot(axis) < 0:
        fs = [tuple(reversed(f)) for f in fs]
    part.add(vs, fs)


def surf(up_tree, solid, spine, a, z):
    """The upper's surface (point, normal) at ring angle a (0 back, pi/2 outer, pi front) and height z,
    found along a horizontal ray from the spine."""
    p = solid.march(Vector((spine[0], spine[1], z)), Vector((math.sin(a), -math.cos(a), 0.0)))
    q, nrm, _, _ = up_tree.find_nearest(p)
    return q, nrm


def build_tab(on, up_tree, spine, stock_tree):
    """The pull tab: an outer leg up the back of the collar, a loop over the top, an inner leg down the
    collar's turned-in facing. Each leg follows its side of the collar and moves off it until nothing
    crosses."""
    q0, n0 = on(0.0, COLLAR_BACK - 0.002)
    out = Vector((n0.x, n0.y, 0.0)).normalized()
    up = Vector((0, 0, 1))
    side = out.cross(up).normalized()
    e_o = e_i = lean = 0.0
    for _ in range(40):
        outer = []
        for z in np.linspace(COLLAR_BACK - TAB_LOW, COLLAR_BACK - 0.002, 5):
            q, nrm = on(0.0, z)
            outer.append((q + nrm * (LIFT + e_o + TAB_T / 2), nrm))
        inner = []                               # from the collar line down the facing, seen from the spine
        for z in np.linspace(COLLAR_BACK, COLLAR_BACK - TAB_IN, 4):
            hit, _, _, _ = up_tree.ray_cast(Vector((spine[0], spine[1], z)), out, 0.2)
            inner.append((hit - out * (LIFT + e_i + TAB_T / 2), -out))
        qo, qi = outer[-1][0], inner[0][0]
        o2 = Vector((qo.x - qi.x, qo.y - qi.y, 0.0)).normalized()
        U = up * math.cos(lean) + o2 * math.sin(lean)        # the legs rise leaning back, away from the calf
        O = o2 * math.cos(lean) - up * math.sin(lean)        # across the loop, from the inner leg to the outer
        D = qo - qi
        r = D.dot(O) / 2
        # the legs rise to tops a diameter apart along O; the loop's top stands TAB_UP above the collar line
        dlt = -D.dot(U)                                      # the outer leg rises this much more
        s_i = ((COLLAR_BACK + TAB_UP - r * U.z) - (qo.z + qi.z) / 2) / U.z - dlt / 2
        s_o = s_i + dlt
        c = (qo + U * s_o + qi + U * s_i) / 2
        path = list(outer)
        for s in np.linspace(0.004, s_o, 3):
            path.append((qo + U * s, O))
        n_outer = len(path) - 1                  # segments below this index belong to the outer leg
        for k in range(1, 8):
            t = math.pi * k / 8
            dirn = O * math.cos(t) + U * math.sin(t)
            path.append((c + dirn * r, dirn))
        n_inner = len(path) - 1                  # segments from this index belong to the inner leg
        for s in np.linspace(s_i, 0.003, 3):
            path.append((qi + U * s, -O))
        path += inner
        V, F = box_strap(path, side, TAB_W, TAB_T)
        t, owner = tree_any(V, F)
        bad = {owner[i] for i, _ in t.overlap(up_tree)}
        if bad:
            segs = {fi // 4 if fi < 4 * (len(path) - 1) else (0 if fi == 4 * (len(path) - 1) else len(path) - 2)
                    for fi in bad}
            if any(s < n_outer for s in segs):
                e_o += 0.2 * MM
            if any(s >= n_inner for s in segs) or all(n_outer <= s < n_inner for s in segs):
                e_i += 0.2 * MM
            continue
        # leaning moves only the part above the collar line away from the calf
        gap_up = min(stock_tree.find_nearest(v)[3] for v in V if v.z > COLLAR_BACK + 0.003)
        if gap_up >= TAB_CLEAR or lean >= math.radians(24):
            break
        lean += math.radians(3)
    gap = min(stock_tree.find_nearest(v)[3] for v in V)
    return V, F, dict(out_mm=round(e_o / MM, 2), in_mm=round(e_i / MM, 2), lean_deg=round(math.degrees(lean)),
                      stocking_mm=round(gap / MM, 2))


def build_trims(solid, spine, upper, f_tree, stock_tree):
    """The side strap, the heel strap and the pull tab (leather), and their rivets (metal)."""
    up_tree = any_tree(upper)
    on = lambda a, z: surf(up_tree, solid, spine, a, z)
    trims, rivets = Part(), Part()
    lifts = {}
    a0, a1 = SIDE_STRAP["a"]
    z0, z1 = SIDE_STRAP["z"]
    secs = [[on(a, z) for z in np.linspace(z0, z1, 5)] for a in np.linspace(a0, a1, 28)]
    V, F, lifts["side"], _ = lay_strap(secs, [up_tree, f_tree], STRAP_T)
    trims.add(V, F)
    ae, zb, ze, w = HEEL_STRAP["a"], HEEL_STRAP["z_back"], HEEL_STRAP["z_end"], HEEL_STRAP["w"]
    zc = lambda a: zb + (ze - zb) * (1 - math.cos(a)) / (1 - math.cos(ae))
    secs = [[on(a, zc(a) + w * t) for t in (-0.5, -1 / 6, 1 / 6, 0.5)] for a in np.linspace(ae, -ae, 44)]
    V, F, lifts["heel"], _ = lay_strap(secs, [up_tree, f_tree], STRAP_T)
    trims.add(V, F)
    V, F, lifts["tab"] = build_tab(on, up_tree, spine, stock_tree)
    trims.add(V, F)
    lm = {"tab top": max(V, key=lambda v: v.z), "collar back": on(0.0, COLLAR_BACK)[0]}
    t_tree = any_tree(trims)
    for t, name in ((0.72, "side rivet upper"), (0.3, "side rivet lower")):   # near the strap's back end
        q, nrm = on(a1 + 0.12, z0 + (z1 - z0) * t)
        dome(rivets, [t_tree], q, nrm, RIVET["r"], RIVET["sides"], RIVET["profile"])
        lm[name] = q
    for a, name in ((ae - 0.10, "heel rivet outer"), (-(ae - 0.10), "heel rivet inner")):   # strap ends
        q, nrm = on(a, zc(a))
        dome(rivets, [t_tree], q, nrm, RIVET["r"], RIVET["sides"], RIVET["profile"])
        lm[name] = q
    return trims, rivets, dict(strap_lift_mm=lifts), lm


# =============================================================================== lacing
def lace_path(trees, up_tree, pts, width, n_dense=24):
    """A dense path along the polyline pts (surface points): per sample, the surface point and normal
    under it, the direction, the side, and the highest surface across the lace's width."""
    dense = []
    total = sum((b - a).length for a, b in zip(pts, pts[1:]))
    cum = [0.0]
    for a, b in zip(pts, pts[1:]):
        cum.append(cum[-1] + (b - a).length)
    for i in range(n_dense + 1):
        s = total * i / n_dense
        k = max(0, min(len(pts) - 2, int(np.searchsorted(cum, s, side="right")) - 1))
        w = (s - cum[k]) / max(cum[k + 1] - cum[k], 1e-12)
        dense.append(pts[k].lerp(pts[k + 1], w))
    base = []
    for p in dense:
        q, n, _, _ = up_tree.find_nearest(p)
        base.append((q, n))
    out = []
    for i, (q, n) in enumerate(base):
        a = dense[min(i + 1, n_dense)] - dense[max(i - 1, 0)]
        side = a.cross(n).normalized()
        h = max(top_of(trees, q + side * s, n) for s in (-width / 2, 0.0, width / 2))
        out.append((q, n, a.normalized(), side, h))
    return out


def lace_stations(path, idx, extra=None):
    """Tube centres at stations idx of a dense path; each sits on the highest surface over its
    neighbourhood, plus any lift the settling adds."""
    sts = []
    for j, i in enumerate(idx):
        lo = idx[j - 1] if j > 0 else i
        hi = idx[j + 1] if j + 1 < len(idx) else i
        h = max(p[4] for p in path[lo:hi + 1]) + (extra[j] if extra else 0.0)
        q, n, along, side, _ = path[i]
        sts.append(dict(c=q + n * (h + LACE_CLEAR + LACE_R), out=n, side=side, along=along))
    return sts


def tube(sts, r, sides=None):
    """A round lace along stations, with pointed end caps. Faces: (len - 1) * sides, then 2 * sides caps."""
    sides = sides or LACE_SIDES
    V, F = [], []
    n = len(sts)
    for st in sts:
        V += [st["c"] + (st["out"] * math.cos(math.tau * k / sides) + st["side"] * math.sin(math.tau * k / sides)) * r
              for k in range(sides)]
    for s in range(n - 1):
        mid = (sts[s]["c"] + sts[s + 1]["c"]) / 2
        for k in range(sides):
            k1 = (k + 1) % sides
            q = [s * sides + k, s * sides + k1, (s + 1) * sides + k1, (s + 1) * sides + k]
            cen = sum((V[i] for i in q), Vector()) / 4
            if newell(V, q).dot(cen - mid) < 0:
                q.reverse()
            F.append(tuple(q))
    for s, sign in ((0, -1), (n - 1, 1)):
        tip = len(V)
        V.append(sts[s]["c"] + sts[s]["along"] * (sign * r * 0.6))
        for k in range(sides):
            tri = [s * sides + k, s * sides + (k + 1) % sides, tip]
            if newell(V, tri).dot(sts[s]["along"] * sign) < 0:
                tri.reverse()
            F.append(tuple(tri))
    return V, F


def build_lacing(upper, rows):
    up_tree = any_tree(upper)
    # front centre line of the upper (column COLS/2), from the toe up to the tongue's top
    centre = list(reversed([row[COLS // 2] for row in rows[1 + len(ROLL):]]))
    i0 = next(i for i, p in enumerate(centre) if p.y <= LACE_Y0 + 1e-9 and p.z > 0.06)
    line = centre[max(0, i0 - 1):]
    cum = [0.0]
    for a, b in zip(line, line[1:]):
        cum.append(cum[-1] + (b - a).length)

    def at(s):
        s = min(max(s, 0.0), cum[-1])
        k = max(0, min(len(line) - 2, int(np.searchsorted(cum, s, side="right")) - 1))
        w = (s - cum[k]) / max(cum[k + 1] - cum[k], 1e-12)
        return line[k].lerp(line[k + 1], w), (line[k + 1] - line[k]).normalized()

    # start where the centre line crosses LACE_Y0; stop a little below the front collar line
    s0 = next(s for s in np.linspace(0, cum[-1], 2000) if at(s)[0].y <= LACE_Y0)
    s1 = next(s for s in np.linspace(cum[-1], 0, 2000) if at(s)[0].z <= COLLAR_FRONT - FACING_TOP_GAP)
    facings, metal = Part(), Part()
    settled = {}
    ns = FACING_STATIONS
    offs = (0.0, FACING_W / 2, FACING_W)       # three points across: chords over the curved vamp stay clear
    tops = {}
    for sign in (1, -1):
        secs = []
        for i in range(ns + 1):
            s = s0 + (s1 - s0) * i / ns
            c, t = at(s)
            q, n, _, _ = up_tree.find_nearest(c)
            lat = t.cross(n).normalized()
            if lat.x * sign < 0:
                lat = -lat
            g = GAP0 + (GAP1 - GAP0) * i / ns
            sec = []
            for o in offs:
                p, nrm, _, _ = up_tree.find_nearest(q + lat * (g + o))
                sec.append((p, nrm))
            secs.append(sec)
        for _ in range(3):                       # even out the edges, then put the points back on the upper
            secs = [secs[0]] + [[up_tree.find_nearest((secs[s - 1][k][0] + secs[s][k][0] * 2 + secs[s + 1][k][0])
                                                      / 4)[:2] for k in range(len(offs))]
                                for s in range(1, ns)] + [secs[-1]]
        V, F, settled[f"facing {sign:+d}"], tops[sign] = lay_strap(secs, [up_tree], FACING_T)
        facings.add(V, F)
    f_tree = any_tree(facings)
    # rows: eyelets, then speed hooks (a ring, a post and a teardrop plate over the lace); the lace anchors
    # at each
    anchor, marks = {}, {}
    plates = Part()
    n_rows = N_EYELETS + N_HOOKS
    a_in = EYELET_IN / (FACING_W / 2)            # across the facing's inner half
    for sign in (1, -1):
        for e in range(n_rows):
            f = (ROWS_SPAN[0] + (ROWS_SPAN[1] - ROWS_SPAN[0]) * e / (n_rows - 1)) * ns
            i, w = min(int(f), ns - 1), f - min(int(f), ns - 1)
            sec0, sec1 = tops[sign][i], tops[sign][i + 1]
            corners = [sec0[0], sec0[1], sec1[0], sec1[1]]
            wts = [(1 - w) * (1 - a_in), (1 - w) * a_in, w * (1 - a_in), w * a_in]
            c = sum((p * k for (p, _), k in zip(corners, wts)), Vector())
            nrm = sum((nn * k for (_, nn), k in zip(corners, wts)), Vector()).normalized()
            lat = ((sec0[2][0] - sec0[0][0]) * (1 - w) + (sec1[2][0] - sec1[0][0]) * w)
            lat = (lat - nrm * lat.dot(nrm)).normalized()             # toward the facing's outer edge
            along = ((sec1[0][0] - sec0[0][0]) + (sec1[2][0] - sec0[2][0]))
            along = (along - nrm * along.dot(nrm)).normalized()       # up the lacing
            if e < N_EYELETS:
                hb = dome(metal, [f_tree], c, nrm, EYELET["r"], EYELET["sides"], EYELET["profile"])
                anchor[sign, e, "in"] = anchor[sign, e, "out"] = c + nrm * (hb + EYELET["profile"][0][1] * MM)
                marks[sign, e] = c
            else:
                e2 = nrm.cross(lat).normalized()
                cr = c + lat * HOOK_SHIFT
                dome(metal, [f_tree], cr, nrm, EYELET["r"], EYELET["sides"], EYELET["profile"])
                marks[sign, e] = cr
                p = cr - lat * (EYELET["r"] + HOOK_POST + 0.4 * MM)       # the post, toward the lacing
                hp = max(top_of([f_tree, up_tree], p + (lat * math.cos(t) + e2 * math.sin(t)) * HOOK_POST, nrm)
                         for t in np.linspace(0, math.tau, 9)) + LIFT
                lathe(metal, p + nrm * hp, nrm, [(HOOK_POST, 0.0), (HOOK_POST, HOOK_H - hp - 0.05 * MM),
                                                 (0.0, HOOK_H - hp - 0.05 * MM)], 10)
                w_c = p - lat * HOOK_L                                    # the plate's round end
                outline = [w_c + (-lat * math.cos(t) + e2 * math.sin(t)) * HOOK_TIP + nrm * HOOK_H
                           for t in np.linspace(math.radians(-110), math.radians(110), 13)]
                slab(plates, outline + [p + lat * (0.8 * HOOK_POST) + nrm * HOOK_H], nrm, HOOK_PLATE_T)
                # the lace comes in below the post and leaves above it, round its side toward the lacing,
                # under the plate
                rr = HOOK_POST + LACE_R + 0.4 * MM
                for key, sg in (("in", -1), ("out", 1)):
                    anchor[sign, e, key] = p + (-lat * math.cos(math.radians(55))
                                                + along * (sg * math.sin(math.radians(55)))) * rr
    m_low = any_tree(metal)                      # what the laces lie on; they pass under the hook plates
    metal.extend(plates)
    m_tree = any_tree(metal)

    laces = Part()

    def add_lace(pts, n_st=(0, 6, 12, 18, 24), name=None, drape=False, slack=0.0):
        """Lay a lace over everything laid so far. Stations sit on the highest surface sampled under them
        (not the hook plates, which the lacing passes under, unless the lace drapes over everything: the
        bow), raised by `slack` at the middle; where a segment still cuts anything, settle: lift that
        segment and retry."""
        laid = [any_tree(laces)] if laces.faces else []
        trees_now = [up_tree, f_tree, m_tree] + laid
        path = lace_path([up_tree, f_tree, m_tree if drape else m_low] + laid, up_tree, pts, 2 * LACE_R)
        n = len(n_st)
        arch = [slack * math.sin(math.pi * j / (n - 1)) for j in range(n)]
        extra = [0.0] * n
        for _ in range(14):
            V, F = tube(lace_stations(path, list(n_st), [a + x for a, x in zip(arch, extra)]), LACE_R)
            t, owner = tree_any(V, F)
            bad = {owner[i] for tr in trees_now for i, _ in t.overlap(tr)}
            if not bad:
                break
            for fi in bad:
                seg = fi // LACE_SIDES if fi < LACE_SIDES * (n - 1) else (0 if fi < LACE_SIDES * n else n - 2)
                extra[seg] += 0.25 * MM
                extra[seg + 1] += 0.25 * MM
        settled[name or f"lace {len(settled)}"] = round(max(extra) / MM, 2)
        laces.add(V, F)

    L = lambda e, k="out": anchor[-1, e, k]
    R = lambda e, k="out": anchor[1, e, k]
    cross = dict(n_st=tuple(range(0, 25, 3)), slack=LACE_SLACK)
    add_lace([L(0), R(0)], **cross)
    for e in range(n_rows - 1):
        first, second = (([L(e), R(e + 1, "in")], [R(e), L(e + 1, "in")]) if e % 2 == 0
                         else ([R(e), L(e + 1, "in")], [L(e), R(e + 1, "in")]))
        add_lace(first, **cross)
        add_lace(second, **cross)
    # bow: a knot on the tongue just above the facings, two loops and two tails
    kc, kt = at(s1 + 0.006)
    kq, kn, _, _ = up_tree.find_nearest(kc)
    e_u = (kt - kn * kt.dot(kn)).normalized()
    e_l = e_u.cross(kn).normalized()
    if e_l.x < 0:
        e_l = -e_l

    def on(u, v):
        return kq + e_l * (u * MM) + e_u * (v * MM)
    top_e = n_rows - 1
    add_lace([L(top_e), on(-2.0, -1.5)], name="bow in L", n_st=cross["n_st"])
    add_lace([R(top_e), on(2.0, -1.5)], name="bow in R", n_st=cross["n_st"])
    # Photo: the loops are big and droop sideways over the hooks; the tails hang down over the lacing.
    cs, sn = math.cos(math.radians(-40)), math.sin(math.radians(-40))
    droop = lambda u, v: (1.6 * u * cs - 1.25 * v * sn, 1.6 * u * sn + 1.25 * v * cs)
    for sg in (1, -1):
        loop = [on(sg * du, dv) for du, dv in (droop(u, v) for u, v in (
            (2.5, 2.5), (7.0, 6.0), (12.0, 7.0), (15.5, 4.0), (15.0, -0.5), (11.0, -2.0), (6.0, -1.0), (3.0, -0.5)))]
        add_lace(loop, n_st=tuple(range(25)), name=f"loop {sg:+d}", drape=True)
    for sg in (1, -1):
        tail = [on(sg * u, v) for u, v in ((2.0, -1.0), (4.0, -10), (6.0, -20), (8.0, -30))]
        add_lace(tail, n_st=tuple(range(0, 25, 2)), name=f"tail {sg:+d}", drape=True)
    add_lace([on(-4.0, 0.5), on(4.0, 0.5)], name="knot", drape=True)
    info = dict(lacing_mm=round((s1 - s0) * 1000), rows_z=[round(marks[1, e].z, 4) for e in range(n_rows)],
                settle_mm={k: v for k, v in settled.items() if v > 0.3})
    lm = {f"{'outer' if sg > 0 else 'inner'} row {e}": marks[sg, e] for sg in (1, -1) for e in range(n_rows)}
    lm["tongue top"] = max(centre, key=lambda p: p.z)
    return facings, metal, laces, f_tree, info, lm


# =============================================================================== assemble
PIECES = ("DOR_BootUpper", "DOR_BootSole", "DOR_BootFacings", "DOR_BootEyelets", "DOR_BootLaces")
parts = {n: Part() for n in PIECES}
infos = {}
checks = {}
landmarks = {}                                   # named points in world space, for matching the photo's camera
for side in (1, -1):
    data = side_data(side)
    solid = Solid(data)
    upper, rows, spine, info_u = build_upper(solid)
    sole, info_s, lm_s = build_sole(solid, upper)
    facings, metal, laces, f_tree, info_l, lm_l = build_lacing(upper, rows)
    trims, rivets, info_t, lm_t = build_trims(solid, spine, upper, f_tree, data["vis_stock"])
    for k, v in {**lm_s, **lm_l, **lm_t}.items():
        landmarks[f"{'L' if side > 0 else 'R'} {k}"] = [round(v.x * side, 5), round(v.y, 5), round(v.z, 5)]
    facings.extend(trims)
    metal.extend(rivets)
    infos[side] = dict(upper=info_u, sole=info_s, lacing=info_l, trims=info_t)
    for name, p in zip(PIECES, (upper, sole, facings, metal, laces)):
        vs = [Vector((v.x * side, v.y, v.z)) for v in p.verts]
        fs = p.faces if side > 0 else [tuple(reversed(f)) for f in p.faces]
        parts[name].add(vs, fs, p.tags)
    # clearance from what stays visible (the live stocking), in local coordinates
    for name, p in (("upper", upper), ("sole", sole), ("trims", facings), ("metal", metal), ("laces", laces)):
        t = tree(p)
        hs = len(t.overlap(data["live_vis_stock"]))
        hb = len(t.overlap(data["vis_body"]))
        near = [(data["live_vis_stock"].find_nearest(v)[3], v) for v in p.verts if v.z < 0.30]
        d, v = min(near, key=lambda e: e[0])
        checks[side, name] = (hs, hb, round(d / MM, 2), tuple(round(c, 3) for c in v))


def make(name, part):
    old = bpy.data.objects.get(name)
    if old is not None:
        bpy.data.objects.remove(old, do_unlink=True)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([tuple(v) for v in part.verts], [], part.faces)
    mesh.update()
    if any(part.tags):                           # face order is kept by from_pydata
        attr = mesh.attributes.new("DOR_Region", "INT", "FACE")
        attr.data.foreach_set("value", part.tags)
    for poly in mesh.polygons:
        poly.use_smooth = True
    if name != "DOR_BootUpper":                  # crisp sole, strap and hardware edges; curves stay smooth
        mesh.set_sharp_from_angle(angle=math.radians(50))
    obj = bpy.data.objects.new(name, mesh)
    coll = bpy.data.collections.get(COLL)
    if coll is None:
        coll = bpy.data.collections.new(COLL)
        bpy.context.scene.collection.children.link(coll)
    coll.objects.link(obj)
    mat = bpy.data.materials.get("DOR_Boots") or bpy.data.materials.new("DOR_Boots")
    mesh.materials.append(mat)
    bpy.context.view_layer.objects.active = obj
    for o in bpy.context.view_layer.objects:
        o.select_set(o is obj)
    mesh.uv_layers.new(name="UVMap")             # provisional; stage 5 lays out the atlas
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.01)
    bpy.ops.object.mode_set(mode="OBJECT")
    mesh.calc_loop_triangles()
    return obj, len(mesh.loop_triangles)


tris = {name: make(name, part)[1] for name, part in parts.items()}
print(f"OUT boots tris {sum(tris.values())}: " + ", ".join(f"{k} {v}" for k, v in tris.items()))
for side in (1, -1):
    print("OUT", "L" if side > 0 else "R", infos[side])


def world_mesh(name):
    o = bpy.data.objects[name]
    o.data.calc_loop_triangles()
    return [o.matrix_world @ v.co for v in o.data.vertices], [tuple(t.vertices) for t in o.data.loop_triangles]


def keyed(V, F):
    key = [(round(v.x, 6), round(v.y, 6), round(v.z, 6)) for v in V]
    return [{key[i] for i in f} for f in F]


MESHES = {n: world_mesh(n) for n in PIECES}
TREES = {n: BVHTree.FromPolygons(V, F, all_triangles=True) for n, (V, F) in MESHES.items()}
report = []
for a in PIECES:
    V, F = MESHES[a]
    sets = keyed(V, F)
    selfx = sum(1 for i, j in TREES[a].overlap(TREES[a]) if i < j and not (sets[i] & sets[j]))
    report.append(f"{a} self {selfx}")
    for b in PIECES[PIECES.index(a) + 1:]:
        hits = len(TREES[a].overlap(TREES[b]))
        if hits:
            report.append(f"{a} x {b} {hits}")
print("OUT crossings:", "; ".join(report))
print("OUT visible stocking/body crossings, min distance to the visible stocking (mm) and where (local):",
      {f"{'L' if k[0] > 0 else 'R'} {k[1]}": v for k, v in checks.items()})
allz = [v.z for V, _ in MESHES.values() for v in V]
print(f"OUT ground: lowest z {min(allz):.4f}; top {max(allz):.4f}")
if LANDMARKS:
    import json
    with open(LANDMARKS, "w", encoding="utf-8") as fh:
        json.dump(landmarks, fh, indent=1)
    print("OUT landmarks", LANDMARKS, len(landmarks))
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
