"""STUDY round 3 (2026-12-12, not production): the Tangerine Tide tee with a real neckband in Marvelous Designer.

The draft (tools/study_md_tee_pattern.py, BAND_RATIO > 0) cuts the body's neck back to the painted band's inner line and
adds a straight band (V_BAND_W wide, its seam edge BAND_RATIO x the seam line, mitred at the V). It also writes
tee-uncut.json, the same pattern with the neck uncut. This script places the pieces from that:

  1. the uncut pattern is placed as the tee's own tools place it (tangerine_tide_md_tee.pieces, unchanged);
  2. the cut pattern (without the band) is placed the same way, for the sleeves, the hem holders and the outlines;
  3. the cut front and back are moved onto the uncut placement (each point at its flat position in the uncut piece,
     barycentric), so their new neck edge sits where the band's seam line is on the uncut piece and not where the
     placer would stretch it (its rows run from the original V line);
  4. the band: each flat band point (along x, across w) is put at the seam line's point at x / BAND_RATIO along it, w
     moved into the opening along the flat's normal (BAND_GAP mm short of the seam: touching edges weld), on the uncut
     front (her right and left V) or back (back neck), then that flat point's place in 3D.

  tools\\bin\\blender.cmd --background reference/game/tangerine-tide/md/workbench-snapshot.blend --python-exit-code 1
      --python tools/study_md_tee_band.py -- pieces tag=T4 form=v5 hold=1 hold_z=116.9
  python tools/study_md_tee_band.py drape tag=T4 form=v5 fabric=interlock
  tools\\bin\\blender.cmd ... --python tools/study_md_tee_band.py -- measure tag=T4 form=v5
          the tee's measure with the band left out (as the hem holders are), then the band's own numbers
  python tools/study_md_tee_band.py band tag=T4
          the band's numbers alone: its free edge's V point and bow, its seam's V point (the painted band's point,
          target 143.5), its width as draped, its stretch along the free edge and the seam

Set TEE_STUDY_ROUND=round3.
"""
import json
import math
import os
import shutil
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
os.environ.setdefault("TEE_STUDY_ROUND", "round3")
import study_md_tee_run as sr  # noqa: E402

SOLE = sr.SOLE
DENSE = (0.5, 1.0)


def read_placed(path):
    """our placed OBJ (tangerine_tide_md_tee.write_obj): V (Blender metres), UV (metres), F (as written, MD winding)"""
    V, UV, F, head = [], [], [], []
    for line in open(path):
        if line.startswith("v "):
            x, z, y = (float(t) for t in line.split()[1:4])
            V.append((x, y, z))
        elif line.startswith("vt "):
            UV.append(tuple(float(t) for t in line.split()[1:3]))
        elif line.startswith("f "):
            F.append([int(t.split("/")[0]) - 1 for t in line.split()[1:]])
        elif line[:2] in ("o ", "g "):
            head.append(line.rstrip("\n"))
    return np.array(V), np.array(UV), F, head


def rewrite_positions(path, Vnew):
    out, k = [], 0
    for line in open(path):
        if line.startswith("v "):
            p = Vnew[k]
            out.append(f"v {p[0]:.6f} {p[2]:.6f} {p[1]:.6f}\n")
            k += 1
        else:
            out.append(line)
    Path(path).write_text("".join(out))


def bary_lookup(UVsrc, Fsrc, V3src, Q):
    """3D points at flat positions Q in a placed piece (its UVs, faces, 3D): barycentric in the flat triangle holding each,
    or the nearest (clamped) when none holds it. Returns (points, how many needed clamping)"""
    T = np.array(Fsrc)
    A, B, C = UVsrc[T[:, 0]], UVsrc[T[:, 1]], UVsrc[T[:, 2]]
    v0, v1 = B - A, C - A
    den = v0[:, 0] * v1[:, 1] - v1[:, 0] * v0[:, 1]
    out, clamped = [], 0
    for q in Q:
        v2 = q - A
        b1 = (v2[:, 0] * v1[:, 1] - v1[:, 0] * v2[:, 1]) / den
        b2 = (v0[:, 0] * v2[:, 1] - v2[:, 0] * v0[:, 1]) / den
        b0 = 1 - b1 - b2
        m = np.minimum(np.minimum(b0, b1), b2)
        k = int(np.argmax(m))
        if m[k] < -1e-6:
            clamped += 1
            w = np.clip([b0[k], b1[k], b2[k]], 0, None)
            w = w / w.sum()
        else:
            w = np.array([b0[k], b1[k], b2[k]])
        t = T[k]
        out.append(w[0] * V3src[t[0]] + w[1] * V3src[t[1]] + w[2] * V3src[t[2]])
    return np.array(out), clamped


def curve_at(C, s):
    """point and unit tangent at arc length s along polyline C"""
    seg = np.linalg.norm(np.diff(C, axis=0), axis=1)
    cum = np.r_[0, np.cumsum(seg)]
    s = float(np.clip(s, 0, cum[-1]))
    i = int(np.clip(np.searchsorted(cum, s) - 1, 0, len(seg) - 1))
    f = (s - cum[i]) / seg[i]
    p = C[i] + f * (C[i + 1] - C[i])
    # tangent smoothed over +-4 mm
    a = C[int(np.clip(np.searchsorted(cum, s - 4) - 1, 0, len(C) - 1))]
    b = C[int(np.clip(np.searchsorted(cum, s + 4), 0, len(C) - 1))]
    t = (b - a) / np.linalg.norm(b - a)
    return p, t


def pieces(opts):
    import bpy  # noqa: F401
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    import tangerine_tide_md_tee as tt
    d = sr.tagdir(opts)
    sr.copy_form(d, opts)
    tt.D = d
    cut = json.loads((d / "tee.json").read_text(encoding="utf-8"))
    uncut = json.loads((d / "tee-uncut.json").read_text(encoding="utf-8"))
    bs = cut["notes"]["band_study"]
    # 1. the uncut placement
    tt.pattern = lambda: uncut
    tt.pieces(dict(opts, hold="0"))
    unc = {}
    for n in ("front", "back"):
        shutil.copy2(d / f"{n}.obj", d / f"uncut-{n}.obj")
        V, UV, F, _ = read_placed(d / f"{n}.obj")
        Pmin = np.array([p["points"] for p in uncut["pieces"] if p["name"] == n][0], float).min(0)
        unc[n] = dict(V=V, UV=UV * 1000.0 + Pmin, F=F)                # flat mm, the pattern's own frame
    # 2. the cut placement without the band
    nob = dict(cut, pieces=[p for p in cut["pieces"] if p["name"] != "band"],
               seams=[s for s in cut["seams"] if "band" not in (s["a"][0], s["b"][0])])
    tt.pattern = lambda: nob
    tt.pieces(opts)
    rep = json.loads((d / "pieces-report.json").read_text())
    # 3. the cut front and back onto the uncut placement
    for n in ("front", "back"):
        V, UV, F, _ = read_placed(d / f"{n}.obj")
        Pmin = np.array([p["points"] for p in cut["pieces"] if p["name"] == n][0], float).min(0)
        Vn, cl = bary_lookup(unc[n]["UV"], unc[n]["F"], unc[n]["V"], UV * 1000.0 + Pmin)
        rewrite_positions(d / f"{n}.obj", Vn)
        mv = np.linalg.norm(Vn - V, axis=1) * 1000
        rep["pieces"][n]["band_study_moved_onto_uncut_mm"] = dict(p50=round(float(np.median(mv)), 1), max=round(float(mv.max()), 1),
                                                                   clamped=cl)
        print("OUT", n, "onto the uncut placement", rep["pieces"][n]["band_study_moved_onto_uncut_mm"], flush=True)
    # 4. the band
    bp = [p for p in cut["pieces"] if p["name"] == "band"][0]
    P = np.array(bp["points"], float)
    edges = bp["edges"]
    corner_idx = {e: i for e, (i, j) in edges.items()}
    seam_mid = (edges["seam_back"][0] + edges["seam_back"][1]) // 2
    for e in ("seam_back", "seam_L"):                            # corners on a straight run: notched, so the tracer
        P[corner_idx[e]] = P[corner_idx[e]] + [0.0, tt.NOTCH]    # breaks the line there (as the placer's NOTCHES)
    n_ = len(P)
    add = {}
    for i in set(corner_idx.values()):
        for j in (i - 1, i + 1):
            pa, pb = P[i], P[j % n_]
            L_ = np.linalg.norm(pb - pa)
            add[(i, j % n_)] = [pa + (pb - pa) * (dd / L_) for dd in DENSE if dd < L_ / 2]
    newP, remap = [], {}
    for k in range(n_):
        remap[k] = len(newP)
        newP.append(P[k])
        k2 = (k + 1) % n_
        if (k, k2) in add:
            newP += add[(k, k2)]
        if (k2, k) in add:
            newP += add[(k2, k)][::-1]
    P = np.array(newP)
    corner_idx = {e: remap[i] for e, i in corner_idx.items()}
    seam_mid = remap[seam_mid]
    tt.STEP_IN = 5.0                                             # a 20 mm strip: interior points 5 mm apart [mine]
    UV, F, orig = tt.triangulate(P)
    r_, W, gap = bs["ratio"], bs["width_mm"], bs["gap_mm"]
    segs = [(k, np.array(bs["segments"][k]["curve"]), bs["segments"][k]["piece"]) for k in ("seam_R", "seam_back", "seam_L")]
    Ls = [float(np.linalg.norm(np.diff(c, axis=0), axis=1).sum()) for _, c, _ in segs]
    cot = 1.0 / math.tan(math.radians(bs["v_angle_to_fold_deg"]))

    def place(x, w):
        s = x / r_
        wb = gap + w * (W - gap) / W
        # near the V the gap is carried along the seam line, so the mitre end stays on its own side of the fold
        # (an offset square to the V edge alone crosses the fold there), tapering to nothing 60 mm up the V
        sh = (wb - w) * cot
        for (k, C, pc), L in zip(segs, Ls):
            if s <= L + 1e-6 or k == "seam_L":
                break
            s -= L
        if k == "seam_R":
            s += sh * max(0.0, 1 - s / 60.0)
        elif k == "seam_L":
            s -= sh * max(0.0, 1 - (L - s) / 60.0)
        p, t = curve_at(C, s)
        nrm = np.array([-t[1], t[0]])                            # left of the walking direction: into the opening
        q = p + wb * nrm
        return bary_lookup(unc[pc]["UV"], unc[pc]["F"], unc[pc]["V"], q[None])[0][0]
    xj = [r_ * Ls[0], r_ * (Ls[0] + Ls[1])]                      # the shoulder seams on the band
    BL = 15.0                                                    # mm either side: blended across the front-back step
    V3 = []
    for x, w in UV:
        j = [x_ for x_ in xj if abs(x - x_) < BL]
        if j:
            # each side stays on its own piece; the step between them (the pieces are placed GAP apart) is shared out
            # linearly over 2 x BL
            dlt = place(j[0] + 1e-3, w) - place(j[0] - 1e-3, w)
            f_ = (x - (j[0] - BL)) / (2 * BL)
            V3.append(place(x, w) + dlt * (f_ if x < j[0] else f_ - 1.0))
        else:
            V3.append(place(x, w))
    V3 = np.array(V3)
    AV, AF = [], []
    for line in open(d / f"avatar-{opts.get('form', 'v5')}.obj"):
        if line.startswith("v "):
            x, z, y = (float(t) for t in line.split()[1:4])
            AV.append(Vector((x, y, z)))
        elif line.startswith("f "):
            AF.append([int(t.split("/")[0]) - 1 for t in line.split()[1:]][::-1])
    av = BVHTree.FromPolygons(AV, AF)
    unf = 0                                                      # (the placer's unfold does not settle on a 20 mm strip)
    pushed = 0
    # winding check against the outward normal (the form's axis), as the placer does
    nflip = 0
    for f in F:
        a_, b_, c_ = V3[f[0]], V3[f[1]], V3[f[2]]
        n3 = np.cross(b_ - a_, c_ - a_)
        outw = np.array(av.find_nearest(Vector((a_ + b_ + c_) / 3))[1])     # the avatar's normal, as the placer
        n2 = (UV[f[1]][0] - UV[f[0]][0]) * (UV[f[2]][1] - UV[f[0]][1]) - (UV[f[1]][1] - UV[f[0]][1]) * (UV[f[2]][0] - UV[f[0]][0])
        nflip += (n3 @ outw > 0) != (n2 > 0)
    # write: start mid seam_back (as the placer starts mid-hem)
    out_of = {int(o): k for k, o in enumerate(orig)}
    st_, st2 = out_of[seam_mid], out_of[seam_mid + 1]
    perm = [st_, st2] + [v for v in range(len(V3)) if v not in (st_, st2)]
    inv = {o: nn for nn, o in enumerate(perm)}
    V2, UV2 = V3[perm], UV[perm]
    F2 = [[inv[v] for v in f] for f in F]
    k = next(j for j, f in enumerate(F2) if 0 in f and 1 in f)
    f0 = F2[k]
    rr = f0.index(0)
    f0 = f0[rr:] + f0[:rr]
    F2 = [f0] + F2[:k] + F2[k + 1:]
    tt.write_obj(d / "band.obj", V2, F2, (UV2 - P.min(0)) / 1000.0, "band")
    O = json.loads((d / "outlines.json").read_text())
    Pm = P - P.min(0)
    rev = {i: nm for nm, i in corner_idx.items()}
    O["band"] = dict(points=[[float(Pm[i, 0]), float(Pm[i, 1]), 0 if i in rev else 2] for i in range(len(Pm))],
                     corners=[rev[i] for i in range(len(Pm)) if i in rev])
    (d / "outlines.json").write_text(json.dumps(O))
    # against the other pieces and the avatar
    sd = tt.signed_dist(V2, av)
    bb = BVHTree.FromPolygons([Vector(v) for v in V2], F2)
    cross = {}
    for n in rep["pieces_written"]:
        Vo, _, Fo, _ = read_placed(d / f"{n}.obj")
        ob = BVHTree.FromPolygons([Vector(v) for v in Vo], Fo)
        cross[n] = dict(crossing_face_pairs=len(bb.overlap(ob)),
                        min_gap_mm=round(min(ob.find_nearest(Vector(v))[3] for v in V2) * 1000, 1))
    Vf, _, Ff, _ = read_placed(d / "front.obj")
    Vb, _, Fb, _ = read_placed(d / "back.obj")
    fb = BVHTree.FromPolygons([Vector(v) for v in Vf], Ff).overlap(BVHTree.FromPolygons([Vector(v) for v in Vb], Fb))
    rep["pieces"]["band"] = dict(vertices=len(V2), faces=len(F2), faces_wound_inward=int(nflip), unfold_rounds=unf, push_rounds=pushed,
                                 min_to_avatar_mm=round(float(sd.min()), 1), against=cross, flat_mm=np.round(np.ptp(P, 0), 1).tolist())
    rep["pieces"]["front|back after the move"] = dict(crossing_face_pairs=len(fb))
    rep["pieces_written"] = rep["pieces_written"] + ["band"]
    (d / "pieces-report.json").write_text(json.dumps(rep, indent=1))
    print("OUT band", rep["pieces"]["band"], "front|back", len(fb), flush=True)


def drape(opts):
    import tangerine_tide_md_tee as tt
    tt.NAMES = dict(tt.NAMES, band="Band")
    sr.drape(opts)


def measure(opts):
    import mdlib
    import render_tangerine_tide_md_tee as rt
    _r = mdlib.read_obj

    def read_no_band(path, uv=False):
        out = _r(path, uv=uv)
        return (out[0], [p for p in out[1] if p[0] != "Band"]) + out[2:]
    mdlib.read_obj = read_no_band
    rt.NAMES = dict(rt.NAMES)
    sr.blender("measure", opts)
    band(opts)


def band(opts):
    """The band's numbers [measured on the drape; definitions mine]."""
    d = sr.STUDY / opts["tag"]
    frame = opts.get("frame", "1200")
    pat = json.loads((d / "tee.json").read_text(encoding="utf-8"))
    bp = [p for p in pat["pieces"] if p["name"] == "band"][0]
    P = np.array(bp["points"], float)
    W = pat["notes"]["band_study"]["width_mm"]
    V, G, UV = [], {}, []
    cur = None
    for line in open(d / f"drape-{opts['tag']}-{frame}.obj"):
        if line.startswith("v "):
            V.append([float(t) for t in line.split()[1:4]])
        elif line.startswith("vt "):
            UV.append([float(t) for t in line.split()[1:3]])
        elif line[:2] in ("g ", "o "):
            cur = line.split(None, 1)[1].strip()
        elif line.startswith("f "):
            G.setdefault(cur, []).append([[int(x) - 1 for x in t.split("/")[:2]] for t in line.split()[1:]])
    V = np.array(V)[:, [0, 2, 1]] * 0.001
    UV = np.array(UV)
    F = G["Band"]
    vi = sorted({a for f in F for a, _ in f})
    tmap = {}
    for f in F:
        for a, t in f:
            tmap[a] = t
    U = np.array([UV[tmap[v]] for v in vi])
    # MD's UVs to the draft's flat (mm) by the bounding box
    lo, hi = U.min(0), U.max(0)
    flat = (U - lo) / (hi - lo) * np.ptp(P, 0) + P.min(0)
    X = V[vi]
    zc = lambda z: (z - SOLE) * 100                              # noqa: E731
    ec = {}
    for f in F:
        ids = [a for a, _ in f]
        for a, b in zip(ids, ids[1:] + ids[:1]):
            k = (min(a, b), max(a, b))
            ec[k] = ec.get(k, 0) + 1
    bnd = sorted({v for e, c in ec.items() if c == 1 for v in e})
    pos = {v: j for j, v in enumerate(vi)}
    fb = np.array([flat[pos[v]] for v in bnd])
    Xb = V[bnd]
    # which edge each boundary point is on, from the drape itself: sewn to the body = a Front/Back boundary point within
    # 1.5 mm; the mitre = another band boundary point within 1.5 mm; the rest is the free edge (the fold)
    def boundary(faces):
        e_ = {}
        for f in faces:
            ids = [a for a, _ in f]
            for a, b in zip(ids, ids[1:] + ids[:1]):
                k = (min(a, b), max(a, b))
                e_[k] = e_.get(k, 0) + 1
        return sorted({v for e, c in e_.items() if c == 1 for v in e})
    front_b = V[boundary(G["Front"])]
    body_b = V[boundary([f for g_, fs in G.items() if g_ in ("Front", "Back") for f in fs])]
    near_body = np.array([np.linalg.norm(body_b - p, axis=1).min() < 0.0015 for p in Xb])
    near_self = np.array([np.sort(np.linalg.norm(Xb - p, axis=1))[1] < 0.0015 for p in Xb])
    seam = near_body
    free = ~near_body & ~near_self
    npts = dict(seam=int(seam.sum()), mitre=int((near_self & ~near_body).sum()), free=int(free.sum()))
    out = dict(drape=f"drape-{opts['tag']}-{frame}.obj", boundary_points=npts)
    # the opening's V point: the free edge's lowest point within 40 mm of the centre front, front
    fr = free & (Xb[:, 1] > 0.0) & (np.abs(Xb[:, 0]) < 0.04)
    sm = seam & (Xb[:, 1] > 0.0) & (np.abs(Xb[:, 0]) < 0.04)
    out["opening_v_point_cm"] = round(float(zc(Xb[fr, 2].min())), 2) if fr.any() else None
    out["seam_v_point_cm (the painted band's point, target 143.5)"] = round(float(zc(Xb[sm, 2].min())), 2) if sm.any() else None
    # bow of the free edge in front view, each side, as sr.extra
    Ve = Xb[free & (Xb[:, 1] > -0.02) & (np.abs(Xb[:, 0]) < 0.085)]
    if len(Ve) > 10:
        vpt = Ve[np.argmin(Ve[:, 2])]
        for side, sgn in (("her_left(+x)", 1), ("her_right(-x)", -1)):
            S_ = Ve[(Ve[:, 0] * sgn) >= -1e-4]
            S_ = S_[S_[:, 1] > 0.0]
            # the V part only: up to the free-edge point nearest the front's neck corner on this side (where the band
            # crosses the shoulder seam), as the plain edge's V ran to its neck point
            fc = front_b[(front_b[:, 0] * sgn) > 0.02]
            corner = fc[np.argmax(fc[:, 2])]
            top = S_[np.argmin(np.linalg.norm(S_ - corner, axis=1))]
            S_ = S_[S_[:, 2] <= top[2] + 1e-6]
            a, b = np.array([vpt[0], vpt[2]]), np.array([top[0], top[2]])
            e = (b - a) / np.linalg.norm(b - a)
            q = S_[:, [0, 2]] - a
            t = q @ e
            inner = (t > 0.1 * np.linalg.norm(b - a)) & (t < 0.9 * np.linalg.norm(b - a))
            dev = (q[:, 0] * e[1] - q[:, 1] * e[0]) * 1000 * sgn
            mid = (t > 0.1 * np.linalg.norm(b - a)) & (t < 0.8 * np.linalg.norm(b - a))
            out[f"free_edge_bow_{side}"] = dict(out_max_mm=round(float(dev[inner].max()), 2), in_max_mm=round(float(-dev[inner].min()), 2),
                                                top_z_cm=round(float(zc(top[2])), 2),
                                                out_max_10_80pct_mm=round(float(dev[mid].max()), 2),
                                                in_max_10_80pct_mm=round(float(-dev[mid].min()), 2))
    # the band's width as draped: each free-edge point to the nearest seam-edge point
    Xf, Xs = Xb[free], Xb[seam]
    wd = np.array([np.linalg.norm(Xs - p, axis=1).min() for p in Xf]) * 1000
    out["width_mm_free_to_seam"] = dict(p5=round(float(np.percentile(wd, 5)), 1), p50=round(float(np.median(wd)), 1),
                                        p95=round(float(np.percentile(wd, 95)), 1))
    # stretch along the band's two edges: 3D length / flat length (the band's edges in chain order by flat x)

    def edge_len(mask):
        Q3, Q2 = Xb[mask], fb[mask]
        o = np.argsort(Q2[:, 0])
        Q3, Q2 = Q3[o], Q2[o]
        return float(np.linalg.norm(np.diff(Q3, axis=0), axis=1).sum() * 1000), float(np.linalg.norm(np.diff(Q2, axis=0), axis=1).sum())
    for nm, mk in (("free", free), ("seam", seam)):
        l3, l2 = edge_len(mk)
        lf = pat["notes"]["band_study"]["band_free_mm" if nm == "free" else "band_seam_mm"]   # the draft's length
        out[f"{nm}_edge_3d_over_flat"] = dict(mm_3d=round(l3, 1), mm_flat=lf, pct=round(100 * (l3 / lf - 1), 1))
    # how far the band stands off the true body
    out["about"] = ("free edge = the band's fold (flat y = width), seam edge = sewn to the body (flat y = 0); front view "
                    "bow as the study's V bow; flat from MD's UVs by the bounding box")
    (d / f"band-{opts['tag']}.json").write_text(json.dumps(out, indent=1))
    print("BAND", json.dumps(out), flush=True)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    cmd = args[0] if args else ""
    opts = dict(a.split("=", 1) for a in args[1:] if "=" in a)
    {"pieces": pieces, "drape": drape, "measure": measure, "band": band}.get(cmd, lambda o: sys.exit(__doc__))(opts)
