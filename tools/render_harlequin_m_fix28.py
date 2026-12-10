"""Harlequin Body Type 2, build 1.0.0.28 review renders: the shirt's wrists (cuff sewn to the sleeve) and the jabot's seat
at the neck, at rest and in posed frames, clay and coloured by piece. Never saves the workbench.

  tools\\bin\\blender.cmd --background <blend> --python-exit-code 1 --python tools/render_harlequin_m_fix28.py --
      out=<folder> [shots=wrist,neck] [res=900] [poses=HUM_M:run-0.37,ELF_M:run-0.50] [head=ELF_M_NKD_Head_A|none] [hide=<piece>,...]
  python tools/render_harlequin_m_fix28.py pair <before folder> <after folder> <out folder>   (system Python, PIL)

Workbench renders (orthographic, Workbench engine, culling off: the suit's shader is two-sided), flipped to the game's
handedness: his left is on the picture's right in a front view. The body is drawn with the regions the top masks in
game removed (Torso, Shoulders, upper and lower arms, decolletage), in a skin colour with an elf's head (the neck is the head's), so what shows of
them is what the game shows. Posed frames are sampled from the game's loops (tools/anim_poses.py); the wrist shots follow the wrist.
"""
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PIECES = ["HQM_Shirt", "HQM_Collar", "HQM_Waistcoat", "HQM_Buttons", "HQM_Cravat",
          "HQM_Trousers", "HQM_Waistband", "HQM_Belt", "HQM_Buckle"]
COLOURS = {"HQM_Shirt": (.35, .3, .7), "HQM_Collar": (.2, .75, .8), "HQM_Waistcoat": (.95, .75, .15),
           "HQM_Buttons": (.6, .45, .25), "HQM_Cravat": (.95, .95, .95)}
MASK = (50, 30, 65, 80, 110, 130)


def pair(before, after, out):
    from PIL import Image, ImageDraw
    before, after, out = Path(before), Path(after), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    n = 0
    for a in sorted(after.glob("*.png")):
        b = before / a.name
        if not b.exists():
            continue
        ia, ib = Image.open(a).convert("RGB"), Image.open(b).convert("RGB")
        im = Image.new("RGB", (ia.width + ib.width + 12, ia.height + 30), (255, 255, 255))
        im.paste(ib, (0, 30))
        im.paste(ia, (ib.width + 12, 30))
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, im.width, 28), fill=(0, 0, 0))
        d.text((8, 8), f"Harlequin BT2 - {a.stem} - left: 1.0.0.27 (before)   right: 1.0.0.28 (after)", fill=(255, 255, 255))
        im.save(out / f"before-after-{a.stem}.png")
        n += 1
    print("paired", n)


def render(opts):
    import bmesh
    import bpy
    from mathutils import Quaternion, Vector
    sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
    sys.path.insert(0, str(ROOT / "tools"))
    import anim_poses
    import meshlib as ml

    out = Path(opts["out"])
    if not out.is_absolute():
        out = ROOT / out
    out.mkdir(parents=True, exist_ok=True)
    shots = opts.get("shots", "wrist,neck").split(",")
    scene = bpy.context.scene
    rig = bpy.data.objects["Armature"]
    body = bpy.data.objects["HUM_M_NKD_Body_A_Mesh"]
    pieces = [bpy.data.objects[n] for n in PIECES]
    code = ml.body_region_codes(body, MASK[0])
    hid = {i for i, c in enumerate(code) if any(abs(c - h) <= 2.5 for h in MASK)}
    bm = bmesh.new()
    bm.from_mesh(body.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.index in hid for v in f.verts)], context="FACES")
    bm.to_mesh(body.data)
    bm.free()
    heads = []
    head = opts.get("head", "ELF_M_NKD_Head_A")       # an elf's head: the user's in-game picture was an elf
    if head != "none":
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(ROOT / f"reference/game/workbench/build-harlequin-m-cravat/heads/{head}.gltf"))
        for o in [o for o in bpy.data.objects if o not in before]:
            if o.type == "MESH" and not o.name.endswith(("LOD1", "LOD2", "LOD3", "LOD4")):
                heads.append(o)
            else:
                o.hide_render = True
        bpy.context.view_layer.update()

    def mat(name, rgb):
        m = bpy.data.materials.new(name)
        m.diffuse_color = (*rgb, 1)
        return m
    CLAY, SKIN, GREY = mat("F_Clay", (.82, .80, .76)), mat("F_Skin", (.85, .45, .40)), mat("F_Grey", (.45, .45, .47))
    PC = {n: mat("F_" + n, c) for n, c in COLOURS.items()}

    def paint(o, m):
        o.data.materials.clear()
        o.data.materials.append(m)
        o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
        o.data.update()

    def colours(by_piece):
        for o in pieces:
            paint(o, PC.get(o.name, GREY) if by_piece else CLAY)
        for o in [body] + heads:
            paint(o, SKIN)

    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light, sh.color_type = "STUDIO", "MATERIAL"
    sh.show_cavity = True
    sh.show_shadows = False
    sh.show_backface_culling = False
    res = int(opts.get("res", 900))
    scene.render.resolution_x = scene.render.resolution_y = res
    scene.view_settings.view_transform = "Standard"
    cam = bpy.data.objects.new("F_Cam", bpy.data.cameras.new("F_Cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.type = "ORTHO"
    on = set(pieces) | {body} | set(heads)
    hide = [h for h in opts.get("hide", "").split(",") if h]       # pieces left out, to see what lies under them
    on -= {bpy.data.objects[h] for h in hide}

    def shoot(name, target, d, scale, near=.1):
        for o in scene.objects:
            o.hide_render = o not in on and o is not cam
        d = Vector(d).normalized()
        cam.location = Vector(target) + d * 3
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        cam.data.ortho_scale = scale
        cam.data.clip_start, cam.data.clip_end = near, 10
        cam.scale = (-1, 1, 1)
        for by_piece in (False, True):
            colours(by_piece)
            scene.render.filepath = str(out / f"{name}{'-pieces' if by_piece else ''}.png")
            bpy.ops.render.render(write_still=True)

    def pose(moves):
        for pb in rig.pose.bones:
            pb.rotation_mode = "QUATERNION"
            pb.rotation_quaternion = Quaternion((1, 0, 0, 0))
            pb.location = Vector()
            pb.scale = Vector((1, 1, 1))
        rig.data.pose_position = "POSE"
        if moves:
            anim_poses.apply(rig, moves)
        bpy.context.view_layer.update()

    def wrist_frame(side):
        """(wrist, the arm's outer side, its back), posed."""
        pb = rig.pose.bones
        w = rig.matrix_world @ pb["Wrist_" + side].head
        e = rig.matrix_world @ pb["Elbow_" + side].head
        a = (w - e).normalized()
        back = Vector((0, -1, 0))
        back = (back - a * back.dot(a)).normalized()
        outer = a.cross(back).normalized()
        if (outer.x > 0) != (side == "L"):
            outer = -outer
        return w - a * 0.025, outer, back

    def wrists(tag):
        for side, nm in (("L", "his-left"), ("R", "his-right")):
            c, outer, back = wrist_frame(side)
            shoot(f"wrist-{nm}-from-behind-{tag}", c, back + outer * 0.15 + Vector((0, 0, .1)), .13)
            shoot(f"wrist-{nm}-outside-{tag}", c, outer + back * 0.2 + Vector((0, 0, .1)), .13)
            shoot(f"wrist-{nm}-back-outside-45-{tag}", c, outer + back, .13)

    if "wrist" in shots:
        pose(None)
        wrists("rest")
        skel = anim_poses.Skeleton("HUM_M")
        files = {lab: path for lab, _t, _r, path in anim_poses.loop_files("HUM_M")}
        for spec in [p for p in opts.get("poses", "").split(",") if p]:
            lab, t = spec.rsplit("-", 1)
            key = lab.split(":", 1)[1] if lab.startswith("HUM_M:") else lab
            anim = anim_poses.Animation(files[key])
            pose(anim_poses.world_deltas(skel, anim, float(t)))
            wrists(spec.replace(":", "-"))
            if "neckposed" in shots:                     # the neck in the same frame: the body's own neck (the
                for o in heads:                          # imported heads are not skinned, so they are left out)
                    o.hide_render = True
                on_ = set(on)
                on.difference_update(heads)
                nk = rig.matrix_world @ rig.pose.bones["Neck_M"].head
                tg = nk + Vector((0, .07, -.02))
                for name, d in (("front", (0, 1, .35)), ("three-quarter-his-right", (-.75, 1, .45)),
                                ("three-quarter-his-right-level", (-.75, 1, .1))):
                    shoot(f"neck-{name}-{spec.replace(':', '-')}", tg, d, .18)
                on.update(on_)
        pose(None)
    if "neck" in shots:
        pose(None)
        rig.data.pose_position = "REST"
        bpy.context.view_layer.update()
        tgt = (0, .07, 1.60)
        # the game's camera stands above the head and looks down at about 20-30 degrees [mine, from the user's screenshot]
        for name, d in (("front", (0, 1, .35)), ("front-level", (0, 1, .02)),
                        ("three-quarter-his-right", (-.75, 1, .45)), ("three-quarter-his-right-level", (-.75, 1, .1)),
                        ("side-his-right", (-1, .35, .3)),
                        ("three-quarter-his-left", (.75, 1, .45)), ("side-his-left", (1, .35, .3)),
                        ("from-above", (0, .5, 1))):
            shoot(f"neck-{name}", tgt, d, .16)
        # a cut-away straight down the centre and through his right side of the jabot's top: what it rests on
        for name, tgt2, d, cut in (("cut-neck-centre-from-his-right", (0, .05, 1.59), (-1, 0, 0), 0.0),
                                   ("cut-neck-his-right-30mm-from-his-right", (-.03, .05, 1.59), (-1, 0, 0), 0.0)):
            dd = Vector(d).normalized()
            for o in scene.objects:
                o.hide_render = o not in on and o is not cam
            cam.location = Vector(tgt2) + dd * 3
            cam.rotation_euler = (-dd).to_track_quat("-Z", "Y").to_euler()
            cam.data.ortho_scale = .12
            cam.data.clip_start, cam.data.clip_end = 3 - cut, 10
            cam.scale = (-1, 1, 1)
            colours(True)
            scene.render.filepath = str(out / f"{name}.png")
            bpy.ops.render.render(write_still=True)
    print("RENDERED", out)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "pair":
        pair(*sys.argv[2:5])
    else:
        args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
        render(dict(a.split("=", 1) for a in args if "=" in a))
