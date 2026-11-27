"""Raise the corset's neckline over the outer cups on one body, keeping its mesh (half-orc plan, stage G, 2026-11-24).

In game (1.1.0.21) the female half-orc's areola showed above the outer top of each cup. Her nipple sits where Body
Type 2's does, and the edge clears it by 15-21 mm (Body Type 3: 11.9), but her body's MSK (blue channel) paints a
much larger areola than Body Type 3's: about 40 mm across. Its soft rim reaches up to 7 mm over the edge at rest,
11 mm in her idles and walk, and more seen from above (the half-orc plan, §19). Her corset was carried from Body Type
2's (stage C2), and the rule rebuild that would key it to her breast stretched the embroidery 2.2x under her filled
underbust, so this lifts the carried mesh in place instead.

The shell is the creator's grid (tools/create_dorothy_corset.py: R rows x C2 columns, row 0 the neckline, row K
the cups' lower seam, column 0 the front centre, NH the back centre). Each shell vertex in rows 0..--rows rises by
--lift x the column profile x (1 - row/--rows): the edge takes the whole lift and the cup stretches evenly down to
its seam row, which stays, so the embroidery stretches evenly too. The profile is 0 up to column c0, rises
(smoothstep) to 1 at c1, holds to c2 and falls to 0 at c3 (--cols=c0,c1,c2,c3, left half, mirrored); the busk, the
centre notch and the side under the arm stay. A raised vertex keeps its column's horizontal direction from the
torso axis (the creator's, the centroid of the body's section inside --xlim) and its own distance off the skin
along it, so the cup keeps its stand-off. The neckline's piping and facing and the cup cords ride the shell: each
keeps its offset from its nearest point on the shell, turned with the shell's normal (refit_to_body.carry). The
result is made mirror-symmetric.

  blender.cmd --background reference/game/workbench/dorothy-hrc-neck-test.blend --python-exit-code 1
      --python tools/raise_dorothy_neckline.py -- --body=HRC_F [--lift=12] [--cols=6,12,20,27] [--rows=12] [--save]

Prints the lift at the edge, the cup's stretch, the shell's least skin offset, the corset's self-crossings and the
vest's least gap over the corset and crossings with it, before and after. Never saves without --save; with it, the
workbench is backed up first.
"""
import math
import shutil
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshlib as ml  # noqa: E402
import refit_to_body as rb  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opts = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
MM = 0.001
BODY = opts.get("body", "HRC_F")
LIFT = float(opts.get("lift", 12)) * MM
C0, C1, C2C, C3 = (int(c) for c in opts.get("cols", "6,12,20,27").split(","))
ROWS = int(opts.get("rows", 12))
# the creator's torso limits (create_dorothy_corset.py XLIM)
XLIM = float(opts.get("xlim", {"HUM_F": 0.16, "HUM_FS": 0.205, "GNO_F": 0.145, "HFL_F": 0.155, "DWR_F": 0.186,
                                "HRC_F": 0.215}[BODY]))
C2, NH, R, NB = 96, 48, 25, 5          # the creator's columns, half, rows and neckline rings (4 bead + facing)
TOP0 = R * C2                          # neckline rings: TOP0 + NB * column + ring
CORD0 = TOP0 + 2 * NB * C2             # after the hem rings: the cup cords


def profile(c):
    cl = c if c <= NH else C2 - c
    if cl <= C0 or cl >= C3:
        return 0.0
    if cl < C1:
        return rb.smoothstep((cl - C0) / (C1 - C0))
    if cl <= C2C:
        return 1.0
    return rb.smoothstep((C3 - cl) / (C3 - C2C))


def world(o):
    o.data.calc_loop_triangles()
    return (np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices]),
            np.array([tuple(t.vertices) for t in o.data.loop_triangles]))


corset = bpy.data.objects["DOR_Corset"]
body = bpy.data.objects[f"{BODY}_NKD_Body_A_Mesh"]
V, T = world(corset)
assert len(V) > CORD0, f"DOR_Corset has {len(V)} vertices: not the creator's layout"
grid_ok = all(set(p.vertices) == {r * C2 + c, r * C2 + c + 1, (r + 1) * C2 + c + 1, (r + 1) * C2 + c}
              for p, (r, c) in zip(corset.data.polygons, ((r, c) for r in range(R - 1) for c in range(NH))))
assert grid_ok, "DOR_Corset's first faces aren't the creator's shell grid"
BV, BF = ml.world_mesh(body, triangles=True)
bvh = BVHTree.FromPolygons(BV, BF, all_triangles=True)
SECTIONS = ml.BodySections(body)
_axes = {}


def axis(z):
    key = round(z, 4)
    if key not in _axes:
        _axes[key] = ml.poly_centroid(SECTIONS.hull(key, XLIM))[1]
    return Vector((0.0, _axes[key], z))


def skin_r(a, d):
    hit = bvh.ray_cast(a, d, 0.5)
    if hit[0] is None:
        raise RuntimeError(f"no skin from {tuple(round(c, 3) for c in a)} toward {tuple(round(c, 2) for c in d)}")
    return (hit[0] - a).length


def column_point(z, d, off):
    a = axis(z)
    q = a + d * (skin_r(a, d) + off)
    q.z = z
    return q


# --- the shell -------------------------------------------------------------------------------------------------
# Each lifted column is the curve the old rows' directions and offsets trace (interpolated by height fraction from
# the seam row) up to the new edge; the rows sit on it at their old fractions of its arc length, so the cup stretches
# evenly along the surface. An even split by height stretched the top rows most, where the upper breast slopes away
# (one row x1.73 for a 12 mm lift, 2026-11-24).
body_s = rb.Surface(np.array([tuple(p) for p in BV]), np.array(BF))
new = V.copy()
moved = []
for c in range(C2):
    pr = profile(c)
    if pr <= 0:
        continue
    idx = [r * C2 + c for r in range(ROWS + 1)]
    P = [Vector(V[i]) for i in idx]
    z = np.array([p.z for p in P])
    ds, offs = [], []
    for p in P:
        a = axis(p.z)
        h = p - a
        h.z = 0.0
        ds.append(h.normalized())
        offs.append(h.length - skin_r(a, ds[-1]))
    cum = np.zeros(ROWS + 1)                     # arc length from the seam row up to row r
    for r in range(ROWS - 1, -1, -1):
        cum[r] = cum[r + 1] + (P[r] - P[r + 1]).length
    frac = cum / cum[0]
    gs = body_s.signed(np.array([tuple(p) for p in P]))
    tz = (z - z[ROWS]) / (z[0] - z[ROWS])        # 1 at the edge, 0 at the seam row
    zt = z[0] + LIFT * pr

    def at(t):
        d = Vector([np.interp(t, tz[::-1], [v[k] for v in ds][::-1]) for k in range(3)]).normalized()
        q = column_point(z[ROWS] + t * (zt - z[ROWS]), d, float(np.interp(t, tz[::-1], offs[::-1])))
        # out along the ray to the old rows' distance off the skin along its normal (interpolated), never in: on
        # the upper breast's slope the ray's offset alone leaves the shell nearer the skin
        g_t = float(np.interp(t, tz[::-1], gs[::-1]))
        for _ in range(4):
            g = float(body_s.signed(np.array([tuple(q)]))[0])
            if g >= g_t - 2e-5:
                break
            q = q + d * (g_t - g)
        return q

    ts = np.linspace(0.0, 1.0, 241)
    Q = [at(t) for t in ts]
    sQ = np.concatenate([[0.0], np.cumsum([(b - a).length for a, b in zip(Q, Q[1:])])])
    for r in range(ROWS):
        new[idx[r]] = tuple(at(float(np.interp(frac[r], sQ / sQ[-1], ts))))
        moved.append(idx[r])
# The offset is kept along the column's ray; on the upper breast's slope that leaves a vertex nearer the skin along
# its normal. Push such a vertex back out along its ray to its old distance (never in).
moved = np.array(moved)
g_old = body_s.signed(V[moved])
for _ in range(4):
    g_new = body_s.signed(new[moved])
    short = np.maximum(0.0, g_old - g_new)
    if short.max() < 2e-5:
        break
    for i, s in zip(moved, short):
        if s > 0:
            a = axis(new[i][2])
            h = Vector(new[i]) - a
            h.z = 0.0
            new[i] = new[i] + np.array(h.normalized()) * s

# --- the piping, facing and cords ride the shell ----------------------------------------------------------------
shell_tris = []
for r in range(R - 1):
    for c in range(C2):
        a, b = r * C2 + c, r * C2 + (c + 1) % C2
        cc, dd = (r + 1) * C2 + (c + 1) % C2, (r + 1) * C2 + c
        shell_tris += [(a, b, cc), (a, cc, dd)]
shell_tris = np.array(shell_tris)
riders = np.r_[TOP0:TOP0 + NB * C2, CORD0:len(V)]
src_s = rb.Surface(V[:TOP0], shell_tris)
dst_s = rb.Surface(new[:TOP0], shell_tris)
carried, _, _ = rb.carry(V[riders], src_s, dst_s)
new[riders] = carried

# --- a mirror-symmetric lift -------------------------------------------------------------------------------------
# The carried corset is mirror-symmetric only to within 0.3 mm (her refit), so the move is made symmetric, not the
# positions. Partners by the creator's layout: column c and C2 - c in the shell and both ring sets; the second cup
# cord is the first one mirrored (meshlib.Part.mirrored keeps the vertex order).
mir = np.array([-1.0, 1.0, 1.0])
partner = np.arange(len(V))
for r in range(R):
    for c in range(C2):
        partner[r * C2 + c] = r * C2 + (C2 - c) % C2
for base in (TOP0, TOP0 + NB * C2):
    for c in range(C2):
        for k in range(NB):
            partner[base + NB * c + k] = base + NB * ((C2 - c) % C2) + k
half = (len(V) - CORD0) // 2
partner[CORD0:CORD0 + half] = np.arange(CORD0 + half, len(V))
partner[CORD0 + half:] = np.arange(CORD0, CORD0 + half)
worst = np.linalg.norm(V - V[partner] * mir, axis=1).max()
assert worst < 0.001, f"DOR_Corset's mirror partners are {worst * 1000:.2f} mm apart: not the creator's layout"
delta = new - V
delta = (delta + delta[partner] * mir) / 2
delta[np.abs(V[:, 0]) < 1e-7, 0] = 0.0
new = V + delta

# The cords keep at least their old gap over the shell, and at least the creator's CORD_GAP (0.3 mm). Her right cord
# sat 0.06 mm over the centre panel by the inner cup seam after the refit (it crossed it in her walk, run and sprint
# at stage D, 4-8 pairs), and the cup's 0.2 mm slide beside it closed that at rest (8 crossing pairs, 2026-11-24).
CORD_GAP = float(opts.get("cord-gap", 0.3)) * MM
cords = np.arange(CORD0, len(V))
dst_s = rb.Surface(new[:TOP0], shell_tris)
g_old = src_s.signed(V[cords])
g_want = np.where(g_old > 0, np.maximum(g_old, CORD_GAP), 0.0)
cord_lift = np.zeros(len(cords))
for _ in range(6):
    loc, _, dist, fn = dst_s.nearest(new[cords])
    g_new = np.sign(((new[cords] - loc) * fn).sum(1)) * dist
    short = np.where(g_old > 0, np.maximum(0.0, g_want - g_new), 0.0)
    if short.max() < 1e-6:
        break
    new[cords] += fn * short[:, None]
    cord_lift += short
g_end = rb.Surface(new[:TOP0], shell_tris).signed(new[cords])[g_old > 0]
print(f"OUT cords: {int((cord_lift > 1e-6).sum())} vertices lifted to keep their gap (at least {CORD_GAP / MM:.2f} mm), "
      f"by up to {cord_lift.max() / MM:.2f} mm; least gap over the shell {g_old[g_old > 0].min() / MM:.2f} -> "
      f"{g_end.min() / MM:.2f} mm")

# --- the layers over it -------------------------------------------------------------------------------------------
# --clear=<piece>:<mm> keeps that piece at least <mm> over the raised corset where it came closer than that (never
# more than its old distance): a smooth push out along the corset's normal (Gaussian, --sigma, mirror-symmetric, in
# passes, as tools/keep_layer_clear.py), with --riders on it moving by the field at their own points and --rigid
# parts by its mean. Her vest came to 1.68 mm over the raised outer cup; her vest facings sit 2.92 mm over the
# corset at their closest (stage C2).
clear_txt = ""
if "clear" in opts:
    over_name, g_mm = opts["clear"].split(":")
    GAP = float(g_mm) * MM
    sigma = float(opts.get("sigma", 8)) * MM
    over = bpy.data.objects[over_name]
    OV, OT = world(over)
    cs0, cs1 = rb.Surface(V, T), rb.Surface(new, T)
    d0 = cs0.nearest(OV)[2]
    target = np.minimum(d0, GAP)
    push = np.zeros_like(OV)
    first = None
    # both ways: the piece's vertices over the corset, and the corset's raised vertices under the piece (a piped edge
    # can come nearer a face of the piece than any of its vertices)
    up = np.flatnonzero(np.linalg.norm(new - V, axis=1) > 1e-6)
    d0b = rb.Surface(OV, OT).nearest(V[up])[2]
    target_b = np.minimum(d0b, GAP)
    for _ in range(int(opts.get("passes", 100))):
        cur = OV + push
        loc, _, dist, fn = cs1.nearest(cur)
        sgn = np.sign(((cur - loc) * fn).sum(1))
        deficit = np.where(sgn > 0, np.maximum(0.0, target - dist), 0.0)
        ps = rb.Surface(cur, OT)
        locb, _, distb, fnb = ps.nearest(new[up])
        fnb = fnb * np.sign(((locb - new[up]) * fnb).sum(1))[:, None]     # the piece's normal, away from the corset
        defb = np.maximum(0.0, target_b - distb)
        worst = max(deficit.max(), defb.max())
        if first is None:
            first = (int((deficit > 1e-5).sum() + (defb > 1e-5).sum()), float(worst),
                     cur[np.argmax(deficit)] if deficit.max() >= defb.max() else locb[np.argmax(defb)])
        if worst < 2e-5:
            break
        pool = np.concatenate([cur, locb])
        vec = np.concatenate([fn * deficit[:, None], fnb * defb[:, None]])
        field = rb.spatial_smooth(np.concatenate([pool, pool * mir]), np.concatenate([vec, vec * mir]), cur, sigma)
        push += np.nan_to_num(field)
    riders_o = [bpy.data.objects[n] for n in opts.get("riders", "").split(",") if n]
    rigid = set(n for n in opts.get("rigid", "").split(",") if n)
    moves = {over_name: push}
    for o in riders_o:
        RVo = world(o)[0]
        d = np.nan_to_num(rb.spatial_smooth(np.concatenate([OV, OV * mir]), np.concatenate([push, push * mir]),
                                            RVo, sigma))
        if o.name in rigid:
            for g in rb.rigid_groups(RVo, rb.mesh_edges(o.data))[0]:
                g = np.concatenate(g)
                d[g] = d[g].mean(0)
        moves[o.name] = d
    final = cs1.nearest(OV + push)[2]
    finalb = rb.Surface(OV + push, OT).nearest(new[up])[2]
    clear_txt = (f"OUT {over_name}: {first[0]} vertices closer than {GAP / MM:.2f} mm to the raised corset (and than "
                 f"before), by up to {first[1] / MM:.2f} mm at {tuple(np.round(first[2], 3))}; pushed out by up to "
                 f"{np.linalg.norm(push, axis=1).max() / MM:.2f} mm; least gap from its vertices {cs1.nearest(OV)[2].min() / MM:.2f} -> "
                 f"{final.min() / MM:.2f} mm (from the raised corset's vertices {rb.Surface(OV, OT).nearest(new[up])[2].min() / MM:.2f} -> "
                 f"{finalb.min() / MM:.2f}); riders moved by up to "
                 + ", ".join(f"{n} {np.linalg.norm(d, axis=1).max() / MM:.2f}" for n, d in moves.items() if n != over_name))

# --- report --------------------------------------------------------------------------------------------------------
shift = np.linalg.norm(new - V, axis=1)
edge = [c for c in range(NH + 1)]
lift_edge = [(c, (new[c, 2] - V[c, 2]) / MM) for c in edge if profile(c) > 0]
# the cup's stretch down each column (rows 0..ROWS), against the old
def col_len(P, c):
    return sum(np.linalg.norm(P[(r + 1) * C2 + c] - P[r * C2 + c]) for r in range(ROWS))


stretch = max(col_len(new, c) / col_len(V, c) for c in range(NH + 1) if profile(c) > 0)
row_spread = max(max(np.linalg.norm(new[(r + 1) * C2 + c] - new[r * C2 + c]) / np.linalg.norm(V[(r + 1) * C2 + c] - V[r * C2 + c])
                     for r in range(ROWS)) / (col_len(new, c) / col_len(V, c)) for c in range(NH + 1) if profile(c) > 0)
row_stretch = max(np.linalg.norm(new[(r + 1) * C2 + c] - new[r * C2 + c]) /
                  np.linalg.norm(V[(r + 1) * C2 + c] - V[r * C2 + c])
                  for r in range(ROWS) for c in range(NH + 1) if profile(c) > 0)
off_before = body_s.signed(V[moved])
off_after = body_s.signed(new[moved])
x_before = rb.crossing_pairs(V, T)
x_after = rb.crossing_pairs(new, T)
REG = {1: "cups", 2: "centre", 3: "side-front", 4: "side/back", 5: "busk", 6: "piping", 7: "facings", 8: "cords"}
tag = np.array([d.value for d in corset.data.attributes["DOR_Region"].data])
corset.data.calc_loop_triangles()
tri_poly = np.array([t.polygon_index for t in corset.data.loop_triangles])
for i, j in sorted(x_after - x_before):
    print(f"OUT new crossing: {REG.get(tag[tri_poly[i]])} x {REG.get(tag[tri_poly[j]])} at "
          f"{tuple(np.round(new[T[i]].mean(0), 3))}")
vest_txt = ""
others = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("DOR_") and o is not corset
          and o.visible_get()]
t0, t1 = rb.tree_of(V, T), rb.tree_of(new, T)
moved_all = np.flatnonzero(shift > 1e-6)
moves = moves if "clear" in opts else {}
before_after = {}
for o in others:
    OV, OT = world(o)
    OV2 = OV + moves.get(o.name, 0.0)
    so, so2 = rb.Surface(OV, OT), rb.Surface(OV2, OT)
    d0, d1 = so.nearest(V[moved_all])[2], so2.nearest(new[moved_all])[2]
    to, to2 = rb.tree_of(OV, OT), rb.tree_of(OV2, OT)
    before_after[o.name] = (to, to2)
    n0, n1 = len(to.overlap(t0)), len(to2.overlap(t1))
    if d1.min() < 0.006 or n0 or n1:
        vest_txt += (f"; {o.name}: least distance from the moved part {d0.min() / MM:.2f} -> {d1.min() / MM:.2f} mm, "
                     f"crossing pairs {n0} -> {n1}")
for a_name in moves:
    for b_name in moves:
        if a_name < b_name:
            (ta, ta2), (tb, tb2) = before_after[a_name], before_after[b_name]
            vest_txt += f"; {a_name} x {b_name} crossing pairs {len(ta.overlap(tb))} -> {len(ta2.overlap(tb2))}"
print(f"OUT lift {LIFT / MM:.1f} mm, columns {C0},{C1},{C2C},{C3}, rows 0..{ROWS}; edge lift by column (left): "
      + " ".join(f"{c}:{v:.1f}" for c, v in lift_edge))
print(f"OUT moved {len(moved)} shell vertices and {int((shift[riders] > 1e-6).sum())} piping/facing/cord vertices; "
      f"most {shift.max() / MM:.1f} mm; cup columns stretch by up to x{stretch:.3f} (one row x{row_stretch:.3f}, "
      f"x{row_spread:.3f} its column's)")
print(f"OUT shell off the skin where it moved: least {off_before.min() / MM:.2f} -> {off_after.min() / MM:.2f} mm, "
      f"median {np.median(off_before) / MM:.2f} -> {np.median(off_after) / MM:.2f}")
print(f"OUT corset self-crossings {len(x_before)} -> {len(x_after)}{vest_txt}")
if clear_txt:
    print(clear_txt)
print("OUT neckline z (left, every 4th column): " + " ".join(f"{c}:{V[c, 2]:.4f}->{new[c, 2]:.4f}" for c in range(0, 29, 4)))

inv = corset.matrix_world.inverted()
for v, p in zip(corset.data.vertices, new):
    v.co = inv @ Vector(p)
corset.data.update()
for n, d in moves.items():
    o = bpy.data.objects[n]
    inv = o.matrix_world.inverted()
    for v, p in zip(o.data.vertices, world(o)[0] + d):
        v.co = inv @ Vector(p)
    o.data.update()
if "--save" in ARGS:
    path = Path(bpy.data.filepath)
    backup = path.with_name(f"{path.stem}-{time.strftime('%Y%m%d-%H%M%S')}{path.suffix}")
    shutil.copy2(path, backup)
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath, "backup", backup.name)
