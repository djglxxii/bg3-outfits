"""Aerobics Instructor Outfit, stage 7: export each item as one skinned GLB (HUM_F).

Each item's pieces are copied, joined into one mesh with one material and exported from a scene holding only it
and the Armature (references/blender-recipes.md §4). tools/export_dorothy.py is the worked example; this is its
textured path without the placeholder art or the cloth mesh (no part of this outfit hangs free). The workbench is
never saved.

- The piece list must match the item's collection (COLLECTIONS), or the export refuses. The headband and the
  wristbands are also items of their own (PART_OF): each exports its piece from the sweatbands' collection, which
  must still hold exactly the sweatbands' pieces.
- The items keep their real UVs (tools/uv_aerobics_leotard.py, uv_aerobics_footwear.py and
  uv_aerobics_sweatbands.py; maps from the matching texture_aerobics_*.py, not touched here). The buckle's and slider's two 8-gons are split in UV space (uvlib.uv_ear_clip). The export refuses
  UV triangles folded within their island. The leotard item has unique parts across x = 0 (the buckle and the
  slider), so triangles wound against their side of the body are reported, not refused (export_dorothy.py SIDED);
  the footwear's every part is a mirrored pair, so there they are refused. The sweatbands' headband crosses x = 0,
  and the right wristband shares the left's UVs, so there too they are reported.
- No hide codes and no vertex colours: the body regions each item covers are masked by its material's mask_slots
  (art/material.json; the footwear: feet and shins; the sweatbands: none).
- check_garment runs in the export scene (no FAIL allowed); its report goes to projects/<slug>/review/export-check.json.

  blender.cmd --background reference/game/workbench/aerobics.blend --python-exit-code 1
      --python tools/export_aerobics.py -- [--item leotard|footwear|sweatbands|headband|wristbands]
"""
import json
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
from uvlib import uv_ear_clip  # noqa: E402  (references/uv-layout.md, "Exporting")

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ONLY = ARGS[ARGS.index("--item") + 1] if "--item" in ARGS else None
BODY = "HUM_F"
assert f"{BODY}_NKD_Body_A_Mesh" in bpy.data.objects, f"{BODY}: not this workbench's body"

# item: (project slug, module, collection, pieces in export order)
ITEMS = {
    "leotard": ("aerobics-leotard", "AerobicsLeotard", "AER_Leotard",
                ["AER_Leotard", "AER_Belt", "AER_Buckle", "AER_Slider"]),
    "footwear": ("aerobics-footwear", "AerobicsFootwear", "AER_Footwear",
                 ["AER_SneakerUpper", "AER_SneakerSole", "AER_SneakerFacings", "AER_SneakerEyelets",
                  "AER_SneakerLaces", "AER_SneakerTongue", "AER_LegWarmer"]),
    # the headband and the two wristbands (tools/create_aerobics_sweatbands.py; the right band is the left mirrored)
    "sweatbands": ("aerobics-sweatbands", "AerobicsSweatbands", "AER_Sweatbands", ["AER_Headband", "AER_Wristband"]),
    # the same pieces as items of their own (2026-11-29), so either can be worn without the other
    "headband": ("aerobics-headband", "AerobicsHeadband", "AER_Sweatbands", ["AER_Headband"]),
    "wristbands": ("aerobics-wristbands", "AerobicsWristbands", "AER_Sweatbands", ["AER_Wristband"]),
}
PART_OF = {"headband": "sweatbands", "wristbands": "sweatbands"}   # items exporting some of another item's pieces
# A mesh on one bone loses its weights in Divine and stays at rest in game (skinning.md, "Rigid items"); the builder
# refuses it. The headband alone is all Head_M, so one hidden vertex takes the smallest weight of a second bone that
# survives the byte format with a step to spare, as the Y2K lenses do (tools/skin_y2k_accessories.py).
SECOND_BONE = {"headband": ("Neck_M", 2 / 255)}
SIDED = {"footwear"}     # items whose every part is a mirrored pair (the shoes and warmers, as Dorothy's boots)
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


def second_bone(obj, bone, weight):
    """Give the hidden vertex of a one-bone mesh `weight` of `bone`: the inner face's vertex furthest back (between
    the band and the skull, under the hair). Reports how far it can stray: weight x the gap between where the two
    bones carry it when the head turns 60 deg on the neck."""
    me = obj.data
    groups = {g.index: g.name for g in obj.vertex_groups}
    held = {groups[g.group] for v in me.vertices for g in v.groups if g.weight > 0}
    if len(held) != 1:
        raise RuntimeError(f"{obj.name}: expected one bone, found {sorted(held)}")
    first = held.pop()
    M = obj.matrix_world
    P = [M @ v.co for v in me.vertices]
    centre = sum(P, Vector()) / len(P)
    N = [(M.to_3x3() @ v.normal).normalized() for v in me.vertices]
    inner = [i for i in range(len(P)) if N[i].dot(P[i] - centre) < 0]
    low = min(inner, key=lambda i: P[i].y)
    g = obj.vertex_groups.get(bone) or obj.vertex_groups.new(name=bone)
    obj.vertex_groups[first].add([low], 1 - weight, "REPLACE")
    g.add([low], weight, "REPLACE")
    pivot = rig.matrix_world @ rig.data.bones[first].head_local
    r = (P[low] - pivot).length
    print(f"OUT {obj.name}: vertex {low} of {len(P)} at ({P[low].x:.4f}, {P[low].y:.4f}, {P[low].z:.4f}), on the inner "
          f"face, {first} {1 - weight:.4f} + {bone} {weight:.4f}; {r * 1000:.0f} mm from {first}'s joint, so it strays "
          f"at most {weight * 2 * r * np.sin(np.radians(30)) * 1000:.2f} mm in a 60 deg head turn")


def export(item):
    slug, module, collection, pieces = ITEMS[item]
    held = {o.name for o in bpy.data.collections[collection].objects if o.type == "MESH"}
    whole = set(ITEMS[PART_OF[item]][3]) if item in PART_OF else set(pieces)
    if held != whole or not set(pieces) <= held:
        raise RuntimeError(f"{module}: the export list and {collection} differ: not exported "
                           f"{sorted(held - whole)}, not in the collection {sorted((whole | set(pieces)) - held)}")
    material = bpy.data.materials.get("AER_Export") or bpy.data.materials.new("AER_Export")
    copies = [prepare(n, material) for n in pieces]
    bpy.context.window.scene = main
    joined = join(copies, f"{BODY}_ARM_{module}_Body")
    joined.data.ls_properties.export_order = 1
    me = joined.data
    if item in SECOND_BONE:
        second_bone(joined, *SECOND_BONE[item])
    me.calc_loop_triangles()
    folded, against_side = ns["_uv_winding"](me, me.uv_layers[0].data, joined.matrix_world)
    print(f"OUT {joined.name}: {folded} exported UV triangles folded within their island, "
          f"{against_side} wound against their side of the body")
    if folded:
        raise RuntimeError(f"{joined.name}: {folded} UV triangles are folded after triangulation")
    if item in SIDED and against_side:
        raise RuntimeError(f"{joined.name}: {against_side} UV triangles are wound against their side")

    scene = bpy.data.scenes.new("Export_" + module)
    main.collection.objects.unlink(joined)
    scene.collection.objects.link(joined)
    scene.collection.objects.link(rig)
    bpy.context.window.scene = scene
    for o in scene.objects:
        o.hide_set(False)
        o.select_set(True)
    bpy.context.view_layer.objects.active = joined
    lp = scene.ls_properties
    lp.game, lp.root_model_name, lp.xflip_on_export, lp.metadata_version = "bg3", f"{BODY}_{module}_Rig", False, 3
    data = ns["check"](joined.name, poses=False)
    print(ns["format_report"](data))
    review = ROOT / "projects" / slug / "review"
    review.mkdir(parents=True, exist_ok=True)
    (review / "export-check.json").write_text(json.dumps(data, indent=2), encoding="utf-8")
    fails = [c for c in data["checks"] if c["status"] == "fail"]
    if fails:
        raise RuntimeError(f"{joined.name}: check_garment FAIL in the export scene: {fails}")
    output = ROOT / "projects" / slug / f"art/mesh/{BODY}.glb"
    output.parent.mkdir(parents=True, exist_ok=True)
    result = bpy.ops.export_scene.gltf(
        filepath=str(output), export_format="GLB", export_materials="NONE", use_selection=True,
        use_active_scene=True, export_tangents=True, export_animations=False, export_vertex_color="NONE")
    assert result == {"FINISHED"}, result
    print(f"OUT exported {joined.name} to {output} ({len(me.vertices)} vertices, "
          f"{sum(len(p.vertices) - 2 for p in me.polygons)} triangles)")
    bpy.context.window.scene = main


for key in ITEMS:
    if ONLY is None and ITEMS[key][2] not in bpy.data.collections:
        print(f"OUT skipped {key}: no {ITEMS[key][2]} collection in this file")
    elif ONLY in (None, key):
        export(key)
