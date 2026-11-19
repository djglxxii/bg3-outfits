"""Dorothy clothes v2, stage 3b: high-waisted denim shorts with a button-fly placket, and the lace leg frill.

Redo of v1 (review/stage1-redo-plan.md, approved 2026-11-18). v1 built the garter straps here too; they now
come from create_dorothy_garters.py, and this script doesn't touch them.

From the photo, the turnaround and the craft tile (art/source/reference/):
- high-waisted denim; a waistband 4.4 cm deep, its top under a thin belt (create_dorothy_hardware.py)
- a waistband button under the belt (the turnaround's sixth; the user asked for it 2026-11-18), then five fly
  buttons down a placket whose visible edge is 1.6-1.9 cm to the wearer's left (+x) of centre and ends
  about 2 cm under the last button in a J curve [prelim: photo and craft tile]
- a hem rising toward the outer thigh, with a short inseam
- white eyelet lace gathered all round under the hem. Its bottom is nearly level (z about 0.90), so it shows
  longest on the outer thigh (6.5 cm) and shortest inside (2 cm) [prelim: turnaround column scans]
- no back pockets (back view)

Shorts, as v1: a pelvis tube from the waistband to a hip ring above the crotch (z 1.00), and per leg an
annulus from [half the hip ring + the crotch seam] down to the hem. The waistband's top row is the waist's
convex hull + 3.5 mm. The crotch seam follows the midline + 5 mm across a narrow slab (it bridges the cleft)
and is pinned. Everything else relaxes as a taut membrane along fixed rays (a radial height field), against
the body at 5 mm, so the denim bridges the small of the back, the navel and the cleft. Turned edges at the
waist and the hems. Heights come from HUM_F landmarks (natural waist 1.22-1.24, crotch about 0.95), not the
turnaround's scale.

New in v2:
- density: 96 columns round the waist, 22 rows, 8 leg rows, crotch-seam points every 10 mm (quads of about
  8 mm at the hip crease and seat; plan §4.7)
- left first: the left half's faces, then the right half's as mirrors with reversed winding, face for face
  (uvlib.mirror_uvs); the placket (unique UVs) comes last
- the placket: a denim strip on the front, tapered from 0.5 mm at the fold (-x) to 1.2 mm at the visible edge
- the frill: two columns per hem column, a gather about every 25 mm, a length per angle, and nowhere nearer the
  skin than FRILL_MIN_N where the garter strap passes under it (2.5 mm elsewhere)

Layers off the skin (mm): garter strap 1.5 + 0.8 < frill >= 3.4 < hem facing ~5 < shorts 5 (hem 6.5).

Folds (references/folds.md): v4 (2026-11-19) keeps the shell plain, the 1.0.0.5 one at 8,168 tris
(MESH_FOLDS = False), and puts every fold in the normal map (texture_dorothy_outfit.py TEX_FOLDS, SHORTS_DRAG,
SHORTS_WRINKLES), as on the user's model, Skirbie's Dolphin Shorts. v3's modelled folds (curves from
foldlib.body_field traced 30 mm apart, rings refined under them, the shell moved by the fold relief FOLD;
12,904 tris) read as contour lines in game. The frill gathers in flutes in and out of its mean surface,
0.5-4.4 mm (FRILL_FLUTE).

Objects (DOR_Garment): DOR_Shorts (Cloth_Primary), DOR_ShortsLace (Cloth_Secondary). Region tags
(DOR_Region): shorts waistband 1, seat and front 2, legs 3, waist facing 4, hem facings 5, placket 6;
frill hidden top 1, frill 2. The v1 pieces move to the hidden DOR_Garment_v1 collection as v1_*.

  blender.cmd --background reference/game/workbench/dorothy.blend --python-exit-code 1
      --python tools/create_dorothy_shorts.py -- [--save]
"""
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import foldlib as fl  # noqa: E402
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
MM = 0.001
T0 = time.time()

# --- shorts ---------------------------------------------------------------------------------------
Z_HIP = 1.000            # hip ring: the pelvis tube ends here, above the crotch (~0.95) [v1]
NH = 48                  # columns on each half of the pelvis, front centre .. back centre (7 mm at the waist)
C2 = 2 * NH
WB_MM = (0.0, 4.0, 9.0, 18.0, 30.0, 44.0)   # waistband rows under its top (mm); its seam at 44 mm, the depth
                                            # the waistband button needs under the belt and buckle [mine, 2026-11-18;
                                            # the turnaround's loops reach about 20 mm under the belt]
BODY_ROWS = 16           # waistband seam .. hip ring, rows of about 12 mm
LEG_ROWS = 8
HEM_EVEN = 25            # smoothing rounds for the hem's angular steps (below) [mine]
HEM_ARC = 0.6            # how far the hem's angles follow the top ring's arc length (below) [mine]
SEAM_SPACING = 10 * MM
WAIST_OFF = 3.5 * MM     # the waistband's top is snug [v1]
BAND_OFF = 4.0 * MM
OFF = 5.0 * MM
INIT_OFF = 15 * MM
ITERS = 900              # v1 ran 300 on a mesh 1.7x coarser: the membrane needs ~density^2 more steps to bridge
LEG_ITERS = 300          # the legs' inner rows, in full 3D (below)
LAM = 0.5
CENTRE_GAP = 1.5 * MM    # each leg's fabric stays this far off the midline [v1]
HEM_MAX = 9.0 * MM       # the hem hugs the thigh under the buttock [v1]
HEM_OFF = 6.5 * MM       # room under the hem for the turned edge, the frill's top and the garter strap [v1]
SEAM_C = Vector((0.0, -0.02, Z_HIP))
TURN_THICK, TURN_DEPTH, TURN_ROUND = 1.5 * MM, 8 * MM, 0.6 * MM
REGION = dict(band=1, body=2, leg=3, waist_facing=4, hem_facing=5, placket=6)
# Folds (below). spacing and depth: broad denim folds, ~30 mm apart and 5 mm ridge to valley where compression
# is full; compression seeds a fold at 0.10, ends it under 0.065 and reaches full depth at 0.15 (on the shell:
# median 0.008, p90 0.147, p99 0.197). Valleys sink 0.3 of the depth, ridges rise 0.7. No folds within 12 mm of the
# waistband seam, the hems or the placket [all mine, 2026-11-19; for review].
FOLD = dict(spacing=30 * MM, depth=5.0 * MM, seed=0.10, stop=0.065, full=0.15, bias=0.3, margin=12 * MM)
# Off since 2026-11-19 (v4): in game the modelled folds read as contour lines under the seat and at the hip crease
# (the user: "the shorts still have an odd look"). Skirbie's Dolphin Shorts, the user's model, are a plain shell
# with every crease in the normal map (docs/third-party-mod-study.md, "Soft cloth folds"), so the shorts are the
# 1.0.0.5 shell again and their folds are texture_dorothy_outfit.py's. The code stays for garments whose folds
# change the outline (references/folds.md).
MESH_FOLDS = False


def z_top(psi):
    """Waistband top: 1.225 at the front (psi 180), 1.235 at the back (psi 0). The front is 1 cm over v1's, so
    the belt's centre (3.5 mm + half its 13.5 mm under the top) lands at 1.215 [prelim]."""
    return 1.230 + 0.005 * math.cos(psi)


def periodic(keys):
    """A closed Catmull-Rom curve through values every 360/len(keys) degrees round a leg: 0 back, 90 outer,
    180 front, 270 inner."""
    n = len(keys)

    def f(phi):
        u = (phi % math.tau) / (math.tau / n)
        i, t = int(u) % n, u - int(u)
        p0, p1, p2, p3 = (keys[(i + k) % n] for k in (-1, 0, 1, 2))
        return 0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                      + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3)
    return f


# Hem heights every 45 degrees from the back: under the gluteal fold at the back, highest on the outer
# thigh, and a 2 cm inseam under the crotch seam [v1, the outer side raised 5 mm from the turnaround's side
# and front views; prelim].
HEM_KEYS = (0.920, 0.945, 0.970, 0.958, 0.944, 0.932, 0.920, 0.918)
z_hem = periodic(HEM_KEYS)

# --- placket --------------------------------------------------------------------------------------
# Buttons at x = 0 from 1.1935 (the waistband button) to 1.036 (create_dorothy_hardware.py). The strip runs from under the belt's
# centre (its top hidden) to 20 mm under the last button. x0 is the fold, 2 mm past the buttons' rims; x1 the
# visible stitched edge, whose lower corner rounds toward the centre (the J).
PLACKET = dict(top=1.2145, bottom=1.016, x0=-10.5 * MM, x1=18.0 * MM, t0=0.5 * MM, t1=1.2 * MM,
               lift=0.25 * MM, r_j=13 * MM, across=7, step=5 * MM)

# --- frill ----------------------------------------------------------------------------------------
FRILL_KEYS = (25, 50, 65, 55, 37, 25, 20, 20)    # mm showing under the hem, every 45 deg from the back [prelim]
frill_len = periodic([k * MM for k in FRILL_KEYS])
FRILL_UP = 6 * MM          # the hidden top runs this far up inside the hem
FRILL_PAST = 4 * MM        # the first visible ring, past the hem along the shell
FRILL_FACING_GAP = 1.5 * MM   # under the facing along the shell normal; the facing quads sit ~0.2 mm lower
FRILL_MIN_N = 3.4 * MM     # over the garter strap, whose top is 2.3 mm off the skin (create_dorothy_garters.py)
FRILL_MIN_FREE = 2.5 * MM  # elsewhere [v1]
GARTER_PHI = math.radians(170)               # create_dorothy_garters.py PHI; the strap is 14 mm wide (+-5 deg)
FRILL_ROWS = (0.25, 0.5, 0.75, 1.0)            # of the length under the first visible ring
# Flutes, in and out of the frill's mean surface: the edge ring, then the rows. A gathered strip with ~1.3x the
# hem's length in flutes every P = 25 mm has an amplitude of about P/pi * sqrt(1.3 - 1) = 4.4 mm (arc length of
# a sine ~ 1 + (pi A / P)^2); the gathers start tight under the hem and open toward the bottom [the 4.4 from
# that physics, the taper mine, 2026-11-19]. Up to 1.0.0.5 the frill bulged outward only, up to 3 mm.
FRILL_FLUTE = (0.5 * MM, 1.4 * MM, 2.4 * MM, 3.4 * MM, 4.4 * MM)
FRILL_FLUTE_VARY = 0.2     # flutes vary +-20 % in amplitude round the leg, smoothly [mine]
FRILL_FLARE = 3.5 * MM     # the bottom stands this much further off than the edge ring [mine]
FRILL_WAVE = 25 * MM       # a gather about every 2.5 cm (plan §4.7)
FRILL_CLAMP = 2.5 * MM     # nearest the midline [v1]

body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
rig = bpy.data.objects["Armature"]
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


archived = [n for n in ("DOR_Shorts", "DOR_ShortsLace") if archive_v1(n)]


def joint(name):
    return rig.matrix_world @ rig.data.bones[name].head_local


def ldir(phi, side):
    """Around a leg: 0 back, 90 outer, 180 front, 270 inner."""
    return Vector((side * math.sin(phi), -math.cos(phi), 0.0))


def leg_axis(z, side):
    sfx = "_L" if side > 0 else "_R"
    hip, knee = joint("Hip" + sfx), joint("Knee" + sfx)
    c = hip.lerp(knee, (hip.z - z) / (hip.z - knee.z))
    c.z = z
    return c


def skin(origin, d, maxd=0.4):
    hit = bvh.ray_cast(origin, d, maxd)
    if hit[0] is None:
        raise RuntimeError(f"no skin from {tuple(round(c, 3) for c in origin)} toward {tuple(round(c, 2) for c in d)}")
    return hit[0], hit[3]


_axes = {}


def pelvis_axis(z):
    key = round(z, 3)
    if key not in _axes:
        _axes[key] = SECTIONS.axis(key, xlim=0.24)
    return Vector((0.0, _axes[key].y, z))


def seam_profile():
    """Crotch seam on the midline (x=0), front at the hip ring, under the crotch, back to the hip ring. Rays
    from SEAM_C; across the cleft at the back and the mons at the front the farthest hit over a narrow slab
    of parallel rays bridges the hollow; under the crotch only the midline counts [v1]."""
    thetas = np.linspace(0.0, math.pi, 181)
    radii = []
    for th in thetas:
        d = Vector((0.0, math.cos(th), -math.sin(th)))
        wf = 0.025 * max(0.0, 1 - th / math.radians(70))
        wb = 0.035 * min(1.0, max(0.0, (th - math.radians(110)) / math.radians(40)))
        w = max(wf, wb)
        offsets = [0.0] + [s * k for k in (0.006, 0.012, 0.018, 0.025, 0.035) if k <= w + 1e-9 for s in (1, -1)]
        best = 0.0
        for x in offsets:
            hit = bvh.ray_cast(SEAM_C + Vector((x, 0.0, 0.0)), d, 0.4)
            if hit[0] is not None:
                best = max(best, hit[3])
        radii.append(best)
    r = np.array(radii)
    k = 9
    smooth = np.convolve(np.pad(r, k // 2, mode="edge"), np.ones(k) / k, mode="valid")
    r = np.maximum(r, smooth)
    pts = [SEAM_C + Vector((0.0, math.cos(th), -math.sin(th))) * (rr + OFF) for th, rr in zip(thetas, r)]
    out = ml.resample(pts, max(4, round(sum((b - a).length for a, b in zip(pts, pts[1:])) / SEAM_SPACING)))
    for p in out:
        p.x = 0.0
    return out


# =============================================================================== shorts topology
verts = []
MIR = {}     # vertex -> its mirror vertex (centre vertices map to themselves)


def add(p):
    verts.append(Vector(p))
    return len(verts) - 1


R = len(WB_MM) + BODY_ROWS


def even_psis():
    """Column angles round the pelvis axis, c=0 front centre, NH back centre, left (+x) between, the right
    mirrored: evenly spaced along the hip ring's hull. Equal angles crowd the columns to 7 mm at the front and
    back of the wide pelvis and leave 14.6 mm at the sides (and on the thigh's front-outer hem)."""
    a = pelvis_axis(Z_HIP)
    hull = ml.hull2d(SECTIONS.section(Z_HIP, xlim=0.24)[:, :2])
    fine = np.linspace(math.pi, 0.0, 721)
    pts = []
    for psi in fine:
        d = ml.pdir(psi)
        t = ml.ray_poly((a.x, a.y), (d.x, d.y), hull)
        pts.append((a.x + d.x * t, a.y + d.y * t))
    cum = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(np.array(pts), axis=0).T))])
    left_half = np.interp(np.linspace(0.0, cum[-1], NH + 1), cum, fine)
    return [float(left_half[c]) if c <= NH else -float(left_half[C2 - c]) for c in range(C2)]


psis = even_psis()
pelvis = [[None] * C2 for _ in range(R)]


def row_z(r, psi):
    zt = z_top(psi)
    if r < len(WB_MM):
        return zt - WB_MM[r] * MM
    zs = zt - WB_MM[-1] * MM
    return zs + (Z_HIP - zs) * (r - len(WB_MM) + 1) / BODY_ROWS


# Waistband top: the waist's convex hull (bridging the spine groove) + WAIST_OFF.
a0 = pelvis_axis(1.225)
hits = [skin(Vector((0.0, a0.y, z_top(p))), ml.pdir(p))[0] for p in psis]
waist_hull = ml.hull2d([(h.x, h.y) for h in hits])
for c, psi in enumerate(psis):
    d = ml.pdir(psi)
    t = ml.ray_poly((0.0, a0.y), (d.x, d.y), waist_hull) + WAIST_OFF
    pelvis[0][c] = add(Vector((d.x * t, a0.y + d.y * t, z_top(psi))))

seam = seam_profile()
S = [add(p) for p in seam]                                 # front .. back
for s in S:
    MIR[s] = s

for r in range(1, R):
    for c, psi in enumerate(psis):
        if r == R - 1 and c in (0, NH):
            pelvis[r][c] = S[0] if c == 0 else S[-1]
            continue
        d = ml.pdir(psi)
        pelvis[r][c] = add(skin(pelvis_axis(row_z(r, psi)), d)[0] + d * INIT_OFF)
for r in range(R):
    for c in range(C2):
        MIR[pelvis[r][c]] = pelvis[r][(C2 - c) % C2]

legs = {}
for side in (1, -1):
    half = list(range(0, NH + 1)) if side > 0 else [0] + list(range(C2 - 1, NH - 1, -1))
    top = [pelvis[R - 1][c] for c in half] + S[-2:0:-1]   # front, round the outside, back, seam to front
    A = leg_axis(0.95, side)
    phis = np.unwrap([math.atan2(side * (verts[v].x - A.x), -(verts[v].y - A.y)) for v in top])
    # Where the hip ring meets the crotch seam (the back of the cleft and the front) the seam's first points
    # drop nearly straight down, so their angles round the leg almost repeat (at the front they even reverse)
    # and the hem bunched there: the turned edge and the frill folded over. So the hem's angles blend toward
    # the top ring's arc length (HEM_ARC), and the steps between them are smoothed (cyclically, keeping their
    # sum, one turn). The columns slant a little at those corners.
    turn = math.tau if phis[-1] > phis[0] else -math.tau
    ring = [verts[v] for v in top]
    cum = np.cumsum([0.0] + [(ring[(j + 1) % len(ring)] - ring[j]).length for j in range(len(ring))])
    phis = (1 - HEM_ARC) * phis + HEM_ARC * (phis[0] + turn * cum[:-1] / cum[-1])
    steps = np.append(np.diff(phis), phis[0] + turn - phis[-1])
    for _ in range(HEM_EVEN):
        steps = steps + 0.5 * (0.5 * (np.roll(steps, 1) + np.roll(steps, -1)) - steps)
    phis = phis[0] + np.concatenate([[0.0], np.cumsum(steps[:-1])])
    hem = []
    for phi in phis:
        z = z_hem(phi)
        d = ldir(phi, side)
        hem.append(add(skin(leg_axis(z, side), d, 0.3)[0] + d * OFF))
    rows = [top]
    for i in range(1, LEG_ROWS):
        row = []
        for j in range(len(top)):
            p = verts[top[j]].lerp(verts[hem[j]], i / LEG_ROWS)
            a = leg_axis(p.z, side)
            d = p - a
            d.z = 0.0
            dist = d.length
            d.normalize()
            hit = bvh.ray_cast(a, d, 0.3)
            if hit[0] is not None and dist < hit[3] + OFF:
                p = hit[0] + d * OFF
            row.append(add(p))
        rows.append(row)
    rows.append(hem)
    legs[side] = rows
for i in range(1, LEG_ROWS + 1):
    for vl, vr in zip(legs[1][i], legs[-1][i]):
        MIR[vl], MIR[vr] = vr, vl

# The left half's shell faces with their region tags; the right half mirrors them face for face.
n_leg = len(legs[1][0])


def shell_faces():
    left, left_tags = [], []
    for r in range(R - 1):
        for c in range(NH):
            left.append((pelvis[r][c], pelvis[r][c + 1], pelvis[r + 1][c + 1], pelvis[r + 1][c]))
            left_tags.append(REGION["band"] if r < len(WB_MM) - 1 else REGION["body"])
    for i in range(LEG_ROWS):
        for j in range(n_leg):
            j1 = (j + 1) % n_leg
            rows = legs[1]
            left.append((rows[i][j], rows[i][j1], rows[i + 1][j1], rows[i + 1][j]))
            left_tags.append(REGION["leg"])
    return left, left_tags


left, left_tags = shell_faces()


def mirrored(faces):
    return [tuple(reversed([MIR[i] for i in f])) for f in faces]


shell = left + mirrored(left)

# =============================================================================== relaxation
# Each free vertex moves only along its own ray out from the pelvis axis (pelvis rows) or its leg's axis
# (leg rows), at a fixed height: the fit is a radial height field, so rows can't fold or slide, and the
# radial part of the umbrella tension still bridges hollows [v1].
nv = len(verts)
fixed = np.zeros(nv, bool)
xlock = np.zeros(nv, bool)
hemv = np.zeros(nv, bool)
sidev = np.zeros(nv, int)
target = np.full(nv, OFF)
AX = np.zeros((nv, 3))
fixed[[pelvis[0][c] for c in range(C2)]] = True
fixed[S] = True
xlock[S] = True
for r in range(R):
    for c in range(C2):
        v = pelvis[r][c]
        AX[v] = tuple(pelvis_axis(verts[v].z))
        if 1 <= r < len(WB_MM):
            target[v] = BAND_OFF
        if c in (0, NH):
            xlock[v] = True
        else:
            sidev[v] = 1 if c < NH else -1
for side, rows in legs.items():
    hemv[rows[-1]] = True
    # Within the facing's depth (and 2 mm more) the leg stands off as the hem does, so the facing, TURN_THICK
    # inside, stays 5 mm off the skin: the frill's hidden top (>= FRILL_MIN_N, over the garter strap) needs 1 mm
    # under it. Then back to OFF over 8 mm. By distance up the column: the rows are 2.5-10 mm apart.
    for j in range(n_leg):
        length = (verts[rows[0][j]] - verts[rows[-1][j]]).length
        for i in range(1, LEG_ROWS + 1):
            up = (LEG_ROWS - i) / LEG_ROWS * length
            f = min(1.0, max(0.0, (up - TURN_DEPTH - 2 * MM) / (8 * MM)))
            target[rows[i][j]] = HEM_OFF + (OFF - HEM_OFF) * f
    for row in rows[1:]:
        for v in row:
            AX[v] = tuple(leg_axis(verts[v].z, side))
            sidev[v] = side
P = np.array([tuple(v) for v in verts])
H = P - AX
H[:, 2] = 0.0
H[xlock, 0] = 0.0
RAD = np.linalg.norm(H, axis=1)
U = H / np.maximum(RAD, 1e-9)[:, None]
RMAX = np.full(nv, np.inf)
for v in range(nv):     # rays heading for the midline stop CENTRE_GAP short of it
    if sidev[v] and sidev[v] * U[v, 0] < -1e-6:
        RMAX[v] = (sidev[v] * AX[v, 0] - CENTRE_GAP) / (-sidev[v] * U[v, 0])
RAD = np.minimum(RAD, RMAX)
movable = np.flatnonzero(~fixed)
P[movable] = AX[movable] + U[movable] * RAD[movable, None]

edges = set()
for f in shell:
    for a, b in zip(f, f[1:] + f[:1]):
        edges.add((min(a, b), max(a, b)))
E = np.array(sorted(edges))
deg = np.bincount(E.ravel(), minlength=nv).astype(float)


def radial_step(i, amount, nrm):
    """Radius change that moves vertex i by `amount` along the skin normal, bounded per step: v1's 20 mm let a
    ray nearly tangent to the skin (under the crotch) jump 5x the deficit and crumple the denser rows."""
    return min(0.003, amount / max(0.2, Vector(U[i]).dot(nrm)))


for it in range(ITERS):
    avg = np.zeros_like(P)
    np.add.at(avg, E[:, 0], P[E[:, 1]])
    np.add.at(avg, E[:, 1], P[E[:, 0]])
    avg /= deg[:, None]
    RAD[movable] += LAM * np.einsum("ij,ij->i", avg[movable] - P[movable], U[movable])
    np.minimum(RAD, RMAX, out=RAD)
    for i in movable:
        p = Vector(AX[i] + U[i] * RAD[i])
        loc, nrm, _, _ = bvh.find_nearest(p)
        dd = (p - loc).dot(nrm)
        if dd < target[i]:
            RAD[i] = min(RMAX[i], RAD[i] + radial_step(i, target[i] - dd, nrm))
        elif hemv[i] and dd > HEM_MAX:
            RAD[i] -= radial_step(i, dd - HEM_MAX, nrm)
    P[movable] = AX[movable] + U[movable] * RAD[movable, None]
verts = [Vector(p) for p in P]

# Second pass, the legs' inner rows in full 3D. Under the crotch the annulus faces down and in, and the leg
# axis's horizontal rays run nearly along the skin there: vertices on them can't keep their offset without
# crowding to the midline. Between the fixed hip ring and seam and the hem (still on its rays), each inner
# row vertex moves to its neighbours' centroid and out along the skin normal to its target.
free3d = [v for side in legs for row in legs[side][1:-1] for v in row]
is3d = np.zeros(nv, bool)
is3d[free3d] = True
nbrs = [set() for _ in range(nv)]
for a, b in E:
    nbrs[a].add(b)
    nbrs[b].add(a)
for it in range(LEG_ITERS):
    moved = {}
    for i in free3d:
        c = sum((verts[j] for j in nbrs[i]), Vector()) / len(nbrs[i])
        p = verts[i].lerp(c, LAM)
        loc, nrm, _, _ = bvh.find_nearest(p)
        dd = (p - loc).dot(nrm)
        if dd < target[i]:
            p += nrm * (target[i] - dd)
        if sidev[i] * p.x < CENTRE_GAP:
            p.x = sidev[i] * CENTRE_GAP
        moved[i] = p
    for i, p in moved.items():
        verts[i] = p
print(f"OUT relaxed {ITERS} + {LEG_ITERS} steps in {time.time() - T0:.0f} s")


def under_shorts(p):
    """True if the body point lies between the waistband edge and the hems."""
    x, y, z = p
    if z > z_top(math.atan2(x, -(y - pelvis_axis(1.225).y))) - 3 * MM:
        return False
    if z < Z_HIP:
        side = 1 if x >= 0 else -1
        a = leg_axis(z, side)
        if z < z_hem(math.atan2(side * (x - a.x), -(y - a.y))) + 2 * MM:
            return False
    return True


# Body points showing between shorts vertices: push those faces out. A body point is only tested against
# faces on its own side of the midline [v1].
covered = [p for p in BVN[(BVN[:, 2] > 0.90) & (BVN[:, 2] < 1.24) & (np.abs(BVN[:, 0]) < 0.24)] if under_shorts(p)]
face_side = [int(np.sign(round(sum(verts[i].x for i in f) / len(f), 4))) for f in shell]
poke_rounds = []
for _ in range(8):
    trees = {}
    for s in (1, -1):
        keep = [k for k, fs in enumerate(face_side) if fs != -s]
        trees[s] = (ml.tree_any(verts, [shell[k] for k in keep]), keep)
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
        nrm = bvh.find_nearest(verts[vi])[1]
        if is3d[vi]:
            verts[vi] = verts[vi] + nrm * amount
            continue
        RAD[vi] = min(RMAX[vi], RAD[vi] + radial_step(vi, amount, nrm))
        verts[vi] = Vector(AX[vi] + U[vi] * RAD[vi])

# Untangle. Where the leg annulus bridges the gluteal cleft its vertices stop CENTRE_GAP short of the
# midline, nearly in one plane, and a face there can fold over (one per side at this density; v1's coarser
# rows didn't). A folded face's normal disagrees with the vertex normals around it; its free vertices move to
# their neighbours' centroid (off their rays: this runs after the radial fit) until none is left.
fold_rounds = []
for _ in range(30):
    fn = [ml.newell(verts, f).normalized() for f in shell]
    vn = [Vector() for _ in verts]
    for f, n in zip(shell, fn):
        for i in f:
            vn[i] += n
    folded = [k for k, f in enumerate(shell) if fn[k].dot(sum((vn[i] for i in f), Vector()).normalized()) < 0.3]
    fold_rounds.append(len(folded))
    if not folded:
        break
    for i in {i for k in folded for i in shell[k]}:
        if fixed[i]:
            continue
        p = sum((verts[j] for j in nbrs[i]), Vector()) / len(nbrs[i])
        if sidev[i] and sidev[i] * p.x < CENTRE_GAP:
            p.x = sidev[i] * CENTRE_GAP
        verts[i] = p
assert not folded, f"{len(folded)} shell faces still folded after untangling"

# =============================================================================== folds
# Where the denim bunches as the legs bend (the user, 2026-11-19: "fabric creases around joints"). foldlib's
# body field (compression over its weighted pose set, both sides) gives fold curves on the relaxed shell's left
# half, evenly spaced along the ridge direction; the right half mirrors them. Rings near the curves are refined
# (one between each pair, Catmull-Rom along the columns, then back off the skin to the target), so the folds
# have vertices to bend on. Each shell vertex then moves along the shell normal by its fold height: soft ridges
# on the curves, sharp creases between. The folds fade out at the waistband seam, the hems and round the
# placket, which stay flat (stiff, doubled cloth). Finer creases go in the normal map (stage 6).
WSEAM = len(WB_MM) - 1
field = fl.body_field(body, rig) if MESH_FOLDS else None
fold_sample = lambda p, n: field.sample(p, n, side=1)
edge_pts = [verts[pelvis[WSEAM][c]] for c in range(C2)] + [verts[v] for s in legs for v in legs[s][-1]]
edge_kd = KDTree(len(edge_pts))
for k, q in enumerate(edge_pts):
    edge_kd.insert(q, k)
edge_kd.balance()
z_seam = min(p.z for p in edge_pts[:C2])


def placket_gap(p):
    """Distance outside the placket's rectangle on the front (0 inside)."""
    if p.y < 0:
        return math.inf
    pk = PLACKET
    return math.hypot(max(pk["x0"] - p.x, 0.0, p.x - pk["x1"]), max(pk["bottom"] - p.z, 0.0, p.z - pk["top"]))


def fold_room(p):
    return min(edge_kd.find(p)[2], placket_gap(p))


def fold_allowed(p):
    return p.x >= 0.0 and p.z < z_seam and fold_room(p) >= FOLD["margin"]


fold_tree = BVHTree.FromPolygons(verts, shell)
curves = fl.trace(fold_tree, fold_sample, [verts[v] for f in shell for v in f if verts[v].x > 2 * MM],
                  FOLD["spacing"], FOLD["seed"], FOLD["stop"], allowed=fold_allowed) if MESH_FOLDS else []
all_curves = curves + fl.mirror_curves(curves)
curve_pts = [q for cv in all_curves for q, _ in cv]
curve_kd = KDTree(max(1, len(curve_pts)))
for k, q in enumerate(curve_pts):
    curve_kd.insert(q, k)
curve_kd.balance()
near_fold = ((lambda p: curve_kd.find(p)[2] < 0.75 * FOLD["spacing"] + 6 * MM) if curve_pts else (lambda p: False))


def column_mid(col, k):
    """Catmull-Rom midpoint between vertices col[k] and col[k + 1] of a column (ends reflected)."""
    P = [verts[i] for i in col]
    p0 = P[k - 1] if k > 0 else 2 * P[k] - P[k + 1]
    p3 = P[k + 2] if k + 2 < len(P) else 2 * P[k + 1] - P[k]
    return (P[k] + P[k + 1]) * (9 / 16) - (p0 + p3) * (1 / 16)


def settle(p, tgt, side):
    """Back off the skin to tgt; centre vertices stay on the midline, the others CENTRE_GAP off it."""
    loc, nrm, _, _ = bvh.find_nearest(p)
    dd = (p - loc).dot(nrm)
    if dd < tgt:
        p = p + nrm * (tgt - dd)
    if side == 0:
        p.x = 0.0
    elif side * p.x < CENTRE_GAP:
        p.x = side * CENTRE_GAP
    return p


refined = dict(pelvis=0, leg=0)
new_pelvis = []
for r in range(R):
    new_pelvis.append(pelvis[r])
    if WSEAM <= r < R - 1 and any(near_fold(verts[pelvis[rr][c]]) for rr in (r, r + 1) for c in range(C2)):
        ring = []
        for c in range(C2):
            side = 0 if c in (0, NH) else (1 if c < NH else -1)
            ring.append(add(settle(column_mid([pelvis[rr][c] for rr in range(R)], r), OFF, side)))
        for c in range(C2):
            MIR[ring[c]] = ring[(C2 - c) % C2]
        new_pelvis.append(ring)
        refined["pelvis"] += 1
pelvis, R = new_pelvis, len(new_pelvis)
leg_split = [any(near_fold(verts[v]) for v in legs[1][i] + legs[1][i + 1]) for i in range(LEG_ROWS)]
for side in (1, -1):
    rows, new_rows = legs[side], []
    for i in range(LEG_ROWS + 1):
        new_rows.append(rows[i])
        if i < LEG_ROWS and leg_split[i]:
            new_rows.append([add(settle(column_mid([row[j] for row in rows], i),
                                        0.5 * (target[rows[i][j]] + target[rows[i + 1][j]]), side))
                             for j in range(n_leg)])
    legs[side] = new_rows
refined["leg"] = sum(leg_split)
LEG_ROWS = len(legs[1]) - 1
for i in range(LEG_ROWS + 1):
    for vl, vr in zip(legs[1][i], legs[-1][i]):
        MIR[vl], MIR[vr] = vr, vl
left, left_tags = shell_faces()
shell = left + mirrored(left)

# Fold heights on the left half (by construction: pelvis columns 0..NH and the left leg), copied to the mirrors.
shell_vs = sorted({i for f in shell for i in f})
fold_n = {i: Vector() for i in shell_vs}
for f in shell:
    fn = ml.newell(verts, f)
    for i in f:
        fold_n[i] += fn
left_vs = sorted({pelvis[r][c] for r in range(R) for c in range(NH + 1)} | {v for row in legs[1] for v in row})
band_vs = {pelvis[r][c] for r in range(WSEAM + 1) for c in range(C2)}
heights, _, _ = fl.relief([verts[v] for v in left_vs], all_curves, FOLD["spacing"], FOLD["depth"],
                          lambda c: fl.smoothstep(FOLD["stop"], FOLD["full"], c), bias=FOLD["bias"])
fold_h = {}
for v, h in zip(left_vs, heights):
    fold_h[v] = 0.0 if v in band_vs else h * fl.smoothstep(0.0, FOLD["margin"], fold_room(verts[v]))
for v in shell_vs:
    if v not in fold_h:
        fold_h[v] = fold_h[MIR[v]]
centre_vs = {pelvis[r][c] for r in range(R) for c in (0, NH)} | set(S)
for v in shell_vs:
    p = verts[v] + fold_n[v].normalized() * fold_h[v]
    if v in centre_vs:
        p.x = 0.0
    verts[v] = p
fn = [ml.newell(verts, f).normalized() for f in shell]
vn = {i: Vector() for i in shell_vs}
for f, n in zip(shell, fn):
    for i in f:
        vn[i] += n
fold_folded = [k for k, f in enumerate(shell) if fn[k].dot(sum((vn[i] for i in f), Vector()).normalized()) < 0.3]
assert not fold_folded, f"{len(fold_folded)} shell faces fold over after the fold relief"
nv_shell = len(verts)
fold_info = dict(mesh_folds=MESH_FOLDS, curves=len(curves), lengths_mm=[round(sum((b[0] - a[0]).length for a, b in zip(cv, cv[1:])) * 1000)
                                                 for cv in curves],
                 h_mm=(round(min(fold_h.values()) * 1000, 2), round(max(fold_h.values()) * 1000, 2)), **refined)

# =============================================================================== turned edges
# Outward normals of the shorts' own surface: the turn-ins are offset along these, not the body's (at the
# inner hem the nearest skin is often the underside of the crotch) [v1].
vnorm = [Vector() for _ in verts]
for f in shell:
    fn = ml.newell(verts, f)
    for i in f:
        vnorm[i] += fn
vnorm = [n.normalized() for n in vnorm]


def walk(column, depth):
    """Point and interpolated surface normal at arc length `depth` along a polyline of vertex indices
    (clamped to half its length)."""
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


def turn_rings(edge, columns):
    """Rounded edge ring and an inner facing ring TURN_DEPTH back along each column, TURN_THICK inside."""
    rounding, inner = [], []
    for e, col in zip(edge, columns):
        p = verts[e]
        nrm = vnorm[e]
        along = (verts[col[1]] - p).normalized()
        q = p - nrm * (TURN_THICK / 2) - along * TURN_ROUND
        w, wn = walk(col, TURN_DEPTH)
        w = w - wn * TURN_THICK
        if xlock[e]:
            q.x = w.x = 0.0
        rounding.append(add(q))
        inner.append(add(w))
    return rounding, inner


wr, wi = turn_rings([pelvis[0][c] for c in range(C2)], [[pelvis[r][c] for r in range(R)] for c in range(C2)])
for c in range(C2):
    MIR[wr[c]], MIR[wi[c]] = wr[(C2 - c) % C2], wi[(C2 - c) % C2]
for c in range(NH):      # inner -> rounding -> row 0, the same winding as the tube below
    left.append((wi[c], wi[c + 1], wr[c + 1], wr[c]))
    left.append((wr[c], wr[c + 1], pelvis[0][c + 1], pelvis[0][c]))
    left_tags += [REGION["waist_facing"]] * 2
hem_rings = {}
for side, rows in legs.items():
    hem_rings[side] = turn_rings(rows[-1], [[rows[i][j] for i in range(LEG_ROWS, -1, -1)] for j in range(n_leg)])
for (rl, il), (rr, ir) in zip(zip(*hem_rings[1]), zip(*hem_rings[-1])):
    MIR[rl], MIR[rr], MIR[il], MIR[ir] = rr, rl, ir, il
hr, hi = hem_rings[1]
rows = legs[1]
# The facing quad starts at hr[j1] so it splits along the same diagonal as the shell quad it lies under [v1].
for j in range(n_leg):
    j1 = (j + 1) % n_leg
    left.append((rows[-1][j], rows[-1][j1], hr[j1], hr[j]))
    left.append((hr[j1], hi[j1], hi[j], hr[j]))
    left_tags += [REGION["hem_facing"]] * 2

n_left = len(left)
shorts = ml.Part()
shorts.add(verts, left + mirrored(left), left_tags * 2)
assert ml.newell(verts, left[(len(WB_MM) + 3) * NH]).y > 0, "shorts winding is inverted"

# =============================================================================== placket
shell_tree, _ = ml.tree_any(verts, shell)


def placket_section(z):
    """(point on the shorts, normal scaled to the local thickness) across the strip at height z, fold to edge."""
    p = PLACKET
    h = z - p["bottom"]
    x1 = p["x1"]
    if h < p["r_j"]:
        x1 = p["x1"] - p["r_j"] + math.sqrt(max(0.0, p["r_j"] ** 2 - (p["r_j"] - h) ** 2))
    x1 = max(x1, p["x0"] + 6 * MM)
    out = []
    for k in range(p["across"]):
        f = k / (p["across"] - 1)
        a = Vector((p["x0"] + (x1 - p["x0"]) * f, pelvis_axis(z).y, z))
        loc, nrm = ml.from_outside(shell_tree, a, Vector((0, 1, 0)))
        out.append((loc, nrm * ((p["t0"] + (p["t1"] - p["t0"]) * f) / p["t1"])))
    return out


zs = list(np.arange(PLACKET["top"], PLACKET["bottom"] + PLACKET["r_j"], -PLACKET["step"]))
zs += [PLACKET["bottom"] + PLACKET["r_j"] * (1 - math.sin(math.radians(a))) for a in range(0, 91, 15)][1:]
zs = sorted({round(z, 5) for z in zs}, reverse=True)
pv, pf, placket_lift, _ = ml.lay_strap([placket_section(z) for z in zs], [shell_tree], PLACKET["t1"],
                                       lift=PLACKET["lift"])
shorts.add(pv, pf, [REGION["placket"]] * len(pf))

# =============================================================================== lace frill
# Built from the shorts' own hem: two frill columns per hem column. The hidden top ring sits under the hem's
# turned-in facing; the first visible ring FRILL_PAST under the hem, inside the turned edge; then the rows
# hang to a near-level bottom, flaring and gathering, less on the inner thigh where the legs' frills meet.
lace = ml.Part()


def skin_off(p):
    loc, nrm, _, _ = bvh.find_nearest(p)
    return (p - loc).dot(nrm), nrm


def at_least(p, n_min):
    off, nrm = skin_off(p)
    return p + nrm * (n_min - off) if off < n_min else p


def frill_min(phi):
    """Nearest the frill comes to the skin: FRILL_MIN_N within 10 deg of the garter strap, FRILL_MIN_FREE past 20."""
    away = abs(math.remainder(phi - GARTER_PHI, math.tau))
    return FRILL_MIN_N + (FRILL_MIN_FREE - FRILL_MIN_N) * ml.smoothstep(math.radians(10), math.radians(20), away)


waves = None
n_lace_left = None
lace_info = {}
for side in (1, -1):
    rows = legs[side]
    hem = rows[-1]
    cols = []
    for j in range(n_leg):
        col = [rows[i][j] for i in range(LEG_ROWS, -1, -1)]
        s, sn = walk(col, FRILL_UP)
        h = verts[col[0]]
        a = leg_axis(h.z, side)
        phi = math.atan2(side * (h.x - a.x), -(h.y - a.y))
        top = at_least(s - sn * (TURN_THICK + FRILL_FACING_GAP), frill_min(phi))
        down = (h - verts[col[1]]).normalized()
        edge = at_least(h + down * FRILL_PAST - vnorm[col[0]] * (TURN_THICK + 1 * MM), frill_min(phi))
        cols.append((phi, h.z, top, edge))
    fc = []
    for j in range(n_leg):
        pa, za, ta, ea = cols[j]
        pb, zb, tb, eb = cols[(j + 1) % n_leg]
        fc.append(cols[j])
        pm = pa + math.remainder(pb - pa, math.tau) / 2
        fc.append((pm, (za + zb) / 2, at_least((ta + tb) / 2, frill_min(pm)), at_least((ea + eb) / 2, frill_min(pm))))
    m = len(fc)
    cum = [0.0]
    for k in range(m):
        cum.append(cum[-1] + (fc[(k + 1) % m][3] - fc[k][3]).length)
    if waves is None:
        waves = round(cum[-1] / FRILL_WAVE)
    rings = [[] for _ in range(2 + len(FRILL_ROWS))]
    bottoms = []
    for k, (phi, zh, top, edge) in enumerate(fc):
        u = cum[k] / cum[-1]
        w = math.sin(math.tau * waves * u)
        vary = 1 + FRILL_FLUTE_VARY * (0.7 * math.sin(math.tau * 3 * u + 0.6) + 0.3 * math.sin(math.tau * 7 * u + 2.0))
        soft = 1 - 0.6 * max(0.0, -math.sin(phi)) ** 2
        d = ldir(phi, side)
        ae = leg_axis(edge.z, side)
        fmin = frill_min(phi)
        n0 = max(fmin, Vector((edge.x - ae.x, edge.y - ae.y, 0.0)).length - skin(ae, d, 0.3)[1])
        pts = [top, at_least(edge + d * (FRILL_FLUTE[0] * w * soft * vary), fmin)]
        length = frill_len(phi)
        for f, amp in zip(FRILL_ROWS, FRILL_FLUTE[1:]):
            z = edge.z - (length - FRILL_PAST) * f
            hit, _ = skin(leg_axis(z, side), d, 0.3)
            a = amp * soft * vary
            # troughs rest no nearer the skin than fmin: where the flare leaves less room the row stands off
            pts.append(hit + d * (max(n0 + FRILL_FLARE * soft * f ** 1.5, fmin + a) + a * w))
        for ring, pt in zip(rings, pts):
            if side * pt.x < FRILL_CLAMP:
                pt.x = side * FRILL_CLAMP
            ring.append(pt)
        bottoms.append(pts[-1].z)
    part = ml.Part()
    flat = [p for ring in rings for p in ring]
    fs, tags = [], []
    for b in range(len(rings) - 1):
        for k in range(m):
            k1 = (k + 1) % m
            q = (b * m + k, b * m + k1, (b + 1) * m + k1, (b + 1) * m + k)
            fs.append(q if side > 0 else tuple(reversed(q)))
            tags.append(1 if b == 0 else 2)
    part.add(flat, fs, tags)
    if side > 0:
        n_lace_left = len(fs)
        probe = fs[m + m // 4]
        c = sum((flat[i] for i in probe), Vector()) / 4
        radial = c - leg_axis(c.z, 1)
        radial.z = 0.0
        assert ml.newell(flat, probe).dot(radial) > 0, "frill winding is inverted"
    lace.extend(part)
    lace_info[side] = dict(cols=m, bottom=(min(bottoms), max(bottoms)))


# =============================================================================== objects and checks
def check_mirror(part, n_left, name):
    bad = []
    for f in range(n_left):
        a, b = ml.newell(part.verts, part.faces[f]), ml.newell(part.verts, part.faces[f + n_left])
        if a.length > 1e-14 and b.length > 1e-14 and Vector((-b.x, b.y, b.z)).dot(a) <= 0:
            bad.append(f)
    for f in bad[:6]:
        for g in (f, f + n_left):
            c = sum((part.verts[i] for i in part.faces[g]), Vector()) / len(part.faces[g])
            n = ml.newell(part.verts, part.faces[g])
            print(f"OUT mirror {name} face {g} centre {tuple(round(x, 4) for x in c)} normal "
                  f"{tuple(round(x, 2) for x in n.normalized())} area {n.length / 2 * 1e6:.2f} mm2")
    assert not bad, f"{name}: {len(bad)} right faces don't mirror the left (faces {bad[:12]})"


check_mirror(shorts, n_left, "shorts")
check_mirror(lace, n_lace_left, "frill")
assert len(lace.faces) == 2 * n_lace_left
o1, t1 = ml.make_object("DOR_Shorts", shorts, "DOR_Garment", "DOR_Outfit", tag_attr="DOR_Region")
o2, t2 = ml.make_object("DOR_ShortsLace", lace, "DOR_Garment", "DOR_Outfit", tag_attr="DOR_Region")
o1["dor_v2"] = o2["dor_v2"] = True

NAMES = ["DOR_Shorts", "DOR_ShortsLace", "DOR_Garters", "DOR_GarterHardware", "DOR_Stockings", "DOR_StockingBows",
         "DOR_Corset", "DOR_CorsetLace", "DOR_Vest", "DOR_VestBows"]
meshes = {n: ml.world_mesh(bpy.data.objects[n], triangles=True) for n in NAMES if bpy.data.objects.get(n)}
own, pairs = ml.crossings(meshes, against=[n for n in meshes if n not in ("DOR_Shorts", "DOR_ShortsLace")])
_, pairs2 = ml.crossings({n: meshes[n] for n in ("DOR_Shorts", "DOR_ShortsLace")})
pairs.update(pairs2)
pairs = {k: v for k, v in pairs.items() if "DOR_Shorts" in k or "DOR_ShortsLace" in k}
sV, sF = meshes["DOR_Shorts"]
lV, lF = meshes["DOR_ShortsLace"]
shell_offs = ml.skin_offsets([verts[i] for i in range(nv_shell)], bvh)
lace_offs = ml.skin_offsets(lV, bvh)
s_tree = BVHTree.FromPolygons(sV, sF, all_triangles=True)
l_tree = BVHTree.FromPolygons(lV, lF, all_triangles=True)
lace_shorts, at = ml.clearance(lV, s_tree)
gV, _ = meshes["DOR_Garters"]
strap_lace, at2 = ml.clearance([v for v in gV if v.z > 0.88], l_tree)


def cross_sites(Va, Fa, Vb=None, Fb=None):
    """Where triangles cross (self, or a against b), counted per 2 cm cell: {(x, y, z) cm: count}."""
    ta = BVHTree.FromPolygons(Va, Fa, all_triangles=True)
    if Vb is None:
        sets = ml.keyed(Va, Fa)
        hits = [p for p, q in ta.overlap(ta) if p < q and not (sets[p] & sets[q])]
    else:
        hits = [p for p, _ in ta.overlap(BVHTree.FromPolygons(Vb, Fb, all_triangles=True))]
    cells = {}
    for p in hits:
        c = sum((Va[i] for i in Fa[p]), Vector()) / 3
        key = tuple(int(round(x * 50)) * 2 for x in c)
        cells[key] = cells.get(key, 0) + 1
    return dict(sorted(cells.items(), key=lambda kv: -kv[1])[:8])


if own.get("DOR_Shorts") or own.get("DOR_ShortsLace") or pairs:
    print("OUT shorts self-crossing cells (cm):", cross_sites(sV, sF))
    print("OUT frill self-crossing cells (cm):", cross_sites(lV, lF))
    print("OUT frill x shorts cells (cm):", cross_sites(lV, lF, sV, sF))
worst = int(np.argmin(lace_offs))
print(f"OUT frill nearest the skin at {tuple(round(c, 3) for c in lV[worst])}")
print("OUT v1 archived:", archived or "none (already)")
print(f"OUT tris shorts {t1} (placket {2 * len(pf)}) frill {t2}; verts shorts {len(shorts.verts)} frill {len(lace.verts)}")
print(f"OUT shell skin offset mm min {shell_offs.min():.2f} p5 {np.percentile(shell_offs, 5):.1f} median "
      f"{np.median(shell_offs):.1f} p95 {np.percentile(shell_offs, 95):.1f} max {shell_offs.max():.1f}")
print(f"OUT folds: {fold_info}")
print(f"OUT seam points {len(S)}, crotch low z {min(p.z for p in seam):.3f}; leg columns {n_leg}; body pokes per "
      f"round {poke_rounds}; folded faces per untangle round {fold_rounds}; placket lift {placket_lift} mm")
print(f"OUT frill: {waves} gathers per leg, columns {lace_info[1]['cols']}, bottom z L {lace_info[1]['bottom']} "
      f"R {lace_info[-1]['bottom']}; skin offset mm min {lace_offs.min():.2f} median {np.median(lace_offs):.1f} "
      f"max {lace_offs.max():.1f}")
print(f"OUT clearance mm: frill-shorts {lace_shorts:.2f} at {tuple(round(c, 3) for c in at)}; "
      f"garter strap-frill {strap_lace:.2f} at {tuple(round(c, 3) for c in at2)}")
print(f"OUT self crossings {own.get('DOR_Shorts')} shorts, {own.get('DOR_ShortsLace')} frill; pairs {pairs or 'none'}")
print(f"OUT done in {time.time() - T0:.0f} s")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
