# Garment review: Hello Owlie Top and Shorts

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit hello-owlie-top --stamp`.

Build 1.0.0.26 (this item 1.0.0.7), 2026-12-06. The live build 1.0.0.25 (item 1.0.0.6) passed in game on half-elves,
elves, drow, humans and tieflings before the garment review existed. Its after-the-fact review found 11 faults; the
user asked for four fixes before the Body Type 2 refit ("proceed with 1-4", 2026-12-06): the crop top lined and bound
with a hem band, the garter hardware with real joins and thickness, a button on the shorts (and fault 5 corrected: the
waistband was there all along), and the boots' cuff (the boots' audit). Those are done in this build. The other
faults stay OPEN for the user's word; two of the reviewer's points are questions for the user (Faults, below).

Evidence: `construction-check.json` (`check_garment.py --construction`, `--hanging HO_CropTop,HO_Cutoffs,HO_Belt`),
`renders-1026/` (92 views of 1.0.0.26, `tools/render_hello_owlie_garment_review.py item=top`, with views that hide
pieces and cut-away sections coloured by region), `audit-poses-HUM_F.json` and `audit-poses-ELF_F.json` (the human's
and the elf's idle, walk, run and sprint, 8 frames each, plus the synthetic poses on the human;
`tools/check_hello_owlie_poses.py`), `stage3-crop-top.json`, `stage3-garters.json`, `stage3a-shorts-details.json`, and
measurements on the workbench pieces (2026-12-06).

The renders cull back faces; this item draws both sides in game (`CHAR_BASE_AlphaTest_2S`).

Build 1.0.0.28, 2026-12-07: the belt's eyelets run through the maker's badge (the user: "I'd prefer the rivet holes
punching through the badge"). Six eyelets added in the gap the badge left, the same rings as the rest
(`tools/create_hello_owlie_shorts_details.py`); every old eyelet is where it was (0 mm) and nothing else in the mesh
changed. Seen: `eyelets-through-badge/badge.png`. The rest of this review stands.

## Design

- What it is, in plain words: a scoop-neck knit crop top, lined, with bound neck and armholes, a hem band and a
  mascot patch on the chest; white denim cutoffs with a 40 mm waistband and a button, a fly, front pockets, a back yoke,
  back patch pockets, two small heart cut-outs with pink behind, and frayed leg hems; a pink belt with two rows of
  eyelets and a two-bar buckle; and on each side a garter: a denim tab riveted over the front belt loop's end and
  folded round a D-ring's bar, a small heart on an eye pin from the D-ring, a large puffy heart on an eye pin from the
  small heart's tip, the strap riveted to the back of the large heart and running down the front of the thigh through
  two wire keepers to an O-ring, round it and back up over itself; the elastic thigh band turned round the O-ring's
  side wires and riveted; a small ring and a heart charm under the O-ring.
- Its part of the costume: the top half, the camp clothes; worn alone or under the jacket (the item Hello Owlie Top,
  Shorts and Jacket is this item plus the jacket). The garters end on the thigh, not in the boots: the two halves
  meet at the bare leg.
- Could it be cut and sewn; what each piece is made of: the crop top is stretch knit with a knit lining and rib
  binding, the shorts denim, the belt leather, the straps and thigh bands elastic, the rings, keepers, rivets and eye
  pins metal, the hearts moulded. The crop top and the garters are now made as they would be; the belt, belt loops and
  back pockets are still single sheets (faults 9, 11, 13).
- Would a garment designer do it this way; what each piece is for: the top covers; the shorts cover; the belt holds
  the garters; the garters, hearts and charms decorate (the straps hold nothing up, as on a fashion garter). The
  garter's load runs D-ring, small heart, large heart, strap, as in the source picture; the reviewer would hang the
  strap from the D-ring instead (question A, below).
- When she moves, what keeps each resting or lapped piece in place: every piece is on the body's weights. The hearts
  blend from the tab's weights to the strap's by height, so they ride the thigh as it lifts; the hardware near each
  ring takes the ring's weights. In the game's loops, human and elf (deepest vertex inside the body): idle and walk 0
  on the human; the elf's crop top 6.8 mm idle and 4.1 walk at her side under the arm, where her own arm enters her
  side (5.3 and 2.8 in 1.0.0.25: the lining and binding add depth); run, the large heart's back 5.1/5.8 mm into the
  lifting thigh (2.0/4.1 before), inside the heart's own 18 mm depth, so nothing shows through it; sprint: everything
  on the front of the hip goes into the lifted thigh: the garter tab 27.4/25.3 mm, metal 21.5/25.7, belt 13.8/17.5,
  loops 15.2/17.3, hearts 18.7 (elf), shorts 15.0/14.2 (fault 7: the body crosses itself 1121 times in the human
  sprint). The eye pins' stems sit in the hearts by design (225 crossing pairs at rest, declared in
  `tools/export_hello_owlie.py`).

## Fit

- Which pieces hang and which are skin tight: the crop top is snug knit hung from the shoulders and meant to span the
  cleavage (inventory row 1); the shorts fit the hips and seat; the belt is pulled round the hips; the hearts, D-rings
  and charms hang; the garter straps are taut; the thigh bands are tight.
- Where each hanging or taut piece leaves the body and what it bridges (hull depth, mm): the crop top median 4.9 mm
  off the skin; p95 8.6 mm inside the tape line, 11% past 5 mm: between the breasts and down the spine groove it still
  follows both hollows (fault 2); its deepest, 27.2 mm at the shoulder (x -99, z 1.54), is the strap on the slope from
  neck to shoulder it rests on, right as it is. The belt on or outside the line, 13.7 mm off the skin, 4.5 mm over the
  shorts. The shorts' seat dips into the cleft at its foot (fault 6). The garter strap stands 10-20 mm off the shorts
  and thigh between the heart and the band, taut.
- What each skin-tight piece shows of the form under it: the thigh bands rest on the thigh (4.4 mm off the skin,
  level; the reviewer read the section as sound). The shorts show the seat's cleft and the crotch from below
  (fault 6).
- Ease, length and where the edges fall: crop top hem band 27 mm deep, its foot at z 1.276; shorts waistband top at
  1.163 front and 1.176 back, 20 mm above the belt; leg hems at z 0.90-0.94; thigh bands 42 mm tall at z 0.75-0.79.

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Crop top (HO_CropTop) | snug, hung from the shoulders | its own stretch; the shoulder straps | under the mascot patch (sewn, its edge on the top, 339 mm) | knit and lining, 100% with a back layer, 1.2 mm; binding 2.6 mm; hem band 2.4 mm | neck, back scoop and armholes bound (8 mm binding over the edge, its lip closed); hem band 27 mm, folded; no raw edges | - |
| Mascot patch | tight | sewn on (edge on the top) | over the crop top | flat plate, 1.6 mm proud, no back layer | closed on the top, but a stiff plate: its upper and lower edges sink into the top and its sides stand off it (fault 10) | - |
| Shorts (HO_Cutoffs) | fitted | the belt; its own fit at the hips | under the belt, pockets, yoke, fly, back pockets, loops, fringe | 6% with a back layer, 1.3 mm; the waistband's top turned in 8 mm (the reviewer's section: solid, closed at the top) | waistband's top turned, its inner end (724 mm) inside the shorts; leg edges under the fringe band | - |
| Button | rigid | its shank, 1.6 mm into the waistband | over the waistband at the centre front, 116.1 cm | a turned metal button, 12 mm across, 3.1 mm proud | closed | - |
| Fly (HO_Fly) | tight | sewn (its edge on the shorts, 238 mm) | over the shorts: the fly's lap | 26% back layer | closed on the shorts; the stitching painted | no opening under it (question B) |
| Pocket edges, coin pocket, yoke, back pockets | tight | sewn (each edge on the shorts: 642, 209, 905, 833 mm) | over the shorts | patches laid on the cloth; back pockets flush with the seat, no double thickness (fault 11) | closed on the shorts | - |
| Pocket bags (behind the heart cut-outs) | tight | the shorts round the cut-out | under the shorts | one sheet each | two raw loops, 148 mm, hidden behind the shorts | - |
| Heart cut-outs | - | cut in the shorts' front | over the pocket bags | - | raw cut; the denim puckers at the lower edge (fault 12) | - |
| Fringe (leg hems) | hangs | sewn along the leg's cut edge (1224 mm on the shorts) | over the leg edge | one flat band; the threads are painted (alpha test), so in clay it reads as a neat turned-up cuff | raw: one loop a leg, 597 mm | - |
| Belt | pulled round the hips | the buckle; the loops | over the shorts; under the loops, eyelets, buckle | 2% with a back layer, 2.7 mm | raw both edges, one loop 1885 mm (fault 9) | the tail stops short of a loop (fault 9) |
| Buckle | rigid | the belt | over the belt | closed, 4.4 mm (99%) | closed | its two prongs stand forward past the frame instead of passing through the tail (fault 9) |
| Eyelets | rigid | on the belt | over the belt | flat rings laid on it | closed on the belt (1011 mm) | - |
| Belt loops (HO_Loops) | tight | sewn to the shorts | over the belt | one sheet each, 3% back layer | raw, 7 loops; the side loops stand off and rise above the waistband (fault 13) | the front loops' ends under the garter tabs |
| Garter tab (HO_Garters 46) | tight, then hangs | a rivet through both its layers and the belt loop's foot, 2.5 mm under its top | over the loop's end: its top 3 mm flat on the loop (0.5-0.7 mm off), its 8 mm lap covering the loop's cut end, where the loop's foot curves back up to 2.9 mm behind it | denim, two layers folded round the D-ring's bar, 1.8 mm each | closed; its two ends together under the rivet | folded round the D-ring's bar |
| D-ring | hangs | the tab's fold round its bar | over the shorts | closed wire, 2.6 mm | closed | - |
| Eye pins (3 a side) | hang | each eye through the ring or eye above it, square to it; each stem set 3 mm into its heart | - | closed wire, 1 mm | closed | stems inside the hearts (by design) |
| Small and large hearts | hang | their eye pins | over the shorts; the large heart 19-20 mm off the cloth | closed solids (the check's 24% is their depth, past its reach) | closed | - |
| Garter straps (2) | taut | riveted to the back of the large heart (the rivet's head on the strap's back, shown with the hearts hidden) | over the shorts' leg and the thigh, standing off both | a closed bar, 96% with a back layer, 2.0 mm | closed | round the O-ring's top wire and back up over itself through the lower keeper, its end 8 mm past it |
| Keepers (2 per strap) | rigid | round the strap | over the strap | closed wire frames round one turn (91 cm) and two turns (81 cm) | closed | - |
| Thigh bands (2) | tight | their own stretch | under the O-ring's side wires | a closed bar | closed | each end round an O-ring side wire, back over itself, riveted |
| O-ring, charm ring, heart charm | hang | the bands and the strap; the charm ring through the O-ring's bottom wire; the charm on it by its bail | over the thigh | closed | closed | the heart charm |

Construction check (`construction-check.json`), 18 warnings, each answered: the crop top's hull (under Fit; its
thickness and edges now pass); the shorts' thickness and open loops (the waistband's turned inner end and the leg
edges under the fringe, hidden); the patches (mascot, coin pocket, yoke, back pockets, pocket edges, eyelets) report
no back layer because they are laid on the cloth, their edges closed on it: right as patches, apart from the back
pockets (fault 11) and the mascot (fault 10); the pocket bags' raw loops (hidden behind the shorts); the fringe band
(painted threads); the belt's raw edges and the loops' raw ends (faults 9 and 13). The garters, garter metal and
hearts now pass: closed, thick, no raw edges.

## Opening

The crop top pulls on over the head (stretch knit, no fastening). The shorts close with the waistband button over the
fly's lap; the opening under the lap is not modelled (question B). The belt opens at the buckle, though its prongs do
not pass through the tail (fault 9). The thigh bands are elastic and step on over the foot.

## Faults

Fixed in 1.0.0.26 (2026-12-06, the user's "proceed with 1-4"):
1. The crop top was one 0.5 mm sheet with every edge raw. Now it is knit with a lining (1.2 mm), its neck, back scoop
   and armholes bound with an 8 mm binding (2.6 mm), and a 27 mm hem band (2.4 mm). The raw side slivers are gone.
3. The garter assembly connected only in projection. Now every join is made: the tab riveted over the belt loop's end
   and folded round the D-ring's bar; eye pins through the D-ring and through each other, square to each other, their
   stems in the hearts; the strap riveted to the large heart, looped round the O-ring and back through its keeper; the
   strap a closed bar, its face outward.
4. The thigh band was a single sheet cut square at the O-ring, with an adjuster that adjusted nothing. Now it is a
   closed elastic band turned round the O-ring's side wires and riveted; the adjuster is gone.
5. Corrected: the shorts always had a 40 mm waistband with its top turned 8 mm in (the 1.0.0.25 review misread it as
   a raw edge). A 12 mm button now sits at its centre front, its shank in the denim.
8. The step at each shoulder seam where the front strap was wider than the back went with the raw edge: the binding
   runs evenly over the shoulder (`close-croptop-shoulder-from-above`); the reviewer no longer reports it.

OPEN (passed in game as they are; for the user's word, most visible first):
2. The crop top follows the hollow between the breasts and the spine groove, where a knit pulled round the body
   bridges both.
9. The belt is a single sheet with raw edges; the buckle's prongs stand forward instead of passing through holes in
   the tail, and the tail stops about 5 cm short of a loop.
10. The mascot patch is a stiff plate whose edges sink into and stand off the top, not a sewn patch.
14. The shorts' cut: a narrow crotch strip with no inseam; the leg openings rise to it and the turn-ups taper to
    nothing there (garment-reviewer, 2026-12-07; "Crotch and seat").
    Left as it is (the user, 2026-12-08, with the fork groove and Body Type 2's elf-sprint bulge touch): "none of
    these are worth addressing. if a player brings it up I'll look at correcting it".
13. The side belt loops stand away from the body and rise above the waistband's top; the loops are single sheets with
    raw ends.
12. The heart cut-outs have a raw edge and the denim puckers at the lower edge of her left one.
11. The back pockets are flush with the seat, without the double denim's edge.
6. FIXED 2026-12-07 (the user: "Yes fix the crotch for both"): the shorts' seat dipped into the cleft at its foot and
   the front followed the body's crease in a V; both now span ("Crotch and seat", below).
7. Rigid hardware on the front of the hip sinks into the lifted thigh in the sprint (tab 27 mm, metal 21-26, belt and
   loops 14-17). Mostly the pose's (the body crosses itself 1121 times in the human sprint); seen at speed only.

Questions for the user (reviewer's faults read differently):
- A. The garter's load path. The reviewer would fold the strap through the D-ring and hang the hearts as charms, and
  read the source that way. The source picture shows the chain as built: belt loop, D-ring, a small framed heart, the
  large heart, and the strap coming out from under the large heart. Built as the source shows.
- B. The fly has a lap and a button but no opening or zip under the lap. A fly's zip and shield sit hidden under the
  lap; its stitching is painted. Modelling the opening means cutting the shorts' front under the fly.

## Independent review

2026-12-06, the garment-reviewer agent, the renders of 1.0.0.26 (`renders-1026/`) and the source picture, in four
rounds: the full set, then the views it asked for (pieces hidden, sections by region), then the tab twice after it
was changed. Its findings, and what was done:
1. The crop top's neck, armholes and hem are bound and it has real thickness (section): sound (fault 1, fixed).
2. The waistband has real depth, closed at the top, the button's shank in it (section): sound (fault 5, corrected).
3. The thigh band rests on the thigh with a finished edge, its ends riveted round the ring: sound (fault 4, fixed).
   It withdrew the stand-off it first read at the band's back.
4. The strap folds back round the O-ring through its keepers; the charms and straps hang straight: sound (fault 3).
5. The garter tab first hung 1.4 mm under the belt loop, then caught only a sliver of the loop's square end, then lay
   over the loop with nothing fastening it. Fixed: an 8 mm lap over the loop's end and a rivet through it. Its last
   word: "sound"; a nit left, the tab's two cut ends stand slightly apart at the top under the rivet.
6. The binding shaded as a sawtooth at the step from the body (the first round): fixed with a 3 mm ramp.
7. The strap hangs from the hearts' eye pins; a maker would fold it through the D-ring. Question A (the source shows
   the chain as built).
8. The fly has no opening under its lap. Question B.
9. Still standing from 1.0.0.25: the mascot patch (fault 10), the back pockets (11), the heart cut-outs' raw edge and
   pucker, their backing "with no job" (12; the pink behind the hearts was the user's choice, 2026-11-30), the
   buckle's prongs and the belt's tail (9), the side belt loop (13), the seat and crotch (6), and the leg hems read as
   clean cuffs (the fringe threads are painted; the user saw them in game).
Could not judge: the leg hem's construction (the section showed the thigh, not the cut; the fringe is one band sewn
on the leg edge, its threads painted), whether the crop top's outer and inner faces are separate layers (they are:
tags 40 and 45, `stage3-crop-top.json`), and the bar tack under the rivet (texture).
Differences from the source it listed: the crop top's colour (dyed in game), the thigh bands twice the source's width
(the pack's 3.4 cm read), the shorts' legs closer to the thigh, heart cut-outs where the source has small embroidered
motifs (the user's choice, 2026-11-30), the square ring on the band (as in the source).

## Crotch and seat (fault 6), 2026-12-07

The user: "Yes fix the crotch for both. The male genitalia should be evident in such tight shorts". `tools/fit_hello_owlie_crotch.py`
on `hello-owlie.blend` and `hello-owlie-mdtest.blend` (identical shorts), then `skin_hello_owlie.py --items=top`.
Evidence: `renders-crotch/` (92 views plus six `close-crotch-*` views of the shorts alone), `construction-check.json`,
`audit-poses-HUM_F.json`, `audit-poses-ELF_F.json`, `projects/hello-owlie/review/stage4-weights.json`.

- What was wrong, measured: in horizontal sections the front dipped in a V at the centre from 10 to 40 mm above the
  crotch's lowest point (up to 33 mm inside the span across it), following the body's own notch; the seat's foot dipped
  into the cleft (20 mm). Front-to-back sections showed the gusset itself was right.
- The fix: the front and back panels are read as height fields and each row comes out to its convex hull across the
  centre line (the tape line), in six passes, never past it. Rows through the fork, where a ray down the centre line
  passes between the thighs, are left: there the front really turns into the gap (spanning them pulled the walls into
  a cupped dimple). The hems hold still (the fringe is sewn on them); the moved cloth is relaxed. The shorts moved up to
  13.4 mm (335 vertices); fly, back pockets and yoke ride the panel (up to 3.7 mm).
- After: no V at the front, the seat spans the cleft to the hems (`close-crotch-front`, `-back`, `-backbelow`); what is
  left at the bottom is the fork itself, the cloth turning in between the thighs.
- Checks: 0 faces through the body, smallest gap 1.97 mm (unchanged); between pieces only the 8 fringe faces on the
  hem that were there before; construction check 0 fail, 18 warn, 19 ok (unchanged). Synthetic poses: walk 631, stride
  922, sit 2255 crossing pairs (1.0.0.26: 636, 906, 2239). Loops: unchanged but the sprint, where the lifted thigh
  meets the front of the shorts (fault 7): human 15.0 -> 16.1 mm, elf 14.2 -> 15.7.
- Independent review (garment-reviewer, `renders-crotch/`, the source picture, one line): it still reads "a groove at the
  bottom of the fly" and the seat "at the bottom" following the cleft. Both are the fork rows, left on purpose (above).
  New, about the cut, not this fix: the crotch is a narrow strip with no inseam, the leg openings rise in a curve to
  meet it and the turn-ups taper to nothing there; a maker would give a flat crotch several cm wide and a 3-5 cm
  inseam so the leg openings stay level (fault 14, for the user's word: it means recutting the shorts, and with it
  their UVs and maps). Repeated from before: back pockets flush (11), patch edge (10), heart cut-outs (12), the fly
  without an opening (question B).

## Body Type 2 (HUM_M), stage C, 2026-12-07

The same item carried to Body Type 2 (`projects/hello-owlie/review/body-type-m-plan.md`; the user: "Independent
reviewer acceptance is encouraging. Proceed"). `reference/game/workbench/hello-owlie-m.blend` is now made in one run of
`tools/refit_to_body.py` carrying the boots and this item from `hello-owlie-mdtest.blend` (options and numbers:
`body-type-m-refit.json`; the boots come out identical to stage B, 0.0000 mm), then two corrections,
`tools/fit_hello_owlie_garter_ends.py` and `tools/fit_hello_owlie_top_m.py`, then `skin_hello_owlie.py --items=top,boots`.
Evidence: `body-type-m-C1/` (92 views, `render_hello_owlie_garment_review.py item=top`, the close-ups following the
garment), `body-type-m-C1-compare.png` (Body Type 1 above, 2 below), `body-type-m/construction-check.json`,
`body-type-m/audit-poses-HUM_M.json` and `audit-poses-ELF_M.json`, `projects/hello-owlie/review/stage4-weights-HUM_M.json`,
and measurements on the workbench.

**How it was carried.** The cloth by the body map, smoothed over 8 mm and pushed back to its own clearance
(`--spatial --body-clear`); the shorts' waist facing as a layer on the shorts (`--layers=HO_Cutoffs:4`: one face
crossed the waistband otherwise); belt and garter straps keep their width (`--ribbons`); pockets, fly, yoke, fringe on
the shorts, loops on belt and shorts, eyelets and buckle on the belt; the garter metal and hearts rigid and carried on
the strap they are threaded on (on the body's field the hanger's metal crossed the strap in 320 faces). The patch is
carried as cloth on the knit (held rigid it cut the flatter chest, 385 faces). Then:
- the garters' ring ends (`fit_hello_owlie_garter_ends.py`): the elastic band, carried round the thicker thigh (22 mm
  wider), grew and pulled its looped ends 3 mm off the rigid O-ring (206 faces through it). Each end now moves from its
  Body Type 1 places as a hinge: ring, strap's turned end and charm as one solid, each loop and its rivet turned about
  its own side wire (8 deg) to meet the carried band, blended back over 35-50 mm (strap 55-70); the lower keeper takes
  the strap's motion; the whole end lifted 2 mm along the ring's normal so the keeper's back wire clears the thigh.
- the crop top (`fit_hello_owlie_top_m.py`): the hem kept the bust's lower curve, 16 mm higher at the front; it is
  levelled at Body Type 1's distance over the navel (93 mm: navel 1.176 -> 1.219 m), the shift smoothed round the body
  and faded out 60 mm above the band, the gap off the body restored as a smoothed field. The patch, grown with the knit
  to 72.9 x 104.5 mm, is scaled back to Body Type 1's 66.5 x 91.0 on the chest and laid over the knit by the knit's
  height under it.
At rest every piece is clear of the body (smallest gaps: crop top 0.65 mm, garters 1.31, garter metal 1.70, shorts
2.61) and of each other, but for the declared crossings: the button's shank in the waistband (82 pairs) and the eye
pins' stems in the hearts (150).

### Design (Body Type 2)
- What it is and its part of the costume: unchanged (Design, above): the top half, the camp clothes; the same design
  on the masculine body, as the plan says (question 1), not a men's cut.
- Could it be made, what each piece is for: unchanged; every piece, count and size kept. Hardware keeps its size
  (rigid); the patch is 66.5 x 91.0 mm as on Body Type 1; the belt keeps its width and eyelet count, longer round the
  hips; the straps keep their width, top 106.9 cm and foot 79.6 cm (Body Type 1 104.6 and 78.4).
- When he moves (the game's loops, deepest vertex inside the body; Body Type 1 in brackets, which passed in game):
  human idle, the crop top 5.9 mm at the side under the arm, where the arm enters the side (0); elf idle 6.9 (6.8);
  walk 1.8 / 5.6 (0 / 4.1); run, the large heart 6.4 / 8.6 into the lifting thigh (5.1 / 5.8), inside its own 18 mm;
  sprint: the hearts 28.8 / 28.4 (9.7 / 18.7), garters 6.9 / 13.0 (27.4 / 25.3), metal 15.7 / 12.1 (21.5 / 25.7), shorts
  10.4 / 11.4 (15.0 / 14.2), belt 17.6 elf (13.8 / 17.5): fault 7, the lifted thigh crossing the front of the hip.
  The same class and size as Body Type 1; not changed [mine], to be seen in game.

### Fit (Body Type 2)
- What hangs and what is tight: unchanged.
- Hull depth: at the front the knit now bridges the sternum (front centre 2.3 mm outside the tape line): the chest half
  of fault 2 is gone. At the back it follows the spine's groove between the shoulder blades, deepest 20.0 mm at 1.44 m
  (Body Type 1 15.0): the back half of fault 2, open for the user's word. The construction check's deepest, 22.5 mm,
  is that point. The knit shows the chest's form, the nipples included, as it shows the bust on Body Type 1.
- Hem: level, its foot at 1.309-1.314 m all round, 93 mm over the navel (Body Type 1 1.269-1.271, 93 mm).
- Shorts: room at the crotch, smallest gap 3.4 mm, median 9.5 within 30 mm of the centre line (Body Type 1 2.8, 9.4);
  the crotch from below follows the crease as on Body Type 1 (fault 6). Leg hems at 0.93 m (0.91).
- Belt: on the tape line (8.6 mm outside), 17.7 mm higher at the back than the front, as on Body Type 1 (18.3).
- Thigh bands: level on the thigh, 1.3 mm off the skin at least; straps taut.
- Joints: unchanged; the knee is below the band.

### Construction (Body Type 2)
The rows of the Body Type 1 table hold unchanged: the same pieces, joins and finishes, carried. The ring ends were put
back together as built (loops round the side wires, rivets through both layers, strap round the top wire and back up
through the lower keeper). `body-type-m/construction-check.json`: 0 fail, 18 warn, 19 ok, the same checks as Body Type
1's, each answered there (patches on the cloth, the shorts' turned waistband, the fringe, faults 9, 10, 11, 13). The
patch now lies on the knit as a sewn patch would (fault 10's plate edges no longer sink in or stand off).

### Opening (Body Type 2)
Unchanged.

### Independent review (Body Type 2)
2026-12-07, the garment-reviewer agent, the 92 renders of `body-type-m-C1/` beside fresh Body Type 1 renders of the same
views and the source picture, without this record. It called three findings new on Body Type 2; checked on the mesh:
1. The shoulder straps sit near the outer point of the broader shoulders and could slide off. Measured: the strap's
   centre is at the same share of the way to the shoulder joint as on Body Type 1 (0.67, Body Type 1 0.66: x 137 of 204
   mm, 101 of 152), but Body Type 2's shoulder top is broader and flatter, so its outer edge is about 25 mm from where
   the shoulder turns down (Body Type 1 about 57). A design point: for the user (bring the straps 15-20 mm in toward the
   neck, or keep the proportion). The user: "I'll go with your recommendations as long as it looks natural". Done
   (`fit_hello_owlie_top_m.py` step 3): the top's upper part slides 18 mm toward the neck over each shoulder, fading
   out 120 mm below the strap's top and within 30-80 mm of the centre line, then back to its gap off the body (a
   smoothed field). The strap's centre is now 122 mm out (was 137), its outer edge about 39 mm from where the
   shoulder turns down; the neckline and armholes narrow with it. 0 crossings, crop top 0.65 mm off the body at
   least, the loops unchanged (idle 5.9 / 6.9 mm at the armpit), construction check the same. Renders redone.
2. The patch "partly sunk", edges fading: not so. Its face stands 1.52-1.62 mm over the knit all round (Body Type 1
   1.58-1.62); on the flatter chest the clay light gives its edge less shadow. Not changed.
3. The front hem "ripples" seen from above: the hem's fold is smooth across the front, 3 mm off the body and 10 at the
   centre line (Body Type 1 3 and 9); the waviness from above is the knit's outline over the bottom of the pecs and the
   ribs, which a snug knit shows. Not changed.
Shared with Body Type 1 (OPEN faults there, for the user's word): the garter strap's top held by the eye pin (question
A), the seat in the cleft and the crotch in the crease (fault 6, the crotch a little narrower here), the belt tail and
buckle prongs (fault 9), the heart cut-outs (fault 12). Could not judge: back pockets, pocket bags, the fly, the
armhole lining's thickness (sections too oblique), nipples under a textured knit. Differences from the source: as Body
Type 1's, plus a neckline closer to a V on the broader chest.

Second pass, 2026-12-07, after the straps moved in (the same agent brief, fresh, the redone renders): the straps "sit
on the slope of the shoulder muscle and would stay up"; the neckline and armholes "look natural on this body". New
findings, checked:
1. The crotch pulled into a groove between the thighs, reading worse on a masculine body: fault 6 (shared, narrower
   here; smallest gap 3.4 mm, median 9.5). Open for the user's word, as on Body Type 1.
2. The knit between chest and hem band "lumpy, sinking under the pecs": not so. From the hem band's top to 95 mm above
   it the front lies wholly outside the tape line (median 8 mm outside, deepest point 3.4 mm outside; Body Type 1 up to
   8 mm inside). The waviness from above is shading on the knit. Not changed.
The rest it found is shared with Body Type 1 and open there (patch edge, fault 10; buckle prongs, fault 9; the cuff's
sliver at the side seam, the fringe band; the upper keeper round one layer of strap, as built). Could not judge: the
lining's thickness, the tab's top, the fly, the straps with the arms raised (the synthetic arms-raised pose: 232
crossing pairs on Body Type 2, 323 on Body Type 1).

### Crotch and pouch (Body Type 2), 2026-12-07
The workbench made again from the fixed Body Type 1 shorts (refit, garter ends, top, then `fit_hello_owlie_crotch.py`,
then `skin_hello_owlie.py --items=top,boots`). Evidence: `body-type-m-C2/` (92 views plus six `close-crotch-*`),
`body-type-m/construction-check.json`, `body-type-m/audit-poses-HUM_M.json`, `-ELF_M.json`, `stage4-weights-HUM_M.json`.
- Bridge: carried through the map the front came over with a 6.6 mm dip and the seat 17.3 mm; the same pass spans both.
- Pouch: the base body has none (the game's genitals are a separate mesh). Larian's Body Type 2 underwear
  (HUM_M_CLT_Humans_Underwear_A) stands only 5-10 mm proud of where the shorts lay; laid under the denim it read as a
  swollen lower belly, and following its facets made lumps. So a mound of its own, centred: 84 mm wide, 67 mm tall
  (18 to 85 mm above the crotch's lowest point), fullest at 38 mm and 16 mm proud of the denim there, its lower half
  rounding under, the gusset's floor held still [mine, for the user's look]. The fly rides it (up to 6.2 mm).
- Checks: 0 faces through the body, smallest gap 2.61 mm (unchanged); between pieces one fringe face on its seam with
  the hem (shared vertex positions, a touch); construction check 0 fail, 19 warn, 18 ok: the new warning is the fly's
  edge, which lies 0.7-1.2 mm on the denim (before: up to 1.19) but only 88% of it within the check's 1 mm seam reach
  (93% before). Synthetic poses: walk 735, stride 1258, sit 2554 crossing pairs.
- Loops: human unchanged from stage C (sprint shorts 10.4 mm). Elf sprint: the lifted thigh rises into the pouch's lower
  side, 18.5 mm deep in two of eight frames (stage C 11.4, elsewhere on the shorts). Fault 7's class, seen at speed
  only; to be looked at in game. Dead end: blending the pouch's weights to the pelvis's on the centre line made it worse
  (human 13.4, elf 19.4).
- Independent review (garment-reviewer, `body-type-m-C2/`, the source picture, one line): "The bulge at the front is
  right for denim this tight." It reads the same cut point as on Body Type 1 (fault 14: narrow crotch, no inseam; the
  back hem rises in an arch and the denim turns in above it, the fork) and the open faults shared with Body Type 1
  (patch edge 10, buckle prongs and tail 9, belt loop ends 13, heart cut-outs 12, garter strap top question A, the cuff's
  side seam, the knit above the hem band read before as shading, stage C).

Not stamped yet: the Body Type 2 mesh file (`art/mesh/HUM_M.glb`) is written at export, stage E; Body Type 1's
`HUM_F.glb` changes with the crotch fix and is stamped again then.

<!-- audited-meshes
HUM_F.glb 55f1ac0df04164099b27b2063a26bfc3ff499959945015d7a789059e60784d68
HUM_M.glb 27d14220851b4fb47c109f589d115ae9cc206cd3bd2c5d9da2d103e0dddaae72
-->
