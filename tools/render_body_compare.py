"""Side-by-side review sheet: a garment on its source body and refitted to another (tools/refit_to_body.py).

Runs on the target workbench and appends the source workbench's pieces, body and armature for the left
panel of each pair; nothing is saved. Every pair uses one camera scale, so size differences show. Full
views use one shared camera; close-ups centre each panel on the piece's own region on its body.
Cycles, with the preview materials of render_dorothy_review.py --textured (preview_albedo.png,
preview_normal.png, PM.png per item). The body's `feet` region (hide code 150) is removed while boots show.

  blender.cmd --background reference/game/workbench/dorothy-fs.blend --python-exit-code 1
      --python tools/render_body_compare.py -- --source=reference/game/workbench/dorothy.blend
      --out=projects/dorothy/review/body-type-2/stageA-first-look.png [--samples=24]
      [--rows=full,close,boots-lace,boots-red,shorts,legs,upper,vest,busk]
      [--source-body=HUM_F]   (the source file's body: HUM_FS to compare two Body Type 2 variants)   (default full,close)
"""
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
opts = dict(a[2:].split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if a.startswith("--") and "=" in a)
OUT = (ROOT / opts["out"]).resolve()
WB = ROOT / "reference/game/workbench"
ITEMS = {   # collection: (texture preview folder, PM)
    "DOR_Garment": (WB / "build-dorothy-outfit-tex", ROOT / "projects/dorothy-outfit/art/textures/PM.png"),
    "DOR_Footwear": (WB / "build-dorothy-tex", ROOT / "projects/dorothy-boots/art/textures/PM.png"),
    "DOR_RedBoots": (WB / "build-dorothy-redboots-tex", ROOT / "projects/dorothy-red-boots/art/textures/PM.png"),
}
SKIN = (0.80, 0.62, 0.52)
FEET = 150
scene = bpy.context.scene

target_body = next(o for o in scene.objects if o.type == "MESH" and o.name.endswith("_NKD_Body_A_Mesh"))
sets = {"BT2": {"body": target_body, **{c: list(bpy.data.collections[c].objects) for c in ITEMS}}}

SOURCE_BODY = opts.get("source-body", "HUM_F") + "_NKD_Body_A_Mesh"   # another Body Type 2 file to compare a variant
with bpy.data.libraries.load(str(ROOT / opts["source"]), link=False) as (lib, into):
    wanted = [n for n in lib.objects if n.startswith("DOR_") and not n.startswith("DOR_Guide") or n == SOURCE_BODY]
    into.objects = list(wanted)                  # Blender fills this list with the objects in place
src = {n: o for n, o in zip(wanted, into.objects) if o is not None}   # appended names may take a .001 suffix
for o in src.values():
    scene.collection.objects.link(o)
sets["BT1"] = {"body": src[SOURCE_BODY]}
for c in ITEMS:
    names = {o.name.split(".")[0] for o in sets["BT2"][c]}
    sets["BT1"][c] = [o for n, o in src.items() if n.split(".")[0] in names and o not in sets["BT2"][c]]
for o in src.values():          # the appended pieces follow their own armature: drop it, keep rest shape
    o.modifiers.clear()
    if o.parent:
        world = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = world
for o in scene.objects:
    if o.type == "MESH" and "_LOD" in o.name:
        o.hide_render = True


def preview_material(name, folder, pm):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")

    def tex(path, colorspace):
        node = nt.nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(str(path), check_existing=True)
        node.image.colorspace_settings.name = colorspace
        return node
    albedo = tex(folder / "preview_albedo.png", "sRGB")
    albedo.image.alpha_mode = "CHANNEL_PACKED"
    nt.links.new(albedo.outputs["Color"], bsdf.inputs["Base Color"])
    cut = nt.nodes.new("ShaderNodeMath")
    cut.operation = "GREATER_THAN"
    cut.inputs[1].default_value = 0.5
    nt.links.new(albedo.outputs["Alpha"], cut.inputs[0])
    nt.links.new(cut.outputs[0], bsdf.inputs["Alpha"])
    split = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(tex(pm, "Non-Color").outputs["Color"], split.inputs["Color"])
    nt.links.new(split.outputs[0], bsdf.inputs["Metallic"])
    nt.links.new(split.outputs[1], bsdf.inputs["Roughness"])
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(tex(folder / "preview_normal.png", "Non-Color").outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


for c, (folder, pm) in ITEMS.items():
    mat = preview_material("CMP_" + c, folder, pm)
    for s in sets.values():
        for o in s[c]:
            o.data.materials.clear()
            o.data.materials.append(mat)
skin = bpy.data.materials.new("CMP_Skin")
skin.use_nodes = True
b = next(n for n in skin.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
b.inputs["Base Color"].default_value = SKIN + (1.0,)
b.inputs["Roughness"].default_value = 0.6


def footless(body):
    """A review copy of the body without its feet region, as the game draws it under the boots."""
    me = body.data.copy()
    col = me.color_attributes["Color"]
    green = np.empty(len(col.data) * 4, np.float32)
    col.data.foreach_get("color", green)
    green = green.reshape(-1, 4)[:, 1] * 255
    loops = np.empty(len(me.loops), int)
    me.loops.foreach_get("vertex_index", loops)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    if col.domain == "POINT":
        code = green
        kill = [f for f in bm.faces if all(abs(code[v.index] - FEET) < 2.5 for v in f.verts)]
    else:
        kill = [f for f in bm.faces if all(abs(green[l.index] - FEET) < 2.5 for l in f.loops)]
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(body.name + "_CMP", me)
    obj.matrix_world = body.matrix_world.copy()
    scene.collection.objects.link(obj)
    obj.data.materials.clear()
    obj.data.materials.append(skin)
    obj.hide_render = True
    return obj


for s in sets.values():
    s["body"].data.materials.clear()
    s["body"].data.materials.append(skin)
    s["body"].modifiers.clear()
    s["footless"] = footless(s["body"])

scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = int(opts.get("samples", 24))
scene.cycles.use_denoising = True
scene.render.film_transparent = False
if scene.world is None:
    scene.world = bpy.data.worlds.new("CMP_World")
scene.world.use_nodes = False
scene.world.color = (0.16, 0.16, 0.17)
for name, loc, power in (("key", (0.9, 0.9, 1.2), 40.0), ("fill", (-1.0, 0.6, 0.5), 12.0),
                         ("rim", (0.2, -1.2, 0.8), 25.0)):
    light = bpy.data.lights.new("CMP_" + name, "AREA")
    light.energy, light.size = power, 0.8
    lo = bpy.data.objects.new("CMP_" + name, light)
    lo.location = loc
    lo.rotation_euler = (-Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(lo)
cam_data = bpy.data.cameras.new("CMP_Cam")
cam_data.type = "ORTHO"
cam = bpy.data.objects.new("CMP_Cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam


def centre(objs, side=None, z=None):
    pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
    if side:
        pts = [p for p in pts if p.x * side > 0]
    if z and len(z) == 3:                       # (a, b, "rel"): a band of the piece's own height, 0 at its foot
        lo_z, hi_z = min(p.z for p in pts), max(p.z for p in pts)
        z = (lo_z + z[0] * (hi_z - lo_z), lo_z + z[1] * (hi_z - lo_z))
    if z:
        pts = [p for p in pts if z[0] <= p.z <= z[1]]
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    return (lo + hi) / 2


def show(key, boots):
    """Only set `key` renders; boots is the footwear collection drawn (or None)."""
    for k, s in sets.items():
        on = k == key
        s["body"].hide_render = not on or boots is not None
        s["footless"].hide_render = not on or boots is None
        for c in ITEMS:
            for o in s[c]:
                o.hide_render = not on or (c != "DOR_Garment" and c != boots)


# (label, direction to camera, target: fixed tuple or (collection, side, z band) for a per-body centre,
#  ortho scale, resolution, boots)
FULL = [
    ("front", (0, 1, 0), (0, 0, 0.92), 1.95, (420, 900), "DOR_Footwear"),
    ("three-quarter", (0.7, 0.7, 0.12), (0, 0, 0.92), 1.95, (420, 900), "DOR_Footwear"),
    ("side", (1, 0, 0), (0, 0, 0.92), 1.95, (420, 900), "DOR_Footwear"),
    ("back", (0, -1, 0), (0, 0, 0.92), 1.95, (420, 900), "DOR_Footwear"),
]
CLOSE = [
    ("corset", (0.15, 1, 0.08), ("DOR_Corset", None, None), 0.36, (420, 420), "DOR_Footwear"),
    ("vest back", (0.15, -1, 0.08), ("DOR_Vest", None, None), 0.46, (420, 420), "DOR_Footwear"),
    ("shoulder bow", (0.45, 0.55, 0.7), ("DOR_VestBows", 1, None), 0.22, (420, 420), "DOR_Footwear"),
    ("shorts front", (0.12, 1, 0.05), ("DOR_Shorts", None, None), 0.46, (420, 420), "DOR_Footwear"),
    ("thigh bow", (0.55, 1, 0.05), ("DOR_StockingBows", 1, None), 0.30, (420, 420), "DOR_Footwear"),
    ("lace-up boots", (0.75, 0.75, 0.25), ("DOR_BootUpper", 1, None), 0.42, (420, 420), "DOR_Footwear"),
    ("red boots", (0.75, 0.75, 0.25), ("DOR_RedBootUpper", 1, None), 0.46, (420, 420), "DOR_RedBoots"),
]
BOOT_VIEWS = [("outer side", (1, 0.02, 0.04)), ("inner side", (-1, 0.02, 0.04)), ("front", (0.3, 1, 0.25)),
              ("back", (0.3, -1, 0.2)), ("sole", (0.25, 0.15, -1))]
BOOTS_LACE = [(f"lace-ups {label}", d, ("DOR_BootUpper", 1, None), 0.44, (420, 420), "DOR_Footwear")
              for label, d in BOOT_VIEWS]
BOOTS_RED = [(f"red boots {label}", d, ("DOR_RedBootUpper", 1, None), 0.50, (420, 420), "DOR_RedBoots")
             for label, d in BOOT_VIEWS]
SHORTS = [   # stage C1: the lower clothes
    ("shorts front", (0.12, 1, 0.05), ("DOR_Shorts", None, None), 0.46, (420, 420), "DOR_Footwear"),
    ("shorts back", (0.12, -1, 0.05), ("DOR_Shorts", None, None), 0.46, (420, 420), "DOR_Footwear"),
    ("shorts side", (1, 0.05, 0.03), ("DOR_Shorts", 1, None), 0.46, (420, 420), "DOR_Footwear"),
    ("inseam from below", (0.3, 0.8, -0.55), ("DOR_ShortsLace", None, None), 0.36, (420, 420), "DOR_Footwear"),
]
LEGS = [
    ("thigh bow", (0.55, 1, 0.05), ("DOR_StockingBows", 1, None), 0.30, (420, 420), "DOR_Footwear"),
    ("garter clip", (0.6, 1, 0.1), ("DOR_GarterHardware", 1, (0, 0.4, "rel")), 0.14, (420, 420), "DOR_Footwear"),
    ("buckle", (0.12, 1, 0.08), ("DOR_Buckle", None, None), 0.13, (420, 420), "DOR_Footwear"),
    ("belt back", (0.1, -1, 0.15), ("DOR_Belt", None, None), 0.34, (420, 420), "DOR_Footwear"),
]
UPPER = [   # stage C2: the upper clothes
    ("corset", (0.15, 1, 0.08), ("DOR_Corset", None, None), 0.36, (420, 420), "DOR_Footwear"),
    ("corset side", (1, 0.45, 0.1), ("DOR_Corset", 1, None), 0.30, (420, 420), "DOR_Footwear"),
    ("side lace", (0.9, 0.6, -0.15), ("DOR_CorsetLace", 1, None), 0.16, (420, 420), "DOR_Footwear"),
    ("studs", (0.55, 1, 0.05), ("DOR_Studs", 1, None), 0.24, (420, 420), "DOR_Footwear"),
]
VEST = [
    ("vest back", (0.15, -1, 0.08), ("DOR_Vest", None, None), 0.46, (420, 420), "DOR_Footwear"),
    ("back tab", (0.1, -1, 0.05), ("DOR_Vest", None, (0, 0.14, "rel")), 0.13, (420, 420), "DOR_Footwear"),
    ("shoulder bow", (0.45, 0.55, 0.7), ("DOR_VestBows", 1, None), 0.22, (420, 420), "DOR_Footwear"),
    ("shoulder from behind", (0.35, -0.75, 0.55), ("DOR_Vest", 1, (0.75, 1, "rel")), 0.26, (420, 420),
     "DOR_Footwear"),
]
BUSK = [   # the corset's centre front
    ("corset front", (0.08, 1, 0.06), ("DOR_Corset", None, None), 0.34, (420, 420), "DOR_Footwear"),
    ("busk close-up", (0.04, 1, 0.04), ("DOR_Corset", None, (0, 0.8, "rel")), 0.16, (420, 420), "DOR_Footwear"),
    ("three-quarter", (0.6, 1, 0.08), ("DOR_Corset", None, None), 0.36, (420, 420), "DOR_Footwear"),
]
ROWS = {"full": FULL, "close": CLOSE, "boots-lace": BOOTS_LACE, "boots-red": BOOTS_RED, "shorts": SHORTS,
        "legs": LEGS, "upper": UPPER, "vest": VEST, "busk": BUSK}


def render(key, view):
    label, direction, target, scale, (rx, ry), boots = view
    show(key, boots)
    if isinstance(target[0], str):
        name, side, zb = target
        obj = next(o for c in ITEMS for o in sets[key][c] if o.name.split(".")[0] == name)
        target = centre([obj], side, zb)
    d = Vector(direction).normalized()
    scene.render.resolution_x, scene.render.resolution_y = rx, ry
    cam_data.ortho_scale = scale
    cam_data.clip_start = 0.1
    cam.location = Vector(target) + d * 4
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    path = OUT.parent / f"_panel_{OUT.stem}_{key}_{label.replace(' ', '_')}.png"
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(str(path))
    arr = np.array(img.pixels[:], np.float32).reshape(ry, rx, 4)
    bpy.data.images.remove(img)
    path.unlink()
    print("OUT panel", key, label)
    return arr


bg = np.array((0.12, 0.12, 0.13, 1.0), np.float32)
gap = 8


def hcat(parts):
    out = []
    for p in parts:
        out += [p, np.tile(bg, (p.shape[0], gap, 1))]
    return np.concatenate(out[:-1], axis=1)


rows = []
for rname in opts.get("rows", "full,close").split(","):
    views = ROWS[rname]
    pairs = []
    for v in views:
        pair = hcat([render("BT1", v), render("BT2", v)])
        pairs += [pair, np.tile(bg, (pair.shape[0], gap * 3, 1))]
    rows.append(np.concatenate(pairs[:-1], axis=1))
width = max(r.shape[1] for r in rows)
stack = []
for r in reversed(rows):
    if r.shape[1] < width:
        r = np.concatenate([r, np.tile(bg, (r.shape[0], width - r.shape[1], 1))], axis=1)
    stack += [r, np.tile(bg, (gap * 2, width, 1))]
sheet = np.concatenate(stack[:-1], axis=0)
img = bpy.data.images.new("sheet", sheet.shape[1], sheet.shape[0], alpha=True)
img.pixels.foreach_set(sheet.ravel())
img.filepath_raw = str(OUT)
img.file_format = "PNG"
img.save()
print("OUT sheet", OUT)
