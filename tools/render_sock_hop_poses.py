"""Posed review renders of the skinned Sock Hop dress, or with item=SH_ShoesItem mask=150,36,15 the shoes and socks
(stage 4); the dress's views include its scarf (neck, neckl, neckfl, neckbl, neckback, neckbelow, ends). Never saves.

  blender.cmd --background reference/game/workbench/sock-hop.blend --python-exit-code 1
      [--python tools/skin_sock_hop_dress.py] --python tools/render_sock_hop_poses.py
      -- outdir=<dir> shots=<pose>:<view>,... [samples=32] [size=700x900] [hide=SH_Skirt,...] [head=1] [free=0] [bare=1] [petticoat=1]
         [checker=64] [albedo=<png>] [textured=<dir>] [denoise=0] [item=SH_DressItem] [mask=185] [two_sided=0]

item: the workbench collection to draw, or several (item=MP_Top,MP_Wraps,MP_Boots for a whole outfit); mask: the body's
region codes the items hide (185 Thighs for the dress; the shoes hide
feet 150, shins 36 and knees 15, docs/windows-workflow.md).
It draws other outfits' workbenches too: the Mosh Pit boots with item=MP_Boots mask=150 head=1
colour=MP_BootUpper:.04/.04/.045,... (colour=<object>:r/g/b sets a piece's clay colour; grey otherwise);
atlas=item puts checker=, albedo= or textured= on every piece of item (the Sock Hop pieces otherwise).
textured_<collection>=<dir> gives one collection's pieces their own stage-6 previews, so a whole outfit is drawn with each
item's maps (item=MP_Top,MP_Wraps,MP_Boots textured_MP_Top=<top's dir> textured_MP_Wraps=... textured_MP_Boots=...).

Pose: rest, a name from skinlib's standard, body or upper poses, or <loop>-<seconds> (idle, walk, run, sprint: the game's
HUM_F loops; or one of tools/cloth_cover.py's, such as sneak or sit_ground). View: one of VIEWS below. Every mesh is drawn deformed in numpy with its rest normals turned by the blended bone
rotations, as the game shades (skinning.md, "Test in poses"); the body without its Thighs region, as the dress masks it. The
skirt is drawn whole in its skinned shape, which in game is only what the cloth is driven toward below the held part; free=0
draws only its held part. Its petticoat (the inside) is left out unless petticoat=1: the game culls it from outside, and every
material here is one-sided as the game's are. Clay colours, not the dress's; checker=<cells> draws the stage-5 UV checker
(uvlib.checker_material) on every piece in the atlas instead (run it on the UV preview copy), and albedo=<png> an sRGB colour
atlas (tools/texture_sock_hop_dress.py --design); textured=<dir> the stage-6 previews in it (preview_albedo.png with the cut-outs in
its alpha, cut at 0.5; preview_normal.png; preview_pm.png's metalness and roughness). denoise=0 turns Cycles' denoiser off:
it smooths a fine knit or pile away, which the game draws (give it more samples). two_sided=1 draws back faces too, as the
shoes' CHAR_BASE_AlphaTest_2S shader does (the ruffle seen from below, through its holes). view_<name>=dx/dy/dz:bone:ox/oy/oz:height
adds a view for the run (camera direction, the bone it aims at, an offset from it in m, the frame's height in m).
Writes <outdir>/<pose>_<view>.png.
"""
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import anim_poses  # noqa: E402
import meshlib as ml  # noqa: E402
import skinlib as sl  # noqa: E402
import texlib as tl  # noqa: E402
import uvlib as ul  # noqa: E402

opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a and not a.startswith("--"))
OUT = Path(opts["outdir"]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
HIDE = set(filter(None, opts.get("hide", "").split(",")))
W_, H_ = (int(x) for x in opts.get("size", "700x900").split("x"))
BARE = opts.get("bare") == "1"                 # the bare body, Thighs and all: the baseline for what the body does on its own
ITEMS = opts.get("item", "SH_DressItem").split(",")
PIECES = [] if BARE else [o.name for c in ITEMS for o in bpy.data.collections[c].objects if o.name not in HIDE]
MASK = [int(c) for c in opts.get("mask", "185").split(",")]
LOOPS = dict(idle="IDLE_Still_Peace_01", walk="LOCO_Walk_F_Peace_01", run="LOCO_Run_F_Peace_01", sprint="LOCO_Sprint_F_Combat_01")
COLOUR = {"SH_Top": (.80, .45, .55), "SH_Collar": (.85, .85, .86), "SH_CollarFur": (.90, .90, .91), "SH_Belt": (.07, .07, .075), "SH_Buckle": (.20, .20, .21),
          "SH_Skirt": (.10, .09, .11), "SH_Bloomers": (.82, .82, .84), "SH_Thigh_Skin": (.62, .46, .38),
          "SH_ShoeUpper": (.035, .035, .04), "SH_ShoeSole": (.09, .09, .10), "SH_ShoeStrap": (.03, .03, .035),
          "SH_ShoeBuckle": (.75, .62, .38), "SH_Sock": (.88, .88, .90), "SH_Leg_Skin": (.62, .46, .38),
          "SH_ScarfBand": (.20, .18, .21), "SH_ScarfKnot": (.26, .22, .26), "SH_ScarfEnds": (.20, .18, .21)}
COLOUR.update({k: tuple(float(x) for x in v.split("/")) for k, v in (e.split(":") for e in opts.get("colour", "").split(",") if e)})
PETTICOAT, SKIN, HEADSKIN = (.70, .70, .72), (.62, .46, .38), (.62, .46, .38)
CHECKER = int(opts.get("checker", 0))          # stage 5: cells across the atlas
ALBEDO = opts.get("albedo")                     # stage 6: a colour atlas (absolute path)
TEXTURED = Path(opts["textured"]).resolve() if "textured" in opts else None    # stage 6: the composed maps' previews
TEXTURED_BY = {o.name: Path(v).resolve() for k, v in opts.items() if k.startswith("textured_")   # one collection's own
               for o in bpy.data.collections[k[len("textured_"):]].objects}
TWO_SIDED = opts.get("two_sided", "0") == "1"   # the 2S shader's back faces
ATLAS = {"SH_Top", "SH_Collar", "SH_CollarFur", "SH_Belt", "SH_Buckle", "SH_Skirt", "SH_Bloomers", "SH_ScarfBand", "SH_ScarfKnot", "SH_ScarfEnds",      # the thigh skin keeps the body's UVs
         "SH_ShoeUpper", "SH_ShoeSole", "SH_ShoeStrap", "SH_ShoeBuckle", "SH_Sock"}                    # the shoes' atlas; the leg skin the body's
if "atlas" in opts:                              # atlas=item: every piece of the drawn item; or a list of pieces
    ATLAS = set(PIECES) if opts["atlas"] == "item" else set(opts["atlas"].split(","))
rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BONES = [b.name for b in rig.data.bones]
IX = {b: k for k, b in enumerate(BONES)}
sc = bpy.context.scene
mats_ = {}


def material(c):
    """Clay, one-sided as the game draws it: back faces are see-through, so the petticoat (the skirt's faces again, wound
    inward on the same places) shows only from inside."""
    if c not in mats_:
        m = ul.checker_material("checker", CHECKER) if c == "checker" else bpy.data.materials.new("r")
        m.use_nodes = True
        nt = m.node_tree
        b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        surf = b.outputs["BSDF"]
        textured = isinstance(c, tuple) and c[0] == "textured"          # ("textured", the previews' folder)
        if textured:
            def image(name, space):
                node = nt.nodes.new("ShaderNodeTexImage")
                node.image = bpy.data.images.load(str(c[1] / f"preview_{name}.png"))
                node.image.colorspace_settings.name = space
                return node
            alb = image("albedo", "sRGB")
            alb.image.alpha_mode = "CHANNEL_PACKED"
            nt.links.new(alb.outputs["Color"], b.inputs["Base Color"])
            nm = nt.nodes.new("ShaderNodeNormalMap")
            nt.links.new(image("normal", "Non-Color").outputs["Color"], nm.inputs["Color"])
            nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
            sep = nt.nodes.new("ShaderNodeSeparateColor")
            nt.links.new(image("pm", "Non-Color").outputs["Color"], sep.inputs[0])
            nt.links.new(sep.outputs[0], b.inputs["Metallic"])
            nt.links.new(sep.outputs[1], b.inputs["Roughness"])
            cut = nt.nodes.new("ShaderNodeMath")
            cut.operation = "GREATER_THAN"
            cut.inputs[1].default_value = 0.5
            nt.links.new(alb.outputs["Alpha"], cut.inputs[0])
            hole, keep = nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeMixShader")
            nt.links.new(cut.outputs[0], keep.inputs["Fac"])
            nt.links.new(hole.outputs["BSDF"], keep.inputs[1])
            nt.links.new(b.outputs["BSDF"], keep.inputs[2])
            surf = keep.outputs["Shader"]
        elif c == "albedo":
            node = nt.nodes.new("ShaderNodeTexImage")
            node.image = bpy.data.images.load(str(Path(ALBEDO).resolve()))
            node.image.colorspace_settings.name = "sRGB"
            nt.links.new(node.outputs["Color"], b.inputs["Base Color"])
        elif c == "checker":
            nt.links.new(next(n for n in nt.nodes if n.type == "TEX_IMAGE").outputs["Color"], b.inputs["Base Color"])
        else:
            b.inputs["Base Color"].default_value = (*c, 1)
        if not textured:
            b.inputs["Roughness"].default_value = .35 if c in (COLOUR["SH_Belt"], COLOUR["SH_Buckle"]) else .25 if c in (
                COLOUR["SH_ShoeUpper"], COLOUR["SH_ShoeStrap"]) else .7
        out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        if TWO_SIDED:
            nt.links.new(surf, out.inputs["Surface"])
        else:
            geo, mix, clear = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeMixShader"), nt.nodes.new("ShaderNodeBsdfTransparent")
            nt.links.new(geo.outputs["Backfacing"], mix.inputs["Fac"])
            nt.links.new(surf, mix.inputs[1])
            nt.links.new(clear.outputs["BSDF"], mix.inputs[2])
            nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
        mats_[c] = m
    return mats_[c]


def prepare(o):
    """A copy to pose, its rest positions, corner normals and weights."""
    c = o.copy()
    c.data = o.data.copy()
    c.name = o.name + "_pose"
    c.parent = None
    c.modifiers.clear()
    c.matrix_world = o.matrix_world
    me = c.data
    gone = []
    if o is body and not BARE:
        code = ml.body_region_codes(o, 185)
        gone = [p.index for p in me.polygons if all(min(abs(code[i] - m) for m in MASK) <= 2 for i in p.vertices)]
    elif o.name == "SH_Skirt" and opts.get("free") == "0":
        ca = me.color_attributes["Col"]
        gone = [p.index for p in me.polygons if any(ca.data[li].color[0] > .5 for li in p.loop_indices)]
    if o.name == "SH_Skirt" and opts.get("petticoat", "0") == "0":
        tg = me.attributes["SH_Region"]
        gone = sorted(set(gone) | {p.index for p in me.polygons if tg.data[p.index].value == 80})
    if gone:
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.faces[i] for i in gone], context="FACES")
        bm.to_mesh(me)
        bm.free()
    me.materials.clear()
    tags = me.attributes.get("SH_Region")
    slot = {}
    for p in me.polygons:
        if o is body:
            colour = SKIN
        elif o.name.startswith("HUM_F_NKD_Head"):
            colour = HEADSKIN
        elif CHECKER and o.name in ATLAS:
            colour = "checker"
        elif o.name in TEXTURED_BY:
            colour = ("textured", TEXTURED_BY[o.name])
        elif TEXTURED and o.name in ATLAS:
            colour = ("textured", TEXTURED)
        elif ALBEDO and o.name in ATLAS:
            colour = "albedo"
        elif tags is not None and tags.data[p.index].value == 80:
            colour = PETTICOAT
        else:
            colour = COLOUR.get(o.name, (.5, .5, .5))
        if colour not in slot:
            me.materials.append(material(colour))
            slot[colour] = len(me.materials) - 1
        p.material_index = slot[colour]
    sc.collection.objects.link(c)
    R = o.matrix_world
    P = np.array([tuple(R @ v.co) for v in me.vertices])
    if tags is not None and o.name == "SH_Skirt":
        # The petticoat lies on the skirt's own places, wound inward. The game culls back faces, so it shows only from inside;
        # Cycles finds both at one distance and mixes them, so for the render it sits 0.5 mm inside along its own normals. At
        # a few vertices of the folds under the belt that pokes it through the skirt (black specks): petticoat=1 is for
        # views from below only.
        pet = sorted({i for p in me.polygons if tags.data[p.index].value == 80 for i in p.vertices})
        for i in pet:
            P[i] += .0005 * np.array(tuple((R.to_3x3() @ me.vertices[i].normal).normalized()))
    N = np.array([tuple((R.to_3x3() @ Vector(n.vector)).normalized()) for n in me.corner_normals])
    LV = np.array([lp.vertex_index for lp in me.loops])
    names = {g.index: g.name for g in o.vertex_groups}
    Wt = np.zeros((len(P), len(BONES)))
    for v in me.vertices:
        for g in v.groups:
            if names[g.group] in IX and g.weight > 0:
                Wt[v.index, IX[names[g.group]]] = g.weight
    Wt[Wt.sum(1) < 0.5, IX["Head_M"]] = 1
    Wt /= np.maximum(Wt.sum(1, keepdims=True), 1e-9)
    c.matrix_world.identity()
    return dict(o=c, P=P, N=N, LV=LV, W=Wt)


POSED = [prepare(bpy.data.objects[n]) for n in PIECES] + [prepare(body)]
if opts.get("head", "1") == "1":
    old = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(ROOT / "reference/game/workbench/build-aerobics-sweatbands/heads/HUM_F_NKD_Head_B.gltf"))
    for ho in [o for o in bpy.data.objects if o not in old and o.type == "MESH" and "LOD" not in o.name and o.name.startswith("HUM_F_NKD_Head_B_")]:
        POSED.append(prepare(ho))
for o in sc.objects:
    o.hide_render = o not in [q["o"] for q in POSED]
    for m in o.modifiers:
        m.show_viewport = False
POSES = {"rest": []}
for d in (sl.standard_poses(rig), sl.body_poses(rig), sl.upper_poses(rig)):
    POSES.update(d)
skel = anim_poses.Skeleton("HUM_F")
ANIMS = {}


def mats(pose):
    if pose in POSES:
        return sl.bone_mats(rig, POSES[pose], BONES)
    tag, t = pose.rsplit("-", 1)
    if tag not in ANIMS and tag in LOOPS:
        ANIMS[tag] = anim_poses.Animation(ROOT / f"reference/game/anims/HUM_F_Rig_DFLT_{LOOPS[tag]}.dae")
    elif tag not in ANIMS:                                    # the animations cloth_cover reads (sneak, jump, sit_ground...)
        import cloth_cover as cc_
        ANIMS[tag] = anim_poses.Animation(cc_.BULK / f"HUM_F_Rig_DFLT_{cc_.ANIMS[tag]}.dae")
    return sl.game_mats(anim_poses.world_deltas(skel, ANIMS[tag], float(t)), BONES)


sc.render.engine = "CYCLES"
tl.cycles_device(sc)
sc.cycles.samples = int(opts.get("samples", 32))
sc.cycles.use_denoising = opts.get("denoise", "1") != "0"
sc.view_settings.view_transform = "Standard"
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W_, H_, 100
world = bpy.data.worlds.new("w")
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value, bg.inputs[1].default_value = (.5, .5, .5, 1), .8
sc.world = world
key = bpy.data.objects.new("key", bpy.data.lights.new("key", "AREA"))
key.data.energy, key.data.size = 60, 1.2
sc.collection.objects.link(key)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.type = "ORTHO"
# view: direction to the camera, what it aims at (bone heads, mean), offset, height of the picture (m)
VIEWS = dict(full=((.4, .9, .1), ("Root_M",), (0, 0, .15), 1.75), fullback=((.5, -.85, .1), ("Root_M",), (0, 0, .15), 1.75),
             front=((0, 1, .08), ("Spine1_M",), (0, 0, -.02), 1.0), back=((0, -1, .08), ("Spine1_M",), (0, 0, -.02), 1.0),
             left=((1, 0, .06), ("Spine1_M",), (0, 0, -.02), 1.0), right=((-1, 0, .06), ("Spine1_M",), (0, 0, -.02), 1.0),
             fl=((.7, .75, .1), ("Spine1_M",), (0, 0, -.02), 1.0), bl=((.7, -.75, .1), ("Spine1_M",), (0, 0, -.02), 1.0),
             chest=((.3, 1, .1), ("Chest_M",), (0, 0, .03), .55), chestback=((.3, -1, .15), ("Chest_M",), (0, 0, .05), .55),
             shoulder=((.75, .6, .5), ("Shoulder_L",), (0, 0, 0), .34), shoulderb=((.6, -.7, .5), ("Shoulder_L",), (0, 0, 0), .34),
             pit=((.9, .3, -.35), ("Shoulder_L",), (0, 0, -.06), .34),
             waist=((.3, 1, .08), ("Spine1_M",), (0, .05, .0), .40), waistb=((.3, -1, .1), ("Spine1_M",), (0, -.05, .0), .40),
             waistl=((1, .1, .08), ("Spine1_M",), (0, 0, .0), .40),
             hips=((.35, .9, .15), ("Root_M",), (0, 0, -.05), .55), hipsback=((.4, -.9, .15), ("Root_M",), (0, 0, -.05), .55),
             hipsl=((1, .1, .1), ("Root_M",), (0, 0, -.05), .60), low=((.3, .8, -.5), ("Root_M",), (0, 0, -.1), .60),
             skirtb=((0, -1, .05), ("Root_M",), (0, 0, -.12), .70), skirtbl=((.6, -.8, .05), ("Root_M",), (0, 0, -.12), .70),
             poodle=((.55, .85, .05), ("Root_M",), (.15, .2, -.13), .30), hem=((.15, 1, .12), ("Root_M",), (-.05, .3, -.36), .20),
             badge=((.02, -1, .04), ("Root_M",), (0, -.12, .19), .12),
             feet=((.35, .9, .12), ("Ankle_L", "Ankle_R"), (0, 0, .06), .55), feetback=((.35, -.9, .12), ("Ankle_L", "Ankle_R"), (0, 0, .06), .55),
             footl=((1, 0, .05), ("Ankle_L",), (0, .01, .05), .36), footr=((-1, 0, .05), ("Ankle_R",), (0, .01, .05), .36),
             footfl=((.75, .65, .2), ("Ankle_L",), (0, .02, .05), .36), sock=((.8, .55, .12), ("Ankle_L",), (0, 0, .085), .15),
             # a boot to the knee: the left leg from the sole to above the rim
             shinl=((1, 0, .05), ("Ankle_L",), (0, .01, .16), .50), shinfl=((.75, .65, .15), ("Ankle_L",), (0, .02, .16), .50),
             shinr=((-1, 0, .05), ("Ankle_R",), (0, .01, .16), .50), shinback=((.25, -1, .1), ("Ankle_L",), (0, 0, .16), .50),
             soleup=((.25, .15, -1), ("Ankle_L",), (0, .03, -.03), .40),     # the left sole from below (no floor is drawn)
             # the scarf: round the neck, from the knot's height
             neck=((0, 1, .1), ("Neck_M",), (0, .03, .03), .20), neckl=((1, .05, .1), ("Neck_M",), (0, 0, .03), .20),
             neckfl=((.7, .7, .15), ("Neck_M",), (0, .02, .03), .20), neckbl=((.7, -.7, .15), ("Neck_M",), (0, -.01, .03), .20),
             neckback=((0, -1, .1), ("Neck_M",), (0, -.02, .03), .20), neckbelow=((.25, .8, -.55), ("Neck_M",), (0, .03, .01), .18),
             ends=((1, .2, .05), ("Neck_M",), (0, .06, -.035), .16))     # the knot and ends in profile: their thickness
# view_<name>=dx/dy/dz:bone:ox/oy/oz:height adds a view for this run (a close-up of a part of another outfit)
for k_, v_ in opts.items():
    if k_.startswith("view_"):
        d_, b_, o_, h_ = v_.split(":")
        VIEWS[k_[5:]] = (tuple(float(x) for x in d_.split("/")), (b_,), tuple(float(x) for x in o_.split("/")), float(h_))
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
    at = np.array(off) + np.mean([X[IX[b]][:3, :3] @ np.array(rig.matrix_world @ rig.data.bones[b].head_local) + X[IX[b]][:3, 3] for b in aim], axis=0)
    t, d = Vector(at), Vector(d).normalized()
    cam.data.ortho_scale = height * max(W_ / H_, 1.0) if W_ >= H_ else height
    cam.location = t + d * 3.0
    cam.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    right = Vector((0, 0, 1)).cross(d).normalized()
    key.location = t + d * 1.6 - right * 1.2 + Vector((0, 0, 1.4))
    key.rotation_euler = (t - key.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = str(OUT / f"{pose}_{view}.png")
    bpy.ops.render.render(write_still=True)
    print("OUT", sc.render.filepath)
