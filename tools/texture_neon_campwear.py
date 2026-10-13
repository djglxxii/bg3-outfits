"""Bake fabric detail into the Neon campwear originals.

Status: experimental and paused. Read docs/validation.md ("Neon campwear
appearance pass") before running: the first run needs the original Neon UVs.

Run with tools/bin/blender.cmd --background --python-exit-code 1 --python
tools/texture_neon_campwear.py. Each garment is re-unwrapped without overlaps,
then position, normal, part and occlusion are baked from the fitted rest pose.
Knit, seams, hems, folds and sneaker construction are computed in 3D and written
as BG3 BM/NM/PM/MSK maps. Cloth that folds inward or through itself (underarms,
gusset, seat cleft) is relaxed away from the body; garment edges, binding, laces
and skin weights are unchanged.

The vanilla body is loaded only as a local occluder and review mannequin; it is
never saved into source files. Facts used here, checked against vanilla
HUM_F_ARM_ChainShirt_A_Pants maps and readback of vanilla/garment GR2 frames:
NM stores tangent X in alpha, DirectX-style Y in green and Z in blue; PM stores
metalness in red, roughness in green and white in blue.
"""
from pathlib import Path
import heapq
import json
import math
import sys
import bpy
import bmesh
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "reference/game/bodies/HUM_F/HUM_F_reference.blend"
SIZE = 2048
MARGIN = 16
TAU = math.tau
PARTS = {"cloth": 0, "binding": 1, "waistband": 2, "upper": 3, "sole": 4, "collar": 5, "lace": 6}
# Dye-region IDs used by the original maps and material.json; unchanged here.
SECONDARY, PRIMARY, LEATHER, UNDYED = (1, 0, 0), (1, 0.5, 0), (0, 0, 1), (0, 0, 0)
FRONT = 1.0  # +Y is forward: the toes and Toes_L bone lie on +Y.


def source_path(slug):
    return ROOT / "projects" / slug / "art/source/HUM_F.blend"


def open_source(slug):
    bpy.ops.wm.open_mainfile(filepath=str(source_path(slug)))
    scene = bpy.context.scene
    obj = next(o for o in scene.objects if o.type == "MESH")
    rig = next(o for o in scene.objects if o.type == "ARMATURE")
    return scene, obj, rig


def classify(slug, uvs):
    def at(u, v):
        return np.allclose(uvs, (u, v), atol=1e-4)
    if slug == "neon-leotard":
        return "binding" if at(0.02, 0.985) else "cloth"
    if at(0.75, 0.91):
        return "waistband"
    if at(0.90, 0.33):
        return "collar"
    if at(0.98, 0.42):
        return "lace"
    if uvs[:, 1].max() <= 0.051 and uvs[:, 0].min() >= 0.64:
        return "sole"
    if uvs[:, 0].min() >= 0.64 and uvs[:, 1].max() < 0.5:
        return "upper"
    return "cloth"


def tag_parts(slug, obj):
    """Label connected components from the original UV layout before re-unwrapping."""
    if "neon_part" in obj.data.attributes:  # Already tagged; the original UVs are gone.
        values = np.zeros(len(obj.data.polygons))
        obj.data.attributes["neon_part"].data.foreach_get("value", values)
        names = {v: k for k, v in PARTS.items()}
        return {names[int(v)]: int(c) for v, c in zip(*np.unique(values, return_counts=True))}
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    uv = bm.loops.layers.uv.active
    layer = bm.faces.layers.float.new("neon_part")
    seen, counts = set(), {}
    for face in bm.faces:
        if face.index in seen:
            continue
        stack, component = [face], []
        seen.add(face.index)
        while stack:
            current = stack.pop()
            component.append(current)
            for vertex in current.verts:
                for other in vertex.link_faces:
                    if other.index not in seen:
                        seen.add(other.index)
                        stack.append(other)
        part = classify(slug, np.array([loop[uv].uv[:] for f in component for loop in f.loops]))
        counts[part] = counts.get(part, 0) + 1
        for f in component:
            f[layer] = PARTS[part]
    bm.to_mesh(obj.data)
    bm.free()
    expected = {"binding"} if slug == "neon-leotard" else {"waistband", "upper", "sole", "collar", "lace"}
    if counts.get("cloth") != 1 or set(counts) - {"cloth"} != expected:
        raise RuntimeError(f"{slug}: unexpected garment components {counts}")
    return counts


def hem_distance(obj):
    """Surface distance from the open edges of the main cloth, as a point attribute."""
    mesh = obj.data
    part = np.zeros(len(mesh.polygons))
    mesh.attributes["neon_part"].data.foreach_get("value", part)
    cloth_vertices = set()
    edge_faces = {}
    for polygon, p in zip(mesh.polygons, part):
        if p == PARTS["cloth"]:
            cloth_vertices.update(polygon.vertices)
            for key in polygon.edge_keys:
                edge_faces[key] = edge_faces.get(key, 0) + 1
    neighbours = {}
    for (a, b) in edge_faces:
        length = (mesh.vertices[a].co - mesh.vertices[b].co).length
        neighbours.setdefault(a, []).append((b, length))
        neighbours.setdefault(b, []).append((a, length))
    distance = np.full(len(mesh.vertices), 1.0)
    queue = []
    for (a, b), count in edge_faces.items():
        if count == 1:
            for v in (a, b):
                if distance[v] > 0:
                    distance[v] = 0.0
                    queue.append((0.0, v))
    heapq.heapify(queue)
    while queue:
        d, v = heapq.heappop(queue)
        if d > distance[v]:
            continue
        for other, length in neighbours.get(v, ()):
            if d + length < distance[other]:
                distance[other] = d + length
                heapq.heappush(queue, (d + length, other))
    attribute = mesh.attributes.get("neon_hem") or mesh.attributes.new("neon_hem", "FLOAT", "POINT")
    attribute.data.foreach_set("value", distance.astype(np.float32))


def body_tree():
    """BVH of the rest-pose vanilla body. The body is purged before any save."""
    with bpy.data.libraries.load(str(REFERENCE), link=False) as (source, target):
        target.objects = [name for name in source.objects if name == "HUM_F_NKD_Body_A_Mesh"]
    body = target.objects[0]
    matrix = body.matrix_world.copy()
    tree = BVHTree.FromPolygons([matrix @ v.co for v in body.data.vertices],
                                [tuple(p.vertices) for p in body.data.polygons])
    bpy.data.objects.remove(body, do_unlink=True)
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    return tree


def upper_envelope(s, w):
    """Upper convex hull of a sampled profile: the line taut fabric takes over hollows."""
    hull = []
    for point in zip(s, w):
        while len(hull) >= 2 and ((hull[-1][0] - hull[-2][0]) * (point[1] - hull[-2][1]) -
                                  (hull[-1][1] - hull[-2][1]) * (point[0] - hull[-2][0])) >= 0:
            hull.pop()
        hull.append(point)
    return np.array(hull)


class Bridges:
    """Convex spans over body hollows, sampled by ray casts on a 3 mm grid.

    Cleavage (front, across), bust to shoulder (front, vertical) and seat cleft
    (back, across). Regions avoid the arms and the gap between the thighs.
    """
    STEP = 0.003

    def __init__(self, tree):
        self.spans = []
        xs = np.arange(-0.10, 0.10 + 1e-9, self.STEP)
        for z in np.arange(1.12, 1.40, self.STEP):  # cleavage
            self.add(tree, "front", "across", z, xs, lambda x, z=z: ((x, FRONT, z), (0, -FRONT, 0)), 0.09)
        for x in np.arange(-0.10, 0.10 + 1e-9, self.STEP):  # bust to collarbone
            zs = np.arange(1.12, 1.50, self.STEP)
            self.add(tree, "front", "down", x, zs, lambda z, x=x: ((x, FRONT, z), (0, -FRONT, 0)), 0.10)
        for z in np.arange(0.965, 1.16, self.STEP):  # seat cleft
            self.add(tree, "back", "across", z, xs, lambda x, z=z: ((x, -FRONT, z), (0, FRONT, 0)), 0.07)

    def add(self, tree, side, axis, key, samples, ray, reach):
        hits = []
        for value in samples:
            origin, direction = ray(value)
            hit = tree.ray_cast(origin, direction, 2.0)[0]
            if hit is not None:
                hits.append((value, hit.y * (FRONT if side == "front" else -FRONT)))
        if len(hits) >= 3:
            hull = upper_envelope(*zip(*hits))
            self.spans.append((side, axis, key, hull, reach))

    def push(self, position, clearance, facing):
        """Move a point out to the taut span plus clearance when it lies in a hollow.

        facing is the rest normal's forward component; side walls are never pulled
        forward, except in the cleavage and seat cleft whose walls face sideways.
        """
        x, y, z = position
        for side, axis, key, hull, reach in self.spans:
            if abs((z if axis == "across" else x) - key) > self.STEP / 2:
                continue
            if side == "front" and facing < 0.35 and abs(x) > 0.05 or side == "back" and facing > 0.2:
                continue
            along = x if axis == "across" else z
            if side == "front" and y * FRONT < 0.02 or side == "back" and y * FRONT > -0.02:
                continue
            if axis == "across" and abs(x) > reach or along < hull[0, 0] or along > hull[-1, 0]:
                continue
            outward = (FRONT if side == "front" else -FRONT)
            target = np.interp(along, hull[:, 0], hull[:, 1]) + clearance
            if y * outward < target:
                position.y = target * outward
        return position


def cloth_defects(obj, tree, part):
    mesh = obj.data
    cloth = [p for p, value in zip(mesh.polygons, part) if value == PARTS["cloth"]]
    inward = [p.index for p in cloth if p.normal.dot(tree.find_nearest(p.center)[1]) < -0.2]
    own = BVHTree.FromPolygons([v.co for v in mesh.vertices], [tuple(p.vertices) for p in cloth])
    crossing = set()
    for a, b in own.overlap(own):
        pa, pb = cloth[a], cloth[b]
        if a < b and not set(pa.vertices) & set(pb.vertices):
            crossing.update((pa.index, pb.index))
    return set(inward), crossing


def relax_folds(obj, tree, clearance):
    """Smooth folded cloth outward so it bridges hollows instead of pinching into them."""
    bridges = Bridges(tree)
    mesh = obj.data
    part = np.zeros(len(mesh.polygons))
    mesh.attributes["neon_part"].data.foreach_get("value", part)
    inward, crossing = cloth_defects(obj, tree, part)
    before = {"inward_faces": len(inward), "self_intersecting_faces": len(crossing)}
    edge_faces, neighbours = {}, {}
    for polygon, value in zip(mesh.polygons, part):
        if value == PARTS["cloth"]:
            for a, b in polygon.edge_keys:
                edge_faces[(a, b)] = edge_faces.get((a, b), 0) + 1
                neighbours.setdefault(a, set()).add(b)
                neighbours.setdefault(b, set()).add(a)
    # Open edges slide only along themselves, so leg and arm openings keep their line.
    edge_ring = {}
    for (a, b), count in edge_faces.items():
        if count == 1:
            edge_ring.setdefault(a, set()).add(b)
            edge_ring.setdefault(b, set()).add(a)
    region = {v for i in inward | crossing for v in mesh.polygons[i].vertices}
    facing = {v: mesh.vertices[v].normal.y * FRONT for v in neighbours}
    bridged = {v for v in neighbours if (bridges.push(mesh.vertices[v].co.copy(), clearance, facing[v]) -
                                         mesh.vertices[v].co).length > 1e-6}
    region |= bridged
    for _ in range(4):
        region |= {n for v in region for n in neighbours.get(v, ())}
    movable = sorted(region)
    original = {v: mesh.vertices[v].co.copy() for v in edge_ring}
    co = {v: mesh.vertices[v].co.copy() for v in neighbours}
    for _ in range(80):
        moved = {}
        for v in movable:
            ring, factor = (edge_ring[v], 0.3) if v in edge_ring else (neighbours[v], 0.5)
            average = sum((co[n] for n in ring), co[v] * 0) / len(ring)
            moved[v] = co[v].lerp(average, factor)
        for v, position in moved.items():
            hit, normal, _, _ = tree.find_nearest(position)
            signed = (position - hit).dot(normal)
            position = hit + normal * clearance if signed < clearance else position
            co[v] = bridges.push(position, clearance, facing[v])
    for v in movable:
        mesh.vertices[v].co = co[v]
    # Binding piping was built on the open edges; carry it with the edge it covers.
    shifted = [v for v in movable if v in edge_ring and (co[v] - original[v]).length > 1e-7]
    if shifted:
        lookup = KDTree(len(original))
        for v, position in original.items():
            lookup.insert(position, v)
        lookup.balance()
        binding = {v for polygon, value in zip(mesh.polygons, part)
                   if value == PARTS["binding"] for v in polygon.vertices}
        for v in binding:
            _, nearest, distance = lookup.find(mesh.vertices[v].co)
            if distance < 0.01:
                mesh.vertices[v].co += co[nearest] - original[nearest]
    mesh.update()
    inward, crossing = cloth_defects(obj, tree, part)
    return {"before": before, "after": {"inward_faces": len(inward), "self_intersecting_faces": len(crossing)},
            "relaxed_vertices": len(movable), "bridged_vertices": len(bridged)}


def unwrap(obj):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.004,
                             area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.pack_islands(rotate=True, margin=0.004)
    bpy.ops.object.mode_set(mode="OBJECT")
    mesh = obj.data
    mesh.calc_loop_triangles()
    uv = np.zeros(len(mesh.loops) * 2)
    mesh.uv_layers.active.data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    uv_area = world_area = 0.0
    for tri in mesh.loop_triangles:
        a, b, c = (uv[i] for i in tri.loops)
        uv_area += abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])) / 2
        world_area += tri.area
    if uv.min() < 0 or uv.max() > 1:
        raise RuntimeError("Packed UVs left the 0-1 tile")
    return {"uv_coverage": round(uv_area, 3), "texels_per_metre": round(SIZE * math.sqrt(uv_area / world_area))}


def export_glb(slug, obj, rig):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    rig.select_set(True)
    bpy.context.view_layer.objects.active = obj
    output = ROOT / "projects" / slug / "art/mesh/HUM_F.glb"
    result = bpy.ops.export_scene.gltf(filepath=str(output), export_format="GLB", export_materials="NONE",
                                       use_selection=True, use_active_scene=True, export_tangents=True,
                                       export_animations=False)
    assert result == {"FINISHED"}, result


# ----------------------------------------------------------------------------- baking

def new_image(name, float_buffer=True):
    image = bpy.data.images.new(name, SIZE, SIZE, alpha=True, float_buffer=float_buffer)
    image.colorspace_settings.name = "Non-Color"
    image.generated_color = (0, 0, 0, 0)
    return image


def bake(obj, name, kind, build=None, margin=MARGIN):
    image = new_image("bake_" + name)
    material = bpy.data.materials.new("bake_" + name)
    material.use_nodes = True
    nodes, links = material.node_tree.nodes, material.node_tree.links
    nodes.clear()
    output = nodes.new("ShaderNodeOutputMaterial")
    if build:
        emission = nodes.new("ShaderNodeEmission")
        links.new(build(nodes, links), emission.inputs["Color"])
        links.new(emission.outputs[0], output.inputs["Surface"])
    else:
        diffuse = nodes.new("ShaderNodeBsdfDiffuse")
        links.new(diffuse.outputs[0], output.inputs["Surface"])
    texture = nodes.new("ShaderNodeTexImage")
    texture.image = image
    nodes.active = texture
    obj.data.materials.clear()
    obj.data.materials.append(material)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.bake(type=kind, margin=margin, margin_type="EXTEND", use_clear=True, target="IMAGE_TEXTURES")
    return np.array(image.pixels[:], dtype=np.float32).reshape(SIZE, SIZE, 4)


def geometry(output, offset, scale=1.0):
    def build(nodes, links):
        node = nodes.new("ShaderNodeNewGeometry")
        math_node = nodes.new("ShaderNodeVectorMath")
        math_node.operation = "MULTIPLY_ADD"
        math_node.inputs[1].default_value = (scale, scale, scale)
        math_node.inputs[2].default_value = (offset, offset, offset)
        links.new(node.outputs[output], math_node.inputs[0])
        return math_node.outputs[0]
    return build


def attribute(name):
    def build(nodes, links):
        node = nodes.new("ShaderNodeAttribute")
        node.attribute_name = name
        return node.outputs["Fac"]
    return build


def white(nodes, links):
    node = nodes.new("ShaderNodeRGB")
    node.outputs[0].default_value = (1, 1, 1, 1)
    return node.outputs[0]


def load_body():
    with bpy.data.libraries.load(str(REFERENCE), link=False) as (source, target):
        target.objects = [name for name in source.objects if name == "HUM_F_NKD_Body_A_Mesh"]
    body = target.objects[0]
    matrix = body.matrix_world.copy()
    body.parent = None
    body.matrix_world = matrix
    for modifier in list(body.modifiers):
        body.modifiers.remove(modifier)  # Rest pose: the stored mesh is already the bind pose.
    bpy.context.scene.collection.objects.link(body)
    return body


def bake_all(obj):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 1
    scene.render.bake.use_selected_to_active = False
    body = load_body()
    data = {"coverage": bake(obj, "coverage", "EMIT", white, margin=0)[:, :, 0] > 0.5,
            "position": bake(obj, "position", "EMIT", geometry("Position", 1.0))[:, :, :3] - 1.0,
            "normal": bake(obj, "normal", "EMIT", geometry("Normal", 0.5, 0.5))[:, :, :3] * 2 - 1,
            "part": np.rint(bake(obj, "part", "EMIT", attribute("neon_part"), margin=0)[:, :, 0]),
            "hem": bake(obj, "hem", "EMIT", attribute("neon_hem"))[:, :, 0]}
    scene.cycles.samples = 96
    scene.world.light_settings.distance = 0.09
    data["ao"] = bake(obj, "ao", "AO")[:, :, 0]
    bpy.data.objects.remove(body, do_unlink=True)
    return data


# ----------------------------------------------------------------------------- procedural detail

def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def gauss(x, width):
    return np.exp(-(x / width) ** 2)


def lattice(ix, iy, iz, seed):
    h = (ix.astype(np.int64).view(np.uint64) * np.uint64(73856093)) ^ \
        (iy.astype(np.int64).view(np.uint64) * np.uint64(19349663)) ^ \
        (iz.astype(np.int64).view(np.uint64) * np.uint64(83492791)) ^ np.uint64(seed * 2654435761 % 2**32)
    h = (h ^ (h >> np.uint64(13))) * np.uint64(1274126177)
    return ((h ^ (h >> np.uint64(16))) & np.uint64(0xFFFF)).astype(np.float32) / 65535.0


def value_noise(p, seed):
    floor = np.floor(p)
    t = p - floor
    t = t * t * (3 - 2 * t)
    i = floor.astype(np.int64)
    total = np.zeros(len(p), dtype=np.float32)
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = ((t[:, 0] if dx else 1 - t[:, 0]) * (t[:, 1] if dy else 1 - t[:, 1]) *
                     (t[:, 2] if dz else 1 - t[:, 2]))
                total += w * lattice(i[:, 0] + dx, i[:, 1] + dy, i[:, 2] + dz, seed)
    return total * 2 - 1


def fbm(p, frequency, octaves=3, seed=0):
    total = np.zeros(len(p), dtype=np.float32)
    amplitude, norm = 1.0, 0.0
    for octave in range(octaves):
        total += amplitude * value_noise(p * frequency * 2 ** octave, seed + octave * 31)
        norm += amplitude
        amplitude *= 0.5
    return total / norm


def centre_line(obj, select, bins=60):
    """Mid-point of the garment cross-section by height, for angles around the body or a leg."""
    co = np.array([v.co[:] for v in obj.data.vertices])
    co = co[select(co)]
    edges = np.linspace(co[:, 2].min(), co[:, 2].max(), bins + 1)
    z, x, y, r = [], [], [], []
    for lo, hi in zip(edges, edges[1:]):
        ring = co[(co[:, 2] >= lo) & (co[:, 2] <= hi)]
        if len(ring) < 8:
            continue
        z.append((lo + hi) / 2)
        x.append((ring[:, 0].min() + ring[:, 0].max()) / 2)
        y.append((ring[:, 1].min() + ring[:, 1].max()) / 2)
        r.append(((ring[:, 0].max() - ring[:, 0].min()) + (ring[:, 1].max() - ring[:, 1].min())) / 4)
    return (lambda q: np.interp(q, z, x)), (lambda q: np.interp(q, z, y)), (lambda q: np.interp(q, z, r))


def dashes(coordinate, period, duty=0.55):
    return smoothstep(duty - 0.12, duty, 0.5 + 0.5 * np.cos(TAU * coordinate / period))


def leotard_detail(P, N, part, hem, obj):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    cx, cy, radius = centre_line(obj, lambda co: np.ones(len(co), bool))
    dx, dy = x - cx(z), y - cy(z)
    rho = np.hypot(dx, dy)
    theta = np.arctan2(dx, dy)  # zero at the front
    cloth = part == PARTS["cloth"]
    front = smoothstep(0.1, 0.6, N[:, 1] * FRONT)
    back = smoothstep(0.1, 0.6, -N[:, 1] * FRONT)
    period = 0.0048  # 1x1 rib knit, coarse enough to survive mip levels at 2048
    around = np.abs(np.cos(math.pi * theta * radius(z) / period)) ** 0.7
    across = np.abs(np.cos(math.pi * x / period)) ** 0.7  # crotch and shoulder tops
    vertical = smoothstep(0.035, 0.075, rho) * (1 - smoothstep(0.55, 0.8, np.abs(N[:, 2])))
    rib = vertical * around + (1 - vertical) * across
    H = 0.00024 * rib
    H += 0.00025 * fbm(P, 45, 3, 1)
    seam = np.zeros(len(P), dtype=np.float32)
    # Side seams below the armholes, shoulder seams across the straps, gusset seams.
    side = rho * np.abs(np.abs(theta) - math.pi / 2)
    seam = np.maximum(seam, gauss(side, 0.0013) * (z < 1.335))
    shoulder = np.where(z > 1.42, np.abs(dy), 1.0)
    seam = np.maximum(seam, gauss(shoulder, 0.0013))
    gusset = (z < 0.99) & (np.abs(x) < 0.05)
    for offset in (0.035, -0.045):
        seam = np.maximum(seam, gauss(np.where(gusset, dy - offset, 1), 0.0013))
    allowance = gauss(side - 0.003, 0.0016) * (z < 1.335)
    stitch_side = gauss(side - 0.0034, 0.0005) * dashes(z, 0.003) * (z < 1.335)
    H += -0.00055 * seam + 0.0002 * allowance + 0.00008 * stitch_side
    # Binding is sewn on with one stitch row just inside the edge.
    binding_stitch = gauss(hem - 0.0045, 0.0007) * cloth
    H += -0.00025 * binding_stitch + 0.00012 * smoothstep(0.0045, 0.002, hem) * cloth
    # Tension from the hips toward the gusset, and soft compression at the small of the back.
    pull = gauss(z - 1.04, 0.035) * smoothstep(0.03, 0.08, np.abs(dx)) * front
    H += 0.00045 * pull * np.sin(TAU * (z - 0.45 * np.abs(dx)) / 0.022 + 1.6 * fbm(P, 30, 2, 2))
    small = gauss(z - 1.15, 0.03) * back
    H += 0.0004 * small * np.sin(TAU * z / 0.014 + 2.0 * fbm(P, 25, 2, 3)) * (0.6 + 0.4 * fbm(P, 12, 2, 4))
    binding = part == PARTS["binding"]
    H = np.where(binding, 0.00006 * fbm(P, 400, 2, 5), H)
    tone = 0.87 * (1 + 0.035 * (rib - 0.6) * cloth) * (1 + 0.015 * fbm(P, 20, 3, 6))
    tone *= 1 - 0.10 * seam - 0.05 * binding_stitch
    rough = np.where(binding, 0.64, 0.73 + 0.05 * (1 - rib) + 0.03 * fbm(P, 30, 2, 7) + 0.06 * seam)
    mask = np.where(binding[:, None], PRIMARY, SECONDARY)
    return H, tone, rough, np.zeros(len(P)), mask


def leggings_detail(P, N, part, hem, obj, rig):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    side = np.where(x >= 0, 1.0, -1.0)
    knee = (rig.matrix_world @ rig.data.bones["Knee_L"].head_local).z
    left_x, left_y, _ = centre_line(obj, lambda co: (co[:, 0] > 0.01) & (co[:, 2] < 0.93) & (co[:, 2] > 0.13))
    lx, ly = left_x(z), left_y(z)
    lx = side * lx  # The legs are mirror images.
    dx, dy = x - lx, y - ly
    theta = np.arctan2(dx * side, dy)  # zero at the front, positive toward the outside
    rho = np.hypot(dx, dy)
    cloth = part == PARTS["cloth"]
    leg = cloth & (z < 0.93)
    front = smoothstep(0.1, 0.6, N[:, 1] * FRONT)
    back = smoothstep(0.1, 0.6, -N[:, 1] * FRONT)
    H = 0.00005 * fbm(P, 600, 2, 11) + 0.00008 * fbm(P, 35, 3, 12)
    # Flatlock inseam down the inside of each leg, and rise seams front and back.
    inseam = rho * np.abs(np.abs(theta) - math.pi / 2) * (theta < 0) + 1.0 * (theta >= 0)
    inseam = np.where(leg, inseam, 1.0)
    rise = np.where(cloth & (z > 0.90) & (np.abs(N[:, 0]) < 0.6), np.abs(x), 1.0)
    seam_distance = np.minimum(inseam, rise)
    seam = gauss(seam_distance, 0.0013)
    along = np.where(rise < inseam, z * 0.6 + y * 0.4, z)
    flatlock = (seam_distance < 0.0032) * (0.5 + 0.5 * np.cos(TAU * (along / 0.0028 + seam_distance / 0.0028)))
    H += -0.00035 * seam + 0.00010 * flatlock
    # Twin-needle ankle hems with a turned-up double layer.
    ankle = cloth & (z < 0.30)
    circumference = theta * np.maximum(rho, 0.02)
    twin = (gauss(hem - 0.010, 0.0006) + gauss(hem - 0.016, 0.0006)) * dashes(circumference, 0.0035)
    turn = smoothstep(0.024, 0.020, hem)
    H += ankle * (0.00010 * twin + 0.00025 * turn - 0.00015 * gauss(hem - 0.022, 0.0012))
    # Bunching above the sneakers, creases behind the knees, hip and seat pull lines.
    bunch = smoothstep(0.24, 0.14, z) * leg * (0.45 + 0.55 * smoothstep(-0.3, 0.5, fbm(P, 18, 2, 13)))
    H += 0.0007 * bunch * np.sin(TAU * (z + 0.007 * np.sin(1.5 * theta + 1.3 * side)) / 0.021 +
                                 3.0 * fbm(P, 14, 2, 25))
    knee_back = gauss(z - (knee - 0.01), 0.025) * back * leg * smoothstep(-0.2, 0.4, fbm(P, 20, 2, 26))
    H += 0.0004 * knee_back * np.sin(TAU * (z - 0.25 * np.abs(dx)) / 0.02 + 2.5 * fbm(P, 22, 2, 14))
    knee_front = gauss(z - (knee + 0.02), 0.04) * front * leg
    H += 0.0003 * knee_front * fbm(P, 60, 2, 15)
    groin = gauss(z - 0.92, 0.03) * front * cloth
    H += 0.0003 * groin * np.sin(TAU * (z + 0.5 * np.abs(x)) / 0.02 + 1.2 * fbm(P, 30, 2, 16))
    seat = gauss(z - 0.80, 0.03) * back * leg
    H += 0.0004 * seat * np.sin(TAU * (z - 0.35 * np.abs(dx)) / 0.018 + 1.2 * fbm(P, 30, 2, 17))
    # Elastic waistband: horizontal ribs and stitched edges.
    waistband = part == PARTS["waistband"]
    H = np.where(waistband, 0.00015 * np.abs(np.cos(math.pi * z / 0.0016)) - 0.0002 *
                 (gauss(z - 1.1065, 0.0005) + gauss(z - 1.1135, 0.0005)), H)
    tone = 0.90 * (1 + 0.015 * fbm(P, 20, 3, 18)) * (1 - 0.10 * seam) * (1 + 0.04 * flatlock * cloth)
    rough = 0.62 + 0.04 * fbm(P, 30, 2, 19) + 0.08 * seam + 0.04 * twin * ankle
    rough = np.where(waistband, 0.60, rough)
    metal = np.zeros(len(P))
    mask = np.tile(np.array(SECONDARY, dtype=np.float32), (len(P), 1))
    shoe = ~(cloth | waistband)
    if shoe.any():
        detail = sneaker_detail(P[shoe], N[shoe], part[shoe])
        for array, value in zip((H, tone, rough, metal, mask), detail):
            array[shoe] = value
    return H, tone, rough, metal, mask


def sneaker_detail(P, N, part):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    side = np.where(x >= 0, 1.0, -1.0)
    sx = x - side * 0.0987
    upper = (part == PARTS["upper"]) | (part == PARTS["collar"])
    sole = part == PARTS["sole"]
    lace = part == PARTS["lace"]
    top = smoothstep(0.2, 0.5, N[:, 2])
    H = 0.00005 * fbm(P, 500, 2, 21)
    tone = np.full(len(P), 0.93)
    rough = 0.55 + 0.05 * fbm(P, 60, 2, 22)
    metal = np.zeros(len(P))
    mask = np.tile(np.array(LEATHER, dtype=np.float32), (len(P), 1))
    # Toe cap overlay with a stitched edge and perforations.
    ellipse = np.sqrt(((y - 0.192) / 0.085) ** 2 + (sx / 0.062) ** 2 + (z / 0.075) ** 2)
    cap_edge = (ellipse - 1) * 0.075
    cap = smoothstep(0.0008, -0.0008, cap_edge)
    arc = np.arctan2(sx, y - 0.192) * 0.06
    cap_stitch = gauss(cap_edge + 0.0032, 0.0005) * dashes(arc + z, 0.003)
    holes = cap * (cap_edge < -0.009) * top
    grid = np.hypot(np.mod(sx + 0.0025, 0.005) - 0.0025, np.mod(y + 0.0025, 0.005) - 0.0025)
    perforation = holes * smoothstep(0.0011, 0.0007, grid)
    H += upper * (0.0004 * cap + 0.00012 * cap_stitch - 0.0004 * perforation)
    tone -= upper * (0.06 * cap_stitch + 0.40 * perforation)
    # Heel counter, foxing stitch above the sole, eyestay stitching and flex creases.
    counter_edge = y - (-0.096 + 0.15 * np.maximum(z - 0.03, 0))
    counter = smoothstep(0.0008, -0.0008, counter_edge)
    counter_stitch = gauss(counter_edge + 0.003, 0.0005) * dashes(z + sx, 0.003)
    foxing = gauss(z - 0.027, 0.0005) * dashes(y, 0.003)
    sole_join = gauss(z - 0.0215, 0.0008)
    eyestay = gauss(np.abs(sx) - 0.031, 0.0006) * top * (y > -0.015) * (y < 0.085) * dashes(y, 0.003)
    flex = gauss(y - 0.125, 0.015) * top * np.sin(TAU * y / 0.009 + 1.5 * fbm(P, 40, 2, 23))
    H += upper * (0.0004 * counter + 0.00012 * (counter_stitch + foxing + eyestay) - 0.0004 * sole_join + 0.0003 * flex)
    tone -= upper * 0.06 * (counter_stitch + foxing + eyestay)
    # Metal eyelets at each lace end.
    eyelet = np.full(len(P), 1.0)
    local = np.stack([sx, y, z], axis=1)
    for j in range(6):
        for s in (-1, 1):
            centre = np.array([s * 0.022, -0.004 + j * 0.014, 0.107 - j * 0.006])
            eyelet = np.minimum(eyelet, np.linalg.norm(local - centre, axis=1))
    rim = upper * smoothstep(0.0012, 0.0015, eyelet) * smoothstep(0.0028, 0.0024, eyelet)
    hole = upper * smoothstep(0.0013, 0.0010, eyelet)
    H += 0.0004 * rim - 0.0006 * hole
    tone = np.where(rim > 0.5, 0.62, np.where(hole > 0.5, 0.08, tone))
    metal = np.where(rim > 0.5, 1.0, metal)
    rough = np.where(rim > 0.5, 0.32, rough)
    mask = np.where((rim + hole)[:, None] > 0.5, UNDYED, mask)
    collar = part == PARTS["collar"]
    rough = np.where(collar, 0.62, rough)
    # Rubber sole: herringbone tread underneath, ridged sidewall.
    underside = smoothstep(-0.4, -0.7, N[:, 2])
    tread = smoothstep(0.32, 0.22, np.mod((y + 0.7 * np.abs(sx)) / 0.006, 1.0)) * underside
    ridges = (1 - underside) * np.abs(np.cos(math.pi * z / 0.004)) ** 2
    H = np.where(sole, -0.0008 * tread + 0.00025 * ridges + 0.00004 * fbm(P, 300, 2, 24), H)
    tone = np.where(sole, 0.86 - 0.22 * tread, tone)
    rough = np.where(sole, 0.86, rough)
    mask = np.where(sole[:, None], UNDYED, mask)
    # Flat braided laces.
    braid = np.cos(TAU * sx / 0.0025 + 2 * np.arctan2(N[:, 2], N[:, 1]))
    H = np.where(lace, 0.00015 * braid, H)
    tone = np.where(lace, 0.92 + 0.03 * braid, tone)
    rough = np.where(lace, 0.80, rough)
    mask = np.where(lace[:, None], PRIMARY, mask)
    return H, tone, rough, metal, mask


# ----------------------------------------------------------------------------- map assembly

def shift(array, step, axis):
    return np.roll(array, step, axis=axis)


def slope(height, position, valid, axis, texel):
    """dH/ds along one image axis, with one-sided differences at island borders."""
    forward_h, back_h = shift(height, -1, axis) - height, height - shift(height, 1, axis)
    forward_d = np.linalg.norm(shift(position, -1, axis) - position, axis=2)
    back_d = np.linalg.norm(position - shift(position, 1, axis), axis=2)
    forward = shift(valid, -1, axis) & (forward_d < 4 * texel) & (forward_d > 0)
    backward = shift(valid, 1, axis) & (back_d < 4 * texel) & (back_d > 0)
    both = forward & backward
    numerator = np.where(both, forward_h + back_h, np.where(forward, forward_h, np.where(backward, back_h, 0)))
    denominator = np.where(both, forward_d + back_d, np.where(forward, forward_d, np.where(backward, back_d, 1)))
    return numerator / denominator


def dilate(image, valid, steps=MARGIN):
    image, valid = image.copy(), valid.copy()
    for _ in range(steps):
        total = np.zeros_like(image)
        count = np.zeros(valid.shape, dtype=np.float32)
        for axis in (0, 1):
            for step in (-1, 1):
                neighbour = shift(valid, step, axis)
                total += np.where(neighbour[..., None] if image.ndim == 3 else neighbour, shift(image, step, axis), 0)
                count += neighbour
        grow = ~valid & (count > 0)
        divisor = np.maximum(count, 1)[..., None] if image.ndim == 3 else np.maximum(count, 1)
        image = np.where(grow[..., None] if image.ndim == 3 else grow, total / divisor, image)
        valid = valid | grow
    return image


def assemble(slug, baked, obj, rig):
    valid = baked["coverage"]
    P = baked["position"][valid].astype(np.float64)
    N = baked["normal"][valid]
    N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6)
    part = baked["part"][valid]
    hem = baked["hem"][valid]
    ao = np.clip(baked["ao"][valid], 0, 1)
    if slug == "neon-leotard":
        H, tone, rough, metal, mask = leotard_detail(P, N, part, hem, obj)
    else:
        H, tone, rough, metal, mask = leggings_detail(P, N, part, hem, obj, rig)
    height = np.zeros(valid.shape)
    height[valid] = H
    position = baked["position"].astype(np.float64)
    texel = float(np.median(np.linalg.norm(shift(position, -1, 1) - position, axis=2)[valid & shift(valid, -1, 1)]))
    su = slope(height, position, valid, 1, texel)  # columns follow +U, the tangent
    sv = slope(height, position, valid, 0, texel)  # rows follow +V (Blender order, bottom row first)
    normal = np.stack([-su, -sv, np.ones_like(su)], axis=2)  # OpenGL tangent space
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)
    maps = {k: np.zeros((SIZE, SIZE, 4), dtype=np.float32) for k in ("BM", "NM", "PM", "MSK")}
    nm = np.stack([np.zeros_like(su), 0.5 - 0.5 * normal[:, :, 1], normal[:, :, 2],
                   0.5 + 0.5 * normal[:, :, 0]], axis=2)  # BG3: X in A, DirectX Y in G, Z in B
    maps["NM"] = dilate(np.where(valid[..., None], nm, 0), valid)
    occlusion = 1 - 0.8 * (1 - ao)
    bm = np.zeros((SIZE, SIZE), dtype=np.float32)
    bm[valid] = np.clip(tone * occlusion, 0, 1)
    pm = np.zeros((SIZE, SIZE, 4), dtype=np.float32)
    pm[valid, 0] = metal
    pm[valid, 1] = np.clip(rough, 0.05, 1)
    pm[valid, 2] = 1
    msk = np.zeros((SIZE, SIZE, 4), dtype=np.float32)
    msk[valid, :3] = mask
    maps["BM"] = dilate(np.repeat(bm[..., None], 4, 2), valid)
    maps["PM"] = dilate(pm, valid)
    maps["MSK"] = dilate(msk, valid)
    for k in ("BM", "PM", "MSK"):
        maps[k][..., 3] = 1.0
    stats = {"texel_mm": round(texel * 1000, 3), "height_range_mm": [round(float(H.min()) * 1000, 3),
             round(float(H.max()) * 1000, 3)], "ao_mean": round(float(ao.mean()), 3),
             "bm_mean": round(float(bm[valid].mean()), 3), "roughness_mean": round(float(pm[valid, 1].mean()), 3)}
    return maps, stats


def write_png(path, array):
    image = bpy.data.images.new(path.stem + "_out", width=SIZE, height=SIZE, alpha=True)
    image.colorspace_settings.name = "Non-Color"
    image.pixels.foreach_set(np.ascontiguousarray(np.clip(array, 0, 1), dtype=np.float32).ravel())
    image.filepath_raw = str(path)
    image.file_format = "PNG"
    image.save()


# ----------------------------------------------------------------------------- preview material and review

def preview_material(slug):
    """Blender preview of the dyed maps; BG3 renders the real material from the banks."""
    folder = ROOT / "projects" / slug / "art/textures"
    colors = json.loads((ROOT / "projects" / slug / "art/material.json").read_text())["colors"]
    material = bpy.data.materials.get(slug) or bpy.data.materials.new(slug)
    material.use_nodes = True
    nodes, links = material.node_tree.nodes, material.node_tree.links
    nodes.clear()
    output = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    links.new(bsdf.outputs[0], output.inputs["Surface"])

    def texture(kind, colorspace="Non-Color"):
        node = nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(str(folder / (kind + ".png")), check_existing=True)
        node.image.reload()
        node.image.colorspace_settings.name = colorspace
        return node
    bm, msk, pm, nm = texture("BM", "sRGB"), texture("MSK"), texture("PM"), texture("NM")
    channels = nodes.new("ShaderNodeSeparateColor")
    links.new(msk.outputs["Color"], channels.inputs[0])
    current = bm.outputs["Color"]

    def tint(color, factor):
        nonlocal current
        multiply = nodes.new("ShaderNodeMixRGB")
        multiply.blend_type = "MULTIPLY"
        multiply.inputs["Fac"].default_value = 1
        links.new(bm.outputs["Color"], multiply.inputs["Color1"])
        multiply.inputs["Color2"].default_value = (*color, 1)
        mix = nodes.new("ShaderNodeMixRGB")
        links.new(factor, mix.inputs["Fac"])
        links.new(current, mix.inputs["Color1"])
        links.new(multiply.outputs["Color"], mix.inputs["Color2"])
        current = mix.outputs["Color"]
    if "Cloth_Secondary" in colors:
        tint(colors["Cloth_Secondary"], channels.outputs["Red"])
    if "Cloth_Primary" in colors:
        primary = nodes.new("ShaderNodeMath")
        primary.operation = "MULTIPLY"
        primary.use_clamp = True
        primary.inputs[1].default_value = 2.0
        links.new(channels.outputs["Green"], primary.inputs[0])
        tint(colors["Cloth_Primary"], primary.outputs[0])
    if "Leather_Secondary" in colors:
        tint(colors["Leather_Secondary"], channels.outputs["Blue"])
    links.new(current, bsdf.inputs["Base Color"])
    physical = nodes.new("ShaderNodeSeparateColor")
    links.new(pm.outputs["Color"], physical.inputs[0])
    links.new(physical.outputs["Red"], bsdf.inputs["Metallic"])
    links.new(physical.outputs["Green"], bsdf.inputs["Roughness"])
    # Decode BG3's AG normal map (DirectX green) for Blender's OpenGL normal input.
    normal_channels = nodes.new("ShaderNodeSeparateColor")
    links.new(nm.outputs["Color"], normal_channels.inputs[0])
    flip = nodes.new("ShaderNodeMath")
    flip.operation = "SUBTRACT"
    flip.inputs[0].default_value = 1.0
    links.new(normal_channels.outputs["Green"], flip.inputs[1])
    combine = nodes.new("ShaderNodeCombineColor")
    links.new(nm.outputs["Alpha"], combine.inputs["Red"])
    links.new(flip.outputs[0], combine.inputs["Green"])
    combine.inputs["Blue"].default_value = 1.0
    normal_map = nodes.new("ShaderNodeNormalMap")
    links.new(combine.outputs[0], normal_map.inputs["Color"])
    links.new(normal_map.outputs[0], bsdf.inputs["Normal"])
    bsdf.inputs["Sheen Weight"].default_value = 0.15 if slug == "neon-leotard" else 0.0
    return material


def save_source(slug, report):
    scene, obj, rig = open_source(slug)
    obj.data.materials.clear()
    obj.data.materials.append(preview_material(slug))
    for image in bpy.data.images:
        if image.users == 0:
            bpy.data.images.remove(image)
    bpy.ops.wm.save_as_mainfile(filepath=str(source_path(slug)))
    path = ROOT / "projects" / slug / "art/source/mesh-report.json"
    data = json.loads(path.read_text())
    data.update(report)
    path.write_text(json.dumps(data, indent=2) + "\n")


def render_review(out_dir):
    bpy.ops.wm.open_mainfile(filepath=str(REFERENCE))
    scene = bpy.context.scene
    body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
    for slug in ("neon-leotard", "neon-leggings"):
        with bpy.data.libraries.load(str(source_path(slug)), link=False) as (source, target):
            target.objects = [n for n in source.objects if n.startswith("HUM_F_ARM_Neon")]
        for obj in target.objects:
            matrix = obj.matrix_world.copy()
            obj.parent = None
            obj.matrix_world = matrix
            for modifier in list(obj.modifiers):
                obj.modifiers.remove(modifier)
            scene.collection.objects.link(obj)
    for obj in list(scene.objects):
        if obj.type == "MESH" and obj != body and not obj.name.startswith("HUM_F_ARM_Neon"):
            bpy.data.objects.remove(obj, do_unlink=True)
    skin = bpy.data.materials.new("Reference mannequin (local only)")
    skin.use_nodes = True
    skin.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.18, 0.20, 0.22, 1)
    skin.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.8
    body.data.materials.clear()
    body.data.materials.append(skin)
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 48
    scene.cycles.use_denoising = True
    if scene.world is None:
        scene.world = bpy.data.worlds.new("Review World")
    scene.world.color = (0.18, 0.18, 0.18)
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = -0.8
    bpy.ops.object.camera_add(location=(2.7, 5.2, 2.1))
    camera = bpy.context.object
    scene.camera = camera
    camera.data.type = "ORTHO"

    def aim(obj, point):
        from mathutils import Vector
        obj.rotation_euler = (Vector(point) - obj.location).to_track_quat("-Z", "Y").to_euler()
    for location, power, size in [((1.5, 3, 3), 500, 3), ((-2, 1, 1.5), 300, 2), ((0, -2, 2.5), 500, 2)]:
        bpy.ops.object.light_add(type="AREA", location=location)
        lamp = bpy.context.object
        lamp.data.energy = power
        lamp.data.shape = "DISK"
        lamp.data.size = size
        aim(lamp, (0, 0, 0.85))
    shots = [("front", (0, 5, 1.05), (0, 0.025, 0.78), 1.77, (850, 1000)),
             ("back", (0, -5, 1.05), (0, 0.025, 0.78), 1.77, (850, 1000)),
             ("three-quarter", (3.4, 5, 1.8), (0, 0.025, 0.78), 1.77, (850, 1000)),
             ("detail-torso", (1.2, 5, 1.25), (0.02, 0.05, 1.18), 0.42, (900, 900)),
             ("detail-sneaker", (2.2, 3.6, 0.9), (0.10, 0.03, 0.08), 0.36, (900, 900)),
             ("detail-knee-back", (-1.0, -5, 0.6), (0.06, -0.02, 0.50), 0.50, (900, 900))]
    for label, position, target, scale, (w, h) in shots:
        camera.location = position
        camera.data.ortho_scale = scale
        scene.render.resolution_x, scene.render.resolution_y = w, h
        aim(camera, target)
        scene.render.filepath = str(out_dir / (label + ".png"))
        bpy.ops.render.render(write_still=True)


def main():
    stats = {}
    for slug in ("neon-leotard", "neon-leggings"):
        scene, obj, rig = open_source(slug)
        bpy.context.window.scene = scene
        counts = tag_parts(slug, obj)
        relaxed = relax_folds(obj, body_tree(), 0.006 if slug == "neon-leotard" else 0.004)
        print("OUTFITS_RELAX", slug, json.dumps(relaxed))
        hem_distance(obj)
        uv = unwrap(obj)
        bpy.ops.wm.save_as_mainfile(filepath=str(source_path(slug)))
        export_glb(slug, obj, rig)
        baked = bake_all(obj)
        maps, stats[slug] = assemble(slug, baked, obj, rig)
        stats[slug].update(uv, parts=counts, relax=relaxed)
        folder = ROOT / "projects" / slug / "art/textures"
        for kind, array in maps.items():
            write_png(folder / (kind + ".png"), array)
        save_source(slug, {"texture_size": SIZE, "uv": "smart-project, non-overlapping", **uv,
                           "fold_relax": relaxed})
    render_review(ROOT / "projects/neon-leotard/review")
    print("OUTFITS_TEXTURED=" + json.dumps(stats))


main()
