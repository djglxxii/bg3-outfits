"""Kunoichi Outfit, stage 3: the Fan and Headband item (Underwear slot): the war fan, the cord that holds it, and the
headband with its knot and tails (HUM_F).

The objects (projects/kunoichi/reference/pack/objects.md, #13-#15):
- The fan is a folding fan opened a little (since 2026-12-06, the user's pick A: "go with A"; the source shows it so,
  its ribs fanned and the leaf between them): 12 sticks on a riveted pivot, each in its own layer of the stack, fanned
  over FAN_SPREAD; the two outer ones, the guards, run its full length, front and back; the ten inner ones are bare
  below the leaf and end just inside it; the leaf, a pleated sheet with real thickness, covers the upper part, its folds
  zig-zagging between the guards; a rivet through the stack at the pivot. It stands upright at the back's centre (the
  only place the hands leave clear, objects.md "Fan placement"), its body side on a straight line that touches, from
  behind, whatever lies behind it there (the skirt, its channel and sash, the bare back). Until 2026-12-06 it was closed:
  one solid, its ribs and leaves painted, which in game read as "a textureless brown triangle" (the user).
- The hip cord holds it: a white cord round the hips, tied in a knot at her back just to her left of the fan, its
  two ends hanging as short tails with overhand knots (since 2026-12-06: as a closed ring she could not have put it on;
  the independent review, 2026-12-05), just over the skirt's channels' top, following it (since 1.0.0.14
  it rises with the back channel to the centre back) and straight across the open hips (since the skirt was redone,
  2026-12-05; over the first skirt it ran above its belt cord and rose over the belt's bow at the front). Pulled taut, it is the convex hull of what it lies on, so it runs straight across
  the fan's back.
- The headband is the Aerobics headband's method (passed in game on 31 heads): its inner face off the median head and
  out of the way of the largest. At the back, a knot, and two ribbon tails that hang from it: plumb where nothing is
  behind them, lying on the neck, the top's strap and bow and the back below that; they spread apart and end in a
  slanting point above the shoulder blades (TAIL_END_B): the user picked these short tails in the in-game A/B of
  2026-12-06 over the long ones (to TAIL_END), which sank into the back; their spread and widening still follow the
  long ribbon by height, so the tails are that ribbon cut shorter. KN_HeadbandTailsB, the test's copy, is removed.

  blender.cmd --background reference/game/workbench/kunoichi.blend --python-exit-code 1
      --python tools/create_kunoichi_accessories.py -- [--save]

Numbers: [pack] the painted views (pack cm above the sole; W() gives world metres), [example] a piece that passed in
game, [mine] my choice. Blender axes: +x her left, +y front, z up.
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
COLL, MAT = "KN_Accessories", "KN_Accessories"


def W(z_cm):
    return z_cm / 100 - kl.SOLE


# --- numbers ------------------------------------------------------------------------------------------------------------
FAN_BOT, FAN_TOP = W(98.0), W(120.0)            # [pack: 98.5-122.5; top lowered under the top's back tassels]
FAN_W, FAN_T = (.032, .060), .020               # the closed fan's width at the pivot and the top edge, thickness [pack: 3.3 and 6 cm]
FAN_SPREAD = math.radians(18)                   # how far it is opened, guard to guard [mine; the user picked "about 15-20 deg"]
N_STICKS = 12                                   # guards included [mine; objects.md #14: about 12 ribs]
STICK_W, STICK_T = (.006, .007), .0012          # an inner stick's width at the pivot and where it enters the leaf; its thickness [mine]
GUARD_W, GUARD_T = (.007, .010), .0020          # a guard's width at the pivot and the top; its thickness [mine]
LEAF_FROM, LEAF_T = .40, .0007                  # the leaf covers the sticks from this fraction of their length up; its thickness [mine]
PIVOT_UP, STICK_TAIL = .010, .005               # the rivet this far above the fan's bottom; the sticks' round ends below it [mine]
RIVET_R, RIVET_OUT = .0025, .0008               # the rivet's radius, and how far its heads stand out of the stack [mine]
STICK_ROW = .030                    # a stick is straight and tapers evenly: a row every 30 mm is exact (6 mm cost 9472 triangles
                                    # for the twelve; 2026-12-06) [mine]
FAN_OFF = .002                                  # the fan's front face off what it rests on [mine]
CORD_R = .0025                                  # hip cord [mine; pack: the skirt's belt cords look alike, a little thinner]
CORD_CLEAR = .0025                              # the hip cord off the hull of what it lies on [mine]: at .0008 it met her right open
                                                # hip in the landing, pick-up and inspect (114/152/176 pairs) once the channels' ends lay closer
KNOT_AT, KNOT_GAP = math.radians(-62), math.radians(3)  # the hip cord's knot: at her back, just to her left of the fan,
                                                # where the hands don't go (at her left side, -8 deg, it lay under her
                                                # resting hand), and the cut either side [mine]
KNOT_TAILS = (.040, .055)                       # the hip cord's tails below its knot [mine; the sash's are 10 and 12 cm]
CORD_ABOVE = .0015                              # the hip cord's underside over the skirt's channels [mine]; .012 over the first skirt's belt line, .028 over its bow
BELT_FRONT, BELT_BACK, BELT_SIDE, SIDE_X = 1.073 - kl.SOLE, 1.092 - kl.SOLE, 1.115 - kl.SOLE, .185   # as tools/create_kunoichi_skirt.py
HEADS = ROOT / "reference/game/workbench/build-aerobics-sweatbands/heads"
CIRC = ROOT / "reference/game/workbench/build-aerobics-sweatbands/vanilla/HUM_F_CLT_Headwear_Circlet_Leather_A.gltf"
FRONT, SIDES, BACK = 1.768, 1.755, 1.722        # the headband's middle line [example: Aerobics headband, passed in game]
HB_W, HB_T = .030, .003                         # [pack: about 3 cm; mine: folded cloth]
GAP, MARGIN = .0015, .0012                      # off the median head; the largest head this far under the outer face [example, mine]
N_HEAD = 96
KNOT_R = .018                                   # the knot's half width [pack: back view, about 3.5-4 cm across]
# The tied knot (2026-12-06; the user: "make the tied knot"): the pack's back view shows a wrapped bundle with folds
# running over it top to bottom, the band gathering narrower into it from each side and the tails coming out from under
# it gathered. All [mine], read off the pack: the band narrows to GATHER_W of its width and stands out by up to GATHER_OUT
# over GATHER_A either side of the centre back, with a crease along it; the knot's folds KNOT_FOLD deep (a fraction of
# its radius); the tails leave the knot at TAIL_GATHER of their width and spread, opening to all of it TAIL_OPEN below.
GATHER_A, GATHER_W, GATHER_OUT = math.radians(24), .55, .0018
KNOT_WRAP_W = .030                              # the knot's wrap: the band's width where it turns round the gathered ends
KNOT_TILT = math.radians(22)                    # the wrap crosses the knot on a slant, as one end passes over the other
KNOT_FULL = .0015                               # how much fuller the wrap stands across the back [mine]
TAIL_GATHER, TAIL_OPEN = .45, .035
TAIL_W, TAIL_T = (.026, .046), .0012            # tail width at the knot and the end, thickness [pack: back view]
TAIL_SPREAD = (.0135, .036, .055)                # the tails' middle off the centre: at the knot, at the nape, at the end [pack]
TAIL_END, TAIL_CUT = W(142.0), .035             # the lower point, and how far up the slanting edge starts [pack: 141-143]
TAIL_END_B = W(152.5)                           # Headband B's shorter tails (2026-12-06): their point above the shoulder
                                                # blades, about 18 cm below the knot, where a plumb drop from the knot
                                                # stands 15 mm off her back; A's reach the back at 142-146 and in game
                                                # sank into it on both test colliders (the user's A/B) [mine]
TAIL_GAP = .0015                                # off what it lies on [mine]

# --- the scene ----------------------------------------------------------------------------------------------------------
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
rig = bpy.data.objects["Armature"]
rig.data.pose_position = "POSE"
for pb in rig.pose.bones:
    pb.matrix_basis.identity()
bpy.context.view_layer.update()


def tree_of(names, extra=()):
    V, F = [], []
    for n in names:
        if n in bpy.data.objects:
            v, f = ml.world_mesh(bpy.data.objects[n], True)
            base = len(V)
            V += [Vector(q) for q in v]
            F += [tuple(i + base for i in t) for t in f]
    for v, f in extra:
        base = len(V)
        V += [Vector(q) for q in v]
        F += [(int(t[0]) + base, int(t[k]) + base, int(t[k + 1]) + base) for t in f for k in range(1, len(t) - 1)]
    return BVHTree.FromPolygons(V, F, all_triangles=True)


BT = tree_of([body.name])


def belt_z(x, y):
    t = min(abs(x) / SIDE_X, 1.0)
    return (BELT_FRONT if y >= 0 else BELT_BACK) * (1 - t) + BELT_SIDE * t


def backmost(tree, x, z, reach=.5):
    """The y of the backmost surface at (x, z), from a ray coming in from behind; None where nothing is there."""
    h = tree.ray_cast(Vector((x, -reach, z)), Vector((0, 1, 0)), reach * 2)
    return h[0].y if h[0] is not None else None


# --- the fan ------------------------------------------------------------------------------------------------------------
BEHIND = tree_of([body.name, "KN_Skirt", "KN_Sash"])
zz = np.linspace(FAN_BOT, FAN_TOP, 45)


def fan_w(z):
    return FAN_W[0] + (FAN_W[1] - FAN_W[0]) * (z - FAN_BOT) / (FAN_TOP - FAN_BOT)


def open_w(z):
    """The opened fan's width across her back at height z (to place it against what is behind it)."""
    r = max(z - FAN_BOT - PIVOT_UP, 0.0)
    return 2 * r * math.tan(FAN_SPREAD / 2) + GUARD_W[1] + .004


prof = np.array([min(backmost(BEHIND, x, z) for x in np.linspace(-open_w(z) / 2, open_w(z) / 2, 11)) - FAN_OFF for z in zz])
best = None
for i in range(len(zz)):
    for j in range(i + 1, len(zz)):
        slope = (prof[j] - prof[i]) / (zz[j] - zz[i])
        line = prof[i] + slope * (zz - zz[i])
        if np.all(line <= prof + 1e-7):
            gap = float(np.mean(prof - line))
            if best is None or gap < best[0]:
                best = (gap, slope, prof[i] - slope * zz[i])
gap, slope, y0 = best


def fan_y(z):
    return y0 + slope * z


def fan():
    """The opened fan in its own frame: u up along the lean, v across her back (+x), n out from her back; d (depth) 0 on
    the side toward her back, on the line fan_y. Sticks are stadium-section strips (meshlib.stadium) round-ended below
    the pivot; the leaf a closed zig-zag strip, its back face its front moved LEAF_T across the folds (so the steep pleats
    keep their thickness); the rivet a short round bar through the stack. Tags: 7 sticks, 13 leaf, 14 rivet."""
    z_p = FAN_BOT + PIVOT_UP
    u = Vector((0, slope, 1)).normalized()
    v = Vector((1, 0, 0))
    n = Vector((0, -1, slope)).normalized()
    P0 = Vector((0, fan_y(z_p), z_p))
    L = (FAN_TOP - z_p) / u.z                                           # pivot to the guards' tops
    layers = [GUARD_T] + [STICK_T] * (N_STICKS - 2) + [GUARD_T]
    d0 = np.concatenate([[0.0], np.cumsum(layers)])                     # each stick's layer, back guard first
    D = float(d0[-1])
    th = [-FAN_SPREAD / 2 + FAN_SPREAD * i / (N_STICKS - 1) for i in range(N_STICKS)]
    r_leaf = LEAF_FROM * L
    part = ml.Part()

    def at(r, a, h, d):                                                 # radius, angle, across, depth -> world
        e = u * math.cos(a) + v * math.sin(a)
        q = -u * math.sin(a) + v * math.cos(a)
        return P0 + e * r + q * h + n * d

    for i, a in enumerate(th):
        guard = i in (0, N_STICKS - 1)
        w0, w1 = GUARD_W if guard else STICK_W
        r_end = L if guard else r_leaf + .0015                          # inner sticks end just inside the leaf
        t = layers[i]
        rows = []
        rs = np.r_[-STICK_TAIL + STICK_TAIL * (1 - np.cos(np.linspace(.3, math.pi / 2, 6)))[:-1],
                   np.linspace(0, r_end, max(int(r_end / STICK_ROW), 4) + 1)]
        for r in rs:
            w = w0 + (w1 - w0) * max(r, 0) / r_end
            if r < 0:                                                   # the round end below the rivet
                w = max(w * math.sqrt(max(1 - (r / STICK_TAIL) ** 2, 0)), .0012)
            rows.append([at(r, a, hh, d0[i] + dd) for dd, hh in ml.stadium(w, t * .999, 4, 3)])
        part.extend(ml.outward(ml.strip_part(rows, tag=7)))
    # the leaf: K folds between the guards' inner faces, alternately at the back and the front of the inner stack. Each
    # row (one radius) is a zig-zag in (along the arc, depth); the sheet is LEAF_T thick square to each panel, its two
    # faces the middle line offset either way with mitred folds, the middle line's folds held in from the stack's faces
    # by the mitre's reach so the outer folds land on them (a pleat this tight is nearly closed: about 1.2 mm between
    # folds at the leaf's foot, 3 mm at its top, the stack 11.4 mm deep).
    K = 2 * (N_STICKS - 1) + 1
    lo, hi = d0[1] + .0003, d0[-2] - .0003
    fold_a = [th[0] + (th[-1] - th[0]) * k / K for k in range(K + 1)]

    def row(r):
        c = np.array(fold_a) * r                                        # along the arc
        m = 0.0
        for _ in range(30):                                             # the mitre's reach for the middle line's depth
            depth = (hi - lo) - 2 * m
            half = math.atan2(c[1] - c[0], depth)                       # each panel's lean off the depth axis
            m = (LEAF_T / 2) / max(math.sin(half), 1e-3)
        dm = np.array([lo + m if k % 2 == 0 else hi - m for k in range(K + 1)])
        P2 = np.stack([c, dm], 1)
        seg = P2[1:] - P2[:-1]
        nrm = np.stack([seg[:, 1], -seg[:, 0]], 1) / np.linalg.norm(seg, axis=1)[:, None]
        off = np.zeros_like(P2)
        off[0], off[-1] = nrm[0], nrm[-1]
        for k in range(1, K):
            b_ = nrm[k - 1] + nrm[k]
            b_ /= np.linalg.norm(b_)
            off[k] = b_ / max(float(b_ @ nrm[k]), 1e-3)
        A_, B_ = P2 + off * LEAF_T / 2, P2 - off * LEAF_T / 2
        return [at(r, q[0] / r, 0, q[1]) for q in A_], [at(r, q[0] / r, 0, q[1]) for q in B_], m

    rows, reach = [], []
    for r in np.linspace(r_leaf, L - .002, int((L - .002 - r_leaf) / .006) + 1):
        front, back, m = row(r)
        rows.append(front + back[::-1])
        reach.append(m)
    print(f"OUT fan leaf: the folds' mitre reaches {1000 * min(reach):.1f}-{1000 * max(reach):.1f} mm into the stack")
    leaf = ml.strip_part(rows, tag=13, caps=False)
    nj = len(rows[0])
    for i in (0, len(rows) - 1):                                        # the bottom and top edges: ladders across
        for k in range(K):
            f = (i * nj + k, i * nj + k + 1, i * nj + nj - 2 - k, i * nj + nj - 1 - k)
            leaf.faces.append(f[::-1] if i else f)
            leaf.tags.append(13)
    part.extend(ml.outward(leaf))
    # the rivet through the stack, its heads RIVET_OUT proud of each guard
    rows = []
    for d in np.linspace(-RIVET_OUT, D + RIVET_OUT, 5):
        rows.append([P0 + n * d + (u * math.cos(c) + v * math.sin(c)) * RIVET_R for c in np.linspace(0, math.tau, 14, endpoint=False)])
    part.extend(ml.outward(ml.strip_part(rows, tag=14)))
    return part


FAN = fan()
print(f"OUT fan: pack {100 * (FAN_BOT + kl.SOLE):.1f}-{100 * (FAN_TOP + kl.SOLE):.1f}, leaning {math.degrees(math.atan(-slope)):.1f} deg "
      f"from upright (top {'back' if slope < 0 else 'in'}); front face off what it rests on: mean {1000 * (gap + FAN_OFF):.0f} mm, "
      f"most {1000 * float(np.max(prof - fan_y(zz)) + FAN_OFF):.0f} mm")

# --- the hip cord -------------------------------------------------------------------------------------------------------
sec = ml.BodySections(body).section(1.10, xlim=.12)
CYH = float((sec[:, 1].min() + sec[:, 1].max()) / 2)
fan_ob_part = FAN
ON = tree_of([body.name, "KN_Skirt", "KN_Sash"], extra=[([tuple(v) for v in FAN.verts], [f for f in FAN.faces])])
NA = 360
ANG = 2 * np.pi * np.arange(NA) / NA
# Since the skirt was redone (2026-12-05): level, just above the channels' top fold (the first skirt's belt rose to its
# sides and had a bow at the front, which the cord rose over). The channels' top: the highest point of KN_Skirt's
# channel faces.
_sk = bpy.data.objects["KN_Skirt"]
_rg = [0] * len(_sk.data.polygons)
_sk.data.attributes["KN_Region"].data.foreach_get("value", _rg)
_chv = np.array(sorted({i for p_, t_ in zip(_sk.data.polygons, _rg) if t_ == 2 for i in p_.vertices}))
_CH = np.array([tuple(_sk.matrix_world @ _sk.data.vertices[i].co) for i in _chv])
CH_TOP = float(_CH[:, 2].max())
# Since 1.0.0.14 the back channel rises 30 mm to the centre back (tools/kunoichi_md_skirt.py BACK_RISE): the cord follows
# the channels' top at each angle, and runs straight (in height) across the open hips between them.
_a = np.arctan2(_CH[:, 1] - CYH, _CH[:, 0]) % (2 * np.pi)
_bin = np.floor(_a / (2 * np.pi) * NA).astype(int) % NA
_top = np.full(NA, np.nan)
for k in range(NA):
    if (_bin == k).any():
        _top[k] = _CH[_bin == k, 2].max()
_top = np.array([np.nanmax(np.take(_top, range(k - 3, k + 4), mode="wrap")) if not np.isnan(_top[k]) else np.nan
                 for k in range(NA)])        # 1-degree bins catch only the lower rows here and there: the top over +-3
_have = np.flatnonzero(~np.isnan(_top))
_top = np.interp(np.arange(NA), np.concatenate([_have - NA, _have, _have + NA]), np.tile(_top[_have], 3))
_k = np.exp(-.5 * (np.arange(-6, 7) / 3) ** 2)
_top = np.convolve(np.concatenate([_top[-6:], _top, _top[:6]]), _k / _k.sum(), mode="valid")
ZC = _top + CORD_R + CORD_ABOVE
print(f"OUT hip cord: the channels' top at pack {100 * (_top.min() + kl.SOLE):.1f}-{100 * (CH_TOP + kl.SOLE):.1f} cm")
floor = np.zeros(NA)
for k, a in enumerate(ANG):
    d = Vector((math.cos(a), math.sin(a), 0))
    best_r = 0.0
    for dz in (-CORD_R, 0, CORD_R):                      # clear of what is under its whole height
        c = Vector((0, CYH, ZC[k] + dz))
        h = ON.ray_cast(c + d * .26, -d, .26)
        if h[0] is not None:
            best_r = max(best_r, .26 - h[3])
    floor[k] = best_r + CORD_R + CORD_CLEAR
R_CORD = ml.hull_radii(floor, ANG)
path = [Vector((r * math.cos(a), CYH + r * math.sin(a), z)) for r, a, z in zip(R_CORD, ANG, ZC)]
# Tied (since 2026-12-06): the ring is cut at KNOT_AT, its two ends meet in a knot just outside the cord there (an
# overhand knot drawn as a ball, as the sash's), each ending inside it, and run on as two short tails that hang from it,
# plumb where nothing is under them and lying on the tape line of what they reach, each with an overhand knot and a
# short tuft below it (the sash's tails' finish). Knot and tails are tag 15: tools/skin_kunoichi.py gives them the knot's
# weights (what hangs moves with what it hangs from).
k0 = int(round(KNOT_AT / (2 * math.pi) * NA)) % NA
gap = int(math.ceil(math.degrees(KNOT_GAP)))
ring = [path[(k0 + gap + j) % NA] for j in range(NA - 2 * gap + 1)]
KNOT = path[k0] + kl.radial(path[k0]) * (CORD_R * 2.0) + Vector((0, 0, .0015))   # clear of the channel's top edge under it
ring = [KNOT + (ring[0] - KNOT) * .45] + ring + [KNOT + (ring[-1] - KNOT) * .45]
CORD = kl.cord(ring, CORD_R, sides=8, tag=8)
# what a tail lies on: body, skirt, sash, fan, and the cord itself where a tail passes over it below the knot
HANG_ON = tree_of([body.name, "KN_Skirt", "KN_Sash"], extra=[([tuple(v) for v in FAN.verts], [f for f in FAN.faces]),
                                                            ([tuple(v) for v in CORD.verts], [f for f in CORD.faces])])
CORD.extend(ml.sphere(KNOT, CORD_R * 1.9, n=12, m=8, tag=15, axis=tuple(kl.radial(KNOT))))


def hang(start, length, step=.003):
    """A tail's points from `start` down: a cord hung from `start` drapes over what is under it (body, skirt, sash, fan,
    the cord), CORD_R + 0.6 mm off its tape line. Its distance out from the hips' axis, read down the tail, is the least
    concave majorant of what it must clear: straight from the knot to the furthest edge it rests on, plumb below the
    last one. (Pushed out point by point it stepped over the channel's top edge in a Z: the 2026-12-06 review.)"""
    a = math.atan2(start.y - CYH, start.x)
    d = Vector((math.cos(a), math.sin(a), 0))
    r0 = Vector((start.x, start.y - CYH, 0)).length
    n = max(int(round(length / step)), 1)
    ts = [k * step for k in range(n + 1)]
    need = []
    for t in ts:
        z, m = start.z - t, 0.0
        for dz in (-CORD_R, 0, CORD_R):
            h = HANG_ON.ray_cast(Vector((0, CYH, z + dz)) + d * .26, -d, .26)
            if h[0] is not None:
                m = max(m, .26 - h[3])
        need.append(m + CORD_R + .0006)
    need[0] = max(need[0], r0)
    need = list(np.maximum.accumulate(need))                     # it hangs plumb past an undercut, never inward
    hull = []                                                       # upper hull of (t, need): the concave majorant
    for p_ in zip(ts, need):
        while len(hull) >= 2 and (hull[-1][0] - hull[-2][0]) * (p_[1] - hull[-2][1]) -                 (hull[-1][1] - hull[-2][1]) * (p_[0] - hull[-2][0]) >= 0:
            hull.pop()
        hull.append(p_)
    rs = np.interp(ts, [h_[0] for h_ in hull], [h_[1] for h_ in hull])
    return [Vector((r * d.x, CYH + r * d.y, start.z - t)) for t, r in zip(ts, rs)]


SIDE = Vector((-math.sin(KNOT_AT), math.cos(KNOT_AT), 0))              # along the cord, toward her front
for dx, length in zip((-.0045, .0045), KNOT_TAILS):           # 9 mm apart: an end knot (4.75 mm) clears the other tail
    pts = hang(KNOT + SIDE * dx - Vector((0, 0, CORD_R * 1.5)), length)
    end = pts[-1]
    knot_c = end + Vector((0, 0, CORD_R * 2.2)) + kl.radial(end) * CORD_R * 1.4       # its ball clear of what is under it
    tip = hang(end - Vector((0, 0, .0035)), .0035, step=.0035)[-1]     # the tuft below its knot, on what it reaches
    tail_ = kl.cord([KNOT + (pts[0] - KNOT) * .3] + pts + [tip], CORD_R * .95, sides=8, tag=15, tip=.8)
    CORD.extend(tail_)
    CORD.extend(ml.sphere(knot_c, CORD_R * 1.9, n=12, m=8, tag=15))
print(f"OUT hip cord knot at {math.degrees(KNOT_AT):.0f} deg: ({KNOT.x:.3f}, {KNOT.y:.3f}, {KNOT.z:.3f}); tails "
      f"{', '.join(f'{100 * t:.1f}' for t in KNOT_TAILS)} cm")
print(f"OUT hip cord: z {100 * (ZC.min() + kl.SOLE):.1f}-{100 * (ZC.max() + kl.SOLE):.1f} pack, {sum((path[i] - path[i - 1]).length for i in range(NA)):.2f} m round")

# --- the headband ---------------------------------------------------------------------------------------------------------
A = (SIDES + (FRONT + BACK) / 2) / 2
B = (FRONT - BACK) / 2
C = (FRONT + BACK) / 2 - A
heads = sorted(HEADS.glob("*_F_NKD_Head_*.gltf"))
circ = ml.gltf_mesh(CIRC, ("_Mesh",))[0]
centre = np.array([(circ[:, 0].min() + circ[:, 0].max()) / 2, (circ[:, 1].min() + circ[:, 1].max()) / 2])
eye = ml.gltf_mesh(heads[0], ("_Eyes_Mesh",))[0]
FACE = np.sign(eye[:, 1].mean() - centre[1])
thetas = math.pi + np.arange(N_HEAD) * 2 * math.pi / N_HEAD    # i = 0 at the back
H = np.linspace(-HB_W / 2, HB_W / 2, 15)


def zc(t):
    return A + B * math.cos(t) + C * math.cos(2 * t)


head_meshes = [ml.gltf_mesh(p, ("_Mesh", "_Scalp_Mesh")) for p in heads]


def skull_field(V, T):
    tree = BVHTree.FromPolygons([Vector(v) for v in V], [tuple(int(i) for i in t) for t in T], all_triangles=True)
    f = np.full((N_HEAD, len(H)), np.nan)
    for i, t in enumerate(thetas):
        d = Vector((math.sin(t), FACE * math.cos(t), 0.0))
        for j, h in enumerate(H):
            hit = tree.ray_cast(Vector((centre[0], centre[1], zc(t) + h)) + d * .2, -d, .2)
            if hit[0] is not None:
                f[i, j] = .2 - hit[3]
    return ml.fill_periodic(f)


fields = np.array([skull_field(V, T) for V, T in head_meshes])
E_max, E_med = fields.max(0), np.median(fields, 0)
R_in = ml.fit_above(np.maximum(E_med + GAP, E_max - (HB_T - MARGIN)))
hb_prof = ml.stadium(HB_W, HB_T, 6, 3)
grid = []
for i, t in enumerate(thetas):
    dr = np.array([math.sin(t), FACE * math.cos(t)])
    row = []
    a_back = abs((t - math.pi + math.pi) % (2 * math.pi) - math.pi)      # angle off the centre back
    g = 1.0 - ml.smoothstep(0.0, GATHER_A, a_back)                       # 1 into the knot, 0 clear of it
    for d, h in hb_prof:
        hg = h * (1 - (1 - GATHER_W) * g)                                # gathered narrower toward the knot
        crease = abs(math.sin(2.2 * math.pi * h / HB_W))                 # a fold or two along the gathered band
        off = g * GATHER_OUT * (.45 + .55 * crease)                      # both faces out: the gathered cloth stands proud
        xy = centre + dr * (np.interp(hg, H, R_in[i]) + d + off)
        row.append((xy[0], xy[1], zc(t) + hg))
    grid.append(row)
HEADBAND = ml.outward(ml.ring_part(grid, tag=9))
under = (R_in + HB_T - fields).min(axis=(1, 2))
print(f"OUT headband: inner face {1000 * float((R_in - E_med).min()):.1f}-{1000 * float((R_in - E_med).max()):.1f} mm off the median head; "
      f"the largest head {1000 * float(under.min()):.1f} mm under the outer face at the least ({len(heads)} heads)")

# the knot: a flattened ball on the band's outer face at the back
back_dir = Vector((math.sin(math.pi), FACE * math.cos(math.pi), 0)).normalized()
r_back = float(np.interp(0, H, R_in[0])) + HB_T
KNOT_C = Vector((centre[0], centre[1], zc(math.pi))) + back_dir * (r_back + KNOT_R * .55)
# The tied knot: the band's two gathered ends meet in a core, and a loop of the band (its own stadium section, KNOT_WRAP_W
# wide) wraps up and over it, round the core, as a bow's centre is tied. Outside, the same size as the knot was (half
# sizes KNOT_R across, .62 KNOT_R deep, .8 KNOT_R high), so the tails' pin under it is unchanged.
RY, RZ = KNOT_R * .62 - HB_T, KNOT_R * .8 - HB_T              # the core's half depth and height, inside the wrap
kn = ml.sphere(Vector((0, 0, 0)), 1.0, n=32, m=14, tag=9)
for v in kn.verts:
    v[:] = (KNOT_C.x + v.x * KNOT_R, KNOT_C.y + v.y * RY * .98, KNOT_C.z + v.z * RZ * .98)   # just inside the wrap
HEADBAND.extend(kn)
wrap_prof = ml.stadium(KNOT_WRAP_W, HB_T, 8, 3)
wrap_grid = []
for phi in np.linspace(0, 2 * math.pi, 64, endpoint=False):
    py, pz = RY * math.cos(phi), RZ * math.sin(phi)
    nrm = np.array([math.cos(phi) / RY, math.sin(phi) / RZ])
    nrm /= np.linalg.norm(nrm)
    row = []
    face = math.cos(phi) ** 2              # 1 across the back and the front, 0 where it turns over the top and bottom
    to_head = math.cos(phi) * back_dir.y < 0            # the part between the core and the head
    for d, h in wrap_prof:
        # the cloth gathers where it turns (narrower over the top and bottom) and fans out across the back, a little
        # fuller in its middle; pulled in at its edges (a fold either side of the middle) [mine]
        hw = h * (.72 + .28 * face)
        pinch = .0008 * (abs(h) / (KNOT_WRAP_W / 2)) ** 2
        # fuller across the back; flat where it presses on the band at the front (fuller there, it came through the
        # band's inner face: garment review 1.0.0.30)
        r = d - pinch + (0.0 if to_head else KNOT_FULL * face * (1 - (2 * h / KNOT_WRAP_W) ** 2))
        dy, dz = py + nrm[0] * r, pz + nrm[1] * r
        if to_head:
            dy *= .82                      # pressed flatter against the band
        # on a slant: turned about the depth axis, so its top runs to one side and its bottom to the other
        hx, hz = hw * math.cos(KNOT_TILT) - dz * math.sin(KNOT_TILT), hw * math.sin(KNOT_TILT) + dz * math.cos(KNOT_TILT)
        row.append((KNOT_C.x + hx, KNOT_C.y + dy, KNOT_C.z + hz))
    wrap_grid.append(row)
kn = ml.outward(ml.ring_part(wrap_grid, tag=9))
HEADBAND.extend(kn)

# the tails: hang from the knot, lying on whatever is behind them
NECK = ml.NeckField(ROOT / "reference/game/workbench/build-sock-hop-scarf/neck.npz")
nz = [z for z in NECK.Z]
NAZ = 72
NV = [NECK.point(z, 360 * k / NAZ, NECK.rad_at(z, 360 * k / NAZ)) for z in nz for k in range(NAZ)]
NF = [(i * NAZ + k, i * NAZ + (k + 1) % NAZ, (i + 1) * NAZ + (k + 1) % NAZ) for i in range(len(nz) - 1) for k in range(NAZ)]
NF += [(i * NAZ + k, (i + 1) * NAZ + (k + 1) % NAZ, (i + 1) * NAZ + k) for i in range(len(nz) - 1) for k in range(NAZ)]
LIE = tree_of([body.name, "KN_TopBands", "KN_TopBow", "KN_TopCords", "KN_Top"],
              extra=[(V, T) for V, T in head_meshes] + [([tuple(v) for v in NV], NF)])


TAIL_END_A = TAIL_END


def tail(s, TAIL_END=TAIL_END):
    zs = np.linspace(KNOT_C.z - KNOT_R * .3, TAIL_END, max(int(round(110 * (KNOT_C.z - TAIL_END) / (KNOT_C.z - W(142.0)))), 40))
    # spread and width follow A's ribbon by height, so a shorter tail is the same ribbon cut shorter (scaled to its own
    # length, B's spread and flare crowded into its last few cm: the ends forked apart, garment review 1.0.0.27)
    t = (KNOT_C.z - zs) / (KNOT_C.z - TAIL_END_A)
    z_nape = W(157.0)
    tn = (KNOT_C.z - z_nape) / (KNOT_C.z - TAIL_END_A)
    # gathered as they leave the knot, open TAIL_OPEN below its bottom (the tied knot, 2026-12-06)
    gather = TAIL_GATHER + (1 - TAIL_GATHER) * ml.smoothstep_array(0, TAIL_OPEN, (KNOT_C.z - KNOT_R * .8) - zs)
    xs = s * np.interp(t, [0, tn, 1], TAIL_SPREAD) * (.8 + .2 * gather)   # leaving the knot a little apart
    ws = (TAIL_W[0] + (TAIL_W[1] - TAIL_W[0]) * ml.smoothstep_array(0, .5, t)) * gather
    plumb = KNOT_C.y - KNOT_R * .2
    floor = []
    for x, z, w in zip(xs, zs, ws):
        ys = [backmost(LIE, xx, z) for xx in np.linspace(x - w / 2, x + w / 2, 7)]
        ys = [y for y in ys if y is not None]
        floor.append((min(ys) if ys else plumb) - TAIL_GAP - TAIL_T)
    floor = np.array(floor)
    y = np.minimum(plumb, floor)
    for _ in range(40):                                   # a ribbon doesn't kink: smooth, never inside what it lies on
        y = np.minimum(np.convolve(np.r_[y[0], y, y[-1]], [.25, .5, .25], "valid"), np.minimum(plumb, floor))
    y = np.minimum(y, floor)
    pts = [Vector((x, yy, z)) for x, yy, z in zip(xs, y, zs)]
    pts = [KNOT_C + Vector((s * .002, 0, 0))] + pts
    rows = []
    for i, c in enumerate(pts):
        tg = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        out = Vector((0, -1, 0))
        out = (out - tg * out.dot(tg)).normalized()
        side = tg.cross(out).normalized()
        w = ws[max(i - 1, 0)]
        # the slanting point: over the last TAIL_CUT the ribbon narrows from its inner edge, so its outer edge runs on
        # to the lowest point (each section stays a whole section: no cut ends to fold)
        f = min(max((TAIL_END + TAIL_CUT - c.z) / TAIL_CUT, 0.0), 1.0)
        we = max(w * (1 - .93 * f), TAIL_T * 1.5)
        shift = (w - we) / 2 * (1 if side.x * s > 0 else -1)
        rows.append([c + out * (d - TAIL_T) + side * (h + shift) for d, h in ml.stadium(we, TAIL_T, 6, 2)])
    out_rows = rows
    return ml.outward(ml.strip_part(out_rows, tag=10)), floor, y


TAILS = ml.Part()
for part_, end_, lab in ((TAILS, TAIL_END_B, "short"),):
    for s in (1, -1):
        p, fl, yy = tail(s, end_)
        part_.extend(p)
        print(f"OUT tail {lab} {'left' if s > 0 else 'right'}: to z {end_:.3f}, {100 * (KNOT_C.z - end_):.1f} cm below the knot's "
              f"centre; hangs free of what is behind it by up to {1000 * float((fl - yy).max()):.0f} mm, nearest "
              f"{1000 * float((fl - yy).min()):.1f} mm, lies on it (within 1 mm) over {100 * float(np.mean((fl - yy) < .001)):.0f}% of its length")

# --- objects and checks -----------------------------------------------------------------------------------------------------
objs = {}
if "KN_HeadbandTailsB" in bpy.data.objects:          # the A/B's short copy (1.0.0.27-28): the tails are short now
    bpy.data.objects.remove(bpy.data.objects["KN_HeadbandTailsB"], do_unlink=True)
for name, part in (("KN_Fan", FAN), ("KN_FanCord", CORD), ("KN_Headband", HEADBAND), ("KN_HeadbandTails", TAILS)):
    ml.tidy(part)
    o, tris = ml.make_object(name, part, COLL, MAT, tag_attr="KN_Region")
    objs[name] = o
    print(f"OUT {name}: {len(part.verts)} v, {tris} tris")
meshes = {n: ml.world_mesh(o, True) for n, o in objs.items()}
others = [n for n in ("KN_Skirt", "KN_Sash", "KN_Top", "KN_TopBands", "KN_TopBow", "KN_TopCords") if n in bpy.data.objects]
for n in others:
    meshes[n] = ml.world_mesh(bpy.data.objects[n], True)
own, pairs = ml.crossings(meshes, against=None)
print(f"OUT crossings: self { {k: v for k, v in own.items() if k in objs} }; between "
      f"{ {k: v for k, v in pairs.items() if k[0] in objs or k[1] in objs} }")
for n in ("KN_Fan", "KN_FanCord"):
    off = ml.skin_offsets([objs[n].matrix_world @ v.co for v in objs[n].data.vertices], BT)
    print(f"OUT {n} off the skin: min {off.min():.1f} mm, under {int((off < 0).sum())}")
HT = [BVHTree.FromPolygons([Vector(v) for v in V], [tuple(int(i) for i in t) for t in T], all_triangles=True) for V, T in head_meshes]
for n in ("KN_Headband", "KN_HeadbandTails"):
    V = [objs[n].matrix_world @ v.co for v in objs[n].data.vertices]
    worst = []
    for t in HT:
        inside = 0
        for v in V[::3]:
            q, nrm, *_ = t.find_nearest(v)
            if q is not None and (v - q).dot(nrm) < 0 and (v - q).length < .02:
                inside += 1
        worst.append(inside)
    print(f"OUT {n}: vertices inside a head (every 3rd checked): most {max(worst)} ({heads[int(np.argmax(worst))].stem})")
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    print("OUT saved")
