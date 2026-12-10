"""Review renders of the Harlequin Body Type 2 monocle (tools/create_harlequin_m_monocle.py) on a head over our suit.
Never saves the workbench.

  tools\\bin\\blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/render_harlequin_m_monocle.py -- out=<folder> [mode=clay|tex] [res=900]
      [poses=HUM_M:idle-1.15,HUM_M:sprint-0.27,...] [heads=HUM_M_NKD_Head_A,ELF_M_NKD_Head_B,TIF_M_NKD_Head_E]

The workbench has no head: the first of `heads` is imported for the run (tools/check_harlequin_m_monocle_poses.py,
import_head(): its face bones folded into Head_M), the others are shown one at a time for their own front and
three-quarter. mode=clay (workbench): one colour per piece (rim gold, lens pale blue drawn see-through, cord dark blue,
knot red, end green; the suit pieces their own colours, the head and body skin; a key is written to <out>/colours.txt),
back faces culled (the item's shader is two-sided: culled renders show only the outward faces; the cord's cards are
drawn both sides in game). mode=tex (Cycles): the monocle on its preview maps
(reference/game/workbench/build-harlequin-m-tex-monocle, tools/texture_harlequin_m_monocle.py) with the lens as clear
glass of its preview's alpha, the suit on its own previews (build-harlequin-m-tex-suit), the skin plain.

Views: front, both three-quarters, both sides (head and shoulders); close-ups of the eye (front, his right side, from
above) and of the cord where it passes the collar (front, side, three-quarter); the monocle alone (front, side, back);
the same front and three-quarter on the other heads; posed frames (game normals, skinlib.GameNormals) front and
three-quarter. Renders are flipped to the game's handedness (his left on the picture's right in a front view);
workbench axes: +x his left, +y front, z up. The monocle sits at x < 0: the eye Larian's head rig names eye_r.
"""
import math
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
from check_harlequin_m_monocle_poses import import_head  # noqa: E402

BODY = "HUM_M_NKD_Body_A_Mesh"
MONO = [("HQM_Monocle", (.85, .65, .18)), ("HQM_Monocle_Lens", (.65, .85, .95)), ("HQM_MonocleCord", (.12, .14, .35)),
        ("HQM_MonocleKnot", (.85, .20, .15)), ("HQM_MonocleEnd", (.20, .70, .25))]
SUIT = [("HQM_Shirt", (.55, .52, .70)), ("HQM_Collar", (.45, .80, .85)), ("HQM_Waistcoat", (.95, .80, .35)),
        ("HQM_Buttons", (.60, .45, .25)), ("HQM_Cravat", (.97, .97, .97))]
SKIN = (.72, .58, .50)
MASK = (50, 30, 65, 80, 110, 130, 185, 15, 36, 150)
TEX = ROOT / "reference/game/workbench/build-harlequin-m-tex-monocle"
TEX_SUIT = ROOT / "reference/game/workbench/build-harlequin-m-tex-suit"
EYE = (-0.034, 0.125, 1.814)              # about the lens (moved with the seat on load)
CORD_AT = (-0.067, 0.095, 1.62)
# name, target, direction to the camera, width (m)
VIEWS = [("front", None, (0, 1, .05), .42), ("three-quarter-his-right", None, (-.8, 1, .12), .42),
         ("three-quarter-his-left", None, (.8, 1, .12), .42), ("side-his-right", None, (-1, .02, .05), .42),
         ("side-his-left", None, (1, .02, .05), .42)]
EYE_VIEWS = [("close-eye-front", (0, 1, .02), .09), ("close-eye-his-right-side", (-1, .15, .02), .09),
             ("close-eye-from-above", (-.1, .5, 1), .09), ("close-eye-three-quarter", (-.6, 1, .1), .09)]
CORD_VIEWS = [("close-cord-collar-front", (0, 1, .05), .16), ("close-cord-collar-his-right-side", (-1, .1, .05), .16),
              ("close-cord-collar-three-quarter", (-.6, 1, .15), .16), ("close-cord-collar-from-above", (-.2, .6, 1), .16)]


def lens_centre():
    o = bpy.data.objects["HQM_Monocle_Lens"]
    P = [o.matrix_world @ v.co for v in o.data.vertices]
    return sum(P, Vector()) / len(P)


def cut_body(body):
    code = ml.body_region_codes(body, MASK[0])
    hid = {i for i, c in enumerate(code) if any(abs(c - h) <= 2.5 for h in MASK)}
    bm = bmesh.new()
    bm.from_mesh(body.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.index in hid for v in f.verts)], context="FACES")
    bm.to_mesh(body.data)
    bm.free()


def clay_mat(name, rgb, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, alpha)
    return m


def tex_mat(name, d, glass=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")

    def image(path, colour):
        node = nt.nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(str(path))
        node.image.colorspace_settings.name = "sRGB" if colour else "Non-Color"
        node.image.alpha_mode = "CHANNEL_PACKED"
        return node
    if glass:
        g = image(d / "preview_glass.png", True)
        nt.links.new(g.outputs["Color"], bsdf.inputs["Base Color"])
        nt.links.new(g.outputs["Alpha"], bsdf.inputs["Alpha"])
        bsdf.inputs["Roughness"].default_value = 0.1
        bsdf.inputs["IOR"].default_value = 1.0          # no refraction: the game's glass is a blended film
        return m
    alb, nor, pm = image(d / "preview_albedo.png", True), image(d / "preview_normal.png", False), image(d / "preview_pm.png", False)
    nt.links.new(alb.outputs["Color"], bsdf.inputs["Base Color"])
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(pm.outputs["Color"], sep.inputs[0])
    nt.links.new(sep.outputs[0], bsdf.inputs["Metallic"])
    nt.links.new(sep.outputs[1], bsdf.inputs["Roughness"])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(nor.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def paint(o, m):
    o.data.materials.clear()
    o.data.materials.append(m)
    o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
    o.data.update()


def main(opts):
    out = Path(opts["out"])
    out = out if out.is_absolute() else ROOT / out
    out.mkdir(parents=True, exist_ok=True)
    mode = opts.get("mode", "clay")
    sc = bpy.context.scene
    rig = bpy.data.objects["Armature"]
    rig.data.pose_position = "REST"
    body = bpy.data.objects[BODY]
    mono = [bpy.data.objects[n] for n, _ in MONO]
    suit = [bpy.data.objects[n] for n, _ in SUIT]
    head_names = opts.get("heads", "HUM_M_NKD_Head_A,ELF_M_NKD_Head_B,TIF_M_NKD_Head_E").split(",")
    heads = [import_head(h, rig) for h in head_names]
    cut_body(body)
    if mode == "clay":
        for o, (_, rgb) in zip(mono, MONO):
            paint(o, clay_mat("RM_" + o.name, rgb, .35 if o.name.endswith("_Lens") else 1.0))
        for o, (_, rgb) in zip(suit, SUIT):
            paint(o, clay_mat("RM_" + o.name, rgb))
        for o in (body, *heads):
            paint(o, clay_mat("RM_skin_" + o.name, SKIN))
        (out / "colours.txt").write_text("\n".join(f"{n} {rgb}" for n, rgb in MONO + SUIT) + f"\nskin {SKIN}\n",
                                         encoding="utf-8")
        sc.render.engine = "BLENDER_WORKBENCH"
        sh = sc.display.shading
        sh.light, sh.color_type, sh.show_cavity, sh.show_shadows = "STUDIO", "MATERIAL", True, False
        sh.show_backface_culling = True
        sh.show_xray = False
    else:
        mt = tex_mat("RT_monocle", TEX)
        for o in mono:
            paint(o, tex_mat("RT_glass", TEX, glass=True) if o.name.endswith("_Lens") else mt)
        ms = tex_mat("RT_suit", TEX_SUIT)
        for o in suit:
            paint(o, ms)
        skin = bpy.data.materials.new("RT_skin")
        skin.use_nodes = True
        b = next(x for x in skin.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (0.45, 0.33, 0.26, 1)
        b.inputs["Roughness"].default_value = 0.55
        for o in (body, *heads):
            paint(o, skin)
        sc.render.engine = "CYCLES"
        import texlib as tl
        tl.cycles_device(sc)
        sc.cycles.samples = int(opts.get("samples", 64))
        sc.cycles.use_denoising = False
        world = bpy.data.worlds.new("RT_world")
        world.use_nodes = True
        bg = next(x for x in world.node_tree.nodes if x.type == "BACKGROUND")
        hdr = Path(bpy.utils.system_resource("DATAFILES", path="studiolights/world")) / "interior.exr"
        if hdr.exists():                                # metal needs something to reflect (references/accessories.md §7)
            env = world.node_tree.nodes.new("ShaderNodeTexEnvironment")
            env.image = bpy.data.images.load(str(hdr))
            world.node_tree.links.new(env.outputs["Color"], bg.inputs[0])
            bg.inputs[1].default_value = 1.0
        else:
            bg.inputs[0].default_value = (0.9, 0.9, 0.9, 1)
            bg.inputs[1].default_value = 0.6
        sc.world = world
        sd = bpy.data.lights.new("RT_sun", "SUN")
        sd.energy, sd.angle = 2.5, math.radians(4)
        sun = bpy.data.objects.new("RT_sun", sd)
        sun.rotation_euler = (math.radians(50), 0, math.radians(-30))
        sc.collection.objects.link(sun)
    sc.view_settings.view_transform = "Standard"
    res = int(opts.get("res", 900))
    sc.render.resolution_x = sc.render.resolution_y = res
    cam = bpy.data.objects.new("RM_Cam", bpy.data.cameras.new("RM_Cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.type = "ORTHO"
    lights = {o for o in sc.objects if o.type == "LIGHT"}

    def shoot(name, target, d, width, shown):
        for o in sc.objects:
            o.hide_render = o not in shown and o is not cam and o not in lights
        d = Vector(d).normalized()
        cam.location = Vector(target) + d * 2
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        cam.data.ortho_scale = width
        cam.data.clip_start, cam.data.clip_end = .05, 5
        cam.scale = (-1, 1, 1)                                   # the game's handedness
        sc.render.filepath = str(out / f"{name}.png")
        bpy.ops.render.render(write_still=True)

    bpy.context.view_layer.update()
    eye = lens_centre()
    cord_at = Vector(CORD_AT)
    head0 = heads[0]
    worn = {body, head0, *suit, *mono}
    pre = "" if mode == "clay" else "tex-"
    if "views" in opts:                                   # a named few: name=kind (see SIX)
        six = {"front": ("upper", (0, 1, .05), .42, "worn"), "three-quarter-monocle-side": ("upper", (-.8, 1, .12), .42, "worn"),
               "side-monocle-side": ("upper", (-1, .02, .05), .42, "worn"), "close-eye": ("eye", (-.35, 1, .08), .09, "worn"),
               "close-cord-collar": ("cord", (-.3, 1, .1), .17, "worn"), "monocle-alone": ("mid", (-.25, 1, .05), .26, "mono")}
        at = dict(upper=Vector((0, .03, 1.66)), eye=eye, cord=cord_at, mid=(eye + cord_at) / 2)
        for name in opts["views"].split(","):
            t, d, w, who = six[name]
            shoot(pre + name, at[t], d, w, worn if who == "worn" else set(mono))
        print("RENDERED", out)
        return
    if opts.get("only") != "posed":
        upper = (0, .03, 1.66)
        for name, _, d, w in VIEWS:
            shoot(pre + name, upper, d, w, worn)
        for name, d, w in EYE_VIEWS:
            shoot(pre + name, eye, d, w, worn)
        for name, d, w in CORD_VIEWS:
            shoot(pre + name, cord_at, d, w, worn)
        if mode == "clay":
            mid = (eye + cord_at) / 2
            for name, d in (("monocle-alone-front", (0, 1, .02)), ("monocle-alone-his-right-side", (-1, .05, .02)),
                            ("monocle-alone-back", (0, -1, .02)), ("monocle-alone-three-quarter", (-.6, 1, .1))):
                shoot(name, mid, d, .26, set(mono))
            shoot("close-monocle-alone-front", eye, (0, 1, .02), .07, set(mono))
            shoot("close-monocle-alone-back", eye, (0, -1, .02), .07, set(mono))
            shoot("close-knot-and-end", cord_at + Vector((0, 0, -.015)), (0, 1, .05), .03, set(mono))
        for h in heads[1:]:
            tag = h.name.replace("check_head_", "")
            for name, d in (("front", (0, 1, .05)), ("three-quarter-his-right", (-.8, 1, .12))):
                shoot(f"{pre}{tag}-{name}", upper, d, .42, (worn - {head0}) | {h})
            shoot(f"{pre}{tag}-close-eye-three-quarter", eye, (-.6, 1, .1), .09, (worn - {head0}) | {h})
    poses = [p for p in opts.get("poses", "").split(",") if p]
    if poses:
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
                with shading.shown(list(worn)) as made:
                    shown = set(made)
                    for view, d in (("front", (0, 1, .05)), ("three-quarter-his-right", (-.8, 1, .12)),
                                    ("side-his-right", (-1, .05, .05))):
                        shoot(f"{pre}posed-{pose.replace(':', '_')}-{view}", (nk.x, nk.y + .03, nk.z + .02), d, .40, shown)
        finally:
            rig.data.pose_position = "REST"
    print("RENDERED", out)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    main(dict(a.split("=", 1) for a in args if "=" in a))
