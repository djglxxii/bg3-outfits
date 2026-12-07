# Garment review: Harlequin Motley

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit harlequin-motley --stamp`.

Build 1.0.0.15 (Publish Local, 2026-12-01), reviewed after the fact on 2026-12-06: the outfit passed in game on every
Body Type 1 race before the garment review existed, and the user asked for it to be run through. Nothing was changed
for this review. Not stamped: the faults below marked OPEN wait for the user's word (fix, or leave as passed in game).

Evidence: `construction-check.json` (`check_garment.py --construction`), `renders-1015/` (58 views,
`tools/render_harlequin_garment_review.py`), `audit-poses-<rig>-<loop>.json` (the human's and the elf's idle, walk, run
and sprint, `tools/check_harlequin_motley_poses.py`), and cross-sections cut on the workbench pieces (edge by edge,
2026-12-06).

## Design

- What it is, in plain words: a high-cut stretch-satin bodysuit with a deep V neck, open sides and a low back, piped
  in gold on every edge; thin gold shoulder straps that cross once at the back and run down to the top of the seat; one
  strap across each open side; garter straps from the hips to a ring on each thigh and from the ring down to the
  stocking top; a gold choker with a diamond pendant. Its pattern, the slanted band, its edging and the centre seams
  are painted in the texture (the user, 2026-12-01: "paint the interior lines and the band").
- Its part of the costume: the top half, the camp clothes. The garters end at the stocking tops of the other half (the
  Heels and Stockings): the two halves are made for each other. Worn without that item the garter clips end on the
  bare thigh.
- Could it be cut and sewn; what each piece is made of: the bodysuit is stretch satin, cut in two halves and seamed
  down the centre front and back, its edges turned under and piped; the straps are flat gold elastic or leather, 8 mm
  (the side straps 6); the rings and sliders are metal; the choker is a stiff gold band with a clasp. Two places could
  not be made as built: the crotch (fault 1) and the garter's lower strap, which reaches nothing (fault 2).
- Would a garment designer do it this way; what each piece is for: the shoulder straps hold the cups up and, crossed,
  keep the low back from gaping; the side straps hold the front and back together across the open sides; the garters
  hold the stockings; the piping finishes and stiffens the edges. The sliders on the shoulder and garter straps adjust
  their length.
- When she moves, what keeps each resting or lapped piece in place: the bodysuit is skin tight and keeps the body's
  weights; the piping is on the bodysuit's weights; every strap grows out of the piping and takes its weights there
  (`JOIN_R` 12 mm), the skin's along its run. In the game's loops, human and elf (most pairs per loop, the body's own
  self-crossings in the same frames beside them): idle 0 against the body (elf: 9 pairs, 0.2 mm); walk straps 27/44
  pairs, 1.5/1.7 mm; run straps 133/183 pairs, 3.0 mm; sprint straps 322/371 pairs, 3.1/3.8 mm, bodysuit 199/216 pairs,
  5.6/5.4 mm, the garter ring into the bodysuit in the elf's sprint only (62 pairs, 4.8 mm, the thigh lifted high).
  No fault that only the elf's loops show. Seen in game on all five races by the user (2026-12-01).

## Fit

- Which pieces hang and which are skin tight: the bodysuit and its piping are skin tight; the straps are taut; the
  pendant hangs; the choker is a rigid band.
- Where each hanging or taut piece leaves the body and what it bridges (hull depth, mm, on the trunk with the arms
  removed): side straps 0 to -3 (on or outside the tape line); hip garter straps -0.5 to -2.6; upper garter straps
  -0.8 to -5.7, standing 6 to 10 mm off the thigh to meet the ring; lower garter straps -0.4 to -1.7. The back straps:
  outside the line over the low back (z 1.15-1.25: -8.3, 8 mm off the skin, bridging the hollow above the seat), on it
  at z 1.25-1.35, but between the shoulder blades (z 1.35-1.45) 10 mm inside it at the median and 18 at most, 4 mm
  off the skin: they follow the spine's groove where two taut crossed straps would bridge from blade to blade
  (fault 5). The front of the shoulder straps (z 1.45-1.60) reads 7 mm inside, but the hull there is the shoulders';
  not judged from sections. The pendant does not hang plumb (fault 4).
- What each skin-tight piece shows of the form under it: the bodysuit is 3.3 mm off the skin at the median (p95 6.1),
  and shows the bust, the waist and the hip crease; passed in game.
- Ease, length and where the edges fall: neck V to z 1.16 at its point; leg line high over the hip (z 1.15) down to
  the crotch at 0.945; the low back's top edge at z 1.20-1.22. The crotch strip is too narrow to be a garment
  (fault 1). The choker's band is 18 mm tall, 1.0 mm off the neck at its closest.

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Bodysuit (HQ_Motley) | tight | its own stretch; the shoulder straps | under the piping, which is sewn along its edge | one layer on the skin, with a hem turned under 3.4-4 mm deep all round, 1-2 mm thick there (23% with a back layer, 1.9 mm); the raw end of the turn-under is hidden beneath (the 3 "open loops" of the check) | turned and piped at the neck, sides, back and the upper leg line; below z 1.00 on the leg line turned only, the gold painted (the user's choice, 2026-12-01) | the crotch: 0.6-1.4 mm wide for 8 cm (fault 1) |
| Piping (HQ_Piping) | tight | sewn to the bodysuit's edge (5138 mm of its edge within 1 mm of the bodysuit) | over the bodysuit's turned edge | an arch 3.6-4 mm wide, crown 1.5-2 mm above the cloth, its two edges on the cloth | closed on the cloth | blunt ends at z 1.00 on each leg line, front and back, where the painted gold takes over |
| Shoulder and back straps (2) | taut | grown from the piping at the cup's top and at the back edge by the seat (0.7 mm from the piping at the low end) | over bare skin; the two cross once at the back, one over the other, nothing fastens them there (two taut straps crossing: held at both ends) | top face and two side walls 0.9 mm tall, 8 mm wide, no underside (fault 6) | walls down to 1.1-1.5 mm off the skin where the strap lies on it | the piping at both ends |
| Side straps (2) | taut | grown from the piping at both ends (0.2-0.3 mm) | over bare skin | as above, 6 mm wide | as above | the piping at both ends |
| Hip and upper garter straps (4) | taut | grown from the piping at the top (0.1-0.5 mm); the ring at the bottom (0.2-4.2 mm from it, butting its rim, not folded round it) | over bare skin, standing off it toward the ring | as above; 7-10 mm off the skin near the ring, so the missing underside can be seen from below (fault 6) | as above | the ring's rim |
| Lower garter straps (2) | taut | the clip at the bottom; nothing at the top: its top edge is 4.0-5.3 mm short of the ring, lying on the skin while the ring stands 6-10 mm off it (fault 2) | over bare skin | as above | as above | a cut end below the ring; the clip |
| Garter rings (2) | rigid | the upper straps | over the thigh, 6-10 mm off it | closed torus, 25 mm across | round | - |
| Sliders (4) and garter clips (2) | rigid | laid on their straps (0.9-2.7 mm from them), open at the back; no centre bar, the strap is not threaded through | over the strap | frames 1.5-2 mm | open against the strap | the clip overlaps the stocking's top edge by 1.8 mm and grips nothing (fault 3) |
| Choker band | rigid | its clasp | round the neck | closed, 1.7 mm (98% with a back layer) | closed | the clasp at the back: a block 3.4 mm off an unbroken band, no join shown (fault 8) |
| Pendant (ring, link, diamond) | hangs | the ring touches the band's lower edge (0.4 mm), no bail; the link ends 1.9 mm short of the diamond | in front of the throat | closed parts | - | the diamond: 13-21 mm off the skin, leaning 14 mm forward over its 27 mm (fault 4) |

Construction check (`construction-check.json`), 4 warnings, each answered:
- HQ_Motley, 3 open loops (1658, 761, 761 mm): the ends of the turned hems, under the cloth. Right as it is.
- HQ_Straps, 10 open loops, 4465 mm: every strap's open underside. A fault where the strap stands off the skin
  (fault 6); hidden where it lies on it.
- HQ_Straps, 3 cord ends reaching nothing: the lower garter straps' tops and one upper strap's foot (faults 2).
- HQ_Hardware, 8 open loops: the sliders' and clips' open backs, against their straps. Hidden; see fault 7.

Faults (OPEN: none fixed, the outfit passed in game as it is; in the order I would fix them):
1. The crotch is a strip 0.6-1.4 mm wide for 8 cm between the legs (y -80 to 0, z 0.945-0.951), 17 mm at y +30 and 35
   at y -110: a thread, twisted, where a bodysuit has a gusset 5-6 cm wide. Hidden between the thighs standing; open
   when she sits, kneels or steps wide.
2. The lower garter strap is not attached to its ring (4.0-5.3 mm short), and the upper straps butt the ring's rim
   instead of folding round it; the ring stands proud of the straps' plane.
3. The garter clip is a tab that stops at the stocking's top edge (1.8 mm of overlap) and grips nothing.
4. The pendant floats, tilted forward, 13-21 mm off the skin, its link 1.9 mm short of it, its ring only touching the
   band.
5. The back straps dip into the hollow between the shoulder blades (10 mm inside the tape line, 18 at most).
6. The straps have no underside; it shows where they stand off the skin (low back, upper garters).
7. The sliders are frames laid on the straps, not threaded.
8. The choker's clasp is a block on an unbroken band.

## Opening

The bodysuit has no fastening: it is stretch satin and she steps into it through the neck opening (the low back and
open sides leave it wide enough), then lifts the straps over her shoulders; the sliders set their length. The
choker opens at the clasp at the back of the neck (fault 8: the join is not shown). The garters clip to the stockings
(fault 3: the clip does not grip).

## Independent review

2026-12-06, the garment-reviewer agent, 58 renders of 1.0.0.15 (`renders-1015/`) and the source picture. Its faults,
and what was done (nothing is changed yet; each waits for the user):
1. Crotch narrows to a twisted wisp with a hole either side; a maker cuts a flat gusset 5-6 cm wide. Confirmed by
   measurement: fault 1.
2. Leg piping stops in blunt ends a third of the way down and the edge below is raw and wavy. The modelled piping ends
   at z 1.00 by the user's choice (the gold is painted on below, where the cloth moves most); the edge there is a
   turned hem, not raw; the waviness is the crotch's (fault 1).
3. Garter rings: the upper straps stop at the rim, the lower strap starts as a cut end with a gap; the ring stands
   proud. Confirmed: fault 2.
4. Sliders are open frames laid on the strap. Confirmed: fault 7.
5. Garter clip grips nothing. Confirmed: fault 3.
6. Shoulder strap at the cup's apex butts the piping with a dark gap and a flared spike to one side. This is the join
   the user passed ("absolutely perfect", 2026-12-01); the flare is `JOIN_FLARE`. Put to the user as a question.
7. Pendant: the ring only touches the band, the rod ends short of the diamond. Confirmed: fault 4.
8. Choker: a block on an unbroken band. Confirmed: fault 8.
9. Outer garter strap has kinks and changes width. Seen in `close-hip-garter-her-left`: one soft kink mid-strap where
   it rounds the hip. Minor; with fault 2 if the garters are rebuilt.
Could not judge: inner faces (the straps' missing underside, fault 6); how it opens (above); the cups' edges in
motion (pose checks above); the choker's fit (the workbench body has no neck above z 1.58); the back corner where the
straps meet the piping.
Differences from the source it listed: a round ring at the cup where the build has a slider; laced cords across the
open side where the build has one strap; wider garters with a hip ring; an open triangle pendant; leg piping all the
way round. All agreed with the user at stages 1-3.
