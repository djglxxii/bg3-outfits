# Blender recipes for BG3 garments

These snippets were run headless against `reference/game/bodies/HUM_F/HUM_F_reference.blend` in the
portable Blender 4.5.14. They export a GLB that Divine 1.20.4 converts into a skinned GR2: one mesh,
one primitive, `JOINTS_0`/`WEIGHTS_0`, 82 joints, model `Dummy_Root`. That is what `bg3outfits/assets.py`
checks. The same code works headless and through the Blender MCP's `execute_blender_code`.

Names in the reference scenes:

| Object | Name |
|---|---|
| Armature | `Armature` (82 bones, unique `ls_properties.export_order`) |
| Body, LOD0 | `<BODY>_NKD_Body_A_Mesh`, parented and bound to `Armature`; `lod_distance` 6.0 |
| Body, LOD1 | `<BODY>_NKD_Body_A_Mesh_LOD1`, hidden |

Bones: `Root_M`, `Spine1_M`, `Spine2_M`, `Chest_M`, `Neck_M`, `Head_M`, `Scapula_*`, `Shoulder_*`,
`Elbow_*`, `Wrist_*`, `Hip_*`, `Knee_*`, `Ankle_*`, `Toes_*`, plus twist and finger bones. In these scenes
Z is up and the body faces +Y.

## Contents

1. Transfer weights from the body
2. Smooth weights on hanging panels
   - 2a. Bind rigid parts to one bone
3. Pose the garment
   - 3a. Pose from a game animation
   - 3b. Settling cloth in a posed shape
4. Set up the export scene and export a GLB
5. Preview in Blender
6. Pitfalls

## 1. Transfer weights from the body

Transfer from the LOD0 body, not LOD1. Weight each part from the body directly beneath it, not from a
band higher up.

```python
import bpy
rig = bpy.data.objects["Armature"]
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
garment = bpy.data.objects["HUM_F_ARM_<Module>_Body"]

bpy.ops.object.mode_set(mode="OBJECT") if bpy.context.object and bpy.context.object.mode != "OBJECT" else None
bpy.ops.object.select_all(action="DESELECT")
bpy.context.view_layer.objects.active = garment
garment.select_set(True)

dt = garment.modifiers.new("WeightsFromBody", "DATA_TRANSFER")
dt.object = body
dt.use_vert_data = True
dt.data_types_verts = {"VGROUP_WEIGHTS"}
dt.vert_mapping = "POLYINTERP_NEAREST"       # nearest face, interpolated
dt.layers_vgroup_select_src = "ALL"
dt.layers_vgroup_select_dst = "NAME"
bpy.ops.object.datalayout_transfer(modifier=dt.name)   # "Generate Data Layers": creates the bone groups
bpy.ops.object.modifier_apply(modifier=dt.name)

bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=4)   # Divine keeps 4
bpy.ops.object.vertex_group_clean(group_select_mode="ALL", limit=0.0001)
bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)

if not any(m.type == "ARMATURE" for m in garment.modifiers):
    garment.modifiers.new("Armature", "ARMATURE").object = rig
garment.parent = rig
garment.matrix_parent_inverse = rig.matrix_world.inverted()
lp = garment.data.ls_properties                  # needs io_scene_dos2de enabled
lp.rigid, lp.cloth, lp.lod, lp.lod_distance, lp.export_order = False, False, 0, 0.0, 0
```

To do the same thing by hand, take the nearest point on the body triangle, blend its three corners'
weights by barycentric coordinates, keep the top four and normalize. Do it this way when a part needs
a custom source, such as weights from a lower body region. `barycentric` in `tools/refit_to_body.py`
computes the coordinates.

Footwear and other parts that hang below or away from the body can pick up the wrong bones from the
nearest face. A strap might get the arm and a skirt hem the thigh. Check these parts in the pose tests.
For closed boots, `tools/skin_dorothy_boots.py` does it in two zones. It copies body weights where leg
shows inside the shaft. Below that it uses a position-based Ankle/Toes function shared by upper and
sole. See `docs/outfit-art-workflow.md`, "Skinning closed boots".
Paint them, or give them a smooth gradient between two bones: for example `Spine1_M → Chest_M →
Scapula_L` on a strap, with a smoothstep falloff.

## 2. Smooth weights on hanging panels

Smooth only the selected panel's vertices. The smooth operator needs Weight Paint mode, and vertex
selection masking keeps the rest of the garment untouched (tested):

```python
for v in garment.data.vertices:
    v.select = <panel test, e.g. a face attribute or v.co.z < hip height>
garment.data.use_paint_mask_vertex = True
bpy.ops.object.mode_set(mode="WEIGHT_PAINT")
bpy.ops.object.vertex_group_smooth(group_select_mode="ALL", factor=0.5, repeat=5, expand=0.0)
bpy.ops.object.mode_set(mode="OBJECT")
garment.data.use_paint_mask_vertex = False
bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=4)
bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)
```

Primal Furs lesson: smoothing body-derived weights across the skirt removed the seat clipping in the
idle stance. The front and back points stopped splitting between the legs. Re-run the pose tests after
smoothing.

### 2a. Bind rigid parts to one bone

Heels, soles, hat brims, circlets, buckles and armour plates should move without bending. The
studied mods give them one influence per vertex: hats and circlets on one bone, shoes on two bones
(`docs/third-party-mod-study.md`). Transferred body weights blend several bones and make these parts
flex. Run this before joining the part into the garment. The check script's limit of 4 and its
normalization still pass afterwards. A mesh in which **every** vertex follows the same bone loses its weights in
Divine and hangs at the rest pose in game (Y2K's glasses on `Head_M`), and the builder refuses it. Join the part
to a garment mesh, or give one hidden vertex 2/255 of a second bone (`skinning.md`, "Rigid items").

Tested on the HUM_F reference scene: a part bound to `Head_M` followed a 34° head turn by 128 mm. Its
edge lengths changed by less than 1e-7 m, and every vertex had exactly one influence.

```python
def make_rigid(obj, bone_name, rig):
    """Bind every vertex of obj to one bone at full weight."""
    for vg in list(obj.vertex_groups):
        obj.vertex_groups.remove(vg)
    group = obj.vertex_groups.new(name=bone_name)
    group.add(range(len(obj.data.vertices)), 1.0, "REPLACE")
    if not any(m.type == "ARMATURE" for m in obj.modifiers):
        obj.modifiers.new("Armature", "ARMATURE").object = rig
    obj.parent = rig
    obj.matrix_parent_inverse = rig.matrix_world.inverted()

make_rigid(bpy.data.objects["<circlet part>"], "Head_M", bpy.data.objects["Armature"])
```

For a part already inside the joined garment, select its vertices (by a face attribute or a vertex
group), remove them from every other group, and add them to the one bone at 1.0. A shoe usually needs
two rigid zones: the heel and sole on `Ankle_*`, the toe cap on `Toes_*`. Hard edges between the zones
are fine where the real shoe bends at the ball of the foot. Where rigid trim meets cloth, smooth a
narrow band of the cloth side only (§2), and pose-test the join.

## 3. Pose the garment

`scripts/check_garment.py` builds its test poses from the skeleton's own axes. "Up" runs from `Root_M`
to `Head_M`, "forward" from ankle to toes, and "lateral" is derived from those two. The axes are
converted into each bone's local frame, so the same code works for every body. It was verified on
HUM_F: hips and shoulders reach the requested angles, the knees bend backward, and the counter-rotated
spine and hips have net rotation 0.

To show a pose to the user without changing the saved file, reuse its functions:

```python
ns = {"__name__": "bg3_check_garment"}
exec(open(r"C:\src\Outfits\.claude\skills\bg3-outfit-blender\scripts\check_garment.py").read(), ns)
rig = bpy.data.objects["Armature"]
for pb in rig.pose.bones:
    pb.rotation_mode = "QUATERNION"; pb.rotation_quaternion = (1, 0, 0, 0)
for bone, axis, degrees in ns["_poses"](rig)["sit"]:
    ns["_rotate"](rig, bone, axis, degrees)
bpy.context.view_layer.update()
# ...screenshot or render..., then clear the pose again before saving
```

Rotating `Root_M` moves the whole body. To move only the pelvis against the torso, counter-rotate
`Spine1_M` and both `Hip_*` bones. The `pelvis-*` poses and `contrapposto` do this. BG3's idle stance
moves the pelvis, so leg swings alone miss seat clipping.

### 3a. Pose from a game animation

The synthetic poses bend joints less than the game does (`skinning.md`, "Test in poses"), so test
legwear and anything at a joint with the game's own loops too:

1. Find the animation: `python outfit.py reference --package Models --search LOCO_Run_F`. Female run
   loops: `HUM_F_Rig_DFLT_LOCO_Run_F_Peace_01` (Shared) and `HUM_FS_Rig_DFLT_LOCO_Run_F_Peace_01`
   (SharedDev). Companions have their own idles (`HEL_F_Rig_Shadowheart_DFLT_IDLE_Still_Peace_01`).
2. Extract it into `reference/game/anims/` and convert the GR2 with Divine
   (`-a convert-model -i gr2 -o dae`).
3. `python tools/anim_poses.py <anim.dae> <BODY>` prints the knee bend through the loop; pick the
   deepest frames. In Blender, `apply(rig, world_deltas(Skeleton(body), Animation(dae), t))` poses the
   workbench armature, with root motion removed.

What the module handles, and what to watch if you write your own:
- LSLib's DAE of an animation holds only the bone tracks, as row-major local matrices relative to
  the parent. It has no skeleton, and Blender's Collada import makes nothing from it. Take the
  hierarchy and bind pose from the body's reference glTF.
- Set pose bones parents first, updating the view layer after each, or compute every bone's desired
  global matrix first and derive each `matrix_basis` from the desired parent, the parent's rest and
  the bone's rest. Setting them in any order without an update reads stale parent matrices and
  stretches the pose.
- Put a collider on a bone through the same matrix as the skin, `world_deltas(skel, an, t)[bone] @ skel.bind[bone]`.
  `world_pose` keeps the animation's root motion, which the posed body in Blender doesn't: it put the colliders 6 cm
  off the body (`tools/cloth_cover.py`; `cloth.md` §7).

### 3b. Settling cloth in a posed shape

To shape a part that ships skinned (a thigh tail, a ribbon) as cloth would hang it in a game pose, settle it
with Blender's cloth in that pose and carry the result back to rest. Worked example:
`tools/bake_dorothy_thigh_tails.py` (`anim_idle=<dae>[@s]`, `bending=`, `start_from=`); evidence:
`projects/dorothy/review/halforc-plan.md` §16.

- **Start at rest and animate into the pose.** Blender cloth takes its spring lengths from its first frame,
  after the Armature modifier. A run that starts in the pose keeps the skin's stretch. `rest_shape_key` doesn't
  help: Blender deforms the key through the Armature modifier too.
- **Carry the result back to rest** by inverting each vertex's blended bone matrix (the weighted sum of its
  bones' pose matrices). Pinned vertices come back exactly where they were.
- **Repeat until the re-skin stops moving it.** A vertex's weights change with its place, so settle, carry back,
  re-skin, and go again until the re-skin moves the shape about 1 mm (three rounds on the half-orc female).
- **Bending stiffness.** Blender's default (0.5) is softer than a satin ribbon. At 20 the ends fold least.
- **Self-collision at 1 mm**, so a ribbon's layers don't pass through each other.
- **Where it works.** On skin that barely changes shape between rest and the pose: a thigh. On the shoulder the
  skin stretches about 20% between rest and the idle, and a tail settled there folded at its ends at rest and
  with the arms forward at every stiffness. Lay that one along the skin instead (`other-bodies.md` §7).

## 4. Set up the export scene and export a GLB

Export from a scene that holds only the garment and its armature. The workbench usually also holds the
body, old pieces and helpers, and two things break the export there:
- a hidden armature gives a GLB with no skin, and Divine fails with a null reference
- another mesh bound to the same skeleton but not parented to it stops the exporter writing joint data

Linking the same objects into a new scene keeps one source of truth:

```python
rig = bpy.data.objects["Armature"]
garment = bpy.data.objects["HUM_F_ARM_<Module>_Body"]
scene = bpy.data.scenes.get("Export") or bpy.data.scenes.new("Export")
for obj in (rig, garment):
    if obj.name not in scene.objects:
        scene.collection.objects.link(obj)
bpy.context.window.scene = scene
for obj in scene.objects:
    obj.hide_set(False)
    obj.select_set(obj in (rig, garment))
bpy.context.view_layer.objects.active = garment
bpy.context.scene.ls_properties.xflip_on_export = False

# run check_garment.py here: it must report no FAIL

result = bpy.ops.export_scene.gltf(
    filepath=r"C:\src\Outfits\projects\<slug>\art\mesh\HUM_F.glb",
    export_format="GLB", export_materials="NONE", use_selection=True, use_active_scene=True,
    export_tangents=True, export_animations=False)
assert result == {"FINISHED"}, result
```

**The shared steps of stage 7 are `scripts/exportlib.py`.** `export_item(project, collections, meshes, unique=,
apart=, joints=, against=)` copies the pieces, splits n-gons in UV space, joins, gates UV winding and crossings at
rest with their by-design counts, runs `check_garment` in the export scene, writes the GLB and refuses a mesh over
65,535 vertices. A mesh whose name ends in `_Skin` gets a black `COLOR_0` and keeps the body's UVs.
`tools/export_y2k.py`, `tools/export_sock_hop_shoes.py` and `tools/export_mosh_pit.py` call it; re-exported on the
library, the first two gave the same content as their shipped GLBs (`inspect_build.py glb-compare`: tangents 1e-4),
and the shipped files were put back. Start a new outfit's export from it. `export_dorothy.py`, `export_aerobics.py`
and `export_sock_hop.py` (cloth, proxies, backs) are still their own copies: move each onto the library the next
time it is touched, and compare the same way.

These are the settings the repo's own generators use (`tests/create_smoke_art.py`). For an item of several pieces with real UVs, `tools/export_dorothy.py`
adds the rest of stage 7: copy and join the pieces, check the list against the collection, split
n-gons in UV space, refuse folded UV triangles, then read the GLB back with
`scripts/inspect_build.py glb` (SKILL.md, stage 7). The builder runs Divine's
`convert-model -i glb -o gr2 -e apply-basis-transforms` itself. To export a GR2 directly, use
`bpy.ops.export_scene.dos2de_gltf(filepath=...\HUM_M.gr2, use_selection=True)`. Keep only one format
per body in `art/mesh/`.

**With a cloth part**, the GLB holds two skinned meshes: the joined garment and the cloth mesh
(Dorothy's `HUM_F_ARM_<Module>_Ribbons`). Both sit on the same armature and are both selected.
- Give the cloth mesh its `COLOR_0` pin paint as the active and render colour attribute, and set
  `ls_properties.cloth`.
- With `export_materials="NONE"`, the exporter writes colours only through the "no material"
  switch: `export_vertex_color="ACTIVE", export_active_vertex_color_when_no_material=True`.
- Only the cloth mesh has a colour attribute, so only it gets `COLOR_0`.
- Run `check_garment.py` on each mesh, with `cloth=True` for the cloth one.

`tools/export_dorothy.py` (`split_off`, `paint_cloth`) is the worked example.

**Several meshes.** Split a large item by whole pieces, each mesh under 65,536 exported vertices; they share one
GR2 and one material (`tools/export_y2k.py`).
- **Count the GLB's vertices, not Blender's.** The Y2K jeans had 63,844 in Blender and 66,044 exported, so the
  button and rivets moved to the other mesh. The exporter reads the GLB back and refuses a mesh over the limit.
- Check crossings **between** the meshes too: `check_garment.py` looks at one at a time.
- Crossings that are there by design (a lens in its rim, wires run into each other) pass by their exact number, as the
  model script counted them (`JOINTS`), never by raising a limit.
- Triangles wound against their side by design pass the same way: `export_item(..., against={suffix: n})` accepts
  exactly the count the UV stage reported, so one more fails. The case so far: two wall slivers 0.15 mm tall,
  folded in the model itself at tight inner corners, 4 triangles (`uv-layout.md`, step 6, wall strips).

**Distance versions (LODs).** The export writes the close-up meshes only. Run `tools/make_lods.py` after every export
(`docs/windows-workflow.md`, "Distance versions (LODs)"), and look at each level with `tools/render_lods.py` before
`write=1`. Settings: `projects/<slug>/art/lods.json`; the method is in `scripts/lodlib.py`. What made them hold up:
- Vertices move only onto existing neighbours, so each keeps its own UV, normal and weights. One on a UV or
  normal seam slides along its seam only.
- What no ray gets out from is dropped, with 8 mm of it kept round what shows. With 4 mm, black teeth showed
  along rims.
- Beside another layer the error is capped at half the gap, so a waistband doesn't come through its tab.
- Normals weigh less on thin forms, or a chain hardly simplifies.
- **Two sprint phases in the fit,** and other phases in the check: with the run alone the jeans' seat lost 3 mm
  in the sprint (9% more triangles at the first two levels).
- **Read the texture slide beside the surface distance.** The slide at 25 m is taken at the level's nearest
  surface, which near a facing, a raised panel or stacked strips can be another layer within the 3 mm tolerance.
  It read 400 mm at the 99th percentile on a top whose surface moved 2.98 mm at most, and 400 mm on wraps where
  39,843 of 43,652 vertices lie within 8 mm of another layer (surface 1.96 mm) [measured, first Mosh Pit build].
  The Y2K jeans' parts read 752 mm and passed in game (`projects/y2k-jeans/review/lods.json`).

Y2K's items go from 263,400 triangles to 71,067 from 6 m, 35,312 from 12 m and 22,092 from 25 m, with 99% of the
surface within half a pixel at 4K. Vanilla's clothes have one to four further levels, most halving from 6–15 m
(trousers start at 3,700–4,200 triangles, boots at 2,500–6,400). In game the items look right (1.0.0.20); that
the game switches between the levels hasn't been seen.

To check an export before building, run the builder's own conversion and read the result back:

```powershell
$div = "tools\external\lslib\Packed\Tools\Divine.exe"
& $div -g bg3 -a convert-model -s <in.glb> -d <out.GR2> -i glb -o gr2 -e apply-basis-transforms
& $div -g bg3 -a convert-model -s <out.GR2> -d <back.gltf> -i gr2 -o gltf
```

Then confirm that `back.gltf` has one mesh per exported mesh (two with a cloth part), one primitive each,
`JOINTS_0` and `WEIGHTS_0`, and one skin. The trip back hides one fault: a mesh on a single bone has lost its
weights in the GR2, and the glTF shows them again. Read the GR2's own: `tools/dump_gr2.ps1` writes each mesh's
`HasBoneWeights` and flags to `<stem>.json` (`skinning.md`, "Rigid items"; `docs/windows-workflow.md`, "Read a GR2
as stored"). Write both files to the scratchpad, not to the repo.

The committed `art/source/<BODY>.blend` must not contain Larian geometry. Save the export scene's
garment and armature there. Open the export scene, delete every other scene and every body mesh,
assert that only the garment meshes are left, and `save_as_mainfile` to `art/source/<BODY>.blend`.
Keep the body in the ignored workbench.

## 5. Preview in Blender

- Set `scene.view_settings.view_transform = "Standard"`. AgX washes the colours out. Read the enum
  items first if a script sets this.
- BG3 normal maps use DirectX green, so invert green in the preview. The `bg3-ag` packing stores
  X in alpha and Y in green.
- `preview_material` in `tools/render_dorothy_review.py` is the current preview to copy. It renders
  the texture script's preview albedo (the shader's dye mix already applied) and its OpenGL preview
  normal, with PM's roughness and metalness. The albedo's alpha is read channel-packed and cut at 0.5
  for cut-out shaders.
- Give render scripts absolute paths. In background mode Blender resolves a relative image or output
  path against the drive root.
- Render on the graphics card: `tl.cycles_device(scene)` turns it on for the run without saving preferences
  (five review renders went from 27 s to 16 s; `bake_ao` uses it too).
- `tools/render_y2k_poses.py` is the fullest pose renderer to copy. It poses in numpy with the game's normals,
  and draws the items with their maps, the head with its eyes and hair, see-through lenses, one of Blender's
  world lights for metal to reflect (`env=interior.exr`), a plain grey albedo to judge relief (`grey=`), the
  covered skin as a red light (`leak=1`) and UVs rounded as the GR2 stores them (`halfuv=1`).
- **A whole outfit in one textured render:** `tools/render_sock_hop_poses.py` draws several workbench collections
  at once (`item=MP_Top,MP_Wraps,MP_Boots`), each with its own stage-6 previews (`textured_<collection>=<dir>`), in
  any game pose, with `two_sided=1` for items on a two-sided shader and `mask=` for the regions they hide. The
  game's `idle-0.00` frames a full body in a 2.0 m tall view aimed 10 cm under `Root_M`; the rest pose's arms leave
  that frame. `scripts/poserender.py` holds the clay posed shots (`skinning.md`, "Test in poses", step 4).
- Judge metal under at least two world lights, and cloth colours under the neutral grey one: the interior light
  is warm.
- Draw posed shots with the game's normals. Blender recomputes them from the bent faces and shows facets that
  the game doesn't (`skinning.md`, "Test in poses"; `normals=game` in `tools/render_aerobics_poses.py`).
- Pass lists of shots in a file (`fshots=@<file>`): `cmd` reads `|` in an argument as a pipe, and the renderer
  then wrote an empty sheet without failing.
- Render front, back and three-quarter views, plus close-ups of the areas the docs name (torso, back
  of the knees, footwear, hems). Save them to `projects/<slug>/review/` and show them to the user.

## 6. Pitfalls

- Look shader nodes up by `type`, never by name. Names are localized.
- Switch to Object Mode before operators. A blend saved in Sculpt or Edit mode makes operators fail on
  context.
- Blender's glTF exporter skips hidden objects. Make visibility explicit before every export.
- Vanilla GR2 meshes split vertices along UV seams. The reference body keeps all 9,359 of them. Leave
  the body alone; `check_garment.py` treats vertices at the same position as connected, so seams don't
  read as self-intersections.
- Copying positions between a Z-up blend and a Y-up import: `(x, y, z) → (x, z, -y)`. Replacing
  `obj.data` loses the vertex groups. Replace the object instead.
- `bpy.data.libraries.load` fills the list you hand it: `into.objects = names` replaces the elements
  of `names` in place with the loaded objects, so a later lookup by those names finds nothing,
  silently. Pass a copy: `into.objects = list(names)`. Dorothy's Body Type 3 pose renders aimed at
  Body Type 1's points until this was fixed.
- Divine's glTF interleaves each mesh's attributes in one buffer view with a 72-byte stride
  (position, normal, tangent, colour, UV, joints, weights). Reading an accessor as a packed array
  ignores `byteStride` and returns garbage. Read with the stride, or load the file in Blender.
- A relative `--render` folder resolves against Blender's own folder: pass an absolute path.
- In the Bash tool a heredoc whose text holds an apostrophe fails to parse: write such a patch script to a file first.
  `sed` writing `\n` into JSON inserts a real newline: write JSON with `json.dumps`.
- **Don't read sizes off a clay render by eye.** Pixel heights misled by 7 cm on a bodysuit's panel; printing the
  objects' extents settled it.
- **Skin, then check poses in a second run.** Chained in one Blender run after a skin script that removes helper
  objects, the pose check crashed (`NoneType.select_set`): save the weights, then run the check on the saved file.
- **Read a face attribute before the first render, and cache it.** Read after a render, a face attribute came back
  empty (IndexError in `tools/render_harlequin_m_review.py`, `paint_regions`).
- **Test triangles, not faces, for zero area,** and split a quad with three corners in a line from its middle corner
  (`modelling.md`, "Working on the game's mesh").
- **`tools/make_lods.py` needs `body=HUM_M` for a Body Type 2 item;** it defaults to HUM_F.
