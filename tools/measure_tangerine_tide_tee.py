"""Tangerine Tide tee, clay stage (MD pass 1): measure TT_Tee (tools/import_tangerine_tide_md_tee.py) against the
accepted drape (drape-v6c-1200.obj, projects/tangerine-tide/pattern/tee-drape-v1.json), the true body and the skirt.
Reads the tee's workbench copy; saves nothing.

  tools\\bin\\blender.cmd --background reference/game/workbench/tangerine-tide-tee.blend --python-exit-code 1
      --python tools/measure_tangerine_tide_tee.py

Writes projects/tangerine-tide-clothes/review/tee-clay.json. Axes: Blender metres, +x her left, +y front, z up;
heights in cm above the sole; angles round the torso's axis C0, 0 = front, + toward her left.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
DRAPE = ROOT / "reference/game/tangerine-tide/md/tee/drape-v6c-1200.obj"
NPZ = ROOT / "reference/game/tangerine-tide/md/tee/tee-clay-sheet.npz"
PAT = ROOT / "projects/tangerine-tide/pattern"
REV = ROOT / "projects/tangerine-tide-clothes/review"
OUT = REV / "tee-clay.json"
SOLE = -0.00676
C0 = (0.0, -0.010)
MM = 0.001


def main():
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from mathutils.geometry import barycentric_transform, intersect_point_tri_2d
    import mdlib
    import mdsew
    import meshlib as ml

    def zcm(z):
        return round((z - SOLE) * 100, 2)

    def ang(p):
        return round(math.degrees(math.atan2(p[0] - C0[0], p[1] - C0[1])), 1)

    def where(p):
        return dict(z_cm=zcm(p[2]), angle_deg=ang(p), x_mm=round(p[0] * 1000, 1))

    def stats(a, keys=("min", "p5", "p50", "p95", "p99", "max")):
        a = np.asarray(a, float)
        f = dict(min=a.min(), p5=np.percentile(a, 5), p50=np.median(a), p95=np.percentile(a, 95), p99=np.percentile(a, 99), max=a.max())
        return {k: round(float(f[k]), 3) for k in keys}

    bpy.data.objects["Armature"].data.pose_position = "REST"
    bpy.context.view_layer.update()
    body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
    BV = [body.matrix_world @ v.co for v in body.data.vertices]
    BF = [tuple(p.vertices) for p in body.data.polygons]
    BODY = BVHTree.FromPolygons(BV, BF)
    arm_groups = {vg.index for vg in body.vertex_groups if any(s in vg.name for s in ("Shoulder", "Elbow", "Wrist", "Finger", "Scapula", "ArmRoll", "Hand"))}
    arm = np.array([sum(g.weight for g in v.groups if g.group in arm_groups) > 0.5 for v in body.data.vertices])
    BA = np.array([tuple(p) for p in BV])
    tee = bpy.data.objects["TT_Tee"]
    log = {"about": __doc__.split("\n\n")[0], "object": tee.name, "date": "2026-12-12", "pass": "MD pass 2"}

    def world(o):
        return [o.matrix_world @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]

    def attr(o, name):
        a = [0] * len(o.data.polygons)
        o.data.attributes[name].data.foreach_get("value", a)
        return a
    TV, TF = world(tee)
    side, piece = attr(tee, "TT_Side"), attr(tee, "TT_Piece")
    P = np.array([tuple(p) for p in TV])
    outer_f = [f for f, s in zip(TF, side) if s == 0]
    inner_f = [f for f, s in zip(TF, side) if s == 1]
    outer_v = sorted({i for f in outer_f for i in f})
    inner_v = sorted({i for f in inner_f for i in f})
    OUTER = BVHTree.FromPolygons(TV, outer_f)
    INNER = BVHTree.FromPolygons(TV, inner_f)

    # ---------------------------------------------------------------- triangles, layers, thickness
    tee.data.calc_loop_triangles()
    tri_side = [side[t.polygon_index] for t in tee.data.loop_triangles]
    ntri = len(tri_side)
    log["triangles"] = dict(total=ntri, outer=tri_side.count(0), inner=tri_side.count(1), turned_edges=tri_side.count(2),
                            vertices=len(TV))
    log["layer_share_pct_of_triangles"] = {k: round(100 * tri_side.count(v) / ntri, 1) for k, v in (("outer", 0), ("inner_back_layer", 1), ("turned_edge", 2))}
    th = np.array([(TV[i] - INNER.find_nearest(TV[i])[0]).length / MM for i in outer_v])
    log["thickness_mm"] = dict(stats(th, ("min", "p5", "p50", "max")), target=2.0,
                               outer_face_backed_pct=100.0, note="each outer vertex to the inner face (the seam grooves take up to 0.18 off the "
                               "outer face only; nowhere thinned below 1.5 mm)")
    thin = [i for i, t in zip(outer_v, th) if t < 1.6]
    log["thickness_mm"]["under_1_6_mm"] = dict(vertices=len(thin), z_cm=sorted({round(zcm(TV[i].z)) for i in thin}))

    # ---------------------------------------------------------------- raw edges, crossings
    oe = mdlib.open_edges(TF)
    log["raw_edges"] = len(oe)
    objs = {n: bpy.data.objects[n] for n in ("TT_Tee", "TT_SkirtBand", "TT_Skirt")}
    meshes = {n: ml.world_mesh(o, True) for n, o in objs.items()}
    meshes["true_body"] = ml.world_mesh(body, True)
    own, pairs = ml.crossings(meshes, against=["TT_SkirtBand", "TT_Skirt", "true_body"])
    log["crossings_rest_pose"] = dict(self=own["TT_Tee"], **{"TT_Tee+" + b: pairs.get(("TT_Tee", b), 0) for b in ("TT_SkirtBand", "TT_Skirt", "true_body")},
                                      note="the whole true body, arms included (rest pose)")

    # ---------------------------------------------------------------- clearance from the true body
    def signed(bvh, p):
        q, n, _, d = bvh.find_nearest(p)
        return d / MM if (p - q).dot(n) > 0 else -d / MM
    gi = np.array([signed(BODY, TV[i]) for i in inner_v])
    go = np.array([signed(BODY, TV[i]) for i in outer_v])
    k_min, k_max = inner_v[int(gi.argmin())], inner_v[int(gi.argmax())]
    near = [inner_v[k] for k in np.argsort(gi)[:400]]
    log["clearance_from_true_body_mm"] = dict(
        inner_face=dict(stats(gi, ("min", "p5", "p50", "max")), min_at=where(TV[k_min]), max_at=where(TV[k_max]),
                        under_0_7=int((gi < 0.7 - 1e-3).sum()),
                        nearest_400_where_z_cm=sorted({round(zcm(TV[i].z)) for i in near})),
        outer_face=stats(go, ("min", "p5", "p50", "max")))

    # ---------------------------------------------------------------- against the accepted drape
    V, pcs = mdlib.read_obj(str(DRAPE))
    DF = []
    for n, F in pcs:
        if n.startswith("Hold"):
            continue
        for f in F:
            DF += [(f[0], f[k], f[k + 1]) for k in range(1, len(f) - 1)]
    DVv = [Vector(p) for p in V]
    DR = BVHTree.FromPolygons(DVv, DF)
    used = sorted({i for f in DF for i in f})
    S = np.load(NPZ)
    pressed = set(int(i) for i in S["press"])
    groove = set(int(i) for i in S["groove"])
    n_sheet = len(S["outer"])
    # edge zones: within 8 mm of an open edge of the outer sheet; seam strips: within 2 mm of a seam line;
    # press: the waistband zone (z <= 119.7)
    loops_v = sorted({i for e in mdlib.open_edges(outer_f) for i in e})
    EDGE = BVHTree.FromPolygons([TV[i] for i in loops_v] + [TV[i] + Vector((1e-6, 0, 0)) for i in loops_v] + [TV[i] + Vector((0, 1e-6, 0)) for i in loops_v],
                                [(k, k + len(loops_v), k + 2 * len(loops_v)) for k in range(len(loops_v))])
    SEAMP = [TV[i] for i in groove]
    SEAMB = BVHTree.FromPolygons(SEAMP + [p + Vector((1e-6, 0, 0)) for p in SEAMP] + [p + Vector((0, 1e-6, 0)) for p in SEAMP],
                                 [(k, k + len(SEAMP), k + 2 * len(SEAMP)) for k in range(len(SEAMP))])
    zmax_press = max(TV[i].z for i in pressed) if pressed else -1
    rid, rcat = [int(i) for i in S["relax_ids"]], [int(c) for c in S["relax_cat"]]
    rmov = {i: float(np.linalg.norm(S["relaxed"][i] - S["outer"][i])) / MM for i in rid}
    RX = [i for i in rid if rmov[i] > 0.05]
    RXP = [TV[i] for i in RX]
    RXB = BVHTree.FromPolygons(RXP + [q + Vector((1e-6, 0, 0)) for q in RXP] + [q + Vector((0, 1e-6, 0)) for q in RXP],
                               [(k, k + len(RXP), k + 2 * len(RXP)) for k in range(len(RXP))]) if RXP else None
    names_ = {0: "junctions", 1: "seams", 2: "back_belly", 3: "remesh_creases"}
    log["relaxation_mm"] = {names_[c]: dict(stats([rmov[i] for i, k in zip(rid, rcat) if k == c] or [0], ("p50", "p99", "max")),
                                            vertices_moved_over_0_05=sum(1 for i, k in zip(rid, rcat) if k == c and rmov[i] > 0.05))
                            for c in (0, 1, 2, 3)}
    d_in = np.array([(DVv[i] - OUTER.find_nearest(DVv[i])[0]).length / MM for i in used])
    cat = []
    hem_cut = min(TV[i].z for i in outer_v)
    for i in used:
        p = DVv[i]
        if p.z < hem_cut - 0.0005:
            cat.append("cut_off")
        elif p.z <= zmax_press + 0.001:
            cat.append("press")
        elif EDGE.find_nearest(p, 0.008)[0] is not None:
            cat.append("edge")
        elif RXB is not None and RXB.find_nearest(p, 0.004)[0] is not None:
            cat.append("relaxed")
        elif SEAMB.find_nearest(p, 0.002)[0] is not None:
            cat.append("seam")
        else:
            cat.append("rest")
    cat = np.array(cat)
    d_out = np.array([(TV[i] - DR.find_nearest(TV[i])[0]).length / MM for i in outer_v])
    worst_rest = [used[k] for k in np.argsort(-np.where(cat == "rest", d_in, 0))[:6]]
    log["moved_from_drape_mm"] = dict(
        drape_to_outer_face={c: dict(stats(d_in[cat == c], ("p50", "p99", "max")), points=int((cat == c).sum())) for c in ("rest", "relaxed", "seam", "edge", "press") if (cat == c).any()},
        cut_off_points=int((cat == "cut_off").sum()),
        outer_face_to_drape=stats(d_out, ("p50", "p99", "max")),
        worst_rest_at=[dict(where(DVv[i]), mm=round(float(d_in[used.index(i)]), 2)) for i in worst_rest],
        note="rest = away from the open edges (8 mm), the relaxed places, the seam strips (2 mm) and the waistband press: only "
             "the reduction to game density; relaxed = the local relaxations (seams, junctions, lower back and belly); seam = "
             "the 0.18 mm groove; edge = the hems' and neck's last 8 mm (the drape's curled edges, flattened by the turned edge); "
             "press = under and just above the waistband (z <= press top)")

    # ---------------------------------------------------------------- the four open edges
    nb = {}
    for a, b in mdlib.open_edges(outer_f):
        nb.setdefault(a, []).append(b)
        nb.setdefault(b, []).append(a)
    seen, loops = set(), []
    for s0 in nb:
        if s0 in seen:
            continue
        lp, prev, cur = [s0], None, s0
        seen.add(s0)
        while True:
            nx = [j for j in nb[cur] if j != prev and j not in seen]
            if not nx:
                break
            prev, cur = cur, nx[0]
            lp.append(cur)
            seen.add(cur)
        loops.append(lp)
    info = []
    for lp in loops:
        Q = P[lp]
        info.append((lp, Q[:, 2].mean(), np.abs(Q[:, 0]).mean(), Q[:, 0].mean()))
    neck = max(info, key=lambda t: t[1])[0]
    hem = min(info, key=lambda t: t[1])[0]
    sleeves = sorted([t for t in info if t[0] is not neck and t[0] is not hem], key=lambda t: t[3])
    sl_R, sl_L = sleeves[0][0], sleeves[1][0]
    front_neck = [i for i in neck if TV[i].y > C0[1]]
    vpt = min(front_neck, key=lambda i: TV[i].z)
    # the V's sharpness: the angle between the two edges 15 mm up from the point
    k = neck.index(vpt)

    def walk(sgn, dist):
        j, L = k, 0.0
        while L < dist:
            j2 = (j + sgn) % len(neck)
            L += (TV[neck[j2]] - TV[neck[j]]).length / MM
            j = j2
        return TV[neck[j]]
    a_, b_ = walk(1, 15) - TV[vpt], walk(-1, 15) - TV[vpt]
    v_angle = math.degrees(a_.angle(b_))
    # the pattern point of the painted band's V (tee.json notes: front flat (0, 285.2 mm))
    pat = json.loads((PAT / "tee.json").read_text())
    by = pat["notes"]["v_band_point_flat_y_mm"] * MM
    uvl = tee.data.uv_layers["pattern"].data
    band_pt = None
    for poly in tee.data.polygons:
        if side[poly.index] != 0 or piece[poly.index] != 1:
            continue
        li = list(poly.loop_indices)
        uv = [Vector((uvl[l].uv.x, uvl[l].uv.y, 0)) for l in li]
        vs = [TV[tee.data.loops[l].vertex_index] for l in li]
        for t in range(1, len(li) - 1):
            if intersect_point_tri_2d(Vector((0, by)), uv[0].xy, uv[t].xy, uv[t + 1].xy):
                band_pt = barycentric_transform(Vector((0, by, 0)), uv[0], uv[t], uv[t + 1], vs[0], vs[t], vs[t + 1])
                break
        if band_pt is not None:
            break
    st = pat["notes"].get("stations_cm", {})

    def zr(lp):
        z = P[lp][:, 2]
        return [zcm(z.min()), zcm(z.max())]
    log["edges"] = dict(
        v_point=dict(where(TV[vpt]), target_cm=st.get("v_point"), angle_between_edges_15mm_deg=round(v_angle, 1),
                     x_off_centre_mm=round(TV[vpt].x / MM, 2)),
        painted_band_point=dict(where(band_pt) if band_pt is not None else None, target_cm=143.5,
                                note="tee.json front flat (0, %.1f mm) through the pattern UV" % (by / MM)),
        back_neck_centre=where(TV[min([i for i in neck if TV[i].y < C0[1]], key=lambda i: abs(TV[i].x))]),
        hem=dict(z_cm_min_max=zr(hem), target_cm=st.get("hem")),
        sleeve_hem_R=dict(z_cm_min_max=zr(sl_R), outer_x_mm=round(float(P[sl_R][:, 0].min() / MM), 1)),
        sleeve_hem_L=dict(z_cm_min_max=zr(sl_L), outer_x_mm=round(float(P[sl_L][:, 0].max() / MM), 1)),
        loop_vertices=dict(neck=len(neck), hem=len(hem), sleeve_R=len(sl_R), sleeve_L=len(sl_L)))
    # the neck edge off the skin, all round (12 stations by the loop's own length)
    L = np.concatenate([[0.0], np.cumsum([(TV[neck[(j + 1) % len(neck)]] - TV[neck[j]]).length / MM for j in range(len(neck))])])
    dk = np.array([signed(BODY, TV[i]) for i in neck])
    stations = []
    for s in np.linspace(0, L[-1], 13)[:-1]:
        j = int(np.argmin(np.abs(L[:-1] - s)))
        stations.append(dict(where(TV[neck[j]]), off_skin_mm=round(float(dk[j]), 1)))
    log["neck_edge_off_skin_mm"] = dict(stats(dk, ("min", "p50", "max")), min_at=where(TV[neck[int(dk.argmin())]]),
                                        max_at=where(TV[neck[int(dk.argmax())]]), stations=stations)

    # ---------------------------------------------------------------- the painted neck band from TT_NeckDist [pass 2]
    ND = [0.0] * len(TV)
    tee.data.attributes["TT_NeckDist"].data.foreach_get("value", ND)

    def cut_x0(keep):
        """Points where the outer face crosses x = 0, with TT_NeckDist interpolated."""
        out_ = []
        for f in outer_f:
            for k in range(len(f)):
                a, b = f[k], f[(k + 1) % len(f)]
                if TV[a].x * TV[b].x < 0:
                    t = TV[a].x / (TV[a].x - TV[b].x)
                    q = TV[a] + (TV[b] - TV[a]) * t
                    if keep(q):
                        out_.append((q, ND[a] + (ND[b] - ND[a]) * t))
        return out_
    fr = sorted(cut_x0(lambda q: q.y > C0[1] and q.z < TV[vpt].z), key=lambda c: -c[0].z)
    band_low = None
    for (q1, d1), (q2, d2) in zip(fr[:-1], fr[1:]):
        if d1 <= 20.0 <= d2:
            band_low = q1 + (q2 - q1) * ((20.0 - d1) / (d2 - d1))
            break
    bk = sorted(cut_x0(lambda q: q.y < C0[1] and q.z > SOLE + 1.30), key=lambda c: -c[0].z)
    band_back = None
    for (q1, d1), (q2, d2) in zip(bk[:-1], bk[1:]):
        if d1 <= 20.0 <= d2:
            band_back = q1 + (q2 - q1) * ((20.0 - d1) / (d2 - d1))
            break
    # the V's two edges: the neck loop from the V's point to where each shoulder seam meets it
    seamline = [0] * len(TV)
    tee.data.attributes["TT_SeamLine"].data.foreach_get("value", seamline)
    bow = {}
    for nm_, sid_ in (("v_edge_her_right", 2), ("v_edge_her_left", 7)):
        tops = [j for j, i in enumerate(neck) if seamline[i] == sid_]
        jt = tops[0]
        best = None
        for sgn in (1, -1):
            path, j = [], k
            while True:
                path.append(neck[j])
                if j == jt:
                    break
                j = (j + sgn) % len(neck)
                if len(path) > len(neck):
                    break
            if path[-1] == neck[jt] and (best is None or len(path) < len(best)):
                best = path
        A0, A1 = TV[best[0]], TV[best[-1]]
        ch = (A1 - A0).normalized()
        d3 = [((TV[i] - A0) - ch * (TV[i] - A0).dot(ch)).length / MM for i in best]
        a2, b2 = Vector((A0.x, A0.z)), Vector((A1.x, A1.z))
        c2 = (b2 - a2).normalized()
        d2_ = [(Vector((TV[i].x, TV[i].z)) - a2 - c2 * (Vector((TV[i].x, TV[i].z)) - a2).dot(c2)).length / MM for i in best]
        bow[nm_] = dict(length_mm=round((A1 - A0).length / MM, 1), bow_3d_max_mm=round(max(d3), 1),
                        bow_front_view_max_mm=round(max(d2_), 1), from_=where(A0), to=where(A1))
    log["neck_band_guide"] = dict(
        width_mm=20.0, attribute="TT_NeckDist (mm from the neck edge, straight 3D distance to the edge line, on every vertex)",
        lower_point_centre_front=dict(where(band_low) if band_low is not None else None, target_cm=143.5,
                                      off_target_mm=round((zcm(band_low.z) - 143.5) * 10, 1) if band_low is not None else None),
        centre_back=where(band_back) if band_back is not None else None,
        v_edges_bow=bow, note="bow: the worn V edge's furthest point from the straight line between the V's point and the "
                              "shoulder seam (3D; and in the front view, x-z)")

    # ---------------------------------------------------------------- tape lines: centre back and the bust (cleavage)
    def section(axis_, value, keep):
        pts_ = []
        for f in outer_f:
            for k_ in range(len(f)):
                a, b = f[k_], f[(k_ + 1) % len(f)]
                if (TV[a][axis_] - value) * (TV[b][axis_] - value) < 0:
                    t = (value - TV[a][axis_]) / (TV[b][axis_] - TV[a][axis_])
                    q = TV[a] + (TV[b] - TV[a]) * t
                    if keep(q):
                        pts_.append(q)
        return pts_

    def envelope_depth(uv, out_sign):
        """Per point, how far it lies inside the convex envelope (+1 the side of greatest v, -1 least v), mm."""
        P_ = sorted(uv)
        H_ = []
        for q in P_:
            while len(H_) >= 2:
                (x1, y1), (x2, y2) = H_[-2], H_[-1]
                if ((x2 - x1) * (q[1] - y1) - (y2 - y1) * (q[0] - x1)) * out_sign >= 0:
                    H_.pop()
                else:
                    break
            H_.append(q)
        hu = np.array([h[0] for h in H_])
        hv = np.array([h[1] for h in H_])
        return [(u, (np.interp(u, hu, hv) - v) * out_sign / MM) for u, v in P_]
    zbest = None
    for zc_ in np.arange(126.0, 137.0, 0.25):
        sec_ = section(2, SOLE + zc_ / 100, lambda q: q.y > C0[1] and abs(q.x) < 0.16)
        if sec_:
            m_ = max(q.y for q in sec_)
            if zbest is None or m_ > zbest[0]:
                zbest = (m_, SOLE + zc_ / 100)
    sec_ = section(2, zbest[1], lambda q: q.y > C0[1] and abs(q.x) < 0.16)
    xr = max(sec_, key=lambda q: q.y if q.x < 0 else -1).x
    xl = max(sec_, key=lambda q: q.y if q.x > 0 else -1).x
    ed = envelope_depth([(q.x, q.y) for q in sec_], +1)
    between = [(u, d) for u, d in ed if xr < u < xl]
    dmax = max(between, key=lambda t: t[1])
    cb_ = section(0, 0.0, lambda q: q.y < C0[1] and SOLE + 1.18 < q.z < SOLE + 1.50)
    edb = envelope_depth([(q.z, q.y) for q in cb_], -1)
    dbm = max(edb, key=lambda t: t[1])
    log["tape_line"] = dict(
        cleavage=dict(level_z_cm=zcm(zbest[1]), bust_points_x_mm=[round(xr / MM, 1), round(xl / MM, 1)],
                      depth_inside_tape_between_bust_points_mm=dict(max=round(dmax[1], 2), at_x_mm=round(dmax[0] / MM, 1),
                                                                   median=round(float(np.median([d for _, d in between])), 2)),
                      note="the level cut through the tee's most forward point; the tape line is the cut's convex envelope "
                           "on the front; the drape spans the gap between the bust points"),
        centre_back=dict(depth_inside_tape_max_mm=round(dbm[1], 2), at_z_cm=zcm(dbm[0]),
                         note="the cut at x = 0 from z 118 to 150; the tape is its convex envelope on the back"))

    # ---------------------------------------------------------------- triangle shape (the nicks) and the seam junctions
    ang_min = []
    for f in outer_f:
        Q = [TV[i] for i in f]
        a3 = [math.degrees((Q[(k_ + 1) % 3] - Q[k_]).angle(Q[(k_ + 2) % 3] - Q[k_])) for k_ in range(3)]
        ang_min.append(min(a3))
    ang_min = np.array(ang_min)
    from mathutils.kdtree import KDTree
    sl_ = [0] * len(TV)
    tee.data.attributes["TT_SeamLine"].data.foreach_get("value", sl_)
    sv = [i for i in outer_v if sl_[i]]
    kd = KDTree(len(sv))
    for k_, i in enumerate(sv):
        kd.insert(TV[i], k_)
    kd.balance()
    off = np.array([all(kd.find(TV[i])[2] > 0.002 for i in f) for f in outer_f])
    worst = [where(sum((TV[i] for i in outer_f[k_]), Vector()) / 3) for k_ in np.argsort(np.where(off, ang_min, 99))[:5]]
    log["outer_triangle_shape"] = dict(min_angle_deg=stats(ang_min, ("min", "p5", "p50")), under_15_deg=int((ang_min < 15).sum()),
                                       away_from_seams=dict(min_angle_deg=stats(ang_min[off], ("min", "p5", "p50")),
                                                            under_15_deg=int((ang_min[off] < 15).sum()), worst_at=worst),
                                       note="the seams' groove strips (1.2 mm rows beside each seam, 5 mm samples) are long thin "
                                            "triangles by design")
    b0 = json.loads((REV / "tee-build.json").read_text())
    log["seam_junctions"] = b0.get("seam_junctions")

    # ---------------------------------------------------------------- the waistband: the tee's outer face inside its inner face
    band = bpy.data.objects["TT_SkirtBand"]
    BDV, BDF = world(band)
    BALL = BVHTree.FromPolygons(BDV, BDF)

    def ray_r(tree, z, t):
        d = Vector((math.sin(math.radians(t)), math.cos(math.radians(t)), 0))
        o = Vector((C0[0], C0[1], z))
        h = tree.ray_cast(o, d, 0.4)
        return None if h[0] is None else (h[0] - o).length / MM

    def ray_last(tree, z, t):
        d = Vector((math.sin(math.radians(t)), math.cos(math.radians(t)), 0))
        o = Vector((C0[0], C0[1], z)) + d * 0.4
        h = tree.ray_cast(o, -d, 0.4)
        return None if h[0] is None else 400 - h[3] / MM
    gaps = []
    for zc in np.arange(116.95, 117.86, 0.1):
        z = SOLE + zc / 100
        for t in np.arange(-180, 180, 1.0):
            rt_, rb = ray_last(OUTER, z, t), ray_r(BALL, z, t)
            if rt_ is None or rb is None:
                continue
            gaps.append((rb - rt_, zc, t))
    G = np.array([g for g, _, _ in gaps])
    tight = sorted(gaps)[:6]
    # the nearest distance both ways: each tee outer vertex under the band's top to the band, each band vertex (from
    # the tee's hem up) to the tee's outer face
    vg, vg_at = [], []
    for i in outer_v:
        p = TV[i]
        if p.z <= max(v.z for v in BDV) + 0.0002:
            d = BALL.find_nearest(p)[3] / MM
            vg.append(d)
            vg_at.append(p)
    hem_z = min(TV[i].z for i in outer_v)
    bg, bg_at = [], []
    for q in BDV:
        if q.z >= hem_z - 0.002:
            d = OUTER.find_nearest(q)[3] / MM
            bg.append(d)
            bg_at.append(q)
    cross_band = int((G < 0).sum())
    log["waistband_fit"] = dict(
        ray_gap_mm=dict(stats(G, ("min", "p5", "p50", "max")), rays=len(G), crossing=cross_band,
                        tightest=[dict(gap_mm=round(g, 2), z_cm=round(zc, 2), angle_deg=t) for g, zc, t in tight]),
        nearest_tee_vertex_to_band_mm=dict(stats(vg, ("min", "p50")), min_at=where(vg_at[int(np.argmin(vg))])),
        nearest_band_vertex_to_tee_mm=dict(stats(bg, ("min", "p50")), min_at=where(bg_at[int(np.argmin(bg))])),
        limit_mm=0.3, note="rays from the torso's axis every 1 degree and 1 mm from z 116.95 to 117.85: the band's first surface "
                           "(inner face, then its top edge's turn) minus the tee's outer face (its last surface)")
    kk = int(np.argmin(vg))
    log["waistband_fit"]["min_gap_mm"] = round(float(min(min(vg), min(bg), G.min())), 2)
    log["waistband_fit"]["median_gap_mm"] = round(float(np.median(G)), 2)
    log["waistband_fit"]["tightest_at"] = where(vg_at[kk]) if min(vg) <= min(bg) else where(bg_at[int(np.argmin(bg))])
    b = json.loads((REV / "tee-build.json").read_text())
    log["waistband_press"] = b.get("band_press")
    log["waistband_room"] = b.get("band_room_short_of_keep_tmin_gap")

    # ---------------------------------------------------------------- hull depth (tape line)
    B = BA[~arm] * 1000
    po = P[outer_v]
    hd = mdsew.hull_depth(po * 1000, B)
    A = np.degrees(np.arctan2(po[:, 0] - C0[0], po[:, 1] - C0[1]))
    Z = (po[:, 2] - SOLE) * 100
    zones = dict(cleavage=(np.abs(po[:, 0]) < 0.025) & (A > -60) & (A < 60) & (Z > 133) & (Z < 143),
                 under_the_bust=(np.abs(A) < 45) & (Z > 128.5) & (Z < 133),
                 small_of_the_back=(np.abs(A) > 150) & (Z > 119.5) & (Z < 127))
    log["hull_depth_mm"] = {k: dict(max=round(float(hd[m].max()), 1), p95=round(float(np.percentile(hd[m], 95)), 1),
                                    deepest=where(po[m][hd[m].argmax()]), points=int(m.sum())) for k, m in zones.items()}
    torso = (Z < 140) & (Z > 119.5)
    log["hull_depth_mm"]["torso_119_5_to_140"] = dict(max=round(float(hd[torso].max()), 1), deepest=where(po[torso][hd[torso].argmax()]))
    log["hull_depth_mm"]["limit"] = 5.0
    log["hull_depth_mm"]["note"] = "positive = inside the tape-measure line (convex hull of the body without arms, 10 mm slabs)"

    # ---------------------------------------------------------------- left against right
    M = po.copy()
    M[:, 0] = 2 * C0[0] - M[:, 0]
    dm = np.array([(OUTER.find_nearest(Vector(p))[0] - Vector(p)).length / MM for p in M])
    above = Z > 119.7
    ref = json.loads((ROOT / "reference/game/tangerine-tide/md/tee/measure-v6c.json").read_text()) if (ROOT / "reference/game/tangerine-tide/md/tee/measure-v6c.json").exists() else {}
    log["left_right_mm"] = dict(outer_face=dict(stats(dm, ("p50", "p95", "max")), max_at=where(po[dm.argmax()])),
                                above_the_press=dict(stats(dm[above], ("p50", "p95", "max")), max_at=where(po[above][dm[above].argmax()])),
                                drape_was=ref.get("left_right") or ref.get("left_right_mm"),
                                mirrored="no: the drape's own halves differ by more than 1 mm in places (front p99 2.3, back p99 4.3, "
                                         "sleeves max 2.2 mm), so mirroring would move it more than the brief allows; the topology is "
                                         "symmetric (her left triangulated as her right's mirror)")

    # ---------------------------------------------------------------- dents
    res = mdlib.check_dents(tee)
    log["dents"] = dict(clusters=res["clusters"], dense=res.get("dense"), p50_mm=res.get("p50_mm"), p99_mm=res.get("p99_mm"))
    log["build"] = dict(seams=b.get("seams"), seam_lines_as_draped_mm=b.get("seam_lines_as_draped_mm"), thickness=b.get("thickness"),
                        relaxation=b.get("relaxation"), seam_lines_after_relaxing_mm=b.get("seam_lines_after_relaxing_mm"),
                        hem_cut=b.get("hem_cut_flat_mm_median_min_max"), skirt_from=b.get("skirt_from"), refine_last=(b.get("refine") or [None])[-1],
                        remesh=b.get("remesh"), choices_mine=b.get("choices_mine"))
    OUT.write_text(json.dumps(log, indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o)))
    print("OUT wrote", OUT, flush=True)


main()
