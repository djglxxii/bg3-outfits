"""Santa's Enchantress skirt: the bow at the top of the slit (SE_SkirtBow) and the gold bell hung from its knot
(SE_SkirtBell). Stage 3: shapes only.

  tools\\bin\\blender.cmd --background reference/game/workbench/santa-enchantress.blend --python-exit-code 1
      --python tools/create_santa_enchantress_skirt_bow.py -- [--save]

The bow (pieces.json skirt_bow): our own, shaped after the CHAR Maid side bow (catalogue HUM_F_ARM_Maid_Dress#17, K5,
study only: no vertex of it is used): a bow-tie of two puffed loops pinched at the middle, a wrap over the pinch, two
tails splaying from under the wrap with angled ends. Static and rigid (the user, 2026-12-14). K5 is 12 x 16 cm; ours is
82 mm across (the pieces file's 80), its loops 38 mm tall at their ends, its tails 62 and 56 mm. The wrap is a band
round the pinch, thick_sheet's two layers with bound ends; the loops are one closed tube through it, pinched at the
middle; the tails start inside the wrap and leave from its bottom. The knot is 31 mm above the slit's top (102.5 cm,
the painted front: the knot about 30 mm above the top).

Laid out in bow coordinates, t across (mm), u up, n off the garment, and set on the garment's outer surface: a smooth
surface R(a, z) fitted to where rays from outside first meet the skirt or its fur, round the slit's angle (the V's
gap and the fur's tufts left out of the fit).

The bell (pieces.json bell_skirt): a cup turned on the outline of Larian's trumpet finial
(HUM_F_CLT_Doublet_Rich_C_Body#01): its thin stem flaring to a 28 mm mouth, 26 mm tall (32 with its loop, the pieces
file), a rolled rim and a cavity 1.2 mm inside, a 6 mm clapper ball in it. The finial itself is too coarse to cut a
mouth from (see the bell's section). It hangs from a thread loop stitched under the wrap, by a jump ring (4 mm inside, 1.2 mm wire) and its own top loop
(3 mm inside), three links each through the next. It leans back on what is behind it: the tilt is searched, the least
that meets nothing: it rests against the tails or the fur.

Sizes are mine from the K5 picture and the painted front unless the pieces file is named.
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
BOW, BELL = "SE_SkirtBow", "SE_SkirtBell"
FUR, SKIRT, BODY, CARDS = "SE_SkirtFur", "SE_Skirt", "HUM_F_NKD_Body_A_Mesh", "SE_SkirtFurCards"
COLL, MAT, ATTR = "SE_ClothesItem", "SE_Clothes", "SE_Region"
TAG_LOOP, TAG_WRAP, TAG_TAIL, TAG_BELL, TAG_RING, TAG_CLAP = 88, 89, 90, 93, 94, 97
SOLE, CY, CX = -0.00676, -0.0199, 0.0001
MM = .001
KNOT_Z = 102.5                     # cm above the sole (front readings)
HALF_W = 41.0                      # mm, loops end to end 82
PINCH = 8.0                        # |t| within which the loops are pinched
SIDES, RINGS = 20, 22
N_BASE = 2.5                       # the loops' back face off the garment
WRAP_T, WRAP_THICK = 7.0, 1.5
TAILS = ((-1, 62.0, 27.0), (1, 56.0, 31.0))   # side, length mm, angle from plumb deg (K5: the left one longer)
TAIL_W = (10.5, 15.0)
MOUTH = 28.0
CLEAR = 0.8
REPORT = ROOT / "projects/santa-enchantress-clothes/review/stage3-skirt-bow-bell.json"


def out(*a):
    print("OUT", *a, flush=True)


def ang(q):
    return math.atan2(q.y - CY, q.x - CX)


def tree_of(name):
    v, t = ml.world_mesh(bpy.data.objects[name], True)
    return BVHTree.FromPolygons(v, t, all_triangles=True), v, t


def superellipse(a, b, sides, p=2.5):
    pts = []
    for k in range(sides):
        th = math.tau * k / sides
        c, s = math.cos(th), math.sin(th)
        pts.append((a * math.copysign(abs(c) ** (2 / p), c), b * math.copysign(abs(s) ** (2 / p), s)))
    return pts


def main():
    rig = bpy.data.objects["Armature"]
    rig.data.pose_position = "REST"
    bpy.context.view_layer.update()
    T_sk, _, _ = tree_of(SKIRT)
    T_fur, FV, _ = tree_of(FUR)
    # the slit's angle: the fur's highest point (it wraps the V's top)
    top = max(FV, key=lambda q: q.z)
    a0 = ang(top)
    z0 = SOLE + KNOT_Z / 100
    out(f"slit top at {math.degrees(a0):.1f} deg, {100 * (top.z - SOLE):.1f} cm; knot at {KNOT_Z} cm")

    # --- the garment's outer surface round the slit: R(a, z), a quadratic fit to rays from outside -----------------
    samples = []
    for da in np.linspace(-.42, .42, 29):
        for dz in np.linspace(-.075, .03, 22):
            a, z = a0 + da, z0 + dz
            d = Vector((math.cos(a), math.sin(a), 0))
            o = Vector((CX, CY, z)) + d * .40
            best = None
            for T in (T_sk, T_fur):
                hit = T.ray_cast(o, -d, .40)
                if hit[0] is not None and (best is None or hit[3] < best):
                    best = hit[3]
            if best is not None:
                samples.append((da, dz, .40 - best))
    S = np.array(samples)
    med = np.median(S[:, 2])
    keep = S[:, 2] > med - .012           # the V's gap: rays that pass through it meet the far side
    for _ in range(3):
        A = np.c_[np.ones(keep.sum()), S[keep, 0], S[keep, 1], S[keep, 0] ** 2, S[keep, 0] * S[keep, 1], S[keep, 1] ** 2]
        coef, *_ = np.linalg.lstsq(A, S[keep, 2], rcond=None)
        full = np.c_[np.ones(len(S)), S[:, 0], S[:, 1], S[:, 0] ** 2, S[:, 0] * S[:, 1], S[:, 1] ** 2] @ coef
        res = S[:, 2] - full
        # an envelope: the surface lies on the outermost points, so the fit is lifted to their 95th percentile
        keep = keep & (np.abs(res) < .006)
    lift = np.percentile(res[keep], 95)
    R0 = lambda da, dz: float(coef @ [1, da, dz, da * da, da * dz, dz * dz] + lift)   # noqa: E731
    out(f"surface fit from {keep.sum()} of {len(S)} rays; residual p95 {1000 * np.percentile(np.abs(res[keep]), 95):.1f} mm, "
        f"lift {1000 * lift:.1f} mm; radius at the knot {1000 * R0(0, 0):.1f} mm")

    def place(t, u, n):
        """bow coordinates (mm) to the workbench: t along the surface at the knot's height, u up, n out."""
        r_k = R0(0, 0)
        da = t * MM / r_k
        dz = u * MM
        r = R0(da, dz) + n * MM
        a = a0 + da
        return Vector((CX + r * math.cos(a), CY + r * math.sin(a), z0 + dz))

    # --- the loops: one closed tube along t, pinched at the middle ---------------------------------------------------
    def loop_hd(t):
        s = max(0.0, (abs(t) - PINCH) / (HALF_W - PINCH))
        h = 5.0 + 14.0 * s ** .7
        if s > .74:                      # the outer corners rounded, as satin folds over (clay v1: hard square ends)
            h *= .5 + .5 * math.sqrt(max(0.0, 1 - ((s - .74) / .26) ** 2))
        d = 2.2 + 3.3 * math.sin(math.pi * min(1.0, s) * .85)
        if s > .86:
            d *= max(.18, math.sqrt(max(0.0, 1 - ((s - .86) / .14) ** 2)))
        return h, d

    bow = ml.Part()
    ts = list(np.linspace(-HALF_W, HALF_W, 2 * RINGS + 1))
    ring_ids = []
    for t in ts:
        h, d = loop_hd(t)
        ids = []
        for (uu, nn) in superellipse(h, d, SIDES):
            ids.append(len(bow.verts))
            bow.verts.append(place(t, uu + .9 * (abs(t) / HALF_W) ** 2, N_BASE + d + nn))
        ring_ids.append(ids)
    faces, tags = [], []
    for r in range(len(ring_ids) - 1):
        A, B = ring_ids[r], ring_ids[r + 1]
        for k in range(SIDES):
            faces.append((A[k], A[(k + 1) % SIDES], B[(k + 1) % SIDES], B[k]))
            tags.append(TAG_LOOP)
    for ends, rev in ((ring_ids[0], True), (ring_ids[-1], False)):
        c = sum((bow.verts[i] for i in ends), Vector()) / len(ends)
        ci = len(bow.verts)
        bow.verts.append(c)
        for k in range(SIDES):
            f = (ends[k], ends[(k + 1) % SIDES], ci)
            faces.append(tuple(reversed(f)) if not rev else f)
            tags.append(TAG_LOOP)
    bow.faces, bow.tags = faces, tags

    # --- the wrap: a band round the pinch, given thickness (bound ends) ----------------------------------------------
    wrap = ml.Part()
    h0, d0 = loop_hd(0)
    wa, wd = h0 + 1.3, d0 + .65                     # inside the band: the pinched loops plus 1.3 / 0.65 mm
    wc = N_BASE + d0
    w_rows = []
    for t in np.linspace(-WRAP_T, WRAP_T, 7):
        ids = []
        for (uu, nn) in superellipse(wa, wd, SIDES):
            ids.append(len(wrap.verts))
            wrap.verts.append(place(t, uu, wc + nn))
        w_rows.append(ids)
    for r in range(len(w_rows) - 1):
        A, B = w_rows[r], w_rows[r + 1]
        for k in range(SIDES):
            # faces out (away from the band's axis): the sheet is the inner face
            wrap.faces.append((A[k], B[k], B[(k + 1) % SIDES], A[(k + 1) % SIDES]))
            wrap.tags.append(TAG_WRAP)
    # faces out, away from the band's axis (the knot's centre line): thick_sheet grows the sheet along them
    axis_pt = place(0, 0, wc)
    f0 = wrap.faces[0]
    q0, q1, q2 = (wrap.verts[i] for i in f0[:3])
    if (q1 - q0).cross(q2 - q0).dot(q0 - axis_pt) < 0:
        wrap.faces = [tuple(reversed(f)) for f in wrap.faces]
    wrap, _ = ml.thick_sheet(wrap, WRAP_THICK * MM, 4)

    # --- the tails: from inside the wrap, out of its bottom, splayed, angled ends -----------------------------------
    tails = ml.Part()
    u_top = -(wa + WRAP_THICK) - .3            # just under the wrap's bottom: they read as coming from under the knot
    for sgn, length, deg in TAILS:
        th = math.radians(deg)
        cols, rows = 4, 18
        # the centre line, integrated: straight down, turning to the tail's angle over its first 12 mm
        cl, phis = [(sgn * (.9 + TAIL_W[0] / 2), u_top)], [0.0]   # 1.8 mm apart: each bound edge rounds 0.5 out
        step = length / rows
        for i in range(rows):
            L = (i + .5) * step
            sm = min(1.0, L / 12.0)
            phi = th * sm * sm * (3 - 2 * sm)
            t_, u_ = cl[-1]
            cl.append((t_ + sgn * math.sin(phi) * step, u_ - math.cos(phi) * step))
            phis.append(phi)
        grid = []
        for i in range(rows + 1):
            s_ = i / rows
            w = TAIL_W[0] + (TAIL_W[1] - TAIL_W[0]) * s_
            phi = phis[i]
            dv = (sgn * math.sin(phi), -math.cos(phi))
            perp = (-dv[1], dv[0])
            row = []
            for j in range(cols + 1):
                q = j / cols - .5
                # the angled end: the outer corner 7 mm longer than the inner
                ext = 7.0 * (q * sgn * (1 if perp[0] >= 0 else -1) + .5) if i == rows else 0.0
                tt = cl[i][0] + q * w * perp[0] + ext * dv[0]
                uu = cl[i][1] + q * w * perp[1] + ext * dv[1]
                row.append(len(tails.verts))
                tails.verts.append(place(tt, uu, 1.0))
            grid.append(row)
        for i in range(rows):
            for j in range(cols):
                f = (grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j])
                tails.faces.append(f)
                tails.tags.append(TAG_TAIL)
    # outward: away from the garment
    norm_out = []
    for f in tails.faces:
        p = [tails.verts[i] for i in f]
        nrm = (p[1] - p[0]).cross(p[2] - p[0])
        c = sum(p, Vector()) / 4
        rad = Vector((c.x - CX, c.y - CY, 0)).normalized()
        norm_out.append(nrm.dot(rad) > 0)
    tails.faces = [f if ok else tuple(reversed(f)) for f, ok in zip(tails.faces, norm_out)]
    tails, _ = ml.thick_sheet(tails, 1.0 * MM, 4)

    part = ml.Part()
    for p_ in (bow, wrap, tails):
        part.add(p_.verts, p_.faces, p_.tags)
    for name in (BOW, BELL):
        if name in bpy.data.objects:
            bpy.data.objects.remove(bpy.data.objects[name])
    bobj, btris = ml.make_object(BOW, part, COLL, MAT, tag_attr=ATTR)
    bobj.parent = rig
    bobj.modifiers.new("Armature", "ARMATURE").object = rig
    out(f"{BOW}: {btris} triangles")

    # --- the bell: a cup turned on the outline of Larian's trumpet finial ------------------------------------------
    # The finial (HUM_F_CLT_Doublet_Rich_C_Body#01, part 8) is 149 vertices, its far end a four-pointed pyramid: cut
    # through its widest ring it gives a jagged four-lobed rim, 6 to 17 mm from its axis (measured 2026-12-14). So the
    # bell is turned on its outline instead: its thin stem flaring to the mouth, as the intake's "our own cup bell"
    # (the user, 2026-12-14). Outer outline (z up from the mouth, mm), a rolled rim, a cavity WALL inside it.
    OUTER = [(26.0, 0.0), (25.6, 1.6), (25.0, 2.6), (23.5, 3.6), (21.0, 4.6), (18.0, 5.8), (14.0, 7.6), (10.0, 9.6),
             (6.0, 11.8), (2.0, 13.4), (.5, 14.0)]
    RIM = [(-.15, 13.85), (-.35, 13.4), (-.2, 12.95), (.3, 12.8)]
    INNER = [(2.0, 12.2), (6.0, 10.6), (10.0, 8.4), (14.0, 6.4), (17.0, 4.9), (19.5, 3.4), (21.0, 2.0), (21.6, 0.0)]
    prof = OUTER + RIM + INNER
    NS = 28
    bell = ml.Part()
    ids = []
    for (z, r) in prof:
        if r == 0.0:
            ids.append([len(bell.verts)])
            bell.verts.append(Vector((0, 0, z * MM)))
        else:
            row = []
            for k in range(NS):
                a_ = math.tau * k / NS
                row.append(len(bell.verts))
                bell.verts.append(Vector((r * math.cos(a_) * MM, r * math.sin(a_) * MM, z * MM)))
            ids.append(row)
    bfaces = []
    for A, B in zip(ids, ids[1:]):
        for k in range(NS):
            if len(A) == 1:
                bfaces.append((A[0], B[(k + 1) % NS], B[k]))
            elif len(B) == 1:
                bfaces.append((A[k], A[(k + 1) % NS], B[0]))
            else:
                bfaces.append((A[k], A[(k + 1) % NS], B[(k + 1) % NS], B[k]))
    # wound out: the outer surface's normals away from the axis
    f0 = bfaces[NS + 3]
    p0, p1, p2 = (bell.verts[i] for i in f0[:3])
    if (p1 - p0).cross(p2 - p0).dot(Vector((p0.x, p0.y, 0))) < 0:
        bfaces = [tuple(reversed(f)) for f in bfaces]
    bell.faces, bell.tags = bfaces, [TAG_BELL] * len(bfaces)
    cup_h = OUTER[0][0] * MM
    # the clapper: a 6 mm ball inside the mouth, hung on a short wire from the cavity's top
    def sphere(part, c, r, tag, nu=8, nv=12):
        base = len(part.verts)
        part.verts.append(c + Vector((0, 0, r)))
        for i_ in range(1, nu):
            for j_ in range(nv):
                th, ph = math.pi * i_ / nu, math.tau * j_ / nv
                part.verts.append(c + Vector((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th))) * r)
        part.verts.append(c + Vector((0, 0, -r)))
        bot = len(part.verts) - 1
        at = lambda i_, j_: base + 1 + (i_ - 1) * nv + j_ % nv   # noqa: E731
        for j_ in range(nv):
            part.faces.append((base, at(1, j_), at(1, j_ + 1)))
            part.tags.append(tag)
            part.faces.append((at(nu - 1, j_ + 1), at(nu - 1, j_), bot))
            part.tags.append(tag)
        for i_ in range(1, nu - 1):
            for j_ in range(nv):
                part.faces.append((at(i_, j_), at(i_ + 1, j_), at(i_ + 1, j_ + 1), at(i_, j_ + 1)))
                part.tags.append(tag)
    sphere(bell, Vector((0, 0, 3.6 * MM)), 3.0 * MM, TAG_CLAP)

    def torus(part, c, axis, R, w, tag, nu=16, nv=8):
        axis = Vector(axis).normalized()
        e1 = axis.orthogonal().normalized()
        e2 = axis.cross(e1)
        base = len(part.verts)
        for i_ in range(nu):
            th = math.tau * i_ / nu
            radial = e1 * math.cos(th) + e2 * math.sin(th)
            for j_ in range(nv):
                ph = math.tau * j_ / nv
                part.verts.append(c + radial * (R + w * math.cos(ph)) + axis * (w * math.sin(ph)))
        at = lambda i_, j_: base + (i_ % nu) * nv + j_ % nv   # noqa: E731
        for i_ in range(nu):
            for j_ in range(nv):
                part.faces.append((at(i_, j_), at(i_ + 1, j_), at(i_ + 1, j_ + 1), at(i_, j_ + 1)))
                part.tags.append(tag)

    # the bell's own top loop (axis n: local y after the lean), on the stem's tip
    LC = (1.5 + .6) * MM
    WC = .6 * MM
    torus(bell, Vector((0, 0, cup_h + LC + WC - .5 * MM)), (0, 1, 0), LC, WC, TAG_RING)   # its wire sunk 0.5 mm into the tip, cast with it (fresh eyes, choker pass 3, 2026-12-15)
    top_of_loop = cup_h + LC + WC - .5 * MM + LC     # the loop's top wire centre

    # --- hang it: thread loop under the wrap (axis n), jump ring (axis t), the bell's loop (axis n) ----------------
    T_bow = BVHTree.FromPolygons([bobj.matrix_world @ v.co for v in bobj.data.vertices],
                                 [tuple(p.vertices) for p in bobj.data.polygons])
    wrap_bottom_u = -(wa + WRAP_THICK)
    RA, WA_ = 1.65 * MM, .45 * MM
    RB, WB = 2.6 * MM, .6 * MM
    # frame at the knot
    pk = place(0, 0, wc)
    n_dir = (place(0, 0, wc + 10) - pk).normalized()
    t_dir = (place(1, 0, wc) - place(-1, 0, wc)).normalized()
    u_dir = n_dir.cross(t_dir).normalized()
    if u_dir.z < 0:
        u_dir = -u_dir
    # the bell hangs plumb (garment review 2026-12-14: "a bell on a jump ring hangs plumb"): the chain below the thread
    # loop runs straight down the world's z, not along the skirt's surface, and the thread loop is set out from the
    # tails until the plumb bell clears the skirt, the fur, the bow and the body
    knot_n, knot_t = n_dir, t_dir
    u_dir = Vector((0, 0, 1))
    n_dir = Vector((knot_n.x, knot_n.y, 0)).normalized()
    t_dir = n_dir.cross(u_dir).normalized()
    if t_dir.dot(knot_t) < 0:
        t_dir = -t_dir
    T_all = [tree_of(n)[0] for n in (SKIRT, FUR)] + [T_bow]
    T_body = tree_of(BODY)[0]
    best = None
    nA0 = max(wc, 2.0 + 1.5 + (RB + WB) / MM)   # 1.5: the garment flares out below the knot
    # a bell resting on cloth that slopes out below it tips with its mouth out by that slope, no more: the least lean
    # from the plumb line, the thread loop at most NA_MAX past the tails so it stays under the knot
    NA_MAX = float(next((a.split("=")[1] for a in ARGS if a.startswith("na_max=")), 4.0))
    for deg in range(0, 31, 2):
        for step in range(0, int(NA_MAX / .5) + 1):
            nA = nA0 + .5 * step
            cA = place(0, wrap_bottom_u - .2 - (RA + WA_) / MM, nA)
            rings = ml.Part()
            torus(rings, cA, knot_n, RA, WA_, TAG_RING)
            hang = cA - u_dir * (RA - (WA_ + WB) - .1 * MM + RB)            # the jump ring's centre, its top wire on A's bottom
            torus(rings, hang, t_dir, RB, WB, TAG_RING)
            pivot = hang - u_dir * (RB - (WB + WC) - .1 * MM)               # where the bell's loop's top wire rests
            lean = Matrix.Rotation(math.radians(deg), 4, t_dir)
            if (lean @ Vector((0, 0, -1))).dot(n_dir) < 0:        # the mouth swings out, away from the garment
                lean = Matrix.Rotation(-math.radians(deg), 4, t_dir)
            basis = Matrix((t_dir, n_dir, u_dir)).transposed().to_4x4()
            M = Matrix.Translation(pivot) @ lean @ basis @ Matrix.Translation(Vector((0, 0, -top_of_loop)))
            Vw = [M @ v for v in bell.verts]
            tb = BVHTree.FromPolygons(Vw, bell.faces)
            tr = BVHTree.FromPolygons(rings.verts, rings.faces)
            hits = [len(tb.overlap(T)) for T in T_all] + [len(tb.overlap(T_body))] + [len(tr.overlap(T)) for T in T_all[:2]]
            if "debug=1" in ARGS:
                out(f"lean {deg} nA {nA:.1f}: overlaps skirt/fur/bow/body, rings skirt/fur {hits}")
            if any(hits):
                continue
            dmin = min(min((T.find_nearest(v)[3] or 1) for T in T_all[:2]) for v in Vw[::3]) / MM
            best = (deg, M, dmin)
            break
        if best is not None:
            break
    if best is None:
        raise RuntimeError("the plumb bell meets the skirt, the fur, the bow or the body at every offset up to 20 mm")
    deg, M, dmin = best
    bell.verts = [M @ v for v in bell.verts]
    bell.add(rings.verts, rings.faces, rings.tags)
    lobj, ltris = ml.make_object(BELL, bell, COLL, MAT, tag_attr=ATTR)
    lobj.parent = rig
    lobj.modifiers.new("Armature", "ARMATURE").object = rig
    out(f"{BELL}: {ltris} triangles; cup {MOUTH:.0f} mm across, {1000 * cup_h:.1f} mm tall (+ loop); leans {deg} deg, "
        f"clears by {dmin:.1f} mm; thread loop {nA:.1f} mm out")

    objs = {n: ml.world_mesh(bpy.data.objects[n], True) for n in (BOW, BELL, SKIRT, FUR, BODY, "SE_SkirtPom")
            if n in bpy.data.objects}
    own, pairs = ml.crossings(objs)
    out(f"crossings own {own}, between {pairs}")
    if "debug=1" in ARGS:
        from collections import Counter
        for ob_ in (bobj, lobj):
            m_ = ob_.data
            tg = [0] * len(m_.polygons)
            m_.attributes[ATTR].data.foreach_get("value", tg)
            V_ = [ob_.matrix_world @ v.co for v in m_.vertices]
            F_ = [tuple(p.vertices) for p in m_.polygons]
            tr = BVHTree.FromPolygons(V_, F_)
            cnt = Counter()
            for i, j in tr.overlap(tr):
                if i < j and not set(F_[i]) & set(F_[j]):
                    cnt[tuple(sorted((tg[i], tg[j])))] += 1
            out(ob_.name, "crossings by tag pair", dict(cnt))
        def tagged(ob_):
            m_ = ob_.data
            tg = [0] * len(m_.polygons)
            m_.attributes[ATTR].data.foreach_get("value", tg)
            V_ = [ob_.matrix_world @ v.co for v in m_.vertices]
            F_ = [tuple(p.vertices) for p in m_.polygons]
            return BVHTree.FromPolygons(V_, F_), tg, V_, F_
        ta, tga, Va, Fa = tagged(bobj)
        tb_, tgb, Vb, Fb = tagged(lobj)
        cnt = Counter()
        for i, j in ta.overlap(tb_):
            cnt[(tga[i], tgb[j])] += 1
        ex = next(iter(ta.overlap(tb_)), None)
        if ex:
            c_ = sum((Vb[k] for k in Fb[ex[1]]), Vector()) / len(Fb[ex[1]])
            out("bow x bell example at z cm", round(100 * (c_.z - SOLE), 2))
        out("bow x bell by tag pair", dict(cnt))
    lo = min(min((bobj.matrix_world @ v.co).z for v in bobj.data.vertices),
             min((lobj.matrix_world @ v.co).z for v in lobj.data.vertices))
    REPORT.write_text(json.dumps(dict(bow_triangles=btris, bell_triangles=ltris, knot_cm=KNOT_Z,
                                      bell_lean_deg=deg, bell_clear_mm=round(dmin, 1), lowest_cm=round(100 * (lo - SOLE), 1),
                                      crossings=dict(own=own, between={str(k): v for k, v in pairs.items()})), indent=1))
    if "--save" in ARGS:
        bpy.ops.wm.save_mainfile()
        out("saved", bpy.data.filepath)


main()
