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

Objects (collection HO_Top, material HO_Top, tags in HO_Region): HO_Garters (strap 40, thigh band 41), HO_GarterMetal
42, HO_Hearts (large 43, small and charm 44).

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
RING_W, RING_H, RING_R = 24.0, 20.0, 1.3
SMALL_W, SMALL_T = 22.0, 7.0
BIG_W, BIG_H, BIG_T, BIG_Z = 52.0, 48.0, 18.0, 104.2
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


def front_y(x, z):
    """The forward face of whatever is at (x, z): the shorts, the belt or the skin."""
    hit = SOLID.ray_cast(Vector((x, 0.6, z)), Vector((0, -1, 0)), 1.0)
    return hit[0].y if hit[0] is not None else None


garters, metal, hearts = ml.Part(), ml.Part(), ml.Part()
for sgn, bone in ((1, "_L"), (-1, "_R")):
    side = "left" if sgn > 0 else "right"
    # the front belt loop on this side: where the ring hangs from
    lv = [p for p in LOOPV if p.y > 0.03 and 0.05 < sgn * p.x < 0.12]
    x_top = float(np.mean([p.x for p in lv]))
    z_loop = min(p.z for p in lv)
    # the thigh band: a band round the thigh in a level plane, open at the front for the O-ring
    limb = ob.Limb(SKIN, [J("Hip" + bone), J("Knee" + bone)])
    s_band = limb.s_at_z(Z(BAND_Z))
    s_of = lambda phi: s_band
    x_ring = sgn * 0.094                                              # [pack: 9.5 and 9.8 cm out; one value, mine]
    phis = np.linspace(-math.pi / 2, math.pi / 2, 181)
    phi_f = float(phis[int(np.argmin([abs(limb.point(s_band, ph)[0].x - x_ring) for ph in phis]))])
    path = ob.Path(limb, s_of, phi0=phi_f)
    L = path.length / MM
    cut = O_RX - 4.0                                                  # the band ends under the ring's side wires
    flat = ob.flat_strap(L - 2 * cut, BAND_W, BAND_T, 41, 41, ease_mm=0.5)
    wear = lambda q: path.wear(Vector((q.x + cut * MM, q.y, q.z)), gap=GAP * MM)
    garters.extend(ob.worn(flat, wear))
    for xr in (9.0, L - 2 * cut - 9.0):                               # a rivet at each end
        metal.extend(ob.worn(dome(xr, 0.0, BAND_T + 0.15, 3.6, 1.3, 42), wear))
    frame = ob.moved(ob.flat_frame(26.0, 42.0, 2.6, 2.2, BAND_T + 0.3, 42), (L - 2 * cut) / 2 * MM, 0.0)   # the adjuster, behind
    metal.extend(ob.worn(frame, wear))
    # the O-ring, lying on the thigh in the band's gap
    p0, d = limb.point(s_band, phi_f)
    a = limb.frame(s_band)[1]
    up = (-a - d * (-a).dot(d)).normalized()
    right = d.cross(up).normalized()
    oc = p0 + d * ((GAP + BAND_T + 2.4 + O_R) * MM)                # clear of the band where the thigh widens upward
    metal.extend(placed(wire(oval(O_RX, O_RY), O_R, 42), oc, right, up, d))
    o_top, o_bot = oc + up * (O_RY * MM), oc - up * (O_RY * MM)
    # the hang line: taut from under the loop to the O-ring's top, lifted where the shorts or thigh stand proud
    z_a, z_b = z_loop - 0.3 * MM, o_top.z
    xz = lambda z: x_top + (o_top.x - x_top) * (z_a - z) / (z_a - z_b)
    zs = np.linspace(z_a, z_b, 90)
    need = []
    for z in zs:
        ys = [front_y(xz(z) + dx * MM, z) for dx in (-STRAP_W / 2, 0.0, STRAP_W / 2)]
        need.append(max(y for y in ys if y is not None) + 2.0 * MM)
    need[-1] = max(need[-1], o_top.y + (O_R + 1.2) * MM)              # over the O-ring's top wire
    pts = list(zip(-zs, need))                                        # upper hull, going down
    hull = []
    for q in pts:
        while len(hull) >= 2 and (hull[-1][0] - hull[-2][0]) * (q[1] - hull[-2][1]) - (hull[-1][1] - hull[-2][1]) * (q[0] - hull[-2][0]) >= 0:
            hull.pop()
        hull.append(q)
    hz, hy = np.array([-q[0] for q in hull])[::-1], np.array([q[1] for q in hull])[::-1]
    slope = (hy[1] - hy[0]) / (hz[1] - hz[0])                         # below the O-ring's top the line carries straight on

    def C(z):
        y = float(np.interp(z, hz, hy)) if z >= hz[0] else float(hy[0] + slope * (z - hz[0]))
        return Vector((xz(z), y, z))

    def frame_at(z):
        t = (C(z + 0.004) - C(z - 0.004)).normalized()
        n = (Vector((0, 1, 0)) - t * t.y).normalized()
        return C(z), n.cross(t).normalized(), t, n

    # the ring under the loop
    ring_c = z_a - (RING_R + RING_H / 2) * MM
    o, r, t, n = frame_at(ring_c)
    metal.extend(placed(wire(d_ring(RING_W, RING_H), RING_R, 42), o + n * ((RING_R + 0.3) * MM), r, t, n))
    ring_low = o + n * ((RING_R + 0.3) * MM) - t * ((RING_H / 2 + RING_R) * MM)
    # the large heart, in front of the strap's top; the small heart leans from the ring to its notch
    o, r, t, n = frame_at(Z(BIG_Z))
    big_c = o + n * ((STRAP_T + 0.6 + BIG_T / 2) * MM)
    hearts.extend(placed(heart(BIG_W, BIG_H, BIG_T, 43), big_c, r, t, n))
    notch = big_c + t * ((BIG_H / 2 - NOTCH * BIG_H + 1.5) * MM)
    top = ring_low - t * (0.6 * MM) + n * (SMALL_T / 2 * MM)
    su = (top - notch).normalized()
    sn = (n - su * n.dot(su)).normalized()
    small_h = (top - notch).length / MM
    hearts.extend(placed(heart(SMALL_W, small_h, SMALL_T, 44, n=28, rings=4), (top + notch) / 2, sn.cross(su).normalized(), su, sn))
    # the strap: made flat, worn along the hang line from behind the large heart to just past the O-ring's top wire
    z0, z1 = Z(BIG_Z), z_b - 7.0 * MM
    length = sum((C(z0 + (z1 - z0) * (i + 1) / 60) - C(z0 + (z1 - z0) * i / 60)).length for i in range(60)) / MM
    strap = ob.flat_strap(length, STRAP_W, STRAP_T, 40, 40, ease_mm=0.4)

    def hang(q):
        o_, r_, t_, n_ = frame_at(z0 + (z1 - z0) * (q.x / MM) / length)
        return o_ + r_ * q.y + n_ * q.z

    garters.extend(ob.worn(strap, hang))
    for h_cm in SLIDERS:                                              # two sliders: a frame over the strap
        o, r, t, n = frame_at(Z(h_cm))
        metal.extend(placed(ob.flat_frame(STRAP_W + 6.0, 12.0, 2.2, 1.8, STRAP_T + 0.3, 42), o, r, t, n))
    # under the O-ring: a small ring and a heart charm, hanging plumb
    dn = Vector((0, 0, -1))
    fwd = (d - dn * d.dot(dn)).normalized()
    rt = fwd.cross(-dn).normalized()
    rc = o_bot + dn * ((O_R + 0.5 + CH_RING + CH_RING_R) * MM)
    metal.extend(placed(wire(oval(CH_RING, CH_RING, 20), CH_RING_R, 42), rc, rt, -dn, fwd))
    cc = rc + dn * ((CH_RING + CH_RING_R + 0.5 + CH_H / 2) * MM)
    hearts.extend(placed(heart(CH_W, CH_H, CH_T, 44, n=28, rings=4), cc, rt, -dn, fwd))
    # keep the charm and its ring clear of the thigh
    report[side] = dict(band_mm=round(L, 1), strap_mm=round(length, 1), small_heart_mm=round(small_h, 1),
                        loop_bottom_cm=round((z_loop + H0) * 100, 1), o_ring_cm=round((oc.z + H0) * 100, 1),
                        hang_line_lifted_mm=round(float(max(np.interp(zs, hz, hy) - (need[0] + (need[-1] - need[0]) * (z_a - zs) / (z_a - z_b)))) / MM, 1),
                        heart_off_cloth_mm=round((big_c.y - front_y(big_c.x, big_c.z)) / MM, 1))

made, tris = {}, {}
for name, part, sharp in (("HO_Garters", garters, 50), ("HO_GarterMetal", metal, 40), ("HO_Hearts", hearts, 60)):
    ob.weld(part)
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
