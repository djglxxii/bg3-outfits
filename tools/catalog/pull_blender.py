"""Blender half of pull.py: builds the pulled parts as objects on the HUM_F body and rig, saves the .blend and two
check pictures. Run by pull.py only:

  blender --background --factory-startup --python tools/catalog/pull_blender.py -- <job.json>
"""
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

JOB = json.loads(Path(sys.argv[sys.argv.index("--") + 1]).read_text(encoding="utf-8"))
D = np.load(JOB["npz"])


def make_mesh(name, verts, tris, normals, uvs, rgb):
    # a triangle that repeats a vertex crashes normals_split_custom_set (render_sheet.py, 2026-12-11): give the
    # repeated corner its own copy of the vertex, and remember which vertex it copies for the weights
    tris = np.array(tris, dtype=np.int64)
    verts = np.asarray(verts)
    extra, copy_of = [], []
    for a, b in ((0, 1), (1, 2), (0, 2)):
        for row in np.nonzero(tris[:, a] == tris[:, b])[0]:
            copy_of.append(int(tris[row, b]))
            extra.append(verts[tris[row, b]])
            tris[row, b] = len(verts) + len(extra) - 1
    if extra:
        verts = np.vstack([verts, np.array(extra, dtype=verts.dtype)])
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(verts))
    me.vertices.foreach_set("co", verts.astype(np.float32).ravel())
    me.loops.add(len(tris) * 3)
    me.loops.foreach_set("vertex_index", tris.astype(np.int32).ravel())
    me.polygons.add(len(tris))
    me.polygons.foreach_set("loop_start", (np.arange(len(tris)) * 3).astype(np.int32))
    me.polygons.foreach_set("loop_total", np.full(len(tris), 3, np.int32))
    me.update(calc_edges=True)
    # no me.validate(): it drops triangles and shifts every later corner's UV and normal (render_sheet.py)
    for n, uv in enumerate(uvs):
        layer = me.uv_layers.new(name="UVMap" if n == 0 else f"UVMap.{n:03d}")
        layer.data.foreach_set("uv", uv[:, :2].astype(np.float32).ravel())
    if rgb is not None:
        col = me.color_attributes.new(name="Color", type="BYTE_COLOR", domain="CORNER")
        c = np.ones((len(rgb), 4), np.float32)
        c[:, :rgb.shape[1]] = rgb[:, :4]
        col.data.foreach_set("color", c.ravel())
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    if normals is not None:
        me.normals_split_custom_set(normals.astype(np.float64).tolist())
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob, copy_of


def preview_material(name, tex):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.6
    if tex.get("BM"):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(tex["BM"], check_existing=True)
        nt.links.new(t.outputs["Color"], bsdf.inputs["Base Color"])
    else:
        bsdf.inputs["Base Color"].default_value = (0.75, 0.42, 0.18, 1)
    if tex.get("NM"):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(tex["NM"], check_existing=True)
        t.image.colorspace_settings.name = "Non-Color"
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nt.links.new(t.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def flat(name, rgb):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Roughness"].default_value = 0.7
    return m


bpy.ops.wm.read_factory_settings(use_empty=True)
rig, body, body_info = None, None, None
if JOB.get("body"):
    bpy.ops.import_scene.gltf(filepath=JOB["body"])
    rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    body = max((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: len(o.data.vertices))
    for o in [o for o in bpy.data.objects if o.type == "MESH" and o is not body]:
        if "_LOD" in o.name:
            bpy.data.objects.remove(o, do_unlink=True)      # the body's distance version
        else:
            o.hide_render = True                            # the importer's bone shape
    bpy.ops.object.select_all(action="DESELECT")
    knee = rig.matrix_world @ rig.data.bones["Knee_L"].head_local
    body_info = {"object": body.name, "rig": rig.name, "bones": len(rig.data.bones),
                 "knee_l_x": round(knee.x, 4)}

coll = bpy.data.collections.new("Pulled")
bpy.context.scene.collection.children.link(coll)
objs, results = [], []
for pc in JOB["pieces"]:
    i = pc["i"]

    def arr(k):
        return D[f"o{i}_{k}"] if f"o{i}_{k}" in D else None

    uvs = [D[f"o{i}_uv{n}"] for n in range(pc["uv_sets"])]
    ob, copy_of = make_mesh(pc["object"], arr("positions"), arr("tris"), arr("normals"), uvs, arr("rgb"))
    bpy.context.scene.collection.objects.unlink(ob)
    coll.objects.link(ob)
    n_orig = len(arr("positions"))
    weighted = np.zeros(len(ob.data.vertices), bool)
    used = []
    if arr("w") is not None:
        wv, wb, w = arr("w_vert"), arr("w_bone"), arr("w")
        names = pc["joint_names"]
        copies = {}
        for extra_i, src in enumerate(copy_of):
            copies.setdefault(src, []).append(n_orig + extra_i)
        for b in np.unique(wb):
            vg = ob.vertex_groups.new(name=names[int(b)])
            used.append(names[int(b)])
            sel = wb == b
            for v, x in zip(wv[sel].tolist(), w[sel].tolist()):
                vg.add([v] + copies.get(v, []), x, "REPLACE")
                weighted[[v] + copies.get(v, [])] = True
    missing = []
    if rig is not None:
        mod = ob.modifiers.new("Armature", "ARMATURE")
        mod.object = rig
        ob.parent = rig
        missing = sorted(n for n in used if n not in rig.data.bones)
    ob.data.materials.append(preview_material(pc["object"] + "_preview", pc["textures"]))
    objs.append(ob)
    co = np.array([v.co[:] for v in ob.data.vertices])
    results.append({"triangles": len(ob.data.polygons), "vertices": len(ob.data.vertices),
                    "vertices_added_for_repeated_corners": len(copy_of), "vertex_groups": len(ob.vertex_groups),
                    "uv_layers": len(ob.data.uv_layers), "colour_map": arr("rgb") is not None,
                    "custom_normals": arr("normals") is not None, "missing_bones": missing,
                    "unweighted_vertices": int((~weighted).sum()) if arr("w") is not None else len(weighted),
                    "bbox_min_m": [round(float(x), 4) for x in co.min(0)],
                    "bbox_max_m": [round(float(x), 4) for x in co.max(0)]})

bpy.ops.wm.save_as_mainfile(filepath=JOB["blend"], compress=True)

# ---- check pictures: clay, the pulled parts in orange on a grey body, front and back
sc = bpy.context.scene
for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "BLENDER_WORKBENCH"):
    try:
        sc.render.engine = eng
        break
    except TypeError:
        continue
sc.render.resolution_x, sc.render.resolution_y = 900, 1100
sc.render.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "Standard"
world = bpy.data.worlds.new("w")
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.32, 0.33, 0.35, 1)
bg.inputs["Strength"].default_value = 0.6
sc.world = world
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.type = "ORTHO"
sc.collection.objects.link(cam)
sc.camera = cam
key = bpy.data.objects.new("key", bpy.data.lights.new("key", "AREA"))
key.data.energy, key.data.size = 260, 3.0
sc.collection.objects.link(key)
clay, grey = flat("clay", (0.85, 0.42, 0.12)), flat("grey", (0.55, 0.55, 0.56))
for ob in objs:
    ob.data.materials.clear()
    ob.data.materials.append(clay)
if body is not None:
    keep = list(body.data.materials)
    body.data.materials.clear()
    body.data.materials.append(grey)
P = np.vstack([[(o.matrix_world @ v.co)[:] for v in o.data.vertices] for o in objs])
lo, hi = P.min(0), P.max(0)
centre = Vector(((lo + hi) / 2).tolist())
span = max(float(hi[0] - lo[0]) * 1100 / 900, float(hi[2] - lo[2]), 0.12) * 1.5
cam.data.ortho_scale = span


def aim(o, target, frm):
    o.location = frm
    o.rotation_euler = (Vector(target) - Vector(frm)).to_track_quat("-Z", "Y").to_euler()


for tag, d in (("front", Vector((0, 1, 0))), ("back", Vector((0, -1, 0)))):     # she faces +y
    aim(cam, centre, centre + d * 6)
    aim(key, centre, centre + d * 4 + Vector((1.5, 0, 2.5)))
    sc.render.filepath = JOB["png"].replace(".png", f"_{tag}.png")
    bpy.ops.render.render(write_still=True)

Path(JOB["result"]).write_text(json.dumps({"pieces": results, "body": body_info}, indent=1), encoding="utf-8")
