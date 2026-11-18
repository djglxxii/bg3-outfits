"""Dorothy stage 3a: original thigh-high stockings for HUM_F (welt, tube, and a footless ankle cuff).

Rings are fitted around the leg: each ring is the convex hull of the body's cross-section in that
ring's plane (bridging hollows between toes, tendons and the Achilles), resampled at COLS angles
and pushed out by the clearance. The body is queried for fit only; no body topology is copied.

Footless since 2026-11-17 (the user's choice, after the boots' Pants mask failed to hide the stocking
foot in game; docs/validation.md, Dorothy mask test). As in Phantom of Ruins (docs/third-party-mod-study.md),
nothing worn then lies under the boot: the tube ends at Z_END, below the body's lowest shins vertex
(0.0954) so it covers all of the `shins` region the clothes hide, and above the boots' insole, inside
the shaft. With FOOTLESS = False the old heel turn, foot and toe cap are built instead.

  blender.cmd --background reference/game/workbench/dorothy.blend --python-exit-code 1
      --python tools/create_dorothy_stockings.py -- [--save]
"""
import math
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
NAME = "DOR_Stockings"

Z_TOP = 0.770        # stocking top on the thigh axis: 40% of crotch (0.912) -> knee (0.553), from the turnaround
WELT = 0.045         # welt depth (photo: a wide soft band)
Z_A = 0.110          # where the leg tube starts turning into the foot (FOOTLESS = False)
FOOTLESS = True
Z_END = 0.088        # footless: the tube's lower edge, 7 mm below the lowest shins vertex
CUFF = 0.012         # footless: an ankle cuff standing out by WELT_EXTRA, with a rolled edge like the top
COLS = 24            # columns around the leg; column 0 is the back seam / sole
RAYS = 120
OFF_THIGH, OFF_LOW, WELT_EXTRA = 0.0040, 0.0030, 0.0012
MIN_CLEAR = 0.0025   # no vertex closer than this to the skin after fitting
CONCAVE_K = 4.0      # allowed lengthwise concavity (1/m): bridges shallow hollows, follows the calf/Achilles line
X = Vector((1.0, 0.0, 0.0))

body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
rig = bpy.data.objects["Armature"]
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
mw = body.matrix_world
BV = [mw @ v.co for v in body.data.vertices]
body.data.calc_loop_triangles()
bvh = BVHTree.FromPolygons(BV, [tuple(t.vertices) for t in body.data.loop_triangles], all_triangles=True)
BVN = np.array([tuple(v) for v in BV])


def joint(name):
    return rig.matrix_world @ rig.data.bones[name].head_local


def basis(T, side):
    """Bk points to the back of the leg (and to the sole once T runs along the foot)."""
    return Vector((0.0, T.z, -T.y)), X * side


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


def centroid(poly):
    area = cx = cy = 0.0
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        c = x0 * y1 - x1 * y0
        area += c
        cx += (x0 + x1) * c
        cy += (y0 + y1) * c
    area *= 0.5
    if abs(area) < 1e-12:
        return (sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly)), 0.0
    return (cx / (6 * area), cy / (6 * area)), abs(area)


def hull_radius(poly, phi):
    dx, dy = math.cos(phi), math.sin(phi)
    best = None
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        ex, ey = x1 - x0, y1 - y0
        den = dx * ey - dy * ex
        if abs(den) < 1e-12:
            continue
        t = (x0 * ey - y0 * ex) / den
        s = (x0 * dy - y0 * dx) / den
        if t > 0 and -1e-9 <= s <= 1 + 1e-9:
            best = t if best is None else min(best, t)
    return best


def cast(S, T, Bk, Xs, multi, maxd, slab):
    """Section points in the ring plane. `slab` adds parallel planes (offsets along T) whose hits are
    projected onto the ring, so a ring encloses the body up to halfway to its neighbours."""
    pts = []
    for shift in slab:
        base = S + T * shift
        for k in range(RAYS):
            a = math.tau * k / RAYS
            d = Bk * math.cos(a) + Xs * math.sin(a)
            origin, left = base.copy(), maxd
            while left > 0:
                hit, _, _, dist = bvh.ray_cast(origin, d, left)
                if hit is None:
                    break
                q = hit - S
                pts.append((round(q.dot(Bk), 6), round(q.dot(Xs), 6)))
                if not multi:
                    break
                left -= dist + 1e-4
                origin = hit + d * 1e-4
    return pts


def fit(S, T, side, multi, maxd, slab=(0.0,), iters=3):
    Bk, Xs = basis(T, side)
    for _ in range(iters):
        pts = cast(S, T, Bk, Xs, multi, maxd, slab)
        if len(pts) < 3:
            return None
        (ca, cb), _ = centroid(convex_hull(pts))
        S = S + Bk * ca + Xs * cb
    hull = convex_hull(cast(S, T, Bk, Xs, multi, maxd, slab))
    if len(hull) < 3:
        return None
    dense = [math.tau * k / 360 for k in range(360)]
    rr = [hull_radius(hull, a) for a in dense]
    if any(r is None for r in rr):
        return None
    # Angles that space the columns evenly along the outline (used on flat foot sections).
    pts = [(r * math.cos(a), r * math.sin(a)) for r, a in zip(rr, dense)]
    cum = [0.0]
    for p, q in zip(pts, pts[1:] + pts[:1]):
        cum.append(cum[-1] + math.dist(p, q))
    phi_arc = [float(np.interp(cum[-1] * j / COLS, cum, dense + [math.tau])) for j in range(COLS)]
    _, area = centroid(hull)
    ring = {"S": S, "T": T.copy(), "Bk": Bk, "Xs": Xs, "hull": hull, "phi_arc": phi_arc, "area": area}
    sample(ring, 0.0)
    return ring


def sample(ring, w):
    """Column angles: w=0 equal angles (leg), w=1 equal spacing along the outline (foot)."""
    ring["phi"] = [(1 - w) * math.tau * j / COLS + w * pa for j, pa in enumerate(ring["phi_arc"])]
    ring["r"] = [hull_radius(ring["hull"], p) for p in ring["phi"]]


def leg_levels():
    levels = [(Z_TOP, WELT_EXTRA), (Z_TOP - 0.022, WELT_EXTRA), (Z_TOP - WELT, WELT_EXTRA),
              (Z_TOP - WELT - 0.004, 0.0)]
    z = levels[-1][0]
    z_low = Z_END + CUFF + 0.004 if FOOTLESS else Z_A
    while z > z_low + 1e-6:
        step = 0.011 if 0.45 <= z <= 0.66 else (0.015 if z < 0.21 else 0.025)
        z = max(z - step, z_low)
        levels.append((z, 0.0))
    if FOOTLESS:                                  # the cuff steps out over 4 mm, as the welt does at the top
        levels += [(Z_END + CUFF, WELT_EXTRA), (Z_END, WELT_EXTRA)]
    return levels


def leg_centre(z, sfx):
    hip, knee, ankle = joint("Hip" + sfx), joint("Knee" + sfx), joint("Ankle" + sfx)
    a, b = (hip, knee) if z >= knee.z else (knee, ankle)
    return a.lerp(b, (a.z - z) / (a.z - b.z))


def build_leg(side):
    sfx = "_L" if side > 0 else "_R"
    down = Vector((0, 0, -1))
    rings = []
    levels = leg_levels()
    zs = [z for z, _ in levels]
    for i, (z, extra) in enumerate(levels):
        above = (zs[i - 1] - z) / 2 if i > 0 else 0.0
        below = (z - zs[i + 1]) / 2 if i + 1 < len(zs) else 0.0
        ring = fit(leg_centre(z, sfx), down, side, False, 0.20, slab=(-above, 0.0, below))
        ring["S"].z = z  # recentring stays in the horizontal plane
        ring["extra"] = extra
        rings.append(ring)
    if FOOTLESS:
        return rings, None, None, {"rings": len(rings), "end_z": Z_END}

    # The foot's centre line, from vertical sections across the midfoot.
    ankle = joint("Ankle" + sfx)
    centres = []
    for y in np.arange(-0.005, 0.0451, 0.01):
        ring = fit(Vector((ankle.x, y, 0.035)), Vector((0, 1, 0)), side, True, 0.09)
        if ring:
            centres.append(ring["S"])
    ys = np.array([c.y for c in centres])
    k, z0 = np.polyfit(ys, np.array([c.z for c in centres]), 1)
    kx, x0 = np.polyfit(ys, np.array([c.x for c in centres]), 1)

    # Heel turn: a circular arc tangent to the leg axis at A and to the foot line.
    A = rings[-1]["S"]
    r = (A.z - z0 - k * A.y) / (math.sqrt(1 + k * k) + k)
    cy, cz = A.y + r, A.z
    theta_end = math.acos(-k / math.sqrt(1 + k * k))
    B_y = cy - r * math.cos(theta_end)
    # Rings are spaced by the outside of the bend (the heel), which is ~6 cm beyond the spine.
    n_arc = max(8, round((r + 0.06) * theta_end / 0.011))
    half_out = (r + 0.06) * theta_end / n_arc / 2
    for i in range(1, n_arc + 1):
        th = theta_end * i / n_arc
        S = Vector((A.x + (x0 + kx * B_y - A.x) * i / n_arc, cy - r * math.cos(th), cz - r * math.sin(th)))
        ring = fit(S, Vector((0, math.sin(th), -math.cos(th))), side, False, 0.15, slab=(-half_out, 0.0, half_out))
        ring["extra"] = 0.0
        rings.append(ring)

    # Foot to the toes: the spine levels out over the ball so the toes are cut by upright planes,
    # then a rounded toe cap pointing straight ahead.
    Y1, Y2 = 0.035, 0.070
    y = B_y
    z_line = z0 + k * B_y
    last_area = None
    while True:
        step = 0.013 if y < Y1 else 0.006
        y += step
        b = min(1.0, max(0.0, (y - Y1) / (Y2 - Y1)))
        b = b * b * (3 - 2 * b)
        T = Vector((0, 1, k * (1 - b))).normalized()
        z_line += k * (1 - b) * step
        ring = fit(Vector((x0 + kx * y, y, z_line)), T, side, True, 0.09, slab=(-step / 2, 0.0, step / 2))
        if ring is None or ring["area"] < 8e-5:
            break
        ring["extra"] = 0.0
        rings.append(ring)
        z_line = ring["S"].z
        last_area = ring["area"]
    # Even outline spacing phases in through the heel turn and is complete a few rings into the foot.
    n_leg = len(levels)
    for i, ring in enumerate(rings):
        if i < n_leg:
            w = 0.0
        elif i < n_leg + n_arc:
            w = 0.6 * (i - n_leg + 1) / n_arc
        else:
            w = min(1.0, 0.6 + 0.15 * (i - n_leg - n_arc + 1))
        sample(ring, w)
    tip_ring = rings[-1]
    T_foot = tip_ring["T"]
    S_L = tip_ring["S"]
    near = BVN[(np.linalg.norm(BVN - np.array(S_L), axis=1) < 0.09) & (BVN[:, 0] * side > 0.02)]
    d_tip = float(((near - np.array(S_L)) @ np.array(T_foot)).max())
    info = {"arc_radius": round(r, 4), "arc_rings": n_arc, "turn_deg": round(math.degrees(theta_end), 1),
            "foot_line": (round(z0, 4), round(k, 3), round(x0, 4), round(kx, 3)),
            "rings": len(rings), "toe_area_cm2": round((last_area or 0) * 1e4, 2), "toe_reach_mm": round(d_tip * 1000, 1)}
    return rings, T_foot, d_tip, info


def offset_for(ring):
    z = ring["S"].z
    base = OFF_LOW + (OFF_THIGH - OFF_LOW) * min(1.0, max(0.0, (z - 0.50) / 0.06))
    return base + ring.get("extra", 0.0)


def bridge_lengthwise(rings):
    s = [0.0]
    for a, b in zip(rings, rings[1:]):
        s.append(s[-1] + (b["S"] - a["S"]).length)
    R = np.array([ring["r"] for ring in rings])
    for _ in range(60):
        for i in range(1, len(rings) - 1):
            f = (s[i] - s[i - 1]) / (s[i + 1] - s[i - 1])
            interp = R[i - 1] * (1 - f) + R[i + 1] * f
            slack = 0.5 * CONCAVE_K * (s[i] - s[i - 1]) * (s[i + 1] - s[i])
            R[i] = np.maximum(R[i], interp - slack)
    lifted = float((R - np.array([ring["r"] for ring in rings])).max())
    for ring, row in zip(rings, R):
        ring["r"] = list(row)
    return lifted


def leg_geometry(side, verts, faces, uv_cols):
    rings, T_foot, d_tip, info = build_leg(side)
    info["max_bridge_lift_mm"] = round(bridge_lengthwise(rings) * 1000, 1)
    index_rows = []

    def add_ring(S, Bk, Xs, phis, radii):
        row = []
        for phi, radius in zip(phis, radii):
            verts.append(S + (Bk * math.cos(phi) + Xs * math.sin(phi)) * radius)
            row.append(len(verts) - 1)
        index_rows.append(row)

    top = rings[0]
    top_r = [r + offset_for(top) for r in top["r"]]
    # Rolled top edge: an inner lip and the fold, then the welt and the leg.
    add_ring(top["S"] + Vector((0, 0, -0.0016)), top["Bk"], top["Xs"], top["phi"], [r - 0.0026 for r in top_r])
    add_ring(top["S"] + Vector((0, 0, 0.0011)), top["Bk"], top["Xs"], top["phi"], [r - 0.0012 for r in top_r])
    for ring in rings:
        off = offset_for(ring)
        add_ring(ring["S"], ring["Bk"], ring["Xs"], ring["phi"], [r + off for r in ring["r"]])
    if FOOTLESS:
        # Rolled lower edge, the top's mirrored: the fold, then an inner lip turning back up.
        end = rings[-1]
        end_r = [r + offset_for(end) for r in end["r"]]
        add_ring(end["S"] + Vector((0, 0, -0.0011)), end["Bk"], end["Xs"], end["phi"], [r - 0.0012 for r in end_r])
        add_ring(end["S"] + Vector((0, 0, 0.0016)), end["Bk"], end["Xs"], end["phi"], [r - 0.0026 for r in end_r])
        first_face = len(faces)
        for a, b in zip(index_rows, index_rows[1:]):
            for j in range(COLS):
                k = (j + 1) % COLS
                faces.append((a[j], a[k], b[k], b[j]))
        uv_cols.append([row[0] for row in index_rows])  # seam column
        info["verts"] = len(index_rows) * COLS
        return info, first_face, index_rows
    # Toe cap: quarter-ellipse rings to an apex beyond the longest toe.
    tip = rings[-1]
    length = d_tip + OFF_LOW
    tip_r = [r + OFF_LOW for r in tip["r"]]
    for k in (1, 2, 3):
        a = k / 4 * math.pi / 2
        add_ring(tip["S"] + T_foot * (length * math.sin(a)), tip["Bk"], tip["Xs"], tip["phi"],
                 [r * math.cos(a) for r in tip_r])
    verts.append(tip["S"] + T_foot * length)
    apex = len(verts) - 1

    first_face = len(faces)
    for a, b in zip(index_rows, index_rows[1:]):
        for j in range(COLS):
            k = (j + 1) % COLS
            faces.append((a[j], a[k], b[k], b[j]))
    last = index_rows[-1]
    for j in range(COLS):
        faces.append((last[j], last[(j + 1) % COLS], apex))
    uv_cols.append([row[0] for row in index_rows] + [apex])  # seam column
    info["verts"] = len(index_rows) * COLS + 1
    return info, first_face, index_rows


verts, faces, seams = [], [], []
infos, legs = {}, []
for side in (1, -1):
    info, first_face, rows = leg_geometry(side, verts, faces, seams)
    infos["L" if side > 0 else "R"] = info
    legs.append((first_face, rows))

# Outward winding, per leg: a welt face must point away from the centre of its ring.
flipped = []
bounds = [legs[0][0], legs[1][0], len(faces)]
for n, (first_face, rows) in enumerate(legs):
    face = faces[first_face + 3 * COLS + 5]
    pts = [verts[i] for i in face]
    normal = (pts[1] - pts[0]).cross(pts[2] - pts[0])
    centre = sum(pts, Vector()) / len(pts)
    axis = sum((verts[i] for i in rows[3]), Vector()) / COLS
    if normal.dot(centre - axis) < 0:
        faces[bounds[n]:bounds[n + 1]] = [tuple(reversed(f)) for f in faces[bounds[n]:bounds[n + 1]]]
        flipped.append(n)

# --- clearance: no vertex nearer the skin than MIN_CLEAR (pushes along the skin normal) -----------
def clearance():
    moved = 0
    for i, co in enumerate(verts):
        point, normal, _, _ = bvh.find_nearest(co)
        d = (co - point).dot(normal)
        if d < MIN_CLEAR:
            verts[i] = co + normal * (MIN_CLEAR - d)
            moved += 1
    return moved


# --- Taubin smoothing (no shrinkage) evens out hull facets and clearance bumps --------------------
fixed = set()
for _, rows in legs:
    for row in rows[:3] + (rows[-3:] if FOOTLESS else []):  # rolled lips, folds and welt/cuff edges stay crisp
        fixed.update(row)
neighbours = [set() for _ in verts]
for f in faces:
    for a, b in zip(f, f[1:] + f[:1]):
        neighbours[a].add(b)
        neighbours[b].add(a)
free = [i for i in range(len(verts)) if i not in fixed]
nb = [list(neighbours[i]) for i in range(len(verts))]


def taubin(rounds, lam=0.5, mu=-0.53):
    P = np.array([tuple(v) for v in verts])
    for _ in range(rounds):
        for factor in (lam, mu):
            avg = np.array([P[nb[i]].mean(axis=0) for i in free])
            P[free] += factor * (avg - P[free])
    for i in free:
        verts[i] = Vector(P[i])


pushed = clearance()
taubin(10)
pushed += clearance()

# --- body points poking through between stocking vertices: push those faces out ------------------
covered = BVN[(BVN[:, 2] < Z_TOP - 0.01) & (BVN[:, 2] > (Z_END + 0.004 if FOOTLESS else -1.0))]
poke_rounds = []
for _ in range(8):
    gtree = BVHTree.FromPolygons(verts, faces, all_triangles=False)
    shift = {}
    pokes = 0
    for p in covered:
        point = Vector(p)
        hit, normal, face, dist = gtree.find_nearest(point)
        if hit is None or dist > 0.03:
            continue
        # Face normals point out of the leg; a body point on their outer side shows through.
        out = (point - hit).dot(normal)
        if out > -0.0015:
            pokes += 1
            for vi in faces[face]:
                need = out + 0.0025
                shift[vi] = max(shift.get(vi, 0.0), need)
    poke_rounds.append(pokes)
    if not pokes:
        break
    for vi, amount in shift.items():
        point, normal, _, _ = bvh.find_nearest(verts[vi])
        verts[vi] = verts[vi] + normal * amount
    taubin(1)      # spread each push over its neighbours instead of leaving a bump
    clearance()


# --- the cuff: no ring chord across the body's section -------------------------------------------
def cuff_chords():
    """The poke pass tests body vertices, and only above the cuff's fold. At the back of the heel the body
    has long edges from z 0.067 up to the shins seam (0.096) with no vertex in the cuff's band, and the
    24-column ring cut that corner between two columns by about its clearance (the clothes pose check
    found 16 crossings at rest). Per bottom row, and halfway between the cuff's rows, cast the body's
    section at that height from the ring's centre and push both vertices of any chord nearer the outermost
    hit than `margin` outward, radially. Then keep the rolled edge's order: end ring outside the fold
    outside the lip. Returns the largest push per check, mm."""
    if not FOOTLESS:
        return {}
    report = {}
    for n, (_, rows) in enumerate(legs):
        r5, r4, r3, fold, lip = rows[-5:]        # leg, cuff top, end ring, fold, lip
        checks = [(r5, r5, 0.0, 0.0015), (r5, r4, 0.5, 0.0015), (r4, r4, 0.0, 0.0015), (r4, r3, 0.5, 0.0015),
                  (r3, r3, 0.0, 0.0015), (fold, fold, 0.0, 0.0015), (lip, lip, 0.0, 0.0010)]
        for c, (ra, rb, t, margin) in enumerate(checks):
            worst = 0.0
            for _ in range(6):
                P = [verts[a].lerp(verts[b], t) for a, b in zip(ra, rb)]
                C = sum(P, Vector()) / COLS
                reach = max((p - C).xy.length for p in P) + 0.01
                push = {}
                for k in range(360):
                    d = Vector((math.cos(math.tau * k / 360), math.sin(math.tau * k / 360), 0.0))
                    origin, left, outer = C.copy(), reach, None
                    while left > 0:
                        hit, _, _, dist = bvh.ray_cast(origin, d, left)
                        if hit is None:
                            break
                        outer = (hit - C).xy.length
                        left -= dist + 1e-4
                        origin = hit + d * 1e-4
                    if outer is None:
                        continue
                    for j in range(COLS):
                        e = (P[(j + 1) % COLS] - P[j]).xy
                        w = (P[j] - C).xy
                        den = d.x * e.y - d.y * e.x
                        if abs(den) < 1e-12:
                            continue
                        s, u = (w.x * e.y - w.y * e.x) / den, (w.x * d.y - w.y * d.x) / den
                        if s > 0 and -1e-9 <= u <= 1 + 1e-9:
                            need = outer + margin - s
                            if need > 1e-5:
                                for jj in (j, (j + 1) % COLS):
                                    push[jj] = max(push.get(jj, 0.0), need)
                            break
                if not push:
                    break
                for jj, amount in push.items():
                    worst = max(worst, amount)
                    for row in ((ra,) if ra is rb else (ra, rb)):
                        v = verts[row[jj]]
                        radial = (v - C).xy.normalized()
                        verts[row[jj]] = v + Vector((radial.x, radial.y, 0.0)) * amount * 1.02
            report[f"{'LR'[n]}{c}"] = round(worst * 1000, 2)
        C = sum((verts[i] for i in r3), Vector()) / COLS
        for j in range(COLS):                    # the rolled edge keeps its order, outermost first
            for outer_row, inner_row in ((fold, lip), (r3, fold)):
                o, i = verts[outer_row[j]], verts[inner_row[j]]
                ro, ri = (o - C).xy.length, (i - C).xy.length
                if ro < ri + 0.0006:
                    radial = (o - C).xy.normalized()
                    verts[outer_row[j]] = o + Vector((radial.x, radial.y, 0.0)) * (ri + 0.0006 - ro)
    return report


cuff_pushes = cuff_chords()


# --- object -------------------------------------------------------------------------------------
old = bpy.data.objects.get(NAME)
if old is not None:
    bpy.data.objects.remove(old, do_unlink=True)
mesh = bpy.data.meshes.new(NAME)
mesh.from_pydata([tuple(v) for v in verts], [], faces)
mesh.update()
outward = [n for n, (first_face, rows) in enumerate(legs)
           if mesh.polygons[first_face + 3 * COLS + 5].normal.dot(
               mesh.polygons[first_face + 3 * COLS + 5].center
               - sum((mesh.vertices[i].co for i in rows[3]), Vector()) / COLS) > 0]
assert outward == [0, 1], f"legs with outward normals: {outward}"
flip_right = flipped
for p in mesh.polygons:
    p.use_smooth = True

obj = bpy.data.objects.new(NAME, mesh)
bpy.data.collections["DOR_Garment"].objects.link(obj)
mat = bpy.data.materials.get("DOR_Outfit") or bpy.data.materials.new("DOR_Outfit")
mat.diffuse_color = (0.92, 0.92, 0.95, 1.0)
mesh.materials.append(mat)

# Provisional UVs: seam down the back and sole and around the rolled top, angle-based unwrap.
seam_pairs = set()
for col in seams:
    for a, b in zip(col, col[1:]):
        seam_pairs.add(frozenset((a, b)))
for e in mesh.edges:
    e.use_seam = frozenset(e.vertices) in seam_pairs
bpy.context.view_layer.objects.active = obj
for o in bpy.context.view_layer.objects:
    o.select_set(o is obj)
mesh.uv_layers.new(name="UVMap")
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.unwrap(method="ANGLE_BASED", margin=0.01)
bpy.ops.object.mode_set(mode="OBJECT")

# --- report -------------------------------------------------------------------------------------
offs = []
for v in mesh.vertices:
    point, normal, _, _ = bvh.find_nearest(v.co)
    offs.append((v.co - point).dot(normal) * 1000)
offs = np.array(offs)
mesh.calc_loop_triangles()
print("OUT legs", infos)
print(f"OUT verts {len(mesh.vertices)} tris {len(mesh.loop_triangles)} pushed {pushed} flipped {flip_right} "
      f"body pokes per round {poke_rounds}")
# Sharp folds: edges whose faces meet at more than 25 degrees (ignoring the rolled top and toe apex).
import bmesh  # noqa: E402
bm = bmesh.new()
bm.from_mesh(mesh)
sharp = [(round(math.degrees(e.calc_face_angle()), 1), tuple(round(c, 3) for c in (e.verts[0].co + e.verts[1].co) / 2))
         for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle() > math.radians(25)
         and min(v.co.z for v in e.verts) < Z_TOP - 0.006
         and not (FOOTLESS and max(v.co.z for v in e.verts) < Z_END + 0.004)]
bm.free()
print("OUT sharp edges", len(sharp), sorted(sharp, reverse=True)[:8])
zones = {}
for angle, (x, y, z) in sharp:
    zone = ("toes" if y > 0.06 and z < 0.06 else "foot" if z < 0.06 else "heel/ankle" if z < 0.16 else
            "knee" if 0.45 < z < 0.66 else "leg")
    zones.setdefault(zone, []).append(angle)
print("OUT sharp by zone", {k: (len(v), max(v)) for k, v in zones.items()})
print("OUT offset mm p1 %.1f p5 %.1f median %.1f p95 %.1f max %.1f" % tuple(np.percentile(offs, [1, 5, 50, 95, 100])))
low = [tuple(t.vertices) for t in mesh.loop_triangles if min(mesh.vertices[i].co.z for i in t.vertices) < 0.2]
low_tree = BVHTree.FromPolygons([v.co for v in mesh.vertices], low, all_triangles=True)
print("OUT cuff chord pushes (mm, per leg and check: leg, mid, cuff top, mid, end, fold, lip)", cuff_pushes,
      "| crossings with the body below 0.2 m:", len(low_tree.overlap(bvh)))
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
