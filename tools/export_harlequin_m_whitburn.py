"""Harlequin Outfit, Body Type 2 (HUM_M), build 1.0.0.48: export the Harlequin Costume's Body Type 2 visual, the Whitburn
frock coat (tools/create_harlequin_m_whitburn.py, cloth by tools/cloth_harlequin_m_whitburn.py) over the trousers, to
projects/harlequin-motley/art/mesh/HUM_M.glb. The workbench is never saved.

exportlib.export_item ships no cloth (it clears the flag and strips COLOR_0 from all but a skin mesh), so this is its
route by hand, as tools/export_gladiatrix.py does for the Gladiatrix drapes (references/cloth.md):
  1 Body           HQM_WBCoat (sleeves, lapels, yoke, flaps, cuffs, the waistcoat, shirt front, belt), HQM_WBCollar,
                   HQM_WBJabot: skinned
  2 Pants          the trousers, waistband, belt and buckle of 1.0.0.47, unchanged: skinned
  3 CoatSkirt      HQM_WBShell, the coat's skirts with lining and bindings: flagged Cloth, COLOR_0 red 0 (skinned) or
                   1 (simulated)
  4 CoatSkirt_Proxy HQM_WBShell_Proxy, never drawn: Cloth and ClothPhysics, graded red, last in the file
Each under the 16-bit vertex limit (exportlib.LIMIT), checked in the GLB. No distance versions on this body: the builder
refuses LODs on a visual with cloth (lods.json leaves HUM_M out). art/cloth.json names "CoatSkirt".

  blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/export_harlequin_m_whitburn.py
"""
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import exportlib as xl  # noqa: E402
import meshlib as ml  # noqa: E402

BODY = "HUM_M"
PROJECT = ROOT / "projects/harlequin-motley"
MESHES = [("Body", ["HQM_WBCoat", "HQM_WBCollar", "HQM_WBJabot"]),
          ("Pants", ["HQM_Trousers", "HQM_Waistband", "HQM_Belt", "HQM_Buckle"]),
          ("CoatSkirt", ["HQM_WBShell"])]
PROXY_SRC = "HQM_WBShell_Proxy"
module = json.loads((PROJECT / "outfit.json").read_text(encoding="utf-8"))["module"]
named = lambda s: f"{BODY}_ARM_{module}_{s}"          # noqa: E731
main = bpy.context.window.scene
rig = bpy.data.objects["Armature"]
rig.data.pose_position = "REST"
material = bpy.data.materials.get("HQM_Export") or bpy.data.materials.new("HQM_Export")
held = {o.name for c in ("HQM_Top", "HQM_Neck", "HQM_Suit") for o in bpy.data.collections[c].objects if o.type == "MESH"}
listed = {n for _, p in MESHES for n in p} | {PROXY_SRC}
assert held == listed, f"export list and collections differ: {sorted(held ^ listed)}"


def red_of(o):
    me = o.data
    ca = me.color_attributes["Col"]
    c = np.zeros(len(me.loops) * 4, np.float32)
    ca.data.foreach_get("color", c)
    vi = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", vi)
    red = np.zeros(len(me.vertices), np.float32)
    red[vi] = c.reshape(-1, 4)[:, 0]
    return red


def paint_from(dst, src):
    """dst's COLOR_0 red from src's, by position (the copy is src's own vertices, n-gons split)."""
    P = [src.matrix_world @ v.co for v in src.data.vertices]
    kd = KDTree(len(P))
    for i, p in enumerate(P):
        kd.insert(p, i)
    kd.balance()
    red = red_of(src)
    me = dst.data
    near = [kd.find(dst.matrix_world @ v.co) for v in me.vertices]
    worst = max(d for _, _, d in near)
    assert worst < 1e-6, f"{dst.name}: a vertex {worst * 1000:.3f} mm from its source"
    vr = np.array([red[i] for _, i, _ in near], np.float32)
    vi = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", vi)
    cols = np.zeros((len(me.loops), 4), np.float32)
    cols[:, 0], cols[:, 3] = vr[vi], 1
    for a in list(me.color_attributes):
        me.color_attributes.remove(a)
    ca = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
    ca.data.foreach_set("color", cols.ravel())
    me.color_attributes.active_color = ca
    me.color_attributes.render_color_index = me.color_attributes.find(ca.name)
    return int((vr > 0.5).sum())


joined = []
for suffix, pieces in MESHES:
    joined.append(xl.build(named(suffix), pieces, material, rig))
    bpy.context.window.scene = main
skirt = joined[2]
red_n = paint_from(skirt, bpy.data.objects["HQM_WBShell"])
# the proxy: a plain copy (exportlib.prepare would strip its paint), one UV map, one material
src = bpy.data.objects[PROXY_SRC]
px = src.copy()
px.data = src.data.copy()
main.collection.objects.link(px)
px.name = px.data.name = named("CoatSkirt_Proxy")
keep = px.data.uv_layers.active
for layer in [l for l in px.data.uv_layers if l != keep]:
    px.data.uv_layers.remove(layer)
keep.name = "UVMap"
px.data.materials.clear()
px.data.materials.append(material)
for m in px.modifiers:
    if m.type == "ARMATURE":
        m.object = rig
if px.parent != rig:
    px.parent = rig
joined.append(px)
for order, mesh in enumerate(joined, 1):
    lp = mesh.data.ls_properties
    lp.rigid, lp.lod, lp.lod_distance, lp.export_order = False, 0, 0.0, order
    lp.cloth = mesh in (skirt, px)
    lp.cloth_physics = mesh is px
    if mesh not in (skirt, px):
        for a in list(mesh.data.color_attributes):
            mesh.data.color_attributes.remove(a)
own, pairs = ml.crossings({m.name: ml.world_mesh(m, True) for m in joined[:3]})
print("OUT crossing triangle pairs at rest (drawn meshes): own", own, "between", {" x ".join(sorted(k)): v for k, v in pairs.items()})
ns = xl.checks()
review = PROJECT / "review"
checks = {}
for mesh, (suffix, _) in zip(joined[:3], MESHES):
    data = ns["check"](mesh.name, poses=False)
    (review / f"export-check{'' if suffix == 'Body' else '-' + suffix.lower()}-{BODY}.json").write_text(
        json.dumps(data, indent=2), encoding="utf-8")
    checks[suffix] = {c["check"]: (c["status"], c.get("detail", "")[:160]) for c in data["checks"] if c["status"] != "pass"}
print("OUT checks (not passing):", json.dumps(checks, indent=1))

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
lps = scene.ls_properties
lps.game, lps.root_model_name, lps.xflip_on_export, lps.metadata_version = "bg3", f"{BODY}_{module}_Rig", False, 3
out = PROJECT / f"art/mesh/{BODY}.glb"
assert bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", export_materials="NONE", use_selection=True,
                                 use_active_scene=True, export_tangents=True, export_animations=False,
                                 export_vertex_color="ACTIVE") == {"FINISHED"}
blob = out.read_bytes()
gltf = json.loads(blob[20:20 + int.from_bytes(blob[12:16], "little")])
counts = {}
for m in gltf["meshes"]:
    prim = m["primitives"][0]
    n = gltf["accessors"][prim["attributes"]["POSITION"]]["count"]
    tris = gltf["accessors"][prim["indices"]]["count"] // 3
    colour = "COLOR_0" in prim["attributes"]
    counts[m["name"]] = dict(vertices=n, triangles=tris, COLOR_0=colour)
    if n > xl.LIMIT:
        out.unlink()
        raise SystemExit(f"{m['name']}: {n} vertices, over the 16-bit limit")
    if colour != ("CoatSkirt" in m["name"]):
        out.unlink()
        raise SystemExit(f"{m['name']}: COLOR_0 must be on the cloth meshes only")
drawn = sum(v["triangles"] for k, v in counts.items() if not k.endswith("_Proxy"))
rep = dict(meshes=counts, drawn_triangles=drawn, skirt_simulated_vertices=red_n, crossings_own=own,
           crossings_between={" x ".join(sorted(k)): v for k, v in pairs.items()}, checks_not_passing=checks)
(ROOT / "reference/game/harlequin-bt2/whitburn-coat/export-1048.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
print("OUT", json.dumps(counts), "drawn triangles", drawn)
print("OUT exported", out)
