# How outfits are built here: per-outfit scripts on shared libraries

Moved here from `SKILL.md` on 2026-12-05.

Each stage from 3 to 7 is a headless script under `tools/`, rerun whenever the stage before it
changes: `create_<outfit>_<piece>.py`, `skin_<outfit>_<item>.py`, `uv_<outfit>_<item>.py`,
`texture_<outfit>_<item>.py`, `export_<outfit>.py`. Review and check helpers sit beside them:
`render_<outfit>_review.py` (review sheets, textured previews), `check_<outfit>_<item>_poses.py` and
`render_<outfit>_poses.py` (stage 4), and `compare_<outfit>_turnaround.py` (a drawn reference sheet).
The Dorothy scripts are the worked examples. That outfit shipped as Derethee, and in the user's words it "turned out very good" (2026-11-20). Its projects (`projects/dorothy*`) are the model for every stage, from plan to release. The Aerobics scripts (`tools/*_aerobics_*`, the second released outfit) are the model for skin-tight cloth, sneakers, knitted rolls and headwear. The Y2K scripts (`tools/*_y2k_*`, the third) are the model for wide trousers, a fitted tee with sleeves, chunky sneakers, glasses and a chain, several meshes in one item and distance versions; all its items passed in game. The Sock Hop scripts (`tools/*_sock_hop_*`, the fourth) are the model for a full skirt in the game's cloth with a lining on a proxy, a fitted top that spans the bust, fur cards, a scarf with bulk, skin pieces and heeled shoes on a reshaped leg; the dress and the shoes passed in game. The Pop Princess scripts (`tools/*pop_princess*`, `tools/md_tube_drape.py`) are the model for a Marvelous Designer drape brought in as an item, a skinned pleated mini with a lining, a second item made from a shipped garment, and an item that shares another item's objects. The garment-independent steps are libraries in
`scripts/`, each with a stage guide in `references/`:

| Stage | Library | Guide |
|---|---|---|
| 3 Model | `meshlib.py`: body sections, Coons patches, parts and mirroring, straps, hardware (`badge` for a disc wider than the cloth under it is flat; `buckle_frame`), bands, wound strips and cuffs round a limb (`limb_band`, `limb_wrap`, `limb_outer`, `ramp_under`), a stiff cloth's fall below a bulge (`fall_floor`), cords, `tidy`, crossing and clearance checks, skin pieces cut from the body (`skin_piece`, `rigid_blend`); `shoelib.py`: sneaker soles and uppers, drawn shaft sections (`Solid(hulls=)`), lugged soles (`lug_pattern`), panels cut and raised (`ShellPanels.panel`), ridges drawn into a wall, heels (`tilt`, `rolled_edge`, `platform_profile`, `build_heel`); `toplib.py`: a fitted top's smooth fit body (`FitBody`: PN patches, faired, nipples out, the bust's corner rounded, a faint outline) and its membrane (`relax`) | `modelling.md` |
| 2b Draft | `patternlib.py`: body measurements, pieces and their edges, seams, blocks with adjustable numbers (added as outfits need them), moulage (`flatten` with its `Dart`s, `true_outline`, `md_outline` for MD, `strain_table`), the pattern sheet (SVG), the pattern as JSON for the MD script; `mdsew.py`: MD through the md-mcp listener (build from points, put on by import, sew by position, simulate, measure the drape against its pattern); `mdlib.py`: the drape brought in | `pattern-drafting.md`, `marvelous-designer.md` |
| 3-4 Layers | `layerlib.py` (since 2026-12-10, from the Harlequin Body Type 2 scripts): a hanging column from a slim limb (`column_envelopes`, `column_radius`), a band placed by section (`cut_section`, `first_above`, `place_section`), what comes through an outer layer (`anchors`, `poke`, `summarize`), what shows between two pieces (`owned_tree`, `seen_strip`), a band's seat on the garment below (`BandFrame`, `band_slot`, `band_cover`). Its first two groups are plain numpy and are tested in `tests/test_outfits.py` | `modelling.md` ("One garment over another, inside one item"), `close-fitting.md` §6, `trousers.md` §4 |
| 4 Skin | `skinlib.py`: weights from a mesh's nearest points (`PointWeights`), one weight field for a stack of layers (`RingField`), copying from a skinned surface, binding, a close top's weights (`fitted_top_weights`), closed footwear by the angle round the joint (`FootwearWeights`), stiffening the surface under a rigid part (`stiff_patch`), the fit to a bending surface, smoothing, pose crossings, posing dense items in numpy, edge stretch against rest (`edge_stretch`), the game's normals; `poserender.py`: posed review shots | `skinning.md` |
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
- Resolve every path argument against the repo (`Path(__file__).resolve().parents[1] / out`): background Blender
  resolves a relative path against its own folder and wrote Kunoichi renders to `C:\projects\` and `C:\reference\`.
- A texture script's trial run (`--out`) writes its previews beside its maps, never to the shared cache, where they
  overwrote the built previews (`PREV = OUT or CACHE` in `tools/texture_kunoichi.py`).
- A script that writes `art/material.json` writes every key the item needs (`skin_suffix`, the glass, two-sided and
  layer suffixes, `vertex_color_mask`): the next texture run otherwise drops a hand fix (`failure-modes.md`).
- **Items that read one atlas are exported together.** When an item copies another item's maps and UVs (the Kunoichi
  fan on the Headband's atlas), re-export both whenever that atlas changes, and check the shipped pair by sampling the
  maps at the shipped UVs (`failure-modes.md`).
- Heavy intermediate data is cached in `reference/game/workbench/build-<outfit>-*/`. LSLib skips dot-prefixed folders, so use the `build-` prefix.
- **One piece list per item.** Each item's pieces live in one workbench collection (Dorothy's `DOR_Garment` and `DOR_Footwear`). Every script that walks pieces must agree with it. `DOR_GarterHardware` was added in the Dorothy redo, and the skin, UV and texture scripts got it, but the export list didn't. It was caught at stage 7; `export_dorothy.py` now refuses when its list and the collection differ.

**Test items without a re-export.** An A/B in game is a second project (`outfit.py new`) beside the item:
- **Other maps, same mesh:** copy the GLB with the module part of its node and mesh names replaced
  (`KunoichiClothes_` to `KunoichiClothesD_`) in the GLB's JSON chunk, padded to 4 bytes, the binary chunk untouched;
  add the item's `lods.json`, the trial's maps and `material.json`. The build took them as they were
  (Kunoichi 1.0.0.4's `kunoichi-clothes-{d,e,f}`, since removed; `docs/validation.md`, "Kunoichi").
- **Other settings, same mesh:** the same GLB under the second module's names with the setting changed (the
  Kunoichi tails' colliders without the upper-back capsules, `kunoichi-accessories-b`, since removed, as the Dragon Officer
  swing test).
- A test item goes in two lists: the bundle's `projects` and the bag owner's `loot.json` `items`, with its bag
  description. With only the first, Kunoichi 1.0.0.19's test was in the pak but not in the bag.

**Starting a new outfit.** Copy each stage's script from the outfit nearest in kind and rename it. Replace the constants, the piece names, the object prefix (`DOR_`, `Y2K_`) and the face attributes (`DOR_Region`, `DOR_UVGroup`). Keep what isn't specific to the garment in the libraries. When code is copied a second time, move it into its library first: the line fields and chart drawing in `texture_dorothy_outfit.py` are the next candidates.

**Two bodies' garments in one item.** Each body's scripts write only their own outputs: `<BODY>_<map>.png` and the
`bodies` block of `material.json` from the texture script, `export-check*-<BODY>.json` from exportlib and
`lods-<BODY>.json` from make_lods for every body but HUM_F. Before 2026-12-10 a second body's run wrote over the
first body's reports (`other-bodies.md` §8, "One item, a different garment per body").
