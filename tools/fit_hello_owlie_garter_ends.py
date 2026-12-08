"""Hello Owlie on another body: put each garter's O-ring end back together after refit_to_body.py (Body Type 2 stage C,
2026-12-07).

Why: the thigh band is elastic and carried by the body map, so round Body Type 2's thicker thigh (band 22 mm wider
across, 18 deeper [measured, top2 trial]) it grows longer, and its two looped ends, turned round the O-ring's side
wires, spread by about 3 mm while the O-ring stays rigid: 206 band and strap faces crossed the ring's wires, 16 ring
faces crossed the rivets. A real elastic band stretches along its length; the loops sewn round the ring don't move
on it, and a loop can only turn round the wire it is sewn round. So each end moves as a hinge, from its Body Type 1
places: the ring, the strap's turn round its top wire and the charm move as one solid (the best-fit rotation and
translation, Kabsch, of the garters' carried vertices within RC of the ring's centre); each of the band's two loops,
with its rivet, moves with them and turns about its own side wire's axis by the angle that best lays it on the
refit's band at R0. The strap's doubled end (to S0) moves with the ring too. From R0 (S0) to R1 (S1) the garters blend back to the refit's places (smoothstep), so the band takes up its
extra length beyond the loops. Then the ring end moves out along the ring's normal, in 0.25 mm steps, until no garter
face and none of its metal (the lower keeper's back wire lies on the thigh) crosses the body: Body Type 2's rounder thigh bulges into the flat 22 mm strap between its edges (18 faces at
830 mm). Nothing else moves. Dead end: the whole end as one solid (no hinge) left the band's
corners 1 mm inside Body Type 2's thigh and 56 faces through the rivets: a rigid copy of Body Type 1's arc can't
follow the rounder thigh (fit residual 6 mm).

Runs on the refit's output; the source workbench gives the Body Type 1 places (same topology, refit_to_body keeps it).

  blender.cmd --background reference/game/workbench/hello-owlie-m.blend --python-exit-code 1
      --python tools/fit_hello_owlie_garter_ends.py -- --source=reference/game/workbench/hello-owlie-mdtest.blend [--save]
"""
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPTS = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
SOURCE = ROOT / OPTS.get("source", "reference/game/workbench/hello-owlie-mdtest.blend")
RC = 0.020                   # [mine] the ring's own size: 30 x 36 mm (create_hello_owlie_garters O_RX, O_RY)
R0, R1 = 0.035, 0.050        # [mine] the band's loops reach 30 mm from the ring's centre (corners); the first keeper is 50 mm up
S0, S1 = 0.055, 0.070        # [mine] the strap: its turned-back tail ends about 50 mm up, past the lower keeper (40 mm). Moved
                             # with the band's radii, the tail's cap came 0.3 mm through the front layer (6 faces each side)
LIFT_MAX = 0.004             # [mine] how far the ring end may move out along its normal to clear the body
RING_TOP = 0.80              # the ring end's hardware lies below this height on Body Type 1 (O-ring centre 0.753)
NAMES = ("HO_Garters", "HO_GarterMetal", "HO_Hearts")


def world(o, co):
    m = np.array(o.matrix_world)
    return co @ m[:3, :3].T + m[:3, 3]


def local(o, co):
    m = np.linalg.inv(np.array(o.matrix_world))
    return co @ m[:3, :3].T + m[:3, 3]


def coords(o):
    co = np.empty(len(o.data.vertices) * 3)
    o.data.vertices.foreach_get("co", co)
    return world(o, co.reshape(-1, 3))


def regions(o):
    me = o.data
    vr = np.zeros(len(me.vertices), int)
    for p in me.polygons:
        vr[list(p.vertices)] = me.attributes["HO_Region"].data[p.index].value
    return vr


def islands(o):
    """Vertex island ids (connected by edges)."""
    n = len(o.data.vertices)
    parent = np.arange(n)

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for e in o.data.edges:
        a, b = find(e.vertices[0]), find(e.vertices[1])
        if a != b:
            parent[a] = b
    return np.array([find(i) for i in range(n)])


def kabsch(p, q, w):
    """Rotation R and translation t with q ~ p @ R.T + t, weighted."""
    w = w / w.sum()
    pc, qc = (p * w[:, None]).sum(0), (q * w[:, None]).sum(0)
    h = ((p - pc) * w[:, None]).T @ (q - qc)
    u, _, vt = np.linalg.svd(h)
    d = np.sign(np.linalg.det(vt.T @ u.T))
    r = vt.T @ np.diag([1, 1, d]) @ u.T
    return r, qc - pc @ r.T


new = {n: bpy.data.objects[n] for n in NAMES}
with bpy.data.libraries.load(str(SOURCE)) as (src, dst):
    dst.objects = list(NAMES)
old = {}
for o in dst.objects:
    old[o.name.split(".")[0]] = coords(o)       # world places in the source file (its own parent matrices)
    bpy.data.objects.remove(o)

g0, g1 = old["HO_Garters"], coords(new["HO_Garters"])
gr = regions(new["HO_Garters"])
out = {n: coords(o) for n, o in new.items()}
mr = regions(new["HO_GarterMetal"])
misl = islands(new["HO_GarterMetal"])
m0 = old["HO_GarterMetal"]


body = next(o for o in bpy.data.objects if o.name.endswith("_NKD_Body_A_Mesh"))
BV = coords(body)
BODY = BVHTree.FromPolygons([tuple(v) for v in BV], [p.vertices[:] for p in body.data.polygons])
GF = [p.vertices[:] for p in new["HO_Garters"].data.polygons]


def body_crossings(co, leg):
    """The garter faces on one leg that cross the body."""
    t_ = BVHTree.FromPolygons([tuple(v) for v in co], GF)
    return sum(1 for i, _ in t_.overlap(BODY) if leg[GF[i][0]])


MF = [p.vertices[:] for p in new["HO_GarterMetal"].data.polygons]


def metal_crossings(co, side):
    """The ring end's metal faces on one leg (below the upper keeper) that cross the body."""
    t_ = BVHTree.FromPolygons([tuple(v) for v in co], MF)
    return sum(1 for i, _ in t_.overlap(BODY) if np.sign(co[MF[i][0], 0]) == side and co[MF[i][0], 2] < 0.86)


def turn(axis, ang):
    """Rotation matrix about a unit axis."""
    k = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + np.sin(ang) * k + (1 - np.cos(ang)) * k @ k


for side in (1, -1):
    end = (mr == 42) & (np.sign(m0[:, 0]) == side) & (m0[:, 2] < RING_TOP)
    ids, cnt = np.unique(misl[end], return_counts=True)
    ring = misl == ids[cnt.argmax()]                    # the O-ring: the largest island there (rivets, jump ring are small)
    c0 = m0[ring].mean(0)
    ev, evec = np.linalg.eigh(np.cov((m0[ring] - c0).T))
    u, a = evec[:, 2], evec[:, 1]                       # the ring's long axis (its height, 36 mm) and its width (30 mm)
    O_RX = np.ptp((m0[ring] - c0) @ a) / 2 - 0.0016     # the side wires' centre lines (wire radius 1.6 mm)
    leg = np.sign(g0[:, 0]) == side
    d = np.linalg.norm(g0 - c0, axis=1)
    core = (d < RC) & leg
    r, t = kabsch(g0[core], g1[core], np.ones(core.sum()))
    q = (g0 - c0) @ a
    hinge = {}
    for s_ in (1, -1):
        piv = c0 + s_ * a * O_RX
        fit = leg & (gr == 41) & (np.sign(q) == s_) & (np.abs(d - R0) < 0.006)
        best = None
        for ang in np.radians(np.arange(-30, 30.01, 0.1)):
            h = turn(u, ang)
            p_ = ((g0[fit] - piv) @ h.T + piv) @ r.T + t
            e = ((p_ - g1[fit]) ** 2).sum()
            if best is None or e < best[0]:
                best = (e, ang, h, piv)
        hinge[s_] = best
    r0 = np.where(gr == 40, S0, R0)
    r1 = np.where(gr == 40, S1, R1)
    ws = np.clip((r1 - d) / (r1 - r0), 0, 1)
    ws = ws * ws * (3 - 2 * ws) * leg
    nrm = evec[:, 0] * np.sign(evec[:, 0] @ (c0 - BV[(np.sign(BV[:, 0]) == side) & (np.abs(BV[:, 2] - c0[2]) < 0.01)].mean(0)))
    base = {k_: v_.copy() for k_, v_ in out.items()}

    def place(delta):
        """The ring end placed, moved out along the ring's normal by delta."""
        o_ = {k_: v_.copy() for k_, v_ in base.items()}
        tt = t + nrm * delta
        solid = g0 @ r.T + tt
        for s_, (e, ang, h, piv) in hinge.items():
            k = leg & (gr == 41) & (np.sign(q) == s_) & (np.abs(q) > O_RX - 0.004)
            solid[k] = ((g0[k] - piv) @ h.T + piv) @ r.T + tt
        before = o_["HO_Garters"].copy()
        o_["HO_Garters"] = o_["HO_Garters"] * (1 - ws[:, None]) + solid * ws[:, None]
        # the wire keepers round the strap within the blend follow it: each moves as the strap round it does (a best fit)
        kisl = misl[(mr == 48) & (np.sign(m0[:, 0]) == side)]
        for i in np.unique(kisl):
            k = misl == i
            dk = np.where(leg & (gr == 40), np.linalg.norm(g0 - m0[k].mean(0), axis=1), np.inf)
            near = np.argsort(dk)[:16]                 # the strap round it: its quads are 23 mm wide, edge vertices only
            rk, tk = kabsch(before[near], o_["HO_Garters"][near], np.ones(len(near)))
            o_["HO_GarterMetal"][k] = o_["HO_GarterMetal"][k] @ rk.T + tk
        moved = [f"garters {int((ws > 0).sum())} v"]
        for n in ("HO_GarterMetal", "HO_Hearts"):
            o, p0 = new[n], old[n]
            isl = islands(o)
            for i in np.unique(isl):
                k = isl == i
                cen = p0[k].mean(0)
                if np.sign(cen[0]) != side or p0[k, 2].max() >= RING_TOP or np.linalg.norm(cen - c0) >= 0.06:
                    continue
                qc = (cen - c0) @ a
                if abs(qc) > O_RX + 0.003:                  # a rivet in one of the loops
                    e, ang, h, piv = hinge[np.sign(qc)]
                    o_[n][k] = ((p0[k] - piv) @ h.T + piv) @ r.T + tt
                else:
                    o_[n][k] = p0[k] @ r.T + tt
            moved.append(n)
        return o_, moved

    for delta in np.arange(0, LIFT_MAX + 1e-9, 0.00025):
        cand, moved = place(delta)
        if body_crossings(cand["HO_Garters"], leg) == 0 and metal_crossings(cand["HO_GarterMetal"], side) == 0:
            break
    else:
        print(f"OUT WARNING side {side:+d}: the strap still crosses the body {LIFT_MAX * 1000:.1f} mm out")
    out = cand
    res = np.sqrt(((g0[core] @ r.T + t - g1[core]) ** 2).sum(1)).max() * 1000
    print(f"OUT side {side:+d}: ring end fitted on {int(core.sum())} garter vertices (residual {res:.2f} mm); loops turned "
          + ", ".join(f"{np.degrees(b[1]):+.1f} deg" for b in hinge.values())
          + f"; blended {int((ws > 0).sum())} garter vertices; moved out {delta * 1000:.2f} mm to clear the body")
for n, o in new.items():
    o.data.vertices.foreach_set("co", local(o, out[n]).ravel())
    o.data.update()
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
