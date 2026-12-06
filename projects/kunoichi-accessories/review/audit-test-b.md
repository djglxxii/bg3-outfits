# Garment review: Kunoichi Headband (Test: stiffer tails)

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit kunoichi-accessories-b --stamp`.

Build 1.0.0.14 (2026-12-05). B is the collider test variant of A: tools/export_kunoichi.py exports one mesh and writes
it to both items; only B's cloth colliders differ (no upper-back capsules). Its meshes are A's, byte for byte, so this
review is A's: `projects/kunoichi-accessories/review/audit.md`, renders `projects/kunoichi-accessories/review/renders-1014/`.
1.0.0.24 (2026-12-06): the fan and its hip cord moved to the Top, Skirt and Fan; B, like A, is now the headband, its
knot and tails, unchanged. A's renders of this build: `projects/kunoichi-accessories/review/renders-1024/`.
1.0.0.25 (2026-12-06): re-exported with A for the fan's new maps; the same mesh and weights, new UVs and maps. A's
renders: `projects/kunoichi-accessories/review/renders-1025/`.
1.0.0.27 (2026-12-06): B has its own tails. Both 1.0.0.26 tests' tails clipped inside her back in game (the user); the
cause was the colliders (A's sat 2 mm inside the skin, B had none: A's audit, 1.0.0.27). Both now share one set, a
chain of spheres 3 mm outside the skin down each tail's line, and the test is the tails' length: B's
(KN_HeadbandTailsB) are the same ribbons ending above the shoulder blades, at z 1.518, 20.4 cm below the knot's centre
(A's 30.9 cm), where a plumb drop from the knot stands about 15 mm off her back (`TAIL_END_B`, [mine]). The headband,
its knot, maps, cloth settings and colliders are A's. Renders: `renders-1027/`.

1.0.0.28 (2026-12-06): the user picked the short tails ("B looks better"; the clipping "less often and noticeable")
and asked for "the B at 200 test". The Headband (`projects/kunoichi-accessories`) now has these short tails; this item is
its test: the same mesh, maps and colliders, with the tails' pull toward their skinned shape (AnimDriveSpringForce) at
200 against the Headband's 50 (200 from Larian's cloth range, 25-250 across their banks [mine]). The skinned shape
crosses nothing in the idle, walk and run, human and elf, so a stronger pull should hold the tails nearer it, at the
cost of less swing. Named "Kunoichi Headband (Test: stiffer tails)". The mesh's review is the Headband's
(`renders-1028/` in its project).

## Design

- What it is: A's headband, a cloth band tied at the back of the head in a knot, with two ribbon tails that end above
  the shoulder blades in slanting points.
- Could it be cut and sewn; what each piece is made of: a cloth band and two cloth ribbons, tied; as A.
- Would a garment designer do it this way; what each piece is for: the band holds the hair off the face; the tails are
  the knot's ends. Short tails keep clear of the back, where the long ones rested on it. Open as A's: the knot reads as
  a bead with the tails under it.
- Which part of the costume: an optional extra (Underwear slot); the costume makes sense without it.
- When she moves, what keeps each piece in place: the band on Head_M; the tails pinned at the knot, cloth below it,
  driven toward their hung shape (Head_M at the knot to what they would lie on over 9 cm).

## Fit

- Which pieces hang and which are tight: the band is snug on the head (as A); the tails hang.
- Where the tails leave the body: they hang plumb from the knot and reach nothing at rest; nearest 9.4 mm to what is
  behind them (the top's strap and bow, the neck) on the workbench. In Blender's cloth with the shared colliders: off
  the body 22 mm (median) at rest, 22 standing, 24 walking (after the 1.0.0.27 review's fix); none inside in the idle and walk loops (A's long tails: 517
  free vertices inside in Blender's idle loop).
- Length and where the edges fall: the tails' points at z 1.518; widths as A's down to there (26 mm at the knot,
  widening).

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Headband | snug | its tension round the head | over the hair | closed, 2.9 mm | rounded | the back knot |
| Knot | rigid | the band | over the band's back and the tails' tops | closed | round | — |
| Tails | hang (cloth) | the knot | under the knot; behind the neck, the top's strap and bow, clear of them | closed, 1.2 mm | slanting points | free, 20.4 cm below the knot's centre (z 1.518) |

At rest the tails' own crossings are 151 triangle pairs and 265 with the band (the pinned tops inside the knot), all by
design, counted in the export gate (`tools/export_kunoichi.py` JOINTS_TAILS); A's 151 and 263. Tails 5328 triangles
(A's 7992).

## Opening

As A: the headband ties at the back.

## Independent review

Until 1.0.0.26 B had A's meshes, so A's review stood: see its "Independent review" (2026-12-05), whose five faults are
put to the user as questions.

1.0.0.27 (2026-12-06): the garment-reviewer saw A's and B's 13 renders each (`renders-1027/` in both items) and the
source. Its faults in both are A's open ones (a closed ring with no opening, a ball knot, the tails a separate piece
under it), put to the user on 2026-12-05. One new fault, B's alone: about three-quarters down, each tail bent at a sharp
crease and the ends forked apart in mid-air (alone-back, pieces-back, alone-her-left). Cause: B's sideways spread and
widening were scaled to its own length, so A's spread to the end (55 mm off the centre) and its flare were crowded into
B's last few cm, with a bend at the nape. Fixed: spread and width now follow A's ribbon by height, so B is A's ribbon cut
shorter (`tools/create_kunoichi_accessories.py`, `TAIL_END_A`; A's mesh unchanged). Re-rendered: the tails run straight
to the cut (alone-her-left, pieces-back); the renders are now labelled "test A (long tails)" and "test B (short
tails)", as the reviewer asked.

HUM_F.glb fe5d5eeef71171b247bd2a41be024c51aa58d2a0e74bdfa39ac052ad09ffb2f1
-->
