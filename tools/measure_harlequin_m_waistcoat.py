"""Measure a sewn Harlequin BT2 waistcoat export in Blender without editing it.

tools/bin/blender.cmd --background --python-exit-code 1 --python tools/measure_harlequin_m_waistcoat.py --
    <drape.obj> --start <same-run frame zero.obj> --frame <positive frame>
    [--directory <avatar.npz, body.json and design.json snapshot>] [--output <report.json>]

The MD OBJ must be thin, unwelded, multi-object, with one UV island per named panel.
"""
import argparse
from collections import Counter
import heapq
import json
from pathlib import Path
import re
import sys

import numpy as np
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import mdsew  # noqa: E402
import patternlib  # noqa: E402

DATA = ROOT / "reference/game/harlequin-bt2/md-waistcoat"
PACK = ROOT / "projects/harlequin/reference/bt2/pack/pieces.json"
PANELS = ("front_l", "front_r", "back_l", "back_r")
EDGE_STEP = 0.25  # mm
UV_FIT_LIMIT = 3.0  # mm; MD's tracer rounds/notches corners
COORD_TOLERANCE = 0.02  # mm, sign/length measurement noise
SEAM_JOIN_LIMIT = 3.0  # mm correspondence check, independent of the fit limits


def read_export(path):
    vertices, uv, groups = mdsew.read_drape(path)
    panels = {}
    for name, faces in groups.items():
        if not faces:
            continue
        key = re.sub(r"[^a-z]+", "_", name.lower()).strip("_")
        key = key.replace("_left", "_l").replace("_right", "_r")
        if key not in PANELS or key in panels:
            raise ValueError(f"{path.name}: unexpected or duplicate MD group {name!r}; expected {PANELS}")
        panels[key] = faces
    if set(panels) != set(PANELS):
        raise ValueError(f"{path.name}: expected four separate panels, got {sorted(panels)}")
    if not 1000 < np.median(vertices[:, 2]) < 1600:
        raise ValueError(f"{path.name}: expected MD's millimetre OBJ with Y up")
    if not np.all(np.isfinite(vertices)) or not np.all(np.isfinite(uv)):
        raise ValueError(f"{path.name}: nonfinite coordinates")
    return vertices, uv, panels


def along(points):
    return np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]


def interpolate(points, distances, at):
    return np.stack([np.interp(at, distances, axis) for axis in points.T], axis=-1)


def nearest_segments(points, path):
    starts = path[:-1]
    delta = np.diff(path, axis=0)
    diff = points[:, None, :] - starts
    length2 = (delta * delta).sum(axis=1)
    fractions = ((diff * delta).sum(axis=-1) / np.maximum(length2, 1e-12)).clip(0, 1)
    errors = np.linalg.norm(diff - fractions[..., None] * delta, axis=-1)
    closest = errors.argmin(axis=1)
    row = np.arange(len(points))
    return errors[row, closest], closest + fractions[row, closest]


def distances_to_segments(points, path):
    return nearest_segments(points, path)[0]


def boundary(faces):
    # Use UV topology so vertex welding between sewn panels cannot erase the material boundary.
    positions = {}
    for face in faces:
        for v, uv in face:
            if uv in positions and positions[uv] != v:
                raise ValueError("One UV index has multiple 3D positions; cannot track the edge")
            positions[uv] = v
    uv_faces = [[uv for _, uv in face] for face in faces]
    edge_use = Counter(tuple(sorted((a, b))) for f in uv_faces for a, b in zip(f, f[1:] + f[:1]))
    degree = Counter(i for edge, n in edge_use.items() if n == 1 for i in edge)
    if not degree or set(degree.values()) != {2} or max(edge_use.values()) > 2:
        raise ValueError("Expected one manifold UV boundary per panel")
    ring = patternlib.boundary_loop(uv_faces)
    if len(ring) != len(degree):
        raise ValueError("Expected one UV island per panel")
    return np.array(ring), np.array([positions[i] for i in ring])


def recover_edges(vertices, uvs, faces, target, order):
    """Register the exported UV outline to the draft. Never label edges by where the cloth happens to sit."""
    ui, vi = boundary(faces)
    uv, xyz = uvs[ui], vertices[vi]
    draft = np.vstack([target[name][:-1] for name in order] + [target[order[0]][:1]])
    span = np.ptp(uv, axis=0)
    if np.any(span <= 0):
        raise ValueError("MD UVs are degenerate")
    candidates = []
    for flip_u, flip_v in ((False, False), (True, False), (False, True), (True, True)):
        flip = np.array([flip_u, flip_v])
        scale = np.where(flip, -1, 1) * np.ptp(draft, axis=0) / span
        origin = np.where(flip, draft.max(axis=0), draft.min(axis=0)) - uv.min(axis=0) * scale
        q = uv * scale + origin
        closed_q = np.vstack([q, q[:1]])
        error = max(distances_to_segments(q, draft).max(), distances_to_segments(draft, closed_q).max())
        candidates.append((error, q, (scale, origin)))
    ranked = sorted(candidates, key=lambda entry: entry[0])
    error, flat, transform = ranked[0]
    if ranked[1][0] - error < 0.5:
        raise ValueError(f"Ambiguous MD UV registration or mismatch with the snapshot draft ({error:.2f} mm)")
    corners = np.array([target[name][0] for name in order])
    distance, stations = nearest_segments(corners, np.vstack([flat, flat[:1]]))
    stations %= len(flat)
    if min(np.diff(np.sort(stations))) < 1e-6 or distance.max() > UV_FIT_LIMIT:
        raise ValueError("Could not distinguish every draft corner on the MD UV boundary")
    forward = (np.roll(stations, -1) - stations) % len(flat)
    if not np.isclose(forward.sum(), len(flat)):
        stations = (len(flat) - 1 - stations) % len(flat)
        flat, xyz = flat[::-1], xyz[::-1]
        forward = (np.roll(stations, -1) - stations) % len(flat)
        if not np.isclose(forward.sum(), len(flat)):
            raise ValueError("Draft corners and MD UV perimeter have different orders")
    edges, edge_errors = {}, {}
    closed_flat = np.vstack([flat, flat[:1]])
    closed_xyz = np.vstack([xyz, xyz[:1]])
    index = np.arange(len(closed_flat))
    for name, start, count in zip(order, stations, forward):
        stop = start + count
        interior = np.arange(np.floor(start + 1e-7) + 1, np.ceil(stop - 1e-7))
        rows = np.r_[start, interior, stop] % len(flat)
        uv_edge = interpolate(closed_flat, index, rows)
        edges[name] = (interpolate(closed_xyz, index, rows), uv_edge)
        deviation = max(distances_to_segments(uv_edge, target[name]).max(), distances_to_segments(target[name], uv_edge).max())
        edge_errors[name] = float(deviation)
        # The draft's traced centre-back and narrow darts can change shape but retained endpoints still identify the seams.
        if deviation > UV_FIT_LIMIT and name not in {"cb", "dart_a", "dart_b"}:
            raise ValueError(f"UV registration lost edge {name!r} ({deviation:.2f} mm)")
    return edges, dict(whole_outline=float(error), edges=edge_errors), transform


def sample(path, step=EDGE_STEP):
    stations = along(path)
    return interpolate(path, stations, np.linspace(0, stations[-1], int(np.ceil(stations[-1] / step)) + 1))


def stats(values, points):
    values = np.asarray(values)
    if not len(values):
        return None
    points = np.asarray(points)
    return dict(count=len(values), min_mm=float(values.min()), max_mm=float(values.max()),
                p05_mm=float(np.percentile(values, 5)), p50_mm=float(np.percentile(values, 50)),
                p95_mm=float(np.percentile(values, 95)), max_xyz_mm=points[values.argmax()].tolist(),
                min_xyz_mm=points[values.argmin()].tolist())


def shirt_gap(path, shirt):
    p = sample(path)
    signed = []
    ambiguous = 0
    for point in p:
        nearest, normal, _, distance = shirt.find_nearest(point)
        orientation = (point - np.asarray(nearest)) @ np.asarray(normal)
        ambiguous += abs(orientation) < 0.1 * distance and distance > COORD_TOLERANCE
        signed.append(np.copysign(distance, orientation))
    crossings = 0
    for a, b in zip(path[:-1], path[1:]):
        delta = b - a
        length = float(np.linalg.norm(delta))
        if length > 2 * COORD_TOLERANCE:
            _, normal, _, distance = shirt.ray_cast(a, delta / length, length)
            if distance is not None and COORD_TOLERANCE < distance < length - COORD_TOLERANCE:
                crossings += abs(np.asarray(normal) @ delta) > COORD_TOLERANCE
    report = stats(signed, p)
    report.update(ambiguous_samples=int(ambiguous), crossing_segments=int(crossings),
                  penetrating_samples=int((np.asarray(signed) < -COORD_TOLERANCE).sum()),
                  passes=bool(not ambiguous and not crossings and report["min_mm"] >= -COORD_TOLERANCE and report["max_mm"] <= 1.5))
    return report


def armhole_fit(path, ellipse):
    centre = np.asarray(ellipse["centre_yz"]) * 1000
    major = np.asarray(ellipse["axis_yz"])
    minor = np.array([major[1], -major[0]])
    t = np.linspace(0, 2 * np.pi, 2049)
    ideal = centre + (1000 * ellipse["a"] * np.cos(t))[:, None] * major + (1000 * ellipse["b"] * np.sin(t))[:, None] * minor
    p = sample(path)
    errors = distances_to_segments(p[:, 1:], ideal)
    report = stats(errors, p)
    report["passes"] = bool(errors.max() <= 3.0)
    return report


def fit_armhole_ellipse(paths):
    p = np.vstack([sample(path, 2.0) for path in paths])
    yz = p[:, 1:]
    origin = yz.mean(axis=0)
    scale = float(np.max(np.std(yz, axis=0)))
    y, z = ((yz - origin) / scale).T
    coefficients = np.linalg.lstsq(np.column_stack([y * y, y * z, z * z, y, z]), np.ones(len(y)), rcond=None)[0]
    a, b, c, d, e = coefficients
    matrix = np.array([[a, b / 2], [b / 2, c]])
    strengths, axes = np.linalg.eigh(matrix)
    if np.any(strengths <= 0):
        return dict(passes=False, reason="The joined side profile yielded no elliptic quadratic fit")
    centre = np.linalg.solve(matrix, [-d / 2, -e / 2])
    radii = np.sqrt((1.0 + centre @ matrix @ centre) / strengths) * scale
    axis = axes[:, 0] * (1 if axes[1, 0] >= 0 else -1)
    fitted = dict(centre_yz=((centre * scale + origin) / 1000).tolist(), axis_yz=axis.tolist(),
                  a=float(radii[0] / 1000), b=float(radii[1] / 1000))
    each = [armhole_fit(path, fitted) for path in paths]
    worst = max(each, key=lambda report: report["max_mm"])
    return dict(centre_yz_mm=(centre * scale + origin).tolist(), radii_mm=radii.tolist(), axis_yz=axis.tolist(),
                max_mm=worst["max_mm"], max_xyz_mm=worst["max_xyz_mm"], passes=bool(worst["max_mm"] <= 3.0))


def armhole_concavity(paths):
    front, back = (p if p[0, 2] <= p[-1, 2] else p[::-1] for p in paths)
    p = np.vstack([sample(front), sample(back)])
    hull = patternlib.hull(np.vstack([front[:, 1:], back[:, 1:]]))
    depths = distances_to_segments(p[:, 1:], np.vstack([hull, hull[:1]]))
    report = stats(depths, p)
    report["passes"] = bool(depths.max() <= 3.0)
    return report


def armhole_stretch(path, uv):
    rest, drape = along(uv), along(path)
    # A 20 mm rolling material span is less sensitive to microscopic tracer corners than individual edges.
    window = 20.0
    if rest[-1] < window:
        raise ValueError("The recovered armhole is shorter than one 20 mm material span")
    start = np.linspace(0, rest[-1] - window, int(np.ceil(rest[-1] - window)) + 1)
    local_extension = np.interp(start + window, rest, drape) - np.interp(start, rest, drape) - window
    i = int(local_extension.argmax())
    total = drape[-1] - rest[-1]
    return dict(rest_mm=float(rest[-1]), drape_mm=float(drape[-1]), extension_mm=float(total),
                extension_pct=float(100 * total / rest[-1]), largest_20mm_extension_mm=float(local_extension[i]),
                largest_20mm_extension_xyz_mm=interpolate(path, rest, start[i] + window / 2).tolist(),
                passes=bool(total <= COORD_TOLERANCE and local_extension[i] <= COORD_TOLERANCE))


def intersections(path, axis, value):
    heights = path @ axis
    result = []
    for p, q, h, k in zip(path[:-1], path[1:], heights[:-1], heights[1:]):
        if h == value:
            result.append(p)
        if (h < value < k) or (k < value < h):
            result.append(p + (q - p) * ((value - h) / (k - h)))
    if heights[-1] == value:
        result.append(path[-1])
    return result


def seam_alignment(a, b):
    if np.linalg.norm(a[0] - b[0]) + np.linalg.norm(a[-1] - b[-1]) > np.linalg.norm(a[0] - b[-1]) + np.linalg.norm(a[-1] - b[0]):
        b = b[::-1]
    gap = max(distances_to_segments(sample(a), b).max(), distances_to_segments(sample(b), a).max())
    return float(gap)


def world_at_uv(vertices, uv, faces, point):
    def cross2(a, b):
        return a[0] * b[1] - a[1] * b[0]

    for face in faces:
        for i in range(1, len(face) - 1):
            indices, ui = np.asarray([face[0], face[i], face[i + 1]]).T
            a, b, c = uv[ui]
            area = cross2(b - a, c - a)
            if abs(area) < 1e-12:
                continue
            w_b = cross2(point - a, c - a) / area
            w_c = cross2(b - a, point - a) / area
            weights = np.array([1 - w_b - w_c, w_b, w_c])
            if np.all(weights >= -1e-6):
                return weights @ vertices[indices]
    return None


def button_fit(vertices, uv, panels, transforms, spec):
    report = []
    for button in spec["lap"]["buttons"]:
        points = {}
        for hand, name in (("left", "front_l"), ("right", "front_r")):
            scale, origin = transforms[name]
            draft_uv = np.asarray(button[hand]) - [spec["board"][name], 0]
            points[hand] = world_at_uv(vertices, uv, panels[name], (draft_uv - origin) / scale)
        a, b = points.values()
        row = dict(target_z_mm=button["z"] * 1000, gap_mm=None, left_over_right_mm=None, passes=False)
        if a is not None and b is not None:
            row.update(gap_mm=float(np.linalg.norm(a - b)), left_over_right_mm=float(a[1] - b[1]))
            row["passes"] = row["gap_mm"] <= SEAM_JOIN_LIMIT and row["left_over_right_mm"] >= -COORD_TOLERANCE
        report.append(row)
    return report


def section_arc(triangles, normal, station, ends):
    heights = triangles @ normal - station
    crosses = (heights.min(axis=1) <= 0) & (heights.max(axis=1) > 0)
    neighbours = {}
    for triangle, h in zip(triangles[crosses], heights[crosses]):
        cuts = []
        for i, j in ((0, 1), (1, 2), (2, 0)):
            if (h[i] > 0) != (h[j] > 0):
                cut = triangle[i] + (triangle[j] - triangle[i]) * h[i] / (h[i] - h[j])
                cuts.append(tuple(np.round(cut, 5)))
        if len(cuts) == 2 and cuts[0] != cuts[1]:
            a, b = cuts
            length = float(np.linalg.norm(np.subtract(a, b)))
            neighbours.setdefault(a, {})[b] = length
            neighbours.setdefault(b, {})[a] = length
    if not neighbours:
        return None
    points = np.array(list(neighbours))
    distances = np.linalg.norm(np.asarray(ends)[:, None, :] - points, axis=2)
    if distances.min(axis=1).max() > 0.05:
        return None
    start, goal = (tuple(points[i]) for i in distances.argmin(axis=1))
    pending = [(0.0, start)]
    visited = set()
    while pending:
        length, point = heapq.heappop(pending)
        if point == goal:
            return length
        if point not in visited:
            visited.add(point)
            for next_point, span in neighbours[point].items():
                if next_point not in visited:
                    heapq.heappush(pending, (length + span, next_point))
    return None


def strap_width(front, back, front_triangles, back_triangles):
    a = front["shoulder"][0]
    d = a[-1] - a[0]
    normal = np.array([-d[1] / d[0], 1.0, 0.0])
    normal /= np.linalg.norm(normal)
    seam = (a[0] + a[-1]) / 2 @ normal
    reference = dict(arc_mm=float(along(a)[-1]), chord_mm=float(np.linalg.norm(d)))
    sections = []
    for offset in (10, 20, 30):
        row = dict(offset_mm=offset)
        for label, section, triangles, sign in (("front", front, front_triangles, 1), ("back", back, back_triangles, -1)):
            plane = seam + sign * offset
            cuts = []
            for edge in ("neck", "armhole"):
                path = section[edge][0]
                endpoints = np.stack([path[0], path[-1]])
                distance = np.linalg.norm(endpoints[:, None, :] - a[[0, -1]], axis=2).min(axis=1)
                # Follow the edge from the shoulder into this panel. The return of the armhole at the side seam
                # can cross the same plane lower on the body, outside the strap itself.
                if distance[1] < distance[0]:
                    path = path[::-1]
                hits = intersections(path, normal, plane)
                cuts.append(hits[0] if hits else None)
            has_cuts = all(point is not None for point in cuts)
            row[label + "_mm"] = float(np.linalg.norm(cuts[0] - cuts[1])) if has_cuts else None
            row[label + "_arc_mm"] = section_arc(triangles, normal, plane, cuts) if has_cuts else None
        f, b = row["front_mm"], row["back_mm"]
        row["passes"] = f is not None and b is not None and f >= b - COORD_TOLERANCE
        for metric, value in (("arc", row["front_arc_mm"]), ("chord", f)):
            delta = None if value is None else value - reference[metric + "_mm"]
            row[f"front_minus_seam_{metric}_mm"] = delta
            row[f"front_no_narrower_than_seam_{metric}"] = delta is not None and delta >= -COORD_TOLERANCE
        sections.append(row)
    return reference, sections


def triangles_of(vertices, faces):
    indices = [[face[0][0], face[i][0], face[i + 1][0]] for face in faces for i in range(1, len(face) - 1)]
    return vertices[np.asarray(indices)]


def station(value, target):
    if value is None:
        return dict(measured_mm=None, target_mm=target, delta_mm=None, passes=False)
    return dict(measured_mm=float(value), target_mm=target, delta_mm=float(value - target), passes=bool(abs(value - target) <= 5))


def chest_clearance(vertices, panels, avatar_vertices, shirt_faces, torso_faces, zmin, zmax):
    """Front orthographic samples of the visible upper chest and the shirt's cross-section tape line."""
    cloth_faces = [[v for v, _ in face] for name in ("front_l", "front_r") for face in panels[name]]
    front = BVHTree.FromPolygons(vertices.tolist(), cloth_faces)
    shirt = BVHTree.FromPolygons(avatar_vertices.tolist(), shirt_faces.tolist(), all_triangles=True)
    points, raw, nearest_gaps, tape, tape_normal_gaps, bridged, tape_points = [], [], [], [], [], [], []
    missing_shirt = missing_tape = ambiguous_nearest = 0
    for z in np.arange(zmin + 1, zmax, 2):
        hull = patternlib.hull(patternlib.slice_points(avatar_vertices, torso_faces, z))
        if len(hull):
            hull = np.vstack([hull, hull[:1]])
        for x in np.arange(-211, 212, 2):
            p, _, _, _ = front.ray_cast((x, 400, z), (0, -1, 0), 400)
            if p is None:
                continue
            surface, _, _, _ = shirt.ray_cast((x, 400, z), (0, -1, 0), 400)
            if surface is None:
                missing_shirt += 1
                continue
            points.append(tuple(p))
            raw.append(p.y - surface.y)
            nearest, normal, _, distance = shirt.find_nearest(p)
            sense = (np.asarray(p) - np.asarray(nearest)) @ np.asarray(normal)
            nearest_gaps.append(float(np.copysign(distance, sense)))
            ambiguous_nearest += abs(sense) < 0.1 * distance and distance > COORD_TOLERANCE
            hits = intersections(hull, np.array([1, 0]), x) if len(hull) else []
            if not hits:
                missing_tape += 1
                continue
            y_tape = max(q[1] for q in hits)
            tape_points.append(tuple(p))
            tape.append(p.y - y_tape)
            xy = np.array([p.x, p.y])
            edge = np.diff(hull, axis=0)
            rel = xy - hull[:-1]
            inside = np.all(edge[:, 0] * rel[:, 1] - edge[:, 1] * rel[:, 0] >= 0)
            distance = distances_to_segments(xy[None, :], hull)[0]
            tape_normal_gaps.append(-distance if inside else distance)
            bridged.append(max(0.0, y_tape - surface.y))
    shirt_stats, tape_stats = stats(raw, points), stats(tape, tape_points)
    for report in (shirt_stats, tape_stats):
        if report is not None:
            point = np.asarray(report["max_xyz_mm"])
            nearest, normal, _, distance = shirt.find_nearest(point)
            sense = (point - np.asarray(nearest)) @ np.asarray(normal)
            report["shirt_nearest_at_peak"] = dict(signed_mm=float(np.copysign(distance, sense)), xyz_mm=list(nearest),
                                                   orientation_ambiguous=bool(abs(sense) < 0.1 * distance))
    return dict(shirt=shirt_stats, torso_tape=tape_stats, shirt_nearest=stats(nearest_gaps, points),
                torso_tape_nearest_xy=stats(tape_normal_gaps, tape_points), ambiguous_nearest_shirt_samples=int(ambiguous_nearest),
                hollow_allowance=stats(bridged, tape_points), missing_shirt_samples=missing_shirt,
                missing_torso_tape_samples=missing_tape, x_bounds_mm=[-211, 211], z_bounds_mm=[zmin, zmax])


def measure(drape, start, frame, directory):
    if frame <= 0 or drape.resolve() == start.resolve():
        raise ValueError("Supply a positive simulated frame and its separate frame-zero export")
    design = json.loads((directory / "design.json").read_text(encoding="utf-8"))
    target = json.loads(PACK.read_text(encoding="utf-8"))["stations"]
    initial, initial_uv, initial_panels = read_export(start)
    vertices, uv, panels = read_export(drape)
    if (vertices.shape != initial.shape or uv.shape != initial_uv.shape
            or panels != initial_panels or not np.allclose(uv, initial_uv, atol=1e-7, rtol=0)):
        raise ValueError("Frame-zero and simulated exports must have matching per-panel topology and UVs")
    motion = np.linalg.norm(vertices - initial, axis=1)
    if np.median(motion) <= 0.1:
        raise ValueError("Drape is effectively unchanged from frame zero; placement is not a fit result")

    with np.load(directory / "avatar.npz") as avatar:
        avatar_vertices = avatar["V"] * 1000
        shirt_sel = avatar["part"] == list(avatar["parts"]).index("shirt")
        shirt_faces = avatar["F"][shirt_sel]
        torso_faces = avatar["F"][shirt_sel & ~avatar["arm"]]
    shirt = BVHTree.FromPolygons(avatar_vertices.tolist(), shirt_faces.tolist(), all_triangles=True)

    edges, registration, transforms, fit, construction = {}, {}, {}, {}, {}
    for name in PANELS:
        draft = {edge: np.asarray(path) for edge, path in design["pieces"][name].items()}
        try:
            edges[name], registration[name], transforms[name] = recover_edges(vertices, uv, panels[name], draft, design["order"][name])
        except ValueError as err:
            raise ValueError(f"{name}: {err}") from err
        arm, arm_uv = edges[name]["armhole"]
        shoulder = edges[name]["shoulder"][0]
        neck = edges[name]["neck"][0]
        length = along(shoulder)[-1]
        fit[name] = dict(armhole_ellipse=armhole_fit(arm, design["armhole"]), armhole_stretch=armhole_stretch(arm, arm_uv),
                         armhole_shirt=shirt_gap(arm, shirt), neck_shirt=shirt_gap(neck, shirt),
                         shoulder=dict(length_mm=float(length), chord_mm=float(np.linalg.norm(shoulder[-1] - shoulder[0])),
                                       passes=bool(length >= 90)))
        if name.startswith("front"):
            crossings = intersections(neck, np.array([1, 0, 0]), 0.0)
            cutaway, hem = (edges[name][edge][0] for edge in ("cutaway", "hem_a"))
            corner = min((cutaway[0], cutaway[-1]), key=lambda point: min(np.linalg.norm(point - hem[0]), np.linalg.norm(point - hem[-1])))
            fit[name]["v_centre_plane"] = station(crossings[0][2] if len(crossings) == 1 else None, target["waistcoat_v_point"] * 10)
            fit[name]["tip"] = station(corner[2], target["waistcoat_points"] * 10)
        else:
            hem = edges[name]["hem_a"][0]
            target_hem = target["waistcoat_back_hem"] * 10
            fit[name]["central_back_hem"] = dict(minimum=station(hem[:, 2].min(), target_hem), maximum=station(hem[:, 2].max(), target_hem))
        construction[f"dart_{name}"] = seam_alignment(edges[name]["dart_a"][0], edges[name]["dart_b"][0])

    for side in "lr":
        f, b = f"front_{side}", f"back_{side}"
        front, back = edges[f], edges[b]
        arm_paths = (front["armhole"][0], back["armhole"][0])
        seam_reference, strap_sections = strap_width(front, back, triangles_of(vertices, panels[f]), triangles_of(vertices, panels[b]))
        fit[side] = dict(armhole_fitted_ellipse=fit_armhole_ellipse(arm_paths), armhole_concavity=armhole_concavity(arm_paths),
                         shoulder_seam_reference=seam_reference, shoulder_strap_sections=strap_sections)
        for seam in ("shoulder", "side"):
            construction[f"{seam}_{side}"] = seam_alignment(front[seam][0], back[seam][0])
    construction["centre_back"] = seam_alignment(edges["back_l"]["cb"][0], edges["back_r"]["cb"][0])

    body = json.loads((directory / "body.json").read_text(encoding="utf-8"))
    shoulder_z = 500 * (body["bones"]["Shoulder_L"][2] + body["bones"]["Shoulder_R"][2])
    chest = chest_clearance(vertices, panels, avatar_vertices, shirt_faces, torso_faces,
                            zmin=1000 * design["z_chest"], zmax=shoulder_z)
    closure = directory / "seams.json"
    buttons = button_fit(vertices, uv, panels, transforms, json.loads(closure.read_text(encoding="utf-8"))) if closure.is_file() else None
    evidence = dict(seam_gaps_mm=construction, seam_gaps_within_3_mm=all(gap <= SEAM_JOIN_LIMIT for gap in construction.values()),
                    button_pairs=buttons)
    return dict(drape=str(drape.resolve()), start=str(start.resolve()), frame=frame, snapshot=str(directory.resolve()),
                frame_motion=stats(motion, vertices), uv_outline_fit_error_mm=registration,
                seam_evidence=evidence, fit=fit, visible_upper_chest=chest, limitations=[
                    "For an actual MD simulation, run against the paired frame-zero and positive-frame exports from the same sewing run. Geometry alone cannot authenticate how an OBJ was made or prove closure, solver convergence or in-game fit.",
                    "The fixed ellipse tests the armhole's location and shape in side projection. The fitted ellipse uses a least-squares quadratic through the two sampled side-profile edges with free centre, radii and tilt. Both scores use orthogonal distance to the ellipse perimeter in the side plane. Concavity checks insets from the combined silhouette's convex hull. Stretch compares rolling 20 mm spans and the entire edge against the registered flat UV boundary. UV registration and tracing affect small differences.",
                    "Shirt distance is nearest triangle distance signed by oriented face normal, sampled every 0.25 mm along the edge. The original edge segments are also ray-tested for transverse hits. A nearly tangential nearest triangle is ambiguous. Open shirt boundaries limit sign certainty.",
                    "Strap widths follow the cloth in vertical planes 10, 20 and 30 mm ahead of and behind the seam. The arc is measured along the connected mesh section and compared with actual shoulder seam arclength. Chords compare straight 3D distances between each pair of endpoints. The older front-to-back width check uses paired chords. Intersections are taken from the shoulder ends of the neck and armhole curves.",
                    "The V height is measured where each physical neckline crosses the body's centre plane. The central back hem uses the level hem run from centre back to the first dart leg. The side sweep is outside that height test.",
                    "If seams.json exists, each button check maps the centre of both flat marks to the two draped panels. Local +Y separation shows whether the left is over the right at that spot only.",
                    "Chest stats use a 2 mm orthographic front grid from the chest line to the shoulder joint, omitting the higher neck. Both +Y and signed nearest distances are measured for the shirt and its sleeve-excluded cross-section convex hull. The hull's nearest distance is horizontal at each sample height. Missing bare-shirt or tape samples and ambiguous nearest signs are counted. No chest-area pass threshold is supplied.",
                ])


def main(argv=None):
    if argv is None:
        argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("drape", type=Path)
    parser.add_argument("--start", type=Path, required=True)
    parser.add_argument("--frame", type=int, required=True)
    parser.add_argument("--directory", type=Path, default=DATA)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    report = measure(args.drape, args.start, args.frame, args.directory)
    output = args.output or args.directory / f"{args.drape.stem}-fit.json"
    output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(f"Measured frame {args.frame}: {output}")


if __name__ == "__main__":
    main()
