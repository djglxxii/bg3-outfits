"""Mosh Pit stage 3: the crop top, its frayed edges and its emblems (rebuilt from nothing, 2026-11-29).

Objects first (docs/reference-pack-workflow.md, rule 1; projects/mosh-pit/reference/pack/objects.md rows 1-5):
- the top is a tube of cloth round the chest and over the shoulders, CUT by flat cuts: a level hem, a plane through
  each shoulder for the armhole, two planes meeting in a V at the front of the neck, a scoop at the back;
- the frayed edges are separate thread pieces along every cut (the user: "separate thread pieces for the frayed
  edges");
- each emblem is a rigid disc made on its own at its real size, then pinned on (the user: "an object is a separate
  thing that exists outside of the other thing it gets worn with. the shirt emblems will be similar").

The tube: the cloth is found from the chest's centre outward (the torso without the arms), stands EASE off the skin
and is drawn taut over hollows about 5 cm wide (the cleavage), as a stretched knit lies. The cuts are functions of a
point's own place in space; the grid's cells are clipped on them, so every edge lies in its cut.

Readings (cm above the sole, cm from the centre line; projects/mosh-pit/reference/pack, front, back and left views
with a 1 cm grid): hem 125.3; V point 143.0 on the centre line, its edges through (7.8, 156); back neck 154.5 across
the middle 14 cm; armhole edge 13.2 out at 153.5, 14.7 out at the underarm 139.5 in front, about 11.5 out at 148 on
the back. Emblems (front view): metal buttons 3.2 cm at (-9.5, 147.3), 2.6 at (-11.0, 143.8), 3.3 at (-10.1, 140.5);
rainbow button 4.0 at (-6.7, 143.9); anarchy badge 6.8 at (8.5, 143.0). Her right is negative.

Objects (collection MP_Top, material MP_Top, tags in MP_Region): MP_CropTop 40 (its cut edge 41), MP_TopThreads 44, MP_Emblems (face
50, rim 51, back 52; the emblem's number in MP_Emblem). Flat emblems for looking at: MP_EmblemsFlat in MP_Flat.

  blender.cmd --background reference/game/workbench/mosh-pit.blend --python-exit-code 1
      --python tools/create_mosh_pit_crop_top.py -- [--save]
"""
import json
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402
sys.path.insert(0, str(ROOT / "tools"))
import mp_objlib as ob  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
T0 = time.time()
MM, CM, H0 = 0.001, 0.01, 0.0068
REVIEW = ROOT / "projects/mosh-pit-top/review"
report = {}
Z = lambda h_cm: h_cm * CM - H0                                # height above the sole (cm) to world z

# ---- the torso without the arms -------------------------------------------------------------------------------
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BV, BF = ml.world_mesh(body, triangles=True)
arm_groups = {g.index for g in body.vertex_groups if any(k in g.name for k in ("Shoulder", "Elbow", "Wrist", "Finger"))}
arm_w = [sum(g.weight for g in v.groups if g.group in arm_groups) for v in body.data.vertices]
torso_F = [f for f in BF if max(arm_w[i] for i in f) < 0.5]
TORSO = BVHTree.FromPolygons([tuple(v) for v in BV], torso_F, all_triangles=True)
SKIN = BVHTree.FromPolygons([tuple(v) for v in BV], BF, all_triangles=True)

# ---- the tube: cloth found from the chest's centre outward ----------------------------------------------------
EASE = 5.0                                                     # mm off the skin [mine: a thick cloth, the user 2026-11-29]
C = Vector((0.0, -0.012, Z(136.0)))                             # low enough that the hem at the hollow of the back is in reach
NT, NP = 144, 116                                              # columns round, rows up
TH = [math.tau * j / NT for j in range(NT)]
PS = np.radians(np.linspace(-80.0, 78.0, NP))           # down past the hem at the back, up past the shoulders


def direction(th, ps):
    return Vector((math.sin(th) * math.cos(ps), math.cos(th) * math.cos(ps), math.sin(ps)))


LOWEST = Z(125.3) - 0.03                                       # nothing under the hem is the top's to lie on
Rr = np.full((NP, NT), np.nan)
for i, ps in enumerate(PS):
    for j, th in enumerate(TH):
        d = direction(th, ps)
        o, far = C + d * 0.7, 0.7                              # from outside in: the outermost skin on this ray that the
        for _ in range(5):                                     # top could lie on (a steep ray down the back meets the seat first)
            hit = TORSO.ray_cast(o, -d, far)
            if hit[0] is None:
                break
            if hit[1].dot(d) > 0.05 and hit[0].z > LOWEST:     # a face turned away is the inside, seen through the arm's hole
                Rr[i, j] = (hit[0] - C).length
                break
            o = hit[0] - d * 1e-4
            far = (o - C).length
# The tube is whole before it is cut. Where the arm leaves the torso there is no skin for a ray to find, and a cut
# through that gap came out ragged. The gap is filled from its rim inward and smoothed, as a sleeve's cap would
# close it; the cloth is free there (nothing under it), and the armhole's flat cut then takes an oval out of whole cloth.
gap = np.isnan(Rr)
fill = Rr.copy()
for _ in range(400):
    if not np.isnan(fill).any():
        break
    nb = [np.roll(fill, 1, 1), np.roll(fill, -1, 1), np.vstack([fill[:1], fill[:-1]]), np.vstack([fill[1:], fill[-1:]])]
    ok = [~np.isnan(n) for n in nb]
    cnt = sum(o.astype(float) for o in ok)
    mean = sum(np.where(o, n, 0.0) for n, o in zip(nb, ok)) / np.maximum(cnt, 1)
    fill = np.where(np.isnan(fill) & (cnt > 0), mean, fill)
for _ in range(150):
    mean = (np.roll(fill, 1, 1) + np.roll(fill, -1, 1) + np.vstack([fill[:1], fill[:-1]]) + np.vstack([fill[1:], fill[-1:]])) / 4
    fill = np.where(gap, mean, fill)
Rr = fill
report["tube_cells_closed_over_the_arms"] = int(gap.sum())

# No nipple outlines (the user, 2026-11-29: "this material is rather thick so I would not show nipple outlines for this
# one"). Over the bust the skin the cloth lies on is first "opened": every bump narrower than about 25 mm is taken
# off (the smallest of its neighbourhood, then the largest of that), which removes each nipple and leaves the breast.
# The cloth's ease is what keeps it clear of the skin there (checked below).
def window(a, rows, cols, f):
    out = a.copy()
    for di in range(-rows, rows + 1):
        sh = np.vstack([a[:1]] * max(di, 0) + [a[max(-di, 0):a.shape[0] - max(di, 0)]] + [a[-1:]] * max(-di, 0))
        for dj in range(-cols, cols + 1):
            out = f(out, np.roll(sh, dj, 1))
    return out


TT, PP = np.meshgrid(np.array(TH), PS)
front = np.cos(TT) > 0.55                                       # within about 55 degrees of straight ahead
hgt = (C.z + np.nan_to_num(Rr, nan=0.0) * np.sin(PP) + H0) / CM
bust = front & (hgt > 131.0) & (hgt < 147.0)
opened = window(window(Rr, 2, 1, np.fmin), 2, 1, np.fmax)        # bumps under about 14 mm across: the nipple, 6.6 mm tall
bump = float(np.nanmax(np.where(bust, Rr - opened, 0.0)))
report["nipple_bump_removed_mm"] = round(bump / MM, 1)
skin_true = Rr.copy()
Rr = np.where(bust, np.fmin(Rr, opened), Rr)
# The cloth must still clear the real skin at the tip. Over the bust it stands off by the bump's height and 1 mm, the
# same everywhere there and fading to EASE round it, so the breast is 2-3 mm fuller and nothing prints through.
soft = bust.astype(float)
for _ in range(10):
    soft = (soft + np.roll(soft, 1, 1) + np.roll(soft, -1, 1) + np.vstack([soft[:1], soft[:-1]]) + np.vstack([soft[1:], soft[-1:]])) / 5
ease = EASE * MM + np.maximum(0.0, bump + 1.0 * MM - EASE * MM) * np.clip(soft * 1.6, 0, 1)
obst = np.fmax(Rr + ease, skin_true + 1.0 * MM)
obst = np.where(gap, 0.0, obst)                                 # nothing holds the cloth out where the arm's root was
taut = np.where(gap, Rr + EASE * MM, obst)


def relax(t, rounds, across_only, where=None):
    """A stretched cloth: each point eased toward its neighbours, never inside the body's ease. across_only: toward
    its neighbours round the chest only, so the cloth spans the hollow between the breasts without tenting under them.
    where: only these cells move."""
    for _ in range(rounds):
        pad = np.where(np.isnan(t), obst, t)
        nb = [np.roll(pad, 1, 1), np.roll(pad, -1, 1)]
        if not across_only:
            nb += [np.vstack([pad[:1], pad[:-1]]), np.vstack([pad[1:], pad[-1:]])]
        ok = [~np.isnan(n) for n in nb]
        tot = sum(np.where(o, n, 0.0) for n, o in zip(nb, ok))
        cnt = sum(o.astype(float) for o in ok)
        mean = np.where(cnt > 0, tot / np.maximum(cnt, 1), pad)
        new = np.fmax(obst, 0.5 * pad + 0.5 * mean)
        t = new if where is None else np.where(where, new, t)
    return t


# Cloth hangs; it does not stick to the skin (the user, 2026-11-29, of a first top that wrapped up into the armpit:
# "you might be laying things on top of the skin instead of them naturally hanging off. remember clothing doesn't
# stick to the skin"). Round the chest it spans the cleavage; then everywhere it is drawn a little taut up and down
# as well; and at each side, from the shoulder to the hem, it is drawn fully taut, so the side of the top runs
# straight from the bust and the back to the hem and never follows the hollow under the arm.
side = np.abs(np.sin(TT)) > 0.62
taut = relax(relax(taut, 60, True), 10, False)
taut = relax(taut, 90, False, where=side)
taut = relax(taut, 6, False)
PTS = [[C + direction(TH[j], PS[i]) * taut[i, j] for j in range(NT)] for i in range(NP)]

# ---- the cuts: each is a function of a point's own place, positive on the cloth that stays -----------------------
HEM = 125.3
V_POINT, V_SLOPE = 143.0, (156.0 - 143.0) / 7.8                # cm up per cm out
BACK_NECK, BACK_Y, BACK_LEAN = 154.5, -95.0, 0.0467          # the back neck: one plane, 154.5 cm at the spine (y -95 mm), rising forward
# The armhole is ONE flat cut through the tube where the shoulder leaves it, so its edge is a flat oval (the user,
# 2026-11-29: "These should be oval cut outs ... a nice wide opening that doesn't go up inside the arm pit"). The
# plane leans: further out low down, further in toward the back. [pack: its foot at 139.5 cm; the strap's edge
# 13.2 cm out at 153.5 in front and about 11.6 at 148 on the back; 15 cm from front to back in the left view]
ARM_X, ARM_Z, ARM_DZ, ARM_DY, ARM_Y0 = 14.2, 139.5, -0.075, 0.0154, 50.0   # cm out at the foot; per cm up; per mm forward
Y_RIDGE = -0.02                                                # the shoulder's ridge


def keep(p):
    x, y, h = abs(p.x) / CM, p.y / MM, (p.z + H0) / CM
    hem = (h - HEM) * CM
    arm = (ARM_X + ARM_DZ * (h - ARM_Z) + ARM_DY * (y - ARM_Y0) - x) * CM
    if p.y > Y_RIDGE:
        neck = (V_POINT + V_SLOPE * x - h) * CM
    else:
        neck = min((BACK_NECK + BACK_LEAN * (y - BACK_Y) - h) * CM, (V_POINT + V_SLOPE * max(x, 7.8) - h) * CM)
    return min(hem, arm, neck)


SV = [[keep(p) if p is not None else -1.0 for p in row] for row in PTS]
top = ml.Part()
vid, eid = {}, {}


def corner(i, j):
    k = (i, j % NT)
    if k not in vid:
        vid[k] = len(top.verts)
        top.verts.append(PTS[k[0]][k[1]].copy())
    return vid[k]


def crossing(a, b):
    """The point where the cut passes between two grid points (one kept, one not), found on the cloth itself."""
    a, b = (a[0], a[1] % NT), (b[0], b[1] % NT)
    k = (a, b) if a < b else (b, a)
    if k not in eid:
        pa, pb = PTS[a[0]][a[1]], PTS[b[0]][b[1]]
        if pb is None:                                         # the neighbour is off the torso: stop at the last cloth
            q = pa.copy()
        else:
            lo, hi = (0.0, 1.0) if SV[a[0]][a[1]] >= 0 else (1.0, 0.0)
            for _ in range(18):
                mid = (lo + hi) / 2
                if keep(pa.lerp(pb, mid)) >= 0:
                    lo = mid
                else:
                    hi = mid
            if (lo if SV[a[0]][a[1]] >= 0 else 1 - lo) < 0.06:  # the cut passes within 6% of a kept corner: use the corner,
                eid[k] = corner(*(a if SV[a[0]][a[1]] >= 0 else b))   # or the cell leaves a sliver that flips in the UVs
                return eid[k]
            q = pa.lerp(pb, lo)
        eid[k] = len(top.verts)
        top.verts.append(q)
    return eid[k]


for i in range(NP - 1):
    for j in range(NT):
        cell = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
        vals = [SV[a][b % NT] for a, b in cell]
        if max(vals) < 0:
            continue
        poly = []
        for k in range(4):
            a, b = cell[k], cell[(k + 1) % 4]
            sa, sb = vals[k], vals[(k + 1) % 4]
            if sa >= 0:
                poly.append(corner(*a))
            if (sa >= 0) != (sb >= 0):
                poly.append(crossing(a, b) if sa >= 0 else crossing(b, a))
        poly = [v for n, v in enumerate(poly) if v != poly[n - 1]]
        if len(poly) >= 3:
            pa, pb, pc = (top.verts[v] for v in poly[:3])
            if (pb - pa).cross(pc - pa).dot(pa - C) < 0:
                poly = poly[::-1]
            # a clipped cell with five or six corners is split here, into a quad and triangles: left whole, Blender
            # splits it its own way at export, and two of them came out back to front in the UVs
            parts = [poly] if len(poly) <= 4 else [poly[:4]] + [[poly[0], poly[k], poly[k + 1]] for k in range(3, len(poly) - 1)]
            for part_ in parts:
                top.faces.append(tuple(part_))
                top.tags.append(40)

# ---- the frayed edges: thread pieces along every cut ---------------------------------------------------------
THREAD = 9.0                                                   # mm [pack: frayed 0.5-1.5 cm]
count = {}
for f in top.faces:
    for a, b in zip(f, f[1:] + f[:1]):
        count[(min(a, b), max(a, b))] = count.get((min(a, b), max(a, b)), 0) + 1
threads = ml.Part()
edge_len = 0.0
out_dir, bedges = {}, []
for f in top.faces:
    cen = sum((top.verts[v] for v in f), Vector()) / len(f)
    for a, b in zip(f, f[1:] + f[:1]):
        if count[(min(a, b), max(a, b))] != 1:
            continue
        pa, pb = top.verts[a], top.verts[b]
        edge_len += (pa - pb).length
        along = (pb - pa).normalized()
        out = ((pa + pb) / 2 - cen)
        out = (out - along * out.dot(along)).normalized()       # away from the cloth, in its plane
        for v in (a, b):
            out_dir[v] = out_dir.get(v, Vector()) + out
        bedges.append((a, b))
# one thread direction per edge point, evened along the edge so neighbouring cards never cross, shorter where the
# edge turns sharply (the point of the V, the strap's corners)
nbrs = {}
for a_, b_ in bedges:
    nbrs.setdefault(a_, []).append(b_)
    nbrs.setdefault(b_, []).append(a_)
disp = {}
for v, o in out_dir.items():
    p_ = top.verts[v]
    nrm = (p_ - C).normalized()
    sharp = o.length / 2.0                                       # 1 on a straight edge, less at a corner
    droop = (o.normalized() + Vector((0, 0, -0.35)) + nrm * 0.05).normalized()
    disp[v] = droop * (THREAD * MM * max(0.35, sharp))
for _ in range(6):
    disp = {v: (d * 2 + sum((disp[n] for n in nbrs[v]), Vector())) / (2 + len(nbrs[v])) for v, d in disp.items()}
tip = {}
for v, d in disp.items():
    p_ = top.verts[v]
    nrm = (p_ - C).normalized()
    q = p_ + d + nrm * (1.2 * MM)
    hit = SKIN.find_nearest(q)
    if hit[0] is not None and (q - hit[0]).dot(hit[1]) < 1.5 * MM:
        q = q + hit[1] * (1.5 * MM - (q - hit[0]).dot(hit[1]))
    tip[v] = (len(threads.verts), len(threads.verts) + 1)
    threads.verts += [p_ + nrm * (0.8 * MM), q]
for a_, b_ in bedges:
    face = (tip[a_][0], tip[b_][0], tip[b_][1], tip[a_][1])
    pa, pb, qb = (threads.verts[k] for k in face[:3])
    if (pb - pa).cross(qb - pa).dot(pa - C) < 0:
        face = face[::-1]
    threads.faces.append(face)
    threads.tags.append(44)

# the cloth's thickness at every cut: the edge turned in, so a cut shows a thick cloth's edge and not a sheet's
CLOTH_T = 1.8                                                    # mm [mine: "this material is rather thick", the user]
lipv = {}
for v, o in out_dir.items():
    p_ = top.verts[v]
    nrm = (p_ - C).normalized()
    lipv[v] = len(top.verts)
    top.verts.append(p_ - nrm * (CLOTH_T * MM) - o.normalized() * (0.4 * MM))
for a_, b_ in bedges:
    face = (a_, b_, lipv[b_], lipv[a_])
    pa, pb, pc = (top.verts[k] for k in face[:3])
    want = out_dir[a_] + out_dir[b_]                             # the edge's face looks away from the cloth
    top.faces.append(face if (pb - pa).cross(pc - pa).dot(want) >= 0 else face[::-1])
    top.tags.append(41)
# a thread card that would cut through another, or through the cloth, is left out (a few at the sharpest corners)
_tv = [tuple(v) for v in threads.verts]
_tt = BVHTree.FromPolygons(_tv, threads.faces)
_ct = BVHTree.FromPolygons([tuple(v) for v in top.verts], top.faces)
drop = {j for i, j in _tt.overlap(_tt) if i < j and not set(threads.faces[i]) & set(threads.faces[j])}
drop |= {i for i, _ in _tt.overlap(_ct)}
threads.faces = [f for k, f in enumerate(threads.faces) if k not in drop]
threads.tags = threads.tags[:len(threads.faces)]
report["thread_cards"] = dict(kept=len(threads.faces), left_out=len(drop))
report["cut_edges_mm"] = round(edge_len / MM, 1)

made, tris = {}, {}


def finish(name, part, coll="MP_Top", sharp=None, extra=None):
    ob.weld(part)
    ml.tidy(part)
    obj, n = ml.make_object(name, part, coll, "MP_Top", tag_attr="MP_Region", sharp_angle=sharp)
    made[name], tris[name] = part, n
    return obj


finish("MP_CropTop", top)
finish("MP_TopThreads", threads)
TOPV, TOPF = ml.world_mesh(bpy.data.objects["MP_CropTop"], True)
TOP_BVH = BVHTree.FromPolygons(TOPV, TOPF, all_triangles=True)

# ---- the emblems: each made flat on its own, then pinned on ------------------------------------------------------
# (name, diameter mm, thickness mm, x cm, height cm) [pack, front view]
EMBLEMS = (("button_a", 32.0, 3.0, -9.5, 147.3), ("button_b", 26.0, 3.0, -11.0, 143.8), ("button_c", 33.0, 3.0, -10.1, 140.5),
           ("rainbow", 40.0, 3.5, -6.7, 143.9), ("anarchy", 68.0, 4.0, 9.2, 147.0))   # the anarchy badge 4 cm higher than the pack's
# (8.5, 143.0): the user, 2026-11-29, "move the anarchist emblem ... up a bit closer to the shoulder area" [4 cm is mine]
SEG, RIM = 40, 0.82                                             # the face is flat to 82% of the radius, then rolls over


def disc(d_mm, t_mm):
    """A pin-back button in its own space: x, y across it, z out of its face; its back at z 0."""
    r, t = d_mm / 2 * MM, t_mm * MM
    part = ml.Part()
    ring = lambda rad, z: [Vector((rad * math.cos(math.tau * k / SEG), rad * math.sin(math.tau * k / SEG), z)) for k in range(SEG)]
    centre, face, edge, back = Vector((0, 0, t)), ring(r * RIM, t), ring(r, t * 0.45), ring(r * 0.94, 0.0)
    for k in range(SEG):
        j = (k + 1) % SEG
        part.add([centre, face[k], face[j]], [(0, 1, 2)], [50])
        part.add([face[k], edge[k], edge[j], face[j]], [(0, 1, 2, 3)], [51])
        part.add([edge[k], back[k], back[j], edge[j]], [(0, 1, 2, 3)], [52])
    return part


worn, flat = ml.Part(), ml.Part()
x_flat = 0.0
placed = {}
for n, (name, d_mm, t_mm, x_cm, h_cm) in enumerate(EMBLEMS):
    part = disc(d_mm, t_mm)
    flat.add([Vector((v.x + x_flat + d_mm / 2 * MM, v.y + 0.75, v.z)) for v in part.verts], part.faces, part.tags)
    x_flat += (d_mm + 12) * MM
    # pinned: its centre on the cloth where the front view shows it, its face square to the cloth there, lifted so
    # that its whole back clears the cloth's curve
    hit = TOP_BVH.ray_cast(Vector((x_cm * CM, 0.6, Z(h_cm))), Vector((0, -1, 0)), 1.0)
    p0 = hit[0]
    r = d_mm / 2 * MM
    samples = []
    for k in range(12):
        a = math.tau * k / 12
        h2 = TOP_BVH.ray_cast(Vector((p0.x + r * 0.8 * math.cos(a), 0.6, p0.z + r * 0.8 * math.sin(a))), Vector((0, -1, 0)), 1.0)
        if h2[0] is not None:
            samples.append(h2[0])
    A = np.array([[q.x, q.z, 1.0] for q in samples])
    co, *_ = np.linalg.lstsq(A, np.array([q.y for q in samples]), rcond=None)   # the cloth's plane under it: y = a x + b z + c
    nrm = Vector((-co[0], 1.0, -co[1])).normalized()
    ex = Vector((1, 0, 0)) - nrm * nrm.x
    ex.normalize()
    ez = nrm.cross(ex)
    proud = max([0.0] + [(q - p0).dot(nrm) for q in samples]) + 0.8 * MM       # clear of the cloth's highest point under it
    worn.add([p0 + ex * v.x + ez * v.y + nrm * (v.z + proud) for v in part.verts], part.faces, part.tags)
    placed[name] = dict(diameter_mm=d_mm, thick_mm=t_mm, centre_cm=[round(p0.x / CM, 1), round((p0.z + H0) / CM, 1)],
                        stands_off_mm=round(proud / MM, 1), tilt_deg=round(math.degrees(math.acos(min(1.0, nrm.y))), 1))
report["emblems"] = placed
finish("MP_Emblems", worn, sharp=35)
finish("MP_EmblemsFlat", flat, coll="MP_Flat", sharp=35)
made.pop("MP_EmblemsFlat")
tris.pop("MP_EmblemsFlat")

# ---- checks ---------------------------------------------------------------------------------------------------
V_ = [v for v in top.verts]
gap = []
for v in V_:
    hit = SKIN.find_nearest(v)
    gap.append((v - hit[0]).dot(hit[1]) / MM)
gap = np.array(gap)
report["top_off_skin_mm"] = dict(min=round(float(gap.min()), 1), median=round(float(np.median(gap)), 1), max=round(float(gap.max()), 1))
meshes = {n: ml.world_mesh(bpy.data.objects[n], True) for n in made}
own, pairs = ml.crossings(meshes)
report["self_crossings"] = {k: v for k, v in own.items() if v}
report["crossing_pairs"] = {f"{a} x {b}": v for (a, b), v in pairs.items()}
report["tris"] = tris
report["seconds"] = round(time.time() - T0, 1)
REVIEW.mkdir(parents=True, exist_ok=True)
(REVIEW / "stage3-crop-top.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
for k, v in report.items():
    print(f"OUT {k}: {v}")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
