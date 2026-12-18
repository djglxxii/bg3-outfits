"""Gnome plan stage E (2026-12-17): the stockings cut shorter and the suspender lowered with them, as a tailor fits
thigh-highs and suspenders to a shorter thigh. On the gnome the carried garter ring sat 24 mm under her hip joint (0.09
of her thigh; Body Type 1: 70 mm, 0.15) and folded into her hip crease in walk, run and sprint (plan §12).

- The stocking: its top (welt and gold band) comes down DROP along her leg and the plain leg under it is shortened to
  match, fading from DROP at the band's foot to nothing at TAPER_LO (fewer rows of knit). It stays a shell of her leg:
  each point moves as the skin under it does when slid DROP down the leg (a skin field smoothed over SIGMA).
- The suspender per leg: the clip and its button move with the welt they hold (the field's mean over them), the thigh
  ring by the field's mean over it, sat out from the skin as far as its straps' loops need; the drop strap (adjustable)
  runs between them and its connector ring moves whole. Every rigid part keeps its size.
- The front and hip straps that end at the ring are cut longer: each strap's points move by the ring's translation
  times how far down the strap they are (0 where it leaves the Motley, 1 at the ring), so a straight span stays straight.

  blender.cmd --background reference/game/workbench/harlequin-gno.blend --python-exit-code 1
      --python tools/harlequin_refit/lower_suspender.py -- --body=GNO_F [--drop=0.021] [--taper-lo=0.32] [--save]
"""
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

OPT = dict(a.lstrip("-").split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a)
SAVE = "--save" in sys.argv
BODY = OPT.get("body", "GNO_F")
DROP = float(OPT.get("drop", 0.021))
TAPER_LO = float(OPT.get("taper-lo", 0.32))   # 13 mm over her knee joint (0.307)
SIGMA = 0.010
FOLD = 0.003                                             # the drop strap's turn-back round a bar or ring [mine]
# (10 mm, the first try, made the plateaus overlap on her 52 mm drop strap and the strap jogged between them: the
# fresh-eyes review, 2026-12-17)
LOOP = 0.014                                             # the thigh ring's radius (11 mm) and the strap's loop round it

body = bpy.data.objects[f"{BODY}_NKD_Body_A_Mesh"]
BV = np.array([tuple(body.matrix_world @ v.co) for v in body.data.vertices])
bvh = BVHTree.FromPolygons([Vector(p) for p in BV], [tuple(p.vertices) for p in body.data.polygons])


def world(o):
    return np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])


def vcomp(o):
    """Each vertex's component (meshlib.mesh_components numbers the faces)."""
    F = [tuple(p.vertices) for p in o.data.polygons]
    out = np.full(len(o.data.vertices), -1)
    for f, c in zip(F, ml.mesh_components(F, len(o.data.vertices))):
        out[list(f)] = c
    return out


def put(o, P):
    inv = o.matrix_world.inverted()
    for v, p in zip(o.data.vertices, P):
        v.co = inv @ Vector(p)
    o.data.update()


st = bpy.data.objects["HQ_Stocking"]
SP = world(st)
tag = st.data.attributes["HQ_Region"].data
band = {i for p, t in zip(st.data.polygons, tag) if t.value == 107 for i in p.vertices}
band_lo = min(SP[i][2] for i in band)
TOP = SP[:, 2].max()


def drop_at(z):
    return DROP * float(np.clip((z - TAPER_LO) / (band_lo - TAPER_LO), 0.0, 1.0))


# the skin's field: each skin point slid down its leg by drop_at(z), back onto the skin
sel = np.where((BV[:, 2] > TAPER_LO - 0.03) & (BV[:, 2] < TOP + 0.10) & (np.abs(BV[:, 0]) > 0.015))[0]
D = np.zeros((len(sel), 3))
for k, i in enumerate(sel):
    q = Vector(BV[i]) - Vector((0, 0, drop_at(BV[i][2])))
    hit = bvh.find_nearest(q)[0]
    D[k] = np.array(hit) - BV[i] if np.sign(hit.x) == np.sign(BV[i][0]) else -np.array((0, 0, drop_at(BV[i][2])))
kd = KDTree(len(sel))
for k, i in enumerate(sel):
    kd.insert(Vector(BV[i]), k)
kd.balance()


def field(p):
    q = bvh.find_nearest(Vector(p))[0]
    near = kd.find_range(q, 3 * SIGMA)
    if p[2] < TAPER_LO or not near:
        return np.zeros(3)
    w = np.array([np.exp(-0.5 * (d / SIGMA) ** 2) for _, _, d in near])
    return (w[:, None] * D[[k for _, k, _ in near]]).sum(0) / w.sum()


def clearance(P):
    out = []
    for p in P:
        q, nr, _, _ = bvh.find_nearest(Vector(p))
        out.append(((Vector(p) - q).dot(nr), np.array(nr)))
    return out


def keep_clear(P0, P, which):
    """A shell keeps its offset off the skin: a point the move brought nearer the skin goes back out to it."""
    n = 0
    for i, (c, _) in zip(which, clearance(P0[which])):
        c1, nr = clearance([P[i]])[0]
        if c1 < c:
            P[i] += nr * (c - c1)
            n += 1
    return n


# the stocking
NP = SP + np.array([field(p) for p in SP])
print(f"OUT stocking: {keep_clear(SP, NP, np.where(SP[:, 2] > TAPER_LO)[0])} points back out to their offset")
put(st, NP)
print(f"OUT stocking: band foot {band_lo:.4f}, top {TOP:.4f} -> {NP[:, 2].max():.4f}; leg shortened from {TAPER_LO}")

# the suspender, per leg
gar, hw, sp = bpy.data.objects["HQ_Garter"], bpy.data.objects["HQ_Hardware"], bpy.data.objects["HQ_Straps"]
GP, HP, SPP = world(gar), world(hw), world(sp)
SPP0 = SPP.copy()
hcomp = vcomp(hw)
ring = {}
for c in set(hcomp):
    m = hcomp == c
    if HP[m, 2].mean() < TOP + 0.10:                     # the thigh rings (the others are at the cups)
        ring[np.sign(HP[m, 0].mean())] = m
T, TC = {}, {}
gcomp = vcomp(gar)
gtag = np.zeros(len(GP), int)
for p_, t_ in zip(gar.data.polygons, gar.data.attributes["HQ_Region"].data):
    gtag[list(p_.vertices)] = t_.value
for s, m in ring.items():
    gm = np.sign(GP[:, 0]) == s
    clip = gm & (gtag == 14)                             # the clip and its button, on the stocking's welt
    TC[s] = np.mean([field(p) for p in GP[clip]], axis=0)
    T[s] = np.mean([field(p) for p in HP[m]], axis=0)
    # the straps' loops round the ring lie between it and the skin: where the skin under the new place stands nearer,
    # the ring sits out by that much (one move, along the skin's mean normal there)
    rc0 = HP[m].mean(0)
    loop = SPP0[np.linalg.norm(SPP0 - rc0, axis=1) < LOOP]
    c0 = clearance(loop)
    c1 = clearance(loop + T[s])
    need = max(max(a[0] - b[0] for a, b in zip(c0, c1)), 0.0)
    if need > 0:
        nm = np.mean([b[1] for b in c1], axis=0)
        T[s] += (need + 0.0003) * nm / np.linalg.norm(nm)
        print(f"OUT leg {'+x' if s > 0 else '-x'}: ring out {need * 1000 + 0.3:.1f} mm off the skin under the loops")
    # the drop strap runs from the ring to the clip (it is adjustable): each point moves between the two moves by its
    # height; its connector ring and the clip move whole, by their centres' height
    # Each rigid part (the clip and button, the connector ring, the thigh ring) and the strap folded round it within FOLD
    # move as one; the drop strap between them shortens or lengthens evenly (knots by height).
    zc, zr = GP[clip, 2].mean(), rc0[2]
    knots = []
    for c in set(gcomp[gm]):
        cm = gm & (gcomp == c)
        if (gtag[cm] != 10).all() and not (clip[cm].any() and GP[cm, 2].mean() < zc - 0.002):
            knots.append((GP[cm, 2].min(), GP[cm, 2].max(), float(np.clip((GP[cm, 2].mean() - zc) / (zr - zc), 0, 1))))
    knots.append((HP[m, 2].min(), HP[m, 2].max(), 1.0))
    knots.sort()
    kz, kt = [], []
    for lo, hi, t in knots:
        kz += [lo - FOLD, hi + FOLD]
        kt += [t, t]
    kz = np.maximum.accumulate(np.array(kz))                 # never a knot below the one before it
    tz = np.interp(GP[:, 2], kz, kt)
    for c in set(gcomp[gm]):                             # rigid parts move whole
        cm = gm & (gcomp == c)
        if (gtag[cm] != 10).all():
            tz[cm] = np.interp(GP[cm, 2].mean(), kz, kt)
    GP[gm] += TC[s] + tz[gm, None] * (T[s] - TC[s])
    HP[m] += T[s]
    print(f"OUT leg {'+x' if s > 0 else '-x'}: clip moved {np.round(TC[s] * 1000, 1)} mm, ring {np.round(T[s] * 1000, 1)} mm; "
          f"ring centre z {rc0[2]:.4f} -> {rc0[2] + T[s][2]:.4f}")
put(gar, GP)
put(hw, HP)

scomp = vcomp(sp)
S0 = SPP.copy()
spans = []
rigid = np.zeros(len(SPP), bool)
n = 0
for c in set(scomp):
    m = scomp == c
    for s, rm in ring.items():
        rc = HP[rm].mean(0) - T[s]
        d = np.linalg.norm(SPP[m] - rc, axis=1)
        if d.min() < 0.012:                              # a strap that loops round this ring
            z_hi = SPP[m, 2].max()
            # the loop round the ring moves with it (within LOOP of its centre); above it the strap fades to its top
            w = np.clip((z_hi - SPP[m, 2]) / max(z_hi - rc[2] - LOOP, 1e-4), 0, 1)
            w[d < LOOP] = 1.0
            rigid[np.where(m)[0][d < LOOP]] = True
            spans.append((np.where(m)[0], w))
            SPP[m] += w[:, None] * T[s]
            n += 1
# a strap lies over the skin (its loop round the ring moves whole): where the longer span would pass nearer the skin than the strap lay before, it rests
# on the skin at its old clearance (a taut strap over what stands proud)
# Lifted across its whole width at once (both faces and the edges of a cross-section together), by the most any point of
# that cross-section needs, smoothed along the strap and nothing at the loop, so the strap stays one flat band.
lifted = 0
for idx, w in spans:
    free = idx[~rigid[idx]]
    wf = w[~rigid[idx]]
    need = np.zeros(len(free))
    nrm = np.zeros((len(free), 3))
    for k, i in enumerate(free):
        c0 = clearance([S0[i]])[0][0]
        c1, nr = clearance([SPP[i]])[0]
        need[k], nrm[k] = max(c0 - c1, 0.0), nr
    NB = 40
    b = np.minimum((wf * NB).astype(int), NB - 1)
    lift = np.array([need[b == j].max() if (b == j).any() else 0.0 for j in range(NB)])
    lift = np.maximum.reduce([lift, np.roll(lift, 1) * (np.arange(NB) > 0), np.roll(lift, -1) * (np.arange(NB) < NB - 1)])
    lift *= np.clip((1.0 - (np.arange(NB) + 0.5) / NB) / 0.1, 0, 1)        # none in the last tenth, at the loop
    for j in range(NB):
        sel_ = b == j
        if sel_.any() and lift[j] > 0:
            dn = nrm[sel_].mean(0)
            SPP[free[sel_]] += lift[j] * dn / np.linalg.norm(dn)
            lifted += int(sel_.sum())
put(sp, SPP)
print(f"OUT straps: {lifted} points rest on the skin at their old clearance")
print(f"OUT straps lengthened: {n}")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
