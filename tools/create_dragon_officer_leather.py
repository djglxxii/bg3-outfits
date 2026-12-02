"""Dragon Officer stage 3c: the leather worn over the dress: belt and buckle, hip strap and rings, pauldrons (2026-12-02).

Run on the saved workbench (DO_Dress present). Every piece is its own object with its own shape, then set on the dress:
- DO_Belt: a band of one width (BELT_W) and thickness round the waist, level, its wall straight across its width
  (a cone's frustum that leans with the waist), on the dress's taut outline;
- DO_Buckle: an octagonal plate with a raised rim and a faceted centre, rigid, on the belt's front;
- DO_HipStrap: a narrower band lying in one tilted plane: high in front, just under the buckle, low at the back;
- DO_Rings: a round ring at each front hip, hung from the strap in a riveted leather keeper (DO_RingKeepers);
- DO_VialL, DO_VialR: a potion vial on a short chain from each ring (the user, 2026-12-02: "two vials, a
  different color for each"): a jump ring, two links, a gold cap, a teardrop bulb and a gold tip, one solid of
  revolution, leaned out from plumb just far enough to rest clear of the dress; the bulb's faces are DO_Region 5;
- DO_Pauldrons: three stiff plates a shoulder, each single-curved: a top plate on the shoulder's slope (a plane arched
  front to back), a rolled middle plate and a flared lower plate (arcs of a cylinder and of a cone about one
  front-to-back axis through the shoulder joint), with a dome stud on the middle plate.

Readings from the approved views (1.3 px/mm): belt 117.8-121.9 cm; rings about 9-10 cm either side of the centre at
113 cm; the strap's lowest point at the back 107 cm.

  blender.cmd --background reference/game/workbench/dragon-officer.blend --python-exit-code 1
      --python tools/create_dragon_officer_leather.py -- [--save]
"""
import math
import sys
import time
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
T0 = time.time()
MM = 0.001

BELT_Z = float(OPT.get("belt-z", 1.1985))      # m, the belt's middle [painted front: 117.8-121.9]
BELT_W = 41.0 * MM                             # [painted front]
BELT_T = 3.5 * MM                              # [mine]
GAP = 1.2 * MM                                 # a snug piece off what it lies on [skill: 1.5; mine]
BUCKLE_R = 31.0 * MM                           # the octagon's half width across flats [painted front, about 1.5 belt widths]
STRAP_W = 20.0 * MM                            # [painted front]
STRAP_T = 3.0 * MM                             # [mine]
STRAP_Z0 = 1.110                               # m at the body's side; the plane tilts by STRAP_TILT [painted front and back]
STRAP_TILT = 0.30                              # m of height per m forward: 114.6 in front, 107.1 behind
RING_X = 0.098                                 # m from the centre [painted front]
RING_R, RING_T = 11.0 * MM, 2.2 * MM           # ring radius to the wire's middle, wire radius [mine]
PLATE_T = 3.0 * MM                             # leather plate thickness [mine]
NA = 160
HARM = 8


def out(*a):
    print("OUT", *a, flush=True)


scene = bpy.context.scene
rig = bpy.data.objects["Armature"]
dress = bpy.data.objects["DO_Dress"]
coll = bpy.data.collections["DO_Tunic"]
for n in ("DO_Belt", "DO_Buckle", "DO_HipStrap", "DO_Rings", "DO_Pauldrons", "DO_Studs", "DO_RingKeepers", "DO_VialL", "DO_VialR"):
    if n in bpy.data.objects:
        bpy.data.objects.remove(bpy.data.objects[n], do_unlink=True)
dco = np.array([dress.matrix_world @ v.co for v in dress.data.vertices])
torso = dco[abs(dco[:, 0]) < 0.24]


def make(name, verts, faces, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.parent = rig
    return ob


def hull2d(p):
    p = sorted(map(tuple, p))

    def half(pts):
        h = []
        for q in pts:
            while len(h) >= 2 and (h[-1][0] - h[-2][0]) * (q[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (q[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(q)
        return h
    lo, up = half(p), half(p[::-1])
    return np.array(lo[:-1] + up[:-1])


ANG = np.linspace(-math.pi, math.pi, NA, endpoint=False)
DIR = np.stack([np.cos(ANG), np.sin(ANG)], 1)
A = np.column_stack([np.ones(NA)] + [fn(h * ANG) for h in range(1, HARM + 1) for fn in (np.cos, np.sin)])
CY = float(np.mean(torso[abs(torso[:, 2] - BELT_Z) < 0.03][:, 1]))


def ring_r(pts2):
    """Taut outline of 2D points about (0, CY) at the NA angles, as a smooth closed curve that clears them all."""
    h = hull2d(pts2)
    r = np.zeros(NA)
    pa, pb = h, np.roll(h, -1, 0)
    for q in range(len(pa)):
        e = pb[q] - pa[q]
        den = DIR[:, 0] * e[1] - DIR[:, 1] * e[0]
        with np.errstate(divide="ignore", invalid="ignore"):
            t = (pa[q][0] * e[1] - (pa[q][1] - CY) * e[0]) / den
            u = (pa[q][0] * DIR[:, 1] - (pa[q][1] - CY) * DIR[:, 0]) / den
        ok = (abs(den) > 1e-12) & (t > 0) & (u >= -1e-9) & (u <= 1 + 1e-9)
        r = np.where(ok, np.maximum(r, t), r)
    s = A @ np.linalg.lstsq(A, r, rcond=None)[0]
    return s + max(0.0, float(np.max(r - s)))


def band(name, zc_of, width, thick, lift=0.0):
    """A band of one width round the dress: its middle at height zc_of(x, y); straight across its width."""
    # two passes: the outline at the level height first, then at the band's own heights
    r_mid = ring_r(torso[abs(torso[:, 2] - zc_of(0, CY)) < 0.02][:, :2])
    top, bot = [], []
    zc = np.array([zc_of(r_mid[i] * DIR[i, 0], CY + r_mid[i] * DIR[i, 1]) for i in range(NA)])
    # radius at each edge: the outline of the dress points lying within 6 mm of that edge's height at their own angle
    pa = np.arctan2(torso[:, 1] - CY, torso[:, 0])
    pz = np.interp(pa, ANG, zc, period=2 * math.pi)
    r_t = ring_r(torso[abs(torso[:, 2] - (pz + width / 2)) < 0.008][:, :2]) + GAP + lift
    r_b = ring_r(torso[abs(torso[:, 2] - (pz - width / 2)) < 0.008][:, :2]) + GAP + lift
    r_m = ring_r(torso[abs(torso[:, 2] - pz) < 0.008][:, :2]) + GAP + lift
    bulge = np.maximum(0.0, r_m - (r_t + r_b) / 2)      # the wall is straight: clear the middle by moving both edges
    r_t, r_b = r_t + bulge, r_b + bulge
    V, F = [], []
    for i in range(NA):
        d = DIR[i]
        hh = math.sqrt(max(width ** 2 - (r_t[i] - r_b[i]) ** 2, (0.7 * width) ** 2)) / 2      # the wall itself is `width` long
        for r, z in ((r_b[i], zc[i] - hh), (r_t[i], zc[i] + hh), (r_t[i] + thick, zc[i] + hh), (r_b[i] + thick, zc[i] - hh)):
            V.append((r * d[0], CY + r * d[1], z))
    for i in range(NA):
        j = (i + 1) % NA
        for k in range(4):
            F.append((4 * i + k, 4 * j + k, 4 * j + (k + 1) % 4, 4 * i + (k + 1) % 4))
    ob = make(name, V, F, smooth=False)
    Vn = np.array(V).reshape(NA, 4, 3)
    w = np.linalg.norm(Vn[:, 1] - Vn[:, 0], axis=1)
    out(f"{name}: width {1000 * w.min():.2f}-{1000 * w.max():.2f} mm, thickness {1000 * thick:.1f}; middle z {zc.min():.3f}-{zc.max():.3f}; length round {1000 * np.linalg.norm(Vn[:, 2] - np.roll(Vn[:, 2], -1, 0), axis=1).sum():.0f} mm; leans up to {1000 * abs(r_t - r_b).max():.1f} mm across its width")
    return ob, (r_t + thick, r_b + thick, zc)


belt, (bt, bb, bz) = band("DO_Belt", lambda x, y: BELT_Z, BELT_W, BELT_T)
strap, (st_, sb_, sz) = band("DO_HipStrap", lambda x, y: STRAP_Z0 + STRAP_TILT * (y - CY), STRAP_W, STRAP_T)

# ---- the buckle: an octagonal plate, a raised rim, a faceted centre; rigid, facing forward on the belt
i_f = int(np.argmin(abs(ANG - math.pi / 2)))            # straight ahead (+y)
y_face = CY + max(bt[i_f], bb[i_f]) + 0.6 * MM          # the belt's outer face at the front, and a hair
V, F = [], []


def octa(rad, y):
    return [(rad / math.cos(math.pi / 8) * math.cos(math.pi / 8 + k * math.pi / 4), y, BELT_Z + rad / math.cos(math.pi / 8) * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]


rings = [octa(BUCKLE_R, y_face), octa(BUCKLE_R, y_face + 4.5 * MM), octa(BUCKLE_R - 5 * MM, y_face + 6.0 * MM),
         octa(BUCKLE_R - 9 * MM, y_face + 3.5 * MM), octa(BUCKLE_R - 13 * MM, y_face + 5.0 * MM)]
for rg in rings:
    V += rg
V.append((0, y_face + 11.0 * MM, BELT_Z))               # the faceted centre's point
V.append((0, y_face, BELT_Z))                           # the back's middle
for a in range(len(rings) - 1):
    for k in range(8):
        F.append((8 * a + k, 8 * a + (k + 1) % 8, 8 * (a + 1) + (k + 1) % 8, 8 * (a + 1) + k))
last = 8 * (len(rings) - 1)
for k in range(8):
    F.append((last + k, last + (k + 1) % 8, len(V) - 2))
    F.append((k, (k + 1) % 8, len(V) - 1))
buckle = make("DO_Buckle", V, F, smooth=False)
out(f"DO_Buckle: octagon {2000 * BUCKLE_R:.0f} mm across flats, {11.0:.0f} mm deep at the point; on the belt's face at y {y_face:.3f}")

# ---- the rings: each hangs from the strap. In game (1.0.0.6) they read as "floating gold clips": they lay flat on the
# strap's face 4 mm off it [measured] and nothing held them. Now the ring's top wire lies against the strap's face under a
# leather keeper (a tab riveted to the strap, arched over the wire), and the rest of the ring hangs below the strap's edge.
KEEP_W, KEEP_T = 7.0 * MM, 1.6 * MM            # the keeper's width along the strap, its leather [mine]
RING_DROP = 2.0 * MM                           # the ring's top wire below the strap's middle line [mine]
V, F = [], []
KV, KF = [], []
NS, NT = 28, 8
HANG = {}
RIVETS = []
# One ring, on her left (+x), and one vial on it: the user, 2026-12-02, after 1.0.0.8: "drop the blue vial, let's just go
# with a single one on her left". The right ring went with it: a ring that carries nothing was what read as a stray clip.
for sx in (1,):
    a_r = math.atan2(0.10, sx * RING_X)                  # front, RING_X from the centre
    i_r = int(np.argmin(abs(((ANG - a_r + math.pi) % (2 * math.pi)) - math.pi)))

    def face_pts(i):
        hh = math.sqrt(max(STRAP_W ** 2 - (st_[i] - sb_[i]) ** 2, (0.7 * STRAP_W) ** 2)) / 2
        return (Vector((st_[i] * DIR[i, 0], CY + st_[i] * DIR[i, 1], sz[i] + hh)), Vector((sb_[i] * DIR[i, 0], CY + sb_[i] * DIR[i, 1], sz[i] - hh)))
    pt, pb = face_pts(i_r)
    c0 = (pt + pb) / 2                                   # the middle of the strap's outer face
    w = (pt - pb).normalized()                           # up the face, across the strap
    ta, tb = face_pts((i_r + 1) % NA), face_pts(i_r - 1)
    u = ((ta[0] + ta[1]) / 2 - (tb[0] + tb[1]) / 2).normalized()   # along the strap
    n = u.cross(w).normalized()
    if n.dot(Vector((DIR[i_r, 0], DIR[i_r, 1], 0))) < 0:
        n = -n
    u = w.cross(n).normalized()
    q = c0 - w * RING_DROP                               # on the face, under the ring's top wire
    lift = RING_T + 0.3 * MM                             # the wire's middle off the face: the wire touches the leather
    c = q - w * RING_R + n * lift
    base = len(V)
    for a_ in range(NS):
        ph = 2 * math.pi * a_ / NS
        rd = u * math.cos(ph) + w * math.sin(ph)
        for b_ in range(NT):
            th = 2 * math.pi * b_ / NT
            V.append(tuple(c + rd * (RING_R + RING_T * math.cos(th)) + n * (RING_T * math.sin(th))))
    for a_ in range(NS):
        for b_ in range(NT):
            F.append((base + a_ * NT + b_, base + ((a_ + 1) % NS) * NT + b_, base + ((a_ + 1) % NS) * NT + (b_ + 1) % NT, base + a_ * NT + (b_ + 1) % NT))
    # the keeper: a profile across the strap (w along the face from the wire, h off the face), swept KEEP_W along the strap
    # the arch stands 0.75 mm off the wire and its middle 0.3 mm low: across the keeper's width the ring's wire curves
    # 0.57 mm down from its top
    e_, R_, w0 = 0.15 * MM, RING_T + 0.75 * MM, -0.3 * MM
    prof = [(8.6 * MM, e_), (w0 + RING_T + 2.0 * MM, e_)] + [(w0 + R_ * math.cos(math.pi * k / 8), lift + R_ * math.sin(math.pi * k / 8)) for k in range(9)] \
        + [(w0 - (RING_T + 2.0 * MM), e_), (-7.0 * MM, e_)]
    outer = []
    for k, (pw, ph_) in enumerate(prof):
        a2, b2 = prof[max(k - 1, 0)], prof[min(k + 1, len(prof) - 1)]
        tw, th_ = b2[0] - a2[0], b2[1] - a2[1]
        ln = math.hypot(tw, th_)
        outer.append((pw + th_ / ln * KEEP_T, ph_ - tw / ln * KEEP_T))    # the path runs from +w to -w: its right is off the face
    kb = len(KV)
    npf = len(prof)
    for side_ in (-1, 1):
        for pw, ph_ in prof:
            KV.append(tuple(q + w * pw + n * ph_ + u * (side_ * KEEP_W / 2)))
        for pw, ph_ in outer:
            KV.append(tuple(q + w * pw + n * ph_ + u * (side_ * KEEP_W / 2)))
    I0, O0, I1, O1 = kb, kb + npf, kb + 2 * npf, kb + 3 * npf
    for k in range(npf - 1):
        KF.append((O0 + k, O0 + k + 1, O1 + k + 1, O1 + k))          # outside
        KF.append((I0 + k, I1 + k, I1 + k + 1, I0 + k + 1))          # inside
        KF.append((I0 + k, I0 + k + 1, O0 + k + 1, O0 + k))          # one long edge
        KF.append((I1 + k, O1 + k, O1 + k + 1, I1 + k + 1))          # the other
    KF.append((I0, O0, O1, I1))
    KF.append((I0 + npf - 1, I1 + npf - 1, O1 + npf - 1, O0 + npf - 1))
    RIVETS.append((q + w * (7.0 * MM) + n * (e_ + KEEP_T + 0.1 * MM), n))
    HANG[sx] = dict(pb=c - w * RING_R, u=u, n=n)         # the ring's lowest wire: what the vial's chain hangs from
    out(f"ring at x {c.x:+.3f} y {c.y:+.3f} z {c.z:.3f}: {2000 * (RING_R + RING_T):.1f} mm across, wire {2000 * RING_T:.1f} mm; its top wire {1000 * (lift - RING_T):.1f} mm off the strap's face, {1000 * RING_DROP:.0f} mm below the strap's middle; the ring's middle {1000 * (RING_R + RING_DROP - STRAP_W / 2):.0f} mm below the strap's edge")
ringsob = make("DO_Rings", V, F)
keepers = make("DO_RingKeepers", KV, KF, smooth=False)

# ---- the vials: one hangs from each ring on a jump ring and two links. Each is the same solid, made once per side.
# Sizes read from the approved front view (1.3 px/mm): the bulb 42 mm across and about 45 tall, a ribbed gold cap, a gold
# tip, a chain of about three links. Links and wires are mine.
from mathutils.bvhtree import BVHTree  # noqa: E402
LT = 0.9 * MM                                  # the chain's wire radius [mine]
JUMP_A, LINK_A, LINK_S = 4.4 * MM, 2.6 * MM, 4.5 * MM      # jump ring radius; a link's end radius and straight length [mine]
SLACK = 0.1 * MM                               # between wires that rest on each other, so none counts as crossing
CAP = [(0.0, 0.0), (0.0, 3.0), (1.0, 4.2), (3.0, 4.6), (4.0, 4.6), (4.6, 6.0), (5.4, 7.8), (6.6, 8.4), (7.8, 7.8), (8.6, 7.0),
       (9.4, 8.6), (10.6, 10.0), (12.0, 10.6)]                     # mm down the axis, mm radius
# a teardrop: narrow shoulders under the cap, widest low (the first try, widest at its middle, read as a bauble)
BULB = [(12.0, 10.6), (16.0, 11.8), (21.0, 13.9), (27.0, 16.6), (33.0, 19.0), (39.0, 20.5), (44.0, 20.2), (48.0, 18.0), (51.0, 14.2), (53.0, 9.6)]
TIP = [(53.0, 9.6), (54.2, 10.0), (55.6, 8.6), (57.8, 5.8), (60.0, 3.2), (61.6, 1.4), (62.6, 0.0)]
NSEG = 24
dV, dF = ml.world_mesh(dress, True)
dtree = BVHTree.FromPolygons(dV, dF, all_triangles=True)


def smooth_profile(p, sub=2):
    """Catmull-Rom through the points, `sub` steps a span."""
    q_ = [p[0]] + list(p) + [p[-1]]
    res = []
    for k in range(1, len(q_) - 2):
        for s_ in range(sub):
            x = s_ / sub
            res.append(tuple(0.5 * ((2 * q_[k][d]) + (-q_[k - 1][d] + q_[k + 1][d]) * x + (2 * q_[k - 1][d] - 5 * q_[k][d] + 4 * q_[k + 1][d] - q_[k + 2][d]) * x * x
                                    + (-q_[k - 1][d] + 3 * q_[k][d] - 3 * q_[k + 1][d] + q_[k + 2][d]) * x ** 3) for d in (0, 1)))
    return res + [p[-1]]


def vial(pbw, u, n, tilt):
    """(verts, faces, how many of the faces are metal: the bulb's follow) for a vial hung from the wire at pbw, leaning
    `tilt` rad out of plumb."""
    h2 = Vector((n.x, n.y, 0)).normalized()
    D = (Vector((0, 0, -1)) * math.cos(tilt) + h2 * math.sin(tilt)).normalized()      # down the chain
    S2 = (h2 - D * h2.dot(D)).normalized()               # square to the chain, outward
    S1 = D.cross(S2).normalized()                        # square to the chain, along the strap
    MV, MF = [], []

    def link(cen, S, a, s):
        nrm = S.cross(D).normalized()
        line = []
        na = 8
        if s > 0:
            for k in range(na + 1):
                ph = math.pi * k / na
                line.append((cen + D * (s / 2) + (S * math.cos(ph) + D * math.sin(ph)) * a, S * math.cos(ph) + D * math.sin(ph)))
            for k in range(na + 1):
                ph = math.pi + math.pi * k / na
                line.append((cen - D * (s / 2) + (S * math.cos(ph) + D * math.sin(ph)) * a, S * math.cos(ph) + D * math.sin(ph)))
        else:
            for k in range(2 * na):
                ph = math.pi * k / na
                line.append((cen + (S * math.cos(ph) + D * math.sin(ph)) * a, S * math.cos(ph) + D * math.sin(ph)))
        base = len(MV)
        m_ = len(line)
        for p_, r_ in line:
            for b_ in range(6):
                th = 2 * math.pi * b_ / 6
                MV.append(tuple(p_ + (r_ * math.cos(th) + nrm * math.sin(th)) * LT))
        for a_ in range(m_):
            for b_ in range(6):
                MF.append((base + a_ * 6 + b_, base + ((a_ + 1) % m_) * 6 + b_, base + ((a_ + 1) % m_) * 6 + (b_ + 1) % 6, base + a_ * 6 + (b_ + 1) % 6))

    cj = pbw + D * (JUMP_A - RING_T - LT - SLACK)        # the jump ring rests on the ring's lowest wire
    link(cj, S2, JUMP_A, 0.0)
    top = cj + D * (JUMP_A - 2 * LT - SLACK)
    for S in (S1, S2):
        cen = top + D * (LINK_S / 2 + LINK_A)
        link(cen, S, LINK_A, LINK_S)
        top = cen + D * (LINK_S / 2 + LINK_A - 2 * LT - SLACK)
    cb = top + D * LINK_A                                # the bail on the cap
    link(cb, S1, LINK_A, 0.0)
    t0 = cb + D * (LINK_A + LT + SLACK)                  # the cap's top

    def revolve(prof, VV, FF):
        base = len(VV)
        rows = 0
        for d_, r_ in prof:
            if r_ <= 1e-9:
                VV.append(tuple(t0 + D * (d_ * MM)))
                rows += 1
                continue
            for k in range(NSEG):
                ph = 2 * math.pi * k / NSEG
                VV.append(tuple(t0 + D * (d_ * MM) + (S1 * math.cos(ph) + S2 * math.sin(ph)) * (r_ * MM)))
            rows += 1
        off = base
        for i_, (d_, r_) in enumerate(prof[:-1]):
            r2 = prof[i_ + 1][1]
            n1 = 1 if r_ <= 1e-9 else NSEG
            for k in range(NSEG):
                k2 = (k + 1) % NSEG
                if r_ <= 1e-9:
                    FF.append((off, off + 1 + k2, off + 1 + k))
                elif r2 <= 1e-9:
                    FF.append((off + k, off + k2, off + NSEG))
                else:
                    FF.append((off + k, off + k2, off + NSEG + k2, off + NSEG + k))
            off += n1

    revolve(CAP, MV, MF)
    revolve(TIP, MV, MF)
    n_metal = len(MF)
    revolve(smooth_profile(BULB), MV, MF)
    return MV, MF, n_metal, D, t0


def clearance(points):
    d_min = 9.0
    for p_ in points:
        co, nr, _, _ = dtree.find_nearest(Vector(p_))
        d_min = min(d_min, (Vector(p_) - co).dot(nr))
    return d_min


VIAL_GAP = 3.0 * MM                            # the bulb off the dress [mine: 1.5 crossed the dress in six test poses]
for sx in (1,):
    h = HANG[sx]
    for deg in np.arange(0.0, 40.5, 0.5):
        mv, mf, n_metal, D, t0 = vial(h["pb"], h["u"], h["n"], math.radians(deg))
        cl = clearance(mv)
        if cl >= VIAL_GAP:
            break
    ob = make("DO_VialL" if sx > 0 else "DO_VialR", mv, mf)
    assert len(ob.data.polygons) == len(mf), (len(ob.data.polygons), len(mf))
    tag = ob.data.attributes.new("DO_Region", "INT", "FACE")
    for i_ in range(n_metal, len(mf)):
        tag.data[i_].value = 5                           # the bulb: the potion's colour; the rest is gold
    low = t0 + D * (TIP[-1][0] * MM)
    out(f"vial {'L' if sx > 0 else 'R'}: leans {deg:.1f} deg out of plumb to rest {1000 * cl:.1f} mm off the dress; from the ring's wire to its tip {1000 * (low - h['pb']).length:.0f} mm; cap top z {t0.z:.3f}, tip x {low.x:+.3f} y {low.y:.3f} z {low.z:.3f}; bulb {2 * max(r for _, r in BULB):.0f} mm across")

# ---- studs: small domes along the belt and the hip strap, made once and set square to each band's wall
STUD_R = 3.0 * MM                              # [mine; the painted ones are small round rivets]
LIFT_S = float(OPT.get("stud-lift", 0.4)) * MM
V, F = [], []


def dome(c, n, rad, height):
    uu = n.cross(Vector((0, 0, 1))).normalized()
    ww = n.cross(uu).normalized()
    base = len(V)
    for l in range(3):
        el = (math.pi / 2) * l / 3
        for a in range(8):
            ph = 2 * math.pi * a / 8
            V.append(tuple(c + (uu * math.cos(ph) + ww * math.sin(ph)) * rad * math.cos(el) + n * (height * math.sin(el))))
    V.append(tuple(c + n * height))
    for l in range(2):
        for a in range(8):
            F.append((base + l * 8 + a, base + l * 8 + (a + 1) % 8, base + (l + 1) * 8 + (a + 1) % 8, base + (l + 1) * 8 + a))
    for a in range(8):
        F.append((base + 16 + a, base + 16 + (a + 1) % 8, len(V) - 1))


def studs_on(ro_t, ro_b, zc, width, pitch, skip_front, skip_x=(), skip_back=0.0):
    """Domes on a band's outer wall, `pitch` apart along it; none within skip_front of straight ahead."""
    mid = np.stack([(ro_t + ro_b) / 2 * DIR[:, 0], CY + (ro_t + ro_b) / 2 * DIR[:, 1], zc], 1)
    seg = np.linalg.norm(np.roll(mid, -1, 0) - mid, axis=1)
    run = np.concatenate([[0], np.cumsum(seg)])
    n_st = int(round(run[-1] / pitch))
    count = 0
    for k in range(n_st):
        sgo = (k + 0.5) * run[-1] / n_st
        i = int(np.searchsorted(run, sgo) - 1) % NA
        if abs(mid[i][0]) < skip_front and mid[i][1] > CY:
            continue
        if abs(mid[i][0]) < skip_back and mid[i][1] < CY:     # none over the maker's badge at the back's middle
            continue
        if mid[i][1] > CY and any(abs(mid[i][0] - sx_) < 0.022 for sx_ in skip_x):   # no stud under a ring: one sat in a ring's middle
            continue
        hh = math.sqrt(max(width ** 2 - (ro_t[i] - ro_b[i]) ** 2, 1e-9))
        tg = mid[(i + 1) % NA] - mid[i - 1]                 # the wall's own outward direction: square to the ring, not radial
        nh = np.array([tg[1], -tg[0]]) / math.hypot(tg[0], tg[1])
        if nh @ DIR[i] < 0:
            nh = -nh
        n = Vector((nh[0] * hh, nh[1] * hh, -(ro_t[i] - ro_b[i]))).normalized()
        dome(Vector(mid[i]) + n * LIFT_S, n, STUD_R, STUD_R * 0.7)
        count += 1
    return count


# the studs run on over the maker's badge at the back (the user, 2026-12-02: "I would put the studs on top of the badge")
n_belt = studs_on(bt, bb, bz, BELT_W, 38.0 * MM, BUCKLE_R + 8 * MM)
n_strap = studs_on(st_, sb_, sz, STRAP_W, 44.0 * MM, 0.0, skip_x=(0.089,))
for c_, n_ in RIVETS:                                    # one rivet through each keeper's upper foot
    dome(c_, n_, 1.3 * MM, 0.9 * MM)
studs = make("DO_Studs", V, F)
out(f"DO_Studs: {n_belt} on the belt (38 mm apart, none under the buckle), {n_strap} on the hip strap (44 mm apart); {2000 * STUD_R:.0f} mm across")

# ---- the pauldrons
V, F = [], []


def sheet(top, thick, nrm_of):
    """A plate from a grid of points on its outer face: an inner face `thick` below along nrm_of, and walls."""
    base = len(V)
    ni, nk = len(top), len(top[0])
    for i in range(ni):
        for k in range(nk):
            V.append(tuple(top[i][k]))
    for i in range(ni):
        for k in range(nk):
            V.append(tuple(top[i][k] - nrm_of(i, k) * thick))

    def T(i, k):
        return base + i * nk + k

    def B(i, k):
        return base + ni * nk + i * nk + k
    for i in range(ni - 1):
        for k in range(nk - 1):
            F.append((T(i, k), T(i + 1, k), T(i + 1, k + 1), T(i, k + 1)))
            F.append((B(i, k), B(i, k + 1), B(i + 1, k + 1), B(i + 1, k)))
        F.append((T(i, 0), B(i, 0), B(i + 1, 0), T(i + 1, 0)))
        F.append((T(i, nk - 1), T(i + 1, nk - 1), B(i + 1, nk - 1), B(i, nk - 1)))
    for k in range(nk - 1):
        F.append((T(0, k), T(0, k + 1), B(0, k + 1), B(0, k)))
        F.append((T(ni - 1, k), B(ni - 1, k), B(ni - 1, k + 1), T(ni - 1, k + 1)))


report = []
for side in "LR":
    J = rig.matrix_world @ rig.data.bones["Shoulder_" + side].head_local
    E = rig.matrix_world @ rig.data.bones["Elbow_" + side].head_local
    d = (E - J).normalized()                             # down the upper arm
    u = (Vector((0, 0, 1)) - d * d.z).normalized()       # up, square to the arm
    fwd = d.cross(u).normalized()
    if fwd.y < 0:
        fwd = -fwd
    q = dco - np.array(J)
    qs, qu, qf = q @ np.array(d), q @ np.array(u), q @ np.array(fwd)
    qr, qp = np.hypot(qu, qf), np.degrees(np.arctan2(qf, qu))

    def need(s0, s1, half_deg):
        m = (qs >= s0) & (qs <= s1) & (abs(qp) <= half_deg) & (qr < 0.16)
        return float(qr[m].max()) if m.any() else 0.0

    def corner(tt):
        """The lower edge's corners drawn in: the arc narrows over the plate's last third, as a quarter ellipse."""
        v = max(0.0, (tt - 0.62) / 0.38)
        return math.sqrt(max(0.0, 1 - 0.42 * v * v))

    def lame(s0, s1, r0, r1, half0, half1, ni=11, nk=21):
        """A stiff plate: an arc of a cone about the arm's axis, from s0 to s1 down the arm, half0/half1 degrees each
        side of the top at its upper and lower edge. Single-curved."""
        top = []
        for i in range(ni):
            tt = i / (ni - 1)
            s, r = s0 + (s1 - s0) * tt, r0 + (r1 - r0) * tt
            half = math.radians(half0 + (half1 - half0) * tt * tt) * corner(tt)
            row = []
            for k in range(nk):
                ph = half * (-1 + 2 * k / (nk - 1))
                row.append(J + d * s + (u * math.cos(ph) + fwd * math.sin(ph)) * r)
            top.append(row)

        def nrm(i, k):
            tt = i / (ni - 1)
            half = math.radians(half0 + (half1 - half0) * tt * tt) * corner(tt)
            ph = half * (-1 + 2 * k / (nk - 1))
            return (u * math.cos(ph) + fwd * math.sin(ph))
        sheet(top, PLATE_T, nrm)

    # the three plates, from the neck outward; each lower one starts under the edge of the one above
    S = [(-0.085, -0.022, 62, 70), (-0.034, 0.036, 96, 88), (0.024, 0.112, 100, 78)]   # s0, s1, half angle top, bottom [mine, from the painted views]
    n_top = need(S[0][0], S[0][1], S[0][2])
    n_mid = need(S[1][0], S[1][1], S[1][2])
    n_low0, n_low1 = need(S[2][0], S[2][0] + 0.03, S[2][2]), need(S[2][1] - 0.03, S[2][1], S[2][3])
    r_mid = max(n_mid + 3.0 * MM + PLATE_T, n_low0 + 4.0 * MM + 2 * PLATE_T + 1.2 * MM)   # room for the lower plate's upper edge under it
    r_low0 = max(n_low0 + 4.0 * MM + PLATE_T, 0)
    r_low0 = min(r_low0, r_mid - PLATE_T - 1.2 * MM) if r_low0 > r_mid - PLATE_T - 1.2 * MM else r_low0
    r_low1 = max(n_low1 + 5.0 * MM + PLATE_T, r_low0 + 14.0 * MM)
    r_top1 = min(need(S[0][1] - 0.02, S[0][1], S[0][3]) + 2.5 * MM + PLATE_T, r_mid - PLATE_T - 1.2 * MM)
    r_top0 = n_top + 2.5 * MM + PLATE_T                 # one radius clear of all the cloth under the plate
    r_top1 = max(r_top1, min(r_top0, r_mid - PLATE_T - 1.2 * MM))
    lame(S[0][0], S[0][1], r_top0, r_top1, S[0][2], S[0][3])
    lame(S[1][0], S[1][1], r_mid, r_mid + 2.0 * MM, S[1][2], S[1][3])
    lame(S[2][0], S[2][1], r_low0, r_low1, S[2][2], S[2][3])
    # the stud: a dome on the middle plate, toward the front
    ph_s, s_s = math.radians(42), 0.004
    nn = (u * math.cos(ph_s) + fwd * math.sin(ph_s))
    c = J + d * s_s + nn * (r_mid + 2.0 * MM + 0.6 * MM)      # on the plate's outer face (it grows 2 mm down its length), and a hair
    uu = d
    ww = nn.cross(uu).normalized()
    base = len(V)
    RS, NL = 7.0 * MM, 5
    for l in range(NL):
        el = (math.pi / 2) * l / NL
        for a in range(12):
            ph = 2 * math.pi * a / 12
            V.append(tuple(c + (uu * math.cos(ph) + ww * math.sin(ph)) * RS * math.cos(el) + nn * (RS * 0.75 * math.sin(el) - 0.2 * MM)))
    V.append(tuple(c + nn * (RS * 0.75 - 0.2 * MM)))
    for l in range(NL - 1):
        for a in range(12):
            F.append((base + l * 12 + a, base + l * 12 + (a + 1) % 12, base + (l + 1) * 12 + (a + 1) % 12, base + (l + 1) * 12 + a))
    for a in range(12):
        F.append((base + (NL - 1) * 12 + a, base + (NL - 1) * 12 + (a + 1) % 12, len(V) - 1))
    report.append(f"{side}: joint x {J.x:+.3f} z {J.z:.3f}, arm leans {math.degrees(math.asin(-d.z)):.0f} deg down; radii about the arm's axis, plate / cloth under it (mm): top {1000 * r_top0:.0f}-{1000 * r_top1:.0f} / {1000 * n_top:.0f}; middle {1000 * r_mid:.0f} / {1000 * n_mid:.0f}; lower {1000 * r_low0:.0f}-{1000 * r_low1:.0f} / {1000 * n_low0:.0f}, {1000 * n_low1:.0f}")
pauld = make("DO_Pauldrons", V, F)
for r in report:
    out("pauldron", r)

# ---- checks
names = ["DO_Dress", "DO_Belt", "DO_Buckle", "DO_HipStrap", "DO_Rings", "DO_Pauldrons", "DO_Studs", "DO_RingKeepers", "DO_VialL"]
meshes = {n: ml.world_mesh(bpy.data.objects[n], True) for n in names}
own, pairs = ml.crossings(meshes)
out("self crossings:", own)
out("crossing pairs:", pairs if pairs else "none")
Vp, Fp = meshes["DO_Pauldrons"]
Vd, Fd = meshes["DO_Dress"]
tp, td = BVHTree.FromPolygons(Vp, Fp, all_triangles=True), BVHTree.FromPolygons(Vd, Fd, all_triangles=True)
hits = sorted({tuple(int(round(c * 100)) * 10 for c in np.mean([Vp[i] for i in Fp[p]], 0)) for p, q in tp.overlap(td)})
out("pauldron-dress crossing places (x, y, z mm):", hits)
out("triangles:", {n: len(meshes[n][1]) for n in names[1:]})
out(f"time {time.time() - T0:.1f} s")
if SAVE:
    bpy.ops.wm.save_mainfile()
    out("saved", bpy.data.filepath)
