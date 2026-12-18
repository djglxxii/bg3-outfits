"""Dojo Outfit, the dress brought in from Marvelous Designer to Sculta: drape m1 (the mock wrap) welded into one cloth,
given its thickness, with the collar band (tools/dojo_collar_band.py) in the same scene.

  python tools/dojo_bring_in.py [tag=m1] [frame=600] [thick=1.5] [offset=1] [band=<tag>|none] [relax=3]
      projects/dojo/md/dress-<tag>-sheet.obj   the welded sheet, workbench metres (x her left, y front, z up)
      projects/dojo/md/dress-<tag>.sculta, .glb, -preview.png, dress-<tag>.json

The six cloth pieces (both fronts, both backs, the two panels) are welded where MD sewed them (vertices within
0.02 mm), the obi stand-in left out. Every face is wound to face out (away from the body: the bodice away from the
body's axis, the panels away from the legs). Sculta's solidify makes the cloth `thick` mm through, outward from
the draped sheet (the drape is the cloth's inner face, the face that rests on the body), with its open edges closed:
the dress's hems and armholes read as turned edges. The collar band was laid for a 1.5 mm dress (DRESS_T there).
"""
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "projects/dojo/md"
MM = 0.001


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
    return np.array(V), [p for p in pieces if p[1]]


def face_normal(V, f):
    p = V[f]
    n = np.zeros(3)
    for k in range(len(f)):
        n += np.cross(p[k], p[(k + 1) % len(f)])
    return n


def main(opts):
    tag, frame = opts.get("tag", "m1"), opts.get("frame", "600")
    thick, offset = float(opts.get("thick", 1.5)), float(opts.get("offset", 1))
    V, pieces = read_obj(D / f"drape-{tag}-{frame}.obj")
    cloth = [(n, F) for n, F in pieces if "Obi" not in n]
    key, remap = {}, {}
    for n, F in cloth:
        for f in F:
            for i in f:
                remap[i] = key.setdefault(tuple(np.round(V[i] / 2e-5).astype(int)), i)
    used = sorted(set(remap.values()))
    new = {o: k for k, o in enumerate(used)}
    W = V[used]
    faces, report, face_piece = [], {}, []
    for n, F in cloth:
        fs = [[new[remap[i]] for i in f] for f in F]
        fs = [f for f in fs if len(set(f)) == len(f)]
        # facing out: the panels away from the body's centre plane front to back, the bodice away from its axis
        out = 0
        for f in fs:
            c = W[f].mean(0)
            away = np.array([0.0, np.sign(c[1]), 0.0]) if "panel" in n.lower() else np.array([c[0], c[1], 0.0])
            out += np.sign(face_normal(W, f) @ away)
        flip = out < 0
        if flip:
            fs = [f[::-1] for f in fs]
        report[n] = dict(faces=len(fs), flipped=bool(flip))
        faces += fs
        face_piece += [n] * len(fs)
    # MD's triangles at the V's point (where the two fronts' edges meet) kink by a couple of millimetres: a fold in
    # the mesh, not in the cloth, which a thickened shell can't pass. Relax only the vertices near it (each to the
    # mean of its neighbours, a few rounds) and record how far they moved.
    nb = {}
    for f in faces:
        for k in range(len(f)):
            a, b = f[k], f[(k + 1) % len(f)]
            nb.setdefault(a, set()).add(b)
            nb.setdefault(b, set()).add(a)
    apex = np.array([float(t) for t in opts.get("apex", "-0.001,0.145,1.407").split(",")])
    R = float(opts.get("relax_mm", 6)) * MM
    near = [i for i in range(len(W)) if np.linalg.norm(W[i] - apex) < R]
    W0 = W.copy()
    for _ in range(int(opts.get("relax", 3))):
        Wn = W.copy()
        for i in near:
            w = 1 - np.linalg.norm(W[i] - apex) / R                 # full at the point, none at R
            Wn[i] = W[i] * (1 - .5 * w) + W[list(nb[i])].mean(0) * .5 * w
        W = Wn
    moved = np.linalg.norm(W - W0, axis=1)
    print(f"relaxed {len(near)} vertices within {R / MM:.0f} mm of the V's point; moved at most {moved.max() / MM:.2f} mm",
          flush=True)
    # true the cut edges (the user, 2026-12-16: "fix ... the edges"): MD's particles leave every open edge a sawtooth of
    # its mesh. Each open-edge vertex moves toward the mean of its two neighbours along that edge only, as shears true a
    # cut: nothing else moves, the edge's ends (corners, where an edge meets a seam) stay. true_edges=<rounds>.
    trued = 0.0
    if int(opts.get("true_edges", 0)):
        cnt = {}
        for f in faces:
            for k in range(len(f)):
                e = tuple(sorted((f[k], f[(k + 1) % len(f)])))
                cnt[e] = cnt.get(e, 0) + 1
        bn = {}
        for (a, b), c in cnt.items():
            if c == 1:
                bn.setdefault(a, []).append(b)
                bn.setdefault(b, []).append(a)
        # seam lines too: MD sews two pieces' particles that don't sit opposite each other, so a seam (the collar band
        # on the front) zigzags as an open edge does. A seam edge has its two faces from different pieces.
        epc = {}
        for n_p, F_p in cloth:
            for f in F_p:
                g = [new[remap[i]] for i in f]
                for k in range(len(g)):
                    epc.setdefault(tuple(sorted((g[k], g[(k + 1) % len(g)]))), set()).add(n_p)
        n_seam = 0
        for e, ps in epc.items():
            if len(ps) > 1 and cnt.get(e) == 2:
                a, b = e
                if a in bn and len(bn[a]) == 2 or b in bn and len(bn[b]) == 2:
                    continue                                  # an open edge's vertex stays on its own edge's line
                bn.setdefault(a, []).append(b)
                bn.setdefault(b, []).append(a)
                n_seam += 1
        line = [i for i, n in bn.items() if len(n) == 2]
        print(f"true edges: {n_seam} seam edges with them", flush=True)

        def wobble(P):                                    # median distance of a line's vertex from its neighbours' mean
            d = [np.linalg.norm(P[i] - (P[bn[i][0]] + P[bn[i][1]]) / 2) for i in line]
            return float(np.median(d) / MM), float(np.percentile(d, 95) / MM)
        wob0 = wobble(W)
        # a corner is judged over STEP vertices each way, so the sawtooth's own teeth don't count as corners
        corner, STEP = float(opts.get("true_corner", 50)), 4      # degrees, vertices

        def walk(i, nxt, n):
            prev = i
            for _ in range(n):
                if len(bn.get(nxt, [])) != 2:
                    return nxt
                prev, nxt = nxt, [x for x in bn[nxt] if x != prev][0]
            return nxt
        keep = set()
        for i in line:
            a, b = (walk(i, j, STEP) for j in bn[i])
            u, v = W[a] - W[i], W[b] - W[i]
            if -(u @ v) / max(np.linalg.norm(u) * np.linalg.norm(v), 1e-12) < np.cos(np.radians(corner)):
                keep.add(i)
        free = [i for i in line if i not in keep]
        W1 = W.copy()
        for _ in range(int(opts["true_edges"])):
            Wn = W1.copy()
            for i in free:
                a, b = bn[i]
                Wn[i] = .5 * W1[i] + .25 * (W1[a] + W1[b])
            W1 = Wn
        # the rows behind the edge follow part of the way, so no thin triangle at the edge turns over
        Dsp = W1 - W
        # in the cloth's own surface only: a curved edge's chord would cut into what the cloth wraps (the armholes went
        # 2-3 mm into the body at rest when trued freely)
        VN = np.zeros_like(W)
        for f in faces:
            n_ = face_normal(W, f)
            for i in f:
                VN[i] += n_
        VN /= np.maximum(np.linalg.norm(VN, axis=1), 1e-12)[:, None]
        Dsp -= (Dsp * VN).sum(1)[:, None] * VN
        ring, done = set(free), set(line)
        for share in (.6, .5, .4):                        # of the row before: .6, .3, .12 of the edge's move
            nxt_ring = {j for i in ring for j in nb[i] if j not in done}
            for j in nxt_ring:
                Dsp[j] = share * np.mean([Dsp[i] for i in nb[j] if i in ring], axis=0)
            done |= nxt_ring
            ring = nxt_ring
        W1 = W + Dsp
        trued = float(np.linalg.norm(W1 - W, axis=1).max() / MM)
        W = W1
        print(f"true edges: {len(line)} line vertices, moved at most {trued:.2f} mm; wobble (median, 95%) "
              f"{wob0[0]:.2f}/{wob0[1]:.2f} -> {wobble(W)[0]:.2f}/{wobble(W)[1]:.2f} mm", flush=True)
    # layers: where one piece lies over another (the wrap's left front over the right), the cloth is thickened
    # outward from each sheet, so an upper sheet nearer than the thickness to the one under it is crossed by the
    # under layer's outer face. Lift the upper piece to sit on that face (`lap_gap` mm off the under sheet), the
    # lift spread over its neighbours so it eases in. layer=OVER1,OVER2:UNDER1,UNDER2 (piece names).
    lifted = 0
    if "layer" in opts:
        over_n, under_n = (s.split(",") for s in opts["layer"].split(":"))
        piece_of = {}
        for n, F in cloth:
            for f in F:
                for i in f:
                    piece_of.setdefault(new[remap[i]], n)
        over = np.array([k for k in range(len(W)) if piece_of.get(k) in over_n])
        under = W[[k for k in range(len(W)) if piece_of.get(k) in under_n]]
        gap = float(opts.get("lap_gap", thick + 0.3)) * MM
        lift = np.zeros(len(W))
        for k in over:
            near = under[np.abs(under[:, 2] - W[k, 2]) < 0.01]
            if len(near):
                d = np.linalg.norm(near - W[k], axis=1).min()
                if d < gap:
                    lift[k] = gap - d
        for _ in range(int(opts.get("lap_spread", 4))):           # ease the lift in over the piece
            nxt = lift.copy()
            for k in over:
                nxt[k] = max(lift[k], .5 * np.mean([lift[j] for j in nb[k]]))
            lift = nxt
        radial = np.c_[W[:, 0], W[:, 1], np.zeros(len(W))]
        radial /= np.maximum(np.linalg.norm(radial, axis=1), 1e-9)[:, None]
        W = W + radial * lift[:, None]
        lifted = int((lift > 0).sum())
        print(f"lap: lifted {lifted} vertices of {','.join(over_n)} by up to {lift.max() / MM:.2f} mm", flush=True)
    sheet = D / f"dress-{tag}-sheet.obj"
    with open(sheet, "w") as fh:
        fh.write("".join(f"v {x:.6f} {y:.6f} {z:.6f}\n" for x, y, z in W))
        fh.write("".join("f " + " ".join(str(i + 1) for i in f) + "\n" for f in faces))
    # open edges and welded seams, for the record
    count = {}
    for f in faces:
        for k in range(len(f)):
            e = tuple(sorted((f[k], f[(k + 1) % len(f)])))
            count[e] = count.get(e, 0) + 1
    open_edges = sum(1 for c in count.values() if c == 1)
    over = sum(1 for c in count.values() if c > 2)
    print(f"sheet: {len(W)} vertices, {len(faces)} faces, {open_edges} open edges, {over} edges on 3+ faces; "
          + ", ".join(f"{n} {r['faces']}{' (flipped)' if r['flipped'] else ''}" for n, r in report.items()), flush=True)

    band_src = opts.get("band", tag)          # band=none: the collar bands are pieces of the drape itself
    band = "" if band_src == "none" else (D / f"collar-band-{band_src}.sculta").read_text().replace("units(\"m\")\n", "")
    # which piece each sheet vertex came from (the first piece that uses it), for region tags after the bring-in
    owner = {}
    for n, F in cloth:
        for f in F:
            for i in f:
                owner.setdefault(new[remap[i]], n)
    (D / f"dress-{tag}-owners.json").write_text(json.dumps([owner.get(k, "") for k in range(len(W))]))
    (D / f"dress-{tag}-face-owners.json").write_text(json.dumps(face_piece))     # the piece of each sheet face
    src = "units(\"m\")\n"
    src += (f"dress = load(\"{sheet.relative_to(ROOT).as_posix()}\")\n  | solidify({thick * MM}, offset={offset})\n"
            "  | smooth(angle=50) | mat(\"dress\", color=(0.62, 0.16, 0.14), roughness=0.85)\n")
    src += band
    sp = D / f"dress-{tag}.sculta"
    sp.write_text(src)
    # the CLI is sandboxed (no load()); the scene is evaluated through the Sculta MCP server (rooted at the repo),
    # which exports projects/dojo/md/dress-<tag>.glb: mcp eval of the .sculta file's text, out=[that glb], scene=true
    out = "ERR not evaluated here"
    m = dict(drape=f"drape-{tag}-{frame}.obj", thick_mm=thick, offset=offset, vertices=len(W), faces=len(faces),
             open_edges=open_edges, nonmanifold_edges=over, relaxed=len(near), relax_moved_mm=round(float(moved.max() / MM), 2), pieces=report,
             ok=None)
    (D / f"dress-{tag}.json").write_text(json.dumps(m, indent=1))
    print("MEASURE", json.dumps({k: v for k, v in m.items() if k != "pieces"}), flush=True)


if __name__ == "__main__":
    main(dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a))
