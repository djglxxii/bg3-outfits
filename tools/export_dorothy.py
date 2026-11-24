"""Dorothy: export the clothes, the boots and the red boots as one skinned GLB each.

The mod ships as Derethee since 1.0.0.17 (2026-11-20): the module names below, and so the mesh names
(HUM_F_ARM_<Module>_Body), are Derethee*; the workshop's own names (DOR_ pieces, dorothy slugs) stay.
Since 1.0.0.20 the mod's own folder is DeretheeOutfit (its Toolkit project name), so the clothes' module
is DeretheeCorset.

Each item's pieces are copied, joined into one mesh with one material and exported from a scene holding
only it and the Armature (recipes §4). The workbench is never saved.

- Cloth (ribbon revision, 2026-11-19): the faces of the CLOTH regions (the shoulder bows' tails) leave the
  joined mesh for a second skinned mesh, HUM_F_ARM_<Module>_Ribbons, flagged Cloth (ls_properties.cloth) and
  painted COLOR_0 red from DOR_ClothFree (1 free, 0 pinned in the knot; green and blue 0, alpha 1), as the
  Deathstalker's streamers (docs/third-party-mod-study.md). Both meshes share the material and textures; the
  builder maps the Cloth mesh in the visual's ClothProxyMapping. Only that mesh carries COLOR_0.
  The thigh bows' tails were cloth in 1.0.0.8-1.0.0.11; since 1.0.0.12 they stay in the joined mesh, skinned
  to their knot in the shape cloth hangs them (tools/bake_dorothy_thigh_tails.py): the HUM_F body's leg
  capsules act on a mod's cloth and pushed them out into an upside-down L (docs/validation.md).

- Textured items (TEXTURED) keep their real UVs: the boots since their stage 6 (tools/uv_dorothy_boots.py,
  maps from tools/texture_dorothy_boots.py), the clothes since theirs (tools/uv_dorothy_outfit.py, maps
  from tools/texture_dorothy_outfit.py), and Dorothy's Red Boots since theirs (tools/uv_dorothy_red_boots.py,
  maps from tools/texture_dorothy_red_boots.py). Their maps are not touched here. The export refuses UV triangles
  wound against the rest of their UV island (folds: the exporter splits them and they sample the texture
  mirrored). Items whose every part is a mirrored pair (SIDED: both pairs of boots) must also agree with the
  majority on their side of the body; the clothes have unique parts at x < 0 (placket, belt tip, buckle,
  buttons, centre loop) laid unmirrored, so they are wound against their side on purpose.
- The piece list must match the item's collection (COLLECTIONS), or the export refuses.
- Placeholder art for items not in TEXTURED (none since 2026-11-18; kept for a new item's first test
  build): each piece's UVs are squeezed into its own 64 px tile of a 4 x 4 grid, and BM/NM/PM.png get one flat colour per tile (flat normal, BG3 AG packing). The cut-out shader
  needs a see-through area, so the unused bottom-right corner is clear, with grey under it.
- No hide codes: no mesh carries one (only the cloth mesh has COLOR_0, its green 0). The stockings are footless (2026-11-17) and end inside
  the boots' shaft, so nothing worn needs hiding under the boots, which mask only the body's `feet`.
  The 1.0.0.1 test painted the stocking foot with the Pants code (G = 20) for the boots to hide; the
  game did not hide it (docs/validation.md, Dorothy mask test).

  blender.cmd --background reference/game/workbench/dorothy.blend --python-exit-code 1
      --python tools/export_dorothy.py -- [--item outfit|boots|redboots] [--body HUM_F]

- Other bodies (Body Type 2 plan, stage F, 2026-11-20): `--body HUM_FS` on the Body Type 2 workbench
  (dorothy-fs.blend, tools/refit_to_body.py) writes art/mesh/HUM_FS.glb with HUM_FS_ARM_<Module>_Body (and
  _Ribbons), root model HUM_FS_<Module>_Rig, and its checks to review/export-check-HUM_FS.json (and
  -cloth-HUM_FS). The refit keeps every mesh and UV, so the same textures serve both bodies.
  The gnome (gnome plan, stage F, 2026-11-21): `--body GNO_F` on dorothy-gno.blend, after
  tools/clear_dorothy_lacing.py cleared the lace-up's lacing of its rest crossings.
  The halfling (halfling plan, stage F, 2026-11-22): `--body HFL_F` on dorothy-hfl.blend, after the same tool
  (its step 3 rewritten for her top hooks) cleared her lace-ups.
  The dwarf (dwarf plan, stage F, 2026-11-23): `--body DWR_F` on dorothy-dwr.blend; her lace-ups were cleared at
  stage B, and the tool finds nothing more to do.
  The half-orc (half-orc plan, stage F, 2026-11-23): `--item outfit --body HRC_F` on dorothy-hrc.blend; she wears
  Body Type 2's boots (plan answer 2 (a)), so only the clothes have an HRC_F mesh. Her clothes have no Cloth mesh:
  the shoulder bows' tails stay in the joined mesh, skinned, as the thigh tails do. Her own vanilla collider set
  (HRC_F_NKD_Body_ClothCollider) has 117 mm spheres at the shoulders, which the game applies to a mod's cloth, and
  in the cloth preview they threw the tails out (plan stage E). Her corset's outer cups were raised 12 mm at stage G
  (tools/raise_dorothy_neckline.py, plan §19) to cover the larger areola her body texture paints.
"""
import json
import struct
import sys
import zlib
from pathlib import Path

import bmesh
import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
from uvlib import uv_ear_clip  # noqa: E402  (references/uv-layout.md, "Exporting")
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ONLY = ARGS[ARGS.index("--item") + 1] if "--item" in ARGS else None
BODY = ARGS[ARGS.index("--body") + 1] if "--body" in ARGS else "HUM_F"
assert f"{BODY}_NKD_Body_A_Mesh" in bpy.data.objects, f"{BODY}: not this workbench's body"
SIZE, TILE, INSET, CLEAR = 256, 64, 8, 16
METAL = (1.0, 0.35)               # (metalness, roughness)

# piece: (base colour sRGB, (metalness, roughness)); tiles in this order, row by row from the top left
ITEMS = {
    "outfit": ("dorothy-outfit", "DeretheeCorset", {
        "DOR_Stockings": ((0.90, 0.90, 0.90), (0.0, 0.80)),
        "DOR_StockingBows": ((0.35, 0.50, 0.85), (0.0, 0.50)),
        "DOR_Garters": ((0.88, 0.88, 0.88), (0.0, 0.60)),
        "DOR_GarterHardware": ((0.75, 0.75, 0.75), METAL),
        "DOR_Shorts": ((0.25, 0.36, 0.55), (0.0, 0.85)),
        "DOR_ShortsLace": ((0.93, 0.93, 0.92), (0.0, 0.70)),
        "DOR_Belt": ((0.36, 0.20, 0.11), (0.0, 0.55)),
        "DOR_BeltLoops": ((0.25, 0.36, 0.55), (0.0, 0.85)),
        "DOR_Buckle": ((0.75, 0.75, 0.75), METAL),
        "DOR_Buttons": ((0.75, 0.75, 0.75), METAL),
        "DOR_Corset": ((0.92, 0.91, 0.87), (0.0, 0.40)),
        "DOR_CorsetLace": ((0.95, 0.95, 0.95), (0.0, 0.60)),
        "DOR_Vest": ((0.25, 0.36, 0.55), (0.0, 0.85)),
        "DOR_VestBows": ((0.95, 0.94, 0.92), (0.0, 0.40)),
        "DOR_Studs": ((0.75, 0.75, 0.75), METAL),
    }),
    "boots": ("dorothy-boots", "DeretheeBoots", {
        "DOR_BootUpper": ((0.40, 0.24, 0.13), (0.0, 0.55)),
        "DOR_BootSole": ((0.20, 0.13, 0.08), (0.0, 0.70)),
        "DOR_BootFacings": ((0.36, 0.21, 0.11), (0.0, 0.55)),
        "DOR_BootEyelets": ((0.70, 0.62, 0.45), METAL),
        "DOR_BootLaces": ((0.22, 0.14, 0.09), (0.0, 0.70)),
    }),
    "redboots": ("dorothy-red-boots", "DeretheeRedBoots", {
        "DOR_RedBootUpper": ((0.365, 0.082, 0.09), (0.0, 0.10)),
        "DOR_RedBootSole": ((0.04, 0.035, 0.035), (0.0, 0.60)),
    }),
}
TEXTURED = {"boots", "outfit", "redboots"}
SIDED = {"boots", "redboots"}
# The export list must hold every mesh in the item's collection: DOR_GarterHardware, added in the redo,
# was missing from this list until stage 7 (2026-11-18) and would have shipped without its clips.
COLLECTIONS = {"outfit": "DOR_Garment", "boots": "DOR_Footwear", "redboots": "DOR_RedBoots"}
# piece: DOR_Region tag of the faces exported as the Cloth mesh (create_dorothy_vest.py BOW_REGION["tail"]).
# DOR_StockingBows (region 4) left the list in 1.0.0.12: its tails ship skinned (docstring).
# The half-orc's shoulder tails ship skinned too (docstring), so her clothes have no Cloth mesh.
CLOTH = {} if BODY == "HRC_F" else {"outfit": {"DOR_VestBows": 4}}
main = bpy.context.window.scene
rig = bpy.data.objects["Armature"]
ns = {"__name__": "bg3_check_garment"}
exec(open(ROOT / ".claude/skills/bg3-outfit-blender/scripts/check_garment.py").read(), ns)


def tile_box(t):
    """Blender UV box (u0, v0, u1, v1) of tile t inside its inset; PNG rows run from the top."""
    col, row = t % 4, t // 4
    u0 = (col * TILE + INSET) / SIZE
    v1 = 1 - (row * TILE + INSET) / SIZE
    return u0, v1 - (TILE - 2 * INSET) / SIZE, u0 + (TILE - 2 * INSET) / SIZE, v1


def write_png(path, rgba):
    h, w, _ = rgba.shape
    raw = b"".join(b"\0" + rgba[y].tobytes() for y in range(h))
    chunk = lambda kind, data: struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
                     + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def textures(slug, pieces):
    bm = np.full((SIZE, SIZE, 4), (128, 128, 128, 255), np.uint8)
    pm = np.full((SIZE, SIZE, 4), (0, 200, 255, 255), np.uint8)
    nm = np.full((SIZE, SIZE, 4), (0, 128, 255, 128), np.uint8)   # flat: X in A, Y in G, Z in B
    for t, (srgb, (metal, rough)) in enumerate(pieces.values()):
        y, x = (t // 4) * TILE, (t % 4) * TILE
        bm[y:y + TILE, x:x + TILE, :3] = [round(c * 255) for c in srgb]
        pm[y:y + TILE, x:x + TILE, :2] = [round(metal * 255), round(rough * 255)]
    bm[SIZE - CLEAR:, SIZE - CLEAR:, 3] = 0                          # unused corner, see-through
    folder = ROOT / "projects" / slug / "art/textures"
    for kind, img in (("BM", bm), ("NM", nm), ("PM", pm)):
        write_png(folder / (kind + ".png"), img)
    print("OUT textures", folder)


def prepare(name, t, material, keep_uv=False):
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
        faces = [bm.faces[i] for i in ngons]
        if keep_uv:
            uv_ear_clip(bm, faces)
        else:
            bmesh.ops.triangulate(bm, faces=faces, ngon_method="BEAUTY")
        bm.to_mesh(me)
        bm.free()
        print(f"OUT {name}: {len(ngons)} n-gons triangulated")
    if not me.uv_layers:
        raise RuntimeError(f"{name} has no UV map")
    keep = me.uv_layers.active
    for layer in [l for l in me.uv_layers if l != keep]:
        me.uv_layers.remove(layer)
    keep = me.uv_layers[0]
    keep.name = "UVMap"
    if keep_uv:
        for a in list(me.color_attributes):
            me.color_attributes.remove(a)
        me.materials.clear()
        me.materials.append(material)
        return obj
    uv = np.empty(len(me.loops) * 2)
    keep.data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    lo, hi = uv.min(axis=0), uv.max(axis=0)
    span = np.where(hi - lo > 1e-9, hi - lo, 1.0)
    u0, v0, u1, v1 = tile_box(t)
    uv = (uv - lo) / span * [u1 - u0, v1 - v0] + [u0, v0]
    keep.data.foreach_set("uv", uv.ravel())
    for a in list(me.color_attributes):
        me.color_attributes.remove(a)
    me.materials.clear()
    me.materials.append(material)
    return obj


def split_off(obj, region):
    """Move obj's faces tagged DOR_Region == region into a new object (weights, UVs and attributes kept)."""
    part = obj.copy()
    part.data = obj.data.copy()
    part.name = obj.name + "_cloth"
    main.collection.objects.link(part)
    for o, take in ((obj, False), (part, True)):
        bm = bmesh.new()
        bm.from_mesh(o.data)
        tag = bm.faces.layers.int["DOR_Region"]
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if (f[tag] == region) != take], context="FACES")
        bm.to_mesh(o.data)
        bm.free()
    if not part.data.polygons:
        raise RuntimeError(f"{obj.name}: no faces tagged {region} to export as cloth")
    return part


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


def paint_cloth(obj):
    """COLOR_0 per corner: red = DOR_ClothFree (1 free, 0 pinned), green and blue 0, alpha 1."""
    me = obj.data
    free = np.empty(len(me.vertices), np.float32)
    me.attributes["DOR_ClothFree"].data.foreach_get("value", free)
    if not np.all((free == 0) | (free == 1)):
        raise RuntimeError(f"{obj.name}: DOR_ClothFree must be 0 or 1")
    corner = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", corner)
    cols = np.zeros((len(me.loops), 4), np.float32)
    cols[:, 0], cols[:, 3] = free[corner], 1.0
    ca = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
    ca.data.foreach_set("color", cols.ravel())
    me.color_attributes.active_color = ca
    me.color_attributes.render_color_index = me.color_attributes.find(ca.name)
    me.ls_properties.cloth = True
    print(f"OUT {obj.name}: cloth paint {int(free.sum())} free, {int((free == 0).sum())} pinned vertices")


def export(item):
    slug, module, pieces = ITEMS[item]
    held = {o.name for o in bpy.data.collections[COLLECTIONS[item]].objects if o.type == "MESH"}
    if held != set(pieces):
        raise RuntimeError(f"{module}: the export list and {COLLECTIONS[item]} differ: not exported "
                           f"{sorted(held - set(pieces))}, not in the collection {sorted(set(pieces) - held)}")
    textured = item in TEXTURED
    if not textured:
        textures(slug, pieces)
    material = bpy.data.materials.get("DOR_Placeholder") or bpy.data.materials.new("DOR_Placeholder")
    copies = [prepare(n, t, material, keep_uv=textured) for t, n in enumerate(pieces)]
    bpy.context.window.scene = main
    cloth_parts = [split_off(c, CLOTH[item][n]) for c, n in zip(copies, pieces) if n in CLOTH.get(item, {})]
    joined = join(copies, f"{BODY}_ARM_{module}_Body")
    meshes = [joined]
    if cloth_parts:
        cloth = join(cloth_parts, f"{BODY}_ARM_{module}_Ribbons")
        paint_cloth(cloth)
        meshes.append(cloth)
    for order, mesh in enumerate(meshes, 1):     # the GR2's mesh order: the visual's ObjectIDs end in it
        mesh.data.ls_properties.export_order = order
    if textured:   # check_garment's own winding test: islands don't join across the mirror plane
        for mesh in meshes:
            me = mesh.data
            me.calc_loop_triangles()
            folded, against_side = ns["_uv_winding"](me, me.uv_layers[0].data, mesh.matrix_world)
            print(f"OUT {mesh.name}: {folded} exported UV triangles folded within their island, "
                  f"{against_side} wound against their side of the body")
            if folded:
                raise RuntimeError(f"{mesh.name}: {folded} UV triangles are folded after triangulation")
            if item in SIDED and against_side:
                raise RuntimeError(f"{mesh.name}: {against_side} UV triangles are wound against their side")

    scene = bpy.data.scenes.new("Export_" + module)
    for mesh in meshes:
        main.collection.objects.unlink(mesh)
        scene.collection.objects.link(mesh)
    scene.collection.objects.link(rig)
    bpy.context.window.scene = scene
    for o in scene.objects:
        o.hide_set(False)
        o.select_set(True)
    bpy.context.view_layer.objects.active = joined
    lp = scene.ls_properties
    lp.game, lp.root_model_name, lp.xflip_on_export, lp.metadata_version = "bg3", f"{BODY}_{module}_Rig", False, 3
    review = ROOT / "projects" / slug / "review"
    tag = "" if BODY == "HUM_F" else "-" + BODY
    for mesh, report in zip(meshes, (f"export-check{tag}.json", f"export-check-cloth{tag}.json")):
        data = ns["check"](mesh.name, poses=False, cloth=mesh is not joined)
        print(ns["format_report"](data))
        (review / report).write_text(json.dumps(data, indent=2), encoding="utf-8")
        fails = [c for c in data["checks"] if c["status"] == "fail"]
        if fails:
            raise RuntimeError(f"{mesh.name}: check_garment FAIL in the export scene: {fails}")
    output = ROOT / "projects" / slug / f"art/mesh/{BODY}.glb"
    result = bpy.ops.export_scene.gltf(
        filepath=str(output), export_format="GLB", export_materials="NONE", use_selection=True,
        use_active_scene=True, export_tangents=True, export_animations=False,
        # With export_materials NONE the exporter writes a mesh's colour attribute only through this
        # "no material" switch; only the cloth mesh has one (its render colour), so only it gets COLOR_0.
        export_vertex_color="ACTIVE" if len(meshes) > 1 else "NONE",
        export_active_vertex_color_when_no_material=len(meshes) > 1)
    assert result == {"FINISHED"}, result
    for mesh in meshes:
        print(f"OUT exported {mesh.name} to {output} ({len(mesh.data.vertices)} vertices, "
              f"{sum(len(p.vertices) - 2 for p in mesh.data.polygons)} triangles)")
    bpy.context.window.scene = main


for key in ITEMS:
    if ONLY in (None, key):
        export(key)
