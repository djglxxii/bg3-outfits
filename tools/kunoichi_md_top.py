"""Kunoichi top, redone as a sewn garment draped in Marvelous Designer (the user, 2026-12-04, after the 1.0.0.1 neck: "I
feel like you're trying to "paint" the outfit on the character rather than having it naturally drape over the body").

The construction (projects/kunoichi/reference/pack/objects.md, #1-#5):
- Two front panels that really cross: her left panel over her right. Each runs from its side edge across the front to
  the wrap line (the left panel's band, on to the hem at her right; WRAP in create_kunoichi_top.py) and up into its half
  of the halter strap round the neck. The two strap ends are sewn together at the nape. The collar facing and the hem
  band are cut in one with each panel (white in the maps, not separate strips).
- The back band: a strip across the bare back at the hem's height. At each side it widens into a stand-in for the
  lacing, sewn to the panel's side edge, so the panels are held round the back as the cords hold them. The stand-ins
  are cut away after the drape; the cords are laid again on the draped edges.
The panels' cut comes from the shell of 1.0.0.1, which has the agreed edges (hem, side, armhole, neckline, strap):
cut along the wrap line and at the nape, flattened (least-squares conformal), and given ease. The drape then decides how
it hangs.

1. prep (Blender): the avatar (body from the waist up, arms as they are, the neck field above the body's top) and the
   pieces, each an OBJ whose UVs are its flat pattern in metres and whose vertices place it round the body.
     tools\\bin\\blender.cmd --background reference/game/workbench/kunoichi.blend --python tools/kunoichi_md_top.py --
         prep out=reference/game/kunoichi/md-top [ease=1.04] [off_r=.004] [off_l=.009]
2. drape (MD open, md-mcp listener on): import, sew, fabric, settle, export drape-<tag>.obj.
     python tools/kunoichi_md_top.py drape out=reference/game/kunoichi/md-top tag=a [fabric=...] [pd=6] [frames=400]

Blender axes: +x her left, +y front, z up, metres. MD's OBJ frame is (x, z, y) in mm (scale 1000).
"""
import json
import math
import socket
import sys
import uuid
from pathlib import Path

try:
    import bpy
    import bmesh
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
except ImportError:
    bpy = None
    ARGS = sys.argv[1:]
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
CMD = ARGS[0] if ARGS else ""
OPT = dict(a.split("=", 1) for a in ARGS[1:] if "=" in a)
OUT = Path(OPT.get("out", "reference/game/kunoichi/md-top"))
if not OUT.is_absolute():
    OUT = ROOT / OUT

SOLE = .0068


def W(z_cm):
    return z_cm / 100 - SOLE


# the wrap line: the left panel's edge below the V, x cm at pack z (create_kunoichi_top.py WRAP, fitted as one line)
WRAP = [(129.6, -9.0), (131.7, -7.25), (134.3, -4.3), (138.15, -1.0), (140.0, 1.35), (141.0, 2.15)]
WRAP_TOP = W(140.5)                     # above this the panel's own V neckline is its edge [create_kunoichi_top.py NECK]
SIDE_Y = .055                           # the panel's side edge [create_kunoichi_top.py]
HEM_B, BAND_W = W(127.8), .017          # the back band's middle and width [create_kunoichi_top.py HEM_B, HEM_W]
LACE_LO, LACE_HI = W(128.6), W(138.0)   # the stand-in's span on the side edge: the eyelets 129.3-137.3 [create_kunoichi_top.py LACE_FRONT]
BACK_END_Y = -.015                      # where the back band's ends are [create_kunoichi_top.py BACK_END_Y]


def write_obj(path, V, F, UV=None, name="piece"):
    """V in Blender metres -> MD frame (x, z, y); the (x, z, y) swap mirrors, so faces are reversed."""
    lines = [f"o {name}", f"g {name}"]
    lines += [f"v {p[0]:.6f} {p[2]:.6f} {p[1]:.6f}" for p in V]
    if UV is not None:
        lines += [f"vt {u:.6f} {v:.6f}" for u, v in UV]
        lines += ["f " + " ".join(f"{i + 1}/{i + 1}" for i in f[::-1]) for f in F]
    else:
        lines += ["f " + " ".join(str(i + 1) for i in f[::-1]) for f in F]
    path.write_text("\n".join(lines) + "\n")


# ---------------------------------------------------------------------------------------------------------- Blender ---
def avatar():
    import meshlib as ml
    body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
    M = body.matrix_world
    V, F, idx = [], [], {}
    for p in body.data.polygons:
        pts = [M @ body.data.vertices[i].co for i in p.vertices]
        if sum(q.z for q in pts) / len(pts) < .95:
            continue
        f = []
        for i, q in zip(p.vertices, pts):
            if i not in idx:
                idx[i] = len(V)
                V.append(tuple(q))
            f.append(idx[i])
        F.append(f)
    NF = ml.NeckField(ROOT / "reference/game/workbench/build-sock-hop-scarf/neck.npz")
    zs = [z for z in NF.Z if 1.50 <= z <= 1.68]
    n, base = 72, len(V)
    for z in zs:
        for k in range(n):
            a = 360 * k / n
            V.append(tuple(NF.point(z, a, NF.rad_at(z, a))))
    for i in range(len(zs) - 1):
        for k in range(n):
            a, b = base + i * n + k, base + i * n + (k + 1) % n
            F.append([a, a + n, b + n, b])           # outward (up x round to her left = out), as the body's own faces
    # a head over the neck, so a strap round the neck can't ride off its top (the workbench has no head): an ellipsoid
    # [mine: HUM_F's head is about 15 cm wide, 19 deep]
    z_top, cyt = zs[-1], NF.cy_at(zs[-1])
    c = Vector((0, cyt + .012, z_top + .085))
    rx, ry, rz, nu, nv = .075, .095, .11, 36, 18
    hb = len(V)
    for j in range(1, nv):
        t = math.pi * j / nv
        for k in range(nu):
            a = 2 * math.pi * k / nu
            V.append((c.x + rx * math.sin(t) * math.sin(a), c.y + ry * math.sin(t) * math.cos(a), c.z + rz * math.cos(t)))
    top, bot = len(V), len(V) + 1
    V += [(c.x, c.y, c.z + rz), (c.x, c.y, c.z - rz)]
    for j in range(nv - 2):
        for k in range(nu):
            a, b = hb + j * nu + k, hb + j * nu + (k + 1) % nu
            F.append([a, b, b + nu, a + nu])
    for k in range(nu):
        F.append([top, hb + (k + 1) % nu, hb + k])
        F.append([bot, hb + (nv - 2) * nu + k, hb + (nv - 2) * nu + (k + 1) % nu])
    write_obj(OUT / "avatar.obj", V, F, name="avatar")
    print(f"OUT avatar {len(V)} vertices, {len(F)} faces, neck field z {zs[0]:.3f}..{zs[-1]:.3f}")
    return V, F


def wrap_plane():
    """The wrap line in front view as a plane containing +y: a point and a normal (fitted line through WRAP)."""
    xs = np.array([x / 100 for _, x in WRAP])
    zs = np.array([W(z) for z, _ in WRAP])
    k, c = np.polyfit(zs, xs, 1)                       # x = k z + c
    p = Vector((k * zs[0] + c, 0, zs[0]))
    d = Vector((k, 0, 1)).normalized()
    nrm = Vector((d.z, 0, -d.x))                       # in x-z, perpendicular to the line; +x side is "her left"
    if nrm.x < 0:
        nrm = -nrm
    return p, nrm, (k, c)


NOTCH = .006                            # the armhole steps in this far where the side edge stops [mine: MD 2025.2 sews whole
                                        # lines only, and a corner is what splits the side edge from the armhole]


def notch_side(bm):
    """Stop the side edge at LACE_HI with a square step into the armhole, so the side edge is its own line in MD."""
    near = lambda f: f.calc_center_median().x > .06 and f.calc_center_median().y < .09 and \
        LACE_HI - .01 < f.calc_center_median().z < LACE_HI + .06
    for co, no in (((0, 0, LACE_HI), (0, 0, 1)), ((0, SIDE_Y + NOTCH, 0), (0, 1, 0))):
        sub = [f for f in bm.faces if near(f)]
        g = list({v for f in sub for v in f.verts}) + list({e for f in sub for e in f.edges}) + sub
        bmesh.ops.bisect_plane(bm, geom=g, plane_co=co, plane_no=no)
    gone = [f for f in bm.faces if near(f) and f.calc_center_median().z > LACE_HI and f.calc_center_median().y < SIDE_Y + NOTCH]
    bmesh.ops.delete(bm, geom=gone, context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    print(f"OUT side notch: {len(gone)} faces off above z {LACE_HI:.3f}, {1000 * NOTCH:.0f} mm in")


def collar_half(z):
    """Half the collar band's width [create_kunoichi_top.py COLLAR_W: 2.2 cm on the chest, 1.4 at the nape]."""
    return float(np.interp(z, [W(150), W(157), W(158.5)], [.022, .016, .014])) / 2


HEM_HALF = .0085                        # the hem band reaches this far below the shell's hem [create_kunoichi_top.py HEM_W / 2]


def boundary_loop(bm):
    bm.verts.ensure_lookup_table()
    nb = {}
    for e in bm.edges:
        if e.is_boundary:
            a, b = e.verts
            nb.setdefault(a.index, []).append(b.index)
            nb.setdefault(b.index, []).append(a.index)
    start = next(iter(nb))
    loop, prev = [start], None
    while True:
        cur = loop[-1]
        nxt = [n for n in nb[cur] if n != prev]
        if not nxt or nxt[0] == start:
            break
        prev = cur
        loop.append(nxt[0])
    return loop


HEM_STRIP = []
INNER_EDGE = []


def extend_edges(bm):
    """The collar facing and the hem band are cut in one with the panel: grow the panel past the 1.0.0.1 neckline
    (the band's middle) by half the band's width, all along the wrap line, the V and the strap's inner edge to the
    nape, and past the hem by half the hem band."""
    bm.verts.ensure_lookup_table()
    loop = boundary_loop(bm)
    P = [bm.verts[i].co.copy() for i in loop]
    n = len(loop)
    low = [k for k in range(n) if P[k].z < 1.295 and P[k].y > 0]
    c_hw = min(low, key=lambda k: P[k].x)                     # the hem's end at the wrap line
    c_side = max(low, key=lambda k: P[k].x)                   # the hem's end at the side
    nape = [k for k in range(n) if abs(P[k].x) < 1e-4 and P[k].y < 0]
    c_nape = max(nape, key=lambda k: P[k].z)                  # the strap's inner corner at the nape (the upper one)

    def walk(a, b, step):
        out, k = [a], a
        while k != b:
            k = (k + step) % n
            out.append(k)
            if len(out) > n:
                return None
        return out
    # the inner chain leaves the hem's end going up; the hem chain goes along the hem to the side
    s_up = 1 if P[(c_hw + 1) % n].z > P[(c_hw - 1) % n].z else -1
    inner = walk(c_hw, c_nape, s_up)
    hem = walk(c_hw, c_side, -s_up)

    VS = list(bm.verts)

    def grow(chain, width_of):
        vs = [VS[loop[k]] for k in chain]
        new = []
        for i, v in enumerate(vs):
            a = vs[max(i - 1, 0)].co
            b = vs[min(i + 1, len(vs) - 1)].co
            t = (b - a).normalized()
            nrm = v.normal.normalized()
            d = nrm.cross(t).normalized()
            inside = sum((f.calc_center_median() for f in v.link_faces), Vector()) / max(len(v.link_faces), 1)
            if d.dot(inside - v.co) > 0:
                d = -d
            new.append(bm.verts.new(v.co + d * width_of(v.co)))
        for i in range(len(vs) - 1):
            bm.faces.new((vs[i], vs[i + 1], new[i + 1], new[i]))
        return vs, new
    vi, ni = grow(inner, lambda q: collar_half(q.z))
    INNER_EDGE[:] = [(v.co.copy(), w.co.z) for v, w in zip(ni, vi)]   # the facing's edge, and the height its width is read at
    # the hem band is its own strip below the panel's hem (frozen in MD: it is laced tight round the ribs)
    hv = [VS[loop[k]] for k in hem]
    top = [v.co.copy() for v in hv]
    bot = []
    for i, v in enumerate(hv):
        a, b = hv[max(i - 1, 0)].co, hv[min(i + 1, len(hv) - 1)].co
        t = (b - a).normalized()
        d = v.normal.normalized().cross(t).normalized()
        if d.z > 0:
            d = -d
        bot.append(v.co + d * HEM_HALF)
    HEM_STRIP[:] = [top, bot]
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    print(f"OUT grown: inner edge {len(inner)} points (hem end to the nape), hem {len(hem)} points")


def cut_panel_left():
    """The left panel from the 1.0.0.1 shell: bisect at the nape (x = 0) and along the wrap line, keep her left side."""
    src = bpy.data.objects["KN_Top"]
    bm = bmesh.new()
    bm.from_mesh(src.data)
    bmesh.ops.transform(bm, matrix=src.matrix_world, verts=bm.verts)
    p, nrm, (k, c) = wrap_plane()
    g = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=g, plane_co=(0, 0, 0), plane_no=(1, 0, 0))
    g = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=g, plane_co=p, plane_no=nrm)

    def keep(f):
        c3 = f.calc_center_median()
        if c3.y < 0 or c3.z > WRAP_TOP:
            return c3.x > 0
        return (c3 - p).dot(nrm) > 0
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(f)], context="FACES")
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    # keep the largest connected part (slivers at the cut corners)
    bm.faces.ensure_lookup_table()
    seen, parts = set(), []
    for f0 in bm.faces:
        if f0.index in seen:
            continue
        st, part = [f0], []
        while st:
            f = st.pop()
            if f.index in seen:
                continue
            seen.add(f.index)
            part.append(f)
            st += [h for e in f.edges for h in e.link_faces if h.index not in seen]
        parts.append(part)
    parts.sort(key=len)
    if len(parts) > 1:
        bmesh.ops.delete(bm, geom=[f for part in parts[:-1] for f in part], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    notch_side(bm)
    extend_edges(bm)
    me = bpy.data.meshes.new("KN_MDPanelL")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("KN_MDPanelL", me)
    bpy.context.scene.collection.objects.link(ob)
    print(f"OUT left panel {len(me.vertices)} vertices, {len(me.polygons)} faces; wrap line x = {k:.3f} z + {c:.3f}")
    return ob


def flatten(ob, ease):
    """Least-squares conformal flattening, scaled to the 3D area times ease^2, turned so the hem runs level."""
    for o in bpy.context.selected_objects:
        o.select_set(False)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    me = ob.data
    for u in list(me.uv_layers):
        me.uv_layers.remove(u)
    me.uv_layers.new(name="pattern")
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.unwrap(method=OPT.get("unwrap", "MINIMUM_STRETCH"), margin=0.0)
    bpy.ops.object.mode_set(mode="OBJECT")
    P = np.array([v.co[:] for v in me.vertices])
    UV = np.zeros((len(P), 2))
    for loop in me.loops:
        UV[loop.vertex_index] = me.uv_layers["pattern"].data[loop.index].uv
    a3 = sum(p.area for p in me.polygons)
    a2 = 0.0
    for p in me.polygons:
        q = UV[list(p.vertices)]
        a2 += 0.5 * abs(sum(q[i, 0] * q[(i + 1) % len(q), 1] - q[(i + 1) % len(q), 0] * q[i, 1] for i in range(len(q))))
    UV *= math.sqrt(a3 / a2) * ease
    # turn: the 3D vertical (z) should run along +v. Fit the gradient of z over the pattern.
    A = np.c_[UV, np.ones(len(UV))]
    gz = np.linalg.lstsq(A, P[:, 2], rcond=None)[0][:2]
    ang = math.atan2(gz[0], gz[1])
    R = np.array([[math.cos(ang), -math.sin(ang)], [math.sin(ang), math.cos(ang)]])
    UV = UV @ R.T
    gx = np.linalg.lstsq(np.c_[UV, np.ones(len(UV))], P[:, 0], rcond=None)[0][:2]
    if gx[0] < 0:                                       # her left to the right of the pattern, as seen from the front
        UV[:, 0] *= -1
    UV -= UV.min(0)
    # the pattern's distortion: each edge's 2D length over its 3D length (ease taken out)
    r = [np.linalg.norm(UV[e.vertices[0]] - UV[e.vertices[1]]) / ease /
         max(np.linalg.norm(P[e.vertices[0]] - P[e.vertices[1]]), 1e-9) for e in me.edges]
    print(f"OUT flattened: {UV[:, 0].max() * 100:.1f} x {UV[:, 1].max() * 100:.1f} cm, edge ratio "
          f"p5 {np.percentile(r, 5):.3f} p50 {np.median(r):.3f} p95 {np.percentile(r, 95):.3f}")
    return P, UV


def outward(P, F, off, body_bvh):
    """Each vertex pushed off along its normal, at least `off` clear of the body."""
    me = bpy.data.meshes.new("tmp")
    me.from_pydata(P.tolist(), [], F)
    me.update()
    N = np.array([v.normal[:] for v in me.vertices])
    bpy.data.meshes.remove(me)
    near = [body_bvh.find_nearest(Vector(q)) for q in P]
    if sum(float(np.dot(N[i], P[i] - np.array(h[0]))) for i, h in enumerate(near) if h[0] is not None) < 0:
        N = -N                                         # normals into the body: turn them out
    Q = P + N * off
    for i, q in enumerate(Q):
        hit = body_bvh.find_nearest(Vector(q))
        if hit[0] is not None and hit[3] < off:
            Q[i] = np.array(hit[0]) + (q - np.array(hit[0])) / max(hit[3], 1e-6) * off
    return Q


def back_piece(body_bvh, cy):
    """The back band and the two lacing stand-ins as one strip round the back: rows at fixed heights per azimuth. At
    each side it spans the panel's side edge (LACE_LO..LACE_HI) and narrows to the band (BAND_W) by BACK_END_Y."""
    def hit(a, z, off=.004):
        o = Vector((0, cy(z), z))
        d = Vector((math.cos(a), math.sin(a), 0))
        h = body_bvh.ray_cast(o, d, .4)               # from inside out: the torso's wall, never an arm beside it
        return h[0] + d * off if h[0] is not None else None

    def angle_at_y(y, z, sign):
        """Azimuth on the body's section where y (front +) is reached, on her left (sign +1) or right."""
        best = None
        for a in np.linspace(math.pi / 2, -math.pi / 2, 721):
            aa = a if sign > 0 else math.pi - a
            q = hit(aa, z, 0)
            if q is not None and q.y <= y:
                best = aa
                break
        return best

    zmid = (LACE_LO + LACE_HI) / 2
    a_side_l = angle_at_y(SIDE_Y, zmid, 1)
    a_side_r = math.pi - a_side_l
    a_end_l = angle_at_y(BACK_END_Y, HEM_B, 1)
    nA, nZ = 120, 18
    # azimuths from her left side edge, round the back (decreasing angle through -pi/2), to her right side edge
    A = np.linspace(a_side_l, a_side_r - 2 * math.pi, nA)
    z0b, z1b = HEM_B - BAND_W / 2, HEM_B + BAND_W / 2

    def span(a):
        # 0 at the side edge, 1 from the band's end on: smooth
        t = (a_side_l - a) / max(a_side_l - a_end_l, 1e-6) if a > -math.pi / 2 else \
            ((a + 2 * math.pi) - a_side_r) / max(a_side_l - a_end_l, 1e-6)
        t = min(max(t, 0.0), 1.0)
        t = t * t * (3 - 2 * t)
        return LACE_LO + (z0b - LACE_LO) * t, LACE_HI + (z1b - LACE_HI) * t
    V, UV, F = [], [], []
    arc = 0.0
    prev = None
    for i, a in enumerate(A):
        lo, hi = span(a)
        mid = hit(a, (lo + hi) / 2)
        if prev is not None:
            arc += (mid - prev).length
        prev = mid
        for j in range(nZ):
            z = lo + (hi - lo) * j / (nZ - 1)
            V.append(tuple(hit(a, z)))
            UV.append((arc, z))
    for i in range(nA - 1):
        for j in range(nZ - 1):
            a0 = i * nZ + j
            F.append([a0, a0 + nZ, a0 + nZ + 1, a0 + 1])
    print(f"OUT back piece: {arc * 100:.1f} cm round the back, side edges at azimuth {math.degrees(a_side_l):.1f} deg; "
          f"band from azimuth {math.degrees(a_end_l):.1f}")
    return np.array(V), np.array(UV), F


def prep():
    OUT.mkdir(parents=True, exist_ok=True)
    rig = bpy.data.objects["Armature"]
    rig.data.pose_position = "REST"
    bpy.context.view_layer.update()
    AV, AF = avatar()
    BT = BVHTree.FromPolygons([Vector(v) for v in AV], [tuple(f) for f in AF])   # the body and the neck field
    body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
    BV = [body.matrix_world @ v.co for v in body.data.vertices]
    BTB = BVHTree.FromPolygons(BV, [tuple(p.vertices) for p in body.data.polygons])
    ease = float(OPT.get("ease", 1.0))
    ob = cut_panel_left()
    P, UV = flatten(ob, ease)
    F = [list(p.vertices) for p in ob.data.polygons]
    QL = outward(P, F, float(OPT.get("off_l", .006)), BT)
    QR = outward(P * np.array([-1, 1, 1]), [f[::-1] for f in F], float(OPT.get("off_r", .003)), BT)
    write_obj(OUT / "panel_l.obj", QL, F, UV, "PanelL")
    UVR = UV.copy()
    UVR[:, 0] = UVR[:, 0].max() - UVR[:, 0]
    write_obj(OUT / "panel_r.obj", QR, [f[::-1] for f in F], UVR, "PanelR")
    top, bot = (np.array([v[:] for v in row]) for row in HEM_STRIP)
    m = len(top)
    HV = np.vstack([top, bot])
    HF = [[i, i + 1, m + i + 1, m + i] for i in range(m - 1)]
    # the band's top edge as long as the panel's hem in the pattern (so the seam has no ease): the hem's own UVs
    hi = [int(np.argmin(np.linalg.norm(P - q, axis=1))) for q in top]
    arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(UV[hi], axis=0), axis=1))]
    HUV = np.vstack([np.c_[arc, np.full(m, HEM_HALF)], np.c_[arc, np.zeros(m)]])
    write_obj(OUT / "hem_l.obj", outward(HV, HF, float(OPT.get("off_l", .006)), BT), HF, HUV, "HemL")
    HUVR = HUV.copy()
    HUVR[:, 0] = HUVR[:, 0].max() - HUVR[:, 0]
    write_obj(OUT / "hem_r.obj", outward(HV * np.array([-1, 1, 1]), [f[::-1] for f in HF], float(OPT.get("off_r", .003)), BT),
              [f[::-1] for f in HF], HUVR, "HemR")
    print(f"OUT hem band strips: {arc[-1] * 100:.1f} cm long each")
    secs = {}

    def cy(z):
        zz = round(z, 3)
        if zz not in secs:
            ys = [p.y for p in BV if abs(p.z - z) < .012 and abs(p.x) < .07]
            secs[zz] = (min(ys) + max(ys)) / 2
        return secs[zz]
    VB, UVB, FB = back_piece(BTB, cy)
    UVB = UVB - UVB.min(0)
    write_obj(OUT / "back.obj", VB, FB, UVB, "Back")
    ii = [int(np.argmin(np.linalg.norm(P - np.array(q[:]), axis=1))) for q, _ in INNER_EDGE]
    meta = dict(ease=ease, panel_cm=[float(UV[:, 0].max() * 100), float(UV[:, 1].max() * 100)],
                panel_uv_max=[float(UV[:, 0].max()), float(UV[:, 1].max())],
                facing_edge_left=[[float(UV[i, 0]), float(UV[i, 1]), float(zz)] for i, (_, zz) in zip(ii, INNER_EDGE)])
    (OUT / "prep.json").write_text(json.dumps(meta, indent=1))
    print("OUT wrote", OUT)


# --------------------------------------------------------------------------------------------------------------- MD ---
def md(code, timeout=900):
    s = socket.create_connection(("127.0.0.1", 7421), timeout=timeout)
    s.sendall((json.dumps({"id": uuid.uuid4().hex, "method": "execute_python", "params": {"code": code}}) + "\n").encode())
    buf = b""
    while not buf.endswith(b"\n"):
        c = s.recv(1 << 20)
        if not c:
            break
        buf += c
    r = json.loads(buf)
    return r.get("result", r)


IMPORT = """
import utility_api, import_api, ApiTypes, pattern_api
utility_api.NewProject()
o = ApiTypes.ImportExportOption()
o.ImportObjectType = 0; o.scale = 1000.0; o.axisX = 0; o.axisY = 1; o.axisZ = 2; o.bAddArrangementPoints = False
a = import_api.ImportOBJ(D + "/avatar.obj", o)
for n in ("panel_r", "panel_l", "back", "hem_r", "hem_l"):
    o = ApiTypes.ImportExportOption()
    o.ImportObjectType = 2; o.scale = 1000.0; o.axisX = 0; o.axisY = 1; o.axisZ = 2; o.bTrace2DPatternsUVMap = True; o.bAdd = True
    import_api.ImportOBJ(D + "/" + n + ".obj", o)
result = dict(avatar=a, patterns=pattern_api.GetPatternCount())
"""

PIECES = ("panel_r", "panel_l", "back", "hem_r", "hem_l")     # MD's pattern order: the import order
FROZEN = (2, 3, 4)                      # the back band with the lacing stand-ins, and the hem bands: laced tight round the ribs

LINES = """
import pattern_api, json
out = []
for p in range(pattern_api.GetPatternCount()):
    d = json.loads(pattern_api.GetPatternInputInformation(p))["Pattern InputInformation"][0]
    pts = [(q["Point positionX"], q["Point positionY"]) for q in d["PointList"][1:]]
    lens = [q["Line length"] for q in d["LineList"][1:]]
    out.append(dict(pts=pts, lens=lens))
result = out
"""


def read_piece(name):
    V, T = [], []
    for line in open(OUT / f"{name}.obj"):
        if line.startswith("v "):
            V.append([float(t) for t in line.split()[1:4]])
        elif line.startswith("vt "):
            T.append([float(t) for t in line.split()[1:3]])
    return np.array(V)[:, [0, 2, 1]], np.array(T) * 1000


def lines_3d(info):
    """Each pattern's lines as (index, length mm, 3D start, 3D end): MD's 2D points (mm, the piece's UV box at its
    origin, perhaps mirrored) matched to the piece's own UVs, which carry the 3D place."""
    out = []
    for name, d in zip(PIECES, info):
        V, T = read_piece(name)
        pts = np.array(d["pts"])
        best = None
        # MD keeps the UVs' own orientation (checked on drape d's export: its texture coordinates run as the pieces'
        # UVs do). Never try a mirror: the back piece and the hem bands are near symmetric, and a mirror there
        # matched as well and sewed each panel to the far end of the back piece.
        for fx in (False,):
            for fy in (False,):
                TT = T.copy()
                if fx:
                    TT[:, 0] = TT[:, 0].max() - TT[:, 0]
                if fy:
                    TT[:, 1] = TT[:, 1].max() - TT[:, 1]
                TT -= TT.min(0)
                e = np.mean([np.min(np.linalg.norm(TT - q, axis=1)) for q in pts])
                if best is None or e < best[0]:
                    best = (e, TT)
        e, TT = best
        at = [V[np.argmin(np.linalg.norm(TT - q, axis=1))] for q in pts]
        n = len(pts)
        out.append([(i, d["lens"][i], at[i], at[(i + 1) % n]) for i in range(n)])
        print(f"OUT {name}: {n} lines, 2D points matched within {e:.1f} mm")
    return out


def find_sews(L):
    R_, L_, B, HR, HL = range(5)

    def pick(p, test, key=lambda l: l[1]):
        c = [l for l in L[p] if test(l[2], l[3], l[1])]
        if not c:
            raise SystemExit(f"no line found on {PIECES[p]}")
        return max(c, key=key)

    def zspan(a, b):
        return abs(a[2] - b[2])
    side = lambda s: (lambda a, b, n: s * a[0] > .10 and s * b[0] > .10 and .02 < a[1] < .09 and .02 < b[1] < .09
                      and zspan(a, b) > .05)
    hem = lambda a, b, n: a[2] < 1.30 and b[2] < 1.30 and a[1] > 0 and b[1] > 0 and n > 150
    nape = lambda a, b, n: abs(a[0]) < .02 and abs(b[0]) < .02 and a[1] < -.04 and b[1] < -.04
    top = lambda a, b, n: n > 150
    back_side = lambda s: (lambda a, b, n: s * a[0] > .09 and s * b[0] > .09 and zspan(a, b) > .05 and a[1] > .02 and b[1] > .02)
    pairs = [
        ("her left side edge to the back piece", L_, pick(L_, side(1)), B, pick(B, back_side(1))),
        ("her right side edge to the back piece", R_, pick(R_, side(-1)), B, pick(B, back_side(-1))),
        ("the strap's ends at the nape", L_, pick(L_, nape), R_, pick(R_, nape)),
        ("her left panel's hem to its band", L_, pick(L_, hem), HL, pick(HL, top, key=lambda l: l[2][2] + l[3][2])),
        ("her right panel's hem to its band", R_, pick(R_, hem), HR, pick(HR, top, key=lambda l: l[2][2] + l[3][2])),
    ]
    sews = []
    for what, pa, la, pb, lb in pairs:
        a0, a1, b0, b1 = la[2], la[3], lb[2], lb[3]
        same = np.linalg.norm(a0 - b0) + np.linalg.norm(a1 - b1) < np.linalg.norm(a0 - b1) + np.linalg.norm(a1 - b0)
        sews.append((pa, la[0], pb, lb[0], True, bool(same)))
        print(f"OUT sew {what}: {PIECES[pa]} line {la[0]} ({la[1]:.0f} mm) to {PIECES[pb]} line {lb[0]} ({lb[1]:.0f} mm), "
              f"{'same' if same else 'opposite'} way")
    return sews


SIM = """
import export_api, pattern_api, fabric_api, utility_api, ApiTypes, time
log = {}
R, L, B = 0, 1, 2
log["sews"] = [pattern_api.AddSeamlinePairGroup(a, la, b, lb, da, db) for a, la, b, lb, da, db in SEWS]
names = [fabric_api.GetFabricName(i) for i in range(fabric_api.GetFabricCount(False))]
stem = FABRIC.split("/")[-1][:-5]
if stem in names:
    fi = names.index(stem)
else:
    fabric_api.AddFabric(FABRIC); fi = fabric_api.GetFabricCount(False) - 1
log["fabric"] = fabric_api.GetFabricName(fi)
for p in (R, L, B):
    fabric_api.AssignFabricToPattern(fi, p, 1)
    pattern_api.SetParticleDistanceOfPattern(p, PD)
pattern_api.SetPatternLayer(R, 0)
pattern_api.SetPatternLayer(L, 1)                                  # her left panel over her right
pattern_api.SetPatternLayer(B, 0)
for p in (3, 4):
    fabric_api.AssignFabricToPattern(fi, p, 1)
    pattern_api.SetParticleDistanceOfPattern(p, PD)
pattern_api.SetPatternLayer(3, 0)
pattern_api.SetPatternLayer(4, 1)
utility_api.SetSimulationLayerBasedCollisionDetection(True)
for p in FROZEN:
    pattern_api.SetPatternFreeze(p, True)
for p in (R, L):                                                   # under 100% the panel is cut smaller: pulled taut
    pattern_api.SetHeightShrinkagePercentage(p, float(PANEL_H))
    pattern_api.SetWidthShrinkagePercentage(p, float(PANEL_W))
utility_api.SetSimulationQuality(0, 0)
def export(name):
    e = ApiTypes.ImportExportOption()
    e.bExportGarment = True; e.bExportAvatar = False; e.bThin = True; e.bSingleObject = False
    e.scale = 1.0; e.axisX = 0; e.axisY = 1; e.axisZ = 2
    export_api.ExportOBJ(D + "/drape-" + TAG + "-" + name + ".obj", e)
export("start")
done = 0
for n in STEPS:
    t = time.time(); utility_api.Simulate(n - done); log["sim_" + str(n) + "_s"] = round(time.time() - t, 1)
    done = n
    export(str(n))
result = log
"""


def drape():
    d = OUT.as_posix()
    fab = "C:/Users/Public/Documents/MarvelousDesigner/New Assets/Fabric/" + OPT.get("fabric", "V2_Woven_Satin_1") + ".zfab"
    print("OUT import", md(f"D = {d!r}" + chr(10) + IMPORT, 300))
    sews = find_sews(lines_3d(md(LINES, 120)["result"]))
    head = (f"D = {d!r}; TAG = {OPT.get('tag', 'a')!r}; FABRIC = {fab!r}; SEWS = {sews!r}; FROZEN = {FROZEN!r}; "
            f"PD = {float(OPT.get('pd', 6))}; PANEL_H = {float(OPT.get('panel_h', 100))}; PANEL_W = {float(OPT.get('panel_w', 100))}; BACK_W = {float(OPT.get('back_w', 95))}; "
            f"STEPS = [{OPT.get('steps', '100,300,600')}]" + chr(10))
    print("OUT drape", md(head + SIM, 1800))


if __name__ == "__main__":
    if CMD == "prep":
        if bpy is None:
            raise SystemExit("prep runs inside Blender")
        prep()
    elif CMD == "drape":
        drape()
    elif CMD == "import":
        print("OUT import", md(f"D = {OUT.as_posix()!r}\n" + IMPORT, 300))
    else:
        raise SystemExit(__doc__)
