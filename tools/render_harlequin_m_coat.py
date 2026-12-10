"""Review renders of the Harlequin Body Type 2 coat (Larian's HUM_M_CLT_Jacket_C, tools/create_harlequin_m_coat.py) over
the suit. Never saves the workbench.

  tools\\bin\\blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/render_harlequin_m_coat.py -- out=<folder> [coat=HQM_Coat|ref_Larian_Jacket_C] [res=900]
      [poses=HUM_M:run-0.40,ELF_M:sprint-0.27,...] [only=posed]
      [closeposes=ELF_M:idle-2.36:elbow,HUM_M:idle-5.74:armpit,...: posed close-ups of both arms]
      [backneck=1 [backposes=HUM_M:idle-1.15,...] [prefix=before-]: the suit without the coat, the back of the neck
       (stock over the waistcoat's back neckline) from level, from 30 degrees above, both rear three-quarters, the
       full back, and posed frames from level and from above (tools/raise_harlequin_m_waistcoat_neck.py, fix-r4)]

Workbench clay: the coat one colour, each suit piece its own colour (a key is printed and written to
<out>/colours.txt), the body without the regions the suit and boots hide in game. Back faces culled: Larian's coat is
drawn one-sided in game. Views on the body (front, back, both sides, three-quarter front), close-ups (the chest, as
Ramona wears the coat: how much of the waistcoat, jabot and stock shows; his left cuff with the shirt's cuff; the hem
with the boots), the coat alone off the body, and posed frames from the game's loops (anim_poses.loop_files: <RIG>:<loop>-
<time>, RIG HUM_M or ELF_M) drawn with the game's skinned normals (skinlib.GameNormals), front, side and three-quarter.

Renders are flipped to the game's handedness: his left is on the picture's right in a front view. Workbench axes: +x
his left, +y front, z up, metres.
"""
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Quaternion, Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import anim_poses  # noqa: E402
import meshlib as ml  # noqa: E402
import skinlib as sl  # noqa: E402

BODY = "HUM_M_NKD_Body_A_Mesh"
SUIT = [("HQM_Shirt", (.35, .30, .70)), ("HQM_Collar", (.20, .75, .80)), ("HQM_Waistcoat", (.95, .75, .15)),
        ("HQM_Buttons", (.60, .45, .25)), ("HQM_Cravat", (.95, .95, .95)), ("HQM_Trousers", (.30, .65, .35)),
        ("HQM_Waistband", (.15, .45, .20)), ("HQM_Belt", (.85, .25, .20)), ("HQM_Buckle", (.95, .55, .75)),
        ("HQM_BootShell", (.25, .25, .28)), ("HQM_BootSole", (.12, .12, .12)), ("HQM_BootStrap", (.55, .35, .20)),
        ("HQM_BootBuckle", (.80, .80, .40))]
COAT_RGB = (.80, .78, .74)
SKIN_RGB = (.72, .58, .50)
MASK = (50, 30, 65, 80, 110, 130, 185, 15, 36, 150)       # the suit's and the boots' hidden regions
# name, target, direction (from the target toward the camera), width (m)
VIEWS = [("front", (0, 0, 1.0), (0, 1, .05), 2.0), ("back", (0, 0, 1.0), (0, -1, .08), 2.0),
         ("his-left", (0, 0, 1.0), (1, .02, .05), 2.0), ("his-right", (0, 0, 1.0), (-1, .02, .05), 2.0),
         ("three-quarter-front", (0, 0, 1.0), (.7, 1, .2), 2.0)]
CLOSE = [("chest-front", (0, .08, 1.44), (0, 1, .05), .55),
         ("chest-three-quarter", (0, .08, 1.44), (.6, 1, .15), .55),
         ("neck-from-above", (0, .02, 1.62), (0, .5, 1), .40),
         ("cuff-his-left", (.62, .06, 1.27), (.2, 1, .15), .26),
         ("cuff-his-left-from-hand", (.62, .06, 1.27), (1, .25, .1), .26),
         ("cuff-his-left-from-below", (.62, .06, 1.27), (.1, .3, -1), .26),
         ("hem-front-with-boots", (0, .02, .26), (0, 1, .1), .80),
         ("hem-his-left-with-boots", (.08, -.02, .26), (1, .05, .1), .80),
         ("hem-back-with-boots", (0, -.05, .26), (0, -1, .1), .80),
         ("waist-belt-front", (0, .10, 1.12), (0, 1, .05), .45),
         ("waist-belt-back", (0, -.10, 1.15), (0, -1, .05), .45)]
ALONE = [("coat-alone-front", (0, 1, .05)), ("coat-alone-back", (0, -1, .08)), ("coat-alone-his-left", (1, .02, .05)),
         ("coat-alone-inside-from-front-below", (.1, .6, -.5))]


BACKNECK = [("back-neck-level", (0, -1, 0)), ("back-neck-30-above", (0, -.866, .5)),
            ("back-neck-rear-three-quarter-his-left", (.7, -1, .12)),
            ("back-neck-rear-three-quarter-his-right", (-.7, -1, .12))]


def back_neck(opts, rig, shown, shoot):
    pre = opts.get("prefix", "")
    target = (0, -.06, 1.655)
    for name, d in BACKNECK:
        shoot(pre + "close-" + name, target, d, .22, shown)
    shoot(pre + "suit-back-full", (0, 0, 1.0), (0, -1, .08), 2.0, shown)
    shoot(pre + "suit-back-upper", (0, -.05, 1.45), (0, -1, .08), .70, shown)
    poses = [x for x in opts.get("backposes", "").split(",") if x]
    if not poses:
        return
    loops = {(r, t): p for _l, t, r, p in anim_poses.loop_files("HUM_M")}
    skel = anim_poses.Skeleton("HUM_M")
    shading = sl.GameNormals(rig)
    rig.data.pose_position = "POSE"
    try:
        for pose in poses:
            for pb in rig.pose.bones:
                pb.rotation_mode = "QUATERNION"
                pb.rotation_quaternion = Quaternion((1, 0, 0, 0))
                pb.location = Vector()
                pb.scale = Vector((1, 1, 1))
            r, rest = pose.split(":")
            tag, t = rest.rsplit("-", 1)
            anim_poses.apply(rig, anim_poses.world_deltas(skel, anim_poses.Animation(loops[(r, tag)]), float(t)))
            bpy.context.view_layer.update()
            nk = rig.matrix_world @ rig.pose.bones["Neck_M"].head
            with shading.shown(list(shown)) as made:
                for name, d in BACKNECK[:2]:
                    shoot(f"{pre}close-posed-{pose.replace(':', '_')}-{name}", (nk.x, nk.y - .05, nk.z - .005), d, .22,
                          set(made))
    finally:
        rig.data.pose_position = "REST"


def main(opts):
    out = Path(opts["out"])
    out = out if out.is_absolute() else ROOT / out
    out.mkdir(parents=True, exist_ok=True)
    sc = bpy.context.scene
    rig = bpy.data.objects["Armature"]
    body = bpy.data.objects[BODY]
    coat_name = opts.get("coat", "HQM_Coat")
    coat = bpy.data.objects[coat_name]
    if coat.name not in bpy.context.view_layer.objects:           # the baseline's collection is excluded
        sc.collection.objects.link(coat)
    suit = [bpy.data.objects[n] for n, _ in SUIT]

    def mat(name, rgb):
        m = bpy.data.materials.new(name)
        m.diffuse_color = (*rgb, 1)
        return m

    def paint(o, m):
        o.data.materials.clear()
        o.data.materials.append(m)
        o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
        o.data.update()

    paint(coat, mat("RC_Coat", COAT_RGB))
    for o, (_, rgb) in zip(suit, SUIT):
        paint(o, mat("RC_" + o.name, rgb))
    paint(body, mat("RC_Skin", SKIN_RGB))
    (out / "colours.txt").write_text("coat " + str(COAT_RGB) + "\nskin " + str(SKIN_RGB) + "\n" +
                                     "\n".join(f"{n} {rgb}" for n, rgb in SUIT) + "\n", encoding="utf-8")
    code = ml.body_region_codes(body, MASK[0])
    hid = {i for i, c in enumerate(code) if any(abs(c - h) <= 2.5 for h in MASK)}
    bm = bmesh.new()
    bm.from_mesh(body.data)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.index in hid for v in f.verts)], context="FACES")
    bm.to_mesh(body.data)
    bm.free()

    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light, sh.color_type, sh.show_cavity, sh.show_shadows = "STUDIO", "MATERIAL", True, False
    sh.show_backface_culling = opts.get("cull", "1") == "1"
    res = int(opts.get("res", 900))
    sc.render.resolution_x = sc.render.resolution_y = res
    sc.view_settings.view_transform = "Standard"
    cam = bpy.data.objects.new("RC_Cam", bpy.data.cameras.new("RC_Cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.type = "ORTHO"
    worn = {coat, body, *suit}

    def shoot(name, target, d, width, shown):
        for o in sc.objects:
            o.hide_render = o not in shown and o is not cam
        d = Vector(d).normalized()
        cam.location = Vector(target) + d * 3
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        cam.data.ortho_scale = width
        cam.data.clip_start, cam.data.clip_end = .1, 10
        cam.scale = (-1, 1, 1)                                   # the game's handedness
        sc.render.filepath = str(out / f"{name}.png")
        bpy.ops.render.render(write_still=True)

    rig.data.pose_position = "REST"
    bpy.context.view_layer.update()
    if opts.get("backneck") == "1":
        back_neck(opts, rig, worn - {coat}, shoot)
        print("RENDERED", out)
        return
    if opts.get("only") != "posed":
        for name, target, d, w in VIEWS:
            shoot(name, target, d, w, worn)
        for name, target, d, w in CLOSE:
            shoot("close-" + name, target, d, w, worn)
        for name, d in ALONE:
            shoot(name, (0, 0, 1.0), d, 2.0, {coat})
        shoot("suit-alone-front-no-coat", (0, 0, 1.0), (0, 1, .05), 2.0, worn - {coat})
    if opts.get("poses") or opts.get("closeposes"):
        loops = {(r, t): p for _l, t, r, p in anim_poses.loop_files("HUM_M")}
        skel = anim_poses.Skeleton("HUM_M")
        shading = sl.GameNormals(rig)
        rig.data.pose_position = "POSE"

        def pose_to(pose):
            for pb in rig.pose.bones:
                pb.rotation_mode = "QUATERNION"
                pb.rotation_quaternion = Quaternion((1, 0, 0, 0))
                pb.location = Vector()
                pb.scale = Vector((1, 1, 1))
            r, rest = pose.split(":")
            tag, t = rest.rsplit("-", 1)
            anim_poses.apply(rig, anim_poses.world_deltas(skel, anim_poses.Animation(loops[(r, tag)]), float(t)))
            bpy.context.view_layer.update()

        def head(bone):
            return rig.matrix_world @ rig.pose.bones[bone].head

        for pose in filter(None, opts.get("poses", "").split(",")):
            pose_to(pose)
            root = head("Root_M")
            with shading.shown(list(worn)) as made:
                shown = set(made)
                for view, d in (("front", (0, 1, .08)), ("his-left", (1, .02, .05)), ("three-quarter", (.7, 1, .2)),
                                ("back", (0, -1, .08))):
                    shoot(f"posed-{pose.replace(':', '_')}-{view}", (root.x, root.y, 1.0), d, 2.0, shown)
        # close-ups in a pose: <RIG>:<loop>-<time>:elbow|armpit (both arms)
        for item in filter(None, opts.get("closeposes", "").split(",")):
            pose, kind = item.rsplit(":", 1)
            pose_to(pose)
            tag = pose.replace(":", "_")
            with shading.shown(list(worn)) as made:
                shown = set(made)
                for side, sx, word in (("L", 1, "his-left"), ("R", -1, "his-right")):
                    if kind == "elbow":
                        e = head(f"Elbow_{side}")
                        for view, d in (("outside", (sx, .05, .05)), ("front", (.25 * sx, 1, .1)), ("back", (.25 * sx, -1, .1))):
                            shoot(f"close-posed-{tag}-elbow-{word}-{view}", tuple(e), d, .34, shown)
                    else:                                        # the armpit: below the shoulder joint, toward the side
                        sh = head(f"Shoulder_{side}")
                        t = (sh.x - sx * .03, sh.y, sh.z - .10)
                        for view, d in (("front", (.15 * sx, 1, .05)), ("back", (.15 * sx, -1, .05))):
                            shoot(f"close-posed-{tag}-armpit-{word}-{view}", t, d, .36, shown)
        rig.data.pose_position = "REST"
    print("RENDERED", out)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    main(dict(a.split("=", 1) for a in args if "=" in a))
