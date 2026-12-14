# Garment review: Tangerine Tide Tee and Skirt

The questions and rules: docs/garment-review.md. Clay stage, 2026-12-12: the tee (TT_TeeY2K, generator pass 4) and
the skirt (TT_Skirt, TT_SkirtBand, rings, loops, clay pass 6). The briefs are not built yet and are not covered here;
this review is redone when they are added and again after skinning.

## Design

- What it is, in plain words: a fitted white jersey V-neck T-shirt with short sleeves, tucked 1 cm into a short
  A-line twill mini skirt with a waistband on the high hip, a short slit at the front of each thigh, and two flat
  metal rings on each side held by cloth loops.
- Its part of the costume (camp clothes, camp shoes, or an optional Underwear item), and for an optional item why
  the costume makes sense without it: camp clothes, the top half of the costume: tee and skirt as one item. The boots
  are the camp shoes item.
- Could it be cut and sewn; what each piece is made of: yes. Tee: cotton jersey, front, back and two set-in sleeves,
  turned hems, a neck band (painted). Skirt: cotton twill in five panels with two back darts, fully faced in the same
  cloth, a two-layer contour waistband, steel rings, twill loops folded double. The seams, darts, topstitch, zip,
  hook and bar tacks are painted, by the user's decision (2026-12-12).
- Would a garment designer do it this way; what each piece is for: yes for the tee and the skirt. The rings are
  decoration; each loop is there to hold a ring flat to the side panel (three per side: above the upper ring, between
  the two, below the lower). The facing finishes the hem and slit edges. Two things a maker would do differently and
  why we do not: a longer tee tail (in game the tee and skirt are one skinned mesh item, so 1 cm cannot pull out),
  and loops that the photo does not show above and below the rings (rings must be held at two points to lie flat;
  the user agreed cloth loops).
- When she moves, what keeps each resting or lapped piece in place: the waistband holds the skirt on the high hip
  and holds the tee's hem; the loops are stitched to the skirt at both ends and hold the rings; the waistband's
  underlap is held by its hook (painted). Tee, band and skirt will share weights at the waist (skinning stage).
- Where each piece ends, and whether the source shows that end or it is a guess: tee hem z 116.9 (inside the band;
  source shows the hem band meeting the skirt: seen), sleeves about 100 mm along the arm (seen), V point z 144.8 with
  the painted band's point at 143.5 (seen), back neck (inferred: plain round). Skirt hem z 85.7 (seen), band top
  117.9 (seen in the pack; the source hides it), slits 117 mm (set by the movement study, the user's word), rings
  50 mm, 40 mm forward of the side line (movement study).

## Fit

- Which pieces hang and which are skin tight: the tee is close-fitting stretch jersey; the skirt hangs from the
  waistband and the hip; rings and loops lie on the skirt.
- Where each hanging piece leaves the body and what it bridges (hull depth, mm): skirt: leaves the body below the
  fullest hip and seat and hangs clear of the thighs; hull depth back 1.8, front -1.3 (limit 5). It bridges the
  hollow under the seat and between the thighs. Tee, though tight, spans as jersey does: cleavage 2.1 inside the tape
  line, spine, sternum and belly midline bridged (-3.5, -2.4, -5.4 = outside the hull line), centre back within
  1.3 mm of the straight tape from the blades to the band.
- What each skin-tight piece shows of the form under it: the tee shows the bust as two soft forms with no point
  (bump 0.15 mm), the waist and the back's outline; no abdominal relief.
- Ease, length and where the edges fall: tee outer face 3.3 mm off the skin at least, sleeves 4.5-8.5 mm off the
  arm; skirt as the approved drape (50 mm hip ease, hem spread 3.8 mm); band 0.5-1.2 mm outside the tee.
- Each joint a piece crosses (knee, ankle, elbow, wrist, hand, hip), and whether it creases there and how: the hip
  (skirt and tee): the slits open about 140 mm in the sneak (movement study); thigh against the hem in sprint and
  sneak is a skinning job, not yet done. The shoulder (tee): folds under the arm and at the waist will be painted
  (the user, 2026-12-12), proposed at the texturing stage. Hands: no contact with rings, loops or band in ten loops
  (human and elf); the human walk passes the hem corner for 3 frames where the hand also enters the bare thigh.

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| TT_TeeY2K (tee, one piece) | tight | shoulders and bust; hem held by the waistband | under the waistband from z 116.9 to 117.9, held by the band's fit (one item in game) | 2 layers, 2.0 (98% with a back layer) | neck, sleeve hems and hem turned as a closed 2 mm roll | hem z 116.9; sleeves 100 mm; V point 144.8 |
| TT_Skirt (body and facing) | hangs | the waistband, seamed to its lower edge | under the band's lower edge (seam); loops stitched on its outer face | 2 layers, 2.0 | hem and both slits bagged to the facing | hem z 85.7; top at the band seam |
| TT_SkirtBand | tight on the high hip | its own fit on the hip; closes at the centre back | over the tee's hem (gap 0.5-1.2 mm); over the skirt's top (seam); left end laps over the right end's 15 mm underlap, hook and eye painted | 2 layers, 2.5 | two layers seamed at the top edge, ends turned | z 114.2 to 117.9 |
| Rings (4) | lie on the skirt | two loops each | on the skirt's outer face; 5.5-6.1 mm proud (flat rigid ring on a curved hip) | solid, 2 | n/a | n/a |
| TT_SkirtLoops (3 per side) | lie on the skirt | stitched to the skirt at each end (painted stitch) | round each ring's rim and back onto the skirt | 2 layers, 0.8 | folded strip, ends turned under and rounded | 0.45 mm off the cloth at each end |

`check_garment.py --construction`: skirt set 7 ok, 0 warnings (review/skirt-construction-check.json); tee 0 fail,
0 warn (review/tee-y2k/construction-check.json). No crossings between tee, band, skirt and body at rest.

## Opening

The tee pulls on over the head: the neck edge is 629 mm round, jersey. The skirt opens at the centre back: a
concealed zip from the band down (painted, with its seam), the band's lapped end closed by a hook and eye (painted);
she steps into it and zips it. The rings are closed steel rings that pass over nothing: each is caught by loops sewn
shut round its rim when the skirt is made.

## Independent review

garment-reviewer, 2026-12-12, renders only.

Tee (three reviews: generator passes 1, 2, 3; pictures in review/tee-y2k/render and raking). Found and fixed: back
following the spine and blades, shelf on the back, belly relief, V edge kink, stepped neck corner and horn, S-curved
V sides, D-shaped sleeve mouths, shoulder-front pits, V point tab, back waist panel edges. Left by the user's
decision, to judge in game: the 0.15 mm dimple under the bust ("leave the dimple, we'll judge it in game") and the
small neck tab at each shoulder ("leave the neck tab, we'll judge it in game"). Left by my judgement (raking light
only): faint sleeve-crown ripples, a faint midriff patch. Not taken: full span across the cleavage (2.1 mm dip is
within the limit and gives the two forms the source shows); a longer tuck (one item in game).

Skirt (five reviews: clay passes 1 to 5; pictures in review/skirt-clay and raking). Passes 1 to 4 kept finding
faults in modelled seam grooves, darts and bar tacks; the user decided the seams are painted ("paint the seams on
the skirt") and pass 5 rebuilt the skirt on the approved drape's surface. Review 5 judged it sound (reads as a banded
A-line mini with ring trim; thickness and turned edges throughout). Fixed after it (pass 6): the groove round the
waistband (outer face now straight in section), the lap's top edges. Left by the user's decision, to judge in game
("leave all four, we'll judge them in game"): slit-head dimples (1.5-2.2 mm), ripples under the band at the back and
side-back, a shallow trough at each side-back near the hem, the firm corner along each front seam line. Left by my
judgement: a 0.8 mm notch in the lap's lower edge; the band's lower edge 0.55 mm off the skirt at her right back.
Could not be judged from clay, to check when textured: the loops' and band's stitching, the zip and hook, the
facing's inside surface. Differences from the photo that are the user's decisions: ring size and spacing, slit
length, the loops.

## Briefs (added 2026-12-12, approved by the user in clay)

TT_Briefs: the lower half of Larian's HUM_F_CLT_Humans_Underwear_A, worn under the skirt, an Underwear-layer part of
the camp clothes item, never seen except from below. Design: plain briefs; the donor's laced fly cut out and replaced
by a plain symmetric panel (306 new vertices, UVs and weights from the cut edges). Held by its own rolled top edge
(Larian's, sewn back on) at z 113.1 cm, level, 11 mm below the waistband; it cannot sit higher, the skirt lies within
1 mm of the skin at the back hips (fits at 113.5 and 113.8 crossed). Skin tight, single shell as Larian made it
(a brief of this weight is one layer; its edges are Larian's rolled finish at the waist and legs). 5,644 triangles;
0 crossings with body, skirt, band, tee; at least 0.53 mm inside the skirt; open edges only at the waist and legs.
Left: faint lines where the new panel meets the donor cloth (close-up only, hidden by the skirt).
Numbers: `review/briefs-fit.json`; pictures: `review/briefs/briefs-sheet.png`. Fresh eyes: not run on this piece
alone (hidden under the skirt); to be included in the review after skinning.
