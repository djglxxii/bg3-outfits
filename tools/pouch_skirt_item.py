"""Pattern Test Skirt (the blind-tailor pocket skirt, docs/pattern-from-description/pouch-skirt-build-sheet.md v3):
stage 8, assembly. The machinist's run 2 drape (accepted by the user at gate 7, 2026-12-15) made into a game item.

  tools\\bin\\blender.cmd --background reference/game/workbench/pattern-skirt.blend --python-exit-code 1
      --python tools/pouch_skirt_item.py -- [--save] [--no-export]

The drape keeps its shape. What this adds, by the build sheet's routes:
1. Read the OBJ into the workbench frame, weld the machinist's seams, face it out, take the fitting room's contact
   skin out (as tools/drape_to_item.py: 3 mm, never nearer than 2.2 mm).
2. Pleats, faked as shape: each strip is one pleat face, from its stitch-down line (its seam with the strip before)
   to its fold edge (its seam with the strip after). Each face stands out from its stitch-down line to its fold edge
   by the pleat's step, so the skirt reads as knife pleats all turning one way: a small step (a fold stitched shut)
   from the band down, opening below where the tailor stitched the pleats down (front 5 cm below the band, sides
   15, back 18) and growing towards the hem.
3. Thickness: leather 1.1 mm, band 2.0 mm, rolled lips on open edges.
4. Pocket face (modelled directly): a second layer over strip S14, the pocket back, its full width, ending 1.0 cm
   above the hem, laid flat over the pocket back's pleat step (as a face sewn on would lie), 2 mm out from it.
5. Rings (modelled directly): two light aluminium rings set into the pocket face, following it, 88 and 106 mm
   across, centres 5.6 and 16.6 cm below the band seam.
6. One object, smart-projected UVs, face tags for the texture (1 skirt, 2 band, 3 pocket, 4 rings).
7. Weights from the skin under it (torso and thighs), smoothed across the cloth, the middle shared between the legs
   (the Dragon Officer tunic's skirt, references/skinning.md "Short skinned skirts").
"""
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402
import mdlib  # noqa: E402
import skinlib as sl  # noqa: E402
import exportlib as xl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OBJ = ROOT / "reference/game/pattern-from-description/pocketskirt-run2/pocketskirt2-draped.obj"
PROJECT = ROOT / "projects/pattern-skirt"
NAME, ATTR, COLL = "PS_Skirt", "PS_Region", "PS_Skirt_Item"
TAG = dict(skirt=1, band=2, pocket=3, ring=4)
MM, CM = 0.001, 0.01
PULL, KEEP = 3.0 * MM, 2.2 * MM
STEP_MAX = 8.0 * MM                                  # the pleat's step at the hem, opened [mine]
STEP_MIN = 2.5 * MM                                  # a pleat stitched shut still shows its fold: about two layers [mine]
STITCH = (5.0, 15.0, 18.0)                           # cm below the band: front, sides, back (the tailor, pattern 3)
POCKET = "S14"
POCKET_GAP, POCKET_SHORT = 2.0 * MM, 1.0             # the pocket face's lift off its strip; cm it ends above the hem
RINGS = ((8.8, 5.6), (10.6, 16.6))                   # cm across, cm below the band seam (the tailor, pattern 3)
RING_TUBE = 2.0 * MM
LEATHER, BAND = 1.1 * MM, 2.0 * MM
SIGMA, MID_X = 0.035, 0.05                           # the Dragon Officer tunic's skirt numbers


def out(*a):
    print("OUT", *a, flush=True)


rig = bpy.data.objects["Armature"]
rig.data.pose_position = "REST"
bpy.context.view_layer.update()
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
for o in list(bpy.data.objects):
    if o.name.startswith(("PT_", "PS_")):
        bpy.data.objects.remove(o, do_unlink=True)
BV = [body.matrix_world @ v.co for v in body.data.vertices]
BT = BVHTree.FromPolygons(BV, [tuple(p.vertices) for p in body.data.polygons])
SOLE = min(v.z for v in BV)

# --- 1. read, weld, face out, take the contact skin out ------------------------------------------------------------
V0, VT, pieces, cur = [], [], [], None
for line in open(OBJ, encoding="utf-8", errors="replace"):
    if line.startswith("v "):
        X, Y, Z = (float(t) for t in line.split()[1:4])
        V0.append((X, Z, Y + SOLE))
    elif line.startswith("vt "):
        VT.append(tuple(float(t) for t in line.split()[1:3]))
    elif line[:2] in ("o ", "g "):
        cur = (line.split(None, 1)[1].strip(), [])
        pieces.append(cur)
    elif line.startswith("f "):
        c = [t.split("/") for t in line.split()[1:]]
        cur[1].append([int(t[0]) - 1 for t in c][::-1])
pieces = [p for p in pieces if p[1]]
names = [n for n, _ in pieces]
V0, VT = np.array(V0), np.array(VT)
key, verts, remap = {}, [], np.empty(len(V0), int)
for i, p in enumerate(V0):
    k = tuple(np.round(p, 5))
    if k not in key:
        key[k] = len(verts)
        verts.append(Vector(p))
    remap[i] = key[k]
faces, orig, piece_of = [], [], []
for pi, (_, F) in enumerate(pieces):
    for f in F:
        g = [int(remap[i]) for i in f]
        if len(set(g)) == len(g):
            faces.append(tuple(g))
            orig.append(tuple(f))
            piece_of.append(pi)
out(f"read {len(V0)} vertices, welded {len(verts)}, faces {len(faces)}, pieces {len(names)}")
score = np.zeros(len(names))
for f, pi in zip(faces, piece_of):
    a, b, c = (verts[i] for i in f[:3])
    ctr = (a + b + c) / 3
    q = BT.find_nearest(ctr)[0]
    score[pi] += (b - a).cross(c - a).dot(ctr - q) / max((ctr - q).length, 1e-9)
flip = score < 0
faces = [tuple(reversed(f)) if flip[pi] else f for f, pi in zip(faces, piece_of)]
orig = [tuple(reversed(f)) if flip[pi] else f for f, pi in zip(orig, piece_of)]
out("turned to face out:", [n for n, x in zip(names, flip) if x])
nb = defaultdict(set)
for f in faces:
    for k in range(len(f)):
        nb[f[k]].add(f[(k + 1) % len(f)])
        nb[f[(k + 1) % len(f)]].add(f[k])
gap0, D = [], []
for p in verts:
    q, n, _, d = BT.find_nearest(p)
    inside = (p - q).dot(n) < 0
    d = -d if inside else d
    gap0.append(d)
    u = (p - q).normalized() * (-1 if inside else 1) if abs(d) > 1e-7 else n
    D.append(u * (max(KEEP, d - PULL) - d))
for _ in range(4):
    D = [(D[i] + sum((D[j] for j in nb[i]), Vector())) / (1 + len(nb[i])) for i in range(len(verts))]
verts = [p + d for p, d in zip(verts, D)]
for _ in range(20):
    low = 0
    for i, p in enumerate(verts):
        q, n, _, d = BT.find_nearest(p)
        if (p - q).dot(n) < 0 or d < KEEP - 0.05 * MM:
            verts[i] = q + n * KEEP
            low += 1
    if not low:
        break
g0 = np.array(gap0) * 1000
out(f"gap to the skin as draped, mm: min {g0.min():.1f} median {np.median(g0):.1f} max {g0.max():.1f}; {PULL * 1000:.0f} taken out")
sh = ml.Part()
sh.verts, sh.faces = verts, faces
out("the sheet's own crossings, per round:", mdlib.untangle(sh))
verts = sh.verts

# --- 2. the pleats, faked as shape ----------------------------------------------------------------------------------
L3 = [(verts[f[0]] - verts[f[1]]).length for f in faces]
L2 = [float(np.linalg.norm(VT[o[0]] - VT[o[1]])) for o in orig]
SCALE = float(np.median(np.array(L3) / np.maximum(L2, 1e-12)))      # m per vt unit
uv_of = defaultdict(dict)                            # piece -> welded vertex -> flat place (m)
for f, o, pi in zip(faces, orig, piece_of):
    for a, b in zip(f, o):
        uv_of[pi].setdefault(a, VT[b] * SCALE)
users = defaultdict(set)
for f, pi in zip(faces, piece_of):
    for i in f:
        users[i].add(pi)
band_pi = {pi for pi, n in enumerate(names) if n.startswith("Band")}
strip = {n: pi for pi, n in enumerate(names) if n.startswith("S")}
order = sorted(strip)
step = np.zeros(len(verts))                          # outward step per welded vertex, m
stitched, info = {}, {}
fold = {}                                            # (strip, seam vertex) -> its fold edge's step, m
next_of = {}
for k, n in enumerate(order):
    pi = strip[n]
    prv, nxt = strip[order[k - 1]], strip[order[(k + 1) % len(order)]]
    next_of[pi] = nxt
    own = uv_of[pi]
    ids = list(own)
    P = np.array([own[i] for i in ids])
    L = np.array([own[i] for i in ids if prv in users[i]])
    C = np.array([own[i] for i in ids if nxt in users[i]])
    T = np.array([own[i] for i in ids if users[i] & band_pi])
    dl = np.min(np.linalg.norm(P[:, None] - L[None], axis=2), 1)
    dc = np.min(np.linalg.norm(P[:, None] - C[None], axis=2), 1)
    down = np.min(np.linalg.norm(P[:, None] - T[None], axis=2), 1) / CM
    t = dl / np.maximum(dl + dc, 1e-9)
    ctr = sum((verts[i] for i in ids), Vector()) / len(ids)
    phi = abs(math.degrees(math.atan2(ctr.x, ctr.y)))  # 0 at centre front (+y), 180 at centre back
    s = STITCH[0] + (STITCH[1] - STITCH[0]) * min(phi, 90) / 90 + (STITCH[2] - STITCH[1]) * max(phi - 90, 0) / 90
    length = float(down.max())
    for i, tt, dd in zip(ids, t, down):
        top = min(1.0, dd / 1.0)                    # sewn into the band: no step at the band seam
        r = min(1.0, max(0.0, dd - s) / 4.0)
        r = r * r * (3 - 2 * r)
        frac = max(0.0, dd - s) / max(length - s, 1e-6)
        opened = r * (0.45 + 0.55 * frac)
        full = top * (STEP_MIN + (STEP_MAX - STEP_MIN) * opened)
        if nxt in users[i]:                          # the fold edge: on the seam line itself, this face's copy
            fold[pi, i] = full
        elif prv not in users[i]:                    # the seam with the face before is this face's root: no step
            step[i] = max(step[i], full * tt)
    info[n] = (round(phi), round(s, 1), round(length, 1))
    if n == POCKET:
        stitched["pocket"] = (pi, own, t, down, ids, length, (dl + dc) / CM)
out("strips (angle from front, stitched cm, length cm):", info)
N0 = ml.sheet_normals(verts, faces)
for _ in range(2):
    N0 = [(N0[i] + sum((N0[j] for j in nb[i]), Vector())).normalized() for i in range(len(verts))]
PRE = list(verts)                                    # the sheet before the pleat steps
verts = [p + n * s for p, n, s in zip(verts, N0, step)]
# Each fold edge is a crisp step on the machinist's seam line (smooth, where the strips were sewn): the strip's own
# copy of each seam vertex stands out by the fold's step, and a narrow wall drops from it to the next face's root.
dup = {}
for (pi, i), s in fold.items():
    if s > 0.3 * MM:
        dup[pi, i] = len(verts)
        verts.append(PRE[i] + N0[i] * s)
FACES = [tuple(dup.get((pi, i), i) for i in f) for f, pi in zip(faces, piece_of)]
PIECE = list(piece_of)
edges_of = defaultdict(set)
for f, pi in zip(faces, piece_of):
    for j in range(len(f)):
        edges_of[pi].add((f[j], f[(j + 1) % len(f)]))
walls = 0
for f, pi in zip(faces, piece_of):
    if pi not in next_of:
        continue
    nx = next_of[pi]
    for j in range(len(f)):
        a, b = f[j], f[(j + 1) % len(f)]
        if (b, a) not in edges_of[nx]:
            continue
        a2, b2 = dup.get((pi, a), a), dup.get((pi, b), b)
        q = [b2, a2, a, b]
        q = [v for k_, v in enumerate(q) if v != q[k_ - 1]] if (a2 == a) != (b2 == b) else q
        if len(set(q)) >= 3:
            FACES.append(tuple(q))
            PIECE.append(pi)
            walls += 1
out(f"pleat step: {int((step > 0).sum())} face vertices, most {step.max() * 1000:.1f} mm; "
    f"{len(dup)} fold-edge vertices, most {max(fold.values()) * 1000:.1f} mm; {walls} wall faces")

# --- 3. thickness ---------------------------------------------------------------------------------------------------
sheet = ml.Part()
sheet.verts, sheet.faces = verts, FACES
sheet.tags = [TAG["band"] if pi in band_pi else TAG["skirt"] for pi in PIECE]
tk = np.full(len(verts), LEATHER)
for f, pi in zip(FACES, PIECE):
    if pi in band_pi:
        for i in f:
            tk[i] = BAND


def thicken(sheet, tk, label):
    verts = sheet.verts
    edge_n = defaultdict(int)
    nb = defaultdict(set)
    for f in sheet.faces:
        for k in range(len(f)):
            edge_n[frozenset((f[k], f[(k + 1) % len(f)]))] += 1
            nb[f[k]].add(f[(k + 1) % len(f)])
            nb[f[(k + 1) % len(f)]].add(f[k])
    rim = {i for e, c in edge_n.items() if c == 1 for i in e}
    for rnd in range(12):
        N = ml.sheet_normals(verts, sheet.faces)
        for _ in range(3):
            N = [(N[i] + sum((N[j] for j in nb[i]), Vector())).normalized() for i in range(len(verts))]
        sheet.verts = verts
        part, side = ml.thick_sheet(sheet, list(tk), lip=4, normals=N)
        tri = [(f[0], f[k], f[k + 1]) for f in part.faces for k in range(1, len(f) - 1)]
        t_ = BVHTree.FromPolygons(part.verts, tri, all_triangles=True)
        prs = [(a, b) for a, b in t_.overlap(t_) if a < b and not set(tri[a]) & set(tri[b])]
        bad = {v % len(verts) for a, b in prs for v in tri[a] + tri[b] if v < 2 * len(verts)}
        out(f"{label} thickness round {rnd}: {len(prs)} crossing pairs at {len(bad)} vertices")
        if not prs:
            return part
        zone = set(bad)
        for _ in range(2):
            zone |= {j for i in zone for j in nb[i]}
        for i in bad:
            tk[i] = max(0.6 * MM, tk[i] * 0.8)
        for _ in range(2):
            P = {i: sum((verts[j] for j in nb[i]), Vector()) / len(nb[i]) for i in zone if i not in rim}
            for i, q in P.items():
                verts[i] = verts[i].lerp(q, 0.5)
    raise SystemExit(f"{label}: still crosses itself")


skirt_part = thicken(sheet, tk, "skirt")
SV = verts                                           # the skirt's sheet (its inner face), for the pocket and rings

# --- 4. the pocket face ---------------------------------------------------------------------------------------------
pi, own, t, down, ids, length, wid = stitched["pocket"]
pocket_faces = [f for f, q in zip(faces, piece_of) if q == pi]
loc = {i: k for k, i in enumerate(ids)}
TD = np.stack([t, down], 1)                          # (across 0..1, cm below the band) per vertex of the strip
tris2 = [(loc[f[0]], loc[f[j]], loc[f[j + 1]]) for f in pocket_faces for j in range(1, len(f) - 1)]
PN = ml.sheet_normals(PRE, faces)  # the original faces, on the sheet before the steps
STEP14 = np.array([step[i] for i in ids])


def lift(dd):
    """The pocket back's pleat step at this height (its highest), m: the pocket face lies flat over it."""
    return float(STEP14[np.abs(down - dd) < 0.8].max(initial=0.0))



def on_strip(tt, dd):
    """The skirt sheet's point (and normal) at (across, cm below the band) on the pocket strip."""
    p = np.array([tt, dd])
    best = None
    for a, b, c in tris2:
        A, B, C = TD[a], TD[b], TD[c]
        m = np.array([B - A, C - A]).T
        if abs(np.linalg.det(m)) < 1e-12:
            continue
        u, v = np.linalg.solve(m, p - A)
        w = min(1 - u - v, u, v)
        if best is None or w > best[0]:
            best = (w, a, b, c, u, v)
    _, a, b, c, u, v = best
    ia, ib, ic = ids[a], ids[b], ids[c]
    q = PRE[ia] * (1 - u - v) + PRE[ib] * u + PRE[ic] * v
    n = (PN[ia] * (1 - u - v) + PN[ib] * u + PN[ic] * v).normalized()
    return q, n


NU, NV = 14, 34
end = length - POCKET_SHORT
grid, gn = {}, {}
for j in range(NV + 1):
    for i in range(NU + 1):
        q, n = on_strip(0.02 + 0.96 * i / NU, 0.15 + (end - 0.15) * j / NV)
        grid[i, j], gn[i, j] = q + n * lift(0.15 + (end - 0.15) * j / NV), n
pk = ml.Part()
pk.add([grid[i, j] + gn[i, j] * (LEATHER + POCKET_GAP) for j in range(NV + 1) for i in range(NU + 1)],
       [(j * (NU + 1) + i, j * (NU + 1) + i + 1, (j + 1) * (NU + 1) + i + 1, (j + 1) * (NU + 1) + i)
        for j in range(NV) for i in range(NU)], [TAG["pocket"]] * (NU * NV))
c0 = sum(pk.verts, Vector()) / len(pk.verts)
f0 = pk.faces[len(pk.faces) // 2]
nrm = (pk.verts[f0[1]] - pk.verts[f0[0]]).cross(pk.verts[f0[3]] - pk.verts[f0[0]])
q = BT.find_nearest(c0)[0]
if nrm.dot(c0 - q) < 0:
    pk.faces = [tuple(reversed(f)) for f in pk.faces]
pocket_part = thicken(pk, np.full(len(pk.verts), LEATHER), "pocket")

# --- 5. the rings ---------------------------------------------------------------------------------------------------
rings = ml.Part()
for across, below in RINGS:
    R = across / 2 * CM - RING_TUBE
    pts = []
    for k in range(72):
        a = 2 * math.pi * k / 72
        dd = below + R / CM * math.sin(a)
        width = float(np.mean(wid[np.abs(down - dd) < 0.6]))
        tt = 0.5 + R / CM * math.cos(a) / width
        p, n = on_strip(tt, dd)
        pts.append((p + n * (lift(dd) + LEATHER + POCKET_GAP + LEATHER + 1.0 * MM), n))
    M = len(pts)
    S = 8
    base = len(rings.verts)
    vs = []
    for k, (p, n) in enumerate(pts):
        tg = (pts[(k + 1) % M][0] - pts[k - 1][0]).normalized()
        bn = tg.cross(n).normalized()
        nn = bn.cross(tg).normalized()
        for s_ in range(S):
            b = 2 * math.pi * s_ / S
            vs.append(p + (nn * math.cos(b) + bn * math.sin(b)) * RING_TUBE)
    fs = [(base + k * S + s_, base + k * S + (s_ + 1) % S, base + ((k + 1) % M) * S + (s_ + 1) % S,
           base + ((k + 1) % M) * S + s_) for k in range(M) for s_ in range(S)]
    rings.verts += vs
    rings.faces += fs
    rings.tags += [TAG["ring"]] * len(fs)
# a tube's faces must face out of the tube
fx = rings.faces[0]
cen = sum(rings.verts[:8], Vector()) / 8
nrm = (rings.verts[fx[1]] - rings.verts[fx[0]]).cross(rings.verts[fx[3]] - rings.verts[fx[0]])
if nrm.dot(rings.verts[fx[0]] - cen) < 0:
    rings.faces = [tuple(reversed(f)) for f in rings.faces]

# --- 6. one object -------------------------------------------------------------------------------------------------
whole = ml.Part()
for p in (skirt_part, pocket_part, rings):
    whole.extend(p)
obj, tris = ml.make_object(NAME, whole, COLL, NAME + "_Mat", tag_attr=ATTR, provisional_uv=True)
out(f"{NAME}: {tris} triangles, {len(whole.verts)} vertices")
me = obj.data
me.calc_loop_triangles()
TV = [v.co.copy() for v in me.vertices]
TT = [tuple(t.vertices) for t in me.loop_triangles]
tt_ = BVHTree.FromPolygons(TV, TT, all_triangles=True)
prs = [(i, j) for i, j in tt_.overlap(tt_) if i < j and not set(TT[i]) & set(TT[j])]
reg = me.attributes[ATTR].data
cl = defaultdict(int)
for i, j in prs:
    cl[tuple(sorted((reg[me.loop_triangles[i].polygon_index].value, reg[me.loop_triangles[j].polygon_index].value)))] += 1
out(f"crossing pairs at rest: {len(prs)}", dict(cl))
where = defaultdict(int)
for i, j in prs:
    a, b = reg[me.loop_triangles[i].polygon_index].value, reg[me.loop_triangles[j].polygon_index].value
    if {a, b} == {1, 3}:
        c = sum((TV[v] for v in TT[i]), Vector()) / 3
        where[(round(c.x * 100), round(c.z * 100))] += 1
out("skirt/pocket crossings at (x cm, z cm):", sorted(where.items()))
gaps = []
for v in TV:
    q, n, _, d = BT.find_nearest(v)
    gaps.append(-d if (v - q).dot(n) < 0 else d)
gaps = np.array(gaps) * 1000
out(f"gap to the skin, mm: min {gaps.min():.2f} median {np.median(gaps):.1f}")
uvl = me.uv_layers.active
cache = ROOT / "reference/game/workbench/build-pattern-skirt"
cache.mkdir(parents=True, exist_ok=True)
np.savez(cache / "uv.npz", uv=np.array([[tuple(uvl.data[i].uv) for i in t.loops] for t in me.loop_triangles]),
         group=np.array([reg[t.polygon_index].value for t in me.loop_triangles]))

# --- 7. weights -----------------------------------------------------------------------------------------------------
src = sl.SkinSource(body, lambda tri, c: abs(c.x) < 0.30 and 0.70 < c.z < 1.25)
P = [obj.matrix_world @ v.co for v in me.vertices]
raw = [sl.finish(src.weights_at(p)) for p in P]
W = sl.spatial_smooth(P, raw, SIGMA)


def swap(b):
    for a_, c_ in (("_L_", "_R_"), ("_R_", "_L_")):
        if a_ in b:
            return b.replace(a_, c_)
    if b.endswith("_L"):
        return b[:-2] + "_R"
    if b.endswith("_R"):
        return b[:-2] + "_L"
    return b


for k, p in enumerate(P):
    m = float(np.clip((MID_X - abs(p.x)) / (MID_X - 0.02), 0, 1))
    m = 0.5 * m * m * (3 - 2 * m)
    if m > 0:
        W[k] = sl.mix(W[k], {swap(b): x for b, x in W[k].items()}, m)
W = [sl.finish(w) for w in W]
sl.bind(obj, rig, W)
out(sl.summary(obj, W))

if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    out("saved", bpy.data.filepath)
if "--no-export" not in ARGS:
    # the rings are set into the pocket face, half sunk in the leather: their crossings with it are by design
    res = xl.export_item(PROJECT, (COLL,), [("Body", [NAME])], body="HUM_F", material=NAME + "_Export",
                         joints=({"Body": cl.get((3, 4), 0)}, {}) if set(cl) <= {(3, 4)} else ({}, {}))
    out("exported", res)
