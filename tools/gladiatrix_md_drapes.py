"""Gladiatrix drapes, drafted flat and draped in Marvelous Designer (2026-12-10).

  tools\\bin\\blender.cmd --background reference/game/workbench/gladiatrix.blend --python-exit-code 1
      --python tools/gladiatrix_md_drapes.py -- prep [flare=3.0] [front=40] [back=45]
                                                           the avatar (body + the mini skirt) and the four pieces
  python tools/gladiatrix_md_drapes.py drape [tag=a] [pd=8] [steps=100,300,600] [dry=1] [fabric=crepe|...]
  python tools/gladiatrix_md_drapes.py measure [tag=a]

Why MD: the drapes the source shows are cascades, wide at the hem and hung along a top edge from the knot at the front
of the hip round to the back. Larian's Nightsong side drapes are narrow strips from a 4 cm point (measured: 4-7 cm wide
at the top, 7-9 cm at the knee), so there is nothing to cut them from; the user, 2026-12-10: "go with option 1, make
the drapes in MD". Nightsong stays the example for the skinning (Hip, Knee, Root) and the game cloth.

The garment (pieces.json, drapes; edges.json, drapes):
- band_l, band_r: each drape's top casing, BAND deep, sewn into the belt (frozen in MD: what holds it), on the mini
  skirt's band, from the knot at the front of the hip (inner front edge x KNOT_X) round the side to the back (inner back
  edge x BACK_X, the seat left open as Nightsong leaves it).
- drape_l, drape_r: a cascade: a ring sector whose inner arc is the band's length. The outer arc is FLARE times the
  inner at the point, so the cloth falls in flutes and the front edge turns out, showing its reverse (the gold-bordered
  face). Each column is cut to its drop: the point at the side at POINT_Z (mid-calf), the front edge to FRONT_Z, the
  back edge to BACK_Z (a handkerchief hem).

Numbers: [measured] on the workbench, [pack] the approved painted views (edges.json), [mine] my choice.
Blender axes: +x her left, +y front, z up, metres; angle a about the hips' centre (0, CY): front 90 deg, her left 0.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
D = ROOT / "reference/game/gladiatrix/md-drapes"

BAND = .020                      # the casing's depth, under the belt [mine]
OFF = .003                       # the casing off the mini skirt's band [mine]
KNOT_X = .110                    # the knot at the belt: 0.65 of the hips' half-width there [pack: front.png, knots 46 px off centre, hips 71]
BACK_X = .178                    # the inner back edge at the hips [pack: 17.5-18; Nightsong 18.6 at z 1.0]
POINT_Z = 26.5                   # the point, cm above the sole [pack: 26-27]
FRONT_Z = 40.0                   # the front edge's end [mine: front.png reads 35-45]
BACK_Z = 45.0                    # the back edge's end [mine: the back is ours to design]
FLARE = 7.0                      # outer arc / inner arc at the point [mine: 3.5 hung flat (drape a), 7 in satin
#                                  matched the pack's flare (drape c), which the user keeps as painted]
WING = 0.0                       # a free wing in front of the knot (drape d, 20 cm: it hung as a panel over the
#                                  front of the thigh, which the source leaves open); off
FACING = .060                    # off by default (facing=1 to cut it): drape g's facing floated 3-55 mm off the drape and
#                                  broke the thickness; the user, 2026-12-10: "go with option 1, paint the turn-back".
#                                  The front edge's facing, turned out over the drape's face [mine; pieces.json:
#                                  "the front edge's turn-back is the facing folded out"]
POINT_BACK = 10.0                # the point placed this many degrees behind the side line: drape c's fell 11 forward
STEP = .004
ORDER = ["band_l", "drape_l", "face_l"]       # her left only: the import mirrors it (drape c's right folded back on itself)
NAMES = {"face_l": "Facing left", "band_l": "Casing left", "drape_l": "Drape left", "band_r": "Casing right", "drape_r": "Drape right"}
SEAMS = [("drape_l", "tl", "tr", "band_l", "bl", "br"),       # the top to the casing
         ("face_l", "tl", "bl", "drape_l", "tl", "bl")]       # the facing's edge to the drape's front edge
FABRICS = {k: f"C:/Users/Public/Documents/MarvelousDesigner/New Assets/Fabric/V2_Woven_{v}_1.zfab" for k, v in
           (("georgette", "Georgette"), ("chiffon", "Chiffon"), ("crepe", "Crepe_CDC"), ("challis", "Challis"),
            ("satin", "Satin"))}
OPT = {}


def write_obj(path, V, F, UV, name):
    """V in Blender metres -> MD frame (x, z, y); the swap mirrors, so faces are reversed (tools/kunoichi_md_top.py)."""
    lines = [f"o {name}", f"g {name}"]
    lines += [f"v {p[0]:.6f} {p[2]:.6f} {p[1]:.6f}" for p in V]
    if UV is not None:
        lines += [f"vt {u:.6f} {v:.6f}" for u, v in UV]
        lines += ["f " + " ".join(f"{i + 1}/{i + 1}" for i in f[::-1]) for f in F]
    else:
        lines += ["f " + " ".join(str(i + 1) for i in f[::-1]) for f in F]
    path.write_text("\n".join(lines) + "\n")


# ===================================================================================================== Blender: prep ===
def prep():
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree

    D.mkdir(parents=True, exist_ok=True)
    flare = float(OPT.get("flare", FLARE))
    front_z, back_z = float(OPT.get("front", FRONT_Z)), float(OPT.get("back", BACK_Z))
    rig = bpy.data.objects["Armature"]
    rig.data.pose_position = "REST"
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
    mini = bpy.data.objects["GX_Mini"]
    SOLE = min((body.matrix_world @ v.co).z for v in body.data.vertices)

    def zw(cm):
        return SOLE + cm / 100

    def fr(a):
        return max(0.0, math.sin(a))

    def bk(a):
        return max(0.0, -math.sin(a))

    def zt(a):          # the casing's top: the belt's middle, as the mini's band [pack]
        return zw(112 - 3.75 * fr(a) ** 2 + 1.0 * bk(a))

    def zs(a):
        return zt(a) - BAND

    arm_groups = {g.index for g in body.vertex_groups
                  if any(k in g.name for k in ("Arm", "Elbow", "Wrist", "Hand", "Finger", "Thumb", "Index", "Middle",
                                                "Ring", "Pinky", "Clavicle", "Scapula", "Shoulder"))}
    armw = np.zeros(len(body.data.vertices))
    for v in body.data.vertices:
        armw[v.index] = sum(g.weight for g in v.groups if g.group in arm_groups)
    AV, AF = [], []
    for ob, keep_arm in ((body, False), (mini, True)):
        e = ob.evaluated_get(dg)
        m = e.to_mesh()
        V = [ob.matrix_world @ v.co for v in m.vertices]
        F = [tuple(p.vertices) for p in m.polygons
             if (keep_arm or max(armw[i] for i in p.vertices) < .3) and all(.08 <= V[i].z <= 1.30 for i in p.vertices)]
        e.to_mesh_clear()
        used = sorted({i for f in F for i in f})
        re = {o: n + len(AV) for n, o in enumerate(used)}
        AV += [V[i].copy() for i in used]
        AF += [tuple(re[i] for i in f) for f in F]
    write_obj(D / "avatar.obj", AV, AF, None, "avatar")
    print(f"OUT avatar (body + GX_Mini) {len(AV)} vertices, {len(AF)} faces, sole {SOLE:.4f}", flush=True)
    tree = BVHTree.FromPolygons(AV, AF)
    sl = [v for v in AV if abs(v.z - 1.0) < .01 and abs(v.x) < .12]
    CY = (max(v.y for v in sl) + min(v.y for v in sl)) / 2

    def r(a, z):
        d = Vector((math.cos(a), math.sin(a), 0))
        o = Vector((0, CY, z)) + d * .8
        h = tree.ray_cast(o, -d, .8)
        return (h[0] - Vector((0, CY, z))).length if h[0] is not None else 0.0

    def pt(a, z, R):
        return Vector((R * math.cos(a), CY + R * math.sin(a), z))

    # the casing's radius: the outermost of body and mini over its depth, + OFF, smoothed over 6 degrees
    AS = np.radians(np.arange(-100, 101, 1.0))
    R0 = np.array([max(r(a, z) for z in np.linspace(zs(a) - .005, zt(a) + .003, 6)) for a in AS])
    k = np.exp(-.5 * (np.arange(-18, 19) / 6) ** 2)
    RB = np.convolve(np.pad(R0, 18, mode="edge"), k / k.sum(), mode="valid") + OFF
    rb = lambda a: float(np.interp(a, AS, RB))
    # her left drape: from the knot (front, x = KNOT_X) round the side to the back (x = BACK_X)
    xs = [rb(a) * math.cos(a) for a in AS]
    print(f"OUT casing half-width {1000 * max(xs):.0f} mm at {math.degrees(AS[int(np.argmax(xs))]):.0f} deg", flush=True)
    a_front = next(a for a in np.radians(np.arange(89, 0, -.25)) if rb(a) * math.cos(a) >= float(OPT.get("knot_x", KNOT_X)))
    a_back = next(a for a in np.radians(np.arange(-89, 0, .25)) if rb(a) * math.cos(a) >= min(BACK_X, max(xs) - .025))
    print(f"OUT her left drape spans {math.degrees(a_front):.1f} to {math.degrees(a_back):.1f} deg; casing radius "
          f"front {1000 * rb(a_front):.0f}, side {1000 * rb(0):.0f}, back {1000 * rb(a_back):.0f} mm", flush=True)

    def grid(nu, nv, top, bottom, flat):
        V, UV = [], []
        for j in range(nv + 1):
            v = j / nv
            for i in range(nu + 1):
                u = i / nu
                V.append(top(u).lerp(bottom(u), v))
                UV.append(flat(u, v))
        F = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i)
             for j in range(nv) for i in range(nu)]
        return V, UV, F

    def gridw(nu1, nv, top, bottom, flat):
        """grid with the wing: columns from u = -e to 1, nu1 per unit of u, a column at u = 0 exactly"""
        k0 = round(e_[0] * nu1)
        nu = nu1 + k0
        V, UV, F = grid(nu, nv, lambda s: top((s * nu - k0) / nu1), lambda s: bottom((s * nu - k0) / nu1),
                        lambda s, v: flat((s * nu - k0) / nu1, v))
        return V, UV, F
    e_ = [0.0]

    def orient(V, UV, F, nu, nv, cen):
        f = F[(nv // 2) * nu + nu // 2]
        a, b, c = (V[i] for i in f[:3])
        n3 = (b - a).cross(c - a)
        out = Vector((a.x - cen.x, a.y - cen.y, 0))
        ua, ub, uc = (np.array(UV[i]) for i in f[:3])
        n2 = np.cross(ub - ua, uc - ua)
        if (n3.dot(out) > 0) != (n2 > 0):
            mx = max(u for u, _ in UV)
            UV = [(mx - u, v) for u, v in UV]
        return UV

    def norm_uv(UV):
        m = np.array(UV)
        m -= m.min(0)
        return [tuple(q) for q in m]

    def area(V, F):
        return sum(((V[f[1]] - V[f[0]]).cross(V[f[3]] - V[f[0]]).length +
                    (V[f[1]] - V[f[2]]).cross(V[f[3]] - V[f[2]]).length) / 2 for f in F)

    def flat_area(UV, F):
        def tri(a, b, c):
            return abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])) / 2
        return sum(tri(UV[f[0]], UV[f[1]], UV[f[3]]) + tri(UV[f[2]], UV[f[3]], UV[f[1]]) for f in F)

    def third(p, q, dp, dq):
        d = np.linalg.norm(q - p)
        x = (dp * dp - dq * dq + d * d) / (2 * d)
        y = math.sqrt(max(dp * dp - x * x, 0.0))
        e_ = (q - p) / d
        n = np.array([e_[1], -e_[0]])
        return p + e_ * x + n * y

    pieces, info = {}, {}
    wing_cm, point_back = float(OPT.get("wing", WING)), float(OPT.get("point_back", POINT_BACK))
    for s, sign in (("l", 1),):
        # angles for this side: her left as measured, her right mirrored (a -> pi - a)
        A = (lambda u, s0=a_front, s1=a_back: s0 + (s1 - s0) * u) if sign > 0 else \
            (lambda u, s0=a_front, s1=a_back: math.pi - (s0 + (s1 - s0) * u))
        la = lambda a: a if sign > 0 else math.pi - a        # the matching angle on her left (the radius table)
        c_top = lambda u: pt(A(u), zt(la(A(u))), rb(la(A(u))) - .001)
        c_bot = lambda u: pt(A(u), zs(la(A(u))), rb(la(A(u))))
        nu = 120
        us = np.linspace(0, 1, nu + 1)
        Tp, Bp = [c_top(u) for u in us], [c_bot(u) for u in us]
        Lb = float(sum((q - p).length for p, q in zip(Bp, Bp[1:])))
        fB, fT = [np.array([0.0, 0.0])], [np.array([0.0, (Tp[0] - Bp[0]).length])]
        for i in range(nu):
            fB.append(third(fB[i], fT[i], (Bp[i + 1] - Bp[i]).length, (Bp[i + 1] - Tp[i]).length))
            fT.append(third(fB[i + 1], fT[i], (Tp[i + 1] - Bp[i + 1]).length, (Tp[i + 1] - Tp[i]).length))
        c_flat = lambda u, v, fB=fB, fT=fT: tuple(float(x) for x in fT[int(round(u * nu))] +
                                                  (fB[int(round(u * nu))] - fT[int(round(u * nu))]) * v)
        V, UV, F = grid(nu, 4, c_top, c_bot, c_flat)
        pieces["band_" + s] = (V, UV, F, nu, 4, None)

        # the cascade: each column's length its drop from the seam; the hem a handkerchief: front edge, the point at
        # the side (the middle of the span: angle 0 / 180), back edge; the point rounded over 10% of the span
        a_mid = (a_front + a_back) / 2
        u_pt = (math.radians(-point_back) - a_front) / (a_back - a_front)   # the side line, less POINT_BACK
        zs_u = lambda u: zs(la(A(max(u, 0.0))))
        def zend(u):
            u = max(u, 0.0)
            if u <= u_pt:
                t = (u_pt - u) / u_pt
                z_e = front_z
            else:
                t = (u - u_pt) / (1 - u_pt)
                z_e = back_z
            t = (math.sqrt(t * t + .04 ** 2) - .04) / (math.sqrt(1 + .04 ** 2) - .04)   # the point, rounded a little
            return zw(POINT_Z + (z_e - POINT_Z) * t)
        e = wing_cm / 100 / Lb
        e_[0] = e                            # the wing, in u (the casing's length is 1)
        # the wing's columns hang from its free inner arc, which falls in a zigzag from the knot: each shorter by half
        # its arc length from the knot, so the wing's hem meets the front edge's end [mine]
        Lcol = lambda u: zs_u(u) - zend(u) + .01 - (.5 * Lb * (-u) if u < 0 else 0.0)
        Lp = Lcol(u_pt)
        r0 = Lp / (flare - 1)                              # the sector's inner radius: outer/inner = flare at the point
        th = Lb / r0                                       # its angle
        def p_flat(u, v):
            ang = th * (u - u_pt)
            # the wing's free edge a spiral, moving out from the inner arc: a cascade's edge, and a corner at the knot
            # so MD traces the sewn arc as its own line (MD sews whole lines only) [mine: half its arc length]
            R = r0 + (.5 * Lb * (-u) if u < 0 else 0.0) + v * Lcol(u)
            return (R * math.sin(ang), -R * math.cos(ang))
        # placed: the top on the seam ring, the hem out round the same angles at a radius found so the placed area
        # matches the cut (MD's importer scales a piece to its placed area); each column hangs 3% short
        hem_R = [0.3]
        def p_top(u):
            if u >= 0:
                return pt(A(u), zs_u(u), rb(la(A(u))) + .004)
            z = zs_u(0) - .9 * Lb * (-u)                  # the wing's free edge placed hanging down from the knot
            return pt(A(0), z, r(la(A(0)), z) + .015)
        def p_bot(u):
            a = A(u) if u >= 0 else A(0) + (A(0) - A(1)) * (-u / e) * .3
            spread = 1.6                                   # the hem spread round wider than the band [mine]
            a2 = (a_mid + (la(a) - a_mid) * spread)
            a2 = a2 if sign > 0 else math.pi - a2
            return pt(a2, zs_u(u) - Lcol(u) * .97, hem_R[0])
        lo, hi = .2, 1.2
        for _ in range(18):
            hem_R[0] = (lo + hi) / 2
            V, UV, F = gridw(40, 30, p_top, p_bot, p_flat)
            if area(V, F) > flat_area(UV, F):
                hi = hem_R[0]
            else:
                lo = hem_R[0]
        V, UV, F = gridw(120, 80, p_top, p_bot, p_flat)
        k0 = round(e * 120)
        for i_, q in enumerate(V):                         # every point clear of the body and the mini by 12 mm
            a = math.atan2(q.y - CY, q.x)
            need = r(a, q.z) + .012
            if math.hypot(q.x, q.y - CY) < need:
                V[i_] = pt(a, q.z, need)
        pieces["drape_" + s] = (V, UV, F, 120 + k0, 80, k0)
        # the facing: a strip FACING wide sewn to the front edge, placed lying on the drape's outer face (turned out,
        # as a lapel), 6 mm off it; cut straight, as long as the front edge
        nuD, nf = 120 + k0, 6
        def on_drape(row, ucol):
            c0 = min(int(ucol), nuD - 1); f_ = ucol - c0
            q = V[row * (nuD + 1) + c0].lerp(V[row * (nuD + 1) + c0 + 1], f_)
            d = Vector((q.x, q.y - CY, 0)).normalized()
            return q + d * .006
        FV, FUV = [], []
        L0 = Lcol(0.0)
        for row in range(81):
            v = row / 80
            spacing = (r0 + v * L0) * th / 120        # one drape column's width in the flat at this row
            for j in range(nf + 1):
                FV.append(on_drape(row, k0 + j / nf * FACING / spacing))
                FUV.append((j / nf * FACING, -v * L0))
        FF = [(r_ * (nf + 1) + j, r_ * (nf + 1) + j + 1, (r_ + 1) * (nf + 1) + j + 1, (r_ + 1) * (nf + 1) + j)
              for r_ in range(80) for j in range(nf)]
        if float(OPT.get("facing", 0)) > 0:
            pieces["face_" + s] = (FV, FUV, FF, nf, 80, None)
        info[s] = dict(band_mm=round(1000 * Lb), r0_mm=round(1000 * r0), sector_deg=round(math.degrees(th), 1),
                       hem_R_mm=round(1000 * hem_R[0]), lengths_mm=[round(1000 * Lcol(u)) for u in (0, u_pt, 1)])
        print(f"OUT {s}: {info[s]}", flush=True)

    outl = {}
    cen = Vector((0, CY, 0))
    for key, (V, UV, F, nu, nv, k0) in pieces.items():
        UV = norm_uv(orient(V, UV, F, nu, nv, cen))
        print(f"OUT {key}: placed area / cut area {area(V, F) / flat_area(UV, F):.3f}", flush=True)
        write_obj(D / f"{key}.obj", V, F, UV, key)
        ring = (list(range(nu + 1)) + [j * (nu + 1) + nu for j in range(1, nv + 1)] +
                [nv * (nu + 1) + i for i in range(nu - 1, -1, -1)] + [j * (nu + 1) for j in range(nv - 1, 0, -1)])
        corners = {0: "tl", nu: "tr", nv * (nu + 1) + nu: "br", nv * (nu + 1): "bl"}
        if k0:
            corners[k0] = "tk"                             # the knot: where the casing's seam starts
        pts, names, last = [], [], None
        for k_ in ring:
            q = np.array(UV[k_])
            if k_ in corners:
                pts.append([1000 * q[0], 1000 * q[1], 0]); names.append(corners[k_]); last = q
            elif np.linalg.norm(q - last) >= STEP:
                pts.append([1000 * q[0], 1000 * q[1], 2]); last = q
        signed = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) / 2
        outl[key] = dict(points=pts, corners=names, ccw=bool(signed > 0))
        ext = np.array(UV).max(0) * 1000
        print(f"OUT {key}: {len(V)} vertices, flat {ext[0]:.0f} x {ext[1]:.0f} mm, {len(pts)} outline points", flush=True)
    (D / "outlines.json").write_text(json.dumps(outl))
    (D / "draft.json").write_text(json.dumps(dict(CY=CY, SOLE=SOLE, flare=flare, front_z=front_z, back_z=back_z,
                                                  a_front=math.degrees(a_front), a_back=math.degrees(a_back),
                                                  sides=info), indent=1))
    print("OUT wrote", D, flush=True)


# ============================================================================================== MD: drape and measure ===
def drape(opts):
    import mdsew
    from mdsew import md
    O = json.loads((D / "outlines.json").read_text())
    global ORDER, SEAMS
    ORDER = [n for n in ORDER if n in O]
    SEAMS = [s_ for s_ in SEAMS if s_[0] in O and s_[3] in O]
    r = md("import utility_api\nutility_api.NewProject()\nresult = 1", watch=False)
    if r.get("error"):
        raise SystemExit(r["error"])
    r = md(mdsew.md_vars(CLEAN="", AVATAR=(D / "avatar.obj").as_posix(), OBJS=[f"{D.as_posix()}/{n}.obj" for n in ORDER],
                         ORDER=ORDER, MIRRORS=[], NAMES=[NAMES[n] for n in ORDER]) + mdsew.PLACE, 900, watch=False)
    if r.get("error"):
        raise SystemExit(r["error"])
    pieces = r["result"]["pieces"]
    pairs, fit, report = mdsew.sew_by_position(O, pieces, ORDER, SEAMS, by=opts.get("by", "arc"))
    shrink = mdsew.shrinkage(fit, ORDER)
    print("shrinkage back to the cut size, % per piece:", dict(zip(ORDER, shrink)))
    for n in ORDER:
        f, sc = fit[n], fit[n]["scale"]
        print(f"{n}: {len(f['lines'])} traced lines; MD's piece {100 * (1 / sc[0] - 1):+.2f}% across, "
              f"{100 * (1 / sc[1] - 1):+.2f}% up; points within {f['worst']:.1f} mm of the draft")
    print("\n".join(report))
    if opts.get("dry") == "1":
        return
    tag = opts.get("tag", "a")
    head = mdsew.md_vars(DRAPE=f"{D.as_posix()}/drape-{tag}-", ZPRJ=f"{D.as_posix()}/gladiatrix-drapes-{tag}.zprj",
                         FABRIC=FABRICS[opts.get("fabric", "satin")], PAIRS=pairs, LAYER=[1 if n.startswith("face") else 0 for n in ORDER], SHRINK=shrink,
                         FROZEN=[ORDER.index("band_l")], PD=float(opts.get("pd", 8)),
                         STEPS=[int(s) for s in opts.get("steps", "100,300,600").split(",")])
    r = md(head + mdsew.SIMULATE, 3000, watch=False)
    print("MD", r.get("error") or r["result"])


def measure(opts):
    import mdsew
    tag = opts.get("tag", "a")
    frames = [(fr, D / f"drape-{tag}-{fr}.obj") for fr in ["start"] + opts.get("steps", "100,300,600").split(",")]
    print("\n".join(mdsew.measure_lines(mdsew.measure_drape(frames, D / "avatar.obj"), frames, height_offset_cm=.68)))


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    cmd = args[0] if args else ""
    opts = dict(a.split("=", 1) for a in args[1:] if "=" in a)
    if cmd == "prep":
        OPT.update(opts)
        prep()
    elif cmd == "drape":
        drape(opts)
    elif cmd == "measure":
        measure(opts)
    else:
        raise SystemExit(__doc__)
