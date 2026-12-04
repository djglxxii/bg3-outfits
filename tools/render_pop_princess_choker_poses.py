"""Posed review renders of the skinned Pop Princess Choker and Navel Bar (stage 4). Never saves.

  blender.cmd --background reference/game/workbench/pop-princess.blend --python-exit-code 1
      [--python tools/skin_pop_princess_choker.py] --python tools/render_pop_princess_choker_poses.py
      -- poses=<name>,... [outdir=<dir>] [skirt=PP_Skirt] [top=PP_Top] [shots=neck,navel,...] [checker=<cells>]
      [tex=<dir> [samples=64] [denoise=1] [px=600]] [near=<m>]

shots: neck, navel (the defaults), neck_front, neck_side, neck_back, neck_close, navel_close. checker=<cells> reviews the UVs
(stage 5): the choker and the bar get uvlib.checker_material, drawn in Workbench's TEXTURE mode; run it on the UV
preview copy. tex=<dir> reviews the maps (stage 6): the stage-6 previews in <dir> (preview_albedo cut at 0.5,
preview_normal, preview_pm) through iconref.preview_material on the item, plain skin and clothes elsewhere, Cycles on
the graphics card with a key and a fill placed from the camera [samples=64] [denoise=1] [px=600]; run it on the saved
workbench (it has the stage-5 UVs). The light is a review light, not the game's.

Pose names are tools/check_pop_princess_choker_poses.py's: rest, a synthetic pose (neck-down-25...) or a loop frame
<tag>-<t> (look_up-1.20). Each pose is deformed in numpy as the check does (the game's linear blend skinning) into
temporary meshes; two shots each, the neck and the navel, the camera aimed at the posed piece and turned with the
bone it sits on (Neck_M, Spine1_M), clipping what is more than NEAR in front of it. Workbench, one flat colour
per piece, Blender's smooth normals of the posed mesh, mirrored as the stage-3 shots are. Writes <outdir>/<pose>-<shot>.png
and a sheet, <outdir>/sheet.png.
"""
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import anim_poses  # noqa: E402
import cloth_cover as cc_  # noqa: E402
import skinlib as sl  # noqa: E402
import uvlib as ul  # noqa: E402

opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a and not a.startswith("--"))
OUT = Path(opts.get("outdir", ROOT / "projects/pop-princess-choker/review/stage4-poses"))
OUT.mkdir(parents=True, exist_ok=True)
ANIMS = dict(cc_.ANIMS, idle="IDLE_Still_Peace_01", look_up="CUST_LookUpAngry_01_Loop",
             look_around="CUST_Investigating_LookingAround_01", fly_cast="CMBT_Skill_Fly_01_Cast",
             power="CMBT_Skill_Power_01_Attack", ascend="CMBT_Skill_JumpFlight_01_Ascend")
SKIN_C, SHOW = (0.72, 0.55, 0.47), {"PP_Choker": (0.06, 0.06, 0.07), "PP_NavelBar": (0.82, 0.82, 0.85),
                                     "HUM_F_NKD_Body_A_Mesh": (0.72, 0.55, 0.47)}
SHOW[opts.get("skirt", "PP_Skirt")] = (0.33, 0.28, 0.42)
SHOW[opts.get("top", "PP_Top")] = (0.55, 0.36, 0.48)
SHOW["PP_Briefs"] = (0.33, 0.28, 0.42)
rig = bpy.data.objects["Armature"]
BONES = [b.name for b in rig.data.bones]
IX = {b: k for k, b in enumerate(BONES)}
HEAD = ROOT / "reference/game/workbench/build-aerobics-sweatbands/heads/HUM_F_NKD_Head_B.gltf"
old = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(HEAD))
ho = next(o for o in bpy.data.objects if o not in old and o.name.startswith("HUM_F_NKD_Head_B_Mesh") and "LOD" not in o.name)
SHOW[ho.name] = SKIN_C


def load(o, head=False):
    me = o.data
    P = np.array([tuple(o.matrix_world @ v.co) for v in me.vertices])
    names = {g.index: g.name for g in o.vertex_groups}
    W = np.zeros((len(P), len(BONES)))
    for v in me.vertices:
        for g in v.groups:
            if names[g.group] in IX and g.weight > 0:
                W[v.index, IX[names[g.group]]] = g.weight
    if head:
        W[:, IX["Head_M"]] += np.maximum(0, 1 - W.sum(1))
    W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
    return P, W


sc = bpy.context.scene
src = {n: bpy.data.objects[n] for n in SHOW}
data = {n: load(o, head=(o is ho)) for n, o in src.items()}
copies = {}
for n, o in src.items():                                       # posed copies: plain meshes, no modifiers
    me = o.data.copy()
    me.transform(o.matrix_world)
    c = bpy.data.objects.new(n + "_posed", me)
    sc.collection.objects.link(c)
    c.color = (*SHOW[n], 1.0)
    copies[n] = c
for c in copies.values():                                     # Blender's own normals of the posed mesh
    bpy.context.view_layer.objects.active = c
    c.select_set(True)
    try:
        bpy.ops.mesh.customdata_custom_splitnormals_clear()
    except RuntimeError:
        pass
    for p in c.data.polygons:
        p.use_smooth = True
    c.select_set(False)
for o in sc.objects:
    if o.type == "MESH":
        o.hide_render = o not in copies.values()
if "checker" in opts:                                          # stage 5: the checker on the item, plain colours elsewhere
    chk = ul.checker_material("PP_ReviewChecker", int(opts["checker"]))
    for n, c in copies.items():
        c.data.materials.clear()
        if n in ("PP_Choker", "PP_NavelBar"):
            c.data.materials.append(chk)
        else:
            m = bpy.data.materials.new("plain_" + n)
            m.diffuse_color = (*SHOW[n], 1.0)
            c.data.materials.append(m)
        for p in c.data.polygons:
            p.material_index = 0
TEX = opts.get("tex")
if TEX:                                                        # stage 6: the previews on the item, Cycles, plain skin elsewhere
    import iconref as ir                                       # noqa: E402
    import texlib as tl                                        # noqa: E402
    item = ir.preview_material("PP_ReviewTex", Path(TEX), flat=False)
    for n, c in copies.items():
        c.data.materials.clear()
        if n in ("PP_Choker", "PP_NavelBar"):
            c.data.materials.append(item)
        else:
            m = bpy.data.materials.new("plain_" + n)
            m.use_nodes = True
            b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
            b.inputs["Base Color"].default_value = (*[v ** 2.2 for v in SHOW[n]], 1.0)
            b.inputs["Roughness"].default_value = 0.55
            m.diffuse_color = (*SHOW[n], 1.0)
            c.data.materials.append(m)
        for p in c.data.polygons:
            p.material_index = 0
    sc.render.engine = "CYCLES"
    print("OUT cycles on", tl.cycles_device(sc))
    sc.cycles.samples = int(opts.get("samples", 64))
    sc.cycles.use_denoising = opts.get("denoise", "1") == "1"
    sc.render.film_transparent = False
else:
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light, sh.color_type, sh.show_cavity, sh.show_backface_culling, sh.show_shadows = "STUDIO", "OBJECT", False, False, False
    if "checker" in opts:
        sh.color_type = "TEXTURE"
sc.view_settings.view_transform = "Standard"
sc.render.resolution_x = sc.render.resolution_y = int(opts.get("px", 600))
if sc.world is None:
    sc.world = bpy.data.worlds.new("World")
sc.world.color = (0.045, 0.045, 0.05)
if TEX:
    sc.world.use_nodes = True
    bg = next(x for x in sc.world.node_tree.nodes if x.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.40, 0.44, 0.50, 1.0)   # the character-render skill's studio
    bg.inputs["Strength"].default_value = 0.25
cd = bpy.data.cameras.new("ReviewCam")
cd.type = "ORTHO"
cam = bpy.data.objects.new("ReviewCam", cd)
sc.collection.objects.link(cam)
sc.camera = cam
LIGHTS = []
if TEX:                                                        # a key and a fill, placed from the camera each shot
    for nm, energy, size, off in (("ReviewKey", 70.0, 0.8, (-0.9, 0.9)), ("ReviewFill", 22.0, 1.2, (1.0, -0.2))):
        ld = bpy.data.lights.new(nm, "AREA")
        ld.shape, ld.size, ld.energy = "DISK", size, energy
        lo = bpy.data.objects.new(nm, ld)
        sc.collection.objects.link(lo)
        LIGHTS.append((lo, off))
skel = anim_poses.Skeleton("HUM_F")
LOWER = np.array([0.0, 0.1176, 1.1649])
ALL_SHOTS = {"neck": (Vector((0.55, 1, 0.12)), 0.15), "navel": (Vector((0.6, 1, 0.05)), 0.08),
             "neck_front": (Vector((0, 1, 0.08)), 0.15), "neck_side": (Vector((1, 0.1, 0.08)), 0.15),
             "neck_back": (Vector((0.3, -1, 0.15)), 0.15), "navel_close": (Vector((0.5, 1, 0.1)), 0.025),
             "neck_close": (Vector((0.25, 1, 0.05)), 0.06)}
SHOTS = {k: ALL_SHOTS[k] for k in opts.get("shots", "neck,navel").split(",")}
NEAR = {k: (0.05 if k.startswith("navel") else 0.07) for k in ALL_SHOTS}   # clip what is further in front of the target
if "near" in opts:                                             # near=<m>: one clip distance for every shot
    NEAR = {k: float(opts["near"]) for k in ALL_SHOTS}


def mats(name):
    if name == "rest":
        return sl.bone_mats(rig, [], BONES)
    if "-" in name and name.rsplit("-", 1)[0] in ANIMS:
        tag, t = name.rsplit("-", 1)
        stem = f"HUM_F_Rig_DFLT_{ANIMS[tag]}.dae"
        path = ROOT / "reference/game/anims" / stem
        an = anim_poses.Animation(path if path.is_file() else cc_.BULK / stem)
        return sl.game_mats(anim_poses.world_deltas(skel, an, float(t)), BONES)
    poses = {}
    poses.update(sl.standard_poses(rig))
    poses.update(sl.body_poses(rig))
    poses.update(sl.upper_poses(rig))
    return sl.bone_mats(rig, poses[name], BONES)


done = []
for pose in opts.get("poses", "rest").split(","):
    X = mats(pose)
    V = {}
    for n, c in copies.items():
        P, W = data[n]
        V[n] = sl.deform(P, W, X)
        c.data.vertices.foreach_set("co", V[n].ravel())
        c.data.update()
    nb = data["PP_NavelBar"]
    CP = data["PP_Choker"][0]
    throat = int(np.argmax(CP[:, 1]))
    neck_t = (Vector(V["PP_Choker"].mean(0)) * 0.5 + Vector(V["PP_Choker"][throat]) * 0.5, "Neck_M")
    navel_t = (Vector(sl.deform(LOWER[None], nb[1][:1], X)[0]) + Vector((0, 0, 0.004)), "Spine1_M")
    targets = {k: (navel_t if k.startswith("navel") else neck_t) for k in SHOTS}
    if "neck_back" in SHOTS or "neck_side" in SHOTS:
        targets["neck_back"] = targets["neck_side"] = (Vector(V["PP_Choker"].mean(0)), "Neck_M")
    for shot, (d, scale) in SHOTS.items():
        tgt, bone = targets[shot]
        R = np.array(X[IX[bone]][:3, :3])                       # the camera turns with the bone the piece sits on
        R = R / np.cbrt(max(abs(np.linalg.det(R)), 1e-9))
        z = Vector(R @ np.array(d.normalized())).normalized()   # camera looks along -z
        up = Vector(R @ np.array((0.0, 0.0, 1.0)))
        y = (up - z * up.dot(z)).normalized()
        x = y.cross(z)
        from mathutils import Matrix
        cam.matrix_world = Matrix(((x.x, y.x, z.x, 0), (x.y, y.y, z.y, 0), (x.z, y.z, z.z, 0), (0, 0, 0, 1)))
        cam.location = tgt + z * 2.0
        cd.ortho_scale, cd.clip_start, cd.clip_end = scale, 2.0 - NEAR[shot], 4.0
        for lo, (ox, oy) in LIGHTS:
            lo.location = tgt + z * 1.4 + x * ox + y * oy
            lo.rotation_euler = (tgt - lo.location).to_track_quat("-Z", "Y").to_euler()
        path = OUT / f"{pose}-{shot}.png"
        sc.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(str(path))
        w, h = im.size
        px = np.array(im.pixels[:], np.float32).reshape(h, w, 4)[:, ::-1]
        im.pixels.foreach_set(px.ravel())
        im.filepath_raw, im.file_format = str(path), "PNG"
        im.save()
        bpy.data.images.remove(im)
        done.append((pose, shot, path))
        print("OUT render", path)

try:
    from PIL import Image, ImageDraw  # noqa: E402
except ImportError:                                            # Blender's Python may lack Pillow: compose outside
    Image = None
if Image is not None:
    w, gap = 300, 6
    poses = list(dict.fromkeys(p for p, _, _ in done))
    sheet = Image.new("RGB", (2 * (w + gap) - gap, len(poses) * (w + gap) - gap), (31, 31, 33))
    for r, pose in enumerate(poses):
        for k, shot in enumerate(SHOTS):
            im = Image.open(OUT / f"{pose}-{shot}.png").convert("RGB").resize((w, w), Image.LANCZOS)
            ImageDraw.Draw(im).text((6, 5), f"{pose} {shot}", fill=(235, 235, 235))
            sheet.paste(im, (k * (w + gap), r * (w + gap)))
    sheet.save(OUT / "sheet.png")
    print("OUT sheet", OUT / "sheet.png")
else:
    print("OUT no Pillow in Blender: compose the sheet outside")
