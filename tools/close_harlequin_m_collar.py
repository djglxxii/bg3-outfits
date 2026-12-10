"""Harlequin Body Type 2 (HUM_M), build 1.0.0.28: the stock (HQM_Collar, the shirt's standing collar in the cravat's
black satin) closed at the centre front, so no skin shows between its front ends behind the jabot.

The fault (the user, in game, 2026-12-09): skin seen between the jabot and the stock at the base of the neck, on his
right, in a three-quarter front view. The collar was built (tools/create_harlequin_m_shirt.py, "the collar") with its two
front ends A_OPEN = 24 degrees either side of the centre front, so 2 x 24 degrees of the neck stood open behind the
jabot's top; the r2 jabot was raised 4 mm to cover it from 30 degrees above, and from his right at 45 degrees it still
covered only 0.983 of it (vanilla-cravat/measure-r2). A standing shirt collar (a neckband) closes at the throat: its two
ends meet at the centre front, fastened by a hook or button that the jabot, pinned over it, hides.

Method: the collar's last K columns at each end are spread again from their K-th column to END_AZ of the centre: a
turn about the neck's own axis at each height (NeckField.cy_at), each point keeping its distance off the largest neck
(NeckField.rad_at), and taking the collar's base and top heights as built at its new azimuth (in front of the old ends:
the end's top, and its base OVERLAP under the shirt's top edge wherever skin would show between them, found by level
rays to a human's and an elf's neck); the moved columns are then drawn to mirror images of each other, wholly at the
ends and fading out by column K (as built, his right end stood 5 mm higher than his left). No face is added or removed: the faces keep their UVs (the satin stretches over
the moved columns, reported). Weights: each moved point takes the collar's weights at its new azimuth, read along its
own row; in front of the old ends (inside A_OPEN) the two ends' weights are blended toward half and half at the centre,
so the two ends move together where they meet. Then the two ends are welded into one band (weld_front; weld=0 leaves
them butted): the stock closes at the back, with the hooks the 1.0.0.27 textures paint there.

  tools\\bin\\blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/close_harlequin_m_collar.py -- [--save | copy=<blend>] [end=0.5] [k=8] [weld=1] [json=<file>]
      [--weld-only: on a collar this script already closed with weld=0]
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a.split("=", 1) for a in ARGS if "=" in a)
SAVE = "--save" in ARGS
A_OPEN, N_COL = 24.0, 48                     # as built (create_harlequin_m_shirt.py)
NJ = 16                                      # points round the collar's section (ml.stadium(L, T_C, 4, arc=3))
END_AZ = float(OPT.get("end", 0.5))          # the ends' new azimuth either side of the centre (degrees) [mine]: their
                                             # flat end caps 2 x 0.5 mm apart at the collar's radius
K = int(OPT.get("k", 8))                     # columns re-spread at each end [mine]: 24 -> 70 degrees becomes 0.5 -> 70
NECK = ROOT / "reference/game/workbench/build-harlequin-m-cravat/neck.npz"
OUT = Path(OPT.get("json", ROOT / "reference/game/harlequin-bt2/fix-r1/collar-close.json"))

col = bpy.data.objects["HQM_Collar"]
me = col.data
assert col.matrix_world == col.matrix_world.Identity(4) or all(
    abs(col.matrix_world[i][j] - (i == j)) < 1e-9 for i in range(4) for j in range(4)), "the collar's frame is not the world's"


def weld_front():
    """The two front ends, once they meet (END_AZ either side of the centre, mirror images), sewn into one band: the
    end caps removed and each end's ring welded to the other's at their midpoint, with the mean of their weights. The
    stock is one band round the neck and closes at the back (the painted hooks of 1.0.0.27's textures): it has no
    front seam. No face is added: the faces either side keep their own UVs (a UV seam at the centre front)."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    assert len(bm.verts) == N_COL * NJ + 2, f"collar has {len(bm.verts)} vertices: already welded?"
    L = [bm.verts[j] for j in range(NJ)]
    R = [bm.verts[(N_COL - 1) * NJ + j] for j in range(NJ)]
    caps = [bm.verts[N_COL * NJ], bm.verts[N_COL * NJ + 1]]
    for c, ring in ((caps[0], L), (caps[1], R)):
        centre = sum((v.co for v in ring), Vector()) / NJ
        assert (c.co - centre).length < 1e-5, "the cap centres are not where strip_part put them"
    gap = max((a.co - b.co).length for a, b in zip(L, R))
    assert gap < 0.003, f"the ends are {gap * 1000:.2f} mm apart: close the collar first"
    dl = bm.verts.layers.deform.verify()
    for a, b in zip(L, R):
        w = {}
        for k, x in list(a[dl].items()) + list(b[dl].items()):
            w[k] = w.get(k, 0.0) + x / 2
        top = sorted(w.items(), key=lambda kv: -kv[1])[:4]
        s = sum(x for _k, x in top)
        a[dl].clear()
        for k, x in top:
            a[dl][k] = x / s
        a.co = (a.co + b.co) / 2
    bmesh.ops.delete(bm, geom=caps, context="VERTS")
    bmesh.ops.weld_verts(bm, targetmap={b: a for a, b in zip(L, R)})
    bm.edges.ensure_lookup_table()
    open_edges = sum(1 for e in bm.edges if len(e.link_faces) == 1)
    over = sum(1 for e in bm.edges if len(e.link_faces) > 2)
    bm.to_mesh(me)
    bm.free()
    me.update()
    return dict(ends_apart_mm=round(gap * 1000, 2), cap_faces_removed=2 * NJ, vertices=len(me.vertices),
                open_edges=open_edges, edges_over_two_faces=over)


if "--weld-only" in ARGS:                          # the collar already closed by this script (1.0.0.28's first pass)
    rep = weld_front()
    print("OUT weld", json.dumps(rep))
    assert rep["open_edges"] == 0 and rep["edges_over_two_faces"] == 0, rep
    p = OUT.with_name(OUT.stem + "-weld.json")
    p.write_text(json.dumps(rep, indent=1), encoding="utf-8")
    if SAVE:
        bpy.ops.wm.save_mainfile()
        print("OUT saved", bpy.data.filepath)
    elif "copy" in OPT:
        bpy.ops.wm.save_as_mainfile(filepath=OPT["copy"], copy=True)
        print("OUT trial copy", OPT["copy"])
    sys.exit(0)
nv = len(me.vertices)
assert nv == N_COL * NJ + 2, f"collar has {nv} vertices, not the built {N_COL} x {NJ} + 2 caps"
NF = ml.NeckField(NECK)
P = np.array([tuple(v.co) for v in me.vertices])


def az(p):
    return math.degrees(math.atan2(p[0], p[1] - NF.cy_at(p[2]))) % 360.0


colaz = np.array([np.mean([az(P[i * NJ + j]) for j in range(NJ)]) for i in range(N_COL)])
old_az = np.array([A_OPEN + (360.0 - 2 * A_OPEN) * i / (N_COL - 1) for i in range(N_COL)])
assert np.abs(colaz - old_az).max() < 1.5, f"the columns are not where they were built: {np.abs(colaz - old_az).max():.2f} deg"
step = old_az[1] - old_az[0]

# the new azimuth of each column: the last K at each end spread from END_AZ to their K-th column
new_az = old_az.copy()
for i in range(K + 1):
    new_az[i] = END_AZ + (old_az[K] - END_AZ) * i / K
    new_az[N_COL - 1 - i] = 360.0 - new_az[i]

# weights per (column, row), as built, to read along each row at a new azimuth
groups = {g.index: g.name for g in col.vertex_groups}
W = [{groups[g.group]: g.weight for g in v.groups if g.weight > 0} for v in me.vertices]


def lerp(a, b, t):
    out = {}
    for k, w in a.items():
        out[k] = out.get(k, 0.0) + w * (1 - t)
    for k, w in b.items():
        out[k] = out.get(k, 0.0) + w * t
    return out


def finish(w):
    top = sorted(w.items(), key=lambda kv: -kv[1])[:4]
    s = sum(x for _k, x in top) or 1.0
    return {k: x / s for k, x in top if x / s > 1e-4}


def weights_at(a, j):
    """The collar's weights at azimuth a (degrees, 0 the front, +90 his left) on row j, as built. In front of the ends
    (inside A_OPEN) the two ends' rows are blended: each end's own, to half and half at the centre."""
    a = a % 360.0
    if A_OPEN <= a <= 360.0 - A_OPEN:
        f = (a - A_OPEN) / step
        i0 = min(int(math.floor(f)), N_COL - 2)
        return lerp(W[i0 * NJ + j], W[(i0 + 1) * NJ + j], f - i0)
    left, right = W[0 * NJ + j], W[(N_COL - 1) * NJ + j]
    s = a if a < 180 else a - 360.0                 # -A_OPEN .. A_OPEN
    t = 0.5 * (1 - s / A_OPEN)                     # 0 at the left end's old place, 0.5 at the centre, 1 at the right's
    return lerp(left, right, t)


# the collar's base and top heights per column as built: a moved column takes them at its new azimuth (read on its own
# side), so the collar keeps its shape where it was and its base stays sewn to the shirt's neckline
ZB = np.array([P[i * NJ:(i + 1) * NJ, 2].min() for i in range(N_COL)])
ZT = np.array([P[i * NJ:(i + 1) * NJ, 2].max() for i in range(N_COL)])
shirt = bpy.data.objects["HQM_Shirt"]
shirt.data.calc_loop_triangles()
from mathutils.bvhtree import BVHTree  # noqa: E402
SV = [shirt.matrix_world @ v.co for v in shirt.data.vertices]
TS = BVHTree.FromPolygons(SV, [tuple(t.vertices) for t in shirt.data.loop_triangles], all_triangles=True)


HEADS = OPT.get("heads", "HUM_M_NKD_Head_A,ELF_M_NKD_Head_A").split(",")
TH = []
for h in HEADS:                                   # the necks the gap would show: a human's and an elf's head
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(ROOT / f"reference/game/workbench/build-harlequin-m-cravat/heads/{h}.gltf"))
    for o in [o for o in bpy.data.objects if o not in before]:
        if o.type == "MESH" and not o.name.endswith(("LOD1", "LOD2", "LOD3", "LOD4")):
            o.data.calc_loop_triangles()
            TH.append(BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices],
                                           [tuple(t.vertices) for t in o.data.loop_triangles], all_triangles=True))
for o in [o for o in bpy.data.objects if o.name.startswith(tuple(HEADS))]:
    bpy.data.objects.remove(o, do_unlink=True)


def shirt_top(a, z_from):
    """Where the shirt meets the collar's base from outside, at azimuth a: going down from z_from (0.25 mm steps), a
    level ray in toward the neck's axis; while it meets a head's neck before the shirt, skin shows there. Returns the
    first height below such skin at which the shirt is met first (None: no skin shows below z_from)."""
    d = Vector((-math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))
    skin = False
    for z in np.arange(z_from, z_from - 0.03, -0.00025):
        o = Vector((0, NF.cy_at(z), z)) - d * 0.15
        hs = TS.ray_cast(o, d, 0.15)[3]
        hh = min((t.ray_cast(o, d, 0.15)[3] or 9.0) for t in TH)
        if hh < (hs if hs is not None else 9.0):
            skin = True
        elif hs is not None:
            return float(z) if skin else None
    return None


def heights_at(a, side):
    """(base, top) of the collar at azimuth a (0..A_OPEN.. on his left; side +1 his left, -1 his right)."""
    s = abs(a if a < 180 else a - 360.0)              # 0 at the front, 180 at the back
    if s >= A_OPEN:
        f = (s - A_OPEN) / step
        i0 = min(int(math.floor(f)), N_COL - 2)
        idx = (lambda i: i) if side > 0 else (lambda i: N_COL - 1 - i)
        t = f - i0
        return (ZB[idx(i0)] * (1 - t) + ZB[idx(i0 + 1)] * t, ZT[idx(i0)] * (1 - t) + ZT[idx(i0 + 1)] * t)
    e = 0 if side > 0 else N_COL - 1                  # in front of the old end: the end's top; the base on the shirt,
    return min(ZB[e], FRONT_BASE[side](s)), ZT[e]     # along a smooth line under the shirt's top edge


def front_base(side):
    """The lowest base the shirt's top edge asks for at each degree in front of the old end (its top less OVERLAP),
    drawn as a cone envelope (SLOPE per degree) so the band's lower edge runs smoothly under every one of them."""
    e = 0 if side > 0 else N_COL - 1
    need = {}
    for s in range(0, int(A_OPEN) + 1):
        st = shirt_top(s if side > 0 else 360.0 - s, ZB[e])
        need[s] = st - OVERLAP if st is not None else ZB[e]
    NEEDS[side] = {s: round(float(z), 4) for s, z in need.items()}
    return lambda s: min(nz + SLOPE * abs(s - s2) for s2, nz in need.items())


NEEDS = {}


SLOPE = float(OPT.get("slope", 0.5)) / 1000      # m per degree [mine]


OVERLAP = float(OPT.get("overlap", 2.0)) / 1000   # the collar's base this far below the shirt's top edge, behind it [mine]
FRONT_BASE = {1: front_base(1), -1: front_base(-1)}
moved = []
newW = list(W)
newP = P.copy()
bases = {}
for i in list(range(K + 1)) + list(range(N_COL - 1 - K, N_COL)):
    da = new_az[i] - old_az[i]
    if abs(da) < 1e-9:
        continue
    side = 1 if i <= K else -1
    zb1, zt1 = heights_at(new_az[i], side)
    bases[round(float(new_az[i]), 2)] = [round(float(ZB[i]), 4), round(float(zb1), 4), round(float(zt1), 4)]
    for j in range(NJ):
        k = i * NJ + j
        p = P[k]
        cy = NF.cy_at(p[2])
        a0 = math.degrees(math.atan2(p[0], p[1] - cy))
        r0 = math.hypot(p[0], p[1] - cy)
        off = r0 - NF.rad_at(p[2], a0)
        a1 = a0 + da
        f = (p[2] - ZB[i]) / (ZT[i] - ZB[i])
        z1 = zb1 + f * (zt1 - zb1)
        cy1 = NF.cy_at(z1)
        r1 = NF.rad_at(z1, a1) + off
        newP[k] = (r1 * math.sin(math.radians(a1)), cy1 + r1 * math.cos(math.radians(a1)), z1)
        newW[k] = finish(weights_at(a1, j))
        moved.append(float(np.linalg.norm(newP[k] - p)))
# the two ends made mirror images where they meet: the collar as built is not symmetric (its base follows Larian's
# shirt's neckline, which is not: his right end stood 5.0 mm higher and 2.5 mm further back than his left, measured),
# so each moved column moves toward the mean of itself and its mirror, wholly at the ends, fading to nothing by column
# K (a fade over the front columns only, to 29 degrees, left them 3-8 mm apart and the jabot crossing the collar)
sym = []
for i in range(K + 1):
    s = 1.0 - i / K
    for j in range(NJ):
        kl, kr = i * NJ + j, (N_COL - 1 - i) * NJ + j
        L, R = newP[kl].copy(), newP[kr].copy()
        avg = (L + R * np.array([-1, 1, 1])) / 2
        newP[kl] = L + s * (avg - L)
        newP[kr] = R + s * (avg * np.array([-1, 1, 1]) - R)
        sym.append(float(np.linalg.norm(newP[kl] - L)))
# the caps' centres: the mean of their column
for c, i in ((N_COL * NJ, 0), (N_COL * NJ + 1, N_COL - 1)):
    newP[c] = newP[i * NJ:(i + 1) * NJ].mean(0)
    acc = {}
    for j in range(NJ):
        for g, w in newW[i * NJ + j].items():
            acc[g] = acc.get(g, 0.0) + w / NJ
    newW[c] = finish(acc)

# texel stretch along the collar on the moved columns (the UVs are kept)
def arc(PP, i0, i1):
    return float(np.mean([np.linalg.norm(PP[i1 * NJ + j] - PP[i0 * NJ + j]) for j in range(NJ)]))


stretch = [round(arc(newP, i, i + 1) / arc(P, i, i + 1), 2) for i in range(K)]
for v, p in zip(me.vertices, newP):
    v.co = Vector(p)
for k, v in enumerate(me.vertices):
    if newW[k] is W[k]:
        continue
    for g in list(v.groups):
        col.vertex_groups[g.group].remove([v.index])
    for g, w in newW[k].items():
        (col.vertex_groups.get(g) or col.vertex_groups.new(name=g)).add([v.index], w, "REPLACE")
had_custom = me.has_custom_normals
me.update()
gap_mm = float(np.linalg.norm(newP[N_COL * NJ] - newP[N_COL * NJ + 1])) * 1000
# symmetry: each left point against its mirror on the right
mir = []
for i in range(N_COL // 2):
    for j in range(NJ):
        a, b = newP[i * NJ + j], newP[(N_COL - 1 - i) * NJ + j]
        mir.append(abs(a[0] + b[0]) + abs(a[1] - b[1]) + abs(a[2] - b[2]))
report = dict(end_az_deg=END_AZ, columns_respread_each_end=K, old_end_az=A_OPEN, new_az_first=[round(float(a), 2) for a in new_az[:K + 1]],
              moved_vertices=len(moved), moved_mm=dict(max=round(max(moved) * 1000, 2), median=round(float(np.median(moved)) * 1000, 2)),
              caps_centres_apart_mm=round(gap_mm, 2), stretch_along_by_column=stretch, custom_normals=had_custom,
              mirror_mismatch_mm=round(max(mir) * 1000, 3),
              mirror_mismatch_moved_columns_mm=[round(max(mir[i * NJ:(i + 1) * NJ]) * 1000, 2) for i in range(K + 2)],
              symmetrised_move_mm=round(max(sym) * 1000, 2),
              base_old_new_top_by_new_az=bases, overlap_mm=OVERLAP * 1000, slope_mm_per_deg=SLOPE * 1000,
              shirt_top_less_overlap_by_degree={("his left" if k > 0 else "his right"): v for k, v in NEEDS.items()},
              front_z=[round(float(newP[:NJ, 2].min()), 4), round(float(newP[:NJ, 2].max()), 4)])
if OPT.get("weld", "1") == "1":
    report["weld"] = weld_front()
    assert report["weld"]["open_edges"] == 0 and report["weld"]["edges_over_two_faces"] == 0, report["weld"]
print("OUT", json.dumps(report))
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(report, indent=1), encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
elif "copy" in OPT:
    bpy.ops.wm.save_as_mainfile(filepath=OPT["copy"], copy=True)
    print("OUT trial copy", OPT["copy"])
