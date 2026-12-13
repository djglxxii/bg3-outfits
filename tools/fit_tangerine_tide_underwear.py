"""Fit plain full briefs, cut from the lower half of Larian's Human Female Underwear, under the Tangerine Tide skirt.

From the fitted skirt workbench:
  tools/bin/blender.cmd --background reference/game/workbench/tangerine-tide.blend
    --python-exit-code 1 --python tools/fit_tangerine_tide_underwear.py -- --save
  tools/bin/blender.cmd --background reference/game/workbench/tangerine-tide.blend
    --python-exit-code 1 --python tools/fit_tangerine_tide_underwear.py -- --render
  python tools/fit_tangerine_tide_underwear.py sheet

Attempt 2 (2026-12-12). The donor is a high-waisted laced pair (waist edge z 1.207-1.212). Made as a tailor would:
  1. The laced fly is cut out (|x| < 26 mm, z > 1.045, front) and the hole is filled with a plain front panel (a
     Coons patch between the cut edges, made exactly symmetric), so the front is smooth cloth. Its UVs and weights are
     interpolated from the cut edges.
  2. The body is cut level below the skirt band and the donor's own finished top edge (the top 8.5 mm: the turned
     cap and the row under it) is lowered onto the cut and sewn on with one row of faces. Nothing is squashed: the
     cloth below the cut keeps Larian's fit and wrinkles at the height Larian made them.
  3. The cloth is fitted between the body and the skirt (single shell, no added thickness) and skinned.
"""

import argparse
import json
import math
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "projects/tangerine-tide-clothes/review/briefs-fit.json"
OUTD = ROOT / "projects/tangerine-tide-clothes/review/briefs"
SHEET = OUTD / "briefs-sheet.png"
SOLE = -0.00676  # the body's lowest point (sole), world z

try:
    import bmesh
    import bpy
    import numpy as np
    from mathutils import Matrix, Vector
    from mathutils.bvhtree import BVHTree
    sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
    import meshlib as ml
    import skinlib as sl
except ImportError:  # the sheet step runs in plain Python
    bpy = None

SOURCE_NAME = "HUM_F_CLT_Humans_Underwear_A"
SOURCE = ROOT / f"reference/game/vanilla/underwear/{SOURCE_NAME}.gltf"
WORKBENCH = ROOT / "reference/game/workbench/tangerine-tide.blend"
BODY = "HUM_F_NKD_Body_A_Mesh"
SKIRT, BAND, TEE = "TT_Skirt", "TT_SkirtBand", "TT_TeeY2K"
CLOTH = "TT_Briefs"
LOWER_TOP = 1.225  # between the highest shorts vertices and the lowest top vertices
CENTRE_Y = .027  # the body's vertical axis (x 0, y 27 mm) for azimuths and radii
# The plain front panel replaces the laced fly: the slit runs z 1.0605-1.2066 and its eyelets reach |x| 17 mm [donor].
FLY_X, FLY_Z = .026, 1.045  # [mine] the cut-out region, with the puckers round the slit
PANEL_COLUMN, PANEL_ROW = .0052, .005  # [mine] about the donor's spacing beside the fly, before the panel subdivision
# Top edge: the band's lower edge is z 1.1349-1.1357 (114.2 cm above the sole) [measured]; level just under it.
TARGET_TOP = SOLE + 1.131  # 113.1 cm above the sole [mine]. The brief asked 113.5-114.0, but there the skirt's inner
# face comes within 0.5-1.0 mm of the body at the back hips (azimuth ~141 and ~240 degrees; measured, skin to the skirt's
# nearest point: 1.01 mm at 113.5, 0.72 at 113.9, 0.50 at 114.1) and at 113.5 the fit could not hold the cloth 0.3 mm off
# the skin and 0.55 mm off the skirt (25 body and 27 skirt crossings). 113.1 (room 1.47 mm) fits with none.
EDGE_DEPTH = .0085  # the donor's finished edge: the cap and the row 5-6.5 mm under it [measured]
SEW_GAP = .0015  # [mine] the sewn row between the lowered edge and the cut
SKIN_TARGET = .0045
LINING_TARGET = .0010  # from the skirt's inner face where there is room (attempt 1)
LINING_MIN = .0006  # [mine] where the skirt sits close to the body: the brief's 0.5 mm minimum and 0.1 mm to spare
CAP_SKIN = .0002  # [mine] the turned cap's inner edge stays this far off the skin; the cap narrows to keep it


def points(obj):
    return np.array([tuple(obj.matrix_world @ v.co) for v in obj.data.vertices])


def triangles(obj):
    obj.data.calc_loop_triangles()
    return np.array([tuple(t.vertices) for t in obj.data.loop_triangles])


def components(bm):
    pending = set(bm.verts)
    while pending:
        component = [pending.pop()]
        for vert in component:
            for edge in vert.link_edges:
                other = edge.other_vert(vert)
                if other in pending:
                    pending.remove(other)
                    component.append(other)
        yield component


def import_donor():
    """The donor's lower main panel (no lacing), welded, in world space, UVs on face corners."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(SOURCE))
    imported = set(bpy.data.objects) - before
    source = next(o for o in imported if o.name == f"{SOURCE_NAME}_Mesh")
    obj = source.copy()
    obj.data = source.data.copy()
    bpy.context.scene.collection.objects.link(obj)
    obj.name = obj.data.name = CLOTH
    transform = source.matrix_world.copy()
    obj.parent = None
    obj.matrix_world = Matrix.Identity(4)
    obj.modifiers.clear()
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.transform(transform)
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-6)
    cut = []
    for part in components(bm):
        if max(v.co.z for v in part) >= LOWER_TOP or len(part) <= 500:
            cut.extend(part)
    bmesh.ops.delete(bm, geom=cut, context="VERTS")
    bm.to_mesh(obj.data)
    bm.free()
    for layer in list(obj.data.color_attributes):
        obj.data.color_attributes.remove(layer)
    for obj_ in imported:
        bpy.data.objects.remove(obj_, do_unlink=True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.mesh.customdata_custom_splitnormals_clear()
    return obj


def tree(coords, faces):
    return BVHTree.FromPolygons([Vector(p) for p in coords], faces.tolist(), all_triangles=True)


def azimuth(co):
    """Degrees round the body axis, 0 at the centre front, increasing toward +x."""
    return math.degrees(math.atan2(co[0], co[1] - CENTRE_Y)) % 360


def periodic(theta, values):
    order = np.argsort(theta)
    t, v = np.asarray(theta)[order], np.asarray(values)[order]
    t = np.r_[t - 360, t, t + 360]
    v = np.r_[v, v, v]
    return lambda a: np.interp(a, t, v)


# ---------------------------------------------------------------- the plain front panel

def on_cut(v):
    x, y, z = v.co
    if y < .05:
        return False
    side = abs(abs(x) - FLY_X) < 1e-6 and z >= FLY_Z - 1e-6
    bottom = abs(z - FLY_Z) < 1e-6 and abs(x) <= FLY_X + 1e-6
    return side or bottom


def boundary_next(v, prev):
    for e in v.link_edges:
        if e.is_boundary:
            o = e.other_vert(v)
            if o is not prev:
                return o
    return None


def cut_out_fly(bm):
    def near(pred):
        faces = [f for f in bm.faces if pred(f.calc_center_median())]
        return faces + list({e for f in faces for e in f.edges}) + list({v for f in faces for v in f.verts})
    for sx in (1, -1):
        geom = near(lambda c: c.y > .05 and c.z > FLY_Z - .025 and abs(c.x) < FLY_X + .025)
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(sx * FLY_X, 0, 0), plane_no=(1, 0, 0))
    geom = near(lambda c: c.y > .05 and abs(c.x) < FLY_X + .025 and abs(c.z - FLY_Z) < .025)
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, FLY_Z), plane_no=(0, 0, 1))
    added = sum(1 for v in bm.verts if on_cut(v))
    dead = [f for f in bm.faces if (lambda c: c.y > .05 and abs(c.x) < FLY_X and c.z > FLY_Z)(f.calc_center_median())]
    removed = len({v for f in dead for v in f.verts})
    bmesh.ops.delete(bm, geom=dead, context="FACES")
    return added, removed


def cut_polyline(bm):
    """The cut edge from the top at -x, down, across the bottom and up to the top at +x."""
    start = next(v for v in bm.verts if v.is_boundary and on_cut(v) and abs(v.co.z - FLY_Z) < 1e-6
                 and abs(v.co.x) < FLY_X - 1e-4)
    chains = []
    for first in [e.other_vert(start) for e in start.link_edges if e.is_boundary]:
        chain, prev, v = [], start, first
        while v is not None and on_cut(v):
            chain.append(v)
            prev, v = v, boundary_next(v, prev)
        chains.append(chain)
    line = chains[0][::-1] + [start] + chains[1]
    if line[0].co.x > 0:
        line = line[::-1]
    return line


def resample(P, s, t):
    return np.column_stack([np.interp(t, s, P[:, k]) for k in range(P.shape[1])])


def arc(P):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    return s / s[-1]


def corner_ts(P, s, angle=15):
    d = np.diff(P, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None] + 1e-12
    turn = np.degrees(np.arccos(np.clip(np.einsum("ij,ij->i", d[:-1], d[1:]), -1, 1)))
    return list(s[1:-1][turn > angle])


def vertex_uv(v, uv):
    values = np.array([tuple(loop[uv].uv) for loop in v.link_loops])
    return values.mean(axis=0), float(np.ptp(values, axis=0).max()) if len(values) else 0.0


def build_front_panel(bm, skin, group_names):
    uv = bm.loops.layers.uv.active
    deform = bm.verts.layers.deform.active
    line = cut_polyline(bm)
    xs = np.array([v.co.x for v in line])
    zs = np.array([v.co.z for v in line])
    bl = next(i for i, v in enumerate(line) if abs(v.co.z - FLY_Z) < 1e-6 and abs(v.co.x + FLY_X) < 1e-6)
    br = next(i for i, v in enumerate(line) if abs(v.co.z - FLY_Z) < 1e-6 and abs(v.co.x - FLY_X) < 1e-6)
    left, bottom, right = line[:bl + 1][::-1], line[bl:br + 1], line[br:]
    if not (np.all(np.abs(np.abs(xs[:bl + 1]) - FLY_X) < 1e-6) and np.all(np.abs(zs[bl:br + 1] - FLY_Z) < 1e-6)):
        raise ValueError("The fly cut is not three clean lines")
    co = lambda chain: np.array([tuple(v.co) for v in chain])
    uvs = {v: vertex_uv(v, uv) for v in line}
    uv_spread = max(s for _, s in uvs.values())
    L, R, B = co(left), co(right), co(bottom)
    sL, sR, sB = arc(L), arc(R), (B[:, 0] - B[0, 0]) / (B[-1, 0] - B[0, 0])
    # One symmetric column, the mean of the right and the mirrored left.
    mirror = np.array((-1, 1, 1))
    dense = np.linspace(0, 1, 2001)
    C = .5 * (resample(R, sR, dense) + resample(L * mirror, sL, dense))
    ts = sorted(set([0.0, 1.0] + [round(t, 4) for t in corner_ts(R, sR) + corner_ts(L * mirror, sL)]))
    merged = [ts[0]]
    length = np.linalg.norm(np.diff(C, axis=0), axis=1).sum()
    for t in ts[1:]:
        if (t - merged[-1]) * length < .0012:
            merged[-1] = max(merged[-1], t) if t == 1.0 else merged[-1]
        else:
            merged.append(t)
    rows = [0.0]
    for a, b in zip(merged, merged[1:]):
        n = max(1, round((b - a) * length / PANEL_ROW))
        rows += list(np.linspace(a, b, n + 1)[1:])
    rows = np.array(rows)
    Cr = resample(C, dense, rows)
    Lr, Rr = Cr * mirror, Cr
    nu = max(4, round(2 * FLY_X / PANEL_COLUMN))
    us = np.linspace(0, 1, nu + 1)
    Bs = resample(B, sB, us)
    Bs = .5 * (Bs + (Bs * mirror)[::-1])
    Bs[0], Bs[-1] = Lr[0], Rr[0]
    top = Cr[-1]
    T = []
    for u in us:
        x = (2 * u - 1) * top[0]
        hits = [skin.ray_cast(Vector((xx, .30, top[2])), Vector((0, -1, 0)), .30)[0] for xx in (x, top[0])]
        T.append((x, top[1] + hits[0].y - hits[1].y, top[2]))
    T = np.array(T)
    # UV boundaries (left and right keep their own), interpolated the same way.
    uvL = np.array([uvs[v][0] for v in left])
    uvR = np.array([uvs[v][0] for v in right])
    uvB = np.array([uvs[v][0] for v in bottom])
    UL, UR, UB = resample(uvL, sL, rows), resample(uvR, sR, rows), resample(uvB, sB, us)
    UT = np.array([(1 - u) * UL[-1] + u * UR[-1] for u in us])

    def coons(Lc, Rc, Bc, Tc, i, j):
        u, v = us[i], (rows[j] - rows[0]) / (rows[-1] - rows[0])
        return ((1 - u) * Lc[j] + u * Rc[j] + (1 - v) * Bc[i] + v * Tc[i]
                - ((1 - u) * (1 - v) * Bc[0] + u * (1 - v) * Bc[-1] + (1 - u) * v * Tc[0] + u * v * Tc[-1]))

    grid, uv_of = {}, {v: uvs[v][0] for v in line}
    for i in range(1, nu):
        for j in range(1, len(rows)):
            p = coons(Lr, Rr, Bs, T, i, j)
            grid[i, j] = bm.verts.new(p)
            uv_of[grid[i, j]] = coons(UL, UR, UB, UT, i, j)
    if nu % 2 == 0:  # the centre column on x = 0 exactly
        for j in range(1, len(rows)):
            grid[nu // 2, j].co.x = 0.0
    bm.verts.ensure_lookup_table()
    faces = []
    for i in range(1, nu - 1):
        for j in range(1, len(rows) - 1):
            faces.append([grid[i, j], grid[i + 1, j], grid[i + 1, j + 1], grid[i, j + 1]])

    def zip_rows(A, ta, P, tp):
        out, i, j = [], 0, 0
        while i < len(A) - 1 or j < len(P) - 1:
            if j == len(P) - 1 or (i < len(A) - 1 and ta[i + 1] <= tp[j + 1]):
                out.append([A[i], A[i + 1], P[j]])
                i += 1
            else:
                out.append([A[i], P[j + 1], P[j]])
                j += 1
        return out
    jr = range(1, len(rows))
    ir = range(1, nu)
    faces += zip_rows(left, sL, [grid[1, j] for j in jr], rows[1:])
    faces += zip_rows(right, sR, [grid[nu - 1, j] for j in jr], rows[1:])
    faces += zip_rows(bottom, sB, [grid[i, 1] for i in ir], us[1:-1])
    new_faces = [bm.faces.new(f) for f in faces]
    for f in new_faces:
        f.smooth = True
        for loop in f.loops:
            loop[uv].uv = tuple(uv_of[loop.vert])
    # Weights for the new vertices from the cut edge (inverse distance, 6 nearest), then mirrored across x = 0.
    rim = np.array([tuple(v.co) for v in line])
    rim_w = [dict(v[deform]) for v in line]
    swap = {}
    for k, name in enumerate(group_names):
        other = name.replace("_L_", "_X_").replace("_R_", "_L_").replace("_X_", "_R_")
        swap[k] = group_names.index(other) if other in group_names else k
    raw = {}
    for key, v in grid.items():
        d = np.linalg.norm(rim - np.array(v.co), axis=1)
        near = np.argsort(d)[:6]
        w = Counter()
        for n in near:
            for g, val in rim_w[n].items():
                w[g] += val / (d[n] + 1e-4)
        total = sum(w.values())
        raw[key] = {g: val / total for g, val in w.items()}
    for (i, j), v in grid.items():
        mine, theirs = raw[i, j], raw[nu - i, j]
        w = Counter()
        for g, val in mine.items():
            w[g] += .5 * val
        for g, val in theirs.items():
            w[swap[g]] += .5 * val
        for g, val in w.items():
            v[deform][g] = val
    return {"new_vertices": len(grid), "columns": nu, "rows": len(rows), "faces": len(new_faces),
            "cut_edge_uv_spread_max": round(uv_spread, 5), "corner_rows_t": [round(float(t), 4) for t in merged]}


# ---------------------------------------------------------------- the lowered waist edge

def lower_waist(bm, skin, lining):
    deform = bm.verts.layers.deform.active
    cap = [v for v in bm.verts if v.is_boundary and v.co.z > 1.18]
    top_z = periodic([azimuth(v.co) for v in cap], [v.co.z for v in cap])
    edge = {v for v in bm.verts if v.co.z > top_z(azimuth(v.co)) - EDGE_DEPTH}
    below = [v for v in bm.verts if v not in edge]
    drop = {v: top_z(azimuth(v.co)) - TARGET_TOP for v in edge}
    edge_bottom_after = min(v.co.z - drop[v] for v in edge)
    cut = edge_bottom_after - SEW_GAP
    # (vertices on the fly cut's side lines are bisection points on the edge's own faces: removed below anyway)
    clearance = min(top_z(azimuth(v.co)) - EDGE_DEPTH - v.co.z for v in below if abs(abs(v.co.x) - FLY_X) > 1e-5)
    if clearance < .002:
        worst = sorted(below, key=lambda v: top_z(azimuth(v.co)) - EDGE_DEPTH - v.co.z)[:8]
        print("EDGE CLEARANCE", [(round(top_z(azimuth(v.co)) - EDGE_DEPTH - v.co.z, 4), tuple(round(c, 4) for c in v.co)) for v in worst])
        raise ValueError("The finished edge is not clear of the cloth under it")
    cloth_faces = [f for f in bm.faces if not any(v in edge for v in f.verts)]
    geom = cloth_faces + list({e for f in cloth_faces for e in f.edges}) + list({v for f in cloth_faces for v in f.verts})
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, cut), plane_no=(0, 0, 1))
    removed = [v for v in bm.verts if v not in edge and v.co.z > cut + 1e-6]
    bmesh.ops.delete(bm, geom=removed, context="VERTS")
    cap_set = set(cap)
    ring = [v for v in bm.verts if v not in edge and v.is_boundary and abs(v.co.z - cut) < 1e-6]
    base = [v for v in edge if v.is_boundary and v not in cap_set]
    r = lambda v: math.hypot(v.co.x, v.co.y - CENTRE_Y)

    def skin_radius(a, z):
        out = Vector((math.sin(math.radians(a)), math.cos(math.radians(a)), 0))
        origin = Vector((0, CENTRE_Y, z))
        hit = skin.ray_cast(origin + .32 * out, -out, .32)[0]
        return (hit - origin).dot(out)
    # Lowered, the edge keeps its own ease off the body (not the donor's waist taper, which would put the cap inside
    # the hip), then is matched to the cut so the sewn row is a clean ring.
    girth = []
    for v in edge:
        a = azimuth(v.co)
        delta = skin_radius(a, v.co.z - drop[v]) - skin_radius(a, v.co.z)
        girth.append(delta)
        v.co += Vector((math.sin(math.radians(a)), math.cos(math.radians(a)), 0)) * delta
        v.co.z -= drop[v]
    r_cut = periodic([azimuth(v.co) for v in ring], [r(v) for v in ring])
    r_base = periodic([azimuth(v.co) for v in base], [r(v) for v in base])
    match = []
    for v in edge:
        a = azimuth(v.co)
        delta = float(r_cut(a) - r_base(a))
        match.append(delta)
        v.co += Vector((math.sin(math.radians(a)), math.cos(math.radians(a)), 0)) * delta
    # The turned cap points inward from the top of the outer face. Mark it (2 inner edge, 1 its outer corner) so the
    # fit can carry it on the fitted outer face instead of pushing its 2 mm ledge about on its own.
    inner_flag, outer_flag = bm.verts.layers.float["cap_inner"], bm.verts.layers.float["cap_outer"]
    widths = []
    for v in cap:
        outer = [e.other_vert(v) for e in v.link_edges if not e.is_boundary]
        outer = [o for o in outer if abs(o.co.z - v.co.z) < .0015]
        if not outer:
            continue
        v[inner_flag] = 1.0
        for o in outer:
            o[outer_flag] = 1.0
        widths.append(min((v.co - o.co).length for o in outer))
    # The lowered edge takes the weights of the cloth it now sits on.
    cloth = np.array([tuple(v.co) for v in ring])
    cloth_w = [dict(v[deform]) for v in ring]
    for v in edge:
        d = np.linalg.norm(cloth - np.array(v.co), axis=1)
        near = np.argsort(d)[:4]
        w = Counter()
        for n in near:
            for g, val in cloth_w[n].items():
                w[g] += val / (d[n] + 1e-4)
        total = sum(w.values())
        for g in list(v[deform].keys()):
            del v[deform][g]
        for g, val in w.items():
            v[deform][g] = val / total
    # Sew: one row of faces between the cut and the lowered edge, matched round the waist.
    ring.sort(key=lambda v: azimuth(v.co))
    base.sort(key=lambda v: azimuth(v.co))
    ta = [azimuth(v.co) for v in ring] + [azimuth(ring[0].co) + 360]
    tb = [azimuth(v.co) for v in base] + [azimuth(base[0].co) + 360]
    A, P = ring + [ring[0]], base + [base[0]]
    faces, i, j = [], 0, 0
    while i < len(A) - 1 or j < len(P) - 1:
        if j == len(P) - 1 or (i < len(A) - 1 and ta[i + 1] <= tb[j + 1]):
            faces.append([A[i], A[i + 1], P[j]])
            i += 1
        else:
            faces.append([A[i], P[j + 1], P[j]])
            j += 1
    for f in faces:
        bm.faces.new(f).smooth = True  # UVs come from the corners' own faces (sewn_row_uvs)
    return {"cut_z": round(cut, 5), "edge_vertices": len(edge), "removed_vertices": len(removed),
            "donor_top_z_m": [round(min(top_z(a) for a in range(360)), 4), round(max(top_z(a) for a in range(360)), 4)],
            "drop_mm": [round(min(drop.values()) * 1000, 1), round(max(drop.values()) * 1000, 1)],
            "edge_body_girth_change_mm": [round(min(girth) * 1000, 1), round(max(girth) * 1000, 1)],
            "edge_matched_to_cut_mm": [round(min(match) * 1000, 1), round(max(match) * 1000, 1)],
            "sewn_row_faces": len(faces),
            "cap_width_donor_mm": [round(min(widths) * 1000, 2), round(max(widths) * 1000, 2)], "clearance_edge_to_cloth_before_cut_mm": round(clearance * 1000, 1)}, faces


def sewn_row_uvs(bm, faces):
    """Each corner of the sewn row takes the UV its vertex has in the neighbouring donor faces."""
    uv = bm.loops.layers.uv.active
    rows = set(map(lambda f: frozenset(f), faces))
    for f in bm.faces:
        if frozenset(f.verts) not in rows:
            continue
        for loop in f.loops:
            others = [l[uv].uv for l in loop.vert.link_loops if l.face is not f and frozenset(l.face.verts) not in rows]
            loop[uv].uv = others[0] if others else loop[uv].uv


def orient(bm):
    def outward():
        return sum((f.normal.x * f.calc_center_median().x + f.normal.y * (f.calc_center_median().y - CENTRE_Y))
                   * f.calc_area() for f in bm.faces)
    before = outward()
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    if outward() * before < 0:
        bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
    return before > 0


def rebuild(obj, skin, lining):
    names = [g.name for g in obj.vertex_groups]
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.verts.layers.float.new("cap_inner")
    bm.verts.layers.float.new("cap_outer")  # before any vertex is held: a new layer invalidates held references
    added, removed = cut_out_fly(bm)
    panel = build_front_panel(bm, skin, names)
    panel["cut_vertices_added"] = added
    panel["fly_vertices_removed"] = removed
    waist, sewn = lower_waist(bm, skin, lining)
    sewn_row_uvs(bm, sewn)
    orient(bm)
    bm.to_mesh(obj.data)
    bm.free()
    return panel, waist


# ---------------------------------------------------------------- fit

def closest(coords, surface):
    hits = [surface.find_nearest(Vector(p))[:2] for p in coords]
    nearest, normals = np.array(hits).transpose(1, 0, 2)
    signed = np.einsum("ij,ij->i", coords - nearest, normals)
    return signed, normals


def sample_mesh(coords, faces):
    corners = coords[faces]
    edges = (corners + np.roll(corners, -1, axis=1)) * .5
    return np.vstack((coords, corners.mean(axis=1), edges.reshape(-1, 3)))


def subdivide_panel(obj):
    """Retain the donor triangles, with mid-edges free to follow the narrow fit."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=1, use_grid_fill=True)
    bm.to_mesh(obj.data)
    bm.free()


def radial_fit(coords, skin, lining):
    for p in coords:
        if p[2] < 1.012:
            continue
        origin = Vector((0, CENTRE_Y, p[2]))
        delta = Vector(p) - origin
        radius = delta.length
        direction = delta.normalized()
        skin_q = skin.ray_cast(origin + .32 * direction, -direction, .32)[0]
        if skin_q is None:
            continue
        skin_radius = (skin_q - origin).dot(direction)
        lining_q = lining.ray_cast(origin, direction, .32)[0] if lining is not None else None
        high = (lining_q - origin).dot(direction) - LINING_TARGET if lining_q is not None else skin_radius + .060
        low = skin_radius + min(.00105, max(.0001, .5 * (high - skin_radius)))
        room = max(.00035, high - low)
        if room < .012:
            # Map the original ease strictly monotonically into the available
            # space. A hard clamp would flatten both sides of the edge rolls.
            t = (radius - skin_radius - .0039) / .0048
            compressed = low + (.50 + .45 * np.tanh(t)) * room
            radial = np.interp(room, [.007, .012], [compressed, max(radius, skin_radius + SKIN_TARGET)])
        else:
            radial = min(max(radius, skin_radius + SKIN_TARGET), high)
        blend = ml.smoothstep_array(1.012, 1.037, p[2])
        p += np.asarray(direction) * (radial - radius) * blend
    return coords


def spread_moves(vertices, seeds, directions, strength, reach=.017):
    """Apply a smooth edit to the existing cloth, including adjacent seam rolls."""
    moved = np.zeros_like(vertices)
    for seed, direction, depth in zip(seeds, directions, strength):
        delta = vertices - seed
        distance = np.sqrt(np.einsum("ij,ij->i", delta, delta))
        gain = depth * ml.smoothstep_array(reach, 0, distance)
        current = moved @ direction
        moved += (np.maximum(gain - current, 0) * (gain > 0))[:, None] * direction
    return moved


def smooth_displacement(original, coords, faces, fixed, rounds=12, factor=.5):
    """Smooth what the fit moved, not the cloth: Larian's wrinkles ride along unchanged, the fit's own dents and
    folds (spread pushes meeting at different depths) are evened out."""
    edges = np.unique(np.sort(np.concatenate([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]]), axis=1), axis=0)
    count = np.bincount(edges.ravel(), minlength=len(coords)).astype(float)[:, None]
    move = coords - original
    free = ~fixed
    for _ in range(rounds):
        total = np.zeros_like(move)
        np.add.at(total, edges[:, 0], move[edges[:, 1]])
        np.add.at(total, edges[:, 1], move[edges[:, 0]])
        mean = total / np.maximum(count, 1)
        move[free] += factor * (mean[free] - move[free])
    return original + move


def tailor(coords, faces, skin, lining, radial=True, rounds=24):
    if radial:
        coords = radial_fit(coords, skin, lining)
    for _ in range(rounds):
        samples = sample_mesh(coords, faces)
        skin_gap, skin_normal = closest(samples, skin)
        lining_gap, lining_normal = closest(samples, lining)
        # Skin and lining normals oppose across the tight hip slot. Split
        # that slot instead of pushing alternately through both surfaces.
        opposed = np.einsum("ij,ij->i", skin_normal, lining_normal) < -.60
        free = skin_gap + lining_gap
        # The skirt keeps 1 mm where there is room, never less than LINING_MIN; the body takes the rest.
        lining_target = np.where(opposed, np.clip(free - .0004, LINING_MIN, LINING_TARGET), LINING_TARGET)
        split = np.minimum(.5 * free, free - lining_target - .0001)
        floor = np.where(opposed, np.minimum(SKIN_TARGET, np.maximum(.0002, split)), SKIN_TARGET)
        floor = np.where(samples[:, 2] > 1.045, np.minimum(floor, .00115), floor)
        skin_fail = np.flatnonzero(skin_gap < floor - .00015)
        lining_fail = np.flatnonzero(lining_gap < lining_target - .00015)
        if not len(skin_fail) and not len(lining_fail):
            break
        for ids, gaps, normals, limit in (
            (skin_fail, skin_gap, skin_normal, floor),
            (lining_fail, lining_gap, lining_normal, lining_target),
        ):
            bad = ids[np.argsort(gaps[ids] - limit[ids])]
            coords += spread_moves(coords, samples[bad], normals[bad], limit[bad] - gaps[bad], reach=.011)
    return coords


def carried_cap(coords, inner, outer):
    """The cap vertices (inner edge and the subdivision row across it) and each one's offset from the nearest outer corner."""
    ids = np.flatnonzero((inner > .99) | ((np.abs(inner - .5) < .01) & (np.abs(outer - .5) < .01)))
    corners = np.flatnonzero(outer > .99)
    near = corners[np.argmin(np.linalg.norm(coords[ids, None] - coords[None, corners], axis=2), axis=1)]
    return {"ids": ids, "partner": near, "offset": coords[ids] - coords[near]}


def place_cap(coords, cap, skin):
    """Rebuild the cap on the fitted corners. Its inward reach is cut back where the skin is closer than that."""
    widths, cut = [], 0
    for i, j, off in zip(cap["ids"], cap["partner"], cap["offset"]):
        corner = coords[j]
        q, n = skin.find_nearest(Vector(corner))[:2]
        gap = (Vector(corner) - q) @ n
        out = np.array(n)  # measured along the skin's own normal: the back is flat, not round about the axis
        inward = -off @ out
        allowed = max(.00002, gap - CAP_SKIN)
        if inward > allowed:
            off = off + out * (inward - allowed)
            cut += 1
        coords[i] = corner + off
        widths.append(np.linalg.norm(off))
    widths = np.array(widths)
    return {"vertices": len(widths), "narrowed_for_the_skin": cut,
            "width_mm": {"min": round(float(widths.min()) * 1000, 3), "median": round(float(np.median(widths)) * 1000, 3),
                         "max": round(float(widths.max()) * 1000, 3)}}


def clear_skin(coords, faces, skin, movable, margin, rounds=12):
    """Lift whole faces off a surface (the skin, or the skirt's inside) where a face's middle or edge middle dips under it (a chord across the convex
    hip sinks where its corners do not). Only the movable vertices move, each straight out along the skin normal."""
    faces = faces[np.isin(faces, movable).any(axis=1)]
    allowed = np.zeros(len(coords), bool)
    allowed[movable] = True
    first = None
    for _ in range(rounds):
        corners = coords[faces]
        samples = np.concatenate((corners, corners.mean(axis=1)[:, None],
                                  .5 * (corners + np.roll(corners, -1, axis=1))), axis=1)
        flat = samples.reshape(-1, 3)
        gap, normal = closest(flat, skin)
        short = (margin - gap).reshape(len(faces), -1)
        normal = normal.reshape(len(faces), -1, 3)
        bad = np.flatnonzero(short.max(axis=1) > .00002)
        if not len(bad):
            return first
        first = len(bad) if first is None else first
        push = np.zeros_like(coords)
        amount = np.zeros(len(coords))
        for f in bad:
            k = np.argmax(short[f])
            for v in faces[f]:
                if allowed[v] and short[f, k] > amount[v]:
                    amount[v] = short[f, k]
                    push[v] = normal[f, k] * short[f, k]
        coords += push
    return len(bad)


def outside_skirt(q, skin, skirt):
    """True where a point has gone through the skirt's inside: looking in toward the body's axis, the skirt comes
    before the skin (within 20 mm). The skirt's nearest face cannot say this: between its layers, or outside, the
    nearest face is its outer face and its normal reads 'inside'."""
    q = Vector(q)
    inward = Vector((-q.x, CENTRE_Y - q.y, 0)).normalized()
    to_skin = skin.ray_cast(q, inward, .3)[3]
    to_skirt = skirt.ray_cast(q, inward, .02)[3]
    return to_skirt is not None and (to_skin is None or to_skirt < to_skin)


def skirt_gaps(points_, skin, skirt):
    """Distance to the skirt's inside, negative where the point has gone through it."""
    gap = np.array([(Vector(p) - skirt.find_nearest(Vector(p))[0]).length for p in points_])
    return np.where([outside_skirt(p, skin, skirt) for p in points_], -gap, gap)


def clear_both(coords, faces, skin, skirt, skin_margin, skirt_margin, rounds=16, level=None):
    """The last word: every face's corners, middle and edge middles clear of the skin and of the skirt's inside. A
    face short of either moves along the skin's normal, by the smallest step that clears both at its worst sample
    (searched 4 mm each way), so the two never push it sideways into each other. Vertices in level move only
    horizontally (the top edge stays one level line)."""
    level = np.zeros(len(coords), bool) if level is None else level

    def along(v, n):
        if not level[v]:
            return n
        h = np.array((n[0], n[1], 0.0))
        return h / max(np.linalg.norm(h), 1e-9)
    steps = np.linspace(-.004, .004, 161)
    steps = steps[np.argsort(np.abs(steps))]
    first = None
    def search(p, n):
        # never through a surface: the step stays short of the first skin or skirt face either way along the line
        # (a point already under the skin, or already outside the skirt's inside, may cross back)
        q = Vector(p)
        crossable = (closest(np.array([p]), skin)[0][0] < 0, outside_skirt(p, skin, skirt))
        reach = []
        for sign in (1, -1):
            hits = [bvh.ray_cast(q, Vector(sign * n), .004)[3] for bvh, free in zip((skin, skirt), crossable) if not free]
            reach.append(min([h for h in hits if h is not None], default=.004))
        steps_ok = steps[(steps < reach[0] - 1e-5) & (steps > -reach[1] + 1e-5)]
        if not len(steps_ok):
            return 0.0
        trial = p + steps_ok[:, None] * n
        margin = np.minimum(closest(trial, skin)[0] - skin_margin, skirt_gaps(trial, skin, skirt) - skirt_margin)
        ok = np.flatnonzero(margin >= 0)
        return steps_ok[ok[0]] if len(ok) else steps_ok[np.argmax(margin)]
    used = np.unique(faces)
    bary = np.array([(i, j, 4 - i - j) for i in range(5) for j in range(5 - i)], float) / 4
    for _ in range(rounds):
        # Vertices first, each on its own: where the room is less than a donor wrinkle is deep, the wrinkle flattens
        # into the room instead of a face being pushed out on one side and in on the other.
        skin_gap, normal = closest(coords[used], skin)
        short = np.maximum(skin_margin - skin_gap, skirt_margin - skirt_gaps(coords[used], skin, skirt))
        for k in np.flatnonzero(short > .00002):
            n = along(used[k], normal[k])
            coords[used[k]] += search(coords[used[k]], n) * n
        samples = np.einsum("sk,fkd->fsd", bary, coords[faces])  # 15 points a face: long cap faces too
        flat = samples.reshape(-1, 3)
        skin_gap, normal = closest(flat, skin)
        skirt_gap = skirt_gaps(flat, skin, skirt)
        short = np.maximum(skin_margin - skin_gap, skirt_margin - skirt_gap).reshape(len(faces), -1)
        bad = np.flatnonzero(short.max(axis=1) > .00002)
        if not len(bad):
            return first or 0
        first = len(bad) if first is None else first
        normal = normal.reshape(len(faces), -1, 3)
        push = np.zeros_like(coords)
        amount = np.zeros(len(coords))
        for f in bad:
            k = np.argmax(short[f])
            n = normal[f, k]
            t = search(samples[f, k], n)
            for v in faces[f]:
                if abs(t) > amount[v]:
                    amount[v] = abs(t)
                    push[v] = along(v, n) * t
        coords += push
    return len(bad)


def set_points(obj, coords):
    obj.data.vertices.foreach_set("co", np.asarray(coords, dtype=np.float32).ravel())
    obj.data.update()


def weight_rows(obj, rig):
    groups = {vg.index: vg.name for vg in obj.vertex_groups if vg.name in rig.data.bones}
    rows = []
    for vert in obj.data.vertices:
        raw = {groups[g.group]: g.weight for g in vert.groups if g.weight > 0}
        rows.append(sl.finish(raw, min_w=0))
    if any(not row for row in rows):
        raise ValueError(f"{obj.name} has vertices with no usable HUM_F weights")
    return rows


# ---------------------------------------------------------------- measurements

def stats(gaps):
    return dict(zip(("min", "p05", "median", "p95", "max"), (round(float(x * 1000), 3)
                for x in np.quantile(gaps, [0, .05, .50, .95, 1]))))


def edge_loops(obj):
    """Open boundary loops as vertex-id arrays."""
    faces = triangles(obj)
    edges = Counter(tuple(sorted((int(a), int(b)))) for f in faces for a, b in zip(f, np.roll(f, -1)))
    boundary = [e for e, n in edges.items() if n == 1]
    link = {}
    for a, b in boundary:
        link.setdefault(a, set()).add(b)
        link.setdefault(b, set()).add(a)
    seen, loops = set(), []
    for start in link:
        if start in seen:
            continue
        loop, stack = [], [start]
        while stack:
            v = stack.pop()
            if v in seen:
                continue
            seen.add(v)
            loop.append(v)
            stack.extend(link[v] - seen)
        loops.append(np.array(loop))
    return loops


def dihedral(coords, faces):
    """Angle between neighbouring triangles' normals (degrees), per interior edge, with the edge midpoint."""
    n = np.cross(coords[faces[:, 1]] - coords[faces[:, 0]], coords[faces[:, 2]] - coords[faces[:, 0]])
    n /= np.linalg.norm(n, axis=1)[:, None] + 1e-15
    owner = {}
    angles, mids = [], []
    for fi, f in enumerate(faces):
        for a, b in zip(f, np.roll(f, -1)):
            key = (min(a, b), max(a, b))
            if key in owner:
                angles.append(math.degrees(math.acos(max(-1, min(1, float(n[fi] @ n[owner[key]]))))))
                mids.append(.5 * (coords[a] + coords[b]))
            else:
                owner[key] = fi
    return np.array(angles), np.array(mids)


def roughness(coords, faces):
    a, _ = dihedral(coords, faces)
    return {k: round(float(v), 2) for k, v in zip(("median_deg", "p95_deg", "p99_deg", "max_deg"),
                                                  np.quantile(a, [.5, .95, .99, 1]))} | {"edges_over_30_deg": int((a > 30).sum())}


def briefs_report(obj, skin, others, new_mask):
    coords, faces = points(obj), triangles(obj)
    surface = tree(coords, faces)
    samples = sample_mesh(coords, faces)
    loops = sorted(edge_loops(obj), key=lambda ids: -coords[ids, 2].mean())
    waist = coords[loops[0], 2]
    skin_gap = closest(samples, skin)[0]
    skirt_tree = others["skirt"]
    skirt_gap = np.array([(Vector(p) - skirt_tree.find_nearest(Vector(p))[0]).length for p in samples])
    close = samples[:, 2] > .95
    where = samples[close][np.argmin(skirt_gap[close])]
    mirrored = coords * np.array((-1, 1, 1))
    lr = np.array([(Vector(p) - surface.find_nearest(Vector(p))[0]).length for p in mirrored])
    panel = (coords[:, 1] > .05) & (np.abs(coords[:, 0]) < FLY_X - .006) & (coords[:, 2] > FLY_Z + .004)
    band_tree = others["band"]
    band_gap = min((Vector(p) - band_tree.find_nearest(Vector(p))[0]).length for p in coords[loops[0]])
    return {
        "triangles": len(faces), "vertices": len(coords), "new_vertices": int(new_mask.sum()),
        "top_edge_z_m": {"min": round(float(waist.min()), 4), "max": round(float(waist.max()), 4),
                         "above_sole_cm": [round(float((waist.min() - SOLE) * 100), 2), round(float((waist.max() - SOLE) * 100), 2)]},
        "top_edge_nearest_band_mm": round(band_gap * 1000, 2),
        "open_edges": [{"vertices": len(ids), "mean_z_m": round(float(coords[ids, 2].mean()), 4),
                        "x_m": [round(float(coords[ids, 0].min()), 3), round(float(coords[ids, 0].max()), 3)]} for ids in loops],
        "crossing_pairs": {name: len(surface.overlap(t)) for name, t in
                           (("body", skin), ("skirt", skirt_tree), ("band", band_tree), ("tee", others["tee"]))},
        "skin_gap_mm": {"min": round(float(skin_gap.min() * 1000), 3), "median": round(float(np.median(skin_gap) * 1000), 3)},
        "skirt_inner_face_gap_mm": {"min": round(float(skirt_gap[close].min() * 1000), 3),
                                    "where_m": [round(float(c), 4) for c in where],
                                    "p05": round(float(np.quantile(skirt_gap[close], .05) * 1000), 3)},
        "uv_layers": [uv.name for uv in obj.data.uv_layers],
        "vertex_groups_count": len(obj.vertex_groups),
        "vertex_groups": [g.name for g in obj.vertex_groups],
        "left_right_difference_mm": stats(lr),
        "left_right_difference_front_panel_mm": stats(lr[panel]),
        "roughness_fitted": roughness(coords, faces),
    }


# ---------------------------------------------------------------- main

def fit(args):
    rig, body = bpy.data.objects["Armature"], bpy.data.objects[BODY]
    skirt, band, tee = (bpy.data.objects[n] for n in (SKIRT, BAND, TEE))
    if args.save and Path(bpy.data.filepath) != WORKBENCH:
        raise ValueError("Save requires the Tangerine Tide workbench")
    for name in (CLOTH, "TT_BriefsLacing", "TT_BriefsFacing"):
        existing = bpy.data.objects.get(name)
        if existing:
            if existing.get("Donor") != SOURCE_NAME:
                raise ValueError(f"Refusing to replace {name}: it did not come from this fit")
            bpy.data.objects.remove(existing, do_unlink=True)
    skin = tree(points(body), triangles(body))
    # The rebuilt skirt has no tagged lining: from inside, its nearest face is the inner facing.
    lining = tree(points(skirt), triangles(skirt))
    others = {"skirt": lining, "band": tree(points(band), triangles(band)), "tee": tree(points(tee), triangles(tee))}
    cloth = import_donor()
    donor_vertices = len(cloth.data.vertices)
    donor_rough = roughness(points(cloth), triangles(cloth))
    marker = cloth.data.attributes.new("donor_vertex", "FLOAT", "POINT")
    marker.data.foreach_set("value", np.ones(donor_vertices, dtype=np.float32))
    panel, waist = rebuild(cloth, skin, lining)
    subdivide_panel(cloth)
    marks = np.zeros(len(cloth.data.vertices), dtype=np.float32)
    cloth.data.attributes["donor_vertex"].data.foreach_get("value", marks)
    new_mask = marks < .999  # subdivision mid-points between two donor vertices count as donor
    original, faces = points(cloth), triangles(cloth)
    before_fit = roughness(original, faces)
    flags = []
    for name in ("cap_inner", "cap_outer"):
        values = np.zeros(len(original), dtype=np.float32)
        cloth.data.attributes[name].data.foreach_get("value", values)
        flags.append(values)
    cap = carried_cap(original, *flags)
    body_faces = faces[~np.isin(faces, cap["ids"]).any(axis=1)]
    coords = tailor(original.copy(), body_faces, skin, lining)
    fixed = np.zeros(len(coords), bool)
    fixed[cap["ids"]] = True
    for _ in range(3):
        coords = smooth_displacement(original, coords, faces, fixed)
        coords = tailor(coords, body_faces, skin, lining, radial=False, rounds=8)
    cap_fit = place_cap(coords, cap, skin)
    set_points(cloth, coords)
    ml.smooth_crossings(cloth.data, rounds=6, ring=0, factor=.2)
    coords = points(cloth)
    cap_fit = place_cap(coords, cap, skin)
    cap_fit["faces_short_before_lifting"] = clear_skin(coords, faces, skin, cap["ids"], CAP_SKIN * .5) or 0
    level = original[:, 2] > TARGET_TOP - .5 * EDGE_DEPTH  # the cap and the top of the edge: back to their own heights
    coords[level, 2] = original[level, 2]
    short = clear_both(coords, faces, skin, lining, .0003, .00055, level=level)
    cap_fit["faces_cleared_off_skin_and_skirt"] = short
    cap_fit["faces_still_short"] = clear_both(coords, faces, skin, lining, .0003, .00055, rounds=1, level=level)
    set_points(cloth, coords)
    for name in ("cap_inner", "cap_outer"):
        cloth.data.attributes.remove(cloth.data.attributes[name])
    moved = np.linalg.norm(points(cloth) - original, axis=1)
    angle_before, mids = dihedral(original, faces)
    angle_after, _ = dihedral(points(cloth), faces)
    added = angle_after - angle_before
    fit_added = {"edges_sharper_by_over_20_deg": int((added > 20).sum()), "edges_sharper_by_over_45_deg": int((added > 45).sum()),
                 "of_edges": len(added), "where_z_m_over_20": [round(float(z), 3) for z in np.quantile(mids[added > 20, 2], [0, .5, 1])]
                 if (added > 20).any() else []}
    cloth.data.attributes.remove(cloth.data.attributes["donor_vertex"])
    sl.bind(cloth, rig, weight_rows(cloth, rig))
    for polygon in cloth.data.polygons:
        polygon.use_smooth = True
    cloth.data.materials.clear()
    cloth["Donor"] = SOURCE_NAME
    cloth["Closure"] = "Pulled on; plain front (the donor's laced fly replaced by a plain panel)."
    collection = skirt.users_collection[0]
    for old_collection in list(cloth.users_collection):
        old_collection.objects.unlink(cloth)
    collection.objects.link(cloth)
    report = {
        "attempt": 2, "source": SOURCE_NAME, "fit_body": BODY, "rest_pose": True, "object": CLOTH,
        "thickness": "single shell as the donor",
        "front_panel": panel | {"fly_cut_m": {"abs_x_below": FLY_X, "z_above": FLY_Z},
                                "uv": "Coons-interpolated from the cut edge's own UVs (left and right edges keep theirs)",
                                "weights": "inverse distance from the 6 nearest cut-edge vertices, mirrored across x = 0"},
        "waist": waist | {"target_top_z_m": round(TARGET_TOP, 4), "target_above_sole_cm": round((TARGET_TOP - SOLE) * 100, 2),
                          "method": "level cut; the donor's top 8.5 mm (turned cap + row under it) lowered and sewn on"},
        "donor_vertices": donor_vertices,
        "cap": cap_fit,
        "roughness": {"donor_as_imported": donor_rough, "after_rebuild_and_subdivision": before_fit,
                      "fit_step_move_mm": stats(moved), "added_by_the_fit": fit_added},
        "briefs": briefs_report(cloth, skin, others, new_mask),
        "weights": {"maximum_influences": max(len(row) for row in sl.vertex_weights(cloth)),
                    "maximum_sum_error": max(abs(sum(row.values()) - 1) for row in sl.vertex_weights(cloth))},
    }
    output = args.report or (REPORT if args.save else None)
    if output is not None:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=1, default=str)[:9000])
    if args.save:
        if any(report["briefs"]["crossing_pairs"].values()):
            raise ValueError("The briefs cross the body, skirt, band or tee at rest")
        bpy.ops.wm.save_mainfile()


def render():
    """Clay renders (Workbench), nothing saved. Views flipped to the game's handedness (her left on the right)."""
    OUTD.mkdir(parents=True, exist_ok=True)
    for old in OUTD.glob("*.png"):
        old.unlink()
    scene = bpy.context.scene
    rig = bpy.data.objects["Armature"]
    rig.data.pose_position = "REST"
    bpy.context.view_layer.update()
    body, briefs = bpy.data.objects[BODY], bpy.data.objects[CLOTH]
    skirt_parts = [o for o in scene.objects if o.type == "MESH" and o.name.startswith("TT_Skirt")]
    tee = bpy.data.objects[TEE]

    def mat(name, rgb):
        m = bpy.data.materials.new(name)
        m.diffuse_color = (*rgb, 1)
        m.roughness = 1.0
        return m
    for obj, rgb in [(body, (.62, .62, .62)), (briefs, (.86, .55, .22)), (tee, (.93, .88, .60))] + \
            [(o, (.42, .58, .80)) for o in skirt_parts]:
        obj.data.materials.clear()
        obj.data.materials.append(mat("clay_" + obj.name, rgb))
    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light, sh.color_type = "STUDIO", "MATERIAL"
    sh.show_cavity, sh.show_shadows, sh.show_specular_highlight = True, False, True
    sh.cavity_type = "BOTH"
    sh.show_backface_culling = True
    scene.display.render_aa = "8"
    if scene.world is None:
        scene.world = bpy.data.worlds.new("W")
    scene.world.color = (.08, .08, .09)
    scene.view_settings.view_transform = "Standard"
    scene.render.image_settings.file_format = "PNG"
    cam = bpy.data.objects.new("TT_BriefsCam", bpy.data.cameras.new("TT_BriefsCam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    manifest = {}

    def shoot(name, label, shown, target, eye, lens=50, w=900, h=900):
        for o in scene.objects:
            if o.type == "MESH":
                o.hide_render = o not in shown
        target, eye = Vector(target), Vector(eye)
        cam.location = eye
        up = "Y" if abs((target - eye).normalized().z) < .95 else "Z"
        cam.rotation_euler = (target - eye).to_track_quat("-Z", up).to_euler()
        if up == "Z":  # straight up: put the front of the body at the top of the picture
            cam.rotation_euler = (Vector((0, 0, 1))).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lens
        cam.data.clip_start, cam.data.clip_end = .01, 20
        cam.scale = (-1, 1, 1)
        scene.render.resolution_x, scene.render.resolution_y = w, h
        scene.render.filepath = str(OUTD / f"{name}.png")
        bpy.ops.render.render(write_still=True)
        manifest[name] = label
        print("OUT", name, flush=True)

    bare = [body, briefs]
    dressed = [body, briefs, tee] + skirt_parts
    mid = (0, .0, 1.06)
    shoot("bare-front", "briefs on the body, front", bare, mid, (0, 1.6, 1.10), 70)
    shoot("bare-back", "back", bare, mid, (0, -1.6, 1.10), 70)
    shoot("bare-side", "her left side", bare, mid, (1.6, .02, 1.10), 70)
    shoot("bare-34front", "front three-quarter (her left)", bare, mid, (1.1, 1.2, 1.12), 70)
    top_cf = (0, .12, TARGET_TOP - .025)
    shoot("bare-cf-top", "close-up: centre front top (the old fly)", bare, top_cf, (0, .36, TARGET_TOP + .03), 60)
    shoot("skirt-front", "with the skirt and tee, front", dressed, mid, (0, 1.6, 1.10), 70)
    shoot("skirt-back", "with the skirt and tee, back", dressed, mid, (0, -1.6, 1.10), 70)
    shoot("under-up", "under the skirt, looking straight up between the legs", dressed, (0, .01, 1.2), (0, .01, .56), 18)
    shoot("under-back34", "low three-quarter from behind, looking up under the hem", dressed, (0, -.01, .98), (-.42, -.62, .50), 45)
    shoot("under-front34", "low three-quarter from the front, looking up under the hem", dressed, (0, .03, .98), (.42, .62, .50), 45)
    (OUTD / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")


def sheet():
    from PIL import Image, ImageDraw, ImageFont
    man = json.loads((OUTD / "manifest.json").read_text())
    try:
        font, big = ImageFont.truetype("arial.ttf", 20), ImageFont.truetype("arialbd.ttf", 30)
    except OSError:
        font = big = ImageFont.load_default()
    T = 520
    tiles = []
    for name, label in man.items():
        im = Image.open(OUTD / f"{name}.png").convert("RGB")
        im.thumbnail((T, T))
        c = Image.new("RGB", (T, T + 34), (243, 243, 243))
        c.paste(im, ((T - im.width) // 2, 34 + (T - im.height) // 2))
        ImageDraw.Draw(c).text((6, 6), label, fill=(20, 20, 20), font=font)
        tiles.append(c)
    cols = 5
    w, h = tiles[0].size
    rows = math.ceil(len(tiles) / cols)
    im = Image.new("RGB", (cols * w + (cols + 1) * 8, rows * h + (rows + 1) * 8 + 60), (255, 255, 255))
    d = ImageDraw.Draw(im)
    d.text((12, 12), "Tangerine Tide briefs, attempt 2", fill=(0, 0, 0), font=big)
    for k, t in enumerate(tiles):
        im.paste(t, (8 + (k % cols) * (w + 8), 60 + 8 + (k // cols) * (h + 8)))
    im.save(SHEET)
    print("OUT", SHEET, im.size)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    if bpy is None:
        if argv and argv[0] == "sheet":
            return sheet()
        raise SystemExit(__doc__)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save", action="store_true")
    parser.add_argument("--render", action="store_true")
    parser.add_argument("--report", type=Path)
    args = parser.parse_args(argv)
    if args.render:
        return render()
    fit(args)


if __name__ == "__main__":
    main()
