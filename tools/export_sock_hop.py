"""Sock Hop Outfit, stage 7: export the dress as one skinned GLB (HUM_F), with its skirt as a Cloth mesh.

Copied from tools/export_y2k.py; the cloth mesh as tools/export_dorothy.py flags its ribbons. Each mesh's pieces are copied,
joined with one material and exported from a scene holding only the item's meshes and the Armature (references/blender-recipes.md
section 4). The workbench is never saved.

- **Six meshes**, Body, Skirt, Skin, Fur, Scarf, then Skirt_Proxy (the visual's ObjectIDs end in that order; a proxy goes
  after every drawn mesh, or the game gives the drawn meshes after it the wrong material, as 1.0.0.14's thigh skin showed):
  - Body: the top, the collar, the belt, the buckle and the bloomers, skinned (tools/skin_sock_hop_dress.py);
  - Skirt: the skirt and its inside, the petticoat (stage 3d, wound inward), flagged Cloth, its colour attribute Col as COLOR_0
    (red 1 where the game simulates, 0 held, as B1 was painted; tools/create_sock_hop_skirt.py). Its settings, art/cloth.json,
    are B9 blue's (the rough test 1.0.0.10, "B9 Blue is it") at spring 100 (the user on 1.0.0.13, 2026-11-25: "I think setting
    the spring to 100 is about as good as it's going to get"); its colliders, art/cloth_collider.json, the rough test's
    (Dorothy's fitted arms and the hands) with wider wrists and fingers (1.0.0.13);
  - Skirt_Proxy: the skirt's outside alone (SH_Region 79), flagged Cloth and ClothPhysics: the game simulates it, doesn't draw
    it, and moves the drawn skirt with it (docs/windows-workflow.md, "Cloth settings and proxies"). Each petticoat vertex then
    follows the particle 3 mm outside it, so the two layers swing as one and can't pass through each other: on 1.0.0.13, with
    both layers simulated, a vertical white line of petticoat popped through the skirt in the run (the user, 2026-11-25).
    Queen's Garments moves its dress's inner layer, 0.3 mm inside, by the outer's proxy the same way;
  - Skin: the body's own thighs below the bloomers' edge, drawn with the character's skin (art/material.json skin_suffix);
  - Fur: the collar's fur cards (tools/create_sock_hop_collar_fur.py), with their own custom normals (the collar's under each
    vertex), apart from Body so joining doesn't touch the other pieces' normals. They share one sprite's UVs, each tent laid
    out whole, so the UV gate holds for them too;
  - Scarf: the neck scarf's band, knot and ends (tools/create_sock_hop_scarf.py, skin_sock_hop_scarf.py; uv_sock_hop_dress.py
    --scarf). Every part of it is closed, with its own thickness (the band 7 mm, the ends up to 7 mm), so the dress's one-sided
    shader draws it from every side. In 1.0.0.25 each end was one sheet and got a back here (BACK, add_back: the same faces
    wound the other way, on the same places, added after the UV winding gate); the user found it "a thin piece of paper".
- The piece lists together must match the item's collection, SH_DressItem, or the export refuses.
- Every piece but the thigh skin is laid out whole (tools/uv_sock_hop_dress.py), so no exported triangle may be folded in its UV island or wound
  against its side. The thigh skin takes the body's own UVs here, face by face from the body's faces at the same places: the
  skin material reads the body's maps, and the piece as built (tools/create_sock_hop_bloomers.py) carries only a provisional
  projection, which drew random patches of the body's skin in game (1.0.0.11 and 1.0.0.12).
- check_garment must report no FAIL on any mesh (the skirt's with its cloth-paint check), and the meshes must not cross at rest.
  Under the belt the petticoat lies exactly on the skirt (0.0 m apart): faces that share their places are not crossings.
- No distance versions: the builder refuses LODs on an item with a Cloth mesh.
- **The petticoat lies PETTICOAT_INSET inside the skirt** everywhere out from under the belt (z below INSET_BELOW_Z), so the
  game welds none of its particles to the skirt's. 1.0.0.11 (the two layers on the same places) showed faceted dark streaks
  over the whole swinging part; 1.0.0.12 (only the swinging part inset) still showed them in a ring along the held edge,
  most likely where the last held row's two layers were still one particle beside the swinging ones (the user's screenshots,
  2026-11-25).
  Under the belt the layers stay together: they are held, and drew cleanly.
- The thigh skin carries COLOR_0 black (no region code), as the rough test's skin pieces did, and lies on the body's places.
- --variants=<slug>:<spring>,...: the same dress again as other projects (the rough test's, renamed) with only
  AnimDriveSpringForce changed, so the stiffness can be weighed in game against the hands (in the game's idle they hang 9-14 cm
  inside the skirt's drawn width, and spring 500 holds it there; scratchpad hands_vs_skirt.py, 2026-11-25).
- **The proxy's paint is graded** (the drawn skirt keeps 0 or 1): red grows from GRADE_START at the first free row to 1 GRADE
  below it, as the game's skirt proxies are painted (free from z 1.08, half at 1.0, wholly from 0.87; the drawn mesh starts
  where the proxy's red is about a quarter: .claude/skills/bg3-outfit-blender/references/cloth.md §4). The drawn
  skirt keeps 0 or 1. On 1.0.0.16 the user saw the held edge in the run ("you can clearly see where the dress is stationary and
  where it transitions to being fluid", 2026-11-26); the held part can't end higher, so this fades the simulation in under it.
  The A/B in 1.0.0.17 (the user: "Test Dress B is much better. its less noticeable") made it the dress's own; of 12, 20 and 30 cm
  in 1.0.0.18 the user took 30 ("let's go with C and move on", 2026-11-26), which reaches 1 only near the rear hem. In the
  sneak the leg then came through the skirt's front (1.0.0.21); of 30 all round, 12 in front with 30 behind, and paint at once
  (1.0.0.23) the user took 12/30 ("There is still some slight clipping but its good enouhg. regular running movement looks
  natural", 2026-11-27), so GRADE is a (front, rear) pair, graded by each column's side as --graded's <front>/<rear>.
- --graded=<slug>:<cm>: the same dress again as another project, with its proxy's paint graded over <cm> instead; 0 paints it
  at once (as 1.0.0.16); <front>/<rear> grades each column by its side: <front> cm within FRONT_DEG of straight ahead, <rear>
  from REAR_DEG round, smoothly between. Why: in the sneak the bloomers stand up to 14 mm through the front of the skirt's
  skinned shape, about mid-thigh (z .84-.91 at rest; stage 4), where the 30 cm grade leaves the proxy's red at about .73; the
  user saw "the leg is clipping through the dress" there on 1.0.0.21 (2026-11-27), and before the grade (1.0.0.16) that
  cloth was wholly free.

  blender.cmd --background reference/game/workbench/sock-hop.blend --python-exit-code 1 --python tools/export_sock_hop.py
      -- [--variants=sock-hop-test-b1:200,sock-hop-test-d:300] [--graded=sock-hop-test-d:12/30,sock-hop-test-b1:0]
      --graded=<slug>:<front>/<rear>@<front deg>/<rear deg> also moves where the front's length ends and the rear's starts
      (FRONT_DEG, REAR_DEG); 12/30@110/150 frees the sides as the front, where the human run's hands meet the skirt.
      --eased=<slug>:<mm>[@<top>/<full>] eases the skirt's back out <mm> (REAR_EASE; the dress's own 6) from <top> m down,
      whole from <full> m (the dress's 1.15/1.07, over the seat); 15@1.03/0.95 (test dress D) cleared the body's own thigh
      capsules, which the human loops push into the held rear (the white flash on Shadowheart, 2026-11-27).
      The flash was the bloomers: in the human run they come 2.4 mm through the held skirt at her left buttock (z 1.016)
      in 14% of the frames (temp/sh/seat.py); @1.15/1.07 eases the seat itself, where the skirt is held.
      --unlined=<slug>[:<mm>] leaves the petticoat out and draws the skirt on both sides (two_sided_suffix _Skirt in
      the variant's material.json); <mm> also eases its back out. Test F (2026-11-27) showed the flash wasn't the
      petticoat; with the skirt two-sided and the petticoat kept (test E), the two layers fought everywhere.
"""
import math
import shutil
import json
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402
from uvlib import uv_ear_clip  # noqa: E402  (references/uv-layout.md, "Exporting")

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPTS = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
BODY = "HUM_F"
assert f"{BODY}_NKD_Body_A_Mesh" in bpy.data.objects, f"{BODY}: not this workbench's body"
SLUG = "sock-hop-dress"
PROJECT = ROOT / "projects" / SLUG
COLLECTION = "SH_DressItem"
REAR_EASE = 0.006              # m: the skirt's back eased out over the seat [mine]; --eased sets a variant's
EASE_TOP, EASE_FULL = 1.15, 1.07   # m: the ease starts under the belt and is whole from here to the hem. In the human run the
                                   # bloomers came 2.4 mm through the held seat at her left buttock (z 1.016): the white flash
                                   # on Shadowheart; test dress H (this ease) fixed it: "the roomier seat fixed the problem"
                                   # (the user, 2026-11-27)
EASE_DEG = (45, 90)            # deg from straight behind: whole to the first, gone by the second [mine]
LINED = True                   # False (--unlined): the skirt without its petticoat, drawn on both sides
PETTICOAT_INSET = 0.003         # m [mine]: well past a weld tolerance, small beside the layers' 33 mm median off the body
INSET_BELOW_Z = 1.198           # m: the skirt's first row out from under the belt (OUT_Z 1.197, tools/create_sock_hop_skirt.py)
                                # and every row below it; the waistband rows above it lie between the top and the belt
MESHES = [("Body", ["SH_Top", "SH_Collar", "SH_Belt", "SH_Buckle", "SH_Bloomers"]), ("Skirt", ["SH_Skirt"]), ("Skin", ["SH_Thigh_Skin"]),
          ("Fur", ["SH_CollarFur"]), ("Scarf", ["SH_ScarfBand", "SH_ScarfKnot", "SH_ScarfEnds"])]
BACK = {}                       # {mesh: SH_Region of one-sheet faces that get a back}. The scarf's ends had one (122, 123) in
                                # 1.0.0.25; since 1.0.0.26 they are closed pieces with their own thickness, and need none
BACK_INSET = 0.0                # m: on the front's places. 0.2 mm behind crossed the front at each end's landing crease (12
                                # triangle pairs); faces sharing their places draw cleanly in game (the petticoat under the belt)
CLOTH = {"Skirt"}
FIRST_FREE = 0.020              # m: the first free row lies this far under each column's held edge (SH_Held; create_sock_hop_skirt.py)
GRADE_START = 0.25              # the proxy's red at the first free row: where the game's drawn meshes start
GRADE = (0.12, 0.30)            # m, in front and behind: the proxy's red reaches 1 this far under the first free row. 30 all round
                                # from 1.0.0.18 (of 12, 20 and 30 the user: "let's go with C"); the leg came through its front in
                                # the sneak, and of 1.0.0.23's A/B/C the user took B, 12 in front: "Let's go with `Test Dress B`.
                                # There is still some slight clipping but its good enouhg. regular running movement looks natural"
FRONT_DEG, REAR_DEG = 60, 120  # a front/rear grade: the front's length to 60 degrees from straight ahead, the rear's from 120 [mine]
PROXY = {"Skirt": 79}           # a drawn cloth mesh's suffix: the SH_Region of the faces its proxy keeps (the skirt's outside)
# B9 blue's settings (tools/create_sock_hop_test.py CLOTH["sock-hop-test-d"], picked in game on 1.0.0.10), with the spring
# at 100 since 1.0.0.13: at 500 the drawn shape held through the idle hands (references/cloth.md, "Settings")
CLOTH_SETTINGS = {"AnimDriveSpringForce": 100, "StiffnessFrequency": 100, "Damping": [0.10] * 3, "LinearStiffness": 5,
                  "AnimDriveDampingForce": 500}
main = bpy.context.window.scene
rig = bpy.data.objects["Armature"]
ns = {"__name__": "bg3_check_garment"}
exec(open(ROOT / ".claude/skills/bg3-outfit-blender/scripts/check_garment.py").read(), ns)


def prepare(name, material, cloth):
    src = bpy.data.objects[name]
    obj = src.copy()
    obj.data = src.data.copy()
    obj.name = name + "_exp"
    main.collection.objects.link(obj)
    me = obj.data
    ngons = [p.index for p in me.polygons if len(p.vertices) > 4]
    if ngons:   # the exporter computes tangents on tris and quads only; quads keep their own split
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        uv_ear_clip(bm, [bm.faces[i] for i in ngons])
        bm.to_mesh(me)
        bm.free()
        print(f"OUT {name}: {len(ngons)} n-gons split in UV space")
    if not me.uv_layers:
        raise RuntimeError(f"{name} has no UV map")
    keep = me.uv_layers.active
    for layer in [l for l in me.uv_layers if l != keep]:
        me.uv_layers.remove(layer)
    me.uv_layers[0].name = "UVMap"
    paint = me.color_attributes.get("Col") if cloth else None
    if cloth and paint is None:
        raise RuntimeError(f"{name}: a cloth piece needs its paint, colour attribute Col")
    for a in [a for a in me.color_attributes if a != paint]:
        me.color_attributes.remove(a)
    if paint is not None:
        me.color_attributes.active_color = paint
        me.color_attributes.render_color_index = me.color_attributes.find(paint.name)
    me.materials.clear()
    me.materials.append(material)
    if name == "SH_Skirt" and not LINED:   # the petticoat's faces (SH_Region 80) and their vertices out
        bm = bmesh.new()
        bm.from_mesh(me)
        region = bm.faces.layers.int["SH_Region"]
        gone = [f for f in bm.faces if f[region] == 80]
        bmesh.ops.delete(bm, geom=gone, context="FACES_ONLY")
        loose = [v for v in bm.verts if not v.link_faces]
        bmesh.ops.delete(bm, geom=loose, context="VERTS")
        bm.to_mesh(me)
        bm.free()
        print(f"OUT {name}: unlined: the petticoat's {len(gone)} faces and {len(loose)} vertices out; {len(me.vertices)} left")
    if name == "SH_Skirt":         # the petticoat out from under the belt, inward along its own (inward) normals
        tags = me.attributes["SH_Region"]
        inner = {v for p in me.polygons if tags.data[p.index].value == 80 for v in p.vertices}
        moved = [v for v in inner if (obj.matrix_world @ me.vertices[v].co).z < INSET_BELOW_Z]
        normals = {v: me.vertices[v].normal.copy() for v in moved}
        for v in moved:
            me.vertices[v].co += normals[v] * PETTICOAT_INSET
        print(f"OUT {name}: {len(moved)} of the petticoat's {len(inner)} vertices moved {1000 * PETTICOAT_INSET:.1f} mm inside the skirt")
        if REAR_EASE:              # both layers out together, horizontally from the skirt's axis
            world = [obj.matrix_world @ v.co for v in me.vertices]
            cx, cy = sum(w.x for w in world) / len(world), sum(w.y for w in world) / len(world)
            inv = obj.matrix_world.inverted().to_3x3()
            smooth = lambda k: k * k * (3 - 2 * k)
            eased = 0
            for v, w in zip(me.vertices, world):
                dx, dy = w.x - cx, w.y - cy
                behind = math.degrees(math.atan2(abs(dx), -dy))           # 0 straight behind (-y)
                wa = 1 - smooth(min(1.0, max(0.0, (behind - EASE_DEG[0]) / (EASE_DEG[1] - EASE_DEG[0]))))
                wz = smooth(min(1.0, max(0.0, (EASE_TOP - w.z) / (EASE_TOP - EASE_FULL))))
                r = math.hypot(dx, dy)
                if wa * wz and r:
                    v.co += inv @ Vector((dx / r, dy / r, 0.0)) * (REAR_EASE * wa * wz)
                    eased += 1
            print(f"OUT {name}: {eased} vertices eased up to {1000 * REAR_EASE:.0f} mm out behind, below z {EASE_TOP}")
    if name == "SH_Thigh_Skin":    # the body's UVs; black COLOR_0, as the rough test's skin pieces had
        body_uvs(obj)
        ca = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")   # black: no region code, so no mask slot hides it
        ca.data.foreach_set("color", [0.0, 0.0, 0.0, 1.0] * len(me.loops))
        me.color_attributes.active_color = ca
        me.color_attributes.render_color_index = me.color_attributes.find(ca.name)
        print(f"OUT {name}: COLOR_0 black")
    return obj


def body_uvs(obj):
    """Give a skin piece cut from the body (its faces the body's, at the same places) the body's own UVs, corner by corner:
    each face is matched to the body face with the same centre and corner count, each corner to that face's corner at the
    same place. Refuses a face or corner further than 0.05 mm from the body's."""
    body = bpy.data.objects[f"{BODY}_NKD_Body_A_Mesh"]
    bme, me = body.data, obj.data
    bw, ow = body.matrix_world, obj.matrix_world
    buv, ouv = bme.uv_layers.active.data, me.uv_layers[0].data
    centres = KDTree(len(bme.polygons))
    for p in bme.polygons:
        centres.insert(bw @ p.center, p.index)
    centres.balance()
    worst = 0.0
    for p in me.polygons:
        hits = [h for h in centres.find_n(ow @ p.center, 4) if len(bme.polygons[h[1]].vertices) == len(p.vertices)]
        if not hits or hits[0][2] > 5e-5:
            raise RuntimeError(f"{obj.name}: face {p.index} has no body face at its place")
        bp = bme.polygons[hits[0][1]]
        corners = [(bw @ bme.vertices[bme.loops[li].vertex_index].co, li) for li in bp.loop_indices]
        for li in p.loop_indices:
            at = ow @ me.vertices[me.loops[li].vertex_index].co
            d, bli = min(((at - c).length, k) for c, k in corners)
            worst = max(worst, d)
            if d > 5e-5:
                raise RuntimeError(f"{obj.name}: face {p.index}'s corner lies {1000 * d:.3f} mm from the body face's")
            ouv[li].uv = buv[bli].uv
    print(f"OUT {obj.name}: the body's UVs on {len(me.polygons)} faces (corners within {1000 * worst:.4f} mm)")


def join(objs, name):
    for o in bpy.context.view_layer.objects:
        o.select_set(o in objs)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    joined = bpy.context.view_layer.objects.active
    joined.name = joined.data.name = name
    for p in joined.data.polygons:
        p.material_index = 0
    arms = [m for m in joined.modifiers if m.type == "ARMATURE"]
    if len(arms) != 1 or arms[0].object != rig or joined.parent != rig:
        raise RuntimeError(f"{name} needs one Armature modifier on Armature and the rig as parent")
    return joined


def build(module, suffix, pieces, material, ramp=None):
    cloth = suffix in CLOTH
    copies = [prepare(n, material, cloth) for n in pieces]
    bpy.context.window.scene = main
    joined = join(copies, f"{BODY}_ARM_{module}_{suffix}")
    me = joined.data
    me.ls_properties.cloth = cloth
    me.calc_loop_triangles()
    folded, against_side = ns["_uv_winding"](me, me.uv_layers[0].data, joined.matrix_world)
    print(f"OUT {joined.name}: {folded} exported UV triangles folded within their island, {against_side} wound against their side")
    if suffix == "Skin":           # the body's own UVs, copied corner by corner (body_uvs): Larian's layout, not ours to gate
        print(f"OUT {joined.name}: the body's UV layout, not gated")
    elif folded or against_side:
        raise RuntimeError(f"{joined.name}: {folded} UV triangles folded, {against_side} wound against their side; every piece is laid out whole")
    if suffix in BACK:
        add_back(joined, BACK[suffix])
    built = [(suffix, joined)]
    if suffix in PROXY:
        built.append((suffix + "_Proxy", make_proxy(joined, PROXY[suffix], ramp)))
    return built


def add_back(obj, tags):
    """Give the faces tagged `tags` a back: a copy wound the other way, BACK_INSET behind along the front's vertex normals,
    with the front's weights, UVs and tags (bmesh duplicate keeps every layer)."""
    me = obj.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.normal_update()
    layer = bm.faces.layers.int["SH_Region"]
    front = [f for f in bm.faces if f[layer] in tags]
    normal = {v: v.normal.copy() for f in front for v in f.verts}
    dup = bmesh.ops.duplicate(bm, geom=front)
    vmap = dup["vert_map"]
    for v, n in normal.items():
        vmap[v].co -= n * BACK_INSET
    faces = [g for g in dup["geom"] if isinstance(g, bmesh.types.BMFace)]
    bmesh.ops.reverse_faces(bm, faces=faces, flip_multires=False)
    bm.to_mesh(me)
    bm.free()
    me.update()
    print(f"OUT {obj.name}: {len(faces)} back faces on SH_Region {sorted(tags)}, {1000 * BACK_INSET:.1f} mm behind")


def make_proxy(visible, tag, ramp=None):
    """The mesh the game simulates for `visible`: a copy keeping only the faces tagged `tag` (their places, weights and
    paint unchanged), flagged Cloth and ClothPhysics, named <visible>_Proxy. With `ramp` (m), the free vertices' red grows
    from GRADE_START at the first free row to 1 that far below it."""
    proxy = visible.copy()
    proxy.data = visible.data.copy()
    proxy.name = proxy.data.name = visible.name + "_Proxy"
    main.collection.objects.link(proxy)
    bm = bmesh.new()
    bm.from_mesh(proxy.data)
    layer = bm.faces.layers.int["SH_Region"]
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f[layer] != tag], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.to_mesh(proxy.data)
    bm.free()
    proxy.data.ls_properties.cloth = True
    proxy.data.ls_properties.cloth_physics = True
    me = proxy.data
    if ramp:
        if isinstance(ramp, (int, float)):
            ramp = (ramp, ramp)
        if "SH_Held" not in me.attributes:
            raise RuntimeError(f"{proxy.name}: grading needs the skirt's SH_Held (each column's held edge)")
        held = [d.value for d in me.attributes["SH_Held"].data]
        world = [proxy.matrix_world @ v.co for v in me.vertices]
        z = [w.z for w in world]
        cx, cy = sum(w.x for w in world) / len(world), sum(w.y for w in world) / len(world)
        deg = [math.degrees(math.atan2(abs(w.x - cx), w.y - cy)) for w in world]     # 0 straight ahead (+y), 180 behind
        t = [min(1.0, max(0.0, (d - FRONT_DEG) / (REAR_DEG - FRONT_DEG))) for d in deg]
        length = [ramp[0] + (ramp[1] - ramp[0]) * k * k * (3 - 2 * k) for k in t]
        col = me.color_attributes["Col"].data
        grade = {}
        for p in me.polygons:
            for li in p.loop_indices:
                v = me.loops[li].vertex_index
                if col[li].color[0] > .5:
                    depth = max(0.0, held[v] - FIRST_FREE - z[v])
                    grade[v] = min(1.0, GRADE_START + (1 - GRADE_START) * depth / length[v])
                    c = col[li].color
                    col[li].color = (grade[v], c[1], c[2], c[3])
        g = sorted(grade.values())
        band = [grade[v] for v in grade if deg[v] <= FRONT_DEG and .84 <= z[v] <= .91]   # stage 4's sneak clip, mid-thigh in front
        if band:
            print(f"OUT {proxy.name}: red in front at z .84-.91 (the sneak's clip) {min(band):.2f}-{max(band):.2f}")
        print(f"OUT {proxy.name}: red graded over {100 * ramp[0]:.0f} cm in front, {100 * ramp[1]:.0f} behind: {sum(x < 1 for x in g)} of {len(g)} free vertices under 1, "
              f"min {g[0]:.3f}, median {g[len(g) // 2]:.3f}")
    red = sum(me.color_attributes["Col"].data[li].color[0] > .5 for p in me.polygons for li in p.loop_indices)
    print(f"OUT {proxy.name}: {len(me.vertices)} vertices, {len(me.polygons)} faces (SH_Region {tag}), {red} corners over half red")
    return proxy


def export(slug=SLUG, spring=None, ramp=GRADE):
    """The dress into projects/<slug>: its own GLB (named after that project's module); a variant also takes the dress's
    maps, material and colliders, and cloth.json with AnimDriveSpringForce = spring, or its proxy's paint graded over ramp (m)."""
    project = ROOT / "projects" / slug
    module = json.loads((project / "outfit.json").read_text(encoding="utf-8"))["module"]
    held = {o.name for o in bpy.data.collections[COLLECTION].objects if o.type == "MESH"}
    listed = [n for _, pieces in MESHES for n in pieces]
    if held != set(listed) or len(listed) != len(set(listed)):
        raise RuntimeError(f"{module}: the export list and {COLLECTION} differ: not exported {sorted(held - set(listed))}, "
                           f"not in the collection {sorted(set(listed) - held)}, or a piece is listed twice")
    material = bpy.data.materials.get("SH_Export") or bpy.data.materials.new("SH_Export")
    built = [b for m in MESHES for b in build(module, *m, material, ramp)]
    # proxies last: the visual leaves them out of Objects, and the game gives its Objects to the meshes in turn (1.0.0.14's
    # thigh skin, after the proxy, drew with the dress's material)
    built = [b for b in built if not b[0].endswith("_Proxy")] + [b for b in built if b[0].endswith("_Proxy")]
    joined = [mesh for _, mesh in built]
    for order, mesh in enumerate(joined, 1):         # the GR2's mesh order: the visual's ObjectIDs end in it
        mesh.data.ls_properties.export_order = order
    # a proxy isn't drawn, and lies on the skirt's outside
    own, pairs = ml.crossings({m.name: ml.world_mesh(m, True) for s, m in built if not s.endswith("_Proxy")})
    print(f"OUT crossing triangle pairs at rest: own {own}, between meshes {pairs}")
    if any(own.values()) or any(pairs.values()):
        raise RuntimeError(f"the exported meshes cross at rest: own {own}, between {pairs}")

    scene = bpy.data.scenes.new("Export_" + module)
    for mesh in joined:
        main.collection.objects.unlink(mesh)
        scene.collection.objects.link(mesh)
    scene.collection.objects.link(rig)
    bpy.context.window.scene = scene
    for o in scene.objects:
        o.hide_set(False)
        o.select_set(True)
    bpy.context.view_layer.objects.active = joined[0]
    lp = scene.ls_properties
    lp.game, lp.root_model_name, lp.xflip_on_export, lp.metadata_version = "bg3", f"{BODY}_{module}_Rig", False, 3
    review = project / "review"
    review.mkdir(parents=True, exist_ok=True)
    for suffix, mesh in built:
        data = ns["check"](mesh.name, poses=False, cloth=suffix.removesuffix("_Proxy") in CLOTH)
        print("\n".join("OUT " + line for line in ns["format_report"](data).splitlines()))
        name = "export-check.json" if suffix == "Body" else f"export-check-{suffix.lower()}.json"
        (review / name).write_text(json.dumps(data, indent=2), encoding="utf-8")
        fails = [c for c in data["checks"] if c["status"] == "fail"]
        if fails:
            raise RuntimeError(f"{mesh.name}: check_garment FAIL in the export scene: {fails}")
    output = project / f"art/mesh/{BODY}.glb"
    output.parent.mkdir(parents=True, exist_ok=True)
    result = bpy.ops.export_scene.gltf(
        filepath=str(output), export_format="GLB", export_materials="NONE", use_selection=True,
        use_active_scene=True, export_tangents=True, export_animations=False, export_vertex_color="ACTIVE")
    assert result == {"FINISHED"}, result
    blob = output.read_bytes()                       # vertices as exported: the exporter splits them at UV seams and sharp edges
    gltf = json.loads(blob[20:20 + int.from_bytes(blob[12:16], "little")])
    for m in gltf["meshes"]:
        prim = m["primitives"][0]
        n = gltf["accessors"][prim["attributes"]["POSITION"]]["count"]
        colour = "COLOR_0" in prim["attributes"]
        print(f"OUT {m['name']}: {n} vertices in the GLB, {gltf['accessors'][prim['indices']]['count'] // 3} triangles, COLOR_0 {colour}")
        if n > 65535:
            output.unlink()
            raise RuntimeError(f"{m['name']}: {n} vertices in the GLB, over the 16-bit limit")
        if colour != m["name"].endswith(tuple("_" + s for s in CLOTH | {"Skin"} | {s + "_Proxy" for s in PROXY})):
            output.unlink()
            raise RuntimeError(f"{m['name']}: COLOR_0 must be on the cloth and skin meshes only")
    settings = dict(CLOTH_SETTINGS) if spring is None else {**CLOTH_SETTINGS, "AnimDriveSpringForce": spring}
    if slug != SLUG:                                 # a variant: the dress's own maps, material and colliders
        for f in ["textures/BM.png", "textures/NM.png", "textures/PM.png", "textures/MSK.png", "material.json", "cloth_collider.json"]:
            shutil.copyfile(PROJECT / "art" / f, project / "art" / f)
        if not LINED:                                # the skirt alone, so it draws both its sides
            path = project / "art/material.json"
            data = json.loads(path.read_text(encoding="utf-8"))
            data["two_sided_suffix"] = "_Skirt"
            path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    (project / "art/cloth.json").write_text(json.dumps({"meshes": {s: settings for s in CLOTH}}, indent=2) + "\n", encoding="utf-8")
    print(f"OUT exported {output}; cloth.json {settings}")
    bpy.context.window.scene = main


export()
for v in filter(None, OPTS.get("variants", "").split(",")):
    slug, spring = v.split(":")
    export(slug, int(spring))


DRESS_EASE = REAR_EASE, EASE_TOP, EASE_FULL


def ease(spec):
    """<mm>[@<top>/<full>]: REAR_EASE, and where it starts and is whole (m up); without @, the dress's EASE_TOP, EASE_FULL."""
    if not spec:
        return DRESS_EASE
    mm, _, at = spec.partition("@")
    top, full = (float(x) for x in at.split("/")) if at else DRESS_EASE[1:]
    return float(mm or 0) / 1000, top, full


for v in filter(None, OPTS.get("eased", "").split(",")):
    slug, spec = v.split(":", 1)
    REAR_EASE, EASE_TOP, EASE_FULL = ease(spec)
    export(slug)
    REAR_EASE, EASE_TOP, EASE_FULL = DRESS_EASE
for v in filter(None, OPTS.get("unlined", "").split(",")):
    slug, _, spec = v.partition(":")                 # <slug>[:<mm>[@<top>/<full>]]: also eased out behind, as --eased
    LINED = False
    REAR_EASE, EASE_TOP, EASE_FULL = ease(spec)
    export(slug)
    LINED = True
    REAR_EASE, EASE_TOP, EASE_FULL = DRESS_EASE
for v in filter(None, OPTS.get("graded", "").split(",")):
    slug, cm = v.split(":")
    cm, _, degs = cm.partition("@")                  # @<front deg>/<rear deg>: where the front's length ends and the rear's starts
    front, _, rear = cm.partition("/")
    saved = FRONT_DEG, REAR_DEG
    if degs:
        FRONT_DEG, REAR_DEG = (float(x) for x in degs.split("/"))
    export(slug, ramp=(float(front) / 100, float(rear or front) / 100) if float(front) or float(rear or 0) else 0.0)
    FRONT_DEG, REAR_DEG = saved
