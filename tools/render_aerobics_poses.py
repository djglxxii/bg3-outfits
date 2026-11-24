"""Posed review renders of the skinned Aerobics items (stage 4). Never saves.

  blender.cmd --background reference/game/workbench/aerobics.blend --python-exit-code 1
      [--python tools/skin_aerobics_leotard.py] --python tools/render_aerobics_poses.py -- outdir=<dir>
      [shots=<name>,...] [anim=<LSLib DAE> times=t1,... anim_tag=run]
  ... [--python tools/skin_aerobics_footwear.py] --python tools/render_aerobics_poses.py -- item=footwear
      outdir=<dir> fshots=@<file> [shots=...] [anims=tag:<LSLib DAE>,...]
  ... [--python tools/skin_aerobics_sweatbands.py] --python tools/render_aerobics_poses.py -- item=sweatbands
      outdir=<dir> fshots=@<file> [shots=...] [anims=tag:<LSLib DAE>,...]

item=footwear draws the footwear item's seven pieces on the body without the regions it masks (feet, shins), in
the poses of tools/check_aerobics_footwear_poses.py; a shot's pose may be a game frame <tag>-<t> of one of the
anims= loops. Its shots come from fshots: one per line, pose|piece|x,y,z (rest target)|dx,dy,dz (to the camera)|
ortho scale|near|label.
item=sweatbands draws the headband and wristbands on the whole body (the item masks nothing), in the poses of
tools/check_aerobics_sweatbands_poses.py, with fshots as above.

Then compose: python tools/render_aerobics_poses.py --compose <dir> <sheet.png>

Workbench, one flat colour per piece, on the whole body (the leotard masks only separate meshes). The poses are
tools/check_aerobics_leotard_poses.py's. Each shot's camera follows a rest point on a piece: it aims at that point
plus the mean posed displacement of the piece's vertices within 3 cm of it, and clips everything more than `near`
metres in front of it. Adapted from tools/render_dorothy_poses.py. Writes <outdir>/<shot>.png and shots.json.

Shading is the game's (normals=game, the default): each posed mesh is drawn with its rest corner normals turned by
the vertex's blended bone rotations, as the game's skinning does, instead of Blender's normals recomputed from the
bent faces. Recomputed normals pick up every change in the weights' slope as a facet, and cavity shading makes it
louder: in run-0.80 the leotard's front panel looked lumpy (the user, 2026-11-22) while its game normals and the
vanilla body's both shade smoothly (.claude/skills/bg3-outfit-blender/references/skinning.md,
"Test in poses"). normals=blender gives the old look.
"""
import json
import sys
from pathlib import Path


def compose(src, out):
    from PIL import Image, ImageDraw
    src = Path(src)
    shots = json.loads((src / "shots.json").read_text(encoding="utf-8"))
    n, cols, w, gap = len(shots), 6, 360, 6
    rows = (n + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (w + gap) - gap, rows * (w + gap) - gap), (31, 31, 33))
    for k, s in enumerate(shots):
        im = Image.open(src / f"{s['name']}.png").convert("RGB").resize((w, w), Image.LANCZOS)
        ImageDraw.Draw(im).text((6, 5), s["label"], fill=(235, 235, 235))
        sheet.paste(im, ((k % cols) * (w + gap), (k // cols) * (w + gap)))
    sheet.save(out)
    print("OUT sheet", out, sheet.size)


if "--compose" in sys.argv:
    i = sys.argv.index("--compose")
    compose(sys.argv[i + 1], sys.argv[i + 2])
    sys.exit(0)

import bpy  # noqa: E402
from mathutils import Quaternion, Vector  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
ns = {"__name__": "bg3_check_garment"}
exec(open(ROOT / ".claude/skills/bg3-outfit-blender/scripts/check_garment.py").read(), ns)
opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a and not a.startswith("--"))
OUTDIR = Path(opts["outdir"]).resolve()
OUTDIR.mkdir(parents=True, exist_ok=True)
ITEM = opts.get("item", "leotard")
COLOURS = {"AER_Leotard": (0.86, 0.24, 0.52), "AER_Belt": (0.42, 0.22, 0.78), "AER_Buckle": (0.60, 0.42, 0.95),
           "AER_Slider": (0.60, 0.42, 0.95)}
if ITEM == "footwear":                     # review colours: distinct per piece, near the planned ones
    COLOURS = {"AER_SneakerUpper": (0.88, 0.88, 0.90), "AER_SneakerSole": (0.80, 0.76, 0.66),
               "AER_SneakerFacings": (0.62, 0.74, 0.92), "AER_SneakerEyelets": (0.35, 0.35, 0.40),
               "AER_SneakerLaces": (0.95, 0.86, 0.45), "AER_SneakerTongue": (0.70, 0.88, 0.72),
               "AER_LegWarmer": (0.95, 0.50, 0.62)}
if ITEM == "sweatbands":
    COLOURS = {"AER_Headband": (0.95, 0.50, 0.62), "AER_Wristband": (0.95, 0.50, 0.62)}
SKIN = (0.72, 0.55, 0.47)
rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
if ITEM == "footwear":                     # the body without the faces the item masks (feet 150, shins 36)
    import bmesh
    _src = body
    body = _src.copy()
    body.data = _src.data.copy()
    body.name = "AER_RenderBody"
    bpy.context.scene.collection.objects.link(body)
    _col = body.data.color_attributes["Color"]
    _gone = {p.index for p in body.data.polygons
             if any(all(abs(_col.data[li].color[1] * 255 - c) < 2.5 for li in p.loop_indices) for c in (150, 36))}
    _bm = bmesh.new()
    _bm.from_mesh(body.data)
    _bm.faces.ensure_lookup_table()
    bmesh.ops.delete(_bm, geom=[f for f in _bm.faces if f.index in _gone], context="FACES")
    _bm.to_mesh(body.data)
    _bm.free()
    _src.hide_render = True
up, forward, lateral = ns["_axes"](rig)
b = rig.data.bones


def arm_axis(side, toward):
    return (b["Elbow_" + side].head_local - b["Shoulder_" + side].head_local).normalized().cross(toward).normalized()


spine = ("Spine1_M", "Spine2_M", "Chest_M")
POSES = {"rest": []}
POSES.update(ns["_poses"](rig))
POSES.update({
    "arms-up-100": [("Shoulder_L", arm_axis("L", up), 100), ("Shoulder_R", arm_axis("R", up), 100)],
    "arms-forward-90": [("Shoulder_L", arm_axis("L", forward), 90), ("Shoulder_R", arm_axis("R", forward), 90)],
    "bend-forward-36": [(s, lateral, -12) for s in spine],
    "bend-back-24": [(s, lateral, 8) for s in spine],
    "twist-36": [(s, up, 12) for s in spine],
    "crouch": [("Hip_L", lateral, 75), ("Hip_R", lateral, 75), ("Knee_L", lateral, -110), ("Knee_R", lateral, -110)],
    "kneel": [("Hip_L", lateral, 95), ("Knee_L", lateral, -125), ("Hip_R", lateral, -10), ("Knee_R", lateral, -95)],
    "leg-side-35": [("Hip_L", forward, -35)],
    "leg-back-25": [("Hip_L", lateral, -25), ("Knee_L", lateral, -30)],
})
if ITEM == "footwear":
    sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
    import skinlib as sl
    POSES = {"rest": []}
    POSES.update(sl.standard_poses(rig))
    POSES.update(sl.foot_poses(rig))
    POSES.update({k: v for k, v in sl.body_poses(rig).items() if k in ("crouch", "kneel", "leg-side-30", "leg-back-20")})
if ITEM == "sweatbands":
    sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
    import skinlib as sl
    POSES = {"rest": []}
    POSES.update(sl.standard_poses(rig))
    POSES.update({k: v for k, v in sl.body_poses(rig).items() if k.startswith("arms-")})
    POSES.update(sl.wrist_poses(rig))
if "anim" in opts:
    sys.path.insert(0, str(ROOT / "tools"))
    import anim_poses
    _skel, _anim = anim_poses.Skeleton("HUM_F"), anim_poses.Animation(Path(opts["anim"]))
    for _t in map(float, opts["times"].split(",")):
        POSES[f"{opts.get('anim_tag', 'anim')}-{_t:.2f}"] = anim_poses.world_deltas(_skel, _anim, _t)
ANIMS = {}
if "anims" in opts:                        # game frames named <tag>-<t>, read when a shot asks for one
    sys.path.insert(0, str(ROOT / "tools"))
    import anim_poses
    _skel = anim_poses.Skeleton("HUM_F")
    ANIMS = {k: anim_poses.Animation(Path(v)) for k, v in (a.split(":", 1) for a in opts["anims"].split(","))}


def pose_moves(pose):
    if pose not in POSES and pose.rsplit("-", 1)[0] in ANIMS:
        tag, t = pose.rsplit("-", 1)
        POSES[pose] = anim_poses.world_deltas(_skel, ANIMS[tag], float(t))
    return POSES[pose]

L = "AER_Leotard"
CROTCH, CROTCH_D = (0.0, 0.0, 0.95), (0.0, 0.45, -1)             # from below and in front
GROIN, GROIN_D = (0.03, 0.05, 0.97), (0.35, 1, -0.25)            # the left groin from the front, low
SEAT, SEAT_D = (0.0, -0.07, 0.98), (0.2, -1, -0.3)
HIP, HIP_D = (-0.10, 0.08, 1.02), (-0.55, 1, 0.45)
# shot: (pose, followed piece, rest target, direction from target to camera, ortho scale, near, label)
SHOTS = {}
for pose in ("rest", "stride", "leg-side-35", "run-0.70", "run-0.80", "kneel"):
    SHOTS[f"crotch-{pose}"] = (pose, L, CROTCH, CROTCH_D, 0.20, 0.12, f"{pose}: crotch from below")
for pose in ("rest", "run-0.00", "run-0.70", "leg-side-35"):
    SHOTS[f"groin-{pose}"] = (pose, L, GROIN, GROIN_D, 0.20, 0.25, f"{pose}: left groin")
for pose in ("rest", "leg-back-25", "pelvis-twist", "run-0.10", "run-0.80"):
    SHOTS[f"seat-{pose}"] = (pose, L, SEAT, SEAT_D, 0.26, 0.30, f"{pose}: seat")
for pose in ("sit", "crouch"):
    SHOTS[f"hip-{pose}"] = (pose, L, HIP, HIP_D, 0.36, 0.5, f"{pose}: right hip crease")
SHOTS.update({
    "front-run-0.80": ("run-0.80", L, (0.0, 0.08, 1.15), (0.6, 1, 0.1), 0.80, 1.0, "run-0.80: three-quarter"),
    "back-run-0.30": ("run-0.30", L, (0.0, -0.08, 1.15), (0.6, -1, 0.1), 0.80, 1.0, "run-0.30: back three-quarter"),
    "arms-up-100": ("arms-up-100", L, (0.0, 0.0, 1.35), (0.7, 1, 0.1), 0.60, 1.0, "arms-up-100"),
    "arms-forward-90": ("arms-forward-90", L, (0.12, 0.02, 1.40), (1, 0.3, 0.2), 0.36, 0.25,
                        "arms-forward-90: left armhole"),
    "buckle-bend-forward-36": ("bend-forward-36", "AER_Belt", (0.0, 0.12, 1.20), (0.5, 1, 0.3), 0.20, 0.2,
                               "bend-forward-36: buckle"),
    "slider-bend-back-24": ("bend-back-24", "AER_Belt", (0.0, -0.05, 1.20), (0.5, -1, 0.3), 0.20, 0.2,
                            "bend-back-24: slider"),
})
if ITEM in ("footwear", "sweatbands"):
    SHOTS = {}
    _fs = opts.get("fshots", "")
    if _fs.startswith("@"):                # a file of shot specs, one per line (cmd mangles | in arguments)
        _fs = ";".join(ln.strip() for ln in Path(_fs[1:]).read_text(encoding="utf-8").splitlines()
                       if ln.strip() and not ln.startswith("#"))
    for spec in _fs.split(";"):
        if spec:                           # pose|piece|x,y,z|dx,dy,dz|scale|near|label
            pose, piece, tgt, d, scale, near, label = spec.split("|")
            SHOTS[f"{pose}-{label.replace(' ', '_')}"] = (pose, piece, tuple(map(float, tgt.split(","))),
                                                          tuple(map(float, d.split(","))), float(scale),
                                                          float(near), f"{pose}: {label}")
chosen = opts["shots"].split(",") if "shots" in opts else [s for s in SHOTS if SHOTS[s][0] in POSES
                                                            or SHOTS[s][0].rsplit("-", 1)[0] in ANIMS]
GAME_NORMALS = opts.get("normals", "game") == "game"
DRAWN = [n for n in COLOURS] + [body.name]


def _rest_skin(o):
    """Per corner: the rest normal (world) and the vertex's normalized weights, read once."""
    names = {g.index: g.name for g in o.vertex_groups}
    W = []
    for v in o.data.vertices:
        ws = [(names[g.group], g.weight) for g in v.groups if g.weight > 0]
        tot = sum(x for _, x in ws) or 1.0
        W.append([(b, x / tot) for b, x in ws])
    M = o.matrix_world.to_3x3().inverted().transposed()
    me = o.data
    return [(M @ c.vector).normalized() for c in me.corner_normals], [lp.vertex_index for lp in me.loops], W


REST_SKIN = {}


def game_normal_copies():
    """Posed copies of the drawn meshes with the game's skinned normals; the originals hidden from the render."""
    Wm, Wi = rig.matrix_world, rig.matrix_world.inverted()
    R = {pb.name: (Wm @ pb.matrix @ pb.bone.matrix_local.inverted() @ Wi).to_3x3() for pb in rig.pose.bones}
    dg = bpy.context.evaluated_depsgraph_get()
    out = []
    for n in DRAWN:
        o = bpy.data.objects[n]
        if n not in REST_SKIN:
            REST_SKIN[n] = _rest_skin(o)
        cn, lv, W = REST_SKIN[n]
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        me.transform(o.matrix_world)
        for p in me.polygons:
            p.use_smooth = True
        me.normals_split_custom_set([tuple(sum((R[b] @ cn[k] * x for b, x in W[lv[k]]), Vector()).normalized())
                                     for k in range(len(cn))])
        c = bpy.data.objects.new(n + "_game", me)
        scene.collection.objects.link(c)
        c.color = o.color
        o.hide_render = True
        out.append(c)
    return out

scene = bpy.context.scene
for o in scene.objects:
    if o.type == "MESH":
        o.hide_render = o.name not in COLOURS and o is not body
        o.color = (COLOURS.get(o.name, SKIN)) + (1.0,)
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
scene.render.resolution_x = scene.render.resolution_y = 520
scene.render.film_transparent = False
scene.render.image_settings.file_format = "PNG"
cd = bpy.data.cameras.new("AER_PoseCam")
cd.type = "ORTHO"
cam = bpy.data.objects.new("AER_PoseCam", cd)
scene.collection.objects.link(cam)
scene.camera = cam

REST = {n: [bpy.data.objects[n].matrix_world @ v.co for v in bpy.data.objects[n].data.vertices]
        for n in {SHOTS[s][1] for s in chosen}}
saved = {pb.name: (pb.rotation_mode, pb.rotation_quaternion.copy(), pb.location.copy()) for pb in rig.pose.bones}
pp = rig.data.pose_position
done = []
try:
    rig.data.pose_position = "POSE"
    for name in chosen:
        pose, follow, target, d, scale, near, label = SHOTS[name]
        for pb in rig.pose.bones:
            pb.rotation_mode = "QUATERNION"
            pb.rotation_quaternion = Quaternion((1, 0, 0, 0))
            pb.location = Vector()
        moves = pose_moves(pose)
        if isinstance(moves, dict):
            anim_poses.apply(rig, moves)
        else:
            for bone, axis, deg in moves:
                ns["_rotate"](rig, bone, axis, deg)
        bpy.context.view_layer.update()
        o = bpy.data.objects[follow]
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
        m = e.to_mesh()
        posed = [o.matrix_world @ v.co for v in m.vertices]
        e.to_mesh_clear()
        tgt = Vector(target)
        idx = [i for i, p in enumerate(REST[follow]) if (p - tgt).length < 0.03]
        shift = sum((posed[i] - REST[follow][i] for i in idx), Vector()) / max(1, len(idx))
        dv = Vector(d).normalized()
        cam.location = tgt + shift + dv * 2.0
        cam.rotation_euler = (-dv).to_track_quat("-Z", "Y").to_euler()
        cd.ortho_scale = scale
        cd.clip_start, cd.clip_end = 2.0 - near, 4.0
        scene.render.filepath = str(OUTDIR / f"{name}.png")
        copies = game_normal_copies() if GAME_NORMALS else []
        bpy.ops.render.render(write_still=True)
        for c in copies:
            me = c.data
            bpy.data.objects.remove(c)
            bpy.data.meshes.remove(me)
        for n in DRAWN:
            bpy.data.objects[n].hide_render = False
        done.append({"name": name, "pose": pose, "label": label})
        print("OUT", name, f"{len(idx)} vertices near the target")
finally:
    for pb in rig.pose.bones:
        pb.rotation_mode, pb.rotation_quaternion, pb.location = saved[pb.name]
    rig.data.pose_position = pp
    bpy.context.view_layer.update()
(OUTDIR / "shots.json").write_text(json.dumps(done, indent=1), encoding="utf-8")
