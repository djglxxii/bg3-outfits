"""Gladiatrix Outfit: export the Costume's mesh and a flat-colour texture set (first game test, 2026-12-10).

The user, 2026-12-10: "how about we move on and just see how this looks in game". The Costume so far is the mini skirt
(GX_Mini, made in MD) and the drapes cut from Larian's Nightsong (GX_DrapesNS). One GLB: `Body` (the mini, skinned),
`Drapes` (game cloth, its COLOR_0 from tools/cloth_gladiatrix_drapes.py) and `Drapes_Proxy` last (test build 2: the user,
"they should fall naturally"). No real UVs or painted textures yet: each face laid in the
flat-colour block of its dye channel (ivory Cloth_Primary for the mini, sky blue Cloth_Secondary for the drapes).
The shader is one-sided (CHAR_BASE_AlphaTest): the mini has real thickness, and the drapes are Larian's two one-sided
layers, which pass through each other in 174 places that one-sided drawing never shows.

  blender.cmd --background reference/game/workbench/gladiatrix.blend --python-exit-code 1 --python tools/export_gladiatrix.py
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
from texlib import CONES, lin, cone_weight, write_png  # noqa: E402

SIZE = 512
SLUG = "gladiatrix-costume"
PIECES = ["GX_Mini", "GX_DrapesNS", "GX_DrapesNS_Proxy", "GX_HipPlates"]
# flat-colour blocks along the bottom strip: (dye channel, tone, sRGB target, metal, roughness) [pack: front.png]
BLOCKS = [("Cloth_Primary", .70, (.93, .88, .80), 0, .80),        # the mini's ivory
          ("Cloth_Secondary", .55, (.52, .65, .80), 0, .55),      # the drapes' sky blue (satin)
          ("Metal_Primary", .60, (.83, .64, .24), 1, .40)]        # the hip plates' gold (Mulhorandi's gold)
BLOCK_OF = {"GX_Mini": 0, "GX_DrapesNS": 1, "GX_DrapesNS_Proxy": 1, "GX_HipPlates": 2}
BW = 1 / 3                     # each block a third of the width
CLOTH = {"Drapes": {"AtmosphericWindEnabled": False, "AnimDriveSpringForce": 30, "StiffnessFrequency": 300,
                    "Damping": [.015] * 3}}  # Skirbie's Nightsong Dress skirt (Queen's Garments), the same drapes, swings in game
MASKS = ["Underwear_Panties", "Underwear_Panties_Tail", "Private_Parts", "ModestyLeaf"]

scene = bpy.context.scene
rig = bpy.data.objects["Armature"]
rig.data.pose_position = "REST"
project = ROOT / "projects" / SLUG
module = json.loads((project / "outfit.json").read_text(encoding="utf-8"))["module"]


def copy_of(name, keep_paint=False):
    o = bpy.data.objects[name]
    c = o.copy()
    c.data = o.data.copy()
    scene.collection.objects.link(c)
    c.hide_set(False); c.hide_viewport = False
    bm = bmesh.new(); bm.from_mesh(c.data)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.to_mesh(c.data); bm.free()
    mat = bpy.data.materials.get("GX_Export") or bpy.data.materials.new("GX_Export")
    c.data.materials.clear(); c.data.materials.append(mat)
    for p in c.data.polygons:
        p.material_index = 0
    # each face into its block, by its place in the piece: a real UV area everywhere, so tangents exist
    P = np.array([tuple(v.co) for v in c.data.vertices])
    a, b = P[:, 0] + .37 * P[:, 1], P[:, 2] + .41 * P[:, 1]
    fu, fv = (a - a.min()) / max(np.ptp(a), 1e-6), (b - b.min()) / max(np.ptp(b), 1e-6)
    while len(c.data.uv_layers):
        c.data.uv_layers.remove(c.data.uv_layers[0])
    uv = c.data.uv_layers.new(name="UVMap")
    u0 = .02 + BW * BLOCK_OF[name]
    for p in c.data.polygons:
        for li, vi in zip(p.loop_indices, p.vertices):
            uv.data[li].uv = (u0 + (BW - .04) * (.05 + .9 * fu[vi]), .03 + .90 * (.05 + .9 * fv[vi]))
    while not keep_paint and len(c.data.color_attributes):
        c.data.color_attributes.remove(c.data.color_attributes[0])
    for m in c.modifiers:
        if m.type == "ARMATURE":
            m.object = rig
    return c


# SKINNED (default since 2026-12-10, the user: "just take it verbatim ... use the existing one as it stands for now"):
# Larian's side drapes exactly as they hang, skinned as Larian ships them (as cloth they would lie up to 72 mm inside the
# leg colliders). "cloth" in the arguments ships the earlier swinging version (1.0.0.1).
CLOTH_ON = "cloth" in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
built = [(copy_of("GX_Mini"), "Body"), (copy_of("GX_DrapesNS", CLOTH_ON), "Drapes"), (copy_of("GX_HipPlates"), "HipPlates")]
if CLOTH_ON:
    built.append((copy_of("GX_DrapesNS_Proxy", True), "Drapes_Proxy"))
tris = 0
for order, (o, ending) in enumerate(built, 1):
    o.name = o.data.name = f"HUM_F_ARM_{module}_{ending}"
    lp = o.data.ls_properties
    lp.rigid, lp.lod, lp.lod_distance, lp.export_order = False, 0, 0.0, order
    lp.cloth = CLOTH_ON and ending.startswith("Drapes")
    lp.cloth_physics = ending == "Drapes_Proxy"
    if ending != "Drapes_Proxy":
        tris += sum(len(p.vertices) - 2 for p in o.data.polygons)
body_mesh = built[0][0]
ex = bpy.data.scenes.new("Export_" + module)
for o, _ in built:
    scene.collection.objects.unlink(o)
    ex.collection.objects.link(o)
ex.collection.objects.link(rig)
bpy.context.window.scene = ex
for o in ex.objects:
    o.hide_set(False); o.select_set(True)
bpy.context.view_layer.objects.active = body_mesh
lps = ex.ls_properties
lps.game, lps.root_model_name, lps.xflip_on_export, lps.metadata_version = "bg3", f"HUM_F_{module}_Rig", False, 3
out = project / "art/mesh/HUM_F.glb"
out.parent.mkdir(parents=True, exist_ok=True)
assert bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", export_materials="NONE", use_selection=True,
                                 use_active_scene=True, export_tangents=True, export_animations=False,
                                 export_vertex_color="ACTIVE") == {"FINISHED"}
print(f"OUT {out.relative_to(ROOT)}: {tris} drawn triangles;", [(e, len(o.data.vertices), len(o.data.color_attributes)) for o, e in built], flush=True)
for f in ("cloth.json", "cloth_collider.json"):
    if not CLOTH_ON and (project / "art" / f).exists():
        (project / "art" / f).unlink()
if CLOTH_ON:
  (project / "art/cloth.json").write_text(json.dumps({"comment": "The drapes are cloth (the user, 2026-12-10: 'they should fall naturally'): the Mulhorandi wrap's drive (graded proxy, spring 25), the area's wind on.", "meshes": CLOTH}, indent=2) + "\n", encoding="utf-8")
  src = json.loads((ROOT / "projects/sock-hop-dress/art/cloth_collider.json").read_text(encoding="utf-8"))
  src["comment"] = "The Sock Hop dress's fitted arms and hands (passed in game), so the swinging hands push the drapes aside"
  (project / "art/cloth_collider.json").write_text(json.dumps(src, indent=1) + "\n", encoding="utf-8")

# --- textures -------------------------------------------------------------------------------------------------------------
tex = project / "art/textures"
tex.mkdir(parents=True, exist_ok=True)
bm_, nm, pm, msk = (np.zeros((SIZE, SIZE, 4), np.float32) for _ in range(4))
nm[:] = (0, .5, 1, .5)
yy, xx = np.mgrid[0:SIZE, 0:SIZE] / SIZE
colors = {}
for i, (dye, tone, target, metal, rough) in enumerate(BLOCKS):
    sel = (xx >= BW * i) & (xx < BW * (i + 1)) if i < len(BLOCKS) - 1 else (xx >= BW * i)
    bm_[sel] = (tone, tone, tone, 1)
    pm[sel] = (metal, rough, 1, 1)
    msk[sel] = (*CONES[dye], 1)
    colors[dye] = [round(float(c), 4) for c in np.clip(lin(np.array(target)) / (lin(tone) * cone_weight(CONES[dye])), 0, 1)]
bm_[2:40, SIZE - 42:SIZE - 4, 3] = 0                                # clear texels, as an alpha-tested shader needs
for n, arr in (("BM", bm_), ("NM", nm), ("PM", pm), ("MSK", msk)):
    write_png(tex / (n + ".png"), arr)
data = {"shader": "CHAR_BASE_AlphaTest", "normal_encoding": "bg3-ag", "mask_slots": MASKS, "colors": colors}
(project / "art/material.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
print("OUT textures and material.json written", flush=True)
