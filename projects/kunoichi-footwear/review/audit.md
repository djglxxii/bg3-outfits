# Garment review: Kunoichi Leggings and Sandals

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit kunoichi-footwear --stamp`.

Build 1.0.0.14 (2026-12-05). The meshes are unchanged since the item was built (tools/create_kunoichi_footwear.py);
this is its first review under docs/garment-review.md, written because deploy now needs one for every item.

## Design

- What it is, in plain words: thigh-high stirrup leggings (heel and toes bare) worn with flat thong sandals.
- Could it be cut and sewn; what each piece is made of: the legging is a stretch knit tube, pulled on; its top is
  finished with a white piping cord. The sandal is a platform sole (white, a red footbed), a toe post, a Y-thong from
  the post to the sole's rim on each side, a flat ankle strap round the legging, and a white edge up each side of the
  heel opening from the sole to the strap. The skin under the sandal is the body's own feet and shins, lifted onto the
  sole (the game's own method for a flat sandal).
- Would a garment designer do it this way; what each piece is for: the legging covers the leg; the stirrup leaves heel
  and toes free for the thong sandal; the thong and ankle strap hold the sole to the foot; the side edges tie the strap
  to the sole. Open (independent review): the thong's ends and the side cords stop above the sole instead of going into
  it, and the ankle strap has no fastening.
- When she moves, what keeps each resting or lapped piece in place: the legging is skin tight and keeps the body's
  weights, so it moves as the leg does; the sandal is on the foot's weights. Open (independent review): nothing grips
  the legging's top, which flares off the thigh at its outer corners.

## Fit

- Which pieces hang and which are skin tight: the legging is skin tight; the sandal is rigid on the foot.
- Where each hanging piece leaves the body and what it bridges (hull depth, mm): nothing hangs.
- What each skin-tight piece shows of the form under it: the legging is the body's own leg surface pushed out along its
  smooth normals, so it shows the knee and calf as they are (it hugs the back of the knee).
- Ease, length and where the edges fall: the top at mid-thigh (z 0.78, the skirt's front panel ends there), the toe
  opening along the toes' bases, the heel opening under the ankle strap.

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Legging | tight | its own stretch round the leg | under the sandal's strap and thong; the strap holds it at the ankle | one surface over the skin (measured: no back layer) | top: the piping; heel and toes: cut edges, the heel's under the ankle strap | a closed tube with three openings |
| Leg piping | tight | sits on the legging's top edge | over the legging's cut | closed cord, 4.4 mm | round | a closed ring |
| Sole | rigid | the foot (thong and ankle strap) | under the foot skin piece and the legging | closed, 14 mm | rounded edges (3 mm) | — |
| Toe post and Y-thong | rigid | the sole | over the foot and legging | closed (measured 1.6 mm at the thinnest) | square cut | at the sole's rim (open: stops above it) |
| Ankle strap | rigid | the side edges to the sole | over the legging | closed | rounded | a closed ring (open: no fastening) |
| Heel side edges | rigid | the sole and the strap | over the legging's heel opening | closed | round | at the strap and the sole (open: stop short of both) |

Measured on the workbench 2026-12-05 (ray cast inward from each vertex): the legging has 655 open edges, 451 of them
within 3 mm of the piping or the sandal; the sandal and the piping are closed.

Construction check (`check_garment.py --construction`, 2026-12-05, `construction-check.json`), 4 warnings, each
answered:
- KN_Legging, no back layer: a single knit surface over the skin, as the row says. A fault under the thickness rule,
  unchanged since the item passed in game; put to the user (an inner face and turned toe and heel edges).
- KN_Legging, 2 raw open loops of 227 mm, the toe openings along the toes' bases (x +-107, z 0.03): the same fault, the
  cut edge at the toes; 976 mm of its edge lies under the piping (the piping on top) and 720 mm under the sandal (the
  sandal on top).
- KN_FootSkin, no back layer and 2 open loops of 372 mm at mid-shin (z 0.367): it is the body's own skin from the feet
  to the shins, lifted onto the sole (the game's method for a flat sandal), not a garment; its top edge is under the
  legging. Right as it is.
Also found with it: the sandals have 516 edges between faces wound opposite ways at the ankle straps (z 0.12-0.14),
the half of each strap facing the leg (the same fault as the fan's hip cord, fixed there in 1.0.0.15). Not fixed, the
item having passed in game; put to the user.

## Opening

The legging pulls on over the foot (a stretch tube). The sandal shows no opening: the ankle strap is a closed ring
(open, independent review).

## Independent review

The garment-reviewer (2026-12-05) saw the 18 renders in `renders-1014/` (clay on the body, alone, one colour per piece,
close-ups of the sandal top, outside and heel, and the legging top, each side) and the source picture.

Faults, all in pieces unchanged since the item was built and seen in game; put to the user as questions on
2026-12-05 rather than fixed in 1.0.0.14, whose change is the skirt:
1. The thong straps end in a square cut just above the sole and read thin: a maker would take them down through the
   sole, with real thickness and turned edges.
2. The heel side cords stop square under the ankle strap and above the sole, and are wavy: a maker would loop them
   round the strap, stitch them into the sole, and pull them taut.
3. The ankle strap is a closed ring with no buckle or tie: she could not get her foot in.
4. The legging's top flares off the thigh at its outer corners, with nothing gripping it: a maker would cut it smaller
   than the thigh and add an elastic or silicone welt.
5. The piping is a round cord sitting on the cut edge, a little larger than the legging, poking out at the inner
   thigh: a maker would bind the edge with a strip folded over both faces.

Could not judge (views to add if these are worked on): the stirrup under the arch with the sandal hidden; the legging's
heel and toe edges with the sandal hidden; the strap's clearance at the back; the textured seams.

Differences from the reference it listed: the heel is bare (covered in the source); a round piping instead of a flat
band; two side cords at the heel instead of one strap down the back; thin straps instead of flat bands; no contrasting
insole in clay; a ball on the toe post.

<!-- audited-meshes
HUM_F.glb 6a06dc922528cf22fbbff74f23aea4975118a05398ee2a71e3cb7558fd63f9c0
-->
