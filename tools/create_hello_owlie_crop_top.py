"""Hello Owlie stage 3: the crop top and its mascot patch (after tools/create_mosh_pit_crop_top.py, whose tube,
taut-cloth and flat-cut method this keeps; see that file and docs/reference-pack-workflow.md for the reasons).

The top is a snug knit tank: a tube of cloth round the chest and over the shoulders, cut by a level hem, one leaning
plane per armhole, and a scoop at the front and at the back. Each scoop is the tube cut by an upright oval cylinder
(half an ellipse in the front view), so its edge is one smooth curve.

Readings (pack front.png, back.png, left.png with a 1 cm grid, cm over the sole and from the centre line, 2026-11-29):
hem 127.6, its band 2.7 deep; front scoop lowest 144.5 at the centre, meeting the strap's inner edge 9.4 out at
155.5; back scoop lowest 138.8, 9.7 out at 155; strap's outer edge 12.2 out at 154; the armhole's foot 13.6 out at
138. The mascot patch: 7.6 wide, 8.8 tall, centred on the chest at 138.4.

Objects (collection HO_Top, material HO_Top, tags in HO_Region): HO_CropTop 40 (the body's outside), 42 (the binding
round the neck and armholes), 43 (the hem band), 45 (the inside of all of it), 46 and 47 (the binding's and the hem band's folded edges); HO_Mascot (face 50, rim 51). The patch's place and size are in the report for the texture stage.

  blender.cmd --background reference/game/workbench/hello-owlie.blend --python-exit-code 1
      --python tools/create_hello_owlie_crop_top.py -- [--save]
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
REVIEW = ROOT / "projects/hello-owlie-top/review"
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
EASE = 3.0                                                     # mm off the skin [mine: a thick cloth, the user 2026-11-29]
C = Vector((0.0, -0.012, Z(136.0)))                             # low enough that the hem at the hollow of the back is in reach
NT, NP = 144, 116                                              # columns round, rows up
TH = [math.tau * j / NT for j in range(NT)]
PS = np.radians(np.linspace(-80.0, 78.0, NP))           # down past the hem at the back, up past the shoulders


def direction(th, ps):
    return Vector((math.sin(th) * math.cos(ps), math.cos(th) * math.cos(ps), math.sin(ps)))


LOWEST = Z(127.6) - 0.03                                       # nothing under the hem is the top's to lie on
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
HEM = 127.6
V_POINT, V_SLOPE = 143.0, (156.0 - 143.0) / 7.8                # cm up per cm out
BACK_NECK, BACK_Y, BACK_LEAN = 154.5, -95.0, 0.0467          # the back neck: one plane, 154.5 cm at the spine (y -95 mm), rising forward
# The armhole is ONE flat cut through the tube where the shoulder leaves it, so its edge is a flat oval (the user,
# 2026-11-29: "These should be oval cut outs ... a nice wide opening that doesn't go up inside the arm pit"). The
# plane leans: further out low down, further in toward the back. [pack: its foot at 139.5 cm; the strap's edge
# 13.2 cm out at 153.5 in front and about 11.6 at 148 on the back; 15 cm from front to back in the left view]
ARM_X, ARM_Z, ARM_DZ, ARM_DY, ARM_Y0 = 13.6, 138.0, -0.0875, 0.0154, 50.0   # cm out at the foot; per cm up; per mm forward
Y_RIDGE = -0.02                                                # the shoulder's ridge
# the strap's inner edge, the same front and back [pack: 9.4 in front, 9.7 behind; the 3 mm between them was a step
# where front met back over the shoulder, garment review 2026-12-06, fault 8]
SCOOP_X = 9.55


def keep(p):
    x, y, h = abs(p.x) / CM, p.y / MM, (p.z + H0) / CM
    hem = (h - HEM) * CM
    arm = (ARM_X + ARM_DZ * (h - ARM_Z) + ARM_DY * (y - ARM_Y0) - x) * CM
    if p.y > Y_RIDGE:                                          # the front scoop: half an ellipse, 144.5 to 155.5, 9.4 out
        edge = 155.5 - 11.0 * math.sqrt(max(0.0, 1 - (x / SCOOP_X) ** 2)) if x < SCOOP_X else 400.0
    else:                                                      # the back scoop: 138.8 to 155.0, 9.7 out
        edge = 155.0 - 16.2 * math.sqrt(max(0.0, 1 - (x / SCOOP_X) ** 2)) if x < SCOOP_X else 400.0
    neck = (edge - h) * CM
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

# ---- the bands and the cloth's thickness ------------------------------------------------------------------------
# The garment review (2026-12-06, projects/hello-owlie-top/review/audit.md, fault 1): the top was one 0.5 mm sheet
# with raw cut edges. A knit tank is two things the source shows: a binding folded over the neck and armhole edges,
# and a wide ribbed band sewn to the hem. Each band is cut out of the sheet along a line a set distance from its edge
# (the binding 8 mm from the neck and armhole cut, measured in space; the hem band level, 2.7 cm deep [pack]), so the
# band's seam is one clean line. The cloth then takes real thickness (meshlib.thick_sheet): the sheet as built stays
# the outside of the body cloth, its inside 1.2 mm in; a binding is cloth folded on itself over the edge, 2.6 mm, and
# the hem band a doubled rib, 2.4 mm, so each stands proud of the body by a step that rises over 1.5 mm at its seam.
# Every open edge is then a band's folded edge, closed by thick_sheet's rounded lip.
from mathutils.kdtree import KDTree  # noqa: E402

BIND_W, BAND_D, RAMP = 8.0, 27.0, 3.0                          # mm [binding mine; band pack: 2.7 cm]
# RAMP: the step from the body cloth up onto a band, over 3 mm and cut at three lines. Over 1.5 mm and two lines it
# rose 1.4 mm at 43 degrees and shaded as a sawtooth along the neck (the garment reviewer, 2026-12-06).
T_BODY, T_BIND, T_BAND = 1.2, 2.6, 2.4                         # mm [mine: "this material is rather thick", the user]
count = {}
for f in top.faces:
    for a_, b_ in zip(f, f[1:] + f[:1]):
        count[(min(a_, b_), max(a_, b_))] = count.get((min(a_, b_), max(a_, b_)), 0) + 1
samples, hem_len, edge_len = [], 0.0, 0.0
for (a_, b_), c_ in count.items():
    if c_ != 1:
        continue
    pa, pb = top.verts[a_], top.verts[b_]
    edge_len += (pa - pb).length
    if abs(((pa + pb).z / 2 + H0) / CM - HEM) < 0.1:          # the hem's own edge (within 1 mm of the level cut)
        hem_len += (pa - pb).length
        continue
    n_ = max(1, int((pa - pb).length / (0.5 * MM)))
    samples += [pa.lerp(pb, k / n_) for k in range(n_ + 1)]
KD = KDTree(len(samples))
for k, q in enumerate(samples):
    KD.insert(q, k)
KD.balance()
band_f = lambda p: ((p.z + H0) / CM - HEM) * CM - BAND_D * MM   # below 0: in the hem band
bind_f = lambda p: KD.find(p)[2] - BIND_W * MM                  # below 0: in the binding


def split(part, g, retag, snap=0.06):
    """Cut every face of part along the line g = 0 (g a function of a point), the way the top's own cuts are made:
    the crossing found on each edge by halving, shared by the faces on both sides, snapped to a corner within 6% of
    it. retag(old_tag, below) gives the tag of each piece."""
    val = [g(v) for v in part.verts]
    cache = {}

    def cross(a, b):
        key = (min(a, b), max(a, b))
        if key not in cache:
            pa, pb = part.verts[a], part.verts[b]
            sa, lo, hi = val[a] >= 0, 0.0, 1.0
            for _ in range(22):
                mid = (lo + hi) / 2
                if (g(pa.lerp(pb, mid)) >= 0) == sa:
                    lo = mid
                else:
                    hi = mid
            t = (lo + hi) / 2
            if t < snap:
                cache[key] = a
            elif t > 1 - snap:
                cache[key] = b
            else:
                cache[key] = len(part.verts)
                part.verts.append(pa.lerp(pb, t))
                val.append(0.0)
        return cache[key]

    def clip(poly, keep_above):
        out = []
        for k in range(len(poly)):
            a, b = poly[k], poly[(k + 1) % len(poly)]
            ina, inb = (val[a] >= 0) == keep_above, (val[b] >= 0) == keep_above
            if ina:
                out.append(a)
            if ina != inb:
                out.append(cross(a, b))
        out = [v for n, v in enumerate(out) if v != out[n - 1]]
        return out if len(set(out)) >= 3 else None

    faces, tags = [], []
    for f, t in zip(list(part.faces), list(part.tags)):
        vs = [val[i] >= 0 for i in f]
        pieces = [(list(f), not vs[0])] if all(v == vs[0] for v in vs) else [(clip(list(f), True), False), (clip(list(f), False), True)]
        for poly, below in pieces:
            if poly is None:
                continue
            for part_ in ([poly] if len(poly) <= 4 else [poly[:4]] + [[poly[0], poly[k], poly[k + 1]] for k in range(3, len(poly) - 1)]):
                faces.append(tuple(part_))
                tags.append(retag(t, below))
    part.faces, part.tags = faces, tags


# the side and shoulder seams, front from back at y -12 mm (the UV layout's and the texture's own line): cut as edges, so
# the narrow binding is not split face by face in a zigzag (its slivers overlapped in the UV pack, 2026-12-06)
split(top, lambda p: p.y + 0.012, lambda t, below: t)
split(top, band_f, lambda t, below: 43 if below else t)
for k_ in (1.5, 3):                                              # a fourth line (at 1 and 2) opened a hole where the neck and armhole bindings meet on the strap
    split(top, lambda p, k_=k_: band_f(p) + RAMP * MM * k_ / 3, lambda t, below: t)
split(top, bind_f, lambda t, below: 42 if below and t == 40 else t)
for k_ in (1.5, 3):                                              # a fourth line (at 1 and 2) opened a hole where the neck and armhole bindings meet on the strap
    split(top, lambda p, k_=k_: bind_f(p) + RAMP * MM * k_ / 3, lambda t, below: t)
ml.tidy(top)
# An open edge under 0.3 mm (where a cut passed a grid corner) is closed up, its two ends one point: the lips of the
# edges either side of it crossed each other at the armhole's foot (8 crossings, 2026-12-06).
count = {}
for f in top.faces:
    for a_, b_ in zip(f, f[1:] + f[:1]):
        count[(min(a_, b_), max(a_, b_))] = count.get((min(a_, b_), max(a_, b_)), 0) + 1
root = list(range(len(top.verts)))
for (a_, b_), c_ in count.items():
    if c_ == 1 and (top.verts[a_] - top.verts[b_]).length < 0.3 * MM and root[a_] == a_ and root[b_] == b_:
        top.verts[a_] = (top.verts[a_] + top.verts[b_]) / 2
        root[b_] = a_
faces_, tags_ = [], []
for f, t in zip(top.faces, top.tags):
    g_ = [root[i] for i in f]
    g_ = [v for k, v in enumerate(g_) if v != g_[k - 1]]
    if len(set(g_)) >= 3:
        faces_.append(tuple(g_))
        tags_.append(t)
report["short_open_edges_closed"] = sum(1 for i, r in enumerate(root) if r != i)
top.faces, top.tags = faces_, tags_
ml.tidy(top)
# Slivers the cuts left (faces under 0.05 mm2, down to 0.001): on the inside, at its low texel density, they held no UV
# area and the export refused them (14 faces, 2026-12-06). Each loses its shortest edge; an edge with one end on an
# open edge is collapsed along it; an inside edge with an end on the rim is left alone (it would pinch or fold it).
def _area(f):
    a = Vector()
    for k in range(1, len(f) - 1):
        a += (top.verts[f[k]] - top.verts[f[0]]).cross(top.verts[f[k + 1]] - top.verts[f[0]])
    return a.length / 2


collapsed = 0
for _ in range(6):
    count = {}
    for f in top.faces:
        for a_, b_ in zip(f, f[1:] + f[:1]):
            count[(min(a_, b_), max(a_, b_))] = count.get((min(a_, b_), max(a_, b_)), 0) + 1
    rim = {v for (a_, b_), c_ in count.items() if c_ == 1 for v in (a_, b_)}
    root = list(range(len(top.verts)))
    moved = set()
    for f in sorted((f for f in top.faces if _area(f) < 0.05 * MM * MM), key=_area):
        if moved & set(f):
            continue
        a_, b_ = min(((a_, b_) for a_, b_ in zip(f, f[1:] + f[:1])), key=lambda e: (top.verts[e[0]] - top.verts[e[1]]).length)
        open_ = count.get((min(a_, b_), max(a_, b_))) == 1
        if (a_ in rim or b_ in rim) and not open_:               # an inside edge reaching the rim: pulling its inner end
            continue                                             # out to the rim folded the cloth at the shoulder strap
        if b_ in rim and a_ not in rim:
            a_, b_ = b_, a_
        if not (a_ in rim and b_ not in rim):
            top.verts[a_] = (top.verts[a_] + top.verts[b_]) / 2
        root[b_] = a_
        moved |= {a_, b_}
        collapsed += 1
    if not moved:
        break
    faces_, tags_ = [], []
    for f, t in zip(top.faces, top.tags):
        g_ = [root[i] for i in f]
        g_ = [v for k, v in enumerate(g_) if v != g_[k - 1]]
        if len(set(g_)) >= 3:
            faces_.append(tuple(g_))
            tags_.append(t)
    top.faces, top.tags = faces_, tags_
    ml.tidy(top)
report["slivers_collapsed"] = dict(count=collapsed, left=sum(1 for f in top.faces if _area(f) < 0.05 * MM * MM))
# every open edge left must be the neck, an armhole or the hem: an open edge inside the cloth would get a lip of its own
count = {}
for f in top.faces:
    for a_, b_ in zip(f, f[1:] + f[:1]):
        count[(min(a_, b_), max(a_, b_))] = count.get((min(a_, b_), max(a_, b_)), 0) + 1
holes = []
for (a_, b_), c_ in count.items():
    if c_ == 1:
        m_ = (top.verts[a_] + top.verts[b_]) / 2
        if KD.find(m_)[2] > 0.5 * MM and abs((m_.z + H0) / CM - HEM) > 0.1:
            holes.append([round(c / MM, 1) for c in m_])
report["open_edges_inside_the_cloth"] = dict(count=len(holes), at_mm=holes[:12])


def thickness(p):
    tk = T_BODY
    bf, bd = band_f(p), bind_f(p)
    if bf < 0:
        tk = max(tk, T_BODY + (T_BAND - T_BODY) * ml.smoothstep(0.0, 1.0, -bf / (RAMP * MM)))
    if bd < 0:
        tk = max(tk, T_BODY + (T_BIND - T_BODY) * ml.smoothstep(0.0, 1.0, -bd / (RAMP * MM)))
    return tk * MM


N_ = ml.sheet_normals(top.verts, top.faces)
TK = [thickness(v) for v in top.verts]
inside = ml.Part()
# The inside lies T_BODY under the outside, but never nearer the skin than 0.6 mm: where the outside is close (under the
# bust, at the foot of the back scoop: 1.0 mm) the cloth keeps its thickness by standing that much further out.
def inset(v, n):
    hit = SKIN.find_nearest(v)
    room = (v - hit[0]).dot(hit[1]) - 0.6 * MM
    return min(T_BODY * MM, max(0.0, room))


SHIFT = [inset(v, n) for v, n in zip(top.verts, N_)]
report["inside_let_out"] = dict(vertices=sum(1 for x in SHIFT if x < T_BODY * MM - 1e-6), most_mm=round((T_BODY * MM - min(SHIFT)) / MM, 2))
inside.verts = [v - n * x for v, n, x in zip(top.verts, N_, SHIFT)]
inside.faces, inside.tags = list(top.faces), list(top.tags)
top, side_ = ml.thick_sheet(inside, TK, lip=4, normals=N_)
top.tags = [45 if s == 1 else t for t, s in zip(top.tags, side_)]   # the inside one tag (the UV's inner group)
lip_tags = {}
for t, s in zip(top.tags, side_):
    if s == 2:
        lip_tags[t] = lip_tags.get(t, 0) + 1
# the folded edges (lips) their own tags, 46 the binding's and 47 the hem band's: unwrapped with the band's face they
# bunched where the armhole binding turns at the shoulder and overlapped in the UV pack (2026-12-06)
top.tags = [{42: 46, 43: 47}.get(t, t) if s == 2 else t for t, s in zip(top.tags, side_)]
report["bands"] = dict(binding_mm=BIND_W, hem_band_mm=BAND_D, thickness_mm=dict(body=T_BODY, binding=T_BIND, hem_band=T_BAND),
                       faces={str(t): top.tags.count(t) for t in sorted(set(top.tags))}, lip_faces_by_tag=lip_tags,
                       raw_edges_left=lip_tags.get(40, 0))
report["cut_edges_mm"] = dict(all=round(edge_len / MM, 1), hem=round(hem_len / MM, 1))

made, tris = {}, {}


def finish(name, part, coll="HO_Top", sharp=None, extra=None):
    ob.weld(part)
    ml.tidy(part)
    obj, n = ml.make_object(name, part, coll, "HO_Top", tag_attr="HO_Region", sharp_angle=sharp)
    made[name], tris[name] = part, n
    return obj


finish("HO_CropTop", top)
TOPV, TOPF = ml.world_mesh(bpy.data.objects["HO_CropTop"], True)
TOP_BVH = BVHTree.FromPolygons(TOPV, TOPF, all_triangles=True)

# ---- the mascot patch: an embroidered patch with the artwork's own outline, sewn on the chest ---------------------
# Its outline is the artwork's alpha, read as a smooth field and cut cell by cell as the top's own edges are; it
# follows the cloth and stands PATCH_T proud of it, with a rim (the user, 2026-11-29: anything that sits out "has
# real depth and not 'painted on' look").
ART = ROOT / "projects/hello-owlie/art/mascot/owlie-full.png"
PATCH_W, PATCH_X, PATCH_Z, PATCH_T, CELL = 69.0, 0.0, 138.4, 1.6, 2.5      # mm, cm, cm, mm, mm [pack: 7.6 x 8.8; the artwork is narrower, so 6.9 x 9.2, mine]
import ho_patch  # noqa: E402

mascot, PATCH_H, _box = ho_patch.patch(ART, TOP_BVH, Vector((PATCH_X * CM, 0.0, Z(PATCH_Z))), Vector((1, 0, 0)), Vector((0, 0, 1)),
                                       Vector((0, 1, 0)), PATCH_W, PATCH_T, cell_mm=CELL)
report["mascot_patch"] = dict(art=ART.relative_to(ROOT).as_posix(), centre_cm=[PATCH_X, PATCH_Z], width_mm=PATCH_W,
                              height_mm=round(PATCH_H, 1), proud_mm=PATCH_T, art_crop_px=list(_box))
finish("HO_Mascot", mascot, sharp=50)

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
