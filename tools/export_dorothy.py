"""Dorothy: export the clothes and the boots as one skinned GLB each.

Each item's pieces are copied, joined into one mesh with one material and exported from a scene holding
only it and the Armature (recipes §4). The workbench is never saved.

- Textured items (TEXTURED) keep their real UVs: the boots since their stage 6 (tools/uv_dorothy_boots.py,
  maps from tools/texture_dorothy_boots.py), the clothes since theirs (tools/uv_dorothy_outfit.py, maps
  from tools/texture_dorothy_outfit.py). Their maps are not touched here. The export refuses UV triangles
  wound against the rest of their UV island (folds: the exporter splits them and they sample the texture
  mirrored). Items whose every part is a mirrored pair (SIDED: the boots) must also agree with the
  majority on their side of the body; the clothes have unique parts at x < 0 (placket, belt tip, buckle,
  buttons, centre loop) laid unmirrored, so they are wound against their side on purpose.
- The piece list must match the item's collection (COLLECTIONS), or the export refuses.
- Placeholder art for items not in TEXTURED (none since 2026-11-18; kept for a new item's first test
  build): each piece's UVs are squeezed into its own 64 px tile of a 4 x 4 grid, and BM/NM/PM.png get one flat colour per tile (flat normal, BG3 AG packing). The cut-out shader
  needs a see-through area, so the unused bottom-right corner is clear, with grey under it.
- No hide codes: neither mesh carries COLOR_0. The stockings are footless (2026-11-17) and end inside
  the boots' shaft, so nothing worn needs hiding under the boots, which mask only the body's `feet`.
  The 1.0.0.1 test painted the stocking foot with the Pants code (G = 20) for the boots to hide; the
  game did not hide it (docs/validation.md, Dorothy mask test).

  blender.cmd --background reference/game/workbench/dorothy.blend --python-exit-code 1
      --python tools/export_dorothy.py -- [--item outfit|boots]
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
SIZE, TILE, INSET, CLEAR = 256, 64, 8, 16
METAL = (1.0, 0.35)               # (metalness, roughness)

# piece: (base colour sRGB, (metalness, roughness)); tiles in this order, row by row from the top left
ITEMS = {
    "outfit": ("dorothy-outfit", "DorothyOutfit", {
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
    "boots": ("dorothy-boots", "DorothyBoots", {
        "DOR_BootUpper": ((0.40, 0.24, 0.13), (0.0, 0.55)),
        "DOR_BootSole": ((0.20, 0.13, 0.08), (0.0, 0.70)),
        "DOR_BootFacings": ((0.36, 0.21, 0.11), (0.0, 0.55)),
        "DOR_BootEyelets": ((0.70, 0.62, 0.45), METAL),
        "DOR_BootLaces": ((0.22, 0.14, 0.09), (0.0, 0.70)),
    }),
}
TEXTURED = {"boots", "outfit"}
SIDED = {"boots"}
# The export list must hold every mesh in the item's collection: DOR_GarterHardware, added in the redo,
# was missing from this list until stage 7 (2026-11-18) and would have shipped without its clips.
COLLECTIONS = {"outfit": "DOR_Garment", "boots": "DOR_Footwear"}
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
    for o in bpy.context.view_layer.objects:
        o.select_set(o in copies)
    bpy.context.view_layer.objects.active = copies[0]
    bpy.ops.object.join()
    joined = bpy.context.view_layer.objects.active
    joined.name = joined.data.name = f"HUM_F_ARM_{module}_Body"
    for p in joined.data.polygons:
        p.material_index = 0
    arms = [m for m in joined.modifiers if m.type == "ARMATURE"]
    if len(arms) != 1 or arms[0].object != rig or joined.parent != rig:
        raise RuntimeError("the joined mesh needs one Armature modifier on Armature and the rig as parent")
    if textured:   # check_garment's own winding test: islands don't join across the mirror plane
        me = joined.data
        me.calc_loop_triangles()
        folded, against_side = ns["_uv_winding"](me, me.uv_layers[0].data, joined.matrix_world)
        print(f"OUT {module}: {folded} exported UV triangles folded within their island, "
              f"{against_side} wound against their side of the body")
        if folded:
            raise RuntimeError(f"{module}: {folded} UV triangles are folded after triangulation")
        if item in SIDED and against_side:
            raise RuntimeError(f"{module}: {against_side} UV triangles are wound against their side")

    scene = bpy.data.scenes.new("DOR_Export_" + module)
    main.collection.objects.unlink(joined)
    scene.collection.objects.link(joined)
    scene.collection.objects.link(rig)
    bpy.context.window.scene = scene
    for o in scene.objects:
        o.hide_set(False)
        o.select_set(True)
    bpy.context.view_layer.objects.active = joined
    lp = scene.ls_properties
    lp.game, lp.root_model_name, lp.xflip_on_export, lp.metadata_version = "bg3", f"HUM_F_{module}_Rig", False, 3
    data = ns["check"](joined.name, poses=False)
    print(ns["format_report"](data))
    review = ROOT / "projects" / slug / "review"
    (review / "export-check.json").write_text(json.dumps(data, indent=2), encoding="utf-8")
    fails = [c for c in data["checks"] if c["status"] == "fail"]
    if fails:
        raise RuntimeError(f"{module}: check_garment FAIL in the export scene: {fails}")
    output = ROOT / "projects" / slug / "art/mesh/HUM_F.glb"
    result = bpy.ops.export_scene.gltf(
        filepath=str(output), export_format="GLB", export_materials="NONE", use_selection=True,
        use_active_scene=True, export_tangents=True, export_animations=False,
        export_vertex_color="NONE", export_active_vertex_color_when_no_material=False)
    assert result == {"FINISHED"}, result
    print(f"OUT exported {output} ({len(joined.data.vertices)} vertices, {sum(len(p.vertices) - 2 for p in joined.data.polygons)} triangles)")
    bpy.context.window.scene = main


for key in ITEMS:
    if ONLY in (None, key):
        export(key)
