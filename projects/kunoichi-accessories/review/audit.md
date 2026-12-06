# Garment review: Kunoichi Headband

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit kunoichi-accessories --stamp`.

Build 1.0.0.15 (2026-12-05; 1.0.0.14 the same but the hip cord's winding). Changed in 1.0.0.14: the hip cord follows the skirt's channels' top, which now rises
30 mm to the centre back (tools/create_kunoichi_accessories.py), and the fan was placed again against it. The headband
and its tails are unchanged.

1.0.0.24 (2026-12-06): the fan and its hip cord moved to the Top, Skirt and Fan (the user: the fan is part of the
costume); their record is in `projects/kunoichi-clothes/review/audit.md` from now on, and what this file says of them
below is their history. This item is the headband, its knot and tails, unchanged (A and B as before).
Alone the headband follows Head_M only, which Divine would export without weights: one hidden vertex on its inner face
behind the head takes 2/255 of Neck_M (as the Aerobics headband, which passed in game); it strays 1 mm at most.

1.0.0.25 (2026-12-06): re-exported because the headband shares its maps with the fan, which was opened and given a
real texture (the atlas re-packed, the headband's colours re-solved). The headband and its tails are the same mesh and
weights, vertex for vertex (0.0 mm, 0.0 weight against `kunoichi-pre-open-fan.blend`); only their UVs and maps moved.

1.0.0.27 (2026-12-06): in game on 1.0.0.26 the tails clipped inside her back, standing still and moving, with A's
colliders and with B's (the user). The hung shape the cloth is driven toward stays clear of the back in the idle, walk
and run, human and elf (`check_kunoichi_poses.py`: no tails x body pairs); the colliders were the cause: A's three
upper-back spheres sat with their backs 2 mm inside the skin, so the tails came to rest inside it, and B had none. Now
both headbands have the same set (`tools/preview_kunoichi_tails.py` fit=1): the neck capsule and nape-bow sphere as
before, and a chain of five 45 mm spheres down each tail's line (x +-0.045, z 1.56 to 1.36, linked into capsules) on
Chest_M, each touching 3 mm outside the skin straight behind it (13 spheres; Larian's female body set has 19). The
test is now the tails' length: A keeps the long tails (mesh, weights and cloth unchanged; new UVs, as the atlas also
holds B's tails); B's end above the shoulder blades (`projects/kunoichi-accessories-b`). Cloth settings unchanged
(Robe_D's, drive 50, area wind). In Blender's cloth with the new set, A's tails hang 17-20 mm off the back at rest and
standing (median), none inside; its run and sneak tangle, Blender's own limit, so the game decides those.

1.0.0.28 (2026-12-06): the user, in game on 1.0.0.27: "B looks better. the clipping is still there, but since it's
shorter it's less often and noticeable", then "build the B at 200 test". This item now has the short tails
(KN_HeadbandTailsB, formerly test B; the long tails are no longer exported), named "Kunoichi Headband", at Robe_D's pull
toward the skinned shape (AnimDriveSpringForce 50). The test item (`projects/kunoichi-accessories-b`) is the same mesh at
200. The sections below were rewritten for the headband alone (the fan's rows are in the clothes' audit since 1.0.0.24).
Renders: `renders-1028/`.

1.0.0.29 (2026-12-06): the user, in game on 1.0.0.28: "Let's go with the stiffer tails, that all looks good", and "paint
it the same silk-like texture as the lower pieces". This item's tails now pull toward their skinned shape at 200
(cloth.json, AnimDriveSpringForce); the test item and its project are gone (its record: `audit-test-b.md`). The short
tails are the one tails object again (KN_HeadbandTails; the long ones are no longer built), and the atlas was laid out
without the long tails (main density 2804 -> 3423 texels/m). The satin is the Top, Skirt and Fan's: one tone (0.55),
roughness 0.80, no crepe scan, no drawn folds, no AO (texture_kunoichi.py SATIN_FLAT); the red solves to within 1% of
the clothes'. The headband and tails are 1.0.0.28's mesh and weights, vertex for vertex (0.0 mm, 0.0 weight against
`kunoichi-pre-headband-final.blend`), so the 1.0.0.28 review stands; only their UVs and maps moved. Textured beside
the top and skirt: `textured-1029/`.

1.0.0.30 (2026-12-06): the user: "make the tied knot or alternatively, paint the appearance of one if you feel that
detail would not be noticed at reasonable distance". Modelled, as the knot's outline is what reads at a distance (a
painted ball still has a ball's outline). Built as the pack's back view shows it (`reference/pack/back.png`): the band's
two ends gather into a core and a loop of the band (its own 3 mm stadium section, 30 mm wide, narrower where it turns
over the top and bottom, fuller across the back, pressed flat against the band in front) wraps round it on a 22-degree
slant, as one end passes over the other; the band narrows to 55% of its width and stands out by
up to 1.8 mm over the last 24 degrees each side; the tails leave the knot at 45% of their width and spread and open to
all of it 35 mm below the knot's bottom (all [mine], `tools/create_kunoichi_accessories.py` GATHER_*, KNOT_WRAP_W,
TAIL_GATHER, KNOT_TILT); the tails leave it a little apart (their spread at 80% there). The knot's outer size is the ball's (36 x 22 x 29 mm), so the tails' pin is unchanged. The knot is a
separate wrap over a ring that still runs on under it, hidden by the knot. Renders: `renders-1030/`.
First review round (fresh eyes, on the straight wrap): the knot read as "a neat sleeve" or bead, with no crossing of
the ends and the tails leaving side by side; and a small lump on the band's inner face at the knot. The lump was real:
the wrap's fuller front stood about 1 mm through the band's inner face toward the scalp. Fixed: the wrap flat and
pressed in front, slanted, as wide as the band, the tails apart.
Measured: headband 3874 v, 7744 tris (4236 before); crossings at rest, all inside the knot: band, core and wrap 392,
the tails' gathered tops 62, tails with the knot 266 (export gate JOINTS_BODY_HB, JOINTS_TAILS). UV gate: 41 overlap
cells, four pairs of neighbouring faces, all inside the knot (the core under the wrap; the tails' tops in it), on flat
satin: nothing to see. The tails' tops' UVs stretch to 1.86 where they gather (flat satin, so it doesn't show). In
Blender's cloth with the shared colliders: nothing inside the body at rest, in the idle or in the walk; off the back
23.4 / 21.3 / 22.6 mm (median).

## Design

- What it is: a cloth band tied at the back of the head in a knot, with two ribbon tails that end above
  the shoulder blades in slanting points.
- Could it be cut and sewn; what each piece is made of: a cloth band and two cloth ribbons, tied; as before.
- Would a garment designer do it this way; what each piece is for: the band holds the hair off the face; the tails are
  the knot's ends. Short tails keep clear of the back, where the long ones rested on it. The knot is the band's ends
  gathered and wrapped by a loop of the band (1.0.0.30).
- Which part of the costume: an optional extra (Underwear slot); the costume makes sense without it.
- When she moves, what keeps each piece in place: the band on Head_M; the tails pinned at the knot, cloth below it,
  driven toward their hung shape (Head_M at the knot to what they would lie on over 9 cm).

## Fit

- Which pieces hang and which are tight: the band is snug on the head (inner face 1.5-3.5 mm off the median head; the largest of the 31 heads 1.2 mm under its outer face at worst); the tails hang.
- Where the tails leave the body: they hang plumb from the knot and reach nothing at rest; nearest 9.4 mm to what is
  behind them (the top's strap and bow, the neck) on the workbench. In Blender's cloth with the shared colliders: off
  the body 22 mm (median) at rest, 22 standing, 24 walking (after the 1.0.0.27 review's fix); none inside in the idle and walk loops (the long tails: 517
  free vertices inside in Blender's idle loop).
- Length and where the edges fall: the tails' points at z 1.518; widths as the long tails' down to there (26 mm at the knot,
  widening).

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Headband | snug | its tension round the head | over the hair | closed, 2.9 mm | rounded | the back knot |
| Knot: core | rigid | the band's gathered ends | under the wrap; over the band's back and the tails' tops | closed | rounded | — |
| Knot: wrap | rigid | its tension round the core | over the core and the tails' tops | closed, 3 mm | rounded | a closed loop |
| Tails | hang (cloth) | the knot | under the knot; behind the neck, the top's strap and bow, clear of them | closed, 1.2 mm | slanting points | free, 20.4 cm below the knot's centre (z 1.518) |

At rest (1.0.0.30) the tails' own crossings are 70 triangle pairs and 340 with the band and knot (the pinned tops inside
the knot), all by design, counted in the export gate (`tools/export_kunoichi.py` JOINTS_TAILS); 151 and 265 before the
tied knot. Tails 5328 triangles (the long tails' 7992).

## Opening

The headband ties at the back: untying the knot opens it. In the mesh the band is still one ring under the knot,
hidden by it (the user asked for the knot's look; 2026-12-06).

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

Fourth look (2026-12-06, build 1.0.0.24, the headband alone; 13 renders in `renders-1024/`): the same headband faults,
1-3 and 7 above (the ball knot on a seamless ring, no opening, the tails tucked under it, the tails splaying in a V and
bending sharply on the upper back); the headband is unchanged. Could not judge the band on a head, nor the tails' cut
ends. Open, with the user (the tails' A/B is still to be judged in game).

Could not judge (views to add): the fan's face and end textured; the headband on a head with the ponytail; the tails'
kink near their ends; the tails' tips and edges close up; whether the cord sinks into the fan's face.

Differences from the reference it listed: the fan at the centre back, closed (the source: at her left front hip,
partly open, tucked into the skirt's waist cord tied in front with tassels); the source shows no tails or knot; the
source's band is deeper and lower on the forehead.

Fifth look (2026-12-06, build 1.0.0.25, the headband re-exported for the fan's maps; 13 renders in
`renders-1025/`): the same faults as the fourth look, nothing new: the knot a smooth ball narrower than the tails with
small jagged bits under it that read as cut ends (a maker would tie the band's own ends in a flat knot), and the tails
straight and flat as boards with a sharp bend at shoulder height. It could not judge the band's fit with head and hair
hidden, nor the tails' cut ends. Put to the user (open since 2026-12-05).

Sixth look (2026-12-06, build 1.0.0.27, A and B side by side; 13 renders each in `renders-1027/`, both items'): for A
the same faults as before, nothing new (the band a closed ring with no opening, the knot a smooth ball, the tails a
separate piece under it); it found A's tails hanging straight and could not tell whether their bend at shoulder height
is the tail lying over the back (it is: there they meet the upper back, 0 mm at the nearest, and are cloth from there in
game). Its one new fault was B's (`audit-test-b.md`, the test item's record). Could not judge: the band and tails against the head and ponytail, the
tails' thickness and cut ends close up, movement.

Seventh look (2026-12-06, build 1.0.0.28, the Headband with the short tails; 13 renders in `renders-1028/`): the open
faults again (a ball knot on a closed ring, no opening, the tails a separate piece tucked under it with jagged bits at
its base), and one point not raised before: each tail widens from 26 mm at the knot to 46 mm at its end, where a ribbon
is one width throughout. That widening is drawn from the reference pack's back view (`TAIL_W`, [pack]; the source shows
no tails), so it is a design question, put to the user with the knot faults rather than changed during the stiffness
test (the test item shares the mesh, so it does not bias the test). Sound: the tails hang plumb, flat, clear of the nape
hollow, ending above the shoulder blades; the band has thickness and rounded edges. Could not judge: the band on the
head and with the ponytail, the tails' cut ends close up, movement (clay-three-quarter may show the right tail's end
near her left shoulder top: at rest it is 9.4 mm off what is behind it at the nearest, on the workbench).

2026-12-06, after 1.0.0.29: the user on the tails' widening (seventh look): "I think the tails width is fine". Settled;
the width stays as drawn.

Eighth and ninth looks (2026-12-06, build 1.0.0.30, the tied knot; 13 renders in `renders-1030/`): the first, on the
straight wrap, found the knot "a neat sleeve" and a lump on the band's inner face (fixed, 1.0.0.30 note). The second,
on the slanted wrap: no faults; it read the item as "a hachimaki-style satin headband ... tied in an overhand knot at the
back", and the opening as untying it. Could not judge: the band on the head and with the ponytail, the tails' cut ends
close up, the join of the tails under the knot from below, movement. The ball knot, closed ring and missing opening
(open since 2026-12-05) are closed by the tied knot.

<!-- audited-meshes
HUM_F.glb b69691de4122811a527d3398080d55ba740f6ea22bac11d99894025ae19ce319
-->
