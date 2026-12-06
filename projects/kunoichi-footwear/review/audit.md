# Garment review: Kunoichi Leggings and Sandals

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit kunoichi-footwear --stamp`.

Build 1.0.0.17 (2026-12-05). Rebuilt to source 1 from vanilla examples (docs/developer-handbook.md, "Vanilla examples
for a toeless stirrup stocking and a slingback sandal"): the legging from Mizora's toeless stocking, the heel and
ankle straps from the Deva camp sandal, the buckle from camp sandal C (tools/create_kunoichi_footwear.py). It answers
the five faults of 1.0.0.14's review: the thong now goes into the sole, one heel strap replaces the two side cords, the
ankle strap buckles, the top is bound by a flat band, and the legging has two faces and turned edges.

## Design

- What it is, in plain words: thigh-high stirrup leggings, toes and heel bare, with flat platform thong sandals that
  have an ankle strap and a strap up the back of the heel.
- Could it be cut and sewn; what each piece is made of: the legging is a stretch knit tube, two faces, every edge
  turned back; a strap under the arch makes the stirrup; its top is bound with a 10 mm flat knit band folded over the
  edge. The sandal is a moulded platform sole (white, a red footbed) with straps of flat leather: a toe post, two
  thong straps from the post down into the sole, a heel strap up the bare heel from inside the sole, folded over the
  ankle strap's top edge as a keeper, and an ankle strap closed by a small flat buckle on the outside. The skin under
  the sandal is the body's own feet and shins, lifted onto the sole (the game's own method for a flat sandal).
- Would a garment designer do it this way; what each piece is for: the stirrup leaves heel and toes free for the
  thong; the top band grips the thigh; the thong and the ankle strap hold the sole to the foot, the heel strap stops
  the ankle strap sliding down and the sole slipping off the heel, as on the Deva sandal.
- When she moves, what keeps each resting or lapped piece in place: the legging is skin tight and keeps the body's
  weights; the band is on the legging top's weights (the hips' twist bones, as the legging there); the sandal's straps
  on the nearest skin's weights; the buckle on the weights of the strap under it. The keeper holds the heel strap to
  the ankle strap; the strap's end threads the buckle (up through the near slot, over the middle bar, down under the
  far bar) and lies 30 degrees along the strap past it.

## Fit

- Which pieces hang and which are skin tight: the legging and its band are skin tight; the sandal is rigid on the
  foot; nothing hangs.
- Where each hanging piece leaves the body and what it bridges (hull depth, mm): nothing hangs.
- What each skin-tight piece shows of the form under it: the legging is the body's leg surface pushed out along its
  smooth normals, its outer face 1.8 mm and inner face 0.8 mm off the skin, so it shows knee, calf and ankle as they
  are. Its toe and heel openings' edges bridge narrow hollows, as an elastic edge does: the toe edge rises to the
  convex hull of its section across the clefts between the toes (upward only, so it stays on the big and little toes'
  sides; 4 mm at most), the heel edge only across dips within 12 mm of each point (2.5 mm at most), lying on the
  skin across the broad hollow behind the ankle bone; the knit behind fades in over 8-16 mm. The band lies on the legging: its inner leg 0.26 mm off the body at least, 3.1 mm median.
- Ease, length and where the edges fall: the top at z 0.779 (mid-thigh, where the skirt's front panel ends); the toe
  edge straight across the toes' bases; the heel opening from the arch strap up to the ankle strap's plane (z 0.124
  at the back to 0.140 in front).

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Legging | tight | its own stretch round the leg; the stirrup under the arch | under the top band (the band is folded over its edge and grips); under the ankle strap, thong and heel strap (the straps' tension) | two faces, 0.9 mm apart (measured: 100% back layer) | every edge turned back over 4 mm (a rolled hem) | a tube with three openings: top, toes, heel |
| Top band | tight | folded over the legging's top edge, both faces, its own grip | over the legging, both faces | U-section, 0.7 mm a side, 10 mm deep each face | the fold is its top; its legs end closed | a closed ring |
| Sole | rigid | the straps hold it to the foot | under the foot skin piece and the legging's stirrup | closed, 14 mm | rounded edges (3 mm) | — |
| Toe post | rigid | goes 4 mm into the sole through the footbed | between the first two toes, over the legging's toe edge | closed cord, 4.4 mm, a flattened boss on top | round | in the sole; the boss where the thong straps join |
| Thong straps (2) | rigid | the boss on the post, and 4 mm into the sole through the footbed, their last stations level and square to the drop | over the foot skin and the legging's toe edge | closed, 8 x 1.8 mm | rounded long edges, capped ends | into the sole at the ball of the big toe (inside) and the little toe's side (outside) |
| Heel strap | rigid | 4 mm into the sole, straight down from where it leaves the heel; folded over the ankle strap's top edge | over the bare heel and the legging's heel opening; under the ankle strap, then folded back over its outside as a keeper (held by the fold) | closed, 8 x 1.6 mm | rounded long edges, capped ends | in the sole; the keeper's end below the ankle strap |
| Ankle strap | rigid | its buckle; its line smoothed round the ankle, 70 mm across | over the legging and over the heel strap's inner run (under its keeper) | closed, 9 x 1.8 mm | rounded long edges, capped ends | its end threads the buckle on the outside and lies on the strap, rounded, 30 degrees on |
| Buckle | rigid | the strap's end threaded through it: over the middle bar, under the outer bars | over the strap, 0.2 mm off it; the end between the bars | a wire frame, 12 x 13 mm, bars 1.5 x 1.5 mm, a middle bar | square bars | — |

Measured on the workbench 2026-12-05 (create_kunoichi_footwear.py's own checks): at rest the legging crosses the
sandal only where the stirrup goes into the sole under the foot (612 pairs), the straps' and post's ends inside the
sole (212); the thong's two straps join inside the post's boss (706); the strap's end starts inside the strap where it comes up
into the buckle, and the bars press on it (393); the legging's own faces cross 43 times, all
hidden (inner face and rolled edge, at the toe corners and behind the calf); the band crosses the legging twice. The
straps settle against both legs (the sandal is built on one side and mirrored; the legs differ a little). No
open edges on the legging, band or sandal.

Construction check (`check_garment.py --construction`, 2026-12-05, `construction-check.json`): the legging 100% back
layer, 0.9 mm; the band 46% and the sandal 20% (flat closed bands thinner than the check's reach); no raw edges on any
piece. One warning, answered:
- KN_FootSkin, no back layer: the body's own skin from the feet to the shins, lifted onto the sole (the game's method
  for a flat sandal), not a garment; its top edge lies under the legging (743 mm, the legging on top). Right as it is.

Pose check against 1.0.0.16 (tools/check_kunoichi_poses.py, the elf's and the human's loops, the four pieces; most
pairs per loop): the legging against the body no deeper than before (walk, run, landing 0.8 mm, was 2.0; the deep
sneak, sit, kneel and prayer folds 18-30 mm as before, the body's own); counts about doubled, the legging having two
faces. New: the top band against the body in the sit, sneak and inspect (6-168 pairs, up to 28 mm), at the groin and
the back of the thigh top where the legging already crosses as deep, on the same weights (the hips' twist bones);
the hand on the band in the corpse and inspect (4.5 mm), where it already lies on the legging. The sandal's own
crossings: 48 in the human idle and 70 in the elf's (5 and 6 before), 95-280 in the other loops (42-115 before), at
the buckle: the strap's end threaded 0.2 mm between its bars and lying 0.3 mm on the strap, the same leather. The
buckle took one rigid set at first (112 and 215 in the idles); each point now takes the nearest strap point's
weights. Watch the buckle and the band in game.

## Opening

The legging pulls on over the foot. The sandal opens at the buckle on the outside of the ankle strap: unbuckled, the
strap opens and the foot slides out of the thong and the heel strap.

## Independent review

The garment-reviewer looked four times at 1.0.0.17 (2026-12-05), each time a fresh agent given only the 36 renders in
`renders-1017/` (clay on the body, one colour per piece, the garment alone, close-ups of the legging's top and inner
thigh, the sandal's top, outside and heel, the buckle, the keeper, the thong into the sole inside and out, the toe
post; with the sandal hidden, the heel opening, the toe edge and the stirrup under the arch) and the source picture.

First look, faults fixed:
1. The thong straps' ends pinched where they turned into the footbed: their last stations now level and square to
   the drop.
2. The heel strap's foot read as a tab on the footbed: it now runs straight down from the heel, its thickness level.
3. The heel opening's edge zigzagged and 4. the toe edge dipped into each cleft: both edges now bridge narrow hollows
   (Fit, above).

Second look, fixed: the strap lay under the whole buckle, which held nothing; the end now threads it (up through the
near slot, over the middle bar, under the far bar) and the frame's bars are 1.5 mm square wire. Third look, fixed:
the whole-section hull stood the heel edge off behind the ankle bone as a fin (now bridged only within 12 mm), and the
ankle strap showed corners (now smoothed).

Fourth look, put to the user as questions, 2026-12-05 (each differs from what was agreed or from the house rules):
1. The toe and heel edges read as a thin lip, not a finish: it asks for a narrow binding like the top band. The plan
   agreed with the user was every edge folded back (two knit layers, a rolled edge).
2. The toe post disappears between the toes short of the footbed. It runs from 4 mm inside the sole through the web to
   the boss (measured), but the body's toes touch each other, so from the front the toes close over it as real toes in
   front of a post do; parting them would mean reshaping the body's feet.
3. The buckle has no prong, holes or keeper loop. It is a slide buckle (friction across the middle bar, no prong);
   small hardware is painted (house rule). A keeper loop for the end is a possible addition.
The user's answer, 2026-12-06: keep all three as they are ("these details are so small I doubt anyone would even
notice the suggested changes").
Answered here: the stepped top of the heel opening is the cut under the ankle strap's middle, covered by the strap,
which is on the same skin weights and does not slide.

Could not judge (all four looks): whether the straps and post are anchored in the sole (they go 4 mm in; a cut view
would show it), the band's grip, the buckle edge-on, stretch over the heel. The top band's and leg's facets are the
body mesh's (about two dozen faces round a thigh).

Differences from the reference it listed: the sole thinner (about 14 mm) than the source's platform with a pale
sidewall, and the thong straps narrower (both as agreed with the user: the sole as it was, 8 mm bands); the top band
thicker than the source's thin piping; the heel opening taller than the source shows; a knob on the toe post.

<!-- audited-meshes
HUM_F.glb 896206b3d94c5e50cc39cf0457b1d341cdd1879c4e2c8d44845895c9e2ad37fd
-->
