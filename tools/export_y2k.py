"""Y2K Street Outfit, stage 7: export each item as one skinned GLB (HUM_F).

Copied from tools/export_aerobics.py. Each mesh's pieces are copied, joined with one material and exported from a scene
holding only the item's meshes and the Armature (references/blender-recipes.md section 4). The workbench is never saved.

- **Two meshes for the jeans item** (plan §5.6, §18): the jeans, and the sneakers with the button and rivets. Both take the
  item's one material and 4096 set. Each stays under 65,536 exported vertices, so both keep the 16-bit indices every
  mesh of this repository has had in game; the whole item as one mesh would have 109,290, the jeans with their hardware
  66,044. Derethee ships two meshes in one GR2. The export refuses a mesh over the limit.
- The piece lists together must match the item's collections, or the export refuses.
- The pieces keep their real UVs (tools/uv_y2k_jeans.py; maps from tools/texture_y2k_jeans.py, not touched here). N-gons
  are split in UV space. The export refuses UV triangles folded within their island. Triangles wound against their side
  must be exactly the one-off parts' (fly, tab, patch, back loop, button) at x <= 0: everything else is a mirrored pair.
- check_garment must report no FAIL on either mesh, and the two must not cross at rest.
- **The tee** is one mesh, one piece, and is laid out whole (tools/uv_y2k_tee.py), so nothing is mirrored and no triangle may be wound against its side.
- **The accessories** are two meshes: the glasses' frame with the chain, and the lenses, whose name ends in _Lens, so the builder draws them as glass. A mesh on one
  bone loses its weights in Divine (plan §32), which is why the frame travels with the chain. The frame's wires are joined by running into each other, and the lenses sit in the rims: those crossings are allowed, and no others, at exactly the number the model script
  counted (projects/y2k-accessories/review/stage3-model.json).

  blender.cmd --background reference/game/workbench/y2k.blend --python-exit-code 1 --python tools/export_y2k.py
      -- [--item jeans|tee|accessories]
"""
import json
import sys
from pathlib import Path

import bmesh
import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402
from uvlib import uv_ear_clip  # noqa: E402  (references/uv-layout.md, "Exporting")

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ONLY = ARGS[ARGS.index("--item") + 1] if "--item" in ARGS else None
BODY = "HUM_F"
assert f"{BODY}_NKD_Body_A_Mesh" in bpy.data.objects, f"{BODY}: not this workbench's body"

# item: (project slug, module, its collections, [(mesh name's ending, pieces in export order), ...])
ITEMS = {
    "jeans": ("y2k-jeans", "Y2KJeans", ("Y2K_JeansItem", "Y2K_Sneakers"), [
        ("Body", ["Y2K_Jeans", "Y2K_Waistband", "Y2K_WaistTab", "Y2K_Fly", "Y2K_BackPockets",
                                   "Y2K_CargoPockets", "Y2K_CargoFlaps", "Y2K_FrontLoops", "Y2K_SideLoops",
                                   "Y2K_BackLoop", "Y2K_Patch"]),
        ("Parts", ["Y2K_SneakerUpper", "Y2K_SneakerSole", "Y2K_SneakerLaces", "Y2K_Button", "Y2K_Rivets"]),
    ]),
    "tee": ("y2k-tee", "Y2KTee", ("Y2K_TeeItem",), [("Body", ["Y2K_Tee"])]),
    "accessories": ("y2k-accessories", "Y2KAccessories", ("Y2K_AccessoriesItem",), [("Body", ["Y2K_GlassesFrame", "Y2K_WaistChain"]), ("Lens", ["Y2K_GlassesLenses"])]),
}
# crossings that are there by design, per item: (within a mesh, between two), as its model script counted them
JOINTS = {}
made = ROOT / "projects/y2k-accessories/review/stage3-model.json"
if made.exists():
    c_ = json.loads(made.read_text(encoding="utf-8"))["crossings"]
    JOINTS["accessories"] = ({"Body": c_["own"]["Y2K_GlassesFrame"]}, {("Body", "Lens"): c_["between"]["Y2K_GlassesFrame-Y2K_GlassesLenses"]})
APART = {"Y2K_WaistChain"}      # laid out whole like a rope, not mirrored: winding by side is judged piece by piece in its mesh
UNIQUE = {"Y2K_WaistTab", "Y2K_Fly", "Y2K_BackLoop", "Y2K_Patch", "Y2K_Button"}     # laid out whole (tools/uv_y2k_jeans.py)
main = bpy.context.window.scene
rig = bpy.data.objects["Armature"]
ns = {"__name__": "bg3_check_garment"}
exec(open(ROOT / ".claude/skills/bg3-outfit-blender/scripts/check_garment.py").read(), ns)


def prepare(name, material):
    src = bpy.data.objects[name]
    obj = src.copy()
    obj.data = src.data.copy()
    obj.name = name + "_exp"
    main.collection.objects.link(obj)
    me = obj.data
    ngons = [p.index for p in me.polygons if len(p.vertices) > 4]
    if ngons:   # the exporter computes tangents on tris and quads only; quads keep their own split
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
    me.materials.clear()
    me.materials.append(material)
    return obj


def join(objs, name):
    for o in bpy.context.view_layer.objects:
        o.select_set(o in objs)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    joined = bpy.context.view_layer.objects.active
    joined.name = joined.data.name = name
    for p in joined.data.polygons:
        p.material_index = 0
    arms = [m for m in joined.modifiers if m.type == "ARMATURE"]
    if len(arms) != 1 or arms[0].object != rig or joined.parent != rig:
        raise RuntimeError(f"{name} needs one Armature modifier on Armature and the rig as parent")
    return joined


def one_offs_at_left(names):
    """Exported triangles of the pieces with no twin whose centre is at x <= 0: those are wound against their side on purpose."""
    n = 0
    for name in names:
        me = bpy.data.objects[name + "_exp"].data
        n += sum(len(p.vertices) - 2 for p in me.polygons if p.center.x <= 0)
    return n


def build(module, suffix, pieces, material):
    copies = [prepare(n, material) for n in pieces]
    expected = one_offs_at_left([n for n in pieces if n in UNIQUE])
    apart = []
    if APART & set(pieces):
        for c in copies:
            c.data.calc_loop_triangles()
            apart.append(ns["_uv_winding"](c.data, c.data.uv_layers[0].data, c.matrix_world)[1])
    bpy.context.window.scene = main
    joined = join(copies, f"{BODY}_ARM_{module}_{suffix}")
    me = joined.data
    me.calc_loop_triangles()
    folded, against_side = ns["_uv_winding"](me, me.uv_layers[0].data, joined.matrix_world)
    print(f"OUT {joined.name}: {folded} exported UV triangles folded within their island, "
          f"{against_side} wound against their side of the body ({expected} of one-off parts at x <= 0)")
    if folded:
        raise RuntimeError(f"{joined.name}: {folded} UV triangles are folded after triangulation")
    if apart:
        print(f"OUT {joined.name}: wound against their side piece by piece: {dict(zip(pieces, apart))}")
        against_side = sum(apart)
    if against_side != expected:
        raise RuntimeError(f"{joined.name}: {against_side} UV triangles are wound against their side, {expected} expected")
    return joined


def export(item):
    slug, module, collections, meshes = ITEMS[item]
    held = {o.name for c in collections for o in bpy.data.collections[c].objects if o.type == "MESH"}
    listed = [n for _, pieces in meshes for n in pieces]
    if held != set(listed) or len(listed) != len(set(listed)):
        raise RuntimeError(f"{module}: the export list and {collections} differ: not exported {sorted(held - set(listed))}, "
                           f"not in the collections {sorted(set(listed) - held)}, or a piece is listed twice")
    material = bpy.data.materials.get("Y2K_Export") or bpy.data.materials.new("Y2K_Export")
    joined = [build(module, *m, material) for m in meshes]
    for order, mesh in enumerate(joined, 1):         # the GR2's mesh order: the visual's ObjectIDs end in it
        mesh.data.ls_properties.export_order = order
    own, pairs = ml.crossings({m.name: ml.world_mesh(m, True) for m in joined})
    print(f"OUT crossing triangle pairs at rest: own {own}, between meshes {pairs}")
    own_ok, pairs_ok = JOINTS.get(item, ({}, {}))
    named = lambda s: f"{BODY}_ARM_{module}_{s}"          # noqa: E731
    if {k: v for k, v in own.items() if v} != {named(s): n for s, n in own_ok.items()}:
        raise RuntimeError(f"the exported meshes cross themselves at rest: {own}; by design {own_ok}")
    if {frozenset(k): v for k, v in pairs.items()} != {frozenset(named(s) for s in k): n for k, n in pairs_ok.items()}:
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
    lp.game, lp.root_model_name, lp.xflip_on_export, lp.metadata_version = "bg3", f"{BODY}_{module}_Rig", False, 3
    review = ROOT / "projects" / slug / "review"
    review.mkdir(parents=True, exist_ok=True)
    for mesh, (suffix, _) in zip(joined, meshes):
        data = ns["check"](mesh.name, poses=False)
        print("\n".join("OUT " + line for line in ns["format_report"](data).splitlines()))
        name = "export-check.json" if suffix == "Body" else f"export-check-{suffix.lower()}.json"
        for c in data["checks"]:                     # counted above, exactly
            if c["status"] == "fail" and c["check"] == "no self-intersecting faces" and suffix in own_ok:
                c["status"], c["detail"] = "warn", c["detail"] + f"; by design: the {own_ok[suffix]} crossing pairs of the model's joints"
                print(f"OUT {mesh.name}: self-intersections are its joints (by design)")
        (review / name).write_text(json.dumps(data, indent=2), encoding="utf-8")
        fails = [c for c in data["checks"] if c["status"] == "fail"]
        if fails:
            raise RuntimeError(f"{mesh.name}: check_garment FAIL in the export scene: {fails}")
    output = ROOT / "projects" / slug / f"art/mesh/{BODY}.glb"
    output.parent.mkdir(parents=True, exist_ok=True)
    result = bpy.ops.export_scene.gltf(
        filepath=str(output), export_format="GLB", export_materials="NONE", use_selection=True,
        use_active_scene=True, export_tangents=True, export_animations=False, export_vertex_color="NONE")
    assert result == {"FINISHED"}, result
    blob = output.read_bytes()                       # vertices as exported: the exporter splits them at UV seams and sharp edges
    gltf = json.loads(blob[20:20 + int.from_bytes(blob[12:16], "little")])
    for m in gltf["meshes"]:
        n = gltf["accessors"][m["primitives"][0]["attributes"]["POSITION"]]["count"]
        print(f"OUT {m['name']}: {n} vertices in the GLB")
        if n > 65535:
            output.unlink()
            raise RuntimeError(f"{m['name']}: {n} vertices in the GLB, over the 16-bit limit; move a piece to the other mesh")
    for mesh in joined:
        print(f"OUT exported {mesh.name} to {output} ({len(mesh.data.vertices)} vertices, "
              f"{sum(len(p.vertices) - 2 for p in mesh.data.polygons)} triangles)")
    bpy.context.window.scene = main


for key in ITEMS:
    if ONLY in (None, key):
        export(key)
