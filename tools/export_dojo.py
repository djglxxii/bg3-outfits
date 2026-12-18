"""Dojo Outfit, stage 7: the Dojo Dress (projects/dojo-clothes) as a skinned GLB for HUM_F. A fork of the Kunoichi
clothes' export (tools/export_kunoichi.py), whose skirt is cloth the same way:

- Body: DJ_Dress (the bodice and collar bands, thickened) and DJ_Obi.
- Skirt: DJ_Panels, the front and back panels below the obi, flagged Cloth, COLOR_0 red from DJ_ClothFree (0 held, 1
  free; tools/create_dojo_panels.py), drawn both sides (material.json two_sided_suffix "_Skirt": the panels are one
  layer with a rolled hem).
- Skirt_Proxy: DJ_Panels_Proxy, graded red, Cloth and ClothPhysics, last in the GLB (references/cloth.md §5).
- cloth.json the build sheet v5's drive (open point 13, item A): the Kunoichi skirt's, with the area's wind; the
  arm and hand colliders the Sock Hop dress's. No distance versions (a cloth item).

--project=<slug> --drive=felt writes the same meshes to a test project with the Sock Hop felt set (item B of the A/B).

  blender.cmd --background reference/game/workbench/dojo.blend --python-exit-code 1 --python tools/export_dojo.py
      -- [--project=<slug>] [--drive=close|felt]
"""
import json
import sys
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import exportlib as xl  # noqa: E402
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
BODY = "HUM_F"
MAT = "DJ_Export"
P_ = ROOT / "projects" / OPT.get("project", "dojo-clothes")
DRIVES = {
    # build sheet v5, item A: the Kunoichi skirt's and the Mulhorandi wrap's, passed in game
    "close": {"AnimDriveSpringForce": 25, "StiffnessFrequency": 200, "Damping": [.02] * 3, "AtmosphericWindEnabled": True},
    # item B: the Sock Hop felt skirt's set (passed in game), with the area's wind
    "felt": {"AnimDriveSpringForce": 100, "AnimDriveDampingForce": 500, "StiffnessFrequency": 200, "Damping": [.10] * 3,
             "AtmosphericWindEnabled": True},
}
DRIVE = OPT.get("drive", "close")
BODY_PIECES = ["DJ_Dress", "DJ_Obi"]


def out(*a):
    print("OUT", *a, flush=True)


def cloth_paint(o, attr):
    me = o.data
    val = np.empty(len(me.vertices), np.float32)
    me.attributes[attr].data.foreach_get("value", val)
    corner = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", corner)
    cols = np.zeros((len(me.loops), 4), np.float32)
    cols[:, 0], cols[:, 3] = val[corner], 1.0
    for ca_ in list(me.color_attributes):
        me.color_attributes.remove(ca_)
    ca = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
    ca.data.foreach_set("color", cols.ravel())
    me.color_attributes.active_color = ca
    me.color_attributes.render_color_index = me.color_attributes.find(ca.name)
    return val


module = json.loads((P_ / "outfit.json").read_text(encoding="utf-8"))["module"]
main = bpy.context.window.scene
rig = bpy.data.objects["Armature"]
mat = bpy.data.materials.get(MAT) or bpy.data.materials.new(MAT)
named = lambda s: f"{BODY}_ARM_{module}_{s}"        # noqa: E731
body = xl.build(named("Body"), BODY_PIECES, mat, rig)
bpy.context.window.scene = main
skirt = xl.build(named("Skirt"), ["DJ_Panels"], mat, rig)
bpy.context.window.scene = main
free = cloth_paint(skirt, "DJ_ClothFree")
assert np.all((free == 0) | (free == 1)), "the drawn cloth's DJ_ClothFree must be 0 or 1"
px_ = bpy.data.objects["DJ_Panels_Proxy"]           # the proxy is never drawn: unwrapped without seams, for the checks
if not px_.data.uv_layers:
    px_.data.uv_layers.new(name="UVMap")
    for o_ in bpy.context.view_layer.objects:
        o_.select_set(False)
    px_.hide_set(False)
    px_.select_set(True)
    bpy.context.view_layer.objects.active = px_
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.mark_seam(clear=True)
    # no seams: each panel one island, so no vertex is split and every particle stays joined to its neighbours
    bpy.ops.uv.unwrap(method="ANGLE_BASED", margin=0.01)
    bpy.ops.object.mode_set(mode="OBJECT")
    px_.select_set(False)
proxy = xl.join([xl.prepare("DJ_Panels_Proxy", mat)], named("Skirt_Proxy"), rig)
proxy.hide_set(False)
proxy.hide_render = False
grade = cloth_paint(proxy, "DJ_ClothFree")
out(f"Skirt: {int(free.sum())} of {len(free)} vertices free; Skirt_Proxy: {len(grade)} particles, {int((grade >= 1).sum())} free, "
    f"{int(((grade > 0) & (grade < 1)).sum())} graded")
built = [(body, False, False), (skirt, True, False), (proxy, True, True)]
for order, (o, cloth, physics) in enumerate(built, 1):
    lp = o.data.ls_properties
    lp.rigid, lp.lod, lp.lod_distance, lp.export_order, lp.cloth = False, 0, 0.0, order, cloth
    lp.cloth_physics = physics
# crossings at rest, reported (the stage 8 counts: the dress's own 35 at the centre-front waist under the obi; the
# panels' hem tube round the edge it wraps, by design; dress x panels 15 at the waist seam under the obi)
own, pairs = ml.crossings({o.name: ml.world_mesh(o, True) for o, _, _ in built[:2]})
out("crossing triangle pairs at rest: own", own, "between", {" x ".join(k): v for k, v in pairs.items()})
ns = xl.checks()
ex = bpy.data.scenes.new("Export_" + module)
for o, _, _ in built:
    for c in list(o.users_collection):
        c.objects.unlink(o)
    ex.collection.objects.link(o)
ex.collection.objects.link(rig)
bpy.context.window.scene = ex
for o in ex.objects:
    o.hide_set(False)
    o.select_set(True)
bpy.context.view_layer.objects.active = body
lp = ex.ls_properties
lp.game, lp.root_model_name, lp.xflip_on_export, lp.metadata_version = "bg3", f"{BODY}_{module}_Rig", False, 3
(P_ / "review").mkdir(exist_ok=True)
for o, cloth, physics in built:
    data = ns["check"](o.name, poses=False, cloth=cloth)
    print("\n".join("OUT " + line for line in ns["format_report"](data).splitlines()))
    fn = "export-check.json" if not cloth else ("export-check-proxy.json" if physics else "export-check-skirt.json")
    (P_ / "review" / fn).write_text(json.dumps(data, indent=2), encoding="utf-8")
    for c in data["checks"]:
        if c["status"] == "fail" and c["check"] == "no self-intersecting faces":
            c["status"], c["detail"] = "warn", c["detail"] + "; by design: counted above (waist under the obi, hem tube)"
    fails = [c for c in data["checks"] if c["status"] == "fail"]
    if fails:
        raise RuntimeError(f"{o.name}: check_garment FAIL: {fails}")
glb = P_ / f"art/mesh/{BODY}.glb"
glb.parent.mkdir(parents=True, exist_ok=True)
assert bpy.ops.export_scene.gltf(filepath=str(glb), export_format="GLB", export_materials="NONE", use_selection=True,
                                 use_active_scene=True, export_tangents=True, export_animations=False,
                                 export_vertex_color="ACTIVE") == {"FINISHED"}
blob = glb.read_bytes()
g = json.loads(blob[20:20 + int.from_bytes(blob[12:16], "little")])
for m in g["meshes"]:
    pr = m["primitives"][0]
    nv = g["accessors"][pr["attributes"]["POSITION"]]["count"]
    colour = "COLOR_0" in pr["attributes"]
    out(glb.name, m["name"], nv, "vertices,", g["accessors"][pr["indices"]]["count"] // 3, "triangles, COLOR_0", colour)
    assert nv <= xl.LIMIT and colour == ("_Skirt" in m["name"]), m["name"]
assert g["meshes"][-1]["name"].endswith("Proxy"), [m["name"] for m in g["meshes"]]
(P_ / "art/cloth.json").write_text(json.dumps({"comment": f"Build sheet v5, drive '{DRIVE}' (tools/export_dojo.py)",
                                               "meshes": {"Skirt": DRIVES[DRIVE]}}, indent=2) + "\n", encoding="utf-8")
col = json.loads((ROOT / "projects/sock-hop-dress/art/cloth_collider.json").read_text(encoding="utf-8"))
col["comment"] = "The Sock Hop dress's fitted arms and hands, as the Kunoichi and Mulhorandi skirts used"
(P_ / "art/cloth_collider.json").write_text(json.dumps(col, indent=1) + "\n", encoding="utf-8")
(P_ / "art/lods.json").unlink(missing_ok=True)
out("exported", glb, "drive", DRIVE)
