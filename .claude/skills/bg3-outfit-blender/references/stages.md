# Stages and their gates

The full text of each stage: what to do, what to settle, and the gate. `SKILL.md` carries the list; read a stage's
section here before starting it. Moved here from `SKILL.md` on 2026-12-05.

Do not move past a stage until its gate passes. Every gate includes the garment review at the top of this file (`docs/garment-review.md`); from stage 3 on, `python outfit.py audit <item>` must report it current before the stage's result is shown.

**0. Project.** Run `python outfit.py new <slug> --name "<Name>" --kind <camp|camp-boots|leather|chainmail|plate|robe|gloves|head|cloak|underwear>`. Never write UUIDs or localization handles by hand. For several items in one mod, add a `bundle.json` (see `projects/dorothy`, `projects/primal-furs`).

**1. Plan.** Start with the object inventory, made with the user (`docs/reference-pack-workflow.md`, step 1): inspect the source closely and list every thing to construct in `projects/<slug>/reference/pack/objects.md`, with the object each one is, whether the source shows it or it must be invented, what lies behind any opening, and its item. Say for each garment whether it hangs or is skin tight, and for each strap what it is for: a band that holds itself on goes all the way round, a closure strap joins two points and does not (four boot straps read alike were three bands and one closure). Go through the list with the user before anything is painted or built. Once it is agreed, write `pieces.json` beside it (`docs/pieces-file.md`, adopted 2026-12-06): each piece with what holds it, its counts, the joins between pieces, where every cord ends and how each item opens; ask the user about every gap in the same pass, and have a fresh agent check the file before Blender work starts. Then agree on these with the user:
- the bodies to support
- the slot
- each part and its material (knit, leather, fur...)
- how it layers with other items
- which parts take which dye channel
- which body regions the garment hides (`mask_slots`)

Mask only regions the mesh actually covers. Otherwise the body vanishes with nothing drawn there. In the plan, list each masked region with the part that covers it. Leave a region unmasked where skin shows: through cut-out holes, or in a gap between garments. A mask hides its region on both sides of the body, so a piece on one hand or one leg only can't use it: it lies over the drawn skin, or masks the region and draws the bare side as a skin piece (`docs/outfit-art-workflow.md`, "Body hide regions (HUM_F)"). Mask the parts of the underwear set the garment covers too (`Underwear_Bra`, `Nipple Covers`, `Underwear_Panties`, `Underwear_Panties_Tail`, `Private_Parts`, `ModestyLeaf`), as vanilla does, or the underwear clips through. Check the list again when a test item becomes the real one: the Sock Hop dress kept its rough test's `Thighs` alone.

Settle these in the plan too (`references/mod-patterns.md` §1):
- **Shader.** Use `CHAR_BASE_AlphaTest_2S` when the camera can see inside the garment (skirts, open sleeves, collars, hoods). The studied mods use two-sided shaders even for opaque cloth. Not on a mesh that holds its own lining a few millimetres inside: it stays one-sided, or the lining fights the outer layer everywhere (`references/cloth.md` §5; `docs/windows-workflow.md`, `two_sided_suffix`). On a one-sided shader every part seen from behind needs its own inside: a closed piece, or a back on the same places (`references/uv-layout.md`, "Keeping the UVs through export"). Check again when a part moves into an item.
- **Dye regions.** Give every part a dye channel unless the user wants it fixed. The studied mods leave no texel undyed. Under a simulated skirt, put what can poke through on the skirt's own channel (`references/cloth.md` §8).
- **Other bodies.** The builder copies the parent's race map and swaps in only the fitted bodies. A HUM_F fit is therefore also worn by elf, drow, half-elf and tiefling females, through `DefaultParent`; every other body shows the parent's vanilla look. Derethee showed both in game (`references/release.md` §2 has the list). **Print the parent's race map, with the races' names, before deciding who an item reaches:** a race the parent lists keeps the parent's visual (the underwear parent lists four tieflings), and one it doesn't list reaches a fit through `DefaultParent` (`docs/windows-workflow.md`, "Race map"). Tell the user which bodies that leaves on vanilla, and which still need a look in game. A first release fits one body; the listing asks players which to add next (`references/release.md` §2), so don't plan a long list. To cover more bodies, plan one topology refitted per body, so one texture set serves all (`references/other-bodies.md`). A body with its own equipment race takes its own fitted mesh: Derethee has HUM_F, HUM_FS, GNO_F, HFL_F, DWR_F and HRC_F. A body reached through `DefaultParent` may not be that body: a female half-orc reached Human Strong Female's mesh, clipped badly, and needed her own. A race that reaches a fit through `DefaultParent` wears its meshes but keeps its own skin, so a bare-skin piece (`skin_suffix`) needs a visual on each skin material that reaches it. The builder gives a HUM_F fit's skin pieces a tiefling twin (`SKIN_TWINS`; `references/other-bodies.md` §1).
- **Slot.** An outfit is one costume split across the camp slots, not separates for other mods (`docs/garment-review.md` §1): camp clothes are the top half, camp shoes the bottom half with whatever is fitted over the shoes, and Underwear items are optional extras the costume makes sense without. Put each piece of the inventory in one of the three, and a piece the costume needs in the half it sits on. An accessory worn with camp clothes (a headband, wristbands, jewellery) goes in the Underwear slot (`--kind underwear`), as studied mods do. It draws only itself, and the character's underwear comes off while it's worn: leave `keep_parent_visuals` off unless the user asks. Such an item can be worn alone, so say so in the plan (`docs/windows-workflow.md`). An outfit with several accessories ships them as combination items across the three camp slots, and the set is agreed with the user: Mulhorandi Priestess has the whole regalia and the wrap alone (camp clothes), the jewels, the crown and both together (underwear), and the sandals (`references/accessories.md` §1). One item owns everything that lies on a body region it reshapes: items mask body parts, not each other's meshes, so a calf reshaped for the shoes' heels can't lie under a strap from the clothes item (`references/straps-and-hardware.md` §5). A piece moved from one item to another is checked against its new item's meshes for the first time; expect crossings no earlier check could see.
- **Map size and UV sharing.** One item has one atlas: 2048 or 4096 (Dorothy's boots use 4096). Decide whether mirrored halves share UVs (vanilla footwear does) and which parts need unique texels (`references/uv-layout.md`). A full skirt sets the atlas's scale: at 2048 a circle skirt in a dress falls under the density floor, so plan 4096 (`references/uv-layout.md`, step 6).
- **Triangles.** No cap: not a number of your own, and not the example mods' counts (user, 2026-11-24: "don't cap yourself with triangle use, unless there is a technical reason to do so"; be careful only where it would cause a rendering problem on low-end PCs). Don't plan to a ceiling or save triangles that the reference needs. Spend on outlines and modelled forms, not on even subdivision. **No cap isn't no care:** once a model is approved, measure which triangles show (`references/modelling.md`, "Which triangles show"), and tell the user what it costs other players when the stage is reviewed, not at the export. An item ships distance versions (stage 7), so its full count is drawn close up only. Exported vertices run at 0.65–0.79 per triangle. Split a large item into meshes of whole pieces, each under 65,536 exported vertices: they share one GR2 and one material, and every mesh of ours in game has had 16-bit indices. More is possible, not proven: Divine writes 32-bit indices (a 110,664-vertex mesh came back from its GR2 unchanged, 2026-11-24) and Ribbon Requiem's 79,574-vertex mesh works in game.
- **Wide trousers and full skirts** (`references/trousers.md`, `references/cloth.md` §2) start with a block-out posed in the game's own loops, before the plan is agreed: the hands, the shoes, the hem and the masks decide the width, and the sheet's scale misleads.
- **Footwear** (`references/footwear.md`): which kind (a closed shoe over the masked foot, a heel over a sock, a bare open heel), what it follows, and whether it needs a skin piece. A heel can't lift the character.
- **Skin pieces.** Bare skin an item draws in place of a masked region (a reshaped lower leg, a thigh under a skirt) is a `_Skin` mesh on the body's own material (`docs/windows-workflow.md`, "skin_suffix"; `references/modelling.md`, "Skin pieces"). The builder gives tieflings their own skin; name in the plan which bodies show the piece.
- **Glasses, chains, wire and jewellery** (`references/accessories.md`): which heads an item must fit, the second bone it needs, and whether a lens is the builder's one glass material.
- **The maker's badge** (`shared/badge/README.md`) goes on every outfit with room for it: give it a place with its own texels (a waistband patch, a belt end, a tongue, a hem label), and let the user say no. Where nothing has 57 × 24 mm of flat surface, give the outfit a real part that would exist anyway (a linked belt's clasp plaque), and leave a free block for it in a scripted atlas from the start.
- **The details** (`references/garment-details.md`). Go through the checklist and give each detail a place: mesh, NM or BM. It covers faint wrinkles over the whole garment, soft folds where the body bends, weave, seams and stitch rows, turned edges, gathers, pulls at clips and ties, hardware, and layer clearances. When the user names a mod they like, measure it first: extract it, render it beside yours, and run `scripts/nm_bands.py` (`scripts/nm_region.py` per body region). Don't reason out a look the user can point to.
- **Hanging parts** (`references/cloth.md`). Skirts, long ribbon tails and loose panels are skinned, unless they go in a Cloth mesh, which swings in game (Dorothy's tails since 1.0.0.8; the Sock Hop skirt). A part can be cloth only where its free part rests outside the body's own colliders, which act on a mod's cloth whatever its own set holds. Narrow parts within a few centimetres of the thigh ship skinned, in the shape a cloth drop gives them; a full skirt that stands off the legs all round can swing, held down to where its shape clears the colliders; a close skirt that hangs inside them can swing on a graded proxy with a weak drive, and stands off the body wherever the colliders stand outside its shape, so map that first (`cloth.md` §1, §7). Turn the area's wind on for a skirt (`cloth.md` §6). The arms need the garment's own colliders (`art/cloth_collider.json`), and so do the hands under a wide skirt. Pin what should rest on the body, end the pin where a plumb drop clears it, and preview the drop with Blender's cloth before a build (`cloth.md` §10, §12). Check a skirt's hem against the stride, and its width against the idle hands. Keep skinned free-hanging tails short. Let them hang from their support to where they first land, and lie only on what they reach (Lessons; `references/skinning.md`, "Hanging spans").
- **Route for each cloth garment**, in this order: a recipe from one of our publicly released outfits for this kind of piece (`references/made-before.md`, released outfits only: look every piece up there first, and name the outfit and script). The choice is written as each piece's `route` in the pieces file, and `python outfit.py made-before --pieces <pieces.json>` must pass before any piece is modelled, drafted or draped (`docs/pieces-file.md`), then the real garment it is cut from (Larian's or a mod's), then, only when there is neither, drafting (stage 2b). Before choosing between the last two, search the parts catalogue for the piece (`python tools/catalog/find.py "<word>"`, `--mod vanilla` for Larian's) and name the entries considered; it is rest-pose evidence, not in-game, and each mod's entry records whether it may be cut from or only studied (`references/modelling.md`, "Finding one"). For a drafted garment, write its **construction** (`references/pattern-drafting.md` §2): its panels, its seams (which edge sews to which), the block each panel starts from, where it is taut or eased, and what is cut in one with a panel (a facing, half a collar band). This is the garment's spec; `objects.md` holds it under the garment's entry. For a kind of garment we have not made, look up how it is really cut first (a real pattern or a tailoring reference) and take its piece shapes, ease, fixed sizes and stiffened pieces from it, each number with its source (`references/pattern-drafting.md` §2, "A kind of garment we have not made").
- **An example for each new kind of piece.** Name the existing garment each unfamiliar piece will be studied against or started from, before modelling (Lessons, "Find an example"; `references/modelling.md`, "Start from a garment the game already wears"). Two garments offered as one item (a top with its jacket) take `layer_suffix` (`references/mod-patterns.md`, Plan).
- **Outer layers.** A coat, greatcoat or jacket is planned as part of the item it is worn over, never as an item of its own in another slot (the user, 2026-12-10; `references/modelling.md`, "One garment over another, inside one item"). Check the under-layer's bulk (sleeve radius, cuffs, collar) against the outer piece here, and plan the under-layer to suit. Search for each piece's game garment by item name (`references/modelling.md`, "Finding a game garment by the item's name"); a vanilla piece wanted unchanged is worn by reference.
- **Finished items that read this one.** A generator that reads another piece's live mesh ties the two together. Dorothy's boots read the stocking. Freeze such inputs to a data file before rebuilding the piece they come from (`references/modelling.md`, pitfalls).
- **From a reference image:** the feature inventory, with counts of repeated parts (studs, buttons, bows, loops), and the proportions (`references/reference-matching.md` §1–3).

Gate: `python outfit.py made-before --pieces <pieces.json>` reports no fault, and the user confirms the plan with each piece's route in it.

**2. Reference scene.** Run `python outfit.py reference --bodies HUM_F --blend`, then build a working scene in `reference/game/workbench/<outfit>.blend`. That folder is git-ignored, because the scene contains the vanilla body. Use the reference body's own `Armature`. Its bones carry the vanilla export order, and a new armature would not. Gate: the body and armature open, and the armature is in Pose Position.

**2b. Draft** (only a cloth garment with no real reference clothing to start from: tops, dresses, skirts, trousers, jackets, a collar sewn to a neckline; never footwear, hardware, belts, straps or jewellery). Marvelous Designer is not required: a garment with an example in Larian's or a well-made mod's clothing is cut from that mesh at stage 3, and skips this stage. The user, 2026-12-04: "MD isn't required, I think it should only be used when we have no real reference clothing." Method: `references/pattern-drafting.md`; the sewing and draping: `references/marvelous-designer.md`. Each step is shown to the user before the next:
- **Measure** the body in the game's rest pose (`patternlib` measurements, written to `projects/<slug>/pattern/measurements.json`).
- **Draft** each panel from a block in `scripts/patternlib.py`, or by moulage (seam lines drawn on the body as a dress form, the piece flattened, darts where it won't lie flat) for a fitted shape no block covers, sized from the measurements, with ease per area in cm (negative where the garment is pulled taut). Every design number is labelled mine until the user confirms it.
- **The pattern sheet** (`patternlib.sheet`): the flat pieces at scale, their sizes, grain, and each seam's two edges in one colour. The user reviews it before anything is sewn.
- **Sew and look at it alone,** in Marvelous Designer, on the body in the game's rest pose, arms down. The user sees the garment by itself first.
- **Put on and adjust:** changes go into the pattern's numbers, then drape again. Each review says how far the adjusting moved it from the pattern.
- **Bring it in:** weld the pieces into one sheet (`scripts/mdlib.py`), thicken it per vertex (`meshlib.thick_sheet`: outer and inner layer, lips only on the open edges), tag each face's piece and side, then clearance and crossings. UVs are cut by piece and side (`uv-layout.md`, "A thick drape").

Gate: the user approves the pattern sheet, then the drape alone, then the drape on the body. Stage 3 then builds only what is not cloth, and the drape goes on through stages 4-7 as any piece does.

**3. Model.** Method: `references/modelling.md`. Facts per garment: `docs/outfit-art-workflow.md` §2:
- 4–7 mm off the body, and at least 1–2 mm between layers
- fabric bridges hollows and does not sink into them
- no gaps or floating trims
- edges of about 1 cm at joints
- fit to body landmarks, not to the reference image's scale. The image gives proportions, the body gives size
- start every piece from `references/modelling.md`, "First: what object is it?": the object and its numbers, separate things made flat and then worn, whole tubes cut by flat cuts, cloth that hangs
- skin-tight garments follow `references/close-fitting.md`: which of the body's forms the cloth follows, the bust and crotch, outlines, edges
- when the user wants a reference image replicated, follow `references/reference-matching.md`: inventory every feature, measure ratios, solve the photo's camera and compare renders from it with the image before showing the user
- trousers and wide legs follow `references/trousers.md`, and things worn on the face, the waist or the head follow `references/accessories.md`
- footwear follows `references/footwear.md`: the instep, the heel's seat, and the length against the bare foot
- crease where the body bunches the cloth: the hip crease, under the seat, behind the knee, round the armholes. A smooth shell reads as plastic (the Dorothy user: "far too smooth"). Take the folds' places from the body's compression field, and their look from a reference mod (`references/folds.md`). On close-fitting cloth, keep the folds out of the mesh. Dorothy's modelled 30 mm folds read as contour lines in game, and the user's model mod (Dolphin Shorts) is a plain shell with every crease in the NM. Model only what changes the outline: gathers, flounces, drape and pulled edges.
- spend triangles on the silhouette, folds that change the outline and hard trim (no cap, stage 1). Bake fine wrinkles, seams and weave into the NM. The studied Char mods use 3,000–9,000 triangles per piece. Dorothy's photo-matched boots use 40,801, and its clothes 54,388 over 15 pieces (300–10,720 each).

Gate: each piece's own property measured on the built mesh (a strap's width and flatness, an edge's turns: `tools/refpack_hem_check.py`), zero crossings within and between pieces (`meshlib.crossings`, on the exporter's triangles), clearances and offsets in range, `check_garment.py` clean apart from explained warnings (its "no local dents on dense cloth" row included: `tools/check_dents.py`), and the user has approved the review sheet. Run `check_garment.py` on the pieces joined as the exporter joins them: loose vertices, zero-area faces and crossings between pieces show only there.

**4. Skin.** Method: `references/skinning.md`. Sort each piece by kind: on the skin, on another piece, on a bending surface, strands, hanging or rigid. Copy weights from the body directly beneath each part, limited to the skin it may read, or from the piece it sits on. The interactive Data Transfer recipe is in `references/blender-recipes.md`. Then:
- smooth the weights across hanging panels (skirts, flaps)
- bind stiff parts (heels, soles, hat brims, circlets, buckles, plates) to one bone with one influence (recipes §2a); a heel on a reshaped leg instead takes the leg piece's weights (`references/footwear.md` §4). That is per vertex: a whole **mesh** that follows only one bone loses its weights in Divine and hangs at the rest pose, so it needs a second bone somewhere
- limit each vertex to 4 influences and normalize
- parent the garment to the armature, with one Armature modifier

Gate: the check script's pose tests (walk, stride, sit, arms raised and forward, pelvis tilt, twist and contrapposto) show no new clipping compared with rest. `skinlib.pose_crossings` over those poses, plus `foot_poses` or `body_poses`, shows no new crossings with the visible body or between pieces, apart from named residue in the vanilla body. Every loop test runs both the human's and the elf's loops on a HUM_F fit (`anim_poses.loop_files`; elves idle, walk, run and sprint differently, `references/skinning.md`, "Test in poses"): a human-only result is not a pass. For anything on the legs, the same holds in the deepest frames of the game's run and sprint loops (`tools/anim_poses.py`, `references/skinning.md`): the synthetic stride bends the knee 60°, the run up to 101° and the sprint 135° on Body Type 1. Show the user the worst pose, drawn with the game's normals. When re-skinning a changed mesh (a fold pass), compare each pose with the last build, and name the poses that got worse (`references/folds.md` §4).

**5. UV.** Method: `references/uv-layout.md`. Facts: `docs/outfit-art-workflow.md` §3:
- every face has UV area
- no overlaps when detail is baked
- at least 1,300 texels/m at 2048
- seams placed by hand where the garment has real seams

Gate: `uvlib.uv_report` shows zero overlap, zero-area faces and flips on both mirrored sides, and density per group at or above the floor. The check script reports no folded UV triangles.

**6. Textures and material.** Settle the source of the look in the plan: CC0 scans (`references/texturing.md`, "Sources") or the user's image model (`references/painted-textures.md`; Mosh Pit, passed in game). Method: `references/texturing.md` (bake per-texel 3D data, compose from real-world sizes and the garment's construction, encode). Conventions: `docs/outfit-art-workflow.md` §4:
- BM has AO baked in. Where dye applies it is greyscale: the studied mods' BMs have saturation ≤ 0.02 and carry shading and detail only. **The game reads our PNG's values as linear,** so a tone of 0.5 is half as bright, and the result is lighter with less contrast than a preview that decodes it as sRGB (`references/texturing.md` §3).
- NM uses `bg3-ag` packing with DirectX green. Invert Blender's green.
- PM is R metal, G roughness, B white.
- MSK holds the dye channels.
- The atlas size chosen in the plan. 2048 is the default for body pieces. 4096 works in game: Dorothy's boots (1.0.0.4) and clothes (1.0.0.5) each use one 4096 set. Vanilla uses 1024 for hats, shoes and gloves.

Put `shader`, `normal_encoding`, `colors` and `mask_slots` in `art/material.json`, plus `vertex_color_mask: true` when the mesh carries COLOR_0 hide codes (G = 20 under a boot line). Use `CHAR_BASE_AlphaTest_2S` for fur, fringe and lace, with real holes cut in BM alpha (Dorothy's eyelets, scallops and stocking net), and fill the colour under clear alpha. Preview with the Standard view transform (AgX washes colours out) through a material that flips green and cuts at the alpha. Take colour targets from the reference (`photo_match.py sample`), and say they are yours until the user confirms them. Gate:
- the texture report is clean: finite values, no undyed texel, no dye default clipped, normal tilt in range per material;
- the NM carries cloth, not contour lines (`references/folds.md` §5, `references/garment-details.md`):
  - a few broad, soft folds where the body bends, plus faint wrinkles over the whole garment
  - measured with `scripts/nm_bands.py` near a reference. The Dolphin Shorts front: fold tilt 8.3° mean and 15.9° at p90, heights −2.4 to +2.1 mm, 48 mm apart; back about ±0.7 mm.
  - Dorothy 1.0.0.6's 12 mm creases with sharp valleys reached a vanilla-like 14.5° inside their band, and still looked odd in game: evenly spaced, and banked in one zone.
  - no steps in the height field: `texlib.height_steps` finds 0, or a stray texel, in the fold regions (the report's `height_steps_fold_regions`). Dorothy v4's first fold passes drew thin Y-shaped lines that every other number missed.
  - a neutral-grey render beside the reference, from the same cameras.
  - Dorothy 1.0.0.7's shorts passed these against the Dolphin Shorts, and in game the user found them far more natural than 1.0.0.6's.
- review renders at front, back and three-quarter views, plus close-ups and raking-light glossy close-ups of every dense cloth piece (`tools/render_raking.py`, which show dents and dimples that even-lit clay hides), are saved under `projects/<slug>/review/`, one of them at the edge of a hard shadow at the game's pixel size (`references/texturing.md` §4);
- for a reference image, a comparison sheet (`scripts/compare_sheet.py`) puts each reference crop beside the render of the same part;
- the user approves.

**7. Export.** Export from a scene holding only the garment and its armature, both visible. Use the export recipe in `references/blender-recipes.md`. Start a new export script on `scripts/exportlib.py` (`tools/export_mosh_pit.py` is the shortest); `tools/export_dorothy.py` is the worked example for texture tiling and a cloth part. Write `projects/<slug>/art/mesh/<BODY>.glb` (one format per body). The committed `art/source/<BODY>.blend` must not contain the vanilla body.
- Check that the export list matches the item's collection.
- For textured items, keep the real UVs. Split n-gons in UV space (`uvlib.uv_ear_clip`). Refuse triangles folded within their UV island (`check_garment._uv_winding`, `references/uv-layout.md`). Refuse triangles wound against their side only when every part is a mirrored pair. Unique parts at x < 0 (a placket, a buckle) are wound that way on purpose.
- Read the GLB back: `python scripts/inspect_build.py glb <file>`. The exporter splits vertices at UV seams, so the file has more vertices than Blender reports. Dorothy's v2 clothes had 29,980 in Blender and 35,738 in the GLB. The shipped Derethee clothes GLB holds 35,134 vertices for 53,748 triangles (0.65 per triangle), plus the 420-vertex cloth ribbon mesh. The boots run at 0.79. Past 65,535 it needs 32-bit indices, which Divine writes correctly; check the index type it prints. Y2K's exporter splits a large item into meshes under that limit and refuses one over it (`tools/export_y2k.py`).
- **Distance versions come after every export:** `tools/make_lods.py` (`references/blender-recipes.md` §4, `docs/windows-workflow.md`). The export writes the close-up meshes only, so skipping it drops them. Not for items with a Cloth mesh.
- UVs are stored as half floats: at 4096, a vertex can sit a texel off (`references/uv-layout.md`).
- Read weights from the GR2, not from its glTF: a mesh on one bone loses them and the trip back hides it.
- Crossings by design (a lens in its rim) pass by their exact count, taken from the model script's report.
- Re-exporting a finished item proves nothing until you compare it. Use `inspect_build.py glb-compare <old> <new>`, since the bytes can differ when the content doesn't: an unchanged mesh re-exported differs only in tangents (1e-4, solver noise). Restore the committed file when no change was intended, so a release stays byte for byte what was tested.
- To compare UVs between exports of different bodies, compare each triangle's UV corners as a set: the exporter orders vertices differently per body (`references/uv-layout.md`).

Gate: `check_garment.py` reports no FAIL in the export scene, there are no folded UV triangles, no crossings between the item's meshes beyond the counted ones, the vertex count and index type are as expected, and each distance level looks right beside the close-up mesh (`tools/render_lods.py`). Explain each WARN to the user. Expected WARNs: shared UVs on mirrored halves, one-off parts against their side, and faces toward the body that earlier checks already explained.

**8. Build.** Run `python outfit.py build <slug>`, or `python outfit.py build projects/<bundle>` for a bundle, then `python outfit.py list projects/<slug>/dist/<Module>.pak`. Bump `version` before every test deployment, so the Mod Manager shows which build is loaded, and before building new work: the build writes `dist/`'s pak under the manifest's version. Then check what was built, under `projects/<slug>/src/`:
- `inspect_build.py dds Public/<Module>/Assets/<Item>`: size, format and mips per map. BM should be BC3 sRGB (alpha for cut-outs), NM DXT5, PM and MSK DXT1.
- The `<Item>_Materials.lsx` bank names the planned shader, binds `MSKColor` and holds the dye defaults.
- `meta.lsx`'s `Version64` decodes to the new version (major << 55, minor << 47, revision << 31, build).
- The root-template UUIDs are unchanged.

Gate: the build succeeds and the listing has the visual, material and texture banks under `Content/[PAK]_<Module>/`.

**9. Deploy and test in game.** Once the build passes its checks, without asking (the user's standing request, 2026-11-26), and only with BG3 closed: `python outfit.py deploy <slug>`. It refuses while the game runs. It also refuses while an item's garment review (`review/audit.md`) is missing, unfinished or older than its mesh: do the review, don't pass `--skip-audit` without the user's word. When checking processes yourself, the `bg3-data-mcp` processes are the data tool, not the game. Afterwards, `inspect_build.py deployed projects/<slug>` should show the installed pak matching the build, one mod-list entry at the new version, and the other mods kept. Once the mod has adopted a Larian Toolkit identity, test the Toolkit's Publish Local pak instead: sync, audit it and raise the profile entry (`references/release.md` §3). Never let two paks of one module load. Items arrive in the tutorial chest. Derethee's bag also appeared in an existing save's chest; if a change doesn't show, try a fresh save. Ask the user to check on every supported body:
- visible when worn
- fit while walking, running, sitting, sneaking and crouching, and in combat; for cloth, on an elf and on a human or half-elf, who move with different loops (`references/cloth.md` §11)
- body hiding
- each dye channel
- close-up in a dialogue camera
- for a reference image, how it compares with the reference
- for cut-outs, real holes where planned and none elsewhere

**10. Record.** Add what was learned to `docs/validation.md` and the project README: facts verified in game, open problems, current file state. Record what the user actually confirmed. A short "looks good" confirms what they saw, not each question; list what is still unconfirmed (often single dye channels and close-ups). Add new failure causes to `references/failure-modes.md`, and update the memory notes for the outfit. Once an outfit or a body is finished, offer to fold the handbook's open entries into the skills (the `handbook-fold` skill).

**11. Release.** Method: `references/release.md`. Steps: `docs/windows-workflow.md`, "Custom inventory icons", "Publish through the Larian Toolkit" and "Release on mod.io".
- Write the icon and thumbnail briefs; the user generates the images. Every thumbnail shows an example character wearing the outfit beside each item on its own, named. The example character can instead be a Blender render of a companion or the user's own character wearing the real outfit (the `bg3-character-render` skill).
- Write the listing from `docs/modio-listing-template.md` (`references/release.md` §2).
- Sync, then audit each Publish Local pak.
- The user publishes, and only on their own say-so.
- Once it is live: `python outfit.py pack-release outfit-pack <bundle> <live version>`, then fill in `references/made-before.md` for that build without being asked (its section "Filling the table after a release"; `pack-release` prints the notice, `python outfit.py made-before` lists what is owed). Only a live outfit's pieces go in the table.

Public text names bodies in the game's terms, credits the design's creator, and never mentions how the art was made. Gate: the user has seen the Toolkit's pak in game, and the listing's review questions are answered.

**Adding a body to a finished outfit.** Method: `references/other-bodies.md`, with Derethee's Body Type 3, gnome, halfling, dwarf and half-orc fits as the worked examples. Plan it like a new outfit (who wears the mesh, the design calls), classify the new body against the finished ones to choose whose options to start from (§1; a near twin, like the half-orc to Body Type 3, carries almost as it is), map the bodies (`tools/body_map.py`), carry the pieces with one rule per kind of piece (`tools/refit_to_body.py`), then rerun stages 4 and 7–10 for the new body. Each stage compares with the source body at the same place. Keep the source body's committed files byte for byte. Review each stage with the user as for a new outfit.

## The pre-export check

`scripts/check_garment.py` is read-only. It restores the pose and never saves.

It checks:
- **Structure:** one Armature modifier, the armature visible, unique bone export order, no other unparented meshes on the same skeleton in the scene, and `ls_properties` set to LOD 0, distance 0, not rigid, no cloth. With `--cloth` (`check(..., cloth=True)`), the mesh must be flagged Cloth, and its active colour attribute is checked as cloth paint: red 0 or 1 only (a proxy, flagged ClothPhysics, may be graded: a warning), every connected part pinned somewhere.
- **Material and UVs:** one material, UV area on every face, overlaps, texel density, and folded UV triangles. A folded triangle is an exported triangle wound against the rest of its UV island; it samples the texture mirrored, so it FAILs. Triangles wound against the majority on their side of the body give a WARN, which is fine for islands mirrored on purpose.
- **Weights:** every vertex weighted, at most 4 influences, normalized.
- **Geometry:** degenerate and self-intersecting faces. Vertex and triangle counts are reported as metrics.
- **Fit**, when a `*_NKD_Body` mesh is in the file: rest offsets, faces turned toward the body, and clipping in eight test poses.

Run it headless:

```powershell
tools\bin\blender.cmd --background reference\game\workbench\<outfit>.blend --python-exit-code 1 --python .claude\skills\bg3-outfit-blender\scripts\check_garment.py -- --garment HUM_F_ARM_<Module>_Body --json projects\<slug>\review\garment-check.json
```

Run it in the live session through the Blender MCP:

```python
ns = {"__name__": "bg3_check_garment"}
exec(open(r"C:\src\Outfits\.claude\skills\bg3-outfit-blender\scripts\check_garment.py").read(), ns)
print(ns["format_report"](ns["check"]("HUM_F_ARM_<Module>_Body")))
```

How to read the results:
- **FAIL** means the builder, Divine or the game is known to break on it. Fix it before exporting.
- **WARN** is a documented risk that can be deliberate. Two examples:
  - A rolled rim or a two-sided fur card faces the body on purpose.
  - Clipping under a masked body region doesn't show in game.

  Explain each warning to the user rather than "fixing" it blindly.
- **Pose tests** count vertices more than 1.5 mm inside the body. Compare each pose with rest. A jump in one pose usually means weights from the wrong bone. In the past, a skirt weighted to the spine let the seat come through in the idle stance.
- **Workbench vs export scene:** a workbench scene usually FAILs the export-trap checks (hidden armature, loose parts bound to the same skeleton). That's expected. Those checks must pass in the export scene.
