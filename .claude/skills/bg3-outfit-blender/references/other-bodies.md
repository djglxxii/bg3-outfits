# Adding a body: carry a finished outfit to another body

How this repo fits a finished outfit to another vanilla body, keeping its topology and UVs so one
texture set serves every body. This file is the method, for any body. The measured facts about each
body are in `docs/outfit-art-workflow.md` §1, "Bodies fitted so far". Derethee's five fits are the
worked examples, each recorded stage by stage from plan to in game:

Body numbers are the character creator's (`release.md` §2): `HUM_FS` is Body Type 3. Its plan's file name and the
`bt2` keys in the measure files keep the old number.

| Body | What made it hard | Plan |
| --- | --- | --- |
| Body Type 3 (HUM_FS) | The same size class, fuller and about 12% taller; no shoulder twist bones | `projects/dorothy/review/body-type-2-plan.md` |
| Gnome female (GNO_F) | 32% shorter, unevenly: shins half as long, feet as tall as Body Type 1's | `projects/dorothy/review/gnome-plan.md` |
| Halfling female (HFL_F) | The gnome's skeleton with more girth; only 71% of her UVs match Body Type 1's | `projects/dorothy/review/halfling-plan.md` |
| Dwarf female (DWR_F) | Her own skeleton: Body Type 1's torso length, Body Type 3's girth, legs two-thirds as long, larger feet | `projects/dorothy/review/dwarf-plan.md` |
| Half-orc female (HRC_F) | Body Type 3 reshaped by muscle (up to 19.5 mm), with vanilla shoulder collider spheres and a deeper sprint | `projects/dorothy/review/halforc-plan.md` |

| Body Type 2 (HUM_M, Hello Owlie) | Not Body Type 1's base mesh; no bust, shoulders 34% wider, feet 23% longer; one garment draped in Marvelous Designer | `projects/hello-owlie/review/body-type-m-plan.md` |

All five Derethee fits passed in game (1.1.0.3, 1.1.0.6, 1.1.0.10, 1.1.0.15 and 1.1.0.23,
`docs/validation.md`), and Hello Owlie passed on Body Type 2 (1.0.0.32). The githyanki female is next (the user,
2026-11-24). Sort each new body against the finished ones with §1's questions before anything moves.

**Each body at a glance.** The class decides the method; the traps are what is odd about that body alone. The method
below is by step and by kind of piece, because most of it holds for every body. A body's measured facts have their
own section in `docs/outfit-art-workflow.md` §1.

| Body | Class | Map from | Its own traps | Facts |
| --- | --- | --- | --- | --- |
| Body Type 3 (HUM_FS) | Body Type 1's mesh, reshaped | `body_map.py HUM_F HUM_FS` | No shoulder twist bones; the deltoid stands out of its collider sphere (§7); strong tieflings draw their own skin under the fit (§1) | "Body Type 3 (HUM_FS) against HUM_F" |
| Gnome (GNO_F) | Body Type 1's mesh on a much shorter skeleton | HUM_F, `--bone-scale` | Shins half as long but feet as tall; Body Type 1's chest collider on a body 0.68 as tall; the run bends the knee 142° | "Gnome and halfling females" |
| Halfling (HFL_F) | The gnome's skeleton, part of the base mesh (71% of the UVs) | HUM_F, `--bone-scale`, the gnome's options | More girth on the gnome's height; the `knees` mask ends 7 mm below the joint | "Gnome and halfling females" |
| Dwarf (DWR_F) | Body Type 1's mesh on her own skeleton | HUM_F, `--bone-scale` (88.7% anchored) | Body Type 3's girth on legs two-thirds as long; larger feet; the waist folds a belt | "Dwarf and half-orc females" |
| Half-orc (HRC_F) | Body Type 3's near twin | HUM_FS (99.6% anchored) | Muscle fills the fold under the bust; her own painted areola; the sprint flexes the ankle 51° | "Dwarf and half-orc females" |
| Body Type 2 (HUM_M) | Another base mesh, the same bone names | HUM_F, `--bone-scale --surface` (§2) | No pouch on the base body; long sleeves must mask `Shoulders`; no bust, so hems and patches carried from a bust need levelling; knees bend to 120–128° | "Body Type 2 (HUM_M) against HUM_F" |

**Modded bodies** (Dulcet Bodies, Nexus 6368, asked for 2026-12-05): a body mod replaces the vanilla body for every
Body Type 1 character (standalone) or only the player's Tav (its Unique Tavs version). A refit for one ships as **new
items** beside the originals, not as an override patch: under Unique Tavs a patched outfit puts the modded shape on
companions' vanilla bodies. That is how Nexus refit packs and the body's own author ship them; visible skin should
match the player's body textures. Decided (the user, 2026-12-05): a Dulcet refit, if made, is new items on Nexus only.
Evidence: the Nexus pages of 6368, 18915 and 6920, read 2026-12-05.

Contents: the principles · 1. Plan and classify the body · 2. Map the bodies · 3. A rule for each piece
· 4. The field and its corrections · 5. Check and review · 6. Skin on the new body · 7. Cloth on the new
body · 8. Export and build · 9. In game

Tools (body-independent unless named after an outfit):
- `tools/body_map.py <SOURCE> <TARGET> [--bone-scale]`: a vertex-for-vertex map between two bodies that
  share a base mesh, both extracted first (`outfit.py reference --bodies`). Any other arguments stop it
  with the usage before a file is written; `--help` prints the usage.
- `tools/refit_to_body.py`: carries an item's pieces through the map and saves a workbench for the
  target body. Its docstring explains each option.
- `tools/keep_layer_clear.py`: keeps a layer's gap over a piece rebuilt after the refit (`--under=
  --over=`), a piece's two halves apart (`--halves=`), and moves rigid riders whole (`--rigid=`).
- `tools/seat_rigid_parts.py --parts= --on= [--ride=]`: seats rigid parts again on the piece they sit on
  (§3, "Hardware").
- `tools/anim_poses.py`: poses the rig from a vanilla animation (`skinning.md`, "Test in poses").
- Per outfit: the create, skin and export scripts take `--body=<BODY>`; `fit_<outfit>_colliders.py`,
  `bake_<outfit>_thigh_tails.py` and `preview_<outfit>_cloth.py` take `body=`. Derethee adds
  `layout_dorothy_fly.py` (bands and hardware rows at one scale, and belt loops at their own width, §3),
  `raise_dorothy_neckline.py` (a carried neckline lifted over part of its width, §3),
  `clear_dorothy_lacing.py` (crowded hardware and laces, §4), and pose checks that run a body's own loops
  (`check_dorothy_outfit_poses.py anim=`, `check_dorothy_boot_poses.py anims=`).

## The principles

These held at every stage of all five fits. Read them before choosing how to move a piece.

- **Start from the nearest finished body.** Refit from the body the outfit was designed on, with the
  options of the finished fit nearest the new body: the same skeleton, the same size class, similar
  loops. Every check then compares with the source body's tested numbers. The halfling has the
  gnome's skeleton, so she was carried from Body Type 1 with the gnome's options and few tool changes
  [agreed: halfling plan §7]. Carrying her from the finished gnome fit would have added her residue to
  the gnome's. A body can take options from several fits: the dwarf took Body Type 3's for her girth, the
  gnome's and halfling's for her legs, and Body Type 1's sizes for her torso.
- **Carry a near twin from its twin.** When the new body is a fitted body reshaped (the same skeleton
  and vertex count, nearly every vertex paired, no triangle turned), carry from that body instead. The
  half-orc female carried from Body Type 3 kept every layer's gap within 0.2 mm, buttons aside, and every
  corset edge within 1.12× of Body Type 3's. Judge the carry first. Rebuild a piece by its rules only
  where the carry fails, and check the rebuild's texture stretch before using it: rebuilt, her corset's
  rows under the inner cups stretched 2.2× and lengthened the embroidery, because its rule looks for a
  fold under the breast that muscle fills on her (half-orc plan §13–§14).
- **A body isn't a scaled copy of another.** Its regions change by different amounts. The gnome is
  32% shorter, but her shins are 52% shorter and her torso 15%, while her feet keep their height and
  her bust its width. Measure each region, and look at how Larian moved its own clothes to that body
  before deciding what keeps its size.
- **Move a piece by what it is.** Fitted cloth follows the body. A piece built by rules is rebuilt by
  those rules. Things with their own size (hardware, strap widths, soles, platform heights, cords and
  lace lengths) keep it on a body of about the same size. On a much smaller body they scale together,
  one factor per piece (§3).
- **Everything follows what it sits on.** Hardware, trims and facings follow their carrier piece,
  not the body. Skinning has the same rule ("on another piece"). Give `--layers` every region that lies
  on its piece: facings, plackets, cords. On the half-orc the neckline's facing, carried by the body's
  field, drifted through its shell (8 pairs). `--layers=DOR_Corset:7+8` cleared it, moving 192 facing
  vertices 0.15 mm (median) and nothing else. `--untangle` squashed the rolled edge instead (63 vertices
  by up to 4.9 mm): keep it for folds the map makes in a single layer (half-orc plan §14).
- **Measure against the source body, not against zero.** Each gap, crossing count and weight zone
  is compared with the same place on the source body. The target body's own folds and stretch are
  its residue, and they get named, not fixed.
- **Count crossings after every geometric step**, per piece and between the pieces of an item, and
  on every triangulation of each face. Clearance and stretch checks don't see folds. Clear the rest
  crossings before the next stage (§5).
- **Smoothing has biases.** A smoothed field undershoots bulges, and smoothing along each piece
  separately moves stacked layers by different amounts. Correct the first; avoid the second.
- **Leave the released bodies alone.** A rule added for a new body is off for the bodies already
  released, or does nothing where it never applies, and their weights and meshes rerun byte for byte.
  Prove it each time (the gnome's drape blend: Body Types 1 and 3 unchanged over 30 pieces, 0.000000).

## 1. Plan and classify the body

Agree on these with the user, as for a new outfit (SKILL.md, stage 1):
- **Who wears the new body's mesh.** Read the equipment races and the parent's race map
  (`docs/windows-workflow.md`, "Race map"). A body reached through `DefaultParent` isn't always that
  body: until she had her own mesh, a female half-orc wore the Human Strong Female fit and clipped
  badly, because her own body differs (Derethee 1.1.0.3, `docs/validation.md`). Subraces may share one
  equipment race: forest, deep and rock gnomes wear one fit, and lightfoot and strongheart halflings
  another. List the characters the user will test with.
  An origin with her own body material (Shadowheart, Karlach) still shows a tone step at a skin piece's edge
  (`modelling.md`, "Skin pieces").
  A race that reaches a fit through `DefaultParent` wears its meshes but not its skin. An item with bare-skin pieces
  (`skin_suffix`) then needs a visual for each skin material that reaches it: tieflings drew the Sock Hop legs on the
  human body's skin until the builder gave them a twin (`SKIN_TWINS`; Sock Hop 1.0.0.34 in game; `docs/windows-workflow.md`,
  `skin_suffix`). For a new body, check that `SKIN_MATERIALS` (`bg3outfits/material.py`) lists it. Measure that body
  under each piece first. The tiefling's legs lie within 1–5 mm of HUM_F's with the same hide regions [measured], so
  the pieces stay as they are; her toes run up to 22.6 mm longer [measured], so a piece over a bare foot would need
  recutting from her own body, as the Queen set's open heels are [doc].
  - **A twin's edges don't meet the piece: tuck a lip under the next region.** A leg piece cut from Body Type 1 meets
    its thigh exactly; Tiefling Female's knee edge is 0.2-1.3 mm off it, so the piece's rim stood proud and the user
    saw "a very thin line/gap" at the knee. `meshlib.skin_lip` adds the next region's own first ring of triangles
    beyond the edge, tucked 1.5 mm in [mine], each vertex on its body vertex's weights, UVs and normal; it stayed
    0.8-1.5 mm under the thigh over 272 frames of the game's loops and passed in game (Pop Princess 1.0.0.15,
    `tools/pop_princess_knee_lip.py`). A lip with rows placed between the body's vertices surfaced through the thigh in
    the walk: anything that must stay under a surface is built from that surface's own vertices (SKILL.md, Lessons).
  - **Body Type 3's skin materials** (from the FemaleStrong body banks): HUM_FS 9106a412, TIF_FS 6d46fd76, and
    `SKIN_TWINS["TIF_FS"]` points at Tiefling Female Strong a5789cd3, which Karlach reaches through `DefaultParent`.
    Elves and half-elves have their own FS skin (ELF_FS a4aca4bd) but stay on HUM_FS, as on Body Type 1 (Dragon
    Officer 1.0.0.18, passed on Karlach, a Body Type 3 human, a half-elf and an elf).
- **Which items she keeps unfitted.** A body whose feet match a fitted body's can keep that body's boots
  through `DefaultParent`, but her animations are her own. The half-orc's feet match Body Type 3's
  within 0.9 mm, yet her sprint flexes the ankle up 51° (Body Type 3's: 16°). There the red boots fold
  9.8 mm into the stocking in 10 of 37 frames, and the lace-up's lacing crumples. Her walk and run are
  clean. Run the unfitted item's pose check on her body with her own loops, then let the user decide
  (they kept Body Type 3's boots on her; half-orc plan §11).
- **The design calls.** On a body of another size, ask how hardware and ribbons scale before the
  first piece moves. For the gnome the options were: keep the source sizes; scale each part evenly by
  how much the body shrinks around it, shape kept; or squash with the body, as Larian's gnome camp
  clothes do. The user chose the second, then one scale per piece (gnome plan §7, §9).
- **The route.** Refit (one topology, one texture set) or rebuild per body (new UVs and textures).
  A refit changes texel density: Body Type 3's dropped 11–14% on every piece, still above the 1,300
  floor. On a smaller body it rises.

**Classify the body.** Answer these before planning the stages. Each answer picks a tool option or
names a stage's risk. Record the measurements in `docs/outfit-art-workflow.md` §1, so the next body
can be compared with every finished one.

| Question | Measure | Decides | So far |
| --- | --- | --- | --- |
| Is it the source's base mesh? | welded vertices, triangles, hide codes, shared UV positions | whether `body_map.py` pairs it (§2) | Body Type 3 and the gnome: Body Type 1's counts. The halfling: 31 more vertices and 71% of the UVs, still 93.5% anchored |
| Does it share a finished body's skeleton? | every joint against each fitted body's | whose options to start from | the halfling's joints lie within 0.24 mm of the gnome's |
| How does each region's length change? | joint heights; thigh, shin, torso, arm and foot | `--bone-scale` (§2); hardware and sole scale, bands and crowding (§3) | gnome: shin −52%, thigh −40%, torso −15%, foot height the same |
| How does its girth change? | hips, waist, thighs and the gap between them, the bust point and depth | the halves (§4), the cups' form check (§5), drapes between pieces (§6) | halfling: hips 383 mm (Body Type 1: 373) on the gnome's height; thighs 48 mm apart (62) |
| Where do its hide regions end? | each code's boundary against its joint | hem cover (§3), skin through legwear (§6) | the `knees` mask ends 21, 36, 24 and 7 mm below the knee joint (Body Types 1 and 3, gnome, halfling) |
| How far do its own loops bend? | knee, ankle and thigh swing in walk, run and sprint; the idle's arm angle | the poses to test and the tunings to start from (§6, §7) | knee in the run: 101°, 95°, 142°, 138° |
| What is its vanilla collider set? | each sphere by bone, arms included, and each cloth part's clearance to it at rest | whether cloth tails stay cloth (§7) | the gnome's chest sphere is Body Type 1's 0.15 m on a body 0.68 as tall; the half-orc's is the first set with shoulder spheres (0.117 m) |
| What does its skin paint? | the body's MSK and CLEA masks against the source body's | necklines and cover (§3, "Cover and symmetry") | the half-orc's areola is a disc about 40 mm across; Body Type 3's mask has none |
| What did Larian change on its own clothes? | vanilla camp clothes and boots on both bodies, matched by UV | what keeps its size (§3) | gnome boots about 0.6 as tall, soles included; torso bands 0.9–1.1; small leg details 0.5–0.75 |

**A race that wears a body's mesh may draw its own skin under it.** Before fitting a body, list every race that wears
its mesh and extract each one's own body; measure each piece's gap over all of them, not only the body in the
workbench. Strong tieflings wear the HUM_FS meshes but draw `TIF_FS_NKD_Body_A`: a ridge up the lower spine up to 17 mm
outside the human back and 35 mm at the tail's root, and different hands [measured]. A crop top fitted to HUM_FS alone
sat 8.9 mm inside the ridge ("her back is clipping a bit through the vest"). A piece inside a second body at rest is a
fault to fix before the test, even by under 1 mm: pieces left alone showed in game ("as if they are a bit too small").
This holds for any piece over unmasked skin, not only skin pieces.

The same holds on Body Type 1: tieflings wear HUM_F's meshes but draw `TIF_F_NKD_Body_A`, with a ridge up the lower
spine (19 mm outside the human back above the tail's hole, 9 mm at z 1.21), a flare round the tail's root and small
bony points (3-4 mm) [measured]. They have no loops of their own and move with `HUM_F_Rig`'s. A low-backed bodysuit
sat up to 8.4 mm inside her in every loop frame; in game the centre-back binding looked broken with pale points beside
it (Harlequin 1.0.0.54). Measure every low-backed or backless top over her body at stage 3.
- **Fix it with her own fit, not a looser human one.** The builder's skin-twin mesh (`art/mesh/TIF_F.glb`) carries the
  HUM_F mesh, distance versions included, moved by one smooth push field (each vertex keeps its HUM_F gap over her
  body, 4 mm at most, sigma 20 mm), normals and tangents turned with their faces; UVs, weights and triangles untouched,
  so the human bodies keep theirs byte for byte (`tools/fit_harlequin_motley_tiefling.py`). Easing the HUM_F fit
  instead would have left the human back standing 9-13 mm off. Larian ships 42 `TIF_F_` clothing models of its own.
- **Leave free only what the tail's core covers.** Freeing every vertex near the tail hole's rim left a chevron of the
  root's flare inside the cloth; freeing only cloth more than 8 mm inside the tail at rest (`TIF_F_Tail_A`) cleared it,
  so a swaying tail cannot show it. Result: back crossings 0 in all 40 loop frames, was 8.4 mm in all; the fix has
  no recorded in-game verdict yet (`projects/harlequin-motley/review/tiefling-poses.json`; handbook 2026-12-11, "A tiefling's back ridge").

## 2. Map the bodies

Two bodies that share a base mesh can be paired vertex for vertex. HUM_F and HUM_FS do: the same
vertex and triangle counts and the same 12 hide codes, but a different vertex order and about 2,100
quads split along the other diagonal. HUM_M and HUM_MS share 95% of their UV positions, so they
probably map too. HUM_F and HUM_M share about a third and take another method ("A body that is not the
source's base mesh", below). A body
with only part of the base mesh can still map: the halfling's feet have 742 vertices whose UVs
neither Body Type 1 nor the gnome has, and the map filled them instead of anchoring them.

Connectivity alone can't pair them: growing across shared edges paired 40% with 4,400 conflicts.
`tools/body_map.py HUM_F HUM_FS` seeds with UV-unique vertices checked against a skeleton warp,
grows best first, anchors only pairs whose neighbours land within the partner's two-ring, and fills
the rest harmonically onto the target surface.

**Bones of other lengths need `--bone-scale`.** The skeleton warp moves each vertex rigidly with its
bone, which can't shorten a shin to half. The first gnome map anchored 81.6%, turned 446 triangles
over, and put Body Type 1's shin and ankle on her sole. With `--bone-scale` each bone's move also
stretches along its segment, so its child joint lands on the other body's (gnome plan §8). It is off
by default, so the released Body Type 3 map reproduces.

Gate: report the share paired and anchored, the triangles turned over, and how far the mapped faces
lie from the target surface. The gnome's gate: at least 90% anchored, a handful turned, 99% of faces
within about 1.5 mm [mine, from Body Type 3's numbers].

| Map | Anchored | Turned over | Faces within 1.3 mm |
| --- | --- | --- | --- |
| HUM_F → HUM_FS | 92% | 1 | 99% |
| HUM_F → GNO_F, `--bone-scale` | 93.0% | 24 | 99.76% |
| HUM_F → HFL_F, `--bone-scale` | 93.5% | 6 | 99.79% |
| HUM_F → DWR_F, `--bone-scale` | 88.7% | 16 | 98.55% (off the feet 98.99%) |
| HUM_FS → HRC_F | 99.6% | 0 | — |

**Score a map along the bones as well as on the surface.** A chained map (Body Type 1 to the gnome to
the dwarf) fitted the dwarf's surface better than the direct one (99.25% of faces within 1.3 mm), but
it turned 4 triangles on her breasts and moved shin vertices nearly twice as far along the bone (a
median 3.7% of the shin's length, against 2.1%). No UV pins the legs, so surface scores can't see that.
Measure each vertex's place along and around its bone, and look at where the turned triangles are. Score
the surface fit off the feet when boots take the foot rule: the direct map's worst faces (6.7 mm) were
all on the feet. The direct map was accepted under the 90% bar for those reasons (dwarf plan §5, §11).

**A body that is not the source's base mesh maps by warp and settle.** Body Type 2 has 11,108 welded vertices and
27,934 triangles against Body Type 1's 9,562 and 24,100, and only 29% of Body Type 1's UV positions recur on it
[measured], so nothing pairs vertex for vertex. The bone names are the same. `body_map.py --bone-scale --surface`
warps by the skeleton, then runs rounds of closest-point projection onto the target, smoothing the displacement over
the source mesh before each move. Hold the projection to hide regions only where their borders agree on the two
bodies: held each to its own region, Body Type 1's neckline band squeezed to 0.08 of its width and the waist sheared
under the waistband. With torso, neckline and legs joined, the map lies a median 0.59 mm off the target, with 3
turned triangles, all above the soles. The output feeds `refit_to_body.py` unchanged
(`projects/hello-owlie/review/body-type-m-plan.md` §9).

The turned triangles so far lie on fingertips, under the toes (the boots take the foot rule there),
and as slivers at the front of the crotch. Check the crotch seam when the lower clothes are carried
(§4, "Untangle the crotch").

## 3. A rule for each piece

| Piece | Rule | Option |
| --- | --- | --- |
| Fitted cloth on the skin | Carried through the map, then one field smoothed in space across the whole item (§4) | `--spatial=<collection>:<sigma>`, `--body-clear` |
| A piece laid out by design rules (a corset's cup seams, panel lines, neckline) | Rebuilt on the new body by its own rules, with the mesh kept | the create script's `--body= --keep-mesh` |
| A layer lying on its own piece (placket, cords, facings) | Rides the rest of its piece | `--layers=<piece>:<regions>` |
| A piece on another piece (facings, laces, eyelets on facings) | Carried by its carrier's motion. Sewn to two pieces, by both, blended by distance | `--carriers=<child>:<carrier>[+<carrier>]` |
| Hardware (buttons, studs, clips, eyelets, bow knots) | Rigid islands, shape kept. Islands that touch move as one solid. Size kept on a body of about the same size; one scale per piece on a smaller one | `--rigid=<collection>[:<regions>]`, `--rigid-scale=piece` |
| Straps and ribbons threaded through hardware | Width kept, or one width ratio along the ribbon on a smaller body; length follows the body | `--ribbons=<piece>[:<regions>]` |
| Sewn strips on a band (belt loops) | Their own width, set back about their centre along the waist; height and gap as carried | `layout_dorothy_fly.py --loop-widths` |
| Bands under hardware (waistband, fly) | Laid out at the hardware's scale; the rows below take the difference | `layout_dorothy_fly.py --scale= [--buckle-to-belt]` |
| Footwear | The foot rule. On a much shorter body, Larian's heights, then the upper pushed off the foot. On a larger foot and a shorter leg, one height map for the shaft and only the sole scaled | `--foot=<collection>:<sole>`, `--foot-height=`, `--foot-clear=`, `--foot-blend=`, `--shaft-heights=` |

**Rebuilding a designed piece.** Carried, a piece laid out by rules is bent by the body's
reshaping. Larian's Body Type 3 moves the inner breast outward: a line 60 mm out on Body Type 1 lands
101 mm out. Carried, the corset's cup seam bent into an arch and the cleavage panel lay over the
breast. Rebuild it instead:
- heights through a height map read off the body map down the midline
- widths as fractions of the new body's own section
- the garment's own sizes kept (piping, cord and lace lengths)
- the mesh kept identical (`--keep-mesh`), so the textures still fit

First prove the source piece still rebuilds exactly from its script (Dorothy's corset: 0.0000 mm).
After the rebuild, push the layers above clear of it with `keep_layer_clear.py --under= --over=`.

Key each rule to the new body's own landmark, and measure its margin. A neckline whose heights are
mapped down the front midline lands where the sternum is, but the breast's height against the
sternum differs by body. The gnome's neckline came out 25 mm above her nipple (Body Type 1: 14.9);
the halfling's only 6 mm, under the 8 mm cover test. Keyed to her own nipple
(`create_dorothy_corset.py --neck-by-breast`), 13.9 mm (halfling plan §12).

**Hardware.** Lift it off what's under it *after* the rigid fit, each part as a solid; lifted
before, a garter clip went back into the stocking. Lift along the normal of the nearest surface
under the part, turned to the part's side. The mean of a closed part's own normals is close to
zero, so it is noise: a clip plate went 1 mm into its own button. Take floors only from vertices
above that surface: a vertex beside a strap's edge reads as "under" it. Islands closer than 0.6 mm
[mine] share one rotation but keep their own centre. Fitted as one solid, a top eyelet and hook
0.43 mm apart touched in ankle bends; fitted separately, they touched at rest.

- **After every carry, seat each rigid part on its piece, near twins included.** A rigid part moves by
  its vertices' average and the shell under it by the body's field, so the two drift. Even on the
  half-orc, whose other layers kept their gaps, the buttons sank 0.12 mm into the shorts (12 pairs).
  `seat_rigid_parts.py` sets the source body's part on the same point of the same triangle, turned with
  that surface, and lifts it only until no face crosses. `keep_layer_clear.py --rigid` then tops up the
  closest gap. On the dwarf's studs the push alone left 4 pairs, because a stud sat tilted to the
  refitted vest; seating them first cleared all 50 (dwarf plan §14, half-orc plan §13).
- **A ribbon that wraps a part rides along with it.** The dwarf's garter clip plates sank 1.3 mm into the
  stocking's welt (24 pairs), and the strap folded over each plate crossed it (32). Pushing the plates
  out drove them into the strap (75). Seated with `--ride=<ribbon>:d0,d1`, the ribbon's vertices near the
  part move with it and fade out over a few centimetres: every crossing went to 0. Signed distances lie
  near a surface's edge (the clip's bar, standing above the welt, read as several mm under it), so lift
  by real face crossings. Dead ends: seating on the strap alone, or on the stocking without the strap;
  one anchor from a signed gap at the welt's edge; a best-fit rotation of the part (dwarf plan §13).
- **Hardware made of several objects is seated as one solid.** A ring through a riveted keeper with a vial on the ring
  crossed itself after the rigid carry (68 + 34 + 30 pairs). `tools/seat_hardware_clusters.py` seats each cluster as one
  solid on its strap's triangle and lifts it clear: all 0. Studs over two straps need both as carriers
  (`DO_Belt+DO_HipStrap`): carried by the belt alone, one went 6 mm through the hip strap (Dragon Officer 1.0.0.18).
- **Cut skin pieces again from the new body; don't carry them.** A carried leg piece left a crack behind the knee.
  `tools/skin_pieces_on_body.py` cuts them from the new body and keeps the source's reshaping through the body map: the
  joins come out exact and the weights are the body's own.
- **Re-check each trim's size after the carry.** A strip sewn at its own width keeps it, like a button. On
  the dwarf's wider waist (281 mm; Body Type 1's 208) the belt loops came out 12.0–15.5 mm across against
  9.2–12.1. Set back to their own width they cleared, at ×0.96–0.97 of the area, while the belt itself
  grows with the girth. On the half-orc one loop came out 1.4 mm narrower and was left (dwarf plan §13,
  half-orc plan §13).
- **On a smaller body, scale hardware by one factor per piece.** Scaled by the shrink of the body
  under each part, the gnome's eyelets came out ×0.73–1.24 and her buttons ×0.76–1.03, and a buckle's
  frame (×0.94) and prong (×1.07) crossed in 44 face pairs. Parts built alike stay alike: each piece
  takes the median of its parts' scales (`--rigid-scale=piece`: eyelets ×0.93, buttons ×0.85, studs
  ×0.89, garter clips ×0.81). A ribbon takes one width ratio along its length (garters ×0.78)
  (gnome plan §9).
- **Hardware that threads a ribbon takes the ribbon's scale.** A buckle threads a belt, and the
  refit keeps the belt's width, so a wider body makes the belt longer, not taller. Scaled by the
  body's stretch, the halfling's buckle came out ×1.127, sank into the belt and stood a third larger
  than her ×0.86 buttons; the gnome's ×1.004 only hid it. Set the source's buckle on the belt in the
  belt's own frame, scaled by the belt's height ratio (`layout_dorothy_fly.py --buckle-to-belt`:
  ×0.965, the source's 0.29 mm gap, no crossings; halfling plan §11).

**Straps.** `--ribbons` finds the edges across a strap from its quad grid: walk across a quad's
opposite edges again and again, and the pair whose walk is longer in metres lies across. Those
edges keep their source length; every other edge keeps the field's vector, by least squares. Weld
coincident vertices for the solve: end caps built as their own island share positions with the
strap end but not vertices, and narrowing the strap left them behind (garters 40 crossing pairs).

**Footwear.** The body's field can't carry a sole: carried, both of Derethee's soles ended 7 mm
below the ground and grew 30% longer. The foot rule:
- lengths and widths from one 2×3 affine fit of the map's foot pairs, the right foot mirrored onto
  the left so the pair stays mirror images, dropping pairs over 3× the median residual
- everything at or below the sole's rim keeps its height, so the outsole stays flat and the
  platform keeps its height
- above the rim, height over the rim grows by the feet's own height ratio
- a smoothstep by height (0.10 to 0.17 m on Body Type 3 [mine]) hands over to the body's field for the
  shaft

On a much shorter body:
- **Follow Larian's heights, soles included.** Larian's gnome boots are about 0.6 as tall: ×0.5–0.8
  within 40 mm of the ground, ×0.55–0.75 up the shaft. Their shaft tops keep their share of the shin,
  and the feet get about 12% shorter (six vanilla boots matched by UV, gnome plan §9). Kept at 66 mm,
  Derethee's platform turned the lace-up into a clog and squeezed its lacing from 90 to 29 mm.
  `--foot-height=0.6` applies Larian's ratio, with the handover higher up (0.16–0.26 m on the gnome).
- **Then push the upper off a foot that didn't shrink.** The gnome's foot is as tall as Body Type 1's,
  so ×0.6 heights pressed the instep and heel counter into it (102 vertices, up to 5.4 mm inside her
  leg). `--foot-clear=<boots>:<stockings>` pushes each upper out until it keeps its source gaps over
  the body and over the stockings, smoothed on the body and held at the sole's rim. The facings,
  laces and eyelets ride on the pushed upper. Two dead ends: an open layer (a stocking that ends at
  the ankle) reads as 30–40 mm deep below its edge, so count its gap only where a point lies over one
  of its faces; and carrying the lacing on the unpushed upper, then pushing it the same way, left 386
  and 310 lacing crossings at rest, against 107 and 100.

On a foot as tall or taller over a shorter leg (the dwarf: foot ×1.11, shin ×0.62):
- **A boot is stiff: give its shaft one smooth height map.** Her body maps 0.10–0.12 m into 6 mm at the
  ankle. Her own map crushed the lacing (728 pairs), and so did the field off the body (268), because
  the lacing bridges the ankle's crease 20–30 mm out. `--shaft-heights=leg:0.05`, the body's own heights
  smoothed over 50 mm, squeezes the shaft evenly: 32, 22 and 10 pairs smoothed over 20, 30 and 50 mm.
- **Hand over where the foot's fit and the leg's field agree in height.** Elsewhere the smoothstep
  between them squeezes or folds the boot, and the lacing shows it first (1,238 pairs at Body Type 1's
  heights). `refit_to_body.py` prints the band's height gap and warns when an edge turns over. On her,
  the foot's top: `--foot-blend=0.06,0.11`.
- **Scale only the sole and heel** (`--foot-height=k:sole`); the upper comes down with them over the 5 cm
  above the rim, so it stretches and never folds. Every height at ×0.72 sank the instep 29 mm into her
  foot, and the push out spread the lacing from 23 to 58 mm and grew the eyelets ×1.11. Dead ends: wider
  bands (0.09–0.24 m); scaling under the rim only and blending above it (10–133 edges turned over).
- The user chose the sole at ×0.72, Larian's boot height on her, over Body Type 1's heights (dwarf plan
  §4, §12).

Gate for footwear: lowest point at z 0, the same contact points as the source, the same platform and
heel heights (or Larian's ratio of them), and no boot point inside the visible leg.

On a larger foot over a leg of the same length (Body Type 2: foot 23% longer, knee at the same height):
- **A stiff boot moves as one larger size.** Take the foot's straight-line fit across (x, y) all the way up the boot
  (`--foot-blend` above the boot's top), with heights handing over from the foot's growth to the leg's own smoothed
  map (`--foot-shaft=0.10,0.17 --shaft-heights=leg:0.05`). Every piece is then a function of one transform, so
  nothing crosses: Hello Owlie's boots, 0 pairs. Carrying the fur and cord on the upper instead crossed (464 pairs),
  and letting the shaft out round the leg crossed the fur roll (65–86). Where the shin is the same length the shaft
  keeps its height on the leg (`projects/hello-owlie-boots/review/audit.md`, "Body Type 2").

**Bands, rows and crowding.** Where a body's regions shrink by different amounts, pieces that keep
their size crowd the ones that don't.
- **Bands keep their size; the rows beside them give it back.** Larian's gnome clothes keep torso
  bands, collars and cuffs at 0.9–1.1 of human size. The gnome map shrank Derethee's waistband to
  26.8 mm (Body Type 1: 44) under a belt and buckle that kept their height, so its button no longer
  fitted. Laid out again at the hardware's scale (×0.852: 37.6 mm), with the rows below taking the
  difference, everything fitted (`layout_dorothy_fly.py --scale=`; gnome plan §10). To find each
  column, walk the quad grid: the next vertex down is the neighbour that shares no face with the last
  edge. An angle-based walk missed 66 seat vertices.
- **Measure the room between stacked pieces, not only each piece's gap to the body.** The gnome's
  front from the navel up is ×0.55–0.59 of Body Type 1's, but the belt (×0.96) and the waistband kept
  their size. The space from the corset's hem to the belt at the side went from 55 to 23 mm, and the
  side lace came to drape over the belt (gnome plan §11). Its skin then needs the drape rule (§6).
- **Compare neighbours' scales in each direction.** The halfling's lacing came out 0.57 of Body Type
  1's height while her hooks scaled 0.90, so the bow loops and lace ends sat down on the top hooks:
  350 hook-against-lace pairs at rest, against the gnome's 100 (halfling plan §15). Expect the top
  hooks, under the bow, to crowd first, and clear them as in §4.
- **A strip between two rows must clear what tops out between them: solve bottom-up.** The corset's
  lace places each row clear of the shorts and belt at the row's own height. On the gnome the belt's
  top edge fell between the last two rows, and the straight strip between them crossed it (122 face
  pairs). Moving each upper row only as far as the strip, at its troughs, needs to pass the edge gave
  rows 2.6–12.5 mm over the belt and no crossings. Dead end: pushing the upper row out as far as the
  belt reaches anywhere down to the next row put it 14–18 mm off the skin (Body Type 1: 2.5–8; gnome
  plan §11).
- **Hardware sits on its baked shadow.** The texture keeps the source's layout. The gnome map
  stretches her front unevenly (×0.55 mid-front, about 1.0 at the bottom), so evenly spaced fly
  buttons sat 3–15 mm off their shadows, and a dark blob showed between two. Lay the rows under the
  hardware at one scale, blended into the map's scale beyond the last part, and put each part on its
  texture anchor (gnome plan §10). Check hardware against its UV spots, not only its spacing.

**Cover and symmetry on the new body.**
- **A hem over a masked region: test the gap itself, on the new body's own boundary.** Each body's
  mask boundary is authored on its own, so a carried hem doesn't keep its cover. The gnome's shins
  mask ends 10–16 mm above the ankle at the front, and the stocking hem covered it by 1.0 mm at rest
  (Body Type 1: 8.0). Measure the holes: masked triangles whose normal ray meets neither the garment
  nor visible skin, sampled inside each triangle, not only at centroids (`shin_holes_mm2`). On her,
  holes up to 20 mm² in 6 of 135 frames, all hidden by the flexed foot in renders. A 9 mm lowering
  cleared half and stretched the knit by 27%, so it was parked (gnome plan §10).
- **A neckline covers what the skin paints, not only the nipple's shape.** The half-orc's corset cleared
  her nipple by 15–33 mm in every pose, yet in game (1.1.0.21) a little of each areola showed at the
  outer cups. Her mask (`HRC_F_NKD_Body_A_MSK`, blue channel) paints a disc about 40 mm across that Body
  Type 2's lacks. Its top rose 11 mm over the cup edge from the front and up to 24 mm from above and the
  side. Compare the new body's MSK and CLEA with the source body's before carrying a neckline. Sample the
  painted blob on the body by UV, pose it, and cast rays toward the camera from the front, above and the
  sides. Report how far the edge must rise at a third, a half and three quarters of the blob's peak. Then
  raise only the part that needs it: `raise_dorothy_neckline.py` lifted the outer cups 12 mm with smooth
  fades, keeping the skin distance, the layers and the cord gaps. The lift passed in game (1.1.0.23,
  half-orc plan §19).
- **A mirrored part on a body that isn't symmetric: test its mirror image too.** Derethee's cup cords
  are laid on the left and mirrored, but the shell's right half is laid on the body's own right side.
  On the gnome the mirrored right cord cut a cup face (4 pairs; none on Body Types 1 and 3). The
  cord's lift test now checks its mirror image against the shell and lifts both where either cuts
  (`create_dorothy_corset.py`, `lay_cord`).

**Carrying an outfit built as objects** (tubes, wound strips, rings) through the body map worked in 26 s on Mosh Pit;
four cases needed their own rule (`tools/refit_mosh_pit.py`, `projects/mosh-pit/review/refit-fs.json`; passed in game on
Body Type 3):
- A ring round a limb can't stay rigid on a thicker limb (bangles 1,307 vertices inside the wrist): it follows the limb
  as cloth. Hardware keeps its size only where nothing has to pass through it.
- Loose cards between two layers ride both (`--carriers=<cards>:<layer>+<layer>`); as rigid parts they merged into one
  solid and went inside the body.
- A strap threaded through its buckle is seated again after the refit (`tools/seat_rigid_parts.py --parts= --on= --ride=`):
  226 crossing pairs to 0.
- Per-body reports need the body in their names: the export and LOD scripts write `export-check.json` and `lods.json`
  whatever the body, so a second body overwrites the first's.

**Pieces that keep a size the body no longer has** (from Body Type 2, a body of another shape and not only another
size):
- **Hardware threaded on a strap rides the strap,** not the body's field: `--carriers=metal:strap` with `--rigid`.
  On the body's field a hanger end's metal crossed its strap in 320 faces; carried, 0.
- **An elastic band on a thicker limb grows, and its looped ends spread off the rigid ring they are sewn round**
  (a thigh band 22 mm wider, its ends 3 mm apart, 206 faces through the O-ring). Move the ring end as a hinge: ring,
  strap's turn and charm as one solid, fitted to the cloth round the ring (Kabsch); each loop and its rivet turned
  about its own wire's axis to meet the carried band, then blended back; keepers on the strap take the strap's
  best-fit motion; the whole end lifted along the ring's normal until nothing crosses the body (2 mm). A rigid end
  with no hinge sank the band's corners 1 mm into the rounder thigh. Find the ring as its own island: a region that
  also holds the rivets gave sideways axes (`tools/fit_hello_owlie_garter_ends.py`).
- **A sewn-on patch is carried as cloth, then given its size back.** Held rigid over a bust that is no longer there
  it cut into the flatter chest (385 faces); carried, it grew with the knit (66.5 × 91 to 72.9 × 104.5 mm). Carry it,
  scale it back in the chest's plane about its centre, then move it along the chest's normal by the knit's height
  change under it, found by a ray onto the outer layer. Putting each vertex back at its own nearest-point gap crossed
  the knit (332 faces): the nearest point jumps between the knit's two layers (`tools/fit_hello_owlie_top_m.py`).
- **A hem carried from a bust to a flat chest keeps the bust's curve** (16 mm higher at the front). Level it by the
  hem's foot, each 5° column's lowest point, with the shift smoothed round the body over 30° and faded out above the
  band. Read from each column's median height the shift jumped 5 mm between neighbours and the fold went ragged.
  Correct the gap afterwards as a smoothed field, never point by point: neighbours under the ribs share a nearest
  point. A cropped hem stays at the same place on the body, measured from the navel, which is the front centre
  profile's one local minimum (HUM_F 1.176 m, HUM_M 1.219).
- **A patch painted over a printed shape grows with the garment** (113 to 142.5 mm), or the shape shows round it.

**A garment draped in Marvelous Designer moves by grading its pattern, not by refitting its mesh.** Carry each placed
pattern piece through the body map. Its grade is the area-weighted stretch of that carry along the pattern's width
and length (each triangle's Jacobian against the pattern's u and v). MD simulates the piece at that size (shrinkage ×
grade) and drapes it again on the new body as the avatar. Rib pieces keep their depth; only their length round
grows. Hello Owlie's jacket on Body Type 2: back 1.28 × 1.18, fronts 1.12 × 1.09, ribs 1.16–1.20 round, and it read
as the same jacket at once (`tools/hello_owlie_md_jacket_prep_m.py`).
- **Its maps survive if the UVs come through the pattern.** Each face's place on its own MD piece (MD's per-vertex
  pattern coordinates), scaled back to the original piece's size by a similarity, takes the UV of the original face at
  that place. Self-sewn seams (a sleeve's underarm) need the face's centre as a reference, or the nearest pattern
  point jumps sides (401 flipped triangles). Rims take an affine along the edge. Knife the new mesh along the
  original's texture slits, or faces span two islands and show as white flecks
  (`tools/hello_owlie_jacket_uv_transfer.py`). The export's checks on such UVs: §8.
- **After the new drape, lift it out of the hollows a muscled body has** (`modelling.md`, "Bridging hollows on a
  finished shell").

## 4. The field and its corrections

**Smooth the displacement in space, across every piece of the item at once.** Each vertex takes the
Gaussian mean of the displacements within 3σ; rigid pieces read the field without adding to it.
Where the body's closest point jumps (the crotch, under the bust), a shell and its facing 1.5 mm
inside can't both keep an exact offset, so exact per-vertex offsets fold layers through each other.
So did Blender's Surface Deform (137 pairs on the shorts). At σ 8 mm [mine] Derethee's self-crossings
fell from 119 / 203 / 138 / 25 / 14 (shorts, corset, vest, frill, belt) to 8 / 14 / 4 / 0 / 0, and
clearance moved 1–2 mm at most. 6 mm left the corset at 40; 10 mm moved the frill 2 mm.

**Keep mirrored halves mirrored.** Make the field mirror-symmetric (average each point with its
mirror point's value, mirrored). Otherwise seam vertices drift off x = 0, the checker joins the
halves into one UV island and reports thousands of folded triangles (8,024 on Derethee). Weld within
1 µm, not 0.1 µm: the belt's halves meet at copies 0.26 µm apart. Vertices on the mirror plane keep
x = 0 through every later step: one 0.02 mm off it gave the gnome 184 "folded" UV triangles.

**Push back out where smoothing pulled in.** A mean undershoots a peak. On Body Type 3's trapezius,
deltoid and breast side, the cups, vest shoulder and shoulder tails came to 1 mm off the skin, where
Body Type 1 has 5, and that is where the shoulder moves most. The fix (`--body-clear`): every cloth
vertex that lost gap against its own source gap marks the deficit along the body normal; average
those vectors on the target body's vertices; move every point of every piece by the value at its
own nearest body point, over a few passes, outward only. Layers over one spot then move together.
Two dead ends: pushing each point along its own nearest normal (the normals part in the crotch, and
the shorts folded, 92 pairs), and a mean taken at each point itself (close layers drifted apart).

**Untangle the crotch.** The clearance push can fold the crotch into slivers (the gnome's shorts, 12
new pairs). `--untangle=<piece>` moves the vertices of newly crossing faces, and their neighbours, to
their neighbours' centroid until nothing crosses (2 rounds on the gnome; gnome plan §10).

**Keep each half on its side at the spine.** In the spine's groove the body normals point across the
centre line, so the push carries each half over (the gnome's belt, 24 pairs, 0.02 mm). The refit
puts back any vertex beside the centre line that changed sides (`keep_sides`).

**A piece sewn to two others takes both as carriers,** blended softly by distance (1 mm,
`CARRY_BLEND`). With one carrier, the gnome's belt loops crossed the other piece (34 pairs); a hard
switch between the two folded the loops (17–19).

**Put back the smallest gaps.** Each piece keeps at least its smallest source gap off the body, and
each rigid part over its piece (1 mm at most [mine]). Smoothing had brought a stocking to 0.08 mm
off the ankle (0.72 on the source). A part threaded through or wrapped by a piece takes no floor
from it: measured against the strap folded over its bar, a garter clip asked for 7.6 mm. Where a part
can't move out, press the cloth in under it, as cloth gives under a clip.

**Test clearance in every direction.** A trim that hangs over another piece (the corset's lace over
the belt) keeps its gap by rays cast out from the torso axis at each row's height. Where a row lands
level with the lower piece's top edge, the ray grazes over it: on the halfling a face cut the belt's
rim (9 pairs) and a vertex rested 0.1 mm on top of it. Check crossings and the nearest distance to
surfaces facing up as well, and push out until both clear (6 rounds of 0.5 mm; halfling plan §12).

**Lift a layer off another with a taper in space**, about 8 mm [mine]. Lifting only the crossing
faces' vertices folded the facings into themselves (32 pairs). Tapering over mesh neighbours was
worse (285 pairs): a separate keeper loop over the strap stayed put.

**Keep a piece's halves apart.** Where the new body is fuller between them, the refit squeezes a
bridging seam. Body Type 3's thighs pinched the shorts' leg panels beside the crotch seam from a
4.17 mm gap to 0.30, and they crossed in pelvis twists. `keep_layer_clear.py --halves=<piece>` pushes
the halves back to their source gap, along x, up to 4 mm [mine].

**Clear crowded hardware and laces by moving as little as possible.** Squeezed lacing crowds its
hardware. This order cleared the gnome's lace-ups from 149 crossing faces to 0, and every pose got
better (crossing pairs 20,744 to 8,015; `tools/clear_dorothy_lacing.py`, gnome plan §14):
1. Rigid parts (hooks, washers) step out of the surface under them, whole.
2. Laces near a moved part move with it, tapering.
3. Laces still crossing lift outward along the carrier's normal, tapering along the lace's edges.
   Measured in space, the taper lifts the strand underneath too.
4. A tube folded on itself in a tight bend relaxes toward its neighbours' mean; lifting it only moves
   the fold.
5. A rigid part still piercing a slanted lace slides along its surface.

Weights, UVs and topology stay. Pushing laces off each part along that part's own normal sent them
into the next part. Three refinements from the halfling (halfling plan §15):
- **A lace caught under a hook's tip moves square to its span,** never outward. Laces are meant to
  sit under the tip, and lifting them pushed them up into it: lace centres went from 1.6–2.6 mm above
  the facing to 4.0–5.1, and 138 faces still crossed. Move the lace ring by ring (whole
  cross-sections, so the tube keeps its shape), from the centre of the hook part it crosses (post, tip
  or washer) toward the span's nearest point, never into the upper. Work from the span, not the ring
  centres: a 6.4 mm span ran through a tip while both its rings stood 2.5 mm clear. Dead ends: sliding
  the hooks (no move within 3 mm along and 3 mm out cleared them), pushing away from the nearest
  surface (it pointed along the span), and re-seating the laces where Body Type 1 has them (558 lace
  pairs).
- **Part a sub-millimetre graze across the plane.** The halfling's right heel tab had one side-wall
  triangle 0.14 mm through its own back face. Relaxing it toward its neighbours moved a vertex
  1.85 mm; moving the stray vertices just across the other face's plane cleared it with 3 vertices
  and 0.46 mm at most.
- **Lift a rigid rider whole.** `keep_layer_clear.py --under=<piece> --over=<rider> --rigid=<rider>`
  moves each part by its vertices' mean push, so its shape is kept (a halfling stud on the vest: the
  smallest gap went from −0.03 to 0.15 mm; halfling plan §12).

**Clearing a second body that wears the same mesh** (`tools/clear_second_body.py`, a step of `tools/refit_mosh_pit.py`):
keep each vertex's own-body gap (4 mm at most) over the second body, the push smoothed (20 mm on a top, so the cloth
spans a ridge; 10 mm on arm pieces). A glove needed 3 mm (wider mixed neighbouring fingers), its own body's gap held as
well, and a last pass setting what is still inside on the second body's surface. In game: "the shirt looks perfect now".
Where the item hides regions of the second body (Karlach wears HUM_FS over TIF_FS), pass `--hidden`/`--hidden-outside`:
the hidden regions' faces are masked rather than dropped, and the final snap skips vertices that are inside on purpose.
Before that the pass moved pieces 69-617 mm (Dragon Officer 1.0.0.18). A dress cut from a Larian garment takes its
weights from that garment's own version for the new body (`skin_dragon_officer_tunic.py --body=HUM_FS`).
For low-rise trousers `--hidden-outside=0.010` is enough: the strong tiefling's tail root stands 40 mm inside the
garment on TIF_F too, where it passed in game, and 0.020 pushed the seat out 44 mm [measured, Y2K].

## 5. Check and review

After every refit run, print and compare with the source body:
- self-crossings per piece and crossing pairs between pieces, before and after, on every
  triangulation (a non-planar quad crossed only when split the other way)
- clearance off the body and between layers, against each piece's source gaps
- edge stretch. Before blaming a method for odd stretch in one spot, compare the body map's own
  edges there: Body Type 3's skin takes most of its higher knee in two rows behind the knee (edges
  ×0.36 to ×3.5), and an exact carry copies that.
- seam vertices on x = 0, rigid parts at their size, hardware not sunk into its carrier (count per
  part: in the first refit, before hardware followed its carrier, 15 of 26 studs sank into the vest)
- soles flat on the ground

**Each stage ends at zero crossings at rest.** The export gate (`check_garment.py`, "no
self-intersecting faces") fails any face crossing another at rest, even one a stage review accepted.
The gnome's boots stage judged 262 lacing pairs at rest (up to 1.9 mm) like the crossings Body Type
1's lacing has in motion, and her export then stopped on 149 faces (gnome plan §9, §14). Count on the
item's pieces joined, as the exporter joins them. Crossings in poses may stay if they look right.

**A pose check masks the body as the game does, by hide region.** A box round the arms also hid the `Shoulders`
region, and the check showed nothing where the game showed skin behind each armpit. Mask by region code
(`tools/check_hello_owlie_poses.py`). A cut-open body's inside test misreads points on the cut.

**When a check fails only on the new body, test the check first.** Three false alarms on the gnome,
each fixed without changing Body Types 1 and 3's results (gnome plan §10):
- Self-intersection tested on quads: a twisted quad's own split can cross a surface the exported
  triangles don't. `check_garment.py` now tests loop triangles.
- "Inside the body" from the nearest visible face at any distance: on short shins the foot's faces
  come within 5 cm of the calf. The vertex must now lie over the face.
- A ring picked by a fixed height: it tilts on another body. The stocking's fold ring is now the ring
  next to its open edge.

In one-off render and check scripts, mask hide regions with `skinlib.hidden_by_code` (within ±2.5).
Blender reads the feet and thighs codes as 151 and 184 (the docs give 150.5 and 185), so an exact
match on 150 misses the feet: a frame render showed bare toes through the boots.

Review against the form the garment should show, not only against defects. The user judges a
garment by the body under it ("this is where the breasts are, so that area needs to show that
form"). Slices and a dip map found no hollow in the first Body Type 3 cups, yet they bridged the
breast at 7–17 mm instead of following it at the cups' 5 mm. Measure what the cloth does over the
body part beneath it, at its design offset. Render each stage beside the source body.

**Aim close-ups at what the check reports, from where it can be seen.** A front view of the
halfling's sprint showed no difference between two lace blends. A close-up aimed at the check's
reported crossing, looking up from below the corset's hem, showed the belt through the lace. Pick
before-and-after frames by the measure for the side the camera shows: the run frame with the most
skin showing in total bared the right knee, and the left-knee shot showed nothing (halfling plan §13).

## 6. Skin on the new body

Rerun the skin scripts with `--body=<BODY>` against the new body and its own armature. Then:
- **Weights come from the body wearing the piece.** Copying Body Type 1's tested weights into the
  crotch zone cleared the pelvis poses, but walk, stride and sit then pushed the body 2–17 mm
  through the shorts. Smoothing harder changed nothing.
- **Carried weights fail where the new body differs most.** A jacket's weights, taken from a coat made for the game
  and carried by the body map, crossed the wrist at the cuffs in every loop frame on Body Type 2, and the fronts lying
  4–10 mm over the top on a flat chest crossed it. The cuffs took the bare body's weights; within 10–25 mm of the top
  the fronts blend to the top's own. Jacket and top pairs 1,400–4,100 fell to 11–660, body crossings 550–1,360 to
  94–813 [measured]. A thigh share in the hem to follow the sprint's knee made every loop worse
  (`skin_hello_owlie.py`, the `--jk-*` options).
- **Check what the garment masks against the new body's skin.** A jacket with long sleeves masks `Shoulders` (30) as
  well as the upper and lower arm, as Larian's clothing does. Left drawn, Body Type 2's shoulder skin, half on the
  shoulder twist bone, came through behind each armpit in every loop (seen in game, Hello Owlie 1.0.0.31). Weight
  blends round the armpit made it worse (skin pixels 2,598 to 15,234 and 25,612); the mask took it to 162, all neck and
  open front, on both bodies. First check the region lies wholly under the garment: a ray along each vertex normal.
- **A report written per body.** A skin script that writes one report file overwrites the source body's when run for
  another: name it by body (`stage4-weights-<body>.json`).
- **Read every rule at the same place, not the same height.** Test a garment rule (smoothing zones,
  tail blends, a frill's blend) at the source rest position of the same vertex; the refit keeps the
  mesh, so the vertex is the same. Test a body rule at the source point of the same skin spot,
  through the map. Read at the source body's heights, the rules did worse: stride 88 shorts
  crossings against 9, kneel 454 against 277.
- **Centre joint blends on the new body's joint.** A refit carries the garment's shape, not the
  rig: Body Type 3's `Toes` head sits 14 mm ahead of where the foot fit puts Body Type 1's. Rules tied
  to the garment (heights over the sole) read off the refitted mesh; rules tied to a joint are
  centred on the new bone.
- **A cord or trim over a steep weight change follows its shell.** Under Body Type 3's fuller bust,
  the cup-seam cord's nearest skin points and the shell's carry different weights. Copying the skin,
  it crossed the shell in a forward bend (76 pairs); following the shell, 4 pairs, 0.48 mm deep.
- **Where the body is short, its weights change fast: smooth the layers offset from it.** On the
  gnome (torso about 0.6 of Body Type 1's height) the vest's lower front folded on itself in
  bend-forward (92 pairs) and side-bend (39), and the corset's cup cord crossed its cups (up to 150
  pairs). A garment 4 mm off the skin turns on a wider radius than the skin. Smoothing the vest's
  weights there (8 passes) and letting the cord follow its shell cleared both (gnome plan §12).
- **Size a drape's blend from the body's deepest fold.** A trim that drapes over another piece takes
  that piece's weights where it touches (`skinning.md`, "Blend between kinds by distance"). How far
  the blend reaches depends on how close the two come in this body's own loops. The halfling's sprint
  folds her waist until the corset's hem comes down onto the belt: with the gnome's 12 mm reach the
  lace crossed the belt in every sprint frame (up to 270 pairs, 5.7 mm). 25 mm cleared it [mine];
  40 mm pulled the lace into her body (77 pairs). Try two or three reaches against the loops, and
  check the far one against the body as well as the piece below (halfling plan §13).
- **Copied weights carry the shares of the skin they copy.** When a boot's height blend tops out below
  the body's feet seam ring, the upper above it copies the nearest visible skin, which at the front is
  the ring at the ankle, not the foot. That ring's shin share differs by body (gnome 0.52–0.58,
  halfling 0.70–0.73), and the halfling's toe box rode into the sole in a 35° ankle flex (132 pairs).
  Scaling the copied share to the gnome's tested 0.53 below the ring cleared it (2 pairs;
  `skin_dorothy_boots.py` `LEG_SCALE`, halfling plan §10). Dead end: copying the hidden foot's own
  skin, which creased under the lacing (self-crossings 822).
- **Bodies with one skeleton can play each other's loops.** Running each body's loops on the other's
  boots separates an animation cause from a weight cause in one run.
- **Re-tune smoothing per body, starting from the body whose loops bend nearest.** Twelve smoothing
  passes behind the knee kept Body Type 1's stocking clean in walk; on Body Type 3 they pulled the
  stocking off the skin it should follow, and thigh skin showed through when running. Four passes kept
  walk clean and halved the skin showing (Body Type 3 plan §17). The halfling's walk bends the knee
  90° (the gnome's 73°), close to Body Type 3's run, so she took Body Type 3's 4 passes, not the
  gnome's 12: 12–14% less skin behind the knee in walk, run and sprint (halfling plan §13). A deeper bend
  wants fewer passes. The half-orc's sprint bends 135°, and at 4 passes 1.7 times Body Type 3's worst
  bare skin showed behind her knees; at 1 pass it matched (5,579 against 5,482 mm²), with 3–12% more
  folds inside the crease, and at 0 the walk pose folded (21 pairs). Tune it against a body that passed
  in game: measure the bare skin behind both knees in every loop frame, and stop at the fewest passes
  that keep the walk and leg-back poses free of folds (half-orc plan §15).
- **Start a shoulder knot on its own side** (`--knot-per-side`). The shared centre of both knots, at the
  back of the neck, is the first outfit's old default, and it sinks wherever the shoulder moves under
  the knot (`skinning.md`, "Read a rigid part's weights where it sits").
- **A fold deep enough to bend a buckle wants one weight set for it.** The dwarf's waist folds her belt
  buckle's frame and bar through each other in every loop; studs on a bending panel keep the panel's
  weights (`skinning.md`, "One weight set for a rigid part that can meet itself").
- **Average copied weights where they turn steeply under lacing.** The dwarf's ankle skin goes from 0.48
  to 0.96 shin within 17 mm, right under the squeezed lacing (`skinning.md`, "Closed footwear").
- **Count the new body's own self-crossings** in each pose, to separate "the clothes got worse" from
  "this body folds more". Body Type 3's toes cross at rest, its fingers in arms-forward-90, and its
  hip crease in sit (158 pairs against Body Type 1's 96). In the gnome's run and sprint (knee 140°),
  a tall boot's back collar sat up to 8.9 mm inside her thigh, and her own thigh crosses her calf in
  the same frames (41–43 pairs), so that contact comes from the animation (gnome plan §9).

Gate: as stage 4, plus the body's own walk, run and sprint every 0.1 s, for the clothes and the boots
(`skinning.md`, "Test in poses"), with every pose compared with the source body's numbers. The
synthetic poses miss what a body's own gait does: the gnome's walk and run moved her shoulder blades
far enough to sink the bow knots 30 mm into her shoulders, which no synthetic pose showed (gnome plan
§12).

- **Carry a weight zone by the garment's own landmark, not by the body's joints.** Zones set by height on the first
  body (a jeans' crotch mix) and carried by the joints landed wrong on a body with a different crotch height: the
  baggy jeans' crotch seam sat 3 cm over the mix's start on Body Type 1 and under it on Body Type 3, and stretched
  10.7x in a sprint (Body Type 1: 5.1). Placed from the garment's own crotch: 7.9, edges over 3x from 316 to 178
  against Body Type 1's 171 [measured, `tools/skin_y2k_jeans.py --body`]. Scaling the knee and ankle fans with the
  limb changed nothing.
- **What lies on a shoe follows the shoe.** Stacked hems carried by the body's field crossed the larger shoes (231
  and 128 pairs); given the shoe's foot transform below the ankle (`--foot=<garment>:<sole>` in `tools/refit_y2k.py`)
  both cleared. Start the blend higher than the default when the shoe has a collar: from 0.10-0.17 m the collar turned
  over on itself (40 pairs), from 0.15-0.22 m it didn't [measured; Y2K Body Type 3, passed in game as 1.0.0.28].
- **The strong female heads are the feminine heads made 1.107 as wide**, at the same depth and height: 31 of the 34
  (HUM/ELF/HEL/TIF_FS) take a rigid face piece scaled 1.107 across. Three are their own meshes with fuller noses
  (Karlach, HUM_FS_A, TIF_FS_A: bridge and pads 6-10 mm in), and need their own fit [measured,
  `tools/measure_y2k_heads.py --shift-to --xscale`, `tools/fit_y2k_glasses_body.py`].

## 7. Cloth on the new body

- **Cloth is chosen per body.** A body whose mesh has no cloth part gets a visual with one object and no
  `ClothProxyMapping` or collider, so one item and one texture set can ship cloth on some bodies and
  skinned tails on others (Derethee: cloth shoulder tails on five bodies, skinned on the half-orc). Leave
  such a body out of `art/cloth_collider.json`: the builder refuses spheres for a body with no cloth, and
  a body whose every mesh is cloth (`bg3outfits/assets.py`; half-orc plan §17).
- **List the body's vanilla spheres by bone before planning cloth**, arm spheres included, and measure
  each cloth part's clearance to them at rest. The set acts on a mod's cloth whatever the visual ships,
  and a free vertex that starts inside a vanilla sphere is the warning. The half-orc's set is the first
  with arm spheres: 117 mm on each shoulder, linked into one capsule across the back, with a 265 mm chest
  sphere. 138 of 140 free shoulder-tail vertices start inside it, and in the preview it throws a tail out
  and crumples it (27.1 mm off the skin at the median, against 6.9 with our arm set alone), so her shoulder
  tails ship skinned (half-orc plan §11, §16). When two sets share sphere names, prefix one: equal names
  clash in the preview.
- **Refit the colliders to the new body** (`fit_<outfit>_colliders.py body=<BODY>`) and size them from
  the moving limb (`cloth.md` §7).
- **Run the fit with `bulge_mm=8` on every body and read the growth.** How far the deltoid stands out of
  its fitted sphere predicts the raised arm's dip before the preview runs. Under 8 mm (Body Type 1 5.5,
  gnome 4.2, halfling 6.6) the shoulder tails dip at most 3.0 mm, in 4 vertices or fewer, as fitted. Over
  it (Body Type 3 and the dwarf, about 11.6) they go 3.8–4.7 mm in (about 25 vertices); grown by the rule,
  both clear to at most one vertex at 1.4 mm. The cost is the rest distance off the arm: the dwarf's idle
  median goes from 5.0 to 8.3 mm (dwarf plan §16). Body Type 3 and the dwarf shipped grown and passed in
  game.
- **A size sweep isn't smooth: judge its ends and the resting look.** The halfling's deltoid stands
  6.6 mm out of her fitted shoulder sphere, under the 8 mm rule, yet her raised arm took the shoulder
  tails 3.0 mm in (4 vertices, 5 frames). +1.5 and +2.6 mm cleared the side raise but sent one vertex
  5.3 mm into the bent arm. +3.6 mm cleared every move, but the tails' ends flicked out from the arm at
  rest (p95 23.4 mm off the skin, against 11.5). Weigh the resting look, which players see most,
  against a brief dip. She shipped as fitted (halfling plan §14).
- **The body's vanilla collider set doesn't scale with it.** The gnome's has Body Type 1's 0.15 m chest
  sphere on a body 0.68 as tall. Her thigh tails sit 17–24 mm inside her vanilla leg capsules (Body
  Type 1: 34–44), so tails that hug a leg can't be cloth on her either and ship skinned in the dropped
  shape (gnome plan §13). Read each body's set before deciding.
- **Where cloth can't ship, shape a skinned ribbon by how much the skin under it moves.** A thigh tail
  ships in the shape cloth hangs it, because the skin there barely changes. On the shoulder the skin over
  the top stretches about 20% between rest and the idle and compresses again as the arm comes forward: a
  tail settled hanging in the idle folded at its ends in the rest pose and with the arms forward, at every
  bending stiffness tried (0.5, 5, 20). The carried shape, which lies along the skin, followed it
  smoothly and shipped (half-orc plan §16). The bake is `bake_dorothy_thigh_tails.py tails=shoulder
  anim_idle=`, and `preview_dorothy_cloth.py skinned=` measures such tails as cloth ones. Blender's cloth
  traps on the way are in `blender-recipes.md`, "Settling cloth in a posed shape".
- **Drop baked shapes again on the new body.** A free tail near the leg hangs by its pin and gravity;
  the leg capsules sat 4–17 mm inside the stocking, and no tail vertex came within 4 mm of one. A
  body that tapers more below the pin hangs the tails further off the leg (Body Type 3: 25.7 mm
  median off the stocking, against 16.8). Body Type 3's drop moved the tails up to 24 mm, the
  gnome's 11 mm.
- **Compare edge lengths before and after every drop.** Body Types 1 and 3 kept every tail edge within
  0.2%, and the gnome within 0.91%. On the halfling's fast-tapering thigh, 54 of 736 edges at the pin
  line changed by more than 0.2%, up to +6.8% (0.44 mm), where the free part turns away from the
  pinned part. That small a change keeps the UVs; a larger one needs
  `retarget_dorothy_tail_uvs.py` (halfling plan §14).
- **Preview the cloth in the body's own idles.** Measure each body's idle arm angle from its game
  animation before trusting a stand-in pose. Body Type 1's standing idle holds the upper arm 76–78°
  below level, and the preview's stand-in gives 76. The gnome's still idle holds her right hand on the
  hip, with the upper arm 15–18° below level, which no symmetric stand-in shows; held there, her right
  shoulder tails lie along the top of the arm. `preview_<outfit>_cloth.py anim_idle=<dae>` holds an
  idle as a static pose, with shots of both shoulders (gnome plan §13).
- **Check the drop reproduces.** Rerunning it on the source body's pre-drop file gave the released
  numbers exactly, and 300 frames settled the same as 150.

## 8. Export and build

- Export with `--body=<BODY>` from the new body's workbench. The bone count drops by any bones the
  body lacks (82 → 80 on Body Type 3).
- **Check no UV moved, per triangle.** The exporter orders vertices differently for each body, so
  compare each triangle's three UV corners as a set, not arrays index by index. Expect only n-gons
  split along the other diagonal, with the same corners and area (6 triangles per mesh on Derethee).
- **UVs carried onto a re-draped mesh pass the transfer's checks and still fail the export's.** What it refused on
  the graded jacket: folds at self-sewn seams and rims; near-flat triangles whose sign the export reads (area 1e-11);
  n-gons concave in UV that the exporter's own split folds; quads the knife left with three corners in a line. Give
  the stubborn ones a 1-texel triangle of their own, split slivers on their other diagonal, drop loose vertices
  (`uv_unfold` in `tools/hello_owlie_jacket_uv_transfer.py`). Moving each corner to its island neighbours' mean opened
  only 12 of 31.
- **The expected rest crossings are per body.** The same by-design joints counted 320 pairs on HUM_F and 232 on HUM_M
  (`TOP_J` in `tools/export_hello_owlie.py`).
- **Leave the source body's files alone.** A re-export of an unchanged mesh differs only in tangents
  (1e-4, solver noise). Keep the committed GLB, so the release stays what was tested.
- Add the body to `bodies` in each `outfit.json`, and its collider set to `art/cloth_collider.json`
  (only where its mesh has cloth, §7).
- **A race with a `DefaultParent` draws its own visual only if `ParentRace` says "no parent".** The game
  follows `DefaultParent` unless the item's `ParentRace` map lists the race with the zero GUID. The
  half-orc's visual was in `Visuals`, yet 1.1.0.19 dressed her in Body Type 3's mesh, clipping at the abs
  and knees. All 514 vanilla templates with a race map pair the two; the builder now does
  (`race_entries`, `DEFAULT_PARENT_RACES`; `docs/windows-workflow.md`, "Race map"). The unit test had
  proved only that the entry was written, not that the game reads it: check a new kind of race-map change
  against vanilla's pattern (half-orc plan §18).
- **Check the built race map with the builder's own reader**, `bg3outfits.reference.race_map(<parent uuid>)`,
  and an XML parse of our template that reads every `Object` under each race key: it should differ only at
  the fitted races. A regex over `RootTemplates.lsx` gave false differences twice. The first match of a
  parent's UUID was another template that names it, and the camp body parent lists two visuals for most
  races. A fitted race lists our one visual even where the parent gave it two (dwarf plan §17).
- Bodies that read one texture file share one DDS and one TextureBank entry, so each further body
  costs only its GR2s (Derethee: 110 MB before the builder fix, 59.2 MB after, with two bodies).
- Raise the version before any sync or deploy (SKILL.md, stage 8).

### One item, a different garment per body

A body type can wear its own design under the same item, so the bag holds one camp clothes piece and one camp shoes
piece (the user, 2026-12-09). Harlequin 1.0.0.33 merged Body Type 2's suit and riding boots into Body Type 1's items;
passed in game as 1.0.0.47.

- **Textures need nothing new:** the builder takes `<BODY>_<map>.png` before the shared `<map>.png`. The pak's DDS and
  GR2 files came out byte for byte as before the merge.
- **Material settings are per body where the garments differ:** `"bodies": {"HUM_M": {"mask_slots": [...],
  "colors": {...}}}` in `art/material.json`, those two fields only (`docs/windows-workflow.md`, "Paint textures"). The
  item has one dye preset, so plan the second body's channels against the first's (`texturing.md` §3).
- **One garment review per body:** `review/audit-<BODY>.md` covers `art/mesh/<BODY>.*`
  (`python outfit.py audit <item> --body HUM_M --new`, then `--stamp`).
- **Identity is kept.** The first body's module, template and preset UUIDs, handles, stats names, bag and loot stay,
  so saves keep their items. The retired items' `outfit.json` files go to `projects/<outfit>/retired/`.
- **An item fitted for one body only:** the other bodies draw the parent template's visual for their race. For an
  Underwear item that is the default underwear, as with nothing in the slot. A body can instead wear a vanilla visual
  by reference (`vanilla_visuals`), as Body Type 2's monocle does where Body Type 1 has a glove.

## 9. In game

Test each body with the characters named in the plan; one character per equipment race is enough,
since subraces share one (§1). Races that reach a fit through `DefaultParent` count as their own: on Body
Type 1 elves have their own locomotion and half-elves move with the human loops, so for cloth test an elf
and a human or half-elf (`cloth.md` §11). Then look at a character of each body already released, to show nothing
changed for them. Ask about running as well as walking: the back of the knee is where a second body
shows what the gait poses miss.

**Karlach is her own check on every Body Type 3 item** [in game, Y2K 1.0.0.25-1.0.0.28]:
- **Her built-in dirt can draw a band on our cloth.** Her character visual sets `Dirt` 0.05 on every CHAR_BASE
  material she wears; on a pair of jeans it drew a mottled band round both legs that no other character showed.
  `"scalars": {"Dirt_AO_Sharpness": 0}` in the item's `art/material.json` cleared it (cost: no battle grime on that
  item). Found by live tests through Script Extender (`Renderable.ActiveMaterial:SetScalar`, on the world entity; the
  character sheet draws its own copy). Vertex colour, masking and her other meshes were ruled out first
  (`failure-modes.md`, "In game").
- **Her shoulder plates can't be masked** (`TIF_FS_NKD_Body_Karlach_A_MetalParts`), so a top must clear them, and a
  test at rest doesn't predict it: of six of Larian's camp tops, the one that measured worst at rest covers them in
  game (it is thicker at the shoulder), and ours at 0 mm shows them slightly in her idle. Judge it in game or in her
  idle. A padded shoulder is the route to study; widening the sleeve made it worse in pose checks, three times.
