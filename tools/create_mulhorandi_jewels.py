"""Mulhorandi Priestess Outfit, stage 3: the jewels on HUM_F. So far the collar and its counterweight.

The collar (objects.md rows 10-11; rear from the user's pick, Back A): a broad collar of linked pieces lying on the
shoulders and the upper chest, so it is laid on the body's taut surface round the neck, not a rigid dish. From the neck
out: a thin inner rim, a row of radiating gold bars, two rows of inlay tiles in gold frames, an outer rim. Every bar and
tile stands out of the plate in the mesh; which tile is turquoise and which carnelian is for the textures (a face
attribute, MP_Region, carries it). Behind, the collar narrows to a clasp at the nape, and a slim counterweight hangs from
it down the spine: plumb until it meets the back, lying on it below.

  blender.cmd --background reference/game/bodies/HUM_F/HUM_F_reference.blend --python-exit-code 1
      --python tools/create_mulhorandi_jewels.py -- [--render <absolute folder>] [--save]
"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from mulhorandi_lib import *  # noqa: E402,F401,F403

OUT = ROOT / "reference/game/workbench/mulhorandi-priestess-jewels.blend"
TILES, SUB = 32, 8                                                # tiles round the ring (two bars to a tile), and grid columns to a tile [source: about 11 tiles and 30 bars across the front; mine]
NECK_R, W_MAIN = .069, .075                                       # the neck's radius at its base [measured], and the collar's width in front and over the shoulders [mine: the source's is wider, but past 75 mm it runs behind the plates]
BEHIND = math.radians(150)                                        # past this from the front the back is a wall, and the collar's inner edge is set by height [mine]
NECK_BASE = 1.500                                                 # behind, the inner edge is no lower than this [mine]
W_BACK = .040                                                     # its width at the nape [mine; Back A narrows there]
NECK_GAP = .012                                                   # the inner edge off the neck [mine]
STIFF, STIFF_ROUND, STIFF_MOVE = .8, 10, .0                       # how far each profile is straightened, extra smoothing passes round the neck, and the share of one common set of weights [mine]
OFF, PLATE = .0040, .0015                                         # the plate's underside off the taut surface, and its thickness [mine]
ZONES = [(0, .03, .0010, 1), (.04, .36, .0015, 2), (.41, .63, .0020, 3), (.68, .90, .0020, 4), (.94, 1.0, .0015, 1)]   # (from, to, raised by, region): inner rim, bars, tiles, tiles, outer rim
ROWS = [0, .03, .04, .12, .20, .28, .36, .37, .40, .41, .52, .63, .64, .67, .68, .79, .90, .91, .93, .94, 1.0]
REGION = {0: "frame", 1: "rim", 2: "bar", 3: "tile row 1", 4: "tile row 2", 5: "carnelian", 6: "clasp", 7: "counterweight"}

# --- the neck and the taut surface round it ------------------------------------------------------------------------------
nk = BV[(BV[:, 2] > 1.50) & (BV[:, 2] < 1.53) & (np.abs(BV[:, 0]) < .08)]
YN = (nk[:, 1].max() + nk[:, 1].min()) / 2
PIVOT = np.array((0, YN, 1.535))
print(f"OUT neck at z 1.50-1.53: x {nk[:, 0].min():.3f}..{nk[:, 0].max():.3f}, y {nk[:, 1].min():.3f}..{nk[:, 1].max():.3f}; pivot {np.round(PIVOT, 3)}")


def profile(psi):
    """The body's taut outline in the upright half-plane at azimuth psi (0 = front, +90 = her left) from the neck's axis:
    (distance from the axis, height) from the neck outward, by rays from the pivot, with the hollows bridged."""
    behind = abs((psi + math.pi) % (2 * math.pi) - math.pi) > BEHIND
    pts = []
    for dec in np.radians(np.arange(-25, 86, .25)):   # fine steps in front: where the chest runs nearly along the rays, 1 degree steps jumped 3 cm and cut the profile short
        d = Vector((math.sin(psi) * math.cos(dec), math.cos(psi) * math.cos(dec), -math.sin(dec)))
        h = BT.ray_cast(Vector(PIVOT), d, .45)[0]
        if h is None:
            continue
        q = (math.hypot(h.x, h.y - YN), h.z)
        if pts and (math.hypot(q[0] - pts[-1][0], q[1] - pts[-1][1]) > .03 or q[0] < max(p_[0] for p_ in pts) - (.02 if behind else .004)):   # against the farthest point so far, so the rule does not depend on the step
            break                                                 # the ray ran on into an arm, or the surface turned back under
        pts.append(q)
    pts = np.array(pts)
    if behind:                                                    # behind, the back is a wall: no outline to bridge, the skin's own line
        return pts
    hull = [pts[0]]                                               # upper convex hull: taut over the collar bone's hollows
    for q in pts[1:]:
        while len(hull) >= 2 and np.cross(hull[-1] - hull[-2], q - hull[-2]) > 0:
            hull.pop()
        hull.append(q)
    return np.array(hull)


def along(hull, s):
    """The point at arc length s along a profile, and the outward normal there (in the half-plane)."""
    seg = np.linalg.norm(np.diff(hull, axis=0), axis=1)
    arc = np.r_[0, np.cumsum(seg)]
    s = min(max(s, 0), arc[-1] - 1e-6)
    i = min(int(np.searchsorted(arc, s, side="right")) - 1, len(seg) - 1)
    t = (hull[i + 1] - hull[i]) / seg[i]
    return hull[i] + t * (s - arc[i]), np.array((-t[1], t[0]))     # the profile runs outward and down, so this side is off the body


cols = TILES * SUB
PSI = 2 * math.pi * (np.arange(cols) + .5 - SUB / 2) / cols       # a tile is centred on the front middle
HULLS = [profile(p) for p in PSI]
for c in range(cols):                                             # a profile cut short takes its neighbour's
    if len(HULLS[c]) < 6:
        HULLS[c] = next(HULLS[(c + d) % cols] for k in range(1, cols) for d in (k, -k) if len(HULLS[(c + d) % cols]) >= 6)
neck_r = np.full(cols, NECK_R)                                    # the neck's base is close to round: 69 mm either way [measured at z 1.50-1.53]


def start(hull, r_in, behind):
    """Arc length to the collar's inner edge: where the profile is r_in from the neck's axis, or at NECK_BASE if it gets
    there first (behind, the back drops as a wall and never reaches r_in)."""
    seg = np.linalg.norm(np.diff(hull, axis=0), axis=1)
    arc = np.r_[0, np.cumsum(seg)]
    if not behind:
        hit = np.flatnonzero(hull[:, 0] >= r_in)
        return float(np.interp(r_in, hull[:, 0], arc)) if len(hit) else float(arc[np.flatnonzero(hull[:, 1] <= NECK_BASE)[0]] if np.any(hull[:, 1] <= NECK_BASE) else arc[-1])
    hit = np.flatnonzero((hull[:, 0] >= r_in) | (hull[:, 1] <= NECK_BASE))
    return float(arc[hit[0]]) if len(hit) else float(arc[-1])


S0 = np.array([start(h, r + NECK_GAP, abs((p_ + math.pi) % (2 * math.pi) - math.pi) > BEHIND) for h, r, p_ in zip(HULLS, neck_r, PSI)])
for _ in range(8):                                                # one smooth inner edge round the neck
    S0 = (np.roll(S0, 1) + 2 * S0 + np.roll(S0, -1)) / 4
front = HULLS[int(np.argmin(np.abs(PSI)))]
W_FRONT = W_MAIN
FRONT_LOW = float(along(front, S0[int(np.argmin(np.abs(PSI)))] + W_FRONT)[0][1])
back = ss(math.radians(105), math.radians(172), np.abs((PSI + math.pi) % (2 * math.pi) - math.pi))
WIDTH = W_FRONT + (W_BACK - W_FRONT) * back
print(f"OUT collar: {1000 * W_FRONT:.0f} mm wide in front and over the shoulders (down to z {FRONT_LOW}), {1000 * W_BACK:.0f} at the nape; "
      f"inner edge {1000 * (neck_r.min() + NECK_GAP):.0f}..{1000 * (neck_r.max() + NECK_GAP):.0f} mm from the neck's axis")


def raised(f, j):
    """How far the collar's top stands over its plate at radial share f and column j of a tile, and the region there."""
    for lo, hi, h, reg in ZONES:
        if lo - 1e-9 <= f <= hi + 1e-9:
            if reg == 2:
                return (h, 2) if j % 4 in (1, 2) else (0, 0)
            if reg in (3, 4):
                return (h, reg) if 1 <= j <= SUB - 2 else (0, 0)
            return h, reg
    return 0, 0


def collar(name):
    V, reg_v, T = [], [], []
    base = np.array([[np.r_[along(HULLS[c], S0[c] + f * WIDTH[c])] for f in ROWS] for c in range(cols)])     # (column, row, [rho, z, n_rho, n_z])
    stack = np.stack([np.roll(base, d, 0) for d in range(-8, 9)])  # a profile that went astray (a ray slipping past a fold) takes its neighbours' middle value
    base = np.median(stack, axis=0)
    # A collar of metal pieces is stiffer than cloth (the user, 1.0.0.1 in game: "following the contours of the body a little
    # too perfectly"): each profile is straightened to a gentle curve (a quadratic in its width), pushed out until none of
    # it is under the taut line, and the surface is smoothed further round the neck.
    fr = np.array(ROWS)
    for c in range(cols):
        for k_ in (0, 1):
            fit = np.polyval(np.polyfit(fr, base[c, :, k_], 2), fr)
            base[c, :, k_] = base[c, :, k_] + STIFF * (fit - base[c, :, k_])
    raw = np.array([[np.r_[along(HULLS[c], S0[c] + f * WIDTH[c])] for f in ROWS] for c in range(cols)])
    under = ((raw[..., :2] - base[..., :2]) * raw[..., 2:] / np.linalg.norm(raw[..., 2:], axis=2, keepdims=True)).sum(2).max(1)   # how far the taut line stands over the straightened one
    base[..., :2] += np.maximum(under, 0)[:, None, None] * raw[..., 2:] / np.linalg.norm(raw[..., 2:], axis=2, keepdims=True)
    for _ in range(STIFF_ROUND):
        base = (np.roll(base, 1, 0) + 2 * base + np.roll(base, -1, 0)) / 4
    for _ in range(3):                                            # one surface round the neck: no step between neighbouring profiles
        base = (np.roll(base, 1, 0) + 2 * base + np.roll(base, -1, 0)) / 4
    for c in range(cols):
        psi = PSI[c]
        for k, f in enumerate(ROWS):
            rho, z, n_r, n_z = base[c, k]
            ln = math.hypot(n_r, n_z)
            h, reg = raised(f, c % SUB)
            rho, z = rho + n_r / ln * (OFF + PLATE + h), z + n_z / ln * (OFF + PLATE + h)
            V.append((rho * math.sin(psi), YN + rho * math.cos(psi), z))
            reg_v.append(reg)
            T.append(("collar", c / cols, f))
    n = len(ROWS)
    F = [(c * n + k, ((c + 1) % cols) * n + k, ((c + 1) % cols) * n + k + 1, c * n + k + 1) for c in range(cols) for k in range(n - 1)]
    # The plate's underside, OFF off the taut surface all over, and its edges closed down to it: the collar's pieces are set
    # on a backing, so it has an inside face and a thickness (PLATE and the relief), not one sheet with walls (the garment
    # review, 2026-12-06: 9% of it had a back layer, its inner and outer edges open).
    under = len(V)
    UROWS = [0, 5, 10, 15, n - 1]                                 # the underside is smooth: five rows across, not the relief's (a straight part needs only the rows its shape needs)
    nu_ = len(UROWS)
    for c in range(cols):
        for k in UROWS:
            f = ROWS[k]
            rho, z, n_r, n_z = base[c, k]
            ln = math.hypot(n_r, n_z)
            rho, z = rho + n_r / ln * OFF, z + n_z / ln * OFF
            V.append((rho * math.sin(PSI[c]), YN + rho * math.cos(PSI[c]), z))
            reg_v.append(0)
            T.append(("collar", c / cols, f))
    F += [(under + c * nu_ + k, under + c * nu_ + k + 1, under + ((c + 1) % cols) * nu_ + k + 1, under + ((c + 1) % cols) * nu_ + k) for c in range(cols) for k in range(nu_ - 1)]
    for edge_row, ue in ((0, 0), (n - 1, nu_ - 1)):               # the plate's edge, down to its underside
        F += [(c * n + edge_row, under + c * nu_ + ue, under + ((c + 1) % cols) * nu_ + ue, ((c + 1) % cols) * n + edge_row) for c in range(cols)]
    V = np.array(V)
    # the clasp at the nape and the counterweight under it
    nape = int(np.argmin(np.abs(np.abs(PSI) - math.pi)))
    cv = V[nape * n + n // 2]
    parts = []

    def box(c, half, region):
        b = len(V) + sum(len(p_[0]) for p_ in parts)
        pv = [c + np.array((sx * half[0], sy * half[1], sz * half[2])) for sx in (-1, 1) for sz in (-1, 1) for sy in (-1, 1)]
        pf = [(b, b + 1, b + 3, b + 2), (b + 4, b + 6, b + 7, b + 5), (b, b + 4, b + 5, b + 1), (b + 2, b + 3, b + 7, b + 6), (b, b + 2, b + 6, b + 4), (b + 1, b + 5, b + 7, b + 3)]
        parts.append((pv, pf, region, [("gold", float(sx > 0), float(sz > 0)) for sx in (-1, 1) for sz in (-1, 1) for sy in (-1, 1)]))
    box(cv + np.array((0, -.0020, 0)), (.011, .0025, .0045), 6)
    # the counterweight: a strap 8 mm wide, then a slim tile; plumb from the clasp, lying on the back where it meets it
    zs = np.arange(cv[2] - .004, cv[2] - .130, -.004)
    line = []
    for z in zs:
        h = BT.ray_cast(Vector((0, -.4, z)), Vector((0, 1, 0)), .6)[0]
        line.append(min(cv[1] - .002, h.y - .0035 if h else cv[1]))
    line = np.minimum.accumulate(np.array(line)[::-1])[::-1] if False else np.array(line)
    for _ in range(4):
        line[1:-1] = np.minimum(line[1:-1], (line[:-2] + 2 * line[1:-1] + line[2:]) / 4)
    b0 = len(V) + sum(len(p_[0]) for p_ in parts)
    pv, pf = [], []
    for i, (z, y) in enumerate(zip(zs, line)):
        drop = cv[2] - z
        half = .004 if drop < .060 else .008 * math.sin(math.pi * min((drop - .060) / .066, 1)) ** .6 + .0015
        for sx, dy in ((-1, 0), (1, 0), (1, -.003), (-1, -.003)):
            pv.append(np.array((sx * half, y + dy, z)))
    pf = [(b0 + i * 4 + k, b0 + (i + 1) * 4 + k, b0 + (i + 1) * 4 + (k + 1) % 4, b0 + i * 4 + (k + 1) % 4) for i in range(len(zs) - 1) for k in range(4)]
    last = b0 + (len(zs) - 1) * 4
    pf += [(b0 + 3, b0 + 2, b0 + 1, b0), (last, last + 1, last + 2, last + 3)]     # both ends closed: under the clasp and at the tile's foot
    parts.append((pv, pf, 7, [("drop" if cv[2] - zs[i // 4] >= .060 else "gold", float(i % 4 in (1, 2)), (i // 4) / (len(zs) - 1)) for i in range(len(pv))]))
    regions = []
    for c in range(cols):
        tile = c // SUB
        for k in range(n - 1):
            r = max(reg_v[c * n + k], reg_v[c * n + k + 1], reg_v[((c + 1) % cols) * n + k], reg_v[((c + 1) % cols) * n + k + 1])
            if (r == 3 and tile % 3 == 1) or (r == 4 and tile % 3 == 2):
                r = 5                                             # a carnelian among the turquoise [mine: every third, staggered between the rows]
            regions.append(r)
    regions += [0] * (cols * (len(UROWS) - 1)) + [1] * (2 * cols)     # the underside, then the edges
    allV, allF = [tuple(v) for v in V], list(F)
    for pv, pf, region, pt_ in parts:
        T += pt_
        allV += [tuple(v) for v in pv]
        allF += pf
        regions += [region] * len(pf)
    o = mesh(name, allV, allF)
    set_uv(o, T)
    o.data.polygons.foreach_set("use_smooth", [r in (0, 1, 2, 3, 4, 5) for r in regions])
    att = o.data.attributes.new("MP_Region", "INT", "FACE")
    att.data.foreach_set("value", regions)
    # weights: the skin under each point, without the arms, the neck and the head (a collar rests on the shoulders)
    P = co(o)
    tor = (BV[:, 2] > 1.30) & (BV[:, 2] < 1.56) & (np.abs(BV[:, 0]) < .21)
    Qt, Wq = BV[tor], BW[tor].copy()
    drop = np.array([g.startswith(("Elbow", "Wrist", "Head")) for g in GROUPS])     # the shoulders and the neck stay in: weighted to the chest and shoulder blades alone, the body came 27 mm through it when the arms rose (JumpFlight_01_Ascend)
    Wq[:, drop] = 0
    keep = Wq.sum(1) > .2
    Qt, Wq = Qt[keep], Wq[keep] / Wq[keep].sum(1, keepdims=True)
    W = np.zeros((len(P), len(GROUPS)))
    for i, q in enumerate(P):
        d = np.linalg.norm(Qt - q, axis=1)
        g = np.exp(-((d - d.min()) / .03) ** 2 / 2)
        W[i] = g @ Wq / g.sum()
    W[len(V):] = W[len(V):].mean(0)                               # the clasp and the counterweight hang as one from the nape
    W[:len(V)] = (1 - STIFF_MOVE) * W[:len(V)] + STIFF_MOVE * W[:len(V)].mean(0)     # and it moves more as one piece
    weight(o, W)
    o["part"] = "collar"
    deep = np.array([to_skin(q) for q in P[:len(V)]])
    used = sorted({GROUPS[j] for j in np.flatnonzero(W.max(0) > .05)})
    print(f"OUT deepest under the skin at {np.round(P[:len(V)][deep.argmin()], 3)}; the profiles are {min(len(h) for h in HULLS)}..{max(len(h) for h in HULLS)} points long; S0 {1000 * S0.min():.0f}..{1000 * S0.max():.0f} mm")
    print(f"OUT {name}: {len(P)} v, {len(allF)} faces; z {P[:len(V), 2].min():.3f}..{P[:len(V), 2].max():.3f}, |x| to {np.abs(P[:, 0]).max():.3f}; to skin {1000 * deep.min():.1f}..{1000 * deep.max():.1f} mm "
          f"(median {1000 * np.median(deep):.1f}), under 0: {int((deep < 0).sum())}; counterweight down to z {zs[-1]:.3f}; bones {used}")
    return o


COLLAR = collar("MP_Collar")
# --- arm rings and wrist cuffs -----------------------------------------------------------------------------------------
RING_ROOM = .0005                                                 # a wire ring's inside off the arm's taut outline. In the elves' idle the left rings measure 4.3 mm under the skin, but it is the chest's: her own arm goes 24 mm into her side there and hides them with it (the garment review, 2026-12-06); more room made it 7.3 [measured]
WIRE = .0018                                                      # an arm ring's wire radius [source: thin round wires; mine]
RING_AT, RING_STEPS = .50, (0, .009, .017, .027)                  # the first ring's place along the upper arm (share from shoulder to elbow), and the others below it [source: four, a little apart; mine]
RING_TILT = {"L": ((2, -3), (-3, 1), (1, 3), (-2, -2)), "R": ((-2, 2), (3, -1), (-1, -3), (2, 3))}   # degrees off square, each ring its own: "not quite level" [mine]
CUFF_GAP = .0035                                                  # a cuff's inside off the wrist's taut outline: at 0.5 mm it cut into the wrist in game (1.0.0.1, the user: "perhaps not make them so tight") [mine]
CUFF_H, CUFF_THICK, CUFF_UP = .030, .0015, .018
CUFF_OPEN = .022                                                  # the gap a cuff is opened by, on the inside of the wrist: an open (C) cuff springs over the wrist; closed, it could not pass the hand (the garment review, 2026-12-06) [mine]                   # a cuff's height and thickness, and its lower edge above the wrist joint [source: about 3 cm; mine]


def joint(name):
    return np.array(rig.matrix_world @ rig.data.bones[name].head_local)


def limb_section(centre, axis):
    """The limb's taut outline in the plane through `centre` square to `axis`: radii at ANG round e1, e2."""
    axis = axis / np.linalg.norm(axis)
    e1 = np.cross(axis, (0, 1, 0))
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(axis, e1)
    r = np.zeros(NA)
    for i, t in enumerate(ANG):
        d = math.cos(t) * e1 + math.sin(t) * e2
        h = BT.ray_cast(Vector(centre), Vector(d), .12)[0]
        r[i] = np.linalg.norm(np.array(h) - centre) if h else 0
    return hull_radii(r), e1, e2, axis


def rigid_weights(o, centre, radius=.05, skip=None):
    """One set of weights for a rigid piece: the mean of the skin within `radius` of its middle."""
    near_ = np.linalg.norm(BV - centre, axis=1) < radius
    W = BW[near_].mean(0)
    W[W < .05] = 0
    if skip:                                                      # a rigid band rides the limb above the joint, not the part beyond it
        W[[j for j, g in enumerate(GROUPS) if g.startswith(skip)]] = 0
    weight(o, np.tile(W / W.sum(), (len(o.data.vertices), 1)))
    return {GROUPS[j]: round(float(W[j] / W.sum()), 2) for j in np.flatnonzero(W > 0)}


def arm_rings(name, side):
    sh, el = joint("Shoulder_" + side), joint("Elbow_" + side)
    axis = (el - sh) / np.linalg.norm(el - sh)
    V, F, sides, T = [], [], 8, []
    for step, (tx, ty) in zip(RING_STEPS, RING_TILT[side]):
        c = sh + (el - sh) * RING_AT + axis * step
        e1 = np.cross(axis, (0, 1, 0))
        e1 /= np.linalg.norm(e1)
        e2 = np.cross(axis, e1)
        tilted = axis + math.tan(math.radians(tx)) * e1 + math.tan(math.radians(ty)) * e2
        r, e1, e2, ax = limb_section(c, tilted)
        base = len(V)
        for i, t in enumerate(ANG):
            rad = math.cos(t) * e1 + math.sin(t) * e2
            q = c + rad * (r[i] + WIRE + RING_ROOM)
            for k in range(sides):
                f = 2 * math.pi * k / sides
                V.append(q + WIRE * (math.cos(f) * rad + math.sin(f) * ax))
                T.append(("ring", i / NA, abs(2 * k / sides - 1)))
        F += [(base + i * sides + k, base + ((i + 1) % NA) * sides + k, base + ((i + 1) % NA) * sides + (k + 1) % sides, base + i * sides + (k + 1) % sides)
              for i in range(NA) for k in range(sides)]
    o = mesh(name, V, F)
    set_uv(o, T)
    used = rigid_weights(o, sh + (el - sh) * RING_AT + axis * .013)
    deep = np.array([to_skin(q) for q in co(o)])
    print(f"OUT {name}: 4 rings, {len(V)} v, round the upper arm {1000 * np.linalg.norm(el - sh) * RING_AT:.0f} mm below the shoulder joint; to skin {1000 * deep.min():.1f} mm at the nearest, under 0: {int((deep < 0).sum())}; weights {used}")
    return o


def cuff(name, side):
    el, wr = joint("Elbow_" + side), joint("Wrist_" + side)
    axis = (wr - el) / np.linalg.norm(wr - el)
    c = wr - axis * (CUFF_UP + CUFF_H / 2)
    secs = [limb_section(c + axis * t, axis) for t in (-CUFF_H / 2, 0, CUFF_H / 2)]
    r = hull_radii(np.max([s_[0] for s_ in secs], axis=0))        # a rigid band: one outline for its whole height, the widest
    _, e1, e2, ax = secs[1]
    palm = math.pi if side == "L" else 0.0                        # e1 runs to the back of the hand in the reference pose (the thumb forward, the palm down and in) [measured from the finger bones]
    half_open = CUFF_OPEN / 2 / (r.mean() + CUFF_GAP)
    cols_ = [i for i in range(0, NA, 2) if abs((ANG[i] - palm + math.pi) % (2 * math.pi) - math.pi) > half_open]
    k0 = next(j for j in range(len(cols_)) if (cols_[j] - cols_[j - 1]) % NA > 2)
    cols_ = cols_[k0:] + cols_[:k0]                               # from one side of the gap round to the other
    hs = np.linspace(-CUFF_H / 2, CUFF_H / 2, 5)
    V, T = [], []
    for off in (CUFF_THICK + CUFF_GAP, CUFF_GAP):
        for h in hs:
            for i in cols_:
                rad = math.cos(ANG[i]) * e1 + math.sin(ANG[i]) * e2
                V.append(c + ax * h + rad * (r[i] + off))
                T.append(("cuff", i / NA, (h + CUFF_H / 2) / CUFF_H))
    n, m = len(cols_), len(hs)
    F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(m - 1) for i in range(n - 1)]
    b = n * m
    F += [(b + j * n + i, b + (j + 1) * n + i, b + (j + 1) * n + i + 1, b + j * n + i + 1) for j in range(m - 1) for i in range(n - 1)]
    F += [(e * n + i, b + e * n + i, b + e * n + i + 1, e * n + i + 1) for e in (0, m - 1) for i in range(n - 1)]
    F += [(j * n + i, (j + 1) * n + i, b + (j + 1) * n + i, b + j * n + i) for j in range(m - 1) for i in (0, n - 1)]     # the ends at the gap, closed
    o = mesh(name, V, F)
    set_uv(o, T)
    used = rigid_weights(o, c, .04, skip="Wrist")               # with a quarter of the hand's bone it cut 4-5 mm into the wrist whenever the wrist bent
    deep = np.array([to_skin(q) for q in co(o)])
    print(f"OUT {name}: {len(V)} v, open {1000 * CUFF_OPEN:.0f} mm on the palm side, {1000 * CUFF_H:.0f} mm tall, lower edge {1000 * CUFF_UP:.0f} mm above the wrist joint, {2000 * r.mean():.0f} mm across; to skin {1000 * deep.min():.1f} mm at the nearest, under 0: {int((deep < 0).sum())}; weights {used}")
    return o


RINGS = [arm_rings("MP_ArmRings_" + s_, s_) for s_ in "LR"]
CUFFS = [cuff("MP_Cuff_" + s_, s_) for s_ in "LR"]
if "--save" in ARGS:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT), copy=True)
    print("OUT saved", OUT)

if RENDER:
    RENDER.mkdir(parents=True, exist_ok=True)
    tone = {0: (.55, .42, .16), 1: (.78, .60, .22), 2: (.80, .63, .25), 3: (.10, .62, .60), 4: (.10, .62, .60), 5: (.62, .20, .08), 6: (.80, .63, .25), 7: (.10, .62, .60)}
    COLLAR.data.materials.clear()
    for r in range(8):
        m = bpy.data.materials.new(REGION[r])
        m.diffuse_color = (*tone[r], 1)
        COLLAR.data.materials.append(m)
    reg = np.zeros(len(COLLAR.data.polygons), np.int32)
    COLLAR.data.attributes["MP_Region"].data.foreach_get("value", reg)
    COLLAR.data.polygons.foreach_set("material_index", reg)
    body.data.materials.clear()
    m = bpy.data.materials.new("skin")
    m.diffuse_color = (.72, .5, .4, 1)
    body.data.materials.append(m)
    for p in body.data.polygons:
        p.material_index = 0
    shown = [body, COLLAR, *RINGS, *CUFFS]
    gold_m = bpy.data.materials.new("gold wire")
    gold_m.diffuse_color = (.80, .63, .25, 1)
    for ob in (*RINGS, *CUFFS):
        ob.data.materials.clear()
        ob.data.materials.append(gold_m)
        for p in ob.data.polygons:
            p.material_index = 0
    cloth = ROOT / "reference/game/workbench/mulhorandi-priestess.blend"
    if cloth.is_file():                                           # the plates, to see the collar against them
        with bpy.data.libraries.load(str(cloth)) as (src, dst):
            dst.objects = [n_ for n_ in src.objects if n_ == "MP_Bandeau"]
        for ob in dst.objects:
            scene.collection.objects.link(ob)
            ob.modifiers.clear()
            ob.parent = None
            ob.data.materials.clear()
            m = bpy.data.materials.new("plates")
            m.diffuse_color = (.05, .42, .42, 1)
            ob.data.materials.append(m)
            for p in ob.data.polygons:
                p.material_index = 0
            shown.append(ob)
    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light, sh.color_type, sh.show_cavity, sh.show_backface_culling = "STUDIO", "MATERIAL", True, False
    scene.view_settings.view_transform = "Standard"
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.type = "ORTHO"
    scene.render.resolution_x, scene.render.resolution_y = 620, 520
    for o in scene.objects:
        o.hide_render = o not in shown
    for v, d in dict(front=(0, 1, .15), q=(.7, .7, .3), left=(1, 0, .1), back=(0, -1, .15), above=(0, .25, 1), close=(.25, 1, .35), below=(.2, 1, -.7)).items():
        cam.data.ortho_scale = .30 if v == "close" else .56
        d = Vector(d).normalized()
        cam.location = Vector((0, .02, 1.47)) + d * 4
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = str(RENDER / f"collar_{v}.png")
        bpy.ops.render.render(write_still=True)
    scene.render.resolution_x, scene.render.resolution_y = 620, 520
    for v, (d, target, scale) in dict(front=((0, 1, 0), (0, 0, 1.22), 1.55), back=((0, -1, 0), (0, 0, 1.22), 1.55),
                                      ring=((.3, 1, .4), tuple(joint("Shoulder_L") * .5 + joint("Elbow_L") * .5), .30),
                                      ring_back=((.3, -1, .4), tuple(joint("Shoulder_L") * .5 + joint("Elbow_L") * .5), .30),
                                      cuff=((.3, 1, .5), tuple(joint("Wrist_L")), .26), cuff_r=((-.3, -1, .5), tuple(joint("Wrist_R")), .26),
                                      cuff_palm=((-.55, .15, -.82), tuple(joint("Wrist_L")), .20)).items():
        cam.data.ortho_scale = scale
        d = Vector(d).normalized()
        cam.location = Vector(target) + d * 4
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = str(RENDER / f"arms_{v}.png")
        bpy.ops.render.render(write_still=True)
