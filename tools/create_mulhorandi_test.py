"""Mulhorandi Priestess Outfit, rough test build (2026-11-30): crude block-outs, not the item's art.

Only to learn in game how a narrow sheer wrap skirt, open at her left hip, should move and which see-through look works.
The example for movement is Queen's Garments' Pillar loincloth (handbook, 2026-11-30): its free cloth hangs outside the
body's own cloth colliders. Ours covers her right thigh, where those colliders stand 2-5 cm off the skin
[measured: sides 198-218 mm against the hips' 186, front of the thigh 150-155 against 104-114].

- A: the close shape (hangs plumb from the hips, 8 mm off), skinned only, each side on its thigh. Open weave: real holes
  on CHAR_BASE_AlphaTest_2S.
- B: a loose column that rests just outside the colliders, simulated directly from where it clears them (the Sock Hop
  skirt's rule), spring 100. CHAR_BASE_AlphaTest_2S_Dither, alpha 0.6 all over.
- C: the close shape on a proxy painted like Pillar's (held 10 cm, eased over 25 cm, free below), spring 25. Dither, in
  five alpha bands round the skirt (0.30, 0.45, 0.60, 0.75, 0.90 from the front edge), to read the shader's cut.

The wearer's left is +x and her front +y. Nothing here is committed art; the workbench copy is ignored.

  blender.cmd --background reference/game/bodies/HUM_F/HUM_F_reference.blend --python-exit-code 1
      --python tools/create_mulhorandi_test.py -- [--render <folder>] [--export] [--save]
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

from mulhorandi_lib import *  # noqa: E402,F401,F403
from mulhorandi_lib import _skel  # noqa: E402

# --- build ----------------------------------------------------------------------------------------------------------
BELT = belt("MP_Belt")
BRIEF = brief("MP_Brief")
A, _, _ = wrap("MP_SkirtA", CLOSE, even_grid(48))
hang(A, 1.0)

# B: held by skinning down to where the column is outside the colliders, two rings of 10 mm, free below
angle = np.linspace(FRONT_EDGE, BACK_EDGE, COLUMNS + 1)
zs_up = np.arange(LOW, TOP - .004, .005)
PB = np.array([at(COLUMN, a, z) for z in zs_up for a in angle])
ok = np.cumprod((in_colliders(PB) < 0).reshape(len(zs_up), COLUMNS + 1), axis=0).astype(bool)      # from the hem up
edge = np.where(ok, zs_up[:, None], LOW).max(0)
for _ in range(6):                                                # smooth along the wrap, never upwards
    pad = np.r_[edge[0], edge, edge[-1]]
    edge = np.minimum(edge, (pad[:-2] + 2 * pad[1:-1] + pad[2:]) / 4)
UP, BELOW = 6, 30
gridB = np.array([np.r_[np.linspace(TOP - .005, e, UP + 1), e - .010, np.linspace(e - .020, LOW, BELOW + 1)] for e in edge]).T
B, rowB, _ = wrap("MP_SkirtB", COLUMN, gridB)
hang(B, .30)
paint(B, rowB >= UP + 2)
print(f"OUT B: held down to z {edge.min():.3f}..{edge.max():.3f} (front edge {edge[0]:.3f}, front {edge[COLUMNS * 35 // 285]:.3f}, "
      f"her right {edge[COLUMNS * 125 // 285]:.3f}, back {edge[COLUMNS * 215 // 285]:.3f}); {int((rowB >= UP + 2).sum())} free of {len(rowB)}")

# C: the close shape on a proxy painted like Pillar's
C, _, _ = wrap("MP_SkirtC", CLOSE, even_grid(48))
hang(C, 1.0)
zc = co(C)[:, 2]
HOLD, FREE = .97, .72                                             # as 1.0.0.1's C, which the user picked (10 and 35 cm under that belt's top)
grade = np.clip((HOLD - zc) / (HOLD - FREE), 0, 1)
paint(C, grade >= .25)
CP = C.copy()
CP.data = C.data.copy()
CP.name = CP.data.name = "MP_SkirtC_Proxy"
scene.collection.objects.link(CP)
paint(CP, grade, physics=True)
print(f"OUT C: held above z {HOLD:.2f}, eased to free at {FREE:.2f}; drawn mesh free below {zc[grade >= .25].max():.3f}")

for o in (BELT, A, B, C):
    o.data.calc_loop_triangles()
    P = co(o)
    d = in_colliders(P)
    print(f"OUT {o.name}: {len(P)} v, {len(o.data.loop_triangles)} t, z {P[:, 2].min():.3f}..{P[:, 2].max():.3f}, x {P[:, 0].min():.3f}..{P[:, 0].max():.3f}, "
          f"y {P[:, 1].min():.3f}..{P[:, 1].max():.3f}; inside the colliders {int((d > 0).sum())} v, deepest {1000 * d.max():.0f} mm")


for o in (BELT, A, B):
    P = co(o)
    deep = np.array([to_skin(p) for p in P])
    i = deep.argmin()
    print(f"OUT {o.name} to skin: least {1000 * deep[i]:.1f} mm at {np.round(P[i], 3)}, under 0: {int((deep < 0).sum())}, median {1000 * np.median(deep):.0f} mm")
# the idle hands (x 0.257-0.287 at z 0.84 [measured, cloth.md]) against each skirt's half width there
for lab, shape in (("close", CLOSE), ("column", COLUMN)):
    i = int(np.argmin(np.abs(ZS - .84)))
    print(f"OUT {lab} at the fingers' height (z .84): half width {1000 * shape[i, NA // 2]:.0f} mm on her right; the idle fingers hang at 257-287")

# --- export -----------------------------------------------------------------------------------------------------------
GOLD = (.80, .70, .40)
TEAL = (.05, .42, .42)                                            # the bandeau's, by eye off the source [mine]
MASKS = {"mulhorandi-test-c": ["Underwear_Panties", "Underwear_Panties_Tail", "Private_Parts", "ModestyLeaf"]}   # as the Aerobics leotard; without Private_Parts the nude body's labia showed past the brief (1.0.0.6)
ITEMS = {  # slug: (meshes [(objects, ending)], the belt's colour, shader, alpha kind)
    "mulhorandi-test-a": ([([BELT], "Body"), ([A], "Skirt")], (.05, .05, .05), "CHAR_BASE_AlphaTest_2S", "weave"),
    "mulhorandi-test-b": ([([BELT], "Body"), ([B], "Skirt")], (.60, .08, .08), "CHAR_BASE_AlphaTest_2S_Dither", .60),
    "mulhorandi-test-c": ([([BELT, BRIEF], "Body"), ([C], "Skirt"), ([CP], "Skirt_Proxy")], (.08, .20, .65), "CHAR_BASE_AlphaTest_2S_Dither", .75),      # band 4 of 1.0.0.1-6's five, the user's pick
}
CLOTH = {"mulhorandi-test-b": {"AnimDriveSpringForce": 100, "StiffnessFrequency": 100, "Damping": [.015] * 3, "LinearStiffness": 5},
         "mulhorandi-test-c": {"AnimDriveSpringForce": 25, "StiffnessFrequency": 200, "Damping": [.02] * 3}}     # Pillar's [read]
BANDS = (.30, .45, .60, .75, .90)


def textures(slug, belt_colour, shader, alpha):
    from texlib import CONES, lin, cone_weight, write_png
    tex = ROOT / "projects" / slug / "art/textures"
    tex.mkdir(parents=True, exist_ok=True)
    bm_, nm, pm, msk = (np.zeros((SIZE, SIZE, 4), np.float32) for _ in range(4))
    nm[:] = (0, .5, 1, .5)
    yy, xx = np.mgrid[0:SIZE, 0:SIZE] / SIZE
    # the weave, 4 mm a thread at the skirt's size: 0.96 of the width is the wrap's 0.93 m, 0.68 of the height its 0.62 m
    u, v = (xx - .02) / .96 * .93 / .004, (yy - .30) / .68 * (TOP - LOW) / .004
    thread = np.maximum(np.abs(u % 1 - .5), np.abs(v % 1 - .5)) > .275           # a hole 55% of the pitch each way
    tone = .62 + .10 * (np.sin(2 * np.pi * u) * np.sin(2 * np.pi * v))
    bm_[..., :3], bm_[..., 3] = tone[..., None], 1
    pm[:], msk[:] = (0, .85, 1, 1), (*CONES["Cloth_Primary"], 1)
    skirt = yy > .285
    if alpha == "weave":
        bm_[..., 3] = np.where(skirt & ~thread, 0, 1)
    elif alpha == "bands":
        band = np.clip(((xx - .02) / .96 * len(BANDS)).astype(int), 0, len(BANDS) - 1)
        bm_[..., 3] = np.where(skirt, np.array(BANDS)[band], 1)
    else:
        bm_[..., 3] = np.where(skirt, alpha, 1)
    low = yy < .27                                                # the belt
    bm_[low, :3], bm_[low, 3] = .55, 1
    pm[low] = (1, .45, 1, 1)
    msk[low, :3] = CONES["Metal_Primary"]
    br = (yy < .27) & (xx > .33) & (xx < .65)                     # the brief
    bm_[br, :3] = .62
    pm[br] = (0, .8, 1, 1)
    msk[br, :3] = CONES["Cloth_Secondary"]
    bm_[8:148, SIZE - 160:SIZE - 20, 3] = 0                         # a clear block, so every set has cut and solid texels
    colors = {}
    for dye, t, target in (("Cloth_Primary", .62, GOLD), ("Metal_Primary", .55, belt_colour), ("Cloth_Secondary", .62, TEAL)):
        colors[dye] = [round(float(c), 4) for c in np.clip(lin(np.array(target)) / (lin(t) * cone_weight(CONES[dye])), 0, 1)]
    for n, a in (("BM", bm_), ("NM", nm), ("PM", pm), ("MSK", msk)):
        write_png(tex / (n + ".png"), a)
    data = {"shader": shader, "normal_encoding": "bg3-ag", "mask_slots": MASKS.get(slug, []), "colors": colors}
    (ROOT / "projects" / slug / "art/material.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def export(slug, meshes, belt_colour, shader, alpha):
    project = ROOT / "projects" / slug
    module = json.loads((project / "outfit.json").read_text(encoding="utf-8"))["module"]
    mat = bpy.data.materials.get("MP_Export") or bpy.data.materials.new("MP_Export")
    main = bpy.context.window.scene
    joined = []
    for objs, ending in meshes:
        copies = []
        for o in objs:
            c = o.copy()
            c.data = o.data.copy()
            scene.collection.objects.link(c)
            c.data.materials.clear()
            c.data.materials.append(mat)
            copies.append(c)
        for o in bpy.context.view_layer.objects:
            o.select_set(o in copies)
        bpy.context.view_layer.objects.active = copies[0]
        if len(copies) > 1:
            bpy.ops.object.join()
        c = bpy.context.view_layer.objects.active
        c.name = c.data.name = f"HUM_F_ARM_{module}_{ending}"
        lp = c.data.ls_properties
        lp.rigid, lp.lod, lp.lod_distance, lp.export_order = False, 0, 0.0, len(joined) + 1
        joined.append(c)
    ex = bpy.data.scenes.new("Export_" + module)
    for j in joined:
        scene.collection.objects.unlink(j)
        ex.collection.objects.link(j)
    ex.collection.objects.link(rig)
    bpy.context.window.scene = ex
    for o in ex.objects:
        o.hide_set(False)
        o.select_set(True)
    bpy.context.view_layer.objects.active = joined[0]
    lp = ex.ls_properties
    lp.game, lp.root_model_name, lp.xflip_on_export, lp.metadata_version = "bg3", f"HUM_F_{module}_Rig", False, 3
    out = project / "art/mesh/HUM_F.glb"
    out.parent.mkdir(parents=True, exist_ok=True)
    assert bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", export_materials="NONE", use_selection=True,
                                     use_active_scene=True, export_tangents=True, export_animations=False,
                                     export_vertex_color="ACTIVE") == {"FINISHED"}
    blob = out.read_bytes()
    g = json.loads(blob[20:20 + int.from_bytes(blob[12:16], "little")])
    print("OUT", slug, [(m["name"], g["accessors"][m["primitives"][0]["attributes"]["POSITION"]]["count"], g["accessors"][m["primitives"][0]["indices"]]["count"] // 3,
                         "COLOR_0" in m["primitives"][0]["attributes"]) for m in g["meshes"]])
    ex.collection.objects.unlink(rig)
    bpy.context.window.scene = main
    textures(slug, belt_colour, shader, alpha)
    if slug in CLOTH:
        (project / "art/cloth.json").write_text(json.dumps({"meshes": {"Skirt": CLOTH[slug]}}, indent=2) + "\n", encoding="utf-8")
        src = json.loads((ROOT / "projects/sock-hop-dress/art/cloth_collider.json").read_text(encoding="utf-8"))
        src["comment"] = "Rough test: the Sock Hop dress's fitted arms and hands"
        (project / "art/cloth_collider.json").write_text(json.dumps(src, indent=1) + "\n", encoding="utf-8")


if "--save" in ARGS:
    OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND), copy=True)
    print("OUT saved", OUT_BLEND)

# --- review renders: each skirt at rest and skirt A in the run, from four sides ----------------------------------------------
if RENDER:
    RENDER.mkdir(parents=True, exist_ok=True)

    def mat(n, c, alpha=1.0):
        m = bpy.data.materials.new(n)
        m.diffuse_color = (*c, alpha)
        return m
    for o, c in ((body, (.72, .5, .4)), (BELT, (.45, .33, .15)), (A, GOLD), (B, GOLD), (C, GOLD), (BRIEF, TEAL)):
        o.data.materials.clear()
        o.data.materials.append(mat(o.name, c))
        for p in o.data.polygons:
            p.material_index = 0
    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light, sh.color_type, sh.show_cavity, sh.show_backface_culling = "STUDIO", "MATERIAL", True, False
    scene.render.film_transparent = False
    scene.world = scene.world or bpy.data.worlds.new("w")
    scene.render.resolution_x, scene.render.resolution_y = 460, 760
    scene.view_settings.view_transform = "Standard"
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.type = "ORTHO"

    def shoot(tag, d):
        cam.data.ortho_scale = 1.25
        d = Vector(d).normalized()
        cam.location = Vector((0, 0, .72)) + d * 4
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = str(RENDER / (tag + ".png"))
        bpy.ops.render.render(write_still=True)

    def only(*objs):
        for o in scene.objects:
            o.hide_render = o not in objs
    VIEWS = dict(front=(0, 1, 0), left=(1, 0, 0), back=(0, -1, 0), right=(-1, 0, 0))
    for lab, sk in (("A", A), ("B", B)):
        only(body, BELT, sk)
        for v, d in VIEWS.items():
            shoot(f"rest_{lab}_{v}", d)
    an = ap.Animation(ROOT / "reference/game/anims/HUM_F_Rig_DFLT_LOCO_Run_F_Peace_01.dae")
    for j, f in enumerate((.25, .45)):
        ap.apply(rig, ap.world_deltas(_skel, an, an.length * f))
        bpy.context.view_layer.update()
        only(body, BELT, A)
        for v in ("front", "left", "right"):
            shoot(f"run{j}_A_{v}", VIEWS[v])
    for pb in rig.pose.bones:
        pb.matrix_basis.identity()
    bpy.context.view_layer.update()
    scene.render.resolution_x, scene.render.resolution_y = 620, 620
    for tag, objs in (("brief", (body, BRIEF)), ("brief_belt", (body, BRIEF, BELT))):
        only(*objs)
        for v, d in dict(front=(0, 1, 0), back=(0, -1, 0), left=(1, 0, 0), backq=(.7, -.7, .2)).items():
            cam.data.ortho_scale = .62
            d = Vector(d).normalized()
            cam.location = Vector((0, 0, 1.0)) + d * 4
            cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
            scene.render.filepath = str(RENDER / f"{tag}_{v}.png")
            bpy.ops.render.render(write_still=True)

if "--export" in ARGS:
    for slug, item in ITEMS.items():
        export(slug, *item)
