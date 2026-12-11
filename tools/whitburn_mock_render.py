"""Colour mock-up renders of the Whitburn coat exploration (tools/whitburn_mock_build.py): flat colours, no map sets.

  blender.cmd --background reference/game/workbench/harlequin-m-whitburn.blend --python-exit-code 1
      --python tools/whitburn_mock_render.py -- [--lengths=knee,calf] [--variants=v1,v2] [--views=front,side,back]
      [--out=<dir>] [--samples=64] [--poses=HUM_M:walk:0.53,...] [--pose-view=q_front]

V1: coat purple, glossy, gold piping on every bound edge; purple/black diamonds with gold lines on the lapels and collar,
    cuffs and shoulder flaps (at 0.6 the trousers' size, [mine]); gold waistcoat, gold buttons; black shirt, stand
    collar and jabot; black leather belt; black satin skirt lining.
V2: as V1, but the coat body, sleeves, back yoke and skirts in the diamonds at the trousers' size; lapels, collar and
    cuffs plain purple with the gold piping.
Our trousers and riding boots wear their as-built preview maps (build-harlequin-m-tex-suit / -boots). Pictures are
flipped left to right to the game's handedness, like tools/render_harlequin_m_textured.py. Saves nothing in the .blend.
"""
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import meshlib as ml  # noqa: E402
import texlib as tl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in ARGS if a.startswith("--"))
LENGTHS = OPT.get("lengths", "knee,calf").split(",")
VARIANTS = OPT.get("variants", "v1,v2").split(",")
VIEWS = OPT.get("views", "front,side,back").split(",")
OUT = Path(OPT.get("out", ROOT / "projects/harlequin/review/bt2/whitburn-coat")).resolve()
OUT.mkdir(parents=True, exist_ok=True)
DIAMOND_W, DIAMOND_H = 0.075, 0.12            # the trousers' (tools/texture_harlequin_m.py)
SMALL = 0.6                                   # diamonds on the lapels, cuffs and flaps [mine]
LINE_HALF = 0.0016                            # half width of the gold line between diamonds, m [mine]
scene = bpy.context.scene
rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_M_NKD_Body_A_Mesh"]


def lin(c):
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1.0,)


PURPLE, BLACK, GOLD_CLOTH, GOLD_METAL = (0.40, 0.13, 0.62), (0.05, 0.05, 0.06), (0.86, 0.66, 0.24), (0.93, 0.74, 0.32)
LEATHER = (0.05, 0.05, 0.05)


def cull(m):
    """Back faces transparent: Whitburn's linings and inner faces sit on the outer ones, single-sided as in game."""
    nt = m.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    geo, tr, mx = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(geo.outputs["Backfacing"], mx.inputs[0])
    nt.links.new(b.outputs[0], mx.inputs[1])
    nt.links.new(tr.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m


def plain(name, col, rough, metal=0.0, sheen=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = lin(col)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return cull(m)


def diamonds(name, scale):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value = 0.30
    uv = nt.nodes.new("ShaderNodeUVMap")
    uv.uv_map = "dia"
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uv.outputs["UV"], sep.inputs[0])
    W, H = DIAMOND_W * scale, DIAMOND_H * scale

    def math_(op, a, b_=None):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = op
        for k, x in enumerate((a, b_)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                n.inputs[k].default_value = x
            else:
                nt.links.new(x, n.inputs[k])
        return n.outputs[0]
    u = math_("DIVIDE", sep.outputs[0], W)
    v = math_("DIVIDE", sep.outputs[1], H)
    a = math_("ADD", u, v)
    c = math_("SUBTRACT", u, v)
    par = math_("FLOORED_MODULO", math_("ADD", math_("FLOOR", a), math_("FLOOR", c)), 2.0)
    lw = LINE_HALF / (W * H / math.hypot(W, H))

    def near(x):
        f = math_("FRACT", x)
        return math_("LESS_THAN", math_("MINIMUM", f, math_("SUBTRACT", 1.0, f)), lw)
    line = math_("MAXIMUM", near(a), near(c))
    def mix(fac, a_, b_):
        n = nt.nodes.new("ShaderNodeMix")
        n.data_type = "RGBA"
        sock = lambda col, nm: next(s for s in col if s.name == nm and s.type == "RGBA")
        nt.links.new(fac, n.inputs[0])
        for nm, x in (("A", a_), ("B", b_)):
            if isinstance(x, tuple):
                sock(n.inputs, nm).default_value = x
            else:
                nt.links.new(x, sock(n.inputs, nm))
        return sock(n.outputs, "Result")
    col = mix(line, mix(par, lin(PURPLE), lin(BLACK)), lin(GOLD_METAL))
    nt.links.new(col, b.inputs["Base Color"])
    met = math_("MULTIPLY", line, 0.9)
    nt.links.new(met, b.inputs["Metallic"])
    return cull(m)


MAT = dict(
    purple=plain("wb_purple", PURPLE, 0.28),
    dia=diamonds("wb_dia", 1.0), dia_small=diamonds("wb_dia_small", SMALL),
    piping=plain("wb_piping", GOLD_METAL, 0.35, 1.0),
    lining=plain("wb_lining", BLACK, 0.35),
    waistcoat=plain("wb_waistcoat", GOLD_CLOTH, 0.50),
    metal=plain("wb_metal", GOLD_METAL, 0.30, 1.0),
    black=plain("wb_black", BLACK, 0.70), silk=plain("wb_silk", BLACK, 0.45),
    leather=plain("wb_leather", LEATHER, 0.40),
)
BINDINGS = ("lapel_binding", "front_edge_binding", "hem_binding", "cuff_binding", "side_slit_binding", "vent_binding",
            "back_yoke_binding", "shoulder_flap_trim")
COMMON = dict(coat_lining="lining", waistcoat="waistcoat", waistcoat_binding="waistcoat", waistcoat_button="metal",
              cuff_button="metal", buckle="metal", shirt_front="black", shirt_collar_band="black", stand_collar="black",
              jabot="silk", belt="leather", belt_loop="leather", shoulder_flap="dia_small", **{k: "piping" for k in BINDINGS})
SCHEME = {
    "v1": dict(COMMON, coat_shell="purple", coat_vent_underlap="purple", back_yoke="purple", sleeve="purple",
               lapel="dia_small", collar="dia_small", cuff="dia_small"),
    "v2": dict(COMMON, coat_shell="dia", coat_vent_underlap="dia", back_yoke="dia", sleeve="dia",
               lapel="purple", collar="purple", cuff="purple"),
}
WB = {k: bpy.data.objects[f"WB_Coat_{k}"] for k in ("orig", "knee", "calf")}
EXTRA = [bpy.data.objects["WB_StandCollar"], bpy.data.objects["WB_Jabot"]]


def paint(o, scheme):
    me = o.data
    me.materials.clear()
    keys = sorted(set(scheme.values()))
    for k in keys:
        me.materials.append(MAT[k])
    names = list(o["part_names"])
    pa = np.zeros(len(me.vertices), int)
    me.attributes["part"].data.foreach_get("value", pa)
    idx = [keys.index(scheme[names[pa[p.vertices[0]]]]) for p in me.polygons]
    me.polygons.foreach_set("material_index", idx)


# our trousers and boots, as built
pieces = []
for item, colls in (("suit", ("HQM_Suit",)), ("boots", ("HQM_Boots",))):
    d = ROOT / f"reference/game/workbench/build-harlequin-m-tex-{item}"
    m = bpy.data.materials.new("tex_" + item)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")

    def image(path, colour):
        node = nt.nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(str(path))
        node.image.colorspace_settings.name = "sRGB" if colour else "Non-Color"
        node.image.alpha_mode = "CHANNEL_PACKED"
        return node
    alb, nor, pm = image(d / "preview_albedo.png", True), image(d / "preview_normal.png", False), image(d / "preview_pm.png", False)
    nt.links.new(alb.outputs["Color"], bsdf.inputs["Base Color"])
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(pm.outputs["Color"], sep.inputs[0])
    nt.links.new(sep.outputs[0], bsdf.inputs["Metallic"])
    nt.links.new(sep.outputs[1], bsdf.inputs["Roughness"])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(nor.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    for c in colls:
        for o in bpy.data.collections[c].objects:
            if o.type == "MESH":
                o.data.materials.clear()
                o.data.materials.append(m)
                o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
                pieces.append(o)
# the body regions the coat, the trousers and the boots hide in game (as tools/render_harlequin_m_textured.py)
HIDE = [185, 15, 36, 50, 30, 65, 80, 110, 130, 150]
code = ml.body_region_codes(body, HIDE[0])
hid = {i for i, c in enumerate(code) if any(abs(c - h) <= 2.5 for h in HIDE)}
bm = bmesh.new()
bm.from_mesh(body.data)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.index in hid for v in f.verts)], context="FACES")
bm.to_mesh(body.data)
bm.free()
mb = plain("wb_skin", (0.45, 0.33, 0.26), 0.6)
next(n for n in mb.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (0.45, 0.33, 0.26, 1)
body.data.materials.clear()
body.data.materials.append(mb)

scene.render.engine = "CYCLES"
tl.cycles_device(scene)
scene.cycles.use_denoising = True
scene.view_settings.view_transform = "Standard"
world = bpy.data.worlds.new("wb_world")
world.use_nodes = True
bg = next(x for x in world.node_tree.nodes if x.type == "BACKGROUND")
bg.inputs[0].default_value = (0.9, 0.9, 0.9, 1)
bg.inputs[1].default_value = 0.55
scene.world = world
sd = bpy.data.lights.new("wb_sun", "SUN")
sd.energy, sd.angle = 3.2, math.radians(4)
sun = bpy.data.objects.new("wb_sun", sd)
scene.collection.objects.link(sun)
cd = bpy.data.cameras.new("wb_cam")
cd.type = "ORTHO"
cd.clip_start = 0.001
cam = bpy.data.objects.new("wb_cam", cd)
scene.collection.objects.link(cam)
scene.camera = cam
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.cycles.samples = int(OPT.get("samples", 64))
# view: degrees from the front toward his left (+x), centre z, width (m); 1200 px for 1.92 m
SHOTS = {"front": (0, 0.95, 1.60), "side": (90, 0.95, 0.90), "back": (180, 0.95, 1.60), "q_front": (35, 0.95, 1.30),
         "q_back": (215, 0.95, 1.30), "side_r": (270, 0.95, 0.90), "side_w": (90, 0.95, 1.50)}
PX_M = 1200 / 1.92


def shoot(name, f):
    deg, cz, w = SHOTS[name]
    r = math.radians(deg)
    d = Vector((math.sin(r), math.cos(r), 0))
    cam.location = Vector((0, 0, cz)) + d * 5
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    cd.ortho_scale = max(w, 1.92)
    scene.render.resolution_x, scene.render.resolution_y = int(w * PX_M), 1200
    scene.render.resolution_percentage = 100
    cd.sensor_fit = "VERTICAL"
    cd.ortho_scale = 1.92
    rs, up = r + math.radians(30), math.radians(35)
    ld = Vector((math.sin(rs) * math.cos(up), math.cos(rs) * math.cos(up), math.sin(up)))
    sun.rotation_euler = ld.to_track_quat("Z", "Y").to_euler()
    scene.render.filepath = str(f)
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(str(f))
    a = np.empty(img.size[0] * img.size[1] * 4, np.float32)
    img.pixels.foreach_get(a)
    a = a.reshape(img.size[1], img.size[0], 4)[:, ::-1]
    img.pixels.foreach_set(np.ascontiguousarray(a).ravel())
    img.save()
    bpy.data.images.remove(img)
    tl.strip_png_metadata(f)
    print("OUT shot", f, flush=True)


def show(length):
    keep = set(pieces) | {body, WB[length], *EXTRA}
    for o in scene.objects:
        o.hide_render = o not in keep and o.type != "LIGHT" and o is not cam
        if o.type == "LIGHT" and o is not sun:
            o.hide_render = True


for o in EXTRA:
    paint(o, SCHEME["v1"])
# Whitburn's linings and inner faces lie exactly on the outer faces (single-sided, the game culls them). Cycles would
# see through where it hits the culled one first, so each vertex goes 1.5 mm along its own normal (outer faces out,
# inner faces in), for the pictures only.
for o in list(WB.values()) + EXTRA:
    dm = o.modifiers.new("wb_sep", "DISPLACE")
    dm.direction, dm.mid_level, dm.strength = "NORMAL", 0.0, 0.0015
    with bpy.context.temp_override(object=o):
        bpy.ops.object.modifier_move_to_index(modifier="wb_sep", index=0)
if "poses" in OPT:
    import anim_poses
    skel = anim_poses.Skeleton("HUM_M")
    files = {(rg, tag): p for _, tag, rg, p in anim_poses.loop_files("HUM_M")}
    length = LENGTHS[0]
    show(length)
    paint(WB[length], SCHEME[VARIANTS[0]])
    rig.data.pose_position = "POSE"
    for spec in OPT["poses"].split(","):
        rg, tag, t = spec.split(":")
        anim_poses.apply(rig, anim_poses.world_deltas(skel, anim_poses.Animation(files[(rg, tag)]), float(t)))
        bpy.context.view_layer.update()
        for view in OPT.get("pose-view", "q_front").split("+"):
            shoot(view, OUT / f"whitburn-{length}-{VARIANTS[0]}-pose-{rg}-{tag}-{float(t):.3f}-{view}.png")
else:
    for length in LENGTHS:
        show(length)
        for var in VARIANTS:
            paint(WB[length], SCHEME[var])
            for view in VIEWS:
                shoot(view, OUT / f"whitburn-{length}-{var}-{view}.png")
