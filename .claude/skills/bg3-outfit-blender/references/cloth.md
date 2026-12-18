# Cloth: parts the game simulates

How to plan, build and test a garment part that the game's cloth simulation moves: ribbon tails, loose panels and full
skirts. Read it at stage 1 for anything that should swing, and again at stages 4, 7 and 9. The facts (the Cloth flag,
`COLOR_0` paint, `ClothParams`, proxies and their tables, the colliders) are in `docs/windows-workflow.md`, "Fit and
skin original art", "Cloth settings and proxies" and "Cloth colliders". What each build did in game is in
`docs/validation.md`. A version number without an outfit's name is the Sock Hop Outfit's.

Worked examples:
- Dorothy's bow tails (tails on the shoulders and thighs; Derethee 1.0.0.8–1.0.0.12): `tools/export_dorothy.py`,
  `tools/fit_dorothy_colliders.py`, `tools/preview_dorothy_cloth.py`, `tools/bake_dorothy_thigh_tails.py`.
- The Sock Hop skirt (a full skirt with a lining, on a proxy; Sock Hop 1.0.0.1–1.0.0.34): the rough test
  `tools/create_sock_hop_test.py` (`full_skirt`, `hang`, `toward_thigh`), `tools/create_sock_hop_skirt.py`,
  `tools/skin_sock_hop_dress.py`, `tools/export_sock_hop.py` (`GRADE`, `PROXY`, `PETTICOAT_INSET`, `REAR_EASE`),
  `tools/cloth_cover.py` and `tools/cloth_colliders.py`.
- The Mulhorandi Priestess wrap skirt (a close, sheer skirt inside the body's colliders, on a graded proxy; rough test
  1.0.0.1–1.0.0.7, outfit 1.0.0.1–1.0.0.24): `tools/create_mulhorandi_test.py`, `tools/create_mulhorandi_cloth.py`
  (`--poses`, `--poses-fine`, `--hands`, `--shot`), `tools/mulhorandi_cloth_poses.py`, `tools/mulhorandi_lib.py`
  (`CLOSE`, `COLL`, `EASE_FRONT`, `hang`).

Contents: 1. What swings · 2. Planning a full skirt · 3. The held part · 4. Paint · 5. Proxies and linings · 6. Settings ·
7. Colliders · 8. What lies under the cloth · 9. Checks before a build · 10. Offline previews · 11. In game · 12. Tails
and ribbons

## 1. What swings

- **Cloth simulated as drawn rests on the body's own colliders.** The body's set acts on a mod's cloth whatever the
  visual ships, and the game pushes every simulated vertex out to its surface. So a part simulated as drawn can be
  cloth only where its free part rests outside them.
- **A close skirt that hangs inside the colliders can still swing: on a graded proxy with a weak drive.** A skirt that
  hangs plumb from the hips lies inside HUM_F's leg columns nearly everywhere (2,308 of 3,285 vertices, up to 53 mm
  deep [measured]). Of three rough tests in one bag the user picked the close shape on a proxy held at the hips and
  graded to free over 25 cm, `AnimDriveSpringForce` 25: "`C` is clearly the best". The skinned one and a column standing
  outside the colliders lost. The Mulhorandi wrap ships so. The price is in §7: where the colliders stand outside the
  skirt's shape, the cloth stands off the body.
- Narrow parts that hang within a few centimetres of the thigh ship skinned, in the shape a cloth drop gives them (§12).
  HUM_F's leg capsules stand 4–6 cm off the thigh and threw Dorothy's tails out into an L (Derethee 1.0.0.10–1.0.0.11).
- A full skirt that stands off the legs all round can be cloth. The Sock Hop skirt, simulated, moved "perfect and
  natural" (the user, 1.0.0.1) and shipped so.
- **A rigid object can't ride on the game's cloth.** A flask on a chain was given a proxy of four rows with one
  63 mm span over the whole flask, so it could only move as that span does, at `AnimDriveSpringForce` 5 and 40. In
  game both "warp around" (the user, Dragon Officer 1.0.0.8): the drawn vertices follow their nearest particles one by
  one, not as a body. Hanging rigid things ship skinned (`accessories.md` §10). At rest the spot was outside the
  body's colliders, so that was not the cause (`tools/export_dragon_officer_swing.py` is the record).
- Whether a body has cloth is its own choice (`other-bodies.md` §7).
- An item with a cloth mesh gets no distance versions: the builder refuses them, so its triangles draw at every
  distance. Count that in the plan.

## 2. Planning a full skirt

- **Measure it against the idle hands and the sprint knee before the plan,** with a block-out posed in the game's loops,
  as for wide trousers (`trousers.md` §1). In HUM_F's standing idle the fingers hang at x 0.257–0.287, z 0.84 [measured].
  The Sock Hop sheet's skirt is 690 mm wide there: its edge runs from 78 mm outside one hand to 12 mm inside the other,
  and in game the idle hands sat inside it (1.0.0.11, 1.0.0.32). The hands decide how wide a skirt can be and how stiff
  its cloth (§6). In the sprint a knee comes 0.45 m forward [measured].
- **The same holds for a skinned side drape: turn it back rather than widen it into the hands.** The idle hands, human
  and elf, hang 7-42 degrees in front of the side at hip to mid-thigh height. A side drape cut from a game garment and
  spread 1.6x to a reference's flare took them about 20 mm deep (2,317 pairs; the untouched game drape: 364, 9.5 mm).
  Turned 30 degrees toward the back from the belt down, then forward again lower down, it cleared every idle frame and
  kept the run's thigh contacts at the game drape's level (the user's idea; Gladiatrix,
  `tools/cut_gladiatrix_ns_drapes.py`, not seen in game). Push a widened strip off the layer under it with one smooth
  field of height and angle, never per vertex or per cell: those crossed the game drape's tight folds (1,152 pairs).
  When a reviewer reads a fluted hem as "two layers parting", measure the layers' edge gap first (it was 0 mm).
- **Simulate the skirt at its drawn resolution.** Give its roundness enough columns: 56 showed as corners at the hem
  (1.0.0.3); 84 shipped. Three dense skirts moved by a coarse proxy clipped where the skirt simulated as drawn didn't
  (1.0.0.3), and why isn't known. The Sock Hop skirt ships on a proxy made of its own outside, one particle per drawn row
  (§5).
- **Settle a new kind of cloth with a rough test first:** one block-out drawn several ways in one bag, each its own
  colour, so a screenshot names it (§11). Sock Hop 1.0.0.1's five skirts answered which motion the user wanted in one
  look.
- **A painted outline is a silhouette, and a painting puffs a skirt out.** The Pop Princess views were approved
  ("absolutely perfect") and the bell built from their outline was rejected in game: "too puffed out from the body ...
  a noticeable gap in the waistband area" (1.0.0.1). It stood 0.2-3.5 cm off the skin at the waistband and about 10 cm
  off the hips. Before a block-out, measure the outline's stand-off from the skin at the waistband and at the hips'
  widest, and read those numbers to the user beside the views. A photo of the fit the user means settles it.
- **Close to the body means skinned.** The body's own cloth colliders stand 1.2-2.3 cm outside a close drape below the
  hip (4.7 cm in front and 8 behind at the waist), so a simulated hem can't hug as a snug skirt does. The Pop Princess
  mini and the Dragon Officer's short skirt are skinned (`skinning.md`, "Short skinned skirts").
- **An example picked for one property can be withdrawn after a test** ("recommending sock hop dress was probably a
  mistake"). Record the withdrawal where the example was written down.

### A long back that hangs to the calf: how two mods build it

Measured on Eternal Queen's Artoria Dress and Frost Queen Outfit (the `eqlngerie` pak; extract in
`reference/game/mods/eqlngerie-1207/`, ignored; `projects/harlequin/reference/bt2/pack/example-long-backs.png`). Not
built here yet.

- The long back is its own mesh, apart from the fitted bodice, and open at the front: one sheet round about 250
  degrees with a back slit, or four separate panels with gaps. The legs never push on one closed tube.
- Free from the hip down: paint ramps 0 to 1 over about 7 cm at the hip joint, or steps 13-23 cm below it. Above
  that, skinned only.
- Room for the legs at rest: about 5 cm off the body at the hip, 8-13 at mid-thigh, 13-16 at the knee, 19 at the hem.
- Weights spread over both legs evenly: root and upper hip twist at the hip, the two lower hip twists about half
  each at mid-thigh, the two knees about half each at the hem. No extra bones, no colliders of their own.
- Settings, identical in both: AnimDriveSpringForce 25, AnimDriveDampingForce 0, Damping 0.02, Friction 0.1,
  stiffness 1, SolverFrequency 30, StiffnessFrequency 200, no wind. One uses the drawn mesh as its proxy, the other
  single sheets at half the vertices.
- Both hems sit at mid-calf as built (z 0.27-0.31); neither reaches the ankle.

## 3. The held part

- **End the held part where the skirt's own shape clears the body's colliders, and no higher.** The game simulates the
  red vertices and two triangle rings round them, and its colliders push all of them out. So every vertex within two
  rings of a red one must lie outside the colliders at rest, or the cloth juts out under the waist: a shelf on Sock Hop
  1.0.0.3, a "bustle" on 1.0.0.4. Find the edge per column. On HUM_F a full skirt from the waist clears them only below
  z 1.00–1.01 at the rear, 1.09–1.10 in front and 1.13–1.15 at the sides [measured]. `full_skirt` finds the edge, runs
  the rows along it and makes the two rings 10 mm each; held so, 1.0.0.5 passed ("everything looks great right now").
- **Choose the hold height by how deep the last held rows sit in the colliders.** Measure every vertex within two rings
  of the free cloth against the body's colliders before choosing the height, and lower the hold until the deepest is
  small. The Kunoichi half-skirt held at z 1.045 had those rows 33–48 mm inside the colliders; held at 0.97 (Mulhorandi's
  hold, passed in game with up to 53 mm) the deepest was 23.3 mm [measured], and it passed in game (`HOLD` in
  `tools/skin_kunoichi.py`; `docs/validation.md`, Kunoichi 1.0.0.13 and 1.0.0.16).
- **Weight the held part from the skin under it, by distance in space.** Smoothing over its own mesh bends a coarse and a
  dense mesh differently. Whether the thighs' share goes to the pelvis depends on what moves under the held part:
  - **Held part clear of the seat** (a full skirt standing off the body): move the thighs' share to the pelvis. With it
    the held part bulges with the buttock in a crouch, and the free cloth breaks at its edge [solver]. Under the held
    edge blend to the pelvis, with a small thigh share at the hem. Sock Hop: a 20 mm Gaussian, an 8 cm blend, 30% of
    the thighs by the hem (B1's, passed in game), the held part 9 mm off the skin [mine] (`tools/skin_sock_hop_dress.py`).
  - **Held part close over the seat or thighs** (a half-skirt, a wrap): keep the thighs' share, and keep the skin's
    weights all the way to the held part's foot; start the hang only at the hold. Moved to the pelvis, the seat came
    through the Kunoichi back half-skirt's held part in the idle (200 pairs) and the run (341); kept, 88 and 47, and the
    sprint rose 280 -> 368 where the thigh lifts into the front panel [measured]. The elf's idle found the thigh in the
    held part's lowest rows where its weights blended into the hang, after the human idle measured 0 (Kunoichi 1.0.0.16).
    Pop Princess found the same. Count these with only the held faces in the loops: the free cloth is the solver's
    (`tools/skin_kunoichi.py` options `skirt-thighs`, `hang-top`, `HANG_TOP`; `tools/check_kunoichi_poses.py`).
- **Model the folds from the waist down through the held part.** A smooth held part over folded free cloth reads as a
  yoke with a seam.
- Don't swell the shape to clear the colliders higher up: that brings back the bustle [reasoning]. A small ease where
  something under the skirt needs room is fine (§8).
- **A close panel that never clears the colliders is drawn on them.** The rule above ends the held part where the
  shape clears the colliders; a half-skirt hanging close over the seat never does. Held cloth isn't simulated, so it
  stays inside them, and the free cloth below is pushed out onto the leg capsules: a step at the held edge with a pouch
  under each buttock, "cupping". More free cloth makes more pouch, so shortening the held band makes it worse. Measure
  the whole panel against the colliders at rest first. The Kunoichi back lay 14–16 mm inside them over the seat and
  20–31 mm below it [measured]. Then move the drawn shape, not the paint: push each vertex inside the colliders out
  horizontally to 3 mm outside them [mine], and smooth. Three things decide whether it reads as a skirt:
  - Fade the push in from where the panel leaves its support (the waistband seam), not from the seat. Faded in from
    the seat's fullest point it made a shelf under the seat. From the seam the back runs out like an A-line and hangs
    straight; it stood 23 mm off the skin at the seat against 4 before.
  - Keep it to the columns with the fault. Pushed out at the sides too, the panel's ends met the swinging hand in the
    elf's walk (14 -> 104 pairs). Full within 50° of the centre back and none past 75° matched the loops already passed.
  - Leave the cloth under anything that rests on it (a fan's foot, cord tails): keep it within 6 mm of them and fade
    the push in over 20 mm, or the cloth goes through them.

  Passed in game on human, elf and tiefling: "yes D is better" (Kunoichi 1.0.0.36; `tools/kunoichi_skirt_back_d.py`;
  `docs/validation.md`, "Kunoichi 1.0.0.34" and "1.0.0.35"; `projects/kunoichi/review/seat-colliders-section.png`).
  This is not the bustle below: that swelled a full skirt at the waist, this lays a close panel where the game would
  put it anyway.
- Dead ends: pinning only what lies deeper than 8 mm [mine] inside the colliders made the shelf sharper (1.0.0.4).
  Vanilla's way, the skin's weights with the thighs' share and a coarse proxy (Robe_D, Robe_A, the Desire Dress, the
  Wavemother), clipped when built for this skirt (1.0.0.3). Use the game's skirts as evidence, not as the recipe.
- **A close skirt's held top takes the skin's weights sharply enough to keep up with the thigh.** With a 30 mm Gaussian
  the cloth over the top of the thigh carried pelvis weight, lagged the lifting thigh and folded into the hip crease: a
  skin patch just under the belt in the run (3.1 mm, two frames of 24). At 20 mm the run, walk, sneak and idle measure
  0; 12 and 6 mm were worse [measured on one outfit]. The knee's share goes to its thigh (`hang` in
  `tools/mulhorandi_lib.py`).
- **Add room only over the place that needs it, in the held part.** A close skirt's ease shows as shape: the proxy's
  rest shape is what the standing cloth returns to. 20 mm of room across the whole front, belt to hem, read in game as
  an air pocket over the upper leg. The same crease needs 17 mm [measured: 8 leaves 3.7 mm of skin, 13 1.9, 15 1.0],
  and it is given only within 60° of the front above z 0.93, gone by 0.84 [mine] (`EASE_FRONT`).
- Weights and room both count at a crease: either alone left skin showing.

## 4. Paint

- **The drawn cloth mesh is red 0 or 1.** `check_garment.py --cloth` fails anything between.
- **On its proxy, grade the red.** Paint that turns on in one row shows as a hinge in the run (1.0.0.16: "you can
  clearly see where the dress is stationary"). Start at about 0.25 at the first free row, where the game's drawn meshes
  start (quartiles 0.02–0.40 on 89 meshes [doc]), and reach 1 lower down: 12 cm was "much better" (1.0.0.17), and of 12,
  20 and 30 cm the user took 30 (1.0.0.18). The game's skirt proxies are free from z 1.08, half at 1.0 and wholly from
  0.87 [medians, doc]. `check_garment.py --cloth` warns on a graded proxy.
- **A grade holds the cloth nearer its skinned shape, so whatever passes that shape shows there.** Keep the grade short
  in every column the body passes the skirt's skinned shape in a crouch, and long where nothing does. Ask it per column,
  not by front and back: the pose check's crossings on the held rows in the sneak and crouch say which columns. A full
  skirt's back hangs clear of the seat; a close one doesn't.
  - The Sock Hop skirt grades 12 cm in front and 30 behind, by each column's angle (60° and 120° [mine];
    `export_sock_hop.py --graded=<slug>:<front>/<rear>`): "There is still some slight clipping but its good enouhg.
    regular running movement looks natural" (1.0.0.23).
  - The Kunoichi back half-skirt hangs close over the seat. With a 25 cm grade there it was still held 52–88 %, and in
    the sneak walk the seat and thigh came up to 30 mm through its skinned shape, seen in game. 12 cm and 4 cm both
    fixed it; the user took 12 for its movement (1.0.0.23; `SKIRT_EASE` in `tools/skin_kunoichi.py`, the `seat-above`
    view of `tools/render_kunoichi_poses.py`; `docs/validation.md`, "Kunoichi skirt: the thigh through the back in the
    sneak walk").
  - What red under 1 does in the engine isn't known; this is the reading that fits.
- **End a grade above the seat's fullest point or below its fold, never across the middle of the buttock.** A held and
  graded band that stops halfway down the seat reads as cloth "pinned to the character's butt about half way down".
  Its anchor can't move instead: a band over the seat hung from the pelvis crossed the body in every loop (run 0 ->
  199 pairs), as §3 says. Count a variant's held and graded faces against the body in every loop before building it
  (`tools/check_kunoichi_seat.py`; `docs/validation.md`, "Kunoichi 1.0.0.34").

## 5. Proxies and linings

- A proxy is a mesh the game simulates and doesn't draw, and it moves a drawn cloth mesh (`docs/windows-workflow.md`,
  "Cloth settings and proxies"). **Put it after every drawn mesh in the GLB.** The game hands the visual's Objects to
  the GR2's meshes in turn and the proxy has none, so a mesh after it draws with the wrong material (1.0.0.14's thigh
  skin, a white grid). The builder refuses that order.
- **A rolled hem on a simulated sheet belongs to the drawn mesh only.** Join the tube to the visible mesh and keep the
  proxy the plain sheet; the exporter takes a drawn mesh and a proxy with different vertex counts. Leave the tube's
  faces out of the pose check's held part: they face every way, so the outward test counts the body through them even
  at rest (Mulhorandi 1.0.0.25, `hem()` in `tools/create_mulhorandi_cloth.py`).
- **Carry a lining in the outer layer's own cloth mesh,** the same faces wound inward, **and let a proxy made of the
  outer layer alone move both.** Each lining vertex then follows the particle outside it. Two sheets simulated apart
  pass through each other: "a vertical line of white popping in and out" (1.0.0.13). One proxy: "I think you got it"
  (1.0.0.15). Queen's Garments does the same with a lining 0.3 mm inside [doc].
- **Keep the lining a few millimetres inside wherever any of it reaches swinging cloth,** the held rows beside it
  included. The game welds a cloth mesh's vertices by position, so layers on the same places share particles. On Sock
  Hop that showed as faceted streaks where the skirt swings (1.0.0.11), then as a ring at the held edge when only the
  swinging part was inset (1.0.0.12). Only rows far from the swinging part, under a belt, may share places. 3 mm
  [mine] passed (1.0.0.13: "Ring is gone"; `PETTICOAT_INSET`, `INSET_BELOW_Z`).
- **Draw a mesh that holds its own lining one-sided** (`CHAR_BASE_AlphaTest`): each face is culled from the other side.
  Two-sided, the lining draws outward too, and two surfaces a few millimetres apart fight in the depth buffer: test dress
  E "made it worse and the effect is showing up everywhere". Use `two_sided_suffix` only on a single layer, and paint
  what a lining would show onto the layer itself (the skirt's own lace band). Every edge the camera sees past then needs
  an inside of its own: facings, closed bands.

## 6. Settings

- **Choose the settings for the fabric the garment is made of,** not for a pleasing swing. The Maid's set (spring 100,
  `Damping` .015) read to the user as "very light thin silk"; a felt skirt needed stiffer cloth.
- **Copy a vanilla example's construction, not its cloth numbers, when the garment's length and weight differ.** A
  long, heavy coat skirt on Larian's Gortash coat-skirt settings (spring 125, no damping force, `Damping` .015) read in
  game as "far too loose. it's flapping around like thin cloth" (Harlequin Body Type 2, 1.0.0.49). It was moved to the
  Sock Hop felt set (spring 100, damping force 500, `Damping` .10; below) with a lower hold (.98 to .87), but that body was dropped before the change was judged in
  game, so the replacement is untested (handbook 2026-12-11, "Gortash's settings were too loose").
- **Stiffness takes the spring and the damping force together.** At spring 100, `AnimDriveDampingForce` 5, 15 and 50
  showed nothing (1.0.0.6, 1.0.0.7). Spring 500 with force 200 was "definitely stiffer" (1.0.0.8), and `Damping` .10
  took out the "wiggle" (1.0.0.10). Which of the three did what isn't separated.
- **A stiff drive holds the drawn shape through whatever moves into it.** At spring 500 the idle hands sank into the
  skirt standing still (1.0.0.11); 200 was better (1.0.0.12); the user settled on 100 (1.0.0.13). The Sock Hop skirt
  ships spring 100, damping force 500, `Damping` .10, stiffness frequency 100, linear stiffness 5 [agreed]
  (`projects/sock-hop-dress/art/cloth.json`). Measure the skirt against the idle hands before choosing a stiff drive
  (§2).
- Test a setting at the game's extreme first (§11). The ranges the game and the studied mods use are in
  `docs/windows-workflow.md`, "Cloth settings and proxies".
- **Turn the area's wind on for hanging cloth.** `AtmosphericWindEnabled` alone moved the Mulhorandi skirt where the
  area has wind: "very slight and looks natural. definitely keep this" (the user, 1.0.0.22). 239 of the game's 7,997
  cloth sets have it on. Offer it on every outfit with a skirt. The cloth's own wind fields (`ClothMainWindSpeed`,
  `ClothWindSpeed`, `FrontalWindSpeed` and the rest, with `OverrideAtmosphericWind`) are 0 in every vanilla set; one
  item carried guessed values in the same test and the user didn't pick it, so what they do isn't known.
- A close sheer skirt on a graded proxy ships `AnimDriveSpringForce` 25, `StiffnessFrequency` 200, `Damping` .02
  (Pillar's drive; `projects/mulhorandi-regalia/art/cloth.json`).

## 7. Colliders

- **The body's own set always acts.** Don't add colliders beside it to cover skin it leaves bare: Sock Hop 1.0.0.2's
  hip capsules made the run and the sneak walk clip more, cause unknown. Cover that skin with an under-layer instead (§8).
- **Arms need the garment's own colliders.** HUM_F's body set has no arm capsules, so the cloth passes into a moving
  arm. Fit a snug set into `art/cloth_collider.json` with `tools/fit_dorothy_colliders.py`. It works in game from
  Derethee 1.0.0.10. The Sock Hop set is that fit plus the hands (below).
- **Size a collider from the moving limb, not the resting one.** A capsule is round. Where a muscle bulges out of the
  fitted circle, it moves through cloth resting on it as the limb moves. Body Type 3's deltoid stood 11.6 mm out of its
  fitted shoulder sphere (Body Type 1's: 5.5), and with the arms raised to the side the shoulder tails went 4.7 mm into
  the arm. Growing the sphere fixes the move but lifts the resting tails off the arm, so sweep the size and look at
  both. `bulge_mm=` grows a joint sphere until no skin in its capsule's end tenth stands out more than that. Body Type
  1's set already meets 6 mm as fitted. On Body Type 3, 8 mm grew the shoulder sphere 3.6 mm and brought the raise to
  0.9 mm, with the idle tails 11 mm off the skin (median) against 7.4 before. Meeting the rule isn't proof, and a sweep
  isn't smooth: the halfling met 8 mm as fitted and still dipped 3 mm, and some larger sizes made it worse. Compare the
  sweep's clean ends and the resting tails (`other-bodies.md` §7).
- **Every collider's outer surface must stand outside the skin under it, by a few mm.** Cloth settles on the collider,
  so a sphere whose back is inside the skin lets the cloth rest inside the body. When cloth clips at rest, measure the
  colliders against the skin and the shape the cloth is driven toward before blaming the drive. The Kunoichi headband
  tails clipped into her back standing and moving; their skinned shape crossed nothing in any loop, human or elf, but
  the upper-back spheres sat 2 mm inside the skin. A chain of 45 mm spheres down each tail's line on Chest_M, each
  touching 3 mm outside the skin straight behind it [mine], kept the tails 17–24 mm off the back in Blender's cloth
  (`tools/preview_kunoichi_tails.py`, `fit=1`, `BACK_OUT`, `BACK_R`). In game the clipping was less but still there;
  shorter tails and a stiffer drive (`AnimDriveSpringForce` 200 against 50) passed: "that all looks good"
  (`docs/validation.md`, Kunoichi 1.0.0.27 and 1.0.0.28). So the collider is necessary, not enough (§12).
- **Fit circles robustly.** A slice that holds only part of a limb's ring fits a wider circle (one forearm slice of
  67 mm among 49–53). The fitter drops slices more than 4 mm and 3× the median off the radius line [mine].
- **A collider pushes each particle out of itself the shortest way, and nothing pushes back.** Once a hand's centre
  passes the cloth, the shortest way is the far side: the cloth jumps over the hand, and the hand is inside (the user on
  the Sock Hop dress: "if the hand push far enough into the dress then it gets pushed out"). No cloth setting makes a
  one-sided wall; `EnableCCD` showed nothing (test dress C).
- **Size the hands' spheres to the room the body's own capsules leave.** A bigger sphere lets a hand go deeper before
  its centre crosses, but past the room the leg and hip capsules leave, it pinches the cloth against the leg. On HUM_F,
  over the idle, walk and run of humans and elves, each sphere's centre stays at least 56 mm (wrist), 66 (hand) and
  15–23 (fingertips; median 35–38) outside them [measured]. The dress ships 48, 58 and 36 mm: "it isn't perfect ... It's
  good enough" [agreed] (`projects/sock-hop-dress/art/cloth_collider.json`). Spheres smaller than the particle spacing
  slip between particles: 20 mm fingers through rows 25–33 mm apart.
- **Measure where, how deep and how fast each body's loops bring the hands into the cloth.** Depth alone isn't the
  fault: the elf's walk and both idles reach deeper and passed. In the human run the hands came in at 62–75 mm a frame
  (1/30 s), two to three sphere radii, against the elf's 20–33 [measured]; why that lets them in isn't proven in game.
- **Place colliders in a game pose through the bones' skin matrices,** `ap.world_deltas(skel, an, t)[bone] @
  skel.bind[bone]` as the skin does, not `ap.world_pose`, which keeps the root motion (6 cm off; `blender-recipes.md`
  §3a).
- Each body has its own vanilla set: `other-bodies.md` §7.
- **Map where the body's colliders stand outside the garment's own shape, before the first build.** Per height and
  angle, the colliders' radius less the shape's (`COLL - CLOSE` in `tools/mulhorandi_lib.py`). Where that is above 0
  the simulated cloth is pushed out by that much, and it shows as a local air pocket if the cloth is outside them just
  above and below. On HUM_F a skirt 8 mm off the plumb hull is pushed 10–14 mm over the front of the thigh at z
  0.75–0.90, where the colliders stand 22–46 mm off the skin; above 0.94 and below 0.70 it is outside them [measured].
  No ease or weight change removes it, and the body's set can't be changed. The choices are to leave it or to hold the
  cloth there (less swing, more clipping in a crouch); tell the user at the rough test. The user left it. Where the
  push shows as pouches under a held edge, the third choice is to draw the panel on the colliders (§3).

## 8. What lies under the cloth

- **Keep what lies under a simulated skirt inside the body's colliders.** A simulated skirt rests on them, so what stands
  outside shows through. HUM_F's set covers the thighs by 13 mm or more in 17 animations and the hips by 7 mm in walk,
  run and sprint, but the outer buttock swells past it when the hip folds: 8 mm in the sneak, 17 inspecting a corpse, 28
  sitting on the ground [measured]. Hide `Thighs`, bring the thighs back as a skin piece and the hips as an under-layer
  whose weights lean half on the thigh bone (z 0.87–1.06, outer and rear), and give the skin piece the under-layer's
  weights where it runs under it. `tools/cloth_cover.py` measures any mesh against the set. Over such bloomers nothing
  showed (1.0.0.3).
- **Under held or graded cloth, give every skinned piece room against the cloth's skinned shape in every body's own
  loops.** Held cloth can't move out of the way. The Sock Hop skirt's brief white flash at the rear, on humans and
  half-elves only, was the bloomers 2.4 mm through the held seat in the human run; the elf's run kept 1.8 mm of room
  [measured]. Easing the held back out 6 mm from z 1.15, whole from 1.07 [mine], fixed it ("the roomier seat fixed the
  problem"). Three test dresses changed the wrong place first, so measure every piece under held cloth before changing
  the cloth, and check each side's label against a bone (+x is the body's left).
- **Colour what can poke through like the cloth over it.** Put an under-layer on the outer layer's dye channel unless the
  design needs otherwise: a poke then takes the skirt's colour, dyes included. Shrinking the under-layer doesn't help:
  the skin under it comes through by about as much (sneak +56 / +55 mm), and further behind [measured]. Measure skin and
  garment both before promising a fix. Black bloomers "helped" (test dress K); a rarer white patch stayed, unexplained
  and accepted.
- Mask what the garment covers, the underwear set included (SKILL.md, stage 1).
- **Size cords and straps under held cloth to stay inside its closest point.** A brief's cords with their outside 5 mm
  off the skin stood 1.6 mm outside a skirt 4 mm off the hull under the belt, at rest, and showed through it between
  the belt's discs. With their middle 1.5 mm off the skin and the skirt 6 mm off under the belt they measure 0 in the
  run, walk, sneak and idle (Mulhorandi 1.0.0.16–1.0.0.21).

## 9. Checks before a build

Over every body's own loops, each animation set that wears the mesh (§11) and the crouches:
1. Every vertex within two rings of red, at rest, outside the body's colliders (§3).
2. Everything skinned under held or graded cloth against the cloth's skinned shape (§8). Compare the numbers with the
   build that passed in game before calling one a fault: the Sock Hop bloomers come through the held front by 14 mm in
   the sneak, the approved rough test by 35 with the same skirt weights, and the synthetic crouch overstates it (19 mm
   against 0 in every game animation for the thigh piece) [measured]. Sample each loop at its frame rate: eight
   samples of the run showed 0 where 24 showed 3.1 mm on two frames, which was the patch the user saw
   (`tools/mulhorandi_cloth_poses.py`).
3. Under-layers against the body's colliders (`tools/cloth_cover.py`).
4. Free and graded cloth against the body's capsules: how far a capsule reaches past the cloth's skinned shape, by
   height and side. Each place it does is where the cloth will stand off the body (§7).
5. The hands against the cloth: depth, share of frames, millimetres a frame against each sphere's radius, and the
   spheres' room (§7).
6. After the build, read back the GR2: paint values, particle count and the table's rows (`docs/windows-workflow.md`).

Read every number beside a skirt that passed in game, measured the same way. Every full skirt is crossed 26-41 cm by
the sprint's and the crouch's thighs, Sock Hop's as much as a new one, and Sock Hop passed. Beside it the Pop Princess
block-out read clearly: the idle and walk hands sank 60/111 mm into it against 144/162 into Sock Hop's, and the shorter
skirt met the run's thigh less (`tools/pop_princess_skirt_blockout.py --baseline=1` runs every measure on the shipped
proxy too; `skirt-blockout.json`). Two traps in reading an outline from a view (`tools/refpack_outline.py`): a white
skirt on white needs the background flood-filled from the corners, and the last 3-4 cm of rows read the legs and a hem
curling under, which pinched the hem onto the thighs until held at the width above.

## 10. Offline previews

- Preview tails with Blender's cloth (`tools/preview_dorothy_cloth.py`; traps in `blender-recipes.md` §3b).
- **An offline solver is a stand-in: calibrate it on a fault the user reported before quoting it.** The numpy solver
  used on Sock Hop drew 1.0.0.3's rear shelf where the user's screenshot has it (59 mm), but ranked clipping backwards
  (one skirt showing in 53% of sneak frames and another in 0–3%; the game showed the reverse) and never reproduced
  1.0.0.2's run clip. Use such a solver for where colliders push cloth and how a hold changes that, not to choose
  between designs. Count only rays 3–50 mm deep: its first count reached 60 mm, the cloth's far side.
- **Render a lining as the game draws it:** one-sided, and left out of views from outside. Cycles draws both sides of
  every face, so a posed render shows the layers fighting. `tools/render_sock_hop_poses.py` leaves the petticoat out
  unless `petticoat=1`, for views from below.

- **Turn self-collision off for a thin closed part in Blender's cloth.** A ribbon built as a closed tube 1.2 mm thick,
  with self-collision at 1 mm, threw its two faces apart into a heap (edges 0.53 to 4.5 times rest); without it, it
  hangs (0.90-1.08).
- **Blender could not preview hanging tails against capsules under a pitching torso.** With upper-back capsules the
  ribbon tangled (edges 16-80 times rest) whatever the speed, distance, thickness or steps; without them it fell
  through the shoulder in the sneak. The game also drives cloth toward its skinned shape, which Blender doesn't:
  settle that case with an A/B in game (`tools/preview_kunoichi_tails.py`).

## 11. In game

- **Test on every animation set that wears the mesh.** On Body Type 1 elves have their own locomotion; half-elves and
  humans move with `HUM_F_Rig`'s, which swings the hip further and brings the hands into a wide skirt faster
  (`docs/outfit-art-workflow.md`, "Game animations for pose tests"). The Sock Hop rear flash and hands showed on humans
  and half-elves only. Ask for an elf and a human or half-elf.
- **Test the crouches:** the sneak and its end, the jump, picking something up, inspecting a corpse, sitting on the
  ground. Walk, run and sprint don't fold the hip far.
- **Make an A/B decide something.** Put the variants side by side in one bag, each its own item and name, write how to
  read each outcome before the user looks, and try the game's extreme first: damping force at 5, 15 and 50 showed
  nothing, while spring 500 with force 200 answered in one look.
- **Find a brief flash in the user's video** by cropping the garment frame by frame into contact sheets and zooming in on
  what stands out. A pixel-difference search drowns in the camera's motion and the swinging trim.
- Record what the user accepts: the Sock Hop skirt shipped with slight clipping in jumps and the sneak ("good enough").
- **When a build "makes no difference", prove the change shipped, then doubt the diagnosis.** Read the built mesh (a
  radius, a count), then render the frame the user reported with the cloth following the skeleton only (`--shot
  <animation> <share>`). If the fault is in that render, it is the held part's shape or weights; if it isn't, it is the
  simulation: colliders or settings. Four Mulhorandi builds changed the wrong thing before each of these was done,
  and the user's own reading of the cause was right both times.

## 12. Tails and ribbons

Dorothy's bow tails were tried in game from Derethee 1.0.0.8 to 1.0.0.12; `docs/validation.md` has each step.

- **A cloth part is still skinned.** Give it the weights of what it hangs from, and put it in its own mesh with
  `ls_properties.cloth` set.
- **Paint `COLOR_0` red 0 where the part is pinned and 1 where it is free**, with nothing in between on a drawn mesh, as
  the Deathstalker does (a proxy is graded, §4). Pin every connected part somewhere. `check_garment.py --cloth` checks
  both.
- **Pin what should rest on the body.** End the pin where a plumb drop clears the body, lifted a few mm there, and leave
  no outward kick where the pin ends. In game, the free part drops from where the pin ends: a tail pinned on top of the
  shoulder fell into the arm, and one kicked out of its knot hung like an upside-down L. Preview the drop with
  `tools/preview_dorothy_cloth.py` before a build.
- **Near the thigh, ship the part skinned.** The body's leg capsules push a free tail there out into an L (§1). Shape
  such parts with a Blender cloth drop (`tools/bake_dorothy_thigh_tails.py`; traps in `blender-recipes.md` §3b) and ship
  them skinned in the settled shape. They look right in game from Derethee 1.0.0.12.
- **A dropped tail's shape is its pin and gravity.** Under Dorothy's hanging thigh tails the fitted leg capsules sit
  4–17 mm inside the stocking, and no tail vertex comes within 4 mm of one. So the drop's shape is set by where the pin
  ends, and a leg that tapers more below it hangs the tail further off. Settle against capsules: dropped against the
  stocking mesh itself, the tails were held 6–9 mm off it even beside the pin, a solver artefact (`collide=stocking`
  keeps the option; don't ship it). Compare edge lengths before and after every drop: Body Types 1 and 3 kept them
  within 0.2%, but a fast-tapering thigh stretched the halfling's pin row up to 6.8% (`other-bodies.md` §7).
- **Preview the drop in the body's own idle,** not only a stand-in pose (`preview_dorothy_cloth.py anim_idle=<dae>`):
  the gnome's still idle holds a hand on the hip.
- **Long tails that must stay off the body: cloth is not the game's only way.** Larian hangs long hair and some
  clothing on a short bone chain driven by springs, held by joint limits, so it swings as a few stiff segments and
  nothing bends it into the back. Each such visual has its own skeleton (`SkeletonResource`, a few bones from the head
  or neck down) whose `SpringResourceID` points to a `_Spring.bin`; the mesh is skinned to those bones. Hair:
  `Hair_FemStraight_Long_B_0..2` in `Shared.pak`, `[PAK]_Hair/_merged.lsf`. Clothing:
  `HUM_F_ARM_Headwear_Cloth_Magic_A` (SkeletonSlot "headwear", bones Headwear1_M..6_M about 19 cm behind the spine
  line), also Githyanki half plate, the Bard hat, Mizora's cloak and `HUM_F_CLT_Skirt_A` [doc]. The `_Spring.bin`
  format (SEBD) isn't decoded and the builder has never written an attached skeleton, so for now a mod can only
  reference Larian's chains or copy one. Until then, cloth tails that clip get colliders outside the skin (§7), a
  shorter length and a stiffer drive: Larian's `AnimDriveSpringForce` runs 25 (3,223 cloth entries), 50 (1,963), 75
  (1,224), 100 (913), 200–250 (304) [doc]; the Kunoichi headband's short tails at 200 passed in game (1.0.0.28).
  Extracts in `reference/game/hair/` (ignored).
