"""Fit the Aerobics, Rich Doublet and Mosh Pit garment donors on HUM_F.

  tools\bin\blender.cmd --background reference/game/workbench/might-maiden-reference-standard.blend
      --python-exit-code 1 --python tools/fit_might_maiden_suit.py
"""

import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector, geometry
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
GAME = ROOT / "reference/game"
WORK = GAME / "workbench"
REPORT = WORK / "build-might-maiden/suit"
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml
import skinlib as sl

WAIST = 1.200
OVAL_Z = 1.453
OVAL_RX, OVAL_RZ = 0.0875, 0.035
IVORY = (0.80, 0.75, 0.64, 1)
BINDING = (0.73, 0.68, 0.57, 1)
BLUE = (0.023, 0.079, 0.159, 1)
CUFF = (0.034, 0.105, 0.201, 1)
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
rig = bpy.data.objects["Armature"]
skin = sl.SkinSource(body)


def log(*items):
    print("MIGHT MAIDEN", *items, flush=True)


def material(name, color):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = color
    return mat


def collection(name):
    coll = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)
    return coll


def append_object(path, name):
    with bpy.data.libraries.load(str(path), link=False) as (source, target):
        assert name in source.objects, (path, name)
        target.objects = [name]
    return target.objects[0]


def world_bmesh(obj):
    mesh = bmesh.new()
    mesh.from_mesh(obj.data)
    bmesh.ops.transform(mesh, matrix=obj.matrix_world, verts=list(mesh.verts))
    bmesh.ops.remove_doubles(mesh, verts=list(mesh.verts), dist=0.00001)
    return mesh


def components(vertices):
    remaining = set(vertices)
    result = []
    while remaining:
        first = remaining.pop()
        component = [first]
        todo = [first]
        while todo:
            vertex = todo.pop()
            for edge in vertex.link_edges:
                other = edge.other_vert(vertex)
                if other in remaining:
                    remaining.remove(other)
                    todo.append(other)
                    component.append(other)
        result.append(component)
    return sorted(result, key=len, reverse=True)


def boundary_loops(edges):
    pending = set(edges)
    loops = []
    while pending:
        edge = pending.pop()
        first, current = edge.verts
        loop = [first, current]
        while current is not first:
            next_edges = [candidate for candidate in current.link_edges if candidate in pending]
            assert len(next_edges) == 1, ("open or branched boundary", tuple(current.co), len(next_edges))
            edge = next_edges[0]
            pending.remove(edge)
            current = edge.other_vert(current)
            if current is not first:
                loop.append(current)
        loops.append(loop)
    return sorted(loops, key=len, reverse=True)


def bisect(mesh, point, normal, keep_positive):
    bmesh.ops.bisect_plane(
        mesh, geom=list(mesh.verts) + list(mesh.edges) + list(mesh.faces), dist=0.000001,
        plane_co=point, plane_no=normal, clear_inner=keep_positive, clear_outer=not keep_positive,
    )


def isolated_copy(source, vertices):
    result = bmesh.new()
    add = {vertex: result.verts.new(vertex.co) for vertex in vertices}
    for face in {face for vertex in vertices for face in vertex.link_faces}:
        result.faces.new([add[vertex] for vertex in face.verts])
    return result


def cubic(lo, hi, value):
    fraction = max(0, min(1, (value - lo) / (hi - lo)))
    return fraction * fraction * (3 - 2 * fraction)


def mix_weights(first, second, fraction):
    combined = {}
    sl.add(combined, first, 1 - fraction)
    sl.add(combined, second, fraction)
    return sl.finish(combined)


def mirror_bone(name):
    if "_R_" in name:
        return name.replace("_R_", "_L_")
    if name.endswith("_R"):
        return name[:-2] + "_L"
    return name


def point_on_bone(name):
    return rig.matrix_world @ rig.data.bones[name].head_local


def skin_section(tree, origin, direction, reach=0.27):
    hit, normal, _, _ = tree.ray_cast(origin, direction, reach)
    return hit, normal


def waist_centre(z):
    return Vector((0, 0.035 + 0.012 * cubic(1.20, 1.39, z), z))


def keep_torso(triangle, centre):
    return abs(centre.x) < 0.205 and centre.z > 0.94


torso_skin = sl.SkinSource(body, keep_torso)


def adjust_upper(vertex):
    """Ease the donor's torso towards the shape of a stretch-knit doublet."""
    point = vertex.co.copy()
    origin = waist_centre(point.z)
    direction = (point - origin).normalized()
    hit, normal = skin_section(torso_skin.tree, origin, direction)
    if hit is None or normal.dot(direction) < 0.25:
        return
    # The donor neckline carries its own collar roll. Ease into it over the high chest.
    influence = (1 - cubic(1.493, 1.535, point.z))
    # At the armholes leave a little room so the body mesh and the sleeve can be sewn.
    influence *= 1 - cubic(0.128, 0.178, abs(point.x)) * cubic(1.32, 1.42, point.z)
    pad = 0.0062
    if point.y > origin.y:
        pad += 0.004 * (1 - cubic(0.020, 0.075, abs(point.x))) * cubic(1.323, 1.40, point.z) * (1 - cubic(1.43, 1.49, point.z))
    vertex.co = point.lerp(hit + direction * pad, influence)


def adjust_sleeve(point, shoulder, elbow, wrist, side):
    forearm = wrist - elbow
    upper = elbow - shoulder
    t_fore = (point - elbow).dot(forearm) / forearm.length_squared
    t_upper = (point - shoulder).dot(upper) / upper.length_squared
    centre = elbow + forearm * max(0, t_fore) if t_upper >= 1 else shoulder + upper * max(0, t_upper)
    direction = (point - centre).normalized()
    hit, normal = skin_section(skin.tree, centre, direction, reach=0.110)
    if hit is None or normal.dot(direction) < 0.30:
        return point
    pad = 0.0043 + 0.003 * cubic(0.68, 0.98, t_upper) * (1 - cubic(0.05, 0.27, t_fore))
    pad -= 0.0034 * cubic(0.17, 0.32, t_fore)
    return point.lerp(hit + pad * direction, cubic(0.20, 0.59, t_upper))


def section_order(loop, origin, first_axis, second_axis):
    def uv(v):
        delta = v.co - origin
        return Vector((delta.dot(first_axis), delta.dot(second_axis)))
    loop = list(loop)
    coords = [uv(v) for v in loop]
    if sum(a.cross(b) for a, b in zip(coords, coords[1:] + coords[:1])) < 0:
        loop.reverse()
        coords.reverse()
    start = min(range(len(loop)), key=lambda i: math.atan2(coords[i].y, coords[i].x) % math.tau)
    return loop[start:] + loop[:start]


def log_boundaries(label, mesh):
    edges = [e for e in mesh.edges if e.is_boundary]
    forked = [v for v in {v for e in edges for v in e.verts}
              if sum(e.is_boundary for e in v.link_edges) != 2]
    log(label, len(edges), len(forked), [tuple(round(k, 4) for k in v.co) for v in forked[:8]])


def sew(mesh, first, second, origin, first_axis, second_axis, material_index):
    """Connect two ordered donor edges while minimizing the length of the stitches."""
    first = section_order(first, origin, first_axis, second_axis)
    second = section_order(second, origin, first_axis, second_axis)
    # Rotate the second ring so the zipper of faces starts at the nearest corresponding point.
    start = min(range(len(second)), key=lambda k: (first[0].co - second[k].co).length_squared)
    second = second[start:] + second[:start]
    na, nb = len(first), len(second)
    cost = {(0, 0): 0.0}
    previous = {}
    for i in range(na + 1):
        for j in range(nb + 1):
            if not (i or j):
                continue
            candidates = [(cost[p], p) for p in ((i - 1, j), (i, j - 1)) if p in cost]
            initial, step = min(candidates)
            distance = (first[i % na].co - second[j % nb].co).length_squared
            cost[i, j] = initial + distance
            previous[i, j] = step
    walk = []
    current = (na, nb)
    while current != (0, 0):
        step = previous[current]
        walk.append((step, current))
        current = step
    edges = []
    for (i, j), (k, l) in reversed(walk):
        a, b = first[i % na], second[j % nb]
        ring = (a, first[k % na], b) if k != i else (a, second[l % nb], b)
        face = mesh.faces.new(ring)
        face.material_index = material_index
        edges.append((a.co - b.co).length)
    return max(edges)


def transfer_geometry(destination, source):
    moved = {vertex: destination.verts.new(vertex.co) for vertex in source.verts}
    for face in source.faces:
        added = destination.faces.new([moved[vertex] for vertex in face.verts])
        added.material_index = face.material_index
    return moved


def ellipse_value(point):
    return (point.x / OVAL_RX) ** 2 + ((point.z - OVAL_Z) / OVAL_RZ) ** 2


def oval_cut(mesh):
    mesh.verts.index_update()
    patch = [face for face in mesh.faces if abs(face.calc_center_median().x) < 0.105
             and face.calc_center_median().y > 0.041 and 1.391 < face.calc_center_median().z < 1.504
             and all(vertex.co.y > 0.020 and vertex.co.z < 1.524 for vertex in face.verts)]
    patch_set = set(patch)
    perimeter = {edge for face in patch for edge in face.edges
                 if sum(link in patch_set for link in edge.link_faces) == 1}
    loops = boundary_loops(perimeter)
    assert len(loops) == 1, ("chest panel boundary", [len(loop) for loop in loops])
    outline = loops[0]
    patch_verts = sorted({v for face in patch for v in face.verts}, key=lambda v: v.index)
    ids = {v: i for i, v in enumerate(patch_verts)}
    tree = BVHTree.FromPolygons([v.co for v in patch_verts], [[ids[v] for v in f.verts] for f in patch])
    interior = [v for v in patch_verts if v not in set(outline) and ellipse_value(v.co) > 1.18]
    vertices = outline + interior
    projected = [Vector((v.co.x, v.co.z)) for v in vertices]
    edges = [(i, (i + 1) % len(outline)) for i in range(len(outline))]
    samples = 56
    rings = []
    for offset in (0, 0.0031):
        start = len(projected)
        rings.append(start)
        for i in range(samples):
            phi = math.tau * i / samples
            projected.append(Vector(((OVAL_RX + offset) * math.cos(phi), OVAL_Z + (OVAL_RZ + offset) * math.sin(phi))))
            edges.append((start + i, start + (i + 1) % samples))
    area = sum(projected[i].x * projected[j].y - projected[i].y * projected[j].x for i, j in edges[:len(outline)])
    bound = list(range(len(outline)))
    if area < 0:
        bound.reverse()
    assert not any(ellipse_value(v.co) < 1.04 for v in outline), "chest patch must leave a border of donor faces"
    for index in range(rings[1], rings[1] + samples):
        point = projected[index]
        crossings = 0
        for a, b in zip(projected[:len(outline)], projected[1:len(outline)] + projected[:1]):
            if (a.y > point.y) != (b.y > point.y) and point.x < a.x + (b.x - a.x) * (point.y - a.y) / (b.y - a.y):
                crossings += 1
        assert crossings % 2 == 1, ("binding extends beyond donor patch", tuple(point))
    cut = list(range(rings[0], rings[0] + samples))
    xy, _, triangles, origin_ids, _, _ = geometry.delaunay_2d_cdt(projected, edges, [bound], 1, 1e-7)
    assert all(any(i in ids for ids in origin_ids) for i in range(len(outline))), "CDT lost a donor border point"
    bmesh.ops.delete(mesh, geom=patch, context="FACES_ONLY")
    nodes = {}
    for i, coord in enumerate(xy):
        original = origin_ids[i]
        if original and original[0] < len(vertices):
            nodes[i] = vertices[original[0]]
            continue
        start = Vector((coord.x, 0.35, coord.y))
        hit, _, _, _ = tree.ray_cast(start, Vector((0, -1, 0)))
        if hit is None:
            hit, _, _, _ = tree.find_nearest(Vector((coord.x, 0.13, coord.y)))
            hit = Vector((coord.x, hit.y, coord.y))
        if original and original[0] >= rings[0]:
            hit.y += 0.0007
        nodes[i] = mesh.verts.new(hit)
    inner = [projected[i] for i in cut]
    for face in triangles:
        centre = sum((xy[i] for i in face), Vector((0, 0))) / len(face)
        if all((b - a).cross(centre - a) >= -1e-8 for a, b in zip(inner, inner[1:] + inner[:1])):
            continue
        new_face = mesh.faces.new([nodes[i] for i in reversed(face)])
        if (centre.x / (OVAL_RX + .0031)) ** 2 + ((centre.y - OVAL_Z) / (OVAL_RZ + .0031)) ** 2 < 1:
            new_face.material_index = 1
    bmesh.ops.delete(mesh, geom=[edge for edge in mesh.edges if not edge.link_faces], context="EDGES")
    bmesh.ops.delete(mesh, geom=[v for v in mesh.verts if not v.link_edges], context="VERTS")
    return samples


def lower_shape(vertex):
    """Shift the actual donor's leg edge as part of its adjacent front and seat panels."""
    point = vertex.co.copy()
    side = cubic(0.037, 0.120, abs(point.x))
    rear = 1 - cubic(-0.008, 0.075, point.y)
    lower = 1 - cubic(1.174, WAIST - 0.005, point.z)
    drop = (0.082 + 0.007 * rear) * side * lower
    wish = Vector((point.x + math.copysign(0.0065 * side * lower, point.x), point.y, point.z - drop))
    if drop > 0.0001:
        direction = Vector((wish.x, wish.y - 0.030, 0)).normalized()
        hit, normal = skin_section(skin.tree, Vector((0, 0.030, wish.z)), direction)
        if hit is not None and normal.dot(direction) > 0.30 and (wish - hit).length < 0.062:
            wish = wish.lerp(hit + direction * (0.0045 + 0.003 * rear * side), cubic(0.001, 0.035, drop))
    vertex.co = wish


def build_suit():
    seen = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(GAME / "vanilla/tunics/HUM_F_CLT_Doublet_Rich_A.gltf"))
    imported = set(bpy.data.objects) - seen
    original = next(obj for obj in imported if obj.name == "HUM_F_CLT_Doublet_Rich_A_Mesh")
    raw = world_bmesh(original)
    wall, *arms = components(raw.verts)[:3]
    raw_weights = sl.SkinSource(original)
    assert len(wall) == 1464 and all(len(arm) == 762 for arm in arms)
    shell = isolated_copy(raw, wall)
    bisect(shell, (0, 0, WAIST + 0.003), (0, 0, 1), keep_positive=True)
    arms.sort(key=lambda arm: sum(v.co.x for v in arm))
    arm_data = []
    for side, sleeve in zip("RL", arms):
        shoulder = point_on_bone("Shoulder_" + side)
        elbow = point_on_bone("Elbow_" + side)
        wrist = point_on_bone("Wrist_" + side)
        arm_mesh = isolated_copy(raw, sleeve)
        cuff_point = elbow.lerp(wrist, 0.401)
        bisect(arm_mesh, cuff_point, (wrist - elbow).normalized(), keep_positive=False)
        arm_data.append((side, shoulder, elbow, wrist, arm_mesh))
    loops_before = boundary_loops([edge for edge in shell.edges if edge.is_boundary])
    log("upper boundaries", [(len(loop), tuple(round(c, 3) for c in sum((v.co for v in loop), Vector()) / len(loop))) for loop in loops_before])
    waist_loop = min(loops_before, key=lambda loop: sum(v.co.z for v in loop) / len(loop))
    assert len(loops_before) == 2, "doublet neckline and waist must remain open"
    for vertex in shell.verts:
        adjust_upper(vertex)
    oval_cut(shell)
    log_boundaries("oval cut", shell)
    report = {}
    for side, shoulder, elbow, wrist, arm_mesh in arm_data:
        sleeve_loops = boundary_loops([e for e in arm_mesh.edges if e.is_boundary])
        assert len(sleeve_loops) == 1, (side, [len(loop) for loop in sleeve_loops])
        for vertex in arm_mesh.verts:
            vertex.co = adjust_sleeve(vertex.co, shoulder, elbow, wrist, side)
        transfer_geometry(shell, arm_mesh)
        arm_mesh.free()
    leotard = append_object(WORK / "aerobics.blend", "AER_Leotard")
    lower_weights = sl.SkinSource(leotard)
    base = world_bmesh(leotard)
    tags = base.faces.layers.int.get("AER_Region")
    bmesh.ops.delete(base, geom=[face for face in base.faces if face[tags] >= 3], context="FACES")
    bisect(base, (0, 0, WAIST - 0.003), (0, 0, 1), keep_positive=False)
    pelvis_loops = boundary_loops([edge for edge in base.edges if edge.is_boundary])
    assert len(pelvis_loops) == 3, [len(loop) for loop in pelvis_loops]
    pelvis_waist = max(pelvis_loops, key=lambda loop: sum(v.co.z for v in loop) / len(loop))
    for vertex in base.verts:
        lower_shape(vertex)
    lower_vertices = transfer_geometry(shell, base)
    leg_loops = [[lower_vertices[v] for v in loop] for loop in pelvis_loops if loop is not pelvis_waist]
    report["leg_openings_z"] = [[round(min(v.co.z for v in loop), 4), round(max(v.co.z for v in loop), 4)] for loop in leg_loops]
    lower_waist = [lower_vertices[v] for v in pelvis_waist]
    report["waist_seam_longest_mm"] = round(1000 * sew(shell, waist_loop, lower_waist, waist_centre(WAIST), Vector((0, 1, 0)), Vector((1, 0, 0)), 0), 2)
    log_boundaries("waist sewn", shell)
    for loop in leg_loops:
        for vertex in loop:
            for edge in vertex.link_edges:
                if edge.is_boundary:
                    for face in edge.link_faces:
                        face.material_index = 1
    base.free()
    raw.free()
    bmesh.ops.recalc_face_normals(shell, faces=list(shell.faces))
    bmesh.ops.triangulate(shell, faces=list(shell.faces))
    bmesh.ops.subdivide_edges(shell, edges=list(shell.edges), cuts=1, use_grid_fill=True)
    for _ in range(3):
        for vertex in shell.verts:
            if vertex.co.z > 1.56 or abs(vertex.co.x) > .128:
                continue
            hit, normal, _, _ = skin.tree.find_nearest(vertex.co)
            if hit is None:
                continue
            shoulder = cubic(.115, .22, abs(vertex.co.x))
            cuff = cubic(.405, .446, abs(vertex.co.x))
            margin = .0045 + .002 * shoulder - .0055 * cuff
            below = margin - (vertex.co - hit).dot(normal)
            if below > 0:
                vertex.co += below * normal
    bmesh.ops.recalc_face_normals(shell, faces=list(shell.faces))
    for face in shell.faces:
        face.smooth = True
    remaining = boundary_loops([edge for edge in shell.edges if edge.is_boundary])
    report["openings_before_thickness"] = [len(loop) for loop in remaining]
    assert len(remaining) == 6, report
    sleeve_coll = collection("MM_Bodysuit")
    obj = bpy.data.objects.new("MM_Suit", bpy.data.meshes.new("MM_Suit"))
    sleeve_coll.objects.link(obj)
    obj.data.materials.append(material("MM Ivory knit", IVORY))
    obj.data.materials.append(material("MM Ivory binding", BINDING))
    shell.to_mesh(obj.data)
    shell.free()
    thick = obj.modifiers.new("Knit and enclosed cut edges", "SOLIDIFY")
    thick.thickness = 0.0012
    thick.offset = -1
    thick.use_even_offset = False
    thick.thickness_clamp = 0.65
    thick.material_offset_rim = 1
    for source in imported:
        bpy.data.objects.remove(source, do_unlink=True)
    bpy.data.objects.remove(leotard, do_unlink=True)
    weights = []
    for vertex in obj.data.vertices:
        point = vertex.co
        if point.z < WAIST - 0.023:
            weight = sl.finish(lower_weights.weights_at(point))
        elif abs(point.x) > 0.19 or point.z > 1.51:
            weight = mix_weights(raw_weights.weights_at(point), skin.weights_at(point), 0.24)
        else:
            weight = mix_weights(lower_weights.weights_at(point), skin.weights_at(point), cubic(WAIST - .023, WAIST + .028, point.z))
        weights.append(weight)
    sl.bind(obj, rig, weights)
    return obj, sleeve_coll, report


def cut_gauntlets():
    source = append_object(WORK / "mosh-pit-pre-cutoffs-redo.blend", "MP_Glove")
    neutral_weights = sl.vertex_weights(source)
    coll = collection("MM_Gauntlets")
    leather = material("MM Blue leather", BLUE)
    cuff = material("MM Blue doubled cuff", CUFF)
    built = []
    for side in "RL":
        data = source.data.copy()
        data.transform(source.matrix_world)
        if side == "L":
            data.transform(Matrix.Diagonal((-1, 1, 1, 1)))
            data.flip_normals()
        data.materials.clear()
        data.materials.append(leather)
        data.materials.append(cuff)
        tag = data.attributes.get("MP_Region")
        for face in data.polygons:
            face.material_index = int(tag.data[face.index].value == 99)
            face.use_smooth = True
        glove = bpy.data.objects.new("MM_Gauntlet_" + side, data)
        coll.objects.link(glove)
        if side == "R":
            weights = neutral_weights
        else:
            weights = [{mirror_bone(name): weight for name, weight in groups.items()} for groups in neutral_weights]
        sl.bind(glove, rig, weights)
        built.append(glove)
    bpy.data.objects.remove(source, do_unlink=True)
    return built


def rear_closure(suit, coll):
    """Seat the narrow welt on the donor's back, with a flat eye at the collar."""
    points, faces = ml.world_mesh(suit, triangles=True)
    surface = BVHTree.FromPolygons(points, faces, all_triangles=True)

    def back(x, z, lift):
        hit, normal, _, _ = surface.ray_cast(Vector((x, -0.35, z)), Vector((0, 1, 0)), 0.6)
        if hit is None or hit.y > 0.020:
            return None
        return hit + Vector((0, -lift, 0))

    rows = []
    for i in range(86):
        height = 1.131 + 0.448 * i / 85
        row = [back(x, height, lift) for x, lift in ((-0.004, .0004), (-.001, .0012), (.001, .0012), (.004, .0004))]
        if all(p is not None for p in row):
            rows.append(row)
    part = ml.Part()
    part.verts = [point for row in rows for point in row]
    for j in range(len(rows) - 1):
        for i in range(3):
            a = j * 4 + i
            part.faces.append((a, a + 1, a + 5, a + 4))
            part.tags.append(int(i == 1))
    # Small rounded rectangular eye, captured by the slider and flat against the neckband.
    top = rows[-1][1]
    centre = top + Vector((.001, -.0022, -.008))
    loop = []
    for angle in [math.tau * i / 20 for i in range(20)]:
        loop.append(centre + Vector((.0026 * math.cos(angle), 0, .005 * math.sin(angle))))
    start = len(part.verts)
    for i, point in enumerate(loop):
        tangent = (loop[(i + 1) % len(loop)] - loop[i - 1]).normalized()
        axis = tangent.cross(Vector((0, -1, 0)))
        for j in range(8):
            angle = math.tau * j / 8
            part.verts.append(point + .0007 * (math.cos(angle) * axis + Vector((0, -math.sin(angle), 0))))
    for i in range(20):
        for j in range(8):
            part.faces.append((start + i * 8 + j, start + i * 8 + (j + 1) % 8,
                               start + ((i + 1) % 20) * 8 + (j + 1) % 8, start + ((i + 1) % 20) * 8 + j))
            part.tags.append(2)
    closure = bpy.data.objects.new("MM_BackClosure", bpy.data.meshes.new("MM_BackClosure"))
    coll.objects.link(closure)
    closure.data.from_pydata(part.verts, [], part.faces)
    for color_name, color in (("MM Welt knit", BINDING), ("MM Zipper gap", (.32, .27, .21, 1)), ("MM Zipper eye", (.45, .40, .30, 1))):
        closure.data.materials.append(material(color_name, color))
    for face, tag in zip(closure.data.polygons, part.tags):
        face.material_index = tag
        face.use_smooth = True
    source = sl.SkinSource(suit)
    sl.bind(closure, rig, [sl.finish(source.weights_at(point)) for point in part.verts])
    return closure


def fit_report(suit, gloves, report):
    bpy.context.view_layer.update()
    meshes = {obj.name: ml.world_mesh(obj, triangles=True) for obj in [suit, *gloves]}
    own, overlap = ml.crossings(meshes)
    report["rest_crossings"] = {"self": own, "between": {" / ".join(pair): count for pair, count in overlap.items()}}
    for name, (points, faces) in meshes.items():
        offsets = ml.skin_offsets(points, skin.tree)
        report[name] = {"vertices": len(points), "triangles": len(faces), "offset_min_mm": round(float(offsets.min()), 2),
                        "below_skin_over_1mm": int((offsets < -1).sum())}
    REPORT.mkdir(parents=True, exist_ok=True)
    (REPORT / "standard-fit.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    log(json.dumps(report))


if __name__ == "__main__":
    suit, suit_collection, info = build_suit()
    gloves = cut_gauntlets()
    rear_closure(suit, suit_collection)
    fit_report(suit, gloves, info)
    bpy.ops.wm.save_as_mainfile(filepath=str(WORK / "might-maiden-suit-standard.blend"), compress=True)
