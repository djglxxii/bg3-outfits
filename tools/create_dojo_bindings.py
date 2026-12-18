"""Dojo Outfit: the dress's white bindings (stage 3b): bias tape folded over the cloth's edge, round both armholes and
down both long sides of the front and back panels (pieces file: the panels' "white edge binding down both long
sides"; the armholes after the garment review of 2026-12-16, whose ragged edges the user agreed to bind).

A binding is a U of tape round the edge: a leg on the outer face (OUT_W wide), the fold round the edge, a leg on the
inner face (IN_W), each leg TAPE_T thick, GAP off the cloth. It follows a smoothed line of the edge, and its fold
stands past the raw edge's farthest point, so the uneven edge of the drape's mesh is inside it. The cloth is the
draped sheet (projects/dojo/md/dress-<tag>-sheet.obj, the same the dress was thickened from), 1.5 mm thick outward
from it.

Objects in DJ_Dress, material DJ_Dress, face attribute DJ_Region 5: DJ_Binding (all the bindings, one object).

  tools\\bin\\blender.cmd --background reference/game/workbench/dojo.blend --python-exit-code 1
      --python tools/create_dojo_bindings.py -- [--tag=m1] [--save]
"""
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
TAG = OPT.get("tag", "m1")
MM = ml.MM
COLL, MAT, ATTR = "DJ_Dress", "DJ_Dress", "DJ_Region"
TAGS = dict(binding=5)
REPORT = ROOT / "projects/dojo-clothes/review/stage3-bindings.json"

DRESS_T = 1.5 * MM          # the dress (tools/dojo_bring_in.py)
TAPE_T = 0.8 * MM           # each leg: bias tape, its raw edge turned under [mine]
GAP = 0.5 * MM              # off the cloth [mine; the dress was thickened along Sculta's own normals]
OUT_W = 6.0 * MM            # the outer leg as it shows [mine; the source's panel edges read as a narrow white line]
IN_W = 5.0 * MM             # the inner leg [mine]
STEP = 4.0 * MM             # along the edge
SMOOTH = 2                  # stations (8 mm) each way: the edge's line [mine]
ARC = 4                     # steps round the fold
CLEAR = 0.2 * MM            # off the thickened dress at least [mine]
PANEL_TOP = 1.195           # the panels' bindings run up under the obi (118.5 cm) to here [mine]


def read_obj(path):
    V, F = [], []
    for line in open(path):
        if line.startswith("v "):
            V.append([float(t) for t in line.split()[1:4]])
        elif line.startswith("f "):
            F.append([int(t) - 1 for t in line.split()[1:]])
    return np.array(V), F


V, F = read_obj(ROOT / f"projects/dojo/md/dress-{TAG}-sheet.obj")
VN = np.zeros_like(V)
for f in F:
    p = V[f]
    n = np.zeros(3)
    for k in range(len(f)):
        n += np.cross(p[k], p[(k + 1) % len(f)])
    VN[f] += n
VN /= np.linalg.norm(VN, axis=1, keepdims=True)
edge_face = {}
for fi, f in enumerate(F):
    for k in range(len(f)):
        e = tuple(sorted((f[k], f[(k + 1) % len(f)])))
        edge_face.setdefault(e, []).append(fi)
bnd = {e: fs[0] for e, fs in edge_face.items() if len(fs) == 1}
SHEET = BVHTree.FromPolygons([tuple(v) for v in V], [tuple(f) for f in F])
DRESS = BVHTree.FromPolygons(*ml.world_mesh(bpy.data.objects["DJ_Dress"], triangles=True), all_triangles=True)
adj = {}
for a, b in bnd:
    adj.setdefault(a, []).append(b)
    adj.setdefault(b, []).append(a)

# boundary loops
loops, seen = [], set()
for start in adj:
    if start in seen:
        continue
    loop, prev, cur = [start], None, start
    seen.add(start)
    while True:
        nxt = [v for v in adj[cur] if v != prev]
        if not nxt or nxt[0] == start:
            break
        prev, cur = cur, nxt[0]
        if cur in seen:
            break
        seen.add(cur)
        loop.append(cur)
    loops.append(loop)


def describe(lp):
    P = V[lp]
    return dict(n=len(lp), x=(round(P[:, 0].min(), 3), round(P[:, 0].max(), 3)), z=(round(P[:, 2].min(), 3), round(P[:, 2].max(), 3)))


for lp in loops:
    print("LOOP", describe(lp), flush=True)
# the armholes: loops wholly on one side, above the obi's bottom
arm = [lp for lp in loops if (np.all(V[lp, 0] > .03) or np.all(V[lp, 0] < -.03)) and V[lp, 2].min() > 1.18]
assert len(arm) == 2, [describe(lp) for lp in arm]
# the panels' long sides: runs of boundary edges going up and down (not the hems), below PANEL_TOP
runs = []
for lp in loops:
    if lp in arm or V[lp, 2].max() > 1.5:        # the neckline has its band
        continue
    n = len(lp)
    up = [abs(V[lp[(k + 1) % n], 2] - V[lp[k], 2]) > .7 * np.linalg.norm(V[lp[(k + 1) % n]] - V[lp[k]])
          and max(V[lp[k], 2], V[lp[(k + 1) % n], 2]) < PANEL_TOP for k in range(n)]
    k0 = next(k for k in range(n) if not up[k])
    cur = []
    for j in range(1, n + 1):
        k = (k0 + j) % n
        if up[k]:
            cur.append(lp[k])
        elif cur:
            cur.append(lp[k])
            runs.append(cur)
            cur = []
    if cur:
        runs.append(cur)
runs = [r for r in runs if V[r, 2].max() - V[r, 2].min() > .2]  # the long sides, not stray steps
print("RUNS", [describe(r) for r in runs], flush=True)
assert len(runs) == 4, len(runs)


def smooth(A, r, closed):
    if r < 1:
        return A
    k = np.ones(2 * r + 1) / (2 * r + 1)
    Ap = np.concatenate([A[-r:], A, A[:r]]) if closed else np.pad(A, ((r, r), (0, 0)), mode="edge")
    return np.stack([np.convolve(Ap[:, i], k, "valid") for i in range(A.shape[1])], 1)


def binding(path, closed):
    """The U of tape along one edge: (verts, quads, report)."""
    P, N = V[path], VN[path]
    # into the cloth at each edge point: toward its boundary face's centre
    Win = np.zeros_like(P)
    for k, i in enumerate(path):
        for j in ((k - 1) % len(path), (k + 1) % len(path)):
            if not closed and not (0 <= j < len(path)) or (not closed and abs(j - k) > 1):
                continue
            e = tuple(sorted((i, path[j])))
            if e in bnd:
                Win[k] += V[F[bnd[e]]].mean(0) - P[k]
    seg = np.linalg.norm(np.diff(np.vstack([P, P[:1]]) if closed else P, axis=0), axis=1)
    s = np.r_[0, np.cumsum(seg)]
    if closed:
        P_, N_, W_ = np.vstack([P, P[:1]]), np.vstack([N, N[:1]]), np.vstack([Win, Win[:1]])
    else:
        P_, N_, W_ = P, N, Win
    ns = max(int(round(s[-1] / STEP)), 2)
    ss = np.linspace(0, s[-1], ns + (0 if closed else 1), endpoint=not closed)
    lerp = lambda A: np.stack([np.interp(ss, s, A[:, i]) for i in range(3)], 1)
    Pr, Nr, Wr = lerp(P_), lerp(N_), lerp(W_)
    Pr, Nr, Wr = smooth(Pr, SMOOTH, closed), smooth(Nr, SMOOTH, closed), smooth(Wr, SMOOTH, closed)
    T = np.gradient(np.vstack([Pr[-1:], Pr, Pr[:1]]) if closed else Pr, axis=0)
    T = T[1:-1] if closed else T
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    Nr -= T * np.sum(Nr * T, 1, keepdims=True)
    Nr /= np.linalg.norm(Nr, axis=1, keepdims=True)
    Wr = np.cross(Nr, T)
    Wr *= np.sign(np.sum(Wr * lerp(W_), 1))[:, None]
    # how far the raw edge stands past the smoothed line, in the cloth's plane: the fold stands past that
    dev = []
    for p_ in P:
        k = int(np.argmin(np.linalg.norm(Pr - p_, axis=1)))
        dev.append(-float((p_ - Pr[k]) @ Wr[k]))
    e_out = max(max(dev), 0.0) + GAP
    # the U's centre line in (w, n): outer leg, fold, inner leg; offset +-TAPE_T / 2 either side
    n_top, n_bot = DRESS_T + GAP + TAPE_T / 2, -GAP - TAPE_T / 2
    mid, R = (n_top + n_bot) / 2, (n_top - n_bot) / 2
    cl = [(OUT_W, n_top), (0.0, n_top)]
    cl += [(-R * np.sin(a), mid + R * np.cos(a)) for a in np.linspace(0, np.pi, ARC + 1)[1:-1]]
    cl += [(0.0, n_bot), (IN_W, n_bot)]
    cl = np.array(cl) + np.array([-e_out, 0.0])
    off = []
    for k in range(len(cl)):
        d = cl[min(k + 1, len(cl) - 1)] - cl[max(k - 1, 0)]
        nn = np.array([-d[1], d[0]]) / np.linalg.norm(d)
        off.append(nn)
    off = np.array(off)
    outer = cl + off * TAPE_T / 2
    inner = cl - off * TAPE_T / 2
    prof = np.vstack([outer, inner[::-1]])               # a closed section
    m = len(prof)
    # laid on the cloth: each point over the cloth (w > 0) from the cloth's nearest point along its normal; the
    # fold (w <= 0) from the edge's laid point, in the edge's frame
    verts = []
    for k in range(len(Pr)):
        base0 = SHEET.find_nearest(Vector(Pr[k]))
        b0 = np.array(base0[0])
        for w, n in prof:
            if w > 0:
                hit = SHEET.find_nearest(Vector(Pr[k] + Wr[k] * w))
                nrm = np.array(hit[1])
                if nrm @ Nr[k] < 0:
                    nrm = -nrm
                verts.append(np.array(hit[0]) + nrm * n)
            else:
                verts.append(b0 + Wr[k] * w + Nr[k] * n)
    nk = len(Pr)
    # each line of the tape smoothed along the edge (a kink in the drape's edge crossed neighbouring stations), then any
    # point still inside the dress lifted out to CLEAR off it, along the dress's normal there
    VA = np.array(verts).reshape(nk, m, 3)
    for j in range(m):
        VA[:, j] = smooth(VA[:, j], 2, closed)
    lifted = 0
    for k in range(nk):
        for j in range(m):
            loc, nrm, _, d = DRESS.find_nearest(Vector(VA[k, j]))
            off = (Vector(VA[k, j]) - loc).dot(nrm)
            if off < CLEAR:
                VA[k, j] = np.array(loc + nrm * CLEAR) if off < 0 else VA[k, j] + np.array(nrm) * (CLEAR - off)
                lifted += 1
    verts = list(VA.reshape(-1, 3))
    quads = []
    for k in range(nk if closed else nk - 1):
        k1 = (k + 1) % nk
        for j in range(m):
            j1 = (j + 1) % m
            quads.append((k * m + j, k * m + j1, k1 * m + j1, k1 * m + j))
    if not closed:                                        # end caps: quads across the tape
        L = len(cl)
        for k, flip in ((0, True), (nk - 1, False)):
            for j in range(L - 1):
                a, b = k * m + j, k * m + j + 1
                c, d = k * m + (m - 1 - (j + 1)), k * m + (m - 1 - j)
                q = (a, b, c, d)
                quads.append(q[::-1] if flip else q)
    # wind each quad to face out of the tape: away from its section's centre line point
    cen = [Pr[k] + Wr[k] * (cl[:, 0].mean()) + Nr[k] * mid for k in range(nk)]
    out = []
    for q in quads:
        ks = {qi // m for qi in q}
        c = np.mean([cen[k] for k in ks], 0)
        pts = np.array([verts[i] for i in q])
        nrm = np.cross(pts[2] - pts[0], pts[3] - pts[1])
        if len(ks) == 1:                                  # a cap: away from the tape
            k = ks.pop()
            along = T[k] * (1 if k == nk - 1 else -1)
            out.append(q if nrm @ along > 0 else q[::-1])
        else:
            out.append(q if nrm @ (pts.mean(0) - c) > 0 else q[::-1])
    return verts, out, dict(lifted=lifted, stations=nk, length_mm=round(float(s[-1] / MM), 1), fold_past_line_mm=round(e_out / MM, 2))


part = ml.Part()
report = {}
for name, path, closed in [(f"panel side {k}", r, False) for k, r in enumerate(runs)]:
    vs, qs, rep = binding(path, closed)
    part.add([Vector(v) for v in vs], qs, [TAGS["binding"]] * len(qs))
    rep["z"] = [round(float(V[path, 2].min()), 3), round(float(V[path, 2].max()), 3)]
    report[name] = rep
    print("BINDING", name, rep, flush=True)
# the armholes: a flat tape on top of the cloth by the collar band's method, made in Sculta
# (tools/dojo_armhole_bands.py; the user, 2026-12-16, after the U of tape crossed the dress three times there)
import bmesh  # noqa: E402
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(ROOT / f"projects/dojo/md/armhole-bands-{TAG}.glb"))
for o in [o for o in bpy.data.objects if o not in before]:
    if o.type == "MESH":
        bm = bmesh.new()
        me_ = o.data.copy()
        me_.transform(o.matrix_world)
        bm.from_mesh(me_)
        bpy.data.meshes.remove(me_)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-7)   # only the GLB's normal splits (its lap seams)
        bm.verts.ensure_lookup_table()
        part.add([v.co.copy() for v in bm.verts], [tuple(v.index for v in f.verts) for f in bm.faces],
                 [TAGS["binding"]] * len(bm.faces))
        side = "her left" if np.mean([v.co.x for v in bm.verts]) > 0 else "her right"
        report[f"armhole {side}"] = dict(sculta=True, verts=len(bm.verts),
                                         open_edges=sum(1 for e in bm.edges if len(e.link_faces) == 1))
        print("BINDING armhole", side, report[f"armhole {side}"], flush=True)
        bm.free()
    bpy.data.objects.remove(o, do_unlink=True)
obj, tris = ml.make_object("DJ_Binding", part, COLL, MAT, tag_attr=ATTR)
obj["dj_stage"] = "3b"

body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
names = ("DJ_Binding", "DJ_Dress", "DJ_CollarBand")
me = {n: ml.world_mesh(bpy.data.objects[n], triangles=True) for n in names}
own, between = ml.crossings(me)
BV, BF = ml.world_mesh(body, triangles=True)
cross_body = len(BVHTree.FromPolygons(*me["DJ_Binding"], all_triangles=True).overlap(
    BVHTree.FromPolygons(BV, BF, all_triangles=True)))
info = dict(tris=tris, bindings=report, crossings_self=own, crossings_between={"%s/%s" % k: v for k, v in between.items()},
            crossings_body=cross_body, tape_mm=TAPE_T / MM, out_w_mm=OUT_W / MM, in_w_mm=IN_W / MM)
print("OUT", json.dumps(info))
REPORT.write_text(json.dumps(info, indent=1) + "\n")
if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
