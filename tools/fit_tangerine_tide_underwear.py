"""Fit the lower half of Larian's Human Female Underwear under the Tangerine Tide skirt.

From the fitted skirt workbench:
  tools/bin/blender.cmd --background reference/game/workbench/tangerine-tide.blend
    --python-exit-code 1 --python tools/fit_tangerine_tide_underwear.py -- --save

The lower cloth, rolled edges, lacing, eyelets, UVs and skinning come from the
donor. Tailoring lowers the waist and fits the cloth between the body and the
skirt. A thin facing behind the lace-up fly covers the openings.
"""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml
import skinlib as sl

SOURCE_NAME = "HUM_F_CLT_Humans_Underwear_A"
SOURCE = ROOT / f"reference/game/vanilla/underwear/{SOURCE_NAME}.gltf"
WORKBENCH = ROOT / "reference/game/workbench/tangerine-tide.blend"
REPORT = ROOT / "projects/tangerine-tide-clothes/review/underwear-fit.json"
BODY = "HUM_F_NKD_Body_A_Mesh"
SKIRT = "TT_Skirt"
CLOTH, LACING, FACING = "TT_Undershorts", "TT_UndershortsLacing", "TT_UndershortsFacing"
LOWER_TOP = 1.225  # between the highest shorts vertices and the lowest top vertices
WAIST_DROP = .050  # leave the donor's rolled edge and ties below the skirt waistband
WAIST_BLEND_START, WAIST_BLEND_END = 1.111, 1.208
THICKNESS = .00060
LINING_TARGET = .0010
SKIN_TARGET = .0045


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


def select_donor(source, name, cloth):
    """Weld coincident UV seam coordinates, keeping the UVs on face corners."""
    obj = source.copy()
    obj.data = source.data.copy()
    bpy.context.scene.collection.objects.link(obj)
    obj.name = obj.data.name = name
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
        lower = max(v.co.z for v in part) < LOWER_TOP
        main_panel = len(part) > 500
        if not lower or main_panel != cloth:
            cut.extend(part)
    bmesh.ops.delete(bm, geom=cut, context="VERTS")
    bm.to_mesh(obj.data)
    bm.free()
    for layer in list(obj.data.color_attributes):
        obj.data.color_attributes.remove(layer)
    return obj


def import_donor():
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(SOURCE))
    imported = set(bpy.data.objects) - before
    source = next(o for o in imported if o.name == f"{SOURCE_NAME}_Mesh")
    cloth = select_donor(source, CLOTH, True)
    lacing = select_donor(source, LACING, False)
    for obj in imported:
        bpy.data.objects.remove(obj, do_unlink=True)
    return cloth, lacing


def tree(coords, faces):
    return BVHTree.FromPolygons([Vector(p) for p in coords], faces.tolist(), all_triangles=True)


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
        origin = Vector((0, .027, p[2]))
        delta = Vector(p) - origin
        radius = delta.length
        direction = delta.normalized()
        skin_q = skin.ray_cast(origin + .32 * direction, -direction, .32)[0]
        if skin_q is None:
            continue
        skin_radius = (skin_q - origin).dot(direction)
        low = skin_radius + .00105
        lining_q = lining.ray_cast(origin, direction, .32)[0] if lining is not None else None
        high = (lining_q - origin).dot(direction) - LINING_TARGET if lining_q is not None else low + .060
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


def refit_waist(coords, skin):
    original = coords.copy()
    coords = coords.copy()
    coords[:, 2] -= WAIST_DROP * ml.smoothstep_array(WAIST_BLEND_START, WAIST_BLEND_END, coords[:, 2])
    for p, q in zip(original, coords):
        if q[2] == p[2]:
            continue
        # Measure the body's change in girth along the donor's existing rays.
        # The relative drape, gathered lace edges and leggings stay the donor's.
        outward = Vector((p[0], p[1] - .027, 0)).normalized()
        old = skin.ray_cast(Vector(p) + .09 * outward, -outward, .14)[0]
        new = skin.ray_cast(Vector((p[0], p[1], q[2])) + .09 * outward, -outward, .14)[0]
        if old is None or new is None:
            raise ValueError("A donor waist point missed the HUM_F reference section")
        q[:2] += np.array((new - old)[:2])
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


def tailor(coords, faces, skin, lining):
    coords = radial_fit(coords, skin, lining)
    for _ in range(12):
        samples = sample_mesh(coords, faces)
        skin_gap, skin_normal = closest(samples, skin)
        if lining is None:
            lining_gap = np.full(len(samples), np.inf)
            lining_normal = np.zeros_like(samples)
        else:
            lining_gap, lining_normal = closest(samples, lining)
        # Skin and lining normals oppose across the tight hip slot. Split
        # that slot instead of pushing alternately through both surfaces.
        opposed = np.einsum("ij,ij->i", skin_normal, lining_normal) < -.60
        free = skin_gap + lining_gap
        floor = np.where(opposed, np.minimum(SKIN_TARGET, np.maximum(.0007, .5 * free)), SKIN_TARGET)
        floor = np.where(samples[:, 2] > 1.045, np.minimum(floor, .00115), floor)
        skin_fail = np.flatnonzero(skin_gap < floor - .00015)
        lining_fail = np.flatnonzero(lining_gap < LINING_TARGET - .00015)
        if not len(skin_fail) and not len(lining_fail):
            break
        for ids, gaps, normals, limit in (
            (skin_fail, skin_gap, skin_normal, floor),
            (lining_fail, lining_gap, lining_normal, np.full(len(samples), LINING_TARGET)),
        ):
            bad = ids[np.argsort(gaps[ids] - limit[ids])]
            coords += spread_moves(coords, samples[bad], normals[bad], limit[bad] - gaps[bad], reach=.011)
    return coords


def set_points(obj, coords):
    obj.data.vertices.foreach_set("co", np.asarray(coords, dtype=np.float32).ravel())
    obj.data.update()


def fit_lacing(obj, skin, lining):
    original = points(obj)
    target = radial_fit(refit_waist(original, skin), skin, lining)
    faces = triangles(obj)
    components = ml.mesh_components(faces, len(original))
    for component in np.unique(components):
        ids = np.unique(faces[components == component])
        if len(ids) <= 8:
            continue
        # Fit each actual eyelet and tie with one linear map. An independent
        # point fit warps the walls of the eyelets through one another.
        source_points = original[ids] - original[ids].mean(axis=0)
        center = target[ids].mean(axis=0)
        linear = np.linalg.lstsq(source_points, target[ids] - center, rcond=None)[0]
        target[ids] = source_points @ linear + center
    set_points(obj, target)


def weight_rows(obj, rig):
    groups = {vg.index: vg.name for vg in obj.vertex_groups if vg.name in rig.data.bones}
    rows = []
    for vert in obj.data.vertices:
        raw = {groups[g.group]: g.weight for g in vert.groups if g.weight > 0}
        rows.append(sl.finish(raw, min_w=0))
    if any(not row for row in rows):
        raise ValueError(f"{obj.name} has vertices with no usable HUM_F weights")
    return rows


def solidify(obj, thickness):
    bpy.context.view_layer.objects.active = obj
    if obj.data.has_custom_normals:
        bpy.ops.mesh.customdata_custom_splitnormals_clear()
    for polygon in obj.data.polygons:
        polygon.use_smooth = True
    modifier = obj.modifiers.new("Sewn lining and turned edges", "SOLIDIFY")
    modifier.thickness = thickness
    modifier.offset = -1
    bpy.ops.object.modifier_apply(modifier=modifier.name)


def finish_shell(obj):
    """Add an inner wall and taper it into the donor's sharp, folded returns."""
    ml.smooth_crossings(obj.data, rounds=6, ring=0, factor=.2)
    source_count = len(obj.data.vertices)
    solidify(obj, THICKNESS)
    shell = points(obj)
    outer = shell[:source_count].copy()
    offset = shell[source_count:].copy() - outer
    if len(offset) != source_count:
        raise ValueError("Unexpected solidify vertex order")
    taper = np.ones(source_count)
    faces = triangles(obj)
    for _ in range(15):
        surface = tree(shell, faces)
        keys = ml.keyed([Vector(v) for v in shell], faces)
        contacts = [(a, b) for a, b in surface.overlap(surface) if a < b and not (keys[a] & keys[b])]
        if not contacts:
            break
        lining_points = {i - source_count for a, b in contacts for f in (a, b)
                         for i in faces[f] if i >= source_count}
        taper[list(lining_points)] *= .55
        taper[taper < .028] = 0
        shell[source_count:] = outer + offset * taper[:, None]
    set_points(obj, shell)
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-6)
    raw_edges = [e for e in bm.edges if e.is_boundary]
    raw_length = sum(e.calc_length() for e in raw_edges)
    bm.to_mesh(obj.data)
    bm.free()
    ml.smooth_crossings(obj.data, rounds=6, ring=0, factor=.12)
    return {
        "outer_to_inner_wall_mm_before_weld": stats(np.linalg.norm(offset, axis=1) * taper),
        "vertices_on_tapered_folds": int(np.count_nonzero(taper < 1)),
        "vertices_welded_at_zero_thickness_folds": int(np.count_nonzero(taper == 0)),
        "collapsed_lining_edge_count": len(raw_edges),
        "collapsed_lining_edge_length_mm": round(raw_length * 1000, 3),
    }


def remove_loose_skirt_edges(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    loose = [e for e in bm.edges if not e.link_faces]
    if loose:
        for edge in loose:
            bm.edges.remove(edge)
        bm.to_mesh(obj.data)
    bm.free()
    return len(loose)


def facing(coords, faces, cloth, rig, skin):
    """Extend the fly's inside lip into the stitched backing tongue."""
    cloth_tree = tree(coords, faces)
    # The top follows the donor's lowered fly lip. The bottom falls below
    # the last lace. The wider left edge lies underneath the sewn attachment.
    verts = []
    z_rows = np.linspace(1.055, 1.155, 24)
    xs = np.linspace(-.023, .022, 13)
    for z in z_rows:
        rails = {}
        for x in (xs[0], xs[-1]):
            q, _, _, _ = cloth_tree.ray_cast(Vector((x, .20, z)), Vector((0, -1, 0)), .15)
            if q is None:
                raise ValueError(f"The fly facing has no supporting donor cloth at z={z:.4f}")
            rails[x] = q.y
        for x in xs:
            y = np.interp(x, tuple(rails), tuple(rails.values()))
            y -= .0024
            p = Vector((x, y, z))
            skin_hit = skin.ray_cast(Vector((x, .20, z)), Vector((0, -1, 0)), .15)[0]
            if skin_hit is not None:
                p.y = max(p.y, skin_hit.y + .0017)
            verts.append(tuple(p))
    # Orient the outside normal to the front.
    quads = [(i * len(xs) + j, (i + 1) * len(xs) + j, (i + 1) * len(xs) + j + 1, i * len(xs) + j + 1)
             for i in range(len(z_rows) - 1) for j in range(len(xs) - 1)]
    mesh = bpy.data.meshes.new(FACING)
    mesh.from_pydata(verts, [], quads)
    obj = bpy.data.objects.new(FACING, mesh)
    bpy.context.scene.collection.objects.link(obj)
    # Borrow the weight field from the adjoining cloth on both fly rails.
    sampler = sl.SkinSource(cloth)
    weights = [sl.finish(sampler.weights_at(Vector(p))) for p in verts]
    solidify(obj, .00065)
    sl.bind(obj, rig, weights + weights)
    return obj


def stats(gaps):
    return dict(zip(("min", "p05", "median", "p95", "max"), (round(float(x * 1000), 3)
                for x in np.quantile(gaps, [0, .05, .50, .95, 1]))))


def measurements(obj, skin, lining, skirt):
    coords, faces = points(obj), triangles(obj)
    surface = tree(coords, faces)
    samples = sample_mesh(coords, faces)
    skin_gap = closest(samples, skin)[0]
    identity = ml.keyed([Vector(v) for v in coords], faces)
    face_components = ml.mesh_components(faces, len(coords))
    own = [(a, b) for a, b in surface.overlap(surface) if a < b and not (identity[a] & identity[b])]
    between = sum(face_components[a] != face_components[b] for a, b in own)
    edges = Counter(tuple(sorted((a, b))) for f in faces for a, b in zip(f, np.roll(f, -1)))
    result = {
        "vertices": len(coords), "triangles": len(faces),
        "z_m": [round(float(coords[:, 2].min()), 5), round(float(coords[:, 2].max()), 5)],
        "triangle_edge_face_incidence": dict(Counter(edges.values())),
        "samples": "all vertices, triangle centers and edge midpoints",
        "body_signed_gap_mm": stats(skin_gap),
        "body_crossing_pairs": len(surface.overlap(skin)),
        "self_crossing_pairs": len(own),
        "self_crossing_pairs_between_disconnected_components": int(between),
    }
    if lining is not None:
        result["inside_lining_signed_gap_mm"] = stats(closest(samples, lining)[0])
        result["skirt_crossing_pairs"] = len(surface.overlap(skirt))
    return result


def attachment_checks(cloth, lacing, facing_piece, donor, lacing_donor):
    fit = {o.name: (tree(points(o), triangles(o)), points(o)[triangles(o)].mean(axis=1))
           for o in (cloth, lacing, facing_piece)}
    cloth_tree, _ = fit[cloth.name]
    lace_tree, _ = fit[lacing.name]
    facing_tree, facing_centers = fit[facing_piece.name]
    facing_cloth = facing_tree.overlap(cloth_tree)
    return {
        "donor_cloth_to_lace_pairs": len(donor.overlap(lacing_donor)),
        "fitted_cloth_to_lace_pairs": len(cloth_tree.overlap(lace_tree)),
        "facing_to_lace_pairs": len(facing_tree.overlap(lace_tree)),
        "facing_to_cloth_pairs": len(facing_cloth),
        "facing_to_cloth_pairs_wearer_right": int(sum(facing_centers[a, 0] < 0 for a, _ in facing_cloth)),
    }


def fly_check(original, cloth, facing_piece, skin):
    """Use parallel front rays across the fly, with the same skin depth limit."""
    cloth_tree = tree(points(cloth), triangles(cloth))
    backing_tree = tree(points(facing_piece), triangles(facing_piece))
    tested, open_donor, open_fit = 0, 0, 0
    aim = Vector((0, -1, 0))
    for z in np.linspace(1.061, 1.154, 94):
        for x in np.linspace(-.020, .020, 41):
            start = Vector((x, .22, z))
            _, _, _, distance = skin.ray_cast(start, aim, .14)
            if distance is None:
                continue
            tested += 1
            open_donor += original.ray_cast(start, aim, distance)[0] is None
            open_fit += (cloth_tree.ray_cast(start, aim, distance)[0] is None
                         and backing_tree.ray_cast(start, aim, distance)[0] is None)
    return {"tested_rays": tested, "through_donor_outer_cloth": open_donor,
            "through_fitted_cloth_and_facing": open_fit, "x_range_m": [-.020, .020], "z_range_m": [1.061, 1.154]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save", action="store_true")
    parser.add_argument("--report", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    rig, body = bpy.data.objects["Armature"], bpy.data.objects[BODY]
    skirt = bpy.data.objects.get(SKIRT)
    if args.save and (Path(bpy.data.filepath) != WORKBENCH or skirt is None):
        raise ValueError("Save requires the Tangerine Tide workbench and its fitted skirt")
    for name in (CLOTH, LACING, FACING):
        existing = bpy.data.objects.get(name)
        if existing:
            if existing.get("Donor") != SOURCE_NAME:
                raise ValueError(f"Refusing to replace {name}: it did not come from this fit")
            bpy.data.objects.remove(existing, do_unlink=True)
    skin = tree(points(body), triangles(body))
    lining, skirt_tree = None, None
    if skirt is not None:
        skirt_points, skirt_faces = points(skirt), triangles(skirt)
        attr = skirt.data.attributes["PP_Region"]
        tags = np.array([attr.data[t.polygon_index].value for t in skirt.data.loop_triangles])
        lining = tree(skirt_points, skirt_faces[tags == 72])
        skirt_tree = tree(skirt_points, skirt_faces)
    cloth, lacing = import_donor()
    baseline = measurements(cloth, skin, lining, skirt_tree)
    donor_tree = tree(points(cloth), triangles(cloth))
    lacing_baseline = measurements(lacing, skin, lining, skirt_tree)
    donor_lacing_tree = tree(points(lacing), triangles(lacing))
    subdivide_panel(cloth)
    original, faces = points(cloth), triangles(cloth)
    coords = tailor(refit_waist(original, skin), faces, skin, lining)
    set_points(cloth, coords)
    fit_lacing(lacing, skin, lining)
    tongue = facing(coords, faces, cloth, rig, skin)
    # Apply the cloth thickness while the donor weights and the UV corner
    # layout still exist. Blender copies a point's weights to its inner wall.
    thickness_report = finish_shell(cloth)
    for obj in (cloth, lacing):
        sl.bind(obj, rig, weight_rows(obj, rig))
    for obj in (cloth, lacing, tongue):
        obj.data.materials.clear()
        obj["Donor"] = SOURCE_NAME
        if skirt is not None:
            collection = skirt.users_collection[0]
            for old_collection in list(obj.users_collection):
                old_collection.objects.unlink(obj)
            collection.objects.link(obj)
    cloth["Closure"] = "Centre-front lace-up fly, tied after stepping in."
    tongue["Construction"] = "Fly tongue, sewn under the wearer's right lip and lapped behind the other."
    report = {
        "source": SOURCE_NAME, "fit_body": BODY, "rest_pose": True,
        "donor_cloth": baseline, "donor_lacing": lacing_baseline,
        "waist_drop_mm": WAIST_DROP * 1000, "cloth_thickness_mm": thickness_report,
        "closure": cloth["Closure"], "facing": tongue["Construction"],
        "fit": {obj.name: measurements(obj, skin, lining, skirt_tree) for obj in (cloth, lacing, tongue)},
        "fly_coverage": fly_check(donor_tree, cloth, tongue, skin),
        "attachment_checks": attachment_checks(cloth, lacing, tongue, donor_tree, donor_lacing_tree),
        "weights": {obj.name: {
            "maximum_influences": max(len(row) for row in sl.vertex_weights(obj)),
            "maximum_sum_error": max(abs(sum(row.values()) - 1) for row in sl.vertex_weights(obj)),
            "bound_to": obj.parent.name,
        } for obj in (cloth, lacing, tongue)},
    }
    if skirt is not None:
        report["removed_wire_only_skirt_edges"] = remove_loose_skirt_edges(skirt)
    if args.save and any(part["body_crossing_pairs"] or part["skirt_crossing_pairs"]
                         for part in report["fit"].values()):
        raise ValueError("The undershorts intersect the body or the skirt at rest")
    if args.save and report["fly_coverage"]["through_fitted_cloth_and_facing"]:
        raise ValueError("The undershorts facing leaves skin exposed through the fly")
    output = args.report or (REPORT if args.save else None)
    if output is not None:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    if args.save:
        bpy.ops.wm.save_mainfile()


if __name__ == "__main__":
    main()
