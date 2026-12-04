"""Kunoichi Outfit, stage 3: the skirt, its piping and tassels, the cord belt with its bow, and the thong (HUM_F).

The objects (projects/kunoichi/reference/pack/objects.md, #6-#10), each built as what it is:
- The skirt is one tube that hangs from the hips (cloth hangs: references/modelling.md, "First: what object is it?").
  At each angle its radius is the convex hull of the body's section, run down from the belt so it never comes back in
  (plumb), plus an ease. Its top edge is the belt line + TOP_ABOVE. Its hem is one closed curve round the body that rises
  to the slit tops (APEX) and falls to the four points: the apron's two sides and the back panel's are curves in the
  front/back view (z = point + (apex - point) * (|x| / half width)^1.3, two numbers each), the side panels' run straight
  in angle from a slit top to the point. The slits are where the hem rises to the apex: one cloth, cut.
  Rows are level every DZ, and each column ends exactly on its top edge and its hem, so both edges are clean lines.
- The piping is a round cord along the hem, one tube per edge between a slit top and a point.
- A tassel hangs plumb from each point: a small loop, a head and a skirt (detachable things: real objects).
- The cord belt is a round cord on the skirt at the belt line, with a bow at the front centre: a knot, two loops and two
  tails that hang down the apron and end in tassels.
- The thong is the Mulhorandi brief (passed in game, 2026-11-30): the Aerobics leotard's own shell cut flat at
  BRIEF_TOP, with a cord over each hip.
Left half first, mirrored (meshlib.pair_welded), apart from the bow and the thong, which are made whole.

  blender.cmd --background reference/game/workbench/kunoichi.blend --python-exit-code 1
      --python tools/create_kunoichi_skirt.py -- [--save]

Numbers: [pack] the traced edges (objects.md, "Edge table"; targets.json), [example] a garment that passed in game,
[mine] my choice. Blender axes: +x her left, +y front, z up, metres; the angle a has x = r cos a, y = r sin a (front 90).
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
T = json.loads((ROOT / "projects/kunoichi/reference/pack/targets.json").read_text())
COLL, MAT = "KN_Clothes", "KN_Clothes"

# --- numbers ------------------------------------------------------------------------------------------------------------
SOLE = .0068                                             # pack heights are above the sole; the body's sole is 6.8 mm under world z 0
BELT_FRONT, BELT_BACK, BELT_SIDE = 1.073 - SOLE, 1.092 - SOLE, 1.115 - SOLE    # the cord's middle at the front and back centre, and at the side [pack]
SIDE_X = .185                                            # where the belt reaches its side height: the hip's half width [measured, HUM_F z .90]
TOP_ABOVE = .018                                         # the skirt's top edge above the cord [pack: 1.5-2.5 cm]
APEX = T["skirt"]["apex"] / 100 - SOLE                          # slit tops [pack]
XA, XB = T["skirt"]["apron"]["half_width_at_apex_mm"] / 1000, T["skirt"]["back_panel"]["half_width_at_apex_mm"] / 1000
ZA, ZB, ZS = (T["skirt"][k]["point"] / 100 - SOLE for k in ("apron", "back_panel", "side_panels"))
HEM_POW = 1.3                                            # the apron's and back panel's edges curve in a little [pack: 77-79 at x 25, 94-97 at x 60]
SIDE_BACK = math.radians(9)                              # the side point sits a little behind the side [pack: side views, about 3 cm back]
EASE, UNDER_BELT, UNDER_FADE = .008, .005, .065          # off the plumb hull, less under the belt [example: Mulhorandi skirt, passed in game]
EASE_FRONT = .017                                        # over the hip crease in front, above z .93, gone by .84 [example: Mulhorandi, the run]
DZ, NA = .0075, 288                                      # rows every 7.5 mm; sections every 1.25 degrees [mine]
SMOOTH_K = 20                                            # harmonics kept round each row [mine]
PIPE_R = .0020                                           # piping radius [pack: the white edge reads 3-5 mm wide]
CORD_R = .0035                                           # the belt cord's radius [pack: the white run is 4-8 mm tall]
TASSEL = dict(loop=.006, head=.005, skirt_len=.032, skirt_r=(.0045, .0065))      # [mine; pack: 5-6 cm below each point, loop included]
BOW_LOOP = (.034, .016)                                  # each bow loop's width and height [pack: front view]
TAIL_END = T["belt_tassels_low"] / 100 - SOLE + .040            # where the tails end, their tassels below [pack: tassels to 90.7]
BRIEF_TOP, CORD_PEAK, CORD_OFF = 1.042, 1.100, .0028     # [example: Mulhorandi brief; the peak under our belt; the cord's middle 2.8 mm off, so its 2 mm round clears the skin]

# --- the body -----------------------------------------------------------------------------------------------------------
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
rig = bpy.data.objects["Armature"]
rig.data.pose_position = "POSE"
for pb in rig.pose.bones:
    pb.matrix_basis.identity()
for ob in bpy.data.objects:
    if ob.name.endswith("_LOD1"):
        ob.hide_render = ob.hide_viewport = True
BV = np.array([tuple(body.matrix_world @ v.co) for v in body.data.vertices])
BF = [tuple(p.vertices) for p in body.data.polygons]
BT = BVHTree.FromPolygons([tuple(v) for v in BV], BF)
ss = ml.smoothstep_array


def belt_z(x, y):
    """The cord's line: two planes meeting at the front centre (a shallow V, as the front view shows) and two at the back."""
    t = min(abs(x) / SIDE_X, 1.0)
    return (BELT_FRONT if y >= 0 else BELT_BACK) * (1 - t) + BELT_SIDE * t


# --- the hanging shape --------------------------------------------------------------------------------------------------
ANG = 2 * np.pi * np.arange(NA) / NA
TOPZ = BELT_SIDE + TOP_ABOVE + .006
ZL = np.round(np.arange(TOPZ, min(ZA, ZB, ZS) - .012, -DZ), 4)


def body_section(z):
    r = np.zeros(NA)
    for i, t in enumerate(ANG):
        d = Vector((math.cos(t), math.sin(t), 0))
        h = BT.ray_cast(Vector((0, 0, z)) + d * .30, -d, .30)[0]
        r[i] = math.hypot(h.x, h.y) if h else 0
    return r


HULL = np.array([ml.hull_radii(body_section(z), ANG) for z in ZL])
RUN = np.array([ml.hull_radii(HULL[:i + 1].max(0), ANG) for i in range(len(ZL))])
from_front = np.abs((np.degrees(ANG) - 90 + 180) % 360 - 180)
ease = EASE + (EASE_FRONT - EASE) * ss(80, 60, from_front)[None, :] * ss(.84, .93, ZL)[:, None]
belt_rows = np.array([[belt_z(math.cos(a) * .17, math.sin(a)) for a in ANG]] * len(ZL))
under = ss(belt_rows - UNDER_FADE, belt_rows, ZL[:, None])       # 1 at and above the belt line, 0 a hand below
SHAPE = RUN + ease - (ease - UNDER_BELT) * under


def smooth_row(r, k=SMOOTH_K):
    """The row's own smooth curve: the radius's lowest k harmonics round the body, moved out by its worst shortfall so it
    clears the shape it smooths (the body's flat faces otherwise show as vertical facets down the cloth)."""
    c = np.fft.rfft(r)
    c[k + 1:] = 0
    f = np.fft.irfft(c, len(r))
    return f + max(0.0, float((r - f).max()))


RAW = SHAPE.copy()
SHAPE = np.array([smooth_row(r) for r in SHAPE])
print(f"OUT smoothing: {SMOOTH_K} harmonics; moved out by up to {1000 * (SHAPE - RAW).max():.1f} mm, "
      f"median {1000 * np.median(SHAPE - RAW):.1f}")


def radius(a, z):
    i = float(np.interp(z, ZL[::-1], np.arange(len(ZL))[::-1]))
    k = (a % (2 * math.pi)) / (2 * math.pi) * NA
    i0, k0 = min(int(i), len(ZL) - 2), int(k) % NA
    fi, fk = i - i0, k - int(k)
    return ((1 - fi) * ((1 - fk) * SHAPE[i0, k0] + fk * SHAPE[i0, (k0 + 1) % NA])
            + fi * ((1 - fk) * SHAPE[i0 + 1, k0] + fk * SHAPE[i0 + 1, (k0 + 1) % NA]))


def at(a, z, out=0.0):
    r = radius(a, z) + out
    x = r * math.cos(a)
    return Vector((0.0 if abs(x) < 1e-9 else x, r * math.sin(a), z))


def angle_at_x(x, front, z=APEX):
    """The angle on her left (x > 0) or right where the shape's x is `x`, at height z."""
    a = math.acos(max(-1, min(1, x / .17)))
    for _ in range(30):
        a = math.acos(max(-1, min(1, x / radius(a if front else -a, z))))
    return a if front else -a


# --- the hem: one closed curve round the body, here for the left half (a from 90, the front, to -90, the back) ---------------
A_FRONT = angle_at_x(XA, True)                            # the front slit's top, on her left
A_BACK = angle_at_x(XB, False)                           # the back slit's top
A_POINT = -SIDE_BACK                                     # the side panel's point


def hem_z(a):
    p = at(a, 1.0)
    if a >= A_FRONT:                                     # the apron
        return ZA + (APEX - ZA) * (abs(p.x) / XA) ** HEM_POW
    if a <= A_BACK:                                      # the back panel
        return ZB + (APEX - ZB) * (abs(p.x) / XB) ** HEM_POW
    if a >= A_POINT:                                     # the side panel's front edge, straight in angle
        return ZS + (APEX - ZS) * (a - A_POINT) / (A_FRONT - A_POINT)
    return ZS + (APEX - ZS) * (A_POINT - a) / (A_POINT - A_BACK)


def top_z(a):
    return belt_z(math.cos(a) * .17, math.sin(a)) + TOP_ABOVE


KEYS = [math.pi / 2, A_FRONT, A_POINT, A_BACK, -math.pi / 2]     # front centre, slit, point, slit, back centre
COLS = []
for a0, a1 in zip(KEYS, KEYS[1:]):
    n = max(2, int(round(math.degrees(a0 - a1) / 1.25)))
    COLS += list(np.linspace(a0, a1, n + 1)[:-1])
COLS.append(-math.pi / 2)
KEY_COL = [int(np.argmin(np.abs(np.array(COLS) - k))) for k in KEYS]


def column(a):
    """The column's vertices top to bottom: its top edge, the level rows between, its hem."""
    zt, zh = top_z(a), hem_z(a)
    zs = [zt] + [z for z in ZL if zh + .002 < z < zt - .002] + [zh]
    return [at(a, z) for z in zs]


def ladder(L, R, base_l, base_r):
    """Faces between two neighbouring columns (each top to bottom), level rows paired as quads, the rest as triangles."""
    F, i, j = [], 0, 0
    while i < len(L) - 1 or j < len(R) - 1:
        if i < len(L) - 1 and j < len(R) - 1 and abs(L[i + 1].z - R[j + 1].z) < .0015:
            F.append((base_l + i, base_l + i + 1, base_r + j + 1, base_r + j))
            i, j = i + 1, j + 1
        elif j >= len(R) - 1 or (i < len(L) - 1 and L[i + 1].z >= R[j + 1].z):
            F.append((base_l + i, base_l + i + 1, base_r + j))
            i += 1
        else:
            F.append((base_l + i, base_r + j + 1, base_r + j))
            j += 1
    return F


def skirt_left():
    p = ml.Part()
    cols, bases = [], []
    for a in COLS:
        c = column(a)
        bases.append(len(p.verts))
        p.verts += c
        cols.append(c)
    for k in range(len(cols) - 1):
        F = ladder(cols[k], cols[k + 1], bases[k], bases[k + 1])
        p.faces += F
        p.tags += [1] * len(F)
    p.faces = [ml.orient(p.verts, f, Vector((p.verts[f[0]].x, p.verts[f[0]].y, 0))) for f in p.faces]
    return p, cols


SK, SK_COLS = skirt_left()
SKIRT, counts = ml.pair_welded(SK)
print(f"OUT skirt: {len(SKIRT.verts)} v, {len(SKIRT.faces)} faces; tidy {counts}; slit tops at {math.degrees(A_FRONT):.1f} and "
      f"{math.degrees(A_BACK):.1f} deg, the side point at {math.degrees(A_POINT):.1f}; {len(COLS)} columns a side")


# --- piping along the hem, one tube per edge ----------------------------------------------------------------------------
def frames(path, outs):
    sts = []
    for i, c in enumerate(path):
        along = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        out = outs[i] - along * outs[i].dot(along)
        out.normalize()
        sts.append(dict(c=c, out=out, side=along.cross(out), along=along))
    return sts


def corner_angle(seq_in, seq_out):
    """The angle between two edges meeting at a corner, from their first few millimetres."""
    u = (seq_in[-4] - seq_in[-1]).normalized()
    v = (seq_out[3] - seq_out[0]).normalized()
    return math.acos(max(-1, min(1, u.dot(v))))


def piping_left():
    """The cord lies just below the cloth's edge, in the cloth's own surface, so the cloth ends on its top (the piping
    is sewn to the edge, it does not run through the cloth). Each edge between two corners is its own tube, stopped short
    of the corner by what the corner's angle needs, so the two tubes there don't cross."""
    p = ml.Part()
    hem = [c[-1] for c in SK_COLS]
    segs = [hem[a:b + 1] for a, b in zip(KEY_COL, KEY_COL[1:])]
    for si, seg in enumerate(segs):
        L = [0.0]
        for q, r in zip(seg, seg[1:]):
            L.append(L[-1] + (r - q).length)
        cuts = []
        for end in (0, 1):
            nb = si - 1 if end == 0 else si + 1
            if 0 <= nb < len(segs):
                th = corner_angle(segs[nb], seg) if end == 0 else corner_angle(seg, segs[nb])
                notch = (si + end) in (1, 3)                 # a slit's top: both cords are moved into the notch, towards each other
                cuts.append((2 * PIPE_R + .0015) / math.sin(max(th, .05) / 2) if notch else PIPE_R / math.tan(max(th, .05) / 2) + .0008)
            else:                                         # a point on the mirror: the right half's edge comes in at the mirror image
                q0 = seg[0] if end == 0 else seg[-1]
                q3 = seg[3] if end == 0 else seg[-4]
                u, v = (q3 - q0).normalized(), Vector((-(q3 - q0).x, (q3 - q0).y, (q3 - q0).z)).normalized()
                th = math.acos(max(-1, min(1, u.dot(v))))
                cuts.append(PIPE_R / math.tan(max(th, .05) / 2) + .0008)
        pts = []
        for s_ in np.linspace(cuts[0], L[-1] - cuts[1], max(4, int(L[-1] / .004))):
            j = max(min(int(np.searchsorted(L, s_)) - 1, len(seg) - 2), 0)
            t = (s_ - L[j]) / max(L[j + 1] - L[j], 1e-9)
            pts.append(seg[j].lerp(seg[j + 1], t))
        outs = [Vector((q.x, q.y, 0)).normalized() for q in pts]
        sts = frames(pts, outs)
        for st in sts:                                    # move the cord off the cloth: away from it, in its surface
            away = st["side"] if st["side"].z < 0 else -st["side"]
            st["c"] = st["c"] + away * (PIPE_R + .0003)
        V, F = ml.tube(sts, PIPE_R, 8, tip=.6)
        p.add(V, F, [2] * len(F))
    return p


PIPING = ml.pair(piping_left())
print(f"OUT piping: {len(PIPING.verts)} v")


# --- tassels -------------------------------------------------------------------------------------------------------------
def tassel(top, out, scale=1.0):
    """Hangs plumb from `top`: a small cord loop, a round head, and a skirt of threads flaring a little."""
    p = ml.Part()
    out = Vector((out.x, out.y, 0)).normalized()
    lp = TASSEL["loop"] * scale
    tor = ml.torus(top - Vector((0, 0, lp / 2)), out.cross(Vector((0, 0, 1))), Vector((0, 0, 1)), lp / 2, .0010 * scale, n=16, m=6, tag=3)
    p.extend(tor)
    hc = top - Vector((0, 0, lp + .0012 * scale + TASSEL["head"] * scale * 1.06))           # the head hangs just under the loop, clear of it
    p.extend(ml.sphere(hc, TASSEL["head"] * scale, n=12, m=8, tag=3))
    r0, r1 = (r * scale for r in TASSEL["skirt_r"])
    L = TASSEL["skirt_len"] * scale
    rings = [(r0 * .35, 0), (r0, -.004 * scale), (r0 + (r1 - r0) * .5, -L * .5), (r1, -L * .92), (r1 * .7, -L), (0, -L)]
    V, F = ml.lathe(hc - Vector((0, 0, TASSEL["head"] * scale * 1.03)), Vector((0, 0, 1)), [(r, h) for r, h in rings], 12)
    p.add(V, F, [3] * len(F))
    return p


TAS = ml.Part()
hem_l = [c[-1] for c in SK_COLS]
for kc in (KEY_COL[0], KEY_COL[2], KEY_COL[4]):            # apron point, side point, back point (left side; centres once)
    q = hem_l[kc]
    out = Vector((0, 1, 0)) if kc == KEY_COL[0] else Vector((0, -1, 0)) if kc == KEY_COL[4] else Vector((q.x, q.y, 0))
    TAS.extend(tassel(q - Vector((0, 0, 2 * PIPE_R + .0006)), out))
side = tassel(hem_l[KEY_COL[2]] - Vector((0, 0, 2 * PIPE_R + .0006)), Vector((hem_l[KEY_COL[2]].x, hem_l[KEY_COL[2]].y, 0)))
TAS.extend(side.mirrored())


# --- the cord belt and its bow ---------------------------------------------------------------------------------------------
def ring_tube(path, r, sides=10, tag=4):
    """A closed round cord along a closed path."""
    n = len(path)
    V, F = [], []
    for i, c in enumerate(path):
        along = (path[(i + 1) % n] - path[i - 1]).normalized()
        out = Vector((c.x, c.y, 0)).normalized()
        out = (out - along * out.dot(along)).normalized()
        sd = along.cross(out)
        V += [c + (out * math.cos(math.tau * k / sides) + sd * math.sin(math.tau * k / sides)) * r for k in range(sides)]
    for i in range(n):
        for k in range(sides):
            F.append((i * sides + k, ((i + 1) % n) * sides + k, ((i + 1) % n) * sides + (k + 1) % sides, i * sides + (k + 1) % sides))
    p = ml.Part()
    p.add(V, [ml.orient(V, f, Vector((V[f[0]].x, V[f[0]].y, 0))) for f in F], [tag] * len(F))
    return p


BELT = ml.Part()
path = []
for a in np.linspace(0, 2 * math.pi, 360, endpoint=False):
    z = belt_z(math.cos(a) * .17, math.sin(a))
    r = max(radius(a, z + dz) for dz in np.linspace(-CORD_R, CORD_R, 5))      # clear of the skirt above and below its middle
    path.append(Vector((r * math.cos(a), r * math.sin(a), z)) + Vector((math.cos(a), math.sin(a), 0)) * (CORD_R + .0008))
BELT.extend(ring_tube(path, CORD_R))
knot_c = at(math.pi / 2, BELT_FRONT, CORD_R * 2.2)
BELT.extend(ml.sphere(knot_c, CORD_R * 1.9, n=14, m=10, tag=4, axis=(0, 1, 0)))
for s in (1, -1):                                      # the loops: flat ovals on the apron, either side of the knot
    W, H = BOW_LOOP
    pts = []
    for t in np.linspace(0, 2 * math.pi, 40, endpoint=False):
        x = s * W * (1 - math.cos(t)) / 2
        z = BELT_FRONT + .002 + H / 2 * math.sin(t) + .004 * (1 - math.cos(t)) / 2
        a = angle_at_x(abs(x), True, z) if abs(x) > 1e-5 else math.pi / 2
        a = a if s > 0 else math.pi - a
        pts.append(at(a, z, CORD_R * 2.0 + .0012 * math.sin(t / 2)))
    sts = frames(pts, [Vector((q.x, q.y, 0)).normalized() for q in pts])
    V, F = ml.tube(sts, CORD_R * .9, 10)
    BELT.add(V, F, [4] * len(F))
TAILS_END = []
for s, spread in ((1, .022), (-1, .016)):              # the tails hang down the apron from the knot, a little apart
    pts = []
    for t in np.linspace(0, 1, 40):
        z = BELT_FRONT - .006 + (TAIL_END - BELT_FRONT + .006) * t
        x = s * (.004 + spread * math.sin(t * math.pi / 2))
        a = angle_at_x(abs(x), True, z)
        a = a if s > 0 else math.pi - a
        pts.append(at(a, z, CORD_R * 2.0 + .0006))
    sts = frames(pts, [Vector((q.x, q.y, 0)).normalized() for q in pts])
    V, F = ml.tube(sts, CORD_R * .9, 10)
    BELT.add(V, F, [4] * len(F))
    TAILS_END.append(pts[-1])
for q in TAILS_END:
    BELT.extend(tassel(q - Vector((0, 0, .002)), Vector((q.x, q.y, 0)), scale=.9))


# --- the thong: the Mulhorandi brief ------------------------------------------------------------------------------------
def to_skin(p):
    q, n, *_ = BT.find_nearest(Vector(p))
    return (Vector(p) - q).dot(n)


def brief():
    before = set(bpy.data.objects)
    with bpy.data.libraries.load(str(ROOT / "reference/game/workbench/aerobics.blend")) as (src, dst):
        dst.objects = ["AER_Leotard"]
    leo = dst.objects[0]
    P = [tuple(leo.matrix_world @ v.co) for v in leo.data.vertices]
    F = [tuple(q.vertices) for q in leo.data.polygons]
    for o in set(bpy.data.objects) - before:
        bpy.data.objects.remove(o)
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in P]
    for f in F:
        bm.faces.new([vs[i] for i in f])
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, BRIEF_TOP), plane_no=(0, 0, 1), clear_outer=True)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.verts.index_update()
    p = ml.Part()
    p.add([v.co.copy() for v in bm.verts], [tuple(v.index for v in f.verts) for f in bm.faces], [5] * len(bm.faces))
    top = [v.co.copy() for v in bm.verts if v.co.z > BRIEF_TOP - .0005]
    bm.free()
    corner = {(sx, sy): max((q for q in top if q.y * sy > 0 and q.x * sx > 0), key=lambda q: q.x * sx) for sx in (1, -1) for sy in (1, -1)}
    m = 36
    for sx in (1, -1):
        cf, cb = corner[(sx, 1)], corner[(sx, -1)]
        a0, a1 = math.atan2(cf.y, cf.x), math.atan2(cb.y, cb.x)
        if sx < 0:
            a0, a1 = a0 % (2 * math.pi), a1 % (2 * math.pi)
        pts = []
        for t in np.linspace(0, 1, m):
            ang = a0 + (a1 - a0) * t
            d = Vector((math.cos(ang), math.sin(ang), 0))
            zt = BRIEF_TOP - .003 + (CORD_PEAK - BRIEF_TOP + .003) * math.sin(math.pi * t)
            h = BT.ray_cast(Vector((0, 0, zt)) + d * .30, -d, .30)[0]
            q = h + d * CORD_OFF
            e = min(t, 1 - t) * (m - 1) / 4
            end = cf if t < .5 else cb
            pts.append(q if e >= 1 else end + (q - end) * e + Vector((0, 0, -.003 * (1 - e))))
        sts = frames(pts, [Vector((q.x, q.y, 0)).normalized() for q in pts])
        V, F = ml.tube(sts, .0020, 6, tip=.4)
        p.add(V, F, [6] * len(F))
    return p


BRIEF = brief()

# --- objects --------------------------------------------------------------------------------------------------------------
objs = {}
for name, part in (("KN_Skirt", SKIRT), ("KN_SkirtPiping", PIPING), ("KN_SkirtTassels", TAS), ("KN_Belt", BELT), ("KN_Brief", BRIEF)):
    ml.tidy(part)
    o, tris = ml.make_object(name, part, COLL, MAT, tag_attr="KN_Region")
    objs[name] = o
    print(f"OUT {name}: {len(part.verts)} v, {tris} tris")

# --- checks ---------------------------------------------------------------------------------------------------------------
meshes = {n: ml.world_mesh(o, True) for n, o in objs.items()}
own, pairs = ml.crossings(meshes)
print(f"OUT crossings: self {own}; between {pairs}")
for n, o in objs.items():
    V = [o.matrix_world @ v.co for v in o.data.vertices]
    off = ml.skin_offsets(V, BT)
    print(f"OUT {n} off the skin: min {off.min():.1f} mm, p5 {np.percentile(off, 5):.1f}, median {np.median(off):.1f}; under the skin: {int((off < 0).sum())}")
sk = np.array([tuple(v.co) for v in objs["KN_Skirt"].data.vertices])
for lab, z in (("under the belt", 1.06), ("hips", .95), ("mid thigh", .80), ("low", .68)):
    sel = np.abs(sk[:, 2] - z) < .003
    if sel.any():
        print(f"OUT skirt at z {z}: width {1000 * np.ptp(sk[sel, 0]):.0f} mm, depth {1000 * np.ptp(sk[sel, 1]):.0f} mm")
hem = [c[-1] for c in SK_COLS]
print("OUT hem (left half): " + ", ".join(f"{math.degrees(COLS[k]):.0f} deg x {1000 * hem[k].x:.0f} z {100 * hem[k].z:.1f}" for k in KEY_COL))
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    print("OUT saved")
