"""Harlequin Body Type 2, build 1.0.0.48: an offline STAND-IN for the Whitburn coat's cloth skirts in the walk, with
Blender's cloth solver (references/cloth.md section 10: Blender's cloth previews; a stand-in, never the game's solver: it
shows where the colliders push the cloth and how the hold behaves, not how the game will swing it). Never saves.

The drawn skirt (HQM_WBShell) simulates where its COLOR_0 red is 1 and follows the skin where it is 0 (pinned), as in
game; it collides with the body and the trousers (Blender's mesh collision, not the game's capsules). The rig plays the
human walk (anim_poses, root motion removed) at 30 frames a second after a short blend from rest. At FRAME the
simulated shape is frozen and tools/render_harlequin_m_textured.py renders it.

  blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/preview_harlequin_m_whitburn_cloth.py -- [--loop=walk] [--frame=50] [--out=<dir>]
"""
import json
import runpy
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Quaternion

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import anim_poses as ap  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in ARGS if a.startswith("--"))
LOOP, FRAME = OPT.get("loop", "walk"), int(OPT.get("frame", 50))
OUT = OPT.get("out", str(ROOT / "projects/harlequin/review/bt2/whitburn-1048/cloth-preview"))
BLEND_IN = 10
scene = bpy.context.scene
scene.render.fps = 30
rig = bpy.data.objects["Armature"]
rig.data.pose_position = "POSE"
skel = ap.Skeleton("HUM_M")
path = next(p for _, t, r, p in ap.loop_files("HUM_M", tags=[LOOP]) if r == "HUM_M")
anim = ap.Animation(path)
# the rig keyed every frame: a blend from rest, then the loop
rig.animation_data_create()
for f in range(1, FRAME + 2):
    if f <= BLEND_IN:
        d = ap.world_deltas(skel, anim, 0.0)
        w = (f - 1) / BLEND_IN
        for pb in rig.pose.bones:
            pb.rotation_mode = "QUATERNION"
        ap.apply(rig, d)
        for pb in rig.pose.bones:                      # slerp from rest toward the first frame
            pb.rotation_quaternion = Quaternion((1, 0, 0, 0)).slerp(pb.rotation_quaternion, w) if w < 1 else pb.rotation_quaternion
            pb.location = pb.location * w
    else:
        ap.apply(rig, ap.world_deltas(skel, anim, ((f - BLEND_IN - 1) / 30.0) % anim.length))
    for pb in rig.pose.bones:
        pb.keyframe_insert("rotation_quaternion", frame=f)
        pb.keyframe_insert("location", frame=f)
# the cloth: the proxy simulates (pinned where its red is 0), as in game; the drawn skirt follows it by a Surface Deform
# bound at rest (the stand-in for the game's ClosestVertices table): the drawn skirt has islands (bindings, slit edges)
# wholly below the hold, which only the proxy can carry
sk = bpy.data.objects["HQM_WBShell"]
px = bpy.data.objects["HQM_WBShell_Proxy"]


def red_of(o):
    m = o.data
    c = np.zeros(len(m.loops) * 4, np.float32)
    m.color_attributes["Col"].data.foreach_get("color", c)
    v = np.empty(len(m.loops), np.int32)
    m.loops.foreach_get("vertex_index", v)
    r = np.zeros(len(m.vertices))
    r[v] = c.reshape(-1, 4)[:, 0]
    return r


red = red_of(sk)
pred = red_of(px)
pin = px.vertex_groups.new(name="cloth_pin")
# the game's AnimDriveSpringForce (125, cloth.json) pulls every particle toward its skinned place; Blender's stand-in
# for it is a partial pin on the free cloth [DRIVE 0.25 mine, not calibrated against the game]
DRIVE = float(OPT.get("drive", 0.25))
for i, r in enumerate(pred):
    pin.add([i], float(1 - (1 - DRIVE) * r), "REPLACE")
cm = px.modifiers.new("cloth", "CLOTH")
st = cm.settings
st.vertex_group_mass = "cloth_pin"
st.quality = 8
st.mass = 0.4
st.tension_stiffness = st.compression_stiffness = 40
st.bending_stiffness = 2
cm.collision_settings.use_self_collision = False
cm.collision_settings.distance_min = 0.006
cm.point_cache.frame_start, cm.point_cache.frame_end = 1, FRAME + 1
scene.frame_set(1)
# the drawn skirt keeps its skinning; only where it is red (simulated) does it follow the proxy
fol = sk.vertex_groups.new(name="cloth_follow")
for i, r in enumerate(red):
    fol.add([i], float(r), "REPLACE")
sd = sk.modifiers.new("follow", "SURFACE_DEFORM")
sd.target = px
sd.vertex_group = fol.name
with bpy.context.temp_override(object=sk, active_object=sk):
    bpy.ops.object.surfacedeform_bind(modifier=sd.name)
assert sd.is_bound, "the Surface Deform did not bind"
for n in ("HUM_M_NKD_Body_A_Mesh", "HQM_Trousers"):
    o = bpy.data.objects[n]
    col = o.modifiers.new("collision", "COLLISION")
    o.collision.thickness_outer = 0.004
scene.frame_start, scene.frame_end = 1, FRAME + 1
for f in range(1, FRAME + 1):
    scene.frame_set(f)
# freeze the shape at FRAME and hand it to the textured render
dg = bpy.context.evaluated_depsgraph_get()
ev = sk.evaluated_get(dg)
frozen = bpy.data.meshes.new_from_object(ev)
P = np.array([tuple(sk.matrix_world @ v.co) for v in frozen.vertices])
rest = None
rep = dict(drive_pin=DRIVE, loop=LOOP, frame=FRAME, t_s=round((FRAME - BLEND_IN - 1) / 30.0, 3), simulated=int((red > .5).sum()),
           hem_lowest=round(float(P[:, 2].min()), 3))
for m in list(sk.modifiers):
    sk.modifiers.remove(m)
sk.data = frozen
px.modifiers.remove(cm)
sk.matrix_world = sk.matrix_world                       # its world shape already posed: no armature on it now
# the evaluated mesh is in the object's space, posed: keep it (no modifiers left)
for n in ("HUM_M_NKD_Body_A_Mesh", "HQM_Trousers"):
    o = bpy.data.objects[n]
    for m in [m for m in o.modifiers if m.type == "COLLISION"]:
        o.modifiers.remove(m)
Path(OUT).mkdir(parents=True, exist_ok=True)
(Path(OUT) / "cloth-preview.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
print("OUT", rep, flush=True)
sys.argv = [sys.argv[0], "--", "--items=suit,boots", f"--out={OUT}",
            "--shots=" + OPT.get("shots", "front,q_front,his_left,back")]
runpy.run_path(str(ROOT / "tools/render_harlequin_m_textured.py"), run_name="__main__")
