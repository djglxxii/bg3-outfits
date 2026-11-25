"""An outfit's distance versions as the camera meets them: each level at the distance where it starts, beside the close-up mesh.

  blender.cmd --background --python-exit-code 1 --python tools/render_lods.py -- outdir=<dir>
      items=<slug>:<folder with preview_albedo/normal/pm.png[, preview_glass.png]>[:<glb>],...
      [body=HUM_F] [poses=rest,walk-0.1,sprint-0.3] [views=fl,back] [levels=1,2,3] [zoom=1] [samples=128] [fov=30] [lines=2160]
      [head=<gltf>] [near=1: also from 2.2 m, to see what a level would look like close up]

Every picture is the crop of a `lines`-high screen with a vertical field of view of `fov` degrees, the camera at the level's
distance: one picture pixel is one screen pixel (zoom=2 renders at twice that). Two pictures per level: <pose>_<view>_L<n>.png
with the level and <pose>_<view>_L<n>_full.png with the close-up mesh at the same place; both stand on the body level the game
draws there. Prints, for each pair, how many of the figure's pixels differ by more than 12 and 25 of 255, and the mean difference.
The outfit's own GLB must hold its levels (tools/make_lods.py), or name one that does.
"""
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import anim_poses  # noqa: E402
import lodlib as ll  # noqa: E402
import texlib as tl  # noqa: E402

OPT = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a)
OUT = Path(OPT["outdir"]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
BODY = OPT.get("body", "HUM_F")
FOV, LINES, ZOOM = float(OPT.get("fov", 30)), float(OPT.get("lines", 2160)), float(OPT.get("zoom", 1))
GREEN = {"Thighs": 185, "knees": 15, "shins": 36, "feet": 150, "Torso": 50}
LOOPS = dict(walk="LOCO_Walk_F_Peace_01", run="LOCO_Run_F_Peace_01", sprint="LOCO_Sprint_F_Combat_01")
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
TO_BLENDER = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)      # glTF (x, y, z) -> Blender (x, -z, y)
SK = anim_poses.Skeleton(BODY)


def textured(folder, glass=False):
    m = bpy.data.materials.new("t")
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")

    def image(name, space):
        node = nt.nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(str(folder / f"preview_{name}.png"))
        node.image.colorspace_settings.name = space
        return node
    if glass:
        n = image("glass", "sRGB")
        n.image.alpha_mode = "CHANNEL_PACKED"
        nt.links.new(n.outputs["Color"], b.inputs["Base Color"])
        nt.links.new(n.outputs["Alpha"], b.inputs["Alpha"])
        b.inputs["Roughness"].default_value = 0.12
        return m
    nt.links.new(image("albedo", "sRGB").outputs["Color"], b.inputs["Base Color"])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(image("normal", "Non-Color").outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(image("pm", "Non-Color").outputs["Color"], sep.inputs[0])
    nt.links.new(sep.outputs[0], b.inputs["Metallic"])
    nt.links.new(sep.outputs[1], b.inputs["Roughness"])
    return m


def plain(c, rough=.6):
    m = bpy.data.materials.new("p")
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (*c, 1), rough
    return m


def load(gltf, binary, m, names, material, keep=None):
    a = ll.mesh_arrays(gltf, binary, m)
    W = a["WEIGHTS_0"].astype(float)
    if a["WEIGHTS_0"].dtype != np.float32:
        W /= np.iinfo(a["WEIGHTS_0"].dtype).max
    T = a["T"] if keep is None else a["T"][keep(a)]
    me = bpy.data.meshes.new(m["name"])
    P = a["POSITION"].astype(float)
    me.from_pydata([tuple(p) for p in P @ TO_BLENDER.T], [], [tuple(map(int, t)) for t in T])
    uv = a["TEXCOORD_0"].astype(float)
    layer = me.uv_layers.new(name="UVMap")
    loops = np.array([lp.vertex_index for lp in me.loops])
    layer.data.foreach_set("uv", np.stack([uv[loops, 0], 1 - uv[loops, 1]], 1).astype(np.float32).ravel())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.materials.append(material)
    o = bpy.data.objects.new(m["name"], me)
    sc.collection.objects.link(o)
    prof = m["extensions"]["EXT_lslib_profile"]
    return dict(o=o, P=P, N=a["NORMAL"].astype(float), J=a["JOINTS_0"].astype(int), W=W / np.maximum(W.sum(1, keepdims=True), 1e-9),
                loops=loops, names=names, lod=prof.get("LOD", 0), until=prof.get("LODDistance", 0) or np.inf, tris=len(T))


ITEMS, masked = [], []
for spec in OPT["items"].split(","):
    slug, folder, *glb = spec.split(":")
    folder = (ROOT / folder).resolve()
    settings = json.loads((ROOT / f"projects/{slug}/art/material.json").read_text(encoding="utf-8"))
    masked += settings["mask_slots"]
    gltf, binary = ll.read_glb(ROOT / (glb[0] if glb else f"projects/{slug}/art/mesh/{BODY}.glb"))
    names = ll.joint_names(gltf, 0)
    cloth, glass = textured(folder), None
    suffix = settings.get("glass_suffix")
    for m in gltf["meshes"]:
        is_glass = bool(suffix) and m["name"].split("_LOD")[0].endswith(suffix)
        if is_glass and glass is None:
            glass = textured(folder, True)
        q = load(gltf, binary, m, names, glass if is_glass else cloth)
        if is_glass:
            q["o"].visible_shadow = q["o"].visible_diffuse = False
        ITEMS.append(q)
FOLDER = ROOT / f"reference/game/bodies/{BODY}"
bg = json.loads((FOLDER / f"{BODY}_NKD_Body_A.gltf").read_text(encoding="utf-8"))
bb = (FOLDER / bg["buffers"][0]["uri"]).read_bytes()
hidden = [GREEN[s] for s in masked if s in GREEN]


def shown(a):
    g = a["COLOR_0"][:, 1].astype(float)
    g = g * 255 if a["COLOR_0"].dtype == np.float32 else g / np.iinfo(a["COLOR_0"].dtype).max * 255
    gone = np.zeros(len(a["T"]), bool)
    for h in hidden:
        gone |= (np.abs(g[a["T"]] - h) < 2.5).all(1)
    return ~gone


skin = plain((.62, .46, .38))
BODIES = [load(bg, bb, m, ll.joint_names(bg, i), skin, shown) for i, m in enumerate(bg["meshes"])]
if "head" in OPT:
    hp = (ROOT / OPT["head"]).resolve()
    hg = json.loads(hp.read_text(encoding="utf-8"))
    hb = (hp.parent / hg["buffers"][0]["uri"]).read_bytes()
    for i, m in enumerate(hg["meshes"]):
        if not m["extensions"]["EXT_lslib_profile"].get("LOD", 0) and "Mouth" not in m["name"]:
            eye = "Eyes_" in m["name"] or "Tear" in m["name"]
            q = load(hg, hb, m, ll.joint_names(hg, i), plain((.8, .8, .79), .2) if eye else skin)
            q.update(lod=0, until=np.inf, head=True)
            BODIES.append(q)
ANIM = {}


def deltas(pose):
    if pose == "rest":
        return {}
    tag, phase = pose.rsplit("-", 1)
    if tag not in ANIM:
        ANIM[tag] = anim_poses.Animation(ROOT / f"reference/game/anims/{BODY}_Rig_DFLT_{LOOPS[tag]}.dae")
    return anim_poses.world_deltas(SK, ANIM[tag], ANIM[tag].length * float(phase))


def set_pose(q, d):
    head = d.get("Head_M", np.eye(4))                     # the face bones are not in the body's rig
    M = np.array([d.get(b, head if q.get("head") else np.eye(4)) for b in q["names"]])
    X = np.concatenate([q["P"], np.ones((len(q["P"]), 1))], 1)
    P, N = np.zeros((len(X), 3)), np.zeros((len(X), 3))
    for k in range(q["J"].shape[1]):
        B = M[q["J"][:, k]]
        P += q["W"][:, k:k + 1] * np.einsum("nij,nj->ni", B[:, :3], X)
        N += q["W"][:, k:k + 1] * np.einsum("nij,nj->ni", B[:, :3, :3], q["N"])
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    me = q["o"].data
    me.vertices.foreach_set("co", (P @ TO_BLENDER.T).astype(np.float32).ravel())
    me.normals_split_custom_set((N @ TO_BLENDER.T)[q["loops"]].tolist())
    me.update()


sc.render.engine = "CYCLES"
tl.cycles_device(sc)
sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.seed = int(OPT.get("samples", 128)), False, 3
sc.view_settings.view_transform = "Standard"
world = bpy.data.worlds.new("w")
world.use_nodes = True
bgn = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bgn.inputs[0].default_value, bgn.inputs[1].default_value = (.45, .45, .45, 1), .8
sc.world = world
key = bpy.data.objects.new("key", bpy.data.lights.new("key", "AREA"))
key.data.energy, key.data.size = 160, 1.5
sc.collection.objects.link(key)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
sc.collection.objects.link(cam)
sc.camera = cam
VIEWS = dict(front=(0, 1, .08), back=(0, -1, .08), fl=(.6, .8, .12), bl=(.6, -.8, .12), left=(1, 0, .1), above=(.4, .7, .6))
BOX = (1.0, 1.9)                                          # metres of the picture: width, height
tan = np.tan(np.radians(FOV) / 2)


def shoot(path, distance, view):
    d = Vector(VIEWS[view]).normalized()
    t = Vector((0, 0, .88))
    cam.location = t + d * distance
    cam.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    ppm = LINES / (2 * distance * tan) * ZOOM             # pixels per metre at the figure
    w, h = int(BOX[0] * ppm) // 2 * 2, int(BOX[1] * ppm) // 2 * 2
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    cam.data.sensor_fit, cam.data.sensor_height = "VERTICAL", 24
    cam.data.lens = 12 / (h / ZOOM / 2 * (2 * tan / LINES))
    cam.data.clip_start, cam.data.clip_end = .05, 100
    right = Vector((0, 0, 1)).cross(d).normalized()
    key.location = t + d * 2.4 - right * 1.8 + Vector((0, 0, 1.6))
    key.rotation_euler = (t - key.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(str(path))
    a = np.array(im.pixels[:], np.float32).reshape(h, w, 4)[:, ::-1]        # mirrored: glTF's handedness is not the game's
    im.pixels.foreach_set(np.ascontiguousarray(a).ravel())
    im.filepath_raw, im.file_format = str(path), "PNG"
    im.save()
    bpy.data.images.remove(im)
    return np.clip(a[:, :, :3], 0, 1) * 255


distances = sorted({q["until"] for q in ITEMS if q["until"] < 1e6})
want = [int(x) for x in OPT["levels"].split(",")] if "levels" in OPT else range(1, len(distances) + 1)
for pose in OPT.get("poses", "rest").split(","):
    d = deltas(pose)
    for q in ITEMS + BODIES:
        set_pose(q, d)
    for view in OPT.get("views", "fl").split(","):
        for n in want:
            far = distances[n - 1]
            body_level = next((q["lod"] for q in BODIES if not q.get("head") and far < q["until"]), 0)
            for q in BODIES:
                q["o"].hide_render = not q.get("head") and q["lod"] != body_level
            for dist, tag in [(far, "")] + ([(2.2, "_near")] if OPT.get("near") == "1" else []):
                got = []
                for level, name in ((0, "_full"), (n, "")):
                    for q in ITEMS:
                        q["o"].hide_render = q["lod"] != level
                    got.append(shoot(OUT / f"{pose}_{view}_L{n}{tag}{name}.png", dist, view))
                df = np.abs(got[0] - got[1]).max(2)
                fig = np.abs(got[0] - np.median(got[0][:4], axis=(0, 1))).max(2) > 6
                print(f"OUT {pose} {view} level {n} from {dist} m ({got[0].shape[1]} x {got[0].shape[0]}): figure {int(fig.sum()):,} px, "
                      f"mean difference {df[fig].mean():.2f}, over 12: {(df > 12).sum() / fig.sum():.2%}, over 25: {(df > 25).sum() / fig.sum():.2%}", flush=True)
