"""Gladiatrix mini skirt, drafted flat and draped in Marvelous Designer (2026-12-10).



  tools\\bin\\blender.cmd --background reference/game/workbench/gladiatrix.blend --python-exit-code 1

      --python tools/gladiatrix_md_mini.py -- prep [gather=1.3]        the avatar and the four pieces (OBJs + outlines.json)

  python tools/gladiatrix_md_mini.py drape [tag=a] [pd=6] [steps=100,300,600] [dry=1] [avatar=hull|body] [fabric=georgette|chiffon|crepe|challis]

                                                             MD: put on, sew, satin, waistband frozen, settle, save

  python tools/gladiatrix_md_mini.py measure [tag=a]         each piece at each saved frame (mdsew.measure_drape)



Why MD: the mini skirt built in code round the body (tools/create_gladiatrix_mini.py, builds mini-v1..v3) still failed

the fresh-eyes review after three rounds (a waistband that didn't read, a placket too flush to see, kinks under the

band, gathers ironed flat where pushed off the skin). The user, 2026-12-10: "go with option 1, make it in MD".

The worked example is the Kunoichi skirt (tools/kunoichi_md_skirt.py): pieces on the hips' hull, frozen where they are

held, panels placed at their cut size and gathered by the seam.



The garment (pieces.json, mini_skirt; objects.md "Mini skirt route"):

- band_f, band_b: the waistband, 25 mm deep, on the hips' tape-measure line (frozen in MD: what holds the skirt), its

  top at the sash belt's middle (front 108.25, sides 112, back 113 cm above the sole; edges.json). Two halves so each

  panel sews to one whole line (MD 2025.2 sews whole lines only).

- skirt_f, skirt_b: the skirt, two rectangles each cut GATHER times its band's length, gathered into the band's lower

  edge by the seam; side seams at her left and right. The left side seam's top PLACKET is the placket (hooks, closed

  when worn): sewn in MD as it is worn, made a lap at the import. The hem: 92.5 at the sides and back, 88.5 at the

  centre front (edges.json), cut into each panel's lower edge.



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

D = ROOT / "reference/game/gladiatrix/md-mini"



BAND = .025                      # the waistband's depth [mine; Pop Princess's 31 mm]

OFF_CHANNEL = .004               # the band's lower edge off the hull [Kunoichi's]

OFF_TOP = .002                   # its top edge off the hull at its own height [Kunoichi's]

TOP_BAND = .004

GATHER = 1.3                     # each panel's top edge against its band: light gathers [mine]

EXTRA = .012                     # cut longer than the plumb drop, for the way over the hips [mine; Kunoichi 15 mm]

GAP = .008                       # the panels' side edges placed this far apart (m), so MD doesn't weld them [mine]

PLACKET = .100                   # the left side's placket from the band's top [pieces.json]

STEP = .004

ORDER = ["band_f", "skirt_f", "band_b", "skirt_b"]

NAMES = {"band_f": "Waistband front", "skirt_f": "Skirt front", "band_b": "Waistband back", "skirt_b": "Skirt back"}

SEAMS = [("skirt_f", "tl", "tr", "band_f", "bl", "br"),       # each panel's top edge to its band's lower edge

         ("skirt_b", "tl", "tr", "band_b", "bl", "br"),

         ("skirt_f", "tr", "br", "skirt_b", "tl", "bl"),      # her right side seam (a = 180 deg)

         ("skirt_b", "tr", "br", "skirt_f", "tl", "bl")]      # her left side seam (a = 360 = 0 deg): the placket's

FABRIC = "C:/Users/Public/Documents/MarvelousDesigner/New Assets/Fabric/V2_Woven_Satin_1.zfab"   # Kunoichi's satin

FABRICS = {k: f"C:/Users/Public/Documents/MarvelousDesigner/New Assets/Fabric/V2_Woven_{v}_1.zfab" for k, v in
           (("georgette", "Georgette"), ("chiffon", "Chiffon"), ("crepe", "Crepe_CDC"), ("challis", "Challis"))}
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

    gather = float(OPT.get("gather", GATHER))

    rig = bpy.data.objects["Armature"]

    rig.data.pose_position = "REST"

    bpy.context.view_layer.update()

    dg = bpy.context.evaluated_depsgraph_get()

    body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]

    SOLE = min((body.matrix_world @ v.co).z for v in body.data.vertices)



    def zw(cm):

        return SOLE + cm / 100



    def fr(a):

        return max(0.0, math.sin(a))



    def bk(a):

        return max(0.0, -math.sin(a))



    def zt(a):          # the band's top: the belt's middle [pack]

        return zw(112 - 3.75 * fr(a) ** 2 + 1.0 * bk(a))



    def zs(a):          # the band's lower edge: the seam

        return zt(a) - BAND



    def zh(a):          # the hem [pack]

        return zw(92.5 - 5.5 * fr(a) ** 1.5)     # one smooth arc from the side seams down to the centre front (user
        # 2026-12-10, mini-md6: "a smoother arc coming down from the sides"; the V and sin^6 hung as a tongue)
        # earlier: zw(92.5 - 6.0 * fr(a) ** 6)      # a V, 6 cm (mini-md2: 4 cm read "almost level" to fresh eyes): sin^2 (drape f) hung a flat U, 88.1-88.6 from 60 to 120 deg



    arm_groups = {g.index for g in body.vertex_groups

                  if any(k in g.name for k in ("Arm", "Elbow", "Wrist", "Hand", "Finger", "Thumb", "Index", "Middle",

                                                "Ring", "Pinky", "Clavicle", "Scapula", "Shoulder"))}

    armw = np.zeros(len(body.data.vertices))

    for v in body.data.vertices:

        armw[v.index] = sum(g.weight for g in v.groups if g.group in arm_groups)

    e = body.evaluated_get(dg)

    m = e.to_mesh()

    V = [body.matrix_world @ v.co for v in m.vertices]

    F = [tuple(p.vertices) for p in m.polygons if max(armw[i] for i in p.vertices) < .3]

    e.to_mesh_clear()

    keepf = [f for f in F if all(.40 <= V[i].z <= 1.30 for i in f)]

    used = sorted({i for f in keepf for i in f})

    re = {o: n for n, o in enumerate(used)}

    AV = [V[i] for i in used]

    AF = [tuple(re[i] for i in f) for f in keepf]

    write_obj(D / "avatar.obj", AV, AF, None, "avatar")

    # the collider the skirt drapes on: the seat's hollows filled to the tape-measure line. A skirt bridges the cleft

    # under the seat (garment review §2); drape a, on the bare body, sank 17-25 mm into it at the centre back. Each

    # vertex behind the hips' centre, from under the hem to the band, out to its 1 cm slice's convex hull [mine].

    def hull2(P):

        P = sorted(map(tuple, P))

        lo, hi = [], []

        for q in P:

            while len(lo) >= 2 and (lo[-1][0] - lo[-2][0]) * (q[1] - lo[-2][1]) - (lo[-1][1] - lo[-2][1]) * (q[0] - lo[-2][0]) <= 0:

                lo.pop()

            lo.append(q)

        for q in reversed(P):

            while len(hi) >= 2 and (hi[-1][0] - hi[-2][0]) * (q[1] - hi[-2][1]) - (hi[-1][1] - hi[-2][1]) * (q[0] - hi[-2][0]) <= 0:

                hi.pop()

            hi.append(q)

        return np.array(lo[:-1] + hi[:-1])

    AP = np.array([tuple(v) for v in AV])

    cy0 = float((AP[np.abs(AP[:, 2] - 1.0) < .01][:, 1].max() + AP[np.abs(AP[:, 2] - 1.0) < .01][:, 1].min()) / 2)

    HV, moved = [Vector(v) for v in AV], 0

    for k, q in enumerate(AP):

        if not ((.955 <= q[2] <= 1.13 and abs(q[0]) < .07) or (.90 <= q[2] < .955 and abs(q[0]) < .04)) or q[1] >= cy0:    # the cleft only: filled down to .86
            # (drapes b-d) it webbed the backs of the thighs together under the seat and caught the hem under it; a 4 cm
            # strip between the thighs under the seat keeps the back hem from folding in there (drape f: a point at the centre back)

            continue

        H = hull2(AP[np.abs(AP[:, 2] - q[2]) < .006][:, :2])

        d = np.array([q[0], q[1] - cy0]); d /= np.linalg.norm(d)

        best = 0.0

        for a_, b_ in zip(H, np.roll(H, -1, 0)):

            e_ = b_ - a_

            den = d[0] * e_[1] - d[1] * e_[0]

            if abs(den) < 1e-12:

                continue

            tt = ((a_[0]) * e_[1] - (a_[1] - cy0) * e_[0]) / den

            uu = ((a_[0]) * d[1] - (a_[1] - cy0) * d[0]) / den

            if tt > 0 and -1e-9 <= uu <= 1 + 1e-9:

                best = max(best, tt)

        R = math.hypot(q[0], q[1] - cy0)

        if best > R + .001:

            HV[k] = Vector((d[0] * best, cy0 + d[1] * best, q[2]))

            moved += 1

    write_obj(D / "avatar_hull.obj", HV, AF, None, "avatar")

    print(f"OUT avatar on the tape line: {moved} vertices of the seat pushed out to their slice's hull", flush=True)

    print(f"OUT avatar {len(AV)} vertices, {len(AF)} faces, sole {SOLE:.4f}", flush=True)

    tree = BVHTree.FromPolygons(HV, AF)      # placement clears the filled collider the skirt drapes on



    sl = [v for v in AV if abs(v.z - 1.0) < .01 and abs(v.x) < .12]

    CY = (max(v.y for v in sl) + min(v.y for v in sl)) / 2

    print(f"OUT hips' centre y {100 * CY:.1f} cm", flush=True)



    def r(a, z):

        d = Vector((math.cos(a), math.sin(a), 0))

        o = Vector((0, CY, z)) + d * .6

        h = tree.ray_cast(o, -d, .6)

        return (h[0] - Vector((0, CY, z))).length if h[0] is not None else 0.0



    def env(a, z0, z1, n=24):

        return max(r(a, z) for z in np.linspace(z0, z1, n))



    def pt(a, z, R):

        return Vector((R * math.cos(a), CY + R * math.sin(a), z))



    def cross(o, a, b):

        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])



    def hull_of(z_lo, z_hi, n=5):

        """The convex hull (x, y) of the body's section between z_lo(a) and z_hi(a), ray-cast every half degree."""

        sec = set()

        for a in np.radians(np.arange(-180, 180, .5)):

            for z in np.linspace(z_lo(a), z_hi(a), n):

                R = r(a, z)

                if R > 0:

                    sec.add((R * math.cos(a), CY + R * math.sin(a)))

        sec = sorted(sec)

        lo, hi = [], []

        for q in sec:

            while len(lo) >= 2 and cross(lo[-2], lo[-1], q) <= 0:

                lo.pop()

            lo.append(q)

        for q in reversed(sec):

            while len(hi) >= 2 and cross(hi[-2], hi[-1], q) <= 0:

                hi.pop()

            hi.append(q)

        return lo[:-1] + hi[:-1]



    def hull_r(hull, a):

        d = (math.cos(a), math.sin(a))

        best = 0.0

        for p_, q_ in zip(hull, hull[1:] + hull[:1]):

            ex, ey = q_[0] - p_[0], q_[1] - p_[1]

            den = d[0] * ey - d[1] * ex

            if abs(den) < 1e-12:

                continue

            t = ((p_[0]) * ey - (p_[1] - CY) * ex) / den

            u = ((p_[0]) * d[1] - (p_[1] - CY) * d[0]) / den

            if t > 0 and -1e-9 <= u <= 1 + 1e-9:

                best = max(best, t)

        return best



    AS = np.radians(np.arange(-20, 381, 1.0))

    H_SEAM = hull_of(lambda a: zs(a) - .015, lambda a: zs(a) + .010)

    H_TOP = hull_of(lambda a: zt(a) - TOP_BAND, lambda a: zt(a) + .003)

    RC0 = np.array([hull_r(H_SEAM, a) for a in AS])

    RT0 = np.array([hull_r(H_TOP, a) for a in AS])



    def smooth_deg(R, sig):

        k = np.exp(-.5 * (np.arange(-3 * sig, 3 * sig + 1) / sig) ** 2)

        Rp = np.pad(R, 3 * sig, mode="edge")

        w = max(1, sig // 2)

        Rm = np.array([Rp[max(0, i - w):i + w + 1].max() for i in range(len(Rp))])

        return np.convolve(Rm, k / k.sum(), mode="valid")

    SIG = 6

    RC = smooth_deg(RC0, SIG) + OFF_CHANNEL

    RT = smooth_deg(RT0, SIG) + OFF_TOP

    for dg_ in (0, 45, 90, 135, 180, 270):

        k_ = int(np.argmin(np.abs(AS - math.radians(dg_))))

        a_ = AS[k_]

        print(f"OUT at {dg_:4d} deg: top {100 * (zt(a_) - SOLE):.1f} cm, hull {1000 * RT0[k_]:.0f} placed "

              f"{1000 * RT[k_]:.0f} skin {1000 * r(a_, zt(a_)):.0f} | seam {100 * (zs(a_) - SOLE):.1f} cm, hull "

              f"{1000 * RC0[k_]:.0f} placed {1000 * RC[k_]:.0f} skin {1000 * r(a_, zs(a_)):.0f} mm", flush=True)



    def rc(a):

        return float(np.interp(a, AS, RC))



    def rct(a):

        return float(np.interp(a, AS, RT))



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



    def orient(V, UV, F, nu, nv):

        f = F[(nv // 2) * nu + nu // 2]

        a, b, c = (V[i] for i in f[:3])

        n3 = (b - a).cross(c - a)

        out = Vector((a.x, a.y - CY, 0))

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

        return sum(((V[f[1]] - V[f[0]]).cross(V[f[3]] - V[f[0]]).length + (V[f[1]] - V[f[2]]).cross(V[f[3]] - V[f[2]]).length) / 2

                   for f in F)



    def flat_area(UV, F):

        def tri(a, b, c):

            return abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])) / 2

        return sum(tri(UV[f[0]], UV[f[1]], UV[f[3]]) + tri(UV[f[2]], UV[f[3]], UV[f[1]]) for f in F)



    # the halves: angles from her left side round the front to her right (front), and on round the back (back); each

    # piece stops GAP/2 short of the side lines so its edges are placed apart

    def da(a, R):

        return (GAP / 2) / R

    spans = {"f": (0.0, math.pi), "b": (math.pi, 2 * math.pi)}

    pieces, info = {}, {}

    for s, (a0, a1) in spans.items():

        a0 += da(a0, rc(a0))

        a1 -= da(a1, rc(a1))



        def c_top(u, a0=a0, a1=a1):

            a = a0 + (a1 - a0) * u

            return pt(a, zt(a), rct(a))



        def c_bot(u, a0=a0, a1=a1):

            a = a0 + (a1 - a0) * u

            return pt(a, zs(a), rc(a))

        nu = 120

        us = np.linspace(0, 1, nu + 1)

        Tp, Bp = [c_top(u) for u in us], [c_bot(u) for u in us]

        Lb = float(sum((q - p).length for p, q in zip(Bp, Bp[1:])))



        def third(p, q, dp, dq):

            d = np.linalg.norm(q - p)

            x = (dp * dp - dq * dq + d * d) / (2 * d)

            y = math.sqrt(max(dp * dp - x * x, 0.0))

            e_ = (q - p) / d

            n = np.array([e_[1], -e_[0]])

            return p + e_ * x + n * y

        fB, fT = [np.array([0.0, 0.0])], [np.array([0.0, (Tp[0] - Bp[0]).length])]

        for i in range(nu):

            fB.append(third(fB[i], fT[i], (Bp[i + 1] - Bp[i]).length, (Bp[i + 1] - Tp[i]).length))

            fT.append(third(fB[i + 1], fT[i], (Tp[i + 1] - Bp[i + 1]).length, (Tp[i + 1] - Tp[i]).length))



        def c_flat(u, v, fB=fB, fT=fT, nu=nu):

            i = int(round(u * nu))

            q = fT[i] + (fB[i] - fT[i]) * v

            return (float(q[0]), float(q[1]))

        V, UV, F = grid(nu, 4, c_top, c_bot, c_flat)

        pieces["band_" + s] = (V, UV, F, nu, 4)



        # the panel: cut gather x the band's seam length; each column's length the plumb drop from the seam to the

        # hem + EXTRA; placed full size (MD's importer scales a piece to its placed size), clear of the body

        Wt = gather * Lb

        Lcol = lambda u, a0=a0, a1=a1: zs(a0 + (a1 - a0) * u) - zh(a0 + (a1 - a0) * u) + EXTRA



        def wide(q, k=gather):

            return Vector((q.x * k, CY + (q.y - CY) * k, q.z))



        def p_top(u, a0=a0, a1=a1):

            a = a0 + (a1 - a0) * u

            return wide(pt(a, zs(a), rc(a)))

        hem_k = [1.0]

        FLOOR = [env(a0 + (a1 - a0) * u, zh(a0 + (a1 - a0) * u) - .01, zs(a0 + (a1 - a0) * u), 16) + .012

                 for u in np.linspace(0, 1, 121)]



        def p_bot(u, a0=a0, a1=a1):

            a = a0 + (a1 - a0) * u

            R = max(gather * rc(a) * hem_k[0], float(np.interp(u, np.linspace(0, 1, 121), FLOOR)))

            return pt(a, zs(a) - Lcol(u) * .97, R)



        def p_flat(u, v):

            return (u * Wt, -v * Lcol(u))      # top edge straight (it is gathered), the hem cut to each length

        lo_k, hi_k = .5, 2.0

        for _ in range(16):

            hem_k[0] = (lo_k + hi_k) / 2

            V, UV, F = grid(60, 20, p_top, p_bot, p_flat)

            if area(V, F) > flat_area(UV, F):

                hi_k = hem_k[0]

            else:

                lo_k = hem_k[0]

        V, UV, F = grid(120, 40, p_top, p_bot, p_flat)

        for k, q in enumerate(V):          # every point clear of the body by 12 mm (Kunoichi drape a)

            a = math.atan2(q.y - CY, q.x)

            need = env(a, q.z, zs(a), 12) + .012     # clear of all the body between it and the seam: drape b's hem,
            #                                          placed under the seat's overhang, stayed caught under it

            R = math.hypot(q.x, q.y - CY)

            if R < need:

                V[k] = pt(a, q.z, need)

        pieces["skirt_" + s] = (V, UV, F, 120, 40)

        info[s] = dict(band_mm=round(1000 * Lb), panel_top_mm=round(1000 * Wt),

                       lengths_mm=[round(1000 * Lcol(u)) for u in (0, .25, .5, .75, 1)])

        print(f"OUT {s}: band {1000 * Lb:.0f} mm, panel top {1000 * Wt:.0f} mm, lengths at u 0/.25/.5/.75/1 "

              f"{info[s]['lengths_mm']} mm", flush=True)



    outl = {}

    for key, (V, UV, F, nu, nv) in pieces.items():

        UV = norm_uv(orient(V, UV, F, nu, nv))

        ratio = area(V, F) / flat_area(UV, F)

        print(f"OUT {key}: placed area / cut area {ratio:.3f}", flush=True)

        write_obj(D / f"{key}.obj", V, F, UV, key)

        ring = (list(range(nu + 1)) +

                [j * (nu + 1) + nu for j in range(1, nv + 1)] +

                [nv * (nu + 1) + i for i in range(nu - 1, -1, -1)] +

                [j * (nu + 1) for j in range(nv - 1, 0, -1)])

        corners = {0: "tl", nu: "tr", nv * (nu + 1) + nu: "br", nv * (nu + 1): "bl"}

        pts, names, last = [], [], None

        for k in ring:

            q = np.array(UV[k])

            if k in corners:

                pts.append([1000 * q[0], 1000 * q[1], 0])

                names.append(corners[k])

                last = q

            elif np.linalg.norm(q - last) >= STEP:

                pts.append([1000 * q[0], 1000 * q[1], 2])

                last = q

        signed = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) / 2

        outl[key] = dict(points=pts, corners=names, ccw=bool(signed > 0))

        ext = np.array(UV).max(0) * 1000

        print(f"OUT {key}: {len(V)} vertices, flat {ext[0]:.0f} x {ext[1]:.0f} mm, {len(pts)} outline points", flush=True)

    (D / "outlines.json").write_text(json.dumps(outl))

    (D / "draft.json").write_text(json.dumps(dict(CY=CY, SOLE=SOLE, gather=gather, band_mm=BAND * 1000,

                                                  extra_mm=EXTRA * 1000, halves=info), indent=1))

    print("OUT wrote", D, flush=True)





# ============================================================================================== MD: drape and measure ===

def drape(opts):

    import mdsew

    from mdsew import md

    O = json.loads((D / "outlines.json").read_text())

    r = md("import utility_api\nutility_api.NewProject()\nresult = 1", watch=False)

    if r.get("error"):

        raise SystemExit(r["error"])

    av = "avatar_hull.obj" if opts.get("avatar", "hull") == "hull" else "avatar.obj"

    r = md(mdsew.md_vars(CLEAN="", AVATAR=(D / av).as_posix(), OBJS=[f"{D.as_posix()}/{n}.obj" for n in ORDER],

                         ORDER=ORDER, MIRRORS=[], NAMES=[NAMES[n] for n in ORDER]) + mdsew.PLACE, 900, watch=False)

    if r.get("error"):

        raise SystemExit(r["error"])

    pieces = r["result"]["pieces"]

    pairs, fit, report = mdsew.sew_by_position(O, pieces, ORDER, SEAMS)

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

    head = mdsew.md_vars(DRAPE=f"{D.as_posix()}/drape-{tag}-", ZPRJ=f"{D.as_posix()}/gladiatrix-mini-{tag}.zprj",

                         FABRIC=FABRICS.get(opts.get("fabric", ""), FABRIC), PAIRS=pairs, LAYER=[0, 0, 0, 0], SHRINK=shrink,

                         FROZEN=[ORDER.index("band_f"), ORDER.index("band_b")], PD=float(opts.get("pd", 6)),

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

