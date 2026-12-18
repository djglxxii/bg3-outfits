# Footwear: shoes, boots and heels

**A boot is its own object** (`modelling.md`, "First: what object is it?"): build it as a boot, to its own
measurements (a sole with its outline and tread; an upper as stacked oval rings from four readings by height: half
width, front, back, where it is widest), standing on the ground, and then let it out smoothly where it would come
within 6 mm [mine] of the leg. Its straps are made flat and worn round the boot's own outer face, on a plumb axis.
Say what each strap is for: a band goes round the shaft, a closure strap is sewn on one side and crosses the front
to a buckle on the other (`tools/create_mosh_pit_boots.py`).

For anything worn on the foot: closed boots and shoes over the masked foot, sneakers, and heels. It adds to the stage
guides and links the footwear method that already lives in them. Worked examples: Dorothy's boots (a lace-up and a
pull-on, on platforms), the Aerobics and Y2K sneakers (`shoelib`, overlay panels, drawn ridges), and the Sock Hop Mary
Janes (a heel over a sock, on a reshaped lower leg; `tools/*_sock_hop_shoes*`). Facts per shoe are in
`docs/outfit-art-workflow.md` §2, "Closed boots over a masked foot", and §5, "Skinning closed boots". Read it at stage 1
for any footwear.

Contents: 1. Plan · 2. Reference · 3. Model · 4. Skin · 5. Check and show

## 1. Plan: what the shoe follows

**A heel can't lift the character.** The skeleton's ankle stays where it is (HUM_F's `Ankle_L` head at z 0.073 [doc],
8.0 cm over the bare sole, which sits 0.68 cm under z 0 [measured]), so a heel is built round the leg and the joint ends
up in its shank. The choice is what the shoe follows. On the Sock Hop heels (10 cm on a 2.8 cm platform) bound to the
foot, the heel cup squashed ×0.44 at push-off; 80% shin and 20% foot, tilted 3° toe-up, it kept its shape and slid 3 mm
on the leg in the idle, 16 mm at most in the walk [measured in the side plane]. Those weights passed in game (Sock Hop
1.0.0.21). The cost is the floor (§4).

**Which kind decides the pieces:**

| Kind | Masks | Pieces | Example |
| --- | --- | --- | --- |
| Closed boot or shoe over the masked foot | `feet` (vanilla footwear lists `feet`, `shins`, `Pants`) | the shoe; legwear ends inside the shaft | Dorothy's boots |
| Heel over a sock | `feet`; `shins` and `knees` too if the calf changes | shoe and sock; a reshaped lower leg only if the leg above the sock should change shape | Sock Hop Mary Janes (calf slimmed lightly: the user's "a") |
| Bare open heel or sandal | `feet`, `shins`, `knees` | shoe and a posed-leg skin piece (`modelling.md`, "Skin pieces") | Serenity, Queen's Garments; Greco-Roman's sandals next |
| Flat sandal | `feet` | the body's own feet as a skin piece lifted onto a real sole (§3) | the game's `HUM_F_ARM_Camp_Footwear_Sandals_A_1`, `B_1`, `C_1`; Mulhorandi Priestess |
| Toeless stirrup legging and a thong sandal | `feet`, `shins`, `knees` | the legging (the body's own leg faces pushed out) and the sandal; the toes are the body's | the game's `HUM_F_CLT_Mizora_Footwear_A`, `HUM_F_ARM_Robe_Umberlee_A_Footwear_A`; Kunoichi (§3) |

Over a sock, HUM_F's leg above `feet` (z 0.10 up) lies inside a drawn 10 cm heel's sock and shoe in side view, and the
raised ankle falls where the leg is narrowest (54 × 77 mm at z 0.14) [measured]. An open shoe shows the foot, so the foot
must be posed (`docs/third-party-mod-study.md`, "A heeled shoe").

**Replacing the lower leg under a closed boot buys pose room, not height.** Masking `shins` and drawing a reshaped
leg keeps the shin from poking through a stiff shaft when the ankle bends. It can't give back a drawn foot's height:
the floor and the knee stay put, so a thick sole still comes out of the upper. The cost is a skin band above the rim
(HUM_F's `shins` region reaches 0.4–2.4 cm above a 35.4–36.7 cm rim [measured]), which needs a skin twin per race
with its own skin. Keep the leg drawn unless stage 4 shows the shin through the shaft: on the first Mosh Pit boots it
kept a 3–4 mm margin through the walk, run, sprint, sneak and jump [measured in Blender; not judged in game].

**Study a heel mod's posed foot before shaping any heeled shoe.** The foot a shoe implies (its instep, where the toes
end, how high the heel stands) shows through the opening and decides the box. The user's advice, after a first heel
looked "like a malformed foot": "look at other mod examples". Where they are and what they show:
`docs/third-party-mod-study.md`, "Heels on a reshaped leg: Queen's Garments". Render each piece from the side at one
scale beside yours and the vanilla foot, then ray-cast its front and top profiles along the centre line.

**A sneaker is judged by how slim it reads, not only by its fit.** Looking back at the Aerobics high-tops (passed in
game), the user was "never quite happy" with their "boxy, boot-like shape" (vamp 9.7 cm tall, collar 18 cm, on a slab
sole). Ask at the plan how slim the shoe should read, and compare its side view with the source before stage 3. On HUM_F
the ankle tube (leg + 5 mm) is what a tall collar looks like whatever the foot box does: lowering the box behind the
instep from 11-14 cm to 7 cm barely changed the clay (Pop Princess high-tops). The Pop Princess shoes were later swapped
for the Sock Hop Mary Janes at the user's word ("looks much better with the pumps").

**Legwear that covers the calf belongs to the heels' item.** A stocking over the calf is the surface that carries a
heel's reshaped leg; in the body item, worn apart from the heels, one of the two is wrong. The user: "stockings in the
boots item" (Harlequin, 2026-12-01). The garters stay with the body item. A thigh-high covers the whole reshaped leg, so
the leg is only a form to build on: no skin piece, no skin twin for races with their own skin, and the masks are still
`feet`, `shins` and `knees`.
- **A tall shaft goes on the shin alone, and that has a price to tell at the plan.** With 20% on the ankle a 37 cm
  shaft crossed the leg inside it in 545 of 566 poses; on `Knee_*` alone, none (three of the four Queen's Garments
  tall boots the user named are built so: `mod-patterns.md` §1). The price: the boot has no ankle joint. The standing
  idle bends one ankle 6-9 degrees (human; elf 4-7, its other foot -10 to -12), so the sole tips with the shin: points
  17 cm either side of the ankle move 18-30 mm up and 16-24 down, against under 7 mm for a sole that follows the ankle
  [measured, IDLE_Still_Peace_01]. The user saw it in the inspection window as a foot "lifted up like she's stepping
  on something" and left it. A longer toe also sinks deeper: this boot 0.5 to 5 cm more than heels that passed in game
  (idle -2.1 cm against -1.6, sneak walk -11.8 against -8.4).

## 2. Reference

- **Read a shoe photo in the leg's frame.** The leg is the one thing that can't move. Scale by two lengths that agree
  and place by the leg's back (`reference-matching.md` §2). On the Sock Hop photo the heel's height and the leg's depth
  both gave 0.365 mm a pixel [measured], and the photo's cuff top then landed 0.5 mm from ours. There the hump the user
  saw was a heel cup 5.3 cm behind the leg's back, against the photo's 2.4.
- **A platform reads by the toe box over it.** Compare the box's height over the sole (the photo 3.2 cm, ours 4.3
  [measured]), not the sole alone. Read a platform's top at its welt line along several columns: one column near the
  arch takes in the upper's shadowed foot and reads high.
- **The photo is evidence, not the target.** Show a change beside the approved version. The photo's taller platform
  (r15) lost to r14: "I think I like r14 a bit more".
- **Measure the body's foot before building to a painted length.** A padded boot at the painted length ended 0.5 cm in
  front of the toes (foot 24.8 cm [measured]); the user saw it in clay. It got 2.5 cm more [mine], passed in game.
- **Turnaround sheets look down on the feet** (`reference-matching.md`, "Compare footwear from the sheet's own
  elevation").
- **Build in the drawn frame.** The Sock Hop shoe is drawn with the foot 3° toe-up from the rest pose. Turn the leg
  piece −3° about the ankle joint, build every part against it, and turn them all back +3° at the end (`sl.tilt`).
- **A boot in the catalogue of the right size and sole comes before a recipe with new tables.** Show its picture at
  intake and propose cutting from it. A recipe is for a design of the same proportions as the one that shipped: the
  Mosh Pit recipe redrawn from new number tables failed three reviews (wellington shaft, long toe) while a catalogue
  boot found at intake had been filed "for study" (Tangerine Tide, the user, 2026-12-12).

## 3. Model

The method is `modelling.md`'s "Solids sampled in rings" on `shoelib` (`sl.Solid`, `sl.build_upper`,
`sl.build_sole`); sneakers add overlay panels and drawn ridges there. For a heel:
- **The instep runs on from the shin.** On a heel the foot stands steep. Draw the box's top (`ZT_CTRL`) as the instep,
  from the shin's front down to the vamp, with no step at the ankle. Queen's Garments' posed foot has its front within
  1 cm of plumb from z 0.29 down to 0.06 [measured]. A flat, sneaker-like instep (z 0.07–0.08 for 5 cm) under a plumb
  ankle read as "a malformed foot"; raised to the photo's sock line, "yeah that looks much better" (r14). A boot has
  the same rule: its vamp runs straight back into the shaft (`failure-modes.md`, the instep hump). Check the front profile (the sock's, or
  the posed foot's in an open shoe) in side view against the photo's before rendering.
- **End the leg's column above the arch** (`TUBE_LOW`). A heel's ankle stands over the arch, and the smooth union with
  the foot box swells both where they run together (`modelling.md`, "Solids sampled in rings"). 0.100 removed a 1 cm
  bump; keep it under the ankle arc's spine (`Solid` asserts it). Recentre the foot's width curves (`XC_CTRL`,
  `A_CTRL`) on the measured tube afterwards.
- **End the ankle arc before the toe rings.** A heel lifts the ankle, so the arc grows. At `Z_ARC` 0.170 it ended past
  `Y_TC` and the foot rings ran backwards: 5,080 self-crossings and a dotted line across the toe. `sl.build_upper`
  asserts the arc ends before `Y_TC` and reports where in `info["arc_end_y"]` (0.150 gave 0.0644 against 0.072).
- **Seat a block heel on the sole as built** (`sl.build_heel`; `modelling.md`, "Profile sweeps").
- **A sole profile's points change by index** (`sl.platform_profile`; `modelling.md`, "Profile sweeps").
- **A facing stops short of the shell** where a low waist turns the upper in (`sl.rolled_edge`; `modelling.md`, "Turned
  edges"). Split the normals at a bound edge, and give a fold-down cuff its own vertices per layer (same section).
- **A strap across the rim** onto the sock: `modelling.md`, "Straps on a surface".
- **A tall boot on `shoelib`** (the first Mosh Pit boots' shell, 33,314 triangles a pair with 0 crossings, Blender
  only; the rebuilt boots are stacked rings of their own, `tools/create_mosh_pit_boots.py`). What the library took
  from it, and three traps [measured there]:
  - `sl.Solid(leg_tree, hulls=...)` takes one drawn convex section per `SHAFT_Z` in place of the leg's own rays. With
    the leg's single section the calf above came within 3.1 mm of the outer wall.
  - A lugged sole is `sl.build_sole(lugs=(sl.lug_pattern(...), (y0, y1) left flat, depth))`, moved from Derethee's
    boots, which keep their copy.
  - A sole profile with fixed heights crosses itself where the sole thins round the toe (436 crossings). Scale every
    height by min(1, the height here / the full height).
  - The smooth union swells where the foot box's back meets the shaft's back: the heel stood 6 mm too far back
    until the fillet was faded there (`FILLET_FADE` 0.040; 28.62 to 28.23 cm long).
  - A rolled collar adds its own height (4.8 mm). Lower the collar line by that much, or the rim lands above the
    reference's heights.
- **Straps and buckles:** thickness and bevel, `modelling.md`, "Straps on a surface"; a frame's corners and what a
  buckle costs in triangles, "Rigid hardware". The first Mosh Pit boots came to 42,866 triangles a pair with four
  straps at 634 each.
- **Fur and fibre shells are their own mesh, kept whole at every distance.** In one mesh with the boot, the far levels'
  tolerances (0.75 to 3 mm) equal the shells' spacing and fold the layers into each other: "distortion in the boot
  'fur' at extreme distances". A `_Fur` mesh with `"keep": ["Fur"]` in `art/lods.json` passed in game (Hello Owlie
  1.0.0.21; `docs/windows-workflow.md`, distance versions).
- **Keep a switch for a size the user may revisit.** `--toe=<mm>` stretches the forefoot from the arch's end to the
  tip; the heel, arch and strap stay, and 0 rebuilds the old shoe. The toe went +35 mm, passed in game, then back to
  +25 on the user's word, each time one rerun of the stages.
- **Build a flat sandal as the game builds its own.** The user: "There exist sandals in the game so don't guess at the
  structure." Each of the game's three holds the sandal and the body's feet as a second mesh lifted 12 mm, unmoved at
  the feet region's top (z .099), on a sole 8–10 mm thick and about 8 mm wider than the foot all round [measured,
  `reference/game/vanilla/sandals/`]. Ours: `feet` masked, `meshlib.skin_piece` on region 150 lifted 12 mm, fading over
  z .060–.095 so the join doesn't move, a 9 mm sole. A sole hidden in the floor under an unmoved foot was wrong.
- **Straps belong to the foot and to the sole.** Straps a bead's radius off the skin, with nothing tying the ankle strap
  to the sole, read in game as loose pieces lying on the foot. Press a strap's middle 1 mm into the skin, run a side
  strap from the sole's rim to the ankle strap each side of the heel, and put a bead where straps meet (Mulhorandi
  1.0.0.7, passed). HUM_F's toes don't part: a toe post sits 6 mm in them.

- **Look up the game's own version first** (`modelling.md`, "Start from a garment the game already wears"). A survey of
  43 HUM_F footwear meshes, three views each on the body, with its scripts, is in `reference/game/vanilla/footwear-survey/`
  (git-ignored). Toeless stockings: `HUM_F_CLT_Mizora_Footwear_A` (cut away at heel, sole and toes, a stirrup band under
  the arch, its edge folded back so the rim shows a lip) and `HUM_F_ARM_Robe_Umberlee_A_Footwear_A` (the same, its front
  edge diagonal across the ball); both are worn over the body's bare foot. A strap up the back of the heel:
  `HUM_F_CLT_Camp_Deva_A_Footwear` (one strap from the sole's back to a separate closed ankle band, side straps into the
  sole, the feet lifted as in the camp sandals). A modelled buckle and a cord round the heel:
  `HUM_F_ARM_Camp_Footwear_Sandals_C_1`.
- **A skin-tight legging is the body's own leg faces pushed out** (`ml.skin_piece` on thighs, knees, shins and feet,
  Phong-tessellated once, welded by place, 2 mm out along smooth normals). It keeps the body's weights, so it can't part
  from the leg (Kunoichi: 0 self-crossings; `tools/create_kunoichi_footwear.py`). Openings are plane cuts that split
  triangles, both sides kept, faces chosen by centroid; a heel opening below the ankle strap's plane lets the strap hide
  the corner. An open heel shows the ankle above `feet`, so the shins join the lifted piece and its lift fades out
  higher (z .20, not .095); mask `feet`, `shins`, `knees`. Render clay with the item's masks
  (`tools/refpack_clay.py --clay-mask=150,36,15`) or bare skin shows through as pale blotches.
- **Give a skin-tight knit two faces and a rolled edge** (inner 0.8 mm off the skin, outer 1.8 mm, a 4-row roll
  [mine]; `garment-details.md` §2 for a band folded over its top). Rolled-edge faces at a cut's sharp corners fold their
  UVs: `ul.detach_folds` on the piece clears them (55 triangles), smoothing the edge's direction does not. An opening's
  edge bridges narrow hollows only, as an elastic edge does: the toe edge to the whole section's convex hull, upward
  only; the heel edge to the hull within 12 mm of each point, smoothed along the loop. The whole hull behind the ankle
  stood the heel edge 4.2 mm off as a fin; a hull over a 25 mm window went jagged between the toes [measured, Kunoichi
  1.0.0.17; `projects/kunoichi-footwear/review/audit.md`].
- **Lay a strap with rays from outside, never by nearest points.** Nearest points bunched eight stations on the
  legging's cut edge and the strap folded (142 self-crossings). Rays from above, tilting out as the strap runs down the
  foot, give one point each; smooth, re-lay, resample to even 3 mm stations, smooth the normals, then settle: 0
  crossings, lift 0.9-1.5 mm. A thong's knot sits level with the toes' tops, not down in the web (from the web floor
  the strap climbed 11 mm in a few mm and folded). A strap that runs into a sole starts straight down behind the curve
  it climbs, its lowest stations free to lift off the skin; where it turns down into a slot, set its thickness
  direction level and square to the drop, or the band pinches flat (the reviewer: "pinched ... a raw cut"). A buckle
  threaded on a strap takes the strap's weights point by point (`garment-details.md` §4). Kunoichi Leggings and
  Sandals passed in game (1.0.0.26).
- **An ankle boot and a stiletto from the heel that passed** (`tools/create_harlequin_boots.py`, a fork of the Sock Hop
  heels; "The legs look great", 1.0.0.4). The closed boot is `shoelib`'s own collar at the rim in place of the cut
  opening. The stiletto is `sl.build_heel`'s block drawn in below its seat: each vertex scaled toward the heel's back
  line by its height, the top ring and cap untouched, so it still fits the sole with 0 crossings [shape numbers mine].
- **A stocking as its own tube.** Rings round the leg's smoothed middle line, cast at the reshaped body. Rays pass
  between the body's vertices and the thigh showed through as slivers; lifting ring points to any vertex made ribs (a
  vertex between two rings on a tapering calf lifts the lower ring too far). What worked: lift a vertex's four
  surrounding ring points only by what the tube, interpolated at that vertex, is short; then ten rounds of
  max(form, smoothed) for a smooth cover, 2 mm off. End its rim in a small bevel: a row turned back in folded on itself.
  It reads its weights at the nearest place on the reshaped body, with the leg made rigid below z .25
  (`tools/skin_harlequin_boots.py`, `boots-form.npz`): in 566 game frames nothing rigid crossed anything on its foot.
- **A low heel from the high heel's generator** (`tools/create_dragon_officer_boots.py`, from
  `create_harlequin_boots.py`): scale the underside and insole by the heel's ratio; lower the box's top by only what
  the leg dropped behind and over the ankle (lowering the counter by the heel's full difference tore the back open);
  let the top line only fall from the shin's front forward, or the high heel's instep peak stays as a hump on the
  front (the user marked it); run the leg column right down under the insole's line, or its lower end dents the side
  of the ankle (the high heel's rule, end it above the arch, is for a steep foot). `SHAFT_N` is the number of shaft
  sections, not a density: set it from the rim's height, and raise the leg's ray tree with it.
- **Two numbers move with the rim when a boot recipe is re-run taller.** `shoelib` samples the leg only to `SHAFT_Z0` +
  5 mm x `SHAFT_N`: a 31 cm rim cut 1,100 triangles into the calf until `SHAFT_N` reached past it. The leg skin piece's
  `rigid_blend` must start above the rim, or the skin bends inside a rigid shaft. For a shaft that stands off the leg,
  grow the offset with height and let the bridging onto front-facing faces (`tools/create_tangerine_tide_boots.py
  --flare --flare-z --shaft-front`).
- **A knee boot hides the knees too, and ships the leg above the shaft as a skin piece.** With only `feet` and
  `shins` hidden, the body's unreshaped knee (HUM_F region 15, z 0.364-0.542) stood inside a shaft built round the
  reshaped leg: 565 pairs at rest, and the user saw the shin through the boot's front. The leg form above the rim
  ships as `_Skin` on the stocking's weights, as Dragon Officer's knee boots did; the pose check hides those regions
  (`hide=150,36,15`) so they don't count (`tools/skin_santa_enchantress_boots.py`). Also: start a strap's rays at the
  calf section's own middle, not the foot's spine (a 25 mm strap folded on itself, 208 crossings); hose inside the
  shaft lies 0.8 mm off the leg and the shaft eases 2 mm at the rim, or the rim's facing crosses it [measured].
- **A snug shaft cannot pass the heel closed.** HUM_F's ankle is 204 mm round and its smallest heel diagonal 310 mm
  [measured, `tools/measure_dojo_body.py`]: give the shaft an opening, drawn if not built (a painted inner zip).
  Anything tucked into a shaft adds 2 pi x its stacked thickness to the girth (leggings and a rolled knit: 33 mm).
- **Measure a boot's length over the foot only:** over the whole boot the calf's back read as the heel.
- **A stiff shaft bridges the Achilles dip and the ankle bones.** Built at an offset it follows them "like a sock".
  Smooth the shell outward only, on its own mesh (`modelling.md`, "Bridging hollows on a finished shell"); a straight
  line from heel to collar makes a stovepipe.
- **A flush zip is paint on the upper,** with only the pull modelled (`texturing.md`, "Small hardware set into a
  surface"). A tape 0.35 mm proud still read as laid on.
- **Laces are laid on the wall point by point and end at the eyelets' rims.** A straight chord between eyelets dives
  into a round shaft (926 crossings); through the rings' middles the cords and the ring all cross (1,792).
- **Paint laces, eyelets, eyestays and small rivets from the start; build only hardware that comes off and reads at play
  distance** (SKILL.md, Lessons). The user, 2026-12-03: "just paint things like this rather than trying to construct
  laces and eye holes ... they are so small a player is not going to notice they're painted on." The Pop Princess
  high-tops with painted lacing passed in game (1.0.0.1, "The shoes look fine"; `tools/texture_pop_princess_shoes.py`).
  What made the paint sit right:
  - Coordinates along and across the throat from a grid marched over the upper from stations 2 mm apart. The nearest
    point on the centreline fanned out where the throat bends into the shaft.
  - Eyelet rows at a constant arc from the centreline (33.6 mm), not at a fixed x, which can't be reached where the
    shaft narrows. Pair old eyelets by row (split by x), not by height: the rows aren't level, and pairing by z
    zigzagged the centreline.
  - Laces lying on the shoe take AO at half strength, as the eyelets: at full strength a white lace went grey (0.69).
- **A slim vulcanised high-top on `shoelib`** (`tools/create_pop_princess_hightops.py`; `stage3-hightops.json`):
  - Read the side profile with rays cast down across the shoe (±30 mm about its centre line), not as the highest
    vertex near a station: the upper's rings are 5 mm apart, and the window caught only the sole (a 9 mm dip).
  - A foxing tape that laps up the upper by less than about 2.5 mm folds the sole's profile on itself (2,501
    crossings at 1.2 mm, 0 at 2.5); lower the sole line by the lap so the tape's top stays where it was drawn.
  - Clamp a toe cap 2.5 mm under the upper's own height 8 mm in from the outline: drawn to a fixed height above the
    toe it left the outline ray nothing to hit (356 crossings). Take groove and step heights from the underside where
    the wall stands, not under the station: at the rising heel and toe they folded by up to 2.5 mm.

### A game boot whose upper folds over itself: keep the foot, loft a new shaft

Larian's `HUM_M_ARM_Footwear_Leather_C` folds over itself at the instep and laps a vamp overlay over the toe. Moving
its vertices out (a radial let-out, then a hull) kept the folds and creased the shaft. What worked
(`tools/create_harlequin_m_boots.py`):

- Cut it, keep the foot (Taubin-smoothed, 12 passes, to melt the overlay's step), and loft the shaft as rings at even
  angles round the leg's axis. Each radius is the largest of the old upper's outer surface (ray cast inward from
  outside, so folds vanish), the trousers + 6 mm and the body + 5 mm. Then `ml.fit_above` with few passes: 24 passes
  carried the instep's radius up the shaft (12-26 mm off the trousers), 4 kept it 6-13 mm.
- Zip the first even ring to the cut edge's own points by angle. Rings at the cut edge's uneven angles showed as
  vertical creases.
- Cut on a plane tilted down to the back (7.5 cm at the instep, 2 cm at the heel): below a level cut the heel counter
  was still the game's, too sparse to smooth (`modelling.md`, "Working on the game's mesh").

### A heel under a flat game foot

The body's foot stays flat on the floor, so a heel comes out of the heel cup (35 mm on the Harlequin riding boots).

- Lift the shell's bottom edge onto the sole's top, faded out over 9 cm.
- The sole is a loft along the foot from the shell's bottom edge plus a welt. Take that outline from the edge's own
  segments: sorted by angle round its middle, the arch's outline crossed itself and the sole came out narrower than
  the shell.
- A game shell's bottom edges run up to 28 mm and cut a curved sole top as chords. Don't split them (fans of dents in
  the heel cup). Set the sole's top at each station under the lowest edge chord there, 0.4 mm off.
- Wind a loft's two end caps opposite ways: one wound inward showed as a slit up the back of the heel.
- Keep the welt off the heel block (0.6 mm there, 3 mm from 25 mm in front): a 3 mm welt round the heel read as a ledge.

## 4. Skin

- A shoe over the masked foot: `skinning.md`, "Closed footwear" (weights by the angle round the joint;
  `sl.FootwearWeights`), and docs §5. A thick sole needs a wider toe fan than a sneaker's, and a buckle on the ankle
  bone needs the leather under it stiffened (same section).
- **What weights can't fix on a tall boot** [measured on the first Mosh Pit boots, Blender only; shown at that
  build's stage-4 gate]. In the kneel (`CUST_KneelingBesideCorpse`, foot pointed 42°) the heel counter swings up
  into the shaft's back wall and the back crumples (about 16,000 upper/upper pairs over the loop); the bare heel
  crosses the shin there too, and in the renders it crumples against the buttock with no skin showing. In the deep
  crouch (sneak, kneel, fall; knee 149–158°) the rim goes up to 49 mm into the back of the thigh, where the bare
  calf goes 37–45 mm in the same frames: the boot adds its rim's stand-off. Name both to the user as the pose's
  own. The ramp behind the ankle can't be widened past the welt's angle to cure the first ("Closed footwear", Span).
- **On a reshaped leg, every piece takes the leg piece's weights exactly.** The Sock Hop shoe, strap, buckle and sock
  copy the leg's (Knee 0.8, Ankle 0.2 below z 0.25). One blend of two bones is one transform for the whole foot, so in
  566 poses nothing on one foot crossed anything else on it (`tools/skin_sock_hop_shoes.py`; checked by
  `tools/check_sock_hop_shoes_poses.py`, `projects/sock-hop-shoes/review/stage4-poses.json`). This is the exception to
  heel and sole on `Ankle_*` (`mod-patterns.md` §1): Serenity and Queen's Garments bind shoe and leg to `Knee_*` alone.
- **The floor is the cost of following the shin.** Where the vanilla foot stands, the sole's lowest point went 1.4 cm
  under the floor idling, 3.2 running, 4.7 sneaking and 8.9 kneeling (the vanilla foot 1.0–2.5) [measured]. Judge a
  floor number against the last shipped shoe: load its GLB. The test heels already in game measured the same within
  0.3 cm, so the new heel showed the user nothing new.
- **A longer toe sinks deeper.** A rigid shoe tips with the shin, so the toe goes into the ground where a loop leans the
  shin forward. Toe as built / +25 / +35 mm: sneak 47 / 55 / 64 mm, run 32 / 43 / 48, jump 71 / 91 / 99 [measured] (the
  bare foot 11, 11, 45). Tell the user before the build. Bending the front at the ball would cure it but the pieces would
  no longer move as one: not tried.

**A sole under a game shell.** Weight each sole point from the nearest point on the shell's bottom edge (its two ends
blended), not from the nearest three edge points: those parted the sole from the long edges' middles over the forefoot
in the sprint (a line of daylight; crossings 54 to 6). Smooth the shell's own weights over the foot and ankle (6
passes) and the instep's folds in the run went (`tools/create_harlequin_m_boots.py`, `sole_w`, `WSMOOTH`).

## 5. Check and show

- Lowest point at z 0 (`modelling.md`, "Checks after every rebuild").
- **Length against the bare foot, after every change at either end.** A side review at the drawing's scale judges
  shape, not size. Draw the bare foot's toe tip on the review renders and print the shoe's length beside the foot's.
  HUM_F's bare foot, standing flat, runs y −105 to +146 mm in the shoe's frame [measured]. The Sock Hop shoe lost 2 cm
  when its back moved forward and its tip stayed, nobody measured it, and in game "she has the feet of a child"
  (1.0.0.20). A liked mod is no proof of size: Queen's Garments' Primrose pump ends at +109.
- **Test footwear in the sneak, the jump and the kneel, not only the run.** The sneak bends the toes 69° and the
  jump flexes the ankle 57° up, far past the run's 34° and 24° (`skinning.md`, "Closed footwear"); the sneak is the
  loop players hold longest. Judge the floor against the bare foot in the same frames: the first Mosh Pit boots sank
  3–14 mm more than the bare foot while it stands, and in the kneel the toe box went 25 mm into the floor where the
  bare foot's top lies on it [measured, Blender only].
- Pose checks with the foot poses and the game's loops (`skinning.md`, "Test in poses"); render the item with its masks
  (`tools/render_sock_hop_poses.py item=SH_ShoesItem mask=150,36,15`, views feet, footl, footr, footfl).
