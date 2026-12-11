"""Tailor the passed Pop Princess Modest skirt on its original HUM_F rig.

    tools/bin/blender.cmd --background reference/game/workbench/pop-princess.blend ^
      --python-exit-code 1 --python tools/fit_tangerine_tide_skirt.py -- [--save]
          [--output <new.blend>] [--retarget-weights]

The skirt's donor rings, seam, turned edges, lining, weights and UVs carry over.
This pass fits the panel and waistband, and models the pressed lip of a closed
side seam. The retained UVs are donor coordinates for the fitting workbench.
"""

import argparse
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / ".claude/skills/bg3-outfit-blender/scripts")]
import meshlib as ml
import pop_princess_lib as pp
import skinlib as sl

DONOR = "PP_SkirtCovered"
FIT = "TT_Skirt"
BODY = "HUM_F_NKD_Body_A_Mesh"
WORKBENCH = ROOT / "reference/game/workbench/tangerine-tide.blend"
REPORT = ROOT / "projects/tangerine-tide-clothes/review/skirt-fit.json"
REGIONS = {70: "waistband", 71: "pleated shell", 72: "lining", 73: "turned edges", 74: "closed side seam"}
ATTR = "PP_Region"
TOP, SEAM, HEM = 1.205, 1.178, .845
BELT_BOTTOM, BELT_TOP = 1.170, 1.208
ZIP_END = 1.025
WIDTH_RATIO = 1.90
COLUMNS, DONOR_FOLDS, BAND_ROWS, PANEL_ROWS = 96, 32, 6, 24
OUTER_COLUMNS = COLUMNS + DONOR_FOLDS
BAND_END = BAND_ROWS * COLUMNS
OUTER_END = BAND_END + PANEL_ROWS * OUTER_COLUMNS
FOLD_COLUMN = np.arange(OUTER_COLUMNS)
RETURNS = FOLD_COLUMN % 4 == 3
AZIMUTH_COLUMN = FOLD_COLUMN - FOLD_COLUMN // 4
AZIMUTH_COLUMN %= COLUMNS
ANGLE = math.pi / 2 + np.arange(COLUMNS) * 2 * math.pi / COLUMNS
SIDE = 3 * COLUMNS // 4  # +x, the wearer's left
CENTER = np.array([0.0, pp.AXIS_Y])
RAY = np.column_stack((np.cos(ANGLE), np.sin(ANGLE)))


def points(obj):
    return np.array([tuple(obj.matrix_world @ v.co) for v in obj.data.vertices])


def polar(rings):
    return np.linalg.norm(rings[..., :2] - CENTER, axis=-1)


def ring(radius, height, angles=ANGLE):
    return np.column_stack((CENTER + radius[:, None] * np.column_stack((np.cos(angles), np.sin(angles))),
                            np.broadcast_to(height, radius.shape)))


def stats(values):
    return {k: round(float(v), 3) for k, v in zip(("min", "median", "max"),
                                                  (min(values), np.median(values), max(values)))}


def hull_radius(z, ease=0.0):
    hull = pp._hull(pp.slice_skin(z))
    previous, following = np.roll(hull, 1, axis=0), np.roll(hull, -1, axis=0)
    incoming, outgoing = hull - previous, following - hull
    normal = lambda e: e[:, [1, 0]] * [1, -1] / np.linalg.norm(e, axis=1)[:, None]
    a, b = normal(incoming), normal(outgoing)
    if ease:
        hull += ease * (a + b) / (1 + np.einsum("ij,ij->i", a, b))[:, None]
    return pp._polar(hull, CENTER, ANGLE)


def outer_envelope(heights, root_radii):
    """Straighten the inherited panel path across hollows down each column."""
    held = []
    for column in root_radii.T:
        hull = []
        for k, z in enumerate(heights):
            while len(hull) >= 2:
                i, j = hull[-2:]
                if (column[j] - column[i]) * (heights[j] - z) > (column[k] - column[j]) * (heights[i] - heights[j]):
                    break
                hull.pop()
            hull.append(k)
        held.append(np.interp(heights[::-1], heights[hull][::-1], column[hull][::-1])[::-1])
    return np.array(held).T


def fit_points(original):
    band, panel, lining = np.split(original, [BAND_END, OUTER_END])
    band = band.reshape(BAND_ROWS, COLUMNS, 3)
    panel = panel.reshape(PANEL_ROWS, OUTER_COLUMNS, 3)
    lining = lining.reshape(BAND_ROWS + PANEL_ROWS, COLUMNS, 3)
    if not np.allclose(band[:, 0, 2], [1.155, 1.14825, 1.1415, 1.13475, 1.128, 1.124]):
        raise ValueError("PP_SkirtCovered has unexpected donor band rows")
    if not np.allclose(panel[-1, :, 2], .88) or not np.allclose(lining[-1, :, 2], .883):
        raise ValueError("PP_SkirtCovered has unexpected hem rows")
    if not np.allclose(panel[-1, :, :2] - CENTER, polar(panel[-1])[:, None] * RAY[AZIMUTH_COLUMN]):
        raise ValueError("PP_SkirtCovered has unexpected crease columns")

    band_z = np.interp(band[:, 0, 2], [band[-1, 0, 2], band[0, 0, 2]], [SEAM, TOP])
    panel_z = np.interp(panel[:, 0, 2], [panel[-1, 0, 2], band[-1, 0, 2]], [HEM, SEAM])
    lining_z = np.r_[band_z, panel_z]
    lining_z[0] -= .003
    lining_z[-1] += .003
    depth_fraction = (SEAM - panel_z) / (SEAM - HEM)
    old_panel_r = polar(panel)
    old_lining_r = polar(lining)
    old_crease = old_panel_r[:, RETURNS] - np.roll(old_panel_r, -1, axis=1)[:, RETURNS]
    donor_fold_depth = np.median(old_crease, axis=1)

    # Fit the original band to the body tape line with a 6 mm outer ease. The
    # exact section is expanded outwards, so the back is given room to bridge.
    band_radius = np.array([hull_radius(z, .006) for z in band_z])
    seam_adjustment = band_radius[-1] - polar(band[-1])
    band_width = np.ptp(ring(band_radius[-1], SEAM)[:, 0])

    # Start from the donor's inner drape ring and original radial cloth depth.
    # Redistribute flare from the higher closure to the wider hem, then raise
    # the inherited drape wherever the torso's convex section needs more ease.
    roots = old_lining_r[BAND_ROWS:] + .003 + seam_adjustment * (1 - depth_fraction[:, None])
    donor_hem_width = np.ptp(panel[-1, :, 0])
    hem_flare = (band_width * WIDTH_RATIO - donor_hem_width) / 2
    roots += depth_fraction[:, None] * hem_flare * (.53 + .47 * RAY[:, 0] ** 2)
    roots = np.maximum(roots, np.array([hull_radius(z, .006) for z in panel_z]))
    roots = outer_envelope(np.r_[SEAM, panel_z], np.vstack((band_radius[-1], roots)))[1:]

    # Keep each second knife return. Give the obsolete pair a small angular
    # span so it becomes part of the broad face without zero-area geometry.
    along = AZIMUTH_COLUMN.astype(float)
    retained = (AZIMUTH_COLUMN % 6 == 0) & RETURNS
    obsolete = (AZIMUTH_COLUMN % 6 == 3)
    along[obsolete] += np.where(RETURNS[obsolete], -.18, .18)
    along[retained] -= .06  # a narrow real bevel for the turned lip
    panel_angles = math.pi / 2 + along * (2 * math.pi / COLUMNS)
    face_fraction = (along % 6) / 6
    face_fraction[retained] = 1.0
    # Stronger release directly below the belt, then the donor's depth ramp.
    fold_depth = np.maximum(1.15 * donor_fold_depth, .0055 * pp.ss(SEAM, SEAM - .04, panel_z))
    panel_radius = np.array([np.interp(along, np.arange(COLUMNS), r, period=COLUMNS) for r in roots])
    panel_radius += fold_depth[:, None] * face_fraction

    # The closed seam represents the upper panel's pressed lip over its fly.
    # The backed roll tapers into the existing knife return at the bottom stop.
    def lap(columns, heights):
        from_seam = (columns - SIDE + COLUMNS / 2) % COLUMNS - COLUMNS / 2
        flank = pp.ss(1.05, 0.0, np.abs(from_seam))
        return .00165 * pp.ss(ZIP_END, ZIP_END + .028, heights)[:, None] * flank

    band_radius += lap(np.arange(COLUMNS), band_z)
    panel_radius += lap(along, panel_z)
    new_band = np.array([ring(r, z) for r, z in zip(band_radius, band_z)])
    new_panel = np.array([ring(r, z, panel_angles) for r, z in zip(panel_radius, panel_z)])
    lining_radius = np.vstack((band_radius - .003, roots - .003))
    lining_radius[0] -= .0008
    lining_radius[-1] -= .0004
    new_lining = np.array([ring(r, z) for r, z in zip(lining_radius, lining_z)])
    return (np.concatenate((new_band.reshape(-1, 3), new_panel.reshape(-1, 3), new_lining.reshape(-1, 3))),
            dict(donor_fold_depth_at_hem_mm=round(donor_fold_depth[-1] * 1000, 3),
                 fit_fold_depth_at_hem_mm=round(fold_depth[-1] * 1000, 3)))


def triangulated(obj):
    mesh = obj.data
    mesh.calc_loop_triangles()
    indices = np.array([tuple(t.vertices) for t in mesh.loop_triangles])
    tags = np.array([mesh.attributes[ATTR].data[t.polygon_index].value for t in mesh.loop_triangles])
    return indices, tags


def finish_hem(obj):
    """Refit the facing joins where the old narrow pleat returns were pressed out."""
    mesh = bmesh.new()
    mesh.from_mesh(obj.data)
    mesh.verts.ensure_lookup_table()
    tag_layer = mesh.faces.layers.int[ATTR]
    uv_layer = mesh.loops.layers.uv.active
    for column in range(3, COLUMNS, 6):
        crease = column + column // 3 - 1
        outer = [mesh.verts[OUTER_END - OUTER_COLUMNS + i] for i in range(crease - 1, crease + 2)]
        inner = [mesh.verts[OUTER_END + (BAND_ROWS + PANEL_ROWS - 1) * COLUMNS + i]
                 for i in (column - 1, column)]
        peak = outer[1]
        wedge, = [f for f in peak.link_faces if f[tag_layer] == 73]
        strip, = [f for f in inner[0].link_faces if f[tag_layer] == 73 and outer[2] in f.verts]
        uv = {loop.vert: loop[uv_layer].uv.copy() for face in (strip, wedge) for loop in face.loops}
        mesh.faces.remove(wedge)
        mesh.faces.remove(strip)
        for corners in ((outer[0], inner[0], inner[1], peak), (peak, inner[1], outer[2])):
            face = mesh.faces.new(corners)
            face[tag_layer] = 73
            face.smooth = True
            for loop in face.loops:
                loop[uv_layer].uv = uv[loop.vert]
    for edge in [e for e in mesh.edges if e.is_wire]:
        mesh.edges.remove(edge)
    mesh.to_mesh(obj.data)
    mesh.free()
    obj.data.update()


def section(triangles, z):
    """Intersect the fitted skirt's triangulated shell with a horizontal plane."""
    cuts = []
    for a, b in zip(np.moveaxis(triangles, 1, 0), np.roll(np.moveaxis(triangles, 1, 0), -1, axis=0)):
        crossing = (a[:, 2] <= z) != (b[:, 2] <= z)
        a, b = a[crossing], b[crossing]
        t = (z - a[:, 2]) / (b[:, 2] - a[:, 2])
        cuts.extend(a[:, :2] + t[:, None] * (b[:, :2] - a[:, :2]))
    return np.asarray(cuts)


def waist_guide(fit, fit_points):
    band = fit_points[:BAND_END].reshape(BAND_ROWS, COLUMNS, 3)
    z = band[:, 0, 2]
    radius = polar(band)
    indexes, tags = triangulated(fit)
    shell = fit_points[indexes[np.isin(tags, [70, 71, 74])]]
    guide_heights = np.unique(np.r_[BELT_BOTTOM, z, BELT_TOP])
    guide_radius = []
    for height in guide_heights:
        cut = section(shell, min(height, TOP - .000001))
        guide_radius.append(pp._polar(pp._hull(cut), CENTER, ANGLE) + .002)
    guide_radius = np.array(guide_radius)
    vertices = np.vstack([ring(r + thickness, height) for thickness in (0, .003)
                          for r, height in zip(guide_radius, guide_heights)])
    rows = len(guide_heights)
    layer_size = rows * COLUMNS
    faces = []
    for k in range(rows - 1):
        for i in range(COLUMNS):
            j = (i + 1) % COLUMNS
            a, b = k * COLUMNS + i, k * COLUMNS + j
            c, d = a + COLUMNS, b + COLUMNS
            faces.extend(((a, c, d, b), (a + layer_size, b + layer_size, d + layer_size, c + layer_size)))
            if k == 0:
                faces.append((a, b, b + layer_size, a + layer_size))
            if k == rows - 2:
                faces.append((c, c + layer_size, d + layer_size, d))
    mesh = bpy.data.meshes.new("TT_BeltFitGuide")
    mesh.from_pydata(vertices.tolist(), [], faces)
    mesh.update()
    guide = bpy.data.objects.new("TT_BeltFitGuide", mesh)
    bpy.context.scene.collection.objects.link(guide)
    guide.display_type = "WIRE"
    guide.hide_render = True
    guide.hide_set(True)
    guide["Purpose"] = "Diagnostic envelope only. Unhide manually to check belt coverage."
    gap = guide_radius[np.searchsorted(guide_heights, z)] - radius
    guides = BVHTree.FromPolygons([Vector(p) for p in vertices], faces)
    skirt = BVHTree.FromPolygons([Vector(p) for p in fit_points], indexes.tolist(), all_triangles=True)
    return {"bounds_z_m": [BELT_BOTTOM, BELT_TOP], "top_of_band_below_guide_top_mm": (BELT_TOP - TOP) * 1000,
            "guide_overlaps_shell_below_band_mm": (SEAM - BELT_BOTTOM) * 1000,
            "band_to_guide_inner_radial_gap_mm": stats(gap.flatten() * 1000),
            "min_top_band_radial_gap_mm": round(float(gap[0].min()) * 1000, 3),
            "guide_skirt_crossing_pairs": len(guides.overlap(skirt))}


def mark_tailoring(obj, coordinates):
    face_attr = obj.data.attributes[ATTR]
    for face in obj.data.polygons:
        if face_attr.data[face.index].value not in (70, 71):
            continue
        mid = coordinates[list(face.vertices)].mean(axis=0)
        if mid[0] > 0 and abs(mid[1] - CENTER[1]) < .010 and mid[2] >= ZIP_END:
            face_attr.data[face.index].value = 74
    # Leave broad faces smooth and sharpen the two folds at each narrow return.
    for edge in obj.data.edges:
        a, b = sorted(edge.vertices)
        if BAND_END <= a < b < OUTER_END:
            ca, cb = (a - BAND_END) % OUTER_COLUMNS, (b - BAND_END) % OUTER_COLUMNS
            if ca == cb and (RETURNS[ca] or RETURNS[ca - 1]) and AZIMUTH_COLUMN[ca] % 6 == 0:
                edge.use_edge_sharp = True


def mark_crease_tips_and_hem(mesh):
    """Keep steep returns and turned hem normals off the broad pleat faces."""
    tags = mesh.attributes[ATTR].data
    linked = defaultdict(set)
    for face in mesh.polygons:
        for edge in face.edge_keys:
            linked[tuple(sorted(edge))].add(tags[face.index].value)
    tips = hem = 0
    for edge in mesh.edges:
        a, b = sorted(edge.vertices)
        if BAND_END - COLUMNS <= a < BAND_END <= b < BAND_END + OUTER_COLUMNS:
            column = b - BAND_END
            if AZIMUTH_COLUMN[column] % 6 == 0 and (RETURNS[column] or RETURNS[column - 1]):
                edge.use_edge_sharp = True
                tips += 1
        if max(mesh.vertices[a].co.z, mesh.vertices[b].co.z) < HEM + .0031:
            regions = linked[a, b]
            if 73 in regions and regions.intersection((71, 72)):
                edge.use_edge_sharp = True
                hem += 1
    mesh.update()
    return tips, hem


def refit_waist_weights(fit, donor):
    """Follow the raised waist's body weights and preserve the donor leg blend."""
    p = points(fit)
    garment_weights = sl.vertex_weights(donor)
    skin_weights = pp.weights_skinned(p[:OUTER_END], sigma=.008, mid_x=.03)
    panel_indices = np.arange(BAND_END, OUTER_END).reshape(PANEL_ROWS, OUTER_COLUMNS)
    panel_roots = panel_indices[:, ~RETURNS].ravel()
    lining_sources = np.r_[np.arange(BAND_END), panel_roots]
    skin_weights = np.concatenate((skin_weights, skin_weights[lining_sources]))
    blend = pp.ss(1.04, 1.17, p[:, 2])
    weights = []
    for original, nearby, share in zip(garment_weights, skin_weights, blend):
        if share == 0:
            weights.append(original)
            continue
        result = {bone: weight * (1 - share) for bone, weight in original.items()}
        for i in np.flatnonzero(nearby):
            bone = pp.NAMES[i]
            result[bone] = result.get(bone, 0) + float(nearby[i] * share)
        weights.append(sl.finish(result, min_w=.004))
    sl.bind(fit, donor.parent, weights)
    return {"method": "Raised waist blended to current HUM_F body weights; lining reads the outer roots.",
            "blend_z_m": [1.04, 1.17], "donor_weight_rows_kept": int(np.sum(blend == 0)),
            "max_influences": max(len(w) for w in weights)}


def loop_length(p):
    return float(np.linalg.norm(p - np.roll(p, 1, axis=0), axis=1).sum())


def measure(obj, coords, skin):
    triangles, tags = triangulated(obj)
    p = [Vector(v) for v in coords]
    t = [tuple(f) for f in triangles]
    sheet = BVHTree.FromPolygons(p, t, all_triangles=True)
    own, _ = ml.crossings({obj.name: (p, t)})
    by_region = Counter(int(tags[a]) for a, _ in sheet.overlap(skin))
    off = ml.skin_offsets(p, skin)
    samples = coords[triangles]
    mid = samples.mean(axis=1)
    mid_off = ml.skin_offsets([Vector(v) for v in mid], skin)
    region_vertices = {k: np.unique(triangles[tags == k]) for k in REGIONS if np.any(tags == k)}
    inner = coords[OUTER_END:].reshape(BAND_ROWS + PANEL_ROWS, COLUMNS, 3)
    panel = coords[BAND_END:OUTER_END].reshape(PANEL_ROWS, OUTER_COLUMNS, 3)
    radius = polar(panel)
    hem = panel[-1]
    band = coords[:BAND_END].reshape(BAND_ROWS, COLUMNS, 3)
    edges = Counter({tuple(sorted(e.vertices)): 0 for e in obj.data.edges})
    for face in obj.data.polygons:
        for edge in face.edge_keys:
            edges[tuple(sorted(edge))] += 1
    area = np.linalg.norm(np.cross(samples[:, 1] - samples[:, 0], samples[:, 2] - samples[:, 0]), axis=1) / 2
    panel_inner = BVHTree.FromPolygons(p, [tuple(f) for f in triangles[tags == 72]], all_triangles=True)
    backing_distance = [panel_inner.find_nearest(v)[3] * 1000 for v in p[:OUTER_END]]
    inner_gap = polar(band) - polar(inner[:BAND_ROWS])
    component_ids = ml.mesh_components([tuple(f.vertices) for f in obj.data.polygons], len(p))
    donor = obj.name == DONOR
    roots = np.arange(0, OUTER_COLUMNS, 4 if donor else 8)
    root_ring = hem[roots, :2]
    root_pitches = np.linalg.norm(root_ring - np.roll(root_ring, 1, axis=0), axis=1) * 1000
    all_shell = np.concatenate((coords[:OUTER_END], mid[np.isin(tags, [70, 71, 74])]))
    # Use actual mesh sections with arms removed to avoid counting the hands
    # as part of the waist's tape line. Test face centers as well as vertices.
    hull_depth = []
    for z in np.unique(np.round(all_shell[:, 2], 3)):
        pz = all_shell[np.round(all_shell[:, 2], 3) == z]
        hull = pp._hull(pp.slice_skin(z))
        edge = np.roll(hull, -1, axis=0) - hull
        cross = edge[:, 0] * (pz[:, 1:2] - hull[:, 1]) - edge[:, 1] * (pz[:, 0:1] - hull[:, 0])
        hull_depth.extend(1000 * np.min(cross / np.linalg.norm(edge, axis=1), axis=1))
    return {"vertices": len(p), "triangles": len(triangles), "connected_components": len(set(component_ids)),
            "edge_face_incidence": dict(Counter(edges.values())),
            "loose_vertices": len(p) - len({i for edge, count in edges.items() if count for i in edge}),
            "triangle_area_min_mm2": round(float(np.min(area)) * 1e6, 6),
            "triangles_below_0_001_mm2": int(np.sum(area < 1e-9)),
            "self_crossing_pairs": own[obj.name],
            "body_crossing_pairs_by_region": {REGIONS[k]: by_region[k] for k in region_vertices},
            "body_signed_clearance_mm": {REGIONS[k]: stats(np.r_[off[v], mid_off[tags == k]]) for k, v in region_vertices.items()},
            "body_hull_depth_mm_positive_inside": stats(hull_depth),
            "samples_more_than_5_mm_inside_body_hull": int(np.sum(np.asarray(hull_depth) > 5)),
            "nearest_lining_mm_for_all_outer_vertices": stats(backing_distance),
            "radial_waistband_lining_gap_mm": stats(inner_gap.flatten() * 1000),
            "hem_z_m": stats(hem[:, 2]),
            "hem_spread_mm": round(float(np.ptp(hem[:, 2])) * 1000, 4),
            "hem_width_mm": round(float(np.ptp(hem[:, 0])) * 1000, 2),
            "hem_front_back_mm": round(float(np.ptp(hem[:, 1])) * 1000, 2),
            "hem_lining_edge_above_outer_mm": stats((inner[-1, :, 2] - hem[0, 2]) * 1000),
            "band_top_z_m": float(band[0, 0, 2]), "band_seam_z_m": float(band[-1, 0, 2]),
            "band_top_circumference_mm": round(loop_length(band[0, :, :2]) * 1000, 2),
            "band_seam_width_mm": round(float(np.ptp(band[-1, :, 0])) * 1000, 2),
            "hem_over_band_seam_width_ratio": round(float(np.ptp(hem[:, 0]) / np.ptp(band[-1, :, 0])), 3),
            "pleats": len(roots), "hem_pleat_root_to_root_chord_mm": stats(root_pitches),
            "hem_perimeter_mm": round(loop_length(hem[:, :2]) * 1000, 2),
            "minimum_outer_signed_clearance_mm": round(float(off[:OUTER_END].min()), 3)}


def setup_output(donor, fit, body, rig, output):
    bpy.context.scene.collection.objects.link(fit)
    for obj in list(bpy.data.objects):
        if obj not in (donor, fit, body, rig, bpy.data.objects["TT_BeltFitGuide"]):
            bpy.data.objects.remove(obj, do_unlink=True)
    for collection in list(bpy.data.collections):
        if donor.name in collection.objects:
            collection.objects.unlink(donor)
        if not collection.objects and not collection.children:
            bpy.data.collections.remove(collection)
    baseline = bpy.data.collections.new("Pop Princess Modest donor baseline")
    bpy.context.scene.collection.children.link(baseline)
    baseline.objects.link(donor)
    donor.hide_render = True
    donor.hide_set(True)
    rig.data.pose_position = "REST"
    rig.hide_set(True)
    body.hide_set(False)
    body.hide_render = False
    body.hide_viewport = False
    fit.hide_set(False)
    fit.hide_render = False
    fit.hide_viewport = False
    bpy.ops.object.select_all(action="DESELECT")
    fit.select_set(True)
    bpy.context.view_layer.objects.active = fit
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(output))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save", action="store_true")
    parser.add_argument("--retarget-weights", action="store_true")
    parser.add_argument("--output", type=Path, default=WORKBENCH)
    parser.add_argument("--report", type=Path, default=REPORT)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    output = args.output.resolve()
    if args.save and output.exists():
        raise FileExistsError(f"Choose a new --output; refusing to overwrite {output}")

    donor, body, rig = (bpy.data.objects[n] for n in (DONOR, BODY, "Armature"))
    original = points(donor)
    coordinates, fold_data = fit_points(original)
    fit = donor.copy()
    fit.data = donor.data.copy()
    fit.name = fit.data.name = FIT
    fit.data.vertices.foreach_set("co", coordinates.astype(np.float32).flatten())
    fit.data.update()
    fit.data.materials.clear()
    fit["Source"] = DONOR + " (Pop Princess Modest)"
    fit["Closure"] = "Closed, concealed left-side zip suggested. The pressed lip follows the upper underfold."
    finish_hem(fit)
    mark_tailoring(fit, coordinates)
    mark_crease_tips_and_hem(fit.data)
    weights = (refit_waist_weights(fit, donor) if args.retarget_weights
               else {"method": "Donor vertex order, groups, weights and armature retained."})
    skin = BVHTree.FromPolygons([Vector(v) for v in pp.BV], pp.BF.tolist(), all_triangles=True)
    indices, tags = triangulated(fit)
    within_zip_hem = section(coordinates[indices[tags == 72]], ZIP_END)
    report = {"fit_body": BODY, "rest_pose": True, "source_image": "projects/tangerine-tide/reference/source/outfit.png",
              "donor_mapping": "tools/export_pop_princess.py / covered / PP_SkirtCovered",
              "reference_read": {"center_front_waist_px_y": 575, "near_top_width_px_at_y590": 221,
                                 "hem_width_px_at_y862": 427, "front_hem_lowest_px_y": 893,
                                 "waist_placement": "Raised from donor towards the reference's fitted waist. The 2D reference supplies a ratio and fold pattern.",
                                 "hem_placement": "Above-knee world plane, inferred from knee-to-belt proportions; front image has perspective."},
              "donor": measure(donor, original, skin), "fit": measure(fit, coordinates, skin),
              "pleat_cut": {"basis": "Retained every second knife return. Back count inferred; user supplied one front view.",
                            **fold_data},
              "belt_guide": waist_guide(fit, coordinates),
              "closure": {"side": "wearer's left, +x, at an existing knife return",
                          "type": "proposed closed concealed side zip behind a pressed cloth lap",
                          "visually_modeled": "Closed raised lip on existing waistband and upper underfold, with integral backing. No slider or open state.",
                          "top_z_m": TOP, "end_z_m": ZIP_END,
                          "vertical_opening_mm": round((TOP - ZIP_END) * 1000),
                          "lining_tape_mm_at_zip_bottom": round(loop_length(pp._hull(within_zip_hem)) * 1000, 2),
                          "maximum_body_hip_tape_mm": round(max(loop_length(pp._hull(pp.slice_skin(z)))
                                                                for z in np.arange(.96, SEAM, .005)) * 1000, 2)},
              "regions": REGIONS,
              "weights": weights}
    report["closure"]["free_edge_budget_mm"] = round(report["fit"]["band_top_circumference_mm"] + 2 * (TOP - ZIP_END) * 1000, 2)
    report["closure"]["flow"] = "Step into the skirt with belt and side zip open, pull it over the hips, close the side zip, then fasten the belt."
    if args.save:
        setup_output(donor, fit, body, rig, output)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("WROTE", args.report)


if __name__ == "__main__":
    main()
