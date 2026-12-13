"""Tangerine Tide tee: the avatar (dress form) for Marvelous Designer, v5 (2026-12-12, the coordinator's decision after
drape v4). Reads a read-only copy of the workbench; saves nothing to it.

  tools\\bin\\blender.cmd --background reference/game/tangerine-tide/md/workbench-snapshot.blend --python-exit-code 1
      --python tools/tangerine_tide_tee_form.py
          reference/game/tangerine-tide/md/tee/avatar-v5.obj (MD frame), form-v5-report.json, form-v5-dome.npz

The form is the TRUE body (HUM_F_NKD_Body_A_Mesh, rest pose) with its bust and neck changed, every change outward:
  - the bust region is subdivided flat (cuts=2: the surface is unchanged, only finer), then
  - each cup: a smooth dome over the breast, seen along the apex's normal n as a height field h(u, v): a quadratic g
    fitted to the breast on the ring CUP_FIT round the apex (the nipple left out), plus the residual's paraboloid
    dilation (radius RHO: the residual h - g at every point, each hung as a downward paraboloid; their upper envelope),
    plus MARGIN over the point, eased out (smoothstep) to nothing between R_FULL and R_EDGE. g + delta >= h at every
    vertex, and each vertex moves only along n, so the cup encloses the breast; the dome's curvature is the fitted
    breast's plus at most 1/RHO: no nub;
  - the bridge: between the cups, every vertex the front sees is moved forward (+y) toward its row's tape line (the
    row's upper concave envelope of the cupped front, sampled by rays), to BRIDGE_IN behind it, eased in over z and |x|;
  - the neck tube and closed head of tee-avatar.obj (tools/tangerine_tide_tee_pattern.py measure), with every tube point
    over the body's skin below the top of the body's neck opening moved INSET inside the skin: the tube's open lower
    rim no longer stands out on the upper back (drapes v1-v4: a row of dimples at z 150, the rim's height).
The v1-v4 avatar (tee-avatar.obj) smoothed the points 5.6 mm INTO the body, so the true body came through the cloth; a
first v5 try (a front height-field shell, paraboloid-dilated in y) stood 10 mm off every steep slope: dropped.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
D = ROOT / "reference/game/tangerine-tide/md/tee"
SOLE = -0.00676
SUB_R = 0.080                 # m: faces within this of an apex are subdivided (cuts=2) [mine]
CUP_FIT = (0.012, 0.035)      # m: the quadratic is fitted on this ring round the apex, in (u, v) [mine]
RHO = 0.060                   # m: the residual's paraboloid radius: the dome is at most 1/RHO more curved than the fit
MARGIN, MARGIN_S = 0.0018, 0.020   # m: added over the point (Gaussian sigma): at least 1.5 mm outside it [coordinator]
R_FULL, R_EDGE = 0.025, 0.050      # m from the apex (3D): the dome in full / gone [mine: the dome is needed over the
#                                    point only; at 40/72 the quadratic stood up to 13.8 mm off the breast's upper slope]
BRIDGE_IN = 0.0015            # m: the bridge's front this far behind the tape line (the coordinator: at most about 4)
BRIDGE_Z = (131.5, 134.5, 143.0, 147.0)   # cm: gone / full / full / gone [coordinator: z 136 to 142, widened to blend]
BRIDGE_X = (0.070, 0.100)     # m: full within |x| < 0.07, gone at 0.10 (the tape line meets the cups near the apexes)
INSET = 0.0015                # m: the neck tube's points moved inside the skin below the top of the body's neck opening


def smooth01(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def window(v, a, b, c, d):
    return smooth01((v - a) / (b - a)) * (1 - smooth01((v - c) / (d - c)))


def upper_concave(x, y):
    """The smallest concave function >= y over sorted x (a tape line laid across the row): its values at x."""
    hull = []
    for p in zip(x, y):
        while len(hull) >= 2:
            (x1, y1), (x2, y2) = hull[-2], hull[-1]
            if (x2 - x1) * (p[1] - y1) - (y2 - y1) * (p[0] - x1) >= 0:
                hull.pop()
            else:
                break
        hull.append(p)
    hx, hy = np.array(hull).T
    return np.interp(x, hx, hy)


def main():
    import bpy
    import bmesh
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    import meshlib as ml
    from tangerine_tide_tee_pattern import write_obj, bra_cups

    body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
    assert all(abs(body.matrix_world[i][j] - (i == j)) < 1e-9 for i in range(4) for j in range(4))
    me = body.data
    V0 = np.array([v.co[:] for v in me.vertices])
    N0 = np.array([v.normal[:] for v in me.vertices])
    F0 = [list(p.vertices) for p in me.polygons]
    TB = np.array([[float(t) for t in l.split()[1:4]] for l in open(D / "true-body.obj") if l.startswith("v ")])[:, [0, 2, 1]]
    assert np.abs(TB - V0).max() < 1e-5, "true-body.obj must be this body"
    bvh0 = BVHTree.FromPolygons([tuple(p) for p in V0], F0)
    cups = bra_cups(V0, N0)[1]
    apex = {s: np.array(cups[s]["apex"]) for s in ("L", "R")}
    nrm = {s: np.array(cups[s]["normal"]) for s in ("L", "R")}

    # ------------------------------------------------------------------ subdivide the bust (flat: the surface unchanged)
    bm = bmesh.new()
    bm.from_mesh(me)                                   # a copy: the workbench mesh is never written
    sel = [f for f in bm.faces if min(np.linalg.norm(np.array(f.calc_center_median()) - a) for a in apex.values()) < SUB_R]
    edges = list({e for f in sel for e in f.edges})
    bmesh.ops.subdivide_edges(bm, edges=edges, cuts=2, use_grid_fill=True, smooth=0.0)
    big = [f for f in bm.faces if len(f.verts) > 4]
    if big:
        bmesh.ops.triangulate(bm, faces=big)
    bm.verts.ensure_lookup_table()
    bm.normal_update()
    V = np.array([v.co[:] for v in bm.verts])
    N = np.array([v.normal[:] for v in bm.verts])
    F = [[v.index for v in f.verts] for f in bm.faces]
    bm.free()
    bvh = BVHTree.FromPolygons([tuple(p) for p in V], F)
    flat_err = max(abs((Vector(p) - bvh0.find_nearest(Vector(p))[0]).length) for p in V[len(V0):]) * 1000 if len(V) > len(V0) else 0

    def seen_along(P, d):
        """Which points nothing of the body hides along direction d (a ray from just off the point)."""
        out = np.zeros(len(P), bool)
        dv = Vector(d)
        for i, p in enumerate(P):
            hit = bvh.ray_cast(Vector(p) + dv * 2e-4, dv, 1.0)
            out[i] = hit[0] is None
        return out

    # ------------------------------------------------------------------ the cups
    V1 = V.copy()
    cup_rep, dome_grids = {}, {}
    for s in ("L", "R"):
        A, n = apex[s], nrm[s]
        e1 = np.cross([0, 0, 1.0], n)
        e1 /= np.linalg.norm(e1)
        e2 = np.cross(n, e1)
        Dp = V - A
        u, v, h = Dp @ e1, Dp @ e2, Dp @ n
        r_uv, r3 = np.hypot(u, v), np.linalg.norm(Dp, axis=1)
        cand = r3 < R_EDGE
        idx = np.flatnonzero(cand)
        vis = np.zeros(len(V), bool)
        vis[idx] = seen_along(V[idx], n)
        facing = smooth01((N @ n - 0.05) / 0.30)
        cup = cand & vis & (N @ n > 0.0)
        fit = cup & (r_uv >= CUP_FIT[0]) & (r_uv <= CUP_FIT[1]) & (N @ n > 0.3)
        M = lambda uu, vv: np.c_[np.ones(len(uu)), uu, vv, uu * uu, uu * vv, vv * vv]   # noqa: E731
        c = np.linalg.lstsq(M(u[fit], v[fit]), h[fit], rcond=None)[0]
        g = M(u, v) @ c
        res = h - g
        q = np.flatnonzero(cup)

        def delta(uu, vv):
            out = np.full(len(uu), -1e9)
            for k0 in range(0, len(uu), 2000):
                du = uu[k0:k0 + 2000, None] - u[None, q]
                dv_ = vv[k0:k0 + 2000, None] - v[None, q]
                out[k0:k0 + 2000] = (res[None, q] - (du * du + dv_ * dv_) / (2 * RHO)).max(1)
            return out + MARGIN * np.exp(-(uu * uu + vv * vv) / (2 * MARGIN_S ** 2))
        dome = g + delta(u, v)
        w = (1 - smooth01((r3 - R_FULL) / (R_EDGE - R_FULL))) * facing * cup
        dh = w * np.maximum(dome - h, 0.0)
        V1 += dh[:, None] * n[None, :]
        # the dome itself on a regular (u, v) grid: its curvature (no nub)
        gu = np.arange(-0.03, 0.0301, 0.002)
        UU, VV = np.meshgrid(gu, gu)
        Dg = (M(UU.ravel(), VV.ravel()) @ c + delta(UU.ravel(), VV.ravel())).reshape(UU.shape)
        d2u = (Dg[1:-1, 2:] - 2 * Dg[1:-1, 1:-1] + Dg[1:-1, :-2]) / 0.002 ** 2
        d2v = (Dg[2:, 1:-1] - 2 * Dg[1:-1, 1:-1] + Dg[:-2, 1:-1]) / 0.002 ** 2
        kmax = float(-min(d2u.min(), d2v.min()))          # the most curved PEAK (negative second derivative): a nub
        Hb = (M(UU.ravel(), VV.ravel()) @ c).reshape(UU.shape)
        # the finished surface on the same grid: the body along -n, eased into the dome as the vertices are
        Hs = np.full(UU.shape, np.nan)
        for a_ in range(UU.shape[0]):
            for b_ in range(UU.shape[1]):
                o = A + n * 0.05 + UU[a_, b_] * e1 + VV[a_, b_] * e2
                hit = bvh.ray_cast(Vector(o), Vector(-n), 0.2)
                if hit[0] is not None:
                    Hs[a_, b_] = (np.array(hit[0]) - A) @ n
        R3 = np.sqrt(UU ** 2 + VV ** 2 + Hs ** 2)
        Wg = 1 - smooth01((R3 - R_FULL) / (R_EDGE - R_FULL))
        Fin = Hs + Wg * np.maximum(Dg - Hs, 0)
        f2u = (Fin[1:-1, 2:] - 2 * Fin[1:-1, 1:-1] + Fin[1:-1, :-2]) / 0.002 ** 2
        f2v = (Fin[2:, 1:-1] - 2 * Fin[1:-1, 1:-1] + Fin[:-2, 1:-1]) / 0.002 ** 2
        b2u = (Hs[1:-1, 2:] - 2 * Hs[1:-1, 1:-1] + Hs[1:-1, :-2]) / 0.002 ** 2
        b2v = (Hs[2:, 1:-1] - 2 * Hs[1:-1, 1:-1] + Hs[:-2, 1:-1]) / 0.002 ** 2
        dome_grids[s] = dict(u=gu, dome=Dg, fit=Hb, body=Hs, final=Fin)
        i_ap = int(np.argmin(r3))
        cup_rep[s] = dict(apex_mm=np.round(A * 1000, 1).tolist(), normal=np.round(n, 3).tolist(),
                          fit_points=int(fit.sum()), fit_rms_mm=round(float(np.sqrt(np.mean(res[fit] ** 2))) * 1000, 2),
                          nipple_above_fit_mm=round(float(res[i_ap]) * 1000, 2),
                          dome_over_apex_mm=round(float(dh[i_ap]) * 1000, 2),
                          dome_tightest_peak_radius_of_curvature_within_30mm_mm=round(1000 / kmax, 1),
                          finished_tightest_peak_radius_within_30mm_mm=round(1000 / float(-np.nanmin([f2u.min(), f2v.min()])), 1),
                          true_body_tightest_peak_radius_within_30mm_mm=round(1000 / float(-np.nanmin([b2u.min(), b2v.min()])), 1),
                          fitted_breast_radius_of_curvature_mm=round(float(1 / max(abs(2 * c[3]), abs(2 * c[5]))) * 1000, 1),
                          vertices_moved=int((dh > 1e-6).sum()), largest_move_mm=round(float(dh.max()) * 1000, 2),
                          largest_move_at=dict(x_mm=round(V[int(np.argmax(dh)), 0] * 1000, 1),
                                               z_cm=round((V[int(np.argmax(dh)), 2] - SOLE) * 100, 1),
                                               from_apex_mm=round(float(r3[int(np.argmax(dh))]) * 1000, 1)),
                          move_p50_p95_within_r_full_mm=[round(float(np.percentile(dh[cup & (r3 < R_FULL)], k_)) * 1000, 2) for k_ in (50, 95)])

    # ------------------------------------------------------------------ the bridge between the cups
    bvh1 = BVHTree.FromPolygons([tuple(p) for p in V1], F)
    gx = np.arange(-0.13, 0.1301, 0.001)
    gz = SOLE + np.arange(BRIDGE_Z[0] - 0.5, BRIDGE_Z[3] + 0.51, 0.1) / 100
    Yf = np.full((len(gz), len(gx)), np.nan)
    Y0 = np.full((len(gz), len(gx)), np.nan)
    for i, z in enumerate(gz):
        for j, x in enumerate(gx):
            hit = bvh1.ray_cast(Vector((x, 0.6, z)), Vector((0, -1, 0)), 1.0)
            if hit[0] is not None:
                Yf[i, j] = hit[0].y
            hit = bvh0.ray_cast(Vector((x, 0.6, z)), Vector((0, -1, 0)), 1.0)
            if hit[0] is not None:
                Y0[i, j] = hit[0].y
    assert not np.isnan(Yf[:, np.abs(gx) < 0.11]).any()
    tape_form = np.array([np.interp(gx, gx[~np.isnan(r)], upper_concave(gx[~np.isnan(r)], r[~np.isnan(r)])) for r in Yf])
    tape_true = np.array([np.interp(gx, gx[~np.isnan(r)], upper_concave(gx[~np.isnan(r)], r[~np.isnan(r)])) for r in Y0])
    zc_g = (gz - SOLE) * 100
    win = (BRIDGE_X[0] - 0.0, BRIDGE_X[1])
    front = seen_along(V1, (0, 1.0, 0))
    zc_v = (V1[:, 2] - SOLE) * 100
    wb = window(zc_v, *BRIDGE_Z) * (1 - smooth01((np.abs(V1[:, 0]) - win[0]) / (win[1] - win[0]))) * front
    # the target at each vertex: its row's tape line (bilinear in the grid), BRIDGE_IN behind it
    fi = np.clip((V1[:, 2] - gz[0]) / (gz[1] - gz[0]), 0, len(gz) - 1.001)
    fj = np.clip((V1[:, 0] - gx[0]) / (gx[1] - gx[0]), 0, len(gx) - 1.001)
    i0, j0 = fi.astype(int), fj.astype(int)
    ti, tj = fi - i0, fj - j0
    T = (tape_form[i0, j0] * (1 - ti) * (1 - tj) + tape_form[i0 + 1, j0] * ti * (1 - tj)
         + tape_form[i0, j0 + 1] * (1 - ti) * tj + tape_form[i0 + 1, j0 + 1] * ti * tj) - BRIDGE_IN
    dy = wb * np.maximum(T - V1[:, 1], 0.0)
    V2 = V1.copy()
    V2[:, 1] += dy

    # ------------------------------------------------------------------ neck tube and head, the rim hidden in the body
    E = {}
    for f in F0:
        for a, b in zip(f, f[1:] + f[:1]):
            E[(min(a, b), max(a, b))] = E.get((min(a, b), max(a, b)), 0) + 1
    bv = sorted({v for e, c_ in E.items() if c_ == 1 for v in e if V0[v, 2] > 1.45})
    z_open, z_top_body = float(V0[bv, 2].min()), float(V0[bv, 2].max())
    NF = ml.NeckField(ROOT / "reference/game/workbench/build-sock-hop-scarf/neck.npz")
    nz = [z for z in NF.Z if 1.50 <= z <= 1.68]
    n_ = 72
    TV, moved = [], 0
    for z in nz:
        for kk in range(n_):
            p = np.array(NF.point(z, 360 * kk / n_, NF.rad_at(z, 360 * kk / n_)), float)
            if z < z_top_body:
                loc, nr, _, _ = bvh0.find_nearest(Vector(p))
                dv = Vector(p) - loc
                square = dv.length < 1e-6 or abs(dv.normalized().dot(nr)) > 0.9   # over the skin, not past its edge
                if dv.dot(nr) > -INSET and square:
                    p = np.array(loc - nr * INSET)
                    moved += 1
            TV.append(tuple(p))
    base = len(V2)
    TF = []
    for i in range(len(nz) - 1):
        for kk in range(n_):
            a, b = base + i * n_ + kk, base + i * n_ + (kk + 1) % n_
            TF.append([a, a + n_, b + n_, b])
    z_top, cyt = nz[-1], NF.cy_at(nz[-1])
    cc = (0.0, cyt + .012, z_top + .085)
    rx, ry, rz, nu, nv = .075, .095, .11, 36, 18
    HV, HF = [], []
    hb = base + len(TV)
    for j in range(1, nv):
        t = math.pi * j / nv
        for kk in range(nu):
            a = 2 * math.pi * kk / nu
            HV.append((cc[0] + rx * math.sin(t) * math.sin(a), cc[1] + ry * math.sin(t) * math.cos(a), cc[2] + rz * math.cos(t)))
    top, bot = hb + len(HV), hb + len(HV) + 1
    HV += [(cc[0], cc[1], cc[2] + rz), (cc[0], cc[1], cc[2] - rz)]
    for j in range(nv - 2):
        for kk in range(nu):
            a, b = hb + j * nu + kk, hb + j * nu + (kk + 1) % nu
            HF.append([a, b, b + nu, a + nu])
    for kk in range(nu):
        HF.append([top, hb + (kk + 1) % nu, hb + kk])
        HF.append([bot, hb + (nv - 2) * nu + kk, hb + (nv - 2) * nu + (kk + 1) % nu])
    AV = [tuple(p) for p in V2] + TV + HV
    AF = F + TF + HF
    write_obj(D / "avatar-v5.obj", AV, AF, "avatar")
    write_obj(D / "form-v5-body.obj", [tuple(p) for p in V2], F, "form")    # the body part alone, for measuring

    # ------------------------------------------------------------------ the form against the true body
    move = V2 - V                                       # every vertex moved outward along n (cups) or +y (bridge)
    mv = np.linalg.norm(move, axis=1) * 1000
    # signed distance of every moved vertex from the true body (outside > 0)
    sd = np.zeros(len(V2))
    for i in np.flatnonzero(mv > 1e-3):
        loc, nr, _, _ = bvh0.find_nearest(Vector(V2[i]))
        sd[i] = (Vector(V2[i]) - loc).dot(nr) * 1000
    im = int(np.argmax(sd))
    # any true-body vertex outside the form's body part (it must be none: the form encloses it)
    bvh2 = BVHTree.FromPolygons([tuple(p) for p in V2], F)
    out_of_form = 0
    worst = 0.0
    torso = (V0[:, 2] > SOLE + 1.10) & (V0[:, 2] < SOLE + 1.60)
    for i in np.flatnonzero(torso):
        loc, nr, _, _ = bvh2.find_nearest(Vector(V0[i]))
        d = (Vector(V0[i]) - loc).dot(nr) * 1000
        if d > 0.01:
            out_of_form += 1
            worst = max(worst, d)
    # the bridge: at x = 0 the form against the tape lines (true body's and the form's own)
    Yb2 = np.full(len(gz), np.nan)
    for i, z in enumerate(gz):
        hit = bvh2.ray_cast(Vector((0.0, 0.6, z)), Vector((0, -1, 0)), 1.0)
        Yb2[i] = hit[0].y
    j0c = int(np.argmin(np.abs(gx)))
    cleav = []
    for zcm in np.arange(136.0, 142.01, 1.0):
        i = int(np.argmin(np.abs(zc_g - zcm)))
        cleav.append(dict(z=float(zcm), true_tape_minus_form=round(float(tape_true[i, j0c] - Yb2[i]) * 1000, 2),
                          form_tape_minus_form=round(float(tape_form[i, j0c] - Yb2[i]) * 1000, 2),
                          true_tape_minus_true_body=round(float(tape_true[i, j0c] - Y0[i, j0c]) * 1000, 1)))
    TVa = np.array(TV)
    rim_d = []
    for p in TVa[TVa[:, 2] < z_top_body]:
        loc, nr, _, _ = bvh0.find_nearest(Vector(p))
        dv = Vector(p) - loc
        if dv.length < 1e-6 or abs(dv.normalized().dot(nr)) > 0.9:
            rim_d.append(dv.dot(nr) * 1000)
    rep = dict(about=__doc__.split("\n\n")[0], subdivided=dict(radius_mm=SUB_R * 1000, new_vertices=len(V) - len(V0),
                                                             largest_off_the_true_surface_mm=round(flat_err, 4)),
               cups=cup_rep, rho_mm=RHO * 1000, margin_mm=MARGIN * 1000, r_full_edge_mm=[R_FULL * 1000, R_EDGE * 1000],
               bridge=dict(vertices_moved=int((dy > 1e-6).sum()), largest_move_mm=round(float(dy.max()) * 1000, 1),
                           at_x0=cleav),
               form_over_true_body_mm=dict(min=0.0, min_note="every vertex moves outward only; unmoved skin is the true body",
                                           largest_vertex_move_mm=round(float(mv.max()), 2),
                                           max_signed_distance=round(float(sd[im]), 2),
                                           max_at=dict(x_mm=round(V2[im, 0] * 1000, 1), y_mm=round(V2[im, 1] * 1000, 1),
                                                       z_cm=round((V2[im, 2] - SOLE) * 100, 1)),
                                           moved_vertices_signed_distance_min=round(float(sd[mv > 1e-3].min()), 3)),
               true_body_torso_vertices_outside_form=dict(count=out_of_form, worst_mm=round(worst, 3)),
               neck=dict(body_open_neck_edge_z_cm=[round((z_open - SOLE) * 100, 1), round((z_top_body - SOLE) * 100, 1)],
                         tube_points_moved_inside=moved,
                         tube_over_skin_below_body_neck_top_mm=dict(max=round(max(rim_d), 2), min=round(min(rim_d), 2), n=len(rim_d))))
    np.savez(D / "form-v5-dome.npz", gx=gx, gz=gz, Yf=Yf, Y0=Y0, Yb2=Yb2, tape_form=tape_form, tape_true=tape_true,
             **{f"{s}_{k}": val for s, dct in dome_grids.items() for k, val in dct.items()})
    (D / "form-v5-report.json").write_text(json.dumps(rep, indent=1))
    print("FORM", json.dumps(rep), flush=True)


if "bpy" in sys.modules:
    main()
