"""Posed review shots for stage 4, in Blender's Workbench with the game's normals (skinlib.GameNormals).

Moved here from tools/render_aerobics_poses.py (itself adapted from render_dorothy_poses.py, and copied again for Sock Hop
and Y2K) when the Mosh Pit wraps needed it a fifth time. A shot follows a rest point on a piece: the camera aims at that
point plus the mean posed move of the piece's vertices within 3 cm of it (its 64 nearest when under 8 are that close), looks along a direction given at rest, and
clips everything more than `near` metres in front of the target. With near=None the clip sits 4 mm in front of the
piece's own posed vertices within 12 cm of the target: a palm seen from the thigh's side, with the thigh cut away in front
of it (a fixed near cut posed hands open). A pose is a list of (bone, axis, degrees) moves
(skinlib's poses, check_garment's) or a game frame's world deltas (tools/anim_poses.py world_deltas).

    shots = {"fist-palm": Shot("fist", "MP_Glove", (-0.66, 0.05, 1.12), (0, 1, -0.3), 0.16, 0.12, "fist: palm")}
    render(rig, body, colours, shots, poses, outdir)          # writes <outdir>/<name>.png and shots.json
    compose(outdir, sheet)                                    # a labelled sheet, six a row (the system Python)

Every picture is flipped left to right, so it reads as a photo would: the workbench is mirror-handed (+x is the wearer's
left), as tools/render_mosh_pit_review.py does.
"""
import json
from collections import namedtuple
from pathlib import Path

Shot = namedtuple("Shot", "pose follow target direction scale near label")
SKIN = (0.72, 0.55, 0.47)
FOLLOW_MIN = 64      # a target off the piece (a joint, inside a limb) follows the piece's nearest vertices instead
NEAR_REACH = 0.12    # near=None clips 4 mm in front of the followed piece's posed vertices within this of the aim


def compose(src, out, cols=6, w=360, gap=6):
    from PIL import Image, ImageDraw, ImageFont
    src = Path(src)
    shots = json.loads((src / "shots.json").read_text(encoding="utf-8"))
    rows = (len(shots) + cols - 1) // cols
    sheet = Image.new("RGB", (min(cols, len(shots)) * (w + gap) - gap, rows * (w + gap) - gap), (31, 31, 33))
    try:
        font = ImageFont.truetype("arial.ttf", 15)
    except OSError:
        font = ImageFont.load_default()
    for k, s in enumerate(shots):
        im = Image.open(src / f"{s['name']}.png").convert("RGB").resize((w, w), Image.LANCZOS)
        ImageDraw.Draw(im).text((6, 5), s["label"], fill=(235, 235, 235), font=font)
        sheet.paste(im, ((k % cols) * (w + gap), (k // cols) * (w + gap)))
    sheet.save(out)
    print("OUT sheet", out, sheet.size)


def set_pose(rig, pose, rotate):
    """Rest, then a pose: (bone, axis, degrees) moves through check_garment's `rotate`, or a game frame's deltas."""
    import sys
    from mathutils import Quaternion, Vector
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = Quaternion((1, 0, 0, 0))
        pb.location = Vector()
        pb.scale = Vector((1, 1, 1))
    if isinstance(pose, dict):
        sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools"))
        import anim_poses
        anim_poses.apply(rig, pose)
    else:
        for bone, axis, deg in pose or []:
            rotate(rig, bone, axis, deg)


def render(rig, body, colours, shots, poses, outdir, res=520, flip=True):
    """Render each shot: the pieces in `colours` (name -> rgb) over `body` in skin colour, with the game's normals.
    poses: name -> moves or deltas, or a callable name -> moves or deltas. Restores the rig and the scene's visibility."""
    import bpy
    import numpy as np
    from mathutils import Vector
    import skinlib as sl
    ns = sl.check_garment()
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    drawn = [bpy.data.objects[n] for n in colours] + [body]
    hidden = {o.name: o.hide_render for o in scene.objects}
    for o in scene.objects:
        if o.type == "MESH":
            o.hide_render = o not in drawn
            if o in drawn:
                o.color = tuple(colours.get(o.name, SKIN)) + (1.0,)
    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light, sh.color_type = "STUDIO", "OBJECT"
    sh.show_cavity, sh.cavity_type = True, "BOTH"
    sh.show_backface_culling = False
    sh.show_shadows = False
    if scene.world is None:
        scene.world = bpy.data.worlds.new("World")
    scene.world.color = (0.045, 0.045, 0.05)
    scene.view_settings.view_transform = "Standard"
    scene.render.resolution_x = scene.render.resolution_y = res
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = "PNG"
    cd = bpy.data.cameras.new("PoseShotCam")
    cd.type = "ORTHO"
    cam = bpy.data.objects.new("PoseShotCam", cd)
    scene.collection.objects.link(cam)
    old_cam = scene.camera
    scene.camera = cam
    shading = sl.GameNormals(rig)
    rest = {n: [bpy.data.objects[n].matrix_world @ v.co for v in bpy.data.objects[n].data.vertices]
            for n in {s.follow for s in shots.values()}}
    saved = {pb.name: (pb.rotation_mode, pb.rotation_quaternion.copy(), pb.location.copy(), pb.scale.copy())
             for pb in rig.pose.bones}
    pp = rig.data.pose_position
    done = []
    try:
        rig.data.pose_position = "POSE"
        for name, s in shots.items():
            set_pose(rig, poses(s.pose) if callable(poses) else poses[s.pose], ns["_rotate"])
            bpy.context.view_layer.update()
            o = bpy.data.objects[s.follow]
            e = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
            m = e.to_mesh()
            posed = [o.matrix_world @ v.co for v in m.vertices]
            e.to_mesh_clear()
            tgt = Vector(s.target)
            near = sorted(range(len(rest[s.follow])), key=lambda i: (rest[s.follow][i] - tgt).length)
            idx = [i for i in near if (rest[s.follow][i] - tgt).length < 0.03]
            idx = idx if len(idx) >= 8 else near[:FOLLOW_MIN]
            shift = sum((posed[i] - rest[s.follow][i] for i in idx), Vector()) / max(1, len(idx))
            dv = Vector(s.direction).normalized()
            aim = tgt + shift
            near = s.near
            if near is None:      # just in front of the piece's posed vertices within 12 cm of the aim
                near = max([(p - aim).dot(dv) for p in posed if (p - aim).length < NEAR_REACH] or [0.05]) + 0.004
            cam.location = aim + dv * 2.0
            cam.rotation_euler = (-dv).to_track_quat("-Z", "Y").to_euler()
            cd.ortho_scale = s.scale
            cd.clip_start, cd.clip_end = 2.0 - near, 4.0
            path = outdir / f"{name}.png"
            scene.render.filepath = str(path)
            with shading.shown(drawn):
                bpy.ops.render.render(write_still=True)
            if flip:
                im = bpy.data.images.load(str(path))
                w, h = im.size
                px = np.array(im.pixels[:], np.float32).reshape(h, w, 4)[:, ::-1]
                im.pixels.foreach_set(px.ravel())
                im.filepath_raw = str(path)
                im.file_format = "PNG"
                im.save()
                bpy.data.images.remove(im)
            done.append({"name": name, "pose": s.pose, "label": s.label})
            print("OUT shot", name, f"{len(idx)} vertices near the target")
    finally:
        for pb in rig.pose.bones:
            pb.rotation_mode, pb.rotation_quaternion, pb.location, pb.scale = saved[pb.name]
        rig.data.pose_position = pp
        bpy.context.view_layer.update()
        scene.camera = old_cam
        bpy.data.objects.remove(cam)
        bpy.data.cameras.remove(cd)
        for o in scene.objects:
            if o.name in hidden:
                o.hide_render = hidden[o.name]
    (outdir / "shots.json").write_text(json.dumps(done, indent=1), encoding="utf-8")
    return done
