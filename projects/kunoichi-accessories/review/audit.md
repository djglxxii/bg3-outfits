# Garment review: Kunoichi Fan and Headband

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit kunoichi-accessories --stamp`.

Build 1.0.0.15 (2026-12-05; 1.0.0.14 the same but the hip cord's winding). Changed in 1.0.0.14: the hip cord follows the skirt's channels' top, which now rises
30 mm to the centre back (tools/create_kunoichi_accessories.py), and the fan was placed again against it. The headband
and its tails are unchanged.

## Design

- What it is, in plain words: a closed folding war fan carried upright at the centre of her back, held by a white
  cord round her hips; and a cloth headband tied at the back of the head with two hanging tails.
- Could it be cut and sewn; what each piece is made of: the fan is wood guards and ribs with paper leaves, closed, a
  metal rivet at the pivot (ribs, leaves and rivet painted); the hip cord is a round braided cord; the headband is a
  cloth band with two cloth tails.
- Would a garment designer do it this way; what each piece is for: the cord carries the fan; the headband holds the
  hair off the face. Open (independent review): the cord is a closed ring with no knot, and the headband's knot reads
  as a bead with the tails tucked under it.
- When she moves, what keeps each resting or lapped piece in place: the fan is pressed against her back by the taut
  cord that crosses it, and moves on the back channel's weights (rigid: Root_M 0.70, Spine1_M 0.21, the hips' twist
  bones 0.09); the cord on the channels' and the skin's weights. Open (independent review): one pass of the cord lets
  the fan turn and slip when she bends or sits.

## Fit

- Which pieces hang and which are skin tight: the cord is taut round the hips; the fan is rigid; the headband is snug
  on the head; the tails hang.
- Where each hanging piece leaves the body and what it bridges (hull depth, mm): the cord lies on the hull of what it
  crosses (body, skirt, sash and fan): over the fan and across the small of the back without dipping; at least 1.7 mm
  off the skin (2.5 mm off the hull [mine]). The tails hang plumb where nothing is behind them, lying on what they reach (7% of their length within
  1 mm of it), up to 54 mm free.
- What each skin-tight piece shows of the form under it: the headband's inner face 1.5-3.5 mm off the median head; the
  largest of the 31 heads 1.2 mm under its outer face at worst.
- Ease, length and where the edges fall: the cord at pack 110.8-114.0 cm (just over the channels' top); the fan pack
  98-120 cm, leaning 19.1 degrees top in, its face 14 mm off what it rests on (mean), 42 mm at most (placed again on drape h).

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Fan | rigid | the hip cord across its back | over the back channel and the half-skirt's top, under the cord; the cord's tension holds it | solid, 19 mm closed | rounded guards | its pivot end, down |
| Hip cord | taut | its own tension round the hips | over the skirt's channels' top and over the fan | closed cord, 5 mm | round | a closed ring (open: no knot) |
| Headband | snug | its tension round the head | over the hair | closed, 2.9 mm | rounded | the back knot |
| Knot | rigid | the band | over the band's back and the tails' tops | closed | round | — |
| Tails | hang | the knot | under the knot; they lie on the neck, the top's strap and bow | closed, 1.2 mm | slanting points | free |

Measured on the workbench 2026-12-05: no open edges on any of the four pieces. At rest the fan and cord cross nothing;
in the game's loops (pinned skirt faces only), most pairs per loop, 1.0.0.13 -> 1.0.0.14: the cord against the skirt
0 in idle, walk, run and sprint (61, 68, 44 before), sneak 292 -> 206, sit 222 -> 80; the cord against the body 0 in
idle, walk and run as before, but more where the hip flexes at her right open hip: landing 0 -> 88, pick-up 84 -> 116,
inspect 86 -> 152, sprint 82 -> 104 (the check's depth stops at 30 mm). Watch it in game. The fan against the held
skirt: 25 in the sprint, 12-13 in the sneak walk and jump (0 before), where the half-skirt rises behind the fan.

Construction check (`check_garment.py --construction`, 2026-12-05, `construction-check.json`; hanging: the hip cord;
cords: hip cord and tails). The first run found the hip cord with no back layer: the half of its tube facing the body
was wound inward (720 edges between opposite-facing faces; `tools/kunoichi_lib.py` ring_cord oriented every face away
from the body's axis). Fixed in 1.0.0.15: each face points away from the cord's own axis; 0 such edges. Then 3
warnings, each answered:
- KN_Fan, 1% back layer: a closed solid 19 mm thick (one part, no open edges, outward volume 177 cm3), thicker than the
  check's reach. Right as it is.
- KN_FanCord, 2 cord ends at her open hips (x +-157): the cord is one closed ring (no open edges, Euler number 0); the
  check takes the two ends of its long axis. Not ends; but a ring with no knot is fault 4 above, put to the user.
- KN_HeadbandTails, 4 ends: the tails' tips (z 1.416) are cloth points, closed, the tails' own ends; their tops (z
  1.722) stop short of the knot, reaching nothing within 4 mm: fault 3 above (the raw spikes by the knot), put to the
  user with the knot's remake.
The hip cord on the tape-measure line: 2.4 mm inside the hull at most, p95 -2.4.

## Opening

The headband ties at the back. The hip cord shows no knot (open, independent review): as built it has no opening.

## Independent review

The garment-reviewer (2026-12-05) saw the 18 renders in `renders-1014/` (clay on the body, alone, one colour per piece,
close-ups of the fan in the cord from behind and the side, the fan's top at the cord, the cord at the front and her
left, the headband's back knot, front and tails; the head is hidden in every render) and the source picture.

Faults; the fan's hold and the hip cord's missing knot date from the item's first build, the headband is unchanged;
put to the user as questions on 2026-12-05 rather than fixed in 1.0.0.14, whose change is the skirt:
1. The headband's knot reads as a bead with the tails tucked under it: a maker would tie the band's own two ends in a
   flat knot and let them run on as the tails.
2. So nothing shows how the headband goes on or off; untying a real knot would be its opening.
3. Jagged points stick out at the tails' tops beside the bead: a raw cut that a real knot would hide.
4. The hip cord is a closed loop with no knot, bow or ends: a maker would tie it beside the fan with finished ends.
5. One pass of the cord holds the rigid fan, so it would spin and slip when she bends or sits: a maker would wrap the
   cord twice round it or hang the fan by its own loop from the cord.

Second look (2026-12-05, after drape h: the cord and fan placed again on the final channels; the 18 renders redone in
`renders-1014/`): the same five faults, all in pieces unchanged in their design, and two more, also put to the user as
questions rather than fixed in 1.0.0.14:
6. The headband is an even closed hoop with no seam or ends: a tied band would run its ends into the knot, a little
   gathered beside it.
7. The tails' last 5 cm split and kink into a zig-zag (alone-her-left); cloth would curve smoothly. They are cloth in
   game, so their rest shape is only where they start.
It also could not judge the arm's clearance past the fan's top in motion, and the fan's contact with the seat.
Third look (2026-12-05): the hip cord lifted from 0.8 to 2.5 mm off the hull (it met her right open hip in the landing,
pick-up and inspect), the 18 renders redone: no new fault and none withdrawn (the 1.7 mm does not show at this scale).

Could not judge (views to add): the fan's face and end textured; the headband on a head with the ponytail; the tails'
kink near their ends; the tails' tips and edges close up; whether the cord sinks into the fan's face.

Differences from the reference it listed: the fan at the centre back, closed (the source: at her left front hip,
partly open, tucked into the skirt's waist cord tied in front with tassels); the source shows no tails or knot; the
source's band is deeper and lower on the forehead.

<!-- audited-meshes
HUM_F.glb 3c58b3269cf351752a5cae61e41fa68a928d373e8368b0e5ccca3e59ff7a8b70
-->
