"""Assemble the local Might Maiden fitting workbenches and fit their leather belts.

    tools/bin/blender.cmd -b --python-exit-code 1 --python tools/assemble_might_maiden_fits.py -- \
        --suit-objects MM_Suit,MM_Collar,MM_Gauntlets --boot-objects MM_Boots --fit both

Object lists come from the approved donor workbenches. --fit standard/fuller selects one.
--belt-study runs the belt construction and measures it on the reference waist without
saving an outfit workbench. Source workbenches and reference bodies are read only.
"""

import argparse
from dataclasses import dataclass
import json
import math
from pathlib import Path
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
BENCH = ROOT / "reference/game/workbench"
REVIEW = BENCH / "build-might-maiden/review"
SCRIPTS = ROOT / ".claude/skills/bg3-outfit-blender/scripts"
sys.path[:0] = [str(SCRIPTS), str(ROOT / "tools")]
import meshlib as ml
import mp_objlib as objlib
import skinlib as sl
from fit_might_maiden_bodies import BODY_NAMES, fuller_world_point


MM = 0.001
BELT_WIDTH = 40 * MM
BELT_CLEARANCE = 2.1 * MM
MOUNT_STATION = 38 * MM
ROD = 1.25 * MM
FOLD_RADIUS = 3.2 * MM
PROFILE = [(v * MM, n * MM) for v, n in (
    (-20, 0.0), (-19.6, -0.95), (-18.8, -1.5), (-16.8, -1.5),
    (-6.0, -1.5), (6.0, -1.5), (16.8, -1.5), (18.8, -1.5),
    (19.6, -0.95), (20.0, 0.0), (19.6, 1.2), (18.8, 2.0),
    (17.5, 2.15), (16.1, 1.50), (6.0, 1.5), (-6.0, 1.5),
    (-16.1, 1.50), (-17.5, 2.15), (-18.8, 2.0), (-19.6, 1.2),
)]


def material(name, rgba):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.diffuse_color = rgba
    return mat


def world_triangles(objects, waist_only=False):
    verts, faces = [], []
    for obj in objects:
        v, t = ml.world_mesh(obj, triangles=True)
        base = len(verts)
        verts.extend(v)
        for face in t:
            if waist_only and any(abs(v[i].x) > 0.27 or not 1.02 < v[i].z < 1.30 for i in face):
                continue
            faces.append(tuple(base + i for i in face))
    return verts, faces


def polyline_samples(start, end, step=0.004):
    return np.linspace(start, end, math.ceil(abs(end - start) / step) + 1)


class WaistSurface:
    """Horizontal sections of the actual shell, reduced to the tape-measure hulls."""

    def __init__(self, objects):
        verts, faces = world_triangles(objects, waist_only=True)
        self.tree = BVHTree.FromPolygons(verts, faces, all_triangles=True)
        self.triangles = np.array(verts)[np.array(faces)]
        self.heights = np.arange(1.09, 1.235, 0.002)
        self.angles = np.linspace(0, math.tau, 256, endpoint=False)
        self.directions = np.array([(math.sin(phi), math.cos(phi)) for phi in self.angles])
        self.origin = np.array((0.0, 0.027))
        radii = []
        for height in self.heights:
            edges = self.triangles[:, ((0, 1), (1, 2), (2, 0)), :].reshape(-1, 2, 3)
            a, b = edges[:, 0], edges[:, 1]
            cut = ((a[:, 2] < height) & (b[:, 2] >= height)) | ((b[:, 2] < height) & (a[:, 2] >= height))
            a, b = a[cut], b[cut]
            pts = (a + (b - a) * ((height - a[:, 2]) / (b[:, 2] - a[:, 2]))[:, None])[:, :2]
            if len(pts) < 8:
                raise RuntimeError(f"Missing suit waist section at {height:.3f} m")
            hull = ml.hull2d(pts.tolist() + [(-p[0], p[1]) for p in pts])
            radii.append([ml.ray_poly(self.origin, d, hull) for d in self.directions])
        self.real_radii = np.array(radii)
        # Smooth the ring's small polygon flats, then restore any needed clearance.
        weights = np.exp(-0.5 * (np.arange(-10, 11) / 3.0) ** 2)
        self.smooth_radii = sum(w * np.roll(self.real_radii, i, axis=1) for i, w in zip(range(-10, 11), weights))
        self.smooth_radii /= weights.sum()

    def radius(self, phi, z, smooth=True):
        data = self.smooth_radii if smooth else self.real_radii
        j = (phi % math.tau) * len(self.angles) / math.tau
        k = int(j)
        a = np.interp(z, self.heights, data[:, k])
        b = np.interp(z, self.heights, data[:, (k + 1) % len(self.angles)])
        return a + (b - a) * (j - k)

    def point(self, phi, z):
        radius = self.radius(phi, z)
        x, y = self.origin + radius * np.array((math.sin(phi), math.cos(phi)))
        return Vector((x, y, z))


class BeltPath:
    """Arc-length chart for wearing the flat band square to the waist."""

    def __init__(self, surface):
        self.surface = surface
        self.c, self.across, self.out = [], [], []
        for phi in surface.angles:
            front = math.cos(phi)
            height = 1.179 - 0.040 * max(0.0, front) ** 2 + 0.006 * (1.0 - front) / 2
            self.c.append(surface.point(phi, height))
            self.across.append(surface.point(phi, height + 0.010) - surface.point(phi, height - 0.010))
        push = []
        for i, p in enumerate(self.c):
            tangent = (self.c[(i + 1) % len(self.c)] - self.c[i - 1]).normalized()
            across = self.across[i]
            self.across[i] = (across - tangent * across.dot(tangent)).normalized()
            self.out.append(self.across[i].cross(tangent).normalized())
            worst = 0.0
            for v in np.linspace(-BELT_WIDTH / 2, BELT_WIDTH / 2, 9):
                q = p + self.across[i] * float(v)
                radial = np.array((q.x, q.y)) - surface.origin
                phi = math.atan2(radial[0], radial[1])
                worst = max(worst, surface.radius(phi, q.z, smooth=False) - np.linalg.norm(radial))
            push.append(worst)
        # Use the maximum lift in a short neighbourhood and soften it above that
        # floor. The band's across section stays straight enough to read as leather.
        lifts = np.maximum.reduce([np.roll(push, k) for k in range(-4, 5)])
        blur = sum(np.roll(lifts, k) for k in range(-5, 6)) / 11
        self.c = [
            pt + normal * (BELT_CLEARANCE + max(float(floor), float(soft)) + 1.5 * MM)
            for pt, normal, floor, soft in zip(self.c, self.out, lifts, blur)
        ]
        self.arc = np.concatenate(([0.0], np.cumsum([
            (self.c[(i + 1) % len(self.c)] - p).length for i, p in enumerate(self.c)
        ])))
        self.length = float(self.arc[-1])

    def frame(self, s):
        s %= self.length
        i = int(np.searchsorted(self.arc, s, side="right") - 1)
        j = (i + 1) % len(self.c)
        f = (s - self.arc[i]) / (self.arc[i + 1] - self.arc[i])
        return self.c[i].lerp(self.c[j], f), self.across[i].lerp(self.across[j], f).normalized(), self.out[i].lerp(self.out[j], f).normalized()

    def wear(self, s, up, out):
        centre, across, normal = self.frame(s)
        return centre + across * float(up) + normal * float(out)


@dataclass
class BandStation:
    s: float
    normal: float
    profile_angle: float = 0.0


def continuous_band(length):
    """Flat layout and mandrel folds of one strip with two stitched-back ends."""
    mount = MOUNT_STATION
    radius = FOLD_RADIUS
    front_return = 27 * MM
    first = [
        BandStation(s, np.interp(s, (mount, mount + front_return), (2 * radius, 3.55 * MM)), math.pi)
        for s in polyline_samples(mount + front_return, mount, step=0.0025)
    ]
    for phi in np.linspace(0.0, math.pi, 13)[1:-1]:
        first.append(BandStation(mount - radius * math.sin(phi), radius * (1 + math.cos(phi)), math.pi + phi))
    # At the start of the flat middle, the lower leather layer has wrapped around
    # the rod to lie in the same plane as the rest of the strap.
    middle = [BandStation(s, 0.0) for s in polyline_samples(mount, length - mount)]
    last = [
        BandStation(length - q.s, q.normal, -q.profile_angle)
        for q in reversed(first)
    ]
    return first + middle + last


def close_loft(name, rows, mat, coll, uv_coords=None, linings=False):
    """Close each end of a section loft and keep its inside face separate by material."""
    stations, count = len(rows), len(rows[0])
    faces = [(i * count + k, (i + 1) * count + k, (i + 1) * count + j, i * count + j)
             for i in range(stations - 1) for k in range(count) for j in ((k + 1) % count,)]
    faces.extend([tuple(range(count - 1, -1, -1)), tuple((stations - 1) * count + k for k in range(count))])
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([point for row in rows for point in row], [], faces)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    obj.data.materials.append(mat)
    for poly in mesh.polygons:
        poly.use_smooth = len(poly.vertices) == 4
    if linings:
        obj.data.materials.append(material("MM Belt lining", (0.12, 0.021, 0.012, 1.0)))
        obj.data.materials.append(material("MM Burnished edge", (0.26, 0.030, 0.019, 1.0)))
        for p in mesh.polygons:
            if p.index >= (stations - 1) * count:
                p.material_index = 2
            elif 1 <= p.index % count <= 7:
                p.material_index = 1
            elif p.index % count in (0, 8, 9, 10, 11, 12, 16, 17, 18, 19):
                p.material_index = 2
    if uv_coords is not None:
        uv = mesh.uv_layers.new(name="Flat leather layout")
        for polygon in mesh.polygons:
            for li in polygon.loop_indices:
                row, k = divmod(mesh.loops[li].vertex_index, count)
                uv.data[li].uv = uv_coords(row, k)
    return obj


def add_pad_box(name, center, axes, size, bevel, mat, coll):
    """A small solid cast or folded part, bevel baked into its edges."""
    verts = [center + sum((axis * n * extent / 2 for axis, n, extent in zip(axes, corner, size)), Vector())
             for corner in ((-1,-1,-1), (1,-1,-1), (1,1,-1), (-1,1,-1),
                            (-1,-1,1), (1,-1,1), (1,1,1), (-1,1,1))]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], [(0,3,2,1), (4,5,6,7), (0,1,5,4), (1,2,6,5), (2,3,7,6), (3,0,4,7)])
    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    mesh.materials.append(mat)
    mod = obj.modifiers.new("Rounded cast edge", "BEVEL")
    mod.width, mod.segments, mod.affect = bevel, 3, "EDGES"
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return obj


def build_disc(front, axes, coll, gold, rim):
    # Radial cross-section of one casting. Reverse follows the face through
    # the concentric rim into a shallow dome, then closes the flat reverse.
    profile = [(29.0, 0.0), (30.6, 0.45), (31.0, 1.30), (30.5, 2.25),
               (29.1, 3.15), (27.8, 3.05), (27.0, 2.15), (26.0, 1.85),
               (25.3, 2.1), (22.5, 3.65), (18.0, 5.0), (12.0, 6.1), (6.0, 6.7)]
    tangent, up, out = axes
    slices = 72
    verts = [front + MM * (r * math.cos(a) * tangent + r * math.sin(a) * up + d * out)
             for r, d in profile for a in np.linspace(0.0, math.tau, slices, endpoint=False)]
    faces = [(j*slices+i, j*slices+(i+1)%slices, (j+1)*slices+(i+1)%slices, (j+1)*slices+i)
             for j in range(len(profile)-1) for i in range(slices)]
    faces += [tuple(range(slices-1, -1, -1)), tuple((len(profile)-1)*slices+i for i in range(slices))]
    mesh = bpy.data.meshes.new("MM_BuckleDisc")
    mesh.from_pydata(verts, [], faces)
    obj = bpy.data.objects.new("MM_BuckleDisc", mesh)
    coll.objects.link(obj)
    mesh.materials.append(gold)
    mesh.materials.append(rim)
    for poly in mesh.polygons:
        poly.use_smooth = poly.index < (len(profile)-1)*slices
        poly.material_index = int(poly.index // slices in (0, 1, 5, 6, 7))
    return obj


def build_mount(path, side, gold, coll):
    s = side * MOUNT_STATION
    centre, up, out = path.frame(s)
    tangent = up.cross(out) * -1.0
    rod_cent = centre + FOLD_RADIUS * out
    pieces = []
    for suffix, along, depth, width, height, thick in (
        ("Crossbar", 0, 0, 2.5, 42.4, 2.5),
        ("FrontRail", 0.65, 6.7, 5.2, 46.0, 3.5),
        ("UpperReturn", 0.20, 3.2, 4.0, 2.2, 8.6),
        ("LowerReturn", 0.20, 3.2, 4.0, 2.2, 8.6),
    ):
        rise = (22.1 if suffix == "UpperReturn" else -22.1 if suffix == "LowerReturn" else 0.0) * MM
        start = rod_cent + MM * (along * tangent + depth * out) + rise * up
        name = f"MM_Mount_{'L' if side > 0 else 'R'}_{suffix}"
        pieces.append(add_pad_box(name, start, (tangent, up, out), (width*MM, height*MM, thick*MM), 0.5*MM, gold, coll))
    return pieces


def build_clasp(path, gold, coll):
    c, up, out = path.frame(0)
    tangent = -up.cross(out)
    # The left spine carries the disc on two fixing posts; the right box
    # captures the sliding tongue and its sprung tooth. The push end sits below.
    inner = material("MM Clasp metal", (0.35, 0.19, 0.064, 1))
    pieces = []
    components = [
        ("LeftCarrier", 17.0, 0, 3.9, 48.0, 16.0, 2.8, inner),
        ("FixingPostTop", 10.0, 8.2, 7.0, 4.6, 5.5, 5.8, gold),
        ("FixingPostBottom", 10.0, -8.2, 7.0, 4.6, 5.5, 5.8, gold),
        ("Tongue", -13.5, 0, 3.9, 17.0, 10.0, 2.6, gold),
        ("SpringBase", -29.0, 0, 1.25, 25.0, 16.0, 1.8, inner),
        ("KeeperWallTop", -26.5, 7.7, 4.1, 28.0, 2.4, 5.0, inner),
        ("KeeperWallBottom", -26.5, -7.7, 4.1, 28.0, 2.4, 5.0, inner),
        ("KeeperRoof", -26.5, 0, 7.05, 28.0, 16.7, 1.8, inner),
        ("ReleaseSpring", -22.0, -11.5, 4.0, 3.4, 16.2, 1.5, gold),
        ("ReleasePad", -22.0, -21.0, 4.0, 6.3, 4.7, 3.3, gold),
    ]
    for name, x, y, d, w, h, thick, mat in components:
        center = c + MM * (x * tangent + y * up + d * out)
        pieces.append(add_pad_box(f"MM_Clasp_{name}", center, (tangent, up, out), (w*MM,h*MM,thick*MM), 0.4*MM, mat, coll))
    pieces.append(build_disc(c + 9.5 * MM * out, (tangent, up, out), coll, gold,
                             material("MM Gold rim", (0.69, 0.34, 0.071, 1))))
    return pieces


def make_keeper(path, s, leather, coll, side):
    # Face bridges clear 46 mm tall metal and its 9 mm deep fold. The
    # return ends turn under the belt and meet the bodice and seat sides.
    controls = [(-31.0, -4.0), (-29.4, -2.5), (-27.2, 1.0), (-25.2, 6.3),
                (-23.7, 10.1), (-21.2, 10.7), (0.0, 10.7), (21.2, 10.7),
                (23.7, 10.1), (25.2, 6.3), (27.2, 1.0), (29.4, -2.5), (31.0, -4.0)]
    sections = []
    for i, (up, depth) in enumerate(controls):
        a, b = controls[max(i - 1, 0)], controls[min(i + 1, len(controls) - 1)]
        direction = Vector((b[0] - a[0], b[1] - a[1])).normalized()
        normal = Vector((-direction.y, direction.x))
        width = 8.5 * MM
        if i in (0, len(controls)-1):
            # Seat the stitch ends on the actual exterior (+/- the crease).
            point = path.wear(s, up * MM, depth * MM)
            surface, _, _, _ = path.surface.tree.find_nearest(point)
            _, across, outward = path.frame(s)
            delta = surface - point
            up += delta.dot(across) / MM
            depth += delta.dot(outward) / MM
        sections.append([
            path.wear(s + u * width / 2, (up + q * normal.x) * MM, (depth + q * normal.y) * MM)
            for u, q in ((-1.0,-0.4),(-0.83,-0.9),(0.83,-0.9),(1.0,-0.4),
                         (1.0,0.4),(0.83,0.9),(-0.83,0.9),(-1.0,0.4))
        ])
    return close_loft(f"MM_BeltKeeper_{side}", sections, leather, coll)


def build_belt(suit_shell, body, rig, coll):
    surface = WaistSurface(suit_shell)
    path = BeltPath(surface)
    leather = material("MM Oxblood leather", (0.28, 0.028, 0.021, 1))
    gold = material("MM Cast gold", (0.85, 0.52, 0.13, 1))
    layout = continuous_band(path.length)
    # Each row is one section of the originally flat strip. The ends fold
    # around their crossbars as the strip is worn along the tape line.
    rows = [[path.wear(q.s+math.sin(q.profile_angle)*n, v, q.normal+math.cos(q.profile_angle)*n)
             for v, n in PROFILE] for q in layout]
    flat_distance = np.concatenate(([0.0], np.cumsum([
        math.hypot(b.s - a.s, b.normal - a.normal) for a, b in zip(layout, layout[1:])])))
    belt = close_loft("MM_Belt", rows, leather, coll, linings=True,
                      uv_coords=lambda i, k: (flat_distance[i]/flat_distance[-1], k/len(PROFILE)))
    keepers = [make_keeper(path, float(path.arc[i]), leather, coll, side)
               for i, side in ((91, "L"), (165, "R"))]
    hardware = [*build_mount(path, 1, gold, coll), *build_mount(path, -1, gold, coll), *build_clasp(path, gold, coll)]
    bpy.context.view_layer.update()

    weights_by_surface = [obj for obj in suit_shell if obj.vertex_groups]
    support = sl.SkinSource(weights_by_surface[0] if weights_by_surface else body,
                            keep=lambda _, p: abs(p.x) < 0.24 and 1.05 < p.z < 1.29)
    front_weights = sl.finish(support.weights_at(path.c[0]))

    def station_weight(s):
        w = support.weights_at(path.frame(s)[0])
        q = min(s % path.length, (-s) % path.length)
        f = sl.smooth((q - (MOUNT_STATION + 6 * MM)) / (29 * MM))
        blend = {}
        sl.add(blend, w, f)
        sl.add(blend, front_weights, 1.0 - f)
        return sl.finish(blend)

    sl.bind(belt, rig, [w for station in layout for w in [station_weight(station.s)] * len(PROFILE)])
    for obj in keepers:
        sl.bind(obj, rig, [sl.finish(support.weights_at(v)) for v in sl.world_verts(obj)])
    for obj in hardware:
        sl.bind(obj, rig, [front_weights] * len(obj.data.vertices))

    belt["flat_length_mm"] = float(flat_distance[-1] / MM)
    belt["width_mm"] = float(BELT_WIDTH / MM)
    belt["construction"] = "Closed lined strip. Ends fold back onto their own outer leather over the two bars."
    take = [belt, *keepers, *hardware]
    report = belt_measurements(take, suit_shell, path, rows, flat_distance)
    return take, report


def belt_measurements(parts, suit_shell, path, rows, flat_distance):
    mesh = {p.name: ml.world_mesh(p, triangles=True) for p in parts}
    self_crossings, pairs = ml.crossings(mesh)
    suit = dict(zip((p.name for p in suit_shell), (ml.world_mesh(p, triangles=True) for p in suit_shell)))
    trees = {name: BVHTree.FromPolygons(v, f, all_triangles=True) for name, (v, f) in suit.items()}
    clear = {}
    for name, (v, f) in mesh.items():
        own = BVHTree.FromPolygons(v, f, all_triangles=True)
        clear[name] = {shell: len(own.overlap(tree)) for shell, tree in trees.items()}
    chest = path.surface.tree
    clearance = [chest.find_nearest(p)[3] / MM for row in rows[30:-30] for p in row]
    return {
        "waist_path_mm": path.length / MM,
        "flat_strip_mm": float(flat_distance[-1] / MM),
        "width_mm": BELT_WIDTH / MM,
        "ordinary_section_thickness_mm": 3.0,
        "raised_edge_thickness_mm": 3.65,
        "waist_stations_world_z_m": [path.c[k].z for k in (0, 64, 128, 192)],
        "working_span_clearance_mm": [float(np.min(clearance)), float(np.median(clearance)), float(np.max(clearance))],
        "self_crossings": self_crossings,
        "contacts": {" / ".join(key): count for key, count in pairs.items()},
        "shell_crossings": clear,
    }


def append_meshes(path, names, coll, rig):
    if not path.is_file():
        raise FileNotFoundError(path)
    with bpy.data.libraries.load(str(path), link=False) as (available, loaded):
        missing = set(names) - set(available.objects)
        if missing:
            raise ValueError(f"{path.name} is missing {', '.join(sorted(missing))}")
        loaded.objects = list(names)
    for obj in loaded.objects:
        if obj.type != "MESH":
            raise ValueError(f"{obj.name} is not an approved mesh object")
        coll.objects.link(obj)
        world = obj.matrix_world.copy()
        obj.parent = None
        obj.matrix_world = world
        for mod in obj.modifiers:
            if mod.type == "ARMATURE":
                mod.object = rig
        obj.hide_viewport = obj.hide_render = False
        obj.hide_set(False)
    bpy.context.view_layer.update()
    return loaded.objects


def fuller_suit(objects, no_deform):
    for obj in objects:
        if obj.name in no_deform:
            continue
        if obj.data.shape_keys:
            raise ValueError(f"Cannot grade live shape keys on {obj.name}; pass a fitted shell")
        matrix = obj.matrix_world.copy()
        inverse = matrix.inverted()
        for vertex in obj.data.vertices:
            coord = matrix @ vertex.co
            result = Vector(fuller_world_point(coord))
            if result != coord:
                vertex.co = inverse @ result
        obj.data.update()


def display_body(body, mask_codes):
    mask = sl.hidden_by_code(body.data, mask_codes) if mask_codes else None
    if mask is None:
        return body
    copy = body.copy()
    copy.data = body.data.copy()
    copy.name = "MM_DisplaySkin"
    bpy.context.scene.collection.objects.link(copy)
    facet = {}
    body.data.calc_loop_triangles()
    for tri in body.data.loop_triangles:
        facet[tri.polygon_index] = mask(tri)
    bm = bmesh.new()
    bm.from_mesh(copy.data)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if facet[f.index]], context="FACES")
    bm.to_mesh(copy.data)
    bm.free()
    body.hide_render = True
    body.hide_set(True)
    return copy


def collection(name):
    coll = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)
    return coll


def fit_workbench(fit, args):
    bpy.ops.wm.open_mainfile(filepath=str(BENCH / f"might-maiden-reference-{fit}.blend"))
    bpy.context.preferences.filepaths.save_version = 0
    rig = bpy.data.objects["Armature"]
    body = bpy.data.objects[BODY_NAMES[0]]
    belt_collection = collection("Might Maiden · Belt and buckle")
    if args.belt_study:
        _, report = build_belt([body], body, rig, belt_collection)
        report["input"] = "Vanilla-shape waist study" if fit == "standard" else "Fuller-shape waist study"
        return report

    suit = append_meshes(args.suit, args.suit_objects, collection("Might Maiden · Bodysuit and gauntlets"), rig)
    boots = append_meshes(args.boots, args.boot_objects, collection("Might Maiden · Boots"), rig)
    if fit == "fuller":
        fuller_suit(suit, args.fixed_suit_objects)
    if not args.shell_objects or not set(args.shell_objects) <= set(args.suit_objects):
        raise ValueError("Pass the approved belt support surfaces through --shell-objects")
    shell = [obj for obj in suit if obj.name in args.shell_objects]
    belt, report = build_belt(shell, body, rig, belt_collection)
    skin = display_body(body, args.mask_codes)
    skin.color = (0.56, 0.36, 0.26, 1)
    for obj in suit:
        obj["mm_review_piece"] = "gauntlet" if "glove" in obj.name.lower() or "gauntlet" in obj.name.lower() else "suit"
    for obj in boots:
        is_skin = obj.name.lower().endswith("_skin")
        obj["mm_review_piece"] = "skin" if is_skin else "boot"
        if is_skin:
            obj.color = skin.color
    for obj in belt:
        obj["mm_review_piece"] = "belt"
    skin["mm_review_piece"] = "skin"
    scene = bpy.context.scene
    scene["mm_fit"] = fit
    scene["mm_geometry_stage"] = "working comparison"
    workbench = BENCH / f"might-maiden-{fit}.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(workbench), relative_remap=False, compress=True)
    report["input"] = str(args.suit)
    report["workbench"] = str(workbench)
    report["objects"] = [obj.name for obj in [*suit, *boots, *belt]]
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    csv = lambda value: [name for name in value.split(",") if name]
    parser.add_argument("--fit", choices=["standard", "fuller", "both"], default="both")
    parser.add_argument("--suit", type=Path, default=BENCH / "might-maiden-suit-standard.blend")
    parser.add_argument("--boots", type=Path, default=BENCH / "might-maiden-boots.blend")
    parser.add_argument("--suit-objects", type=csv, default=[])
    parser.add_argument("--shell-objects", type=csv, default=[])
    parser.add_argument("--fixed-suit-objects", type=csv, default=[])
    parser.add_argument("--boot-objects", type=csv, default=[])
    parser.add_argument("--mask-codes", type=lambda val: list(map(int, csv(val))), default=[95, 150])
    parser.add_argument("--belt-study", action="store_true")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    if not args.belt_study and not (args.suit_objects and args.boot_objects):
        parser.error("Pass both approved donor object lists or invoke --belt-study")
    REVIEW.mkdir(parents=True, exist_ok=True)
    for fit in (("standard", "fuller") if args.fit == "both" else [args.fit]):
        report = fit_workbench(fit, args)
        filename = f"{fit}-belt{'-study' if args.belt_study else ''}.json"
        (REVIEW / filename).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(f"OUT {fit} belt measures: {REVIEW / filename}")


if __name__ == "__main__":
    main()
