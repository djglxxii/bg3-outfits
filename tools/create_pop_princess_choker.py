"""Pop Princess Outfit, stage 3: the Choker and Navel Bar item's two pieces (HUM_F), in their own collection PP_ChokerItem.

- PP_Choker: a black lace choker, worn close to the skin, almost a tattoo (the user, 2026-12-03). One thin wall, GAP off
  the largest of the heads' necks (the body mesh stops at the neck's base, so it is fitted to the heads: meshlib.NeckField,
  the Harlequin choker's method, passed in game). The lace's openwork is the texture's alpha (stage 6), so this is a plain
  band: BAND_H tall [the example photo, projects/pop-princess/reference/source/choker-example.png: about 18 mm], its middle
  at BAND_Z [the Harlequin choker's, from its source]. No clasp: the hair covers the back [mine]. Region 1.
- PP_NavelBar: a curved navel barbell with two plain silver balls (the user: "plain silver balls"). The HUM_F navel is
  painted in the skin's normal map, not modelled: its pit at z 1.1648 and its upper rim at 1.1739 on the midline [measured
  from HUM_F_NKD_Body_A_NM through the body's UVs; docs/developer-handbook.md, 2026-12-03 navel entry]. The lower ball sits
  in the pit, sunk SINK_B of its radius; the bar rises from it along the skin and goes in under the rim; the upper ball
  sits on the skin above, sunk SINK_T, with a short stub into the skin. Sizes are common for navel jewellery [mine]: a
  1.6 mm bar, a 5 mm upper and a 6 mm lower ball. Region 2.

  blender.cmd --background reference/game/workbench/pop-princess.blend --python-exit-code 1
      --python tools/create_pop_princess_choker.py -- [--save] [--render]
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE, RENDER = "--save" in ARGS, "--render" in ARGS
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
MM = 0.001
COLL, MAT = "PP_ChokerItem", "PP_Choker"
REVIEW = ROOT / "projects/pop-princess-choker/review"
BODY = "HUM_F_NKD_Body_A_Mesh"
HEAD = ROOT / "reference/game/workbench/build-aerobics-sweatbands/heads/HUM_F_NKD_Head_B.gltf"

BAND_Z = float(OPT.get("band-z", 1.574))
BAND_H = float(OPT.get("band-h", 18.0)) * MM
GAP = float(OPT.get("gap", 1.0)) * MM          # off the largest neck [mine; Harlequin's solid band: 1.5]
N, ROWS = 192, 7

PIT = Vector((0.0, 0.1158, 1.1648))            # [measured, see above]
RIM = Vector((0.0, 0.1154, 1.1739))
TOP_Z = float(OPT.get("top-z", 1.1795))        # the upper ball's centre height [mine; Sugewa's piercing ends at 1.180]
R_T, R_B, R_BAR = 2.5 * MM, 3.0 * MM, 0.8 * MM
SINK_B, SINK_T = 0.4, 0.5                      # share of each ball's radius below the skin [mine]
SKIRT_TOP = 1.155                              # both skirts' front waistband top [measured]

if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
body = bpy.data.objects[BODY]
BV, BF = ml.world_mesh(body, triangles=True)
SKIN = BVHTree.FromPolygons([tuple(v) for v in BV], BF, all_triangles=True)

# ------------------------------------------------------------------------------------------------- the choker
neck = ml.NeckField(ROOT / "reference/game/workbench/build-sock-hop-scarf/neck.npz")
assert neck.covers(BAND_Z - BAND_H, BAND_Z + BAND_H), "the neck field doesn't cover the band"
lines = neck.band_lines(BAND_Z, BAND_H, GAP, N)
grid = []
for i in range(N):
    a = 360.0 * i / N
    row = []
    for j in range(ROWS):
        f = j / (ROWS - 1)
        z = BAND_Z - BAND_H / 2 + BAND_H * f
        row.append(neck.point(z, a, lines[i][0] * (1 - f) + lines[i][1] * f))
    grid.append(row)
band = ml.Part()
band.add([p for row in grid for p in row],
         [(i * ROWS + j, i * ROWS + j + 1, ((i + 1) % N) * ROWS + j + 1, ((i + 1) % N) * ROWS + j)
          for i in range(N) for j in range(ROWS - 1)], [1] * (N * (ROWS - 1)))
# face outward: the first face's normal against the neck's centre
f0 = band.faces[0]
c0 = sum((band.verts[k] for k in f0), Vector()) / 4
if ml.newell(band.verts, f0).dot(c0 - Vector((0.0, neck.cy_at(c0.z), c0.z))) < 0:
    band.faces = [tuple(reversed(f)) for f in band.faces]
choker, ch_tris = ml.make_object("PP_Choker", band, COLL, MAT, tag_attr="PP_Region")

# ------------------------------------------------------------------------------------------------- the navel bar
def skin_at(p):
    q, n, _, _ = SKIN.find_nearest(p)
    n = Vector(n)
    return q, (n if n.y > 0 else -n)


pit_s, n_pit = skin_at(PIT)
rim_s, n_rim = skin_at(RIM)
top_s, n_top = skin_at(Vector((0.0, PIT.y, TOP_Z)))
c_b = pit_s + n_pit * (R_B * (1 - SINK_B))
c_t = top_s + n_top * (R_T * (1 - SINK_T))
bar = ml.Part()
bar.extend(ml.sphere(c_b, R_B, n=20, m=12, tag=2, axis=n_pit))
bar.extend(ml.sphere(c_t, R_T, n=18, m=10, tag=2, axis=n_top))
# the visible bar: out of the lower ball's top, up along the skin, in under the rim (a quadratic curve)
p0 = c_b + Vector((0, 0, R_B * 0.6))
p1 = rim_s + n_rim * (R_BAR * 1.6)
p2 = rim_s + Vector((0, 0, 1.5 * MM)) - n_rim * (2.0 * MM)
side = Vector((1, 0, 0))


def station(p, d):
    d = d.normalized()
    out = d.cross(side).normalized()
    return dict(c=p, along=d, side=side, out=out)


sts = []
for k in range(9):
    t = k / 8
    p = p0 * (1 - t) ** 2 + p1 * 2 * t * (1 - t) + p2 * t * t
    d = (p1 - p0) * 2 * (1 - t) + (p2 - p1) * 2 * t
    sts.append(station(p, d))
v, f = ml.tube(sts, R_BAR, 10, tip=0.5)
bar.add(v, f, [2] * len(f))
# the stub under the upper ball, into the skin
s0, s1 = c_t, top_s - n_top * (2.0 * MM)
v, f = ml.tube([station(s0.lerp(s1, k / 3), s1 - s0) for k in range(4)], R_BAR, 10, tip=0.5)
bar.add(v, f, [2] * len(f))
navel, nb_tris = ml.make_object("PP_NavelBar", bar, COLL, MAT, tag_attr="PP_Region")

# ------------------------------------------------------------------------------------------------- checks
def tri_mesh(obj):
    V, F = ml.world_mesh(obj, triangles=True)
    return V, F, BVHTree.FromPolygons([tuple(x) for x in V], F, all_triangles=True)


CV, CF, ctree = tri_mesh(choker)
NV, NF, ntree = tri_mesh(navel)
least = min(neck.clearance(p) for p in CV)
ring = [grid[i][ROWS // 2] for i in range(N)]
info = {
    "choker": {"triangles": ch_tris, "band_z": [round(BAND_Z - BAND_H / 2, 4), round(BAND_Z + BAND_H / 2, 4)],
               "height_mm": round(BAND_H / MM, 1), "gap_mm": GAP / MM,
               "round_at_middle_mm": round(sum((ring[i] - ring[i - 1]).length for i in range(N)) / MM, 1),
               "least_offset_off_largest_neck_mm": round(least / MM, 2),
               "radius_front_back_side_mm": [round(lines[0].mean() / MM, 1), round(lines[N // 2].mean() / MM, 1),
                                             round(lines[N // 4].mean() / MM, 1)],
               "crossings_with_body": len(ctree.overlap(SKIN))},
    "navel_bar": {"triangles": nb_tris, "lower_ball_centre": [round(x, 4) for x in c_b], "upper_ball_centre": [round(x, 4) for x in c_t],
                  "lowest_z": round(min(p.z for p in NV), 4), "highest_z": round(max(p.z for p in NV), 4),
                  "clear_of_skirt_top_mm": round((min(p.z for p in NV) - SKIRT_TOP) / MM, 1),
                  "proud_of_skin_mm": round(max((p - skin_at(p)[0]).dot(skin_at(p)[1]) for p in NV) / MM, 2)},
}
for name in ("PP_Skirt", "PP_SkirtCovered", "PP_Top", "PP_TeeCovered"):
    o = bpy.data.objects.get(name)
    if o is not None:
        info["navel_bar"][f"crossings_with_{name}"] = len(ntree.overlap(tri_mesh(o)[2]))
        info["choker"][f"crossings_with_{name}"] = len(ctree.overlap(tri_mesh(o)[2]))
REVIEW.mkdir(parents=True, exist_ok=True)
(REVIEW / "stage3-choker.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
print("OUT", json.dumps(info))

# ------------------------------------------------------------------------------------------------- clay review
if RENDER:
    old = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(HEAD))
    head = [o for o in bpy.data.objects if o not in old]
    show = {"PP_Choker": (0.06, 0.06, 0.07), "PP_NavelBar": (0.82, 0.82, 0.85), BODY: (0.72, 0.55, 0.47),
            "PP_Top": (0.55, 0.36, 0.48), "PP_Skirt": (0.33, 0.28, 0.42), "PP_Briefs": (0.33, 0.28, 0.42)}
    for o in head:
        if o.type == "MESH" and "LOD" not in o.name:
            show[o.name] = (0.72, 0.55, 0.47)
    sc = bpy.context.scene
    for o in sc.objects:
        if o.type == "MESH":
            o.hide_render = o.name not in show
            if o.name in show:
                o.color = (*show[o.name], 1.0)
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light, sh.color_type, sh.show_cavity, sh.show_backface_culling, sh.show_shadows = "STUDIO", "OBJECT", True, False, False
    sc.view_settings.view_transform = "Standard"
    sc.render.resolution_x = sc.render.resolution_y = 900
    sc.render.film_transparent = False
    if sc.world is None:
        sc.world = bpy.data.worlds.new("World")
    sc.world.color = (0.045, 0.045, 0.05)
    cd = bpy.data.cameras.new("ReviewCam")
    cd.type = "ORTHO"
    cam = bpy.data.objects.new("ReviewCam", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    shots = {"neck-front": (Vector((0, 0.03, BAND_Z)), Vector((0, 1, 0.08)), 0.16),
             "neck-34": (Vector((0, 0.03, BAND_Z)), Vector((0.75, 0.66, 0.1)), 0.16),
             "neck-back": (Vector((0, 0.0, BAND_Z)), Vector((0.25, -1, 0.15)), 0.16),
             "navel-front": (Vector((0, PIT.y, 1.17)), Vector((0, 1, 0.05)), 0.07),
             "navel-side": (Vector((0, PIT.y, 1.17)), Vector((1, 0.15, 0.05)), 0.07),
             "midriff": (Vector((0, 0.08, 1.24)), Vector((0, 1, 0.08)), 0.34)}
    for name, (tgt, d, scale) in shots.items():
        d = d.normalized()
        cam.location = tgt + d * 2.0
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        cd.ortho_scale, cd.clip_start, cd.clip_end = scale, 0.5, 4.0
        path = REVIEW / f"stage3-{name}.png"
        sc.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(str(path))                       # mirrored, so it reads as a photo would
        w, h = im.size
        px = np.array(im.pixels[:], np.float32).reshape(h, w, 4)[:, ::-1]
        im.pixels.foreach_set(px.ravel())
        im.filepath_raw, im.file_format = str(path), "PNG"
        im.save()
        print("OUT render", path)
    for o in head:
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.objects.remove(cam)
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
