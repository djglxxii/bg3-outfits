"""Might Maiden shared Type 1 boot fitting workbench. Run from the repo root.

tools/bin/blender.cmd --background reference/game/workbench/might-maiden-reference-standard.blend
    --python-exit-code 1 --python tools/fit_might_maiden_boots.py -- [--poses] [--no-render]

The closed leather upper grafts the workshop's Dragon Officer calf panel to the
Harlequin rounded-foot last. No third-party mod mesh is loaded. The review mesh
has material regions and UVs for the skin replacement. Garment UV layout and
export are later stages.
"""
import argparse
from collections import Counter
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "reference/game/workbench"
REVIEW = WORK / "build-might-maiden/boots"
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / ".claude/skills/bg3-outfit-blender/scripts")]
import anim_poses
import meshlib as ml
import mp_objlib as ob
import render_sock_hop_shoes as rv
import skinlib as sk
import shoelib as sl

COLS = 96
DO_RING = 42                           # Both donor upper grids run back -> outside -> front -> inside.
HQ_RING = 11
HQ_LAST_ZIP_RING = 18                  # Ends at z 173–175 mm, above ankle/vamp transition.
RIM_Z = .446                           # Near 28% of 1.58 m at the front-view reference.
TILT = math.radians(3)                 # Draw in the common frame of both donors, then restore their native rest tilt.
TILT_AT = (-.056, .073)
MASKS = (150, 36, 15)                  # feet, shins, knees
COLLECTION = "MM_BootsItem"
REGION_ATTR = "MM_BootRegion"

SHAFT, VAMP, COUNTER, RIM, LINER, CUFF, CUFF_BACK, INSOLE, OUTSOLE, HEEL, TIP, TAPE, COIL, SLIDER = range(1, 15)
COLOURS = {
    SHAFT: (.032, .105, .193),
    VAMP: (.032, .105, .193),
    COUNTER: (.028, .086, .156),
    RIM: (.026, .084, .157),
    LINER: (.017, .032, .054),
    CUFF: (.041, .120, .221),
    CUFF_BACK: (.025, .069, .123),
    INSOLE: (.034, .073, .119),
    OUTSOLE: (.017, .048, .090),
    HEEL: (.027, .081, .152),
    TIP: (.013, .030, .052),
    TAPE: (.018, .041, .066),
    COIL: (.026, .065, .125),
    SLIDER: (.044, .080, .124),
}
REGIONS = {
    SHAFT: "Shaft leather", VAMP: "Vamp leather", COUNTER: "Counter", RIM: "Turned upper edges",
    LINER: "Boot lining", CUFF: "Turned cuff", CUFF_BACK: "Cuff return",
    INSOLE: "Footbed and arch support", OUTSOLE: "Outsole", HEEL: "Covered heel", TIP: "Top lift",
    TAPE: "Zip tape and guard", COIL: "Zip coil", SLIDER: "Zipper pull",
}


def arguments():
    p = argparse.ArgumentParser()
    p.add_argument("--poses", action="store_true")
    p.add_argument("--no-render", action="store_true")
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    return p.parse_args(args)


def donors(file, *objects):
    with bpy.data.libraries.load(str(WORK / f"{file}.blend"), link=False) as (src, dest):
        assert set(objects) <= set(src.objects), (file, objects)
        dest.objects = list(objects)
    return dest.objects


def points(obj):
    return sl.tilt([v.co for v in obj.data.vertices], -TILT, TILT_AT)


def shape_foot(p):
    """Lower Harlequin's 100 mm heel and its platform without flattening the vamp or footbed."""
    q = p.copy()
    zfade = 1 - ml.smoothstep(.125, .199, q.z)
    rear = .014 * (1 - ml.smoothstep(-.092, .027, q.y))
    front = .015 * ml.smoothstep(.012, .086, q.y)
    q.z -= zfade * (rear * min(1, max(0, (q.z - .004) / .093))
                    + front * min(1, max(0, (q.z - .003) / .026)))
    q.y += .004 * ml.smoothstep(.040, .131, q.y)
    return q


def flex_at_ankle(p):
    """Shallow front and back compression across the bent last, easing into uninterrupted side leather."""
    q = p.copy()
    normal = Vector((p.x - .098, p.y + .057, 0)).normalized()
    z = q.z + .115 * (p.x - .098)
    def ridge(at, width):
        return math.exp(-((z - at) / width) ** 2)
    front = (1.6 * ridge(.150, .007) - .7 * ridge(.162, .005) + 1.3 * ridge(.177, .006)
             - .5 * ridge(.187, .005) + .7 * ridge(.199, .007))
    back = .8 * ridge(.150, .008) + 1.0 * ridge(.175, .006) - .6 * ridge(.164, .006)
    return q + normal * .001 * (max(0, normal.y) ** 5 * front + max(0, -normal.y) ** 5 * back)


def upper_part(dragon, harlequin):
    """Join corresponding rings directly, omitting one column where the medial zipper opens."""
    shaft = points(dragon)[:(DO_RING + 1) * COLS]
    for p in shaft:
        p.z += (RIM_Z - .440) * ml.smoothstep(.26, .44, p.z)
    foot = points(harlequin)
    foot_first = HQ_RING * COLS
    foot_face_set = [tuple(p.vertices) for p in harlequin.data.polygons]
    n = len(foot) // 2                    # Donors were paired by concatenating a mirrored copy.
    assert all(p.x > .025 for p in foot[:n]) and all(p.x < -.025 for p in foot[n:])
    for j in range(COLS):
        distance = (shaft[DO_RING * COLS + j] - foot[foot_first + j]).length
        assert distance < .007, (j, distance)
    seam = [shaft[DO_RING * COLS + j] - foot[foot_first + j] for j in range(COLS)]
    for i in range(foot_first, n):
        p = foot[i]
        t = ml.smoothstep(.163, .215, p.z)
        p = flex_at_ankle(shape_foot(p)) + seam[i % COLS] * t
        foot[i] = shaft[DO_RING * COLS + i % COLS] if i < foot_first + COLS else p
    # Keep the donor's boot leather, excluding its obsolete rolled edge and facing.
    vertices = shaft + foot[foot_first + COLS:n]
    zip_column = min(range(COLS), key=lambda j: shaft[4 * COLS + j].x + shaft[4 * COLS + (j + 1) % COLS].x)
    zip_last = DO_RING + HQ_LAST_ZIP_RING - HQ_RING
    zip_lips = [(vertices[i * COLS + zip_column], vertices[i * COLS + (zip_column + 1) % COLS])
                for i in range(4, zip_last + 1)]
    first = 4 * COLS
    face_list = []
    tags = []
    for p in dragon.data.polygons:
        f = tuple(p.vertices)
        if min(f) < first or max(f) >= len(shaft):
            continue
        if set(j % COLS for j in f) == {zip_column, (zip_column + 1) % COLS}:
            continue
        face_list.append(f)
        tags.append(SHAFT)
    offset = DO_RING * COLS - foot_first
    for f in foot_face_set:
        if min(f) < foot_first or max(f) >= n:
            continue
        ff = tuple(j + offset for j in f)
        if max(ff) < (zip_last + 1) * COLS and set(j % COLS for j in ff) == {zip_column, (zip_column + 1) % COLS}:
            continue
        p = sum((vertices[j] for j in ff), Vector()) / len(ff)
        face_list.append(ff)
        tags.append(COUNTER if p.y < -.081 and p.z < .157 else VAMP if p.z < .186 else SHAFT)
    part = ml.Part()
    part.add(vertices, face_list, tags)
    ml.tidy(part)
    return part, zip_lips, shaft[4 * COLS:5 * COLS]


def cuff_part(upper, ring, lips):
    """Re-dress the donor turn on the new top line, with a shallow back notch and an actual split."""
    V, F = upper.verts, upper.faces
    tree, _ = ml.tree_any(V, F)
    centre = Vector((sum(p.x for p in ring) / COLS, sum(p.y for p in ring) / COLS, RIM_Z))
    signed_angle = lambda p: math.atan2(p.y - centre.y, p.x - centre.x)
    angles = [signed_angle(p) for p in lips[0]]
    gap_lo, gap_hi = min(angles), max(angles)
    assert .01 < gap_hi - gap_lo < .12, angles
    # Keep the original 45 mm fold at each side. The source's subtle lower-edge notch
    # is moved to the rear seam, leaving the folded-through zipper on the inside.
    profile_sides = []
    cuff_outer, cuff_inner = [], []
    for angle in np.linspace(gap_hi + .005, gap_lo + math.tau - .005, COLS):
        d = Vector((math.cos(angle), math.sin(angle), 0))
        rear_angle = abs((angle + math.pi / 2 + math.pi) % math.tau - math.pi)
        notch = .011 * max(0, 1 - rear_angle / .18)
        low_z = RIM_Z - .046 + notch
        top = centre.copy()
        radius = max((p - centre).dot(d) for p in ring)
        # Ring's chord gives the precise meeting point, even inside its zipper split.
        for a, b in zip(ring, ring[1:] + ring[:1]):
            e = b - a
            den = d.x * e.y - d.y * e.x
            if abs(den) < 1e-12:
                continue
            t = ((a.x - centre.x) * d.y - (a.y - centre.y) * d.x) / den
            if 0 <= t <= 1 and (a + e * t - centre).dot(d) > 0:
                radius = (a + e * t - centre).dot(d)
                break
        top += d * radius
        cross = [top - d * .00125 + Vector((0, 0, .0008)),
                 top - d * .0004 + Vector((0, 0, .0020)),
                 top + d * .0014 + Vector((0, 0, .0028)),
                 top + d * .0034 + Vector((0, 0, .0018))]
        for j, z in enumerate(np.linspace(RIM_Z - .001, low_z, 10)):
            origin = Vector((centre.x, centre.y, z))
            # At either zip lip hug the actual closed zipper width. These rows run
            # within the donor ring and are interpolated from its top projection.
            hit = tree.ray_cast(origin + d * .21, -d, .24)[0]
            if hit is None or (hit - origin).dot(d) < 0:
                hit = Vector((top.x, top.y, z))
            bulge = math.sin(math.pi * j / 9)
            outer_d = .0035 + .001 * bulge - (.0007 if j == 9 else 0)
            cross.append(hit + d * outer_d)
            if j == 0:
                cuff_outer.append(hit + d * outer_d)
            if j == 9:
                cuff_inner.append(hit + d * .00045)
        cross.extend((cross[-1] - d * .0011 + Vector((0, 0, -.00045)), cuff_inner[-1]))
        for z in np.linspace(low_z + .0045, RIM_Z - .003, 8):
            origin = Vector((centre.x, centre.y, z))
            hit = tree.ray_cast(origin + d * .21, -d, .24)[0]
            if hit is None or (hit - origin).dot(d) < 0:
                hit = Vector((top.x, top.y, z))
            float_off = .0004 if z > RIM_Z - .006 else .0011
            cross.append(hit + d * float_off)
        cross.append(top - d * .0016 + Vector((0, 0, -.0014)))
        profile_sides.append(cross)
    part = ml.Part()
    for a, b in zip(profile_sides, profile_sides[1:]):
        at = part.add(a + b, [], [])
        n = len(a)
        faces = [(at + k, at + (k + 1) % n, at + n + (k + 1) % n, at + n + k) for k in range(n)]
        part.faces.extend(faces)
        part.tags.extend([CUFF if k < 15 else CUFF_BACK for k in range(n)])
    for row, reverse in ((profile_sides[0], True), (profile_sides[-1], False)):
        face = row[::-1] if reverse else row
        part.add(face, [tuple(range(len(face)))], [CUFF_BACK])
    ob.weld(part)
    return part


def zipper_part(lips):
    part = ml.Part()
    front, back, coil_front, coil_back = [], [], [], []
    for l, r in lips:
        centre = (l + r) / 2
        tangent = (r - l).normalized()
        inward = Vector((1, 0, 0))
        # The closed zipper tapes continue beneath both leather lips. The skinward
        # side is the sewn-in soft guard. The lowered coil stays off the skin.
        inside = .0011 * inward
        front.append([l - .0025 * tangent + inside, r + .0025 * tangent + inside])
        back.append([p + inward * .0011 for p in front[-1]])
        coil_front.append([centre - .0008 * tangent + .0005 * inward,
                           centre + .0008 * tangent + .0005 * inward])
        coil_back.append([p + inward * .001 for p in coil_front[-1]])
    for outside, inside, tag in ((front, back, TAPE), (coil_front, coil_back, COIL)):
        part.extend(ob.slab(outside, inside, tag, tag))
        for a, b in zip(inside, inside[1:]):
            ob.quad(part, a + b[::-1], Vector((1, 0, 0)), tag)
    l, r = lips[2]
    tangent = (r - l).normalized()
    edge = (l + r) / 2 + Vector((-.0006, 0, -.001))
    near_side = Vector((-1, 0, 0))
    out, inside = [], []
    for z, w, depth in ((.004, .0015, .0007), (.002, .0022, .0015), (-.003, .0021, .0013), (-.009, .0013, .0006)):
        p = edge + Vector((0, 0, z))
        out.append([p - w * tangent + near_side * depth, p + w * tangent + near_side * depth])
        inside.append([p - w * tangent - near_side * .0007, p + w * tangent - near_side * .0007])
    part.extend(ob.slab(out, inside, SLIDER, SLIDER))
    for a, b in zip(inside, inside[1:]):
        ob.quad(part, a + b[::-1], Vector((1, 0, 0)), SLIDER)
    ob.weld(part)
    return part


def sole_parts(harlequin):
    v = points(harlequin)
    regions = harlequin.data.attributes["HQ_Region"].data
    groups = {name: ml.Part() for name in ("MM_BootSole", "MM_BootHeel")}
    for p in harlequin.data.polygons:
        f = tuple(p.vertices)
        if v[f[0]].x < 0:
            continue
        tag = regions[p.index].value
        name = "MM_BootHeel" if tag in (96, 97) else "MM_BootSole"
        tag = {94: INSOLE, 95: OUTSOLE, 96: HEEL, 97: TIP, 103: RIM, 105: OUTSOLE}[tag]
        group = groups[name]
        group.add([shape_foot(v[i]) for i in f], [tuple(range(len(f)))], [tag])
    for part in groups.values():
        ob.weld(part)
    return groups


def material(label, colour, roughness):
    m = bpy.data.materials.new(label)
    m.diffuse_color = (*colour, 1.0)
    m.roughness = roughness
    m.use_nodes = True
    shader = m.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*colour, 1)
    shader.inputs["Roughness"].default_value = roughness
    if label == "Zipper pull":
        shader.inputs["Metallic"].default_value = .55
    return m


def make_boot_object(name, part, mats, rig, thickness=0.0):
    part.verts = sl.tilt(part.verts, TILT, TILT_AT)
    obj, _ = ml.make_object(name, ml.pair(part), COLLECTION, "MM_BootPrototype",
                            tag_attr=REGION_ATTR, provisional_uv=False)
    obj.data.materials.clear()
    for m in mats:
        obj.data.materials.append(m)
    for p, tag in zip(obj.data.polygons, obj.data.attributes[REGION_ATTR].data):
        p.material_index = tag.value - 1
    # The continuous lining runs from the closed turned edge, down the ankle, to
    # the sole assembly. The zipper split receives its own finished leather edge.
    if thickness:
        bpy.context.view_layer.objects.active = obj
        shell = obj.modifiers.new("Leather plus lining", "SOLIDIFY")
        shell.thickness = thickness
        shell.offset = -1
        shell.use_even_offset = True
        shell.material_offset = LINER - SHAFT
        shell.material_offset_rim = RIM - SHAFT
        bpy.ops.object.modifier_apply(modifier=shell.name)
        for p in obj.data.polygons:
            if p.material_index >= LINER - 1:
                p.material_index = LINER - 1
    sk.bind(obj, rig, [{"Knee_L" if p.x > 0 else "Knee_R": 1.0} for p in sk.world_verts(obj)])
    return obj


def replace_leg(source, rig):
    skin = source.copy()
    skin.data = source.data.copy()
    skin.name = skin.data.name = "MM_BootLeg_Skin"
    bpy.data.collections[COLLECTION].objects.link(skin)
    skin.hide_viewport = skin.hide_render = False
    skin.hide_set(False)
    coords = np.array([tuple(v.co) for v in skin.data.vertices])
    # Both boot and lining are opaque around this form. Above 0.22 m keep
    # Dragon Officer's skin exactly, including its unchanged thigh boundary.
    t = 1 - ml.smoothstep_array(.155, .220, coords[:, 2])
    for sign in (1, -1):
        m = coords[:, 0] * sign > 0
        cx = sign * .098
        coords[m, 0] = cx + (coords[m, 0] - cx) * (1 - .12 * t[m])
        coords[m, 1] = -.057 + (coords[m, 1] + .057) * (1 - .10 * t[m])
        coords[m, 2] += .008 * t[m]
    skin.data.vertices.foreach_set("co", coords.ravel().astype(np.float32))
    sk.bind(skin, rig, sk.vertex_weights(source))
    return skin


def body_triangles(body):
    body.data.calc_loop_triangles()
    code = ml.body_region_codes(body)
    visible = []
    for t in body.data.loop_triangles:
        if not all(any(abs(code[i] - c) <= 2 for c in MASKS) for i in t.vertices):
            visible.append(tuple(t.vertices))
    return [body.matrix_world @ v.co for v in body.data.vertices], visible


def report_rest(meshes, body, skin, lips):
    own, pairs = ml.crossings(meshes)
    merged = {n: BVHTree.FromPolygons(V, F, all_triangles=True) for n, (V, F) in meshes.items()}
    reshaped = meshes[skin.name]
    skin_tree = merged[skin.name]
    body_tree = BVHTree.FromPolygons(*body_triangles(body), all_triangles=True)
    upper = meshes["MM_BootUpper"][0]
    report = {
        "masks": {"feet": 150, "shins": 36, "knees": 15},
        "triangles": {n: len(F) for n, (_, F) in meshes.items()},
        "manifold": {},
        "self_crossings": own,
        "component_crossing_pairs": {f"{a}/{b}": k for (a, b), k in pairs.items()},
        "boot_body_crossings_at_rest": {n: len(t.overlap(body_tree)) for n, t in merged.items() if n != skin.name},
        "upper_cuff_clearance_without_skin_mm": {},
        "bounds_mm": {n: np.round(np.array([[min(p[i] for p in V), max(p[i] for p in V)]
                                         for i in range(3)]) * 1000, 2).tolist() for n, (V, _) in meshes.items()},
        "skin_vertices_over_rim": sum(p.z > .449 for p in reshaped[0]),
        "zip_split_mm": [round((r - l).length * 1000, 2) for l, r in (lips[0], lips[-1])],
        "zip_height_draw_frame_mm": [round((lips[k][0].z + lips[k][1].z) * 500, 2) for k in (-1, 0)],
    }
    for n in meshes:
        o = bpy.data.objects[n]
        edges = Counter(k for p in o.data.polygons for k in p.edge_keys)
        report["manifold"][n] = {str(k): sum(v == k for v in edges.values()) for k in sorted(set(edges.values()))}
    cuff = bpy.data.objects["MM_BootCuff"]
    cuff_points = meshes[cuff.name][0]
    t = merged["MM_BootUpper"]
    for label, seed in (("front", (0.1, .010, .405)), ("rear", (.10, -.13, .403)), ("lateral", (.17, -.06, .400))):
        p = min(cuff_points, key=lambda v: (v - Vector(seed)).length)
        nearest = t.find_nearest(p)
        report["upper_cuff_clearance_without_skin_mm"][label] = round(nearest[3] * 1000, 2)
    report["skin_clearance_by_band_mm"] = {
        str(z): round(ml.clearance([p for p in upper if abs(p.z - z) < .011], skin_tree)[0], 2)
        for z in (.164, .195, .233, .270, .320, .371, .418, .442)
    }
    return report


def rendering(names, body, skin):
    visible = "MM_BootReviewBody"
    vertices, faces = body_triangles(body)
    mesh = bpy.data.meshes.new(visible)
    mesh.from_pydata(vertices, [], faces)
    plate = bpy.data.objects.new(visible, mesh)
    bpy.context.scene.collection.objects.link(plate)
    for p in mesh.polygons:
        p.use_smooth = True
    skin_tone = (.65, .47, .33, 1)
    plate.data.materials.append(material("Might Maiden review skin", skin_tone[:3], .53))
    previous = list(skin.data.materials)
    skin.data.materials.clear()
    skin.data.materials.append(plate.data.materials[0])
    scene = bpy.context.scene
    # Reuse the workshop's matched orthographic framing and select material
    # shading here so the seam and the sole have their own surface colours.
    original = rv.review
    def review(folder, selected, views, center, mmpx):
        scene.render.engine = "BLENDER_WORKBENCH"
        scene.view_settings.view_transform = "Standard"
        scene.render.film_transparent = False
        sh = scene.display.shading
        sh.light = "STUDIO"
        sh.studio_light = "paint.sl"
        sh.color_type = "MATERIAL"
        sh.show_cavity = True
        sh.cavity_type = "BOTH"
        sh.curvature_ridge_factor = .95
        sh.curvature_valley_factor = .74
        sh.show_shadows = True
        sh.background_type = "WORLD"
        if scene.world is None:
            scene.world = bpy.data.worlds.new("Review background")
        scene.world.color = (.037, .043, .054)
        for o in scene.objects:
            if o.type == "MESH":
                o.hide_render = o.name not in selected
        data = bpy.data.cameras.get("MM_BootReviewCamera") or bpy.data.cameras.new("MM_BootReviewCamera")
        camera = bpy.data.objects.get(data.name)
        if camera is None:
            camera = bpy.data.objects.new(data.name, data)
            scene.collection.objects.link(camera)
        data.type = "ORTHO"
        scene.camera = camera
        for label, direction, width, height in views:
            d = Vector(direction).normalized()
            camera.location = Vector(center) + d
            camera.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
            data.ortho_scale = max(width, height) * mmpx
            scene.render.resolution_x, scene.render.resolution_y = width, height
            scene.render.resolution_percentage = 100
            scene.render.filepath = str(folder / f"{label}.png")
            bpy.ops.render.render(write_still=True)
    review(REVIEW, names + [visible, skin.name], (("front", (0, 1, 0), 740, 930),
           ("side", (1, 0, 0), 740, 930), ("back", (0, -1, 0), 740, 930),
           ("three-quarter", (.70, .67, .12), 740, 930)), (0, -.015, .29), .00068)
    review(REVIEW, names, (("off-body", (.83, -.32, .55), 740, 880),
           ("zip-and-cuff", (-.90, -.27, .35), 800, 830)), (.094, -.056, .326), .00057)
    skin.data.materials.clear()
    for m in previous:
        skin.data.materials.append(m)
    bpy.data.objects.remove(plate, do_unlink=True)
    bpy.data.meshes.remove(mesh)
    assert original is rv.review


def main():
    args = arguments()
    REVIEW.mkdir(parents=True, exist_ok=True)
    rig = bpy.data.objects["Armature"]
    body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
    dragon, dragon_skin = donors("dragon-officer", "DO_BootUpper", "DO_Leg_Skin")
    harlequin, hq_sole = donors("harlequin", "HQ_BootUpper", "HQ_BootSole")
    upper, lips, ring = upper_part(dragon, harlequin)
    cuff = cuff_part(upper, ring, lips)
    zipper = zipper_part(lips)
    mats = [material(REGIONS[tag], COLOURS[tag], .42 if tag in (VAMP, SHAFT, CUFF, HEEL) else .53)
            for tag in sorted(REGIONS)]
    parts = {"MM_BootUpper": upper, "MM_BootCuff": cuff, **sole_parts(hq_sole), "MM_BootZip": zipper}
    made = [make_boot_object(n, p, mats, rig, .0016 if n == "MM_BootUpper" else 0) for n, p in parts.items()]
    skin = replace_leg(dragon_skin, rig)
    meshes = {o.name: ml.world_mesh(o, triangles=True) for o in [*made, skin]}
    rest = report_rest(meshes, body, skin, lips)
    (REVIEW / "rest.json").write_text(json.dumps(rest, indent=2) + "\n", encoding="utf-8")
    print("OUT", json.dumps(rest, indent=2), flush=True)
    for donor in (dragon, dragon_skin, harlequin, hq_sole):
        bpy.data.objects.remove(donor, do_unlink=True)
    for o in bpy.context.scene.objects:
        if o.type == "MESH":
            on = o in made or o is skin
            o.hide_render = not on
            o.hide_set(not on)
    bpy.ops.wm.save_as_mainfile(filepath=str(WORK / "might-maiden-boots.blend"))
    if args.poses:
        run_poses(rig, body, made, skin)
    if not args.no_render:
        rendering(list(parts), body, skin)


if __name__ == "__main__":
    main()
