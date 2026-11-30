"""Hello Owlie jacket in the game's own animations (2026-11-30): counts and clay shots.

The Marvelous Designer jacket passed the synthetic arm poses and failed in game, so the jacket is judged in the
game's loops: the standing idle (arms down, where a jacket made in the A pose shows what its weights do), walk, run,
sprint and sneak, the first frame and three more through each. Per frame: the jacket's own crossings, its crossings
with the crop top and with the skin (exporter's triangles, evaluated by the armature), and four clay views with back
faces culled, as the one-sided game shader culls them. `--also=<object,...>` measures other jackets beside it (the
hidden v1_HO_Jacket) for a baseline. Saves nothing to the .blend.

  blender.cmd --background reference/game/workbench/hello-owlie.blend --python-exit-code 1
      --python tools/check_hello_owlie_jacket_anims.py -- --out=<folder> [--also=v1_HO_Jacket] [--no-render]
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import anim_poses  # noqa: E402
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
OUT = Path(OPT["out"])
OUT.mkdir(parents=True, exist_ok=True)
ALSO = [n for n in OPT.get("also", "").split(",") if n]
RENDER = "--no-render" not in ARGS
ANIMS = [("idle", "IDLE_Still_Peace_01"), ("walk", "LOCO_Walk_F_Peace_01"), ("run", "LOCO_Run_F_Peace_01"),
         ("sprint", "LOCO_Sprint_F_Combat_01"), ("sneak", "LOCO_Sneak_F_Combat_01")]
FRACS = (0.0, 0.25, 0.5, 0.75)
RES = 700

scene = bpy.context.scene
rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
jackets = ["HO_Jacket"] + ALSO
for n in ALSO:                                           # a hidden collection's object: bring it into the view layer
    o = bpy.data.objects[n]
    if o.name not in bpy.context.view_layer.objects:
        scene.collection.objects.link(o)
    o.hide_viewport = False
others = ["HO_CropTop"]
for o in [body] + [bpy.data.objects[n] for n in jackets + others]:
    if not any(m.type == "ARMATURE" for m in o.modifiers):
        o.modifiers.new("Armature", "ARMATURE").object = rig


def posed(name):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = bpy.data.objects[name].evaluated_get(dg)
    me = ev.to_mesh()
    me.calc_loop_triangles()
    m = ev.matrix_world
    V = [m @ v.co for v in me.vertices]
    F = [tuple(t.vertices) for t in me.loop_triangles]
    ev.to_mesh_clear()
    return V, F


def count(jk):
    V, F = posed(jk)
    t = BVHTree.FromPolygons(V, F, all_triangles=True)
    sets = ml.keyed(V, F)
    own = sum(1 for a, b in t.overlap(t) if a < b and not (sets[a] & sets[b]))
    tv, tf = posed("HO_CropTop")
    top = len(t.overlap(BVHTree.FromPolygons(tv, tf, all_triangles=True)))
    bv, bf = posed(body.name)
    skin = len(t.overlap(BVHTree.FromPolygons(bv, bf, all_triangles=True)))
    return dict(own=own, top=top, skin=skin)


if RENDER:
    show = {body.name: (0.72, 0.60, 0.55, 1), "HO_Jacket": (0.93, 0.62, 0.72, 1), "HO_CropTop": (0.95, 0.82, 0.86, 1),
            "HO_Cutoffs": (0.9, 0.9, 0.9, 1), "HO_Belt": (0.9, 0.6, 0.7, 1), "HO_Zip": (0.6, 0.6, 0.63, 1),
            "HO_JacketMascot": (0.45, 0.32, 0.24, 1)}
    for o in bpy.data.objects:
        o.hide_render = o.name not in show
        if o.name in show:
            o.color = show[o.name]
            if o.type == "MESH" and not any(m.type == "ARMATURE" for m in o.modifiers):
                o.modifiers.new("Armature", "ARMATURE").object = rig
    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light, sh.color_type, sh.show_cavity, sh.cavity_type, sh.show_backface_culling = "STUDIO", "OBJECT", True, "BOTH", True
    scene.render.resolution_x = scene.render.resolution_y = RES
    scene.render.film_transparent = False
    scene.world = scene.world or bpy.data.worlds.new("w")
    scene.world.use_nodes = False
    scene.world.color = (0.93, 0.93, 0.93)
    scene.view_settings.view_transform = "Standard"
    cam = bpy.data.objects.new("pv", bpy.data.cameras.new("pv"))
    cam.data.type, cam.data.ortho_scale = "ORTHO", 1.0
    scene.collection.objects.link(cam)
    scene.camera = cam
    tmp = Path(bpy.app.tempdir) / "pv.png"

    def shot(d, aim):
        cam.location = aim + d * 5
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = str(tmp)
        bpy.ops.render.render(write_still=True)
        img = bpy.data.images.load(str(tmp))
        a = np.empty(RES * RES * 4, dtype=np.float32)
        img.pixels.foreach_get(a)
        bpy.data.images.remove(img)
        return a.reshape(RES, RES, 4)[::-1, ::-1]         # flipped left to right: the workbench is mirror-handed

    rad = math.radians
    VIEWS = [Vector((0, 1, 0)), Vector((math.sin(rad(40)), math.cos(rad(40)), 0.1)).normalized(), Vector((1, 0, 0)),
             Vector((-1, 0, 0)), Vector((0, -1, 0))]

skel = anim_poses.Skeleton("HUM_F")
rig.data.pose_position = "POSE"
report = {}
for pb in rig.pose.bones:
    pb.matrix_basis.identity()
bpy.context.view_layer.update()
report["rest"] = {jk: count(jk) for jk in jackets}
for label, name in ANIMS:
    anim = anim_poses.Animation(ROOT / f"reference/game/anims/HUM_F_Rig_DFLT_{name}.dae")
    rows = []
    for fr in FRACS:
        anim_poses.apply(rig, anim_poses.world_deltas(skel, anim, anim.length * fr))
        bpy.context.view_layer.update()
        report[f"{label} {fr}"] = {jk: count(jk) for jk in jackets}
        if RENDER and fr in (0.0, 0.5):
            chest = rig.matrix_world @ rig.pose.bones["Chest_M"].head
            rows.append(np.concatenate([shot(d, Vector((chest.x, chest.y, chest.z - 0.02))) for d in VIEWS], 1))
    if RENDER:
        sheet = np.concatenate(rows, 0)
        sheet[..., 3] = 1
        res = bpy.data.images.new("pv_sheet", sheet.shape[1], sheet.shape[0], alpha=True)
        res.pixels.foreach_set(sheet[::-1].ravel())
        res.filepath_raw = str(OUT / f"anim-{label}.png")
        res.file_format = "PNG"
        res.save()
(OUT / "anim-counts.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
for k, v in report.items():
    print("OUT", k, json.dumps(v))
