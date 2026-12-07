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
13. The side belt loops stand away from the body and rise above the waistband's top; the loops are single sheets with
    raw ends.
12. The heart cut-outs have a raw edge and the denim puckers at the lower edge of her left one.
11. The back pockets are flush with the seat, without the double denim's edge.
6. The shorts' seat dips into the cleft at its foot and the crotch follows the body's crease; denim bridges both.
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

<!-- audited-meshes
HUM_F.glb 7dcb484e92451818b9536829065ca8d2db86f2666547e80a0aa62eda24c2b1f5
-->
