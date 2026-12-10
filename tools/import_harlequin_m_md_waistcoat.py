"""Fit the approved Harlequin BT2 R2-belt MD drape in an isolated Blender workbench.

tools/bin/blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
    --python tools/import_harlequin_m_md_waistcoat.py -- [--save] [--revision 1] [--reseat-cravat] [--bind-cravat]

Only edges from matching named sew lines can weld. MD's pattern coordinates survive
per face corner independently of the provisional viewport UVs. The two front leaves
remain separate at the opening and get separate rounded, turned edges. All distances
in this file are in scene metres, except where a variable or report says otherwise.
"""
import argparse
from collections import Counter, defaultdict
import json
import math
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import measure_harlequin_m_waistcoat as measure  # noqa: E402
import mdlib  # noqa: E402
import meshlib as ml  # noqa: E402
import skinlib as sl  # noqa: E402


ROOT = measure.ROOT
RUN = measure.DATA / "run-recut-r2-belt"
DRAPE = RUN / "drape-recut-r2-belt-600.obj"
SOURCE = ROOT / "reference/game/workbench/harlequin-m.blend"
OUT = measure.DATA / "fit-game-r1"
MM = 0.001
THICKNESS = 2 * MM                 # lined waistcoat in the BT2 pack and source workbench
LIP = 4                            # rounded half circle, shared meshlib method
SEW_SNAP = 0.003 * MM              # measured MD partner error below 0.001 mm
LAP_CLEAR = 0.45 * MM              # allowance between the constructed shells in rest
BELT_CLEAR = 0.55 * MM             # rest allowance at the front-left tip and loop
PANEL = {name: k for k, name in enumerate(measure.PANELS)}
FRONT = Vector((0, 1, 0))
REGION, PANEL_ATTR, LAYER_ATTR = "HQM_Region", "HQM_MDPiece", "HQM_MDLayer"
COLLIDERS = ("HUM_M_NKD_Body_A_Mesh", "HQM_Shirt", "HQM_Collar", "HQM_Trousers",
             "HQM_Waistband", "HQM_Belt", "HQM_Buckle", "HQM_Cravat")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def edge_key(a, b):
    return (min(a, b), max(a, b))


def triangulate(faces):
    return [(f[0], f[k], f[k + 1]) for f in faces for k in range(1, len(f) - 1)]


def tree(verts, faces):
    return BVHTree.FromPolygons(verts, faces)


def shot(surf, p, direction=FRONT, start=0.2, length=0.4):
    return surf.ray_cast(p + direction * start, -direction, length)


def spread(verts, seeds, reach):
    """The largest nearby raise, smoothly faded, with no displacement outside reach."""
    kd = KDTree(len(seeds))
    for k, (point, _) in enumerate(seeds):
        kd.insert(point, k)
    kd.balance()
    return np.array([max((seeds[k][1] * sl.smooth(1 - radius / reach)
                          for _, k, radius in kd.find_range(p, reach)), default=0)
                     for p in verts])


def raw_sheet():
    vertices_mm, uv, panels = measure.read_export(DRAPE)
    design = read(RUN / "design.json")
    verts = [Vector(v * MM) for v in vertices_mm]
    outline, transforms = {}, {}
    for name, faces in panels.items():
        draft = {k: np.asarray(v) for k, v in design["pieces"][name].items()}
        edges, _, transforms[name] = measure.recover_edges(
            vertices_mm, uv, faces, draft, design["order"][name])
        ui, vi = measure.boundary(faces)
        scale, origin = transforms[name]
        flat = uv[ui] * scale + origin
        outline[name] = {key: vi[measure.distances_to_segments(flat, path) < 0.20]
                         for key, (_, path) in edges.items()}

    roots = list(range(len(verts)))

    def root(i):
        while roots[i] != i:
            roots[i] = roots[roots[i]]
            i = roots[i]
        return i

    seam_report, original_seams = {}, set()
    joins = [(f"front_{s}", k, f"back_{s}", k) for s in "lr" for k in ("shoulder", "side")]
    joins += [("back_l", "cb", "back_r", "cb")]
    joins += [(name, "dart_a", name, "dart_b") for name in measure.PANELS]
    # Walk boundary edges as well as testing vertices. This leaves the mismatch at
    # the ends of the side seams as a real transition into the hem or armhole.
    original_boundary = {p: set(mdlib.open_edges([[v for v, _ in f] for f in faces]))
                         for p, faces in panels.items()}
    for a, ea, b, eb in joins:
        aa, bb = outline[a][ea], outline[b][eb]
        dist = np.linalg.norm(vertices_mm[aa, None] - vertices_mm[bb], axis=2)
        if a == b and len(aa) == len(bb):
            # The two sides of a dart run in opposite directions around the
            # perimeter. Match in order at its folded-back tip.
            forward = np.diag(dist).sum()
            ordered = bb if forward < np.diag(dist[:, ::-1]).sum() else bb[::-1]
            match = {int(i): int(j) for i, j in zip(aa, ordered)
                     if (verts[i] - verts[j]).length < SEW_SNAP}
        else:
            match = {int(i): int(bb[k]) for i, k, near in zip(aa, dist.argmin(1), dist.min(1))
                     if near * MM < SEW_SNAP}
        if len(set(match.values())) != len(match):
            raise ValueError(f"Ambiguous matching sew vertices for {a} {ea}")
        bedges = {edge_key(i, j) for i, j in original_boundary[b] if i in bb and j in bb}
        joined = [(i, j) for i, j in original_boundary[a] if i in match and j in match
                  and edge_key(match[i], match[j]) in bedges and {i, j} != {match[i], match[j]}]
        if not joined:
            raise ValueError(f"No weldable edges for {a} {ea} to {b} {eb}")
        for i, j in joined:
            roots[root(match[i])] = root(i)
            roots[root(match[j])] = root(j)
            original_seams.add(edge_key(i, j))
        seam_report[f"{a}.{ea}/{b}.{eb}"] = {
            "welded_edges": len(joined), "traced_vertices": [len(aa), len(bb)],
            "within_snap_vertices": len(match),
            "largest_unmatched_vertex_distance_mm": float(max(dist.min(1).max(), dist.min(0).max())),
        }

    groups = defaultdict(list)
    for i in range(len(verts)):
        groups[root(i)].append(i)
    s = ml.Part()
    old_to_new = {}
    for members in groups.values():
        for i in members:
            old_to_new[i] = len(s.verts)
        s.verts.append(sum((verts[i] for i in members), Vector()) / len(members))

    flat, md_uv, piece, seen = [], [], [], set()
    dropped = Counter()
    flipped = []
    for name in measure.PANELS:
        scale, origin = transforms[name]
        triangle_xyz = vertices_mm[np.asarray([[i for i, _ in f] for f in panels[name]])]
        centre = triangle_xyz.mean(axis=1)
        radial = centre - [0, 30, 0]
        radial[:, 2] = 0
        area = np.cross(triangle_xyz[:, 1] - triangle_xyz[:, 0], triangle_xyz[:, 2] - triangle_xyz[:, 0])
        turn = (area * radial).sum() < 0
        if turn:
            flipped.append(name)
        for export_face in panels[name]:
            raw_face = export_face[::-1] if turn else export_face
            f = tuple(old_to_new[i] for i, _ in raw_face)
            key = frozenset(f)
            if len(key) != 3 or key in seen:
                dropped[name] += 1
                continue
            seen.add(key)
            s.faces.append(f)
            s.tags.append(30)
            md_uv.append(np.asarray([uv[u] for _, u in raw_face]))
            flat.append(md_uv[-1] * scale + origin)
            piece.append(PANEL[name])
    seams = {edge_key(old_to_new[i], old_to_new[j]) for i, j in original_seams}
    count = Counter(edge_key(i, j) for f in s.faces for i, j in zip(f, f[1:] + f[:1]))
    if max(count.values()) != 2 or any(count[e] != 2 for e in seams):
        raise ValueError("The welded sheet has nonmanifold edges or opened seams")
    loops = mdlib.edge_loops(mdlib.open_edges(s.faces))
    if len(loops) != 3:
        raise ValueError(f"Expected two armholes and one opening/neck/hem, got {list(map(len, loops))}")
    return s, np.asarray(piece), flat, md_uv, seams, dict(
        seams=seam_report, collapsed_faces=dict(dropped), thin_boundary_loops=[len(x) for x in loops],
        outward_winding_reversed=flipped)


def front_tree(verts, faces, panels, name):
    return tree(verts, [f for f, p in zip(faces, panels) if p == PANEL[name]])


def clear_belt(sheet, panel, belt):
    left = [f for f, p in zip(sheet.faces, panel) if p == PANEL["front_l"]]
    hits = tree(sheet.verts, left).overlap(belt)
    if not hits:
        return {"thin_triangle_pairs_before": 0, "lifted_vertices": 0, "max_lift_mm": 0.0}
    impacted = {i for i, _ in hits}
    samples = [sheet.verts[v] for f in impacted for v in left[f]]
    samples += [sum((sheet.verts[v] for v in left[f]), Vector()) / 3 for f in impacted]
    seeds = []
    for p in samples:
        q, _, _, _ = shot(belt, p)
        if q is not None and abs(q.y - p.y) < 0.02 and q.y + BELT_CLEAR > p.y:
            seeds.append((p, q.y + BELT_CLEAR - p.y))
    if not seeds:
        raise ValueError("Belt BVH crossings have no corresponding localized front contact")
    affected = sorted({i for f in left for i in f})
    lift = spread([sheet.verts[i] for i in affected], seeds, 17 * MM)
    for i, d in zip(affected, lift):
        sheet.verts[i] += FRONT * d
    return dict(thin_triangle_pairs_before=len(hits), lifted_vertices=int((lift > 0).sum()),
                max_lift_mm=float(lift.max() / MM))


def open_lap(sheet, panel):
    """This is cloth-on-cloth separation of the approved overlap for its real lining."""
    right = front_tree(sheet.verts, sheet.faces, panel, "front_r")
    left = sorted({i for f, k in zip(sheet.faces, panel) if k == PANEL["front_l"] for i in f})
    points = [sheet.verts[i] for i in left]
    seeds = []
    for p in points:
        q, n, _, d = right.find_nearest(p, 3.5 * MM)
        if q is not None and abs(p.y - q.y) < 4 * MM and n.dot(FRONT) > 0.65:
            # Guard the lining above the underleaf including its rounded lip.
            height = THICKNESS / n.dot(FRONT) + LAP_CLEAR
            target = max(height - (p.y - q.y), 0.0)
            if target:
                seeds.append((p.copy(), target))
    lift = spread(points, seeds, 30 * MM)
    for i, height in zip(left, lift):
        sheet.verts[i] += FRONT * height
    return dict(raised_vertices=int((lift > 0).sum()), max_raise_mm=float(lift.max() / MM))


def source_mesh(name):
    obj = bpy.data.objects[name]
    vv, ff = ml.world_mesh(obj, True)
    return obj, vv, ff, tree(vv, ff)


def cravat_wrap_offsets(verts, columns, shell, collar, shirt):
    """Fit the existing rolled band in radial sections, keeping the knot anchors."""
    neck = ml.NeckField(ROOT / "reference/game/workbench/build-harlequin-m-cravat/neck.npz")
    step = 0.75  # mm, section sampling pitch
    ticks = np.arange(-36, 48) * step
    rr, zz = np.meshgrid(ticks, ticks, indexing="ij")
    candidate_i, candidate_j = np.where((rr >= -15) & (rr <= 13) & (zz >= -5) & (zz <= 24))
    shifts = np.column_stack((ticks[candidate_i], ticks[candidate_j]))
    up = Vector((0, 0, 1))
    cols = [[verts[i] for i in ids] for ids in columns]
    states, points, local_costs = [], [], []

    def signed(surface, p):
        q, n, _, distance = surface.find_nearest(p)
        return math.copysign(distance / MM, (p - q).dot(n))

    for k, col in enumerate(cols):
        if k < 7 or k >= len(cols) - 7:
            states.append(np.zeros((1, 4)))
            points.append([col])
            local_costs.append(np.zeros(1))
            continue
        centre = sum(col, Vector()) / len(col)
        yaw = math.atan2(centre.x, centre.y - neck.cy_at(centre.z))
        radial = Vector((math.sin(yaw), math.cos(yaw), 0))
        tangential = Vector((math.cos(yaw), -math.sin(yaw), 0))
        base = np.array([[(p - centre).dot(axis) / MM for axis in (radial, up, tangential)] for p in col])
        grid = [centre + (radial * float(r) + up * float(z)) * MM for r, z in zip(rr.ravel(), zz.ravel())]
        gap = np.fromiter((signed(collar, p) for p in grid), float).reshape(rr.shape)
        old_gap = min(collar.find_nearest(p)[3] / MM for p in col)
        # The outer surface needs room to bend together with the shirt collar.
        # Clearance at the ends of the folded roll is tested along its perimeter.
        clear = np.fromiter((signed(shell, p) >= 1.35 and signed(shirt, p) >= 0.75
                             and neck.clearance(p) >= 0.75 * MM for p in grid), bool).reshape(rr.shape)
        clear &= gap >= 0.80
        axis = np.linalg.svd(base[:, :2], full_matrices=False)[2][0]
        along = base[:, :2] @ axis
        # Shortening the straight portion of the roll leaves the rounded ends
        # and the thickness normal to the cloth intact.
        straight = max(np.ptp(along) / 2 - 3.0, 0.0)
        candidates = []
        for tuck in (0.0, 1.5, 3.0, 4.5, 6.0):
            profile = base[:, :2] - np.outer(np.clip(along, -straight, straight), axis) * (tuck / max(straight, 6.0))
            for spin in (0, -7, 7, -14, 14, -21, 21, -28, 28, -35, 35, -42, 42, -49, 49, -56, 56, -63, 63):
                c, s = math.cos(math.radians(spin)), math.sin(math.radians(spin))
                rotated = profile @ np.array(((c, s), (-s, c)))
                perimeter = np.concatenate((rotated, (rotated + np.roll(rotated, 1, axis=0)) / 2))
                di, dj = np.unique(np.rint(perimeter / step).astype(int), axis=0).T
                ii, jj = candidate_i[:, None] + di, candidate_j[:, None] + dj
                allowed = np.all(clear[ii, jj], axis=1)
                if not allowed.any():
                    continue
                gap_cost = np.maximum(gap[ii[allowed], jj[allowed]].min(axis=1) - min(old_gap, 3.0), 0.0)
                move_cost = np.sum(shifts[allowed] ** 2, axis=1)
                costs = move_cost + 12 * gap_cost ** 2 + (spin / 8) ** 2 + 3.5 * tuck ** 2
                allowed_ids = np.flatnonzero(allowed)
                for pick in costs.argsort()[:8]:
                    d = shifts[allowed_ids[pick]]
                    candidates.append((float(costs[pick]), (*d, float(spin), tuck), rotated + d))
        candidates.sort(key=lambda item: item[0])
        valid_states, valid_points, valid_costs = [], [], []
        for cost, state, shape in candidates:
            moved = [centre + (radial * float(r) + up * float(z) + tangential * float(t)) * MM
                     for (r, z), t in zip(shape, base[:, 2])]
            if not all(signed(shell, p) >= 0.8 and signed(collar, p) >= 0.4 and signed(shirt, p) >= 0.4
                       and neck.clearance(p) >= 0.4 * MM for p in moved):
                continue
            valid_states.append(state)
            valid_points.append(moved)
            valid_costs.append(cost)
            if len(valid_states) == 160:
                break
        if not valid_states:
            raise ValueError(f"The rolled cravat band does not clear the collar and vest at section {k}")
        states.append(np.array(valid_states))
        points.append(valid_points)
        local_costs.append(np.array(valid_costs))

    # Choose a continuous path through sections. Penalise motion from one
    # section to the next, including changes in the turn and width of the fold.
    links = []
    score = local_costs[0]
    for before, after, costs in zip(states, states[1:], local_costs[1:]):
        delta = before[:, None, :] - after[None, :, :]
        transitions = np.sum((delta * np.array((1, 1, 1 / 3.0, 1.5))) ** 2, axis=2)
        rows = score[:, None] + 30 * transitions
        previous = rows.argmin(axis=0)
        score = rows[previous, np.arange(len(after))] + costs
        links.append(previous)
    picked = [int(score.argmin())]
    for previous in reversed(links):
        picked.append(int(previous[picked[-1]]))
    picked.reverse()
    fit = np.array([state[i] for state, i in zip(states, picked)])
    return [option[i] for option, i in zip(points, picked)], fit


def seat_cravat(shell_tree, walls, attach_tails=False):
    """Bring the existing wrap up over the neckline, and the tails forward onto it."""
    obj, verts, faces, old_tree = walls["HQM_Cravat"]
    local = [v.copy() for v in verts]
    obj.data.calc_loop_triangles()
    region = obj.data.attributes[REGION]
    by_part = defaultdict(list)
    for triangle in obj.data.loop_triangles:
        by_part[region.data[triangle.polygon_index].value].append(tuple(triangle.vertices))

    band = sorted({i for f in by_part[40] for i in f})
    if len(band) != 134 * 26 + 2 or band != list(range(len(band))):
        raise ValueError("Expected the existing curved cravat band with 134 intact sections")
    band_columns = [band[k:k + 26] for k in range(0, 134 * 26, 26)]

    def raise_over(p, direction, reach):
        q, _, _, _ = shot(shell_tree, p, direction, reach, 2 * reach)
        return 0.0 if q is None else max(0.0, (q - p).dot(direction) + 0.8 * MM)

    collar, shirt = walls["HQM_Collar"][3], walls["HQM_Shirt"][3]
    wraps, stations = cravat_wrap_offsets(verts, band_columns, shell_tree, collar, shirt)
    for col, moved in zip(band_columns, wraps):
        for i, p in zip(col, moved):
            local[i] = p

    # The tails span their own width. Use a common depth envelope for both where
    # their edges lap, preserve the knot and fade the raise towards the throat.
    tail_ids = sorted({i for part in (42, 43) for f in by_part[part] for i in f})
    contact = [(verts[i].z, raise_over(verts[i], FRONT, 9 * MM)) for i in tail_ids]
    contact = [(z, d) for z, d in contact if d]
    for i in tail_ids:
        d = max((lift * sl.smooth(1 - abs(verts[i].z - z) / (25 * MM)) for z, lift in contact), default=0.0)
        local[i] += FRONT * d

    if attach_tails:
        # The rolls start 0.6 mm below the knot shell in the old cravat. Tuck
        # the middle of each top roll into the knot's underside, under its fold.
        for code in (42, 43):
            ids = {i for tri in by_part[code] for i in tri}
            tip = max(local[i].z for i in ids)
            centre_x = float(np.median([local[i].x for i in ids if tip - local[i].z < 1 * MM]))
            for i in ids:
                p = local[i]
                across = sl.smooth(1 - abs(p.x - centre_x) / (18 * MM))
                down = sl.smooth(1 - (tip - p.z) / (10 * MM))
                p.z += 1.8 * MM * across * down

    inverse = obj.matrix_world.inverted()
    for v, point in zip(obj.data.vertices, local):
        v.co = inverse @ point
    obj.data.update()
    new_tree = tree(local, faces)
    report = {}
    for part, triangles in by_part.items():
        ids = {i for f in triangles for i in f}
        delta = [(local[i] - verts[i]).length / MM for i in ids]
        t0, t1 = tree(verts, triangles), tree(local, triangles)
        report[part] = dict(
            moved_vertices=sum(d > 0.001 for d in delta), max_move_mm=max(delta),
            shell_pairs_before=len(t0.overlap(shell_tree)), shell_pairs_after=len(t1.overlap(shell_tree)),
        )
    details = {name: [len(old_tree.overlap(data[3])), len(new_tree.overlap(data[3]))]
               for name, data in walls.items() if name != "HQM_Cravat"}
    support = []
    for ps in (verts, local):
        gap = [min(collar.find_nearest(ps[i])[3] for i in group) / MM for group in band_columns[16:-16]]
        support.append(dict(minimum=min(gap), median=float(np.median(gap)), p95=float(np.percentile(gap, 95)), maximum=max(gap)))
    categories = [str(region.data[t.polygon_index].value) for t in obj.data.loop_triangles]
    return new_tree, dict(parts=report, collision_pairs_before_after=details, band_to_collar_gap_mm_before_after=support,
                          band_stations_mm_degrees=stations.tolist(),
                          own_overlaps=self_pairs(local, faces, categories))


def stabilize_cravat(obj, rig, coat, collar):
    """Give the folded band one weight field per section and anchor the tied ends."""
    points = sl.world_verts(obj)
    weights = sl.vertex_weights(obj)
    indices = defaultdict(set)
    regions = obj.data.attributes[REGION].data
    for face in obj.data.polygons:
        indices[regions[face.index].value].update(face.vertices)
    knot = {}
    for i in sorted(indices[41]):
        sl.add(knot, weights[i], 1 / len(indices[41]))
    knot = sl.finish(knot)

    def blend(a, b, share):
        return sl.finish(sl.add(sl.add({}, a, 1 - share), b, share))

    coat_skin, collar_skin = sl.SkinSource(coat), sl.SkinSource(collar)
    sections = [points[k * 26:(k + 1) * 26] for k in range(134)]
    centres = [sum(col, Vector()) / len(col) for col in sections]

    def nearest(skin, col):
        point = min(col, key=lambda p: skin.tree.find_nearest(p)[3])
        return skin.weights_at(point)

    coats = [nearest(coat_skin, col) for col in sections]
    collars = [nearest(collar_skin, col) for col in sections]
    raw = []
    for k, p in enumerate(centres):
        opposite = Vector((-p.x, p.y, p.z))
        j = min(range(len(centres)), key=lambda i: (centres[i] - opposite).length_squared)
        mirrored = {dict(Scapula_L="Scapula_R", Scapula_R="Scapula_L").get(name, name): w
                    for name, w in collars[j].items()}
        # In the left rear, the rolled band runs into the collar's turn in the
        # human sprint. The reflected collar donor reads the raised stand there
        # without picking up the lower edge of the collar on its own side.
        rear = 0.7 * sl.smooth((k - 31) / 7) * sl.smooth((47 - k) / 6)
        raw.append(blend(coats[k], mirrored, rear))
    for k in range(len(sections)):
        smooth = {}
        for j in range(max(0, k - 4), min(len(sections), k + 5)):
            sl.add(smooth, raw[j], 5 - abs(j - k))
        from_knot = sl.smooth((min(k, 133 - k) - 6) / 9)
        weights[k * 26:(k + 1) * 26] = [blend(knot, sl.finish(smooth), from_knot)] * 26
    for i in indices[40] - set(range(134 * 26)):
        weights[i] = knot
    for i in indices[41]:
        weights[i] = knot
    for r in (42, 43):
        top = max(points[i].z for i in indices[r])
        for i in indices[r]:
            from_knot = sl.smooth((top - points[i].z - 3 * MM) / (25 * MM))
            weights[i] = blend(knot, weights[i], from_knot)
    sl.bind(obj, rig, weights)
    return {**weight_report(weights), "knot_and_end_weights": knot}


def cloth_weights(sheet, shell, shirt, side):
    groups = sl.vertex_weights(shirt)
    arm = [sum(w for b, w in weights.items() if any(n in b for n in ("Elbow", "Wrist", "Finger")))
           for weights in groups]

    def allowed(tri, centre):
        return (abs(centre.x) < 0.285 and centre.z > 1.015
                and max(arm[i] for i in tri.vertices) < 0.4)

    donor = sl.SkinSource(shirt, keep=allowed, weights=groups)
    # Do this once per sheet vertex. The lining, shell and turned lip use its
    # weights as a unit. The two leaves read the same place below the overlap.
    right = front_tree(sheet.verts, sheet.faces, side, "front_r")
    left = front_tree(sheet.verts, sheet.faces, side, "front_l")
    weights = []
    for p in sheet.verts:
        sample_point = p
        if p.y > 0.08 and abs(p.x) < 0.045 and p.z > 1.14:
            lower = right.find_nearest(p, 0.012)
            upper = left.find_nearest(p, 0.012)
            if upper[0] is not None and lower[0] is not None:
                common = Vector((p.x, min(p.y, lower[0].y), p.z))
                sample_point = p.lerp(common, sl.smooth(1 - max(0, upper[3] + lower[3] - 0.004) / 0.010))
        weights.append(sl.finish(donor.weights_at(sample_point)))
    n = len(sheet.verts)
    edges = mdlib.open_edges(sheet.faces)
    lip_vertices = list(dict.fromkeys(i for edge in edges for i in edge))
    # meshlib.thick_sheet creates all outer/inner pairs first, then the lip rings.
    out = weights + weights + [weights[i] for i in lip_vertices for _ in range(LIP - 1)]
    if len(out) != len(shell.verts):
        raise ValueError("Could not align rounded edge weights with the sewn sheet")
    return out


def stations(sheet, flat, pieces, sewing):
    """Read the two fabric anchors that MD tacked together during simulation, in draft coordinates."""
    vertices = np.asarray(sheet.verts)
    result = []
    for station in sewing["lap"]["buttons"]:
        anchors = []
        for hand, name in (("left", "front_l"), ("right", "front_r")):
            target = np.asarray(station[hand]) - [sewing["board"][name], 0]
            mask = np.flatnonzero(pieces == PANEL[name])
            points = measure.world_at_uv(vertices, np.concatenate([flat[i] for i in mask]),
                                         [[(v, 3 * k + u) for u, v in enumerate(sheet.faces[i])]
                                          for k, i in enumerate(mask)], target)
            if points is None:
                raise ValueError(f"Button station {station['z']} missing from {name}'s fabric")
            anchors.append(Vector(points))
        result.append(tuple(anchors))
    return result


def attach_trims(shell, side, panels, weights, old, anchors):
    shell_tris = {p: triangulate([f for f, k, l in zip(shell.faces, panels, side) if k == p and l == 0])
                  for p in (PANEL["front_l"], PANEL["front_r"])}
    shell_trees = {p: tree(shell.verts, tris) for p, tris in shell_tris.items()}

    def weights_on(p, k):
        q, _, face, _ = shell_trees[k].find_nearest(p)
        return sl.finish(sl.interp(q, shell_tris[k][face], shell.verts, weights))

    # Keep the vertex/face topology and material UV corners of the old sewn welts.
    verts = sl.world_verts(old)
    welt_faces = [p for p in old.data.polygons if old.data.attributes[REGION].data[p.index].value == 31]
    used = sorted({i for face in welt_faces for i in face.vertices})
    base = len(shell.verts)
    remap = {i: base + k for k, i in enumerate(used)}
    welt_anchors, welts = {}, []
    for hand in (+1, -1):
        ids = [i for i in used if verts[i].x * hand > 0]
        if len(ids) != 200:
            raise ValueError(f"Expected an existing 2-layer welt for each hand, got {len(ids)} vertices")
        p = PANEL["front_l" if hand > 0 else "front_r"]
        back_off = []
        for front_i, back_i in zip(ids[:100], ids[100:]):
            upper, lower = verts[front_i], verts[back_i]
            q, n, _, _ = shot(shell_trees[p], lower)
            if q is None:
                raise ValueError(f"Existing welt falls outside the {hand:+d} waistcoat front")
            # Set its underside in the cloth by one stitch depth. Its exposed
            # profile and 1.5 mm thickness are inherited from the old mesh.
            lower_new = q - n * (0.12 * MM)
            welt_anchors[back_i] = lower_new, weights_on(q, p)
            welt_anchors[front_i] = lower_new + n * (upper - lower).length, weights_on(q, p)
            back_off.append((lower_new - lower).length / MM)
        welts.append(dict(hand=hand, backing_in_cloth_mm=0.12,
                          min_move_mm=min(back_off), max_move_mm=max(back_off),
                          source_thickness_mm=float(np.median([(verts[a] - verts[b]).length / MM
                              for a, b in zip(ids[:100], ids[100:])]))))
    for i in used:
        p, weight = welt_anchors[i]
        shell.verts.append(p)
        weights.append(weight)
    welt_uv = []
    for poly in welt_faces:
        shell.faces.append(tuple(remap[i] for i in poly.vertices))
        shell.tags.append(31)
        panels.append(PANEL["front_l" if verts[poly.vertices[0]].x > 0 else "front_r"])
        side.append(3)
        welt_uv.append([tuple(old.data.uv_layers.active.data[i].uv) for i in poly.loop_indices])

    buttons = ml.Part()
    button_weights, layers, report = [], [], []
    front, under = PANEL["front_l"], PANEL["front_r"]
    for left, right in anchors:
        q, n, _, _ = shot(shell_trees[front], left)
        q_right, _, _, _ = shot(shell_trees[under], left)
        if q is None or q_right is None or q.y <= q_right.y:
            raise ValueError("A button must sit on the wearer's left leaf over the right leaf")
        # Same 16 mm × 4 mm, 24-sided dome from the old waistcoat. The closed
        # underside now continues down through the buttonhole as a sewn shank.
        prof = [(1.0, 0.0), (1.0, 1.2), (0.85, 2.6), (0.55, 3.6), (0.0, 4.0)]
        vv, ff, _, axis = ml.dome([shell_trees[front]], q, n, 8 * MM, 24, prof, lift=0.15 * MM)
        dome_count = len(ff)
        # Put the central neck just under the dome. The shank is continuous with
        # its underside and ends just inside the button-sewing leaf's outer face.
        ring = vv[:24]
        ref = q + axis * (min((p - q).dot(axis) for p in ring) - 0.10 * MM)
        tip, _, _, _ = shot(shell_trees[under], q, axis, 0.025, 0.050)
        if tip is None:
            raise ValueError("Button axis misses the right leaf")
        tip -= axis * (0.45 * MM)
        first = len(vv)
        for centre in (ref, tip):
            for p in ring:
                radial = p - q
                radial -= axis * radial.dot(axis)
                vv.append(centre + radial.normalized() * (1.3 * MM))
        vv.append(tip)
        for k in range(24):
            nxt = (k + 1) % 24
            ff += [(nxt, k, first + k, first + nxt),
                   (first + nxt, first + k, first + 24 + k, first + 24 + nxt),
                   (first + 24 + nxt, first + 24 + k, len(vv) - 1)]
        part = ml.Part()
        part.add(vv, ff, [32] * len(ff))
        ml.outward(part)
        buttons.extend(part)
        layers += [0] * dome_count + [3] * (len(ff) - dome_count)
        w = weights_on(q, front)
        button_weights.extend([w] * len(vv))
        report.append(dict(left_mark_mm=[v / MM for v in left], right_mark_mm=[v / MM for v in right],
                           stitched_xyz_mm=[v / MM for v in tip], shank_length_mm=(tip - ref).length / MM,
                           exterior_layer_gap_y_mm=(q.y - q_right.y) / MM, bone_weights=w))
    return buttons, button_weights, layers, welt_uv, dict(welts=welts, buttons=report)


def trace_uv(obj, shell, sheet, side, flat, uv, welt_uv):
    """Corner-domain raw MD pattern mm plus a provisional separated viewport map."""
    me = obj.data
    pat = me.attributes.new("HQM_MDPatternMM", "FLOAT_VECTOR", "CORNER")
    uvmap = me.uv_layers.new(name="UVMap")
    n = len(sheet.verts)
    n_sheet_faces = len(shell.src)
    edge_parents = [i for edge in mdlib.open_edges(sheet.faces) for i in edge]
    edge_parents = list(dict.fromkeys(edge_parents))
    offsets = [(0, 0), (0.50, 0), (0, 0.5), (0.5, 0.5)]
    panels = me.attributes[PANEL_ATTR].data
    for f in me.polygons:
        k = f.index
        if k >= n_sheet_faces:
            for i, coords in zip(f.loop_indices, welt_uv[k - n_sheet_faces]):
                uvmap.data[i].uv = coords
            continue
        src = shell.src[k]
        original = {i: j for j, i in enumerate(sheet.faces[src])}
        for i, v in zip(f.loop_indices, f.vertices):
            if v >= 2 * n:
                v = edge_parents[(v - 2 * n) // (LIP - 1)]
            j = original[v % n]
            q = flat[src][j]
            pat.data[i].vector = (*q, 0)
            u, b = uv[src][j]
            ox, oy = offsets[panels[k].value]
            uvmap.data[i].uv = (ox + u * 0.45, oy + b * 0.45)


def weight_report(weights):
    return dict(vertex_count=len(weights), influences=dict(Counter(len(w) for w in weights)),
                max_normalization_error=max(abs(sum(w.values()) - 1) for w in weights))


def self_pairs(verts, faces, categories):
    tris = triangulate(faces)
    by_tri = [k for f, k in zip(faces, categories) for _ in range(len(f) - 2)]
    surface = tree(verts, tris)
    out = Counter()
    for a, b in surface.overlap(surface):
        if a < b and not set(tris[a]).intersection(tris[b]):
            out[" / ".join(sorted((by_tri[a], by_tri[b])))] += 1
    return dict(out)


def manifold_report(part):
    edges = Counter(edge_key(i, j) for f in part.faces for i, j in zip(f, f[1:] + f[:1]))
    return dict(boundary_edges=sum(n == 1 for n in edges.values()),
                nonmanifold_edges=sum(n > 2 for n in edges.values()))


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--save", action="store_true")
    args.add_argument("--revision", type=int, default=1)
    args.add_argument("--reseat-cravat", action="store_true")
    args.add_argument("--bind-cravat", action="store_true")
    spec = args.parse_args(sys.argv[sys.argv.index("--") + 1:])
    if spec.bind_cravat and not spec.reseat_cravat:
        args.error("--bind-cravat requires --reseat-cravat")
    if Path(bpy.data.filepath).resolve() != SOURCE.resolve():
        raise ValueError(f"Open the original workbench {SOURCE}")
    OUT.mkdir(exist_ok=True)
    output = OUT / f"harlequin-m-md-waistcoat-r{spec.revision}.blend"
    if spec.save and output.exists():
        raise FileExistsError(output)
    rig = bpy.data.objects["Armature"]
    source_pose = rig.data.pose_position
    rig.data.pose_position = "REST"
    bpy.context.view_layer.update()
    walls = {name: source_mesh(name) for name in COLLIDERS}
    old = bpy.data.objects["HQM_Waistcoat"]
    sheet, panel, flat, uv, seams, report = raw_sheet()
    original = np.asarray([tuple(p) for p in sheet.verts])
    report["thin_self_intersections_original"] = self_pairs(
        sheet.verts, sheet.faces, [measure.PANELS[k] for k in panel])
    report["belt_lift"] = clear_belt(sheet, panel, walls["HQM_Belt"][3])
    report["lap"] = open_lap(sheet, panel)
    shell, side = ml.thick_sheet(sheet, THICKNESS, lip=LIP)
    shell_panel = [int(panel[k]) for k in shell.src]
    shell_count = len(shell.faces)
    report["closed_shell"] = manifold_report(shell)
    report["shell_self_intersections"] = self_pairs(shell.verts, shell.faces, [
        f"{measure.PANELS[p]}.{('outer', 'inner', 'lip')[s]}" for p, s in zip(shell_panel, side)])
    shell_surf = tree(shell.verts, triangulate(shell.faces))
    report["rest_shell_overlaps"] = {name: len(shell_surf.overlap(walls[name][3])) for name in COLLIDERS}
    if spec.reseat_cravat:
        revised_cravat, report["cravat_reseat"] = seat_cravat(shell_surf, walls, attach_tails=spec.bind_cravat)
        report["rest_shell_overlaps"]["HQM_Cravat"] = len(shell_surf.overlap(revised_cravat))
    delta = np.linalg.norm(np.asarray(sheet.verts) - original, axis=1) / MM
    n = len(sheet.verts)
    depth = np.linalg.norm(np.asarray(shell.verts[n:2 * n]) - np.asarray(shell.verts[:n]), axis=1) / MM
    report["sheet_position_change_mm"] = dict(maximum=float(delta.max()), p95=float(np.percentile(delta, 95)),
                                                changed=int((delta > 0.001).sum()), vertices=n)
    report["layer_thickness_mm"] = dict(minimum=float(depth.min()), maximum=float(depth.max()))
    report["input"] = str(DRAPE)
    weights = cloth_weights(sheet, shell, walls["HQM_Shirt"][0], panel)
    anchors = stations(sheet, flat, panel, read(RUN / "seams.json"))
    buttons, bw, blayers, welt_uv, trims = attach_trims(shell, side, shell_panel, weights, old, anchors)
    report.update(trims)
    coat, _ = ml.make_object("HQM_Waistcoat", shell, "HQM_Top", "HQM_Suit", tag_attr=REGION,
                             provisional_uv=False)
    mdlib.write_int_attribute(coat, PANEL_ATTR, shell_panel)
    mdlib.write_int_attribute(coat, LAYER_ATTR, side)
    mdlib.mark_seams(coat, seams, offset=n)
    trace_uv(coat, shell, sheet, side, flat, uv, welt_uv)
    btn, _ = ml.make_object("HQM_Buttons", buttons, "HQM_Top", "HQM_Suit", tag_attr=REGION, sharp_angle=50)
    mdlib.write_int_attribute(btn, LAYER_ATTR, blayers)
    sl.bind(coat, rig, weights)
    sl.bind(btn, rig, bw)
    if spec.bind_cravat:
        bpy.context.view_layer.update()
        report["cravat_weights"] = stabilize_cravat(walls["HQM_Cravat"][0], rig, coat, walls["HQM_Collar"][0])
    report["weights"] = {"vest_welts": weight_report(weights), "buttons": weight_report(bw)}
    report["buttons_topology"] = manifold_report(buttons)
    report["rest_button_overlaps"] = {
        "shell_with_domes": len(shell_surf.overlap(tree(buttons.verts, [f for f, k in zip(buttons.faces, blayers) if k == 0]))),
        "shell_with_undersides_and_shanks": len(shell_surf.overlap(tree(buttons.verts, [f for f, k in zip(buttons.faces, blayers) if k == 3]))),
    }
    report["scene"] = {
        o.name: dict(vertices=len(o.data.vertices), faces=len(o.data.polygons),
                     materials=[m.name for m in o.data.materials],
                     regions=dict(Counter(d.value for d in o.data.attributes[REGION].data)))
        for o in (coat, btn)
    }
    rig.data.pose_position = source_pose
    bpy.context.view_layer.update()
    if spec.save:
        bpy.ops.wm.save_as_mainfile(filepath=str(output))
    evidence = OUT / f"fit-evidence-r{spec.revision}.json"
    evidence.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("OUT shell faces before welts", shell_count)
    print("OUT measurements", evidence)
    print("OUT rest shell-overlap triangle pairs", report["rest_shell_overlaps"])
    print("OUT shell self-intersection pairs", report["shell_self_intersections"])
    if spec.reseat_cravat:
        print("OUT cravat reseat", report["cravat_reseat"])


if __name__ == "__main__":
    main()
