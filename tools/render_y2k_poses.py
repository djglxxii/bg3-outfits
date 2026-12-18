"""Posed review renders of the skinned Y2K jeans-and-sneakers item (stage 4). Never saves.

  blender.cmd --background reference/game/workbench/y2k.blend --python-exit-code 1
      [--python tools/skin_y2k_jeans.py] --python tools/render_y2k_poses.py
      -- outdir=<dir> shots=<pose>:<view>,... [samples=32] [hide=Y2K_Jeans,...] [size=700x900]
         [checker=64: the UV checker, that many squares across the map, instead of clay]
         [textured=<dir>: the stage-6 maps in it, preview_albedo.png, preview_normal.png and preview_pm.png, instead of clay;
          textured_tee=<dir>: the tee's, when the other items are drawn with it;
          textured_acc=<dir>: the frame's and chain's, and the lenses' preview_glass.png on a glass material;
          env=<interior.exr|studio.exr|city.exr|...>: one of Blender's own world lights, so that metal has something to reflect;
          grey=<x>: their albedo replaced by a plain grey, to judge the relief alone] [bg=.5]
         [tee=Y2K_Tee attr=Y2K_Region: the close top drawn white and used by leak= (the Pop Princess covered tee:
          tee=PP_TeeCovered attr=PP_Region)]
         [halfuv=1: UVs rounded to half floats, as the GR2 stores them]
         [items=Y2K_JeansItem,Y2K_Sneakers,Y2K_TeeItem: the collections to draw (default: the jeans item's two);
          head=1: head B as well; head=all: with its eyes, lashes, ears and scalp] [glass=.8: how solid the lenses are drawn]
         [exposure=<stops>] [light=top: the key straight above, as on the sheet, instead of from the left]
         [leak=1: the skin the tee covers at rest (a ray along the face normal meets it within 30 mm, more than 25 mm from an opening) drawn as a red light,
          so any skin coming through shows; prints the red pixels of each picture]

Pose: rest, a name from skinlib's standard, foot or body poses, or <loop>-<seconds> (idle, walk, run, sprint: the game's
HUM_F loops). View: front, back, left, right, fl (front left), fr, bl, br, shoes, shoeside, hips, hipsback, low and, for the tee, chest, chestfl, chestl, chestback, chestbl, pitf, pitb, pits, pitu, tee, full, fullback.
Every mesh is drawn deformed in numpy with its rest normals turned by the blended bone rotations, as the game shades
(skinning.md, "Test in poses"). The body is drawn without the regions the item masks. The workbench is mirror-handed,
so the pictures are flipped left to right. Writes <outdir>/<pose>_<view>.png.
"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import anim_poses  # noqa: E402
import skinlib as sl  # noqa: E402
import texlib as tl  # noqa: E402

opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a and not a.startswith("--"))
OUT = Path(opts["outdir"]).resolve()                       # Blender takes a relative path from the drive root
OUT.mkdir(parents=True, exist_ok=True)
CHECKER = int(opts.get("checker", 0))
TEXTURED = Path(opts["textured"]).resolve() if "textured" in opts else None
TEETEX = Path(opts["textured_tee"]).resolve() if "textured_tee" in opts else TEXTURED
ACCTEX = Path(opts["textured_acc"]).resolve() if "textured_acc" in opts else None
HIDE = set(filter(None, opts.get("hide", "").split(",")))
W_, H_ = (int(x) for x in opts.get("size", "700x900").split("x"))
ITEMS = opts.get("items", "Y2K_JeansItem,Y2K_Sneakers").split(",")
TEE, ATTR = opts.get("tee", "Y2K_Tee"), opts.get("attr", "Y2K_Region")   # another close top: tee=PP_TeeCovered attr=PP_Region
PIECES = [o.name for c in ITEMS for o in bpy.data.collections[c].objects if o.name not in HIDE]
LOOPS = dict(idle="IDLE_Still_Peace_01", walk="LOCO_Walk_F_Peace_01", run="LOCO_Run_F_Peace_01", sprint="LOCO_Sprint_F_Combat_01")
GREEN = dict(feet=150.5, knees=15.0, thighs=184.5)
WHITE, HEADSKIN = (.50, .50, .52), (.62, .46, .38)     # clay, not the tee's white: the form reads
DENIM, SKIN, METAL, LEATHER = (.23, .28, .36), (.62, .46, .38), (.5, .5, .5), (.45, .33, .22)
SHOE = {1: (.8, .78, .74), 2: (.70, .67, .63), 3: (.74, .71, .66), 4: (.70, .67, .62), 5: (.5, .48, .45), 6: (.5, .48, .45), 40: (.86, .85, .83), 41: (.45, .36, .31),
        42: (.45, .36, .31), 43: (.86, .85, .83), 44: (.84, .83, .80), 45: (.45, .36, .31), 46: (.50, .44, .40), 47: (.72, .69, .65), 49: (.86, .86, .84)}
rig = bpy.data.objects["Armature"]
BODY = opts.get("body", "HUM_F")                   # another body: its refitted workbench (tools/refit_y2k.py)
body = bpy.data.objects[f"{BODY}_NKD_Body_A_Mesh"]
BONES = [b.name for b in rig.data.bones]
IX = {b: k for k, b in enumerate(BONES)}
sc = bpy.context.scene
mats_ = {}
LEAK = (1.0, 0.0, 0.0)
FRAME, GOLD, GLASS, EYE = (.14, .13, .125), (.86, .62, .30), (.105, .058, .030), (.8, .8, .79)        # the accessories [mine]
covered = set()
if opts.get("leak") == "1":
    import meshlib as ml
    t_ = ml.tree(*ml.world_mesh(bpy.data.objects[TEE]))
    R_ = body.matrix_world
    tee_ = bpy.data.objects[TEE]
    from mathutils.kdtree import KDTree
    edge = [tee_.matrix_world @ q.center for q, a in zip(tee_.data.polygons, tee_.data.attributes[ATTR].data) if a.value in (64, 65, 66)]
    kd_ = KDTree(len(edge))
    for i, c in enumerate(edge):
        kd_.insert(c, i)
    kd_.balance()
    covered = {p.index for p in body.data.polygons if t_.ray_cast(R_ @ p.center, (R_.to_3x3() @ p.normal).normalized(), 0.03)[0] is not None
               and kd_.find(R_ @ p.center)[2] > 0.025}     # not round the openings, where it shows past the edge anyway


def material(c):
    if c not in mats_:
        m = bpy.data.materials.new("r")
        m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (*c, 1)
        b.inputs["Roughness"].default_value = 0.28 if c in (FRAME, GOLD) else 0.12 if c == GLASS else 0.65
        b.inputs["Metallic"].default_value = 1.0 if c in (FRAME, GOLD) else 0.0
        if c == GLASS:
            b.inputs["Alpha"].default_value = float(opts.get("glass", .8))
        if c == LEAK:
            b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (*c, 1), 3.0
        mats_[c] = m
    return mats_[c]


def checker():
    import uvlib as ul
    if "checker" not in mats_:
        m = ul.checker_material("uvcheck", CHECKER)
        nt = m.node_tree
        tex = next(n for n in nt.nodes if n.type == "TEX_IMAGE")
        b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Roughness"].default_value = 0.8
        nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
        mats_["checker"] = m
    return mats_["checker"]


def textured(folder):
    if folder not in mats_:
        m = bpy.data.materials.new("textured")
        m.use_nodes = True
        nt = m.node_tree
        b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")

        def image(name, space):
            node = nt.nodes.new("ShaderNodeTexImage")
            node.image = bpy.data.images.load(str(folder / f"preview_{name}.png"))
            node.image.colorspace_settings.name = space
            return node
        if "grey" in opts:
            b.inputs["Base Color"].default_value = (*[float(opts["grey"])] * 3, 1)
        else:
            nt.links.new(image("albedo", "sRGB").outputs["Color"], b.inputs["Base Color"])
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nt.links.new(image("normal", "Non-Color").outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
        sep = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(image("pm", "Non-Color").outputs["Color"], sep.inputs[0])
        nt.links.new(sep.outputs[0], b.inputs["Metallic"])
        nt.links.new(sep.outputs[1], b.inputs["Roughness"])
        mats_[folder] = m
    return mats_[folder]


def lens_glass(folder):
    key_ = ("glass", folder)
    if key_ not in mats_:
        m = material(GLASS).copy()
        nt = m.node_tree
        b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        node = nt.nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(str(folder / "preview_glass.png"))
        node.image.colorspace_settings.name = "sRGB"
        node.image.alpha_mode = "CHANNEL_PACKED"
        nt.links.new(node.outputs["Color"], b.inputs["Base Color"])
        nt.links.new(node.outputs["Alpha"], b.inputs["Alpha"])
        mats_[key_] = m
    return mats_[key_]


def prepare(o):
    """A copy to pose, its rest positions, corner normals and weights."""
    c = o.copy()
    c.data = o.data.copy()
    c.name = o.name + "_pose"
    c.parent = None
    c.modifiers.clear()
    c.matrix_world = o.matrix_world
    me = c.data
    if o is body:
        col = me.color_attributes["Color"]
        gone = [p.index for p in me.polygons if any(all(abs(col.data[li].color[1] * 255 - g) < 2.5 for li in p.loop_indices) for g in GREEN.values())]
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.faces[i] for i in gone], context="FACES")
        bm.to_mesh(me)
        bm.free()
    me.materials.clear()
    at = me.attributes.get(ATTR) or me.attributes.get("Y2K_Region")
    slot = {}
    acc = o.name in ("Y2K_GlassesFrame", "Y2K_WaistChain", "Y2K_GlassesLenses")
    maps_of = ACCTEX if acc else TEETEX if o.name == TEE else TEXTURED
    drawn = o.name in PIECES and (CHECKER or maps_of)
    if drawn:
        me.materials.append(checker() if CHECKER else lens_glass(maps_of) if o.name == "Y2K_GlassesLenses" else textured(maps_of))
        me.polygons.foreach_set("material_index", [0] * len(me.polygons))
    for p in me.polygons if not drawn else ():
        if o is body:
            colour = LEAK if p.index in covered else SKIN
        elif o.name == TEE:
            colour = WHITE
        elif o.name.startswith("HUM_F_NKD_Head"):
            colour = EYE if "Eyes_" in o.name or "Tearline" in o.name else HEADSKIN
        elif o.name.startswith("Y2K_GlassesFrame") or o.name.endswith("_Frame"):
            colour = FRAME
        elif o.name.startswith("Y2K_GlassesLenses") or o.name.endswith("_Lens"):
            colour = GLASS
        elif o.name.startswith("Y2K_WaistChain") or o.name.endswith("_Chain"):
            colour = GOLD
        elif o.name.startswith("Y2K_Sneaker"):
            colour = SHOE.get(at.data[p.index].value, (.5, .5, .5))
        else:
            colour = METAL if o.name in ("Y2K_Button", "Y2K_Rivets") else LEATHER if o.name == "Y2K_Patch" else DENIM
        if colour not in slot:
            me.materials.append(material(colour))
            slot[colour] = len(me.materials) - 1
        p.material_index = slot[colour]
    if opts.get("halfuv") == "1" and o.name in PIECES:         # LSLib writes UVs as half floats, v counted down
        uv = np.empty(len(me.loops) * 2, np.float32)
        me.uv_layers.active.data.foreach_get("uv", uv)
        uv = uv.reshape(-1, 2)
        uv[:, 1] = 1 - uv[:, 1]
        uv = uv.astype(np.float16).astype(np.float32)
        uv[:, 1] = 1 - uv[:, 1]
        me.uv_layers.active.data.foreach_set("uv", uv.ravel())
    sc.collection.objects.link(c)
    if "Lens" in o.name:                                    # blended glass: the skin behind it keeps its light
        c.visible_shadow = c.visible_diffuse = False
    R = o.matrix_world
    P = np.array([tuple(R @ v.co) for v in me.vertices])
    N = np.array([tuple((R.to_3x3() @ Vector(n.vector)).normalized()) for n in me.corner_normals])
    LV = np.array([lp.vertex_index for lp in me.loops])
    names = {g.index: g.name for g in o.vertex_groups}
    W = np.zeros((len(P), len(BONES)))
    for v in me.vertices:
        for g in v.groups:
            if names[g.group] in IX and g.weight > 0:
                W[v.index, IX[names[g.group]]] = g.weight
    W[W.sum(1) < 0.5, IX["Head_M"]] = 1                     # head B's face bones are not in the body's rig
    W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
    c.matrix_world.identity()
    return dict(o=c, P=P, N=N, LV=LV, W=W)


if "Y2K_JeansItem" not in ITEMS:
    GREEN = {}
POSED = [prepare(bpy.data.objects[n]) for n in PIECES] + [prepare(body)]
if "head" in opts:
    old = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(ROOT / "reference/game/workbench/build-aerobics-sweatbands/heads/HUM_F_NKD_Head_B.gltf"))
    for ho in [o for o in bpy.data.objects if o not in old and o.type == "MESH" and "LOD" not in o.name and o.name.startswith("HUM_F_NKD_Head_B") and "Mouth" not in o.name]:
        if opts["head"] == "all" or ho.name.startswith("HUM_F_NKD_Head_B_Mesh"):
            POSED.append(prepare(ho))
for o in sc.objects:
    o.hide_render = o not in [q["o"] for q in POSED]
    for m in o.modifiers:
        m.show_viewport = False
POSES = {"rest": []}
for d in (sl.standard_poses(rig), sl.foot_poses(rig), sl.body_poses(rig), sl.upper_poses(rig)):
    POSES.update(d)
skel = anim_poses.Skeleton(BODY)
ANIMS = {}


def mats(pose):
    if pose in POSES:
        return sl.bone_mats(rig, POSES[pose], BONES)
    tag, t = pose.rsplit("-", 1)
    if tag not in ANIMS:
        rg, tg = tag.split(":") if ":" in tag else (BODY, tag)      # ELF_F:run: another set that wears the mesh
        ANIMS[tag] = anim_poses.Animation(ROOT / f"reference/game/anims/{rg}_Rig_DFLT_{LOOPS[tg]}.dae")
    return sl.game_mats(anim_poses.world_deltas(skel, ANIMS[tag], float(t)), BONES)


sc.render.engine = "CYCLES"
tl.cycles_device(sc)
sc.cycles.samples = int(opts.get("samples", 32))
sc.cycles.use_denoising = True
sc.view_settings.view_transform = "Standard"
sc.view_settings.exposure = float(opts.get("exposure", 0))
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W_, H_, 100
world = bpy.data.worlds.new("w")
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value, bg.inputs[1].default_value = (*[float(opts.get("bg", .5))] * 3, 1), 0.8
if "env" in opts:
    sky = world.node_tree.nodes.new("ShaderNodeTexEnvironment")
    sky.image = bpy.data.images.load(str(next(Path(bpy.utils.resource_path("LOCAL")).rglob("world/" + opts["env"]))))
    world.node_tree.links.new(sky.outputs["Color"], bg.inputs[0])
    bg.inputs[1].default_value = float(opts.get("envpower", 1.0))
sc.world = world
key = bpy.data.objects.new("key", bpy.data.lights.new("key", "AREA"))
key.data.energy, key.data.size = float(opts.get("key", 60)), 1.2
sc.collection.objects.link(key)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.type = "ORTHO"
# view: direction to the camera, what it aims at (bone heads, mean), offset, height of the picture (m)
LEG = ("Root_M", "Ankle_L", "Ankle_R")
VIEWS = dict(front=((0, 1, .08), LEG, (0, 0, .12), 1.35), back=((0, -1, .08), LEG, (0, 0, .12), 1.35), left=((1, 0, .06), LEG, (0, 0, .12), 1.35),
             right=((-1, 0, .06), LEG, (0, 0, .12), 1.35), fl=((.7, .75, .1), LEG, (0, 0, .12), 1.35), fr=((-.7, .75, .1), LEG, (0, 0, .12), 1.35),
             bl=((.7, -.75, .1), LEG, (0, 0, .12), 1.35), br=((-.7, -.75, .1), LEG, (0, 0, .12), 1.35),
             shoes=((.75, .65, .25), ("Ankle_L", "Toes_L"), (0, 0, .03), .42), shoeside=((1, .05, .12), ("Ankle_L", "Toes_L"), (0, 0, .03), .42),
             shoer=((-.75, .65, .25), ("Ankle_R", "Toes_R"), (0, 0, .03), .42),
             shoeback=((.5, -.85, .25), ("Ankle_L", "Toes_L"), (0, 0, .05), .50), shoebackr=((-.5, -.85, .25), ("Ankle_R", "Toes_R"), (0, 0, .05), .50),
             shoein=((-.75, .65, .25), ("Ankle_L", "Toes_L"), (0, 0, .03), .42), shoetop=((.15, .75, .9), ("Ankle_L", "Toes_L"), (0, .05, .0), .36),
             hips=((.35, .9, .15), ("Root_M",), (0, 0, 0), .55), hipsback=((.4, -.9, .15), ("Root_M",), (0, 0, -.03), .55),
             hipsl=((1, .1, .1), ("Root_M",), (0, 0, -.05), .60), kneel=((1, .05, .05), ("Knee_L",), (0, 0, 0), .60), kneer=((-1, .05, .05), ("Knee_R",), (0, 0, 0), .60),
             pocket=((.5, .85, .15), ("Root_M",), (.12, .08, 0), .26), pocketr=((-.5, .85, .15), ("Root_M",), (-.12, .08, 0), .26),
             fly=((0, 1, .1), ("Root_M",), (0, .1, -.03), .30), seat=((.1, -1, .1), ("Root_M",), (0, -.1, -.08), .40),
             hipsr=((-1, .1, .1), ("Root_M",), (0, 0, -.1), .60), hipsbr=((-.6, -.8, .2), ("Root_M",), (0, 0, -.1), .55), hipsbl=((.6, -.8, .2), ("Root_M",), (0, 0, -.1), .55),
             low=((.3, .7, -.6), ("Root_M",), (0, 0, -.1), .55),
             top=((0, 1, .1), ("Root_M",), (0, .05, .0), .42), topback=((0, -1, .1), ("Root_M",), (0, -.05, .0), .42),
             cargo=((1, .12, .1), ("Knee_L", "Hip_L"), (.1, 0, -.06), .34), cargofl=((.8, .65, .1), ("Knee_L", "Hip_L"), (.1, 0, -.06), .40),
             kneef=((.25, 1, .1), ("Knee_L",), (0, 0, 0), .40), kneeb=((.25, -1, .1), ("Knee_L",), (0, 0, 0), .40),
             hem=((.65, .75, .2), ("Ankle_L",), (0, 0, .06), .42), hemside=((1, .05, .1), ("Ankle_L",), (0, 0, .06), .42), hemback=((.3, -.95, .15), ("Ankle_L",), (0, 0, .06), .42),
             button=((.1, 1, .05), ("Root_M",), (.02, .1, .075), .14), seamhip=((1, .15, .05), ("Root_M",), (.1, 0, 0), .24),
             bpocket=((.35, -1, .1), ("Root_M",), (.07, -.1, 0), .24), badge=((-.35, -1, .45), ("Root_M",), (-.087, -.07, .098), .085),
             badgem=((-.2, -1, .25), ("Root_M",), (-.05, -.07, .07), .24), weave=((.3, 1, .05), ("Hip_L",), (.0, .1, -.22), .10),
             full=((.4, .9, .1), ("Root_M",), (0, 0, -.06), 1.95), fullback=((.5, -.85, .1), ("Root_M",), (0, 0, -.06), 1.95),
            tee=((.45, .9, .12), ("Chest_M", "Spine1_M"), (0, 0, -.02), .75), chest=((0, 1, .06), ("Chest_M", "Spine2_M"), (0, 0, .02), .58),
            chestfl=((.75, .7, .12), ("Chest_M", "Spine2_M"), (0, 0, .02), .58), chestl=((1, .05, .06), ("Chest_M", "Spine2_M"), (0, 0, .02), .58),
            chestback=((0, -1, .1), ("Chest_M", "Spine2_M"), (0, 0, .04), .58), chestbl=((.7, -.75, .12), ("Chest_M", "Spine2_M"), (0, 0, .04), .58),
            chestr=((-1, .05, .06), ("Chest_M", "Spine2_M"), (0, 0, .02), .58), chestbr=((-.7, -.75, .12), ("Chest_M", "Spine2_M"), (0, 0, .04), .58),
            pitf=((.45, 1, .05), ("Shoulder_L",), (0, .02, -.08), .30), pitb=((.5, -1, .05), ("Shoulder_L",), (0, -.02, -.08), .30),
            pits=((1, .15, -.1), ("Shoulder_L",), (0, 0, -.08), .30), pitu=((.6, .4, -.8), ("Shoulder_L",), (0, 0, -.06), .30),
            pitfr=((-.45, 1, .05), ("Shoulder_R",), (0, .02, -.08), .30), pitbr=((-.5, -1, .05), ("Shoulder_R",), (0, -.02, -.08), .30),
            waist=((0, 1, .08), ("Spine1_M",), (0, .05, .0), .40), waistfl=((.7, .75, .1), ("Spine1_M",), (0, 0, .0), .42), waistl=((1, .1, .08), ("Spine1_M",), (0, 0, .0), .40),
            waistr=((-1, .1, .08), ("Spine1_M",), (0, 0, .0), .40), waistb=((.15, -1, .1), ("Spine1_M",), (0, 0, .02), .40),
            waistc=((.3, 1, .08), ("Spine1_M",), (.04, .1, -.01), .17), waists=((1, .35, .1), ("Spine1_M",), (.1, .04, .01), .17),
            facef=((0, 1, .05), ("Head_M",), (0, .06, .05), .34), facefl=((.7, .75, .08), ("Head_M",), (0, .04, .05), .34), facel=((1, .02, .04), ("Head_M",), (0, .02, .05), .34),
            gl_front=((0, 1, .0), (), (0, .09, 1.712), .175), gl_fl=((.6, .8, .1), (), (.02, .07, 1.712), .16), gl_knob=((.55, .8, .05), (), (.064, .092, 1.712), .04), gl_pad=((.3, .9, -.25), (), (.008, .097, 1.706), .05), gl_hook=((1, -.3, .2), (), (.075, -.008, 1.718), .08), gl_arm=((1, .1, .1), (), (.073, .05, 1.718), .12), ch_macro=((.1, 1, .12), (), (.03, .115, 1.139), .05),
            shoulder=((.6, .6, .7), ("Shoulder_L",), (0, 0, -.02), .32), nape=((.2, -.8, .7), ("Neck_M",), (0, 0, -.02), .34), neck=((.2, .9, .35), ("Neck_M",), (0, 0, -.03), .34),
            sheettile=((0, 1, 0), (), (0, 0, 1.3856), .365), sheetback=((0, -1, 0), (), (0, 0, 1.394), .353),
            sheetl=((1, 0, 0), (), (0, .03, 1.385), .365), sheetr=((-1, 0, 0), (), (0, .03, 1.385), .365),
            teehem=((.25, 1, .1), (), (.02, .13, 1.283), .13), teeneck=((.15, 1, .45), (), (.02, .045, 1.505), .13), teecuff=((.75, .7, .15), (), (.205, -.01, 1.425), .15),
            teeknit=((.35, 1, .1), (), (.06, .13, 1.40), .055), teevee=((.1, -1, .45), (), (0, -.085, 1.522), .15), teeside=((1, .15, .05), (), (.12, 0, 1.31), .17),
            tile=((.9, .41, .16), ("Ankle_L", "Toes_L"), (0, 0, .06), .40), sole=((.25, .1, -1), ("Ankle_L", "Toes_L"), (0, 0, 0), .40))
for shot in opts["shots"].split(","):
    pose, view = shot.split(":")
    X = mats(pose)
    for q in POSED:
        V = sl.deform(q["P"], q["W"], X)
        me = q["o"].data
        me.vertices.foreach_set("co", V.ravel())
        me.normals_split_custom_set(sl.deform_normals(q["N"], q["W"][q["LV"]], X).tolist())
        me.update()
    d, aim, off, height = VIEWS[view]
    at = np.array(off) + (np.mean([X[IX[b]][:3, :3] @ np.array(rig.matrix_world @ rig.data.bones[b].head_local) + X[IX[b]][:3, 3] for b in aim], axis=0) if aim else 0)
    t, d = Vector(at), Vector(d).normalized()
    cam.data.ortho_scale = height * max(W_ / H_, 1.0) if W_ >= H_ else height
    cam.location = t + d * 3.0
    cam.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    right = Vector((0, 0, 1)).cross(d).normalized()
    key.location = t + d * 1.1 + Vector((0, 0, 2.0)) if opts.get("light") == "top" else t + d * 1.6 - right * 1.2 + Vector((0, 0, 1.4))
    key.rotation_euler = (t - key.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = str(OUT / f"{pose}_{view}.png")
    bpy.ops.render.render(write_still=True)
    n = ""
    if covered:
        im = bpy.data.images.load(sc.render.filepath)
        a = np.array(im.pixels[:]).reshape(-1, 4)
        n = f"red pixels {int(((a[:, 0] > .75) & (a[:, 1] < .3) & (a[:, 2] < .3)).sum())} of {len(a)}"
        bpy.data.images.remove(im)
    print("OUT", sc.render.filepath, n)
