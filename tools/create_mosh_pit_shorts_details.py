"""Mosh Pit stage 3a, step 2 (rebuilt 2026-11-29): the cutoffs' details as objects on the shell.

The user, 2026-11-29: "just rebuild everything. I dont want to try and use anything old as it's based on a flawed
mechanism ... Rips? real holes preferred. would like for the exposed pockets to have real depth to them but of
course be careful here as it's two materials layered on top of each other so nothing deep", and of the loops "Use
however many look natural". This replaces create_mosh_pit_cutoffs_details.py and create_mosh_pit_belt.py, which
placed everything from (x, height) tables of the first reference and blended front against back at the side.

How things are placed (docs/reference-pack-workflow.md, rule 1): the shell is a tube with its own coordinates,
  u = millimetres along the waist edge from the centre front (her left positive, the centre back at +-L/2),
  v = millimetres down the shell's surface from the waist edge, along the shell's own columns.
Every detail is an object in (u, v): a band (the belt), straps (the loops), flat patches (pockets), seam lines,
openings (the rips), a pouch (each pocket bag), threads (the fringe). The reference pack only sizes them: each
reading from projects/mosh-pit/reference/pack/details-shorts.md (x from the centre line and height, in a front or
back view) is turned into (u, v) once, at the object's corners, by finding that point on the shell.

Objects (collection MP_Top, material MP_Top, face tags in MP_Region): MP_Belt 30 (wall 31), MP_Buckle 33 (prong
34), MP_Loops 20, MP_Yoke 16 (17), MP_BackPockets 18 (19), MP_PocketEdges 10 (11), MP_CoinPocket 12 (13), MP_Fly 14
(15), MP_RipThreads 24 (the denim round each rip is part of MP_Cutoffs, its turned lip tagged 23), MP_PocketBags 21,
MP_Fringe 22. MP_Cutoffs is rebuilt with the rips' windows cut out of it.

  blender.cmd --background reference/game/workbench/mosh-pit.blend --python-exit-code 1
      --python tools/create_mosh_pit_shorts_details.py -- [--save]
"""
import json
import math
import runpy
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402
sys.path.insert(0, str(ROOT / "tools"))
import mp_objlib as ob  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
sys.argv = ["blender", "--"] + [a for a in ARGS if a != "--save"]
G = runpy.run_path(str(ROOT / "tools/create_mosh_pit_cutoffs.py"))
T0 = time.time()
MM, H0 = 0.001, G["H0"]
shorts, pelvis, legs, bvh = G["shorts"], G["pelvis"], G["legs"], G["bvh"]
R, C2, NH, LEG_ROWS = G["R"], G["C2"], G["NH"], G["LEG_ROWS"]
SV = shorts.verts
REVIEW = ROOT / "projects/mosh-pit-top/review"
report = {}
ss = ml.smoothstep

# ---- the shell's own coordinates ---------------------------------------------------------------------------


def col_ids(c):
    """Vertex ids down the shell's column c: the waist edge, the pelvis rows, then that leg's rows to the hem."""
    c %= C2
    if c <= NH:
        return [pelvis[r][c] for r in range(R)] + [legs[1][i][c] for i in range(1, LEG_ROWS + 1)]
    return [pelvis[r][c] for r in range(R)] + [legs[-1][i][C2 - c] for i in range(1, LEG_ROWS + 1)]


COLS = [[SV[i].copy() for i in col_ids(c)] for c in range(C2)]
NROW = len(COLS[0])
CUMV = [np.concatenate([[0.0], np.cumsum([(a - b).length for a, b in zip(col[1:], col[:-1])])]) / MM for col in COLS]
CUMU = np.concatenate([[0.0], np.cumsum([(COLS[(c + 1) % C2][0] - COLS[c][0]).length for c in range(C2)])]) / MM
L = float(CUMU[-1])
U_SIDE = float(CUMU[NH // 2])                       # the side seam: the column at the side of the pelvis
report["waist_edge_mm"] = round(L, 1)
report["column_length_mm"] = dict(front=round(float(CUMV[0][-1]), 1), side=round(float(CUMV[NH // 2][-1]), 1),
                                  back=round(float(CUMV[NH][-1]), 1))


def on_col(c, v):
    col, cum = COLS[c % C2], CUMV[c % C2]
    if v <= 0:
        return col[0] + (col[0] - col[1]).normalized() * (-v * MM)
    if v >= cum[-1]:
        return col[-1] + (col[-1] - col[-2]).normalized() * ((v - cum[-1]) * MM)
    k = int(np.searchsorted(cum, v) - 1)
    f = (v - cum[k]) / (cum[k + 1] - cum[k])
    return col[k].lerp(col[k + 1], f)


def frac_col(u):
    a = u % L
    c = min(int(np.searchsorted(CUMU, a, side="right") - 1), C2 - 1)
    return c, (a - CUMU[c]) / (CUMU[c + 1] - CUMU[c])


def S(u, v):
    """The shell's point at u mm round the waist edge from the centre front and v mm down its surface."""
    c, f = frac_col(u)
    return on_col(c, v).lerp(on_col(c + 1, v), f)


def hem_v(u):
    c, f = frac_col(u)
    return float(CUMV[c][-1] * (1 - f) + CUMV[(c + 1) % C2][-1] * f)


def N(u, v, d=14.0):
    """The shell's outward normal there, over a 28 mm span: the shell is flat between its grid lines, and a normal
    taken cell by cell steps a raised piece into facets."""
    n = (S(u + d, v) - S(u - d, v)).cross(S(u, v + d) - S(u, v - d))
    return n.normalized()


def P(u, v, off=0.0):
    """A point off mm outside the shell (negative: inside it)."""
    return S(u, v) + N(u, v) * (off * MM)


def v_at_z(u, h_cm):
    """v where the shell's column at u is h_cm above the sole."""
    z = h_cm / 100 - H0
    lo, hi = 0.0, hem_v(u)
    for _ in range(40):
        mid = (lo + hi) / 2
        if S(u, mid).z > z:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def uv_at(x_mm, h_cm, view):
    """(u, v) of the shell's point seen at x_mm from the centre line (her left positive) and h_cm above the sole, in
    the front or the back view. Used once per corner of an object: the pictures size it, the shell places it."""
    if view == "front":
        lo, hi = -U_SIDE, U_SIDE                    # x grows with u across the front
        grow = 1
    else:
        lo, hi = (U_SIDE, L / 2 + 1) if x_mm >= 0 else (-L / 2 - 1, -U_SIDE)   # across the back x falls as u grows
        grow = -1
    for _ in range(40):
        mid = (lo + hi) / 2
        x = S(mid, v_at_z(mid, h_cm)).x / MM
        if (x < x_mm) == (grow > 0):
            lo = mid
        else:
            hi = mid
    u = (lo + hi) / 2
    return u, v_at_z(u, h_cm)


def uv_near(p, u, v, true=False):
    """(u, v) of the shell's point nearest to p, starting the search at (u, v). u is mm round the WAIST edge, so a
    unit of u is more or less than a millimetre elsewhere (across the seat 14 units span 108 mm). true=True scales
    each step by the surface's own length per unit and lands on the point (within 3 mm on the seat's curve). Without
    it a step takes a unit for a millimetre: that is how the front's pieces were placed and approved (their rips'
    outlines up to 12 mm off a true oval), so the front keeps it; on the back it left a rip's outline 44 mm off and
    its frame folded (2026-11-29)."""
    if not true:
        for _ in range(8):
            q = S(u, v)
            eu = (S(u + 3, v) - S(u - 3, v)).normalized()
            ev = (S(u, v + 3) - S(u, v - 3)).normalized()
            u += (p - q).dot(eu) / MM
            v += (p - q).dot(ev) / MM
        return u, v
    for _ in range(12):
        q = S(u, v)
        su = (S(u + 1.5, v) - S(u - 1.5, v)) / 3.0                 # m per unit of u
        sv = (S(u, v + 1.5) - S(u, v - 1.5)) / 3.0
        u += (p - q).dot(su) / max(su.length_squared, 1e-12)
        v += (p - q).dot(sv) / max(sv.length_squared, 1e-12)
    return u, v


# ---- building pieces ---------------------------------------------------------------------------------------


def quad(part, pts, want, tag):
    """A face through pts (3 or 4 points) turned to face along `want`."""
    a, b, c = pts[0], pts[1], pts[2]
    if (b - a).cross(c - a).dot(want) < 0:
        pts = pts[::-1]
    part.add(pts, [tuple(range(len(pts)))], [tag])


def slab(top, bot, tag, wall_tag, closed=False, walls="0123"):
    """A raised piece: `top` and `bot` are grids [i][k] of points (its outer face and where its sides end). Faces:
    the outer face, and a wall along each open edge named in `walls` (0: k = 0, 1: k = last, 2: i = 0, 3: i = last).
    closed: the piece runs right round (i wraps)."""
    part = ml.Part()
    ni, nk = len(top), len(top[0])
    for i in range(ni if closed else ni - 1):
        j = (i + 1) % ni
        for k in range(nk - 1):
            quad(part, [top[i][k], top[j][k], top[j][k + 1], top[i][k + 1]],
                 (top[i][k] - bot[i][k]) + (top[j][k + 1] - bot[j][k + 1]), tag)
        if "0" in walls:
            quad(part, [top[i][0], top[j][0], bot[j][0], bot[i][0]], top[i][0] - top[i][1], wall_tag)
        if "1" in walls:
            quad(part, [top[i][-1], top[j][-1], bot[j][-1], bot[i][-1]], top[i][-1] - top[i][-2], wall_tag)
    if not closed:
        for k in range(nk - 1):
            if "2" in walls:
                quad(part, [top[0][k], top[0][k + 1], bot[0][k + 1], bot[0][k]], top[0][k] - top[1][k], wall_tag)
            if "3" in walls:
                quad(part, [top[-1][k], top[-1][k + 1], bot[-1][k + 1], bot[-1][k]], top[-1][k] - top[-2][k], wall_tag)
    return part


def on_shell(uv, off_top, off_bot, tag, wall_tag, **kw):
    """A slab from a grid of (u, v): its face off_top mm outside the shell, its walls down to off_bot.
    off_top and off_bot are numbers or functions of (i, k)."""
    f = lambda o, i, k: o(i, k) if callable(o) else o
    top = [[P(u, v, f(off_top, i, k)) for k, (u, v) in enumerate(row)] for i, row in enumerate(uv)]
    bot = [[P(u, v, f(off_bot, i, k)) for k, (u, v) in enumerate(row)] for i, row in enumerate(uv)]
    return slab(top, bot, tag, wall_tag, **kw)


def lerp2(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def between(left, right, n):
    """A grid of (u, v) between two edges given as lists of (u, v) of one length: n + 1 points across each row."""
    return [[lerp2(a, b, s / n) for a, b in zip(left, right)] for s in range(n + 1)]


def resample(poly, n):
    """n + 1 points evenly along a polyline of (u, v)."""
    p = np.array(poly, float)
    d = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    t = np.linspace(0, d[-1], n + 1)
    return list(zip(np.interp(t, d, p[:, 0]), np.interp(t, d, p[:, 1])))


made, tris = {}, {}


def finish(name, part, sharp=50):
    ob.weld(part)                                               # faces built corner by corner: join them (mp_objlib.weld)
    ml.tidy(part)
    sharp = None if name == "MP_Cutoffs" else sharp            # the shell is one smooth cloth; raised pieces keep their edges
    obj, n = ml.make_object(name, part, "MP_Top", "MP_Top", tag_attr="MP_Region", sharp_angle=sharp)
    made[name], tris[name] = part, n


# ---- the belt: its own object, a band of one width with a flat top edge ----------------------------------------
# The user, 2026-11-29: "the belt itself should also be an object and constructed as a long piece that has a
# consistent shape. What is a belt? Its an elliptical cylindrical band." A first belt laid in the shell's (u, v) was
# 36.8-43.5 mm wide with its lower edge 10 mm off a plane: the shell's columns lean, so "a fixed distance down the
# column" is not a fixed width. Now the belt is built on its own: stations round the pelvis's axis; at each, the top
# edge is where the belt's plane (the waist's flat cut, BELT_DROP lower) meets the shorts, and the bottom edge is
# BELT_W from it, straight, in the same upright plane through the axis. The band is flat across its width, as
# leather is, and stands BELT_GAP off the cloth where it comes nearest.
from mathutils.bvhtree import BVHTree  # noqa: E402

BELT_DROP, BELT_W, BELT_GAP, BELT_T = 6.0, 42.0, 1.5, 3.5     # mm [pack: 40-43 wide; 6 under the waist edge, mine]
WP = G["WAIST_PLANE"]
_outer = [f for f, t in zip(shorts.faces, shorts.tags) if t in (1, 2, 3)]
SHELL_BVH = BVHTree.FromPolygons([tuple(v) for v in SV], _outer)
AX = G["pelvis_axis"](1.10)


def shell_r(phi, z):
    """Distance from the pelvis's axis to the shorts at azimuth phi (0 front, her left positive) and height z."""
    d = Vector((math.sin(phi), math.cos(phi), 0.0))
    for drop in (0.0, 0.004, 0.008, 0.012, 0.02):                             # just over the waist edge: read a little lower
        hit = SHELL_BVH.ray_cast(Vector((0.0, AX.y, z - drop)) + d * 0.5, -d, 0.6)   # from outside in: the outer face
        if hit[0] is not None:
            return 0.5 - hit[3]
    raise RuntimeError(f"no shorts at azimuth {math.degrees(phi):.0f}, z {z:.3f}")


NST = 168
PHI = [math.tau * i / NST for i in range(NST)]
st_top, st_bot, st_dir = [], [], []
for phi in PHI:
    d = Vector((math.sin(phi), math.cos(phi), 0.0))
    z = 1.10
    for _ in range(8):                                                        # the belt's plane meets the shorts
        r = shell_r(phi, z)
        y = AX.y + d.y * r
        z = (WP[0] + WP[1] * y / MM) / 100 - H0 - BELT_DROP * MM
    top = Vector((d.x * r, AX.y + d.y * r, z))
    lo, hi = z - 0.06, z - 0.02                                               # the bottom edge: BELT_W from the top
    for _ in range(30):
        zb = (lo + hi) / 2
        rb = shell_r(phi, zb)
        q = Vector((d.x * rb, AX.y + d.y * rb, zb))
        if (q - top).length > BELT_W * MM:
            lo = zb
        else:
            hi = zb
    st_top.append(top)
    st_bot.append(q)
    st_dir.append(d)
# how far the cloth bulges past the straight line between the two edges, anywhere round: the whole band stands that
# much further out, the same all round
bulge = 0.0
for phi, top, bot, d in zip(PHI, st_top, st_bot, st_dir):
    for t in (0.25, 0.5, 0.75):
        m = top.lerp(bot, t)
        r = shell_r(phi, m.z)
        bulge = max(bulge, r - Vector((m.x, m.y - AX.y, 0)).length)
IN, OUT = (bulge / MM + BELT_GAP), (bulge / MM + BELT_GAP + BELT_T)
ARC = np.concatenate([[0.0], np.cumsum([(st_top[(i + 1) % NST] - st_top[i]).length for i in range(NST)])]) / MM
LB = float(ARC[-1])                                                           # the belt's length round its top edge


def B(s_mm, t, h):
    """A point of the belt: s_mm round it from the centre front (her left positive), t across its width (0 top, 1
    bottom), h mm outside the line between its edges."""
    a = s_mm % LB
    i = min(int(np.searchsorted(ARC, a, side="right") - 1), NST - 1)
    f = (a - ARC[i]) / (ARC[i + 1] - ARC[i])
    j = (i + 1) % NST
    top, bot = st_top[i].lerp(st_top[j], f), st_bot[i].lerp(st_bot[j], f)
    d = st_dir[i].lerp(st_dir[j], f).normalized()
    return top.lerp(bot, t) + d * (h * MM)


# ---- the belt is made first, flat, as the separate thing it is; then it is put on -------------------------------
# The user, 2026-11-29: "could you build the belt as a separate item first (separate as not on top of the shorts)
# based on what you measured the length to be, and then map it onto/into the shorts afterwards? ... In real life the
# belt is a separate thing that is then worn. it's not integrated into the shorts to begin with."
# So: a strap in its own flat space, x along its length from the buckle's bar, y across it, z its thickness. Its
# length is the path round the shorts (LB, measured above) plus the tail that passes the buckle. Wearing it is one
# rule, wear(): x goes round the path, y across the band, z outward; past one full turn the strap lies over its own
# start, which is the tail.
TAIL, TIP = 118.0, 26.0                                                      # mm past the buckle [pack: the tip 11-12 cm out]
STRAP = LB + TAIL
half_w = lambda x: (BELT_W / 2) * (1.0 if x < STRAP - TIP else math.sqrt(max(0.0, 1 - ((x - (STRAP - TIP)) / TIP) ** 2)))
xs = list(np.arange(0.0, STRAP - TIP, 5.0)) + list(np.linspace(STRAP - TIP, STRAP - 0.4, 9))
ease = lambda k: 0.8 if k in (0, 4) else 0.0                                 # eased edges
flat_top = [[Vector((x, (k / 2 - 1) * half_w(x), BELT_T - ease(k))) * MM for k in range(5)] for x in xs]
flat_bot = [[Vector((x, (k / 2 - 1) * half_w(x), 0.0)) * MM for k in range(5)] for x in xs]
belt_flat = slab(flat_top, flat_bot, 30, 31)

BK_W, BK_H, BK_BAR, BK_T = 66.0, 51.0, 7.0, 4.0                              # the buckle [pack: 6.6 x 5.1 cm]
buckle_flat = ml.Part()
ZB = 2 * BELT_T + 1.0                                                        # it sits over two layers of strap


def rect_loop(hw, hh, n=6):
    pts = []
    for (x0, y0), (x1, y1) in (((-hw, -hh), (hw, -hh)), ((hw, -hh), (hw, hh)), ((hw, hh), (-hw, hh)), ((-hw, hh), (-hw, -hh))):
        pts += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
    return pts


# The buckle, remodelled 2026-11-29 (the user: "it looks too perfect as it is now"). The first was an exact rectangle of
# flat bars with sharp edges and a flat prong. The source's is cast metal: a frame of one thick rounded bar bent
# into a rectangle with round corners, knocked about, and a round prong that tapers to its tip and rests on the far
# bar. So: a bar of oval section swept round a rounded rectangle, dented a little all over, and a tapered rod.
BK_R, BK_SEC, BK_N = 9.0, 10, 72                                             # corner radius of the bar's centre line, mm; section sides; stations [mine]
BK_DENT = 0.45                                                               # dents, mm either way [mine]
_hw, _hh, _a, _b = BK_W / 2 - BK_BAR / 2, BK_H / 2 - BK_BAR / 2, BK_BAR / 2, (BK_T + 1.2) / 2


def _frame_line(n):
    """n points evenly round the bar's centre line (a rectangle with round corners), with the outward direction."""
    segs = []
    for cx, cy, a0 in ((_hw - BK_R, _hh - BK_R, 0.0), (-_hw + BK_R, _hh - BK_R, 90.0), (-_hw + BK_R, -_hh + BK_R, 180.0), (_hw - BK_R, -_hh + BK_R, 270.0)):
        for k in range(13):
            t = math.radians(a0 + 90.0 * k / 12)
            segs.append((cx + BK_R * math.cos(t), cy + BK_R * math.sin(t)))
    pts = np.array(segs + [segs[0]])
    d = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(pts, axis=0).T))])
    t = np.linspace(0, d[-1], n, endpoint=False)
    xy = np.stack([np.interp(t, d, pts[:, 0]), np.interp(t, d, pts[:, 1])], 1)
    tan = np.roll(xy, -1, 0) - np.roll(xy, 1, 0)
    tan /= np.linalg.norm(tan, axis=1, keepdims=True)
    return xy, np.stack([tan[:, 1], -tan[:, 0]], 1)


_rng = np.random.default_rng(33)


def _smooth_noise(n, m, passes=3):
    a_ = _rng.standard_normal((n, m))
    for _ in range(passes):
        a_ = (a_ + np.roll(a_, 1, 0) + np.roll(a_, -1, 0) + np.roll(a_, 1, 1) + np.roll(a_, -1, 1)) / 5
    return a_ / max(float(np.abs(a_).max()), 1e-9)


_xy, _out = _frame_line(BK_N)
_dent = _smooth_noise(BK_N, BK_SEC) * BK_DENT
_wob = _smooth_noise(BK_N, 1, 6)[:, 0] * 0.5                                 # the frame is not quite flat either
ZC = ZB + _b
rings = []
for i in range(BK_N):
    ring = []
    for k in range(BK_SEC):
        t = math.tau * k / BK_SEC
        r_a, r_b = _a * math.cos(t), _b * math.sin(t)
        grow = 1 + _dent[i, k] / max(math.hypot(r_a, r_b), 1e-6)
        ring.append(Vector((_xy[i, 0] + _out[i, 0] * r_a * grow, _xy[i, 1] + _out[i, 1] * r_a * grow, ZC + _wob[i] + r_b * grow)) * MM)
    rings.append(ring)
for i in range(BK_N):
    j = (i + 1) % BK_N
    for k in range(BK_SEC):
        m = (k + 1) % BK_SEC
        mid = (rings[i][k] + rings[j][m]) / 2
        quad(buckle_flat, [rings[i][k], rings[j][k], rings[j][m], rings[i][m]], mid - Vector((_xy[i, 0], _xy[i, 1], ZC)) * MM, 33)
# the prong: a round rod from over the near bar, down toward the strap, up onto the far bar, thinner to its tip
PR_N, PR_SEC = 14, 8
pr = []
for i in range(PR_N + 1):
    f = i / PR_N
    x = -_hw - 1.0 + (2 * _hw + 3.0) * f
    rad = 2.5 - 1.2 * f
    z = ZB + 2 * _b + BK_DENT + rad + 0.5 - 2.6 * math.sin(math.pi * min(1.0, f / 0.85)) ** 2 * (1 - f)   # clear of both bars
    pr.append([Vector((x, 0.6 * math.sin(3.0 * f) + rad * math.cos(math.tau * k / PR_SEC), z + rad * math.sin(math.tau * k / PR_SEC))) * MM for k in range(PR_SEC)])
for i in range(PR_N):
    for k in range(PR_SEC):
        m = (k + 1) % PR_SEC
        c = sum(pr[i], Vector()) / PR_SEC
        quad(buckle_flat, [pr[i][k], pr[i + 1][k], pr[i + 1][m], pr[i][m]], (pr[i][k] + pr[i][m]) / 2 - c, 34)
for ring, want in ((pr[0], Vector((-1, 0, 0))), (pr[-1], Vector((1, 0, 0)))):   # its two ends
    c = sum(ring, Vector()) / PR_SEC
    for k in range(PR_SEC):
        quad(buckle_flat, [c, ring[k], ring[(k + 1) % PR_SEC]], want, 34)
report["buckle"] = dict(size_mm=[BK_W, BK_H], bar_mm=[BK_BAR, round(2 * _b, 1)], corner_radius_mm=BK_R, dent_mm=BK_DENT,
                        prong_mm=[5.0, 2.6])


def wear(q):
    """Where a point of the flat belt or buckle is when worn."""
    x, y, z = q.x / MM, q.y / MM, q.z / MM
    lift = (BELT_T + 0.4) * ss(LB - 40.0, LB - 8.0, x)                        # the tail rises over the strap's start
    return B(x, 0.5 + y / BELT_W, IN + z + lift)


def worn(part):
    out = ml.Part()
    out.add([wear(v) for v in part.verts], part.faces, part.tags)
    return out


# the flat pieces, kept to look at (collection MP_Flat, laid on the floor in front of her; never exported)
if "MP_Flat" not in bpy.data.collections:
    bpy.context.scene.collection.children.link(bpy.data.collections.new("MP_Flat"))
for name, part in (("MP_BeltFlat", belt_flat), ("MP_BuckleFlat", buckle_flat)):
    laid = ml.Part()
    laid.add([Vector((v.x - STRAP * MM / 2, v.y + 0.6, v.z)) for v in part.verts], part.faces, part.tags)
    ml.make_object(name, laid, "MP_Flat", "MP_Top", tag_attr="MP_Region", sharp_angle=50)
finish("MP_Belt", worn(belt_flat), sharp=50)
finish("MP_Buckle", worn(buckle_flat), sharp=40)
nb = int(round(LB / 5.0))
_t = np.array([B(i * LB / nb, 0, OUT) for i in range(nb)])
_b = np.array([B(i * LB / nb, 1, OUT) for i in range(nb)])
_w = np.linalg.norm(_t - _b, axis=1) / MM
_res = {}
for _n, _e in (("top", _t), ("bottom", _b)):
    _A = np.column_stack([np.ones(len(_e)), _e[:, 0], _e[:, 1]])
    _c, *_ = np.linalg.lstsq(_A, _e[:, 2], rcond=None)
    _res[_n] = round(float(np.abs(_A @ _c - _e[:, 2]).max() / MM), 2)
report["belt"] = dict(strap_mm=dict(length=round(STRAP, 1), round_the_shorts=round(LB, 1), tail=TAIL, width=BELT_W, thick=BELT_T),
                      worn_width_mm=[round(float(_w.min()), 2), round(float(_w.max()), 2)],
                      edge_off_its_plane_mm=_res, stands_off_cloth_mm=[BELT_GAP, round(IN, 2)],
                      top_cm=dict(front=round((_t[0][2] + H0) * 100, 1), back=round((_t[nb // 2][2] + H0) * 100, 1)))

# ---- belt loops: short straps over the belt, sewn to the shorts above and below it ------------------------------
LOOP_W, LOOP_T, LOOP_PAST = 13.0, 1.8, 6.0                                   # [pack: 1.3 cm wide; 1.8 thick, mine]
LOOP_UP = BELT_DROP - 2.0                                                     # above the belt: it ends on the band, under its edge
side_s = float(ARC[NST // 4])                                                 # the belt's side, her left
LOOPS_S = [-80.0, 80.0, side_s + 18, -(side_s + 18), LB / 2, LB / 2 - 123, LB / 2 + 123]   # seven; the side ones just behind the side seam, clear of the coin pocket
loops = ml.Part()
for s0 in LOOPS_S:
    over_tail = (BELT_T + 0.4) if 0 < s0 < TAIL else 0.0                     # her left front loop holds the tail too
    cols_t, cols_b = [], []
    for i in range(3):
        sx = s0 - LOOP_W / 2 + LOOP_W * i / 2
        top_e, bot_e = B(sx, 0, 0), B(sx, 1, 0)
        down = (bot_e - top_e).normalized()
        dvec = (B(sx, 0, 1) - top_e).normalized()                             # outward
        pts = []
        for k, t in enumerate(np.linspace(-LOOP_UP / BELT_W, 1 + LOOP_PAST / BELT_W, 13)):
            over = min(ss(-LOOP_UP / BELT_W, -0.5 / BELT_W, t), 1 - ss(1 + 0.5 / BELT_W, 1 + LOOP_PAST / BELT_W, t))
            base = top_e + down * (t * BELT_W * MM)
            phi = math.atan2(base.x, base.y - AX.y)
            r = shell_r(phi, base.z)
            on_cloth = Vector((math.sin(phi) * r, AX.y + math.cos(phi) * r, base.z)) + dvec * (1.0 * MM)
            over_belt = base + dvec * ((OUT + over_tail + 0.5) * MM)
            pts.append((on_cloth.lerp(over_belt, over), dvec))
        cols_t.append([q + n * (LOOP_T * MM) for q, n in pts])
        cols_b.append([q - n * (0.1 * MM) for q, n in pts])
    loops.extend(slab(cols_t, cols_b, 20, 20))
finish("MP_Loops", loops)

# ---- the back: yoke seam and patch pockets ---------------------------------------------------------------------
# A rip in each back pocket, a real hole like the front ones (the user, 2026-11-29: "make the back-pocket rips cut as
# real holes like the front ones"). They are not in the source picture: the wear painting put one in the middle of
# each pocket, and the user kept them. Per side: (x_inner, x_outer, h_low, h_high), mm and cm, in the back view
# [mine, after the painting]. The hole goes through the pocket patch and the shell onto a cotton backing.
BACK_RIPS = {1: [(82, 134, 100.5, 102.1)], -1: [(86, 130, 100.8, 102.0)]}


def rip_frame(sgn, xi, xo, hl, hh, view):
    """A rip's place on the shell: (u, v) of its centre, the centre, the normal, level and up-the-cloth directions,
    and its half sizes in mm."""
    uc, vcn = uv_at(sgn * (xi + xo) / 2, (hl + hh) / 2, view)
    centre, nrm = S(uc, vcn), N(uc, vcn)
    ez = (Vector((0, 0, 1)) - nrm * nrm.z).normalized()
    ex = ez.cross(nrm).normalized()
    return uc, vcn, centre, nrm, ex, ez, (xo - xi) / 2, (hh - hl) * 10 / 2


def back_depth(centre):
    """How far behind the denim a back rip's backing can lie, mm: the seat is close to the skin, so the room is what
    is there less 0.8 mm, and never more than BAG_IN."""
    hit = bvh.find_nearest(centre)
    return max(0.9, min(4.0, (centre - hit[0]).length / MM - 0.8))


def tear(part, g, off, tag, wall_tag, frame, grow=1.12, seed=11):
    """Open a patch laid on the shell (grid g of (u, v), its face off(i, k) mm out) over a rip: the grid cells over
    the rip are taken out and a frame joins their edge to the hole's, a little larger than the shell's own hole, its
    edge turned in to the shell."""
    uc, vcn, centre, nrm, ex, ez, ru, rv = frame
    inside = lambda q: ((q - centre).dot(ex) / (ru * grow * MM + 5 * MM)) ** 2 + ((q - centre).dot(ez) / (rv * grow * MM + 4 * MM)) ** 2 < 1
    hit = [(i, k) for i, row in enumerate(g) for k, (u, v) in enumerate(row) if inside(S(u, v))]
    i0, i1 = min(i for i, _ in hit) - 1, max(i for i, _ in hit) + 1
    k0, k1 = min(k for _, k in hit) - 1, max(k for _, k in hit) + 1
    assert i0 >= 1 and k0 >= 1 and i1 <= len(g) - 2 and k1 <= len(g[0]) - 2, "the rip reaches the patch's edge"
    top = lambda i, k: P(*g[i][k], off(i, k))
    key = lambda q: (round(q.x, 6), round(q.y, 6), round(q.z, 6))
    block = {key(top(i, k)) for i in range(i0, i1 + 1) for k in range(k0, k1 + 1)}
    keep = [fi for fi, f in enumerate(part.faces) if not all(key(part.verts[v]) in block for v in f)]
    removed = len(part.faces) - len(keep)
    part.faces = [part.faces[fi] for fi in keep]
    part.tags = [part.tags[fi] for fi in keep]
    per = [(i, k0) for i in range(i0, i1 + 1)] + [(i1, k) for k in range(k0 + 1, k1 + 1)]
    per += [(i, k1) for i in range(i1 - 1, i0 - 1, -1)] + [(i0, k) for k in range(k1 - 1, k0, -1)]
    outer = [top(i, k) for i, k in per]
    n = len(outer)
    rng_ = np.random.default_rng(seed)
    jag = grow * (1 + 0.12 * rng_.standard_normal(n))
    jag = (jag + np.roll(jag, 1) + np.roll(jag, -1)) / 3
    ang = [math.atan2((q - centre).dot(ez) / rv, (q - centre).dot(ex) / ru) for q in outer]
    edge_uv = [uv_near(centre + (ex * (ru * j * math.cos(t)) + ez * (rv * j * math.sin(t))) * MM, uc, vcn, True) for t, j in zip(ang, jag)]
    off_mid = float(np.mean([off(i, k) for i, k in per]))
    inner = [P(u, v, off_mid) for u, v in edge_uv]
    lip = [P(u, v, 0.25) for u, v in edge_uv]
    for a in range(n):
        b = (a + 1) % n
        quad(part, [outer[a], outer[b], inner[b], inner[a]], nrm, tag)
        quad(part, [inner[a], inner[b], lip[b], lip[a]], centre - inner[a], wall_tag)
    return removed


yoke = ml.Part()
pockets = ml.Part()
for sgn in (1, -1):                                                           # her left, her right
    u_cb = sgn * L / 2
    a = (u_cb, v_at_z(u_cb, 107.0))                                           # [pack: 107 at the centre back]
    b = (sgn * (U_SIDE + 14), v_at_z(sgn * U_SIDE, 109.0))                    # [pack: 109 at the sides]; ends short of the side seam
    line = [lerp2(a, b, t) for t in np.linspace(0, 1, 41)]
    g = between([(u, v - 4.5) for u, v in line], [(u, v + 4.5) for u, v in line], 2)
    g = [list(r) for r in zip(*g)]                                            # i along the seam, k across it
    yoke.extend(on_shell(g, lambda i, k: 1.3 if k == 1 else 0.9, 0.6, 16, 17, walls="01"))
    # a five-sided patch: top edge, two sides, a point [pack: top 105.7 from 4.2 to 15.6 out; corners 97 at 5.5 and
    # 15.8; point 94.8 at 10.8]
    ti, to = uv_at(sgn * 42, 105.7, "back"), uv_at(sgn * 156, 105.7, "back")
    ci, co = uv_at(sgn * 55, 97.0, "back"), uv_at(sgn * 158, 97.0, "back")
    pt = uv_at(sgn * 108, 94.8, "back")
    inner = resample([ti, ci], 18) + resample([ci, pt], 12)[1:]
    outer = resample([to, co], 18) + resample([co, pt], 12)[1:]
    g = between(inner, outer, 26)
    gape = lambda i, k: 1.3 + 0.8 * math.sin(math.pi * i / 26) * max(0.0, 1 - k / 6)   # the mouth stands open a little
    patch = on_shell(g, lambda i, k: gape(i, k) + 0.3, 0.6, 18, 19)
    for rip in BACK_RIPS[sgn]:
        report.setdefault("back_pocket_cells_cut", []).append(tear(patch, g, lambda i, k: gape(i, k) + 0.3, 18, 19, rip_frame(sgn, *rip, "back")))
    pockets.extend(patch)
    report.setdefault("back_pocket_mm", {})["left" if sgn > 0 else "right"] = dict(
        top_width=round((P(*ti) - P(*to)).length / MM, 1), side=round((P(*ti) - P(*ci)).length / MM, 1),
        point_above_hem=round(hem_v(pt[0]) - pt[1], 1))
finish("MP_Yoke", yoke)
finish("MP_BackPockets", pockets)

# ---- the front: scoop pocket edges, coin pocket, fly -----------------------------------------------------------
edges = ml.Part()
SCOOP = {}
for sgn in (1, -1):
    a = uv_at(sgn * 95, 109.0, "front")                                       # [pack: 9-10 out, under the band]
    b = (sgn * (U_SIDE - 2), v_at_z(sgn * U_SIDE, 106.0))                     # [pack: the side at 105.5-106.5]
    th = np.linspace(0, math.pi / 2, 21)                                      # a quarter of an oval: down, then out
    line = [(a[0] + (b[0] - a[0]) * (1 - math.cos(t)), a[1] + (b[1] - a[1]) * math.sin(t)) for t in th]
    SCOOP[sgn] = line
    g = between([(u, v - 3.0) for u, v in line], [(u, v + 3.0) for u, v in line], 2)
    g = [list(r) for r in zip(*g)]
    edges.extend(on_shell(g, lambda i, k: (1.6 if k < 2 else 0.75), 0.6, 10, 11, walls="0"))
finish("MP_PocketEdges", edges)
c0, c1 = uv_at(-172, 109.1, "front"), uv_at(-132, 109.1, "front")             # [pack: 13 to 17.5 out, 107 to 109.7]
c2, c3 = uv_at(-172, 107.3, "front"), uv_at(-132, 107.3, "front")
finish("MP_CoinPocket", on_shell(between(resample([c0, c2], 8), resample([c1, c3], 8), 12), 1.4, 0.6, 12, 13))
f_top, f_end = BELT_DROP + BELT_W + 8, v_at_z(0.0, 99.5)                      # [pack: down to 99.5, 3.5 cm wide]
u_fly = uv_at(32, 105.0, "front")[0]
fly_edge = [(u_fly, f_top + (f_end - 30 - f_top) * t) for t in np.linspace(0, 1, 12)]
fly_edge += [(4 + (u_fly - 4) * math.cos(t), f_end - 30 + 30 * math.sin(t)) for t in np.linspace(0, math.pi / 2, 9)[1:]]
g = between([(u - 1.5 * np.sign(u_fly), v) for u, v in fly_edge], [(u + 1.5, v) for u, v in fly_edge], 1)
g = [list(r) for r in zip(*g)]
finish("MP_Fly", on_shell(g, 1.3, 0.8, 14, 15))

# ---- the rips: openings in the front panel, onto the pocket bags ------------------------------------------------
# Each rip is a real hole: a block of the shell's own cells is taken out and filled by a finer frame whose inner
# edge is the rip, its edge turned in by the denim's thickness. The bag lies BAG_IN behind the denim (the user:
# "real depth ... nothing deep"). Heights read from the pack, raised where the flat-cut hem would leave under 10 mm
# of denim below a rip (the reference is a guide).
BAG_IN, DENIM_T = 4.0, 1.3
RIPS = {  # per side: (x_inner, x_outer, h_low, h_high) in mm and cm, read from the front view
    -1: [(110, 180, 99.6, 102.6), (112, 145, 104.2, 105.0)],
    1: [(105, 165, 99.4, 101.2), (100, 125, 103.2, 103.9)],
}
threads = ml.Part()
cut, used = set(), set()
ROWS_V = lambda c: CUMV[c % C2]
rng = np.random.default_rng(7)
ALL_RIPS = [(sgn, r, "front") for sgn, rips in RIPS.items() for r in rips] + [(sgn, r, "back") for sgn, rips in BACK_RIPS.items() for r in rips]
for sgn, (xi, xo, hl, hh), view in ALL_RIPS:
    if True:
        # the rip is a level oval on the panel: its centre found on the shell, its size true along the cloth
        uc, vcn = uv_at(sgn * (xi + xo) / 2, (hl + hh) / 2, view)
        centre, nrm = S(uc, vcn), N(uc, vcn)
        ez = (Vector((0, 0, 1)) - nrm * nrm.z).normalized()                   # up the cloth
        ex = ez.cross(nrm).normalized()                                       # level along it
        ru, rv = (xo - xi) / 2, (hh - hl) * 10 / 2                            # half sizes, mm
        ring_uv = [uv_near(centre + (ex * (ru * math.cos(t)) + ez * (rv * math.sin(t))) * MM, uc, vcn, view == "back")
                   for t in np.linspace(0, math.tau, 24, endpoint=False)]
        u0, u1 = min(q[0] for q in ring_uv), max(q[0] for q in ring_uv)
        v0, v1 = min(q[1] for q in ring_uv), max(q[1] for q in ring_uv)
        ca, cb = frac_col(u0 - 4)[0], frac_col(u1 + 4)[0] + 1                 # the block of shell cells, a margin round
        cols = list(range(ca, cb + 1)) if ca <= cb else list(range(ca, C2)) + list(range(0, cb + 1))
        cm = cols[len(cols) // 2]
        # rows: v runs down each column on its own, and on the seat a row lies at a different v from column to column,
        # so the block takes the rows that clear the rip in every one of its columns (2026-11-29: read from the middle
        # column alone, the back rips' block did not contain the rip and its frame folded)
        rcols = cols if view == "back" else [cm]                               # the front as it was approved
        ra = max(1, min(int(np.searchsorted(ROWS_V(c), v0 - 3) - 1) for c in rcols))
        rb = min(NROW - 2, max(int(np.searchsorted(ROWS_V(c), v1 + 3)) for c in rcols))
        block = {col_ids(c)[r] for c in cols for r in range(ra, rb + 1)}
        if block & used:                                                      # two windows may not share a cell
            report.setdefault("rips_skipped", []).append((sgn, xi, xo, hl, hh))
            continue
        used |= block
        cut |= {fi for fi, f in enumerate(shorts.faces) if all(i in block for i in f)}
        # the window's edge: the shell's own vertices round the block, so the frame joins the shell point for point
        # and shades as one cloth with it
        per_ids = [col_ids(c)[ra] for c in cols] + [col_ids(cols[-1])[r] for r in range(ra + 1, rb + 1)]
        per_ids += [col_ids(c)[rb] for c in cols[-2::-1]] + [col_ids(cols[0])[r] for r in range(rb - 1, ra, -1)]
        outer = [SV[i] for i in per_ids]
        nper = len(outer)
        # the rip's edge: the oval, a little ragged, each point on the ray from the centre to a point of the window's
        # edge, so the frame between them never folds
        ang0 = [math.atan2((p - centre).dot(ez) / rv, (p - centre).dot(ex) / ru) for p in outer]
        jag = 1 + 0.14 * rng.standard_normal(nper)
        jag = (jag + np.roll(jag, 1) + np.roll(jag, -1)) / 3
        rip_uv = [uv_near(centre + (ex * (ru * j * math.cos(t)) + ez * (rv * j * math.sin(t))) * MM, uc, vcn, view == "back")
                  for t, j in zip(ang0, jag)]
        inner = [P(u, v) for u, v in rip_uv]
        lip = [P(u, v, -DENIM_T) for u, v in rip_uv]
        mids = [o.lerp(i, 0.5) for o, i in zip(outer, inner)]
        base = len(shorts.verts)                                              # new vertices: mids, inner, lip
        shorts.verts += mids + inner + lip
        for i in range(nper):
            j = (i + 1) % nper
            m_i, m_j, i_i, i_j, l_i, l_j = base + i, base + j, base + nper + i, base + nper + j, base + 2 * nper + i, base + 2 * nper + j
            for ids, want, tag in (((per_ids[i], per_ids[j], m_j, m_i), nrm, 2), ((m_i, m_j, i_j, i_i), nrm, 2),
                                   ((i_i, i_j, l_j, l_i), centre - inner[i], 23)):
                pa, pb, pc = (shorts.verts[k] for k in ids[:3])
                shorts.faces.append(ids if (pb - pa).cross(pc - pa).dot(want) >= 0 else ids[::-1])
                shorts.tags.append(tag)
        # loose threads across the opening, just behind the face of the denim
        for t in np.linspace(-0.55, 0.55, 3 if rv > 8 else 1):
            half = ru * math.sqrt(max(0.05, 1 - t * t)) * 0.86
            mid = centre + ez * (rv * t * MM)
            line = [uv_near(mid + ex * ((-half + 2 * half * i / 10) * MM), uc, vcn, view == "back") for i in range(11)]
            td = 1.6 if view == "front" else 0.35 * back_depth(centre)      # the seat has little room behind the denim
            top_ = [[P(u, v - 0.6, -td), P(u, v + 0.6, -td)] for u, v in line]
            bot_ = [[P(u, v - 0.6, -td - 0.5), P(u, v + 0.6, -td - 0.5)] for u, v in line]
            threads.extend(slab(top_, bot_, 24, 24, walls="01"))
keep = [fi for fi in range(len(shorts.faces)) if fi not in cut]
shorts.faces = [shorts.faces[i] for i in keep]
shorts.tags = [shorts.tags[i] for i in keep]
report["shell_faces_cut_for_rips"] = len(cut)
finish("MP_Cutoffs", shorts)
# Each face's panel, for the UV stage's seams (tools/uv_mosh_pit.py): 1 front left, 2 back left, 3 back right, 4 front
# right, cut where real cut-offs are sewn: the centre front and back, the side seams and the inseams. Read from the
# shell's own columns, so every seam runs along one grid line.
from mathutils.kdtree import KDTree  # noqa: E402

_key = lambda q: (round(q.x, 6), round(q.y, 6), round(q.z, 6))
_col = {}
for c_ in range(C2):
    for vid in col_ids(c_):
        _col.setdefault(_key(SV[vid]), ("p", c_))
for side_ in (1, -1):
    for row_ in legs[side_]:
        for j_ in range(NH + 1, len(row_)):
            _col.setdefault(_key(SV[row_[j_]]), ("s", side_, j_))
_mid_j = (NH + 1 + len(legs[1][0]) - 1) / 2
_kd = KDTree(len(_col))
_keys = list(_col)
for i_, k_ in enumerate(_keys):
    _kd.insert(k_, i_)
_kd.balance()


def _panel(found):
    seam = [f_ for f_ in found if f_[0] == "s"]
    if seam:                                                     # the inner thigh: front or back of the inseam
        side_ = seam[0][1]
        front_ = sum(f_[2] for f_ in seam) / len(seam) > _mid_j
        return (1 if front_ else 2) if side_ > 0 else (4 if front_ else 3)
    ang = [math.tau * f_[1] / C2 for f_ in found]
    c_ = (math.atan2(sum(math.sin(a_) for a_ in ang), sum(math.cos(a_) for a_ in ang)) % math.tau) / math.tau * C2
    return 1 if c_ < NH / 2 else 2 if c_ < NH else 3 if c_ < NH * 1.5 else 4


_me = bpy.data.objects["MP_Cutoffs"].data
_attr = _me.attributes.new("MP_Panel", "INT", "FACE")
_vals = []
for poly in _me.polygons:
    found = [_col[_key(_me.vertices[v_].co)] for v_ in poly.vertices if _key(_me.vertices[v_].co) in _col]
    if not found:                                                # a rip's own new faces: the panel of the nearest shell point
        found = [_col[_keys[_kd.find(poly.center)[1]]]]
    _vals.append(_panel(found))
_attr.data.foreach_set("value", _vals)
report["panel_faces"] = {k_: _vals.count(k_) for k_ in (1, 2, 3, 4)}
finish("MP_RipThreads", threads)

# ---- pocket bags: a flat pouch hung inside each front panel, from the pocket opening to below the hem ------------
BAG_T = 1.2
BAG_LOW = ((0.0, 96.3), (0.28, 92.0), (1.0, 94.0))                            # its lower edge, cm, inner to outer [pack]
bags = ml.Part()
for sgn in (1, -1):
    ui = uv_at(sgn * 100, 100.0, "front")[0]                                  # [pack: 10.5 to 19.5 out]
    uo = sgn * (U_SIDE - 6)
    nI, nK = 20, 30
    grid_f, grid_b = [], []
    for i in range(nI + 1):
        s = i / nI
        u = ui + (uo - ui) * s
        v_top = float(np.interp(abs(u), sorted(abs(a) for a, _ in SCOOP[sgn]),
                                [b for _, b in sorted(SCOOP[sgn], key=lambda q: abs(q[0]))])) + 12   # under the pocket's edge
        hv = hem_v(u)
        z_low = float(np.interp(s, [a for a, _ in BAG_LOW], [b for _, b in BAG_LOW])) / 100 - H0
        col_f, col_b = [], []
        for k in range(nK + 1):
            t = k / nK
            if t <= 0.6:                                                      # inside the shorts: behind the denim
                v = v_top + (hv - v_top) * (t / 0.6)
                p, n = S(u, v), N(u, v)
            else:                                                             # below the hem: it hangs
                hem_p, n = S(u, hv), N(u, hv - 3)
                p = Vector((hem_p.x, hem_p.y, hem_p.z + (z_low - hem_p.z) * ((t - 0.6) / 0.4)))
            q = p - n * (BAG_IN * MM)
            hit = bvh.find_nearest(q)                                         # never nearer the skin than 2.5 mm
            if hit[0] is not None:
                away = q - hit[0]
                if away.dot(hit[1]) < 2.5 * MM:
                    q = hit[0] + hit[1] * (2.5 * MM)
            col_f.append(q)
            col_b.append(q - n * (BAG_T * MM))
        grid_f.append(col_f)
        grid_b.append(col_b)
    for _ in range(6):                                                        # the hanging part: even out the steps
        new_f = [list(c) for c in grid_f]
        for i in range(1, nI):
            for k in range(int(0.6 * nK) + 1, nK):
                new_f[i][k] = (grid_f[i][k] * 2 + grid_f[i - 1][k] + grid_f[i + 1][k] + grid_f[i][k - 1] + grid_f[i][k + 1]) / 6
        grid_f = new_f
    for i in range(nI + 1):
        for k in range(nK + 1):
            a_, b_ = grid_f[min(i + 1, nI)][k] - grid_f[max(i - 1, 0)][k], grid_f[i][min(k + 1, nK)] - grid_f[i][max(k - 1, 0)]
            n_ = a_.cross(b_).normalized()
            if n_.dot(grid_f[i][k] - Vector((0, AX.y, grid_f[i][k].z))) < 0:
                n_ = -n_
            grid_b[i][k] = grid_f[i][k] - n_ * (BAG_T * MM)
    bags.extend(slab(grid_f, grid_b, 21, 21))
    back = slab(grid_b, grid_f, 21, 21, walls="")                             # its other face, toward the leg
    bags.extend(back)
# behind each back rip: a patch of the pocket's cotton lining, as far behind the denim as the seat leaves room (back_depth)
for sgn, rips in BACK_RIPS.items():
    for rip in rips:
        uc, vcn, centre, nrm, ex, ez, ru, rv = rip_frame(sgn, *rip, "back")
        deep = back_depth(centre)
        report.setdefault("back_rip_depth_mm", []).append(round(deep, 2))
        gf, gb = [], []
        for a in np.linspace(-1, 1, 13):
            cf, cb = [], []
            for b in np.linspace(-1, 1, 7):
                u, v = uv_near(centre + (ex * (a * (ru + 12)) + ez * (b * (rv + 9))) * MM, uc, vcn, True)
                q = P(u, v, -deep)
                cf.append(q)
                cb.append(q - N(u, v) * (0.4 * MM))
            gf.append(cf)
            gb.append(cb)
        bags.extend(slab(gf, gb, 21, 21))
finish("MP_PocketBags", bags)

# ---- fringe: threads hanging from each cut edge ---------------------------------------------------------------
FRINGE = 20.0                                                                 # [pack: 1.5-3 cm]
fringe = ml.Part()
for sgn in (1, -1):
    cols = list(range(0, NH + 1)) if sgn > 0 else [0] + list(range(C2 - 1, NH - 1, -1))
    ring = [SV[legs[sgn][LEG_ROWS][j]] for j in range(len(legs[sgn][LEG_ROWS]))]
    up = [SV[legs[sgn][LEG_ROWS - 1][j]] for j in range(len(ring))]
    top, low = [], []
    for p, q in zip(ring, up):
        d = ((p - q).normalized() + Vector((0, 0, -1))).normalized()          # half down the cloth's line, half plumb
        t = p + d * (FRINGE * MM)
        hit = bvh.find_nearest(t)
        if hit[0] is not None and (t - hit[0]).dot(hit[1]) < 2.0 * MM:
            t = hit[0] + hit[1] * (2.0 * MM)
        top.append(p)
        low.append(t)
    n = len(ring)
    c = sum(ring, Vector()) / n
    for i in range(n):
        j = (i + 1) % n
        quad(fringe, [top[i], top[j], low[j], low[i]], (top[i] - c) * Vector((1, 1, 0)), 22)
finish("MP_Fringe", fringe)

# ---- checks ---------------------------------------------------------------------------------------------------
meshes = {n: ml.world_mesh(bpy.data.objects[n], True) for n in made}
own, pairs = ml.crossings(meshes)
report["self_crossings"] = {k: v for k, v in own.items() if v}
report["crossing_pairs"] = {f"{a} x {b}": v for (a, b), v in pairs.items()}
report["tris"] = tris
report["tris_total"] = sum(tris.values())
report["seconds"] = round(time.time() - T0, 1)
REVIEW.mkdir(parents=True, exist_ok=True)
(REVIEW / "stage3a-shorts-details.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
for k, v in report.items():
    print(f"OUT {k}: {v}")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
