"""Pre-export checks for one BG3 garment mesh in Blender. Read-only.

Headless (exits non-zero when any check fails):

    tools\\bin\\blender.cmd --background <scene.blend> --python-exit-code 1 ^
        --python .claude\\skills\\bg3-outfit-blender\\scripts\\check_garment.py -- ^
        --garment HUM_F_ARM_AshCourtCoat_Body [--body HUM_F_NKD_Body_A_Mesh] ^
        [--no-poses] [--cloth] [--json projects\\<slug>\\review\\garment-check.json]

Live Blender through the Blender MCP (execute_blender_code):

    ns = {"__name__": "bg3_check_garment"}
    exec(open(r"C:\\src\\Outfits\\.claude\\skills\\bg3-outfit-blender\\scripts\\check_garment.py").read(), ns)
    print(ns["format_report"](ns["check"]("HUM_F_ARM_AshCourtCoat_Body")))

The measurable rows of the garment review (docs/garment-review.md), on the workbench pieces before they are joined:

    tools\\bin\\blender.cmd --background <workbench.blend> --python-exit-code 1 ^
        --python .claude\\skills\\bg3-outfit-blender\\scripts\\check_garment.py -- ^
        --construction --pieces KN_Top,KN_TopCords,KN_Skirt --hanging KN_Skirt [--cords KN_TopCords] ^
        [--json projects\\<item>\\review\\construction-check.json]

    ns["format_construction"](ns["check_construction"](["KN_Top", "KN_TopCords"], hanging=["KN_Skirt"]))

It reports, per piece: the share of the piece with a back layer and its thickness, its open (raw) edges, how far a
hanging piece lies inside the body's tape-measure line, and cord ends that reach nothing. These are warnings that go
into the review's table; they never replace its questions.

The script poses the garment's armature to test deformation, then restores
every pose bone and the armature's pose/rest setting. It never saves the file.

Each check is "fail" (the builder, Divine or the game is known to reject or
break on it), "warn" (a documented risk that may be deliberate) or "ok".
Body-relative checks are warnings only, because a garment's mask slots hide the
body regions it covers, and footwear legitimately encloses the foot.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Quaternion, Vector
from mathutils.bvhtree import BVHTree

PENETRATION = 0.0015      # metres below the skin counted as clipping (Neon validation threshold)
NEAR_BODY = 0.03          # faces further than this from the skin are not tested for facing
UV_GRID = 512             # coverage/overlap raster resolution
TEXTURE_SIZE = 2048       # texel density is reported for this map size
TARGET_DENSITY = 1300     # texels per metre at 2048 (docs/outfit-art-workflow.md)
MAX_INFLUENCES = 4        # Divine drops influences beyond four
# The construction checks' limits are mine until the user confirms them (docs/garment-review.md).
THICK_REACH = 0.008       # a back layer is looked for this far behind a face (metres)
THIN_SHARE = 0.10         # warn when less than this share of a piece has a back layer [mine]
HULL_LIMIT = 5.0          # mm a hanging piece may lie inside the tape-measure line [mine, docs/garment-review.md §2]
HULL_SLAB = 10.0          # mm height of each body section
SEAM_REACH = 0.001        # an open edge this close to another piece is sewn or butted to it (metres) [mine]
CORD_REACH = 0.004        # a cord end within this of another surface is held by it (metres) [mine]
ARM_BONES = ("shoulder", "elbow", "wrist", "finger")     # BG3's Shoulder_* is the upper arm; Scapula_* stays
CORD_WORDS = ("cord", "lace", "tie", "strap", "tail", "string", "sash", "ribbon", "drawstring")


class Report:
    def __init__(self, garment: str):
        self.data = {"garment": garment, "checks": [], "metrics": {}, "poses": {}}

    def add(self, status: str, name: str, detail: str = "") -> None:
        self.data["checks"].append({"status": status, "check": name, "detail": detail})

    def metric(self, key: str, value) -> None:
        self.data["metrics"][key] = value


def _visible(obj) -> bool:
    try:
        return obj.visible_get()
    except RuntimeError:  # not in the active view layer
        return False


def _armature_modifiers(obj):
    return [m for m in obj.modifiers if m.type == "ARMATURE"]


def _find_body(garment, rig, name: str | None):
    if name:
        return bpy.data.objects.get(name)
    candidates = [o for o in bpy.data.objects
                  if o.type == "MESH" and o is not garment and "_NKD_Body" in o.name
                  and "LOD" not in o.name.upper()]
    bound = [o for o in candidates if any(m.object is rig for m in _armature_modifiers(o))]
    return (bound or candidates or [None])[0]


def _world_bvh(obj, depsgraph):
    evaluated = obj.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh()
    matrix = obj.matrix_world
    verts = [matrix @ v.co for v in mesh.vertices]
    polys = [tuple(p.vertices) for p in mesh.polygons]
    evaluated.to_mesh_clear()
    return BVHTree.FromPolygons(verts, polys, all_triangles=False), verts, polys


# --------------------------------------------------------------------------- structure

def _check_structure(r: Report, garment, rig, cloth: bool = False) -> None:
    mods = _armature_modifiers(garment)
    if len(mods) != 1 or mods[0].object is None:
        r.add("fail", "one armature modifier", f"found {len(mods)}; the garment must be skinned to one vanilla skeleton")
    else:
        r.add("ok", "one armature modifier", mods[0].object.name)
    if rig is None:
        return
    if garment.parent is not rig:
        r.add("warn", "garment parented to armature",
              f"parent is {garment.parent.name if garment.parent else 'none'}; repo exports parent the garment to the rig")
    if not _visible(rig):
        r.add("fail", "armature visible",
              "the armature is hidden: Blender's glTF exporter skips it, the GLB has no skin and Divine fails with a null reference")
    else:
        r.add("ok", "armature visible")
    if not _visible(garment):
        r.add("fail", "garment visible", "hidden objects are left out of the export")
    if rig.data.pose_position != "POSE":
        r.add("warn", "armature in pose position", "armature is set to Rest Position; poses were forced for this check only")

    bones = list(rig.data.bones)
    orders = [b.ls_properties.export_order for b in bones] if bones and hasattr(bones[0], "ls_properties") else []
    if orders and len(set(orders)) != len(orders):
        r.add("fail", "bone export order",
              f"{len(orders) - len(set(orders))} duplicate export_order values; use the armature from the reference body, "
              "whose bone order matches the vanilla skeleton")
    elif orders:
        r.add("ok", "bone export order", f"{len(bones)} bones, unique order")
    r.metric("bones", len(bones))

    # Only the active scene matters: the glTF export uses use_active_scene, so a
    # dedicated export scene holding just the garment and rig avoids this trap.
    others = []
    for obj in bpy.context.scene.objects:
        if obj is garment or obj.type != "MESH":
            continue
        if any(m.object is rig for m in _armature_modifiers(obj)) and obj.parent is not rig:
            others.append(obj.name)
    if others:
        r.add("fail", "no other unparented meshes on this skeleton",
              "these meshes use the same armature but are not parented to it, which stops the glTF exporter writing "
              "JOINTS_0/WEIGHTS_0 (Divine: 'Node has skin defined, but mesh has no joints data'); export from a scene "
              "holding only the garment and its skeleton: " + ", ".join(sorted(others)[:12]))
    else:
        r.add("ok", "no other unparented meshes on this skeleton")

    lp = getattr(garment.data, "ls_properties", None)
    if lp is None:
        r.add("warn", "BG3 mesh properties", "io_scene_dos2de is not enabled in this Blender, so ls_properties were not checked")
    else:
        problems = []
        if lp.lod != 0:
            problems.append(f"lod={lp.lod} (the builder expects one LOD0 mesh)")
        if lp.lod_distance != 0:
            problems.append(f"lod_distance={lp.lod_distance} (a non-zero LOD0 distance with no next tier vanishes at range)")
        if lp.rigid:
            problems.append("rigid=True on a skinned garment")
        if lp.cloth and not cloth:
            problems.append("cloth=True on a mesh not checked as cloth: export cloth parts as their own mesh "
                            "and check it with check(..., cloth=True)")
        if cloth and not lp.cloth:
            problems.append("cloth=False on the cloth mesh: the game simulates only meshes flagged Cloth")
        r.add("fail" if problems else "ok", "BG3 mesh properties", "; ".join(problems))
    if cloth:
        _check_cloth_paint(r, garment)

    if not garment.name.endswith("_Body") or "_ARM_" not in garment.name:
        r.add("warn", "object name", f"{garment.name}: the docs use {{PREFIX}}_ARM_{{Module}}_Body")


# --------------------------------------------------------------------------- materials and UVs

def _uv_area(poly, uv) -> float:
    pts = [uv[i].uv for i in poly.loop_indices]
    return 0.5 * abs(sum(pts[i].x * pts[i - 1].y - pts[i - 1].x * pts[i].y for i in range(len(pts))))


def _raster(triangles_uv) -> tuple[int, int]:
    """Count raster cells covered by at least one triangle, and by triangles of two polygons."""
    owner: dict[int, int] = {}
    overlapped: set[int] = set()
    n = UV_GRID
    for poly_index, (a, b, c) in triangles_uv:
        ax, ay, bx, by, cx, cy = a.x * n, a.y * n, b.x * n, b.y * n, c.x * n, c.y * n
        det = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(det) < 1e-12:
            continue
        x0, x1 = max(0, math.floor(min(ax, bx, cx))), min(n - 1, math.ceil(max(ax, bx, cx)))
        y0, y1 = max(0, math.floor(min(ay, by, cy))), min(n - 1, math.ceil(max(ay, by, cy)))
        for y in range(y0, y1 + 1):
            py = y + 0.5
            for x in range(x0, x1 + 1):
                px = x + 0.5
                l1 = ((by - cy) * (px - cx) + (cx - bx) * (py - cy)) / det
                l2 = ((cy - ay) * (px - cx) + (ax - cx) * (py - cy)) / det
                if l1 < 0 or l2 < 0 or l1 + l2 > 1:
                    continue
                cell = y * n + x
                previous = owner.setdefault(cell, poly_index)
                if previous != poly_index:
                    overlapped.add(cell)
    return len(owner), len(overlapped)


def _uv_winding(mesh, uvd, world) -> tuple[int, int]:
    """Exported triangles (loop triangles, as the glTF exporter splits faces) whose UV winding disagrees
    with (a) the rest of their UV island, and (b) the majority on their side of the body (world x).
    (a) is a fold: the triangle samples its texture mirrored and its tangents point backwards. Two causes
    seen on the Dorothy boots: a mirrored face whose UVs were extrapolated, and an n-gon that Blender
    split in 3D across a UV outline that is concave. (b) also counts islands mirrored on purpose.
    Islands don't join across an edge on the mirror plane (both ends at world |x| < 0.01 mm) between faces on
    opposite sides: a garment whose halves are welded at the centre and share UVs mirrors there on purpose
    (Dorothy's corset, vest and shorts, 2026-11-18)."""
    tris = mesh.loop_triangles
    parent = list(range(len(tris)))
    on_plane = {v.index for v in mesh.vertices if abs((world @ v.co).x) < 1e-5}
    centre_x = [(world @ p.center).x for p in mesh.polygons]

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    seen: dict = {}
    sign = []
    loops = mesh.loops
    for ti, t in enumerate(tris):
        a, b, c = (uvd[i].uv for i in t.loops)
        area = (b.x - a.x) * (c.y - a.y) - (c.x - a.x) * (b.y - a.y)
        sign.append(0 if abs(area) < 1e-12 else (1 if area > 0 else -1))
        for k in range(3):
            l1, l2 = t.loops[k], t.loops[(k + 1) % 3]
            e1 = (loops[l1].vertex_index, round(uvd[l1].uv.x, 6), round(uvd[l1].uv.y, 6))
            e2 = (loops[l2].vertex_index, round(uvd[l2].uv.x, 6), round(uvd[l2].uv.y, 6))
            j = seen.setdefault((e1, e2) if e1 < e2 else (e2, e1), ti)
            if j != ti:
                if (e1[0] in on_plane and e2[0] in on_plane
                        and (centre_x[t.polygon_index] > 0) != (centre_x[tris[j].polygon_index] > 0)):
                    continue
                parent[find(ti)] = find(j)
    island: dict = {}
    side: dict = {}
    for ti, t in enumerate(tris):
        if sign[ti]:
            counts = island.setdefault(find(ti), [0, 0])
            counts[sign[ti] > 0] += 1
            x = (world @ mesh.polygons[t.polygon_index].center).x
            counts = side.setdefault(x > 0, [0, 0])
            counts[sign[ti] > 0] += 1
    return sum(min(c) for c in island.values()), sum(min(c) for c in side.values())


def _check_materials_uvs(r: Report, garment) -> None:
    mesh = garment.data
    used = {p.material_index for p in mesh.polygons}
    slots = len(mesh.materials)
    if len(used) > 1:
        r.add("fail", "one material", f"faces use {len(used)} material slots; the builder accepts one primitive per body. "
              "Merge to one material (opaque parts can be solid alpha in an alpha-tested material)")
    elif slots != 1:
        r.add("warn", "one material", f"{slots} material slots; faces use slot {sorted(used)}")
    else:
        r.add("ok", "one material")

    uv = mesh.uv_layers.active
    if uv is None:
        r.add("fail", "UV map", "no active UV map")
        return
    if len(mesh.uv_layers) > 1:
        r.add("warn", "UV map", f"{len(mesh.uv_layers)} UV maps; textures are authored for '{uv.name}', make it the only one")
    uvd = uv.data
    zero = [p.index for p in mesh.polygons if _uv_area(p, uvd) < 1e-9]
    r.add("fail" if zero else "ok", "every face has UV area",
          f"{len(zero)} faces collapse to a point or line in UV space" if zero else "")
    outside = sum(1 for p in mesh.polygons for i in p.loop_indices
                  if not (-1e-4 <= uvd[i].uv.x <= 1.0001 and -1e-4 <= uvd[i].uv.y <= 1.0001))
    if outside:
        r.add("warn", "UVs inside 0-1", f"{outside} UV loops lie outside the 0-1 square and will sample a repeated tile")

    mesh.calc_loop_triangles()
    tris = [(t.polygon_index, tuple(uvd[i].uv.copy() for i in t.loops)) for t in mesh.loop_triangles]
    covered, overlapped = _raster(tris)
    fill = covered / (UV_GRID * UV_GRID)
    overlap = overlapped / covered if covered else 0.0
    r.metric("uv_fill_percent", round(fill * 100, 1))
    r.metric("uv_overlap_percent", round(overlap * 100, 2))
    r.add("warn" if overlap > 0.005 else "ok", "no UV overlaps",
          f"{overlap * 100:.2f}% of used texels are shared by two faces; baked detail needs unique UVs" if overlap > 0.005 else "")

    folded, against_side = _uv_winding(mesh, uvd, garment.matrix_world)
    r.metric("uv_folded_triangles", folded)
    r.metric("uv_triangles_wound_against_their_side", against_side)
    r.add("fail" if folded else "ok", "no folded UV triangles",
          f"{folded} exported triangles are wound against the rest of their UV island: they sample the texture "
          "mirrored. Re-unwrap them, or split n-gons in UV space (uvlib.uv_ear_clip)" if folded else "")
    if against_side and not folded:
        r.add("warn", "UV winding by side", f"{against_side} triangles are wound against the majority on their side "
              "of the body: fine for islands mirrored on purpose, a bug for a stray face")

    area3d = sum(p.area for p in mesh.polygons) * (garment.matrix_world.to_scale().length / math.sqrt(3)) ** 2
    area_uv = sum(_uv_area(p, uvd) for p in mesh.polygons)
    if area3d > 0 and area_uv > 0:
        density = math.sqrt(area_uv * TEXTURE_SIZE ** 2 / area3d)
        r.metric("texels_per_metre_at_2048", round(density))
        r.add("warn" if density < TARGET_DENSITY else "ok", "texel density",
              f"{density:.0f} texels/m at {TEXTURE_SIZE}; target at least {TARGET_DENSITY}")


# --------------------------------------------------------------------------- skin weights

def _check_weights(r: Report, garment, rig) -> None:
    if rig is None:
        return
    bone_names = {b.name for b in rig.data.bones}
    group_names = {g.index: g.name for g in garment.vertex_groups}
    stray = sorted(n for n in group_names.values() if n not in bone_names)
    if stray:
        r.add("warn", "vertex groups match bones", "groups without a bone are not exported: " + ", ".join(stray[:10]))
    over = unweighted = unnormalised = 0
    for v in garment.data.vertices:
        weights = [g.weight for g in v.groups if group_names.get(g.group) in bone_names and g.weight > 1e-6]
        if not weights:
            unweighted += 1
            continue
        over += len(weights) > MAX_INFLUENCES
        unnormalised += abs(sum(weights) - 1) > 1e-3
    r.add("fail" if unweighted else "ok", "every vertex weighted",
          f"{unweighted} vertices have no bone weight" if unweighted else "")
    r.add("fail" if over else "ok", f"at most {MAX_INFLUENCES} influences",
          f"{over} vertices exceed {MAX_INFLUENCES}; Divine drops the rest. Use Weights > Limit Total, then Normalize All" if over else "")
    r.add("fail" if unnormalised else "ok", "normalised weights",
          f"{unnormalised} vertices do not sum to 1" if unnormalised else "")


# --------------------------------------------------------------------------- geometry

def _check_geometry(r: Report, garment) -> None:
    mesh = garment.data
    verts = [v.co for v in mesh.vertices]
    mesh.calc_loop_triangles()
    # Size only, never a failure: well-made mods use 3k-9k triangles per piece
    # (docs/third-party-mod-study.md), but heavier meshes still load.
    r.metric("triangles", len(mesh.loop_triangles))
    degenerate = sum(1 for t in mesh.loop_triangles if t.area < 1e-10)
    r.add("fail" if degenerate else "ok", "no degenerate triangles", f"{degenerate} zero-area triangles" if degenerate else "")
    used = {i for p in mesh.polygons for i in p.vertices}
    loose = len(verts) - len(used)
    if loose:
        r.add("warn", "no loose vertices", f"{loose} vertices belong to no face")

    lengths = sorted((verts[e.vertices[0]] - verts[e.vertices[1]]).length for e in mesh.edges)
    if lengths:
        p95 = lengths[int(0.95 * (len(lengths) - 1))]
        long_share = sum(l > 0.015 for l in lengths) / len(lengths)
        r.metric("edge_length_p95_mm", round(p95 * 1000, 1))
        r.metric("edges_over_15mm_percent", round(long_share * 100, 1))
        if p95 > 0.012:
            r.add("warn", "edge length", f"95% of edges are under {p95 * 1000:.1f} mm; the repo guideline is about 10 mm "
                  "at shoulders, elbows, hips and knees (elsewhere longer edges are fine)")

    _check_dents(r, garment)

    # The exported triangles (loop triangles, as the glTF exporter splits faces), reported as their faces. The BVH's
    # own split of a twisted quad can differ: Derethee's shorts on the gnome (2026-11-21) crossed twice as quads
    # where a placket wall touches the shell, and not at all as exported.
    mesh.calc_loop_triangles()
    ltris = mesh.loop_triangles
    tree = BVHTree.FromPolygons(verts, [tuple(t.vertices) for t in ltris], all_triangles=True)
    # Neighbours are faces sharing a corner position, not just a vertex index:
    # GR2-imported meshes split vertices along UV seams.
    key = [(round(co.x, 5), round(co.y, 5), round(co.z, 5)) for co in verts]
    corners = [{key[i] for i in t.vertices} for t in ltris]
    crossing = set()
    for i, j in tree.overlap(tree):
        if i != j and not (corners[i] & corners[j]):
            crossing.update((ltris[i].polygon_index, ltris[j].polygon_index))
    r.metric("self_intersecting_faces", len(crossing))
    r.add("fail" if crossing else "ok", "no self-intersecting faces",
          f"{len(crossing)} faces cross other faces of the garment (dark crumples and flicker in game)" if crossing else "")


def _check_dents(r: Report, garment) -> None:
    """A WARN row: local dents and bumps on dense cloth (dentlib.py has the rule and its numbers, all [mine])."""
    try:
        import dentlib
    except ImportError:
        sys.path.insert(0, str(Path(__file__).resolve().parent) if "__file__" in globals() else ".")
        import dentlib
    res = dentlib.object_dents(garment)
    r.metric("dense_vertices_judged_for_dents", res["dense"])
    if not res["dense"]:
        r.add("ok", "no local dents on dense cloth", "mesh too coarse to judge (no vertex with edges under 8 mm)")
    elif res["clusters"]:
        r.add("warn", "no local dents on dense cloth", f"{len(res['clusters'])} spots out of line with the cloth round them "
              "(they show as dimples under the game's moving highlight): " + "; ".join(dentlib.format_clusters(res, 6)))
    else:
        r.add("ok", "no local dents on dense cloth", f"{res['dense']} dense vertices judged")


# --------------------------------------------------------------------------- body fit and poses

def _signed_offsets(garment, body_tree, depsgraph):
    evaluated = garment.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh()
    matrix = garment.matrix_world
    coords = [matrix @ v.co for v in mesh.vertices]
    evaluated.to_mesh_clear()
    offsets = []
    for co in coords:
        point, normal, _, _ = body_tree.find_nearest(co)
        offsets.append((co - point).dot(normal) if point is not None else float("inf"))
    return coords, offsets


def _check_rest_fit(r: Report, garment, body, depsgraph) -> None:
    body_tree, _, _ = _world_bvh(body, depsgraph)
    coords, offsets = _signed_offsets(garment, body_tree, depsgraph)
    finite = sorted(o for o in offsets if math.isfinite(o))
    if not finite:
        return
    pick = lambda q: round(finite[int(q * (len(finite) - 1))] * 1000, 1)
    r.metric("rest_offset_mm", {"p5": pick(0.05), "median": pick(0.5), "p95": pick(0.95)})
    inside = sum(o < -PENETRATION for o in finite)
    r.add("warn" if inside else "ok", "rest pose: outside the skin",
          f"{inside} vertices are more than {PENETRATION * 1000:.1f} mm inside the body (fine only where a mask slot hides it)"
          if inside else "")

    # Faces near the body whose normal points into it render as dark slits.
    # A rolled rim or an alpha card can do this deliberately.
    evaluated = garment.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh()
    normal_matrix = garment.matrix_world.to_3x3().inverted().transposed()
    inward = 0
    for p in mesh.polygons:
        centre = garment.matrix_world @ p.center
        point, normal, _, distance = body_tree.find_nearest(centre)
        if point is None or distance > NEAR_BODY:
            continue
        if (normal_matrix @ p.normal).normalized().dot(normal) < -0.2:
            inward += 1
    evaluated.to_mesh_clear()
    r.metric("inward_facing_faces_near_body", inward)
    if inward:
        r.add("warn", "faces point away from the body",
              f"{inward} faces within {NEAR_BODY * 100:.0f} cm of the skin face into it; recalculate normals "
              "unless they are a deliberate inner rim or two-sided card")


def _axes(rig):
    bones = rig.data.bones
    up = (bones["Head_M"].head_local - bones["Root_M"].head_local).normalized()
    toe = bones["Toes_L"].head_local - bones["Ankle_L"].head_local
    forward = (toe - up * toe.dot(up)).normalized()
    lateral = (-up).cross(forward).normalized()  # thigh rotated about this by +angle swings forward
    return up, forward, lateral


def _rotate(rig, name, axis, degrees):
    pb = rig.pose.bones.get(name)
    if pb is None:
        return
    local_axis = (pb.bone.matrix_local.to_3x3().inverted() @ axis).normalized()
    pb.rotation_mode = "QUATERNION"
    pb.rotation_quaternion = Quaternion(local_axis, math.radians(degrees)) @ pb.rotation_quaternion


def _poses(rig):
    up, forward, lateral = _axes(rig)
    b = rig.data.bones

    def arm_axis(side, toward):
        direction = (b["Elbow_" + side].head_local - b["Shoulder_" + side].head_local).normalized()
        return direction.cross(toward).normalized()

    return {
        "walk": [("Hip_L", lateral, 25), ("Knee_L", lateral, -35), ("Hip_R", lateral, -18), ("Knee_R", lateral, -12)],
        "stride": [("Hip_L", lateral, 45), ("Knee_L", lateral, -60), ("Hip_R", lateral, -25)],
        "sit": [("Hip_L", lateral, 80), ("Hip_R", lateral, 80), ("Knee_L", lateral, -85), ("Knee_R", lateral, -85)],
        "arms-raised": [("Shoulder_L", arm_axis("L", up), 60), ("Shoulder_R", arm_axis("R", up), 60)],
        "arms-forward": [("Shoulder_L", arm_axis("L", forward), 60), ("Shoulder_R", arm_axis("R", forward), 60)],
        # Root_M moves everything: counter-rotate Spine1_M and both hips to isolate the pelvis.
        "pelvis-tilt": [("Root_M", lateral, 12), ("Spine1_M", lateral, -12), ("Hip_L", lateral, -12), ("Hip_R", lateral, -12)],
        "pelvis-twist": [("Root_M", up, 15), ("Spine1_M", up, -15), ("Hip_L", up, -15), ("Hip_R", up, -15)],
        "contrapposto": [("Root_M", forward, 8), ("Spine1_M", forward, -8), ("Hip_L", forward, -8), ("Hip_R", forward, -8)],
    }


def _check_poses(r: Report, garment, rig, body) -> None:
    required = {"Root_M", "Head_M", "Toes_L", "Ankle_L", "Spine1_M", "Hip_L", "Hip_R", "Knee_L", "Knee_R",
                "Shoulder_L", "Shoulder_R", "Elbow_L", "Elbow_R"}
    missing = required - {b.name for b in rig.data.bones}
    if missing:
        r.add("warn", "pose tests", "skipped; armature lacks " + ", ".join(sorted(missing)))
        return
    saved = {pb.name: (pb.rotation_mode, pb.rotation_quaternion.copy(), pb.rotation_euler.copy(),
                       pb.rotation_axis_angle[:], pb.location.copy(), pb.scale.copy()) for pb in rig.pose.bones}
    pose_position = rig.data.pose_position
    try:
        rig.data.pose_position = "POSE"
        for pose_name, moves in _poses(rig).items():
            for pb in rig.pose.bones:
                pb.rotation_mode = "QUATERNION"
                pb.rotation_quaternion = Quaternion((1, 0, 0, 0))
                pb.location = Vector()
                pb.scale = Vector((1, 1, 1))
            for bone, axis, degrees in moves:
                _rotate(rig, bone, axis, degrees)
            bpy.context.view_layer.update()
            depsgraph = bpy.context.evaluated_depsgraph_get()
            body_tree, _, _ = _world_bvh(body, depsgraph)
            _, offsets = _signed_offsets(garment, body_tree, depsgraph)
            inside = [o for o in offsets if math.isfinite(o) and o < -PENETRATION]
            r.data["poses"][pose_name] = {"vertices_inside_body": len(inside),
                                          "percent": round(100 * len(inside) / max(1, len(offsets)), 2),
                                          "deepest_mm": round(-min(inside) * 1000, 1) if inside else 0}
    finally:
        for pb in rig.pose.bones:
            mode, quat, euler, axis_angle, loc, scale = saved[pb.name]
            pb.rotation_quaternion, pb.rotation_euler, pb.rotation_axis_angle = quat, euler, axis_angle
            pb.location, pb.scale, pb.rotation_mode = loc, scale, mode
        rig.data.pose_position = pose_position
        bpy.context.view_layer.update()
    worst = max(r.data["poses"].items(), key=lambda kv: kv[1]["vertices_inside_body"])
    if worst[1]["vertices_inside_body"]:
        r.add("warn", "poses: outside the skin",
              f"worst is {worst[0]}: {worst[1]['vertices_inside_body']} vertices, deepest {worst[1]['deepest_mm']} mm. "
              "Compare against the rest pose; growth under a pose usually means weights from the wrong bone")
    else:
        r.add("ok", "poses: outside the skin")


# --------------------------------------------------------------------------- entry points

def _check_cloth_paint(r: Report, garment) -> None:
    """A cloth mesh's COLOR_0 red is its paint: 1 free, 0 pinned to the skin, nothing between (the
    Deathstalker's cloth and Dorothy's, the only paint this pipeline has tried in game; qmdrss and vanilla's
    cloth proxies grade it, docs/windows-workflow.md). A proxy (flagged ClothPhysics) may be graded: a warning,
    not a failure. Every connected part needs a pinned vertex, or the
    simulation lets it fall away from the body."""
    me = garment.data
    ca = me.color_attributes.active_color
    if ca is None:
        r.add("fail", "cloth paint", "the cloth mesh has no active colour attribute for COLOR_0 (red: 1 free, 0 pinned)")
        return
    red = [0.0] * len(me.vertices)
    seen = [False] * len(me.vertices)
    if ca.domain == "POINT":
        for i, d in enumerate(ca.data):
            red[i], seen[i] = d.color[0], True
    else:
        for li, loop in enumerate(me.loops):
            v = loop.vertex_index
            if seen[v] and abs(red[v] - ca.data[li].color[0]) > 1e-3:
                r.add("fail", "cloth paint", f"vertex {v} has different paint on its corners")
                return
            red[v], seen[v] = ca.data[li].color[0], True
    between = sum(1 for x in red if 1e-3 < x < 1 - 1e-3)
    parent = list(range(len(me.vertices)))

    def root(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for e in me.edges:
        parent[root(e.vertices[0])] = root(e.vertices[1])
    pinned = {root(i) for i, x in enumerate(red) if x < 0.5}
    parts = {root(i) for i in range(len(red))}
    loose = len(parts - pinned)
    free = sum(1 for x in red if x >= 0.5)
    r.metric("cloth_free_vertices", free)
    r.metric("cloth_pinned_vertices", len(red) - free)
    problems = []
    proxy = bool(getattr(getattr(me, "ls_properties", None), "cloth_physics", False))
    if between and proxy:       # a proxy (Cloth and ClothPhysics): vanilla grades 95% of its skirt proxies
        r.add("warn", "cloth paint grade", f"{between} vertices painted between 0 and 1 on a proxy, as vanilla's skirt proxies are "
              "(what the grade does in the engine isn't known; docs/windows-workflow.md)")
    elif between:
        problems.append(f"{between} vertices painted between 0 and 1 (this pipeline has only tried 0 or 1 in game; qmdrss and vanilla's cloth proxies grade it)")
    if loose:
        problems.append(f"{loose} of {len(parts)} parts have no pinned vertex and would fall away")
    if not free:
        problems.append("no free vertex: nothing to simulate")
    r.add("fail" if problems else "ok", "cloth paint",
          "; ".join(problems) or f"{free} free, {len(red) - free} pinned, {len(parts)} parts all pinned somewhere")


# --------------------------------------------------------------------------- construction (docs/garment-review.md)

def _piece_world(obj, depsgraph):
    """World vertices and triangles of a piece as it is evaluated, welded by position (UV seams split vertices)."""
    evaluated = obj.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh()
    mesh.calc_loop_triangles()
    matrix = obj.matrix_world
    index, verts, remap = {}, [], []
    for v in mesh.vertices:
        co = matrix @ v.co
        key = (round(co.x, 5), round(co.y, 5), round(co.z, 5))
        if key not in index:
            index[key] = len(verts)
            verts.append(co)
        remap.append(index[key])
    tris = [tuple(remap[i] for i in t.vertices) for t in mesh.loop_triangles]
    tris = [t for t in tris if len(set(t)) == 3]
    evaluated.to_mesh_clear()
    return verts, tris


def _components(count, tris):
    parent = list(range(count))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for a, b, c in tris:
        parent[find(a)] = find(b)
        parent[find(b)] = find(c)
    groups = {}
    for a, b, c in tris:
        groups.setdefault(find(a), set()).update((a, b, c))
    return list(groups.values())


def _back_layer(verts, tris):
    """Share of the piece's area with a face of the same piece behind it, facing the other way, and the gaps (m)."""
    tree = BVHTree.FromPolygons(verts, tris, all_triangles=True)
    backed = total = 0.0
    gaps = []
    for a, b, c in tris:
        normal = (verts[b] - verts[a]).cross(verts[c] - verts[a])
        area = normal.length / 2
        if area < 1e-12:
            continue
        normal.normalize()
        centre = (verts[a] + verts[b] + verts[c]) / 3
        total += area
        hit, hit_normal, _, distance = tree.ray_cast(centre - normal * 1e-4, -normal, THICK_REACH)
        if hit is not None and hit_normal.dot(normal) < -0.3:
            backed += area
            gaps.append(distance)
    return (backed / total if total else 0.0), sorted(gaps)


def _open_loops(verts, tris):
    """Boundary edges (one face only) joined into loops: [(length m, centre, vertex indices)], longest first."""
    count = {}
    for t in tris:
        for k in range(3):
            edge = tuple(sorted((t[k], t[(k + 1) % 3])))
            count[edge] = count.get(edge, 0) + 1
    open_edges = [e for e, n in count.items() if n == 1]
    link = {}
    for a, b in open_edges:
        link.setdefault(a, []).append(b)
        link.setdefault(b, []).append(a)
    seen, loops = set(), []
    for start in link:
        if start in seen:
            continue
        stack, members = [start], []
        seen.add(start)
        while stack:
            v = stack.pop()
            members.append(v)
            for w in link[v]:
                if w not in seen:
                    seen.add(w)
                    stack.append(w)
        inside = set(members)
        length = sum((verts[a] - verts[b]).length for a, b in open_edges if a in inside)
        centre = sum((verts[i] for i in members), Vector()) / len(members)
        loops.append((length, centre, members))
    return sorted(loops, key=lambda l: -l[0])


def _trunk_points(body, depsgraph):
    """The body's world vertices in mm, without the arms (their span would stretch the hull across the armpits)."""
    import numpy as np
    arm = {g.index for g in body.vertex_groups if any(w in g.name.lower() for w in ARM_BONES)}
    evaluated = body.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh()
    matrix = body.matrix_world
    points = []
    for v, source in zip(mesh.vertices, body.data.vertices):
        on_arm = sum(g.weight for g in source.groups if g.group in arm)
        if on_arm <= 0.5:
            co = matrix @ v.co
            points.append((co.x * 1000, co.y * 1000, co.z * 1000))
    evaluated.to_mesh_clear()
    return np.array(points)


def _hull_2d(points):
    import numpy as np
    pts = sorted(set(map(tuple, np.round(points, 3))))
    if len(pts) < 3:
        return np.array(pts)

    def half(seq):
        out = []
        for p in seq:
            while len(out) >= 2 and ((out[-1][0] - out[-2][0]) * (p[1] - out[-2][1])
                                     - (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0])) <= 0:
                out.pop()
            out.append(p)
        return out
    lower, upper = half(pts), half(reversed(pts))
    return np.array(lower[:-1] + upper[:-1])                      # counter-clockwise


def _hull_depth(points, body):
    """mm each point lies inside the body section's convex hull at its height; negative outside (mdsew.hull_depth)."""
    import numpy as np
    out = np.full(len(points), -1e9)
    z = points[:, 2]
    for z0 in np.arange(np.floor(z.min() / HULL_SLAB) * HULL_SLAB, z.max() + HULL_SLAB, HULL_SLAB):
        mask = (z >= z0) & (z < z0 + HULL_SLAB)
        if not mask.any():
            continue
        section = body[(body[:, 2] >= z0 - HULL_SLAB / 2) & (body[:, 2] < z0 + 1.5 * HULL_SLAB)][:, :2]
        if len(section) < 3:
            continue
        hull = _hull_2d(section)
        if len(hull) < 3:
            continue
        a, b = hull, np.roll(hull, -1, axis=0)
        edge = b - a
        length = np.maximum(np.linalg.norm(edge, axis=1), 1e-9)
        q = points[mask][:, :2]
        d = (edge[None, :, 0] * (q[:, None, 1] - a[None, :, 1]) - edge[None, :, 1] * (q[:, None, 0] - a[None, :, 0])) / length
        out[mask] = d.min(1)
    return out


def _cord_ends(verts, tris):
    """The two far ends of each connected part of a cord (double sweep over its edges): [(vertex index, part)]."""
    link = {}
    for t in tris:
        for k in range(3):
            a, b = t[k], t[(k + 1) % 3]
            link.setdefault(a, set()).add(b)
            link.setdefault(b, set()).add(a)

    def farthest(start):
        distance = {start: 0.0}
        queue = [start]
        for v in queue:                                       # breadth first; edge counts are enough to find an end
            for w in link[v]:
                if w not in distance:
                    distance[w] = distance[v] + 1
                    queue.append(w)
        return queue[-1]
    ends = []
    for number, part in enumerate(_components(len(verts), tris)):
        first = farthest(next(iter(part)))
        ends += [(first, number, part), (farthest(first), number, part)]
    return ends


def _where(co) -> str:
    return f"x {co.x * 1000:+.0f} y {co.y * 1000:+.0f} z {co.z * 1000:.0f} mm"


def check_construction(pieces, body_name: str | None = None, hanging=(), cords=None) -> dict:
    """The garment review's measurable rows for the workbench pieces named (docs/garment-review.md §2-3).

    hanging: the pieces that hang round the trunk (a skirt, a loose top, a belt, a drawstring): measured against the
    body's tape-measure line. A piece round one limb (a leg warmer) is not measured this way. cords: the pieces whose
    ends must reach something; by default every piece whose name holds a cord word (cord, lace, tie, strap, tail...).
    """
    r = Report("construction: " + ", ".join(pieces))
    r.data["pieces"] = {}
    depsgraph = bpy.context.evaluated_depsgraph_get()
    objects = {}
    for name in pieces:
        obj = bpy.data.objects.get(name)
        if obj is None or obj.type != "MESH":
            r.add("fail", f"{name}: piece exists", "no mesh object of that name")
        else:
            objects[name] = obj
    for name in hanging:
        if name not in objects:
            r.add("fail", f"{name}: hanging piece is among the pieces", "name it in pieces too")
    if cords is None:
        cords = [n for n in objects if any(w in n.lower() for w in CORD_WORDS)]
    world = {name: _piece_world(obj, depsgraph) for name, obj in objects.items()}
    trees = {name: BVHTree.FromPolygons(v, t, all_triangles=True) for name, (v, t) in world.items() if t}
    body = _find_body(next(iter(objects.values())), None, body_name) if objects else None
    trunk = _trunk_points(body, depsgraph) if body is not None and hanging else None
    if hanging and body is None:
        r.add("warn", "tape-measure line", "skipped; no *_NKD_Body mesh in this file")

    for name, (verts, tris) in world.items():
        row = r.data["pieces"][name] = {"vertices": len(verts), "triangles": len(tris)}
        if not tris:
            r.add("fail", f"{name}: has faces", "no faces")
            continue
        share, gaps = _back_layer(verts, tris)
        row["back_layer_percent"] = round(share * 100, 1)
        row["thickness_mm_median"] = round(gaps[len(gaps) // 2] * 1000, 2) if gaps else None
        thin = share < THIN_SHARE
        r.add("warn" if thin else "ok", f"{name}: thickness",
              (f"{share * 100:.0f}% of the piece has a back layer"
               + (f", median {gaps[len(gaps) // 2] * 1000:.1f} mm apart" if gaps else "")
               + ("; it reads as a paper-thin sheet: give it an inner face and closed edges" if thin else "")))

        raw, met = [], {}
        for length, centre, members in _open_loops(verts, tris):
            partner = None
            for other, tree in trees.items():                  # an open edge lying on another piece is its seam with it
                if other != name and sum(tree.find_nearest(verts[i], SEAM_REACH)[0] is not None
                                         for i in members) >= 0.8 * len(members):
                    partner = other
                    break
            if partner:
                met[partner] = met.get(partner, 0.0) + length
            else:
                raw.append((length, centre))
        row["open_edge_loops"] = len(raw)
        row["open_edge_mm"] = round(sum(l for l, _ in raw) * 1000, 1)
        row["edges_meeting_mm"] = {other: round(l * 1000, 1) for other, l in met.items()}
        meets = "".join(f"; {l * 1000:.0f} mm of edge lies on {other} (a seam: say which is on top)" for other, l in met.items())
        if raw:
            longest = "; ".join(f"{l * 1000:.0f} mm at {_where(c)}" for l, c in raw[:4])
            r.add("warn", f"{name}: edges closed",
                  f"{len(raw)} open edge loop(s), {row['open_edge_mm']:.0f} mm in all: each is a raw cut unless it is "
                  f"turned, bound or hidden under another piece. Longest: {longest}{meets}")
        else:
            r.add("ok", f"{name}: edges closed", "no raw edges" + meets)

        if name in hanging and trunk is not None:
            import numpy as np
            points = np.array([(v.x * 1000, v.y * 1000, v.z * 1000) for v in verts])
            depth = _hull_depth(points, trunk)
            measured = depth > -1e8
            if measured.any():
                worst = int(np.argmax(np.where(measured, depth, -1e9)))
                p95 = float(np.percentile(depth[measured], 95))
                over = float((depth[measured] > HULL_LIMIT).mean())
                row["hull_depth_mm"] = {"max": round(float(depth[worst]), 1), "p95": round(p95, 1),
                                        "share_over_limit_percent": round(over * 100, 1)}
                bad = depth[worst] > HULL_LIMIT
                r.add("warn" if bad else "ok", f"{name}: on the tape-measure line",
                      f"deepest {depth[worst]:.1f} mm inside the body's hull at {_where(verts[worst])}, p95 {p95:.1f} mm, "
                      f"{over * 100:.0f}% of it past {HULL_LIMIT:.0f} mm"
                      + ("; hanging cloth bridges a hollow, it does not follow the skin into it, unless a seam, a dart "
                         "or a tie holds it there" if bad else ""))

        if name in cords:
            free = []
            for end, part_number, part in _cord_ends(verts, tris):
                co = verts[end]
                held = False
                for other, tree in trees.items():
                    if other == name:
                        continue
                    if tree.find_nearest(co, CORD_REACH)[0] is not None:
                        held = True
                        break
                if not held:                                   # another part of the same piece: a knot, a tassel, an aglet
                    held = any((verts[i] - co).length < CORD_REACH
                               for i in range(len(verts)) if i not in part)
                if not held:
                    free.append((part_number, co))
            row["cord_ends_free"] = len(free)
            if free:
                r.add("warn", f"{name}: cord ends",
                      f"{len(free)} end(s) reach nothing within {CORD_REACH * 1000:.0f} mm: each needs a knot, an eyelet, "
                      "a bow, a tassel or an aglet as its own part, or to run into the piece it ties (a finished end "
                      "modelled in one piece with the cord also lands here; name it in the review). At "
                      + "; ".join(_where(co) for _, co in free[:6]))
            else:
                r.add("ok", f"{name}: cord ends", "every end meets another part or piece")
    r.data["summary"] = {s: sum(c["status"] == s for c in r.data["checks"]) for s in ("fail", "warn", "ok")}
    return r.data


def format_construction(data: dict) -> str:
    lines = [format_report(dict(data, metrics={}))]
    for name, row in data.get("pieces", {}).items():
        lines.append(f"  {name}: {json.dumps(row)}")
    return "\n".join(lines)


def check(garment_name: str, body_name: str | None = None, poses: bool = True, cloth: bool = False) -> dict:
    garment = bpy.data.objects.get(garment_name)
    r = Report(garment_name)
    if garment is None or garment.type != "MESH":
        r.add("fail", "garment exists", f"no mesh object named {garment_name!r}")
        return r.data
    if bpy.context.object and bpy.context.object.mode != "OBJECT":
        r.add("warn", "object mode", "switch to Object Mode before exporting; data was read as last saved from edit mode")
    mods = _armature_modifiers(garment)
    rig = mods[0].object if mods else None
    r.metric("vertices", len(garment.data.vertices))
    r.metric("faces", len(garment.data.polygons))
    _check_structure(r, garment, rig, cloth)
    _check_materials_uvs(r, garment)
    _check_weights(r, garment, rig)
    _check_geometry(r, garment)
    body = _find_body(garment, rig, body_name)
    if body is None:
        r.add("warn", "body-relative checks", "skipped; no *_NKD_Body mesh in this file. Open the workbench scene with the vanilla body")
    else:
        r.metric("body", body.name)
        _check_rest_fit(r, garment, body, bpy.context.evaluated_depsgraph_get())
        if poses and rig is not None:
            _check_poses(r, garment, rig, body)
    r.data["summary"] = {s: sum(c["status"] == s for c in r.data["checks"]) for s in ("fail", "warn", "ok")}
    return r.data


def format_report(data: dict) -> str:
    lines = [f"Garment check: {data['garment']}  "
             + "  ".join(f"{k}={v}" for k, v in data.get("summary", {}).items())]
    order = {"fail": 0, "warn": 1, "ok": 2}
    for c in sorted(data["checks"], key=lambda c: order[c["status"]]):
        lines.append(f"  {c['status'].upper():4} {c['check']}" + (f": {c['detail']}" if c["detail"] else ""))
    if data["metrics"]:
        lines.append("  metrics: " + json.dumps(data["metrics"]))
    for name, values in data.get("poses", {}).items():
        lines.append(f"  pose {name}: {values}")
    return "\n".join(lines)


def _main(argv: list[str]) -> None:
    import argparse
    parser = argparse.ArgumentParser(prog="check_garment.py")
    parser.add_argument("--garment")
    parser.add_argument("--construction", action="store_true",
                        help="the garment review's measurable rows for --pieces (docs/garment-review.md)")
    parser.add_argument("--pieces", default="", help="comma-separated workbench pieces")
    parser.add_argument("--hanging", default="", help="comma-separated pieces that hang round the trunk")
    parser.add_argument("--cords", help="comma-separated cord pieces (default: by name)")
    parser.add_argument("--body")
    parser.add_argument("--no-poses", action="store_true")
    parser.add_argument("--json", type=Path)
    parser.add_argument("--cloth", action="store_true", help="the mesh is a Cloth mesh: check its paint")
    args = parser.parse_args(argv)
    split = lambda text: [n for n in (text or "").split(",") if n]
    if args.construction:
        data = check_construction(split(args.pieces), args.body, hanging=split(args.hanging),
                                  cords=split(args.cords) if args.cords is not None else None)
        print(format_construction(data))
    elif not args.garment:
        parser.error("--garment or --construction is required")
    else:
        data = check(args.garment, args.body, poses=not args.no_poses, cloth=args.cloth)
        print(format_report(data))
    print("GARMENT_CHECK_JSON=" + json.dumps(data))
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    failures = data["summary"]["fail"] if "summary" in data else 1
    if failures:
        raise RuntimeError(f"{failures} garment check(s) failed")


if __name__ == "__main__" and "--" in sys.argv:
    _main(sys.argv[sys.argv.index("--") + 1:])
