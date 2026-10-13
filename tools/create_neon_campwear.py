"""Author original HUM_F camp garments around a local vanilla fitting reference.

Run with tools/bin/blender.cmd --background --python-exit-code 1 --python
tools/create_neon_campwear.py. Body topology is queried for fit/weight transfer;
it is never copied into the authored meshes or source blend files.
"""
from pathlib import Path
import json
import math
import bpy
import bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform

ROOT = Path(__file__).resolve().parents[1]
TAU = math.tau
SIZE = 1024
REFERENCE = ROOT / "reference/game/bodies/HUM_F/HUM_F_reference.blend"
WORK = ROOT / "reference/game/workbench"
WORK.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(REFERENCE))
main_scene = bpy.context.scene
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
rig = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
rig.name = "HUM_F_NeonCampwear_Rig"
for obj in list(bpy.context.scene.objects):
    if obj not in {body, rig}:
        bpy.data.objects.remove(obj, do_unlink=True)
body.hide_set(False)
body.hide_render = False
body.data.calc_loop_triangles()
body_vertices = [body.matrix_world @ v.co for v in body.data.vertices]
body_triangles = [tuple(t.vertices) for t in body.data.loop_triangles]
bvh = BVHTree.FromPolygons(body_vertices, body_triangles, all_triangles=True)
body_weights = [{body.vertex_groups[g.group].name: g.weight for g in v.groups}
                for v in body.data.vertices]


def mix(a, b, f):
    return a * (1 - f) + b * f


def interp(points, z):
    return float(np.interp(z, [p[0] for p in points], [p[1] for p in points]))


def project(point, offset):
    co, normal, _, _ = bvh.find_nearest(Vector(point))
    if co is None:
        raise RuntimeError("Unable to fit to HUM_F")
    return co + normal * offset


def front_back(x, z, side, offset):
    co, normal, _, _ = bvh.ray_cast(Vector((x, side * 1.0, z)), Vector((0, -side, 0)))
    if co is None:
        return project((x, side * 0.10, z), offset)
    return co + normal * offset


def radial(center, direction, offset):
    center = Vector(center)
    direction = Vector(direction).normalized()
    hit, normal, _, _ = bvh.ray_cast(center, direction, 0.35)
    if hit is None:
        return project(center + direction * 0.08, offset)
    return hit + normal * offset


width_profile = []
for z in np.linspace(0.958, 1.535, 300):
    widths = []
    for side in (1, -1):
        lo, hi = 0.0, 0.185
        for _ in range(13):
            x = (lo + hi) * 0.5
            hit = bvh.ray_cast(Vector((x, side, z)), Vector((0, -side, 0)))[0]
            if hit is None:
                hi = x
            else:
                lo = x
        widths.append(lo)
    width_profile.append((float(z), min(widths)))


def refine_cloth(obj, offset):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    edges = [e for e in bm.edges if e.calc_length() > 0.018 or
             (obj.name.endswith('Leggings_Body') and min(v.co.z for v in e.verts) > 0.90)]
    bmesh.ops.subdivide_edges(bm, edges=edges, cuts=2, use_grid_fill=True)
    for _ in range(3):
        bmesh.ops.smooth_vert(bm, verts=list(bm.verts), factor=0.16, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    for vertex in bm.verts:
        vertex.co = project(vertex.co, offset)
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=0.00001)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_area() < 1e-10], context="FACES")
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()


class Builder:
    def __init__(self, name):
        self.name = name
        self.vertices = []
        self.faces = []
        self.uvs = []

    def vertex(self, co, uv):
        self.vertices.append(tuple(co))
        self.uvs.append(tuple(uv))
        return len(self.vertices) - 1

    def face(self, vertices):
        self.faces.append(tuple(vertices))

    def loft(self, rings, closed=True):
        for a, b in zip(rings, rings[1:]):
            count = len(a)
            for j in range(count if closed else count - 1):
                k = (j + 1) % count
                self.face((a[j], a[k], b[k], b[j]))

    def pipe(self, points, radius=0.0016, sides=6, uv=(0.02, 0.985), close=False):
        rings = []
        for i, co in enumerate(points):
            co = Vector(co)
            prev = Vector(points[i - 1] if i else points[-1] if close else points[0])
            nxt = Vector(points[(i + 1) % len(points)] if i < len(points) - 1 or close else points[-1])
            tangent = (nxt - prev).normalized()
            axis = tangent.cross(Vector((0, 0, 1)))
            if axis.length < 0.01:
                axis = tangent.cross(Vector((0, 1, 0)))
            axis.normalize()
            other = tangent.cross(axis).normalized()
            rings.append([self.vertex(co + radius * (math.cos(j * TAU / sides) * axis +
                        math.sin(j * TAU / sides) * other), uv) for j in range(sides)])
        if close:
            rings.append(rings[0])
        self.loft(rings)
        if not close:
            self.face(tuple(reversed(rings[0])))
            self.face(tuple(rings[-1]))

    def object(self):
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.vertices, [], self.faces)
        mesh.update()
        uv_layer = mesh.uv_layers.new(name="UVMap")
        for polygon in mesh.polygons:
            for loop in polygon.loop_indices:
                uv_layer.data[loop].uv = self.uvs[mesh.loops[loop].vertex_index]
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bmesh.ops.triangulate(bm, faces=[face for face in bm.faces if len(face.verts) > 4])
        bm.to_mesh(mesh)
        bm.free()
        for polygon in mesh.polygons:
            polygon.use_smooth = True
        obj = bpy.data.objects.new(self.name, mesh)
        bpy.context.collection.objects.link(obj)
        return obj


def make_leotard():
    builder = Builder("HUM_F_ARM_NeonLeotard_Body")
    columns, rows = 64, 48
    panels = []
    for side in (1, -1):
        panel = []
        for j in range(rows + 1):
            v = j / rows
            ring = []
            for i in range(columns + 1):
                u = 2 * i / columns - 1
                bottom = 0.958 + 0.136 * abs(u) ** 0.72
                # A scoop neckline, two broad shoulder straps and curved armholes.
                base = 1.395 if side == 1 else 1.375
                if abs(u) <= 0.70:
                    top = base + (1.528 - base) * (abs(u) / 0.70) ** 3.4
                else:
                    top = mix(1.528, 1.348, ((abs(u) - 0.70) / 0.30) ** 1.1)
                z = mix(bottom, top, v)
                width = interp([(0.95, 0.184), (1.04, 0.167), (1.12, 0.146),
                                (1.20, 0.114), (1.28, 0.112), (1.36, 0.131),
                                (1.40, 0.146), (1.44, 0.163), (1.53, 0.171)], z)
                width = min(width, interp(width_profile, z) * 0.995)
                x = u * width * 0.995
                co = front_back(x, z, side, 0.007)
                uv = (0.04 + (i / columns) * 0.42 + (0.50 if side == -1 else 0), 0.04 + 0.90 * v)
                ring.append(builder.vertex(co, uv))
            panel.append(ring)
        builder.loft(panel, closed=False)
        panels.append(panel)
    front, back = panels
    # Round the side joins rather than cutting a flat chord through the torso.
    for edge in (0, columns):
        for j in range(rows):
            builder.face((front[j][edge], back[j][edge], back[j + 1][edge], front[j + 1][edge]))

    def bridge(indices, row, arc):
        strips = []
        for k in range(9):
            f = k / 8
            strip = []
            for i in indices:
                if k == 0:
                    index = front[row][i]
                elif k == 8:
                    index = back[row][i]
                else:
                    a, b = Vector(builder.vertices[front[row][i]]), Vector(builder.vertices[back[row][i]])
                    co = a.lerp(b, f)
                    co.z += arc * math.sin(math.pi * f)
                    if row == rows:
                        hit, normal, _, _ = bvh.ray_cast(Vector((co.x, co.y, 1.70)), Vector((0, 0, -1)))
                        co = hit + normal * 0.007 if hit is not None else project(co, 0.007)
                    else:
                        co = project(co, 0.007)
                    index = builder.vertex(co, (0.50 + i / columns * 0.015, 0.05 + 0.8 * f))
                strip.append(index)
            strips.append(strip)
        builder.loft(strips, closed=False)

    bridge(range(29, 36), 0, -0.008)
    bridge(range(7, 15), rows, 0.012)
    bridge(range(50, 58), rows, 0.012)
    obj = builder.object()
    refine_cloth(obj, 0.0075)
    # Sewn binding follows the actual garment boundary loops.
    edges = {}
    for p in obj.data.polygons:
        for edge in p.edge_keys:
            edges[edge] = edges.get(edge, 0) + 1
    adjacency = {}
    for (a, b), count in edges.items():
        if count == 1:
            adjacency.setdefault(a, []).append(b)
            adjacency.setdefault(b, []).append(a)
    binding = Builder("Binding")
    visited = set()
    for start in adjacency:
        if start in visited:
            continue
        indices = [start]
        prev, current = None, start
        for _ in range(len(adjacency) + 1):
            visited.add(current)
            choices = [v for v in adjacency[current] if v != prev]
            if not choices:
                break
            nxt = choices[0]
            if nxt == start:
                break
            indices.append(nxt)
            prev, current = current, nxt
        if len(indices) > 5:
            binding.pipe([obj.data.vertices[i].co for i in indices], radius=0.0014, close=True)
    bindings = binding.object()
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bindings.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.join()
    return obj


def make_leggings():
    builder = Builder("HUM_F_ARM_NeonLeggings_Body")
    count = 64
    pelvis = []
    for j in range(13):
        f = j / 12
        ring = []
        for i in range(count):
            theta = i / count * TAU
            z = mix(1.112, 0.972 + 0.020 * abs(math.sin(theta)), f)
            co = radial((0, 0.008, z), (math.sin(theta), math.cos(theta), 0), 0.0035)
            ring.append(builder.vertex(co, (0.63 + i / count * 0.33, 0.55 + (1 - f) * 0.40)))
        pelvis.append(ring)
    builder.loft(pelvis)
    bottom = pelvis[-1]
    front, back = Vector(builder.vertices[bottom[0]]), Vector(builder.vertices[bottom[32]])
    crotch = []
    for k in range(1, 16):
        f = k / 16
        co = back.lerp(front, f)
        co.z -= 0.022 * math.sin(math.pi * f)
        co = project(co, 0.0035)
        crotch.append(builder.vertex(co, (0.80, 0.54)))
    for sign in (1, -1):
        top = list(bottom[:33]) + crotch if sign == 1 else list(bottom[32:]) + [bottom[0]] + list(reversed(crotch))
        rings = [top]
        for j in range(1, 69):
            f = j / 68
            z = mix(0.950, 0.086, f)
            cy = interp([(0.10, -0.053), (0.25, -0.067), (0.40, -0.052),
                         (0.565, -0.008), (0.72, 0.000), (0.95, 0.006)], z)
            ring = []
            for i in range(48):
                phi = (-math.pi / 4 + (1.5 * math.pi) * i / 32 if i <= 32 else
                       1.25 * math.pi + (math.pi / 2) * (i - 32) / 16)
                if sign == -1:
                    phi = math.pi - phi
                end_height = 0.105 + 0.020 * max(0.0, math.cos(phi))
                z = mix(0.950, end_height, f)
                direction = (sign * math.sin(phi), math.cos(phi), 0)
                co = radial((sign * 0.0987, cy, z), direction, 0.0035)
                ring.append(builder.vertex(co, (0.03 + (0 if sign == 1 else 0.29) + i / 48 * 0.26,
                                                0.05 + (1 - f) * 0.90)))
            rings.append(ring)
        builder.loft(rings)
    # Waistband is a narrow original strip; it remains beneath the leotard.
    waistband = []
    for z in (1.105, 1.115):
        waistband.append([builder.vertex(radial((0, 0.008, z), (math.sin(i / count * TAU),
            math.cos(i / count * TAU), 0), 0.0044), (0.75, 0.91)) for i in range(count)])
    builder.loft(waistband)
    pants = builder.object()
    refine_cloth(pants, 0.005)
    builder = Builder("Sneakers")
    for sign in (1, -1):
        xc = sign * 0.0987
        shoe_rings = []
        for j in range(33):
            f = j / 32
            y = mix(-0.139, 0.192, f)
            width = interp([(0, 0.033), (0.1, 0.044), (0.38, 0.044), (0.67, 0.054), (0.9, 0.050), (1, 0.008)], f)
            height = interp([(0, 0.090), (0.18, 0.125), (0.38, 0.100), (0.67, 0.070), (0.90, 0.045), (1, 0.023)], f)
            ring = []
            for i in range(40):
                theta = i / 40 * TAU
                z = -0.009 + height * (0.5 + 0.5 * math.cos(theta))
                x = xc + width * math.sin(theta)
                uv = (0.65 + i / 40 * 0.30, 0.08 + f * 0.36)
                ring.append(builder.vertex((x, y, z), uv))
            shoe_rings.append(ring)
        builder.loft(shoe_rings)
        builder.face(tuple(reversed(shoe_rings[0])))
        builder.face(tuple(shoe_rings[-1]))
        # Sole overlay, with a shaped heel and rounded toe rather than a flat slab.
        sole_rings = []
        for z in (-0.013, 0.021):
            ring = []
            for i in range(64):
                theta = i / 64 * TAU
                y = 0.024 + 0.167 * math.cos(theta)
                width = 0.055 * (0.90 + 0.10 * math.cos(theta))
                x = xc + width * math.sin(theta)
                ring.append(builder.vertex((x, y, z), (0.65 + i / 64 * 0.30, 0.015 if z < 0.01 else 0.05)))
            sole_rings.append(ring)
        builder.loft(sole_rings)
        builder.face(tuple(reversed(sole_rings[0])))
        # Padded ankle collar and tongue, white laces with alternating crossings.
        collar = [(xc + 0.040 * math.sin(i / 48 * TAU), -0.052 + 0.047 * math.cos(i / 48 * TAU),
                   0.128 - 0.012 * math.cos(i / 48 * TAU)) for i in range(48)]
        builder.pipe(collar, radius=0.006, sides=8, uv=(0.90, 0.33), close=True)
        for j in range(6):
            y = -0.004 + j * 0.014
            z = 0.107 - j * 0.006
            points = [(xc - 0.022, y, z), (xc, y + 0.005, z + 0.005), (xc + 0.022, y + 0.008, z)]
            builder.pipe(points, radius=0.0017, uv=(0.98, 0.42))
    shoes = builder.object()
    bpy.ops.object.select_all(action="DESELECT")
    pants.select_set(True)
    shoes.select_set(True)
    bpy.context.view_layer.objects.active = pants
    bpy.ops.object.join()
    return pants


def transfer_weights(obj):
    for bone in rig.data.bones:
        obj.vertex_groups.new(name=bone.name)
    for vertex in obj.data.vertices:
        nearest, _, index, _ = bvh.find_nearest(vertex.co)
        indices = body_triangles[index]
        triangle = [body_vertices[i] for i in indices]
        factors = barycentric_transform(nearest, *triangle, Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)))
        weights = {}
        for i, factor in zip(indices, factors):
            for name, weight in body_weights[i].items():
                weights[name] = weights.get(name, 0) + max(0, factor) * weight
        influence = sorted(((k, v) for k, v in weights.items() if v > 0.0001), key=lambda p: p[1], reverse=True)[:4]
        total = sum(v for _, v in influence)
        if not total:
            raise RuntimeError(f"Unweighted vertex {obj.name}:{vertex.index}")
        for name, value in influence:
            obj.vertex_groups[name].add([vertex.index], value / total, "REPLACE")
    modifier = obj.modifiers.new("HUM_F skin", "ARMATURE")
    modifier.object = rig
    obj.parent = rig
    obj.data.ls_properties.rigid = False
    obj.data.ls_properties.export_order = 0
    obj.data.ls_properties.lod = 0


def correct_rest_clearance(obj):
    # Recheck the evaluated skin, including the imported rig's actual rest bind.
    # Small edge/piping corrections remain original garment vertices.
    for _ in range(3):
        bpy.context.view_layer.update()
        graph = bpy.context.evaluated_depsgraph_get()
        reference = BVHTree.FromObject(body, graph)
        evaluated = obj.evaluated_get(graph)
        mesh = evaluated.to_mesh()
        corrections = []
        for vertex in mesh.vertices:
            if vertex.co.z < 0.18:
                continue  # Foot volume is deliberately covered by the sneaker.
            point, normal, _, _ = reference.find_nearest(vertex.co)
            signed = (vertex.co - point).dot(normal)
            if signed < 0.005:
                corrections.append((vertex.index, normal * (0.006 - signed)))
        evaluated.to_mesh_clear()
        for index, correction in corrections:
            obj.data.vertices[index].co += correction
        obj.data.update()


def write_image(path, array):
    image = bpy.data.images.new(path.stem + "_" + path.parent.parent.name, width=SIZE, height=SIZE, alpha=True)
    image.colorspace_settings.name = "Non-Color"
    image.pixels.foreach_set(np.ascontiguousarray(array, dtype=np.float32).ravel())
    image.filepath_raw = str(path)
    image.file_format = "PNG"
    image.save()
    return image


def make_textures(slug):
    folder = ROOT / "projects" / slug / "art/textures"
    axis = (np.arange(SIZE, dtype=np.float32) + 0.5) / SIZE
    u, v = np.meshgrid(axis, axis)
    rib = np.sin(u * TAU * 150)
    weave = np.sin(u * TAU * 420) * np.sin(v * TAU * 420)
    maps = {k: np.ones((SIZE, SIZE, 4), dtype=np.float32) for k in ["BM", "NM", "PM", "MSK"]}
    maps["NM"][:, :, 0] = 0
    maps["NM"][:, :, 1] = 0.5
    maps["NM"][:, :, 2] = 0
    maps["NM"][:, :, 3] = 0.5
    maps["PM"][:, :, 0] = 0
    maps["PM"][:, :, 1] = 0.42
    maps["PM"][:, :, 2] = 1
    maps["MSK"][:, :, :3] = (1, 0, 0)  # Cloth_Secondary ID, not a painted colour.
    if slug == "neon-leotard":
        tone = 0.88 + 0.035 * rib + 0.008 * weave
        maps["BM"][:, :, :3] = tone[:, :, None]
        maps["NM"][:, :, 3] += 0.055 * np.cos(u * TAU * 150)
        maps["PM"][:, :, 1] = 0.70 + 0.025 * weave
        binding = v > 0.97
        maps["MSK"][binding, :3] = (1, 0.5, 0)  # Cloth_Primary.
    else:
        tone = 0.93 + 0.006 * weave
        maps["BM"][:, :, :3] = tone[:, :, None]
        maps["PM"][:, :, 1] = 0.34 + 0.012 * weave
        shoes = (u > 0.62) & (v < 0.50)
        maps["MSK"][shoes, :3] = (0, 0, 1)  # Leather_Secondary: sneaker uppers.
        maps["PM"][shoes, 1] = 0.64
        maps["BM"][shoes, :3] = 0.93
        # Padded sneaker panels, stitching and rubber soles.
        stitch = shoes & ((np.mod(v * 130, 1) < 0.09) | (np.mod(u * 120, 1) < 0.06))
        maps["BM"][stitch, :3] = 0.72
        sole = (u > 0.62) & (v < 0.06)
        maps["MSK"][sole, :3] = (0, 0, 0)  # Keep rubber neutral when dyeing uppers.
        maps["BM"][sole, :3] = 0.82
        maps["PM"][sole, 1] = 0.8
        maps["MSK"][(u > 0.965) & (v > 0.40) & (v < 0.46), :3] = (1, 0.5, 0)
    return {k: write_image(folder / (k + ".png"), array) for k, array in maps.items()}


def material_for(slug, images):
    data = json.loads((ROOT / "projects" / slug / "art/material.json").read_text())
    colors = data["colors"]
    mat = bpy.data.materials.new(slug)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes.get("Principled BSDF")
    bm = nodes.new("ShaderNodeTexImage")
    bm.image = images["BM"]
    bm.image.colorspace_settings.name = "sRGB"
    tint = nodes.new("ShaderNodeMixRGB")
    tint.blend_type = "MULTIPLY"
    tint.inputs[0].default_value = 1
    tint.inputs[2].default_value = (*colors["Cloth_Secondary"], 1)
    links.new(bm.outputs["Color"], tint.inputs[1])
    if slug == "neon-leggings":
        uv = nodes.new("ShaderNodeTexCoord")
        split = nodes.new("ShaderNodeSeparateXYZ")
        links.new(uv.outputs["UV"], split.inputs["Vector"])
        upper = nodes.new("ShaderNodeMath")
        upper.operation = "GREATER_THAN"
        upper.inputs[1].default_value = 0.62
        links.new(split.outputs["X"], upper.inputs[0])
        lower = nodes.new("ShaderNodeMath")
        lower.operation = "LESS_THAN"
        lower.inputs[1].default_value = 0.50
        links.new(split.outputs["Y"], lower.inputs[0])
        both = nodes.new("ShaderNodeMath")
        both.operation = "MULTIPLY"
        links.new(upper.outputs[0], both.inputs[0])
        links.new(lower.outputs[0], both.inputs[1])
        choose = nodes.new("ShaderNodeMixRGB")
        links.new(both.outputs[0], choose.inputs[0])
        links.new(tint.outputs[0], choose.inputs[1])
        links.new(bm.outputs["Color"], choose.inputs[2])
        links.new(choose.outputs[0], bsdf.inputs["Base Color"])
    else:
        links.new(tint.outputs[0], bsdf.inputs["Base Color"])
    pm = nodes.new("ShaderNodeTexImage")
    pm.image = images["PM"]
    split = nodes.new("ShaderNodeSeparateColor")
    links.new(pm.outputs["Color"], split.inputs[0])
    links.new(split.outputs["Green"], bsdf.inputs["Roughness"])
    # Decode the production AG normal texture for Blender's RGB normal input.
    nm = nodes.new("ShaderNodeTexImage")
    nm.image = images["NM"]
    channels = nodes.new("ShaderNodeSeparateColor")
    links.new(nm.outputs["Color"], channels.inputs[0])
    normal_rgb = nodes.new("ShaderNodeCombineColor")
    links.new(nm.outputs["Alpha"], normal_rgb.inputs["Red"])
    links.new(channels.outputs["Green"], normal_rgb.inputs["Green"])
    normal_rgb.inputs["Blue"].default_value = 1.0
    normal = nodes.new("ShaderNodeNormalMap")
    links.new(normal_rgb.outputs[0], normal.inputs["Color"])
    links.new(normal.outputs[0], bsdf.inputs["Normal"])
    bsdf.inputs["Specular IOR Level"].default_value = 0.35
    bsdf.inputs["Coat Weight"].default_value = 0.13 if slug == "neon-leggings" else 0.0
    bsdf.inputs["Sheen Weight"].default_value = 0.16 if slug == "neon-leotard" else 0.0
    return mat


garments = [("neon-leotard", make_leotard()), ("neon-leggings", make_leggings())]
reports = {}
for slug, obj in garments:
    bpy.context.window.scene = main_scene
    images = make_textures(slug)
    obj.data.materials.clear()
    obj.data.materials.append(material_for(slug, images))
    transfer_weights(obj)
    correct_rest_clearance(obj)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    rig.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.context.scene.ls_properties.game = "bg3"
    bpy.context.scene.ls_properties.root_model_name = "HUM_F_NeonCampwear_Rig"
    bpy.context.scene.ls_properties.xflip_on_export = False
    bpy.context.scene.ls_properties.metadata_version = 3
    output = ROOT / "projects" / slug / "art/mesh/HUM_F.glb"
    result = bpy.ops.export_scene.gltf(filepath=str(output), export_format="GLB", export_materials="NONE",
                                     use_selection=True, use_active_scene=True, export_tangents=True, export_animations=False)
    assert result == {"FINISHED"}, result
    source_scene = bpy.data.scenes.new(slug + "_Authoring")
    source_scene.collection.objects.link(obj)
    source_scene.collection.objects.link(rig)
    source_scene.ls_properties.game = "bg3"
    source_scene.ls_properties.root_model_name = "HUM_F_NeonCampwear_Rig"
    source_scene.ls_properties.metadata_version = 3
    source_scene["source_note"] = "Original geometry, UVs, textures and transferred BG3 skin binding. Vanilla body is excluded."
    bpy.data.libraries.write(str(ROOT / "projects" / slug / "art/source/HUM_F.blend"), {source_scene},
                             path_remap="RELATIVE", fake_user=True)
    obj.data.calc_loop_triangles()
    reports[slug] = {"vertices": len(obj.data.vertices), "triangles": len(obj.data.loop_triangles),
                     "unweighted_vertices": sum(not v.groups for v in obj.data.vertices),
                     "max_influences": max(len(v.groups) for v in obj.data.vertices),
                     "bones": len(rig.data.bones), "body": "HUM_F", "dye_maps": True}
    (ROOT / "projects" / slug / "art/source/mesh-report.json").write_text(json.dumps(reports[slug], indent=2) + "\n")

bpy.context.window.scene = main_scene
mannequin = bpy.data.materials.new("Reference mannequin (local only)")
mannequin.diffuse_color = (0.18, 0.20, 0.22, 1)
mannequin.use_nodes = True
mannequin.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.18, 0.20, 0.22, 1)
mannequin.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.8
body.data.materials.clear()
body.data.materials.append(mannequin)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 24
scene.cycles.use_denoising = True
scene.render.resolution_x = 850
scene.render.resolution_y = 1000
scene.render.resolution_percentage = 100
if scene.world is None:
    scene.world = bpy.data.worlds.new("Review World")
scene.world.color = (0.18, 0.18, 0.18)
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"
scene.view_settings.exposure = -0.8
bpy.ops.object.camera_add(location=(2.7, 5.2, 2.1))
camera = bpy.context.object
camera.name = "Review camera"
scene.camera = camera
camera.data.type = "ORTHO"
camera.data.ortho_scale = 1.77


def aim(obj, point):
    obj.rotation_euler = (Vector(point) - obj.location).to_track_quat("-Z", "Y").to_euler()


for location, power, size in [((1.5, 3, 3), 500, 3), ((-2, 1, 1.5), 300, 2), ((0, -2, 2.5), 500, 2)]:
    bpy.ops.object.light_add(type="AREA", location=location)
    lamp = bpy.context.object
    lamp.data.energy = power
    lamp.data.shape = "DISK"
    lamp.data.size = size
    aim(lamp, (0, 0, 0.85))
preview = ROOT / "projects/neon-leotard/review"
preview.mkdir(exist_ok=True)
for label, position in [("front", (0, 5, 1.05)), ("back", (0, -5, 1.05)), ("three-quarter", (3.4, 5, 1.8))]:
    camera.location = position
    aim(camera, (0, 0.025, 0.78))
    scene.render.filepath = str(preview / (label + ".png"))
    bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=str(WORK / "neon-campwear.blend"))
print("OUTFITS_AUTHORED=" + json.dumps(reports))
