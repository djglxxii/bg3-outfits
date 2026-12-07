"""Hello Owlie stage 3, item 3: the padded boots (objects.md rows 26-30; after tools/create_mosh_pit_boots.py).

A boot is its own object: it has the shape of a boot, not of the foot inside it, and it stands on the ground.
- the upper: stacked oval rings from the sole to the top of the shaft, each from four readings (half width, front,
  back, where it is widest); a round toe box, then a quilted shaft whose padded panels stand out between level seams;
- a raised seam strip up the centre front of the shaft;
- the sole: a thick plain slab, wider than the upper, its lower edge rounded under;
- the fur cuff: a thick roll of fur over the shaft's top edge, from inside the top to 5.5 cm down the outside (the
  fur's own fibres are cards, added at the texture stage);
- the drawcord: a cord round the shaft under the cuff, tied in a bow on the outer side, two cords hanging from the
  knot to two pom-poms that hang side by side (rigid for now: the user, 2026-11-29, "we can return to the pom-poms
  as a last item");
- the mascot's head: a raised patch on the front of the instep (tools/ho_patch.py), one per boot, none on the side.
The leg is inside: wherever the boot as read would come within CLEAR of the skin it is let out, smoothly.

Readings (pack front.png and left.png with a 1 cm grid; cm; heights above the ground, y forward of the body's mid
line, 2026-11-29): sole 4.0 high, 27.4 long (toe 15.2 in front, heel 12.2 behind), 15.5 wide; toe box top 9.5; shaft
front 4.0-4.3 in front, back 11.3-12.3 behind, 13 wide; quilting seams about every 4.4 from 12.5 up; shaft top hidden
in the fur, taken as 37; fur from 31.5 to 40.5, about 3 thick; cord at 30.3, knot 2.5 behind the mid line; pom-poms
4.4 across at 22.3 and 21.3; mascot head 7.2 wide, centre 15.2.

Objects (collection HO_Boots, material HO_Boots, tags in HO_Region): HO_BootUpper 80 (turned top 81, inside 82, seam
strip 88), HO_BootSole 83, HO_BootFur 90 (its backing over the shaft's top 97), HO_BootCord 91, HO_PomPoms 92, HO_BootMascot 50 (rim 51). Left first, then
the same mirrored.

  blender.cmd --background reference/game/workbench/hello-owlie.blend --python-exit-code 1
      --python tools/create_hello_owlie_boots.py -- [--save]
"""
import json
import math
import sys
import time
from pathlib import Path as FsPath

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = FsPath(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import meshlib as ml  # noqa: E402
import mp_objlib as ob  # noqa: E402
import ho_patch  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
T0 = time.time()
MM, CM, H0 = 0.001, 0.01, 0.0068
REVIEW = ROOT / "projects/hello-owlie-boots/review"
report = {}
Z = lambda h_cm: h_cm * CM - H0
ss = ml.smoothstep

body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BV, BF = ml.world_mesh(body, triangles=True)
SKIN = BVHTree.FromPolygons([tuple(v) for v in BV], BF, all_triangles=True)

# ---- the upper: rings by height [pack], cm ------------------------------------------------------------------------
KEYS = dict(
    z=[4.0, 5.5, 7.0, 8.5, 9.5, 10.5, 12.0, 14.0, 16.0, 20.0, 25.0, 30.0, 34.0, 37.0],
    half=[7.5, 7.6, 7.55, 7.45, 7.35, 7.25, 7.0, 6.7, 6.45, 6.4, 6.5, 6.55, 6.7, 6.8],
    front=[17.3, 17.6, 17.5, 17.0, 15.8, 13.6, 9.6, 6.6, 5.3, 4.3, 4.0, 4.0, 4.0, 4.0],  # the toe 2.5 cm past the pack's 15.1: the
    # body's own toe is 14.6 cm forward, and a padded boot needs room in front of it (the user, 2026-11-29: "the foot looks rather short")
    back=[-12.0, -12.1, -12.0, -11.8, -11.7, -11.6, -11.5, -11.4, -11.3, -11.3, -11.7, -12.2, -12.3, -12.4],
    cx=[9.75] * 14,
    wide=[4.5, 4.2, 3.5, 2.5, 1.5, 0.5, -1.5, -2.5, -3.0, -3.5, -3.8, -4.0, -4.1, -4.2],
)
F = {k: ml.pchip(tuple(zip(KEYS["z"], v))) for k, v in KEYS.items() if k != "z"}
SOLE_H, TOP_H = 4.0, 37.0
NR = 64
ZS = list(np.linspace(SOLE_H, 10.0, 16)) + list(np.linspace(10.5, TOP_H, 47))
CLEAR = 6.0                                                     # mm between the boot and the leg inside it [mine]
QUILT_0, QUILT_STEP, QUILT_OUT = 12.5, 4.4, 4.5                 # cm, cm, mm: the padded panels between level seams


def ring_point(h, th):
    """A point of the upper's ring at height h (cm): th 0 is the front, a quarter turn the outer side."""
    n = 2.5 if h < 12 else 2.2
    u, v = math.sin(th), math.cos(th)
    x = F["cx"](h) + F["half"](h) * math.copysign(abs(u) ** (2 / n), u)
    yc = F["wide"](h)
    y = yc + ((F["front"](h) - yc) if v >= 0 else (yc - F["back"](h))) * math.copysign(abs(v) ** (2 / n), v)
    return Vector((x * CM, y * CM, Z(h)))


TH = [math.tau * j / NR for j in range(NR)]
rings = [[ring_point(h, th) for th in TH] for h in ZS]
cent = [Vector((F["cx"](h) * CM, F["wide"](h) * CM, Z(h))) for h in ZS]
push = np.zeros((len(ZS), NR))
for i, h in enumerate(ZS):
    for j in range(NR):
        p, d = rings[i][j], (rings[i][j] - cent[i]).normalized()
        for _ in range(40):
            hit = SKIN.find_nearest(p + d * push[i, j])
            if (p + d * push[i, j] - hit[0]).dot(hit[1]) >= CLEAR * MM:
                break
            push[i, j] += 1.0 * MM
need = push.copy()
sm = push.copy()
for _ in range(40):
    sm = (sm + np.roll(sm, 1, 1) + np.roll(sm, -1, 1) + np.vstack([sm[:1], sm[:-1]]) + np.vstack([sm[1:], sm[-1:]])) / 5
short = float(np.max(need - sm))
reach = sm / max(float(sm.max()), 1e-9)
push = sm + short * np.clip(reach * 3.0, 0, 1)
for i, h in enumerate(ZS):
    quilt = QUILT_OUT * MM * abs(math.sin(math.pi * (h - QUILT_0) / QUILT_STEP)) ** 0.55 * ss(QUILT_0 - 0.2, QUILT_0 + 1.0, h) if h > QUILT_0 - 0.2 else 0.0
    for j in range(NR):
        d = ((rings[i][j] - cent[i]) * Vector((1, 1, 0))).normalized()
        rings[i][j] = rings[i][j] + (rings[i][j] - cent[i]).normalized() * push[i, j] + d * quilt
report["let_out_for_the_leg_mm"] = dict(most=round(float(need.max() / MM), 1), rings=int((need.max(1) > 0).sum()))

upper = ml.Part()
for i in range(len(ZS) - 1):
    for j in range(NR):
        k = (j + 1) % NR
        ob.quad(upper, [rings[i][j], rings[i][k], rings[i + 1][k], rings[i + 1][j]], rings[i][j] - cent[i], 80)
LIP, INSIDE = 5.0, 40.0
top, ctop = rings[-1], cent[-1]
rows_in = [i for i in range(len(ZS) - 1, -1, -1) if ZS[i] >= TOP_H - INSIDE / 10]
inner = [[p - ((p - cent[i]) * Vector((1, 1, 0))).normalized() * (LIP * MM) for p in rings[i]] for i in rows_in]
for j in range(NR):
    k = (j + 1) % NR
    ob.quad(upper, [top[j], top[k], inner[0][k], inner[0][j]], Vector((0, 0, 1)), 81)
    for r in range(len(inner) - 1):
        ob.quad(upper, [inner[r][j], inner[r][k], inner[r + 1][k], inner[r + 1][j]], ctop - inner[r][j], 82)
def shaft_ring(h):
    """The shaft's ring and centre at height h (cm), between its rows by straight lines (the quads' own surface); above
    the top it carries straight up."""
    hh = min(max(h, ZS[0]), TOP_H)
    i = max(0, min(len(ZS) - 2, int(np.searchsorted(ZS, hh)) - 1))
    f = (hh - ZS[i]) / (ZS[i + 1] - ZS[i])
    row = [a.lerp(b, f) for a, b in zip(rings[i], rings[i + 1])]
    c = cent[i].lerp(cent[i + 1], f)
    dz = Vector((0, 0, Z(h) - Z(hh)))
    return [q + dz for q in row], c + dz


# The seam strip up the centre front of the shaft: a closed bar 16 mm wide, 1.4 mm proud of a 0.2 mm gap. Since the
# garment review (2026-12-06, fault 3: it started under the cuff and stopped in the air above the patch, its back open)
# it runs from the mascot patch's top edge to under the cuff's roll, closed all round.
S_LO, S_HI = 18.4, 31.3                                         # cm: the patch's top (15.2 + 62.7 mm / 2); under the roll
hs = [S_LO] + [h for h in ZS if S_LO < h < S_HI] + [S_HI]
sec_ = []
for h in hs:
    row_, c_ = shaft_ring(h)
    pts_ = []
    for c in (-0.125, 0.0, 0.125):
        x_ = (c % math.tau) / math.tau * NR
        j_, f_ = int(x_) % NR, x_ - int(x_)
        base = row_[j_].lerp(row_[(j_ + 1) % NR], f_)
        d = ((base - c_) * Vector((1, 1, 0))).normalized()
        pts_.append((base + d * (0.2 * MM), base + d * (1.6 * MM)))
    # round the section: left foot, left top, middle top, right top, right foot, middle foot
    sec_.append([pts_[0][0], pts_[0][1], pts_[1][1], pts_[2][1], pts_[2][0], pts_[1][0]])
strip = ml.Part()
for a in range(len(sec_) - 1):
    for k in range(6):
        m = (k + 1) % 6
        strip.add([sec_[a][k], sec_[a][m], sec_[a + 1][m], sec_[a + 1][k]], [(0, 1, 2, 3)], [88])
for row_ in (sec_[0], sec_[-1]):
    strip.add(row_, [(0, 1, 2, 5), (2, 3, 4, 5)], [88, 88])
ob.weld(strip)
upper.extend(ml.outward(strip))
report["seam_strip_cm"] = [S_LO, S_HI]

# ---- the sole: a thick plain slab, wider than the upper, rounded under ---------------------------------------------
out_dir = [((p - cent[0]) * Vector((1, 1, 0))).normalized() for p in rings[0]]
g = lambda p, h: Vector((p.x, p.y, Z(h)))
prof = ((3.0, SOLE_H), (4.5, SOLE_H - 0.6), (4.5, 1.2), (1.5, 0.3), (-5.0, 0.0))        # mm past the upper, cm above the ground
loops = [[g(p + d * (o * MM), h) for p, d in zip(rings[0], out_dir)] for o, h in prof]
sole = ml.Part()
c_low = Vector((cent[0].x, cent[0].y, Z(0.0)))
for j in range(NR):
    k = (j + 1) % NR
    ob.quad(sole, [rings[0][j], rings[0][k], loops[0][k], loops[0][j]], Vector((0, 0, 1)), 83)
    for a in range(len(loops) - 1):
        ob.quad(sole, [loops[a][j], loops[a][k], loops[a + 1][k], loops[a + 1][j]], (loops[a][j] - cent[0]) * Vector((1, 1, 0)) + Vector((0, 0, -0.3 * a)), 83)
    ob.quad(sole, [loops[-1][j], loops[-1][k], c_low], Vector((0, 0, -1)), 83)
edge = loops[1]
report["sole_cm"] = dict(length=round((max(p.y for p in edge) - min(p.y for p in edge)) / CM, 1),
                         width=round((max(p.x for p in edge) - min(p.x for p in edge)) / CM, 1), height=SOLE_H)

# ---- the fur cuff: a thick roll over the shaft's top edge ----------------------------------------------------------
# its section, as (mm outward of the shaft's own ring, cm above the ground), from inside the top round to the outside
# Since the garment review (2026-12-06, fault 1: the roll stood 5-8 mm off the shaft's top edge, joined to nothing) the
# cuff is a sheepskin band folded over the shaft's top and sewn through it on both sides: the roll's two feet come
# onto the shaft (0.6 mm off its outside and its inside), and its backing (tag 97) lies 0.6 mm over the shaft from the
# outer foot, over the top edge, down to the inner foot. Roll and backing make one closed tube round the top edge.
FUR = ((-LIP - 0.6, 35.5), (-LIP - 2.5, 38.5), (-2.0, 40.3), (8.0, 41.0), (20.0, 40.0), (28.0, 37.5), (29.0, 35.0), (24.0, 32.6), (13.0, 31.4), (0.6, 31.6))
TOP_UP = 0.06                                                   # cm: the backing over the shaft's turned top
BACKING = ((0.6, 32.6), (0.6, 33.6), (0.6, 34.6), (0.6, 35.6), (0.6, 36.4), (0.5, TOP_H + TOP_UP - 0.02), (-0.3, TOP_H + TOP_UP),
           (-1.5, TOP_H + TOP_UP), (-2.5, TOP_H + TOP_UP), (-3.5, TOP_H + TOP_UP), (-LIP + 0.3, TOP_H + TOP_UP),
           (-LIP - 0.5, TOP_H + TOP_UP - 0.02), (-LIP - 0.6, 36.4))  # (mm out, cm up): the outer foot up, over, down inside
fur = ml.Part()


def shaft_at(h, j):
    """The shaft's own point at height h (cm), column j, between its rows by straight lines (the quads' own surface:
    snapped to the nearest row, the feet stood up to 2 mm off it), and the level outward direction there; above the
    top it carries straight up."""
    row_, c_ = shaft_ring(h)
    p = row_[j]
    d = ((p - c_) * Vector((1, 1, 0))).normalized()
    return p, d


SECTION = list(FUR) + list(BACKING)                             # a closed loop: the roll, then its backing back to the start
area2 = sum(o1 * h2 * 10 - o2 * h1 * 10 for (o1, h1), (o2, h2) in zip(SECTION, SECTION[1:] + SECTION[:1]))
fur_rows = []
for o, h in SECTION:
    row = []
    for j in range(NR):
        p, d = shaft_at(h, j)
        q = p + d * (o * MM)
        row.append(Vector((max(q.x, 0.004), q.y, q.z)))          # the two cuffs meet at the mid line: flat there
    fur_rows.append(row)
for a in range(len(SECTION)):
    b_ = (a + 1) % len(SECTION)
    (o1, h1), (o2, h2) = SECTION[a], SECTION[b_]
    n_o, n_h = (h2 - h1) * 10, -(o2 - o1)                        # the section's outward normal (mm), for a loop turning
    if area2 < 0:                                                # one way; flipped for the other
        n_o, n_h = -n_o, -n_h
    for j in range(NR):
        k = (j + 1) % NR
        d = shaft_at((h1 + h2) / 2, j)[1]
        ob.quad(fur, [fur_rows[a][j], fur_rows[a][k], fur_rows[b_][k], fur_rows[b_][j]], d * n_o + Vector((0, 0, n_h)),
                90 if a < len(FUR) - 1 else 97)

# The fur's fibres: two see-through shells standing off the roll, their fibres drawn into their alpha at the texture
# stage (shell fur). Tags 93 (4 mm off) and 94 (8 mm off). They leave out the roll's two feet, where it meets the boot.
SHELLS = ((4.0, 93), (8.0, 94))
for off, tag_ in SHELLS:
    rows_s = []
    for a in range(1, len(FUR) - 1):
        row = []
        for j in range(NR):
            core_p, core_d = shaft_at(36.3, j)
            core = core_p + core_d * (12.0 * MM)
            q = fur_rows[a][j]
            n_ = (q - core).normalized()
            q2 = q + n_ * (off * MM)
            row.append(q2)
        rows_s.append(row)
    for a in range(len(rows_s) - 1):
        for j in range(NR):
            k = (j + 1) % NR
            mid = (rows_s[a][j] + rows_s[a + 1][j]) / 2
            quad_ = [rows_s[a][j], rows_s[a][k], rows_s[a + 1][k], rows_s[a + 1][j]]
            if min(q_.x for q_ in quad_) < 0.004 + off * MM:        # none where the two cuffs meet at the mid line
                continue
            ob.quad(fur, quad_, mid - (shaft_at(36.3, j)[0] + shaft_at(36.3, j)[1] * (12.0 * MM)), tag_)

# ---- the drawcord, its bow, and the pom-poms -------------------------------------------------------------------------
UVp = [tuple(v) for v in upper.verts]
BOOT = BVHTree.FromPolygons(UVp, [f for f, t in zip(upper.faces, upper.tags) if t == 80])
CORD_R, CORD_Z, KNOT_Y = 1.7, 30.3, -2.5                        # mm, cm, cm


def tube(points, r, tag, ref, closed=False, sec=6):
    part = ml.Part()
    n = len(points)
    rr = []
    for i, p in enumerate(points):
        a, b = points[(i - 1) % n if closed else max(i - 1, 0)], points[(i + 1) % n if closed else min(i + 1, n - 1)]
        t = (b - a).normalized()
        u = t.cross(ref)
        u = u.normalized() if u.length > 1e-6 else t.cross(Vector((0, 0, 1))).normalized()
        v = t.cross(u)
        rr.append([p + (u * math.cos(math.tau * k / sec) + v * math.sin(math.tau * k / sec)) * (r * MM) for k in range(sec)])
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        for k in range(sec):
            m = (k + 1) % sec
            ob.quad(part, [rr[i][k], rr[j][k], rr[j][m], rr[i][m]], (rr[i][k] + rr[i][m]) / 2 - points[i], tag)
    if not closed:
        for ring, c, want in ((rr[0], points[0], points[0] - points[1]), (rr[-1], points[-1], points[-1] - points[-2])):
            for k in range(sec):
                ob.quad(part, [c, ring[k], ring[(k + 1) % sec]], want, tag)
    return part


def outer_x(y, z, off_mm):
    """The boot's outer side (her left boot: +x) at y, z, off_mm outside it."""
    hit = BOOT.ray_cast(Vector((0.6, y, z)), Vector((-1, 0, 0)), 1.0)
    return Vector((hit[0].x + off_mm * MM, y, z))


cord = ml.Part()
i_c = int(np.argmin([abs(z_ - CORD_Z) for z_ in ZS]))
ringc = []
for j in range(NR):
    p = rings[i_c][j]
    d = ((p - cent[i_c]) * Vector((1, 1, 0))).normalized()
    th_ = math.atan2(math.sin(TH[j]), math.cos(TH[j]))
    lift = 1.6 * ss(0.32, 0.15, abs(th_))                       # over the seam strip (16 mm wide, 1.6 mm proud) at the front
    ringc.append(p + d * ((CORD_R + 0.4 + lift) * MM))
cord.extend(tube(ringc, CORD_R, 91, Vector((0, 0, 1)), closed=True))
K = outer_x(KNOT_Y * CM, Z(CORD_Z), 2 * CORD_R + 0.4 + 4.2 + 0.5)   # clear of the cord it ties
knot = ml.Part()
for a in range(6):                                              # the knot: a small ball
    for b in range(8):
        f = lambda aa, bb: K + Vector((math.cos(math.pi * (aa / 6 - 0.5)) * 0, 0, 0)) + Vector((
            math.sin(math.pi * aa / 6) * math.cos(math.tau * bb / 8), math.sin(math.pi * aa / 6) * math.sin(math.tau * bb / 8), math.cos(math.pi * aa / 6))) * (4.2 * MM)
        ob.quad(knot, [f(a, b), f(a, b + 1), f(a + 1, b + 1), f(a + 1, b)], f(a + 0.5, b + 0.5) - K, 91)
cord.extend(knot)
for phi0 in (math.radians(180.0), math.radians(0.0)):          # the bow's two loops, drooping a little, flat to the boot
    pts = []
    for t in np.linspace(0.24, math.pi - 0.24, 15):
        rad = 24.0 * math.sin(t) * MM
        phi = phi0 + 0.42 * (t - math.pi / 2)
        y, z = K.y + rad * math.cos(phi), K.z + rad * math.sin(phi)
        pts.append(outer_x(y, z, 3 * CORD_R + 1.0 + 2.5 * math.sin(t)))   # over the cord round the shaft
    cord.extend(tube(pts, CORD_R, 91, Vector((1, 0, 0))))
POM_R = 22.0
poms = ml.Part()
pom_at = []
for dy, zc in ((2.3, 22.3), (-2.3, 21.3)):
    c = outer_x(K.y + dy * CM, Z(zc), POM_R + 1.5)
    pom_at.append(c)
    for a in range(8):
        for b in range(14):
            f = lambda aa, bb, c=c: c + Vector((math.sin(math.pi * aa / 8) * math.cos(math.tau * bb / 14), math.sin(math.pi * aa / 8) * math.sin(math.tau * bb / 14),
                                                 math.cos(math.pi * aa / 8))) * (POM_R * MM)
            ob.quad(poms, [f(a, b), f(a, b + 1), f(a + 1, b + 1), f(a + 1, b)], f(a + 0.5, b + 0.5) - c, 92)
    top_p = c + Vector((0, 0, (POM_R + 0.7) * MM))
    # the tails come out of the knot (garment review 2026-12-06, fault 4: they started 2 mm below it)
    pts = [K + (top_p - K).normalized() * (2.0 * MM)] + [K.lerp(top_p, t) for t in np.linspace(0.14, 1.0, 9)]
    pts = [Vector((max(p.x, outer_x(p.y, p.z, CORD_R + 0.8).x), p.y, p.z)) for p in pts]   # never inside the boot
    cord.extend(tube(pts, CORD_R, 91, Vector((1, 0, 0))))
# the pom-poms' fibres: two see-through shells, left out where they would meet the boot, the other pom-pom or the cord
for c in pom_at:
    other = next(q for q in pom_at if q is not c)
    for off, tag_ in ((3.5, 95), (7.0, 96)):
        for a in range(1, 8):
            for b in range(14):
                g_ = lambda aa, bb: c + Vector((math.sin(math.pi * aa / 8) * math.cos(math.tau * bb / 14), math.sin(math.pi * aa / 8) * math.sin(math.tau * bb / 14),
                                                math.cos(math.pi * aa / 8))) * ((POM_R + off) * MM)
                quad_ = [g_(a, b), g_(a, b + 1), g_(a + 1, b + 1), g_(a + 1, b)]
                if any((q_ - other).length < (POM_R + off + 1.5) * MM or q_.x < outer_x(q_.y, q_.z, 2.0).x for q_ in quad_):
                    continue
                ob.quad(poms, quad_, g_(a + 0.5, b + 0.5) - c, tag_)
report["pom_poms"] = dict(across_mm=2 * POM_R, centres_cm=[[round(c.x / CM, 1), round(c.y / CM, 1), round((c.z + H0) / CM, 1)] for c in pom_at])

# ---- the mascot's head: a raised patch on the front of the instep ----------------------------------------------------
ART = ROOT / "projects/hello-owlie/art/mascot/owlie-head.png"
M_W, M_Z, M_T = 72.0, 15.2, 1.8
mascot, m_h, m_box = ho_patch.patch(ART, BOOT, Vector((F["cx"](M_Z) * CM, 0.0, Z(M_Z))), Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, 1, 0)),
                                     M_W, M_T, cell_mm=3.0)
report["mascot_patch"] = dict(art=ART.relative_to(ROOT).as_posix(), centre_cm=[F["cx"](M_Z), M_Z], width_mm=M_W, height_mm=round(m_h, 1),
                              proud_mm=M_T, art_crop_px=list(m_box))

made, tris = {}, {}
for name, part, sharp in (("HO_BootUpper", upper, 60), ("HO_BootSole", sole, 50), ("HO_BootFur", fur, None), ("HO_BootCord", cord, None),
                          ("HO_PomPoms", poms, None), ("HO_BootMascot", mascot, 50)):
    both = ml.Part()
    both.extend(part)
    both.extend(part.mirrored())
    ob.weld(both)
    ml.tidy(both)
    obj, n = ml.make_object(name, both, "HO_Boots", "HO_Boots", tag_attr="HO_Region", sharp_angle=sharp)
    made[name], tris[name] = both, n

# ---- checks ---------------------------------------------------------------------------------------------------
meshes = {n: ml.world_mesh(bpy.data.objects[n], True) for n in made}
own, pairs = ml.crossings(meshes)
report["self_crossings"] = {k: v for k, v in own.items() if v}
report["crossing_pairs"] = {f"{a} x {b}": v for (a, b), v in pairs.items()}
shin = [f for f in BF if min(BV[i].z for i in f) > Z(9.0) and max(BV[i].z for i in f) < Z(TOP_H + 8)]
SHIN = BVHTree.FromPolygons([tuple(v) for v in BV], shin, all_triangles=True)
for n in ("HO_BootUpper", "HO_BootFur"):
    vv, ff = meshes[n]
    report[f"{n}_cut_by_the_leg"] = len(BVHTree.FromPolygons(vv, ff, all_triangles=True).overlap(SHIN))
report["top_opening_cm"] = dict(across=round((max(p.x for p in top) - min(p.x for p in top)) / CM, 1),
                                front_to_back=round((max(p.y for p in top) - min(p.y for p in top)) / CM, 1))
report["tris"] = tris
report["tris_total"] = sum(tris.values())
report["seconds"] = round(time.time() - T0, 1)
REVIEW.mkdir(parents=True, exist_ok=True)
(REVIEW / "stage3-boots.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
for k, v in report.items():
    print(f"OUT {k}: {v}")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
