# Failure modes: symptom → cause → fix

Where each fact comes from:

- **repo**: found and fixed in this repository and recorded in `docs/validation.md` or
  `docs/outfit-art-workflow.md`.
- **builder**: an error raised by `bg3outfits/`.
- **UM**: the universal-modder BG3 outfit field note, which used a different Collada pipeline.
  Verify before relying on it.
- **wiki**: bg3.wiki, Modding:Meshes (Blender).
- **study**: what six well-made Toolkit mods ship (`docs/third-party-mod-study.md`, patterns in
  `mod-patterns.md`). This is file evidence, not an in-game test here.

## In game

| Symptom | Likely cause | Fix | Source |
|---|---|---|---|
| Item has its name and stats but nothing is drawn when worn | Banks were loose in `Content/*.lsf` rather than `Content/[PAK]_<Module>/` | The builder now writes `[PAK]_<Module>`. Check `outfit.py list` | repo |
| Invisible after a re-export | Mesh or model node names changed, so `ObjectID`/`Template` no longer match | Rebuild: the builder reads the names back from the GR2 | UM; the builder handles it |
| Worn item shows the parent's vanilla look | Body not covered by a custom mesh falls back to parent visuals. Or a placeholder visual GUID | Add a mesh for that body, or accept the fallback knowingly | repo, UM |
| An unfitted race shows nothing at all | The builder writes race entries for fitted bodies only. Toolkit mods and vanilla copy the parent's whole race map, so a per-race fallback is unverified | Fit that body, or plan the builder change in `mod-patterns.md` §2. Test every race the user cares about | study |
| You can see through a skirt, sleeve, collar or hood from some angles | Single-sided `CHAR_BASE` culls back faces, so the inside is invisible | `"shader": "CHAR_BASE_AlphaTest_2S"` in `material.json`, with BM alpha solid where the cloth is opaque. The studied mods use two-sided shaders throughout | study; culling unconfirmed |
| A heel, sole, hat brim, circlet or buckle bends or wobbles | Transferred weights blend several bones across a part that should be stiff | One influence on one bone (recipes §2a) | study |
| Vanilla skin pokes through tight boots, stockings or gloves when moving | The limb is still drawn under the garment | Loosen the fit and pose-test. The mods' fix is to mask `feet`/`shins`/`knees` and ship a trimmed skin piece, which needs multi-mesh builder support (`mod-patterns.md` §2) | study, vanilla |
| Githyanki or dragonborn show nothing or the wrong thing in camp clothes | The camp-body parent disables their default race fallback | Supply dedicated meshes for those bodies | repo |
| Garment looks like flat colour or paper | Placeholder maps: uniform BM, flat NM, constant roughness. Detail finer than about 6–8 texels vanishes at mip distance. No AO | Bake AO and structure at least 6–8 texels wide. Vary roughness by material (`outfit-art-workflow.md` §4) | repo |
| Lighting looks inverted or wrong on fabric relief | NM green in OpenGL convention, or NM blue written as 0 | DirectX green (invert Blender's). With `bg3-ag`, blue holds Z (about 1.0 on flat cloth) | repo |
| Dark crumples, slits or flicker | Inward-facing or self-intersecting faces. Layers less than about 1 mm apart. Cloth sunk into a hollow | Run `check_garment.py`. Remodel cleanly, keep layer gaps, bridge hollows (cleavage, seat cleft, underbust) | repo |
| Torn sides after bridging | A bridging span grabbed side-facing cloth | Limit spans to forward-facing cloth near the centre line | repo |
| Seat or legs come through a skirt in the idle stance | Skirt weighted to the spine at waistband height | Weights from the body beneath, smoothed across the panel. Test the pelvis-tilt, twist and contrapposto poses | repo |
| Front panel clips into the lap when sitting | Rigid panel weights across the hip crease | Partly accepted on Primal Furs. Blend thigh influence near the hips, test the `sit` pose | repo |
| Bare skin shows between garments (an ankle gap) | Mesh gap, or a mask hiding body the mesh doesn't cover | Close the gap. Mask only the regions the mesh covers | repo, UM |
| Body hidden but nothing drawn there | `mask_slots` lists a region the garment doesn't cover | Drop that slot | UM |
| Spiky or exploding vertices when animated | More than 4 influences (Divine drops the extras), or weights not normalized | Limit Total 4, then Normalize All. The check script fails on both | UM, wiki |
| Garment vanishes at a distance | LOD0 has a non-zero `lod_distance` and there is no next tier | `ls_properties.lod_distance = 0` | UM, wiki |
| Mesh mirrored left to right | X-flip on export (on by default in LSLib 1.20 beta builds) | `scene.ls_properties.xflip_on_export = False`. `outfit.py doctor --run` prints it | wiki, repo |
| Mesh lies flat or rotated 90° | Unapplied armature transforms on a hand-imported rig | Use the reference scene's `Armature` from `outfit.py reference --blend` | wiki |
| Fur or fringe has a dark outline | Black under the transparent parts of the BM alpha bleeds in through mipmaps | Fill clear areas with the neighbouring fibre colour. The builder checks for this on cut-out shaders | repo |
| Fabric looks wet | Roughness too low (spandex at 0.44) | Jersey about 0.62, rib knit 0.73, leather 0.55, rubber 0.86 | repo |
| A dye does nothing | The colour name isn't a parameter of the shader. Or the BM is strongly coloured where the dye should apply | Use exact parameter names (`Cloth_Primary`...). Make the BM neutral and light in dyed areas. Only pink and teal on `Cloth_Secondary` are proven in game | repo |
| A dye recolours only part of the item, or looks muddy | MSK leaves parts black (undyed), or the BM carries hue | The studied mods' BMs are greyscale (saturation ≤ 0.02), and their MSKs put every texel in a dye region | study |
| Change not visible after deploy | Old pak still loaded, the chest inventory was already generated, or the version wasn't bumped | Bump `version`, redeploy with the game closed, test in a fresh save | repo |

## Divine and the builder

| Message | Cause | Fix | Source |
|---|---|---|---|
| Divine null reference converting the GLB | GLB has no skin: the armature was hidden at export | Export scene with the garment and armature both visible | repo |
| `Node has skin defined, but mesh has no joints data` | Another mesh in the scene bound to the same armature but not parented to it | Export from a scene holding only the garment and armature | repo |
| `export one skinned mesh with one material and no LOD meshes` | The selection held several meshes (parts, LOD1, the body) | Join the parts into one object. Select only the garment and armature | builder |
| `multiple primitives/materials are unsupported` | Faces use more than one material slot | Merge to one material; opaque parts can be solid alpha in an alpha-tested material | builder |
| `mesh has no skin; transfer weights from the matching vanilla body` | No vertex groups or Armature modifier | Weight transfer recipe | builder |
| `Missing required meshes: …` | `bodies` in `outfit.json` lists a body with no file in `art/mesh/` | Add the mesh or narrow `bodies` | builder |
| `Choose one source mesh format for …` | Both `HUM_F.glb` and `HUM_F.gr2` exist | Keep one | builder |
| `… needs BM.png/.tga` | Custom mesh without the full BM/NM/PM set | Provide all three, either shared or per body | builder |
| `Textures are present without a custom mesh` | Maps in `art/textures/` but no mesh | Add the mesh or remove the maps | builder |
| Packing silently omits files | Staging under a dot-prefixed directory | Use `build-` staging. The builder already does | repo |

## Blender

| Symptom | Cause | Fix | Source |
|---|---|---|---|
| `ls_properties` missing, or the exporter has no Divine path | Blender launched with `--factory-startup`, or not through the repo wrapper | Launch via `outfit.py blender` or `tools\bin\blender.cmd`. Rerun `tools/configure_blender.py` | repo |
| Operators fail with "context is incorrect" | Wrong mode. `vertex_group_smooth` needs Weight Paint or Edit mode, and other operators need Object Mode | Switch modes explicitly (recipes §2) | tested |
| Preview colours washed out | AgX view transform | Standard | repo |
| A test on the body's hide-region codes (`COLOR_0` green) matches nothing | The imported attribute is `BYTE_COLOR`. The mesh API (`color_attributes[...].data[i].color`) reads linear values, matching the glTF and the documented codes (feet G × 255 = 150.6). bmesh's `loops.layers.color` reads the stored sRGB byte (202) | Classify faces through the mesh API, then delete by index in bmesh | tested |
| A garment painted G = 20 still shows under boots that mask `Pants` | Its shader doesn't cut vertices. Vanilla garments that boots hide use VertCut shaders (`CHAR_BASE_AlphaTest_2S_VertCut_VT`); Dorothy's `CHAR_BASE_AlphaTest_2S` stocking foot stayed visible | End the legwear inside the shaft so nothing is under the boot (Dorothy's footless stockings, as Phantom of Ruins), enclose the hidden part in the boot's geometry, or use a VertCut shader (non-VT: `CHAR_BASE_VertCut`, one-sided and opaque) | tested |
| A strap, facing or trim lying on a bending part sinks into it at its end in toe or ankle bends, though it copies that part's weights | Linear blend skinning moves points between the part's vertices off the bent surface when their weights differ (Dorothy: Toes 0.04 to 0.24 across one quad under the facing tip, 1.8 mm at 35°). The trim's own weights can't follow that | Put an edge loop where the trim ends so the weight ramp lies off it (`LACE_RING_AHEAD` in `create_dorothy_boots.py`). Fit the trim's weights to the bent surface over the test poses (`fit_to_upper` in `skin_dorothy_boots.py`) | tested |
| A ring-built garment crosses the body at rest although every vertex clears the skin | The ring's chord between two columns cuts a body corner whose long edge has no vertex in that band, and a poke-through pass that tests body vertices can't see it | Ray-cast the body's section at each ring's height and push chords out (`cuff_chords` in `create_dorothy_stockings.py`); check with a triangle overlap test, not vertex offsets | tested |
| Hardware or trim placed clear of a garment crosses it at rest in the export/pose check | The placement BVH was built from polygons, which Blender triangulates one way. The exporter uses `loop_triangles`, and mirrored quads split on the other diagonal, so a part 0.1 mm off one split is inside the other | Place and check thin layers against every fan of every face (`any_tris` in `tools/create_dorothy_hardware.py`) | tested |
| A generated solid grows a fin or fold, often only after raising the mesh resolution | An SDF term returns a small "distance" outside its own range along one axis only (Dorothy's foot: `Y_FOOT_BACK - y` behind the heel, at every height), so a smooth union with a 2 cm radius builds a phantom wall up the leg. Rays from the ring centre leave the solid and re-enter it. Coarse columns stepped over the sliver; 64 columns landed one sample on it and the collar facing crossed the wall | Make every bound count all axes (`max(Y_FOOT_BACK - y, z - FOOT_TOP)`). To diagnose, label crossing faces by row and column, then sample the SDF along the bad column's ray and look for sign flips | tested |
| A photo comparison suggests a big size error that isn't there | Pixel positions read off a 2× crop with grid labels mistaken for the lines they sit under (Dorothy: a "35 px sole sag" was under 10 px) | Read both images in the same `photo_match.py grid` box at 4× before concluding, and project the model's own points through the solved camera to check | tested |
| A strap lying across a crease (a heel strap behind the ankle) crosses the part under it in bends, though its weights are fitted to that part | The rings of the part under it are far apart there (Dorothy: 16.5 mm behind the ankle), so the bent surface between rings bulges through the strap: 114–139 triangle pairs at a 30° point | Space the rings under the strap about 10 mm apart (`RING_STEP_ARC_OUT` in `create_dorothy_boots.py`: 23 pairs). A rigid counter or per-station strap weights made it worse | tested |
| Laces fold through themselves in ankle bends after a per-vertex weight fit | Neighbouring lace vertices get different fitted weights (Dorothy: 290 pairs at 25°) | Gaussian-smooth the fitted weights in space, σ 6 mm within 2σ (`spatial_smooth` in `skin_dorothy_boots.py`). Don't smooth parts that lie on a surface (facings): they must keep its weights | tested |
| A UV report finds a flipped or overlapping triangle although every polygon's UV is the right way round | The exporter splits quads along `loop_triangles`. A concave UV quad split on its other diagonal folds one triangle over its neighbour (Dorothy: one sole lug-groove quad at the inner toe). `unwrap(no_flip=True)` doesn't prevent it | Test flips on `loop_triangles`, not polygons. Move the quad's off-diagonal corner to its neighbours' mean, or give an n-gon a planar projection fitted to its old UVs (`unflip` in `tools/uv_dorothy_boots.py`) | tested |
| A looped strap (a pull tab) folds onto itself after a minimum-stretch unwrap: per-face density 0.3–2.8× and self-overlaps | The loop has no seam to open it, and the solver collapses its two halves together | Re-project islands whose per-face density ratio leaves 0.6–1.6 with Smart UV Project (50°), then rescale them to the group density | tested |
| The export refuses a flipped UV triangle on the right boot, although the left-boot UV gate was clean | (1) Where the right boot's faces don't match the left's (one quad against a pentagon at the upper's insole cut), extrapolating one left face's UVs to corners outside it sent the quad across the atlas. (2) Blender splits n-gons in 3D (BEAUTY, EAR_CLIP, `loop_triangles`), so a mirrored n-gon that settled differently splits differently and can flip in UV | (1) Give each corner the UV of the nearest point on the left faces around the match, inside one UV island (`mirror_uvs` in `tools/uv_dorothy_boots.py`), and gate the right boot too (`flipped_right`). (2) Clip n-gon ears that are valid in UV, choosing the shortest 3D diagonal (`uv_ear_clip` in `tools/export_dorothy.py`). The first valid ear made two facing triangles cross their neighbours | tested |
| The export refuses thousands of "flipped" UV triangles on a garment whose UV gate was clean | A per-side winding test (`uvlib.uv_winding`) counts unique parts at x < 0 laid unmirrored (Dorothy's placket, belt tip, buckle, buttons: 2,032 triangles) as wound against their side | Refuse only folds within a UV island (`check_garment._uv_winding`, islands not joined across the mirror plane); keep the side test for items whose every part is a mirrored pair (`SIDED` in `tools/export_dorothy.py`) | tested |
| A piece that was modelled, skinned, unwrapped and textured is missing from the exported item | Each per-outfit script kept its own piece list, and the export's wasn't updated when a piece was added (Dorothy's `DOR_GarterHardware`, caught at stage 7) | Compare the export list with the item's collection and refuse a mismatch (`COLLECTIONS` in `tools/export_dorothy.py`) | tested |
| A dye default clips above 1, or a dyed part renders darker than its target in review | The dye solve averaged texels that never show: the back of a closed tube against the body (Dorothy's belt, AO about 0.05), a lace under another layer | Count a texel as seen only if its group isn't hidden and its AO is above about 0.3 | tested |
| A one-sided shadow (a belt tip's) shows on both halves of a mirrored garment | AO baked with both halves writing into the shared UVs | Bake the laid faces only, with the mirrored faces as an occluder object (`tl.bake_ao(..., occlude_mirrored=True)`) | tested |
| A background render fails with "Cannot read 'reference\...\x.png'" | Blender resolved a relative image path against the drive root | Pass absolute paths to render scripts | tested |
| Blender crashed and work was lost | — | Save after every step. Keep the workbench under `reference/game/workbench/` | repo |
