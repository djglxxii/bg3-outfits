"""Mulhorandi Priestess Outfit: export the six items' meshes and a flat-colour texture set each (first game build).

Pieces come from the four ignored workbench scenes the stage 3 scripts save (cloth, jewels, crown, sandals). Each item
is one GLB: `Body` (every skinned piece of the item, joined), then for the cloth items `Skirt` and its `Skirt_Proxy`
last, and for the sandals `Skin` (the lifted feet, on the body's own material). No real UVs or textures yet: every face is
laid in the flat-colour block of its material, the skirt on its own strip with the see-through the user picked (0.75).

  blender.cmd --background reference/game/bodies/HUM_F/HUM_F_reference.blend --python-exit-code 1
      --python tools/export_mulhorandi.py --
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
from mulhorandi_lib import *  # noqa: E402,F401,F403

WB = ROOT / "reference/game/workbench"
SOURCES = {"mulhorandi-priestess.blend": ["MP_Belt", "MP_Brief", "MP_Bandeau", "MP_Skirt", "MP_Skirt_Proxy"],
           "mulhorandi-priestess-jewels.blend": ["MP_Collar", "MP_ArmRings_L", "MP_ArmRings_R", "MP_Cuff_L", "MP_Cuff_R"],
           "mulhorandi-priestess-crown.blend": ["MP_Crown"],
           "mulhorandi-priestess-sandals.blend": ["MP_Sandal_L", "MP_Sandal_R", "MP_Foot"]}
SIZE = 512
# flat-colour blocks along the strip under v .27: (dye channel, tone, sRGB target, metal, roughness)
BLOCKS = [("Metal_Primary", .60, (.83, .64, .24), 1, .40),          # gold
          ("Metal_Secondary", .50, (.50, .36, .16), 1, .50),        # the belt's bronze
          ("Cloth_Secondary", .55, (.05, .42, .42), 0, .55),        # the plates' and the brief's teal
          ("Custom_1", .60, (.10, .62, .58), 0, .35),               # turquoise inlay
          ("Custom_2", .50, (.62, .20, .08), 0, .35)]               # carnelian inlay
SKIRT = ("Cloth_Primary", .62, (.80, .70, .40), .75)                # the linen, and its see-through [the user's band 4]
LOWER = ["Underwear_Panties", "Underwear_Panties_Tail", "Private_Parts", "ModestyLeaf"]
UPPER = ["Underwear_Bra", "Nipple Covers"]
CLOTH = ["MP_Belt", "MP_Brief", "MP_Bandeau"]
JEWELS = ["MP_Collar", "MP_ArmRings_L", "MP_ArmRings_R", "MP_Cuff_L", "MP_Cuff_R"]
ITEMS = {  # slug: (Body pieces, skirt?, masks, extra material.json)
    "mulhorandi-regalia": (CLOTH + JEWELS + ["MP_Crown"], True, LOWER + UPPER, {}),
    "mulhorandi-wrap": (CLOTH, True, LOWER + UPPER, {}),
    "mulhorandi-jewels": (JEWELS, False, [], {}),
    "mulhorandi-crown": (["MP_Crown"], False, [], {}),
    "mulhorandi-crown-jewels": (JEWELS + ["MP_Crown"], False, [], {}),
    "mulhorandi-sandals": (["MP_Sandal_L", "MP_Sandal_R"], False, ["feet"], {"skin_suffix": "_Skin"}),
}
CLOTH_PARAMS = {"AnimDriveSpringForce": 25, "StiffnessFrequency": 200, "Damping": [.02] * 3}       # test C's, which passed in game (Pillar's [read])

# --- the pieces, bound to this scene's rig ----------------------------------------------------------------------------
PIECE = {}
for blend, names in SOURCES.items():
    before = set(bpy.data.objects)
    with bpy.data.libraries.load(str(WB / blend)) as (src, dst):
        dst.objects = [n for n in names if n in src.objects]
    missing = set(names) - {o.name.split(".")[0] for o in dst.objects}
    if missing:
        sys.exit(f"{blend} lacks {sorted(missing)}: run its stage 3 script with --save")
    for o in dst.objects:
        scene.collection.objects.link(o)
        o.parent = rig
        o.matrix_parent_inverse = rig.matrix_world.inverted()
        for m in o.modifiers:
            if m.type == "ARMATURE":
                m.object = rig
        PIECE[o.name.split(".")[0]] = o
    for o in set(bpy.data.objects) - before - set(dst.objects):
        bpy.data.objects.remove(o)


def block_of(o):
    """The flat-colour block of each face of a piece."""
    n = len(o.data.polygons)
    base = o.name.split(".")[0]
    if base == "MP_Belt":
        return np.full(n, 1)
    if base == "MP_Brief":
        return np.full(n, 2)
    if base == "MP_Bandeau":
        return np.array([2 if max(p.vertices) < o["clasp_from"] else 0 for p in o.data.polygons])
    if base == "MP_Collar":
        reg = np.zeros(n, np.int32)
        o.data.attributes["MP_Region"].data.foreach_get("value", reg)
        return np.select([np.isin(reg, (3, 4, 7)), reg == 5], [3, 4], 0)
    return np.zeros(n, np.int32)


def flat_uv(o):
    """Each face into its block, by its place in the piece: a real UV area everywhere, so tangents exist."""
    P = np.array([tuple(v.co) for v in o.data.vertices])
    a, b = P[:, 0] + .37 * P[:, 1], P[:, 2] + .41 * P[:, 1]
    fu, fv = (a - a.min()) / max(np.ptp(a), 1e-6), (b - b.min()) / max(np.ptp(b), 1e-6)
    blocks = block_of(o)
    while len(o.data.uv_layers):
        o.data.uv_layers.remove(o.data.uv_layers[0])
    uv = o.data.uv_layers.new(name="UVMap")
    for p in o.data.polygons:
        u0 = .02 + .15 * blocks[p.index]
        for li, vi in zip(p.loop_indices, p.vertices):
            uv.data[li].uv = (u0 + .14 * (.1 + .8 * fu[vi]), .03 + .21 * (.1 + .8 * fv[vi]))


def textures(slug, skirt, masks, extra):
    from texlib import CONES, lin, cone_weight, write_png
    tex = ROOT / "projects" / slug / "art/textures"
    tex.mkdir(parents=True, exist_ok=True)
    bm_, nm, pm, msk = (np.zeros((SIZE, SIZE, 4), np.float32) for _ in range(4))
    nm[:] = (0, .5, 1, .5)
    yy, xx = np.mgrid[0:SIZE, 0:SIZE] / SIZE
    dye, tone, target, alpha = SKIRT
    bm_[:], pm[:], msk[:] = (tone, tone, tone, 1), (0, .85, 1, 1), (*CONES[dye], 1)
    if skirt:
        bm_[..., 3] = np.where(yy > .285, alpha, 1)
    colors = {}

    def solve(dye, tone, target):
        colors[dye] = [round(float(c), 4) for c in np.clip(lin(np.array(target)) / (lin(tone) * cone_weight(CONES[dye])), 0, 1)]
    if skirt:
        solve(dye, tone, target)
    for i, (dye, tone, target, metal, rough) in enumerate(BLOCKS):
        sel = (yy < .27) & (xx >= .02 + .15 * i) & (xx < .02 + .15 * i + .14)
        bm_[sel, :3], pm[sel], msk[sel, :3] = tone, (metal, rough, 1, 1), CONES[dye]
        solve(dye, tone, target)
    bm_[2:40, SIZE - 42:SIZE - 4, 3] = 0                          # clear texels, as an alpha-tested shader needs
    for n, a in (("BM", bm_), ("NM", nm), ("PM", pm), ("MSK", msk)):
        write_png(tex / (n + ".png"), a)
    data = {"shader": "CHAR_BASE_AlphaTest_2S_Dither" if skirt else "CHAR_BASE_AlphaTest_2S", "normal_encoding": "bg3-ag", "mask_slots": masks, "colors": colors, **extra}
    (ROOT / "projects" / slug / "art/material.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def export(slug, pieces, skirt, masks, extra):
    project = ROOT / "projects" / slug
    module = json.loads((project / "outfit.json").read_text(encoding="utf-8"))["module"]
    mat = bpy.data.materials.get("MP_Export") or bpy.data.materials.new("MP_Export")
    main = bpy.context.window.scene

    def copy_of(name, uv=True):
        o = PIECE[name]
        c = o.copy()
        c.data = o.data.copy()
        scene.collection.objects.link(c)
        bm = bmesh.new()
        bm.from_mesh(c.data)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])   # tangents need tris or quads (cord end caps)
        bm.to_mesh(c.data)
        bm.free()
        c.data.materials.clear()
        c.data.materials.append(mat)
        for p in c.data.polygons:
            p.material_index = 0
        if uv:                                                    # the piece's own UVs (stage 5); only the colour attributes go
            layer = c.data.uv_layers["UVMap"].data                # an edge face laid as a line has no UV area and so no tangent; Divine then would not read the GR2 back. A sliver of area each.
            fixed = 0
            for p in c.data.polygons:
                pts = [layer[li].uv.copy() for li in p.loop_indices]
                area = abs(sum(pts[i].x * pts[(i + 1) % len(pts)].y - pts[(i + 1) % len(pts)].x * pts[i].y for i in range(len(pts)))) / 2
                if area < 3e-7:
                    fixed += 1
                    for j, li in enumerate(p.loop_indices):
                        a_ = 2 * math.pi * j / len(pts)
                        layer[li].uv = (pts[j].x + 6e-4 * math.cos(a_), pts[j].y + 6e-4 * math.sin(a_))
            if fixed:
                print(f"OUT {name}: {fixed} faces without UV area given a sliver")
            while len(c.data.color_attributes):
                c.data.color_attributes.remove(c.data.color_attributes[0])
        return c
    copies = [copy_of(n) for n in pieces]
    for o in bpy.context.view_layer.objects:
        o.select_set(o in copies)
    bpy.context.view_layer.objects.active = copies[0]
    if len(copies) > 1:
        bpy.ops.object.join()
    body_mesh = bpy.context.view_layer.objects.active
    groups = {g.name for g in body_mesh.vertex_groups if any(g.index in [x.group for x in v.groups] for v in body_mesh.data.vertices[:1])}
    used = {body_mesh.vertex_groups[x.group].name for v in body_mesh.data.vertices for x in v.groups if x.weight > 0}
    if len(used) == 1:                                            # a mesh on one bone loses its weights in Divine: a trace of a second on one vertex
        second = "Neck_M" if "Neck_M" in GI else "Chest_M"
        vg = body_mesh.vertex_groups.get(second) or body_mesh.vertex_groups.new(name=second)
        vg.add([0], 2 / 255, "REPLACE")
        body_mesh.vertex_groups[next(iter(used))].add([0], 253 / 255, "REPLACE")
        print(f"OUT {slug}: one bone ({next(iter(used))}); vertex 0 takes 2/255 of {second}")
    built = [(body_mesh, "Body")]
    if skirt:
        built += [(copy_of("MP_Skirt", uv=False), "Skirt"), (copy_of("MP_Skirt_Proxy", uv=False), "Skirt_Proxy")]
    if slug == "mulhorandi-sandals":
        built.insert(1, (copy_of("MP_Foot", uv=False), "Skin"))
    for order, (o, ending) in enumerate(built, 1):
        o.name = o.data.name = f"HUM_F_ARM_{module}_{ending}"
        lp = o.data.ls_properties
        lp.rigid, lp.lod, lp.lod_distance, lp.export_order = False, 0, 0.0, order
        lp.cloth = ending.startswith("Skirt")
        lp.cloth_physics = ending == "Skirt_Proxy"
    ex = bpy.data.scenes.new("Export_" + module)
    for o, _ in built:
        scene.collection.objects.unlink(o)
        ex.collection.objects.link(o)
    ex.collection.objects.link(rig)
    bpy.context.window.scene = ex
    for o in ex.objects:
        o.hide_set(False)
        o.select_set(True)
    bpy.context.view_layer.objects.active = built[0][0]
    lp = ex.ls_properties
    lp.game, lp.root_model_name, lp.xflip_on_export, lp.metadata_version = "bg3", f"HUM_F_{module}_Rig", False, 3
    out = project / "art/mesh/HUM_F.glb"
    out.parent.mkdir(parents=True, exist_ok=True)
    assert bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", export_materials="NONE", use_selection=True,
                                     use_active_scene=True, export_tangents=True, export_animations=False,
                                     export_vertex_color="ACTIVE") == {"FINISHED"}
    blob = out.read_bytes()
    g = json.loads(blob[20:20 + int.from_bytes(blob[12:16], "little")])
    print("OUT", slug, [(m["name"].split("_")[-1] if not m["name"].endswith("Proxy") else "Skirt_Proxy", g["accessors"][m["primitives"][0]["attributes"]["POSITION"]]["count"],
                         g["accessors"][m["primitives"][0]["indices"]]["count"] // 3, "COLOR_0" in m["primitives"][0]["attributes"]) for m in g["meshes"]])
    ex.collection.objects.unlink(rig)
    bpy.context.window.scene = main
    colours = json.loads((ROOT / "reference/game/mulhorandi-priestess/colours.json").read_text(encoding="utf-8"))      # tools/texture_mulhorandi.py writes the maps and these
    if not skirt:
        colours.pop("Cloth_Primary", None)
    data = {"shader": "CHAR_BASE_AlphaTest_2S_Dither" if skirt else "CHAR_BASE_AlphaTest_2S", "normal_encoding": "bg3-ag", "mask_slots": masks, "colors": colours, **extra}
    (project / "art/material.json").write_text(json.dumps(data, indent=2) + chr(10), encoding="utf-8")
    if skirt:
        (project / "art/cloth.json").write_text(json.dumps({"meshes": {"Skirt": CLOTH_PARAMS}}, indent=2) + "\n", encoding="utf-8")
        src = json.loads((ROOT / "projects/sock-hop-dress/art/cloth_collider.json").read_text(encoding="utf-8"))
        src["comment"] = "The Sock Hop dress's fitted arms and hands, as the skirt test used"
        (project / "art/cloth_collider.json").write_text(json.dumps(src, indent=1) + "\n", encoding="utf-8")


import os  # noqa: E402
if os.environ.get("MP_TRY"):                                      # fault finding: the Regalia with only the named extra pieces
    ITEMS = {"mulhorandi-regalia": (CLOTH + os.environ["MP_TRY"].split(","), True, LOWER + UPPER, {})}
for slug, item in ITEMS.items():
    export(slug, *item)
