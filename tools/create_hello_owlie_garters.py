"""Hello Owlie stage 3: the garters, each piece made as its own object and then hung (objects.md rows 12-16).

What hangs, hangs: a metal ring under each front belt loop, a small heart, a large puffy heart, and a strap from
behind the heart down to an O-ring on the thigh band. The strap is drawn TAUT between its two ends: a straight line
from the ring to the O-ring, lifted only where the shorts or the thigh stand proud of it (the upper hull of what it
must clear). Hearts and rings are rigid and hang in the strap's own frame. Only the thigh band lies on the leg: a
band round the thigh in a level plane (mp_objlib.Limb, Path), open at the front where the O-ring sits.

Readings (pack front.png, back.png, left.png with a 1 cm grid, cm over the sole, 2026-11-29): ring 2.4 x 2.0 under
the loop at about 110; small heart 2.2 wide; large heart 5.2 x 4.8, 1.8 thick, centre 104.2; strap 2.3 wide; sliders
at 91.0 and 81.0; thigh band 3.4 wide, middle 77.6, level; O-ring 3.0 x 3.6; a rivet either side of it; a small ring
and a 2.4 cm heart charm under it; an adjuster frame at the back of the band.

Construction (garment review, 2026-12-06): every piece is a closed solid with its outside facing out. The hanger
under the belt loop is a denim tab sewn round the loop's bar, a D-ring in it, and a chain of eye pins, each square to
the one before: D-ring, small heart, big heart. The big heart is riveted to the strap's front. The strap comes down
plumb through its two wire keepers (91 cm, one turn; 81 cm, two turns), turns round the O-ring's top wire and back up
over itself. The thigh band (elastic, no adjuster) turns round each of the O-ring's side wires and back over itself,
riveted. The charm hangs on a jump ring from the O-ring's bottom wire. Pack 104.2 for the big heart became 103.6 to
make room for the chain.

Objects (collection HO_Top, material HO_Top, tags in HO_Region): HO_Garters (strap 40, thigh band 41, belt-loop tab
46), HO_GarterMetal (thigh hardware: O-ring, band rivets, charm ring 42; hanger: D-ring, eye pins, heart rivet 47;
keepers 48), HO_Hearts (large 43, small 44, charm 49).

  blender.cmd --background reference/game/workbench/hello-owlie.blend --python-exit-code 1
      --python tools/create_hello_owlie_garters.py -- [--save]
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

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
T0 = time.time()
MM, CM, H0 = 0.001, 0.01, 0.0068
REVIEW = ROOT / "projects/hello-owlie-top/review"
Z = lambda h_cm: h_cm * CM - H0
report = {}

body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
rig = bpy.data.objects["Armature"]
BV, BF = ml.world_mesh(body, triangles=True)
SKIN = BVHTree.FromPolygons([tuple(v) for v in BV], BF, all_triangles=True)
J = lambda n: rig.matrix_world @ rig.data.bones[n].head_local
# what the hanging pieces must clear: the skin and the shorts with what is sewn on them
_V, _F = [tuple(v) for v in BV], [tuple(f) for f in BF]
for name in ("HO_Cutoffs", "HO_Belt", "HO_Loops", "HO_PocketEdges", "HO_Fly", "HO_Eyelets"):
    v, f = ml.world_mesh(bpy.data.objects[name], triangles=True)
    n0 = len(_V)
    _V += [tuple(p) for p in v]
    _F += [tuple(i + n0 for i in t) for t in f]
SOLID = BVHTree.FromPolygons(_V, _F, all_triangles=True)
LOOPV = [bpy.data.objects["HO_Loops"].matrix_world @ v.co for v in bpy.data.objects["HO_Loops"].data.vertices]

# sizes, mm
RING_W, RING_H, RING_R = 24.0, 18.0, 1.3
SMALL_W, SMALL_T = 22.0, 7.0
BIG_W, BIG_H, BIG_T, BIG_Z = 52.0, 48.0, 18.0, 103.6   # [pack: centre 104.2; 6 mm lower for the chain above it, mine]
STRAP_W, STRAP_T = 23.0, 1.6
SLIDERS = (91.0, 81.0)
BAND_Z, BAND_W, BAND_T, GAP = 77.6, 34.0, 2.0, 1.5
O_RX, O_RY, O_R = 15.0, 18.0, 1.6
CH_RING, CH_RING_R, CH_W, CH_H, CH_T = 8.0, 1.1, 24.0, 22.0, 8.0
NOTCH = 0.24                                                      # the notch's depth as a share of a heart's height


def heart_outline(n):
    t = np.linspace(0, math.tau, n, endpoint=False)
    x = 16 * np.sin(t) ** 3
    y = 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)
    return x, y


def heart(w, h, thick, tag, n=36, rings=5):
    """A puffy heart in its own space: a across, b up, c its thickness; its bounding box centred on the origin."""
    x, y = heart_outline(n)
    x0, y0 = (x.max() + x.min()) / 2, (y.max() + y.min()) / 2
    sx, sy = w / (x.max() - x.min()), h / (y.max() - y.min())
    core = Vector((-x0 * sx, -y0 * sy, 0.0))                       # the outline's own origin: it sees the whole outline
    part = ml.Part()
    for sgn in (1, -1):
        layers = []
        for j in range(1, rings + 1):
            f = math.sin(math.pi / 2 * j / rings)
            c = sgn * thick / 2 * math.cos(math.pi / 2 * j / rings)
            layers.append([Vector(((x[k] - x0) * sx * f + core.x * (1 - f), (y[k] - y0) * sy * f + core.y * (1 - f), c)) * MM for k in range(n)])
        top = Vector((core.x, core.y, sgn * thick / 2)) * MM
        for k in range(n):
            m = (k + 1) % n
            ob.quad(part, [top, layers[0][k], layers[0][m]], Vector((0, 0, sgn)), tag)
            for j in range(rings - 1):
                ob.quad(part, [layers[j][k], layers[j][m], layers[j + 1][m], layers[j + 1][k]], Vector((0, 0, sgn)) + layers[j][k] - top * 0, tag)
    return part


def wire(curve, r, tag, sec=6):
    """A round wire of radius r swept round a closed curve of (a, b) points in the plane c = 0."""
    pts = np.array(curve, float)
    n = len(pts)
    tan = np.roll(pts, -1, 0) - np.roll(pts, 1, 0)
    tan /= np.linalg.norm(tan, axis=1, keepdims=True)
    out = np.stack([tan[:, 1], -tan[:, 0]], 1)
    rings = [[Vector((pts[i, 0] + out[i, 0] * r * math.cos(math.tau * k / sec), pts[i, 1] + out[i, 1] * r * math.cos(math.tau * k / sec),
                      r * math.sin(math.tau * k / sec))) * MM for k in range(sec)] for i in range(n)]
    part = ml.Part()
    for i in range(n):
        j = (i + 1) % n
        c = Vector((pts[i, 0], pts[i, 1], 0)) * MM
        for k in range(sec):
            m = (k + 1) % sec
            ob.quad(part, [rings[i][k], rings[j][k], rings[j][m], rings[i][m]], (rings[i][k] + rings[i][m]) / 2 - c, tag)
    return part


def oval(rx, ry, n=28):
    return [(rx * math.cos(math.tau * k / n), ry * math.sin(math.tau * k / n)) for k in range(n)]


def d_ring(w, h, n=8):
    """A D lying on its back: a straight bar on top, a half oval below. Centred on its bounding box."""
    pts = [(-w / 2 + w * i / n, h / 2) for i in range(n)]
    pts += [(w / 2 * math.cos(-math.pi * k / 20), h / 2 - h * math.sin(math.pi * k / 20)) for k in range(21)]
    return pts[:-1] if abs(pts[-1][0] - pts[0][0]) < 1e-6 else pts


def placed(part, o, r, u, n, tag=None):
    """The part's (a, b, c) set at o along right r, up u and outward n."""
    out = ml.Part()
    out.add([o + r * v.x + u * v.y + n * v.z for v in part.verts], part.faces, part.tags)
    return out


def dome(x, y, z0, r, h, tag, seg=10):
    part = ml.Part()
    c = Vector((x, y, z0 + h)) * MM
    ring = [Vector((x + r * math.cos(math.tau * k / seg), y + r * math.sin(math.tau * k / seg), z0)) * MM for k in range(seg)]
    mid = [Vector((x + 0.6 * r * math.cos(math.tau * k / seg), y + 0.6 * r * math.sin(math.tau * k / seg), z0 + 0.8 * h)) * MM for k in range(seg)]
    for k in range(seg):
        m = (k + 1) % seg
        ob.quad(part, [ring[k], ring[m], mid[m], mid[k]], Vector((0, 0, 1)), tag)
        ob.quad(part, [c, mid[k], mid[m]], Vector((0, 0, 1)), tag)
    return part


def heart_marks(w, h):
    """Where a heart(w, h) has its cleft and its tip, up its b axis from its bounding box's centre (mm)."""
    x, y = heart_outline(720)
    y0 = (y.max() + y.min()) / 2
    sy = h / (y.max() - y.min())
    return (5.0 - y0) * sy, (-17.0 - y0) * sy                      # the outline's cleft (t = 0) and tip (t = pi)


def sweep(pts, across, section, tag, out0, caps=True, scale=None):
    """A closed bar swept along a centreline: pts (world), across (one unit vector per point, the section's a axis),
    section [(a, b) mm] round its outline, b along the side the centreline bends away from; out0 says which way b
    points at the first point. Each point's b axis is square to the line and to `across`, kept turning one way, so a
    strap folded round a bar keeps the same face outward all the way round."""
    n = len(pts)
    outs = []
    for i in range(n):
        tg = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        o = across[i].cross(tg).normalized()
        ref = outs[-1] if outs else out0
        outs.append(o if o.dot(ref) >= 0 else -o)
    sc = scale or [1.0] * n
    rings = [[pts[i] + across[i] * (a * sc[i] * MM) + outs[i] * (b * MM) for a, b in section] for i in range(n)]
    part, m = ml.Part(), len(section)
    for i in range(n - 1):
        for k in range(m):
            j = (k + 1) % m
            mid = (rings[i][k] + rings[i][j]) / 2
            ob.quad(part, [rings[i][k], rings[i][j], rings[i + 1][j], rings[i + 1][k]], mid - pts[i], tag)
    if caps:
        for i, sgn in ((0, -1), (n - 1, 1)):
            tg = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized() * sgn
            c = sum(rings[i], Vector()) / m
            for k in range(m):
                ob.quad(part, [c, rings[i][k], rings[i][(k + 1) % m]], tg, tag)
    return part


def bar_section(w, t, e=0.4):
    """A flat strap's section, its corners eased by e (mm): a across, b through its thickness."""
    hw, ht = w / 2, t / 2
    return [(-hw + e, -ht), (hw - e, -ht), (hw, -ht + e), (hw, ht - e), (hw - e, ht), (-hw + e, ht), (-hw, ht - e), (-hw, -ht + e)]


def arc_wire(c, u, v, radius, r, a0, a1, tag, n=18, sec=6):
    """A round wire of radius r (mm) along an arc of a circle (centre c, radius `radius` mm) in the plane of u and v,
    from angle a0 to a1 (degrees, from u toward v), its ends closed: a bail."""
    pts = [c + (u * math.cos(math.radians(a)) + v * math.sin(math.radians(a))) * (radius * MM) for a in np.linspace(a0, a1, n)]
    w = u.cross(v).normalized()
    sec_ = [(r * math.cos(math.tau * k / sec), r * math.sin(math.tau * k / sec)) for k in range(sec)]
    return sweep(pts, [w] * n, sec_, tag, out0=(pts[0] - c).normalized())


def eye_pin(foot, E, a, v, re, tag, sec=6):
    """An eye pin: a stem from its foot (inside a heart) along v to a closed loop of radius re (mm, to the wire's
    middle) round E, in the plane of a and v; the stem's end meets the loop's wire, as a bent pin's does."""
    a = (a - v * a.dot(v)).normalized()
    loop = placed(wire(oval(re, re, 16), EYE_W, tag, sec=sec), E, a, v, a.cross(v).normalized())
    top = E - v * ((re + EYE_W) * MM)
    circ = [(EYE_W * math.cos(math.tau * k / sec), EYE_W * math.sin(math.tau * k / sec)) for k in range(sec)]
    loop.extend(sweep([foot, foot.lerp(top, 0.5), top], [a] * 3, circ, tag, out0=a.cross(v)))
    return loop


def rounded_rect(hw, hh, rc, n=5):
    """A closed curve (mm) round a rectangle of half sizes hw, hh, its corners rounded to rc."""
    pts = []
    for cx, cy, a0 in ((hw - rc, hh - rc, 0), (-hw + rc, hh - rc, 90), (-hw + rc, -hh + rc, 180), (hw - rc, -hh + rc, 270)):
        pts += [(cx + rc * math.cos(math.radians(a0 + 90 * k / n)), cy + rc * math.sin(math.radians(a0 + 90 * k / n))) for k in range(n + 1)]
    return pts


def dome_closed(c, nrm, r, h, tag, seg=12):
    """A rivet's head: a low dome of radius r and height h (mm) on its flat base at c, facing nrm."""
    u = nrm.orthogonal().normalized()
    v = nrm.cross(u).normalized()
    ring = lambda f, z: [c + (u * math.cos(math.tau * k / seg) + v * math.sin(math.tau * k / seg)) * (f * r * MM) + nrm * (z * MM) for k in range(seg)]
    rows = [ring(1.0, 0.0), ring(0.95, 0.45 * h), ring(0.7, 0.85 * h), ring(0.35, h)]
    top = c + nrm * (h * MM)
    part = ml.Part()
    for a_ in range(len(rows) - 1):
        for k in range(seg):
            m = (k + 1) % seg
            ob.quad(part, [rows[a_][k], rows[a_][m], rows[a_ + 1][m], rows[a_ + 1][k]], (rows[a_][k] + rows[a_ + 1][m]) / 2 - c + nrm * 1e-4, tag)
    for k in range(seg):
        m = (k + 1) % seg
        ob.quad(part, [top, rows[-1][k], rows[-1][m]], nrm, tag)
        ob.quad(part, [c, rows[0][k], rows[0][m]], -nrm, tag)
    return part


def orient_closed(part):
    """Each closed piece turned outward (its signed volume positive): a part placed in a mirrored frame comes out
    inside out (the straps' outer faces had been turned to the leg: garment review 2026-12-06)."""
    root = list(range(len(part.verts)))

    def find(i):
        while root[i] != i:
            root[i] = root[root[i]]
            i = root[i]
        return i
    for f in part.faces:
        for i in f[1:]:
            root[find(i)] = find(f[0])
    vol = {}
    for f in part.faces:
        p0 = part.verts[f[0]]
        for k in range(1, len(f) - 1):
            vol[find(f[0])] = vol.get(find(f[0]), 0.0) + p0.dot(part.verts[f[k]].cross(part.verts[f[k + 1]])) / 6
    flipped = 0
    for i, f in enumerate(part.faces):
        if vol.get(find(f[0]), 0.0) < 0:
            part.faces[i] = tuple(reversed(f))
            flipped += 1
    return flipped


def front_y(x, z):
    """The forward face of whatever is at (x, z): the shorts, the belt or the skin."""
    hit = SOLID.ray_cast(Vector((x, 0.6, z)), Vector((0, -1, 0)), 1.0)
    return hit[0].y if hit[0] is not None else None


# How each piece is held (the garter review, 2026-12-06: the first build connected only in projection; the source shows
# every join, projects/hello-owlie/reference/source/outfit.jpg):
# - the front belt loop's end carries a denim tab folded round the D-ring's straight bar;
# - the D-ring hangs from it, leaning out toward the hearts; the small heart hangs on its foot by an eye pin set in its
#   cleft, and the large heart hangs from an eye pin at the small heart's tip by an eye pin set in its own cleft; each
#   eye lies square to the wire through it, as a chain's links do;
# - the large heart is riveted to the strap's top end (the rivet's back on the strap's back);
# - the strap, a closed leather bar, runs down behind the O-ring's top wire, round it, and back up in front of itself
#   through the lower keeper, its end 8 mm past it; a second keeper higher up holds nothing but the strap (a slider);
# - each end of the thigh band runs under the O-ring's side wire, round it through the ring, and back over itself,
#   riveted; the band is elastic and steps on over the foot (the old adjuster at the back held nothing: taken out);
# - under the O-ring a small ring through its bottom wire carries the heart charm by its bail.
TAB_W, TAB_T = 11.0, 1.8                  # mm: the loop's tab (denim, the loop's own) [mine]
TAB_LAP = 8.0                             # mm: the tab's lap over the loop's foot [mine]
EYE_W = 0.5                               # mm: the eye pins' wire [mine]
EYE1, EYE2, EYE4 = 2.3, 1.5, 2.0          # mm: their loops (to the wire's middle): on the D-ring, between the hearts, the charm [mine]
NECK1, NECK2, NECK3, NECK4 = 3.2, 0.5, 3.9, 2.8   # mm: each eye's stem out of its heart, long enough that the heart's two
# lobes either side of a cleft stay clear of the ring through the eye (measured on heart_outline) [mine]
O_RC = 3.5                                # mm: the O-ring's corners: a rounded rectangle, its straight wires where the strap
# and the band's ends wrap it (an oval's curve cut through both) [pack: an O-ring 3.0 x 3.6; 3.9 x 4.7 with straight sides]
KEEP_R, FOLD, CR = 1.0, 19.0, 4.5         # mm: the keepers' wire, the band's turned-back end, the charm's ring [mine]
SMALL_RATIO = 22.0 / 20.3                 # the small heart's width to its height [pack: 2.2 wide]
sm = lambda k: (lambda c: c * c * (3 - 2 * c))(min(1.0, max(0.0, k)))
garters, metal, hearts = ml.Part(), ml.Part(), ml.Part()
for sgn, bone in ((1, "_L"), (-1, "_R")):
    side = "left" if sgn > 0 else "right"
    # the front belt loop on this side: where the D-ring hangs from
    lv = [p for p in LOOPV if p.y > 0.03 and 0.05 < sgn * p.x < 0.12]
    x_top = float(np.mean([p.x for p in lv]))
    z_loop = min(p.z for p in lv)
    # the thigh band's path: round the thigh in a level plane, from the O-ring at the front
    limb = ob.Limb(SKIN, [J("Hip" + bone), J("Knee" + bone)])
    s_band = limb.s_at_z(Z(BAND_Z))
    s_of = lambda phi: s_band
    x_ring = sgn * 0.094                                              # [pack: 9.5 and 9.8 cm out; one value, mine]
    phis = np.linspace(-math.pi / 2, math.pi / 2, 181)
    phi_f = float(phis[int(np.argmin([abs(limb.point(s_band, ph)[0].x - x_ring) for ph in phis]))])
    path = ob.Path(limb, s_of, phi0=phi_f)
    L = path.length / MM
    # the O-ring in the band's own frame where it sits (the band's middle and its across), so the band's ends meet its
    # straight side wires square and centred (from the limb's frame it sat 4 mm low and its corners cut the band)
    p0, ac0, d = path.at(0.0)
    up = ac0 if ac0.z > 0 else -ac0
    right = d.cross(up).normalized()
    oc0 = p0 + d * ((GAP + BAND_T + 2.4 + O_R) * MM)                # clear of the band where the thigh widens upward
    o_top0 = oc0 + up * (O_RY * MM)
    # the hang line: taut from under the loop to the O-ring's top, lifted where the shorts or thigh stand proud
    z_a, z_b = z_loop - 0.3 * MM, o_top0.z
    xz = lambda z: x_top + (o_top0.x - x_top) * (z_a - z) / (z_a - z_b)
    zs = np.linspace(z_a, z_b, 90)
    need = []
    for z in zs:
        ys = [front_y(xz(z) + dx * MM, z) for dx in (-STRAP_W / 2, 0.0, STRAP_W / 2)]
        keep_room = max([2.6 * sm(1 - abs(z - Z(h_)) / (14 * MM)) for h_ in SLIDERS])   # a keeper's back wire needs room
        need.append(max(y for y in ys if y is not None) + (2.0 + keep_room) * MM)
    pts = list(zip(-zs, need))                                        # upper hull, going down
    hull = []
    for q in pts:
        while len(hull) >= 2 and (hull[-1][0] - hull[-2][0]) * (q[1] - hull[-2][1]) - (hull[-1][1] - hull[-2][1]) * (q[0] - hull[-2][0]) >= 0:
            hull.pop()
        hull.append(q)
    hz, hy = np.array([-q[0] for q in hull])[::-1], np.array([q[1] for q in hull])[::-1]
    slope = (hy[1] - hy[0]) / (hz[1] - hz[0])

    def C(z):
        y = float(np.interp(z, hz, hy)) if z >= hz[0] else float(hy[0] + slope * (z - hz[0]))
        return Vector((xz(z), y, z))

    def frame_at(z):
        t = (C(z + 0.004) - C(z - 0.004)).normalized()
        n = (Vector((0, 1, 0)) - t * t.y).normalized()
        return C(z), n.cross(t).normalized(), t, n

    # ---- the O-ring: far enough out that the strap passes behind its top wire
    T = STRAP_T
    rho = O_R + 0.2 + T / 2
    o_b, r_b, t_b, n_b = frame_at(z_b)
    lack = ((o_top0 - d * (rho * MM)) - (C(z_b) + n_b * (T / 2 * MM))).dot(n_b)
    shift = max(0.0, -lack / max(d.dot(n_b), 0.3))
    oc = oc0 + d * shift
    W = oc + up * (O_RY * MM)
    o_bot = oc - up * (O_RY * MM)
    metal.extend(placed(wire(rounded_rect(O_RX, O_RY, O_RC), O_R, 42), oc, right, up, d))
    # ---- the strap: down behind the O-ring's top wire, round it, back up in front through the lower keeper
    z0 = Z(BIG_Z) + 10.0 * MM                                        # its top end, hidden behind the large heart
    # round the O-ring's top wire the strap lies square to it: its last 15 mm turn to the wire's own frame (along the
    # wire, `right`; round it, `up` and `d`), or its edges cut the wire where the two were not parallel
    delta = (W - d * (rho * MM)) - (C(z_b) + n_b * (T / 2 * MM))
    BL = 25.0
    rgt = right if right.dot(r_b) > 0 else -right
    up_w = (up - rgt * up.dot(rgt)).normalized()
    d_w = (d - rgt * d.dot(rgt)).normalized()
    plumb = lambda z, side_: W + d_w * (side_ * rho * MM) + up_w * ((z - z_b) / up_w.z)   # straight up from the wrap

    def A_at(z):
        o_, r_, t_, n_ = frame_at(z)
        k = sm((z_b + BL * MM - z) / (BL * MM))
        return (o_ + n_ * (T / 2 * MM)) * (1 - k) + plumb(z, -1) * k, (r_ * (1 - k) + rgt * k).normalized(), n_

    z_end = Z(SLIDERS[1]) + (KEEP_R + 9.0) * MM
    line, acr = [], []
    for z in np.linspace(z0, z_b, max(12, int((z0 - z_b) / (3 * MM)))):
        q, r_, _ = A_at(z)
        line.append(q)
        acr.append(r_)
    for ph in np.linspace(0.0, math.pi, 13)[1:]:
        line.append(W - d_w * (rho * MM * math.cos(ph)) - up_w * (rho * MM * math.sin(ph)))
        acr.append(rgt)
    for z in np.linspace(z_b, z_end, max(8, int((z_end - z_b) / (2 * MM))))[1:]:
        q, r_, n_ = A_at(z)
        kb = sm((z - z_b) / (22 * MM))
        line.append((q + n_ * ((T + 0.2) * MM)) * kb + plumb(z, 1) * (1 - kb))
        acr.append(r_)
    garters.extend(sweep(line, acr, bar_section(STRAP_W, T), 40, out0=frame_at(z0)[3]))
    length = sum((line[i + 1] - line[i]).length for i in range(len(line) - 1)) / MM
    for h_cm, layers in ((SLIDERS[0], 1), (SLIDERS[1], 2)):          # the keepers: closed frames round the strap
        o_, r_, t_, n_ = frame_at(Z(h_cm))
        depth = layers * T + (layers - 1) * 0.2
        ring_ = rounded_rect(STRAP_W / 2 + 0.6 + KEEP_R, depth / 2 + 0.5 + KEEP_R, KEEP_R + 0.6)
        metal.extend(placed(wire(ring_, KEEP_R, 48), o_ + n_ * (depth / 2 * MM), r_, n_, t_))
    # ---- the large heart, riveted to the strap's top end
    o, r, t, n = frame_at(Z(BIG_Z))
    big_c = o + n * ((T + 0.2 + BIG_T / 2) * MM)
    hearts.extend(placed(heart(BIG_W, BIG_H, BIG_T, 43), big_c, r, t, n))
    metal.extend(dome_closed(o - n * (0.05 * MM), -n, 3.5, 0.9, 47))
    cl_b, _ = heart_marks(BIG_W, BIG_H)
    big_cleft = big_c + t * (cl_b * MM)
    E3 = big_cleft + t * ((NECK3 + EYE_W + EYE2) * MM)
    metal.extend(eye_pin(big_cleft - t * (3.0 * MM), E3, n, t, EYE2, 47))       # square to the heart: no lobe in its way
    # ---- the tab on the loop's end, folded round the D-ring's bar
    o_l, r_l, t_l, n_l = frame_at(z_a)
    O_t = Vector((x_top, 0.0, z_loop + 3.0 * MM))
    face = [Vector((x_top + dx * MM, front_y(x_top + dx * MM, z_loop + dz * MM) or -1.0, z_loop + dz * MM))
            for dx in (-TAB_W / 2, 0.0, TAB_W / 2) for dz in (8.0, 5.0, 3.0, 1.5, 0.0, -3.0, -7.0, -11.0)]
    # its top laps TAB_LAP mm over the belt loop's foot, covering the loop's cut end, bar-tacked through both: clear of
    # the loop there as of the shorts, and put back to that height after the push (pushed out along the strap's leaning
    # normal it had dropped 1.4 mm and hung under the loop, joined to nothing; at a 3 mm lap it caught only a sliver of
    # the loop's square end: the garment reviewer, 2026-12-06)
    face += [q for q in LOOPV if abs(q.x - x_top) < (TAB_W / 2 + 1.0) * MM and z_loop - 1.0 * MM < q.z < z_loop + (TAB_LAP + 2.0) * MM]
    O_t = O_t + n_l * max((q - O_t).dot(n_l) for q in face)
    O_t = O_t + t_l * ((z_loop + TAB_LAP * MM - O_t.z) / t_l.z)
    rho_t = RING_R + 0.2 + TAB_T / 2
    w_b, s_c = 0.2 + TAB_T / 2, TAB_LAP + 4.0                 # the fold 4 mm under the loop's end, as before
    w_c = w_b + rho_t
    w_f = w_b + TAB_T + 0.2
    # A straight tab: it lies on the loop over the top 3 mm of its lap, where it is bar-tacked through the loop, and
    # covers the loop's cut end below, where the loop's foot curves back to the shorts (up to 2.9 mm behind it). A
    # tab laid on the loop's curve at every height crossed itself at the fold (2026-12-06).
    P = lambda s_, w_: O_t - t_l * (s_ * MM) + n_l * (w_ * MM)
    tab = [P(s_, w_f + (w_c + rho_t - w_f) * sm((s_ - (s_c - 5.5)) / 4.0)) for s_ in np.linspace(0.0, s_c, 12)]
    tab += [P(s_c + rho_t * math.sin(ph), w_c + rho_t * math.cos(ph)) for ph in np.linspace(0.0, math.pi, 13)[1:]]
    tab += [P(s_, w_b) for s_ in np.linspace(s_c, 0.0, 8)[1:]]
    garters.extend(sweep(tab, [r_l] * len(tab), bar_section(TAB_W, TAB_T), 46, out0=n_l))
    # riveted through both layers and the loop's foot, 2.5 mm under the tab's top (the reviewer, 2026-12-06: nothing
    # visible fastened the lap; the thigh band's ends are riveted the same way)
    metal.extend(dome_closed(P(2.5, w_f + TAB_T / 2 + 0.05), n_l, 2.4, 0.8, 47))
    # ---- the D-ring, its bar in the tab's fold, leaning out toward the hearts
    bar_c = P(s_c, w_c)
    v_ = E3 - bar_c
    dD = (v_ - r_l * v_.dot(r_l)).normalized()
    metal.extend(placed(wire(d_ring(RING_W, RING_H), RING_R, 47), bar_c + dD * (RING_H / 2 * MM), r_l, -dD, r_l.cross(dD).normalized()))
    # the eye hangs from the D's lowest point toward the hearts, not its nominal foot: the D leans, so its curve's
    # extreme along the chain's line lies off the foot (2026-12-06, 12 crossings with the eye after the tab re-level)
    c_D = bar_c + dD * (RING_H / 2 * MM)
    d_pts = [c_D + r_l * (x * MM) - dD * (y * MM) for x, y in d_ring(RING_W, RING_H, n=32)]
    P_D = bar_c + dD * (RING_H * MM)
    for _ in range(4):
        u_try = (E3 - P_D).normalized()
        P_D = max(d_pts, key=lambda q: q.dot(u_try))
    # ---- the chain: the small heart on the D-ring's foot, the large heart on the small one's tip
    u_c = (E3 - P_D).normalized()
    up_c = -u_c
    r_s = (r - u_c * r.dot(u_c)).normalized()
    n_s = r_s.cross(u_c).normalized()
    k_h = heart_marks(1.0, 1.0)[0] - heart_marks(1.0, 1.0)[1]
    fixed = (-(RING_R + EYE_W + 0.1) + EYE1 + (EYE1 + EYE_W + NECK1) + (NECK2 + EYE_W + EYE2) + EYE2 - (2 * EYE_W + 0.1) + EYE2)
    small_h = ((E3 - P_D).length / MM - fixed) / k_h
    small_w = small_h * SMALL_RATIO
    E1 = P_D + up_c * ((RING_R + EYE_W + 0.1 - EYE1) * MM)                  # its top wire on the D-ring's foot
    s_cleft = E1 - up_c * ((EYE1 + EYE_W + NECK1) * MM)
    metal.extend(eye_pin(s_cleft - up_c * (3.0 * MM), E1, n_s, up_c, EYE1, 47))
    s_cl, s_tp = heart_marks(small_w, small_h)
    s_cen = s_cleft - up_c * (s_cl * MM)
    hearts.extend(placed(heart(small_w, small_h, SMALL_T, 44, n=28, rings=4), s_cen, r_s, up_c, n_s))
    s_tip = s_cen + up_c * (s_tp * MM)
    E2 = s_tip - up_c * ((NECK2 + EYE_W + EYE2) * MM)
    metal.extend(eye_pin(s_tip + up_c * (3.0 * MM), E2, r_s, -up_c, EYE2, 47))
    chain_gap = ((E2 - up_c * (EYE2 * MM) + up_c * ((2 * EYE_W + 0.1) * MM)) - (E3 + t * (EYE2 * MM))).length / MM
    # ---- the thigh band: each end under the O-ring's side wire, round it and back over itself, riveted
    TB = BAND_T
    rb = O_R + 0.2 + TB / 2
    ends = []
    for sw in (1, -1):
        Wc = oc + right * (sw * O_RX * MM)
        best = None
        for x in list(np.arange(0.0, 60.0, 0.25)) + list(np.arange(L - 60.0, L, 0.25)):
            c_, ac_, o_ = path.at(x * MM)
            off = Wc - c_
            dist = (off - o_ * off.dot(o_)).length
            if best is None or dist < best[0]:
                best = (dist, x, off.dot(o_) / MM - GAP)
        ends.append(best)
    (_, xa, za), (_, xb, zb2) = sorted(ends, key=lambda e: e[1])

    def main_z(x):
        return TB / 2 + (za - rb - TB / 2) * sm((xa + 10.0 - x) / 10.0) + (zb2 - rb - TB / 2) * sm((x - (xb - 10.0)) / 10.0)

    # The turned-back layer is the band under it offset along that band's own normal, not straight up: offset straight
    # up, the two layers' sloped stretches came closer than their thickness where the band rises to the wire and passed
    # through each other (96 crossings, 2026-12-06). It opens to the wire's diameter over the last 8 mm.
    def _fold_curve(x_w, sgn_):
        pts = []
        for x in np.arange(0.0, FOLD + 6.0, 0.25):
            x = x_w + sgn_ * x
            s_ = (main_z(x + 0.05) - main_z(x - 0.05)) / 0.1
            nl = math.hypot(s_, 1.0)
            off = TB + 0.5 + (2 * rb - TB - 0.5) * sm(1 - abs(x - x_w) / 8.0)
            pts.append((x - s_ / nl * off, main_z(x) + off / nl))
        pts.sort()
        return np.array([q[0] for q in pts]), np.array([q[1] for q in pts])
    _folds = {xa: _fold_curve(xa, 1), xb: _fold_curve(xb, -1)}

    def fold_z(x, x_w):
        fx, fz = _folds[x_w]
        return float(np.interp(x, fx, fz))

    # one x grid for both layers near each end, 1 mm apart, so the turned-back layer and the band under it are laid
    # through the same frames (3 mm apart, the band's edge rose 0.7 mm into the layer over it between samples)
    band = [(x, fold_z(x, xa)) for x in np.linspace(xa + FOLD, xa, int(FOLD) + 1)]
    band += [(xa - rb * math.sin(ph), za + rb * math.cos(ph)) for ph in np.linspace(0.0, math.pi, 13)[1:-1]]
    band += [(x, main_z(x)) for x in sorted(set([round(v, 3) for v in list(np.arange(xa, xa + FOLD + 2, 1.0)) + list(np.arange(xa + FOLD + 2, xb - FOLD - 2, 3.0))
                                                    + list(np.arange(xb - FOLD - 2, xb, 1.0)) + [xb]]))]
    band += [(xb + rb * math.sin(ph), zb2 - rb * math.cos(ph)) for ph in np.linspace(0.0, math.pi, 13)[1:-1]]
    band += [(x, fold_z(x, xb)) for x in np.linspace(xb, xb - FOLD, int(FOLD) + 1)]
    wpt = lambda x, z: path.wear(Vector((x * MM, 0.0, z * MM)), gap=GAP * MM)
    # Near each side wire the band is laid in the O-ring's own flat frame, round the wire's real centre: laid along the
    # thigh's curved path it came 0.3 mm into the wire (2026-12-06). It blends back to the path within 8 mm.
    wires = []
    for x_w, z_c in ((xa, za), (xb, zb2)):
        Wc = min((oc + right * (O_RX * MM), oc - right * (O_RX * MM)), key=lambda q: (q - path.at(x_w * MM)[0]).length)
        along = (path.at((x_w + 1.0) * MM)[0] - path.at((x_w - 1.0) * MM)[0])
        along = right if along.dot(right) > 0 else -right               # the ring's own across: square to the wire and to d
        wires.append((x_w, z_c, Wc, along))

    def band_pt(x, z):
        q, ac = wpt(x, z), path.at(x * MM)[1]
        for x_w, z_c, Wc, along in wires:
            k = sm(1 - abs(x - x_w) / 8.0) if abs(x - x_w) < 8.0 else 0.0
            if (x - x_w) * (x_w - L / 2) > 0:                          # past the wire, into the ring: all in its frame
                k = 1.0
            if k > 0:
                q = q.lerp(Wc + along * ((x - x_w) * MM) + d * ((z - z_c) * MM), k)
                ac = ac.lerp(up if ac.dot(up) > 0 else -up, k).normalized()
        return q, ac

    narrow = lambda x: 1 - (6.0 / BAND_W) * max(sm((xa + 12.0 - x) / 8.0), sm((x - (xb - 12.0)) / 8.0))
    placed_band = [band_pt(x, z) for x, z in band]
    garters.extend(sweep([q for q, _ in placed_band], [ac for _, ac in placed_band], bar_section(BAND_W, TB), 41,
                         out0=path.at(band[0][0] * MM)[2], scale=[narrow(x) for x, _ in band]))
    for x_w, sgn_ in ((xa, 1), (xb, -1)):
        x_r = x_w + sgn_ * (FOLD - 5.5)                                 # on the flat, past where the band rises to the wire
        metal.extend(dome_closed(wpt(x_r, fold_z(x_r, x_w) + TB / 2 + 0.3), path.at(x_r * MM)[2], 3.0, 1.2, 42))
    # ---- under the O-ring: a small ring through its bottom wire, and the heart charm on its bail
    dn = Vector((0, 0, -1))
    fwd = (d - dn * d.dot(dn)).normalized()
    rt = fwd.cross(-dn).normalized()
    cr_top = o_bot - dn * ((O_R + CH_RING_R + 0.1) * MM)
    metal.extend(placed(wire(oval(CR, CR, 20), CH_RING_R, 42), cr_top + dn * (CR * MM), fwd, -dn, rt))
    E4 = cr_top + dn * (2 * CR * MM) - dn * ((CH_RING_R + EYE_W + 0.1) * MM) + dn * (EYE4 * MM)
    ch_cleft = E4 + dn * ((EYE4 + EYE_W + NECK4) * MM)
    metal.extend(eye_pin(ch_cleft + dn * (3.0 * MM), E4, rt, -dn, EYE4, 42))
    c_cl, _ = heart_marks(CH_W, CH_H)
    hearts.extend(placed(heart(CH_W, CH_H, CH_T, 49, n=28, rings=4), ch_cleft + dn * (c_cl * MM), rt, -dn, fwd))
    report[side] = dict(band_mm=round(L, 1), strap_mm=round(length, 1), small_heart_mm=[round(small_w, 1), round(small_h, 1)],
                        chain_closes_mm=round(chain_gap, 2), d_ring_lean_deg=round(math.degrees(math.acos(max(-1, min(1, -dD.dot(t_l))))), 1),
                        loop_bottom_cm=round((z_loop + H0) * 100, 1), o_ring_cm=round((oc.z + H0) * 100, 1),
                        o_ring_let_out_mm=round(shift / MM, 1), band_wraps_mm=dict(at=[round(xa, 1), round(xb, 1)], out=[round(za, 1), round(zb2, 1)]),
                        heart_off_cloth_mm=round((big_c.y - front_y(big_c.x, big_c.z)) / MM, 1))

made, tris = {}, {}
for name, part, sharp in (("HO_Garters", garters, 50), ("HO_GarterMetal", metal, 40), ("HO_Hearts", hearts, 60)):
    ob.weld(part)
    report.setdefault("turned_outward_faces", {})[name] = orient_closed(part)
    ml.tidy(part)
    obj, n = ml.make_object(name, part, "HO_Top", "HO_Top", tag_attr="HO_Region", sharp_angle=sharp)
    made[name], tris[name] = part, n

names = list(made) + ["HO_Cutoffs", "HO_Belt", "HO_Loops", "HO_Buckle", "HO_Eyelets", "HO_PocketEdges", "HO_Fly"]
meshes = {n: ml.world_mesh(bpy.data.objects[n], True) for n in names}
own, pairs = ml.crossings(meshes)
report["self_crossings"] = {k: v for k, v in own.items() if v and k in made}
report["crossing_pairs"] = {f"{a} x {b}": v for (a, b), v in pairs.items() if a in made or b in made}
# through the skin?
inside = 0
for name in made:
    for v in bpy.data.objects[name].data.vertices:
        p = bpy.data.objects[name].matrix_world @ v.co
        hit = SKIN.find_nearest(p)
        if (p - hit[0]).dot(hit[1]) < 0:
            inside += 1
report["vertices_inside_skin"] = inside
report["tris"] = tris
report["seconds"] = round(time.time() - T0, 1)
REVIEW.mkdir(parents=True, exist_ok=True)
(REVIEW / "stage3-garters.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
for k, v in report.items():
    print(f"OUT {k}: {v}")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
