"""Gladiatrix Outfit, reference-pack step 6: plain block-out shells from projects/gladiatrix/reference/pack/edges.json.

Run on a HUM_F workbench, then tools/refpack_clay.py in the same session (saves nothing):
  blender.cmd --background reference/game/workbench/kunoichi.blend --python tools/create_gladiatrix_blockout.py
      --python tools/refpack_clay.py -- --clay-pack=reference/game/gladiatrix/refpack/views --clay-out=<png>
      --clay-pieces=GX_Skirt,GX_Belt,... --clay-z=0,150

Hanging cloth is built on the tape-measure line: the convex hull of the body's slice at each height, never the skin.
The drapes hang straight down from the hip hull (cloth falls from what holds it) and flare by the measured stand-off.
"""
import math
import bmesh
import bpy
import numpy as np

scene = bpy.context.scene
body = next(o for o in scene.objects if o.type == "MESH" and o.name.endswith("_NKD_Body_A_Mesh"))
V_ALL = np.array([body.matrix_world @ v.co for v in body.data.vertices])
ARMG = {g.index for g in body.vertex_groups if any(k in g.name for k in ("Shoulder", "Elbow", "Wrist", "Finger", "ArmRoll", "Hand"))}
IS_ARM = np.array([sum(e.weight for e in v.groups if e.group in ARMG) > 0.5 for v in body.data.vertices])
V = V_ALL[~IS_ARM]                                           # the trunk and legs: what hanging cloth is measured on
ARM = V_ALL[IS_ARM]
SOLE = V[:, 2].min()
for o in list(scene.objects):
    if o.type == "MESH" and o is not body and not o.name.startswith("GX_"):
        o.hide_render = True
N = 96
TH = np.linspace(0, 2 * math.pi, N, endpoint=False)        # 0 = front (+y), 90 deg = +x


def zw(cm): return SOLE + cm / 100


def hull(p):
    p = np.unique(p.round(5), axis=0); p = p[np.lexsort((p[:, 1], p[:, 0]))]
    def half(pts):
        h = []
        for q in pts:
            while len(h) >= 2 and np.cross(h[-1] - h[-2], q - h[-2]) <= 0: h.pop()
            h.append(q)
        return h
    lo, up = half(p), half(p[::-1]); return np.array(lo[:-1] + up[:-1])


def ring(zcm, xmax=0.30, sel=None):
    zcm = float(zcm)
    """Hull of the body slice at zcm, sampled by angle from a fixed centre: (N,2) points."""
    for tol in (0.006, 0.012, 0.02):
        s = V[(abs(V[:, 2] - zw(zcm)) < tol) & (abs(V[:, 0]) < xmax)]
        if sel is not None: s = s[sel(s)]
        if len(s) >= 8: break
    assert len(s) >= 3, ('empty slice', zcm)
    h = hull(s[:, :2]); c = h.mean(0)
    out = []
    for t in TH:
        d = np.array([math.sin(t), math.cos(t)]); best = None
        for a, b in zip(h, np.roll(h, -1, 0)):
            e = b - a; m = np.array([[d[0], -e[0]], [d[1], -e[1]]])
            if abs(np.linalg.det(m)) < 1e-12: continue
            r, u = np.linalg.solve(m, a - c)
            if r > 0 and -1e-6 <= u <= 1 + 1e-6: best = r if best is None else max(best, r)
        if best is None:                                    # ray through a vertex: take the hull point nearest the ray
            best = max(float((h - c) @ d), 0.01)
        out.append(c + d * best)
    return np.array(out), c


def radius_table(z0=80, z1=140, step=0.5):
    """Torso hull radius by (height, angle) from one fixed centre, smoothed over 3 cm and 15 degrees: single slices of
    a 9k-vertex body are too sparse to give a smooth ring."""
    zs = np.arange(z0, z1 + step / 2, step); c0 = ring(100)[1]
    T = []
    for z in zs:
        s = V[(abs(V[:, 2] - zw(z)) < 0.01) & (abs(V[:, 0]) < 0.30)]
        h = hull(s[:, :2]); rr = []
        for t in TH:
            d = np.array([math.sin(t), math.cos(t)]); best = 0.0
            for a, b in zip(h, np.roll(h, -1, 0)):
                e = b - a; m = np.array([[d[0], -e[0]], [d[1], -e[1]]])
                if abs(np.linalg.det(m)) < 1e-12: continue
                r, u = np.linalg.solve(m, a - c0)
                if r > 0 and -1e-6 <= u <= 1 + 1e-6: best = max(best, r)
            rr.append(best)
        T.append(rr)
    T = np.array(T)
    k = np.ones(7) / 7
    T = np.apply_along_axis(lambda c: np.convolve(np.pad(c, 3, mode="edge"), k, "valid"), 0, T)
    T = np.apply_along_axis(lambda r: np.convolve(np.r_[r[-2:], r, r[:2]], np.ones(5) / 5, "valid"), 1, T)
    return zs, T, c0


def grid(name, P, closed=True, thick=0.004):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    R, C = P.shape[:2]; vs = [[bm.verts.new(P[i, j]) for j in range(C)] for i in range(R)]
    for i in range(R - 1):
        for j in range(C if closed else C - 1):
            k = (j + 1) % C; bm.faces.new((vs[i][j], vs[i][k], vs[i + 1][k], vs[i + 1][j]))
    bm.to_mesh(me); ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob)
    if thick:
        m = ob.modifiers.new("t", "SOLIDIFY"); m.thickness = thick; m.offset = 1
    return ob


def shell(name, ztop, zbot, off, ang=None, rows=24, hang_from=None, thick=0.004):
    """Surface between ztop(th) and zbot(th) (cm) on the hull, offset off(z, th) metres outward.
    hang_from: cm height whose hull the cloth hangs straight down from (below it the hull is not followed)."""
    js = range(N) if ang is None else [j for j in range(N) if ang(TH[j])]
    def rz(z):
        r = np.array([np.interp(z, RZ, RT[:, j]) for j in range(N)])
        return C0 + np.stack([np.sin(TH), np.cos(TH)], 1) * r[:, None], C0
    P = np.zeros((rows, len(js), 3))
    for c, j in enumerate(js):
        t = TH[j]
        for i in range(rows):
            z = ztop(t) + (zbot(t) - ztop(t)) * i / (rows - 1)
            hz = z if hang_from is None else max(z, hang_from)
            pts, cen = rz(hz); p = pts[j]; d = (p - cen) / np.linalg.norm(p - cen)
            o = off(z, t)
            if isinstance(o, tuple):                            # (radial, sideways): sideways pushes along x only
                q = p + d * o[0] + np.array([math.copysign(o[1], math.sin(t)), 0.0])
            else:
                q = p + d * o
            P[i, c] = (q[0], q[1], zw(z))
    return grid(name, P, closed=ang is None, thick=thick)


RZ, RT, C0 = radius_table()
fr = lambda t: max(0.0, math.cos(t))                       # 1 at the centre front, 0 from the sides back
# mini skirt: belt bottom down to the hem (92.5 level, dipping to 88.5 at the centre front); 0.5 cm off at the top, 5 at the hem
top = lambda t: 110 - 3.5 * fr(t) ** 6 + 0.5 * (1 - fr(t))
hem = lambda t: 92.5 - 4 * fr(t) ** 8
shell("GX_Skirt", top, hem, lambda z, t: 0.005 + 0.045 * ((110 - z) / 18) ** 1.5)
shell("GX_Belt", lambda t: 110 + 4 * (1 - fr(t)) + 1.5 * max(0, -math.cos(t)), lambda t: 106.5 + 3.5 * (1 - fr(t) ** 6), lambda z, t: 0.007, thick=0.006)
# drapes: one per side, from the belt over the side arc, hanging straight from the hip hull (z 100) and flaring
SO = [(108, 0.012), (100, 0.03), (80, 0.074), (60, 0.157), (50, 0.17), (20, 0.17)]
so = lambda z: float(np.interp(z, [p[0] for p in SO][::-1], [p[1] for p in SO][::-1]))
for s, cx in (("L", 0.5 * math.pi), ("R", 1.5 * math.pi)):
    dth = lambda t, cx=cx: abs((t - cx + math.pi) % (2 * math.pi) - math.pi)
    a = lambda t, dth=dth: dth(t) < math.radians(34)
    shell("GX_Drape" + s, lambda t: 109, lambda t, dth=dth: 26.5 + 14 * dth(t) / math.radians(34), lambda z, t: (0.012 + 0.03 * min(1, (108 - z) / 40), max(0.0, so(z) - 0.012)), ang=a, rows=40, hang_from=100, thick=0.003)
# hip plates: a shield over each hip, top 116, point 98
for s, cx in (("L", 0.5 * math.pi), ("R", 1.5 * math.pi)):
    a = lambda t, cx=cx: abs((t - cx + math.pi) % (2 * math.pi) - math.pi) < math.radians(28)
    shell("GX_HipPlate" + s, lambda t: 115, lambda t, cx=cx: 98 + 13 * abs((t - cx + math.pi) % (2 * math.pi) - math.pi) / math.radians(28), lambda z, t: (0.020 + 0.03 * min(1, max(0, 108 - z) / 40), max(0.0, so(z) - 0.012)), ang=a, rows=12, thick=0.004)
# under-bust band: front plate 130-136 at the sides, back band 132.6-134.3
shell("GX_Band", lambda t: 134.3 + 1.7 * fr(t) ** 0.5, lambda t: 132.6 - 2.6 * fr(t) ** 0.5 - 0.5 * fr(t) ** 12, lambda z, t: 0.003, rows=6, thick=0.004)


def region_shell(name, keep, off, thick=0.003):
    me = body.data.copy(); ob = bpy.data.objects.new(name, me); ob.matrix_world = body.matrix_world; scene.collection.objects.link(ob)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    mw = body.matrix_world
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keep(mw @ v.co)], context="VERTS")
    bm.normal_update()
    for v in bm.verts: v.co += v.normal * off
    bm.to_mesh(me); ob.modifiers.clear(); ob.vertex_groups.clear()
    m = ob.modifiers.new("t", "SOLIDIFY"); m.thickness = thick; m.offset = 1
    return ob


# cups: front of the bust above the band, top a low curve
cups = region_shell("GX_Cups", lambda p: p.y > -0.01 and zw(134.5) < p.z < zw(141.5 + 2.5 * min(1, abs(p.x) / 0.09)) and abs(p.x) < 0.165, 0.006)
sm = cups.modifiers.new("s", "SMOOTH"); sm.factor = 0.5; sm.iterations = 6
cups.modifiers.move(len(cups.modifiers) - 1, 0)
# pauldrons: shells over each shoulder cap
for sx in (1, -1):
    c = np.array([sx * 0.185, 0.0, zw(144)])
    region_shell("GX_Pauldron" + ("L" if sx > 0 else "R"), lambda p, c=c: np.linalg.norm(np.array(p) - c) < 0.085 and p.z > zw(139), 0.025, thick=0.004)


def tube(name, A, B, rad, n=32, rows=8, flare=0.0, droop=0.0):
    A, B = np.array(A), np.array(B); ax = (B - A) / np.linalg.norm(B - A)
    u = np.cross(ax, [0, 0, 1.0]); u /= np.linalg.norm(u); w = np.cross(ax, u)
    P = np.zeros((rows, n, 3))
    for i in range(rows):
        t = i / (rows - 1); r = rad + flare * t
        for j in range(n):
            f = 2 * math.pi * j / n; q = A + (B - A) * t + r * (math.cos(f) * u + math.sin(f) * w)
            q[2] -= droop * t * t * max(0, -math.sin(f) * w[2] - math.cos(f) * u[2] + 0.3); P[i, j] = q
    return grid(name, P, thick=0.003)


def limb_radius(A, B):
    A, B = np.array(A), np.array(B); ax = (B - A) / np.linalg.norm(B - A)
    d = ARM - A; t = d @ ax; perp = np.linalg.norm(d - np.outer(t, ax), axis=1)
    m = (t > 0) & (t < np.linalg.norm(B - A)) & (perp < 0.08)
    return float(np.percentile(perp[m], 97))


for sx, s in ((1, "L"), (-1, "R")):
    # cuff: wrist end (47, 121) to (37, 130) in the front view
    A, B = (sx * 0.47, 0.0, zw(121)), (sx * 0.37, 0.0, zw(130))
    tube("GX_Cuff" + s, A, B, limb_radius(A, B) + 0.004, rows=6)
    # sleeve: from under the pauldron to past the elbow, flaring and hanging to about 117
    A, B = (sx * 0.20, 0.0, zw(141)), (sx * 0.33, 0.0, zw(131))
    tube("GX_Sleeve" + s, A, B, limb_radius(A, B) + 0.012, flare=0.035, droop=0.06, rows=10)
# sandals: top ring (36 front, 34 back), shin strap (17.5 front, 13 back), sole under each foot
for sx, s in ((1, "L"), (-1, "R")):
    leg = lambda p, sx=sx: p[:, 0] * sx > 0.0
    for nm, zf, zb in (("GX_LacingTop", 36, 34.5), ("GX_ShinStrap", 17.5, 13)):
        P = np.zeros((2, N, 3))
        for i, h in enumerate((0.8, -0.8)):
            for j, t in enumerate(TH):
                zc = zb + (zf - zb) * fr(t) ** 0.7 if True else zf
                pts, cen = ring(zc + h, sel=leg); p = pts[j]; d = (p - cen) / np.linalg.norm(p - cen)
                q = p + d * 0.004; P[i, j] = (q[0], q[1], zw(zc + h))
        grid(nm + s, P, thick=0.003)
    f = V[(V[:, 2] < zw(2.5)) & (V[:, 0] * sx > 0)]; h = hull(f[:, :2])
    me = bpy.data.meshes.new("GX_Sole" + s); bm = bmesh.new()
    top = [bm.verts.new((x, y, zw(0.2))) for x, y in h]; face = bm.faces.new(top)
    bmesh.ops.extrude_face_region(bm, geom=[face]); bm.to_mesh(me)
    ob = bpy.data.objects.new("GX_Sole" + s, me); scene.collection.objects.link(ob)
    for v in me.vertices:
        if abs(v.co.z - zw(0.2)) < 1e-6 and v.index >= len(h): v.co.z = zw(-0.8)
    me.update()
    # leaf: small plate at the top front of the lacing
    pts, cen = ring(36, sel=leg); p = pts[0]
    bpy.ops.mesh.primitive_plane_add(size=0.04, location=(p[0], p[1] + 0.006, zw(35.5)), rotation=(math.pi / 2, 0, 0))
    bpy.context.object.name = "GX_Leaf" + s; bpy.context.object.scale = (0.6, 1.5, 1)
# knot ornaments at the front of each hip
for sx, s in ((1, "L"), (-1, "R")):
    pts, cen = ring(112); j = int(np.argmin([abs(p[0] - sx * 0.10) + (0 if p[1] > cen[1] else 1) for p in pts]))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.028, location=(pts[j][0], pts[j][1] + 0.02, zw(112)))
    bpy.context.object.name = "GX_Knot" + s; bpy.context.object.scale = (1, 0.45, 1)
print("GX pieces", sorted(o.name for o in scene.objects if o.name.startswith("GX_")))
