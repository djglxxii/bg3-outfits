# Garment review: Hello Owlie Top and Shorts

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit hello-owlie-top --stamp`.

Live build 1.0.0.25 (mod.io, 2026-11-30; this item 1.0.0.6), reviewed after the fact on 2026-12-06 at the user's
request: the outfit passed in game on half-elves, elves, drow, humans and tieflings before the garment review existed.
Nothing was changed for this review. Not stamped: the faults below marked OPEN wait for the user's word (fix, or leave
as passed in game).

Evidence: `construction-check.json` (`check_garment.py --construction`, `--hanging HO_CropTop,HO_Cutoffs,HO_Belt`),
`renders-1025/` (68 views, `tools/render_hello_owlie_garment_review.py`), `audit-poses-HUM_F.json` and
`audit-poses-ELF_F.json` (the human's and the elf's idle, walk, run and sprint, 8 frames each, plus the synthetic poses
on the human; `tools/check_hello_owlie_poses.py`), and measurements on the workbench pieces (hull depth with the arms
removed, offsets from the skin, end-to-piece distances, 2026-12-06).

The renders cull back faces; this item draws both sides in game (`CHAR_BASE_AlphaTest_2S`), so a piece whose outer
face points at the body (the garter straps) shows in game where the renders lose it.

## Design

- What it is, in plain words: a scoop-neck knit crop top with a mascot patch on the chest; white denim cutoffs with
  pockets, a fly, a back yoke and patch pockets, two small heart cut-outs with pink behind, and frayed leg hems; a
  pink belt with two rows of eyelets and a two-bar buckle; and on each side a D-ring hanging from a belt loop, a small
  heart and a large puffy heart under it, a flat garter strap with two sliders down the front of the thigh to a
  thigh band, which has an O-ring at the front, a ring and heart charm under it, and an adjuster slider at the back.
- Its part of the costume: the top half, the camp clothes; worn alone or under the jacket (the item Hello Owlie Top,
  Shorts and Jacket is this item plus the jacket). The garters end on the thigh, not in the boots: the two halves
  meet at the bare leg.
- Could it be cut and sewn; what each piece is made of: the crop top is stretch knit, the shorts denim, the belt
  leather, the straps and thigh bands elastic, the rings, sliders and buckle metal, the hearts moulded. Built as
  sheets, most of them could not be made as they are: the crop top, belt, garter straps, thigh bands and belt loops are
  single sheets with raw edges (faults 1, 3, 4, 9); the shorts have no waistband (fault 5).
- Would a garment designer do it this way; what each piece is for: the top covers; the shorts cover; the belt holds
  the garters; the garters, hearts and charms decorate (the straps hold nothing up, as on a fashion garter). The
  thigh band's back slider adjusts nothing (fault 4).
- When she moves, what keeps each resting or lapped piece in place: every piece is on the body's weights; the hearts,
  D-rings and the garter metal ride rigid on the pelvis and the thigh's twist bones (Root_M, Spine1_M,
  Hip_L_Twist_01). In the game's loops, human and elf (most pairs per loop; the body's own self-crossings in the same
  frames beside them): idle 0 against the body (elf: the crop top's side 95 pairs, 3.9 mm, where the elf's own arm
  enters her side; body self 130); walk 0 (elf 60 pairs, 2.8 mm, the same place); run: the hearts 22/46 pairs, 2.0/2.8
  mm; sprint: everything on the front of the hip goes into the lifted thigh: garter metal 22.6/15.5 mm, belt 13.8/17.5,
  belt loops 15.2/17.3, hearts 8.8/17.5, fly 15.9/4.8, shorts 15.0/14.2 (body self 1121/157; fault 7). The hearts also
  cross each other in every loop (126-227 pairs), the small heart sinking into the large one.

## Fit

- Which pieces hang and which are skin tight: the crop top is snug knit hung from the shoulders and meant to span the
  cleavage (inventory row 1); the shorts fit the hips and seat; the belt is pulled round the hips; the hearts, D-rings
  and charms hang; the garter straps are taut; the thigh bands are tight.
- Where each hanging or taut piece leaves the body and what it bridges (hull depth, mm, on the trunk with the arms
  removed): crop top median 5.1 mm off the skin (p95 13.0), 11% of it more than 5 mm inside the tape line: between
  the breasts 14.8 mm (z 1.38-1.40) and down the spine groove 15.0 mm (z 1.35; 11 at 1.30): it follows both hollows
  where a knit pulled round the body bridges them (fault 2). The shoulder straps read 20-24 mm inside at z 1.55, on the
  slope from neck to shoulder they rest on: right as it is. Belt on or outside the line (deepest -7.8 mm), 13.7 mm off
  the skin, 4.5 mm over the shorts. Shorts, back centre: 11-15 mm off the skin; inside the line by 0.5-3.7 mm from z
  1.00 up, 6.4 mm at 0.98 and 18.2 mm at 0.96 where the seat seam turns into the crotch (fault 6). The garter strap
  stands 10-20 mm off the shorts and thigh between the heart and the band, taut.
- What each skin-tight piece shows of the form under it: thigh bands 4.4 mm off the skin (p5 2.3, p95 5.5), level.
  The shorts show the seat's cleft and the crotch from below (fault 6).
- Ease, length and where the edges fall: crop top hem at z 1.27-1.28, above the navel; shorts top at 1.163 front and
  1.176 back, 20 mm above the belt; leg hems at z 0.90-0.94; thigh bands 42 mm tall at z 0.75-0.79.

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Crop top (HO_CropTop) | snug, hung from the shoulders | its own stretch; the shoulder straps | under the mascot patch (the patch's edge lies on it, 339 mm: sewn) | one sheet: 2% with a back layer, 0.5 mm (fault 1) | raw: neck and back scoop 943 mm, hem 678, armholes 574 and 573; thin side slivers stand off at the underarms and hang below the hem at the sides; front strap wider than the back strap, a step at each shoulder seam (fault 8) | - |
| Mascot patch | tight | sewn on (edge on the top) | over the crop top | flat plate, no back layer | closed on the top, but a stiff plate: its upper and lower edges sink into the top and its sides stand off it (fault 10) | - |
| Shorts (HO_Cutoffs) | fitted | the belt; its own fit at the hips | under the belt, pockets, yoke, fly, back pockets, loops, fringe | one sheet: 6% with a back layer, 1.3 mm | waist edge raw, 724 mm, standing 20 mm above the belt, no waistband or button (fault 5); leg edges raw under the fringe band | - |
| Pocket edges, coin pocket, fly, yoke, back pockets | tight | sewn (each edge on the shorts: 642, 209, 238, 905, 833 mm) | over the shorts | patches laid on the cloth; fly 26% back layer, the others none; back pockets flush with the seat, no double thickness (fault 11) | closed on the shorts | - |
| Pocket bags (behind the heart cut-outs) | tight | the shorts round the cut-out | under the shorts | one sheet each | two raw loops, 148 mm, hidden behind the shorts | - |
| Fringe (leg hems) | hangs | sewn along the leg's cut edge (1224 mm on the shorts) | over the leg edge | one flat band, no back layer; the threads are painted (alpha test), so in clay it reads as a neat turned-up cuff | raw: one loop a leg, 597 mm; 2 "cord ends" are the band's own corners | - |
| Belt | pulled round the hips | the buckle; the loops | over the shorts; under the loops, eyelets, buckle | one sheet: 2% with a back layer, 2.7 mm | raw both edges, one loop 1885 mm (fault 9) | the tail lies past the buckle with no holes for the bars and stops short of a loop (fault 9) |
| Buckle | rigid | the belt | over the belt | closed, 4.4 mm (99%) | closed | its two bars stand forward past the frame instead of passing through the tail (fault 9) |
| Eyelets | rigid | on the belt | over the belt | flat rings laid on it, no back layer | closed on the belt (1011 mm) | - |
| Belt loops (HO_Loops) | tight | sewn to the shorts | over the belt | one sheet each, 3% back layer | raw, 7 loops; the front loop that carries the D-ring stops square above its bar (fault 3) | - |
| D-ring (HO_GarterMetal) | hangs | the belt loop, without wrapping it (fault 3) | over the shorts | frame, 2.7 mm | - | - |
| Small and large hearts | hang | the small heart touches the D-ring at most, nothing through it; the large heart sits on the small one | over the shorts; in every loop the small heart sinks into the large one (126-227 pairs) | closed solids (the check's 5% is their depth, 8-18 mm, past its reach) | closed | - |
| Garter straps (2) | taut | top end butts the large heart (1.9 mm) | over the shorts' leg and the thigh, standing off both | one sheet, no back layer, 26 mm wide, its outer face toward the body (fault 3) | raw, two loops 566 mm | bottom end 3.1 mm from the O-ring, not round it (fault 3) |
| Sliders (2 per strap) | rigid | laid on the strap, open frames | over the strap | 1.5-2 mm frames, open at the back | open against the strap | - |
| Thigh bands (2) | tight | its own stretch | under the O-ring and the back slider | one sheet, no back layer, 42 mm tall (fault 4) | raw, two loops 984 mm | front ends cut square either side of the O-ring, 4-8.7 mm short of it (a 5.7 mm gap); the ring stands 9.6 mm off the skin, the band 4.4 (fault 4) |
| O-ring, charm ring, heart charm | hang | the band ends butt the O-ring; the charm ring and the charm hang with gaps between them | over the thigh | closed | closed | the heart charm (fault 3) |
| Back slider on the thigh band | rigid | laid on an unbroken band | over the band | frame | - | adjusts nothing (fault 4) |

Construction check (`construction-check.json`), 26 warnings, each answered in the table: the crop top, shorts, belt,
loops, garters, fringe and pocket bags as single sheets with raw edges (faults 1, 3, 4, 5, 9); the patches (mascot,
coin pocket, yoke, back pockets, pocket edges) report no back layer because they are laid on the cloth, their edges
closed on it: right as patches, apart from the back pockets' missing edge thickness; the eyelets likewise; the hearts'
"5%" is their depth beyond the check's 8 mm reach; the garter metal's 12 open loops are the sliders' open backs; the
garters' 4 "cord ends" are the band ends short of the O-ring (fault 4); the fringe's 2 are its band corners; the crop
top's and shorts' hull warnings are answered under Fit.

Faults (OPEN: none fixed, the outfit passed in game as it is; most visible first):
1. The crop top is one sheet, 0.5 mm, with every edge raw: neck, back scoop, armholes and hem. Inventory row 1 had a
   wide hem band. A knit top has a bound neck and armholes and a band or turned hem. The slivers at the underarms,
   standing off the body and hanging below the hem at the sides, are its raw side edges.
2. The crop top follows the hollow between the breasts (14.8 mm inside the tape line) and the spine groove (15 mm),
   where a knit pulled round the body bridges both. (The reviewer judged the front sound from the pictures; the
   measurement says otherwise.)
3. The garter assembly connects only in projection: the strap's top butts the large heart and its foot stops 3 mm
   short of the O-ring; the belt loop stops above the D-ring's bar; the small heart touches the D-ring with nothing
   through it; the charm ring and heart charm hang with gaps. The strap is a single sheet facing the body.
4. The thigh band is a single sheet cut square either side of the O-ring (no loop round it), and its back slider lies
   on an unbroken band: no opening, nothing adjusted.
5. The shorts have no waistband and no button: the waist edge is a raw single sheet standing 20 mm above the belt.
6. The shorts' seat dips into the cleft at its foot (6.4 mm at z 0.98, 18 mm at 0.96) and the crotch shows the body's
   shape from below; denim bridges the cleft and has a crotch seam of real width. Minor: low and between the legs.
7. Rigid hardware on the front of the hip sinks into the lifted thigh in the sprint (garter metal 22.6 mm, hearts
   17.5, belt and loops 14-17). Hanging hearts would swing clear. Mostly the pose's (the body crosses itself there
   1121 times in the human sprint); seen at speed only.
8. The crop top's front strap is wider than its back strap: a step at each shoulder seam.
9. The belt is a single sheet with raw edges; the buckle's bars stand forward instead of passing through holes in the
   tail, and the tail stops short of a loop.
10. The mascot patch is a stiff plate whose edges sink into and stand off the top, not a sewn patch.
11. The back pockets are flush with the seat, without the double denim's edge.

## Opening

The crop top pulls on over the head (stretch knit, no fastening). The shorts have a fly strip but no waistband or
button (fault 5), so how they close is not shown; the zip, if any, is painted. The belt opens at the buckle, though
its tail does not pass the bars (fault 9). The thigh bands have no opening: as elastic they would step on over the
foot, but the back slider suggests a fastening that is not there (fault 4).

## Independent review

2026-12-06, the garment-reviewer agent, the 68 renders of 1.0.0.25 (`renders-1025/`) and the source picture. Its faults,
and what was done (nothing is changed yet; each waits for the user):
1. Leg hems read as a neat turned-up cuff, not a fringe. The fringe is a flat band whose threads are painted (alpha
   test), which clay cannot show; the user saw the fringe in game. Put to the user only if the in-game look disagrees.
2. Crop top has no inner layer or finished edges. Confirmed: fault 1.
3. Garter straps show only as a hairline from the front: the outer face is turned toward the leg. Confirmed as a single
   sheet facing the body (fault 3); it draws in game because the item is two-sided.
4. Back pockets flush with the seat. Confirmed: fault 11.
5. Front strap wider than the back strap, a step at the shoulder. Confirmed: fault 8.
6. Thin crop-top strips stand off at the underarms and hang below the hem at the sides. Confirmed: fault 1.
7. The belt loop stops square above the D-ring. Confirmed: fault 3.
8. Gap between the D-ring and the small heart. Confirmed: fault 3.
9. The garter strap's top joins neither heart nor ring. Confirmed (it butts the heart, 1.9 mm): fault 3.
10. Thigh band ends cut square at the O-ring. Confirmed: fault 4.
11. Gaps between the O-ring, charm ring and heart charm. Confirmed: fault 3.
12. Back slider on an unbroken band, no opening. Confirmed: fault 4.
13. Buckle bars stick forward, tail has no holes and stops short of a loop. Confirmed: fault 9.
14. Mascot patch a stiff plate. Confirmed: fault 10.
15. Shorts follow the cleft and the crotch. Measured: fault 6, smaller than it looks (0.5-3.7 mm above z 1.00).
Could not judge: the inside of the shorts, the heart cut-outs' edges, a waistband button under the buckle (none: fault
5), the strap through its sliders, and slack in the straps when she moves (pose checks above).
Differences from the source it listed: a D-ring where the source has a snap hook; two bars where the source has one
prong; cut-out hearts where the source has embroidered ones (the user's choice, 2026-11-30); straight legs where the
source's flare; the mascot a little lower; sliders higher on the strap.
