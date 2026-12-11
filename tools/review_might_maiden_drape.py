"""Make fitted, thickened bodice review workbenches from the native MD drapes."""

from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inspect_might_maiden_drape import MD, ROOT, mdlib, ml, read_drape, tris


VIEWS = {
    "front": ((0, 0, 1.38), (0, 1, 0.05), 1.12),
    "back": ((0, 0, 1.38), (0, -1, 0.05), 1.12),
    "left": ((0, 0, 1.38), (1, 0.0, .05), .88),
    "right": ((0, 0, 1.38), (-1, 0.0, .05), .88),
    "three-quarter": ((0, 0, 1.38), (.64, 1, .08), 1.04),
    "window": ((0, .12, 1.48), (0, 1, .26), .32),
    "collar": ((0, 0, 1.55), (.5, -1, .7), .29),
    "left-armhole": ((.164, 0, 1.43), (.9, .8, -.65), .28),
    "right-armhole": ((-.164, 0, 1.43), (-.9, .8, -.65), .28),
    "closure": ((0, -.09, 1.43), (.2, -1, .2), .40),
    "slider": ((0, -.07, 1.56), (.12, -1, .27), .105),
    "left-cuff": ((.49, -.01, 1.245), (.89, .37, -.3), .22),
    "right-cuff": ((-.49, -.01, 1.245), (-.89, .37, -.3), .22),
}
IVORY = (.77, .73, .66, 1)
PIECE_COLOURS = {"Front": (.48, .21, .26, 1), "Back": (.24, .40, .57, 1),
                 "Sleeve": (.29, .49, .40, 1), "Collar": (.69, .55, .23, 1)}


def material(name, colour):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = colour
    mat.use_backface_culling = True
    return mat


def mesh(name, points, faces):
    data = bpy.data.meshes.new(name)
    data.from_pydata(points, [], faces)
    data.update()
    ob = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(ob)
    for poly in data.polygons:
        poly.use_smooth = True
    return ob


def edge_owners(faces):
    owners = defaultdict(list)
    for i, face in enumerate(faces):
        for a, b in zip(face, face[1:] + face[:1]):
            owners[tuple(sorted((a, b)))].append(i)
    return owners


def settle_collar(sheet, owners, names, labels, body):
    """Press the turned edge where the placed collar sections were joined in MD."""
    neighbours = defaultdict(set)
    for (a, b), refs in owners.items():
        if len(refs) == 1 and names[labels[refs[0]]].startswith("Collar "):
            neighbours[a].add(b)
            neighbours[b].add(a)
    edge = {i: sheet.verts[i].copy() for i in neighbours}
    current = edge.copy()
    for _ in range(20):
        current = {i: p.lerp(sum((current[j] for j in neighbours[i]), Vector()) / len(neighbours[i]), .5)
                   for i, p in current.items()}
    indices = list(current)
    theta = np.array([np.arctan2(current[i].x, current[i].y + .023) for i in indices])
    basis = np.stack((np.ones(len(theta)), np.cos(theta), np.sin(theta), np.cos(2 * theta), np.sin(2 * theta)), axis=1)
    height, _, _, _ = np.linalg.lstsq(basis, [edge[i].z for i in indices], rcond=None)
    for i, z in zip(indices, basis @ height):
        current[i].z = float(z)
    rim = np.array([tuple(edge[i]) for i in indices])
    changes = np.array([tuple(current[i] - edge[i]) for i in indices])
    collar = {i for f, label in zip(sheet.faces, labels) if names[label].startswith("Collar ") for i in f}
    anchored = {i for (a, b), refs in owners.items() if len(refs) == 2
                and any(names[labels[j]].startswith("Collar ") for j in refs)
                and not all(names[labels[j]].startswith("Collar ") for j in refs) for i in (a, b)}
    for i in collar:
        if i in anchored:
            continue
        origin = sheet.verts[i]
        distances = np.linalg.norm(rim - np.array(origin), axis=1)
        blend = np.exp(-.5 * (distances / .010) ** 2)
        influence = max(0.0, 1 - float(distances.min()) / .026)
        p = origin + influence * Vector(blend @ changes / blend.sum())
        q, normal, _, _ = body.find_nearest(p)
        gap = (p - q).dot(normal)
        if gap < .0024:
            p += (.0024 - gap) * normal
        sheet.verts[i] = p


def press_fitted_cloth(sheet, owners, labels, names, body):
    """Relax local MD puckers and seat the finished opening on the fitted chest."""
    edges = np.array(list(owners))
    i, j = np.vstack((edges, edges[:, ::-1])).T
    base = np.array([tuple(v) for v in sheet.verts])
    count = np.bincount(i, minlength=len(base)).clip(1)
    weight = np.zeros(len(base))
    select = lambda p, radius: np.clip(1 - np.linalg.norm(base - p, axis=1) / radius, 0, 1)
    for s in (-1, 1):
        weight = np.maximum(weight, select((s * .169, .004, 1.340), .043))
        weight = np.maximum(weight, .8 * select((s * .363, .020, 1.346), .091))
    window = sorted({i for ij, refs in owners.items()
                     if len(refs) == 1 and names[labels[refs[0]]].startswith("Front ")
                     for i in ij if base[i, 2] > 1.28})
    if len(window) < 20:
        raise RuntimeError("Could not identify the chest opening boundary")
    V = base.copy()
    for _ in range(15):
        mean = np.stack([np.bincount(i, weights=V[j, a], minlength=len(base)) / count for a in range(3)], axis=1)
        V += .46 * weight[:, None] * (mean - V)
    for k, (x, y, z) in enumerate(V):
        if weight[k] > 0:
            p = Vector((x, y, z))
            hit, normal, _, _ = body.find_nearest(p)
            gap = (p - hit).dot(normal)
            if gap < .0021:
                V[k] = p + (.0021 - gap) * normal
    moves = {}
    for k in window:
        x, y, z = V[k]
        hit, _, _, _ = body.ray_cast(Vector((x, .33, z)), Vector((0, -1, 0)), .30)
        if hit is not None:
            moves[k] = max(-.018, min(0, hit.y + .0033 - y))
    ring = np.array(list(moves))
    targets = V[ring].copy()
    correction = np.array([moves[k] for k in ring])
    for k in range(len(V)):
        if V[k, 1] <= 0 or V[k, 2] < 1.34:
            continue
        distances = np.linalg.norm(targets - V[k], axis=1)
        damp = max(0, 1 - (distances.min() / .058) ** 2) ** 2
        if damp > 0:
            blend = np.exp(-.5 * (distances / .010) ** 2)
            V[k, 1] += damp * (blend @ correction / blend.sum())
            x, y, z = V[k]
            hit, _, _, _ = body.ray_cast(Vector((x, .33, z)), Vector((0, -1, 0)), .30)
            if hit is not None:
                V[k, 1] = max(y, hit.y + .0024)
    sheet.verts = [Vector(p) for p in V]
    return {"window_contacts": len(moves), "largest_window_adjustment_mm": -min(moves.values()) * 1000,
            "largest_total_adjustment_mm": np.linalg.norm(V - base, axis=1).max().item() * 1000}


def finish_stand_bodice(sheet, owners, labels, names, body):
    """Press the top of the window binding and ease the back between its sewn joins."""
    original = np.array(sheet.verts)
    positions = original.copy()
    window = sorted({i for edge, refs in owners.items() if len(refs) == 1
                     and names[labels[refs[0]]].startswith("Front ")
                     for i in edge if original[i, 2] > 1.51 and abs(original[i, 0]) < .040})

    def front_depth(tree, p, rise=0):
        hit, _, _, _ = tree.ray_cast(Vector((p[0], .33, p[2] + rise)), Vector((0, -1, 0)), .34)
        if hit is None:
            raise RuntimeError("The upper window measurement missed the fitting form")
        return hit.y

    def window_profile(points):
        surface = BVHTree.FromPolygons(points, tris(sheet.faces), all_triangles=True)
        center = points[min(window, key=lambda i: abs(points[i, 0]))]
        return dict(center_ray_gap_mm=round((center[1] - front_depth(body, center)) * 1000, 2),
                    center_projection_at_4mm_rise_mm=round((center[1] - front_depth(surface, center, .004)) * 1000, 2),
                    center_projection_at_8mm_rise_mm=round((center[1] - front_depth(surface, center, .008)) * 1000, 2),
                    max_ray_gap_mm=round(max(points[i, 1] - front_depth(body, points[i]) for i in window) * 1000, 2))

    before_window = window_profile(original)
    # Press the middle of the bridge as a whole. The slight lift takes up the
    # slack at the rim and lets the return follow the rake of the upper panel.
    for i, p in enumerate(original):
        if abs(p[0]) >= .057 or p[1] < .010 or p[2] < 1.51 or p[2] >= 1.535:
            continue
        edge_dist = np.linalg.norm(original[window] - p, axis=1).min()
        lateral = max(0, 1 - (p[0] / .057) ** 2) ** 2
        across = max(0, 1 - (edge_dist / .018) ** 2) ** 2
        if not across:
            continue
        influence = lateral * across
        positions[i, 2] += .0030 * influence
        positions[i, 1] = max(p[1] - .0053 * influence, front_depth(body, positions[i]) + .0026)

    # Hold the collar seam, armhole and zip line. A normal-only pass takes out
    # the small ripples without shrinking the panels toward the spine.
    edges = np.array(list(owners))
    src, adj = np.vstack((edges, edges[:, ::-1])).T
    degree = np.bincount(src, minlength=len(positions)).clip(1)
    anchored = {i for edge, refs in owners.items()
                if len(refs) != 2 or labels[refs[0]] != labels[refs[1]] for i in edge}
    back = {i for face, label in zip(sheet.faces, labels) if names[label].startswith("Back ") for i in face}
    x, y, z = original.T
    distance = ((abs(x) - .097) / .084) ** 2 + ((y + .062) / .070) ** 2 + ((z - 1.485) / .079) ** 2
    weight = np.maximum(0, 1 - distance) ** 2
    patch = np.array(sorted(i for i in back - anchored if weight[i] > 0))
    normals = np.array(ml.sheet_normals(sheet.verts, sheet.faces))[patch]

    def deviations():
        mean = np.stack([np.bincount(src, weights=positions[adj, axis], minlength=len(positions)) / degree
                         for axis in range(3)], axis=1)
        return np.einsum("ij,ij->i", mean[patch] - positions[patch], normals)

    before_back = np.abs(deviations())
    for _ in range(28):
        delta = deviations() * .65 * weight[patch]
        positions[patch] += normals * delta[:, None]
    for i in patch:
        p = Vector(positions[i])
        hit, normal, _, _ = body.find_nearest(p)
        gap = (p - hit).dot(normal)
        if gap < .0022:
            positions[i] = p + (.0022 - gap) * normal
    after_back = np.abs(deviations())
    sheet.verts = [Vector(p) for p in positions]
    return {
        "upper_window_before": before_window,
        "upper_window_after": window_profile(positions),
        "upper_window_largest_adjustment_mm": round(np.linalg.norm(positions[window] - original[window], axis=1).max() * 1000, 2),
        "back_patch_normal_deviation_p95_mm": np.round(np.percentile([before_back, after_back], 95, axis=1) * 1000, 2).tolist(),
        "back_patch_largest_adjustment_mm": round(np.linalg.norm(positions[patch] - original[patch], axis=1).max() * 1000, 2),
    }


def close_zip(sheet, owners, names, labels, welded):
    """Open the simulated centre-back seam and keep the two finished lips close over the coil."""
    back = {name: k for k, name in enumerate(names) if name.startswith(("Back ", "Collar Back "))}
    stand = names.index("Collar stand") if "Collar stand" in names else None
    seam = set()
    for edge, pair in owners.items():
        if len(pair) != 2:
            continue
        a, b = (labels[i] for i in pair)
        if a in back.values() and b in back.values() and names[a].split()[-1] != names[b].split()[-1]:
            seam.update(edge)
        if a == b == stand and edge in welded:
            seam.update(edge)
    if len(seam) < 20:
        raise RuntimeError(f"Only {len(seam)} vertices at the centre-back seam")
    rows = [sheet.verts[i].copy() for i in sorted(seam, key=lambda i: sheet.verts[i].z)]
    right = {i: len(sheet.verts) + k for k, i in enumerate(sorted(seam))}
    for i in sorted(seam):
        sheet.verts.append(sheet.verts[i] - Vector((.00145, 0, 0)))
        sheet.verts[i] += Vector((.00145, 0, 0))
    for i, face in enumerate(sheet.faces):
        tag = labels[i]
        on_right = tag in back.values() and names[tag].endswith("right")
        if tag == stand:
            seam_corners = [sheet.verts[j].x - .00145 for j in face if j in seam]
            cut_corners = [sheet.verts[j].x for j in face if j not in seam]
            on_right = (seam_corners and cut_corners and
                        np.mean(cut_corners) < np.mean(seam_corners))
        if on_right:
            sheet.faces[i] = tuple(right.get(j, j) for j in face)
    return rows


def opening_amount(p, top):
    q = np.clip((p.z - top + .107) / .107, 0, 1)
    return .020 * q * q * (3 - 2 * q)


def zipper(rows, opened=False):
    """A recessed coil on its solid backing tape with a small slider at the neck."""
    pts, faces = [], []
    def strip(path, half_width, outward, depth):
        start = len(pts)
        for p in path:
            pts.extend((p + Vector((x, y, 0)) for x, y in ((-half_width, outward), (half_width, outward),
                                                          (half_width, outward + depth), (-half_width, outward + depth))))
        n = len(path) - 1
        faces.append(tuple(start + i for i in (3, 2, 1, 0)))
        for i in range(n):
            a = start + 4 * i
            faces.extend((a + k, a + (k + 1) % 4, a + 4 + (k + 1) % 4, a + 4 + k) for k in range(4))
        faces.append(tuple(start + n * 4 + i for i in range(4)))

    top = rows[-1]
    stops = []
    for sign in (-1, 1):
        path = [p + Vector((sign * opening_amount(p, top.z), 0, 0)) if opened else p for p in rows]
        strip([p + Vector((sign * .003, 0, 0)) for p in path], .003, .00015, .00055)
        strip([p + Vector((sign * .00045, 0, 0)) for p in path], .00042, -.00085, .00085)
        stops.append(path[-1] + Vector((sign * .0008, 0, 0)))
    hardware_start = len(faces)
    for stop in stops:
        strip([stop + Vector((0, 0, -.007)), stop + Vector((0, 0, -.002))], .00074, -.0016, .0013)
    z = top.z - (.108 if opened else 0)
    array = np.array(rows)
    def along(offset):
        h = z - offset
        return Vector((np.interp(h, array[:, 2], array[:, 0]), np.interp(h, array[:, 2], array[:, 1]), h))
    strip([along(.015), along(.004)], .0026, -.0054, .0048)
    strip([along(.021), along(.009)], .0014, -.0062, .0016)
    ob = mesh("Open zipper fitting" if opened else "Centre-back zipper", pts, faces)
    ob.data.materials.append(material("Zipper tape and coil", (.24, .22, .20, 1)))
    ob.data.materials.append(material("Zipper hardware", (.43, .40, .36, 1)))
    for face in list(ob.data.polygons)[hardware_start:]:
        face.material_index = 1
    return ob


def render_views(out, shell, mannequin, closure, zip_rows):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.resolution_x = 1120
    scene.render.resolution_y = 700
    scene.render.resolution_percentage = 100
    scene.view_settings.view_transform = "Standard"
    sh = scene.display.shading
    sh.light, sh.color_type, sh.background_type = "STUDIO", "MATERIAL", "WORLD"
    scene.world = bpy.data.worlds.new("Review studio")
    scene.world.color = (.044, .051, .063)
    sh.show_shadows, sh.show_cavity, sh.show_backface_culling = True, True, True
    cam = bpy.data.objects.new("Fitting review camera", bpy.data.cameras.new("Fitting review camera"))
    scene.collection.objects.link(cam)
    cam.data.type = "ORTHO"
    scene.camera = cam

    def shoot(name, view, hide_form=False, dep=None):
        t, direction, scale = VIEWS[view] if isinstance(view, str) else view
        d = Vector(direction).normalized()
        cam.data.type = "ORTHO"
        cam.location = Vector(t) + d * 3
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        cam.data.ortho_scale = scale
        cam.data.clip_start = .1 if dep is None else dep
        sh.show_backface_culling = dep is None
        mannequin.hide_render = hide_form
        scene.render.filepath = str(out / f"{name}.png")
        bpy.ops.render.render(write_still=True)

    for view in ("front", "back", "left", "right", "three-quarter"):
        shoot(view, view)
    for slot in shell.material_slots:
        name = slot.material.name
        colour = PIECE_COLOURS[name.split()[0]]
        shade = (.77 if "right" in name else 1) * (.84 if name.startswith("Sleeve ") and name.endswith("back") else 1)
        slot.material.diffuse_color = tuple(c * shade for c in colour[:3]) + (1,)
    for view in VIEWS:
        shoot(f"pieces-{view}", view)
    for view in ("front", "back", "left", "right", "collar", "closure", "window"):
        shoot(f"off-form-{view}", view, hide_form=True)
    for view in ("slider", "left-armhole", "right-armhole", "left-cuff", "right-cuff"):
        shoot(f"inside-{view}", view, hide_form=True)
    before = [v.co.copy() for v in shell.data.vertices]
    top = zip_rows[-1].z
    zip_path = np.array(zip_rows)
    for v in shell.data.vertices:
        p = v.co
        delta = p.x - np.interp(p.z, zip_path[:, 2], zip_path[:, 0])
        if p.y < -.034 and abs(delta) < .125 and p.z > top - .107:
            sign = 1 if delta >= 0 else -1
            strength = max(0, 1 - max(0, abs(delta) - .008) / .117) ** 2
            p.x += sign * opening_amount(p, top) * strength
    shell.data.update()
    opened = zipper(zip_rows, opened=True)
    closure.hide_render = True
    for prop in scene.render.bl_rna.properties:
        if prop.identifier.startswith("use_stamp_") and prop.type == "BOOLEAN":
            setattr(scene.render, prop.identifier, prop.identifier == "use_stamp_note")
    scene.render.use_stamp = True
    scene.render.stamp_note_text = "Partly open zipper (illustrative fitting)"
    scene.render.stamp_font_size = 22
    shoot("partly-open-closure", ((0, -.055, top - .062), (.18, -1, .29), .30), hide_form=True)
    scene.render.use_stamp = False
    bpy.data.objects.remove(opened, do_unlink=True)
    closure.hide_render = False
    for v, p in zip(shell.data.vertices, before):
        v.co = p
    shell.data.update()
    sh.light, sh.show_shadows = "FLAT", False
    for side in (-1, 1):
        handed = "left" if side == 1 else "right"
        target = Vector((side * .162, -.034, 1.430))
        cam.location = Vector((side * .439, -.015, 1.270))
        cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.data.type, cam.data.lens, cam.data.clip_start = "PERSP", 42, .012
        mannequin.hide_render = True
        scene.render.filepath = str(out / f"inside-{handed}-sleeve-to-armhole.png")
        bpy.ops.render.render(write_still=True)
    sh.light, sh.show_shadows = "STUDIO", True
    original_slots = [p.material_index for p in shell.data.polygons]
    n = len(shell.material_slots)
    shell.data.materials.append(material("Outer cloth", (.51, .34, .29, 1)))
    shell.data.materials.append(material("Inner return", (.28, .53, .62, 1)))
    shell.data.materials.append(material("Closed edge", (.71, .56, .30, 1)))
    for poly, side in zip(shell.data.polygons, shell.data.attributes["ClothSide"].data):
        poly.material_index = n + side.value
    shoot("cutaway-collar", "collar", hide_form=True, dep=2.97)
    shoot("cutaway-window", "window", hide_form=True, dep=2.98)
    for view in ("left-armhole", "right-armhole", "left-cuff", "right-cuff"):
        shoot(f"cutaway-{view}", view, hide_form=True, dep=2.99)
    for poly, tag in zip(shell.data.polygons, original_slots):
        poly.material_index = tag
    for slot in shell.material_slots:
        slot.material.diffuse_color = IVORY
    mannequin.hide_render = False
    closure.hide_render = False


def make_fit(fit, trial, frame, review):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    directory = MD / fit
    output = directory / trial / review
    output.mkdir(exist_ok=True)
    path = directory / trial / f"drape-{frame}.obj"
    body, (sheet, labels, names, _, seams) = read_drape(path, directory / "avatar.obj")
    owners = edge_owners(sheet.faces)
    if "Collar stand" not in names:
        settle_collar(sheet, owners, names, labels, body)
    finishing = press_fitted_cloth(sheet, owners, labels, names, body)
    if "Collar stand" in names:
        finishing.update(finish_stand_bodice(sheet, owners, labels, names, body))
    zip_rows = close_zip(sheet, owners, names, labels, seams)
    faces = sheet.faces
    owners = edge_owners(faces)
    depths = np.full(len(sheet.verts), .0015)
    collar = {i for f, k in zip(faces, labels) if names[k].startswith("Collar ") for i in f}
    depths[list(collar)] = .0025
    openings = [edge for edge, refs in owners.items() if len(refs) == 1]
    for edge in openings:
        for i in edge:
            v = sheet.verts[i]
            # The neckline and sleeve hems double over at the opening. The waist
            # remains a marked join, ready for the lower leotard instead of binding.
            if v.z > 1.202 and not (abs(v.x) < .004 and v.y < 0):
                depths[i] = max(depths[i], .0024)
    sheet.tags = labels
    full, sides = ml.thick_sheet(sheet, depths)
    shell = mesh("Might Maiden Bodice", full.verts, full.faces)
    for name in names:
        shell.data.materials.append(material(name, IVORY))
    for poly, tag in zip(shell.data.polygons, full.tags):
        poly.material_index = tag
    mdlib.write_int_attribute(shell, "ClothSide", sides)
    closure = zipper(zip_rows)

    avatar_verts, avatar_pieces = mdlib.read_obj(directory / "avatar.obj")
    avatar_f = [f for _, group in avatar_pieces for f in group]
    avatar_verts *= 1000
    above = [f for f in avatar_f if min(avatar_verts[i][2] for i in f) >= 1.193]
    form = mesh("Body Type 1 fitting form", avatar_verts, above)
    form.data.materials.append(material("Fitting form", (.32, .35, .40, 1)))

    triangles = tris(full.faces)
    surface = BVHTree.FromPolygons(full.verts, triangles, all_triangles=True)
    keys = ml.keyed(full.verts, triangles)
    crosses = [(i, j) for i, j in surface.overlap(surface) if i < j and not (keys[i] & keys[j])]
    incidence = Counter(map(len, edge_owners(full.faces).values()))
    report = {"fit": fit, "drape": str(path.relative_to(ROOT)), "sewn_edges": len(seams),
              "closed_shell_edge_incidence": dict(incidence), "self_crossings": len(crosses),
              "skin_crossings": len(surface.overlap(body)), "zip_end_to_end_mm": round((zip_rows[-1] - zip_rows[0]).length * 1000, 1),
              "thickness_mm": {}, "finishing": finishing,
              "crossing_centres_mm": [[round(1000 * a, 1) for a in sum((full.verts[j] for j in triangles[i]), Vector()) / 3]
                                      for i, _ in crosses[:12]]}
    for tag, name in enumerate(names):
        ids = list({i for f, k in zip(faces, labels) if k == tag for i in f})
        report["thickness_mm"][name] = [round(float(v) * 1000, 2) for v in (depths[ids].min(), depths[ids].max())]
    (output / "construction.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"OUT {report}", flush=True)
    render_views(output, shell, form, closure, zip_rows)
    bpy.ops.wm.save_as_mainfile(filepath=str(output / f"might-maiden-{fit}-drape-review.blend"))


if __name__ == "__main__":
    opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:])
    for fit in (opts["fit"],) if "fit" in opts else ("standard", "fuller"):
        make_fit(fit, opts["trial"], opts["frame"], opts.get("review", "workbench-review"))
