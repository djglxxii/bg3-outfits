# Garment review: Harlequin Glove

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit harlequin-glove --stamp`.

Build 1.0.0.15 (Publish Local, 2026-12-01), reviewed after the fact on 2026-12-06: the item passed in game ("This is
now perfect", 1.0.0.9) before the garment review existed, and the user asked for it to be run through. Nothing was
changed for this review. Not stamped: the faults below marked OPEN wait for the user's word (fix, or leave as passed
in game).

Evidence: `construction-check.json`, `renders-1015/` (28 views, `tools/render_harlequin_garment_review.py`), and
cross-sections cut on the workbench piece (2026-12-06).

## Design

- What it is, in plain words: one long fingerless glove in stretch satin for the right arm, from the middle of the
  upper arm to the knuckles, with a narrow gold band round its top; the fingers and thumb are bare.
- Its part of the costume: an optional Underwear-slot item. The costume makes sense without it: nothing in the Motley
  or the Heels and Stockings leans on it, ends at it or is covered by it, and it rests on the arm itself, so it sits
  right with any clothes that leave the right arm bare.
- Could it be cut and sewn; what each piece is made of: stretch satin, one seam along the inner arm, a thumb hole and
  a straight opening across the knuckles, the top bound with a gold band. As built the two hand openings could not be
  cut that way (faults 1 and 2).
- Would a garment designer do it this way; what each piece is for: an opera glove cut as a mitt; the band finishes the
  top and holds it up.
- When she moves, what keeps each resting or lapped piece in place: it is skin tight and made from the arm's own
  surface, so it keeps the arm's weights exactly and bends as the arm does. No pose check of its own beyond the posed
  renders at stage 4 (`projects/harlequin/review/stage4-glove-poses.png`); seen in game on a half-elf and a tiefling.

## Fit

- Which pieces hang and which are skin tight: the glove is skin tight throughout.
- Where each hanging piece leaves the body and what it bridges: nothing hangs.
- What each skin-tight piece shows of the form under it: it lies 1.1 mm off the skin at the median (p95 1.8, 2.9 at
  most) and shows the arm, elbow, wrist and hand. At the knuckles it follows the skin into each finger web, where one
  mitt opening would run across from knuckle to knuckle (fault 1).
- Ease, length and where the edges fall: top at the middle of the upper arm (z 1.365-1.425 round the arm in the rest
  pose), the knuckle edge 20 mm deep along the hand because it scallops, the thumb hole 80 mm round.

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Glove (HQ_Glove) | tight | its own stretch round the arm; the band at the top | over bare skin only | one layer, 1.0 mm off the skin, no inner face (0% with a back layer); the gold band is paint and 0.3 mm of relief in the normal map | all three edges turn in to the skin (0.15 mm off it), so no underside shows; the top reads as a lip in front and as no step behind; one pucker in the top rim front and back (fault 3) | the top band (260 mm round); the knuckle opening (206 mm, scalloped: fault 1); the thumb hole (80 mm, notched at the web: fault 2) |

Construction check (`construction-check.json`), 2 warnings, each answered:
- Thin (0% with a back layer): one layer 1 mm off the arm, its edges turned in to the skin. The inner face could
  only be seen through the top opening, which is closed against the arm. Right as built for a skin-tight glove; a
  folded band at the top would give the edge an even thickness (fault 3).
- 3 open loops (260, 206, 80 mm): the three openings, each turned in to the skin. The top is sound; the two on the
  hand are faults 1 and 2.

Faults (OPEN: none fixed, the item passed in game as it is; in the order I would fix them):
1. The knuckle edge dips into each finger web with pinched points (it runs 20 mm back and forth along the hand). Cut
   it straight across with an even turned hem, or give it short finger stalls as the source seems to have.
2. The thumb hole has a jagged notch at the web. Cut a clean oval and turn it.
3. The top rim has one small pucker front and back, and its thickness is uneven round the arm.

## Opening

It pulls on over the hand: stretch satin, no fastening.

## Independent review

2026-12-06, the garment-reviewer agent, 28 renders of 1.0.0.15 (`renders-1015/`) and the source picture. Two of the
views (`close-top-band-along-arm`) were aimed off the glove and showed it nothing. Its faults, and what was done
(nothing is changed yet; each waits for the user):
1. Thumb opening jagged and notched, a torn raw cut. Confirmed in `close-thumb-opening`: fault 2.
2. Knuckle edge dips into each finger web with pinched points. Confirmed (20 mm of spread along the hand): fault 1.
3. Top edge: one pucker in the rim, front and back. Fault 3.
4. Top edge thickness uneven: a lip in front, painted on behind. Fault 3.
Could not judge: what keeps the top up (the band is paint); seams (none modelled); the inner face (there is none);
whether it reads as stretch (texture); a dimple beside the elbow in `close-elbow` (the arm's own surface, with the
painted crease there); the bent arm and fist (the stage 4 posed renders; passed in game).
Differences from the source it listed: soft wrinkles along the forearm (painted creases at the elbow and wrist only);
a distinct gold band (painted); the base of each finger covered separately; the top slightly higher on the arm.
