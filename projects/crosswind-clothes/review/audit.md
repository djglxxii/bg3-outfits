# Garment review: Crosswind Jacket and Suit Top

The questions and rules: docs/garment-review.md. Replace every TODO, then `python outfit.py audit crosswind-clothes --stamp`.

Built so far (2026-12-17, stage 3): the suit top as the blind tailor's bodysuit (build sheet
`docs/pattern-from-description/crosswind-bodysuit-build-sheet.md`, route B, the user: "go with cutting the openings as
shapes with the tailor's numbers"): the body `CW_SuitTop` (`tools/create_crosswind_bodysuit.py`, a fork of the v3
leotard script) and the stand collar `CW_SuitCollar` (`tools/create_crosswind_collar.py`). Still to build in this item:
the jacket, chest tabs, hem rings, gloves and wrist cuffs. Renders: `projects/crosswind-clothes/review/bodysuit-v3/` (after the collar-foot fix; `bodysuit-v2/` reviewed)
(body and collar; `bodysuit-v1/` the body alone). The v3 leotard (`leotard-v3/`) is superseded and kept in the
workbench as `v1_CW_SuitTop`; its review is under Independent review, below.

## Design

- What it is, in plain words: a sleeveless high-necked bodysuit with high-cut legs, in one stretch leather-look
  cloth, and a funnel stand collar sewn over its neckline, closed by a zip at the centre front. The colour blocks,
  the zip and the leather's grain are painted (the user, 2026-12-17: "We can paint on color pattern and texture
  details").
- Its part of the costume: the camp clothes item's base layer, under the cropped jacket, the leggings and the belt;
  always with the jacket (the user, 2026-12-17).
- Could it be cut and sewn; what each piece is made of: yes. The body is a front and a back (the tailor's pattern 1),
  joined at the shoulders, the sides and the crotch; the collar is a band of two layers (outer and lining) with a
  turned top and a flared edge band, sewn on at its foot. Off the body (alone-front, alone-side, alone-from-above): a
  one-piece bodysuit with a round funnel collar, two plane-cut armholes and high-cut legs; no points, dents or edges
  following a fold of the body.
- Is every opening a shape a maker would cut: yes, each placed by its own numbers (stage3-bodysuit.json `openings`,
  the collar's report from create_crosswind_collar.py):
  - neck: an oval cylinder (centre y -12 mm, radii 80 across and 52 front to back, leaning back 12 deg), set from the
    tailor's neckline (153.0 CF, 156.8 side, 158.0 CB) as high as HUM_F's body mesh allows (151.1 CF, 155.2 side,
    156.9 CB, 4.5 mm or more under the mesh's end); built edge 0.00 mm off its oval. Its front dips into the hollow
    at the base of the throat (the cloth lies in it); the user accepted it, and the collar covers it;
  - armhole: one plane, x = 0.1388 - 0.1326 (z - 1.39) + 0.0404 y, fitted to the tailor's armhole edge (misses his
    positions by up to 9 mm); built edge 0.00 mm off it;
  - legs: the tailor's leg line as keys (front 2.1 from CF at 97 to 8.3 at 111.5, over the hip bones, the side at
    116; back 15.6 round from CB at 113.5 to 10.8 at 98), Harlequin's crotch and gusset (passed in game);
  - collar top: an oval (radii 62 across, 58 front to back, centre y -16 mm) in a plane leaning back, built 0.00 mm
    off it; its foot: an oval cylinder on the neck oval's axis, 14 mm wider, where it cuts the bodysuit.
- Would a garment designer do it this way; what each piece is for: the body carries the colour blocks; the collar is
  the design's tall stand with its bright edge band; the zip lets the head through.
- When she moves, what keeps each resting or lapped piece in place: nothing rests; the stretch holds the body, and
  the collar is sewn to it.
- Where each piece ends, and whether the source shows that end or it is a guess: the collar's top at the tailor's
  heights, Larian's Nightsong collar (157.7 CF, 159.6 side, 161.5 CB; seen in the source: a tall collar to the jaw);
  armholes cut in, the foot at 138.6 (the tailor 140.5; seen); legs high-cut, the side at 115.3 (seen).

## Fit

- Which pieces hang and which are skin tight: the body skin tight (shell median 3.6 mm off the skin with the edges'
  room); the collar stands off the neck as a funnel.
- Where each hanging piece leaves the body and what it bridges (hull depth, mm): none hangs. The body bridges the
  cleavage (stretch); the collar stands 6-12 mm off the neck and head at its top (inner face), its lowest rows
  2.8 mm at the closest, never through the bodysuit (0 triangles above the foot).
- What each skin-tight piece shows of the form under it: the bust, spanned across the cleavage (it reads as one
  shelf in front: found by me, left as it is by the user's "fix nothing and move on"), a faint nipple rise, the ribs,
  the small of the back, the seat; belly and mound on Harlequin's smooth envelopes.
- Ease, length and where the edges fall: none in the body (stretch). The collar's top 6-12 mm off the neck (the
  tailor 7.1-8.4; at 7.5 its band touched the jaw at the side, 0.8 mm, so 12 [measured]); its foot 6.9-29.5 mm under
  the bodysuit's neck edge (vertical), so the collar's line is the one that shows. Armhole foot 138.6, 1.9 cm under
  the tailor's (found by me; the user: move on). Edges 3.9-6.6 mm off the skin.
- Each joint a piece crosses, and whether it creases there and how: the crook of the hip at the leg line (no folds,
  as Harlequin's); the neck turns inside the collar (the room is 6-12 mm; the pose loops judge it at stage 4).
  Creases at the armholes, the waist and the collar's front go in the normal map at the texture stage.

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness (layers, mm) | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Bodysuit (CW_SuitTop) | tight | stretch round the ribs and through the crotch; the shoulders | under the collar at the neck, sewn; under the leggings, the belt and the jacket (to come) | 1 layer; the turned edges' facing under it: 12% of the piece has a back layer, 1.9 mm apart | turned 2 mm rim with an 8 mm facing at the neck, armholes and legs | no ends: closed loops round each opening |
| Stand collar (CW_SuitCollar) | stands (a funnel, sewn at its foot) | sewn to the bodysuit at its foot; the zip closes it at the centre front (painted) | over the bodysuit's neck edge, 6.9 mm or more lower all round | outer and lining: 98% has a back layer, 1.4 mm apart | top rolled closed over a 10 mm band flared 15 deg out; foot closed, sewn | no ends: one closed loop |

check_garment `--construction` (projects/crosswind-clothes/review/construction-check.json): the collar thickness and
edges ok; the bodysuit thickness ok, "edges closed" WARN, 5 open loops 3,062 mm: the facings' hidden inner ends (neck,
two armholes, two legs), the known false alarm. Dents (dents-bodysuit.json): 0 clusters on either, p99 0.68 and 0.55
mm. Self crossings 0; body points through the shell 0; collar through the bodysuit 0.

## Opening

Stepped into through the neck and pulled up over the hips, arms through the armholes, the head through the collar:
its top is 37.6 cm round, and the zip from 146 to the top (about 12 cm, painted, its opening implied) opens it to
about 61 cm over a 54.9 cm head. No rigid ring.

## Independent review

2026-12-17, garment-reviewer on `leotard-v1/` (all 50 renders of stage 3 leotard v1) with the HUM_F table. Faults,
each waiting for the user's word (nothing changed yet):
1. Front neckline dips into a small V at the centre front (close-neck-front, clay-front): the edge follows the hollow
   at the base of the throat. Redraw as one smooth curve.
2. The back leg line pinches into the seat cleft, with a notch and flap where the back meets the gusset
   (close-seat-back). Run it straight across into the gusset.
3. A thin fin stands above the rolled rim at the centre back of the neck (close-neck-side-on).
4. The armhole's bottom folds into a small hook near the armpit, at the back (close-armhole-back).
Could not judge: ease (girths not given), whether the neckline sits on the neck's base, seams (one colour), the
layers at the armhole section, the side strap between the cut-out and the leg line (about 3 cm by its eye; it may
roll), a deep armhole in a raised-arm pose, faceted edges.
Added by the session: the side strap is 10 mm at the side seam (cut-out bottom z 1.158, leg line's apex 1.148).

The user, 2026-12-17: "fix the neckline, fin, armhole hook and side strip; keep Harlequin's seat". Done (v2,
`leotard-v2/`):
1. Neckline: fixed. The front above the bust moves along level rays from the neck's axis onto the section's hull
   (bridging the hollow at the base of the throat), and the neck curve is projected along those rays: the front edge
   is a level U, z 1.508 at the centre rising to 1.522 at 56 mm out. A small step shows at the sides of the neck
   where the zone ends (close-neck-front), under the collar's overlap.
2. Seat: kept as Harlequin's (the user).
3. Fin: not a fault of the mesh. With her right half removed the same view shows none
   (reference/game/workbench/build-crosswind/fin-check): it was the far side's facing seen edge-on through the neck.
4. Armhole hook: NOT fixed after three attempts (moved keys; outward-only bridging of the armpit's hollow, which
   found nothing to lift; the bottom redrawn as half an ellipse in the side view, now smooth there). The hook comes
   from the edge following the back armpit fold in and out (x 136, 147, 128 mm) as it rises. Put to the user. The user's
   answer, the same day: "let's make the jacket mandatory. it's part of the look": the Suit Top split item is dropped,
   so the jacket always covers the armhole and the hook is left as it is. Revisit if the leotard is ever worn alone.
5. Side strip: fixed. The leg line's apex at the side is 1.120: the strip is 38 mm.
Checks after v2: self crossings 0, body points through 0, dents 0 clusters, valley 0-2 mm, construction as before.

The user, the same day, on v2: "I suspect you are performing the cardinal sin of cutting the arm holes around the arm
rather than naturally forming them as part of the garment in isolation"; "even the neck area looks like you're cutting
around rather than making a smooth oval/circular opening". Right: every opening was drawn on the skin. AGENTS.md,
the garment review (section 1), close-fitting.md section 4 and made-before.md now say so, and v3 (`leotard-v3/`) cuts
each opening as a shape through the whole garment (Design, above). The armhole's foot is a smooth U over the armpit
(reference/game/workbench/build-crosswind/hook3), with no hook. The neckline's front centre is a smooth U.

2026-12-17, garment-reviewer on `leotard-v3/` (50 renders) and `hook3/`, with the HUM_F table. **Closed as superseded
(the user, 2026-12-17: "close the v3 leotard fresh-eyes review concerns as we are no longer use this"):** the suit top
is now the bodysuit of the tailor's build sheet (`docs/pattern-from-description/crosswind-bodysuit-build-sheet.md`),
built new; v3 stays in the workbench as old pieces. The findings, for the record:
1. Neckline not smooth: a point at the centre front, steps and a bulge at each side, two humps behind
   (close-neck-front, close-neck-back, alone-back). Cut it as one smooth oval.
2. Neckline height: the front drops well below the neck's base, the back sits high (clay-front, alone-front).
3. Bodice front reads as two mounds: into the cleavage and tucked under the bust (clay-three-quarter, pieces-front).
4. Crotch narrows to 2-3 cm (close-crotch-from-below); a real gusset is about 6 cm, even.
5. Front leg line kinks into an S at the groin crease (close-leg-front).
6. Back armhole: a hook and a loose sliver at its lowest point (hook3 close-hook-back-nobody); a small tab under the
   armpit at the front (close-armhole-front).
7. Binding band's inner edge is a sawtooth (the -pieces views).
Could not judge: getting the head through (neck 49.5 cm round, the zip's join), the window's top edge off the ribs,
the armhole's depth (foot z 1.385, 139.2 cm over the sole, 2.3 cm under the armpit), elastic in the binding, how the
layers join.

2026-12-17, the bodysuit (`tools/create_crosswind_bodysuit.py`, build sheet route B: openings cut as shapes with the
blind tailor's numbers; renders `bodysuit-v1/`). Found by me: the neckline's front dips into a U in the hollow at the
base of the throat; the bust reads as one shelf where the cloth spans the cleavage; the armhole foot at 137.9, 2.6 cm
under the tailor's 140.5. The user: "overall I think this looks pretty good. The neck 'u' looks like it's simply
following the contours of the suprasternal notch", then "fix nothing and move on". The collar's foot is to overlap the
neck edge by about 1 cm, so the visible line is the collar's own.

2026-12-17, garment-reviewer on `bodysuit-v2/` (48 renders, body and collar) with the HUM_F table. Faults, each
waiting for the user's word (nothing changed):
1. Seat: the cloth sinks into the cleft between the buttocks (clay-back, alone-back, close-seat-back); taut stretch
   would bridge it.
2. Crotch: dented and wrinkled, following the body (clay-front, close-leg-front); a lined gusset lies flat.
3. Nipples: each a small pinched dent (clay-front, alone-from-above, close-armhole-front).
4. Armhole bottom: a sharp V dipping into the armpit hollow (close-armhole-front, -back); wants a rounded underarm
   curve 1-2 cm under the armpit.
5. Collar against the bodysuit: dashes of the bodysuit show through the collar's lowest band at the back and back
   shoulders (close-collar-back-pieces, close-collar-from-above-pieces): the two pass through each other.
6. The bodysuit's neckline inside the collar: wavy, straight-sided, a notch at CF (close-collar-inside-from-above).
7. Armhole facing's inner edge zigzags (close-section-armhole-pieces; section only).
8. Back leg line: flat facets and a notch at the centre where it meets the crotch (close-seat-back; close-up only).
Could not judge: ease (no garment girths), the zip's reach, what holds a 10 cm stand up (interfacing), the collar's
seam at the foot, the jaw against the collar when the head turns or drops, a step at the hip corners where the leg
line meets the side seam.


The user, 2026-12-17: "fix the collar foot showing through, leave the rest". Done (`bodysuit-v3/`): the stand's
rulings now start from the foot as it lies on the bodysuit (both layers' thickness out along the bodysuit's normal),
not from the bodysuit's surface; no bow needed. Collar vertices within 0.5 mm of the bodysuit: 0 (71 before); faces
through the bodysuit: 0, counting every face but the foot's own; close-collar-back-pieces and
close-collar-from-above-pieces show no dashes. Collar dents 0 clusters (p99 0.14 mm); construction as before. Faults
1-4 and 6-8 left as they are (the user).

## Stage 4: skin and poses (2026-12-17)

Skinned by `tools/skin_crosswind_bodysuit.py` (the user: "go ahead with skinning and the pose checks"): the bodysuit on
the body's nearest skin (Harlequin Motley's method), the turned edges on its shell; the collar's foot (rows 0-1) on the
bodysuit's own weights, its top on the neck's skin (body and head B, face bones folded into Head_M), blended up the
stand and averaged over 6 mm, the lining row for row with the outer layer. Collar top on average Neck_M 0.67, Head_M
0.12, Chest_M 0.21.

`tools/check_crosswind_bodysuit_poses.py` (all synthetic poses, the human's and the elf's idle, walk, run and sprint,
and 13 more of the game's loops at 0.1 s; projects/crosswind-clothes/review/stage4-bodysuit-poses.json), with the head
in the test and a baseline: the body's own torso pushed out 3.6 mm (the bodysuit's median offset):
- collar against the head: nothing, in any pose (neck turn 40, head down 25, inspect, praying...); against the body
  and against the bodysuit: nothing (after the foot kept the bodysuit's weights unsmoothed: 66 pairs in the elf idle
  before).
- bodysuit against the arm (idle, walk, flowers: up to 26 mm) and against the body (crouch, sprint, fall, inspect:
  up to 30 mm): the baseline meets the same, within 1-2 mm (arm 25.4 against 26.2; body 30.0 against 29.8): the
  arm sinking into the side and the thighs into the belly are the body's own. Named residue.
- the collar's outer layer against its lining (stand 1 x lining 4) in head-down moves (inspect, praying, pick_up,
  assist: up to 336 pairs): the stand's front folds as the chin drops onto it. Averaging over 12 or 20 mm did not
  lessen it (363, 318). Posed renders (review/stage4-poses/inspect-10.8-collar-front, -side) show a smooth collar,
  no lining through.

## Membrane bodysuit (2026-12-17)

The user asked whether the garment could hold its own shape instead of lying on the skin at every point (the neck U).
Trial: `tools/create_crosswind_bodysuit.py --membrane --tube-iters=3000`. The tube the openings are cut from is a
membrane over the radial grid, held at least the skin's offset out and pulled evenly round and up, instead of one
convex hull per level. The relaxation pulls evenly both ways (V_BACK 1.0). Openings: the same shapes and numbers; the
leg line is still Harlequin's keys. Renders: `bodysuit-membrane/`; the side-by-side is `membrane-compare-1/2.png`.

- Neck: the cloth spans the hollow at the base of the throat. The front of the neck edge is 5 mm higher (151.0 cm);
  the collar foot is at least 8.0 mm under it (6.9 mm before).
- Nipple: no pinched dent; the cloth goes smoothly over it.
- Armhole front: spans the hollow in front of the armpit, standing up to 14 mm off the skin there (the jacket covers it).
- Seat and crotch: unchanged (the leg line's keys hold them).
- Checks: 0 self-crossings, 0 body points through, shell offset median 3.74 mm, facing min 1.74 mm.

A whole-membrane build with every opening a shape (`tools/create_crosswind_bodysuit_membrane.py`: leg openings as
flat cuts, a 3 cm gusset strip, give 0.0007) was tried next. Its gusset failed three times (tails on the inner thighs, a
hole, a folded grid), because the radial grid's lowest rays run between the thighs. The user: "let's just go with the
first membrane version with just the arm and neck fix." Saved to the workbench (backup:
`crosswind-before-membrane.blend`); the collar was rebuilt on it, then reskinned and pose-checked
(`stage4-bodysuit-poses.json`). The pose results match the earlier version: the collar never meets the head, body or
bodysuit; the bodysuit against the arm and body, 26.1 and 29.9 mm, matches the 3.6 mm baseline's 25.4 and 30.0; the
collar's two layers still fold in the head-down moves (324 pairs).

## Jacket (2026-12-17)

Built: `CW_Jacket`, `CW_JacketCollar`, `CW_JacketCuffs`, `CW_JacketHardware` (`tools/create_crosswind_jacket.py`, report
`stage3-jacket.json`), from Marvelous Designer drape e (`tools/crosswind_md_jacket.py`, full-grain leather; the user
approved the drape alone and worn). Cuffs (`tools/create_crosswind_jacket_cuffs.py`) and collar made in Blender as
stiff bands (the user, 2026-12-17, after the leather cuffs bunched in three drapes and the draped collar buckled at her
left back through three fixes). Renders: `jacket-clay/`.

### Design

- What it is: a cropped leather flight jacket worn open, three-quarter sleeves gathered into snapped cuffs below the
  elbow, a stand collar, a hem band, two strap tabs with bars on the upper fronts, a zip (tapes painted; slider and
  pull modelled at the left hem) and a D-ring on a keeper at each side seam.
- Could it be cut and sewn: yes. MD's pattern: a one-piece back, two fronts, two set-in sleeves, a hem band; the collar
  a band of two layers sewn to the neck seam; the cuffs strips closed by a tab and two snaps; the tabs and keepers
  folded leather. Off the body (alone-*): an open cropped jacket, no points or dents; the collar one smooth band.
- Openings as shapes: the collar is a band of its own numbers (60 mm at the centre back tapering to 40 at the front
  corners, a quadratic; corners rounded 8 mm; upright, 0 degrees, the least lean clearing the suit's collar by 10 mm:
  13.6 at its closest); the cuffs are oval cylinders (280 mm round, the forearm's section ratio 1.077, 45 mm deep);
  the neck seam, front edges, armholes and hem are MD's pattern lines.
- Would a designer do it this way: yes; the jacket is the costume's outer layer, always worn with the bodysuit.
- What keeps each piece in place: hangs from the shoulders; the cuffs snapped round the forearm hold the sleeve ends
  (the sleeves were cut 50 mm shorter so they hang to the cuff: drape d); tabs and keepers sewn.
- Where it ends: the collar top 163.4 at the centre back (station 162.3), 156.5 at the front corners (station 158.8:
  the neck seam sits lower at the front); hem 122-123 at the front edges, 127 at the side seam's foot, the band's edge
  123; cuffs 21-66 mm below the elbow; rings 120.6 (station 119.6).

### Fit

- Hangs: all of it. Off the skin p1 3.1, median 13.5 mm; over the bodysuit by 2.5 mm or more (clear_layer), no face
  through it or the body.
- What it bridges: the fronts hang open from the bust's points; the back spans the shoulder blades.
- Ease: the leather sleeves blouse above the cuffs (300 mm of sleeve gathered into the 280 mm cuff); the cuff stands
  1.6-16 mm off the forearm (median 6.6), a stiff band's ease.
- Joints: the elbow bends inside the sleeve above the cuff; the shoulder at the set-in seam; creases at the elbow and
  the armpit go in the normal map at the texture stage.

### Construction

| Piece | Hangs or tight | Held by | Over / under | Thickness | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Shell, hem band (CW_Jacket) | hangs | the shoulders | over the bodysuit and its collar | 2.5 mm (leather + lining), lined everywhere but the sleeves | rolled rims on every open edge | hem band 123, front edges |
| Sleeves (CW_Jacket) | hangs | set-in seam | ends tucked 8 mm inside the cuffs, 0.5 mm in from their inner face | one layer (unseen inside the cuff) | gathered into the cuff | 21 mm below the elbow |
| Collar (CW_JacketCollar) | stands | sewn on the neck seam | over the jacket's neck edge, 1.2 mm out | 3 mm, two layers | rolled top, closed ends | 163.4 CB, 156.5 front |
| Cuffs (CW_JacketCuffs) | stiff band | tab and two snap heads | over the sleeve's end | 2 mm band, tab one more layer | rolled top and bottom | 21-66 mm below the elbow |
| Chest tabs, bars, snaps | taut | sewn at the yoke line, snapped below | on the fronts, 0.8 mm out | 3 mm | box edges | 150.5 to 146 |
| Keepers and D-rings | hang | sewn in the band seam | over the hem band | keeper 2.5 mm (folded), wire 3 mm | round | ring bottom 120.6 |
| Zip slider and pull | hang | on the left tape | on the left front's foot | 5 and 1.5 mm | box edges | 121 |

Crossings: none among the jacket's four objects, with the bodysuit, its collar or the body (stage3-jacket.json).
Triangles: 14,694 + 5,712 + 8,664 + 1,740 = 30,810 before distance versions.

### Opening

Put on as a jacket: open fronts, the hands through the sleeves and the cuffs (280 mm round against the hand's 191:
unsnapped, the tab opens it further).

The user, 2026-12-17: "fix all six as you proposed" (the zip slider onto the left front edge at the bottom stop; the cuffs about 265 mm round, resting on top of the forearm; the band open under the tab as an underlap; the collar top as one smooth curve; each keeper folded round its ring's bar; the chest tabs one strap with a rounded end, clear of the front edge).

### After the six fixes (2026-12-17)

- Zip slider: on the left front edge at the tape's foot (its outer side on the edge), the pull hung from its foot.
- Cuffs: 275 mm round at the top, 269.5 at the bottom (a 2% cone: a curved strip), let down to rest on the top of the
  forearm (inside 1.5 mm off it at the closest, median 5.6). 265 did not clear the forearm anywhere: its section is no oval
  and keeps its girth over the band's 45 mm (236-240 mm). The band is open: it starts under the tab (15% of the tab's
  length past the closure), runs once round, and steps up one layer into the tab; its two snap heads hold the tab
  over that underlap.
- Collar: its top edge one smooth line (heights a quartic round the neck; the seam's waves, 9.6 mm, no longer in it).
- Keepers: 1.2 mm strips down the band, folded round each D-ring's straight bar and back up underneath.
- Chest tabs: one strap each with a rounded lower end, bent across the chest with the leather, 50 mm in from the front
  edge (30 mm clear of it), two 21 mm bars and the snap head on its top face. They had been laid 3 cm low (the nearest
  point from in front of the bust lies on its lower slope); now placed by a ray straight back.
- Crossings: none (jacket, collar, cuffs, hardware, bodysuit, its collar, the body). Renders: `jacket-clay/` again.

The user, 2026-12-17, on the second fresh-eyes review: "fix both as you proposed" (the jacket neckline redrafted as a smooth oval about 15 mm outside the suit collar, draped again, the collar band set on it; the left sleeve trimmed inside its cuff).

The user, 2026-12-17: "add a hidden hook and eye at the throat and drape again" (option 1 after drape g: the open fronts fell forward and the collar read as lapels).

### After the second review's two fixes (2026-12-17, drape h)

- Neckline: cut in the pattern as an oval cylinder coaxial with the suit's neck (12 degrees back), 222 x 166 mm, 61.3 cm
  round, 15 mm outside the smallest such oval round the suit collar (52.0 cm). The suit collar's foot flares to 19 cm
  across, so the jacket's neckline cannot be smaller than that and still clear it.
- Drape g (oval only): the open fronts fell 2-8 cm forward off the bust and the collar read as lapels. On the user's
  word, a hidden hook and eye at the throat: the top 23 mm of the two front edges sewn edge to edge (drape h). The
  fronts now hang from the throat in an inverted V; the neck seam lies on the oval at the back and sides (within
  0.3 mm, after trimming the 5-22 mm MD's holder collar drew up) and up to 24 mm forward of it at the throat, where
  the fronts hang off the bust.
- Collar band: its foot on that neckline, 2 mm off the cloth; its top edge drawn in toward the axis until 12 mm off the
  suit's collar (a curved stand that leans in), top edge one smooth line round the neck. 75.2 cm at the foot (measured
  along the cloth, over the shoulders), 58.4 at the top; 60 mm high at the back, 40 at the front; its two ends meet at
  the throat over the hook. The band is 6.8 mm off the suit collar at the closest, 16.5 median. Its front corners stand
  to 149.2 cm, under the pieces file's 158.8: on the neckline at the base of the neck, 40 mm can reach no higher.
- Cuffs: the sleeve's end now sewn at the band's top edge (0.5 mm in, not 8 mm down inside it), and the sleeves kept
  THICK + 0.5 mm off the bare skin except within 12 mm of the cuffs.
- Crossings: none. Renders: `jacket-clay/` again.

The user, 2026-12-17, on the third fresh-eyes review: "fix all three as you proposed" (collar foot one smooth line with the neckline trimmed to it; the hook a single point, about 6 mm, draped again; the zip slider squared to the zip at the hem).

The user, 2026-12-17: "go 1" (stiff facings in the drape: interfaced leather strips along the front edges and back neck, then drape once more with the collar on the oval).

The user, 2026-12-17: "yes, drape it closed first" (after asking why the front balloons: 77-114 mm off the body from the under-bust to the hem; the MD tutorial's sew-shut-then-delete technique, handbook 2026-12-17).
Drape k (closed, 2026-12-17): stand-off under the bust 77 -> 38 mm, at the hem 124 -> 98 mm; no folds; ease 13 cm at the bust, 17 cm at the under-bust: the pattern is too wide below the bust.
Drapes l, m (darts 45 mm / 35 mm, closed, 2026-12-17): under-bust stand-off 38 -> 19-23 mm, 130 cm 40 -> 8 mm; bust points now read through the closed front; hem band squeezed 13-15%, flaring 65 mm at the hem. Shown to the user, options put.
Drape n (2026-12-17, the user: "yes, open the front and settle it"): darts 35 mm, opened from drape m and settled 300 steps; stand-off vs drape h: under-bust 77 -> 33 mm, 130 cm 81 -> 27, hem 124 -> 86; stretch ~0% on every piece; bust points still read through. Shown, not yet reviewed (raw drape).
Drapes o, p (2026-12-17, the user: "yes, stiffen the fronts and drape again"): Strengthen on the fronts; closed unchanged, opened the hem went 86 -> 109 mm off and the bust points still read. Third failed attempt at the bust points: stopped, options put to the user.
Drapes q, r (2026-12-17, the user: "yes, try the hem taping on drape n"): seam taping on the hem band and the fronts' hem lines; opened, the hem stood 91 mm off (n: 86); no help. Drape n stays the best.
Build from drape n (2026-12-17, the user: "yes, build from drape n"): jacket x collar 0 crossings with a smooth foot radius, but the foot curve (plane, then 2 harmonics) cannot meet the fronts' 5 cm sag at the throat; band ends land at her left side, 212 self-crossings. Four tries, stopped; options put to the user. Not shown to the reviewer.
