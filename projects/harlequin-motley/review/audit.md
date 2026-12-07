# Garment review: Harlequin Motley

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit harlequin-motley --stamp`.

Build 1.0.0.21, 2026-12-07: a thigh band round each thigh, both ends looped round the garter ring (the user, of the
harness worn without the stockings: "this bothers me. I think we need to add a thigh band to mask this"). Nothing else
moved: the ring's lift (3.66 mm) and every other strap are as in 1.0.0.20. Before that: build 1.0.0.20, 2026-12-07: the garter's drop straps, connector rings, clips and buttons moved to the Heels and Stockings item (the user: "the stockings/garter/boot go to camp shoes"); this item keeps the front and hip garter straps and the thigh rings. Before that: build 1.0.0.16, 2026-12-06 (mesh); 1.0.0.19 painted the choker's clasp (fault 8, maps only); its GLB was restamped twice in 1.0.0.19 after the boots' export rewrote it and the distance versions were rebuilt (not byte-repeatable), with no Motley piece changed. The after-the-fact review
of 1.0.0.15 (passed in game on every Body Type 1 race) found eight faults. The user said "go ahead with your recommended
fixes": every fault except the choker's clasp (fault 8, left by my recommendation, then painted on the user's word). Measured again before fixing, two were not what the first measure said (fault 5 wholly,
fault 4 partly); see below. The 1.0.0.15 record is in git (`21a1321`).

Evidence: `construction-check.json` (`check_garment.py --construction`), `renders-1016/` (58 views,
`tools/render_harlequin_garment_review.py`), `audit-poses-<rig>-<loop>.json` (the human's and the elf's idle, walk,
run and sprint, `tools/check_harlequin_motley_poses.py`), `lods.json`, and the build reports of
`tools/create_harlequin_motley.py`, `create_harlequin_straps.py` and `create_harlequin_choker.py`.

## Design

- What it is, in plain words: a high-cut stretch-satin bodysuit with a deep V neck, open sides and a low back, piped
  in gold on every edge. Thin gold shoulder straps cross once at the back and run down to the top of the seat, and one
  strap crosses each open side. Garter straps run from the hips and the front to a ring on each thigh, and a band of the same strap round the
  thigh holds the ring (since 1.0.0.21); the drop strap
  from the ring to the stocking's clip belongs to the stockings item since 1.0.0.20. A gold choker carries a diamond pendant. The pattern, the slanted band, its
  edging and the centre seams are painted in the texture (the user, 2026-12-01: "paint the interior lines and the
  band").
- Its part of the costume: the top half, the camp clothes. Since 1.0.0.20 it stands on its own: worn without the Heels
  and Stockings, its garter harness ends at the thigh rings, each held by its thigh band, so the straps pull against the band and
  stay taut with nothing below them (1.0.0.20 left them with nothing to pull against: the reviewer's point, which the
  user agreed with). The
  stockings item hangs its drop straps from those rings.
- Could it be cut and sewn; what each piece is made of: the bodysuit is stretch satin, cut in two halves and seamed
  down the centre front and back. Its edges are turned under and piped, and the crotch is a gusset between the legs.
  The straps are flat gold elastic, 8 mm wide (the side straps 6), 1.1 mm thick. The rings and connectors are metal
  wire, and the choker is a stiff gold band with a clasp.
- Would a garment designer do it this way; what each piece is for: the shoulder straps hold the cups up and, crossed,
  keep the low back from gaping. The side straps hold the front and back together across the open sides, and the
  garters hold the stockings. The thigh bands anchor the rings, so the
  harness is taut without the stockings. The piping finishes and stiffens the edges. The connector rings let a strap be changed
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
| Thigh bands (2) | snug (an elastic band) | its own grip round the thigh; the three straps pull up on the ring it holds | over bare skin, 1.2-2.0 mm off it, taut over the hollow under the seat and between the thighs; at the ring under the front and hip straps' loops, 6 and 170 degrees round it (the hip strap's at 49, the drop strap's at the bottom) | closed, 1.1 mm, 8 mm wide | rounded long edges; both ends looped round the ring and stitched back 5 mm on themselves | the ring, both ends: 567 mm round, in the plane through the ring and z 0.905 under the seat |
| Drop straps (2) | moved to the Heels and Stockings item in 1.0.0.20 (`projects/harlequin-boots/review/audit.md`) | | | | | |
| Garter rings (2) | rigid | the thigh band's two ends and the front and hip straps looped round it (the stockings item's drop strap too, when worn) | over the thigh | closed wire ring, 22 mm across, 2 mm wire | round | - |
| Connector rings (2 here; the drop straps' 2 moved with them in 1.0.0.20) | rigid | the straps looped round its two bars | over the strap | closed wire loop, 14 x 7 mm, 1.8 mm wire | round | - |
| Garter clips (2) | moved to the Heels and Stockings item in 1.0.0.20 (`projects/harlequin-boots/review/audit.md`) | | | | | |
| Choker band | rigid | its clasp | round the neck | closed, 1.6 mm (98% with a back layer) | closed | the clasp at the back: a box clasp, its box the plate on the band, the split and push tab painted (fault 8, 1.0.0.19) |
| Pendant (bail, ring, link, diamond's bail, diamond) | hangs | a wire bail soldered under the band's lower edge at the front; the ring through it; an oval link 13 mm long through the ring; the diamond's own bail through the link | in front of the throat and chest | closed wire parts; the diamond a solid | - | the diamond, hung from its tip in its bail, tilted 28 degrees where the chest stops it |

Construction check (`construction-check.json`), 2 warnings, each answered:
- HQ_Motley, 3 open loops (1658, 761, 761 mm): the ends of the turned hems, under the cloth. Right as it is.
- HQ_Straps, 7 "cord ends reaching nothing" (1.0.0.21; 10 before the garter moved): the stitched-back ends of the looped straps. Each end runs round its
  bar and lies back on its own strap for 5 mm, as one piece with it, so the check finds a free end. Two are at each
  cup's ring (z 1.48-1.49), and the rest at the garter rings, where the thigh bands and garter straps loop (z 0.93-0.95). Finished ends, right as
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

2026-12-07, the garment-reviewer agent on 1.0.0.21 (`renders-1021/`). It read the garment as meant, the garter straps
to a ring on each thigh band, and found the bands sound: she steps into the bodysuit and bands together, and the
garter straps keep the bands from sliding down. New: the crossed back straps have nothing holding them where they
cross (common in swimwear, it says; a bar tack would hold it), and it could not judge the bands where the thighs touch
(they bridge the gap between them taut; see Fit for the walk). Its other findings (the leg piping stopping at z 1.00,
the gusset, the cup strap's flared join, the choker's clasp) were answered in the reviews below and passed in game.
Differences from the source: the source has no thigh band or ring (the user's choice, 2026-12-07).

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
HUM_F.glb bb4b26d7bc9760ce83f1e4a3d4b808561e4a26ea6289976dbce8fb0eef752106
-->
