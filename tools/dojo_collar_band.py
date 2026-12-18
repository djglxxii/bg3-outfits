"""Dojo Outfit, the dress's collar band, made in Sculta on the draped mock wrap (drape m1).

The mock wrap is one layer of cloth: her left front's edge runs from her left side-neck point across the crossing
and down to the obi, where it is a seam to the right front. The band is a folded tape stitched on top of the cloth
(a band applied to the right side, as on a faced edge), its outer edge on the dress's edge (or, below the crossing,
on the seam). It runs from 1 cm under the obi's top up the over front's edge, round the back neck and down the under
front's V, where it narrows into the over front's band as if it ran under it. The dress's own edge keeps its rolled
lip underneath (meshlib.thick_sheet at bring-in).

  python tools/dojo_collar_band.py [tag=m1] [frame=600]
      projects/dojo/md/collar-band-<tag>.sculta, .glb, -preview.png, collar-band-<tag>.json

Built with the Sculta CLI (`sculta eval --strict`): one watertight sheet through a grid of rows across the band.
Axes: workbench metres, x her left, y front, z up. Earlier tries (a band folded over the edge of a real two-layer
wrap, drapes t1-t4) are in docs/developer-handbook.md, 2026-12-16.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "projects/dojo/md"
MM = 0.001
BAND_W = 22.0          # the band's width on the cloth, mm [mine; pieces file: band 25 mm, less the edge's lip]
OVER = 1.0             # it reaches this far past the edge or the seam, mm, covering the lip [mine]
DRESS_T = 1.5          # the dress's thickness at bring-in, mm [mine]
GAP = 0.5              # the tape's under face off the dress's outer face, mm [mine]
TAPE_T = 2.0           # the folded tape, two layers, mm [mine]
Z_END = 1.29           # its lower end: 1 cm under the obi's top (1.30)
STEP = 4.0             # rows along the band, mm
K_NEAR = int(dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a).get("k", 8))   # cloth points per lay [mine]
STRAIGHT = 25.0        # mm [mine]
CB_SMOOTH = 6           # rows (24 mm) round the centre back [mine]
CB_FADE = 30.0         # mm [mine]
LAP_W = float(dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a).get("lap_w", .2))  # mm in at each side [mine]
LAP_T = float(dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a).get("lap_t", .15))   # mm thinner [mine]
LIFT_R = int(dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a).get("lift_r", 2))  # rows (8 mm) [mine]
LIFT_TOL = 0.3         # mm: and let down at most this from where it rests [mine; GAP is 0.5]
MEET = 1.0             # the under band's cut end stops this far short of the over band's rim, mm [mine]


def read_obj(path):
    V, pieces, cur = [], [], None
    for line in open(path, encoding="utf-8", errors="replace"):
        if line.startswith("v "):
            X, Y, Z = (float(t) for t in line.split()[1:4])
            V.append((X * MM, Z * MM, Y * MM))
        elif line[:2] in ("o ", "g "):
            cur = (line.split(None, 1)[1].strip(), [])
            pieces.append(cur)
        elif line.startswith("f "):
            f = [int(t.split("/")[0]) - 1 for t in line.split()[1:]]
            cur[1].append(f[::-1])
    return np.array(V), pieces


def smooth(A, r):
    if r < 1:
        return A
    k = np.ones(2 * r + 1) / (2 * r + 1)
    Ap = np.pad(A, ((r, r), (0, 0)), mode="edge")
    return np.stack([np.convolve(Ap[:, i], k, "valid") for i in range(A.shape[1])], 1)


def seg_dist(P, A, B):
    """Distance from each point of P to the polyline of segments A[i]->B[i]."""
    d = np.full(len(P), np.inf)
    for a, b in zip(A, B):
        ab = b - a
        t = np.clip(((P - a) @ ab) / max(ab @ ab, 1e-18), 0, 1)
        d = np.minimum(d, np.linalg.norm(P - (a + np.outer(t, ab)), axis=1))
    return d


def main(opts):
    tag, frame = opts.get("tag", "m1"), opts.get("frame", "600")
    V, pieces = read_obj(D / f"drape-{tag}-{frame}.obj")
    body = [(n, f) for n, f in pieces if ("Front" in n or "Back" in n) and "panel" not in n]
    key, remap = {}, {}
    for n, F in body:
        for f in F:
            for i in f:
                remap[i] = key.setdefault(tuple(np.round(V[i] / 2e-5).astype(int)), i)
    faces, fpiece = [], []
    for n, F in body:
        for f in F:
            faces.append([remap[i] for i in f])
            fpiece.append(n)
    used = np.array(sorted({i for f in faces for i in f}))
    # vertex normals, each turned away from the body's axis
    N = np.zeros_like(V)
    for f in faces:
        p = V[f]
        for k in range(1, len(f) - 1):
            c = np.cross(p[k] - p[0], p[k + 1] - p[0])
            N[[f[0], f[k], f[k + 1]]] += c
    c0 = V[used].mean(0)
    rad = V[used] - c0
    rad[:, 2] = 0
    N[used] *= np.where(np.sum(N[used] * rad, 1) < 0, -1, 1)[:, None]
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
    # the neck opening: the boundary loop through the centre-back neck; the V's apex is its lowest front point
    ec = {}
    for fi, f in enumerate(faces):
        for a, b in zip(f, f[1:] + f[:1]):
            ec.setdefault(tuple(sorted((a, b))), []).append(fi)
    bnd = {e: fs[0] for e, fs in ec.items() if len(fs) == 1}
    nb = {}
    for a, b in bnd:
        nb.setdefault(a, []).append(b)
        nb.setdefault(b, []).append(a)
    bv = np.array(list(nb))
    start = int(bv[np.argmin(np.linalg.norm(V[bv] - [0, c0[1] - .05, 1.505], axis=1))])
    loop, prev, cur = [start], None, start
    while True:
        nxt = [q for q in nb[cur] if q != prev]
        if not nxt or nxt[0] == start:
            break
        prev, cur = cur, nxt[0]
        loop.append(cur)
    front = [k for k, i in enumerate(loop) if V[i, 1] > .05]
    k_apex = min(front, key=lambda k: V[loop[k], 2])
    apex = loop[k_apex]
    loop = loop[k_apex:] + loop[:k_apex]                         # from the apex
    if V[loop[1], 0] < V[loop[-1], 0]:                          # first up the over (her left, +x) front
        loop = [loop[0]] + loop[1:][::-1]
    # the mock wrap's seam: points both fronts share, below the apex, down to the band's end
    vpcs = {}
    for f, pn in zip(faces, fpiece):
        for i in f:
            vpcs.setdefault(i, set()).add(pn)
    seam = [i for i, s_ in vpcs.items() if any("Front R" in x for x in s_) and any("Front L" in x for x in s_)
            and V[i, 2] < V[apex, 2] - 1e-4 and V[i, 2] >= Z_END]
    seam = sorted(seam, key=lambda i: V[i, 2])                  # bottom up
    print(f"neck loop {len(loop)} points, apex at {V[apex].round(3)}; seam {len(seam)} points, "
          f"z {V[seam[0], 2]:.3f}-{V[seam[-1], 2]:.3f}", flush=True)
    path = seam + loop                                          # seam up to the apex, over front, back, under front
    part = ["seam"] * len(seam) + ["loop"] * len(loop)
    P = V[path]
    # into the cloth: beside the seam, into the over front; along the loop, into the face on the boundary edge
    fl_c = np.array([V[f].mean(0) for f, pn in zip(faces, fpiece) if "Front L" in pn])
    W = np.zeros_like(P)
    for k, i in enumerate(path):
        if part[k] == "seam":
            near = fl_c[np.linalg.norm(fl_c - V[i], axis=1) < .015]
            W[k] = near.mean(0) - V[i]
        else:
            for j in (k - 1, k + 1):
                if 0 <= j < len(path) and part[j] == "loop":
                    e = tuple(sorted((i, path[j])))
                    if e in bnd:
                        W[k] += V[faces[bnd[e]]].mean(0) - V[i]
    # resample along the path
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))] / MM
    ss = np.linspace(0, s[-1], int(s[-1] // STEP) + 1)
    lerp = lambda A: np.stack([np.interp(ss, s, A[:, i]) for i in range(3)], 1)
    Pr, Nr, Wr = lerp(P), lerp(N[path]), lerp(W)
    on_under = np.array([vpcs[path[int(np.argmin(np.abs(s - x)))]] == {"Front R (under)"} for x in ss])
    Pr = smooth(Pr, int(opts.get("smooth", 2)))
    # the neckline has a small point at the centre-back seam; a folded tape stitched round it bridges it in one curve
    # (it can't turn that sharp): round the centre back the path is smoothed over CB_SMOOTH rows, fading out over
    # CB_FADE mm either side
    k_b = int(np.argmin(Pr[:, 1]))
    ds = np.abs(ss - ss[k_b])
    wt = np.exp(-(ds / CB_FADE) ** 2)[:, None]
    Pr_cb_before = Pr.copy()
    Pr = Pr * (1 - wt) + smooth(Pr, CB_SMOOTH) * wt
    cb_moved = float(np.linalg.norm(Pr - Pr_cb_before, axis=1).max() / MM)
    print(f"centre back: path smoothed round row {k_b}, moved at most {cb_moved:.2f} mm", flush=True)
    T = smooth(np.gradient(Pr, axis=0), 3)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    Nr = smooth(Nr, 3)
    Nr -= T * np.sum(Nr * T, 1, keepdims=True)
    Nr /= np.linalg.norm(Nr, axis=1, keepdims=True)
    Wr = smooth(Wr, 3)
    Wr -= T * np.sum(Wr * T, 1, keepdims=True) + Nr * np.sum(Wr * Nr, 1, keepdims=True)
    Wr /= np.linalg.norm(Wr, axis=1, keepdims=True)
    # the under band's last STRAIGHT mm before the V's point: the neckline's edge turns sharply into the point, and a tape
    # cut to run on under the over band goes straight there: its rows hold the direction, frame and line they had
    k0 = int(np.searchsorted(ss, ss[-1] - STRAIGHT))
    d0 = Pr[k0] - Pr[max(k0 - 4, 0)]
    d0 /= np.linalg.norm(d0)
    for k in range(k0 + 1, len(Pr)):
        Pr[k] = Pr[k0] + d0 * (ss[k] - ss[k0]) * MM
        Wr[k], Nr[k] = Wr[k0], Nr[k0]
    print(f"under band straight over its last {ss[-1] - ss[k0]:.0f} mm ({len(Pr) - k0 - 1} rows)", flush=True)
    # past the crossing the under front's band runs on under the over front, as a real under collar does: its rows
    # carry on along the cloth, full width, and the end is then trimmed on the slant along the over band's edge
    # (below, a cut in Sculta, as tape is cut with scissors)
    starts = np.full(len(Pr), -OVER)
    near_apex = (~on_under) & (np.linalg.norm(Pr - V[apex], axis=1) < .04)    # the over band's rows by the crossing
    edge = (Pr + Wr * -OVER * MM)[near_apex]                    # its outer edge
    t_end = Pr[-1] - Pr[-4]
    t_end -= Nr[-1] * (t_end @ Nr[-1])                         # along the cloth
    t_end /= np.linalg.norm(t_end)
    n_main = len(Pr)
    ext = [Pr[-1] + t_end * STEP * MM * j for j in range(1, 9)]
    Pr = np.vstack([Pr, ext])
    Nr = np.vstack([Nr, np.repeat(Nr[-1:], len(ext), 0)])
    Wr = np.vstack([Wr, np.repeat(Wr[-1:], len(ext), 0)])
    starts = np.r_[starts, np.full(len(ext), -OVER)]
    widths = np.full(len(Pr), BAND_W)
    # the trimming plane: through the over band's edge by the crossing (its line and the cloth's normal there),
    # MEET mm off it towards the under front; everything on the over band's side is cut away
    e0 = edge.mean(0)
    _, _, vt = np.linalg.svd(edge - e0)
    d_edge = vt[0]
    n_ap = Nr[:n_main][near_apex].mean(0)
    n_cut = np.cross(d_edge, n_ap)
    n_cut /= np.linalg.norm(n_cut)
    if n_cut @ Wr[:n_main][near_apex].mean(0) < 0:                        # pointing into the over front
        n_cut = -n_cut
    p_cut = e0 - n_cut * MEET * MM
    k_cb = int(np.argmin(Pr[:n_main, 1]))                       # the centre-back neck: the band's join
    print(f"rows {len(Pr)}; the under band runs {len(ext)} rows past the crossing before its trim; "
          f"join at the centre back (row {k_cb})", flush=True)
    # each row laid on the cloth: across from -OVER to its width, dropped onto the sheet (the nearest vertex's
    # tangent plane), then out along that vertex's normal to the tape's mid-plane
    h = DRESS_T + GAP + TAPE_T / 2
    UV, UN = V[used], N[used]
    BASE, NRM, LIFT = [], [], []
    for k in range(len(Pr)):
        brow, nrow, lrow = [], [], []
        a_ = max(starts[k], -OVER)
        for w in [a_] + [a_ + (widths[k] - a_) * f for f in (.05, .25, .5, .75, 1.0)]:
            q = Pr[k] + Wr[k] * w * MM
            d2_ = np.sum((UV - q) ** 2, 1)
            js = np.argpartition(d2_, K_NEAR)[:K_NEAR]               # the cloth's local plane: its nearest points
            n_ = UN[js].mean(0)
            n_ /= np.linalg.norm(n_)
            top = max(float((UV[j_] - q) @ n_) for j_ in js)        # laid on the highest of them, not through them
            brow.append(q)
            nrow.append(n_)
            lrow.append(top + h * MM)
        BASE.append(brow)
        NRM.append(nrow)
        LIFT.append(lrow)
    BASE, NRM, L0 = np.array(BASE), np.array(NRM), np.array(LIFT)
    # every small fold of the cloth would show in the tape as a bump: a folded tape is stiffer than that. Its height
    # over the cloth is smoothed along the band (across it, the cloth's curve is real), kept up over each point it rests on (an upper envelope),
    # then let down at most LIFT_TOL; its normals smoothed along the band
    def sm2(A):
        return np.stack([smooth(A[:, j:j + 1], LIFT_R)[:, 0] for j in range(A.shape[1])], 1)
    # (all rows together, the run-on rows past the crossing too: smoothed apart, the tape kinks where they meet)
    M0 = L0
    Lm = M0.copy()
    for _ in range(8):
        Lm = np.maximum(sm2(Lm), M0)
    L = np.maximum(sm2(Lm), M0 - LIFT_TOL * MM)
    NS = np.stack([smooth(NRM[:, j], 2) for j in range(NRM.shape[1])], 1)
    NS /= np.linalg.norm(NS, axis=2, keepdims=True)
    lift_raise = float((L[:n_main] - M0[:n_main]).max() / MM)
    _k, _j = np.unravel_index(int(np.argmax(L[:n_main] - M0[:n_main])), L[:n_main].shape)
    print(f"tape height smoothed: raised at most {lift_raise:.2f} mm (row {_k} of {n_main}, z {Pr[_k][2]:.3f}, x {Pr[_k][0]:.3f}), "
          f"let down at most {LIFT_TOL} mm; raw height there and its neighbours (mm): "
          f"{np.round(M0[max(_k - 4, 0):_k + 5, _j] / MM, 1).tolist()}", flush=True)
    grid = [[tuple(np.round(BASE[k, j] + NS[k, j] * L[k, j], 6)) for j in range(BASE.shape[1])] for k in range(len(Pr))]
    def sheet_src(rows, t):
        return ("sheet([\n" + ",\n".join("[" + ",".join(f"({x},{y},{z})" for x, y, z in row) + "]" for row in rows)
                + f"\n], t={t})")
    MAT = "  | smooth(angle=60) | mat(\"collar\", color=(0.95, 0.94, 0.9), roughness=0.8)\n"
    # two lengths of tape seamed at the centre back, as a collar band is made (one length round the V's point folds
    # on itself in Sculta): the over front's, from under the obi up the crossing and round to the centre back; the
    # under front's, from there down her right V and on past the crossing under the over band, its end trimmed on the
    # slant by a slab whose face is the trimming plane. They share the centre-back row (the seam).
    d2 = np.cross(n_cut, d_edge)
    d2 /= np.linalg.norm(d2)
    slab = [[tuple(np.round(p_cut + n_cut * .03 + d_edge * a_ + d2 * b_, 6)) for b_ in (-.04, .04)] for a_ in (-.06, .06)]
    src = "units(\"m\")\n"
    src += "_over = " + sheet_src(grid[:k_cb + 1], TAPE_T * MM) + "\n"
    src += "_trim = " + sheet_src(slab, .06) + "\n"
    lap = [[tuple(np.round(np.array(r[0]) + (np.array(r[-1]) - np.array(r[0])) * (j / (len(r) - 1)) * 0 + (
        (np.array(q) - np.array(r[0])) * (1 - LAP_W * 2 * MM / np.linalg.norm(np.array(r[-1]) - np.array(r[0])))
        + (np.array(r[-1]) - np.array(r[0])) * (LAP_W * MM / np.linalg.norm(np.array(r[-1]) - np.array(r[0])))), 6))
            for j, q in enumerate(r)] for r in grid[k_cb - 2:k_cb]]   # the overlapping rows, 0.5 mm in at each side
    src += "_under = " + sheet_src(lap + grid[k_cb:], (TAPE_T - LAP_T) * MM) + "\n  | cut(_trim)\n"
    # the seam: the under length starts two rows (8 mm) back inside the over length and the two are unioned into one
    # solid (butted, each length's end row is offset from its own neighbours and the ends cross a little)
    src += "collar_band = union([_over, _under])\n" + MAT
    sp = D / f"collar-band-{tag}.sculta"
    sp.write_text(src)
    glb, png = D / f"collar-band-{tag}.glb", D / f"collar-band-{tag}-preview.png"
    res = subprocess.run(["sculta.cmd", "eval", "--strict", "--scene", "--out", str(glb), "--render", str(png), "--view", "quad",
                          str(sp)], capture_output=True, text=True)
    print(res.stdout.strip()[:600], res.stderr.strip()[:600])
    meas = dict(drape=f"drape-{tag}-{frame}.obj", rows=len(grid), length_mm=round(float(ss[-1]), 1),
                width_mm=BAND_W, over_edge_mm=OVER, tape_mm=TAPE_T, under_face_off_dress_mm=GAP,
                z_range_cm=[round(float(Pr[:, 2].min() * 100), 1), round(float(Pr[:, 2].max() * 100), 1)],
                under_band_rows_past_crossing=len(ext), seam_row=k_cb,  ok="OK" in res.stdout)
    (D / f"collar-band-{tag}.json").write_text(json.dumps(meas, indent=1))
    print("MEASURE", json.dumps(meas))


if __name__ == "__main__":
    main(dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a))
