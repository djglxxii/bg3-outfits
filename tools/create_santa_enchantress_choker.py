"""Santa's Enchantress Outfit, stage 3: the black velvet choker with its front ring and gold bell (HUM_F,
projects/santa-enchantress-choker; Underwear slot).

Route (pieces.json choker): the Harlequin choker (tools/create_harlequin_choker.py, passed in game), copied: a rigid
band fitted to the largest of the heads' necks (the Sock Hop scarf's field), GAP off it, leaning with the neck. What
differs: the band 20 mm wide [pieces.json] and 2.5 mm thick (velvet over a stiffener) [pieces.json], its middle at the
pack's neck band (156.5-158.7 cm; the middle 157.6); at the front a 6 mm velvet tab stitched over the band's lower edge
holds a small gold ring (5 mm inside [pieces.json], 0.8 mm wire [mine]); a jump ring (4 mm inside, 1.2 mm wire
[pieces.json bell_choker]) through it carries the bell, the skirt's turned cup (tools/create_santa_enchantress_skirt_bow.py:
28 mm mouth, 26 mm tall, its top loop 3 mm inside, a clapper) [pieces.json bell_choker], hanging plumb unless the chest
pushes it out, then resting on it (the lean searched, the least that clears the largest neck and the body). At the back
a hook and bar [pieces.json: hook at the centre back], 8 x 6 mm [mine].

Object: SE_Choker (collection SE_ChokerItem, material SE_Choker, SE_Region 130 band, 131 tab, 132 metal).

  blender.cmd --background reference/game/workbench/santa-enchantress.blend --python-exit-code 1
      --python tools/create_santa_enchantress_choker.py -- [--save]
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
MM = 0.001
SOLE = -0.00676
BAND_Z = float(OPT.get("band-z", SOLE + 1.576))
BAND_H, BAND_T, GAP = 20.0 * MM, 2.5 * MM, 1.5 * MM
BEVEL = 0.8 * MM                # velvet over a stiffener: rounder edges than the gold band
RING_R, RING_WIRE = 5.0 * MM, 1.0 * MM
# How the pendant hangs (garment review, 2026-12-06: through 1.0.0.15 the ring only touched the band's lower edge and
# the link was a rod ending 1.9 mm short of the diamond). Now each part hangs through the one above it: a bail soldered
# under the band's front edge, the ring through the bail, an oval link through the ring, a small bail through the link
# with the diamond's top set in it. Each pair interlocks square to each other, 0.2 mm apart at the least [sizes mine].
BAIL_R, BAIL_WIRE = 2.0 * MM, 0.6 * MM       # small enough to stay off the neck behind the band's front
LINK_ARC, LINK_WIRE = 2.0 * MM, 0.6 * MM
GBAIL_R, GBAIL_WIRE = 1.8 * MM, 0.6 * MM
HANG_GAP = 0.2 * MM
LINK = 14.0 * MM                # from the ring down to the diamond's tip [source: about 23 mm from band to diamond]
GEM_OFF = 2.0 * MM              # the diamond's back off the largest neck and the chest [mine]
GEM_W, GEM_H, GEM_T = 27.0 * MM, 30.0 * MM, 5.0 * MM
CLASP_W, CLASP_H, CLASP_T = 9.0 * MM, 11.0 * MM, 1.2 * MM

nk = np.load(ROOT / "reference/game/workbench/build-sock-hop-scarf/neck.npz")
Z, AZ, CY = nk["Z"], nk["AZ"].astype(float), nk["cy"]
print("OUT neck field z", round(float(Z[0]), 3), round(float(Z[-1]), 3), "azimuth step", float(AZ[1] - AZ[0]), nk["r"].shape)
assert Z[0] <= BAND_Z - BAND_H and Z[-1] >= BAND_Z + BAND_H, f"the neck field covers z {Z[0]:.3f}-{Z[-1]:.3f}"


def neck_field():
    """Largest neck radius over the heads, along each height's convex hull, smoothed above itself: [ia, iz]."""
    env = np.nanmax(nk["r"], axis=0).T.copy()
    for j in range(env.shape[1]):
        col = env[:, j]
        good = ~np.isnan(col)
        env[:, j] = np.interp(np.arange(len(col)), np.flatnonzero(good), col[good], period=len(col))
    rad = np.radians(AZ)
    hull = np.zeros_like(env)
    for j in range(env.shape[1]):
        pts = [(r * math.sin(a), r * math.cos(a)) for r, a in zip(env[:, j], rad)]
        poly = ml.hull2d(pts)
        hull[:, j] = [ml.ray_poly((0.0, 0.0), (math.sin(a), math.cos(a)), poly) for a in rad]
    f = hull.copy()
    for _ in range(16):
        g = f.copy()
        for _ in range(2):
            g = (np.roll(g, 1, 0) + g + np.roll(g, -1, 0)) / 3
        h = g.copy()
        h[:, 1:-1] = (g[:, :-2] + g[:, 1:-1] + g[:, 2:]) / 3
        f = np.maximum(h, hull)
    return f


RF = neck_field()
STEP = float(AZ[1] - AZ[0])


def rad_at(z, a_deg):
    fa = (a_deg % 360.0) / STEP
    ia = int(math.floor(fa))
    ta = fa - ia
    fz = min(max((z - Z[0]) / (Z[1] - Z[0]), 0.0), len(Z) - 1.001)
    iz = int(math.floor(fz))
    tz = fz - iz
    a0, a1 = ia % len(AZ), (ia + 1) % len(AZ)
    return float((RF[a0, iz] * (1 - ta) + RF[a1, iz] * ta) * (1 - tz) + (RF[a0, iz + 1] * (1 - ta) + RF[a1, iz + 1] * ta) * tz)


def cy_at(z):
    return float(np.interp(z, Z, CY))


CY0 = cy_at(BAND_Z)


def at_az(z, a_deg, rho):
    a = math.radians(a_deg)
    return Vector((rho * math.sin(a), CY0 + rho * math.cos(a), z))


def band_line(a):
    """The band's inner face at azimuth a: a straight line from its lower edge to its upper edge that leans with the
    neck, GAP off the largest neck at every height between (a level, upright band stood 12 mm off the throat of a
    smaller neck: the neck leans forward as it rises). Returns (radius at the lower edge, at the upper edge), about
    the neck's own centre at each height."""
    z0, z1 = BAND_Z - BAND_H / 2, BAND_Z + BAND_H / 2
    r0, r1 = rad_at(z0, a) + GAP, rad_at(z1, a) + GAP
    short = max(rad_at(z, a) + GAP - (r0 + (r1 - r0) * (z - z0) / (z1 - z0)) for z in np.linspace(z0, z1, 9))
    return r0 + max(short, 0.0), r1 + max(short, 0.0)


N = 144
lines = np.array([band_line(360.0 * i / N) for i in range(N)])
for _ in range(3):                                         # round the outline a little, never inside the neck
    lines = np.maximum(lines, (np.roll(lines, 1, 0) + lines + np.roll(lines, -1, 0)) / 3)
rhos = lines.mean(axis=1)
h2, t = BAND_H / 2, BAND_T


def at_band(i, d, dz):
    """A point of the band's section: d out from its inner face, dz above its middle."""
    f = (dz + h2) / BAND_H
    a = math.radians(360.0 * i / N)
    rho = lines[i][0] * (1 - f) + lines[i][1] * f + d
    return Vector((rho * math.sin(a), cy_at(BAND_Z + dz) + rho * math.cos(a), BAND_Z + dz))


sec = [(0.0, -h2 + BEVEL), (BEVEL, -h2), (t - BEVEL, -h2), (t, -h2 + BEVEL), (t, h2 - BEVEL), (t - BEVEL, h2),
       (BEVEL, h2), (0.0, h2 - BEVEL)]


def band_at(a_deg, d, dz):
    """at_band at any azimuth (degrees from the front, positive to her left), the band's lines interpolated."""
    fi = (a_deg % 360.0) / 360.0 * N
    i0 = int(math.floor(fi)) % N
    i1, tt = (i0 + 1) % N, fi - math.floor(fi)
    f = (dz + h2) / BAND_H
    l0 = lines[i0] * (1 - tt) + lines[i1] * tt
    a = math.radians(a_deg)
    rho = l0[0] * (1 - f) + l0[1] * f + d
    return Vector((rho * math.sin(a), cy_at(BAND_Z + dz) + rho * math.cos(a), BAND_Z + dz))


# The band is open at the centre back (garment review, 2026-12-15: a closed ring cannot pass over the head): its two
# ends meet with a 1.2 mm gap [mine]; a velvet underlap 15 mm long [reviewer: "about 1.5 cm"] and 0.9 mm thick runs
# on from her left-hand end inside the right-hand end, in the 1.5 mm gap to the neck; a hook sewn on the right-hand end
# crosses the join and catches a bar sewn on the left-hand end (sizes [mine]).
RHO_B = float(rhos[N // 2])
JOIN_GAP, UNDER_L, UNDER_T, UNDER_H = 1.2 * MM, 15.0 * MM, 0.8 * MM, 16.0 * MM


def back_at(s_, d, dz):
    """A band point s_ (m) along the band from the centre back, positive toward her left (the bar's end; the hook's
    on her right)."""
    return band_at(180.0 - math.degrees(s_ / RHO_B), d, dz)


g_deg = math.degrees(JOIN_GAP / 2 / RHO_B)
NB = 288
grid = [[tuple(band_at(180.0 + g_deg + (360.0 - 2 * g_deg) * k / NB, d, dz)) for d, dz in sec] for k in range(NB + 1)]
part = ml.outward(ml.strip_part(grid, 130))
under_sec = [(-0.2 * MM, -UNDER_H / 2), (-0.2 * MM, UNDER_H / 2), (-(0.2 * MM + UNDER_T), UNDER_H / 2),
             (-(0.2 * MM + UNDER_T), -UNDER_H / 2)]
ug = [[tuple(back_at(sv, d, dz)) for d, dz in under_sec] for sv in np.linspace(4.0 * MM, -UNDER_L, 24)]
part.extend(ml.outward(ml.strip_part(ug, 130)))


def solid(vs, fs, o, r, u, n, tag):
    """A small closed solid from local (right, up, out) points, its faces turned outward from its middle."""
    p = ml.Part()
    pts = [o + r * v[0] + u * v[1] + n * v[2] for v in vs]
    cen = sum(pts, Vector()) / len(pts)
    faces = []
    for f in fs:
        q = list(f)
        c_ = sum((pts[i] for i in q), Vector()) / len(q)
        if ml.newell(pts, q).dot(c_ - cen) < 0:
            q.reverse()
        faces.append(tuple(q))
    p.add(pts, faces, [tag] * len(faces))
    return p


TAG_BELL, TAG_CLAP, TAG_RING, TAG_HOOK = 132, 133, 134, 135
TAG_TAB = 131
R, U, Nn = Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, 1, 0))

# ---- the front tab: a velvet strip 6 mm wide folded over the band's lower edge, the ring through its loop -------------
TAB_W, TAB_T, TAB_UP, TAB_LOOP = 4.0 * MM, 0.8 * MM, 7.0 * MM, 2.5 * MM   # 4 mm, not the pieces file's 6: narrower than the 5 mm ring's inside, so the ring's arc clears the loop's sides
RING_R, RING_WIRE = (2.5 + 0.8) * MM, 0.8 * MM
JR_R, JR_W = (2.0 + 1.2) * MM, 1.2 * MM / 2
lo_front = at_band(0, 0.0, -h2)                # the band's inner face at its lower edge, front
hi_front = at_band(0, 0.0, -h2 + TAB_UP)
up_f = (hi_front - lo_front).normalized()
out_f = R.cross(up_f).normalized()
out_f = out_f if out_f.y > 0 else -out_f
tab = ml.Part()
# the tab's path in the body's middle plane: up the band's front, round the lower edge in a loop that holds the ring,
# and up the band's back face (inside, against the neck: the 1.5 mm gap holds it)
path = []
for k in range(6):                             # front face, from TAB_UP down to the edge: on the band's own outer face
    f = 1 - k / 5
    path.append(at_band(0, BAND_T + TAB_T / 2 + 0.1 * MM, -h2 + TAB_UP * f))
loop_c = lo_front + out_f * (BAND_T / 2) - up_f * (TAB_LOOP + TAB_T)
rl = BAND_T / 2 + TAB_T / 2
for k in range(1, 12):                         # round the lower edge, below it, the ring's room
    a = math.pi * k / 12
    path.append(loop_c + out_f * (rl * math.cos(a)) - up_f * ((TAB_LOOP) * math.sin(a)) + up_f * 0.0)
for k in range(6):                             # back face up, on the band's inner face (in the gap to the neck)
    f = k / 5
    path.append(at_band(0, -(TAB_T / 2 + 0.3 * MM), -h2 + TAB_UP * 0.6 * f))
rows = []
for k, p in enumerate(path):
    tg = (path[min(k + 1, len(path) - 1)] - path[max(k - 1, 0)]).normalized()
    nrm = R.cross(tg).normalized()
    rows.append([p + R * (TAB_W / 2 * sx) + nrm * (TAB_T / 2 * sy) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
for k, row in enumerate(rows):
    for v in row:
        tab.verts.append(v)
for k in range(len(rows) - 1):
    for j in range(4):
        a_, b_ = k * 4 + j, k * 4 + (j + 1) % 4
        tab.faces.append((a_, b_, b_ + 4, a_ + 4))
        tab.tags.append(TAG_TAB)
tab.faces.append((3, 2, 1, 0)); tab.tags.append(TAG_TAB)
nlast = (len(rows) - 1) * 4
tab.faces.append((nlast, nlast + 1, nlast + 2, nlast + 3)); tab.tags.append(TAG_TAB)
tab = ml.outward(tab) if hasattr(ml, "outward") else tab
part.extend(tab)
# the ring through the tab's loop, square to the band (its plane the body's middle plane: hanging edge-on to the front
# would hide it; it lies flat to the front, axis along the hang-out direction)
loop_bottom = loop_c - up_f * (TAB_LOOP + TAB_T / 2)
ring_c = Vector((0.0, loop_c.y, loop_c.z - (TAB_LOOP - TAB_T / 2) + RING_WIRE + 1.4 * MM - RING_R))   # its top wire in the loop, clear of it where its arc falls away at the tab's sides
OUTER = [(26.0, 0.0), (25.6, 1.6), (25.0, 2.6), (23.5, 3.6), (21.0, 4.6), (18.0, 5.8), (14.0, 7.6), (10.0, 9.6),
         (6.0, 11.8), (2.0, 13.4), (.5, 14.0)]
RIM = [(-.15, 13.85), (-.35, 13.4), (-.2, 12.95), (.3, 12.8)]
INNER = [(2.0, 12.2), (6.0, 10.6), (10.0, 8.4), (14.0, 6.4), (17.0, 4.9), (19.5, 3.4), (21.0, 2.0), (21.6, 0.0)]
prof = OUTER + RIM + INNER
NS = 28
bell = ml.Part()
ids = []
for (z, r) in prof:
    if r == 0.0:
        ids.append([len(bell.verts)])
        bell.verts.append(Vector((0, 0, z * MM)))
    else:
        row = []
        for k in range(NS):
            a_ = math.tau * k / NS
            row.append(len(bell.verts))
            bell.verts.append(Vector((r * math.cos(a_) * MM, r * math.sin(a_) * MM, z * MM)))
        ids.append(row)
bfaces = []
for A, B in zip(ids, ids[1:]):
    for k in range(NS):
        if len(A) == 1:
            bfaces.append((A[0], B[(k + 1) % NS], B[k]))
        elif len(B) == 1:
            bfaces.append((A[k], A[(k + 1) % NS], B[0]))
        else:
            bfaces.append((A[k], A[(k + 1) % NS], B[(k + 1) % NS], B[k]))
# wound out: the outer surface's normals away from the axis
f0 = bfaces[NS + 3]
p0, p1, p2 = (bell.verts[i] for i in f0[:3])
if (p1 - p0).cross(p2 - p0).dot(Vector((p0.x, p0.y, 0))) < 0:
    bfaces = [tuple(reversed(f)) for f in bfaces]
bell.faces, bell.tags = bfaces, [TAG_BELL] * len(bfaces)
cup_h = OUTER[0][0] * MM
# the clapper: a 6 mm ball inside the mouth, hung on a short wire from the cavity's top
def sphere(part, c, r, tag, nu=8, nv=12):
    base = len(part.verts)
    part.verts.append(c + Vector((0, 0, r)))
    for i_ in range(1, nu):
        for j_ in range(nv):
            th, ph = math.pi * i_ / nu, math.tau * j_ / nv
            part.verts.append(c + Vector((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th))) * r)
    part.verts.append(c + Vector((0, 0, -r)))
    bot = len(part.verts) - 1
    at = lambda i_, j_: base + 1 + (i_ - 1) * nv + j_ % nv   # noqa: E731
    for j_ in range(nv):
        part.faces.append((base, at(1, j_), at(1, j_ + 1)))
        part.tags.append(tag)
        part.faces.append((at(nu - 1, j_ + 1), at(nu - 1, j_), bot))
        part.tags.append(tag)
    for i_ in range(1, nu - 1):
        for j_ in range(nv):
            part.faces.append((at(i_, j_), at(i_ + 1, j_), at(i_ + 1, j_ + 1), at(i_, j_ + 1)))
            part.tags.append(tag)
sphere(bell, Vector((0, 0, 3.6 * MM)), 3.0 * MM, TAG_CLAP)

def torus(part, c, axis, R, w, tag, nu=16, nv=8):
    axis = Vector(axis).normalized()
    e1 = axis.orthogonal().normalized()
    e2 = axis.cross(e1)
    base = len(part.verts)
    for i_ in range(nu):
        th = math.tau * i_ / nu
        radial = e1 * math.cos(th) + e2 * math.sin(th)
        for j_ in range(nv):
            ph = math.tau * j_ / nv
            part.verts.append(c + radial * (R + w * math.cos(ph)) + axis * (w * math.sin(ph)))
    at = lambda i_, j_: base + (i_ % nu) * nv + j_ % nv   # noqa: E731
    for i_ in range(nu):
        for j_ in range(nv):
            part.faces.append((at(i_, j_), at(i_ + 1, j_), at(i_ + 1, j_ + 1), at(i_, j_ + 1)))
            part.tags.append(tag)

# the bell's own top loop (axis n: local y after the lean), on the stem's tip
LC = (1.5 + .6) * MM
WC = .6 * MM
torus(bell, Vector((0, 0, cup_h + LC + WC - .5 * MM)), (0, 1, 0), LC, WC, TAG_RING)   # its wire sunk 0.5 mm into the tip, cast with it (fresh eyes, choker pass 3, 2026-12-15)
top_of_loop = cup_h + LC + WC - .5 * MM + LC     # the loop's top wire centre

rings = ml.Part()
torus(rings, ring_c, Nn, RING_R, RING_WIRE, TAG_RING)                # the ring flat to the front: its wire runs through the tab's loop along x
# Garment review pass 2 (2026-12-15): the bell hung 3.6 mm off her chest and went through it when she bends her head
# (the sneak walk, 21 mm). Without the jump ring the bell's own loop hangs straight on the ring, 6 mm higher, where her
# chest is further back [the reviewer: "shorten the drop by one link"]. jump-ring=1 puts it back.
JUMP_RING = OPT.get("jump-ring", "0") == "1"
WC_S = WC * float(OPT.get("bell-scale", 0.7))
if JUMP_RING:
    jr_c = ring_c - U * (RING_R - (RING_WIRE + JR_W) - 0.1 * MM + JR_R)  # the jump ring through its bottom, square to it
    torus(rings, jr_c, R, JR_R, JR_W, TAG_RING)                          # square to the ring, in the middle plane
    pivot = jr_c - U * (JR_R - (JR_W + WC_S) - 0.1 * MM)
    TURN = Matrix.Identity(4)
else:                                          # the bell's loop through the ring's bottom, square to it
    pivot = ring_c - U * (RING_R - (RING_WIRE + WC_S) - 0.1 * MM)
    TURN = Matrix.Rotation(math.pi / 2, 4, U)
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BV, BF = ml.world_mesh(body, triangles=True)
SKIN = BVHTree.FromPolygons([tuple(v) for v in BV], BF, all_triangles=True)
BELL_CLEAR = float(OPT.get("bell-clear", 3.0)) * MM            # off her chest at rest: the loops (v1, 0.8 mm) took the idle's breathing chest 10 mm into it
best = None
# Garment review, 2026-12-15: hung at the least lean that cleared her chest, the bell touched it at one point of its rim
# (34 degrees); a bell resting on the chest lies with its back along it. So of the leans that clear her chest by
# BELL_CLEAR, the one whose back (the outer profile from its shoulder to the rim, on the side toward her) is most
# evenly off the chest.
# Garment review, 2026-12-15: the skirt's bell (28 mm mouth) could only clear her chest leaning 34 degrees, touching it
# at one point of its rim; hung from the band's front, any bell longer than about 19 mm reaches the chest below the
# neck. At 0.7 (a 20 mm mouth, 18 mm tall) it hangs plumb, 3 mm off her (0.72: 2 degrees, 0.75: 22) [mine].
BELL_S = float(OPT.get("bell-scale", 0.7))
if BELL_S != 1.0:
    bell.verts = [v * BELL_S for v in bell.verts]
    top_of_loop *= BELL_S
back_ids = [row[21] for (z_, r_), row in zip(prof, ids) if len(row) == NS and (z_, r_) in OUTER and z_ <= 18.0]
for deg in range(0, 71, 2):
    lean = Matrix.Rotation(-math.radians(deg), 4, R)
    if (lean @ Vector((0, 0, -1))).y < 0:
        lean = Matrix.Rotation(math.radians(deg), 4, R)
    basis = TURN
    M = Matrix.Translation(pivot) @ lean @ basis @ Matrix.Translation(Vector((0, 0, -top_of_loop)))
    Vw = [M @ v for v in bell.verts]
    tb = BVHTree.FromPolygons(Vw, bell.faces)
    if tb.overlap(SKIN) or min((SKIN.find_nearest(v)[3] or 1) for v in Vw) <= BELL_CLEAR:   # every vertex (every third, v2: the rim met the chest)
        continue
    best = (deg, M)
    break
assert best is not None, "the bell meets her chest at every lean up to 70 degrees"
deg, M = best
bell.verts = [M @ v for v in bell.verts]
part.extend(bell)
part.extend(rings)
print(f"OUT bell leans {deg} deg from plumb to rest clear of her chest")

# ---- the hook and bar at the back [sizes mine] -------------------------------------------------------------------
def sweep(pts, side_of, hw, ht, tag, n=8):
    """A wire along pts: an elliptic section hw (along side_of(k)) by ht, closed at both ends."""
    gridw = []
    for k, p in enumerate(pts):
        tg = (pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]).normalized()
        sv = side_of(k)
        sv = (sv - tg * sv.dot(tg)).normalized()
        nv = tg.cross(sv)
        gridw.append([tuple(p + sv * (hw * math.cos(math.tau * j / n)) + nv * (ht * math.sin(math.tau * j / n)))
                      for j in range(n)])
    return ml.outward(ml.strip_part(gridw, tag))


t_ = BAND_T
S_BAR, D_BAR, BAR_R, BAR_H = 3.0 * MM, t_ + 1.3 * MM, 0.4 * MM, 3.0 * MM
up_at = lambda s_: (back_at(s_, t_, h2) - back_at(s_, t_, -h2)).normalized()   # noqa: E731
along_at = lambda s_: (back_at(s_ + .1 * MM, t_, 0) - back_at(s_ - .1 * MM, t_, 0)).normalized()   # noqa: E731
# the bar: a wire standing 1.3 mm off the left-hand end, its two feet sewn down
RB = D_BAR - (t_ + 0.45 * MM)                                  # the bar's bends: round, wider than its wire
bar_pts = ([back_at(S_BAR, D_BAR - RB + RB * math.sin(th), -BAR_H + RB - RB * math.cos(th)) for th in np.linspace(0, math.pi / 2, 5)]
           + [back_at(S_BAR, D_BAR, dz) for dz in np.linspace(-BAR_H + RB, BAR_H - RB, 6)[1:-1]]
           + [back_at(S_BAR, D_BAR - RB + RB * math.sin(th), BAR_H - RB + RB * math.cos(th)) for th in np.linspace(math.pi / 2, 0, 5)])
part.extend(sweep(bar_pts, lambda k: along_at(S_BAR), BAR_R, BAR_R, TAG_HOOK))
# the hook's plate, sewn on the right-hand end
PL_S0, PL_S1, PL_T, PL_H = -4.5 * MM, -1.2 * MM, 0.4 * MM, 2.5 * MM
pg = [[tuple(back_at(sv, d, dz)) for d, dz in ((t_ + .3 * MM, -PL_H), (t_ + .3 * MM, PL_H), (t_ + .3 * MM + PL_T, PL_H),
                                               (t_ + .3 * MM + PL_T, -PL_H))] for sv in np.linspace(PL_S0, PL_S1, 6)]
part.extend(ml.outward(ml.strip_part(pg, TAG_HOOK)))
# the hook: a flat tongue off the plate, over the join and the bar, curled round the bar's far side and back under it
HK_W, HK_T = 0.75 * MM, 0.22 * MM
RH = D_BAR - (t_ + 0.45 * MM)                                   # the curl's radius: 0.45 mm off the band under the bar
hp = [back_at(sv, t_ + .9 * MM + HK_T, 0.0) for sv in np.linspace(-3.5 * MM, -1.5 * MM, 4)]
hp += [back_at(-0.6 * MM + 0.0 * MM, (t_ + .9 * MM + HK_T + D_BAR + RH) / 2, 0.0)]
hp += [back_at(sv, D_BAR + RH, 0.0) for sv in np.linspace(0.6 * MM, S_BAR, 4)]
for k in range(1, 9):                                           # round the bar's far side
    th = math.pi * k / 8
    hp.append(back_at(S_BAR + RH * math.sin(th), D_BAR + RH * math.cos(th), 0.0))
hp += [back_at(S_BAR - 0.9 * MM, D_BAR - RH, 0.0)]
part.extend(sweep(hp, lambda k: up_at(0.0), HK_W, HK_T, TAG_HOOK))

obj, tris = ml.make_object("SE_Choker", part, "SE_ChokerItem", "SE_Choker", tag_attr="SE_Region", sharp_angle=40)
rig = bpy.data.objects["Armature"]
obj.parent = rig
obj.modifiers.new("Armature", "ARMATURE").object = rig
V, F = ml.world_mesh(obj, triangles=True)
own, _ = ml.crossings({"SE_Choker": (V, F)})
tr = BVHTree.FromPolygons(V, F, all_triangles=True)
worst = 1.0
for v in V:
    if Z[0] <= v.z <= Z[-1] and v.z > BAND_Z - h2 - 1e-4:
        a = math.degrees(math.atan2(v.x, v.y - cy_at(v.z)))
        worst = min(worst, math.hypot(v.x, v.y - cy_at(v.z)) - rad_at(v.z, a))
ring_len = sum((Vector(grid[i][3]) - Vector(grid[i - 1][3])).length for i in range(1, len(grid))) + JOIN_GAP
info = {"triangles": tris, "band_cm": [round(100 * (BAND_Z - h2 - SOLE), 1), round(100 * (BAND_Z + h2 - SOLE), 1)],
        "length_round_mm": round(ring_len / MM), "bell_lean_deg": deg,
        "least_offset_off_largest_neck_mm": round(worst / MM, 2), "self_crossings": own,
        "crossings_with_body": len(tr.overlap(SKIN))}
(ROOT / "projects/santa-enchantress-choker/review").mkdir(parents=True, exist_ok=True)
(ROOT / "projects/santa-enchantress-choker/review/stage3-choker.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
print("OUT choker", info)
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
