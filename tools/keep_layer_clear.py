"""Keep a layer's clearance over a piece that was rebuilt after the refit: the vest over a corset laid out again
on Body Type 2 (create_dorothy_corset.py --body --keep-mesh; body-type-2-plan.md §13).

The plan's rule: each layer keeps its Body Type 1 gap over the one below. This is the refit's own clearance
push (refit_to_body.keep_clearance) with the rebuilt piece as the surface below: every layer vertex within NEAR
of that piece on Body Type 1 must sit at least as far over it on this body; the push lives on the piece's surface
and each point takes the value at its own nearest point, so the layer and the riders on it (studs, bows) move
by the same vector where they are stacked. It only pushes out. Points far from the piece fade out of it (full
within FADE[0], none beyond FADE[1]), so the vest's shoulders don't take the push of the corset's top edge.

Runs on the target workbench; reads the same pieces from the source workbench (same meshes).

--rigid=<piece>,... moves each rigid part of those pieces (the over piece or a rider) by the mean of its vertices'
push, so a stud keeps its shape. The halfling's lowest left stud touched the vest after the refit (6 face pairs at
0.0 mm, halfling stage C2, 2026-11-22): --under=DOR_Vest --over=DOR_Studs --rigid=DOR_Studs gives the studs their
Body Type 1 gaps over the vest.

  blender.cmd --background reference/game/workbench/dorothy-fs.blend --python-exit-code 1
      --python tools/keep_layer_clear.py -- --source=reference/game/workbench/dorothy.blend --under=DOR_Corset
      --over=DOR_Vest --riders=DOR_Studs,DOR_VestBows [--sigma=0.008] [--rigid=<piece>,...] [--save]

--halves=<piece> keeps a mirror-symmetric piece's two halves apart instead (stage D, 2026-11-20): every vertex
within SELF_NEAR of the other half on the source keeps its source gap to it, up to SELF_CAP. The refit carried
the shorts' crotch onto Body Type 2's fuller thighs, which squeezed the leg panels beside the crotch seam
toward the midline: the closest gap between the halves went from 4.17 mm to 0.88, and the panels crossed each
other there in pelvis-twist and contrapposto. The push is along x, away from the midline: each half takes half
of the deficit, as a Gaussian mean (sigma) over the piece symmetric in x, and in passes. Seam vertices (on the
midline) stay; cloth riders take the field at their own points, rigid riders (--rigid=) its mean per part.

  blender.cmd ... --python tools/keep_layer_clear.py -- --source=reference/game/workbench/dorothy.blend
      --halves=DOR_Shorts --riders=DOR_ShortsLace --rigid=DOR_Buttons [--save]
"""
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import refit_to_body as rb  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
ARGS = sys.argv[sys.argv.index("--") + 1:]
opts = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
FADE = (0.015, 0.040)        # metres off the piece below: full push, none [mine]
SELF_NEAR = 0.010            # --halves: vertices this close to the other half on the source count [mine]
SELF_CAP = 0.004             # ...and keep their source gap up to this: the shorts' tightest crotch gap on Body
                             # Type 1 is 4.17 mm [mine]
MID = 0.0005                 # vertices within this of the midline belong to neither half (the seam)


def world(o):
    o.data.calc_loop_triangles()
    return (np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices]),
            np.array([tuple(t.vertices) for t in o.data.loop_triangles]))


def other_half_gap(co, tris, side):
    """Each vertex's distance to the other half's triangles (those with every corner off the midline on the
    other side); inf on the seam."""
    corner = side[tris]
    out = np.full(len(co), np.inf)
    for s in (1, -1):
        other = rb.Surface(co, tris[(corner == -s).all(1)])
        mine = side == s
        out[mine] = other.nearest(co[mine])[2]
    return out


def keep_halves_apart():
    name = opts["halves"]
    riders = [n for n in opts.get("riders", "").split(",") if n]
    rigid = [n for n in opts.get("rigid", "").split(",") if n]
    sigma = float(opts.get("sigma", 0.008))
    with bpy.data.libraries.load(str(ROOT / opts["source"]), link=False) as (_, into):
        into.objects = [name]
    src_co, tris = world(into.objects[0])
    bpy.data.objects.remove(into.objects[0], do_unlink=True)
    obj = bpy.data.objects[name]
    co, tris2 = world(obj)
    assert len(co) == len(src_co) and (tris == tris2).all(), f"{name}: the source's mesh isn't this one"
    side = np.where(src_co[:, 0] > MID, 1, np.where(src_co[:, 0] < -MID, -1, 0))
    g1 = other_half_gap(src_co, tris, side)
    floor = np.where(g1 < SELF_NEAR, np.minimum(g1, SELF_CAP), 0.0)
    others = {n: world(bpy.data.objects[n])[0] for n in riders + rigid}
    query = np.concatenate([co] + [others[n] for n in riders + rigid])
    qside = np.sign(query[:, 0]) * (np.abs(query[:, 0]) > MID)
    qside[:len(co)] = side
    mir = np.array([-1.0, 1.0, 1.0])
    push = np.zeros(len(query))                 # outward, along x away from the midline
    g0 = other_half_gap(co, tris, side)
    first = None
    for k in range(40):
        cur = co + (push[:len(co)] * side)[:, None] * [1.0, 0.0, 0.0]
        g2 = other_half_gap(cur, tris, side)
        deficit = np.where(side != 0, np.maximum(0.0, floor - g2), 0.0)
        if first is None:
            first = (int((deficit > 5e-5).sum()), float(deficit.max()))
        if deficit.max() < 5e-5:
            break
        val = np.c_[deficit / 2, np.zeros((len(cur), 2))]
        pool = np.concatenate([cur, cur * mir])
        field = rb.spatial_smooth(pool, np.concatenate([val, val]),
                                  query + (push * qside)[:, None] * [1.0, 0.0, 0.0], sigma)
        push += np.nan_to_num(field[:, 0])
    vec = (push * qside)[:, None] * np.array([1.0, 0.0, 0.0])
    k = 0
    for n in [name] + riders + rigid:
        o = bpy.data.objects[n]
        base = co if n == name else others[n]
        d = vec[k:k + len(base)]
        k += len(base)
        if n in rigid:
            for g in rb.rigid_groups(base, rb.mesh_edges(o.data))[0]:
                g = np.concatenate(g)
                d[g] = d[g].mean(0)
        inv = o.matrix_world.inverted()
        for v, p in zip(o.data.vertices, base + d):
            v.co = inv @ Vector(p)
        o.data.update()
        print(f"OUT {n}: moved by up to {np.linalg.norm(d, axis=1).max() * 1000:.2f} mm")
    after = other_half_gap(world(obj)[0], tris, side)
    cand = (side != 0) & (g1 < SELF_NEAR)
    print(f"OUT {name} halves: {first[0]} vertices short of their source gap (cap {SELF_CAP * 1000:.1f} mm), by up to "
          f"{first[1] * 1000:.2f} mm; tightest gap {g0[cand].min() * 1000:.2f} -> {after[cand].min() * 1000:.2f} mm "
          f"(source {g1[cand].min() * 1000:.2f}); under 2 mm {(g0[cand] < 0.002).sum()} -> {(after[cand] < 0.002).sum()}; "
          f"deficit left {np.maximum(0, floor - after)[cand].max() * 1000:.2f} mm")
    if "--save" in ARGS:
        bpy.ops.wm.save_mainfile()
        print("OUT saved", bpy.data.filepath)


def main():
    if "halves" in opts:
        return keep_halves_apart()
    under, over = opts["under"], opts["over"]
    riders = [n for n in opts.get("riders", "").split(",") if n]
    sigma = float(opts.get("sigma", 0.008))
    with bpy.data.libraries.load(str(ROOT / opts["source"]), link=False) as (_, into):
        into.objects = [under, over]
    src = {n: world(o) for n, o in zip((under, over), into.objects)}
    for o in into.objects:
        bpy.data.objects.remove(o, do_unlink=True)
    objs = {n: bpy.data.objects[n] for n in [under, over] + riders}
    cur = {n: world(o) for n, o in objs.items()}
    for n in (under, over):
        assert len(src[n][0]) == len(cur[n][0]), f"{n}: the source's mesh isn't this one"
    src_s = rb.Surface(*src[under])
    dst_s = rb.Surface(*cur[under])
    query = np.concatenate([cur[n][0] for n in riders]) if riders else np.zeros((0, 3))
    d_before = dst_s.signed(cur[over][0])
    pp, qp, (short, worst, most, left) = rb.keep_clearance(src[over][0], cur[over][0], query, src_s, dst_s, sigma)
    pts = np.concatenate([cur[over][0], query])
    _, _, dist, _ = dst_s.nearest(pts)
    fade = np.clip((FADE[1] - dist) / (FADE[1] - FADE[0]), 0.0, 1.0)
    push = np.concatenate([pp, qp]) * fade[:, None]
    rigid = [n for n in opts.get("rigid", "").split(",") if n]
    k = 0
    for n in [over] + riders:
        o = objs[n]
        d = push[k:k + len(cur[n][0])]
        if n in rigid:
            for g in rb.rigid_groups(cur[n][0], rb.mesh_edges(o.data))[0]:
                g = np.concatenate(g)
                d[g] = d[g].mean(0)
        new = cur[n][0] + d
        k += len(cur[n][0])
        inv = o.matrix_world.inverted()
        for v, p in zip(o.data.vertices, new):
            v.co = inv @ Vector(p)
        o.data.update()
    after = world(objs[over])[0]
    d1 = src_s.signed(src[over][0])
    near = (d1 > 0) & (d1 < rb.NEAR)
    d2 = dst_s.signed(after)
    print(f"OUT {over} over {under}: {short} vertices closer than on the source, by up to {worst * 1000:.2f} mm; pushed "
          f"out by up to {most * 1000:.2f} mm ({riders and ', '.join(riders) or 'no riders'} with it); smallest gap "
          f"{d_before[near].min() * 1000:.2f} -> {d2[near].min() * 1000:.2f} mm (source {d1[near].min() * 1000:.2f}); "
          f"deficit left {left * 1000:.2f} mm")
    if "--save" in ARGS:
        bpy.ops.wm.save_mainfile()
        print("OUT saved", bpy.data.filepath)


main()
