# Garment review: Harlequin Glove

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit harlequin-glove --stamp`.

Build 1.0.0.16, 2026-12-06. The after-the-fact review of 1.0.0.15 (passed in game, "This is now perfect", 1.0.0.9)
found three faults. The user said "go ahead with your recommended fixes", and all three are fixed here. The 1.0.0.15
record is in git (`21a1321`).

Evidence: `construction-check.json`, `renders-1016/` (34 views, `tools/render_harlequin_garment_review.py`),
`audit-poses-<rig>-<loop>.json` (the human's and the elf's idle, walk, run and sprint,
`tools/check_harlequin_motley_poses.py pieces=HQ_Glove`), `lods.json`, and the build report of
`tools/create_harlequin_glove.py`.

## Design

- What it is, in plain words: one long fingerless glove in stretch satin for the right arm. It runs from the middle of
  the upper arm to the knuckles, with a separate thumb hole and a narrow gold band round its top. The fingers and the
  thumb's tip are bare.
- Its part of the costume: an optional Underwear-slot item. The costume makes sense without it: nothing in the Motley
  or the Heels and Stockings leans on it, ends at it or is covered by it. It rests on the arm itself, so it sits right
  with any clothes that leave the right arm bare.
- Could it be cut and sewn; what each piece is made of: stretch satin, one seam along the inner arm (painted), a thumb
  hole, one straight opening across the knuckles, and every opening turned and stitched. The gold band at the top is
  paint and normal-map relief.
- Would a garment designer do it this way; what each piece is for: an opera glove cut as a mitt. The band finishes the
  top. The glove is cut with negative ease, so its own grip holds it up, as a stretch opera glove's does.
- When she moves, what keeps each resting or lapped piece in place: it is skin tight and made from the arm's own
  surface, so it keeps the arm's weights and bends as the arm does. In the game's loops, human and elf (most crossing
  pairs with the body per loop, deepest): idle 98/104, 0.2 mm; walk 136/83, 0.9/0.1 mm; run 377/432, 2.4/1.6 mm;
  sprint 594/78, 1.7/0.2 mm. The run's and sprint's are at the closed hand. The body's own self-crossings in the same
  frames (1066 pairs in the human's sprint) are at the same places, so these are the body's residue. The close-up
  check of `lods.json` matches 1.0.0.15: walk 5 (was 32), sprint 326 (was 320).

## Fit

- Which pieces hang and which are skin tight: the glove is skin tight throughout.
- Where each hanging piece leaves the body and what it bridges: nothing hangs. Across the hand's two openings the
  cloth bridges the hollows. It is drawn out to one smooth line round each opening (the envelope of the section's
  convex hull, smoothed to 10 waves) over the last 10 mm (knuckles) and 6 mm (thumb) before the cut. It is lifted 3 mm
  at most (194 points at the knuckles, 27 at the thumb). The line clears the section's hull by 0 to 1.96 mm.
- What each skin-tight piece shows of the form under it: 1.09 mm off the skin at the median (0.22 least, 4.76 most:
  where the knuckle opening bridges the palm side's finger bases). It shows the arm, elbow, wrist and the back of the
  hand.
- Ease, length and where the edges fall: the top is at the middle of the upper arm (z 1.405, 260 mm round). The
  knuckle opening is a plane 4 mm past the knuckle line, 197 mm round. The thumb hole is a plane 11 mm past the
  thumb's middle joint, a clean 59 mm ring that stays clear of the web. Both openings were in the webs through
  1.0.0.15.
- Each joint a piece crosses, and whether it creases there and how: the elbow, the wrist and the hand.
  - Since 1.0.0.18 the satin has the image model's painted gathers, bunched above and over the elbow, with a few at
    the wrist and where the hand bends, as the source shows them. They are ±0.4 mm (p5 to p95) in the normal map,
    faded out under the gold band (`tools/texture_harlequin_glove.py`, "painted wrinkles";
    `tools/render_harlequin_glove_paint.py`). The user picked them over the old rings in the A/B, 2026-12-06: "B looks
    better, use it for the glove" (`review/glove-wrinkles-ab.png` in projects/harlequin). Painted creases do not move
    with the arm, so they are kept soft.
  - Through 1.0.0.17 there were rings of soft creases, 6 mm apart and 0.12 mm high, at the elbow and wrist
    (`--paint=0` still draws them).
  - The back of the hand and the knuckles stay smooth.

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Glove (HQ_Glove) | tight | its own stretch round the arm and hand | over bare skin only | one layer 1.1 mm off the skin (no lining: a single-knit glove); every opening is a turned hem 0.8 mm thick (median, 0.4 least where the skin leaves no room), rolled over a round lip and running 1.5 mm back under the cloth, 0.25 mm off the skin | turned hem at all three openings; the band is paint | the top (260 mm round), the knuckles (197 mm), the thumb hole (59 mm) |

Construction check (`construction-check.json`), 2 warnings, each answered:
- Thin (2% with a back layer, 0.7 mm): one knit layer on the arm, its back layer only at the three turned hems.
  Hosiery-weight stretch satin is one layer. Its inside shows only through the openings, and the hems close them
  against the skin. Right as it is.
- 3 open loops (260, 196, 59 mm): the hems' inner ends, 1.5 mm under the cloth against the skin. Right as it is.

Faults fixed in 1.0.0.16 (the after-the-fact review's numbering):
1. Knuckle edge dipping into the finger webs: cut on one plane 4 mm past the knuckles instead of 9. The cloth before
   it is drawn taut to one smooth line, and the edge's points are put on that line after the cut (at most 1 mm).
   Mixing a smooth line with the skin's own bumps left kinks in the first try.
2. Thumb hole notched at the web: cut 11 mm past the joint instead of 5, where the section is one clean ring. Its
   cloth is drawn taut the same way.
3. Puckers and uneven thickness at the top: the 323 slivers left by the cut, all edges under 0.4 mm, are welded first.
   Each cut face's normal is taken by Newell's sum. All three edges are one even turned hem.
Self crossings 0, crossings with the skin at rest 0. Triangles 6,069 to 7,978, from the hems.

Left as they are, small: about 1 mm kinks where the edge snap stops at its 1 mm limit (mid-knuckles, palm side). Also
a snag on the index side of the thumb hole, and a slight ripple of the cloth before the knuckle opening, where it is
drawn out over the hollows. Each shows only in close-ups about ten times game scale. The hand is about 40 px tall at
the game's default camera.

## Opening

It pulls on over the hand through the top: stretch satin, no fastening.

## Independent review

2026-12-06, the garment-reviewer agent, twice on 1.0.0.16 (`renders-1016/`), with the source picture.

First pass, on the build with the per-slab hull:
1. Knuckle hem wobbles, with kinks and slack ripples between the knuckles, and stands off at the little finger.
   Confirmed: the smoothed line undershot the knuckles' tops. Fixed by the envelope and the edge snap (fault 1 above).
2. Top rim stands off the skin. It is the turned hem's 0.8 mm lip, which a turned edge has. Right as it is.
3. Nothing visible holds the top up. A stretch opera glove grips by its own negative ease. The gold band is painted,
   and no casing was asked for. Right as it is.

Second pass, on the build that was kept:
1. Ripple and lift at the little-finger side of the knuckle hem, and a small pucker. This is the taut cloth over the
   hollows and the 1 mm snap limit. Left as it is (above).
2. Kinks in the binding: mid-knuckle hem, the index side of the thumb hole, and a small loop at the thumb hole's palm
   edge. Each is about 1 mm. Left as it is (above).
Could not judge (both passes): the seam (painted); what keeps the top up (above); the hem's depth (1.5 mm, from the
build report); the fabric (stretch satin, the texture); the bent arm and the fist (the pose checks above).
Differences from the source it listed: the source's glove reaches nearly to the armpit and is ruched along the arm. The
build stops at mid upper arm and is smooth. The length and the smooth satin were agreed at stages 1 to 3 and passed
in game.

<!-- audited-meshes
HUM_F.glb 51b5f4ea57e596a1f66d1f20e11314008be316f281d2196475cc78483feb885e
-->
