# Made before: the garment pieces in our publicly released outfits, by kind

Look here at stage 1, before you choose a piece's route: have we made one of these, and how?
A variant of the same garment: lift the shipped mesh. A new design of the same kind: rerun the recipe (copy the script) with new numbers.
Only outfits that are live on mod.io are listed (the user, 2026-12-12: "just because an outfit exists in our repo doesn't mean it's approved"): Derethee, Aerobics Instructor, Y2K Street, Sock Hop, Mosh Pit, Hello Owlie, Dragon Officer and Harlequin (Body Type 1). Work in progress, unreleased outfits and dropped pieces are not recipes; do not add them. Rows are added when an outfit goes live: see "Filling the table after a release" at the end.
"Passed in game" is used only where the memory decisions files or docs/validation.md record it, mostly for the outfit as a whole and not piece by piece; check the outfit's record before leaning on one row. "Section" names point at headings in this folder's references.

## Close knit tops (tees, crop tops, tanks)

| Piece | Outfit | Script(s) | Method (one line) | Result | Can vary / known traps |
| --- | --- | --- | --- | --- | --- |
| Cropped lettuce-hem tee | Y2K | `tools/create_y2k_tee.py` | One connected shell cut like the garment, relaxed as a membrane over a fit body (modelling.md, "Building blocks": a fitted top that bridges) | Passed in game | Bridging length L, hem height, sleeve length. Source of `toplib.py` |
| Top of the dress, fluffy collar | Sock Hop | `tools/create_sock_hop_top.py`, `tools/create_sock_hop_collar_fur.py` | Y2K tee method on `toplib`, plus `hull_push` to span the cleavage; collar fur as cards | Passed in game | Span or show the cleavage valley: ask. Collar first read "like plaster" until fur cards |
| V-neck crop top, frayed edges | Mosh Pit | `tools/create_mosh_pit_crop_top.py` | A tube of cloth round chest and shoulders, cut by flat planes: level hem, armholes, V from two planes | Passed in game (Body Types 1 and 3) | Cut planes; first relaxed V-neck version had 162 self crossings |
| Knit tank, mascot patch | Hello Owlie | `tools/create_hello_owlie_crop_top.py`, `tools/fit_hello_owlie_top_m.py` | Mosh Pit tube cut by a level hem, a leaning plane per armhole and front and back scoops | Passed in game (Body Types 1 and 2) | On Body Type 2 the hem came out 16 mm high at the front after refit; level it from the navel |

- Relaxed tees start from `toplib.py` (`FitBody`, `relax`). One number sets the fit, the bridging length L: 30 mm follows the body, 75 mm spans cleavage and armpits like a tee, 90 mm hangs straight (modelling.md).
- A deep neckline is a cut through a relaxed shell, not a panel's top edge: relax the shell with a closed crew neck, then cut the scoop or V flat (modelling.md, "Hold what the membrane would slide"). A neckline run along the grid rows crowds them and the binding folds; one cut by hand across a finished grid steps.
- A V's tip is a reflex corner: under `relax` the middle columns slide up past it. Hold their heights, leave depth free; hold seam vertices' places along each seam (modelling.md, first Mosh Pit top).
- The membrane cannot span the cleavage when the neckline is fixed far behind the bust (Sock Hop sank 21 to 22 mm even at L 200 mm). Use `hull_push` to the section hull, or keep the valley if the design shows it.
- Smooth the fit body (PN triangles) first or its facets show through pale cloth. A crop hem clears the bust when set off the widest section in the 12 mm above it.
- The tube-cut-by-planes route (Mosh Pit, Hello Owlie) has none of the relax faults at cuts; choose it for tanks and crop tops with straight cuts.
- **A new close knit tee starts as a re-run of `tools/create_y2k_tee.py` with new design numbers** (neck ring, hem ring, fit). Tangerine Tide's fitted V-neck tee failed as surgery on the finished Y2K mesh (three passes: bust nubs, a stepped V) and took many passes in Marvelous Designer; the generator re-run was clean in one (bust bump 0.17 mm, V edge 0.33 mm off straight [measured], `projects/tangerine-tide-clothes/review/tee-comparison.png`). Marvelous Designer only when the folds must be real geometry.
- **Re-running a script is not re-running a passed recipe.** Read what the copy does to the passed mesh before using it. The Tangerine Tide copy added its own reshaping (membrane, cleavage span, rounding) and put "bubbles" above the bust that the shipped tee does not have; three smoothing passes failed. Keeping the shipped surface and only growing rows below the hem fixed it (`tools/create_tangerine_tide_tee.py --keep-y2k`).

## Bodysuits and leotards

**Their openings were drawn on the skin; don't reuse that part.** The Aerobics and Harlequin leotards draw neckline,
armholes and leg lines as points on the body pressed onto the skin, which AGENTS.md now forbids (the user,
2026-12-17: "What would a real tailor do?"). Reuse their shell (the charts, the bust and crotch envelopes, the turned
edges); cut a new design's openings as shapes through the whole shell instead, as the tanks below do
(close-fitting.md §4).

| Piece | Outfit | Script(s) | Method (one line) | Result | Can vary / known traps |
| --- | --- | --- | --- | --- | --- |
| High-cut leotard | Aerobics | `tools/create_aerobics_leotard.py` | Skin-tight shell on two charts, relaxed onto smooth fit envelopes (nipple dome, crotch, belly), turned edges (close-fitting.md) | Passed in game | Outline read off the turnaround; crotch envelope smooth, no lobes |
| Motley bodysuit, band, piping | Harlequin | `tools/create_harlequin_motley.py`, `tools/create_harlequin_motley_details.py`, `tools/fit_harlequin_motley_tiefling.py` | Fork of the Aerobics leotard with a new outline; band and piping laid on | Passed in game (Body Type 1) | Tieflings need their own fit eased over the back ridge |
| Corset | Derethee | `tools/create_dorothy_corset.py` | Generated satin corset: moulded cups, busk, piped edges, side lace | Passed in game | Sweetheart neckline numbers |

## Woven tops, jackets and coats

| Piece | Outfit | Script(s) | Method (one line) | Result | Can vary / known traps |
| --- | --- | --- | --- | --- | --- |
| Cropped denim vest, studs, bows | Derethee | `tools/create_dorothy_vest.py` | Generated from the turnaround's views | Passed in game | Not determined |
| Tunic dress | Dragon Officer | `tools/create_dragon_officer_dress.py`, `tools/create_dragon_officer_dress_details.py` | Cut from Larian's HUM_F_CLT_Doublet_Rich_A: ruff and buttons removed, sleeves cut by a plane, piping swept on free edges (modelling.md, "Start from a garment the game already wears") | Passed in game (Body Types 1 and 3) | Thighs came through the skirt in sneak walk: hide `Thighs`, add a skin piece |
| Padded jacket (shipped) | Hello Owlie | `tools/hello_owlie_md_jacket_prep.py`, `tools/hello_owlie_md_jacket.py`, `tools/create_hello_owlie_jacket_mdtest.py`, `tools/hello_owlie_md_jacket_prep_m.py` | Larian's coat pattern flattened, sewn and draped in MD; graded for Body Type 2 | Passed in game (Body Types 1 and 2) | Earlier MD drape 1.0.0.7 (`create_hello_owlie_jacket_md.py`) failed: crumpled, hole in a sleeve; generated (`create_hello_owlie_jacket.py`) and Larian-cut (`create_hello_owlie_jacket_base.py`) versions superseded |

## Skirts and dresses

| Piece | Outfit | Script(s) | Method (one line) | Result | Can vary / known traps |
| --- | --- | --- | --- | --- | --- |
| Full flared skirt, petticoat | Sock Hop | `tools/create_sock_hop_test.py`, `tools/create_sock_hop_skirt.py`, `tools/create_sock_hop_bloomers.py` | Drawn skirt simulated as game cloth with a proxy; thighs hidden and returned as a skin piece (cloth.md, "8. What lies under the cloth") | Passed in game | Settings chosen by in-game test variants (B1 shape, spring lowered) |
| Tunic dress skirt | Dragon Officer | see woven tops | Part of the cut doublet | Passed in game | |

## Trousers and shorts

| Piece | Outfit | Script(s) | Method (one line) | Result | Can vary / known traps |
| --- | --- | --- | --- | --- | --- |
| Denim shorts, lace frill | Derethee | `tools/create_dorothy_shorts.py` | Generated shell with button-fly placket | Passed in game | Fly smoothing dropped: a button crossed the front |
| Baggy cargo jeans | Y2K | `tools/create_y2k_jeans_test.py`, `tools/create_y2k_jeans.py`, `tools/create_y2k_trims.py` | Shell with cloth-dropped stacked hems; trims laid on (trousers.md) | Passed in game | Drawn from the camp shoes slot |
| Low-rise cutoffs | Mosh Pit | `tools/create_mosh_pit_cutoffs.py`, `tools/create_mosh_pit_shorts_details.py` | Shell relaxed along fixed rays, raw diagonal leg cuts; real holes and pockets as objects | Passed in game | A hem grip on the thigh was tried and dropped |
| Shorts | Hello Owlie | `tools/create_hello_owlie_shorts.py`, `tools/create_hello_owlie_shorts_details.py`, `tools/fit_hello_owlie_crotch.py` | Mosh Pit cutoffs method; crotch bridged on the tape line | Passed in game (Body Types 1 and 2) | Docstring still says "Mosh Pit" |

## Hosiery, socks and leg warmers

| Piece | Outfit | Script(s) | Method (one line) | Result | Can vary / known traps |
| --- | --- | --- | --- | --- | --- |
| Thigh-highs, lace welt | Derethee | `tools/create_dorothy_stockings.py` | Generated tubes; welt waves | Passed in game | At 16 waves a welt touched the thigh's corners (modelling.md) |
| Stockings with gold bands | Harlequin | `tools/create_harlequin_boots.py` | Part of the boots item | Passed in game | |
| Ankle socks | Sock Hop | `tools/create_sock_hop_shoes.py` | Part of the shoes item | Passed in game | |
| Scrunched leg warmers | Aerobics | `tools/create_aerobics_legwarmers.py` | Bulky scrunched knit rolls over the shoe | Passed in game | |

## Gloves and arm pieces

| Piece | Outfit | Script(s) | Method (one line) | Result | Can vary / known traps |
| --- | --- | --- | --- | --- | --- |
| Fitted glove | Mosh Pit | `tools/create_mosh_pit_glove.py` | The hand's own shape smoothed, a leather's thickness out, cut square (accessories.md, "11. Long and fingerless gloves") | Passed in game | |
| Long fingerless glove | Harlequin | `tools/create_harlequin_glove.py` | Fork of the Mosh Pit glove | Passed in game | Gathers at elbow and wrist painted |
| Wristbands | Aerobics | `tools/create_aerobics_sweatbands.py` | Bands on the crude test's line | Passed in game | |
| Wraps, bands, bracelets | Mosh Pit | `tools/create_mosh_pit_wraps.py` | Each made flat at real size, worn along a taut limb path (`tools/mp_objlib.py`) | Passed in game | |

## Shoes, boots and sandals

| Piece | Outfit | Script(s) | Method (one line) | Result | Can vary / known traps |
| --- | --- | --- | --- | --- | --- |
| Platform combat boots | Derethee | `tools/create_dorothy_boots.py` | SDF solid sampled in rings, swept sole, laces settled (footwear.md "3. Model") | Passed in game | First ankle boot read as clown shoes; lacing crossings on small bodies |
| Red patent boots | Derethee | `tools/create_dorothy_red_boots.py` | Pull-on boots, block heel | Not determined | |
| High-top sneakers | Aerobics | `tools/create_aerobics_sneakers.py` | Solid in rings, raised overlay panels, swept cupsole; source of `shoelib.py` | Passed in game | Read as boxy; slim them for a new design |
| Chunky sneakers | Y2K | `tools/create_y2k_sneakers.py` | `shoelib`, stepped overlays, drawn sole ridges | Passed in game | |
| Mary Jane heels | Sock Hop | `tools/create_sock_hop_shoes.py` | Heel over a reshaped lower leg (footwear.md "A heel under a flat game foot") | Passed in game | |
| Buckle boots | Mosh Pit | `tools/create_mosh_pit_boots.py` | Built as its own object: lugged slab sole, stacked oval rings | Passed in game | |
| Padded boots | Hello Owlie | `tools/create_hello_owlie_boots.py`, `tools/create_hello_owlie_boot_fur.py` | After the Mosh Pit boots, quilted shaft | Passed in game | Fur from Larian's Barbarian_A cards: trial, not seen in game |
| Knee boots | Dragon Officer | `tools/create_dragon_officer_boots.py` | Rigid from the knee over a reshaped lower leg, after Queen's Garments' tall boots | Passed in game (Body Types 1 and 3) | |
| Platform stiletto boots | Harlequin | `tools/create_harlequin_boots.py` | Platform stiletto, strap, buckle, inner zip | Passed in game | Instep left out on purpose |

## Headwear

| Piece | Outfit | Script(s) | Method (one line) | Result | Can vary / known traps |
| --- | --- | --- | --- | --- | --- |
| Headband | Aerobics | `tools/create_aerobics_sweatbands_test.py`, `tools/create_aerobics_sweatbands.py` | Fitted to every head that wears the HUM_F fit (31 heads) | Passed in game | Some hairstyles clip (accepted) |
| Sunglasses | Y2K | `tools/create_y2k_accessories.py` | Wire rims, two-sheet lenses (accessories.md "3. Wires, rims and lenses") | Passed in game | |

## Belts, straps and hardware

| Piece | Outfit | Script(s) | Method (one line) | Result | Can vary / known traps |
| --- | --- | --- | --- | --- | --- |
| Belt, loops, fly buttons | Derethee | `tools/create_dorothy_hardware.py` | Not determined | Passed in game | |
| Garter straps | Derethee | `tools/create_dorothy_garters.py` | Strap, slider, clip on the welt | Passed in game | |
| Vinyl belt, buckles | Aerobics | `tools/create_aerobics_belt.py` | Band 1 mm off with a 1 mm cinch; hardware 0.25 mm off | Passed in game | |
| Waist chain | Y2K | `tools/create_y2k_accessories.py` | Two-strand rope chain (accessories.md "4. Chains and ropes") | Passed in game | |
| Wide belt | Sock Hop | `tools/create_sock_hop_belt.py` | Level band 58 mm | Passed in game | |
| Garters with hearts | Hello Owlie | `tools/create_hello_owlie_garters.py`, `tools/fit_hello_owlie_garter_ends.py` | Strap drawn taut between its two rings | Passed in game | Ring ends spread on a thicker thigh after refit |
| Straps and garter harness | Harlequin | `tools/create_harlequin_straps.py` | Each strap flat at real size, worn on a taut plane-section path | Passed in game | Straps grow from the piping |
| Belt, hip strap, pauldrons | Dragon Officer | `tools/create_dragon_officer_leather.py` | Each its own object, set on the dress's taut outer surface | Passed in game | Book and satchel dropped: hands pass through |

## Jewellery and chokers

| Piece | Outfit | Script(s) | Method (one line) | Result | Can vary / known traps |
| --- | --- | --- | --- | --- | --- |
| Gold choker, pendant | Harlequin | `tools/create_harlequin_choker.py` | Fitted to the largest of the heads' necks (Sock Hop neck field) | Passed in game | Fresh eyes caught a missing hinge |

## Bows, ties, ribbons and scarves

| Piece | Outfit | Script(s) | Method (one line) | Result | Can vary / known traps |
| --- | --- | --- | --- | --- | --- |
| Thigh ribbons with bows | Derethee | `tools/create_dorothy_stocking_bows.py` | Each part laid out in bow space | Passed in game | |
| Neck scarf with knot | Sock Hop | `tools/create_sock_hop_scarf.py` | Skinned band, knot, two ends; no cloth | Passed in game | |

## Filling the table after a release

This runs every time an outfit or a new version of one goes live, without being asked (the user, 2026-12-12).
`python outfit.py pack-release` prints a notice when the build it records is not listed under "Releases covered", the
Outfit Pack's build warns, and `python outfit.py made-before` lists what is owed (exit 1 if any).

1. Read the outfit's `objects.md`, `pieces.json`, its `tools/` scripts, its memory decisions file and its
   `docs/validation.md` section yourself (no subagent: the user, 2026-12-12). Draft a row per piece that is new in this release: kind,
   script, method in one line, result as the user gave it in game, what the recipe can vary, known traps. A piece that
   was tried and replaced is listed only as a trap on the row of the piece that shipped.
2. Check the rows: every script path exists, the method matches the script's docstring, the result is the
   user's own verdict and not an offline check.
3. Add the rows, any repeated lesson as a bullet under its kind, and the build's line below. A release with no new
   pieces (a bug fix, a body type refitted from the same recipe) gets its line and a note on the affected rows only.
4. Tell the user what was added, with the release report.

## Releases covered

One line per released build whose pieces are in the table. `bg3outfits/madebefore.py` reads these lines.

- dorothy 1.0.0.31
- aerobics 1.0.0.29
- y2k 1.0.0.23
- sock-hop 1.0.0.36
- mosh-pit 1.0.0.18
- hello-owlie 1.0.0.37
- dragon-officer 1.0.0.23
- harlequin 1.0.0.60
