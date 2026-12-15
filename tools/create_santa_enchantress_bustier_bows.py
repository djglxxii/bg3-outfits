"""Santa's Enchantress bustier: the two small bows at the sides of its hem (SE_BustierBows). Stage 3: shapes only.

  tools\\bin\\blender.cmd --background reference/game/workbench/santa-enchantress.blend --python-exit-code 1
      --python tools/create_santa_enchantress_bustier_bows.py -- [--save]

Route (pieces.json bustier_bows): our own bow after the CHAR Maid bow (K5, study only), static (the user), made by the
skirt's bow (tools/create_santa_enchantress_skirt_bow.py: its loops, wrap and tails, copied) scaled by S to 55 mm
across [pieces.json], the one on her right mirrored. Each is set on a fit of the bustier's outer face round its place,
the knot KNOT_Z above the sole at BOW_X either side of the centre [the source: at the hem, under the cups' outer
edges], the tails hanging past the hem. A gold bead (BEAD_R) sits on each knot's wrap [pieces.json: a bead sphere].
Tags (SE_Region): loops 57, wrap 58, tails 59, bead 56.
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
BOW = "SE_BustierBows"
BUST, BODY = "SE_Bustier", "HUM_F_NKD_Body_A_Mesh"
COLL, MAT, ATTR = "SE_ClothesItem", "SE_Clothes", "SE_Region"
TAG_LOOP, TAG_WRAP, TAG_TAIL, TAG_BEAD = 57, 58, 59, 56
SOLE, CY, CX = -0.00676, -0.0199, 0.0001
MM = .001
KNOT_Z = 120.0                     # cm above the sole [mine: the hem there is 119; the knot on it, the loops over it]
BSCALE = 55.0 / 82.0                    # the skirt bow's 82 mm to 55 [pieces.json bustier_bows]
BOW_X = .080                       # m either side of the centre [the source: under the cups' outer edges]
BEAD_R = 3.0                       # mm [mine]
HALF_W = 41.0                      # mm, loops end to end 82
PINCH = 8.0                        # |t| within which the loops are pinched
SIDES, RINGS = 20, 22
N_BASE = 2.5                       # the loops' back face off the garment
WRAP_T, WRAP_THICK = 7.0, 1.5
TAILS = ((-1, 62.0, 9.0), (1, 56.0, 11.0))   # nearly plumb: free tails below a hem fall straight (review 1)   # side, length mm, angle from plumb deg (K5: the left one longer)
TAIL_W = (10.5, 15.0)
MOUTH = 28.0
CLEAR = 0.8
REPORT = ROOT / "projects/santa-enchantress-clothes/review/stage3-bustier-bows.json"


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
    global SIDE, CY, CX
    rig = bpy.data.objects["Armature"]
    rig.data.pose_position = "REST"
    bpy.context.view_layer.update()
    T_b, BV_, _ = tree_of(BUST)
    TREES = (T_b,)
    P = np.array([tuple(v) for v in BV_])
    band = P[(P[:, 2] > SOLE + 1.25) & (P[:, 2] < SOLE + 1.35)]
    CY, CX = float((band[:, 1].min() + band[:, 1].max()) / 2), 0.0
    z0 = SOLE + KNOT_Z / 100
    total = ml.Part()
    for SIDE in (1, -1):
        # the angle where the bustier's front is BOW_X from the centre at the knot's height
        best_a = None
        for a_deg in np.arange(20, 160, .25):
            a = math.radians(a_deg)
            d = Vector((math.cos(a), math.sin(a), 0))
            h = T_b.ray_cast(Vector((CX, CY, z0)) + d * .4, -d, .4)[0]
            if h is not None and (best_a is None or abs(h.x - SIDE * BOW_X) < best_a[1]):
                best_a = (a, abs(h.x - SIDE * BOW_X))
        a0 = best_a[0]
        out(f"bow {SIDE:+d}: at {math.degrees(a0):.1f} deg")
        bow, wrap, tails, place, wc, wd = build(a0, z0, TREES)
        for p_ in (bow, wrap, tails):
            total.add(p_.verts, p_.faces, p_.tags)
        # the bead on the wrap's front
        c = place(0, 0, wc + wd)
        n_dir = (place(0, 0, wc + wd + 10) - c).normalized()
        c = c + n_dir * ((WRAP_THICK + BEAD_R + .2) * MM)
        sph = ml.Part()
        nu, nv = 8, 12
        base = 0
        sph.verts.append(c + Vector((0, 0, BEAD_R * MM)))
        for i_ in range(1, nu):
            for j_ in range(nv):
                th, ph = math.pi * i_ / nu, math.tau * j_ / nv
                sph.verts.append(c + Vector((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th))) * BEAD_R * MM)
        sph.verts.append(c + Vector((0, 0, -BEAD_R * MM)))
        bot = len(sph.verts) - 1
        at = lambda i_, j_: 1 + (i_ - 1) * nv + j_ % nv   # noqa: E731
        for j_ in range(nv):
            sph.faces += [(0, at(1, j_), at(1, j_ + 1)), (at(nu - 1, j_ + 1), at(nu - 1, j_), bot)]
        for i_ in range(1, nu - 1):
            for j_ in range(nv):
                sph.faces.append((at(i_, j_), at(i_ + 1, j_), at(i_ + 1, j_ + 1), at(i_, j_ + 1)))
        total.add(sph.verts, sph.faces, [TAG_BEAD] * len(sph.faces))
    if BOW in bpy.data.objects:
        bpy.data.objects.remove(bpy.data.objects[BOW])
    bobj, btris = ml.make_object(BOW, total, COLL, MAT, tag_attr=ATTR)
    bobj.parent = rig
    bobj.modifiers.new("Armature", "ARMATURE").object = rig
    objs = {n: ml.world_mesh(bpy.data.objects[n], True) for n in (BOW, BUST, BODY, "SE_Frogs", "SE_Skirt", "SE_Belt")
            if n in bpy.data.objects}
    own, pairs = ml.crossings(objs, against=[BOW])
    V_ = ml.world_mesh(bobj, True)[0]
    lo = min(v.z for v in V_)
    out(f"{BOW}: {btris} triangles; lowest {100 * (lo - SOLE):.1f} cm; crossings own {own}, between {pairs}")
    REPORT.write_text(json.dumps(dict(triangles=btris, knot_cm=KNOT_Z, lowest_cm=round(100 * (lo - SOLE), 1),
                                      crossings=dict(own=own, between={str(k): v for k, v in pairs.items()})), indent=1))
    if "--save" in ARGS:
        bpy.ops.wm.save_mainfile()
        out("saved", bpy.data.filepath)


def build(a0, z0, TREES):
        # --- the garment's outer surface round the slit: R(a, z), a quadratic fit to rays from outside -----------------
        samples = []
        for da in np.linspace(-.42, .42, 29):
            for dz in np.linspace(-.075, .03, 22):
                a, z = a0 + da, z0 + dz
                d = Vector((math.cos(a), math.sin(a), 0))
                o = Vector((CX, CY, z)) + d * .40
                best = None
                for T in TREES:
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
            """bow coordinates (mm) to the workbench: t along the surface at the knot's height, u up, n out; scaled by BSCALE,
            and mirrored across the knot for the bow on her right (SIDE -1)."""
            t, u = t * BSCALE * SIDE, u * BSCALE      # n (off the garment) unscaled: the layers keep their gaps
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
                    tails.verts.append(place(tt, uu, 1.0 + .12 * max(0.0, -uu - 20)))   # below the hem the tails stand off the belly, held out by the edge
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

        return bow, wrap, tails, place, wc, wd


main()
if "where=1" in ARGS:
    from collections import Counter
    ob_ = bpy.data.objects[BOW]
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
    out("self by tag pair", dict(cnt))
    KT_ = tree_of(BODY)[0]
    cnt = Counter()
    for i, j in tr.overlap(KT_):
        c_ = sum((V_[k] for k in F_[i]), Vector()) / len(F_[i])
        cnt[(tg[i], round(100 * (c_.z - SOLE)))] += 1
    out("body by (tag, cm)", dict(cnt))
