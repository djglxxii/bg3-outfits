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
| Blender crashed and work was lost | — | Save after every step. Keep the workbench under `reference/game/workbench/` | repo |
