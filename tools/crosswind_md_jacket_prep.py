"""Crosswind jacket, made in Marvelous Designer (2026-12-17): the pattern and the avatar.

A fork of tools/hello_owlie_md_jacket_prep.py, the shipped Hello Owlie jacket's recipe (made-before.md, "Woven tops,
jackets and coats"; the pieces file's route for jacket_shell and jacket_sleeves). Larian's coat HUM_F_CLT_Jacket_C
flattened at Crosswind's lines (projects/crosswind/reference/pack/pieces.json, v11), its own seams kept:
- cropped: the hem band's top on a plane at 126.3 cm at the front and 129.6 at the back (stations jacket_hem), a leather
  band 45 mm deep, cut to the hem's length (leather is not cut short as rib is);
- three-quarter sleeves: each ends in a straight leather cuff 45 mm deep whose lower edge is 170 mm above the wrist
  along the forearm (jacket_sleeves: end wrist + 170 to 200 mm), the sleeve gathered about 18% into it;
- a leather stand collar, 60 mm at the centre back (jacket_collar), standing clear of the suit's collar;
- under it: the Crosswind bodysuit and its stand collar (the workbench's CW_SuitTop, CW_SuitCollar).
Everything else, and every method, is the Hello Owlie prep's (its notes follow).

  tools\\bin\\blender.cmd --background reference/game/workbench/crosswind.blend --python-exit-code 1
      --python tools/crosswind_md_jacket_prep.py -- [clear=6] [lift=12]

Hello Owlie's notes:
The user, 2026-12-06: "the jacket was a major issue at the time, and I'm wondering if a MD rework of that item might work
trying"; 2026-12-07: "begin work on the MD jacket test item". The Larian-cut jacket (hello-owlie-jacket) stays until this
one passes in game.

Why this is not the 1.0.0.7 drape again (docs/drape-tools.md, "Outcome: the jacket"): that one's panels were traced from
a shape, it was draped with the arms raised and skinned arms-down, and its sleeves were one-sided. Here:
- the pattern is a real garment's: Larian's HUM_F_CLT_Jacket_C, the coat the shipped jacket is cut from (its collar is the
  one the user liked). Its UV islands are its pattern pieces (fronts, a back in two halves, one-piece sleeves, a collar
  in two halves); the pieces are taken off flat at our hem and cuff lines (`patternlib.flatten`,
  references/pattern-drafting.md §4, "an example garment's mesh, flattened"), after the coat is lifted CLEAR off the body
  and the crop top under it (the shipped jacket's 4 mm; here CLEAR);
- the body is in the game's rest pose (the coat's own, arms out about 30 degrees below level), so nothing is undone
  after the drape;
- the rib hem band and cuffs are rectangles, as rib is cut, sewn to the hem and the sleeves' ends;
- each piece is placed for MD's import LIFT further out along its normals, clear of the body (marvelous-designer.md §8).

Seams are found where pieces meet on the coat: each boundary edge's partner is the piece across it (a weld by position),
a sleeve's underarm is its own seam (the coat's UV seam inside one island). A corner goes wherever the partner changes.

Writes, under reference/game/hello-owlie/md-jacket/: avatar.obj (body from the hips up in the rest pose, the crop top,
yoke and belt over it, a neck and a head), <piece>.obj (each piece placed, its flat pattern as UVs, metres),
outlines.json (MD outlines with named corners) and seams.json; and projects/hello-owlie-jacket-md/pattern/
jacket.json + sheet.png (patternlib), measurements in the report.

  tools\\bin\\blender.cmd --background reference/game/workbench/hello-owlie.blend --python-exit-code 1
      --python tools/hello_owlie_md_jacket_prep.py -- [clear=6] [lift=12]
"""
import collections
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402
import patternlib as pl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a.split("=", 1) for a in ARGS if "=" in a)
MM = 0.001
OUT = ROOT / "reference/game/crosswind/md-jacket"
PAT = ROOT / "projects/crosswind-clothes/pattern"
OUT.mkdir(parents=True, exist_ok=True)
PAT.mkdir(parents=True, exist_ok=True)
SRC = ROOT / "reference/game/vanilla/jackets/HUM_F_CLT_Jacket_C.gltf"

CLEAR = float(OPT.get("clear", 6.0)) * MM   # the garment's least distance off the body and crop top [mine; shipped 4]
LIFT = float(OPT.get("lift", 12.0)) * MM    # placed this much further out for the import [marvelous-designer.md §8: 12+]
Z0 = -0.0068                                # HUM_F's sole: height in cm / 100 + Z0
HEM_TOP = 1.263 + Z0                        # the hem band's top at the front (stations jacket_hem front [121.5, 126.3])
HEM_BACK = 1.296 + Z0                       # ... and at the back (back [125.2, 129.6])
HEM_YF, HEM_YB = 0.10, -0.12                # where the front and back are measured, y [the torso's front and back]
HEM_N = Vector((0.0, (HEM_BACK - HEM_TOP) / (HEM_YF - HEM_YB), 1.0)).normalized()   # the hem's plane: z rises to the back
HEM_CO = Vector((0.0, HEM_YF, HEM_TOP))
BAND_H = 0.045                              # the leather hem band (jacket_hem_band depth_mm 45)
CUFF_CUT = 0.105                            # the shipped jacket's sleeve cut, from the elbow along the forearm
SLEEVE_SHORT = float(OPT.get("sleeve-short", 0.050))
CUFF_LEN, CUFF_GAP = 0.045, 0.170           # the leather cuff 45 mm deep (sleeve_cuffs), its lower edge 170 mm above the wrist
SLIT_GAP = 0.003                            # a slit's two sides this far apart where placed [mine]
CUFF_R = 0.041                              # the cuff's outside radius round the forearm bone (CUFF_R_OUT)
# The collar: the source's stand collar in rib (the user, 2026-12-07, picked it over Larian's shirt collar: "I'd like to
# go with B"), a band sewn to the coat's neckline where Larian's collar was sewn. Larian's collar islands stay in the
# weld only to mark that line.
COLLAR_H = float(OPT.get("collar-h", 60)) * MM     # [mine: 60 rose near the chin and stood off the neck (review, 2026-12-07)]
COLLAR_TOP = float(OPT.get("collar-top", 0.88))   # a stand collar's top cut shorter than its neck edge: at 0.95 it waved (drape a) [mine]
COLLAR_FRONT_H = float(OPT.get("collar-front-h", 40)) * MM   # the collar at its front corners (jacket_collar: 60 at CB, 40 at the front)     # the collar's top edge / its neck edge [mine]: it hugs the neck
COLLAR_RATIO = float(OPT.get("collar-ratio", 1.0))  # the band's length / the neckline's [mine: rib cut 5% short]
ZIP_OPEN = float(OPT.get("zip-open", 0.015))       # each front's zip edge placed this far off the centre [mine]
FRONT_DROP = float(OPT.get("front-drop", 0.035))    # the front neck's depth below the shoulder's neck point, on the coat [mine: 55 put the collar's front low on the chest; 30 left the fronts too much cloth above the bust (no dart), crumpling at the neck (drapes k, m, n, 2026-12-07)]
SLEEVE_END = float(OPT.get("sleeve-end", 0.300))   # gathered ~17% into the 250 mm cuff (jacket_sleeves: 15 to 20%)       # the sleeve's end, sewn to the cuff; 0 keeps the flattened
                                                    # sleeve's (201 mm), which blouses into the cuff as the source's
                                                    # does. 165 mm made a plain tapered tube (drape r, 2026-12-07)
SLEEVE_EASE = float(OPT.get("sleeve-ease", 0.005))  # a set-in sleeve's cap over its armhole, eased in [mine]
HEM_RATIO = float(OPT.get("hem-ratio", 1.0))       # the rib hem band's length / the hem's [mine: 0.85 stood off at the sides (review of drape n, 2026-12-07)]
COLLAR_LEAN = math.radians(float(OPT.get("collar-lean", 10)))   # placed leaning in toward the neck [mine]
# A stand collar's ends curve up toward the centre front in the flat (a mandarin collar's draft), so it stands round
# the neck there instead of rolling out: the straight band's fronts lay flat on the chest (the user, in game, 2026-12-07:
# "there is no actual collar anymore? It looks like there's a painted texture area but no physical collar flap", with a
# bomber whose rib collar stands to the zip's top). Both edges rise by COLLAR_RISE at the ends, as the square of the
# distance from the centre back [mine]
COLLAR_RISE = float(OPT.get("collar-rise", 40)) * MM   # [mine] drapes v-xc, 2026-12-07 (drape-notes.md)

# Larian's islands (sorted by size; tools/... printed in the 2026-12-07 survey): +x is the character's left (Elbow_L)
# the two back islands are one piece: a straight back's centre seam does no shaping, and it puckered at the neck
# (review, 2026-12-07); a bomber's back is cut on the fold
ISLANDS = {0: "front_l", 1: "front_r", 6: "back", 2: "back", 4: "sleeve_l", 19: "sleeve_l", 3: "sleeve_r",
           18: "sleeve_r", 17: "collar_l", 16: "collar_r"}
report = {}


# ------------------------------------------------------------------------------------------------ the coat's islands
def coat():
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(SRC))
    new = [o for o in bpy.data.objects if o not in before]
    src = next(o for o in new if o.type == "MESH" and o.name.endswith("Jacket_C_Mesh"))
    bm = bmesh.new()
    bm.from_mesh(src.data)
    bm.transform(src.matrix_world)
    for o in new:
        bpy.data.objects.remove(o)
    uv = bm.loops.layers.uv.active
    parent = {}

    def find(x):
        while parent.setdefault(x, x) != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for e in bm.edges:
        if len(e.link_faces) != 2:
            continue
        a, b = e.link_faces
        if all((next(l for l in a.loops if l.vert == v)[uv].uv - next(l for l in b.loops if l.vert == v)[uv].uv).length < 1e-5
               for v in e.verts):
            parent[find(a.index)] = find(b.index)
    isl = collections.defaultdict(list)
    bm.faces.ensure_lookup_table()
    for f in bm.faces:
        isl[find(f.index)].append(f.index)
    order = sorted(isl.values(), key=len, reverse=True)
    keep = {}
    for k, fs in enumerate(order):
        if k in ISLANDS:
            for i in fs:
                keep[i] = (k, ISLANDS[k])
    # a new mesh of the kept faces: every face corner its own vertex, then joined across each edge the coat joins with
    # matching UVs (inside an island), and across islands where two open edges lie at the same place (a seam). An
    # island's own UV seam stays open: a sleeve's underarm.
    V, F, PIECE, ISL, CORNERS = [], [], [], [], {}
    for i, (k, name) in keep.items():
        f = bm.faces[i]
        ids = []
        for l in f.loops:
            ids.append(len(V))
            V.append(l.vert.co.copy())
            CORNERS[(i, l.vert.index)] = ids[-1]
        F.append(ids)
        PIECE.append(name)
        ISL.append(k)
    # welded by position: the coat's seams join; a sleeve's underarm closes too and is cut open again below (`slit`)
    rnd = lambda q: (round(q.x, 5), round(q.y, 5), round(q.z, 5))
    first = {}
    parent2 = [first.setdefault(rnd(V[i]), i) for i in range(len(V))]
    f2 = lambda x: parent2[x]
    bm.free()
    ids = sorted({f2(i) for i in range(len(V))})
    new = {r: j for j, r in enumerate(ids)}
    V = [V[r] for r in ids]
    F = [[new[f2(i)] for i in f] for f in F]
    return V, F, PIECE, ISL


def loops_of(Fp):
    """Every open loop of a set of faces (lists of vertex indices), each as vertex indices; a vertex where open edges
    branch (a bow-tie) is reported, not walked round for ever."""
    cnt = collections.Counter()
    for f in Fp:
        for a, b in zip(f, list(f[1:]) + list(f[:1])):
            cnt[(min(a, b), max(a, b))] += 1
    nxt = {}
    for f in Fp:
        for a, b in zip(f, list(f[1:]) + list(f[:1])):
            if cnt[(min(a, b), max(a, b))] == 1:
                nxt.setdefault(a, []).append(b)
    bad = [v for v, w in nxt.items() if len(w) > 1]
    seen, loops = set(), []
    for s0 in nxt:
        if s0 in seen:
            continue
        lp, v = [], s0
        while v not in seen and v in nxt:
            seen.add(v)
            lp.append(v)
            v = nxt[v][0]
        loops.append(lp)
    return loops, bad



def relax(UV, P, F, loop, iters=3000, k_edge=1.0, k_in=0.25):
    """Pull the flat piece's outline edges to their lengths on the coat (each seam then sews equal lengths), the inside
    following as springs at their own lengths: position-based, Jacobi steps. A surface that isn't developable keeps its
    difference inside the piece, where the cloth takes it up, not in the seams. A step that would fold a triangle over
    is not taken for that triangle's corners (MD's tracer refuses a piece with a fold: "Could not recognize UV
    borderline")."""
    E = {}
    for f in F:
        for a, b in zip(f, list(f[1:]) + list(f[:1])):
            E[(min(a, b), max(a, b))] = 1
    onb = {(min(a, b), max(a, b)) for a, b in zip(loop, list(loop[1:]) + list(loop[:1]))}
    A = np.array([e[0] for e in E])
    B = np.array([e[1] for e in E])
    R = np.linalg.norm(P[A] - P[B], axis=1)
    K = np.array([k_edge if e in onb else k_in for e in E])
    T = []
    for f in F:
        T += [[f[0], f[i], f[i + 1]] for i in range(1, len(f) - 1)]
    T = np.array(T)

    def signed(U):
        u0, u1, u2 = U[T[:, 0]], U[T[:, 1]], U[T[:, 2]]
        return (u1[:, 0] - u0[:, 0]) * (u2[:, 1] - u0[:, 1]) - (u2[:, 0] - u0[:, 0]) * (u1[:, 1] - u0[:, 1])
    U = UV.copy()
    maj = np.sign(np.median(signed(U)))
    flips0 = int((np.sign(signed(U)) != maj).sum())
    cnt = np.zeros(len(U))
    np.add.at(cnt, A, 1)
    np.add.at(cnt, B, 1)
    for _ in range(iters):
        d = U[B] - U[A]
        L = np.maximum(np.linalg.norm(d, axis=1), 1e-12)
        c = (K * (L - R) / L / 2)[:, None] * d
        D = np.zeros_like(U)
        np.add.at(D, A, c)
        np.add.at(D, B, -c)
        Un = U + 1.6 * D / np.maximum(cnt, 1)[:, None]
        for _k in range(4):
            bad = (np.sign(signed(Un)) != maj) & (np.sign(signed(U)) == maj)
            if not bad.any():
                break
            vs = np.unique(T[bad].ravel())
            Un[vs] = U[vs]
        U = Un
    # the few folds left (most from the unwrap itself, at the outline): their corners to their neighbours' mean, on
    # the outline along it, a few rounds only, so the outline keeps its lengths
    nb = [set() for _ in range(len(U))]
    for a, b in E:
        nb[a].add(b)
        nb[b].add(a)
    onv = set(loop)
    pos = {v: k for k, v in enumerate(loop)}
    for _ in range(30):
        bad = np.where(np.sign(signed(U)) != maj)[0]
        if not len(bad):
            break
        for v in set(T[bad].ravel()):
            if v in onv:
                k = pos[v]
                U[v] = 0.5 * U[v] + 0.25 * (U[loop[k - 1]] + U[loop[(k + 1) % len(loop)]])
            else:
                U[v] = 0.5 * U[v] + 0.5 * U[list(nb[v])].mean(0)
    U -= U.min(0)
    lb = np.array([np.linalg.norm(U[a] - U[b]) / max(np.linalg.norm(P[a] - P[b]), 1e-12) - 1
                   for a, b in zip(loop, list(loop[1:]) + list(loop[:1]))])
    return U, lb, (flips0, int((np.sign(signed(U)) != maj).sum()))


def subdivide(Vp, Fp, loop, lab, levels=1):
    """Each face split in four (a quad about its centre, a triangle at its edges' midpoints); the outline gains each
    edge's midpoint, both halves keeping the edge's label. Larian's coat is coarse (slivers along the hems), and the
    relax folds slivers over."""
    for _ in range(levels):
        V = [np.array(v[:], float) for v in Vp]
        mid = {}

        def m(a, b):
            k = (min(a, b), max(a, b))
            if k not in mid:
                mid[k] = len(V)
                V.append((V[a] + V[b]) / 2)
            return mid[k]
        F = []
        for f in Fp:
            if len(f) != 3:                                   # a quad or a cut's n-gon: quads about its centre
                n_ = len(f)
                c = len(V)
                V.append(sum(V[i] for i in f) / n_)
                ms = [m(f[i], f[(i + 1) % n_]) for i in range(n_)]
                F += [[f[i], ms[i], c, ms[i - 1]] for i in range(n_)]
            else:
                a, b, c_ = f
                ab, bc, ca = m(a, b), m(b, c_), m(c_, a)
                F += [[a, ab, ca], [ab, b, bc], [ca, bc, c_], [ab, bc, ca]]
        nl, nlab = [], []
        for k in range(len(loop)):
            a, b = loop[k], loop[(k + 1) % len(loop)]
            nl += [a, m(a, b)]
            nlab += [lab[k], lab[k]]
        Vp = [Vector(v.tolist()) for v in V]
        Fp, loop, lab = F, nl, nlab
    return Vp, Fp, loop, lab



def orient(P, F, UV):
    """MD's tracer wants a piece's outside and its pattern the same way round: faces wound so the normal points away
    from what is under the garment, and the pattern counter-clockwise seen that way. A piece whose pattern comes out
    mirrored is mirrored back (cut face down). Returns (F, UV, what was changed)."""
    P = np.asarray(P, float)
    out, did = 0.0, []
    for f in F[::max(1, len(F) // 200)]:
        a, b, c = P[f[0]], P[f[1]], P[f[2]]
        n = np.cross(b - a, c - a)
        cen = (a + b + c) / 3
        hit = UNDER_BVH.find_nearest(Vector(cen.tolist()))
        if hit[0] is not None:
            out += float(np.dot(n, cen - np.array(hit[0][:])))
    if out < 0:
        F = [list(f)[::-1] for f in F]
        did.append("faces turned")
    T = [[f[0], f[i], f[i + 1]] for f in F for i in range(1, len(f) - 1)]
    sa = sum((UV[t[1], 0] - UV[t[0], 0]) * (UV[t[2], 1] - UV[t[0], 1]) - (UV[t[2], 0] - UV[t[0], 0]) * (UV[t[1], 1] - UV[t[0], 1])
             for t in T)
    if sa < 0:
        UV = UV.copy()
        UV[:, 0] = UV[:, 0].max() - UV[:, 0]
        did.append("pattern mirrored")
    return F, UV, did


def notch(UV, F, loop, ks, depth=.0015, max_turn=60.0):
    """A corner on a straight stretch of outline (a seam changing partner along a straight edge) pushed `depth` into
    the piece, so MD's tracer splits the line there (marvelous-designer.md §8)."""
    UV = UV.copy()
    n = len(loop)
    done = 0
    for k in ks:
        a, b, c = UV[loop[k - 1]], UV[loop[k]], UV[loop[(k + 1) % n]]
        t1, t2 = b - a, c - b
        turn = math.degrees(abs(math.atan2(t1[0] * t2[1] - t1[1] * t2[0], t1 @ t2)))
        if turn > max_turn:
            continue
        cen = np.mean([UV[j] for f in F if loop[k] in f for j in f], axis=0)
        d = cen - b
        mv = d / max(np.linalg.norm(d), 1e-12) * depth
        # the cloth just inside goes with it, fading over two rings, so no triangle folds over (a bare notch folded 9
        # on the hem band and MD refused it)
        ring1 = {j for f in F if loop[k] in f for j in f} - set(loop)
        ring2 = {j for f in F if ring1 & set(f) for j in f} - set(loop) - ring1
        UV[loop[k]] = b + mv
        for j in ring1:
            UV[j] = UV[j] + mv
        for j in ring2:
            UV[j] = UV[j] + mv * 0.5
        done += 1
    return UV, done


def fair(UV, F, loop, ks, rounds=300, lam=0.5, mu=-0.53, max_turn=4.0):
    """Each run of outline between corners `ks` smoothed (Taubin: no shrinking), its corners fixed, the cloth just inside
    moved half as far; until no point turns more than `max_turn` degrees. MD's tracer starts a new line wherever the
    outline turns sharply, so a kinked run comes in as several lines and can't be sewn one line to one (2026-12-07).
    Returns (UV, the worst turn before, after, the most a point moved in mm)."""
    U = UV.copy()
    n = len(loop)
    kset = set(ks)
    inner = [k for k in range(n) if k not in kset]
    def worst(U):
        w = 0.0
        for k in inner:
            a, b, c = U[loop[k - 1]], U[loop[k]], U[loop[(k + 1) % n]]
            t1, t2 = b - a, c - b
            w = max(w, math.degrees(abs(math.atan2(t1[0] * t2[1] - t1[1] * t2[0], t1 @ t2))))
        return w
    w0 = worst(U)
    if OPT.get("fairdbg"):
        tl = []
        for k in inner:
            a, b, c = U[loop[k - 1]], U[loop[k]], U[loop[(k + 1) % n]]
            t1, t2 = b - a, c - b
            tl.append((round(math.degrees(abs(math.atan2(t1[0] * t2[1] - t1[1] * t2[0], t1 @ t2))), 1), k,
                       min((k - c_) % n for c_ in ks), min((c_ - k) % n for c_ in ks),
                       round(1000 * float(np.linalg.norm(t1)), 1), round(1000 * float(np.linalg.norm(t2)), 1)))
        print("FAIRDBG", n, sorted(ks), sorted(tl)[-8:], flush=True)
    B0 = U[[loop[k] for k in inner]].copy()
    for r in range(rounds):
        for f in (lam, mu):
            L = np.array([(U[loop[k - 1]] + U[loop[(k + 1) % n]]) / 2 - U[loop[k]] for k in inner])
            for k, d in zip(inner, L):
                U[loop[k]] = U[loop[k]] + f * d
        if r % 10 == 9 and worst(U) < max_turn:
            break
    moved = U[[loop[k] for k in inner]] - B0
    onv = set(loop)
    nbr = {}
    for f in F:
        for j in f:
            if j not in onv:
                for i in f:
                    if i in onv:
                        nbr.setdefault(j, []).append(i)
    pos = {loop[k]: m for k, m in zip(inner, moved)}
    for j, vs in nbr.items():
        ms = [pos[i] for i in vs if i in pos]
        if ms:
            U[j] = U[j] + 0.5 * np.mean(ms, axis=0)
    return U, w0, worst(U), 1000 * float(np.linalg.norm(moved, axis=1).max() if len(moved) else 0)


def remesh(UV, P, F, loop, ks, lab, step=.004, sigma=.006, grid=.008):
    """The flattened piece cut again clean: each run between corners `ks` resampled every 1 mm, smoothed (Gaussian,
    `sigma`, ends held), resampled every `step`; the inside a fresh constrained Delaunay mesh on a `grid` of points; each
    new point's 3D place read from the old flat mesh (barycentric in the nearest old triangle). The relaxed outline
    zigzags (edges 0.2 mm beside 21 mm, turns up to 117 deg) and MD's tracer starts a new line at every sharp turn, so a
    run came in as several lines that could not be sewn one to one (2026-12-07). Returns (UV, P, F, loop, ks, lab)."""
    from mathutils import geometry as G
    from mathutils.bvhtree import BVHTree
    n = len(loop)
    ks = sorted(ks)
    T = [[f[0], f[i], f[i + 1]] for f in F for i in range(1, len(f) - 1)]
    out_uv, out_ks, out_lab = [], [], []
    for r, k0 in enumerate(ks):
        k1 = ks[(r + 1) % len(ks)]
        idx = [loop[(k0 + j) % n] for j in range(((k1 - k0) % n or n) + 1)]
        Q = UV[idx]
        seg = np.linalg.norm(np.diff(Q, axis=0), axis=1)
        cum = np.concatenate([[0], np.cumsum(seg)])
        Lr = cum[-1]
        m = max(2, int(Lr / .001))
        t = np.linspace(0, Lr, m + 1)
        R = np.stack([np.interp(t, cum, Q[:, 0]), np.interp(t, cum, Q[:, 1])], 1)
        h = int(sigma / (Lr / m))
        if h >= 1 and m > 4:
            ext = np.vstack([2 * R[0] - R[h:0:-1], R, 2 * R[-1] - R[-2:-h - 2:-1]])  # odd reflection: ends and their tangent held
            w = np.exp(-0.5 * (np.arange(-3 * h, 3 * h + 1) / h) ** 2)
            w /= w.sum()
            ext = np.vstack([np.repeat(ext[:1], 2 * h, 0), ext, np.repeat(ext[-1:], 2 * h, 0)])
            S = np.stack([np.convolve(ext[:, j], w, mode="same") for j in range(2)], 1)[3 * h:3 * h + m + 1]
            S[0], S[-1] = R[0], R[-1]
        else:
            S = R
        seg = np.linalg.norm(np.diff(S, axis=0), axis=1)
        cum = np.concatenate([[0], np.cumsum(seg)])
        ns = max(1, int(round(cum[-1] / step)))
        t = np.linspace(0, cum[-1], ns + 1)[:-1]
        out_ks.append(len(out_uv))
        for x in t:
            out_uv.append([np.interp(x, cum, S[:, 0]), np.interp(x, cum, S[:, 1])])
            out_lab.append(lab[k0])
    B = np.array(out_uv)
    nb_ = len(B)
    # inside points on a grid, at least half a grid from the outline
    lo, hi = B.min(0), B.max(0)
    gx, gy = np.meshgrid(np.arange(lo[0] + grid / 2, hi[0], grid), np.arange(lo[1] + grid / 2, hi[1], grid))
    C = np.stack([gx.ravel(), gy.ravel()], 1)
    inside = np.zeros(len(C), bool)
    for i in range(nb_):
        a, b = B[i], B[(i + 1) % nb_]
        cr = ((a[1] > C[:, 1]) != (b[1] > C[:, 1])) & (C[:, 0] < (b[0] - a[0]) * (C[:, 1] - a[1]) / (b[1] - a[1] + 1e-30) + a[0])
        inside ^= cr
    C = C[inside]
    if len(C):
        d = np.min(np.linalg.norm(C[:, None, :] - B[None, :, :], axis=2), axis=1)
        C = C[d > grid / 2]
    allp = [Vector((x, y)) for x, y in np.vstack([B, C]) if True]
    vo, eo, fo, ov, oe, of = G.delaunay_2d_cdt(allp, [(i, (i + 1) % nb_) for i in range(nb_)], [list(range(nb_))], 2, 1e-7)
    # map: the outline keeps its order
    o2n = {}
    for ni, olist in enumerate(ov):
        for oi in olist:
            o2n[oi] = ni
    assert len(vo) == len(allp), f"CDT merged or added points: {len(vo)} vs {len(allp)}"
    newF = [list(f) for f in fo]
    UVn = np.array([[v[0], v[1]] for v in vo])
    loopn = [o2n[i] for i in range(nb_)]
    # orientation as the old mesh's
    def sg(U, tri):
        u0, u1, u2 = U[tri[0]], U[tri[1]], U[tri[2]]
        return np.sign((u1[0] - u0[0]) * (u2[1] - u0[1]) - (u2[0] - u0[0]) * (u1[1] - u0[1]))
    old = np.sign(np.median([sg(UV, t_) for t_ in T]))
    newF = [f if sg(UVn, f) == old else f[::-1] for f in newF]
    bvh = BVHTree.FromPolygons([(u[0], u[1], 0.0) for u in UV], T, all_triangles=True)
    Pn = np.zeros((len(UVn), 3))
    for i, u in enumerate(UVn):
        co, _, fi, _ = bvh.find_nearest(Vector((u[0], u[1], 0.0)))
        a, b, c = T[fi]
        bw = G.barycentric_transform  # noqa: F841
        A, Bq, Cq = (Vector((UV[j][0], UV[j][1], 0.0)) for j in (a, b, c))
        v0, v1, v2 = Bq - A, Cq - A, co - A
        d00, d01, d11, d20, d21 = v0.dot(v0), v0.dot(v1), v1.dot(v1), v2.dot(v0), v2.dot(v1)
        den = d00 * d11 - d01 * d01 or 1e-30
        wv = (d11 * d20 - d01 * d21) / den
        ww = (d00 * d21 - d01 * d20) / den
        Pn[i] = (1 - wv - ww) * P[a] + wv * P[b] + ww * P[c]
    for r, k in enumerate(ks):          # corners exactly where they were
        Pn[loopn[out_ks[r]]] = P[loop[k]]
    return UVn, Pn, newF, loopn, out_ks, out_lab


def outline_len(piece, label):
    """The drafted outline's length (m) along the run of `piece` labelled `label`."""
    o = OUTL[piece]
    pts, ci = o["points"], [i for i, q in enumerate(o["points"]) if q[2] == 0]
    r = o["runs"].index(label)
    a, b = ci[r], ci[(r + 1) % len(ci)]
    idx = list(range(a, b + 1)) if b > a else list(range(a, len(pts))) + list(range(0, b + 1))
    return sum(math.dist(pts[i][:2], pts[j][:2]) for i, j in zip(idx, idx[1:])) / 1000


def bump(w, h, n=200):
    """Half a cosine bump, width w and height h: points from (0, 0) up to (w, h)."""
    x = np.linspace(0, w, n)
    return np.stack([x, h * (1 - np.cos(math.pi * x / w)) / 2], 1)


def plen(Q):
    return float(np.linalg.norm(np.diff(Q, axis=0), axis=1).sum())


def tps(src, dst):
    """A thin-plate-spline map of 2D points src -> dst."""
    n = len(src)
    d = np.linalg.norm(src[:, None] - src[None], axis=2)
    K = np.where(d > 0, d * d * np.log(d + 1e-30), 0)
    Pm = np.hstack([np.ones((n, 1)), src])
    A = np.zeros((n + 3, n + 3))
    A[:n, :n], A[:n, n:], A[n:, :n] = K + 1e-9 * np.eye(n), Pm, Pm.T
    sol = np.linalg.solve(A, np.vstack([dst, np.zeros((3, 2))]))

    def f(X):
        dd = np.linalg.norm(X[:, None] - src[None], axis=2)
        KK = np.where(dd > 0, dd * dd * np.log(dd + 1e-30), 0)
        return KK @ sol[:n] + np.hstack([np.ones((len(X), 1)), X]) @ sol[n:]
    return f


def at_frac(q, f):
    """The point a fraction f of the way along polyline q."""
    seg = np.linalg.norm(np.diff(q, axis=0), axis=1)
    cum = np.concatenate([[0], np.cumsum(seg)])
    return [np.interp(f * cum[-1], cum, q[:, 0]), np.interp(f * cum[-1], cum, q[:, 1])]


def recut(UV, P, F, runs, step=.004, grid=.008, warp=None):
    """A flat piece cut again from new runs [(label, polyline)] (in the old outline's order, each from its corner to the
    next): each run resampled every `step`, a constrained Delaunay mesh inside on a `grid`, each point's 3D place from
    the old flat piece (UV, P, F): through `warp` (new UV -> old UV) if given, then the old triangle nearest, its affine
    map carried on past its edge (new cloth beyond the old outline floats on the old surface's tangent). Returns (UV, P,
    F, loop, corner indices, labels)."""
    from mathutils import geometry as G
    B, out_ks, out_lab = [], [], []
    for l, q in runs:
        seg = np.linalg.norm(np.diff(q, axis=0), axis=1)
        cum = np.concatenate([[0], np.cumsum(seg)])
        ns = max(1, int(round(cum[-1] / step)))
        out_ks.append(len(B))
        for x in np.linspace(0, cum[-1], ns + 1)[:-1]:
            B.append([np.interp(x, cum, q[:, 0]), np.interp(x, cum, q[:, 1])])
            out_lab.append(l)
    B = np.array(B)
    nb_ = len(B)
    lo2, hi2 = B.min(0), B.max(0)
    gx, gy = np.meshgrid(np.arange(lo2[0] + grid / 2, hi2[0], grid), np.arange(lo2[1] + grid / 2, hi2[1], grid))
    C = np.stack([gx.ravel(), gy.ravel()], 1)
    inside = np.zeros(len(C), bool)
    for i in range(nb_):
        a, b = B[i], B[(i + 1) % nb_]
        inside ^= ((a[1] > C[:, 1]) != (b[1] > C[:, 1])) & (C[:, 0] < (b[0] - a[0]) * (C[:, 1] - a[1]) / (b[1] - a[1] + 1e-30) + a[0])
    C = C[inside]
    if len(C):
        C = C[np.min(np.linalg.norm(C[:, None, :] - B[None, :, :], axis=2), axis=1) > grid / 2]
    allp = [Vector((x, y)) for x, y in np.vstack([B, C])]
    vo, eo, fo, ov, oe, of = G.delaunay_2d_cdt(allp, [(i, (i + 1) % nb_) for i in range(nb_)], [list(range(nb_))], 2, 1e-7)
    assert len(vo) == len(allp), "CDT merged or added points"
    o2n = {oi: ni for ni, ol in enumerate(ov) for oi in ol}
    UVn = np.array([[v[0], v[1]] for v in vo])
    loopn = [o2n[i] for i in range(nb_)]
    T = [[f[0], f[i], f[i + 1]] for f in F for i in range(1, len(f) - 1)]
    sg = lambda U, t: np.sign((U[t[1]][0] - U[t[0]][0]) * (U[t[2]][1] - U[t[0]][1]) - (U[t[2]][0] - U[t[0]][0]) * (U[t[1]][1] - U[t[0]][1]))
    old = np.sign(np.median([sg(UV, t_) for t_ in T]))
    newF = [list(f) if sg(UVn, f) == old else list(f)[::-1] for f in fo]
    Pn = to3d(UV, P, T, warp(UVn) if warp else UVn)
    pushed = 0
    for i in range(len(Pn)):                                      # nothing placed nearer the body than CLEAR
        loc, nrm, _, d = UNDER_BVH.find_nearest(Vector(Pn[i].tolist()))
        if loc is None:
            continue
        sd = (Vector(Pn[i].tolist()) - loc).dot(nrm)
        if sd < CLEAR:
            Pn[i] = np.array((loc + nrm * CLEAR)[:])
            pushed += 1
    print(f"RECUT {len(Pn)} points, {pushed} pushed out to CLEAR", flush=True)
    return UVn, Pn, newF, loopn, out_ks, out_lab


def draft_front(name, UV, P, F, loop, ks, lab, step=.004, grid=.008):
    """The front cut as a zip bomber's: Larian's front is cut in a deep V for lapels (its collar seam 208 mm, down to the
    bust) and stops 43-51 mm short of the centre front, so it could never close; the rib collar sewn there fell open like
    a lapel (2026-12-07; the source's collar stands round the neck, zipped to the top when closed). New front edge: the
    old one moved out to the centre front (by the old edge's mean distance from it on the coat), straight from the hem
    (the hem run carried on to it) up to the neck, FRONT_DROP below the shoulder's neck point on the coat; the neckline a
    quadratic from the neck point down into it. Returns (UV, P, F, loop, ks, lab) as `remesh`."""
    n = len(loop)
    ks = sorted(ks)
    T = [[f[0], f[i], f[i + 1]] for f in F for i in range(1, len(f) - 1)]
    runs_old = []
    for r, k0 in enumerate(ks):
        k1 = ks[(r + 1) % len(ks)]
        runs_old.append([lab[k0], UV[[loop[(k0 + j) % n] for j in range(((k1 - k0) % n or n) + 1)]]])
    labs = [l for l, _ in runs_old]
    R = len(runs_old)
    ic = next(i for i, l in enumerate(labs) if l.startswith("collar"))
    iv, ih = labs.index("free"), labs.index("hem_band")
    fwd = (ic + 1) % R == iv and (iv + 1) % R == ih              # collar -> free -> hem in loop order
    assert fwd or ((ih + 1) % R == iv and (iv + 1) % R == ic), labs
    qc, qv, qh = (runs_old[i][1] if fwd else runs_old[i][1][::-1] for i in (ic, iv, ih))   # each as collar -> free -> hem
    Np, Hc, Sd = qc[0], qv[-1], qh[-1]                          # neck point, old hem corner, hem's side end
    d_ = np.linalg.norm(qv - Hc, axis=1)
    low = qv[d_ <= 0.6 * d_.max()]
    m_ = low.mean(0)
    _, _, vt = np.linalg.svd(low - m_)
    dirv = vt[0] * (1 if vt[0][1] > 0 else -1)                  # up the piece (+v)
    nperp = np.array([-dirv[1], dirv[0]])
    if (Np - m_) @ nperp > 0:
        nperp = -nperp                                           # away from the neck point: toward the centre front
    EXT = float(np.mean(np.abs(to3d(UV, P, T, low)[:, 0])))
    m2 = m_ + nperp * EXT
    # the hem carried on: its direction at the old corner, to the new edge
    hq = qh[np.argmin(np.abs(np.linalg.norm(qh - Hc, axis=1) - 0.02))]
    dh = (Hc - hq) / np.linalg.norm(Hc - hq)
    M = np.array([dh, -dirv]).T
    sl_, tl_ = np.linalg.solve(M, m2 - Hc)
    Hcf = Hc + dh * sl_
    # the neck point on the new edge: FRONT_DROP below the shoulder's neck point on the coat (secant on t)
    zN = float(to3d(UV, P, T, np.array([Np]))[0][2])
    zt = zN - FRONT_DROP
    def z_at(t):
        return float(to3d(UV, P, T, np.array([m2 + dirv * t]))[0][2])
    t0, t1 = 0.0, 0.1
    for _ in range(12):
        f0, f1 = z_at(t0) - zt, z_at(t1) - zt
        if abs(f1) < 1e-4 or f1 == f0:
            break
        t0, t1 = t1, t1 - f1 * (t1 - t0) / (f1 - f0)
    Fp = m2 + dirv * t1
    ctrl = np.array([Np[0], Fp[1]])
    tt = np.linspace(0, 1, 60)[:, None]
    neck = (1 - tt) ** 2 * Np + 2 * (1 - tt) * tt * ctrl + tt ** 2 * Fp          # neck point -> centre front
    edge = np.stack([Fp + (Hcf - Fp) * t for t in np.linspace(0, 1, 60)])      # centre front neck -> hem
    hem = np.vstack([[Hcf], qh])                                                 # new hem corner -> the side
    new = {ic: neck, iv: edge, ih: hem}
    for i, q in new.items():
        runs_old[i][1] = q if fwd else q[::-1]
    UVn, Pn, newF, loopn, out_ks, out_lab = recut(UV, P, F, [(l, q) for l, q in runs_old], step, grid)
    for r, k in enumerate(ks):                                    # the corners that did not move keep the coat's points
        if np.linalg.norm(runs_old[r][1][0] - UV[loop[k]]) < 1e-9:
            Pn[loopn[out_ks[r]]] = P[loop[k]]
    xyz = lambda q: [round(1000 * float(x), 1) for x in to3d(UV, P, T, np.array([q]))[0]]
    report.setdefault("front_draft", {})[name] = dict(
        old_neck_mm=round(1000 * plen(qc), 1), new_neck_mm=round(1000 * plen(neck), 1),
        old_edge_mm=round(1000 * plen(qv), 1), new_edge_mm=round(1000 * plen(edge), 1),
        added_width_mm=round(1000 * EXT, 1), drop_mm=1000 * FRONT_DROP,
        neck_xyz=xyz(Np), cf_neck_xyz=xyz(Fp), cf_hem_xyz=xyz(Hcf), old_hem_xyz=xyz(Hc))
    print("FRONT", name, json.dumps(report["front_draft"][name]), flush=True)
    # the bands are sewn to the new neckline and hem: hand their 3D edges on
    for key, i in (("collar", ic), ("hem_band", ih)):
        k0 = out_ks[i]
        k1 = out_ks[(i + 1) % len(out_ks)] or len(loopn)
        NECKLINE.setdefault(key, {})[name] = [(j, Pn[loopn[j]].copy(), Pn[loopn[(j + 1) % len(loopn)]].copy())
                                              for j in range(k0, k1)]
    return UVn, Pn, newF, loopn, out_ks, out_lab


def neck_curve(name, UV, P, loop, ks, lab):
    """The front neckline redrawn in the flat as a pattern maker draws it: one cubic curve from the shoulder's neck point
    to the centre front, square to the shoulder seam at one end and to the centre front at the other, as long as the
    neckline is on the coat. Flattened as it was built, the high crew neck (FRONT_DROP 30 mm) came out an S-bend that
    doubled back, and MD's tracer cut it into five lines that sewed 53-58% of it to the collar (2026-12-07). Moves the
    neck run's outline points only; `remesh` re-cuts the piece inside it."""
    n = len(loop)
    ks = sorted(ks)
    r = next(i for i, k in enumerate(ks) if lab[k].startswith("collar"))
    k0, k1 = ks[r], ks[(r + 1) % len(ks)]
    run = [(k0 + j) % n for j in range(((k1 - k0) % n) + 1)]
    prev_lab, next_lab = lab[ks[r - 1]], lab[k1]

    def run_dir(kk, at_start):
        """The unit direction of the neighbouring run leaving the neck run's end, a few points along."""
        j = [(kk + s) % n for s in (range(0, 6) if at_start else range(0, -6, -1))]
        d = UV[loop[j[-1]]] - UV[loop[j[0]]]
        return d / max(np.linalg.norm(d), 1e-12)
    a, b = UV[loop[run[0]]].copy(), UV[loop[run[-1]]].copy()
    da = run_dir(run[0], False)            # the run before the neck, back from its start
    db = run_dir(run[-1], True)            # the run after the neck, on from its end
    chord = b - a

    def square(d, toward):
        t = np.array([-d[1], d[0]])
        return t if t @ toward > 0 else -t
    ta, tb = square(da, chord), square(db, -chord)
    L3 = sum(float(np.linalg.norm(P[loop[run[i + 1]]] - P[loop[run[i]]])) for i in range(len(run) - 1))

    def curve(h):
        t = np.linspace(0, 1, 400)[:, None]
        c0, c1, c2, c3 = a, a + ta * h, b + tb * h, b
        return (1 - t) ** 3 * c0 + 3 * (1 - t) ** 2 * t * c1 + 3 * (1 - t) * t ** 2 * c2 + t ** 3 * c3
    lo, hi = 0.05 * np.linalg.norm(chord), 1.2 * np.linalg.norm(chord)
    for _ in range(50):
        h = (lo + hi) / 2
        lo, hi = (h, hi) if plen(curve(h)) < L3 else (lo, h)
    C = curve((lo + hi) / 2)
    old = UV[[loop[k] for k in run]]
    UV = UV.copy()
    cum_old = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(old, axis=0), axis=1))])
    for k, f in zip(run[1:-1], cum_old[1:-1] / cum_old[-1]):
        UV[loop[k]] = at_frac(C, f)
    report.setdefault("neck_curve", {})[name] = dict(
        neck_on_coat_mm=round(1000 * L3, 1), old_flat_mm=round(1000 * cum_old[-1], 1), new_flat_mm=round(1000 * plen(C), 1),
        ends=[prev_lab, next_lab])
    print("NECK", name, json.dumps(report["neck_curve"][name]), flush=True)
    return UV


def draft_sleeve(name, UV, P, F, loop, ks, lab, step=.004, grid=.008):
    """A set-in sleeve drafted, not flattened: the cap two half cosine bumps whose lengths are the bodice's back and
    front armholes plus EASE (shared as they are), the width at the underarm and the end width and the underarm seam's
    length the flattened sleeve's. Placed on the coat's sleeve: each point taken to the flattened sleeve by a thin-plate
    map through the two outlines' runs, then to the coat. The flattened sleeve's cap came out 38 mm shorter than the
    armhole (2026-12-07). Returns (UV, P, F, loop, ks, lab) as `remesh`."""
    from mathutils import geometry as G
    side = name[-1]
    n = len(loop)
    ks = sorted(ks)
    runs_old = []                                              # (label, old outline points) in loop order
    for r, k0 in enumerate(ks):
        k1 = ks[(r + 1) % len(ks)]
        runs_old.append((lab[k0], UV[[loop[(k0 + j) % n] for j in range(((k1 - k0) % n or n) + 1)]]))
    labs = [l for l, _ in runs_old]
    oldlen = {l: plen(q) for l, q in runs_old if l != "self"}
    selfs = [plen(q) for l, q in runs_old if l == "self"]
    AB, AF = outline_len("back", name), outline_len(f"front_{side}", name)
    iA = next(i for i, (l, _) in enumerate(runs_old) if l.startswith("back"))
    iF = next(i for i, (l, _) in enumerate(runs_old) if l.startswith("front"))
    lb_, lf_ = runs_old[iA][1], runs_old[iF][1]
    # the underarm corners: the back run's end away from the front run, the front run's away from the back
    if np.linalg.norm(lb_[-1] - lf_[0]) < np.linalg.norm(lb_[0] - lf_[-1]):
        uA, uB = lb_[0], lf_[-1]
    else:
        uA, uB = lb_[-1], lf_[0]
    W = float(np.linalg.norm(uA - uB))
    Ww = SLEEVE_END if SLEEVE_END > 0 else oldlen["free"]
    Lu = float(np.mean(selfs))
    tot = AB + AF + SLEEVE_EASE
    tb, tf = AB + SLEEVE_EASE * AB / (AB + AF), AF + SLEEVE_EASE * AF / (AB + AF)

    def half_w(target, h):
        lo, hi = 1e-4, target
        for _ in range(60):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if plen(bump(m, h)) < target else (lo, m)
        return (lo + hi) / 2
    lo, hi = 0.0, tot
    for _ in range(60):
        h = (lo + hi) / 2
        lo, hi = (h, hi) if half_w(tb, h) + half_w(tf, h) > W else (lo, h)
    CH = (lo + hi) / 2
    xb, xf = half_w(tb, CH), half_w(tf, CH)
    Wd = xb + xf
    back = bump(xb, CH)                                        # A (0,0) -> apex (xb, CH)
    front = (bump(xf, CH) * [-1, 1] + [Wd, 0])[::-1]          # apex -> B (Wd, 0)
    A_, B_ = np.array([0.0, 0.0]), np.array([Wd, 0.0])
    Wb, Wa = np.array([(Wd + Ww) / 2, -math.sqrt(max(Lu ** 2 - ((Wd - Ww) / 2) ** 2, 1e-6))]), None
    Wa = np.array([(Wd - Ww) / 2, Wb[1]])
    line = lambda a, b: np.stack([a + (b - a) * t for t in np.linspace(0, 1, 50)])
    canon = [("back", back), ("front", front), ("selfB", line(B_, Wb)), ("free", line(Wb, Wa)), ("selfA", line(Wa, A_))]
    # the same cyclic order of labels as the old outline, forwards or backwards
    key = lambda l: "back" if l.startswith("back") else "front" if l.startswith("front") else l
    seq_old = [key(l) for l in labs]
    names_c = [c for c, _ in canon]
    def lab_of(c):
        return "self" if c.startswith("self") else c
    order = None
    for rev in (False, True):
        cc = [(c, q) for c, q in canon] if not rev else [(c, q[::-1]) for c, q in canon[::-1]]
        for sft in range(5):
            cand = cc[sft:] + cc[:sft]
            if [lab_of(c) for c, _ in cand] == seq_old:
                order = cand
                break
        if order:
            break
    assert order, (seq_old, names_c)
    def area(Q):
        return 0.5 * float(np.sum(Q[:, 0] * np.roll(Q[:, 1], -1) - np.roll(Q[:, 0], -1) * Q[:, 1]))
    old_ring = np.vstack([q[:-1] for _, q in runs_old])
    new_ring = np.vstack([q[:-1] for _, q in order])
    if np.sign(area(old_ring)) != np.sign(area(new_ring)):
        order = [(c, q * [-1, 1]) for c, q in order]
    src, dst = [], []
    for (c, q), (l, qo) in zip(order, runs_old):                # the warp: each run's points by arc fraction
        for f in np.linspace(0, 1, 24)[:-1]:
            src.append(at_frac(q, f))
            dst.append(at_frac(qo, f))
    warp = tps(np.array(src), np.array(dst))
    UVn, Pn, newF, loopn, out_ks, out_lab = recut(UV, P, F, [(l, q) for (c, q), (l, _) in zip(order, runs_old)],
                                                  step, grid, warp)
    for r, k in enumerate(ks):
        Pn[loopn[out_ks[r]]] = P[loop[k]]
    report.setdefault("sleeve_draft", {})[name] = dict(
        armhole_back_mm=round(1000 * AB, 1), armhole_front_mm=round(1000 * AF, 1), ease_mm=round(1000 * SLEEVE_EASE, 1),
        cap_height_mm=round(1000 * CH, 1), width_mm=round(1000 * Wd, 1), old_width_mm=round(1000 * W, 1),
        end_mm=round(1000 * Ww, 1), underarm_mm=round(1000 * Lu, 1), old_cap_mm=round(1000 * (oldlen[labs[iA]] + oldlen[labs[iF]]), 1))
    print("SLEEVE", name, json.dumps(report["sleeve_draft"][name]), flush=True)
    return UVn, Pn, newF, loopn, out_ks, out_lab


def to3d(UV, P, T, Q):
    """Points Q in a flat piece's UV to the coat: barycentric in the nearest old triangle."""
    bvh = BVHTree.FromPolygons([(u[0], u[1], 0.0) for u in UV], T, all_triangles=True)
    out = np.zeros((len(Q), 3))
    for i, u in enumerate(Q):
        co, _, fi, _ = bvh.find_nearest(Vector((u[0], u[1], 0.0)))
        a, b, c = T[fi]
        A, Bq, Cq = (Vector((UV[j][0], UV[j][1], 0.0)) for j in (a, b, c))
        v0, v1, v2 = Bq - A, Cq - A, Vector((u[0], u[1], 0.0)) - A     # the point itself: past the edge, carried on
        d00, d01, d11, d20, d21 = v0.dot(v0), v0.dot(v1), v1.dot(v1), v2.dot(v0), v2.dot(v1)
        den = d00 * d11 - d01 * d01 or 1e-30
        wv, ww = (d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den
        out[i] = (1 - wv - ww) * P[a] + wv * P[b] + ww * P[c]
    return out


def unfold(UV, F, loop, rounds=60):
    """Folded-over triangles inside a piece: their inside corners to their neighbours' mean until none is left (the
    outline is not moved). Returns (UV, folds before, folds after)."""
    T = np.array([[f[0], f[i], f[i + 1]] for f in F for i in range(1, len(f) - 1)])
    nb = {}
    for f in F:
        for a, b in zip(f, list(f[1:]) + list(f[:1])):
            nb.setdefault(a, set()).add(b)
            nb.setdefault(b, set()).add(a)
    onv = set(loop)

    def sg(U):
        u0, u1, u2 = U[T[:, 0]], U[T[:, 1]], U[T[:, 2]]
        return np.sign((u1[:, 0] - u0[:, 0]) * (u2[:, 1] - u0[:, 1]) - (u2[:, 0] - u0[:, 0]) * (u1[:, 1] - u0[:, 1]))
    U = UV.copy()
    maj = np.sign(np.median(sg(U)))
    n0 = int((sg(U) != maj).sum())
    for _ in range(rounds):
        bad = np.where(sg(U) != maj)[0]
        if not len(bad):
            break
        for v in set(T[bad].ravel()) - onv:
            U[v] = U[list(nb[v])].mean(0)
    return U, n0, int((sg(U) != maj).sum())



def mirror_outl(pts, names_, runs):
    """An outline (points [x, y, type], corner names, runs) mirrored across x, still counter-clockwise from its first
    corner: what `orient` did to a generated piece's UVs, done to its outline."""
    W = max(q[0] for q in pts)
    new = [pts[0]] + pts[1:][::-1]
    new = [[W - q[0], q[1], q[2]] for q in new]
    nn = [names_[0]] + names_[1:][::-1]
    old = {n: i for i, n in enumerate(names_)}
    rr = [runs[old[nn[(i + 1) % len(nn)]]] for i in range(len(nn))]
    return new, nn, rr


# ------------------------------------------------------------------------------------------------ body and avatar
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
rig = body.find_armature() or next(o for o in bpy.data.objects if o.type == "ARMATURE")
UNDER = ["HUM_F_NKD_Body_A_Mesh", "CW_SuitTop", "CW_SuitCollar"]


def world_mesh(o):
    dg = bpy.context.evaluated_depsgraph_get()
    oe = o.evaluated_get(dg)
    me = oe.to_mesh()
    V = [oe.matrix_world @ v.co for v in me.vertices]
    F = [list(p.vertices) for p in me.polygons]
    oe.to_mesh_clear()
    return V, F


UV_, UF_ = [], []
for n in UNDER:
    V, F = world_mesh(bpy.data.objects[n])
    b = len(UV_)
    UV_ += V
    UF_ += [[i + b for i in f] for f in F]
UNDER_BVH = BVHTree.FromPolygons(UV_, UF_)


def write_obj(path, V, F, UV=None, name="piece"):
    """V in Blender metres -> MD's frame (x, z, y); the swap mirrors, so faces are reversed (tools/kunoichi_md_top.py)."""
    lines = [f"o {name}", f"g {name}"]
    lines += [f"v {p[0]:.6f} {p[2]:.6f} {p[1]:.6f}" for p in V]
    if UV is not None:
        lines += [f"vt {u:.6f} {v:.6f}" for u, v in UV]
        lines += ["f " + " ".join(f"{i + 1}/{i + 1}" for i in f[::-1]) for f in F]
    else:
        lines += ["f " + " ".join(str(i + 1) for i in f[::-1]) for f in F]
    path.write_text("\n".join(lines) + "\n")


def avatar():
    """The body from the hips up as it is (the game's rest pose), the crop top, yoke and belt over it, the neck field and
    a closed head (marvelous-designer.md §8: a strap or collar needs them)."""
    V, F = [], []
    bV, bF = world_mesh(body)
    idx = {}
    for f in bF:
        if sum(bV[i].z for i in f) / len(f) < 0.85:
            continue
        g = []
        for i in f:
            if i not in idx:
                idx[i] = len(V)
                V.append(tuple(bV[i]))
            g.append(idx[i])
        F.append(g)
    for n in UNDER[1:]:
        oV, oF = world_mesh(bpy.data.objects[n])
        b = len(V)
        V += [tuple(p) for p in oV]
        F += [[i + b for i in f] for f in oF]
    NF = ml.NeckField(ROOT / "reference/game/workbench/build-sock-hop-scarf/neck.npz")
    zs = [z for z in NF.Z if 1.50 <= z <= 1.68]
    n, base = 72, len(V)
    for z in zs:
        for k in range(n):
            a = 360 * k / n
            V.append(tuple(NF.point(z, a, NF.rad_at(z, a))))
    for i in range(len(zs) - 1):
        for k in range(n):
            a, b = base + i * n + k, base + i * n + (k + 1) % n
            F.append([a, a + n, b + n, b])
    z_top, cyt = zs[-1], NF.cy_at(zs[-1])
    c = Vector((0, cyt + .012, z_top + .085))
    rx, ry, rz, nu, nv = .075, .095, .11, 36, 18
    hb = len(V)
    for j in range(1, nv):
        t = math.pi * j / nv
        for k in range(nu):
            a = 2 * math.pi * k / nu
            V.append((c.x + rx * math.sin(t) * math.sin(a), c.y + ry * math.sin(t) * math.cos(a), c.z + rz * math.cos(t)))
    top, bot = len(V), len(V) + 1
    V += [(c.x, c.y, c.z + rz), (c.x, c.y, c.z - rz)]
    for j in range(nv - 2):
        for k in range(nu):
            a, b = hb + j * nu + k, hb + j * nu + (k + 1) % nu
            F.append([a, b, b + nu, a + nu])
    for k in range(nu):
        F.append([top, hb + (k + 1) % nu, hb + k])
        F.append([bot, hb + (nv - 2) * nu + k, hb + (nv - 2) * nu + (k + 1) % nu])
    write_obj(OUT / "avatar.obj", V, F, name="avatar")
    report["avatar"] = dict(vertices=len(V), faces=len(F))


avatar()

# ------------------------------------------------------------------------------------------------ cut, lift, split
V, F, PIECE, ISL = coat()
bm = bmesh.new()
vs = [bm.verts.new(p) for p in V]
pc = bm.faces.layers.int.new("piece")
il = bm.faces.layers.int.new("island")
NAMES = sorted(set(PIECE))
for f, nme, k in zip(F, PIECE, ISL):
    try:
        ff = bm.faces.new([vs[i] for i in f])
    except ValueError:
        continue
    ff[pc] = NAMES.index(nme)
    ff[il] = k
bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts if not v.link_faces], dist=1e-9)
bm.verts.ensure_lookup_table()

ARMS = {}
for side, sgn in (("l", 1), ("r", -1)):
    e_ = rig.matrix_world @ rig.data.bones[f"Elbow_{side.upper()}"].head_local
    w_ = rig.matrix_world @ rig.data.bones[f"Wrist_{side.upper()}"].head_local
    ax_ = (w_ - e_).normalized()
    ARMS[side] = (sgn, e_, ax_, (w_ - e_).length)


def cut(bm, co, no, keep_side, test):
    """Cut the faces passing `test` by a plane and drop the part on the far side of `keep_side` (+1 keeps the normal's
    side)."""
    sel = [f for f in bm.faces if test(f)]
    vset = {v for f in sel for v in f.verts}
    g = list(vset) + list({e for f in sel for e in f.edges}) + sel
    bmesh.ops.bisect_plane(bm, geom=g, plane_co=co, plane_no=no, dist=1e-6)
    gone = [f for f in bm.faces if test(f) and (f.calc_center_median() - co).dot(no) * keep_side < 0]
    bmesh.ops.delete(bm, geom=gone, context="FACES")


body_ids = {NAMES.index(n) for n in ("front_l", "front_r", "back")}
# the hem band's place: the coat's body between HEM_TOP - BAND_H and HEM_TOP becomes the band
cut(bm, HEM_CO - Vector((0, 0, BAND_H)), HEM_N, 1, lambda f: f[pc] in body_ids)
bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + [f for f in bm.faces if f[pc] in body_ids],
                       plane_co=HEM_CO, plane_no=HEM_N, dist=1e-6)
NAMES.append("hem_band")
for f in bm.faces:
    if f[pc] in body_ids and (f.calc_center_median() - HEM_CO).dot(HEM_N) < 0:
        f[pc] = NAMES.index("hem_band")
TIP = {}
for side, (sgn, e_, ax_, fore) in ARMS.items():
    sid = NAMES.index(f"sleeve_{side}")
    t1 = fore - CUFF_GAP - CUFF_LEN
    TIP[side] = t1
    # the sleeve cut SLEEVE_SHORT above the cuff's top: draped free in leather (drape d, no cuffs) its end settled
    # 51-79 mm below the planned cut, so the pattern is shortened to hang to the cuff [mine, from that drape]
    cut(bm, e_ + ax_ * (t1 - SLEEVE_SHORT), ax_, -1, lambda f: f[pc] == sid)
report["sleeve_cut_mm_from_elbow"] = {s: round(1000 * t, 1) for s, t in TIP.items()}

# the lift: every vertex at least CLEAR off what is under it, the move spread over its neighbours (a lift moves cloth,
# not a dent) [mine: 6 rounds]
bm.verts.ensure_lookup_table()
bm.normal_update()
P0 = np.array([v.co[:] for v in bm.verts])
need = np.zeros(len(P0))
NRM = np.array([v.normal[:] for v in bm.verts])
inside = 0
for v in bm.verts:
    hit = UNDER_BVH.find_nearest(v.co)
    if hit[0] is None:
        continue
    loc, nrm, _, d = hit
    sgn_ = 1 if (v.co - loc).dot(nrm) >= 0 else -1
    if sgn_ < 0:
        inside += 1
    need[v.index] = max(0.0, CLEAR - sgn_ * d)
report["coat_vertices_under_clear"] = dict(count=int((need > 0).sum()), inside=inside,
                                           max_mm=round(1000 * float(need.max()), 1))
nb = [[e.other_vert(v).index for e in v.link_edges] for v in bm.verts]
mv = need.copy()
for _ in range(6):
    mv = np.maximum(need, np.array([0.5 * mv[i] + 0.5 * (mv[nb[i]].mean() if nb[i] else 0) for i in range(len(mv))]))
for v in bm.verts:
    v.co += Vector(NRM[v.index] * mv[v.index])
report["lift_mm"] = dict(p50=round(1000 * float(np.median(mv)), 1), p95=round(1000 * float(np.percentile(mv, 95)), 1),
                         max=round(1000 * float(mv.max()), 1))
bm.normal_update()

# each sleeve, a tube now, cut open along its underarm: the path of edges from the armhole's lowest point (where
# front and back armholes meet) to the cut at the forearm, along the underside (each edge's length, more where it is
# high on the arm)
import heapq
for side, (sgn, e_, ax_, fore) in ARMS.items():
    sid = NAMES.index(f"sleeve_{side}")
    fs = {f for f in bm.faces if f[pc] == sid}
    sv = {v for f in fs for v in f.verts}
    seam_v = [v for v in sv if any(f[pc] != sid for f in v.link_faces)]
    tip_v = [v for v in sv if all(f[pc] == sid for f in v.link_faces) and any(len([f for f in e.link_faces if f in fs]) == 1 for e in v.link_edges)]
    up = Vector((0, 0, 1)) - ax_ * ax_.z
    up.normalize()
    meet = [v for v in seam_v if {NAMES[f[pc]] for f in v.link_faces} >= {f"front_{side}", "back"}]
    start = min(meet, key=lambda v: v.co.dot(up))       # where front and back armholes meet: the side seam's top
    goal = set(tip_v)
    dist, prev, hq = {start: 0.0}, {}, [(0.0, start.index, start)]
    lo = min(v.co.dot(up) for v in sv)
    while hq:
        d, _, v = heapq.heappop(hq)
        if v in goal:
            end = v
            break
        if d > dist[v]:
            continue
        for e in v.link_edges:
            w = e.other_vert(v)
            if w not in sv or w in seam_v and w is not start:
                continue
            nd = d + e.calc_length() * (1 + 40 * max(0.0, (w.co.dot(up) - lo)))
            if nd < dist.get(w, 1e9):
                dist[w], prev[w] = nd, v
                heapq.heappush(hq, (nd, w.index, w))
    path, v = [end], end
    while v is not start:
        v = prev[v]
        path.append(v)
    es = [next(e for e in a.link_edges if e.other_vert(a) is b) for a, b in zip(path, path[1:])]
    bmesh.ops.split_edges(bm, edges=es)
    report.setdefault("underarm_slit", {})[side] = dict(edges=len(es), length_mm=round(1000 * sum(e.calc_length() for e in es), 1))
bm.verts.ensure_lookup_table()
bm.verts.index_update()
pieces = {}
for pid, name in enumerate(NAMES):
    fs = [f for f in bm.faces if f[pc] == pid]
    if fs:
        pieces[name] = fs


def boundary_labels(name):
    """The piece's own faces as a disc: (V, F, loop as vertex indices, the partner of each loop edge: another piece's
    name, 'self' (the piece meets itself: a sleeve's underarm) or 'free')."""
    fs = pieces[name]
    vid, Vp = {}, []
    Fp = []
    for f in fs:
        ids = []
        for v in f.verts:
            if v.index not in vid:
                vid[v.index] = len(Vp)
                Vp.append(v.co.copy())
            ids.append(vid[v.index])
        Fp.append(ids)
    back = {j: i for i, j in vid.items()}
    # a pinch (the underarm slit's end at the armhole): the faces round it fall into fans; each fan after the first
    # gets its own copy of the vertex
    for v in loops_of(Fp)[1]:
        fan = [k for k, f in enumerate(Fp) if v in f]
        grp = {k: k for k in fan}

        def g(x):
            while grp[x] != x:
                x = grp[x]
            return x
        for a in fan:
            for b in fan:
                if a < b:
                    ea = {frozenset(e) for e in zip(Fp[a], Fp[a][1:] + Fp[a][:1]) if v in e}
                    eb = {frozenset(e) for e in zip(Fp[b], Fp[b][1:] + Fp[b][:1]) if v in e}
                    if ea & eb:
                        grp[g(a)] = g(b)
        roots = sorted({g(k) for k in fan})
        for r in roots[1:]:
            nv = len(Vp)
            Vp.append(Vp[v].copy())
            back[nv] = back[v]
            for k in fan:
                if g(k) == r:
                    Fp[k] = [nv if i == v else i for i in Fp[k]]
    lps, bad = loops_of(Fp)
    print(f"LOOPS {name}: {[len(l) for l in lps]} bow-ties {len(bad)}", flush=True)
    loop = max(lps, key=len)
    fset = set(fs)
    lab = []
    for k in range(len(loop)):
        a, b = bm.verts[back[loop[k]]], bm.verts[back[loop[(k + 1) % len(loop)]]]
        e = next((e for e in a.link_edges if e.other_vert(a) == b), None)
        other = [f for f in e.link_faces if f not in fset] if e else []
        if other:
            lab.append(NAMES[other[0][pc]])
        else:
            # an open edge at the same place as another open edge of this piece: the underarm
            mid = (a.co + b.co) / 2
            lab.append("free")
            lab[-1] = ("self" if any(((Vp[loop[j]] + Vp[loop[(j + 1) % len(loop)]]) / 2 - mid).length < 1e-5
                                     for j in range(len(loop)) if j != k) else "free")
    return Vp, Fp, loop, lab


def body_point(o, d):
    """Where a ray from o along d first meets what is under the coat, CLEAR off it (None if it misses)."""
    hit = UNDER_BVH.ray_cast(Vector(tuple(o)), Vector(tuple(d)).normalized())
    if hit[0] is None:
        return None
    loc, nrm = hit[0], hit[1]
    if nrm.dot(Vector(tuple(d))) > 0:
        nrm = -nrm
    return np.array((loc + nrm * CLEAR)[:])


def extend_front(name, Vp, Fp, loop, lab, NW=10):
    """The front cut as a zip bomber's, built on the coat before flattening (3D first, then the pattern). Larian's front
    is cut in a deep V for lapels (its collar seam 208 mm, down to the bust) and stops 43-51 mm short of the centre
    front, so it could never close; the rib collar sewn there fell open like a lapel (2026-12-07; the source's collar
    stands round the neck, zipped to the top when closed). A strip is added from the old V and front edge (A) to a new
    edge (B): a crew neckline from the shoulder's neck point round the neck to the centre front, FRONT_DROP lower (a
    quarter sine: leaving the neck point steep, meeting the centre front level), the centre front straight down at x = 0
    on the bust's tape line, and the hem carried across to the old hem corner. Lofted between A and B at A's own points
    (so it is welded to the old cloth), each inside point kept CLEAR off what is under it. Returns (Vp, Fp, loop, lab)."""
    n = len(loop)
    V = [np.array(v[:], float) for v in Vp]
    ch = [k for k in range(n) if lab[k] != lab[k - 1]]
    ic = next(k for k in ch if lab[k].startswith("collar"))
    if lab[(ic - 1) % n] == "free":                    # the free run comes first: walk the loop the other way
        loop = loop[::-1]
        lab = [lab[(n - 2 - i) % n] for i in range(n)]
        Fp = [list(f)[::-1] for f in Fp]
        flipped = True
        ch = [k for k in range(n) if lab[k] != lab[k - 1]]
        ic = next(k for k in ch if lab[k].startswith("collar"))
    else:
        flipped = False
    A = [ic]
    k = (ic + 1) % n
    while not lab[k].startswith("hem"):
        A.append(k)
        k = (k + 1) % n
    A.append(k)                                        # neck point ... V ... hem corner, in loop order
    assert {lab[x] for x in A[:-1]} <= {lab[ic], "free"}, {lab[x] for x in A}
    PA = np.array([V[loop[x]] for x in A])
    Np3, Hc3 = PA[0], PA[-1]
    cy = NF.cy_at
    a0 = math.atan2(Np3[1] - cy(Np3[2]), Np3[0])
    a1 = math.pi / 2
    a0 = a1 + (a0 - a1 + math.pi) % (2 * math.pi) - math.pi    # the short way round to the front
    neck = []
    for t in np.linspace(0, 1, 40):
        a = a0 + (a1 - a0) * t
        z = Np3[2] - FRONT_DROP * math.sin(math.pi * t / 2)
        d = np.array([math.cos(a), math.sin(a), 0.0])
        q = body_point(np.array([0, cy(z), z]) + d * 0.4, -d)
        neck.append(q if q is not None else np.array([0, cy(z), z]) + d * 0.06)
    neck = np.array(neck)
    neck[0] = Np3
    neck[-1][0] = 0.0
    def smooth(Q, passes=12):
        """Ends held; each inside point to its neighbours' mean, half way (the rays catch on the crop top's edges)."""
        Q = Q.copy()
        for _ in range(passes):
            Q[1:-1] = 0.5 * Q[1:-1] + 0.25 * (Q[:-2] + Q[2:])
        return Q
    neck = smooth(neck)
    cf = []
    for z in np.linspace(neck[-1][2], Hc3[2], 50):
        ys = [q[1] for x in np.linspace(-0.09, 0.09, 9) for q in [body_point((x, 0.6, z), (0, -1, 0))] if q is not None]
        cf.append(np.array([0.0, max(ys) if ys else neck[-1][1], z]))
    cf = np.array(cf)
    cf[0] = neck[-1]
    cf = smooth(cf)
    hem = np.stack([cf[-1] + (Hc3 - cf[-1]) * t for t in np.linspace(0, 1, 12)])
    B = np.vstack([neck, cf[1:], hem[1:]])
    segB = np.linalg.norm(np.diff(B, axis=0), axis=1)
    cumB = np.concatenate([[0], np.cumsum(segB)])
    fNe, fCF = cumB[len(neck) - 1] / cumB[-1], cumB[len(neck) + len(cf) - 2] / cumB[-1]
    segA = np.linalg.norm(np.diff(PA, axis=0), axis=1)
    fA = np.concatenate([[0], np.cumsum(segA)]) / segA.sum()
    # B's corners land on a column exactly, the columns between them spread evenly in proportion: snapping the nearest
    # column alone put two columns on one point and folded the right front's neck (FRONT_DROP 30 mm, 2026-12-07)
    j1 = int(np.argmin(np.abs(fA[1:-1] - fNe))) + 1
    j2 = int(np.argmin(np.abs(fA[1:-1] - fCF))) + 1
    j2 = max(j2, j1 + 1)
    assert j2 < len(fA) - 1, (j1, j2, len(fA))
    fB = np.interp(fA, [0, fA[j1], fA[j2], 1], [0, fNe, fCF, 1])
    Bat = np.array([[np.interp(f * cumB[-1], cumB, B[:, j]) for j in range(3)] for f in fB])
    newV = list(V)
    cols = []
    for c in range(len(A)):
        if c in (0, len(A) - 1):
            cols.append([loop[A[c]]] * (NW + 1))
            continue
        col = [loop[A[c]]]
        a, b = PA[c], Bat[c]
        for r in range(1, NW + 1):
            q = a + (b - a) * r / NW
            if r < NW:
                hit = UNDER_BVH.find_nearest(Vector(q.tolist()))
                if hit[0] is not None and (Vector(q.tolist()) - hit[0]).dot(hit[1]) < CLEAR:
                    q = np.array((hit[0] + hit[1] * CLEAR)[:])
            newV.append(q)
            col.append(len(newV) - 1)
        cols.append(col)
    # the strip's faces, wound as the old faces along A (the old face on edge A[c] -> A[c+1] runs it the other way)
    strip = []
    for c in range(len(cols) - 1):
        for r in range(NW):
            f = list(dict.fromkeys([cols[c][r], cols[c + 1][r], cols[c + 1][r + 1], cols[c][r + 1]]))
            if len(f) >= 3:
                strip.append(f)
    e0 = (loop[A[1]], loop[A[2]])
    def has_dir(f, a, b):
        return any(f[i] == a and f[(i + 1) % len(f)] == b for i in range(len(f)))
    old_dir = next(has_dir(f, *e0) for f in Fp if e0[0] in f and e0[1] in f)
    new_dir = next(has_dir(f, *e0) for f in strip if e0[0] in f and e0[1] in f)
    if old_dir == new_dir:
        strip = [f[::-1] for f in strip]
    F2 = [list(f) for f in Fp] + strip
    # the new outline: the old loop from the hem corner round to the neck point, then B back to the hem corner
    rest = []
    k = A[-1]
    while k != A[0]:
        rest.append(k)
        k = (k + 1) % n
    newloop = [loop[x] for x in rest] + [cols[c][NW] for c in range(len(cols) - 1)]
    labB = [lab[ic] if (fB[c] + fB[c + 1]) / 2 < fNe else "free" if (fB[c] + fB[c + 1]) / 2 < fCF else "hem_band"
            for c in range(len(cols) - 1)]
    newlab = [lab[x] for x in rest] + labB
    if flipped:                                        # back to the old direction
        m = len(newloop)
        newloop = newloop[::-1]
        newlab = [newlab[(m - 2 - i) % m] for i in range(m)]
        F2 = [f[::-1] for f in F2]
    report.setdefault("front_extend", {})[name] = dict(
        old_edge_mm=round(1000 * segA.sum(), 1), neck_mm=round(1000 * cumB[len(neck) - 1], 1),
        cf_mm=round(1000 * (cumB[len(neck) + len(cf) - 2] - cumB[len(neck) - 1]), 1),
        hem_added_mm=round(1000 * (cumB[-1] - cumB[len(neck) + len(cf) - 2]), 1),
        neck_point=[round(1000 * x, 1) for x in Np3], cf_neck=[round(1000 * x, 1) for x in neck[-1]],
        cf_hem=[round(1000 * x, 1) for x in cf[-1]], added_points=len(newV) - len(V))
    print("EXTEND", name, json.dumps(report["front_extend"][name]), flush=True)
    return [Vector(v.tolist()) for v in newV], F2, newloop, newlab


# ---- the neckline: an oval cylinder through the coat (the user, 2026-12-17: "fix both as you proposed", after the
# second fresh-eyes review found the collar foot cornered at the side necks and pointed at the back). Coaxial with the
# bodysuit's neck oval (create_crosswind_bodysuit.py: leaning back 12 degrees, through (0, -12 mm) at z 1.53): the
# smallest oval on that axis round the suit's collar, NECK_G wider across and front to back [the user agreed "about
# 15 mm outside the suit's collar"]. Everything inside it is cut away; the fronts are first extended up the neck
# (FRONT_DROP small) so there is cloth to cut.
NECK_MODE = OPT.get("neck", "oval")
NECK_G = float(OPT.get("neck-g", 15)) * MM
NK_CY, NK_ZR, NK_LEAN = -0.012, 1.53, math.radians(12)
NK_AX = Vector((0.0, -math.sin(NK_LEAN), math.cos(NK_LEAN)))
NK_U1 = Vector((1.0, 0.0, 0.0))
NK_U2 = NK_AX.cross(NK_U1).normalized()
if NK_U2.y < 0:
    NK_U2 = -NK_U2
NK_BASE = Vector((0.0, NK_CY, NK_ZR))
NK_TMIN = -0.07                                   # the cut reaches no lower than 70 mm down the axis [mine]
if NECK_MODE == "oval":
    _sc = bpy.data.objects["CW_SuitCollar"]
    _m = _sc.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    SCP = np.array([tuple(_sc.matrix_world @ v.co) for v in _m.vertices])
    _sc.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear()
    _d = SCP - np.array(NK_BASE[:])
    SU, SV = _d @ np.array(NK_U1[:]), _d @ np.array(NK_U2[:])
    best_ = None
    for cv in np.arange(-0.030, 0.0301, 0.0025):          # the oval's centre may sit off the axis front to back
        for A_ in np.arange(0.070, 0.140, 0.001):
            r2 = 1 - (SU / A_) ** 2
            if r2.min() <= 0:
                continue
            B_ = float(np.max(np.abs(SV - cv) / np.sqrt(r2)))
            per = math.pi * (3 * (A_ + B_) - math.sqrt((3 * A_ + B_) * (A_ + 3 * B_)))
            if best_ is None or per < best_[0]:
                best_ = (per, cv, A_, B_)
    _, NK_CV, SA, SB = best_
    NK_A, NK_B = SA + NECK_G, SB + NECK_G
    NECK_OVAL = dict(base=list(NK_BASE[:]), axis=list(NK_AX[:]), u1=list(NK_U1[:]), u2=list(NK_U2[:]), centre_v=NK_CV,
                     a=NK_A, b=NK_B, suit_collar_a=SA, suit_collar_b=SB, gap=NECK_G, t_min=NK_TMIN)
    _per = lambda a_, b_: math.pi * (3 * (a_ + b_) - math.sqrt((3 * a_ + b_) * (a_ + 3 * b_)))
    report["neck_oval_mm"] = dict(across=round(2000 * NK_A, 1), front_back=round(2000 * NK_B, 1),
                                  centre_forward=round(1000 * NK_CV, 1), round_=round(1000 * _per(NK_A, NK_B), 1),
                                  suit_collar_round=round(1000 * _per(SA, SB), 1))
    print("NECKOVAL", json.dumps(report["neck_oval_mm"]), flush=True)
    FRONT_DROP = float(OPT.get("front-drop", 0.005))


def oval_f(p):
    """> 0 outside the neck oval (cloth kept), < 0 inside; +1 below NK_TMIN down its axis."""
    d = Vector(tuple(p)) - NK_BASE
    if d.dot(NK_AX) < NK_TMIN:
        return 1.0
    return math.hypot(d.dot(NK_U1) / NK_A, (d.dot(NK_U2) - NK_CV) / NK_B) - 1.0


def oval_cut(name, Vp, Fp, loop, lab):
    """The piece with everything inside the neck oval cut away: each face clipped to f >= 0 (the cut points shared along
    each edge), the new edge labelled the collar's seam, the rest keeping their labels. Returns (Vp, Fp, loop, lab)."""
    fv = [oval_f(p) for p in Vp]
    fv = [x if abs(x) > 1e-9 else 1e-9 for x in fv]
    n = len(loop)
    elab = {frozenset((loop[k], loop[(k + 1) % n])): lab[k] for k in range(n)}
    V = [Vector(tuple(p)) for p in Vp]
    on_edge, mid, F2 = {}, {}, []
    def ep(a, b):
        key = frozenset((a, b))
        if key not in mid:
            s_ = fv[a] / (fv[a] - fv[b])
            mid[key] = len(V)
            V.append(V[a].lerp(V[b], s_))
            on_edge[mid[key]] = key
        return mid[key]
    for f in Fp:
        out = []
        for i in range(len(f)):
            a, b = f[i], f[(i + 1) % len(f)]
            if fv[a] >= 0:
                out.append(a)
            if (fv[a] >= 0) != (fv[b] >= 0):
                out.append(ep(a, b))
        if len(out) >= 3:
            F2.append(out)
    used = sorted({i for f in F2 for i in f})
    re = {o: k for k, o in enumerate(used)}
    V3 = [V[o] for o in used]
    F3 = [[re[i] for i in f] for f in F2]
    back_ = {k: o for o, k in re.items()}
    lps, bad = loops_of(F3)
    loop3 = max(lps, key=len)
    lab3 = []
    for k in range(len(loop3)):
        a, b = back_[loop3[k]], back_[loop3[(k + 1) % len(loop3)]]
        if a in on_edge and b in on_edge:
            lab3.append("collar")
        else:
            key = frozenset((a, b)) if a not in on_edge and b not in on_edge else on_edge[a if a in on_edge else b]
            lab3.append(elab.get(key, "free"))
    nk = [k for k in range(len(loop3)) if lab3[k] == "collar"]
    off = max((fv[back_[loop3[k]]] for k in nk if back_[loop3[k]] not in on_edge), default=0.0)
    report.setdefault("oval_cut", {})[name] = dict(loops=len(lps), bowties=len(bad), neck_points=len(nk),
                                                   cut_points=len(on_edge), old_neck_left_off_oval_mm=round(1000 * off * min(NK_A, NK_B), 1))
    print("OVALCUT", name, json.dumps(report["oval_cut"][name]), flush=True)
    return V3, F3, loop3, lab3


# a hem band of the coat's own body between the lines welds its fronts' and backs' strips into one; its ends are free
pdata = {name: subdivide(*boundary_labels(name)) for name in pieces}
NF = ml.NeckField(ROOT / "reference/game/workbench/build-sock-hop-scarf/neck.npz")
if OPT.get("front", "extend") == "extend":
    for name in ("front_l", "front_r"):
        pdata[name] = extend_front(name, *pdata[name])
# Larian's two collar halves are one rib collar now: the back's neckline one run, no corner at the centre back
pdata = {n: (Vp, Fp, loop, ["collar" if l.startswith("collar") else l for l in lab]) for n, (Vp, Fp, loop, lab) in pdata.items()}
if NECK_MODE == "oval":
    for name in [n for n, (Vp, Fp, loop, lab) in pdata.items() if "collar" in lab]:
        pdata[name] = oval_cut(name, *pdata[name])
# a hidden hook and eye at the throat (the user, 2026-12-17: "add a hidden hook and eye at the throat and drape again"):
# the top HOOK_LEN of each front edge, below the neck corner, sewn to the other front's, edge to edge, so the open
# fronts hang from the throat instead of falling forward off the bust (drape g) [HOOK_LEN mine: one hook's span]
HOOK_LEN = float(OPT.get("hook-len", 6)) * MM
if HOOK_LEN > 0:
    for name, other in (("front_l", "front_r"), ("front_r", "front_l")):
        Vp, Fp, loop, lab = pdata[name]
        n = len(loop)
        k0 = next((k for k in range(n) if lab[k] == "free" and lab[k - 1] == "collar"), None)
        step = 1
        if k0 is None or lab[(k0 - 1) % n] != "collar":
            k0, step = next(k for k in range(n) if lab[k] == "free" and lab[(k + 1) % n] == "collar"), -1
        # one hook: the free edge at the neck corner split HOOK_LEN from the corner (the edges there are ~11 mm: two
        # of them sewed 23 mm and held the fronts shut 2-3 cm under the collar, third fresh-eyes review)
        kc = k0 if step == 1 else (k0 + 1) % n                 # the loop index of the corner vertex
        ka = k0                                                # the free edge: loop[k0] -> loop[k0 + 1]
        a_, b_ = loop[ka], loop[(ka + 1) % n]
        corner, far = (a_, b_) if kc == ka else (b_, a_)
        Lc = (Vp[far] - Vp[corner]).length
        if Lc > HOOK_LEN * 1.5:
            q = Vp[corner].lerp(Vp[far], HOOK_LEN / Lc)
            Vp = list(Vp) + [q]
            ni = len(Vp) - 1
            for f in Fp:
                for j in range(len(f)):
                    if {f[j], f[(j + 1) % len(f)]} == {a_, b_}:
                        f.insert(j + 1, ni)
                        break
            loop = loop[:ka + 1] + [ni] + loop[ka + 1:]
            hook_first = (kc == ka)
            lab = lab[:ka] + ([other, "free"] if hook_first else ["free", other]) + lab[ka + 1:]
            L = HOOK_LEN
        else:
            lab[ka] = other
            L = Lc
        run = [ka]
        pdata[name] = (Vp, Fp, loop, lab)
        if OPT.get("closed", "0") == "1":
            # closed for a fit check (the MD tutorial: sew an open front shut to settle it round the body, then delete
            # that seam; the user, 2026-12-17: "yes, drape it closed first"): the whole front edge sewn to the other's
            for k in range(len(lab)):
                if lab[k] == "free" and any(lab[j] in (other, "collar") for j in ((k - 1) % len(lab), (k + 1) % len(lab))):
                    pass
            ch_ = True
            while ch_:
                ch_ = False
                for k in range(len(lab)):
                    if lab[k] == "free" and (lab[k - 1] == other or lab[(k + 1) % len(lab)] == other):
                        lab[k] = other
                        ch_ = True
            L = sum((Vp[loop[(k + 1) % len(loop)]] - Vp[loop[k]]).length for k in range(len(lab)) if lab[k] == other)
        report.setdefault("hook_and_eye", {})[name] = dict(edges=len(run), length_mm=round(L / MM, 1))
        print("HOOK", name, json.dumps(report["hook_and_eye"][name]), flush=True)

# ---- bust darts (the user, 2026-12-17: "yes, add the darts and drape again", after the closed drape k showed 17 cm
# of ease at the under-bust against 13 at the bust): from each front's hem up toward the bust point, a wedge cut away
# and its two legs sewn together, as a fitted jacket takes in the cloth that falls straight from the bust. Shaped as a
# full-bust dart is: it widens from the apex to the under-bust, then runs straight to the hem [DART_W, the apex DART_UP
# under the bust point: mine; the under-bust is 4 cm below the bust point on HUM_F, so a straight dart would take
# almost nothing out there]
DART_W = float(OPT.get("dart-w", 45)) * MM
DART_UP = float(OPT.get("dart-up", 25)) * MM
DARTS = {}
if DART_W > 0:
    _B = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
    _VB = np.array([(_B.matrix_world @ v.co)[:] for v in _B.data.vertices])
    for name, sg in (("front_l", 1.0), ("front_r", -1.0)):
        sel = _VB[(np.abs(_VB[:, 2] - (1.397 - 0.0068)) < 0.01) & (sg * _VB[:, 0] > 0.03) & (sg * _VB[:, 0] < 0.15)]
        bp = sel[np.argmax(sel[:, 1])]                                  # the bust point: her most forward point
        xc, az, zu = float(bp[0]), float(bp[2]) - DART_UP, 1.330 - 0.0068
        def w_at(z, az=az, zu=zu):
            if z >= az:
                return 0.0
            t = min(1.0, (az - z) / (az - zu))
            return DART_W * t * t * (3 - 2 * t)
        hf = lambda p, xc=xc, w_at=w_at: abs(p[0] - xc) - w_at(p[2]) / 2       # >= 0: cloth kept
        Vp, Fp, loop, lab = pdata[name]
        fv = [hf(p) for p in Vp]
        fv = [x if abs(x) > 1e-9 else 1e-9 for x in fv]
        n = len(loop)
        elab = {frozenset((loop[k], loop[(k + 1) % n])): lab[k] for k in range(n)}
        V = [Vector(tuple(p)) for p in Vp]
        on_edge, mid, F2 = {}, {}, []
        def ep(a, b):
            key = frozenset((a, b))
            if key not in mid:
                lo_, hi_ = 0.0, 1.0                 # bisect: h is not linear along an edge (|x| and the smoothstep)
                for _ in range(40):
                    m_ = (lo_ + hi_) / 2
                    if (hf(V[a].lerp(V[b], m_)) >= 0) == (fv[a] >= 0):
                        lo_ = m_
                    else:
                        hi_ = m_
                mid[key] = len(V)
                V.append(V[a].lerp(V[b], (lo_ + hi_) / 2))
                on_edge[mid[key]] = key
            return mid[key]
        for f in Fp:
            out = []
            for i in range(len(f)):
                a, b = f[i], f[(i + 1) % len(f)]
                if fv[a] >= 0:
                    out.append(a)
                if (fv[a] >= 0) != (fv[b] >= 0):
                    out.append(ep(a, b))
            if len(out) >= 3:
                F2.append(out)
        used = sorted({i for f in F2 for i in f})
        re = {o: k for k, o in enumerate(used)}
        V3 = [V[o] for o in used]
        F3 = [[re[i] for i in f] for f in F2]
        back_ = {k: o for o, k in re.items()}
        lps, bad = loops_of(F3)
        loop3 = max(lps, key=len)
        lab3 = []
        for k in range(len(loop3)):
            a, b = back_[loop3[k]], back_[loop3[(k + 1) % len(loop3)]]
            if a in on_edge and b in on_edge:
                m3 = (V[a] + V[b]) / 2
                lab3.append("dart_a" if m3.x < xc else "dart_b")
            else:
                key = frozenset((a, b)) if a not in on_edge and b not in on_edge else on_edge[a if a in on_edge else b]
                lab3.append(elab.get(key, "free"))
        pdata[name] = (V3, F3, loop3, lab3)
        hem_z = min(v.z for v in V3)
        DARTS[name] = dict(x_cm=round(100 * xc, 1), apex_cm=round(100 * (az + 0.0068), 1), loops=len(lps), bowties=len(bad),
                           legs_edges=sum(1 for l in lab3 if l.startswith("dart")),
                           width_at_underbust_mm=round(w_at(zu) / MM, 1), width_at_hem_mm=round(w_at(hem_z) / MM, 1))
        print("DART", name, json.dumps(DARTS[name]), flush=True)
    report["darts"] = DARTS

# ---- facings (the user, 2026-12-17: "go 1"): interfaced leather inside each front edge and round the back neck, cut as
# their own pieces FACING_W wide along those edges and draped stiffer (MD's Strengthen), as a facing and its
# interfacing stiffen a jacket's edges: in drape i the left front's hem corner curled 6 cm forward under the zip and
# the back neck rose and fell 17 mm along the seam [FACING_W: the user, "about 3 cm"]
FACING_W = float(OPT.get("facing-w", 30)) * MM


def split_piece(name, new, runs_of):
    """Cut piece `name` into the faces within FACING_W of its edges whose labels are in `runs_of` (the facing, `new`)
    and the rest. Labels are fixed after every split by relabel()."""
    Vp, Fp, loop, lab = pdata[name]
    n = len(loop)
    segs = [(Vp[loop[k]], Vp[loop[(k + 1) % n]]) for k in range(n) if lab[k] in runs_of]
    from mathutils import geometry as G_
    def dist(c):
        best = 1e9
        for a_, b_ in segs:
            q, t = G_.intersect_point_line(c, a_, b_)
            t = min(max(t, 0.0), 1.0)
            best = min(best, (c - a_.lerp(b_, t)).length)
        return best
    # cut along the smooth line FACING_W in from the edges (a level set of the distance, each face clipped where it
    # crosses: split by whole faces, the line was a staircase MD traced as dozens of 4 mm lines and left unsewn)
    Vx = [v.copy() for v in Vp]
    dv = [dist(v) - FACING_W for v in Vp]
    dv = [x if abs(x) > 1e-7 else 1e-7 for x in dv]
    mid, parent = {}, {}
    def ep(a_, b_):
        key = (min(a_, b_), max(a_, b_))
        if key not in mid:
            parent[len(Vx)] = key
            t_ = dv[a_] / (dv[a_] - dv[b_])
            mid[key] = len(Vx)
            Vx.append(Vx[a_].lerp(Vx[b_], t_))
            dv.append(0.0)
        return mid[key]
    inner, outer = [], []
    for f in Fp:
        for side, keep in ((inner, lambda x: x < 0), (outer, lambda x: x > 0)):
            o_ = []
            for k in range(len(f)):
                a_, b_ = f[k], f[(k + 1) % len(f)]
                if keep(dv[a_]):
                    o_.append(a_)
                if keep(dv[a_]) != keep(dv[b_]) and dv[a_] != 0.0 and dv[b_] != 0.0:
                    o_.append(ep(a_, b_))
                elif dv[b_] == 0.0 and not keep(dv[a_]):
                    pass
            if len(o_) >= 3:
                side.append(o_)
    Vp_all = Vx
    out = {}
    for nm, faces in ((new, inner), (name, outer)):
        used = sorted({i for f in faces for i in f})
        re = {o: k for k, o in enumerate(used)}
        V2 = [Vp_all[o].copy() for o in used]
        F2 = [[re[i] for i in f] for f in faces]
        lps, bad = loops_of(F2)
        lp = max(lps, key=len)
        out[nm] = [V2, F2, lp, ["?"] * len(lp)]
        report.setdefault("facings", {})[nm] = dict(faces=len(F2), loops=len(lps), bowties=len(bad))
    # each edge's old label: by the old outline edge it lies on (a clipped edge's new point remembers its parent edge);
    # an edge with both ends new is the cut line, sewn to the other part
    old = {(min(loop[k], loop[(k + 1) % n]), max(loop[k], loop[(k + 1) % n])): lab[k] for k in range(n)}
    for nm, faces in ((new, inner), (name, outer)):
        used = sorted({i for f in faces for i in f})
        V2, F2, lp, lb = out[nm]
        for k in range(len(lp)):
            x, y = used[lp[k]], used[lp[(k + 1) % len(lp)]]
            if x not in parent and y not in parent:
                lb[k] = old.get((min(x, y), max(x, y)), new if nm == name else name)
            elif x in parent and y in parent:
                lb[k] = old.get(parent[x]) if parent[x] == parent[y] and parent[x] in old else (new if nm == name else name)
            else:
                pe = parent[x] if x in parent else parent[y]
                lb[k] = old.get(pe, new if nm == name else name)
        pdata[nm] = tuple(out[nm])


def relabel():
    """Every sewn edge names the piece it now meets (a split moved some of a piece's edges into its facing)."""
    where = {}
    for nm, (Vp, Fp, loop, lab) in pdata.items():
        for k in range(len(loop)):
            m_ = (Vp[loop[k]] + Vp[loop[(k + 1) % len(loop)]]) / 2
            where.setdefault(tuple(round(c, 4) for c in m_), []).append(nm)
    for nm, (Vp, Fp, loop, lab) in pdata.items():
        for k in range(len(loop)):
            if lab[k] in ("free", "self", "collar", "hem_band") or lab[k].startswith(("collar", "sleeve")):
                continue
            m_ = (Vp[loop[k]] + Vp[loop[(k + 1) % len(loop)]]) / 2
            others = [o for o in where.get(tuple(round(c, 4) for c in m_), []) if o != nm]
            if others:
                lab[k] = others[0]


if FACING_W > 0 and NECK_MODE == "oval":
    split_piece("front_l", "facing_l", {"free", "collar", "front_r"})
    split_piece("front_r", "facing_r", {"free", "collar", "front_l"})
    split_piece("back", "facing_back", {"collar"})
    relabel()
    for nm, frm, to in (("facing_l", "front_r", "facing_r"), ("facing_r", "front_l", "facing_l")):   # the hook
        lab = pdata[nm][3]
        for k in range(len(lab)):
            if lab[k] == frm:
                lab[k] = to
    # the shoulder seams: the front's and the back's facing lines meet them a hair apart, leaving runs of an edge or two
    # with no partner; each joins the facing run beside it
    for nm in ("facing_l", "facing_r", "facing_back"):
        Vp, Fp, loop, lab = pdata[nm]
        n = len(loop)
        k = 0
        starts = [k for k in range(n) if lab[k] != lab[k - 1]]
        for si, k0 in enumerate(starts):
            k1 = starts[(si + 1) % len(starts)]
            ks = [(k0 + j) % n for j in range((k1 - k0) % n or n)]
            L = sum((Vp[loop[(k + 1) % n]] - Vp[loop[k]]).length for k in ks)
            if L < 10 * MM and lab[k0] in ("back", "front_l", "front_r"):
                prev_l, next_l = lab[(k0 - 1) % n], lab[(ks[-1] + 1) % n]
                to = prev_l if prev_l.startswith("facing") else next_l
                for k in ks:
                    lab[k] = to
                print("ABSORB", nm, k0, len(ks), round(L / MM, 1), "->", to, flush=True)
    relabel()
    for nm in ("facing_l", "facing_r", "facing_back", "front_l", "front_r", "back"):
        lab = pdata[nm][3]
        print("FACING", nm, [(lab[k], k) for k in range(len(lab)) if lab[k] != lab[k - 1]], json.dumps(report["facings"].get(nm)), flush=True)
if OPT.get('stop') == 'loops':
    raise SystemExit(0)
for name, (Vp, Fp, loop, lab) in pdata.items():
    runs = collections.Counter(lab)
    report.setdefault("boundary", {})[name] = dict(loop=len(loop), labels=dict(runs))
print("REPORT", json.dumps(report))


# ------------------------------------------------------------------------------------------------ corners, flatten
# Corners are numbered round each piece's final (counter-clockwise) outline, c0, c1, ...; RUNS[piece][i] is what the
# edge from corner i to corner i+1 sews to (a piece, "self" or "free"), CORNER3D its corners on the coat.
OUTL, PIECES_PL, CORNER3D, RUNS, OUTL3D, SLEEVE_FACING = {}, [], {}, {}, {}, {}
NECKLINE = {}
for name, (Vp, Fp, loop, lab) in pdata.items():
    n0 = len(loop)
    for k in range(n0):                     # the neckline (Larian's collar seam) and the hem line, for the rib bands
        for key in ("collar", "hem_band"):
            if lab[k].startswith(key):
                NECKLINE.setdefault(key, {}).setdefault(name, []).append(
                    (k, np.array(Vp[loop[k]][:]), np.array(Vp[loop[(k + 1) % n0]][:])))
    if name.startswith("collar") or name == "hem_band":
        continue
    cs = [k for k in range(n0) if lab[k] != lab[k - 1]]
    P = np.array([p[:] for p in Vp])
    for k in range(n0):          # the underarm's two sides share their points: a hair into each side's own cloth
        if lab[k] == "self" or lab[k - 1] == "self":
            i = loop[k]
            c = np.mean([P[j] for f in Fp if i in f for j in f], axis=0)
            P[i] = P[i] + (c - P[i]) / max(np.linalg.norm(c - P[i]), 1e-9) * 5e-6
    # any other coinciding points too: flatten welds them, and `loop` no longer indexes its result (the right front at
    # FRONT_DROP 30 mm, 2026-12-07)
    _seen = {}
    for i in range(len(P)):
        key = tuple(np.round(P[i] / 1e-6).astype(np.int64))
        if key in _seen:
            c = np.mean([P[j] for f in Fp if i in f for j in f], axis=0)
            P[i] = P[i] + (c - P[i]) / max(np.linalg.norm(c - P[i]), 1e-9) * 2e-5
            print(f"NUDGE {name}: point {i} coincided with {_seen[key]}", flush=True)
        else:
            _seen[key] = i
    grain ="z" if name.startswith(("front", "back", "facing")) else "len"
    UVf, P2, F2, strain = pl.flatten(name, P, Fp, grain=grain, corners=[P[loop[k]] for k in cs], log=print)
    # flatten keeps the vertex order (nothing coincides after the nudge), so `loop` indexes UVf too
    UVf, lb, flips = relax(UVf, P2, F2, loop, **({'iters': 8000, 'k_in': 0.1} if name.startswith('sleeve') else {}))
    E2 = {(min(a, b), max(a, b)) for f in F2 for a, b in zip(f, f[1:] + f[:1])}
    strain = np.array([np.linalg.norm(UVf[a] - UVf[b]) / max(np.linalg.norm(P2[a] - P2[b]), 1e-12) - 1 for a, b in E2])
    print(f"RELAX {name}: outline edges p5 {100 * np.percentile(lb, 5):+.1f}% p95 {100 * np.percentile(lb, 95):+.1f}%, "
          f"all edges p5 {100 * np.percentile(strain, 5):+.1f}% p95 {100 * np.percentile(strain, 95):+.1f}%, folded {flips}", flush=True)
    if name.startswith("front") and "collar" in lab:
        UVf = neck_curve(name, UVf, P2, loop, cs, lab)
    UVf, P2, F2, loop, cs, lab = remesh(UVf, P2, F2, loop, cs, lab, sigma=.015 if name.startswith('sleeve') else .012 if name.startswith(('front', 'facing')) else .006)
    if name.startswith("front") and OPT.get("front", "extend") == "draft":
        UVf, P2, F2, loop, cs, lab = draft_front(name, UVf, P2, F2, loop, cs, lab)
    if name.startswith("sleeve") and OPT.get("sleeve", "draft") == "draft":
        UVf, P2, F2, loop, cs, lab = draft_sleeve(name, UVf, P2, F2, loop, cs, lab)
    if name.startswith("facing"):          # the cut line and the neck kink: MD's tracer splits a run at each kink
        UVf, w0_, w1_, mv_ = fair(UVf, F2, loop, cs)
        print(f"FAIR {name}: worst turn {w0_:.1f} -> {w1_:.1f} deg, moved {mv_:.1f} mm", flush=True)
        _n = len(loop)
        def _turn(k):
            a1 = UVf[loop[k]] - UVf[loop[k - 1]]; a2 = UVf[loop[(k + 1) % _n]] - UVf[loop[k]]
            return abs(math.degrees(math.atan2(a1[0] * a2[1] - a1[1] * a2[0], a1 @ a2)))
        _tt = sorted(((round(_turn(k), 1), k, lab[k - 1], lab[k]) for k in range(_n) if k not in set(cs)), reverse=True)[:4]
        print("TURNS", name, _tt, "corners", list(cs), flush=True)
    n0, P = len(loop), P2
    tw = max(math.degrees(abs(math.atan2(*(lambda t1, t2: (t1[0] * t2[1] - t1[1] * t2[0], t1 @ t2))(
        UVf[loop[k]] - UVf[loop[k - 1]], UVf[loop[(k + 1) % n0]] - UVf[loop[k]])))) for k in range(n0) if k not in cs)
    print(f"REMESH {name}: {n0} outline points, {len(UVf)} in all, sharpest turn off the corners {tw:.1f} deg", flush=True)
    UVf, nn = notch(UVf, F2, loop, cs)
    UVf, f0, f1 = unfold(UVf, F2, loop)
    print(f"NOTCH {name}: {nn}; folds {f0} -> {f1}", flush=True)
    UL = UVf[loop]
    area = 0.5 * float(np.sum(UL[:, 0] * np.roll(UL[:, 1], -1) - np.roll(UL[:, 0], -1) * UL[:, 1]))
    if area > 0:
        seq, run_lab = list(range(n0)), lambda k: lab[k]              # edge k runs loop[k] -> loop[k+1]
    else:
        seq = [(-j) % n0 for j in range(n0)]                          # the other way round
        run_lab = lambda k: lab[k - 1]                                # leaving k backwards walks edge k-1
    cset = set(cs)
    first = next(j for j, k in enumerate(seq) if k in cset)
    seq = seq[first:] + seq[:first]
    pts, names_, runs, last, p3 = [], [], [], None, []
    for j, k in enumerate(seq):
        q = UVf[loop[k]]
        if k in cset:
            names_.append(f"c{len(names_)}")
            runs.append(run_lab(k))
            CORNER3D[(name, names_[-1])] = P[loop[k]].tolist()
            pts.append([1000 * q[0], 1000 * q[1], 0])
            p3.append(P[loop[k]].tolist())
            last = q
        elif np.linalg.norm(q - last) >= .004:
            nk = next(seq[(j + t) % n0] for t in range(1, n0) if seq[(j + t) % n0] in cset)
            if np.linalg.norm(UVf[loop[nk]] - q) >= .0024:
                pts.append([1000 * q[0], 1000 * q[1], 2])
                p3.append(P[loop[k]].tolist())
                last = q
    OUTL[name] = dict(points=pts, corners=names_, ccw=True, runs=runs)
    OUTL3D[name] = p3                                  # each outline point on the coat
    RUNS[name] = runs
    print(f"PIECE {name}: " + ", ".join(f"{names_[i]}-{runs[i]}" for i in range(len(runs))), flush=True)
    # the placed piece: LIFT out along the normals (averaged over 3 rings, so a crease doesn't throw a point)
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in P2], [], F2)
    me.update()
    N = np.array([v.normal[:] for v in me.vertices])
    nb2 = [[] for _ in range(len(P2))]
    for e in me.edges:
        a, b = e.vertices
        nb2[a].append(b)
        nb2[b].append(a)
    for _ in range(3):
        N = np.array([N[i] + N[nb2[i]].sum(0) for i in range(len(N))])
        N /= np.linalg.norm(N, axis=1, keepdims=True)
    bpy.data.meshes.remove(me)
    PL = P2 + N * LIFT
    if name.startswith(("front", "facing_l", "facing_r")) and ZIP_OPEN > 0:
        # placed open at the zip: the centre front moved out ZIP_OPEN, fading to nothing 40 mm in (only where it is
        # placed; the pattern still reaches the centre front). Placed meeting, the collar's two ends crossed over each
        # other where the source's stand apart, unzipped (2026-12-07)
        sgn_ = 1.0 if name.endswith("l") else -1.0
        PL[:, 0] += sgn_ * ZIP_OPEN * np.clip(1 - np.abs(PL[:, 0]) / 0.04, 0, 1)
    for k in range(n0):          # the underarm's sides apart by SLIT_GAP where placed (MD welds what coincides)
        if lab[k] == "self" or lab[k - 1] == "self":
            i = loop[k]
            c = np.mean([PL[j] for f in F2 if i in f for j in f], axis=0)
            PL[i] = PL[i] + (c - PL[i]) / max(np.linalg.norm(c - PL[i]), 1e-9) * SLIT_GAP / 2
    write_obj(OUT / f"{name}.obj", PL, F2, UVf, name)
    if name.startswith("sleeve"):          # which way its faces face, as the cuffs': +1 out from the forearm's bone
        sgn_s, e_s, ax_s, fore_s = ARMS[name[-1]]
        E3, A3 = np.array(e_s[:]), np.array(ax_s[:])
        best_ = None
        for f in F2:
            c = PL[f].mean(0)
            t_ = (c - E3) @ A3
            if TIP[name[-1]] - 0.08 < t_ < TIP[name[-1]] - 0.005:   # just above the sleeve's end: Hello Owlie's 30-120 mm
                                                                 # below the elbow is past a three-quarter sleeve's end (None)
                nrm = np.cross(PL[f[1]] - PL[f[0]], PL[f[2]] - PL[f[0]])
                rv_ = c - (E3 + A3 * t_)
                best_ = float(np.sign(nrm @ rv_))
                break
        SLEEVE_FACING[name] = best_
    np.savez(OUT / f"flat_{name}.npz", P=P2, UV=UVf, F=np.array([f for f in F2 if len(f) == 3] or [[0, 0, 0]]),
             Q=np.array([f for f in F2 if len(f) == 4] or [[0, 0, 0, 0]]), loop=np.array(loop), cidx=np.array([loop[k] for k in cs]))
    cidx = [i for i, p in enumerate(pts) if p[2] == 0]
    edges = {f"{names_[i]}-{runs[i]}": (cidx[i], cidx[(i + 1) % len(cidx)]) for i in range(len(cidx))}
    PIECES_PL.append(pl.Piece(name, [p[:2] for p in pts], edges, grain=(0, 1),
                              notes=dict(strain_p5=round(100 * float(np.percentile(strain, 5)), 1),
                                         strain_p95=round(100 * float(np.percentile(strain, 95)), 1))))

# ------------------------------------------------------------------------------------------------ the rib collar
# One band round the neckline from her left front to her right front: its bottom edge sews to the four necklines (front,
# back, back, front), its ends and top are free. Placed standing on the neckline, leaning in COLLAR_LEAN, LIFT out.
for nm_ in list(RUNS):
    RUNS[nm_] = ["collar" if r.startswith("collar") else r for r in RUNS[nm_]]
    OUTL[nm_]["runs"] = RUNS[nm_]
for pc_ in PIECES_PL:
    pc_.edges = {(k.split("-")[0] + "-collar" if k.split("-")[1].startswith("collar") else k): v for k, v in pc_.edges.items()}


def chain(segs):
    """A run's edges (k, a, b) as one polyline of points, linked end to start (a run may wrap past the outline's first
    point, so its edges' numbers are not its order)."""
    segs = list(segs)
    key = lambda q: tuple(np.round(q, 7))
    starts = {key(a): i for i, (_, a, b) in enumerate(segs)}
    ends = {key(b) for _, a, b in segs}
    first = next((i for i, (_, a, b) in enumerate(segs) if key(a) not in ends), 0)
    pts, i, seen = [segs[first][1]], first, set()
    while i is not None and i not in seen:
        seen.add(i)
        pts.append(segs[i][2])
        i = starts.get(key(segs[i][2]))
    assert len(seen) == len(segs), f"run in {len(segs) - len(seen) + 1} pieces"
    return pts


def chains(segs):
    """A run's edges (k, a, b) as one or more polylines: each connected part chained (a front's hem cut by its dart is
    two)."""
    segs = list(segs)
    key = lambda q: tuple(np.round(q, 7))
    adj = collections.defaultdict(list)
    for i, (_, a, b) in enumerate(segs):
        adj[key(a)].append(i)
        adj[key(b)].append(i)
    comp, seen = [], set()
    for i in range(len(segs)):
        if i in seen:
            continue
        st_, part = [i], []
        seen.add(i)
        while st_:
            j = st_.pop()
            part.append(segs[j])
            for e in (segs[j][1], segs[j][2]):
                for k in adj[key(e)]:
                    if k not in seen:
                        seen.add(k)
                        st_.append(k)
        comp.append(chain(part))
    return comp


def rib_band(piece, H, ratio, dirn, lean, centre_y, lift_of, top=1.0):
    """A rib band as cut, a rectangle, placed on the line where `piece` was sewn to the fronts and backs (front, back,
    back, front): its sewn edge on that line, the band running `dirn` (+1 up, -1 down) H, leaning in `lean`, `lift_of(j)`
    off it at row j of NL. Writes <piece>.obj and its outline; the sewn edge's corners are the coat's own points."""
    gaps = set()
    if piece == "hem_band":        # the hem: the facings' ends, the fronts, the back (each present); a front with a dart
        # has its hem in two parts: the band steps across the dart's gap, which counts 1 mm of the band's length (the
        # dart's legs are sewn shut, so the band is shorter by the darts)
        pres = [n for n in ("facing_l", "front_l", "back", "front_r", "facing_r") if n in NECKLINE[piece]]
        pool = [(n, list(q)) for n in pres for q in chains(NECKLINE[piece][n])]
        n0_ = pres[0]
        st = min(((i, e) for i, (n, q) in enumerate(pool) if n == n0_ for e in (0, -1)), key=lambda t: abs(pool[t[0]][1][t[1]][0]))
        i0, e0 = st
        q = pool[i0][1] if e0 == 0 else pool[i0][1][::-1]
        path, marks, order, done = list(q), [0], [pool[i0][0]], {i0}
        while len(done) < len(pool):
            best_ = min(((np.linalg.norm(pool[i][1][e] - path[-1]), i, e) for i in range(len(pool)) if i not in done for e in (0, -1)),
                        key=lambda t: t[0])
            d_, i, e = best_
            q = pool[i][1] if e == 0 else pool[i][1][::-1]
            if pool[i][0] == order[-1] or d_ > 0.002:
                gaps.add(len(path) - 1)                 # the segment from path[-1] to q[0]
                marks.append(len(path))
                path += q
            else:
                marks.append(len(path) - 1)
                path += q[1:]
            order.append(pool[i][0])
            done.add(i)
        marks.append(len(path) - 1)
        path = np.array(path)
        seg = np.linalg.norm(np.diff(path, axis=0), axis=1)
        for g in gaps:
            report.setdefault("hem_band_gaps_mm", []).append(round(1000 * float(seg[g]), 1))
            seg[g] = 0.001
        cum = np.concatenate([[0], np.cumsum(seg)])
    else:
        lines = {n: chain(v) for n, v in NECKLINE[piece].items()}
        order = [next(n for n in grp if n in lines) for grp in (("facing_l", "front_l"), ("facing_back", "back"), ("facing_r", "front_r"))]
    if piece != "hem_band":
      path, marks = [], []
      for i, n in enumerate(order):
          q = lines[n]
          if path:
              if np.linalg.norm(q[-1] - path[-1]) < np.linalg.norm(q[0] - path[-1]):
                  q = q[::-1]
          else:
              nxt = lines[order[1]]
              end_near = min(np.linalg.norm(q[-1] - x) for x in (nxt[0], nxt[-1]))
              if min(np.linalg.norm(q[0] - x) for x in (nxt[0], nxt[-1])) < end_near:
                  q = q[::-1]                                     # start at her left front edge, away from the back
          marks.append(len(path) if not path else len(path) - 1)
          path += q if not path else q[1:]
      marks.append(len(path) - 1)
      path = np.array(path)
      seg = np.linalg.norm(np.diff(path, axis=0), axis=1)
      cum = np.concatenate([[0], np.cumsum(seg)])
    line_len = cum[-1]
    band_len = ratio * line_len
    report[piece] = dict(line_mm=round(1000 * line_len, 1), band_mm=round(1000 * band_len, 1), height_mm=1000 * H,
                         runs_mm=[round(1000 * (cum[marks[i + 1]] - cum[marks[i]]), 1) for i in range(len(order))])
    NS = max(8, int(line_len / .004))                           # every 4 mm, keeping the run ends
    ts = sorted(set(np.linspace(0, line_len, NS).tolist() + [cum[m] for m in marks]))
    base = np.array([np.array([np.interp(t, cum, path[:, j]) for j in range(3)]) for t in ts])
    NL = 12
    Vc, UVc = [], []
    def h_at(u_):                                           # the collar tapers from H at the centre back to its front corners
        if piece != "collar":
            return H
        return H - (H - COLLAR_FRONT_H) * ((u_ - band_len / 2) / (band_len / 2)) ** 2
    for t, b in zip(ts, base):
        hh = h_at(ratio * t)
        rad = np.array([b[0], b[1] - centre_y(b[2]), 0.0])
        rad /= max(np.linalg.norm(rad), 1e-9)
        up = np.array([0, 0, dirn * 1.0]) * math.cos(lean) - rad * math.sin(lean)
        for j in range(NL + 1):
            Vc.append(b + up * hh * j / NL + rad * lift_of(j / NL))
            UVc.append((band_len / 2 + (ratio * t - band_len / 2) * (1 - (1 - top) * j / NL), hh * j / NL))
    Vc, UVc = np.array(Vc), np.array(UVc)
    rise_ = (lambda u_: COLLAR_RISE * ((u_ - band_len / 2) / (band_len / 2)) ** 2) if piece == "collar" else (lambda u_: 0.0 * u_)
    UVc[:, 1] += rise_(UVc[:, 0])
    NC = len(ts)
    if piece == "collar" and ZIP_OPEN > 0:          # its ends open at the zip with the fronts (placed meeting, they
        for i in range(NC):                          # coincided, and MD welds what coincides)
            sgn_ = 1.0 if i < NC / 2 else -1.0
            for j in range(NL + 1):
                q = Vc[i * (NL + 1) + j]
                q[0] += sgn_ * ZIP_OPEN * max(0.0, 1 - abs(q[0]) / 0.04)
    Fc = [[i * (NL + 1) + j, (i + 1) * (NL + 1) + j, (i + 1) * (NL + 1) + j + 1, i * (NL + 1) + j + 1]
          for i in range(NC - 1) for j in range(NL)]
    u = UVc[Fc[0][:3]]
    if (u[1, 0] - u[0, 0]) * (u[2, 1] - u[0, 1]) - (u[2, 0] - u[0, 0]) * (u[1, 1] - u[0, 1]) < 0:
        Fc = [f[::-1] for f in Fc]
    report[piece]["placed_clearance_mm"] = round(1000 * min(UNDER_BVH.find_nearest(Vector(v.tolist()))[3] for v in Vc[::3]), 1)
    mt = [ts.index(cum[m]) for m in marks]
    for m in mt[1:-1]:                                          # notches where the band changes partner
        UVc[m * (NL + 1)] = UVc[m * (NL + 1)] + np.array([0, .0008])
    write_obj(OUT / f"{piece}.obj", Vc, [t_ for f in Fc for t_ in ([f[0], f[1], f[2]], [f[0], f[2], f[3]])], UVc, piece)
    bot = [[1000 * ratio * t, 0.8 if i in mt[1:-1] else 0, 0 if i in mt else 2] for i, t in enumerate(ts)]
    sc_ = lambda u: band_len / 2 + (u - band_len / 2) * top     # the far edge `top` as long (a collar hugging the neck)
    top = ([[1000 * sc_(band_len), 1000 * h_at(band_len), 0]] + [[1000 * sc_(ratio * t), 1000 * h_at(ratio * t), 2] for t in ts[1:-1][::-1]] +
           [[1000 * sc_(0), 1000 * h_at(0), 0]])
    pts = [[q[0], q[1] + 1000 * float(rise_(q[0] / 1000)), q[2]] for q in bot + top]
    names_ = [f"c{i}" for i in range(sum(1 for q in pts if q[2] == 0))]
    runs = order + ["free", "free", "free"]
    OUTL[piece] = dict(points=pts, corners=names_, ccw=True, runs=runs)
    RUNS[piece] = runs
    for i, m in enumerate(mt):
        CORNER3D[(piece, f"c{i}")] = base[m].tolist()
    CORNER3D[(piece, f"c{len(order) + 1}")] = Vc[(NC - 1) * (NL + 1) + NL].tolist()
    CORNER3D[(piece, f"c{len(order) + 2}")] = Vc[NL].tolist()
    cidx = [i for i, q in enumerate(pts) if q[2] == 0]
    PIECES_PL.append(pl.Piece(piece, [q[:2] for q in pts], {f"{names_[i]}-{runs[i]}": (cidx[i], cidx[(i + 1) % len(cidx)])
                                                             for i in range(len(cidx))}, grain=(0, 1)))


NF = ml.NeckField(ROOT / "reference/game/workbench/build-sock-hop-scarf/neck.npz")
rib_band("collar", COLLAR_H, COLLAR_RATIO, +1, COLLAR_LEAN, NF.cy_at, lambda f: LIFT + 0.004 + 0.008 * f, top=COLLAR_TOP)  # 16-24 mm out [mine]
_hem = np.array([q for v in NECKLINE["hem_band"].values() for _, a, b in v for q in (a, b)])
HEM_CY = float((_hem[:, 1].max() + _hem[:, 1].min()) / 2)
rib_band("hem_band", BAND_H, HEM_RATIO, -1, 0.0, lambda z: HEM_CY, lambda f: LIFT)
# the fronts' and backs' neckline corners are the coat's own points; the band's bottom corners are the same points

# ------------------------------------------------------------------------------------------------ the rib cuffs
# Rectangles, as rib is cut: round the forearm bone from the sleeve's cut (TIP) to CUFF_LEN on, closed by a seam at the
# underarm (where the sleeve's own seam ends), the sleeve's end gathered into the top edge. Placed CUFF_PLACE round the
# bone for the import (the arm there is at most 29 mm from the bone [create_hello_owlie_jacket_base.py]).
CUFF_FACING = None                  # the left cuff's face direction (+1 out from the bone), matched by the right
CUFF_PLACE = None                   # set per cuff: its cut size round the bone (MD's tracer refused a cuff placed
                                    # 28% bigger round than its pattern, 2026-12-07)
CUFF_CIRC = float(OPT.get("cuff-circ", 0.250))   # the forearm under it, 236-240 mm round (measured 21-66 mm below the elbow); snapped snug, +10 mm: at +30 (270) the sleeve slid 5 cm down the arm and the cuff bunched into it (drape a)     # a rib cuff's cut round, wrist and a little [mine]: cut at 0.9 of
                                                    # the sleeve's end (201 mm) it stood off the wrist (review, 2026-12-07); 175 stood clear as a tube (review of 1.0.0.28): 155, snug (drape xc); its wrist edge 0.85 of its top, not 0.96, closing on the wrist (drape xd)
CUFF_TAPER = float(OPT.get("cuff-taper", 1.0))    # the cuff's wrist edge / its top [mine]: a rib cuff hugs the
                                                    # wrist, and a rectangle reads the same turned over, so MD's lines
                                                    # were matched top for bottom on one cuff (2026-12-07)
CUFF_GATHER = float(OPT.get("cuff-gather", 0.82))   # the cuff's length / the sleeve's end [mine: rib cut 10% short]
# the user, 2026-12-17: "make the cuffs in Blender as stiff bands" (three MD drapes of leather cuffs bunched into the
# sleeve ends): cuffs=0 leaves each sleeve's end free; tools/create_crosswind_jacket_cuffs.py makes the cuffs
CUFFS = OPT.get("cuffs", "0") == "1"
if CUFFS:
    for side, (sgn, e_, ax_, fore) in ARMS.items():
        sl = f"sleeve_{side}"
        cn, rs = OUTL[sl]["corners"], RUNS[sl]
        i_free = rs.index("free")
        RUNS[sl][i_free] = f"cuff_{side}"
        OUTL[sl]["runs"] = RUNS[sl]
        ends = [np.array(CORNER3D[(sl, cn[i_free])]), np.array(CORNER3D[(sl, cn[(i_free + 1) % len(cn)])])]
        slit = Vector(ends[0].tolist())
        b1 = ax_.cross(Vector((0, 0, 1))).normalized()
        b2 = ax_.cross(b1)
        t1 = TIP[side]
        rv = slit - e_ - ax_ * (slit - e_).dot(ax_)
        a0 = math.atan2(rv.dot(b2), rv.dot(b1))
        NA, NL = 64, 8
        _o = OUTL[sl]["points"]
        _ci = [i for i, q in enumerate(_o) if q[2] == 0]
        _a, _b = _ci[i_free], _ci[(i_free + 1) % len(_ci)]
        _idx = list(range(_a, _b + 1)) if _b > _a else list(range(_a, len(_o))) + list(range(0, _b + 1))
        sleeve_end = sum(math.dist(_o[i][:2], _o[j][:2]) for i, j in zip(_idx, _idx[1:])) / 1000
        circ = CUFF_CIRC if CUFF_CIRC > 0 else CUFF_GATHER * sleeve_end
        CUFF_PLACE = max(circ / (2 * math.pi) + 0.001, 0.031)   # clear of the wrist (29 mm from the bone at most)
        def wrap(sg):
            Vc, UVc, Fc = [], [], []
            for j in range(NL + 1):
                t = t1 + CUFF_LEN * j / NL
                for k in range(NA + 1):
                    a = a0 + (2 * math.pi - SLIT_GAP / CUFF_PLACE) * k / NA * sg   # open by SLIT_GAP: MD welds what coincides
                    Vc.append(e_ + ax_ * t + (b1 * math.cos(a) + b2 * math.sin(a)) * CUFF_PLACE)
                    w_ = circ * (1 - (1 - CUFF_TAPER) * j / NL)       # narrower toward the wrist
                    UVc.append(((circ - w_) / 2 + w_ * k / NA, CUFF_LEN * (NL - j) / NL))
            for j in range(NL):
                for k in range(NA):
                    a, b = j * (NA + 1) + k, j * (NA + 1) + k + 1
                    Fc.append([a, b, b + NA + 1, a + NA + 1])
            Vc = np.array([v[:] for v in Vc])
            UVc = np.array(UVc)
            Fn = Fc
            tri = UVc[[Fc[0][0], Fc[0][1], Fc[0][2]]]
            if (tri[1, 0] - tri[0, 0]) * (tri[2, 1] - tri[0, 1]) - (tri[2, 0] - tri[0, 0]) * (tri[1, 1] - tri[0, 1]) < 0:
                Fn = [f[::-1] for f in Fc]
            f = Fn[NA // 2]
            nrm = np.cross(Vc[f[1]] - Vc[f[0]], Vc[f[2]] - Vc[f[0]])
            rv_ = Vc[f[0]] - (np.array(e_[:]) + np.array(ax_[:]) * float(np.dot(Vc[f[0]] - np.array(e_[:]), np.array(ax_[:]))))
            return Vc, UVc, Fn, float(np.sign(nrm @ rv_))
        # the faces wound as the UVs say: the right cuff wrapped the mirror way came out inside out (its faces facing the
        # arm) and crumpled in the simulation (2026-12-07); each cuff wraps the way that faces it as the left one does
        Vc, UVc, Fn, facing = wrap(sgn)
        if CUFF_FACING is not None and facing != CUFF_FACING:
            Vc, UVc, Fn, facing = wrap(-sgn)
        CUFF_FACING = facing
        report.setdefault("cuff_facing", {})[side] = facing
        name = f"cuff_{side}"
        did = []
        # as triangles: MD's tracer refused the cuff's quads (each bent round the cylinder) and took the same cuff split into
        # triangles (2026-12-07)
        write_obj(OUT / f"{name}.obj", Vc, [t for f in Fn for t in ([f[0], f[1], f[2]], [f[0], f[2], f[3]])], UVc, name)
        # outline counter-clockwise from the top edge's start: top (sleeve), far side (self), bottom (free), near side (self)
        top = [(circ * k / NA, CUFF_LEN) for k in range(NA + 1)]
        pts = [[1000 * circ, 1000 * CUFF_LEN, 0]] + [[1000 * x, 1000 * CUFF_LEN, 2] for x, _ in top[::-1][1:-1]] +           [[0, 1000 * CUFF_LEN, 0], [1000 * circ * (1 - CUFF_TAPER) / 2, 0, 0]] + [[1000 * (circ * (1 - CUFF_TAPER) / 2 + circ * CUFF_TAPER * k / NA), 0, 2] for k in range(1, NA)] + [[1000 * circ * (1 + CUFF_TAPER) / 2, 0, 0]]
        names_ = ["c0", "c1", "c2", "c3"]
        runs = [sl, "self", "free", "self"]
        if "pattern mirrored" in did:
            pts, names_, runs = mirror_outl(pts, names_, runs)
        cid = [i for i, q in enumerate(pts) if q[2] == 0]
        # 3D: c0 top at k=NA, c1 top at k=0, c2 bottom k=0, c3 bottom k=NA (the same places as c1/c2 round the ring)
        CORNER3D[(name, "c0")] = Vc[NA].tolist()
        CORNER3D[(name, "c1")] = Vc[0].tolist()
        CORNER3D[(name, "c2")] = Vc[NL * (NA + 1)].tolist()
        CORNER3D[(name, "c3")] = Vc[NL * (NA + 1) + NA].tolist()
        # the sleeve's run ends sit at TIP on the coat (lifted LIFT off it); the cuff's at CUFF_PLACE: match by angle, so
        # give the sleeve's corners the cuff's places for the pairing below
        near = lambda q: int(np.argmin([np.linalg.norm(np.array(q) - Vc[k]) for k in range(NA + 1)]))
        OUTL[name] = dict(points=pts, corners=names_, ccw=True, runs=runs)
        RUNS[name] = runs
        # which sleeve corner goes with which cuff corner: both pairs sit at the slit, SLIT_GAP apart, so nearness can't
        # tell. Two pieces whose faces face the same way meet with their outlines running opposite ways along the seam (the
        # sleeve's first corner to the cuff's last, c1); facing opposite ways, first to first. Matched by nearness, one cuff
        # was sewn on turned and crumpled (2026-12-07). The two sleeves come out of flattening facing opposite ways.
        first_to_first = SLEEVE_FACING[sl] != facing          # the cuff's first corner, c0, is its top at k = NA
        CORNER3D[(sl, cn[i_free])] = (Vc[NA] if first_to_first else Vc[0]).tolist()
        CORNER3D[(sl, cn[(i_free + 1) % len(cn)])] = (Vc[0] if first_to_first else Vc[NA]).tolist()
        report.setdefault("cuff_pairing", {})[side] = dict(first_to_first=bool(first_to_first), sleeve=SLEEVE_FACING[sl], cuff=facing)
        sl_len = sum(np.linalg.norm(np.array(a) - np.array(b)) for a, b in zip(
            [q[:2] for q in OUTL[sl]["points"]], [q[:2] for q in OUTL[sl]["points"][1:] + OUTL[sl]["points"][:1]]))
        report.setdefault("cuffs", {})[side] = dict(cuff_mm=round(1000 * circ, 1), sleeve_end_mm=round(1000 * sleeve_end, 1), len_mm=1000 * CUFF_LEN,
                                                    slit_angle_deg=round(math.degrees(a0), 1))
        cidx = [i for i, q in enumerate(pts) if q[2] == 0]
        PIECES_PL.append(pl.Piece(name, [q[:2] for q in pts], {f"{names_[i]}-{runs[i]}": (cidx[i], cidx[(i + 1) % 4])
                                                                for i in range(4)}, grain=(0, 1)))
        for pc_ in PIECES_PL:
            if pc_.name == sl:
                pc_.edges = {k.replace("-free", f"-cuff_{side}"): v for k, v in pc_.edges.items()}

# ------------------------------------------------------------------------------------------------ the seams
# each run that sews to something, paired with the partner's run whose ends lie at the same places on the coat
SEAMS, used = [], set()
for a in OUTL:
    cn, ra = OUTL[a]["corners"], RUNS[a]
    for i in range(len(cn)):
        if ra[i] == "free" or (a, i) in used:
            continue
        _same = {"self": "self", "dart_a": "dart_b", "dart_b": "dart_a"}
        b = a if ra[i] in _same else ra[i]
        want = _same.get(ra[i], a)
        p1, p2 = np.array(CORNER3D[(a, cn[i])]), np.array(CORNER3D[(a, cn[(i + 1) % len(cn)])])
        best = None
        cb = OUTL[b]["corners"]
        for j in range(len(cb)):
            if RUNS[b][j] != want or (b, j) in used or (b == a and j == i):
                continue
            q1, q2 = np.array(CORNER3D[(b, cb[j])]), np.array(CORNER3D[(b, cb[(j + 1) % len(cb)])])
            for x1, x2, e in ((cb[j], cb[(j + 1) % len(cb)], np.linalg.norm(p1 - q1) + np.linalg.norm(p2 - q2)),
                              (cb[(j + 1) % len(cb)], cb[j], np.linalg.norm(p1 - q2) + np.linalg.norm(p2 - q1))):
                if best is None or e < best[0]:
                    best = (e, j, x1, x2)
        if best is None:
            print("NO PARTNER", a, i, ra[i])
            continue
        used |= {(a, i), (b, best[1])}
        SEAMS.append((a, cn[i], cn[(i + 1) % len(cn)], b, best[2], best[3]))
        print(f"SEAM {a} {cn[i]}~{cn[(i + 1) % len(cn)]} -> {b} {best[2]}~{best[3]} (ends {1000 * best[0]:.1f} mm apart)")

(OUT / "outlines.json").write_text(json.dumps(OUTL))
(OUT / "seams.json").write_text(json.dumps(SEAMS, indent=0))
def edge_name(piece, c1, c2):
    cn = OUTL[piece]["corners"]
    i = cn.index(c1)
    if cn[(i + 1) % len(cn)] != c2:
        i = cn.index(c2)
    return f"{cn[i]}-{RUNS[piece][i]}"


pat = pl.Pattern("Crosswind jacket", PIECES_PL,
                 [pl.Seam((a, edge_name(a, c1, c2)), (b, edge_name(b, d1, d2)), name=f"{a}-{b}")
                  for a, c1, c2, b, d1, d2 in SEAMS],
                 notes=dict(source="Larian HUM_F_CLT_Jacket_C, flattened", clear_mm=1000 * CLEAR, lift_mm=1000 * LIFT,
                            hem_top=HEM_TOP, band_mm=1000 * BAND_H))
problems, rows = pat.check(tolerance=3.0)
for r in rows:
    print("SEAMLEN", r)
for p in problems:
    print("PROBLEM", p)
pl.to_json(pat, PAT / "jacket.json")
pl.sheet(pat, str(PAT / "sheet.svg"), title="Crosswind jacket: Larian's coat pattern at our lines")
print("REPORT", json.dumps(report))
if NECK_MODE == "oval":
    (OUT / "neck-oval.json").write_text(json.dumps(NECK_OVAL, indent=1))
