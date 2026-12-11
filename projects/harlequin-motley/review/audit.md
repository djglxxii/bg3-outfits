# Garment review: Harlequin Motley

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit harlequin-motley --stamp`.

Build 1.0.0.57, 2026-12-11: the choker leaves this item. The user approved moving it into two Underwear items, the Harlequin Choker and the Harlequin Choker and Glove (`projects/harlequin-choker/review/audit.md`). `tools/split_harlequin_choker.py` took its 3,936 triangles out of `HUM_F.glb` and `TIF_F.glb` at every level (close-up 48,098 -> 44,162 triangles, 35,636 -> 31,474 vertices; LOD 1-3 14,710 / 9,936 / 7,632 -> 13,452 / 8,850 / 6,716); every other vertex keeps its bytes and its order, only triangle indices were renumbered. The maps are unchanged (the choker's texels are now unused). The rows "Choker band" and "Pendant" below, fault 8 and the 1.0.0.53 note now describe the Choker item; every other row holds unchanged. Nothing of the Motley ends at the choker or is covered by it: its straps run over the shoulders to the cups and the back. At rest: no crossings at LOD 0, HUM_F and TIF_F (`projects/harlequin/review/bt1-1057/split-checks.json`). Renders: `renders-1057/` (the review set without the choker) and `projects/harlequin/review/bt1-1057/motley_*.png`. Independent review (garment-reviewer, 2026-12-11, those renders): with nothing at the neck the Motley still reads as a complete bodysuit, no leftover tab or hole where the choker was; nothing new on the Motley (it named the untacked back cross and the missing raking tiles, both from earlier builds and unchanged here).

Before that: Build 1.0.0.55, 2026-12-11: maps only. The user, in game on the 1.0.0.54 test item "Harlequin Motley (test)": "The body suit, boots, and glove look great", so this item takes the test item's maps: the image-model painted creases read back as relief and fold shade (`tools/texture_harlequin.py --item=motley --wear=reference/game/harlequin/refpack-tex-bt1/out`, rerun byte-identical to the test's BM/NM/PM; MSK byte-identical to before) and the dye defaults that run solved (`art/material.json`, Cloth_Primary 0.1515/0.0164/0.4046 -> 0.155/0.0168/0.4141 and the rest by 1-2 %, the worn tone moving the solve). Meshes unchanged: `HUM_F.glb` and the tiefling's `TIF_F.glb` are the 1.0.0.54 bytes (the test item's differed only in the module name in node and mesh names, binary chunks identical). No vertex, weight or UV moved, so every row below holds. The test item is retired (`projects/harlequin/retired/bt1-wear-tests-1.0.0.54/`). Renders: `projects/harlequin/review/bt1-1055/`.

Before that: Build 1.0.0.54, 2026-12-11: a tiefling's own fit, `art/mesh/TIF_F.glb` (the builder's skin-twin mesh: Tiefling Female draws it in place of the human fit, same maps). `HUM_F.glb` is untouched, so humans, elves, half-elves and drow wear the same bytes as 1.0.0.53 and every row below holds for them unchanged. The user, in game on a Body Type 1 tiefling, back view: the gold binding broken at the spine with skin below it, and pale points through the back panel either side ("obviously the tail will always clip through but can we do something about the areas circled in red?"). Cause [measured]: tieflings draw `TIF_F_NKD_Body_A` under the HUM_F meshes; its ridge up the lower spine stands 19 mm outside the human back above the tail's hole and 9 mm at the top edge (z 1.21), its root's flare 9-10 mm, small bony points 3-4 mm at x +-0.05 and +-0.12, z 1.14-1.17; the bodysuit sat up to 8.4 mm inside her at the spine, the piping 4 mm, in every frame of the idle, walk, run and sprint. Not a gap in the mesh: the piping is one closed run across the centre back. The fit: one smooth push field over every piece together (each vertex keeps its HUM_F gap over her body, 4 mm at most, sigma 20 mm; `tools/fit_harlequin_motley_tiefling.py`), the cloth inside her tail's core left free; at most 9.3 mm at the binding, 13.4 mm inside the tail's footprint, under 0.8 mm on the straps and 0.2 mm on the hardware and choker. Fit row for her: skin tight, the satin spans the ridge as a soft ridge (sigma 20 mm), over the tail's root it is under the tail. Construction rows unchanged (no piece added, no seam moved, the piping still sewn to the edge and moved with it); crossings between the pieces at rest 0. Her loops (tieflings move with HUM_F_Rig's: `TIF_F_Rig_DFLT` has no idle or locomotion of its own), 10 frames each, back of the bodysuit: 0 frames inside her (was 40 of 40, 8.4 mm); elsewhere: walk 0.4 mm, run 1.9 mm at the garter (human 2.5), sprint 9.4 mm at the front hip crease in 9 frames, the same before the fit (her body's own sprint crease; the human's 6.0) (`review/tiefling-poses.json`, `tools/check_harlequin_motley_tiefling.py`). Independent review of the tiefling renders (garment-reviewer, `projects/harlequin/review/bt1-1054/tiefling/`): top piping continuous, no skin through cloth or piping, no dent at the eased back. It named three more, none from this change: (1) the panel's lower centre follows the seat cleft (the high-cut back's gusset runs 25-74 mm into the seat by design, as on the human; passed in game, unchanged); (2) the tail passes through the cloth with no bound opening (the user's word: "the tail will always clip through"; a bound tail slit in her fit alone is possible if the user wants it, offered, not built); (3) the lower edge near the leg openings slightly lumpy in a raking tile (the same on the HUM_F fit, which passed in game; left). The hairline above the top piping in `tif_spine` is on the human fit too (the piping's own edge).

Before that: Build 1.0.0.53, 2026-12-11: the choker's normals only. The user, in game (character sheet, a drow seen from her left): "I can see a crease in places" on the gold band. Cause, read from the built GR2: the band (a cone) was split into sharp rims by a 40 degree angle (`create_harlequin_choker.py`, `sharp_angle=40`), but the angle between its faces and the 0.5 mm rim chamfers runs 25-64 degrees round the ring, so the rims were split on some stretches and smooth on others (and edge by edge on the back half); where they were smooth the whole 17 mm face shaded tilted, and the switch drew a full-height light/dark step at az +-100 (behind the ear) and +-30. Fix: every band edge over 18 degrees split, every other band edge smooth (`tools/fix_harlequin_choker_normals.py`; the create script calls it too). No vertex, UV or weight moved: the GLB's unique positions are the same 24,981, it has 210 more split vertices, and the distance versions were rebuilt. The design, fit and construction rows below are unchanged. Renders: `projects/harlequin/review/bt1-1053/choker-*`.

Before that: Build 1.0.0.23, 2026-12-07: back to the source's harness. The user: "I think I prefer our original version of the
leggings / bottom and top instead of having to create all this extra hardware ... remove the extra garter hardware and
revert back to what matched the original source image", then "we'll accept that these items go together and aren't
meant to split apart". The thigh bands are gone and the garter (drop strap, connector ring, clip and button per leg) is
this item's again, as through 1.0.0.19; the strap script makes it exactly as then (`--thigh-band=1` would bring the
band back). Every other fix of the reviews stays. Worn without the Heels and Stockings, the clips hang free at the
thigh: accepted, the two items are one costume.

Before that: build 1.0.0.21, 2026-12-07: a thigh band round each thigh, both ends looped round the garter ring (the user, of the
harness worn without the stockings: "this bothers me. I think we need to add a thigh band to mask this"). Nothing else
moved: the ring's lift (3.66 mm) and every other strap are as in 1.0.0.20. Before that: build 1.0.0.20, 2026-12-07: the garter's drop straps, connector rings, clips and buttons moved to the Heels and Stockings item (the user: "the stockings/garter/boot go to camp shoes"); this item keeps the front and hip garter straps and the thigh rings. Before that: build 1.0.0.16, 2026-12-06 (mesh); 1.0.0.19 painted the choker's clasp (fault 8, maps only); its GLB was restamped twice in 1.0.0.19 after the boots' export rewrote it and the distance versions were rebuilt (not byte-repeatable), with no Motley piece changed. The after-the-fact review
of 1.0.0.15 (passed in game on every Body Type 1 race) found eight faults. The user said "go ahead with your recommended
fixes": every fault except the choker's clasp (fault 8, left by my recommendation, then painted on the user's word). Measured again before fixing, two were not what the first measure said (fault 5 wholly,
fault 4 partly); see below. The 1.0.0.15 record is in git (`21a1321`).

Evidence: `construction-check.json` (`check_garment.py --construction`), `renders-1023/` (58 views; `renders-1016/` to `renders-1021/` before,
`tools/render_harlequin_garment_review.py`), `audit-poses-<rig>-<loop>.json` (the human's and the elf's idle, walk,
run and sprint, `tools/check_harlequin_motley_poses.py`), `lods.json`, and the build reports of
`tools/create_harlequin_motley.py`, `create_harlequin_straps.py` and `create_harlequin_choker.py`.

## Design

- What it is, in plain words: a high-cut stretch-satin bodysuit with a deep V neck, open sides and a low back, piped
  in gold on every edge. Thin gold shoulder straps cross once at the back and run down to the top of the seat, and one
  strap crosses each open side. Garter straps run from the hips and the front to a ring on each thigh, and a drop strap from the ring, through a
  connector ring, to a clip on the stocking's top band (as in the source; in the stockings item 1.0.0.20-1.0.0.22). A gold choker carries a diamond pendant. The pattern, the slanted band, its
  edging and the centre seams are painted in the texture (the user, 2026-12-01: "paint the interior lines and the
  band").
- Its part of the costume: the top half, the camp clothes, worn with the Heels and Stockings, whose stockings its
  garter holds up. The two are one costume (the user, 2026-12-07); worn alone its clips hang free on the thigh.
- Could it be cut and sewn; what each piece is made of: the bodysuit is stretch satin, cut in two halves and seamed
  down the centre front and back. Its edges are turned under and piped, and the crotch is a gusset between the legs.
  The straps are flat gold elastic, 8 mm wide (the side straps 6), 1.1 mm thick. The rings and connectors are metal
  wire, and the choker is a stiff gold band with a clasp.
- Would a garment designer do it this way; what each piece is for: the shoulder straps hold the cups up and, crossed,
  keep the low back from gaping. The side straps hold the front and back together across the open sides, and the
  garters hold the stockings. The piping finishes and stiffens the edges. The connector rings let a strap be changed
  or lengthened, as a lingerie maker uses them.
- When she moves, what keeps each resting or lapped piece in place: the bodysuit is skin tight and keeps the body's
  weights. The piping is on the bodysuit's weights. Every strap grows out of the piping and takes its weights there
  (`JOIN_R` 12 mm), and the skin's along its run. The hardware is rigid, each piece on the weights of the strap it
  holds, and the pendant on the neck's.
- In the game's loops, human and elf, the deepest of each against 1.0.0.15:
  - Straps into the body: walk 0.8/1.0 mm (was 1.5/1.7), run 1.8/2.0 (was 3.0/3.0), sprint 3.5/3.1 (was 3.1/3.8).
  - Straps' worst point inside the body: sprint 5.1/6.4 (was 7.5/7.9).
  - Bodysuit into the body: sprint 4.3/4.6 (was 5.6/5.4).
  - The hardware: sprint 2.0/1.5 (was 1.7/1.8).
  - The bodysuit and straps: sprint 1.0/2.8 (was 3.7/2.9).
  - The pair counts are higher (straps in the human's sprint 322 to 703) because each strap now has an underside, at
    the same places: the garters in the sprint's high thigh.
  - Idle: no pairs deeper than 0.7 mm. The elf's loops show nothing the human's do not.

## Fit

- 1.0.0.23, the garter back on the Motley, against 1.0.0.22 (human / elf, deepest): the drop strap into the body,
  walk 0.8/1.0 mm, run 1.8/2.0, sprint 3.5/3.1, the same as through 1.0.0.19 (above); the band's crossings are gone
  (straps into the body in the walk none, was 1.0/1.2; the bodysuit and straps in the sprint 0.7/0.0, was 2.0/2.1);
  the ring into the bodysuit in the elf's sprint 3.0 mm, was 5.7. The bodysuit against the garter in the sprint
  1.0/2.8, as the straps through 1.0.0.19. Idle unchanged. At rest: no crossings.
- 1.0.0.21, the thigh band in the game's loops against 1.0.0.20 (human / elf, deepest): straps into the body, walk
  1.0/1.2 mm (was none; the band's inner side where the thighs touch), run 1.6/1.7 (was 0.9/1.1, at the ring), sprint
  2.4/2.7 (was 2.4/2.2). The bodysuit and straps in the sprint 2.0/2.1 mm (was 0.7/0.0): the band's inner side against
  the gusset when the thigh lifts high. The ring into the bodysuit in the elf's sprint 5.7 mm (was 3.0), one frame
  (0.72 s). Idle unchanged. At rest: no crossings. Left for the game to show; changed only if it shows there.

- Which pieces hang and which are skin tight: the bodysuit and its piping are skin tight (the user's own example of a
  skin-tight garment is the leotard, 2026-11-29). The straps are taut. The pendant hangs, and the choker is a rigid
  band.
- Where each hanging or taut piece leaves the body and what it bridges: every strap path is the convex hull of the
  body's section in the strap's own plane (`plane_path`), drawn taut, so it bridges every hollow along it by
  construction.
  - The 1.0.0.15 review's "back straps 10 mm inside the tape line between the shoulder blades" came from horizontal
    slabs, which cut a diagonal strap at a slant. Measured square to its own path the strap is on the line (fault 5,
    a measurement artifact).
  - The hip garter strap runs 1.2-1.5 mm off the hip and bends round the hip bone, at most 14 degrees per 8 stations
    as seen from the front: it rests on the bone, taut on either side.
  - The upper garter straps stand off the thigh to meet the ring. The pendant hangs plumb from its bail to where the
    chest stops it (tilt 28 degrees), its diamond 0.51 mm off the neck at the least.
- What each skin-tight piece shows of the form under it: the bodysuit is 3.3 mm off the skin at the median. It shows
  the bust, the waist and the hip crease, and passed in game.
- Ease, length and where the edges fall:
  - The neck's V reaches down to z 1.16 at its point.
  - The leg line runs high over the hip (z 1.15) and down to the crotch at 0.945.
  - The low back's top edge is at z 1.20-1.22.
  - The crotch gusset is 15-19 mm across for 6 cm between the legs (y -0.06 to 0), 3-5 mm off the skin. It widens to
    42 mm in front and 25-74 mm into the seat.
  - The gusset is as wide as the game body's crotch is flat: its edge is 1.5 mm inside the line where the underside
    drops 6 mm into the inner thigh. Wider, it would wrap onto the inner thighs, which meet as she walks.
  - Through 1.0.0.15 it necked to 8 mm at y -0.06 and stood 6 mm off the skin there (fault 1).
  - The choker's band is 18 mm tall.
- Each joint a piece crosses, and whether it creases there and how (added 2026-12-06, the new review question):
  - The hip: the leg line runs high over the hip, above the crook, and the gusset passes between the legs. No cloth
    lies across the crook as it bends, so no crease. In the source the bodysuit is smooth there.
  - The shoulders: only the straps cross them, taut bands that bend with the shoulder. No crease.
  - The garter straps and the choker are taut bands and a rigid band. Nothing to crease.

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Bodysuit (HQ_Motley) | tight | its own stretch; the shoulder straps | under the piping, which is sewn along its edge | one layer on the skin, with a hem turned under 3.4-4 mm deep all round, 1-2 mm thick there (23% with a back layer, 1.9 mm); the raw end of the turn-under is hidden beneath (the 3 "open loops" of the check) | turned and piped at the neck, sides, back and the upper leg line; below z 1.00 on the leg line turned only, the gold painted (the user's choice, 2026-12-01) | the gusset between the legs, 15-19 mm across |
| Piping (HQ_Piping) | tight | sewn to the bodysuit's edge (5134 mm of its edge on the bodysuit) | over the bodysuit's turned edge | an arch 3.6-4 mm wide, crown 1.5-2 mm above the cloth, its two edges on the cloth (13% with a back layer, 3.9 mm) | closed on the cloth | blunt ends at z 1.00 on each leg line, front and back, where the painted gold takes over |
| Shoulder and back straps (2) | taut | grown from the piping at the cup's top and at the back edge by the seat; at each cup a connector ring 14 mm along the strap from the piping, the strap looped round both its bars | over bare skin; the two cross once at the back, one over the other: two taut straps held at both ends | closed, 1.1 mm (99% with a back layer), 8 mm wide | rounded long edges; each end at a ring looped round its bar and stitched back 5 mm on itself | the piping at both ends |
| Side straps (2) | taut | grown from the piping at both ends | over bare skin | as above, 6 mm wide | as above | the piping at both ends |
| Front and hip garter straps (4) | taut | grown from the piping at the top; looped round the garter ring at the bottom and stitched back on themselves | over bare skin, standing off it toward the ring | as above, 8 mm | as above | the ring: the front strap at 105 degrees round it, the hip strap at 49 (56 apart, room for two 8 mm loops) |
| Drop straps (2) | taut | looped round the garter ring at the top; through a connector ring; looped round the clip's top bar | over bare skin, then over the stocking's band to the clip | as above, 8 mm | as above; each end looped round its bar and stitched back 5 mm | the clip on the stocking's band |
| Garter rings (2) | rigid | the front, hip and drop straps looped round it | over the thigh | closed wire ring, 22 mm across, 2 mm wire | round | - |
| Connector rings (4: one at each cup, one on each drop strap) | rigid | the straps looped round its two bars | over the strap | closed wire loop, 14 x 7 mm, 1.8 mm wire | round | - |
| Garter clips (2) | rigid | the drop strap looped round its top bar; the stocking pushed over its button in the loop's window | over the stocking's band, tilted out to clear it by about 0.2 mm | closed wire loop, 14 x 13 mm, 1.6 mm wire; the button a dome under the stocking, painted as the stocking | round | - |
| Choker band | rigid | its clasp | round the neck | closed, 1.6 mm (98% with a back layer) | closed | the clasp at the back: a box clasp, its box the plate on the band, the split and push tab painted (fault 8, 1.0.0.19) |
| Pendant (bail, ring, link, diamond's bail, diamond) | hangs | a wire bail soldered under the band's lower edge at the front; the ring through it; an oval link 13 mm long through the ring; the diamond's own bail through the link | in front of the throat and chest | closed wire parts; the diamond a solid | - | the diamond, hung from its tip in its bail, tilted 28 degrees where the chest stops it |

Construction check (`construction-check.json`), 2 warnings, each answered:
- HQ_Motley, 3 open loops (1658, 761, 761 mm): the ends of the turned hems, under the cloth. Right as it is.
- HQ_Straps, 3 "cord ends reaching nothing" (1.0.0.23; the drop straps' ends are in HQ_Garter, which has none): the stitched-back ends of the looped straps. Each end runs round its
  bar and lies back on its own strap for 5 mm, as one piece with it, so the check finds a free end. All three are at the
  cups' rings (z 1.48-1.49): two at her left cup, one at her right. Finished ends, right as
  they are.
At rest: no crossings between pieces or with the body.

Faults of the 1.0.0.15 review, and what was done:
1. Crotch: fixed. Measured again, it was not a 1 mm strip (that measure took the facing's ends, not the outer edge).
   It necked to 8 mm at y -0.06 and stood 6 mm off the skin. The gusset's least half-width behind is now 8.5 mm
   (`RIDGE_MIN`, 3 through 1.0.0.15), so it is no narrower there than between the legs.
2. Garter straps not attached to the ring: fixed. Every strap end is looped round its ring's bar and stitched back on
   itself (`loop_end`), and the ring is a 2 mm wire. The hip strap is rerouted (psi 112, z 1.06) so its loop leaves
   the ring 56 degrees from the front strap's. At 31 they overlapped.
3. Garter clip gripping nothing: fixed. A wire loop over the welt, the stocking pushed over a button in its window.
4. Pendant floating: fixed. The body mesh has no neck above z 1.515, so its "13-21 mm off the skin" was partly air.
   The real faults were the ring only touching the band and the link 1.9 mm short of the diamond. There is now a bail
   under the band, every part hangs through the one above, and the diamond hangs from its tip in its bail.
5. Back straps dipping between the shoulder blades: a measurement artifact (above). Nothing changed.
6. Straps with no underside: fixed. Every strap is closed, 1.1 mm, with an underside.
7. Sliders laid on the straps: fixed. Connector rings with the straps looped round their bars.
8. Choker clasp a block on an unbroken band: fixed in 1.0.0.19 by paint (the user, 2026-12-06: "go ahead with your
   picks for all three"; small hardware is painted, as Mulhorandi's hinges). The block is a box clasp's box: a fine
   split runs through the band at its open side (+x, 0.35 mm past it), where the band's other end goes in, and a push
   tab 3 x 6 mm is engraved on its face beside it (`tools/texture_harlequin.py`, "The choker's clasp"; 159 split texels,
   76 on the tab's outline, 3.1 px a mm). The mesh is unchanged: the Motley's five pieces are identical in the
   workbench before and after (positions and weights hashed); only the exported file was written again.
Triangles 38,638 to 48,098, from the undersides, the looped ends and the wire hardware.

## Opening

The bodysuit has no fastening. It is stretch satin, and she steps into it through the neck opening, which the low
back and open sides leave wide enough. Then she lifts the straps over her shoulders. The choker opens at the clasp at
the back of the neck (fault 8: since 1.0.0.19 the join is painted: the band's end goes into the box at its split side). The garter clips open by lifting the loop off the button.

## Independent review

2026-12-07, the garment-reviewer agent on 1.0.0.23 (`renders-1023/`, the garter back on the Motley, no thigh band),
with the source picture. It read the garment as meant and found the drop straps, rings, connector loops and pendant
finished. Nothing it raised is new to this change; each was answered below and passed in game: the leg piping
stopping at z 1.00 (the user's choice) and the gusset (see Fit); the cup tab's flared join with the piping (the user's
rule for straps); the hip strap's bends on the hip bone (Fit); the clip on the welt without a pinch (the stocking
pushed over its button, painted); the satin under the bust (skin tight by design); the choker's clasp (painted,
fault 8); the back cross untacked (the user, 2026-12-07). Differences from the source it listed: a ring at mid-thigh
(the source's garter has one at the hip crease, moved down so it doesn't sink into the body in sit, stage 3); the
pendant's shape (agreed at stage 3). The thigh band is no longer a difference.

2026-12-07, the garment-reviewer agent on 1.0.0.21 (`renders-1021/`). It read the garment as meant, the garter straps
to a ring on each thigh band, and found the bands sound: she steps into the bodysuit and bands together, and the
garter straps keep the bands from sliding down. New: the crossed back straps have nothing holding them where they
cross (common in swimwear, it says; a bar tack would hold it), and it could not judge the bands where the thighs touch
(they bridge the gap between them taut; see Fit for the walk). Its other findings (the leg piping stopping at z 1.00,
the gusset, the cup strap's flared join, the choker's clasp) were answered in the reviews below and passed in game.
Differences from the source: the source has no thigh band or ring (the user's choice, 2026-12-07; the band removed in 1.0.0.23).

2026-12-07, the garment-reviewer agent on 1.0.0.20 (`renders-1020/`, the drop straps and clips moved to the stockings
item). New to this change: worn without the stockings, nothing below the thigh rings pulls the front and hip garter
straps taut, so a real harness would go slack and the ring swing; it suggests a thigh band through the ring. In the
game the straps are skinned to the thigh and lie as they do worn with the stockings. Named to the user, who is looking
at 1.0.0.20 in game; not changed. Its other findings (the piping short of the crotch, the gusset's shape, under the
bust, the hip strap at the hip crease, the cup strap's wedge end) were raised and answered in the reviews below and
passed in game.


2026-12-06, the garment-reviewer agent on 1.0.0.16 (`renders-1016/`), with the source picture. It ran once before and
once after the pendant was rehung.

First pass:
1. Diamond detached from its link. Confirmed: 2.1 mm between the diamond's tip and its bail, because the leaning
   diamond was centred on its line instead of hung from its tip. Fixed.
2. Crotch pinching into a knob with small flaps. The flaps are the leg openings' turned hems, seen edge-on from below
   between the thighs. The "knob" is the satin over the form, which a skin-tight piece shows. Width: see Fit.
3. Back panel corner a needle point where the cross and side straps meet. See the second pass.
4. Garter clip button on the stocking's face. The dome is the stocking pushed over the button. It was painted gold
   with the metal; now it is painted as the stocking.
5. Hip garter strap bending mid-span. It rests on the hip bone (Fit).

Second pass:
1. Leg piping stops partway round, crotch edge raw. The piping ends at z 1.00 by the user's choice, and the gold is
   painted below. The edge there is a turned hem, not raw.
2. Crotch pinches, narrow neck, sinks into the crease. See Fit: as wide as the body's crotch is flat. Sinking into the
   crease is the view from below, between the thighs.
3. Cup strap end flares into a blade on the piping. This is the join the user passed ("absolutely perfect",
   2026-12-01; `JOIN_FLARE`), and the strap grows out of the piping by the user's rule for straps. Right as it is.
4. Back panel's top corners: a hairpin where the piping turns and both straps start. It is the corner where the low
   back's top edge meets the open side's edge. The piping is mitred round it and the straps grow from it, and it
   passed in game. Right as it is.
5. Satin following the fold under the bust. A skin-tight bodysuit by design, the user's own example. It passed in game.
6. Outer garter strap bending mid-span. As in the first pass: on the hip bone.
Could not judge: the clasp (fault 8, painted in 1.0.0.19); how it goes on (above); whether strap ends are sewn under the piping (they
grow out of it, one piece); whether the clip catches the stocking (above, and the table); the choker's fit (the
workbench body has no neck above z 1.515); the painted panels (texture); a light patch on the back piping (the clay's
lighting on the piping's crown; it is one piece there).
Differences from the source it listed: one garter strap per leg in the source against the ring and three straps
here; a triangular pendant; a narrower choker; panels and zigzag seams (painted); a ladder of side straps; piping all
round the leg. All were agreed with the user at stages 1-3.

<!-- audited-meshes
HUM_F.glb f9be4dfd6b75f9a7a8187038f4f684923382b0a2e4260945e3ca3c7a665d2d02
TIF_F.glb bc7fe7a761192ee70a96bedba7580c4b95330f0fb48e428a1f70f203efe0ab3a
-->
