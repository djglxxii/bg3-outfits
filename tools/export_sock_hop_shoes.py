"""Sock Hop Outfit, stage 7: export the shoes and socks (projects/sock-hop-shoes) as one skinned GLB (HUM_F).

Copied from tools/export_sock_hop.py (the dress), without its cloth. Each mesh's pieces are copied, joined with one material and
exported from a scene holding only the item's meshes and the Armature (references/blender-recipes.md section 4). The workbench
is never saved. Then tools/make_lods.py gives the item its distance versions (art/lods.json).

- **Two meshes**, as the rough test's heels shipped them (1.0.0.1-1.0.0.19, tools/create_sock_hop_test.py):
  - Body: the upper, the sole and heel, the strap, the buckle and the sock (tools/create_sock_hop_shoes.py; skinned by
    tools/skin_sock_hop_shoes.py, UVs tools/uv_sock_hop_shoes.py, maps tools/texture_sock_hop_shoes.py);
  - Skin: the reshaped lower leg (SH_Leg_Skin), drawn with the character's skin (art/material.json skin_suffix). It is the
    body's own triangles, Phong-tessellated and reshaped, so it carries the body's UVs and its own custom normals; its
    COLOR_0 is black (no region code, so no mask slot hides it), as the rough test's leg had.
- The piece lists together must match the item's collection, SH_ShoesItem, or the export refuses.
- Every Body piece is laid out whole (stage 5), so no exported triangle may be folded in its UV island or wound against its
  side. The leg keeps the body's layout: Larian's, not gated.
- check_garment must report no FAIL on either mesh, and the meshes must not cross at rest.
- Larian geometry: the leg piece is the local body's triangles, so the GLB is not committed (projects/sock-hop-shoes/.gitignore).

  blender.cmd --background reference/game/workbench/sock-hop.blend --python-exit-code 1 --python tools/export_sock_hop_shoes.py
  blender.cmd --background --python-exit-code 1 --python tools/make_lods.py -- project=sock-hop-shoes write=1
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

BODY = "HUM_F"
assert f"{BODY}_NKD_Body_A_Mesh" in bpy.data.objects, f"{BODY}: not this workbench's body"
PROJECT = ROOT / "projects/sock-hop-shoes"
COLLECTION = "SH_ShoesItem"
MESHES = [("Body", ["SH_ShoeUpper", "SH_ShoeSole", "SH_ShoeStrap", "SH_ShoeBuckle", "SH_Sock"]), ("Skin", ["SH_Leg_Skin"])]
main = bpy.context.window.scene
rig = bpy.data.objects["Armature"]
ns = {"__name__": "bg3_check_garment"}
exec(open(ROOT / ".claude/skills/bg3-outfit-blender/scripts/check_garment.py").read(), ns)


def prepare(name, material, skin):
    src = bpy.data.objects[name]
    obj = src.copy()
    obj.data = src.data.copy()
    obj.name = name + "_exp"
    main.collection.objects.link(obj)
    me = obj.data
    ngons = [p.index for p in me.polygons if len(p.vertices) > 4]
    if ngons:   # the exporter computes tangents on tris and quads only; quads keep their own split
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
    if skin:                       # black COLOR_0: no region code, so no mask slot hides the leg
        ca = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
        ca.data.foreach_set("color", [0.0, 0.0, 0.0, 1.0] * len(me.loops))
        me.color_attributes.active_color = ca
        me.color_attributes.render_color_index = me.color_attributes.find(ca.name)
        print(f"OUT {name}: COLOR_0 black")
    me.materials.clear()
    me.materials.append(material)
    return obj


def join(objs, name):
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
        raise RuntimeError(f"{name} needs one Armature modifier on Armature and the rig as parent")
    return joined


def build(module, suffix, pieces, material):
    skin = suffix == "Skin"
    copies = [prepare(n, material, skin) for n in pieces]
    bpy.context.window.scene = main
    joined = join(copies, f"{BODY}_ARM_{module}_{suffix}")
    me = joined.data
    me.ls_properties.cloth = False
    me.calc_loop_triangles()
    folded, against_side = ns["_uv_winding"](me, me.uv_layers[0].data, joined.matrix_world)
    print(f"OUT {joined.name}: {folded} exported UV triangles folded within their island, {against_side} wound against their side")
    if skin:                       # the body's own UVs, carried by the copy: Larian's layout, not ours to gate
        print(f"OUT {joined.name}: the body's UV layout, not gated")
    elif folded or against_side:
        raise RuntimeError(f"{joined.name}: {folded} UV triangles folded, {against_side} wound against their side; every piece is laid out whole")
    return suffix, joined


def export():
    module = json.loads((PROJECT / "outfit.json").read_text(encoding="utf-8"))["module"]
    held = {o.name for o in bpy.data.collections[COLLECTION].objects if o.type == "MESH"}
    listed = [n for _, pieces in MESHES for n in pieces]
    if held != set(listed) or len(listed) != len(set(listed)):
        raise RuntimeError(f"{module}: the export list and {COLLECTION} differ: not exported {sorted(held - set(listed))}, "
                           f"not in the collection {sorted(set(listed) - held)}, or a piece is listed twice")
    material = bpy.data.materials.get("SH_Export") or bpy.data.materials.new("SH_Export")
    built = [build(module, suffix, pieces, material) for suffix, pieces in MESHES]
    joined = [mesh for _, mesh in built]
    for order, mesh in enumerate(joined, 1):         # the GR2's mesh order: the visual's ObjectIDs end in it
        lp = mesh.data.ls_properties
        lp.rigid, lp.lod, lp.lod_distance, lp.export_order = False, 0, 0.0, order
    own, pairs = ml.crossings({m.name: ml.world_mesh(m, True) for m in joined})
    print(f"OUT crossing triangle pairs at rest: own {own}, between meshes {pairs}")
    if any(own.values()) or any(pairs.values()):
        raise RuntimeError(f"the exported meshes cross at rest: own {own}, between {pairs}")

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
    review = PROJECT / "review"
    review.mkdir(parents=True, exist_ok=True)
    for suffix, mesh in built:
        data = ns["check"](mesh.name, poses=False)
        print("\n".join("OUT " + line for line in ns["format_report"](data).splitlines()))
        name = "export-check.json" if suffix == "Body" else f"export-check-{suffix.lower()}.json"
        (review / name).write_text(json.dumps(data, indent=2), encoding="utf-8")
        fails = [c for c in data["checks"] if c["status"] == "fail"]
        if fails:
            raise RuntimeError(f"{mesh.name}: check_garment FAIL in the export scene: {fails}")
    output = PROJECT / f"art/mesh/{BODY}.glb"
    output.parent.mkdir(parents=True, exist_ok=True)
    result = bpy.ops.export_scene.gltf(
        filepath=str(output), export_format="GLB", export_materials="NONE", use_selection=True,
        use_active_scene=True, export_tangents=True, export_animations=False, export_vertex_color="ACTIVE")
    assert result == {"FINISHED"}, result
    blob = output.read_bytes()                       # vertices as exported: the exporter splits them at UV seams and sharp edges
    gltf = json.loads(blob[20:20 + int.from_bytes(blob[12:16], "little")])
    for m in gltf["meshes"]:
        prim = m["primitives"][0]
        n = gltf["accessors"][prim["attributes"]["POSITION"]]["count"]
        colour = "COLOR_0" in prim["attributes"]
        print(f"OUT {m['name']}: {n} vertices in the GLB, {gltf['accessors'][prim['indices']]['count'] // 3} triangles, COLOR_0 {colour}")
        if n > 65535:
            output.unlink()
            raise RuntimeError(f"{m['name']}: {n} vertices in the GLB, over the 16-bit limit")
        if colour != m["name"].endswith("_Skin"):
            output.unlink()
            raise RuntimeError(f"{m['name']}: COLOR_0 must be on the skin mesh only")
    print(f"OUT exported {output}")
    bpy.context.window.scene = main


export()
