"""Dojo Outfit, the armholes' bindings, made in Sculta by the collar band's method (tools/dojo_collar_band.py; the user,
2026-12-16, after a tape folded over the edge crossed the dress three times): a folded tape stitched on top of the
cloth round each armhole, reaching OVER past the edge so the drape's uneven edge is under it.

Each tape: the armhole's edge loop, resampled every STEP and smoothed round the loop; rows across the tape from -OVER
to WIDTH into the cloth; each row point laid on the cloth's local plane (its K_NEAR nearest points, raised to the
highest of them) at the tape's mid-plane over the 1.5 mm dress; that height smoothed round the loop as an upper
envelope (never below where it rests), across it left as the cloth curves.

  python tools/dojo_armhole_bands.py [tag=m1]
      projects/dojo/md/armhole-bands-<tag>.sculta, .glb, -preview.png, .json
Axes: workbench metres, x her left, y front, z up.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "projects/dojo/md"
MM = 0.001
WIDTH = 8.0            # into the cloth, mm [mine: the panels' binding shows 6]
OVER = 1.0             # past the edge, mm [the collar band's]
DRESS_T = 1.5
GAP = 0.5
TAPE_T = 1.5           # folded bias tape [mine]
STEP = 3.0             # mm
SMOOTH = 3             # rows each way, the edge's line
K_NEAR = 8
LIFT_R = 2             # rows each way, the tape's height
LIFT_TOL = 0.3         # mm
ACROSS = (0.0, .25, .5, .75, 1.0)
LAP_T = 0.15           # mm thinner, the second length [the collar band's]
LAP_W = 0.2            # mm in at each side where it laps [the collar band's]


def read_obj(path):
    V, F = [], []
    for line in open(path):
        if line.startswith("v "):
            V.append([float(t) for t in line.split()[1:4]])
        elif line.startswith("f "):
            F.append([int(t) - 1 for t in line.split()[1:]])
    return np.array(V), F


def csmooth(A, r):
    if r < 1:
        return A
    k = np.ones(2 * r + 1) / (2 * r + 1)
    Ap = np.concatenate([A[-r:], A, A[:r]])
    return np.stack([np.convolve(Ap[:, i], k, "valid") for i in range(A.shape[1])], 1)


def main(opts):
    tag = opts.get("tag", "m1")
    V, F = read_obj(D / f"dress-{tag}-sheet.obj")
    VN = np.zeros_like(V)
    for f in F:
        p = V[f]
        n = np.zeros(3)
        for k in range(len(f)):
            n += np.cross(p[k], p[(k + 1) % len(f)])
        VN[f] += n
    VN /= np.linalg.norm(VN, axis=1, keepdims=True)
    ef = {}
    for fi, f in enumerate(F):
        for k in range(len(f)):
            ef.setdefault(tuple(sorted((f[k], f[(k + 1) % len(f)]))), []).append(fi)
    bnd = {e: fs[0] for e, fs in ef.items() if len(fs) == 1}
    adj = {}
    for a, b in bnd:
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    loops, seen = [], set()
    for st in adj:
        if st in seen:
            continue
        lp, prev, cur = [st], None, st
        seen.add(st)
        while True:
            nxt = [v for v in adj[cur] if v != prev]
            if not nxt or nxt[0] == st or nxt[0] in seen:
                break
            prev, cur = cur, nxt[0]
            seen.add(cur)
            lp.append(cur)
        loops.append(lp)
    arm = [lp for lp in loops if (np.all(V[lp, 0] > .03) or np.all(V[lp, 0] < -.03)) and V[lp, 2].min() > 1.18]
    assert len(arm) == 2
    src = "units(\"m\")\n"
    report = {}
    for lp in arm:
        side = "left" if V[lp, 0].mean() > 0 else "right"
        lp = lp[int(np.argmax(V[lp, 2])):] + lp[:int(np.argmax(V[lp, 2]))]   # from its top (the shoulder)
        P, N = V[lp], VN[lp]
        W = np.zeros_like(P)
        n = len(lp)
        for k in range(n):
            for j in ((k - 1) % n, (k + 1) % n):
                e = tuple(sorted((lp[k], lp[j])))
                if e in bnd:
                    W[k] += V[F[bnd[e]]].mean(0) - P[k]
        Pc, Nc, Wc = np.vstack([P, P[:1]]), np.vstack([N, N[:1]]), np.vstack([W, W[:1]])
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Pc, axis=0), axis=1))]
        ns = int(round(s[-1] / (STEP * MM)))
        ss = np.linspace(0, s[-1], ns, endpoint=False)
        lerp = lambda A: np.stack([np.interp(ss, s, A[:, i]) for i in range(3)], 1)
        Pr, Nr, Wr0 = csmooth(lerp(Pc), SMOOTH), csmooth(lerp(Nc), 3), csmooth(lerp(Wc), 3)
        T = np.roll(Pr, -1, 0) - np.roll(Pr, 1, 0)
        T /= np.linalg.norm(T, axis=1, keepdims=True)
        Nr -= T * np.sum(Nr * T, 1, keepdims=True)
        Nr /= np.linalg.norm(Nr, axis=1, keepdims=True)
        Wr = np.cross(Nr, T)
        Wr *= np.sign(np.sum(Wr * Wr0, 1))[:, None]
        # the raw edge's farthest point past the smoothed line: the tape reaches OVER past that
        dev = max(0.0, max(-float((p_ - Pr[int(np.argmin(np.linalg.norm(Pr - p_, axis=1)))]) @
                                   Wr[int(np.argmin(np.linalg.norm(Pr - p_, axis=1)))]) for p_ in P))
        a0 = -(OVER * MM + dev)
        h = (DRESS_T + GAP + TAPE_T / 2) * MM
        BASE, NRM, L0 = [], [], []
        for k in range(ns):
            br, nr, lr = [], [], []
            for f in ACROSS:
                w = a0 + (WIDTH * MM - a0) * f
                q = Pr[k] + Wr[k] * w
                d2 = np.sum((V - q) ** 2, 1)
                js = np.argpartition(d2, K_NEAR)[:K_NEAR]
                n_ = VN[js].mean(0)
                n_ /= np.linalg.norm(n_)
                top = float(max((V[j] - q) @ n_ for j in js))
                br.append(q)
                nr.append(n_)
                lr.append(top + h)
            BASE.append(br)
            NRM.append(nr)
            L0.append(lr)
        BASE, NRM, L0 = np.array(BASE), np.array(NRM), np.array(L0)
        sm = lambda A: np.stack([csmooth(A[:, j:j + 1], LIFT_R)[:, 0] for j in range(A.shape[1])], 1)
        L = L0.copy()
        for _ in range(8):
            L = np.maximum(sm(L), L0)
        L = np.maximum(sm(L), L0 - LIFT_TOL * MM)
        NS = np.stack([csmooth(NRM[:, j], 2) for j in range(NRM.shape[1])], 1)
        NS /= np.linalg.norm(NS, axis=2, keepdims=True)
        grid = [[tuple(np.round(BASE[k, j] + NS[k, j] * L[k, j], 6)) for j in range(len(ACROSS))] for k in range(ns)]
        name = f"armhole_band_{side}"
        # Sculta's sheet(closed=true) doesn't make a ring (a plain ring fails strict): two lengths, joined at the
        # shoulder (row 0, the loop's top) and at the underarm (half way), as a binding is joined at a seam; the second
        # overlaps the first by two rows at each join, LAP_T thinner and LAP_W in at each side there, and they are unioned
        def lap(row):
            a, b = np.array(row[0]), np.array(row[-1])
            u = (b - a) / np.linalg.norm(b - a)
            return [tuple(np.round(a + u * LAP_W * MM + (np.array(q) - a) * (1 - 2 * LAP_W * MM / np.linalg.norm(b - a)), 6))
                    for q in row]
        hlf = ns // 2
        A = grid[:hlf + 1]
        B = [lap(r) for r in grid[hlf - 2:hlf + 1]] + grid[hlf + 1:] + [lap(r) for r in grid[0:3]]   # lapped up to and past A's ends
        def rows_src(rows):
            return "[\n" + ",\n".join("[" + ",".join(f"({x},{y},{z})" for x, y, z in row) + "]" for row in rows) + "\n]"
        src += f"_{name}_a = sheet({rows_src(A)}, t={TAPE_T * MM})\n"
        src += f"_{name}_b = sheet({rows_src(B)}, t={(TAPE_T - LAP_T) * MM})\n"
        src += f"{name} = union([_{name}_a, _{name}_b])\n  | smooth(angle=60) | mat(\"collar\", color=(0.95, 0.94, 0.9), roughness=0.8)\n"
        report[side] = dict(rows=ns, length_mm=round(float(s[-1] / MM), 1), edge_past_line_mm=round(dev / MM, 2),
                            raised_max_mm=round(float((L - L0).max() / MM), 2))
        print(side, report[side], flush=True)
    sp = D / f"armhole-bands-{tag}.sculta"
    sp.write_text(src)
    glb, png = D / f"armhole-bands-{tag}.glb", D / f"armhole-bands-{tag}-preview.png"
    res = subprocess.run(["sculta.cmd", "eval", "--strict", "--scene", "--out", str(glb), "--render", str(png), "--view", "quad",
                          str(sp)], capture_output=True, text=True)
    out = (res.stdout + res.stderr).strip()
    print(out[:900])
    report["ok"] = out.startswith("OK")
    (D / f"armhole-bands-{tag}.json").write_text(json.dumps(report, indent=1))


if __name__ == "__main__":
    main(dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a))
