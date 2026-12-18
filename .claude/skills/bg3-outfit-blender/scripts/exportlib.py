"""Stage 7: export an item's meshes as one skinned GLB for one body (references/blender-recipes.md section 4).

Moved here from the outfits' export scripts, which were copies of each other (tools/export_y2k.py and
tools/export_sock_hop_shoes.py call it now, tools/export_mosh_pit.py was written on it). Each mesh's pieces are copied,
joined with one material and exported from a scene holding only the item's meshes and the Armature. The workbench is
never saved.

The export refuses:
- a piece list that differs from the item's collections, or a piece listed twice;
- n-gons on a skin piece, whose custom normals a split would drop (elsewhere n-gons are split in UV space: the exporter
  computes tangents on triangles and quads only, and quads keep their own split);
- exported UV triangles folded within their island, and triangles wound against their side other than the one-off
  parts' at x <= 0 (`unique`) and those counted by design (`against`: {suffix: n}, slivers folded in the model itself,
  as the UV script counted them); pieces laid out whole like a rope (`apart`) are judged piece by piece;
- crossings at rest within or between the meshes, beyond the counts given as by design (`joints`);
- a check_garment FAIL in the export scene (a mesh's own crossings counted by design pass as a WARN);
- a mesh over 65,535 vertices in the GLB (the 16-bit indices every mesh here has had in game), or COLOR_0 on a mesh
  that isn't a skin piece (unless `black=True`).

`black=True` gives every mesh a black COLOR_0, as Larian's garments have (HUM_FS_CLT_Bard_Pants_A: 0, 0, 0, 1). Without
it our meshes have no COLOR_0 (Y2K Body Type 3, 2026-12-15: under test for marks on Karlach's jeans, docs/validation.md).

A mesh whose name ends in `_Skin` is the body's own triangles (a reshaped leg): it gets a black COLOR_0, so no mask slot
hides it, and keeps the body's UV layout, Larian's and not gated. Its GLB is Larian geometry: don't commit it.

Inside Blender:
    import exportlib as xl
    xl.export_item(ROOT / "projects/<slug>", ("<Collection>",), [("Body", [pieces...]), ("Skin", [pieces...])],
                   material="<PREFIX>_Export", unique={...}, apart={...}, joints=({"Body": n}, {("Body", "Lens"): n}))
"""
import json
from pathlib import Path

import bmesh
import bpy

import meshlib as ml
from uvlib import uv_ear_clip

SKILL = Path(__file__).resolve().parent
SKIN = "Skin"
LIMIT = 65535
_checks = {}


def checks():
    """check_garment.py, run once in its own namespace (it is a script as well as a module)."""
    if not _checks:
        _checks["__name__"] = "bg3_check_garment"
        exec(open(SKILL / "check_garment.py", encoding="utf-8").read(), _checks)
    return _checks


def prepare(name, material, skin=False, scene=None, black=False):
    """A copy of piece `name` in `scene`, ready to join: n-gons split in UV space, one UV map named UVMap, no colour
    attributes (a black COLOR_0 on a skin piece), one material."""
    scene = scene or bpy.context.window.scene
    src = bpy.data.objects[name]
    obj = src.copy()
    obj.data = src.data.copy()
    obj.name = name + "_exp"
    scene.collection.objects.link(obj)
    me = obj.data
    ngons = [p.index for p in me.polygons if len(p.vertices) > 4]
    if ngons:
        if skin:
            raise RuntimeError(f"{name}: n-gons on the skin piece, whose custom normals a split would drop")
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        uv_ear_clip(bm, [bm.faces[i] for i in ngons])
        bm.to_mesh(me)
        bm.free()
        print(f"OUT {name}: {len(ngons)} n-gons split in UV space")
    if not me.uv_layers:
        raise RuntimeError(f"{name} has no UV map")
    keep = me.uv_layers.active
    for layer in [l for l in me.uv_layers if l != keep]:
        me.uv_layers.remove(layer)
    me.uv_layers[0].name = "UVMap"
    for a in list(me.color_attributes):
        me.color_attributes.remove(a)
    if skin or black:
        ca = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
        ca.data.foreach_set("color", [0.0, 0.0, 0.0, 1.0] * len(me.loops))
        me.color_attributes.active_color = ca
        me.color_attributes.render_color_index = me.color_attributes.find(ca.name)
        print(f"OUT {name}: COLOR_0 black")
    me.materials.clear()
    me.materials.append(material)
    return obj


def join(objs, name, rig):
    """Join the prepared copies into one mesh `name` on one material; it must keep one Armature modifier on `rig`."""
    for o in bpy.context.view_layer.objects:
        o.select_set(o in objs)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    joined = bpy.context.view_layer.objects.active
    joined.name = joined.data.name = name
    for p in joined.data.polygons:
        p.material_index = 0
    arms = [m for m in joined.modifiers if m.type == "ARMATURE"]
    if len(arms) != 1 or arms[0].object != rig or joined.parent != rig:
        raise RuntimeError(f"{name} needs one Armature modifier on {rig.name} and the rig as parent")
    return joined


def one_offs_at_left(copies):
    """Exported triangles of pieces with no twin whose centre is at x <= 0: those are wound against their side on purpose."""
    return sum(len(p.vertices) - 2 for c in copies for p in c.data.polygons if p.center.x <= 0)


def build(name, pieces, material, rig, skin=False, unique=(), apart=(), against=0, black=False):
    """One exported mesh from its pieces, with its UV winding gated. against: triangles wound against their side by design."""
    ns = checks()
    main = bpy.context.window.scene
    copies = [prepare(n, material, skin, main, black) for n in pieces]
    expected = one_offs_at_left([c for n, c in zip(pieces, copies) if n in unique]) + against
    by_piece = []
    if set(apart) & set(pieces):
        for c in copies:
            c.data.calc_loop_triangles()
            by_piece.append(ns["_uv_winding"](c.data, c.data.uv_layers[0].data, c.matrix_world)[1])
    joined = join(copies, name, rig)
    me = joined.data
    me.ls_properties.cloth = False
    me.calc_loop_triangles()
    if skin:
        print(f"OUT {name}: the body's UV layout, not gated")
        return joined
    folded, against_side = ns["_uv_winding"](me, me.uv_layers[0].data, joined.matrix_world)
    print(f"OUT {name}: {folded} exported UV triangles folded within their island, "
          f"{against_side} wound against their side of the body ({expected - against} of one-off parts at x <= 0, "
          f"{against} by design)")
    if folded:
        raise RuntimeError(f"{name}: {folded} UV triangles are folded after triangulation")
    if by_piece:
        print(f"OUT {name}: wound against their side piece by piece: {dict(zip(pieces, by_piece))}")
        against_side = sum(by_piece)
    if against_side != expected:
        raise RuntimeError(f"{name}: {against_side} UV triangles are wound against their side, {expected} expected")
    return joined


def export_item(project, collections, meshes, *, body="HUM_F", material="Export", unique=(), apart=(),
                joints=({}, {}), against=None, rig="Armature", larian_uv=False, part_of=False, black=False):
    """Export the item of `project` (a projects/<slug> path): `meshes` is [(suffix, [piece names in order]), ...], each
    becoming <body>_ARM_<Module>_<suffix>, in that order in the GR2. `joints` = ({suffix: n}, {(suffix, suffix): n}) are
    crossing pairs at rest that are there by design, as the model script counted them; `against` = {suffix: n} triangles
    wound against their side by design, as the UV script counted them. Writes art/mesh/<body>.glb and
    review/export-check[-<suffix>][-<body>].json (the body named for every body but HUM_F, so a second body's export
    leaves the first's checks alone); returns {mesh name: (GLB vertices, triangles)}. `larian_uv`: the mesh keeps a Larian
    garment's own UV layout (the Harlequin coat, 2026-12-10: 6 of its faces collapse in Larian's layout too), so the
    check's "every face has UV area" fail is a warning, as for a skin piece. `part_of`: the item is some of the collections'
    pieces, shipped also as an item of their own (Mosh Pit's Crop Top and Cutoffs, 2026-12-15): every listed piece must
    be held, and the rest may be left out."""
    project = Path(project)
    if f"{body}_NKD_Body_A_Mesh" not in bpy.data.objects:
        raise RuntimeError(f"{body}: not this workbench's body")
    module = json.loads((project / "outfit.json").read_text(encoding="utf-8"))["module"]
    held = {o.name for c in collections for o in bpy.data.collections[c].objects if o.type == "MESH"}
    listed = [n for _, pieces in meshes for n in pieces]
    if (not set(listed) <= held if part_of else held != set(listed)) or len(listed) != len(set(listed)):
        raise RuntimeError(f"{module}: the export list and {collections} differ: not exported {sorted(held - set(listed))}, "
                           f"not in the collections {sorted(set(listed) - held)}, or a piece is listed twice")
    ns = checks()
    main = bpy.context.window.scene
    rig = bpy.data.objects[rig]
    material = bpy.data.materials.get(material) or bpy.data.materials.new(material)
    named = lambda s: f"{body}_ARM_{module}_{s}"          # noqa: E731
    joined = []
    for suffix, pieces in meshes:
        joined.append(build(named(suffix), pieces, material, rig, suffix == SKIN, unique, apart, (against or {}).get(suffix, 0), black))
        bpy.context.window.scene = main
    for order, mesh in enumerate(joined, 1):         # the GR2's mesh order: the visual's ObjectIDs end in it
        lp = mesh.data.ls_properties
        lp.rigid, lp.lod, lp.lod_distance, lp.export_order = False, 0, 0.0, order
    own, pairs = ml.crossings({m.name: ml.world_mesh(m, True) for m in joined})
    print(f"OUT crossing triangle pairs at rest: own {own}, between meshes {pairs}")
    own_ok, pairs_ok = joints
    if {k: v for k, v in own.items() if v} != {named(s): n for s, n in own_ok.items()}:
        raise RuntimeError(f"the exported meshes cross themselves at rest: {own}; by design {own_ok}")
    if {frozenset(k): v for k, v in pairs.items() if v} != {frozenset(named(s) for s in k): n for k, n in pairs_ok.items()}:
        raise RuntimeError(f"the exported meshes cross each other at rest: {pairs}; by design {pairs_ok}")

    scene = bpy.data.scenes.new("Export_" + module)
    for mesh in joined:
        main.collection.objects.unlink(mesh)
        scene.collection.objects.link(mesh)
    scene.collection.objects.link(rig)
    bpy.context.window.scene = scene
    for o in scene.objects:
        o.hide_set(False)
        o.select_set(True)
    bpy.context.view_layer.objects.active = joined[0]
    lp = scene.ls_properties
    lp.game, lp.root_model_name, lp.xflip_on_export, lp.metadata_version = "bg3", f"{body}_{module}_Rig", False, 3
    review = project / "review"
    review.mkdir(parents=True, exist_ok=True)
    for mesh, (suffix, _) in zip(joined, meshes):
        data = ns["check"](mesh.name, poses=False)
        print("\n".join("OUT " + line for line in ns["format_report"](data).splitlines()))
        for c in data["checks"]:                     # counted above, exactly
            if c["status"] == "fail" and c["check"] == "no self-intersecting faces" and suffix in own_ok:
                c["status"], c["detail"] = "warn", c["detail"] + f"; by design: the {own_ok[suffix]} crossing pairs of the model's joints"
                print(f"OUT {mesh.name}: self-intersections are its joints (by design)")
            if c["status"] == "fail" and c["check"] == "every face has UV area" and larian_uv and suffix != SKIN:
                c["status"], c["detail"] = "warn", c["detail"] + "; Larian's own UV layout, kept"
                print(f"OUT {mesh.name}: faces without UV area are Larian's own")
            if c["status"] == "fail" and c["check"] == "every face has UV area" and suffix == SKIN:
                # a skin piece keeps the body's own UV layout (not gated, above): HUM_F's toe tips collapse to one UV
                # point in Larian's layout (Kunoichi's lifted feet, 2026-12-04)
                c["status"], c["detail"] = "warn", c["detail"] + "; the body's own UV layout (a skin piece)"
                print(f"OUT {mesh.name}: faces without UV area are the body's own")
        name = ("export-check" + ("" if suffix == "Body" else f"-{suffix.lower()}")
                + ("" if body == "HUM_F" else f"-{body}") + ".json")
        (review / name).write_text(json.dumps(data, indent=2), encoding="utf-8")
        fails = [c for c in data["checks"] if c["status"] == "fail"]
        if fails:
            raise RuntimeError(f"{mesh.name}: check_garment FAIL in the export scene: {fails}")
    skins = any(s == SKIN for s, _ in meshes)
    output = project / f"art/mesh/{body}.glb"
    output.parent.mkdir(parents=True, exist_ok=True)
    result = bpy.ops.export_scene.gltf(
        filepath=str(output), export_format="GLB", export_materials="NONE", use_selection=True,
        use_active_scene=True, export_tangents=True, export_animations=False,
        export_vertex_color="ACTIVE" if skins or black else "NONE")
    assert result == {"FINISHED"}, result
    blob = output.read_bytes()                       # vertices as exported: the exporter splits them at UV seams and sharp edges
    gltf = json.loads(blob[20:20 + int.from_bytes(blob[12:16], "little")])
    counts = {}
    for m in gltf["meshes"]:
        prim = m["primitives"][0]
        n = gltf["accessors"][prim["attributes"]["POSITION"]]["count"]
        tris = gltf["accessors"][prim["indices"]]["count"] // 3
        colour = "COLOR_0" in prim["attributes"]
        print(f"OUT {m['name']}: {n} vertices in the GLB, {tris} triangles, COLOR_0 {colour}")
        if n > LIMIT:
            output.unlink()
            raise RuntimeError(f"{m['name']}: {n} vertices in the GLB, over the 16-bit limit; move a piece to another mesh")
        if colour != (black or m["name"].endswith("_" + SKIN)):
            output.unlink()
            raise RuntimeError(f"{m['name']}: COLOR_0 must be on the skin mesh only")
        counts[m["name"]] = (n, tris)
    print(f"OUT exported {output}")
    bpy.context.window.scene = main
    return counts
