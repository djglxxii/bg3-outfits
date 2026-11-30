---
name: bg3-outfit-blender
description: >-
  Author Baldur's Gate 3 clothing and armour art in Blender for this repository's outfit pipeline:
  planning a garment, fitting it to the vanilla body references, transferring skin weights, UV
  unwrapping, painting BG3 texture maps (BM/NM/PM/MSK) and dye masks, exporting GLB/GR2, checking the
  mesh before export, then building, deploying and testing with outfit.py, and releasing it (item
  icons, the mod.io thumbnail and listing, the Larian Toolkit sync, Publish Local audits). Use it
  whenever the user works on an outfit's mesh, .blend, weights, UVs, textures, materials or export;
  starts a new outfit or adds a body (HUM_F, HUM_M, GTY_F...); asks for an icon or thumbnail brief,
  a mod.io listing or a Toolkit sync for an outfit; or reports clipping, stretching, invisible or
  flat-looking items in game, or Divine/GR2/build errors about meshes, even if they don't name
  Blender.
---

# BG3 outfit art in Blender

This skill sequences the repo's art pipeline and adds a pre-export check. It does not restate the
repo docs. They are the source of truth, and they are updated after each in-game test.

## Read before starting

- `AGENTS.md`: the hard rules (preserve UUIDs and handles, no Larian assets in Git, camp clothes have no AC, deploy when the user asks). The user has asked for every checked test build to be installed (stage 9).
- `docs/outfit-art-workflow.md`: the stage checklist, map conventions, see-through materials, the Primal Furs skinning lessons.
- `docs/windows-workflow.md`, the "Fit and skin original art" and "Paint textures" sections: export names, settings, body prefixes, `material.json`.
- `docs/validation.md`: what has been proven in game and what has not. Read the section for the outfit you're touching.
- `references/mod-patterns.md` when planning a new outfit: what six well-made mods do (shaders, dye coverage, triangle budget, rigid parts, body coverage) and which of it needs builder work. The evidence is in `docs/third-party-mod-study.md`.
- The project's `README.md` and `outfit.json`, and any memory notes about the outfit.

If this skill and the docs disagree, follow the docs and fix the skill.

## Working with the user

- Go one stage at a time. Show the result (a render, the check report, a number) and wait for the go-ahead before the next stage. The user has asked for this pace on previous outfits.
- Agree on the plan (stage 1) before modelling. Bodies, slot and dye channels change everything downstream.
- Save the `.blend` after every step. Blender has crashed mid-session before and lost unsaved work.
- Say where every number comes from: a body measurement, reference pixels, an example mod's mesh, or your own choice. Label your choices as yours until the user confirms them. The user has asked "where did that come from?" about a budget that was only a proposal.
- Run long jobs in the background and say what is running.
- **Install each test build once it's checked, without asking.** The user, 2026-11-26: "stop asking for permission to install. just install it after you're done." Keep the safety steps of stage 9: the game closed, the profile backed up, and the installed pak and the mod list checked afterwards. For a mod with a Toolkit identity, sync the Toolkit in the same step, or the next Publish Local packs the old content over the tested pak (`references/release.md` §3). Publishing still waits for the user's word.
- **Keep the loop short.** The user notices slow runs. When a stage's run passes two minutes, profile it before the next change and say what is slow: on the Y2K jeans, triangles were about 10 s of 4.6 minutes, and the fix was in the tools (the graphics card for Cycles, noise on all cores, the AO cached apart from the lines). An ordinary texture rerun is now about a minute (`references/texturing.md` §1).
- Record what the user said, and only that. "Let's move on" isn't a pass, and a look they picked for one item isn't a rule for the next.
- **Write a technique into the skill or a library, not only the outfit's script.** A version the user isn't happy with is discarded whole, not archived: Neon (leotard, leggings, bundle, four scripts, scene and backups) went on 2026-11-22, and the skill's pointers to its scripts as worked examples broke with it. Use an outfit's own script only as evidence.
- **Redoing an item.** Back up the workbench first (`<outfit>-pre-redo.blend`). Keep the old pieces hidden in their own collection with a `v1_` prefix, so the new ones can be compared against them. Before rebuilding the pieces, freeze anything finished that reads them (stage 1, "Finished items that read this one"). Keep the project, module and template UUIDs and the handles.
- An outfit is not finished until it has been checked in game on every body it supports. A clean build or check report is not that check. Don't call an item done on its own evidence.
- Review a garment against the form it should show, not only against defects. The user judges cloth by the body under it ("this is where the breasts are, so that area needs to show that form"). A check that finds no hollow can still pass cloth that bridges a form it should follow. Measure what the cloth does over the body part beneath it, at its design offset. Which forms a garment follows depends on whether it hangs or is skin tight; settle that at stage 1 ("Lessons", below).

## Lessons that hold on every outfit

The general rules behind the stage guides. Each was learned the hard way; the evidence is in the guide named.
- **Name the 3D object first.** Look at the body in 3D where the piece goes, say what object the piece is and the few numbers that define it, build that, then ease it onto the body. An opening in a tube (a leg opening, a waist, a hem, a neckline, an armhole) is a flat cut: three numbers. An edge is a drawn curve with a few numbers fitted to measurements, never a trace smoothed. Heights read off a view and wrapped round a body gave a dip at the side seam, lobes under the seat and an upward sweep in front, one after another, on the Mosh Pit shorts; one plane through the leg's tube fixed all three (`modelling.md`, "First: what object is it?").
- **A separate thing is made separately, then put on.** The user: "an object is a separate thing that exists outside of the other thing it gets worn with." A belt, a strap, a buckle, a badge, a bracelet, a boot is built in its own flat or rest shape at its real size, and wearing it is one mapping onto the garment or the body. Show it as made, with a ruler, beside the worn view. A belt laid in the shorts' surface coordinates was 36.8-43.5 mm wide; made as a strap and worn, 42.0 (`modelling.md`, same section).
- **Cloth hangs; it does not stick to the skin.** Most clothing is held by what it rests on (shoulders, bust, hips) and is taut across hollows. Build the whole tube first, closed even where a limb leaves the body, then cut its openings. A few garments are skin tight (the user: "like the leotard"); decide which at stage 1, per garment. A top laid on the skin ran up into the armpit (`modelling.md`, same section; `close-fitting.md` for the tight ones).
- **A worn piece keeps its own smooth shape.** The game's body has about two dozen flat faces round a thigh. A band fitted to it copies them and reads as polygonal. Give the piece its own smooth curve, then check it against the true skin (`modelling.md`, same section).
- **Measure a piece's own property on the built mesh before calling it right:** a strap's width and flatness, how many times an edge turns, its bend along its length. A chart or a look is not a measurement (`modelling.md`, same section).
- **The reference is a guide, not a template.** A painting is flat and was never one consistent object. The design must match: which pieces, where they sit, their proportions, materials and details. Exact edge positions give way to a sound object. Report the misfit in cm; don't chase it to zero (`docs/reference-pack-workflow.md`).
- **The picture shows the garment worn, not as made.** A garment has three states: as cut (flat panels and which edges are sewn to which), as made (sewn and hanging on the body in rest pose: the workbench mesh the game skins) and as seen (the picture: posed, pulled by gravity and tension, lit). Read only design facts from the picture (which pieces, where the seams run, proportions, materials) and build the made state from them; never read a surface off it. If the picture's creases have to be sculpted into the rest-pose piece to match, the method has failed. A collar, lapel, facing or cuff that is cut in one with a panel and folded is that panel, not a separate object (`modelling.md`, "First: what object is it?"; `reference-matching.md` §1).
- **Rate every feature by its evidence:** seen, inferred from what is seen, from how such garments are made, a guess (anything the pack views paint that the source doesn't show), or an art choice. Only what is seen outranks a sound object (`reference-matching.md` §1).
- **Coarse to fine.** Settle the construction (which panels, which seams, what folds where), then the main sizes, then the edge curves, then the material, then wrinkles. When a piece looks wrong, fix the construction before moving vertices: a sleeve that looks wrong is first a question of its cap and armhole. Compare silhouettes, seams and where the big folds sit, not small wrinkles.
- **Everything follows what it sits on,** part by part. Trims, facings, cords, hardware and bows take their weights (`skinning.md`) and, on another body, their motion (`other-bodies.md`) from what lies under each part: the piece under them, not the skin under that piece, and the skin where a trim runs past the piece's edge. The Sock Hop collar's fur runs past the off-shoulder neckline onto the skin; weighted from the skin there it stopped crossing with arms raised (`skinning.md`).
- **What hangs, hangs.** Ribbons, ties, scarf ends and tails hang from what holds them, as cloth does, and lie only on what they reach. Read the reference's side view before fitting anything to a surface. Laid 2 mm over her throat, a scarf's ends read as stuck on (the user: "the ribbons should hang naturally down"); hung as straight spans from the knot they passed in game (`modelling.md`, `skinning.md`, "Hanging spans").
- **Things with their own size keep it, on a body of about the same size.** Soles, platform heights, hardware, strap widths, cord and lace lengths don't scale or bend with the body. Give them their own rule. On a much smaller body they scale together, one factor per piece, as Larian's own gnome boots do, soles included (`other-bodies.md` §3).
- **A body isn't a scaled copy of another.** Its regions change by different amounts (the gnome: 32% shorter, shins 52%, feet as tall as Body Type 1's). Measure each region of a new body, and look at how Larian moved its own clothes there, before deciding what keeps its size (`other-bodies.md` §1).
- **Measure against a baseline, never against zero.** Compare each pose with rest, each rebuild with the last build (by depth, not count), a new piece with one the user passed in game, and a second body with the first at the same place. Measure a piece copied from the body against that region of the bare body in the same poses. After any change at either end of a piece, measure its size against the body part it covers: a shoe whose back moved forward lost 2 cm and read in game as "the feet of a child" (`footwear.md` §5). Read the worst value and where it is, not only a percentile. Count the body's own self-crossings and stretch in the same poses, and name them as residue.
- **Test what the game does, not a stand-in for it.** The synthetic stride bends the knee 60°; the game's run bends it 95–102° on Body Types 1 and 3, dwarves and half-orcs (their sprints 117–135°), and 138–142° on gnomes and halflings, whose run flexes the ankle 40–45° against the check's 25° (`skinning.md`, "Test in poses"). Test each body with its own loops. The body's own leg colliders act on a mod's cloth whatever its own set holds. Races that wear one mesh may not share its motion: on Body Type 1 elves have their own locomotion, and half-elves and humans move with the human loops, which swing the hip further (`cloth.md` §11). An offline solver is a stand-in too: trust it for what it reproduced of a fault the user reported, never to rank designs (`cloth.md` §10). Only the game shows the last of it: check in game.
- **Reproduce the user's own view before changing anything.** When something looks wrong in game, render that view: their light, their distance, the game's pixel size, no denoiser. Then turn layers off one by one until the fault goes. The Y2K tee's leather look took three rounds of plausible fixes; one such render showed the cause (`references/texturing.md` §4). When the fault is a place (a shelf, a hem height, where the cloth leaves the body), lay their screenshot over the posed model at its own scale, set from two known heights such as the floor and the belt, and read the positions off it before explaining anything; ask for a level side view when one would settle it. The Sock Hop skirt's side view, at 955 px/m, put the cloth's edge two rows above its paint; the explanation from the mesh alone had missed (`docs/validation.md`, "Sock Hop rough test", 1.0.0.4). Then measure each candidate cause where the fault shows, in the loop that shows it. A test that changes the wrong place proves little: three Sock Hop test dresses did before a measurement of the seat found the cause (`cloth.md` §8).
- **Make an A/B in game decide something.** Put the variants side by side in one bag, each named, try the extremes first, and write how to read each outcome before the user looks. Small steps teach nothing: Y2K's lenses at 0.65 and 0.90 (`accessories.md` §9), the Sock Hop skirt's damping force at 5, 15 and 50 (`cloth.md` §11).
- **Read what the game reads.** A preview, a round trip through glTF or a render of the quads can be right where the file is wrong. BM values arrive as linear, a one-bone mesh arrives without weights, UVs arrive as half floats, and each quad is split one way. Read the built DDS and the GR2 itself before trusting a preview, and Larian's interface files before using a label players see. Decode a format or an engine rule on every sample there is, and count exact matches: a rule under 100% on its own samples is still wrong. The cloth table's row order, read from two garments, flung a skirt's hem in game; read from all 420 stored tables, it holds on 419 (`docs/windows-workflow.md`, "Cloth settings and proxies").
- **Check the render before the model.** Posed renders with Blender's normals, a denoiser at low samples, the body's own faceting and a single light all show marks the game doesn't. Look at the bare body in the same light, split the layers (mesh only, body only, maps only), and change the garment only for what shows in game (`skinning.md`, `texturing.md` §4, `close-fitting.md` §9). Renders hide things too: the denoiser smooths a fine knit or pile away (`texturing.md` §4). And Cycles draws both sides of every face: a lining made of the outer layer's faces wound inward shows as white blocks the game culls. Leave such faces out of every view from outside (`cloth.md` §10, `references/release.md` §1).
- **Left and right come from the picture.** A file name, a sheet's note, a brief's words and the mirror-handed workbench have each put a detail on the wrong side: Y2K's `right.png` faces left, the Sock Hop sheet said "front right" for the wearer's left, and a thumbnail brief said "left of the picture" for her right. Name the frame (the picture's or the wearer's), read the direction off the pixels, and flip workbench renders before setting them beside anything (`references/reference-matching.md` §5, `docs/screenshot-turnaround-workflow.md` §1, `references/release.md` §1).
- **Count crossings after every geometric step,** per piece and between pieces, on every triangulation of each face. Clearance and stretch checks don't see folds. Clear the crossings at rest at the stage that makes them, on the item's pieces joined as the exporter joins them: the export gate fails any of them, even one a stage review accepted. Crossings in poses may stay if they look right.
- **Know what smoothing does.** A smoothed field undershoots bulges; smoothing each piece on its own moves stacked layers by different amounts; a fixed number of passes spreads over less cloth when rows get closer, and over different skin on another body. Re-measure after each change.

## Tools

- **Blender**: the portable 4.5 LTS only. Run `python outfit.py blender <file.blend>` (interactive) or `tools\bin\blender.cmd --background <file.blend> --python-exit-code 1 --python <script.py> -- <args>` (headless). The wrapper sets repo-local config, so the BG3 addon (`io_scene_dos2de`) and its native Divine path are present. Don't use `--factory-startup`; if you have to, rerun `tools/configure_blender.py` afterwards.
- **Blender MCP** (`mcp__blender__*`): drives the user's open Blender. The user must start it from the N panel ("MCP for Blender" tab, then "Start MCP Server"). `execute_blender_code` runs arbitrary Python in their session, so save before using it. Follow the server's own instructions: look nodes up by type, read enum values before setting them, take a viewport screenshot after changes.
- **bg3-data MCP**: use it for vanilla lookups (stats parents, root templates, equipment races). Don't use its deploy or game-restart tools here; they rewrite `modsettings.lsx`. Use `python outfit.py deploy`.
- **Vanilla assets**: `python outfit.py reference --package Models --search HUM_F_ARM_Leather` lists them. Extracts stay under `reference/game/`.

## How outfits are built here: per-outfit scripts on shared libraries

Each stage from 3 to 7 is a headless script under `tools/`, rerun whenever the stage before it
changes: `create_<outfit>_<piece>.py`, `skin_<outfit>_<item>.py`, `uv_<outfit>_<item>.py`,
`texture_<outfit>_<item>.py`, `export_<outfit>.py`. Review and check helpers sit beside them:
`render_<outfit>_review.py` (review sheets, textured previews), `check_<outfit>_<item>_poses.py` and
`render_<outfit>_poses.py` (stage 4), and `compare_<outfit>_turnaround.py` (a drawn reference sheet).
The Dorothy scripts are the worked examples. That outfit shipped as Derethee, and in the user's words it "turned out very good" (2026-11-20). Its projects (`projects/dorothy*`) are the model for every stage, from plan to release. The Aerobics scripts (`tools/*_aerobics_*`, the second released outfit) are the model for skin-tight cloth, sneakers, knitted rolls and headwear. The Y2K scripts (`tools/*_y2k_*`, the third) are the model for wide trousers, a fitted tee with sleeves, chunky sneakers, glasses and a chain, several meshes in one item and distance versions; all its items passed in game. The Sock Hop scripts (`tools/*_sock_hop_*`, the fourth) are the model for a full skirt in the game's cloth with a lining on a proxy, a fitted top that spans the bust, fur cards, a scarf with bulk, skin pieces and heeled shoes on a reshaped leg; the dress and the shoes passed in game. The garment-independent steps are libraries in
`scripts/`, each with a stage guide in `references/`:

| Stage | Library | Guide |
|---|---|---|
| 3 Model | `meshlib.py`: body sections, Coons patches, parts and mirroring, straps, hardware (`badge` for a disc wider than the cloth under it is flat; `buckle_frame`), bands, wound strips and cuffs round a limb (`limb_band`, `limb_wrap`, `limb_outer`, `ramp_under`), a stiff cloth's fall below a bulge (`fall_floor`), cords, `tidy`, crossing and clearance checks, skin pieces cut from the body (`skin_piece`, `rigid_blend`); `shoelib.py`: sneaker soles and uppers, drawn shaft sections (`Solid(hulls=)`), lugged soles (`lug_pattern`), panels cut and raised (`ShellPanels.panel`), ridges drawn into a wall, heels (`tilt`, `rolled_edge`, `platform_profile`, `build_heel`); `toplib.py`: a fitted top's smooth fit body (`FitBody`: PN patches, faired, nipples out, the bust's corner rounded, a faint outline) and its membrane (`relax`) | `modelling.md` |
| 4 Skin | `skinlib.py`: copying from a skinned surface, binding, a close top's weights (`fitted_top_weights`), closed footwear by the angle round the joint (`FootwearWeights`), stiffening the surface under a rigid part (`stiff_patch`), the fit to a bending surface, smoothing, pose crossings, posing dense items in numpy, edge stretch against rest (`edge_stretch`), the game's normals; `poserender.py`: posed review shots | `skinning.md` |
| 5 UV | `uvlib.py`: seam paths and their costs, the stage's run (`lay_out`, `pack_item`, `mirror_item`), island density, packing by outlines, raised panels' walls as strips (`wall_strips`), unflip, mirrored UVs, rings cut lengthwise (`ring_cut`), strips laid at their open size, late parts placed in the free room (`free_room`, `place_islands`), a layout's hash (`uv_hash`), the checker, the gate report, the UV-safe export split; `uvdraw.py`: the atlas picture | `uv-layout.md` |
| 6 Texture | `texlib.py`: texel bake, seam distance fields, lines from the mesh's edges (`edge_kinds`, `lines_of`) and from level sets (`level_chains`), AO, scans at real size, stitches, leather wear, crackle and aged metal (`leather_wear`, `crackle`, `aged_metal`), drawn and scanned knits, fur tufts and stray fibres, prints that close round a flared piece, lettering and decals, wrinkles and drag-fold fans, mirror-safe patterns, 3D smoothing, height-step check, height to normal, dye solve, map encoding, the graphics card and all cores | `texturing.md` |
| 3 and 6 Folds | `foldlib.py`: the body's compression field over a pose set, evenly spaced fold curves, fold relief, fold heights (soft or creased) from the two nearest curves | `folds.md` |
| 7 Export | `exportlib.py`: the export itself (`export_item`: copy, UV-safe split, join, the winding and crossing gates with their by-design counts, `check_garment`, the GLB); `lodlib.py`, used by `tools/make_lods.py`: distance versions from the close-up mesh | `blender-recipes.md` §4 |
| 11 Release | `iconref.py`: the item-alone renders that icon briefs attach, and flat renders whose per-part medians give a brief's colours (`--flat`, `--flat-parts`) | `release.md` §1 |

Conventions, which later stages rely on:
- Run with `tools\bin\blender.cmd --background reference\game\workbench\<outfit>.blend --python-exit-code 1 --python <script> -- [args]`. Always pass `--`; scripts read their arguments after it.
- Create, skin and UV scripts save the workbench only with `--save`. Texture and export scripts never save it.
- Results print as `OUT ...` lines. Gate numbers go to JSON in `projects/<slug>/review/`.
- Symmetric garments are built left first (`meshlib.pair`): left faces `0..n-1`, then the same faces mirrored. UVs, bakes and checks rely on that order.
- Place and test against every triangulation of each face (`meshlib.tree_any`), and gate on the exporter's triangles. A mirrored quad splits along the other diagonal.
- Heavy intermediate data is cached in `reference/game/workbench/build-<outfit>-*/`. LSLib skips dot-prefixed folders, so use the `build-` prefix.
- **One piece list per item.** Each item's pieces live in one workbench collection (Dorothy's `DOR_Garment` and `DOR_Footwear`). Every script that walks pieces must agree with it. `DOR_GarterHardware` was added in the Dorothy redo, and the skin, UV and texture scripts got it, but the export list didn't. It was caught at stage 7; `export_dorothy.py` now refuses when its list and the collection differ.

**Starting a new outfit.** Copy each stage's script from the outfit nearest in kind and rename it. Replace the constants, the piece names, the object prefix (`DOR_`, `Y2K_`) and the face attributes (`DOR_Region`, `DOR_UVGroup`). Keep what isn't specific to the garment in the libraries. When code is copied a second time, move it into its library first: the line fields and chart drawing in `texture_dorothy_outfit.py` are the next candidates.

## Stages and their gates

Do not move past a stage until its gate passes.

**0. Project.** Run `python outfit.py new <slug> --name "<Name>" --kind <camp|camp-boots|leather|chainmail|plate|robe|gloves|head|cloak|underwear>`. Never write UUIDs or localization handles by hand. For several items in one mod, add a `bundle.json` (see `projects/dorothy`, `projects/primal-furs`).

**1. Plan.** Start with the object inventory, made with the user (`docs/reference-pack-workflow.md`, step 1): inspect the source closely and list every thing to construct in `projects/<slug>/reference/pack/objects.md`, with the object each one is, whether the source shows it or it must be invented, what lies behind any opening, and its item. Say for each garment whether it hangs or is skin tight, and for each strap what it is for: a band that holds itself on goes all the way round, a closure strap joins two points and does not (four boot straps read alike were three bands and one closure). Go through the list with the user before anything is painted or built. Then agree on these with the user:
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
- **Slot.** An accessory worn with camp clothes (a headband, wristbands, jewellery) goes in the Underwear slot (`--kind underwear`), as studied mods do. It draws only itself, and the character's underwear comes off while it's worn: leave `keep_parent_visuals` off unless the user asks. Such an item can be worn alone, so say so in the plan (`docs/windows-workflow.md`).
- **Map size and UV sharing.** One item has one atlas: 2048 or 4096 (Dorothy's boots use 4096). Decide whether mirrored halves share UVs (vanilla footwear does) and which parts need unique texels (`references/uv-layout.md`). A full skirt sets the atlas's scale: at 2048 a circle skirt in a dress falls under the density floor, so plan 4096 (`references/uv-layout.md`, step 6).
- **Triangles.** No cap: not a number of your own, and not the example mods' counts (user, 2026-11-24: "don't cap yourself with triangle use, unless there is a technical reason to do so"; be careful only where it would cause a rendering problem on low-end PCs). Don't plan to a ceiling or save triangles that the reference needs. Spend on outlines and modelled forms, not on even subdivision. **No cap isn't no care:** once a model is approved, measure which triangles show (`references/modelling.md`, "Which triangles show"), and tell the user what it costs other players when the stage is reviewed, not at the export. An item ships distance versions (stage 7), so its full count is drawn close up only. Exported vertices run at 0.65–0.79 per triangle. Split a large item into meshes of whole pieces, each under 65,536 exported vertices: they share one GR2 and one material, and every mesh of ours in game has had 16-bit indices. More is possible, not proven: Divine writes 32-bit indices (a 110,664-vertex mesh came back from its GR2 unchanged, 2026-11-24) and Ribbon Requiem's 79,574-vertex mesh works in game.
- **Wide trousers and full skirts** (`references/trousers.md`, `references/cloth.md` §2) start with a block-out posed in the game's own loops, before the plan is agreed: the hands, the shoes, the hem and the masks decide the width, and the sheet's scale misleads.
- **Footwear** (`references/footwear.md`): which kind (a closed shoe over the masked foot, a heel over a sock, a bare open heel), what it follows, and whether it needs a skin piece. A heel can't lift the character.
- **Skin pieces.** Bare skin an item draws in place of a masked region (a reshaped lower leg, a thigh under a skirt) is a `_Skin` mesh on the body's own material (`docs/windows-workflow.md`, "skin_suffix"; `references/modelling.md`, "Skin pieces"). The builder gives tieflings their own skin; name in the plan which bodies show the piece.
- **Glasses, chains, wire and jewellery** (`references/accessories.md`): which heads an item must fit, the second bone it needs, and whether a lens is the builder's one glass material.
- **The maker's badge** (`shared/badge/README.md`) goes on every outfit with room for it: give it a place with its own texels (a waistband patch, a belt end, a tongue, a hem label), and let the user say no.
- **The details** (`references/garment-details.md`). Go through the checklist and give each detail a place: mesh, NM or BM. It covers faint wrinkles over the whole garment, soft folds where the body bends, weave, seams and stitch rows, turned edges, gathers, pulls at clips and ties, hardware, and layer clearances. When the user names a mod they like, measure it first: extract it, render it beside yours, and run `scripts/nm_bands.py` (`scripts/nm_region.py` per body region). Don't reason out a look the user can point to.
- **Hanging parts** (`references/cloth.md`). Skirts, long ribbon tails and loose panels are skinned, unless they go in a Cloth mesh, which swings in game (Dorothy's tails since 1.0.0.8; the Sock Hop skirt). A part can be cloth only where its free part rests outside the body's own colliders, which act on a mod's cloth whatever its own set holds. Narrow parts within a few centimetres of the thigh ship skinned, in the shape a cloth drop gives them; a full skirt that stands off the legs all round can swing, held down to where its shape clears the colliders. The arms need the garment's own colliders (`art/cloth_collider.json`), and so do the hands under a wide skirt. Pin what should rest on the body, end the pin where a plumb drop clears it, and preview the drop with Blender's cloth before a build (`cloth.md` §10, §12). Check a skirt's hem against the stride, and its width against the idle hands. Keep skinned free-hanging tails short. Let them hang from their support to where they first land, and lie only on what they reach (Lessons; `references/skinning.md`, "Hanging spans").
- **Finished items that read this one.** A generator that reads another piece's live mesh ties the two together. Dorothy's boots read the stocking. Freeze such inputs to a data file before rebuilding the piece they come from (`references/modelling.md`, pitfalls).
- **From a reference image:** the feature inventory, with counts of repeated parts (studs, buttons, bows, loops), and the proportions (`references/reference-matching.md` §1–3).

Gate: the user confirms the plan.

**2. Reference scene.** Run `python outfit.py reference --bodies HUM_F --blend`, then build a working scene in `reference/game/workbench/<outfit>.blend`. That folder is git-ignored, because the scene contains the vanilla body. Use the reference body's own `Armature`. Its bones carry the vanilla export order, and a new armature would not. Gate: the body and armature open, and the armature is in Pose Position.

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

Gate: each piece's own property measured on the built mesh (a strap's width and flatness, an edge's turns: `tools/refpack_hem_check.py`), zero crossings within and between pieces (`meshlib.crossings`, on the exporter's triangles), clearances and offsets in range, `check_garment.py` clean apart from explained warnings, and the user has approved the review sheet. Run `check_garment.py` on the pieces joined as the exporter joins them: loose vertices, zero-area faces and crossings between pieces show only there.

**4. Skin.** Method: `references/skinning.md`. Sort each piece by kind: on the skin, on another piece, on a bending surface, strands, hanging or rigid. Copy weights from the body directly beneath each part, limited to the skin it may read, or from the piece it sits on. The interactive Data Transfer recipe is in `references/blender-recipes.md`. Then:
- smooth the weights across hanging panels (skirts, flaps)
- bind stiff parts (heels, soles, hat brims, circlets, buckles, plates) to one bone with one influence (recipes §2a); a heel on a reshaped leg instead takes the leg piece's weights (`references/footwear.md` §4). That is per vertex: a whole **mesh** that follows only one bone loses its weights in Divine and hangs at the rest pose, so it needs a second bone somewhere
- limit each vertex to 4 influences and normalize
- parent the garment to the armature, with one Armature modifier

Gate: the check script's pose tests (walk, stride, sit, arms raised and forward, pelvis tilt, twist and contrapposto) show no new clipping compared with rest. `skinlib.pose_crossings` over those poses, plus `foot_poses` or `body_poses`, shows no new crossings with the visible body or between pieces, apart from named residue in the vanilla body. For anything on the legs, the same holds in the deepest frames of the game's run and sprint loops (`tools/anim_poses.py`, `references/skinning.md`): the synthetic stride bends the knee 60°, the run up to 101° and the sprint 135° on Body Type 1. Show the user the worst pose, drawn with the game's normals. When re-skinning a changed mesh (a fold pass), compare each pose with the last build, and name the poses that got worse (`references/folds.md` §4).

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
- review renders at front, back and three-quarter views, plus close-ups, are saved under `projects/<slug>/review/`, one of them at the edge of a hard shadow at the game's pixel size (`references/texturing.md` §4);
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

**9. Deploy and test in game.** Once the build passes its checks, without asking (the user's standing request, 2026-11-26), and only with BG3 closed: `python outfit.py deploy <slug>`. It refuses while the game runs. When checking processes yourself, the `bg3-data-mcp` processes are the data tool, not the game. Afterwards, `inspect_build.py deployed projects/<slug>` should show the installed pak matching the build, one mod-list entry at the new version, and the other mods kept. Once the mod has adopted a Larian Toolkit identity, test the Toolkit's Publish Local pak instead: sync, audit it and raise the profile entry (`references/release.md` §3). Never let two paks of one module load. Items arrive in the tutorial chest. Derethee's bag also appeared in an existing save's chest; if a change doesn't show, try a fresh save. Ask the user to check on every supported body:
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

## Limits of this pipeline

The builder makes skinned meshes that share one material per body, with their distance versions (LODs) when the mesh file holds them (`docs/windows-workflow.md`, "Distance versions (LODs)"; right in game on Y2K 1.0.0.20, though the game's switching between levels isn't proven). Meshes named by a suffix can take a second material: see-through glass (`glass_suffix`; Y2K's lenses, working in game), the wearer's own skin (`skin_suffix`; the Sock Hop legs, working in game, with a tiefling twin from `SKIN_TWINS`) and a two-sided copy of the item's material (`two_sided_suffix`) (`docs/windows-workflow.md`, "Paint textures"). It copies the parent's full race map, replacing only the fitted bodies (merged 2026-11-20), and gives a fitted race that has a `DefaultParent` the zero `ParentRace` entry the game needs (2026-11-24). In game on Derethee 1.0.0.26–1.0.0.28, elf, tiefling and half-elf females wore the HUM_F mesh, and other bodies the parent's vanilla look. It packs the mod.io logo from one PNG in `art/modio/` and syncs the build into a Larian Toolkit workspace (`python outfit.py toolkit`). It makes a custom inventory icon from one PNG in `art/icon/`, and one for a `loot.json` container from `art/container-icon/` (`docs/windows-workflow.md`, "Custom inventory icons"; built 2026-11-20, working in game since Derethee 1.0.0.26), or keeps the vanilla icons without them. Bodies that read the same texture files share one DDS set (merged 2026-11-20), so a refitted body costs only its GR2s. It maps meshes flagged Cloth for the game's cloth simulation (`docs/windows-workflow.md`; built 2026-11-19, swinging in game since Dorothy 1.0.0.8), with the garment's own cloth colliders from `art/cloth_collider.json` (arm capsules working in game since Dorothy 1.0.0.10), its `ClothParams` from `art/cloth.json` and a proxy named `<mesh>_Proxy` (the Sock Hop skirt, passing in game since 1.0.0.15; `references/cloth.md`). Whether a body has cloth is its GLB's choice, so one item can have cloth on some bodies and not on others (Derethee's half-orc). It does not make:
- several materials per item, apart from the suffixed ones above
- forced dye presets
- virtual-texture or VertCut shaders

Don't promise these. Each needs builder work first (`bg3outfits/`). `references/mod-patterns.md` §2 says how the studied mods do each one. Cloth meshes with LODs are untested, and the builder refuses them. For research, the installed universal-modder plugin has a field note on these:
`~/.claude/plugins/marketplaces/universal-modder/knowledge/games/baldur-s-gate-3/custom-outfits-visuals-materials-cloth-icons.md`.
It uses a different, Collada-based pipeline, so treat it as leads to verify, not settings to copy.

## References

- `references/modelling.md`, `skinning.md`, `uv-layout.md`, `texturing.md`: the stage guides for stages 3–6 (method, library calls, gates, what to show). Read the one for the stage you are on.
- `references/painted-textures.md`: stage 6 when the look comes from the user's image model and not from CC0 scans: material swatches read in world space, wear painted over a flat render and read back, artwork for badges, frayed edges from a painted strip on green. Read it when the plan says the outfit's textures are painted from the source picture.
- `references/close-fitting.md`: skin-tight garments (leotards, leggings, swimwear, tight tops), stage by stage. Covers what the cloth should follow region by region, nipples, the crotch, outlines, turned edges, a belt over the cloth, the solver notes and the review. Read it at stage 1 for any garment with nothing between it and the skin.
- `references/trousers.md`: trousers and wide legs, stage by stage. Covers the block-out in the game's loops, slots and masks, the hips, seat and crotch, girth along the leg and slimming a finished leg, stacked hems from a cloth drop, pockets, flies and gathers, weights by the angle round the joint, UVs and AO, and the checks. Read it at stage 1 for anything with legs that stands off the body.
- `references/cloth.md`: parts the game simulates, from tails to full skirts. Covers what can swing, planning a full skirt against the hands, the held part and the two rings, paint and the proxy's grade, proxies and linings, settings for the fabric, colliders (arms, hands, the body's own set), what lies under the cloth, the checks over every body's loops, offline previews and the test in game. Read it at stage 1 for anything that should swing.
- `references/footwear.md`: shoes, boots and heels, stage by stage. Covers what a shoe follows (a heel can't lift the character), when it needs a skin piece, studying a heel mod's posed foot, reading a shoe photo in the leg's frame, the instep and heel on `shoelib`, weights on a reshaped leg, the floor, and the length against the bare foot. Read it at stage 1 for any footwear.
- `references/accessories.md`: glasses, chains, headwear and jewellery, stage by stage. Covers fitting one rigid item on many heads, wires, rims and lenses, chains and ropes, the one-bone trap, UVs from the grid, metal and tinted glass, crossings by design and test builds. Read it at stage 1 for anything hard worn on the head, the face or round the waist.
- `references/garment-details.md`: the checklist of small details that make clothing read as cloth, with starting numbers and sources. Use it at stage 1 and again at stage 6.
- `references/folds.md`: creases where the body bunches the cloth, across stages 3–6. It opens with the recipe that worked in game on Dorothy 1.0.0.7: a plain shell, then NM folds measured against a model mod the user chose. It then covers the body's compression field, fold curves, mesh relief, gathers and pulled edges, re-skinning, the three NM layers (compression folds, drag fans, wrinkles), tuning, the height-step check and pull lines. Read it when a garment looks too smooth or the plan asks for folds.
- `references/other-bodies.md`: carrying a finished outfit to another body with one topology and one texture set, for bodies of any size. Covers the plan and how to classify a new body against the finished ones (a near twin included), the body map, a rule per kind of piece (fitted cloth, designed pieces, layers, hardware, straps, bands, footwear), scaling on a smaller body, the smoothed field and its corrections, clearing crowded hardware and laces, the checks, skinning and cloth on the new body, and export.
- `references/blender-recipes.md`: tested bpy snippets for weight transfer, weight smoothing, rigid parts, posing (including from a game animation), the export scene and GLB export, several meshes and distance versions, and preview.
- `references/failure-modes.md`: symptom → cause → fix, for in-game, Divine, builder and Blender problems. Read it as soon as something goes wrong.
- `references/mod-patterns.md`: what well-made Toolkit mods do, split into what works in today's pipeline and what needs builder work.
- `references/release.md`: stage 11. It covers the briefs for item icons, the container icon and the mod.io thumbnail, which follows the user's standard format, the reference renders, the checks on generated art and hidden PNG text. It also covers player-facing text (body names, tooltips, credit, the summary, the request for other bodies, tags, companion mods), the Toolkit cycle (version, sync, Publish Local audit, profile entry) and who does what.
- `docs/reference-pack-workflow.md`: from one source image to a measured reference pack and the build, since 2026-11-29. Covers the rules above with the user's words, the object inventory, painting the outfit on our own body with an image model (front first, then the back as the user's choice, then the sides), measuring and correcting the views, and the trial log with every number. It replaces `docs/outfit-reference-brief.md`.
- `references/reference-matching.md`: replicating an outfit from a reference image or photo. Covers the feature inventory, same-depth ratios, scaling to the body, a camera solved from landmarks, renders from that camera over the photo, and iterating on the residuals. §8 studies a model mod for the cloth's surface (folds, wrinkles, weave). Its scripts are `scripts/photo_match.py` (also `sample` for colour targets), `scripts/render_from_camera.py`, `scripts/landmarks_from_empties.py` and `scripts/compare_sheet.py`.
- `scripts/inspect_build.py` (system Python): reads back GLBs (counts, index size, content comparison), built DDS headers, and the deployed pak and mod-list entry. Read-only.
- `scripts/nm_region.py` (system Python): runs `nm_bands.py` over one region of a HUM_F garment's mesh (upper or lower abdomen, back, bust), so a mod's wrinkles compare with yours like for like. Read-only. Check its preview before trusting a number.
- `scripts/nm_bands.py` (system Python): measures a normal map's folds and weave separately, per panel (a rectangle or a mask). It reports fold tilt, heights, fold wavelength and weave tilt. Use it to compare a garment with a reference mod's NM. Read-only.
