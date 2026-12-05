"""Kunoichi top, made to measure: the nape bow, the side lacing, the back bow and the side bow, laid on the new top
(tools/import_kunoichi_made_top.py) and her skin.

  blender.cmd --background reference/game/workbench/kunoichi.blend --python-exit-code 1
      --python tools/create_kunoichi_top_cords.py -- [--save] [render=<folder>]

The design is the one built for the earlier tops (tools/create_kunoichi_top_v3.py, the same numbers) and seen in the
source picture and the pack's views:
- the nape bow: the red straps' ends, sewn at the nape, tied in a small bow under the collar; its tails hang down the
  back to metal tips (KN_TopBow: cord tag 4, tips tag 6);
- the side lacing on each side: three eyelets on the panel's side edge (painted); each cord goes in through its eyelet
  and ends under the panel (into_eyelet). Two cords cross to the back and run round it into the back knot, which sits
  over them; the upper two tie the back bow (its loops lifted over the runs, over_runs), the lower two are knotted
  under it. The short top lace runs from its eyelet to a knot on the long run. On her left the lowest lace is tied off in a
  bow at its eyelet (the knot over the hole). Every bow's loops are cord folded back into its knot, its tails start in the knot and its tassels are
  threaded on the tails (kunoichi_lib.bow, ends_in_knot) (KN_TopCords, tag 5).
Each side is built on its own geometry (the made top is not symmetric: her left side laps over her right).

Numbers: [pack] read off the painted views (pack cm above the sole; W() turns them into world metres), [mine] my choice.
Blender axes: +x her left, +y front, z up, metres; angle a about the body's section centre (0, cy(z)): front 90 deg,
her left 0, the back -90; her right side is a -> 180 - a.
"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import meshlib as ml  # noqa: E402
import kunoichi_lib as kl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a.split("=", 1) for a in ARGS if "=" in a)
COLL, MAT = "KN_Clothes", "KN_Clothes"


def W(z_cm):
    return z_cm / 100 - kl.SOLE


# --- numbers (as create_kunoichi_top_v3.py) ---------------------------------------------------------------------------
CORD_R, CORD_CLEAR = .0022, .0010             # red cord radius; kept this clear of the cloth [mine; pack]
CORD_OUT = CORD_R + CORD_CLEAR                # a cord's centre off the outermost surface (the top's outer face or skin)
BOW_LOOP, BOW_DROOP = (.030, .012), -.45      # the nape bow's loops [picture: about +-3 cm, drooping]
NAPE_WIN = (-.010, 0.0)                       # the height window the nape loops lie over, downward only: upward it reached the stand collar and the loops stood off at its radius [mine]
TAIL_LOW = W(149.5)                           # the nape bow's tails end, the metal tips below [mine; picture]
TIP_L, TIP_R = .011, .0028                    # the metal tips [mine; picture]
BACK_END_Y = -.015                            # the back band's ends at the sides [pack]
EYELET_IN = .007                              # lacing holes in from the panel's side edge [mine]
LACE_FRONT = (137.3, 133.8, 130.3)            # eyelets on the side edge [pack 137.3, 133.3, 129.3; the lower two raised: this panel ends at 129.6-130 at the side, mine]
LACE_BACK = (134.0, 129.6)                    # where the back cords reach the side [pack: side and back views]
BACK_KNOT_Z, BACK_LOOP, BACK_TAIL_LOW = W(130.3), (.038, .018), 125.5   # [pack: back view; tails clear the fan]
SIDE_LOOP, SIDE_TAIL_LOW = (.026, .013), 122.0  # her left, the bow at the lowest eyelet [pack; source]

rig = bpy.data.objects["Armature"]
rig.data.pose_position = "REST"
bpy.context.view_layer.update()
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BV = [body.matrix_world @ v.co for v in body.data.vertices]
BT = BVHTree.FromPolygons(BV, [tuple(p.vertices) for p in body.data.polygons])
TOP_OBJS = [bpy.data.objects["KN_Top"], bpy.data.objects["KN_TopBands"]]
GV, GF = [], []
for o in TOP_OBJS:
    vs, fs = ml.world_mesh(o, True)
    GF += [tuple(i + len(GV) for i in f) for f in fs]
    GV += vs
GT = BVHTree.FromPolygons(GV, GF)
PV, PF = ml.world_mesh(bpy.data.objects["KN_Top"], True)
PANEL_XYZ = np.array([tuple(v) for v in PV])
BANDS_XYZ = np.array([tuple(v) for v in ml.world_mesh(bpy.data.objects["KN_TopBands"], True)[0]])
BVA = np.array([tuple(v) for v in BV])


# --- the body's sections and the outermost surface ---------------------------------------------------------------------
def _cy_raw(z):
    sel = BVA[(np.abs(BVA[:, 2] - z) < .006) & (np.abs(BVA[:, 0]) < .16)]
    return float((sel[:, 1].min() + sel[:, 1].max()) / 2) if len(sel) else float("nan")


# The section's centre, smoothed along z (a Gaussian of 1 cm). Raw, it jumped by centimetres where the breasts' vertices
# came into and left the 6 mm band at the underbust, and every point placed by angle jumped with it: a back run went
# 7 mm backwards in x and kinked (Kunoichi top audit, 2026-12-04).
_CZ = np.arange(.95, 1.70, .002)
_CY = np.array([_cy_raw(z) for z in _CZ])
_ok = ~np.isnan(_CY)
_CY = np.interp(_CZ, _CZ[_ok], _CY[_ok])               # above the headless workbench's neck: the last section held
_k = np.exp(-.5 * (np.arange(-15, 16) / 5.0) ** 2)
_CY = np.convolve(np.pad(_CY, 15, mode="edge"), _k / _k.sum(), mode="valid")


def cy(z):
    return float(np.interp(z, _CZ, _CY))


def radial(a):
    return Vector((math.cos(a), math.sin(a), 0))


def at(a, z, off=0.0):
    """The outermost surface (the top's outer face, or skin) along angle a at height z, `off` out along its normal:
    (point, outward normal)."""
    # from the section's centre outward: the torso's skin where the ray leaves it, then the top's faces up to 3 cm
    # beyond it, the farthest of those (a ray from outside inward met the A-posed arm first on her right)
    c = Vector((0, cy(z), z))
    d = radial(a)
    best = BT.ray_cast(c, d, .4)
    if best[0] is None:
        best = None
    reach = ((best[0] - c).length if best else .2) + .03
    o, gone = c, 0.0
    while True:
        h = GT.ray_cast(o + d * 1e-5, d, reach - gone)
        if h[0] is None:
            break
        gone = (h[0] - c).length
        if best is None or gone > (best[0] - c).length:
            best = h
        o = h[0]
    if best is None:                                  # above the headless workbench's neck: the nearest surface
        q0 = c + radial(a) * .05
        best = min((t.find_nearest(q0) for t in (GT, BT)), key=lambda h: h[3])
    p, n = best[0], Vector(best[1])
    if n.dot(radial(a)) < 0:
        n = -n
    return p + n * off, n


def angle_of(q):
    return math.atan2(q.y - cy(q.z), q.x)


def onto(q, off=0.0):
    return at(angle_of(q), q.z, off)


def mirror_a(a, s):
    return a if s > 0 else math.pi - a


def side_angle(s, z, pts=PANEL_XYZ):
    """Where the panel's side edge (or the piece in `pts`) is at height z on side s: its rearmost point (its lip
    included)."""
    c = cy(z)
    sel = pts[(np.abs(pts[:, 2] - z) < .002) & (s * pts[:, 0] > .03)]
    a = np.arctan2(sel[:, 1] - c, s * sel[:, 0])              # side-local angle (her left's frame)
    return float(a.min())


def eyelet(s, z, pts=PANEL_XYZ):
    a = side_angle(s, z, pts)
    p, _ = at(mirror_a(a, s), z)
    r = (Vector((p.x, p.y - cy(z), 0))).length
    return at(mirror_a(a + EYELET_IN / r, s), z)[0]


def angle_at_y(s, y, z, a0=-math.pi / 2, a1=.3):
    for _ in range(40):
        m = (a0 + a1) / 2
        if at(mirror_a(m, s), z)[0].y < y:
            a0 = m
        else:
            a1 = m
    return (a0 + a1) / 2


def back_pt(s, z):
    return at(mirror_a(angle_at_y(s, BACK_END_Y - .005, z), s), z)[0]


def back_run(s, z_side, z_mid, n=40):
    a0 = angle_at_y(s, BACK_END_Y - .005, z_side)
    return [at(mirror_a(a, s), z_side + (z_mid - z_side) * ml.smoothstep(0, 1, t))[0]
            for t, a in zip(np.linspace(0, 1, n), np.linspace(a0, -math.pi / 2, n))]


def resample(pts, step):
    L = [0.0]
    for q, r in zip(pts, pts[1:]):
        L.append(L[-1] + (r - q).length)
    out = []
    for d in np.arange(0, L[-1] + 1e-9, step):
        j = max(min(int(np.searchsorted(L, d)) - 1, len(pts) - 2), 0)
        t = (d - L[j]) / max(L[j + 1] - L[j], 1e-9)
        out.append(pts[j].lerp(pts[j + 1], t))
    if (out[-1] - pts[-1]).length > 1e-6:
        out.append(pts[-1].copy())
    return out


def smooth_path(pts, rounds, fixed=2):
    P = [q.copy() for q in pts]
    for _ in range(rounds):
        Q = [q.copy() for q in P]
        for i in range(fixed, len(P) - fixed):
            Q[i] = (P[i - 1] + P[i] * 2 + P[i + 1]) / 4
        P = [onto(q)[0] for q in Q]
    return P


def lay(keys, over=(), out=CORD_OUT, step=.002):
    """A cord through the key points on the outermost surface, `out` off it, riding over the cords in `over` where it
    crosses them."""
    pts = smooth_path(resample([onto(q)[0] for q in keys], step), 3)
    res, need = [], []
    for q in pts:
        d = min((min((q - c).length for c in o) for o in over), default=1.0)
        lift = (2 * CORD_R + .0006) * (1 - ml.smoothstep(.004, .016, d))
        res.append(onto(q, out + lift)[0])
        need.append(out + lift)
    return relax(res, need)


def relax(pts, need, rounds=3):
    """A laid cord offset from the surface along normals smoothed along its length, then smoothed itself and pushed out
    again (along those normals) wherever it came nearer the top or the skin than `need` (per point). Offset along each
    facet's own normal a cord stepped from facet to facet and read as lumpy; a cord under tension runs smooth over
    them (Kunoichi top audit, 2026-12-04). The ends stay."""
    E, N = [], []
    for q in pts:
        e, n = onto(q)
        E.append(e)
        N.append(n.copy())
    for _ in range(10):
        N = [N[0]] + [(N[i - 1] + N[i] * 2 + N[i + 1]).normalized() for i in range(1, len(N) - 1)] + [N[-1]]
    P = [pts[0]] + [E[i] + N[i] * need[i] for i in range(1, len(pts) - 1)] + [pts[-1]]

    def gap(q):
        return min(GT.find_nearest(q)[3], BT.find_nearest(q)[3])

    for _ in range(rounds):
        for _ in range(3):
            P = [P[0]] + [(P[i - 1] + P[i] * 2 + P[i + 1]) / 4 for i in range(1, len(P) - 1)] + [P[-1]]
        for i in range(1, len(P) - 1):
            for _ in range(4):
                short = need[i] - gap(P[i])
                if short <= 2e-4:
                    break
                P[i] = P[i] + N[i] * short
    return P


def cord_part(path, outs=None, tag=5):
    outs = outs or [onto(q)[1] for q in path]
    return kl.cord(path, CORD_R, 8, tag, outs=outs, tip=.6)


def panel_thickness(p, n):
    """The panel's thickness at p (on its outer face, n outward): from there inward to its inner face."""
    h = GT.ray_cast(p - n * 2e-4, -n, .012)
    return (p - h[0]).length if h[0] is not None else .002


THICK = []


def into_eyelet(path, hole):
    """The cord's end goes in through the eyelet at `hole` (on the panel's outer face), as a lace does: it lies on the
    panel up to the hole, turns about the hole's near rim and goes in square through it, ending under the panel's
    inner face, out of sight (where it is knotted). Its axis crosses the outer face at the hole, so the painted eyelet
    rings it. Before, each run stopped on the cloth as a peg with a cut tip (Kunoichi top audit, 2026-12-04).
    Returns (points, outs) for cord_part."""
    p, n = onto(hole)
    t = panel_thickness(p, n)
    THICK.append(t)
    a = path[-1] - path[-4]
    a = (a - n * a.dot(n)).normalized()
    rho = CORD_OUT                                   # the bend's radius about the rim: the cord's centre off the face
    C = p - a * rho
    k = len(path)
    while k > 1 and (path[k - 1] - p).dot(a) > -rho - 5e-4:     # drop the end beyond the turn's start
        k -= 1
    keep = path[:k]
    pts, outs = list(keep), [onto(q)[1] for q in keep]
    for th in np.linspace(0, math.pi / 2, 7):        # the turn: from lying on the face to going in square
        pts.append(C + n * rho * math.cos(th) + a * rho * math.sin(th))
        outs.append(n * math.cos(th) + a * math.sin(th))
    for d in (t * .5, t + CORD_R * 1.4):           # in through the hole, the end under the inner face
        pts.append(p - n * d)
        outs.append(a.copy())
    return pts, outs


def clear_body(q, off):
    c = Vector((0, cy(q.z), q.z))
    d = Vector((q.x - c.x, q.y - c.y, 0))
    h = BT.ray_cast(c + d.normalized() * .35, -d.normalized(), .35)
    if h[0] is not None and d.length < (h[0] - c).length + off:
        return h[0] + d.normalized() * off
    return q


def over_band(q, lf, win=(-.016, .006)):
    """A bow loop's point laid over what lies under the whole loop, not each step of it: the outermost surface within
    `win` of its height, out along the horizontal ray (a loop placed point by point along the face normals zigzagged
    over the back band's lip, and its lower edge touched the band)."""
    a = angle_of(q)
    c = Vector((0, cy(q.z), q.z))
    r = max(Vector((p.x - c.x, p.y - c.y, 0)).length for p, _ in (at(a, q.z + dz) for dz in np.linspace(*win, 8)))
    d = radial(a)
    return c + d * (r + CORD_OUT + lf), d


def hang(pts):
    """A tail hangs: going down, each point is at least as far behind her as the one above it (a cord laid on the
    surface ran into the back band's lower lip where it dropped off the band onto the skin); only the surface under it
    pushes it further out. For tails at the back (outward is -y)."""
    out = [pts[0]]
    for q in pts[1:]:
        out.append(Vector((q.x, min(q.y, out[-1].y), q.z)))
    return out


# --- the nape bow: the straps' ends, sewn at the nape, tied under the collar -------------------------------------------
# the straps' join: the panel's vertices at the middle of the back above the shoulder blades
join = PANEL_XYZ[(np.abs(PANEL_XYZ[:, 0]) < .004) & (PANEL_XYZ[:, 1] < -.02) & (PANEL_XYZ[:, 2] > 1.48)]
assert len(join), "no strap join found at the nape"
KNOT_Z = float(join[:, 2].max() - .002)
knot, n_k = at(-math.pi / 2, KNOT_Z, CORD_R * 1.9 + CORD_CLEAR)
print(f"OUT nape knot at pack {100 * KNOT_Z + .68:.1f} cm ({len(join)} strap vertices at the join, "
      f"z {100 * join[:, 2].min() + .68:.1f}-{100 * join[:, 2].max() + .68:.1f})", flush=True)
tails = []
for s in (1, -1):
    pts = []
    for t in np.linspace(0, 1, 24):
        z = KNOT_Z - .003 + (TAIL_LOW - KNOT_Z + .003) * t
        x = s * (.003 + .005 * math.sin(t * math.pi / 2))
        pts.append(onto(Vector((x, at(-math.pi / 2, z)[0].y, z)), CORD_OUT)[0])
    tails.append(hang(pts))
BOW = kl.bow(knot, n_k, Vector((1, 0, 0)), CORD_R, loop=BOW_LOOP, rise=BOW_DROOP, lift=.0010, tails=tails,
             tassel_scale=0, tag=4, sides=8, ends_in_knot=True, place=lambda q, lf: over_band(q, lf, NAPE_WIN))
# (laid point by point with onto(), the drooping loops dipped into the strap's lower edge on the drape d top: 273
# crossings with KN_Top against 98; over_band lays each over the outermost surface within NAPE_WIN of its height)
for tl in tails:                                     # a metal tip on each tail: a capsule a little thicker than the cord
    d = (tl[-1] - tl[-3]).normalized()
    a0 = tl[-1] - d * .002
    rings = [(CORD_R * .6, 0), (TIP_R, .0015), (TIP_R, TIP_L - TIP_R), (TIP_R * .7, TIP_L - TIP_R * .3), (0, TIP_L)]
    V, F = ml.lathe(a0, d, rings, 12)
    BOW.add(V, F, [6] * len(F))

# A hook on one fabric edge catches the eye on the other, just above the bow.
clasp_z = KNOT_Z + .012
clasp_y = min(GT.ray_cast(Vector((x, -.3, clasp_z)), Vector((0, 1, 0)), .3)[0].y for x in (-.006, .006))
clasp = Vector((0, clasp_y, clasp_z))
eye = [(-6, .15, -1.6), (-3.2, -.3, -1.6), (-1.8, -.6, -.9), (-1.8, -.6, .9),
       (-3.2, -.3, 1.6), (-6, .15, 1.6), (-6.4, .15, 0)]
hook = [(12, .1, 0), (9, .1, 0), (6, .1, 0), (3.5, -.3, 0), (.4, -1.4, 0), (-1.6, -1.7, 0),
        (-2.8, -1.4, 0), (-3.15, -.5, 0), (-2.75, .4, 0), (-1.1, .65, 0)]
eye_path = [clasp + Vector(p) * .001 for p in eye]
hook_path = [clasp + Vector(p) * .001 for p in hook]
# the shank lies on the collar (her left), on its surface, its sewn end 9 mm in from the edge: before it reached 2.8 mm
# onto it (Kunoichi top audit, 2026-12-04)
for i in range(3):
    h = GT.ray_cast(Vector((hook_path[i].x, -.3, hook_path[i].z)), Vector((0, 1, 0)), .3)
    hook_path[i] = Vector((hook_path[i].x, h[0].y - .0006, hook_path[i].z))
BOW.extend(kl.loop_tube(eye_path, .0006, tag=6, outs=[n_k] * len(eye_path)))
BOW.extend(kl.cord(hook_path, .0006, tag=6, outs=[Vector((0, 0, 1))] * len(hook_path)))

# --- the lacing, the back bow and the side bow --------------------------------------------------------------------------
CORDS = ml.Part()
EYES = {}
RUNS = []                                            # the back runs' points: the back bow's loops lie over them
# the back knot sits on what it ties: over the runs (a cord's width up), its loops lifted over them too (over_runs)
bk, bn = at(-math.pi / 2, BACK_KNOT_Z, CORD_OUT + CORD_R * .9 + 2 * CORD_R + .0006)


def into_knot(run, reach=.03):
    """A back run (from the middle out) ends in the back knot: within `reach` of it the cord runs straight to the
    knot's centre over the groove of her spine, as a cord under tension does. Laid on the skin it dropped into the
    groove and curled up under the bow's loops (Kunoichi top audit, 2026-12-04)."""
    k = next(i for i, q in enumerate(run) if (q - bk).length > reach)
    out = []
    for i in range(k):                                # blended from the straight line to the knot into the laid run
        u = i / k
        w = 1 - ml.smoothstep(0, 1, u)
        out.append(run[i].lerp(bk.lerp(run[k], u), w))
    return out + run[k:]

def lap_end():
    """Her left band's lapped end at her right side's laced edge (tools/import_kunoichi_made_top.py, square_lap_end):
    the height of its middle there. The lowest eyelet on her right goes through it, so the lace holds the overlap
    closed (the user, 1.0.0.10 in game: "what is holding these together here?")."""
    sel = BANDS_XYZ[(BANDS_XYZ[:, 0] < -.09) & (BANDS_XYZ[:, 2] < W(131.5)) & (BANDS_XYZ[:, 1] > -.01)]
    a = np.array([math.atan2(q[1] - cy(q[2]), -q[0]) for q in sel])
    r = float(np.median(np.hypot(sel[:, 0], sel[:, 1] - np.array([cy(z) for z in sel[:, 2]]))))
    at_eye = sel[np.abs(a - (a.min() + EYELET_IN / r)) < .002 / r]          # the band's height where the eyelet goes
    return float((at_eye[:, 2].min() + at_eye[:, 2].max()) / 2), float(at_eye[:, 2].min()), float(at_eye[:, 2].max())


LAP_Z = lap_end()
print(f"OUT lap end at her right's laced edge: pack {100 * LAP_Z[1] + .68:.1f}-{100 * LAP_Z[2] + .68:.1f} cm, eyelet at "
      f"{100 * LAP_Z[0] + .68:.1f}", flush=True)
for s in (1, -1):
    F1, F2, F3 = (eyelet(s, W(z)) for z in LACE_FRONT)
    if s < 0:                                        # her right: the lowest eyelet through the band's lapped end
        F3 = eyelet(s, LAP_Z[0], BANDS_XYZ)
    B_HI, B_LO = (back_pt(s, W(z)) for z in LACE_BACK)
    EYES[s] = (F1, F2, F3, B_HI, B_LO)
    upper_back = into_knot(lay(back_run(s, W(LACE_BACK[0]), BACK_KNOT_Z)[::-1]))
    lower_back = into_knot(lay(back_run(s, W(LACE_BACK[1]), BACK_KNOT_Z)[::-1]))
    RUNS.extend(upper_back + lower_back)
    upper_lace = lay([B_HI, F3])
    lower_lace = lay([B_LO, F2], over=[upper_lace])
    # The short lace is knotted around the long run at the turn, with its tail tucked into the knot.
    # In the previous mesh its tapered end stopped short, leaving the top eyelet with no anchor.
    knot_at = upper_back[-1]
    knot_normal = onto(knot_at)[1]
    knot_radius = CORD_R * 1.55
    top_lace = lay([F1, B_HI], over=[upper_lace, upper_back])[:-4]
    tuck = knot_at + knot_normal * (knot_radius * .55)
    tail = resample([top_lace[-1], tuck], .001)
    CORDS.extend(ml.sphere(tuck, knot_radius, n=12, m=8, tag=5))
    # every run ends in an eyelet: the long ones come from the back and go in at F2 and F3; the short one goes in at F1
    # and runs back to its knot on the long run (laid from the knot end so its eyelet end is last)
    CORDS.extend(cord_part(*into_eyelet(lower_back + lower_lace[1:], F2)))
    short = (top_lace + tail[1:])[::-1]
    CORDS.extend(cord_part(*into_eyelet(short, F1)))
    CORDS.extend(cord_part(*into_eyelet(upper_back + upper_lace[1:], F3)))
    if s > 0:                                        # her left: the side bow, the lowest lace's tie-off
        # The lowest lace goes in through its eyelet (above) and is knotted there on the panel's face: the knot covers
        # the hole, the bow's loops and tails are tied from it. Until 1.0.0.11 the bow sat 3 cm under the top's hem, on
        # her skin, held by nothing (the user, in game: "this stray string tie stuck to the side"); the source ties it
        # at the foot of the lacing. A separate tie through the same hole crossed the lace inside it, so there is none.
        SIDE_LACES = list(upper_lace) + list(lower_lace) + list(top_lace)   # its loops lie over these (over_laces)
        p3, n3 = onto(F3)
        side_knot = p3 + n3 * (CORD_R * 1.9 + .0003)          # the knot rests on the face over the hole
    if "--eyelets-only" in sys.argv and s < 0:          # record them on the workbench's cords and stop (weights, UVs kept)
        o = bpy.data.objects["KN_TopCords"]
        o["KN_Eyelets"] = [c for t in (1, -1) for q in EYES[t][:3] for c in q]
        bpy.ops.wm.save_mainfile()
        print("OUT eyelets recorded and saved", flush=True)
        sys.exit(0)
    print(f"OUT side {'left' if s > 0 else 'right'}: eyelets at x {', '.join(f'{100 * q.x:+.1f}' for q in (F1, F2, F3))} "
          f"y {', '.join(f'{100 * q.y:+.1f}' for q in (F1, F2, F3))} cm; back points y {100 * B_HI.y:+.1f}, "
          f"{100 * B_LO.y:+.1f}", flush=True)

b_tails = []
for s in (1, -1):
    b_tails.append(hang([onto(Vector((s * (.004 + .006 * math.sin(t * math.pi / 2)), at(-math.pi / 2, z)[0].y, z)),
                              CORD_OUT)[0]
                         for t, z in zip(np.linspace(0, 1, 30), np.linspace(BACK_KNOT_Z - .004, W(BACK_TAIL_LOW), 30))]))
b_down = [(clear_body(tl[-1] - Vector((0, 0, .045)), .0085) - tl[-1]).normalized() for tl in b_tails]
def over_runs(q, lf):
    """A back-bow loop point over the runs it is tied from: lifted a cord's width where a run passes under it, as lay()
    lifts a cord over another. Laid on the surface the loops passed through the runs near the knot (Kunoichi top audit,
    2026-12-04)."""
    d = min((q - c).length for c in RUNS)
    return over_band(q, lf + (2 * CORD_R + .0006) * (1 - ml.smoothstep(.004, .016, d)))


CORDS.extend(kl.bow(bk, bn, Vector((1, 0, 0)), CORD_R, loop=BACK_LOOP, rise=-.30, lift=.0012, tails=b_tails,
                    tassel_down=b_down, tassel_scale=.9, tag=5, sides=8, ends_in_knot=True, place=over_runs))
sn = onto(side_knot)[1]


def over_laces(q, lf):
    """A side-bow loop point over the crossed laces at the foot of the lacing, lifted a cord's width where a lace passes
    under it, as over_runs does for the back bow (laid on the surface, the loops went through the laces)."""
    d = min((q - c).length for c in SIDE_LACES)
    return over_band(q, lf + (2 * CORD_R + .0006) * (1 - ml.smoothstep(.004, .016, d)), (-.004, .004))


s_tails = []
for s in (1, -1):
    s_tails.append([clear_body(side_knot + Vector((0, s * (.003 + .005 * math.sin(t * math.pi / 2)),
                                                    -(.004 + (side_knot.z - W(SIDE_TAIL_LOW)) * t))) + sn * (.001 * t),
                               CORD_R + .0015) for t in np.linspace(0, 1, 30)])
s_down = [(clear_body(tl[-1] - Vector((0, 0, .045)), .0085) - tl[-1]).normalized() for tl in s_tails]
CORDS.extend(kl.bow(side_knot, sn, Vector((0, 1, 0)), CORD_R, loop=SIDE_LOOP, rise=-.25, lift=.0012, tails=s_tails,
                    tassel_down=s_down, tassel_scale=.85, tag=5, sides=8, ends_in_knot=True,
                    place=over_laces))

# --- objects: the old cords and bow kept hidden with the 1.0.0.2 top ----------------------------------------------------
old = bpy.data.collections.get("v2_KN_Top") or bpy.data.collections.new("v2_KN_Top")
if old.name not in bpy.context.scene.collection.children:
    bpy.context.scene.collection.children.link(old)
for n in ("KN_TopCords", "KN_TopBow"):
    o = bpy.data.objects.get(n)
    if o is None:
        continue
    if "v2_" + n in bpy.data.objects:                 # a rerun: the old ones are already kept
        bpy.data.objects.remove(o)
        continue
    for c in list(o.users_collection):
        c.objects.unlink(o)
    old.objects.link(o)
    o.name = "v2_" + n
    o.hide_render = o.hide_viewport = True
old.hide_render = old.hide_viewport = True

objs = {}
for name, part in (("KN_TopCords", CORDS), ("KN_TopBow", BOW)):
    o, tris = ml.make_object(name, part, COLL, MAT, tag_attr="KN_Region")
    if name == "KN_TopCords":                        # the six eyelets, painted on the panel (tools/texture_kunoichi.py)
        o["KN_Eyelets"] = [c for t in (1, -1) for q in EYES[t][:3] for c in q]
    o.parent = rig
    md = o.modifiers.new("Armature", "ARMATURE")
    md.object = rig
    objs[name] = o
    print(f"OUT {name}: {tris} triangles", flush=True)

# --- checks -------------------------------------------------------------------------------------------------------------
meshes = {n: ml.world_mesh(o, True) for n, o in objs.items()}
for other in ("KN_Top", "KN_TopBands", "KN_Skirt", "KN_Belt", "KN_Fan", "KN_FanCord"):
    if other in bpy.data.objects:
        meshes[other] = ml.world_mesh(bpy.data.objects[other], True)
own, pairs = ml.crossings(meshes)
print(f"OUT crossings: self {own}; between {pairs}", flush=True)
print(f"OUT panel thickness at the eyelets: {', '.join(f'{1000 * t:.1f}' for t in THICK)} mm", flush=True)
for n, o in objs.items():
    off = ml.skin_offsets([o.matrix_world @ v.co for v in o.data.vertices], BT)
    print(f"OUT {n} off the skin: min {off.min():.1f} mm, p5 {np.percentile(off, 5):.1f}, median {np.median(off):.1f}")
    cv = [o.matrix_world @ v.co for v in o.data.vertices]
    g = np.array([GT.find_nearest(q)[3] for q in cv]) * 1000
    print(f"OUT {n} to the top's surface: min {g.min():.1f} mm (cord radius {1000 * CORD_R:.1f})", flush=True)

if "where" in OPT:                                    # cord vertices inside or touching the top, in 2 cm cells
    from collections import Counter
    for n, o in objs.items():
        cells = Counter()
        for v in o.data.vertices:
            q = o.matrix_world @ v.co
            h = GT.find_nearest(q)
            if h[3] < .0008:
                cells[(round(q.x * 50) * 2, round(q.y * 50) * 2, round((q.z + .0068) * 50) * 2)] += 1
        for k, c in cells.most_common(12):
            print(f"OUT {n} touching the top at x {k[0]:+d} y {k[1]:+d} pack z {k[2]}: {c}")
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", flush=True)

if "render" in OPT:
    OUT = Path(OPT["render"])
    OUT.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    shown = {body} | set(objs.values()) | set(TOP_OBJS)
    for n in ("KN_Skirt", "KN_Belt"):
        if n in bpy.data.objects and OPT.get("skirt") == "1":
            shown.add(bpy.data.objects[n])
    cols = {"KN_Top": (0.78, 0.10, 0.11, 1), "KN_TopBands": (0.92, 0.92, 0.90, 1), "KN_TopBow": (0.62, 0.06, 0.07, 1),
            "KN_TopCords": (0.62, 0.06, 0.07, 1), "KN_Skirt": (0.45, 0.45, 0.47, 1), "KN_Belt": (0.6, 0.6, 0.6, 1)}
    for o in shown:
        if o.name in cols:
            m = bpy.data.materials.new("clay_" + o.name)
            m.diffuse_color = cols[o.name]
            o.data.materials.clear()
            o.data.materials.append(m)
    _bw = objs["KN_TopBow"]                          # the metal tips grey
    _mt = bpy.data.materials.new("clay_metal")
    _mt.diffuse_color = (0.75, 0.75, 0.78, 1)
    _bw.data.materials.append(_mt)
    _rg = _bw.data.attributes["KN_Region"].data
    for _p in _bw.data.polygons:
        _p.material_index = 1 if _rg[_p.index].value == 6 else 0
    skin = bpy.data.materials.new("clay_skin")
    skin.diffuse_color = (0.72, 0.58, 0.50, 1)
    body.data.materials.clear()
    body.data.materials.append(skin)
    for o in scene.objects:
        o.hide_render = o not in shown
    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light, sh.color_type = "STUDIO", "MATERIAL"
    sh.show_cavity = True
    sh.show_shadows = True
    res = int(OPT.get("res", 900))
    scene.render.resolution_x = scene.render.resolution_y = res
    scene.view_settings.view_transform = "Standard"
    cam = bpy.data.objects.new("MC_Cam", bpy.data.cameras.new("MC_Cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.type = "ORTHO"
    VIEWS = {"front": ((0, 0, 1.38), (0, 1, 0.05), 0.50), "q_left": ((0, 0, 1.38), (0.75, 1, 0.1), 0.50),
             "left": ((0, 0, 1.38), (1, 0.05, 0.05), 0.50), "right": ((0, 0, 1.38), (-1, 0.05, 0.05), 0.50),
             "back": ((0, 0, 1.38), (0, -1, 0.1), 0.50), "nape": ((0, -0.02, 1.50), (0.25, -1, 0.3), 0.20),
             "lacing": ((0.12, 0.04, 1.33), (1, 0.15, 0.05), 0.14), "back_bow": ((0, -0.06, 1.285), (0.3, -1, 0.15), 0.12)}
    for name, (t, d, sc) in VIEWS.items():
        d = Vector(d).normalized()
        cam.location = Vector(t) + d * 3
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        cam.data.ortho_scale = sc
        cam.data.clip_start, cam.data.clip_end = 0.1, 10
        cam.scale = (-1, 1, 1)                                     # the game's handedness
        scene.render.filepath = str(OUT / f"{name}.png")
        bpy.ops.render.render(write_still=True)
    print("OUT rendered", OUT, flush=True)
