"""Lay the shorts' waistband and fly out again on a body the refit squeezes at the waist (gnome plan §10, C1).

The body map carries the shorts as Larian reshaped the body. A gnome's front is short from the navel up (the map
takes Body Type 1's 1.11-1.29 m to x0.55-0.59 of its length), so the carried waistband came to 26 mm deep where it
is 44 mm on Body Type 1, while the belt and buckle over it kept their height. The waistband button no longer fit
between the waistband seam and the buckle, and the top two buttons overlapped (40 crossing pairs). Larian's gnome
camp clothes keep their torso bands, collars and cuffs at 0.9-1.1 of their human size (gnome plan §3).

So, on the refitted workbench:
- The waistband keeps Body Type 1's depth at the hardware's scale (--scale, the buttons' --rigid-scale=piece
  factor): each of the pelvis tube's columns (create_dorothy_shorts.py: the band's rows from its top ring down to
  the seam, then the body's rows down to the hip ring at z 1.000) is resampled along its own refitted polyline, the
  band's rows at scale x their Body Type 1 arc length below the top ring. The rows between the seam and the hip
  ring share out the rest of the column at one scale down to just below the last fly button (BLEND_Z), then blend
  by a smoothstep into the map's own scale at the hip ring, so the texture runs down the fly at one scale and
  doesn't step at the ring (a straight share to the ring stepped x0.69 there at the front). (First version: the map's own arc there plus a smoothstep give-back. The map squeezes
  the middle of her front to about x0.55 and the bottom hardly at all, so the texture went with it, and the fly
  buttons, evenly spaced, came 3-15 mm off the shadows baked under Body Type 1's buttons. Placed on those shadows
  instead, the gaps were 17, 18, 20, 29 and 34 mm.) Every vertex stays on the refitted surface, so the shape and the
  clearances don't change; only where the rows lie on it does.
- The placket rides the resampled shell (refit_to_body.carry), so it stays on the same cloth.
- Each of the six buttons goes where its Body Type 1 anchor (the nearest placket point) lands on the resampled
  placket, so it covers the shadow baked under it. With the fly's texture at one scale, the four lower gaps come
  out even, as on Body Type 1. Each button is set from its Body Type 1 shape in its anchor's frame (normal, and
  down the fly) at the scale, then kept at least its Body Type 1 gap over the placket.

- With --buckle-to-belt (halfling plan, C1, 2026-11-22; off unless named), the buckle is set again from its Body Type 1
  shape the same way: its anchor (the nearest belt point to its centre) carried on the belt, which keeps its topology,
  and its shape in the anchor's frame (the belt's normal, and up) at the belt's height ratio near the buckle (her
  belt over Body Type 1's), then kept at least its Body Type 1 gap over the belt. A buckle threads its belt, so it
  takes the belt's scale, not the body's: one scale per piece made her buckle x1.127 with her girth (the belt's
  length) while the belt kept Body Type 1's height, and it sank 0.07 mm into the belt (16 crossing pairs).

- With --loop-widths (dwarf plan, C1, 2026-11-23; off unless named), each belt loop goes back to its Body Type 1 width
  across the belt: scaled about its own centre along the belt's horizontal tangent there. The refit stretches the loops
  round the waist with the body: on the female dwarf (waist 281 mm wide; Body Type 1 208) the front loops came out
  15.4 mm across against 12.1 (halfling 13.3, Body Type 3 12.2). Belt loops are sewn trim, so they keep their size, as
  the hardware does. Over 12-15 mm of belt the narrowing moves no point off the belt by more than its curve's sagitta.

  blender.cmd --background reference/game/workbench/dorothy-gno.blend --python-exit-code 1
      --python tools/layout_dorothy_fly.py -- --source=reference/game/workbench/dorothy.blend --scale=0.852
      [--buckle-to-belt] [--loop-widths] [--save]
"""
import shutil
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import refit_to_body as rb  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
ARGS = sys.argv[sys.argv.index("--") + 1:]
opts = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
SCALE = float(opts["scale"])
BAND, BODY, FACING, PLACKET = 1, 2, 4, 6       # create_dorothy_shorts.py REGION
HIP_Z = 1.000                                 # the pelvis tube's lowest ring on Body Type 1
BLEND_Z = 1.025                               # below the last fly button (Body Type 1: z 1.0355, r 8.5 mm) [mine]
STEP = 0.0005                                 # sampling step down the placket's centre line


def world(o):
    return np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])


def put(o, pos):
    inv = o.matrix_world.inverted()
    for v, p in zip(o.data.vertices, pos):
        v.co = inv @ Vector(p)
    o.data.update()


def tris_of(o):
    o.data.calc_loop_triangles()
    return (np.array([tuple(t.vertices) for t in o.data.loop_triangles]),
            np.array([t.polygon_index for t in o.data.loop_triangles]))


src_path = Path(opts["source"])
src_path = src_path if src_path.is_absolute() else ROOT / src_path
names = ["DOR_Shorts", "DOR_Buttons", "DOR_Belt", "DOR_Buckle", "DOR_BeltLoops"]
with bpy.data.libraries.load(str(src_path), link=False) as (lib, into):
    into.objects = list(names)
src = dict(zip(names, into.objects))
shorts, buttons = bpy.data.objects["DOR_Shorts"], bpy.data.objects["DOR_Buttons"]
S, G = world(src["DOR_Shorts"]), world(shorts)
reg = np.array([d.value for d in shorts.data.attributes["DOR_Region"].data])
polys = [tuple(p.vertices) for p in shorts.data.polygons]
tris, tri_poly = tris_of(shorts)

# --- the pelvis tube's columns -------------------------------------------------------------------------------------
shell = [q for q, r in zip(polys, reg) if r in (BAND, BODY)]
in_band = {v for q, r in zip(polys, reg) if r == BAND for v in q}
in_body = {v for q in shell for v in q} - in_band
top = sorted(in_band & {v for q, r in zip(polys, reg) if r == FACING for v in q})
adj = {}
for q in shell:
    for k in range(len(q)):
        a, b = q[k], q[(k + 1) % len(q)]
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)
faces_at = {}
for q in shell:
    for v in q:
        faces_at.setdefault(v, []).append(set(q))
top_set = set(top)
columns = []
for v in top:                       # walk the quad grid down: the next vertex shares no face with the last edge
    nxt = adj[v] - top_set
    if len(nxt) != 1:
        raise SystemExit(f"top ring vertex {v}: {len(nxt)} neighbours below")
    col = [v, nxt.pop()]
    while S[col[-1], 2] > HIP_Z + 1e-6:
        prev, cur = col[-2], col[-1]
        beside = set().union(*[f for f in faces_at[cur] if prev in f])
        nxt = adj[cur] - beside
        if len(nxt) != 1:
            raise SystemExit(f"column from {v} breaks at {cur} ({len(nxt)} ways down)")
        col.append(nxt.pop())
    columns.append(col)
covered = {v for c in columns for v in c}
missing = (in_band | in_body) - covered
if missing:
    raise SystemExit(f"{len(missing)} shell vertices lie on no column")

new = G.copy()
depth_before, depth_after, worst_ratio, slopes = [], [], np.inf, []
for col in columns:
    s_arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(S[col], axis=0), axis=1))]
    g_arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[col], axis=0), axis=1))]
    seam = max(i for i, v in enumerate(col) if v in in_band)
    T, end = s_arc[seam], s_arc[-1]
    # Below the seam: one scale c down to BLEND_Z, then a smoothstep from c to the map's own scale m at the hip ring,
    # so the texture doesn't step there; c is what makes the column's length come out right.
    s1 = min(max(np.interp(-BLEND_Z, -S[col, 2], s_arc), T), end)
    m = (g_arc[-1] - g_arc[-2]) / (s_arc[-1] - s_arc[-2])
    c = (g_arc[-1] - SCALE * T - (end - s1) * m / 2) / ((s1 - T) + (end - s1) / 2)
    x = np.clip((s_arc - s1) / max(end - s1, 1e-12), 0.0, 1.0)
    want = np.where(s_arc <= T, SCALE * s_arc,
                    SCALE * T + c * (np.minimum(s_arc, s1) - T) + (end - s1) * (c * x + (m - c) * (x ** 3 - x ** 4 / 2)))
    slopes.append((c, m, *S[col[-1]]))
    steps = np.diff(want) / np.maximum(np.diff(g_arc), 1e-12)
    worst_ratio = min(worst_ratio, steps.min())
    if (np.diff(want) <= 0).any():
        raise SystemExit("a column's rows would cross")
    for k in range(3):
        new[col, k] = np.interp(want, g_arc, G[col, k])
    depth_before.append((S[col[0]], g_arc[seam]))
    depth_after.append(want[seam])
new[np.abs(G[:, 0]) < 1e-7, 0] = G[np.abs(G[:, 0]) < 1e-7, 0]          # the centre seam stays on x = 0
front = int(np.argmax([p[1] for p, _ in depth_before]))
back = int(np.argmin([p[1] for p, _ in depth_before]))
print(f"OUT waistband depth (seam below the top ring, along the cloth): front {depth_before[front][1] * 1000:.1f} -> "
      f"{depth_after[front] * 1000:.1f} mm, back {depth_before[back][1] * 1000:.1f} -> {depth_after[back] * 1000:.1f} mm "
      f"(Body Type 1: 44 x {SCALE} = {44 * SCALE:.1f}); rows below stretch x{worst_ratio:.2f} at the least")
_k = np.array(slopes)
print(f"OUT seam to z {BLEND_Z}: x{_k[:, 0].min():.2f}-{_k[:, 0].max():.2f} of Body Type 1's arc, then to the map's "
      f"x{_k[:, 1].min():.2f}-{_k[:, 1].max():.2f} at the hip ring")
if "--debug" in ARGS:
    for row in sorted(_k.tolist(), key=lambda r: np.arctan2(r[2], r[3])):
        print(f"OUT  ring at Body Type 1 ({row[2]:+.3f}, {row[3]:+.3f}): x{row[0]:.2f}, then x{row[1]:.2f} at the ring")

# --- the placket rides the resampled shell ---------------------------------------------------------------------------
rest_t = tris[reg[tri_poly] != PLACKET]
pk_v = np.unique(np.concatenate([np.array(q) for q, r in zip(polys, reg) if r == PLACKET]))
moved, _, _ = rb.carry(G[pk_v], rb.Surface(G, rest_t), rb.Surface(new, rest_t))
new[pk_v] = moved
print(f"OUT placket: {len(pk_v)} vertices carried on the resampled shell, moved up to "
      f"{np.linalg.norm(moved - G[pk_v], axis=1).max() * 1000:.1f} mm")

# --- the buttons ------------------------------------------------------------------------------------------------------
pk_t = tris[reg[tri_poly] == PLACKET]
src_pk, new_pk = rb.Surface(S, pk_t), rb.Surface(new, pk_t)
B_src, B_now = world(src["DOR_Buttons"]), world(buttons)
groups, _ = rb.rigid_groups(B_src, rb.mesh_edges(src["DOR_Buttons"].data))
groups = sorted([np.concatenate(g) for g in groups], key=lambda g: -B_src[g, 2].mean())


def on_surface(surf, points):
    """Nearest point, its triangle, barycentric coordinates and the smooth normal, turned to face +y (out)."""
    loc, face, _, _ = surf.nearest(points)
    t = surf.tris[face]
    bary = rb.barycentric(loc, surf.pos[t[:, 0]], surf.pos[t[:, 1]], surf.pos[t[:, 2]])
    n = np.einsum("nk,nkj->nj", bary, surf.normals[t])
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    n *= np.sign(n[:, 1:2])
    return loc, t, bary, n


def at(surf, t, bary):
    return np.einsum("nk,nkj->nj", bary, surf.pos[t])


# the source anchors (nearest placket point to each button's centre) and the placket's centre line between them
anc_s, anc_t, anc_b, anc_n = on_surface(src_pk, np.array([B_src[g].mean(0) for g in groups]))
tree = BVHTree.FromPolygons([Vector(p) for p in S], [tuple(map(int, t)) for t in pk_t], all_triangles=True)
line_s, line_t = [], []
for z in np.arange(anc_s[0, 2], anc_s[-1, 2] - 1e-9, -STEP):
    hit, _, i, _ = tree.ray_cast(Vector((0.0, 0.5, z)), Vector((0.0, -1.0, 0.0)))
    if hit is not None:
        line_s.append(hit[:])
        line_t.append(i)
line_s = np.array(line_s)
lt = pk_t[line_t]
line_b = rb.barycentric(line_s, S[lt[:, 0]], S[lt[:, 1]], S[lt[:, 2]])
line_g = at(new_pk, lt, line_b)
arc_s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line_s, axis=0), axis=1))]
arc_g = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line_g, axis=0), axis=1))]
src_arcs = np.interp(anc_s[:, 2], line_s[::-1, 2], arc_s[::-1])
targets = np.interp(src_arcs, arc_s, arc_g)            # each anchor where its centre-line point lands
tp = np.array([np.interp(targets, arc_g, line_g[:, k]) for k in range(3)]).T
tp_loc, tp_t, tp_b, tp_n = on_surface(new_pk, tp)


def frame(n, down):
    d = down - n * (down * n).sum(1, keepdims=True)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    return np.stack([n, d, np.cross(n, d)], axis=2)        # columns: normal, down the fly, across


def down_at(line, arcs, a):
    p0 = np.array([np.interp(a - 0.002, arcs, line[:, k]) for k in range(3)]).T
    p1 = np.array([np.interp(a + 0.002, arcs, line[:, k]) for k in range(3)]).T
    return p1 - p0


F_s = frame(anc_n, down_at(line_s, arc_s, src_arcs))
F_t = frame(tp_n, down_at(line_g, arc_g, targets))
B_new = B_now.copy()
pk_tree_new = rb.Surface(new, pk_t)
floors = []
for k, g in enumerate(groups):
    R = F_t[k] @ F_s[k].T
    B_new[g] = tp_loc[k] + SCALE * (B_src[g] - anc_s[k]) @ R.T
    gap_src = src_pk.signed(B_src[g]).min()
    gap = pk_tree_new.signed(B_new[g]).min()
    lift = max(0.0, gap_src - gap)
    B_new[g] += tp_n[k] * lift
    floors.append((gap_src, gap + lift, lift))
z = [B_new[g].mean(0)[2] for g in groups]
print(f"OUT buttons: centres z {[round(v * 1000, 1) for v in z]} mm; gaps along the placket "
      f"{[round(v * 1000, 1) for v in np.diff(targets)]} mm (Body Type 1 {[round(v * 1000, 1) for v in np.diff(src_arcs)]}); "
      f"over the placket {[round(f[1] * 1000, 2) for f in floors]} mm (Body Type 1 {[round(f[0] * 1000, 2) for f in floors]})")

# --- the buckle (--buckle-to-belt) ---------------------------------------------------------------------------------
belt, buckle = bpy.data.objects["DOR_Belt"], bpy.data.objects["DOR_Buckle"]
K_now = world(buckle)
K_new = K_now
if "--buckle-to-belt" in ARGS:
    L_src, L_now = world(src["DOR_Belt"]), world(belt)
    if L_src.shape != L_now.shape:
        raise SystemExit("the belt's topology differs from Body Type 1's")
    l_tris, _ = tris_of(belt)
    belt_src, belt_now = rb.Surface(L_src, l_tris), rb.Surface(L_now, l_tris)
    K_src = world(src["DOR_Buckle"])
    k_anc, k_t, k_b, k_n = on_surface(belt_src, K_src.mean(0, keepdims=True))
    k_tgt = at(belt_now, k_t, k_b)
    k_loc, _, _, k_nt = on_surface(belt_now, k_tgt)

    def belt_height(P, cx):
        m = (np.abs(np.abs(P[:, 0] - cx) - 0.045) < 0.015) & (P[:, 1] > np.median(P[:, 1]))
        return np.ptp(P[m, 2])
    h_src, h_now = belt_height(L_src, k_anc[0, 0]), belt_height(L_now, k_loc[0, 0])
    k_scale = h_now / h_src
    up = np.array([[0.0, 0.0, -1.0]])
    R = frame(k_nt, up)[0] @ frame(k_n, up)[0].T
    K_new = k_loc[0] + k_scale * (K_src - k_anc[0]) @ R.T
    gap_src = belt_src.signed(K_src).min()
    gap = belt_now.signed(K_new).min()
    k_lift = max(0.0, gap_src - gap)
    K_new = K_new + k_nt[0] * k_lift
    s_was = np.sqrt(((K_now - K_now.mean(0)) ** 2).sum(1).mean() / ((K_src - K_src.mean(0)) ** 2).sum(1).mean())
    print(f"OUT buckle: belt height near it {h_src * 1000:.1f} -> {h_now * 1000:.1f} mm, so x{k_scale:.3f} (was x{s_was:.3f});"
          f" size {np.round(np.ptp(K_now, 0) * 1000, 1)} -> {np.round(np.ptp(K_new, 0) * 1000, 1)} mm (Body Type 1"
          f" {np.round(np.ptp(K_src, 0) * 1000, 1)}); over the belt {gap_src * 1000:.2f} mm as on Body Type 1"
          f" (lifted {k_lift * 1000:.2f})")

# --- the belt loops (--loop-widths) ---------------------------------------------------------------------------------
lp = bpy.data.objects["DOR_BeltLoops"]
LP_now = world(lp)
LP_new = LP_now
if "--loop-widths" in ARGS:
    LP_src = world(src["DOR_BeltLoops"])
    if LP_src.shape != LP_now.shape:
        raise SystemExit("the belt loops' topology differs from Body Type 1's")
    l_tris_, _ = tris_of(belt)
    b_now_, b_src_ = rb.Surface(world(belt), l_tris_), rb.Surface(world(src["DOR_Belt"]), l_tris_)

    def across(surf, c):
        _, _, _, fn = surf.nearest(c[None])
        t = np.cross([0.0, 0.0, 1.0], fn[0])
        return t / np.linalg.norm(t)
    LP_new = LP_now.copy()
    l_groups, _ = rb.rigid_groups(LP_now, np.array([tuple(e.vertices) for e in lp.data.edges]))
    widths = []
    for g in l_groups:
        idx = np.concatenate(g) if isinstance(g, list) else np.asarray(g)
        c, c0 = LP_now[idx].mean(0), LP_src[idx].mean(0)
        t, t0 = across(b_now_, c), across(b_src_, c0)
        a = (LP_now[idx] - c) @ t
        w, w0 = np.ptp(a), np.ptp((LP_src[idx] - c0) @ t0)
        LP_new[idx] = LP_now[idx] - (1.0 - w0 / w) * a[:, None] * t[None]
        widths.append((round(float(np.degrees(np.arctan2(c[0], c[1])))), round(w * 1000, 1), round(w0 * 1000, 1)))
    print("OUT belt loops across the belt (angle round the waist, mm -> Body Type 1's):",
          [f"{a:+d} deg {w} -> {w0}" for a, w, w0 in sorted(widths)])

# --- checks -----------------------------------------------------------------------------------------------------------
b_tris, _ = tris_of(buttons)
checks = {
    "shorts self": (rb.self_crossings(G, tris), rb.self_crossings(new, tris)),
    "buttons self": (rb.self_crossings(B_now, b_tris), rb.self_crossings(B_new, b_tris)),
}
for name, o in (("shorts", None), ("belt", belt), ("buckle", buckle)):
    if o is None:
        a0_, a1_ = (G, tris), (new, tris)
    else:
        ot, _ = tris_of(o)
        a0_ = a1_ = (world(o), ot)
    n0 = len(rb.tree_of(B_now, b_tris).overlap(rb.tree_of(*a0_)))
    n1 = len(rb.tree_of(B_new, b_tris).overlap(rb.tree_of(*a1_)))
    checks[f"buttons x {name}"] = (n0, n1)
lt_, _ = tris_of(lp)
checks["shorts x loops"] = (len(rb.tree_of(G, tris).overlap(rb.tree_of(LP_now, lt_))),
                            len(rb.tree_of(new, tris).overlap(rb.tree_of(LP_new, lt_))))
checks["loops x belt"] = (len(rb.tree_of(LP_now, lt_).overlap(rb.tree_of(world(belt), tris_of(belt)[0]))),
                          len(rb.tree_of(LP_new, lt_).overlap(rb.tree_of(world(belt), tris_of(belt)[0]))))
checks["loops self"] = (rb.self_crossings(LP_now, lt_), rb.self_crossings(LP_new, lt_))
for o in (bpy.data.objects["DOR_ShortsLace"], bpy.data.objects["DOR_Garters"], belt):
    ot, _ = tris_of(o)
    checks[f"shorts x {o.name[4:]}"] = (len(rb.tree_of(G, tris).overlap(rb.tree_of(world(o), ot))),
                                        len(rb.tree_of(new, tris).overlap(rb.tree_of(world(o), ot))))
k_tris, _ = tris_of(buckle)
for o in (belt, lp, shorts):
    ot, _ = tris_of(o)
    a0_ = (G, tris) if o is shorts else (LP_now, ot) if o is lp else (world(o), ot)
    a1_ = (new, tris) if o is shorts else (LP_new, ot) if o is lp else (world(o), ot)
    checks[f"buckle x {o.name[4:]}"] = (len(rb.tree_of(K_now, k_tris).overlap(rb.tree_of(*a0_))),
                                        len(rb.tree_of(K_new, k_tris).overlap(rb.tree_of(*a1_))))
checks["buckle x buttons"] = (len(rb.tree_of(K_now, k_tris).overlap(rb.tree_of(B_now, b_tris))),
                              len(rb.tree_of(K_new, k_tris).overlap(rb.tree_of(B_new, b_tris))))
checks["buckle self"] = (rb.self_crossings(K_now, k_tris), rb.self_crossings(K_new, k_tris))
print("OUT crossing pairs, refit -> laid out:", {k: f"{a} -> {b}" for k, (a, b) in checks.items()})

put(shorts, new)
put(buttons, B_new)
put(buckle, K_new)
put(lp, LP_new)
for o in into.objects:
    bpy.data.objects.remove(o)
if SAVE:
    path = Path(bpy.data.filepath)
    backup = path.with_name(f"{path.stem}-{time.strftime('%Y%m%d-%H%M%S')}{path.suffix}")
    shutil.copy2(path, backup)
    bpy.ops.wm.save_mainfile()
    print("OUT backed up", backup.name, "and saved", path.name)
