# Accessories: glasses, chains, headwear, jewellery

**Each of these is a separate thing: make it on its own, then put it on** (`modelling.md`, "First: what object
is it?", part 2). A bracelet or a band is a flat strap worn along a path round the limb, snug and smooth; a bangle
or a ring is a rigid circle that keeps its roundness; a badge is a rigid disc pinned square to the cloth under it.

For small hard or stringy pieces worn on the head, neck, wrists or waist: glasses, circlets and headbands,
chains, necklaces, wristbands. It adds to the stage guides (`modelling.md`, `skinning.md`, `uv-layout.md`,
`texturing.md`).

The worked examples are the Y2K sunglasses and waist chain (`tools/create_y2k_accessories.py`,
`skin_y2k_accessories.py`, `uv_y2k_accessories.py`, `texture_y2k_accessories.py`, `measure_y2k_heads.py`; plan
`projects/y2k/review/stage1-plan.md` §26–32) and the Aerobics headband and wristbands
(`tools/*_aerobics_sweatbands.py`). In game the user called the glasses and chain "perfect" (Y2K 1.0.0.8). Bands
round a limb, headwear and the expressions under a headband are in `skinning.md`, "Sort every piece into one
kind"; a knit or terry ring's textures in `texturing.md` §2.

Contents: 1. Plan · 2. Fit something on the face · 3. Wires, rims and lenses · 4. Chains and ropes · 5. Weights:
the one-bone trap · 6. UVs · 7. Metal and tinted glass · 8. Crossings by design · 9. Test builds and the check in game ·
10. Rigid plates, bands and joins · 11. Long and fingerless gloves

## 1. Plan

- **Slot.** An accessory worn with other clothes goes in the Underwear slot (`--kind underwear`): it draws only
  itself, and the character's underwear comes off while it's worn (SKILL.md, stage 1). Say in the plan that it
  can be worn alone.
- **One fit per body.** The game has one visual for HUM_F whatever head the player chose, so a face item is one
  rigid shape for every head. Measure the spread first (§2).
- **Real see-through glass works:** a mesh named by `glass_suffix`, on Larian's monocle shader, with its own
  small maps (`docs/windows-workflow.md`). Glass takes no dye. A lens needs a front and a back sheet, because
  the shader culls back faces.
- **Copy a vanilla resource whole,** switches that are off and group names included, when the builder gains a
  new material. The shader reads what the resource says, and nobody can see from outside which fields count.
  When a parameter doesn't explain itself, the compiled shader is the authority.
- **Measure the line before promising a length.** The chain was planned at 0.95 m from the hips' girth and came
  out at 0.69, because it lies round the waist.
- **An accessory is optional.** An outfit is designed as one costume (`docs/garment-review.md`
  §1): an accessory is its own Underwear item only when the costume makes sense without it; otherwise it goes in the
  half it sits on.
- **Several accessories ship as combination items.** Agree the set with the user: each optional piece alone, plus
  the combinations a player would want, across the three camp slots. Two pieces in one slot can
  only be worn together as one item (a crown and jewels, both Underwear).
- **Nothing hangs at the side of the hip: the hands own it.** A picture can hang a book or a pouch beside the hip
  because its hands are elsewhere. In the game's idle, walk and run the wrist passes about 12 mm off the hip's skin, so
  a piece there (|x| 0.17-0.27, z 0.78-0.98 on HUM_F) is entered in every loop, however thin; just behind the side the
  forearm grazes it [measured, HUM_F and ELF_F loops; arm radii mine]. The rear centre behind the belt clears every
  loop by 28 mm or more, and the front between the thighs' middles clears the hands by 9 mm, on a thigh that lifts.
  Run `tools/check_hip_gear_hands.py` on every belt-hung piece before the plan promises it. Relocate once; if it is
  still in the way, drop it (the user: "don't try and force it"). The Dragon Officer book and satchel were dropped so.
  Measured again with a 110 x 95 x 30 mm pouch on a belt, all eight loops, 375 frames: frames with a hand inside it at
  62 degrees off the front 36, on the side seam 41, at 110 degrees 27, at 135 degrees (behind the hip) 5, in the human
  run only. Making it 18 mm deep changed 36 to 32: depth hardly matters (`tools/check_crosswind_blockout.py`).
- **Flat hardware and loose cloth at the side of the hip are in the hands' path too.** Flat rings 8 mm proud were 0 to
  3.5 mm inside the hand in the walk, and an A-line skirt 20 mm off the side of the thigh 21.7 mm, human and elf
  [measured, `projects/tangerine-tide/review/blockout.json`, pass 2]. The user judges hand contact in game and accepts
  some (2026-12-14): report it, don't grind on it.
- **The rear centre is the place for a carried piece.** The Kunoichi fan sits there on a hip cord, leaning to the back's
  profile (a stadium loft 3.2-6.0 cm wide, 2 cm thick, 17.7° top-in); the lower back curves in, so its top stands off
  the back (3.5 cm against the painting's 1.5). Shorten it until what hangs above (the top's tassels) clears it
  (`tools/create_kunoichi_accessories.py`, `fan()`; passed in game 1.0.0.26).
- **An accessory reads the garment under it: refit it whenever that garment changes.** The Kunoichi skirt's new
  drawstring channels stood higher and further out than the old band, and the fan and its hip cord crossed it at rest
  (523 and 114 pairs). The cord now rides on the channel's top (+1.5 mm) and the fan leans to it. List what reads a
  piece before rebuilding it (SKILL.md, "Finished items that read this one"; `tools/create_kunoichi_accessories.py`
  docstring).

- **An Underwear-slot extra is never a garment layered over the costume.** A coat, greatcoat or jacket belongs in the
  same item as what it is worn over (`modelling.md`, "One garment over another, inside one item"; the user,
  2026-12-10). Extras are things that rest on the body: a glove, a monocle, a headband, jewellery.
- **Headwear with a camp costume has only the Underwear slot, and hair is the problem.** With camp clothes on, the
  game draws only the underwear, camp clothes and camp shoes [the user, 2026-12-10], so a Helmet-slot hat never shows.
  A hat in the Underwear slot with the vanilla `Hair` entry left the character bald: the per-hairstyle HelmetHair
  maps did not bring hair back there. Without the entry (`equipment_keep_hair`) the hair pokes through the hat [both
  seen in game, Harlequin 1.0.0.39-1.0.0.41]. A hat was dropped for this; a headband or a piece that clears the hair
  works.
- **A vanilla accessory wanted as it is: wear it by reference first** (`vanilla_visuals`, `docs/windows-workflow.md`).
  A game cord made of alpha cards maps each card to the full 0-1 square, so on a one-material item of ours the cards
  need their own UV tile; `glass_suffix` can be set per body in `material.json`.

## 2. Fit something on the face

**Fit one rigid pair on depth maps of every head that wears it, not on one head**
(`tools/measure_y2k_heads.py`). 31 female heads wear HUM_F's fit. Cache front and side depth maps of each (skin,
lashes, ears, eyes), then report each part's clearance as the least, 10%, 25% and median over the heads. The
numbers say what moving a part costs, and on which head.

- The 31 heads differ by up to 9 mm at the nose bridge and brow, 8 mm at the temples and 6.8 mm in eye height
  [measured]. Choose the plane the farthest feature clears, and say where the others stand off.
- **Pads press in about 1 mm, as real ones do.** They are the part that shows whether glasses sit on a face.
- A fixed offset from the eye stood the test build off: 16 mm against 13 mm for the fitted pair (median head).
- **Arms go over the ear.** Arms that end in the air before it look as wrong as the gap.
- The shipped pair (least, 10%, 25%, median clearance in mm): rims −0.8, 0.0, 1.6, 3.1; lenses 0.9, 2.2, 3.5,
  4.9; pads −3.3, −2.3, −1.5, −1.0. Parts sink up to 3 mm on the biggest noses and cheeks, and pads stand up to
  2 mm off on the smallest. Name that in the plan.

## 3. Wires, rims and lenses

- Build wires as rings by sides (a tube), joined by letting them run into each other, with solder joints and end
  pieces as their own small solids.
- **Seat a lens inside its rim.** A lens that stops 0.05 mm short, to keep the crossing count at zero, shows a
  light line of skin all round. Let its edge end inside the wire (0.30 mm past the wire's middle [mine]) and
  give the export gate that count (§8).
- A wire is 1.5–3.4 mm thick, so a 1024 map at 14 texels/mm gives 65–130 texels round it. 32% fill was enough.

## 4. Chains and ropes

- **A chain's line must be smooth before its weights are.** A line that copies the body's outline shows the
  body's facets as kinks, at rest and in poses, and no weighting fixes it: the test build's chain turned 2.81°
  per mm at rest, the fixed one 0.46°. Take the height as a few harmonics of the angle from the front (four,
  even on both sides, flat behind), make the plan view convex (a taut chain bridges the spine), and smooth it
  over about five times its thickness (16 mm on a 3.2 mm rope).
- **Weights: one set per ring,** copied from the skin under the ring's centre, averaged along the length
  (Gaussian 20 mm [mine]). Copied vertex by vertex, they bend it again. The shipped chain crosses nothing in 92
  poses and stretches 0.82–1.24 at most, which doesn't show on 1 mm segments.
- **A cord that holds something is the convex hull of everything under it,** the thing it carries included
  (`ml.hull_radii`). The Kunoichi hip cord rides 1.2 cm over the belt and 2.8 cm over the belt bow in front, and
  crosses nothing. How a cord's ends, crossings and normals are made: `garment-details.md` §3, "Cords".
- **A rope is geometry.** Two twisted strands with 12 sides a ring read as a rope; 8 sides read as beads.
  Compare a few before choosing.
- **Choose the diagonal of a twisted tube's quads.** One diagonal lies on the surface, the other cuts into it:
  0.02 mm against 0.23 on this rope. Blender's renders of the quads hide it in the normals; the silhouette and
  the baked AO show it (0.82 on a convex crown, 1.00 after). Work it out from the section (the middle of each
  diagonal against the true surface) and start each face at the corner that gives the good one. Vertices,
  weights and UVs stay.

## 5. Weights: the one-bone trap

Glasses, hats and circlets follow one bone, `Head_M`. **A whole mesh on one bone loses its weights in Divine,
and the game leaves it at its rest pose:** it hangs in the air while the head moves (Y2K 1.0.0.6 and 1.0.0.7).
The builder refuses such a mesh now. Two ways out (both in 1.0.0.8):
- join it to a mesh that follows other bones (the frame and the chain are one mesh; the headband and wristbands
  are another);
- when it must be its own mesh, as a glass lens must, give one hidden vertex 2/255 of a second bone. It sits
  inside the wire and strays at most 0.53 mm.

**"Off the face" in game is a binding question first.** The floating glasses were twice taken for a bad fit, and
refitted against 31 heads, before the user said they "do not move with animations". Ask whether the piece moves
with its bone, or read the GR2's own weights (`skinning.md`, "Rigid items"), before touching the mesh.

## 6. UVs

**A part built from rings needs no unwrapping.** Lay its strip straight from the grid: length along u,
circumference along v, one island, even density. A rope's strip is a whole number of twists that the other
twists share, and then everything on it repeats: AO averaged by place across the strand, links at a pitch that
divides the strip, gutters wrapped at its ends. The chain has 86 twists on one 16 mm strip of two, used 43
times, so it closes without a seam (`tools/uv_y2k_accessories.py`).

## 7. Metal and tinted glass

- **Metal needs something to reflect.** Chrome, gold and gunmetal look flat or black under a plain grey world.
  Judge the maps under at least two of the world lights that ship with Blender
  (`render_y2k_poses.py env=interior.exr`), and judge cloth colours under the neutral grey, since the interior
  light is warm.
- The maps that shipped: gold (0.86, 0.62, 0.30) linear at roughness 0.24–0.29; gunmetal (0.145, 0.128, 0.120)
  at 0.24–0.34, with the end knobs three times as bright at 0.16. One metal channel with a tone of 0.34 on the
  frame and 1.0 on the knobs lets one dye tint both.
- **Match a tinted lens by the ratio to the skin beside it.** Glass over skin is tint plus what shows through,
  so the picture's colour used as the tint is too light. Measure lens over neighbouring skin in the reference
  (linear), take off the share that shows through (1 − alpha), and solve the tint. The sheet's 0.28, 0.20, 0.15
  became a tint of (0.070, 0.024, 0.011) at alpha 0.80; the user had asked to try 80% after "transparent, but
  dark".
- Draw the review lens without a shadow, or the skin behind it goes black and the see-through share disappears.

## 8. Crossings by design

**Crossings by design go through the gate by exact number.** Wires that run into each other, and a lens in its
groove, cross on purpose, so "no crossings" can't be the gate and a threshold would hide a new fault among the
old joints. Let the model script count them per mesh and per pair (`stage3-model.json`: 668 in the frame, 926
between frame and lenses), and let the export refuse any other number (`JOINTS` in `tools/export_y2k.py`). A
zero count isn't a goal where one part really sits in another.

## 9. Test builds and the check in game

- **A test build first** for anything the builder or the game hasn't drawn yet (a new shader, a new slot use). A
  crude item with the pieces made different on purpose answers several questions for one look in game.
- **An A/B must be visible at play distance.** Lenses at 0.65 flat and 0.90 to 0.30 taught nothing: the user
  "could not see a difference". Make the variants extreme (0.2 against 0.9), or put one question to each part,
  and say where to stand.
- Ask in game: does it move with the head and the body, does it meet the nose and ears on another head, do the
  eyes show through, how does it look worn alone, and does each dye channel take.
- **Write down only what the user said.** "The glasses follow the head" in the record was an inference, and it
  hid the fault for a build.
- **Test jewellery in the game's own arm-raising moves** (`CMBT_Skill_JumpFlight_01_Ascend`, `Fly_01_Cast`,
  `Power_01_Attack`), the idle at several times, and each wrist bent four ways. A shoulder bone turned by hand leaves
  the shoulder blades where they are and shows nothing (`skinning.md`, "Rigid items").

## 10. Rigid plates, bands and joins

Worked example: the Mulhorandi Priestess top, collar, cuffs and crown (`tools/create_mulhorandi_cloth.py`, `bandeau`;
`tools/create_mulhorandi_jewels.py`; `tools/create_mulhorandi_crown.py`).

- **A rigid piece keeps its own shape.** A band laid on the chest's outline read as cloth where the source shows dense
  plates. A plate is a rectangle off a cylinder: tilted, turned, and pushed out until its inside clears the skin's
  nearest point. It does not follow the breast.
- **A band that holds a garment on is tight to the body.** A smooth arc 4–18 mm off the ribs was wrong: "it would be
  tight otherwise the entire thing would fall off." Lay it on the taut outline of the body's own vertices within its
  height, 1.2 mm off [mine], each point lifted until its inside clears the skin.
- **A rigid part that rises from another starts as that part's own section at the join:** its curve, thickness and
  lean, measured where it stands, not the outfit's front plane. Then it eases to its own direction. Flat upright plumes
  on a band that leans 21° with the skull jutted out in game; grown from the band's section and upright by a quarter of
  their height [mine], they passed. A strap run to a plate's edge by blending radii met it at an angle; a cubic that
  leaves the edge along the plate's own tangent fixed it.
- **A connector leans with what it joins and sits behind it.** A bar between two leaning plates stood upright, then
  looked stuck on when laid on top; its ends now run 7 mm in behind each plate, its face on their backs.
- **A piece laid exactly on the body's taut surface reads as soft.** Straighten a collar's profiles (80% toward a
  quadratic), smooth across neighbouring profiles before adding relief, and lift it clear.
- **Laying a collar from ray profiles has three traps.** Set the inner edge by height where the back drops as a wall
  (past 150° from the front); cut a profile off against the farthest point so far, not the last ray; and step the rays
  0.25°, since 1° jumps 3 cm where the chest runs along them.
- **Nothing masks the nipples.** They are the body's own skin (`Nipple Covers` is a separate cover). Under a rigid plate
  that stands off the breast they show past its edges: lean and turn the plate a few degrees within the approved seat
  (8° more lean was enough). Sample the bust by its own vertices, not rays 2.5° apart: the tip stands 2.8 mm out of
  such an outline.
- **Bead cords and wire rings survive the distance versions.** 1.8 mm rings and 2.2 mm cords held at 0.75 / 1.75 / 3 mm
  from 6 / 12 / 25 m, every level under 0.4 px off the close-up surface (`projects/mulhorandi-*/review/lods.json`).
- **A choker is fitted to the heads' necks.** The body mesh stops at the base of the neck (front z 1.518 on HUM_F), so fit
  it to the largest of the heads' necks (the Sock Hop scarf's field, `build-sock-hop-scarf/neck.npz`, 31 heads). The
  neck leans forward as it rises: an upright band of one radius stood 12 mm off a smaller throat, and a band whose inner
  face leans with the neck sits 1.5 mm off at every height. It follows the neck's skin per vertex; its pendant hangs on
  the band's own weights (`tools/create_harlequin_choker.py`, `tools/skin_harlequin_motley.py`).
  Keep the largest-neck fit, even for a band meant to read as "almost a tattoo": 1.0 mm off the largest neck it stands
  2.7-4.6 mm off a typical one (3.9 median), because heads are largest at different angles and the taut band bridges the
  throat's hollows. Fitting a smaller neck gains 1.1-1.6 mm and lets 10-24 of the 31 heads through [measured;
  `meshlib.NeckField(percentile=...)` reruns it; `projects/pop-princess-choker/review/stage3-choker.json`]. The
  throat's weights are in `skinning.md`, "Rigid items". Passed in game on every Body Type 1 race (Pop Princess 1.0.0.28).
- **A navel piece is placed from the skin's maps.** Body Type 1 has no navel in its mesh (the belly's midline vertices
  are 25-30 mm apart); the navel is painted. Read its place from the normal map. A navel bar over a low-rise skirt has
  about 1.5 cm between the navel and the waistband's top (Pop Princess: pit 1.1648, waistband 1.155; Sugewa's piercing,
  an Underwear-slot barbell, ends at 1.155) [measured]. Test it against the skirts in the game's loops: it stayed 2.5 mm
  or more off both (`projects/pop-princess-choker/review/stage4-poses.json`).
- **Hinges between links are painted, not modelled** (the user, 2026-12-06: "these details are so tiny they aren't
  worth the triangles"; `garment-details.md` §4). What the painting must show, from four fresh-eyes rounds on a
  modelled one: three knuckles alternating between the two links, each lapping its own link's end and touching the
  other's, a hair apart, and one pin through all three that shows in the gaps and stands past the outer knuckles. A rod
  standing in the gap reads as a loose pin; six-sided knuckles at 2.2 mm as square tongues. Judge it in a level
  close-up straight onto the joint and one from above; general clay views never settled it (Mulhorandi test B,
  `projects/mulhorandi-regalia-b/review/audit.md`; painted in 1.0.0.27, `tools/texture_mulhorandi.py`, `hinges()`).
- **A rigid closed collar needs a hinge to open round the neck.** With a clasp at the back centre and a pendant at the
  front, a jeweller makes it a front arc and two back quarters hinged at the sides (90 degrees from the clasp, at the
  band's widest point), so the bail and pendant never move. One hinge opposite the clasp would sit under the bail or
  lopsided beside it. Painted at a clasp's scale, a hinge reads as: a barrel about 2.2 mm wide and 0.25 mm proud, three
  knuckles with fine seams, a split through the whole band each side, the pin's end on the rims. Multiply the maps'
  own tone, roughness and normal (add slopes to the decoded normal, don't replace it), so the metal's grime runs on
  across it, and change only the texels the hinge touches so the rest of each map keeps its bytes. At game size it is
  a fine line at most; the close-ups read as a hinge (Harlequin Choker 1.0.0.58, a fresh-eyes catch; handbook
  2026-12-11, "A rigid collar with a back clasp and a front pendant hinges at the sides").
  - **Painting into an atlas that was moved, not baked:** rasterise the shipped GLB's own UVs for per-texel 3D positions
    and normals, find the faces by normal (outer, inner, rims), and spread each change into the gutters from the
    nearest island texel (`texlib.Atlas`), so island edges show no seam. In bg3-ag, PNG rows from the top: x = 2A - 1,
    y = 2G - 1 along +rows; check the sign on a painted groove whose walls should tilt toward it.
  - Make a rerun safe: paint only maps whose sha256 is the expected input, and have the tool that writes the maps call
    the same paint step, so either route gives the same maps (`tools/paint_harlequin_choker_hinges.py`).
- **Size small hardware from the source's own proportions:** a painted pack view shrank a choker (14 mm against 18) and
  its pendant (13 x 18 against 27 x 30).
- **Hardware over strap ends is lifted until it cuts nothing** (`settle` in `tools/create_harlequin_straps.py`): 0.3 to
  3.6 mm. A flat buckle on a round shaft takes its normal from the strap where it sits, at the widest point; on a fixed
  axis it never cleared (8.3 mm of lift, 16 crossings).
- **A band round a part that flares is a cone's frustum, not a level hoop.** Straight across its width and leaning with
  the surface. Set its height from the lean so the wall itself measures the width: read level, a 41 mm belt leaning
  16.9 mm measured 41.0-44.3 mm round; set from the lean, 41.00 all round (`band` in
  `tools/create_dragon_officer_leather.py`). A strap that slants is a band in one tilted plane.
- **A stud or dome on a band takes the wall's own normal:** square to the ring's tangent and to its lean. The radial
  direction on an oval ring is up to 25 degrees off and sank a 3 mm dome 1.3 mm [measured].
- **Shoulder plates wrap the arm's axis.** Arcs about a front-to-back line through the joint are seen edge-on from the
  front and float as hoops. Arcs of cones about the shoulder-elbow line, stepped down the arm, read as overlapping
  plates at the first try. Take each plate's radius from the cloth's own reach about that axis in the plate's band,
  plus clearance. A lower plate tucked under the one above sets the upper one's radius (cloth + clearance + two
  thicknesses + 1.2 mm [mine]), or the tuck pushes it into the cloth. Their weights are in `skinning.md`, "Rigid
  items".
- **A ring needs something that holds it and something it carries.** Two rings lying flat on a strap, 4 mm off its
  face with nothing on them, read in game as "floating gold clips" (Dragon Officer 1.0.0.6). Hang the ring under the
  strap in a keeper (a riveted leather tab arched over its top wire, the wire 0.3 mm off the leather), and take off
  any ring that carries nothing.
- **Chain links rest on each other with a hair of slack** (0.1 mm [mine]): touching wires count as crossings. The
  first link round a thick ring is a jump ring wide enough to hold its wire.
- **A rigid thing that hangs ships skinned, rigid on the weights of what it hangs from.** Hang it leaned out of plumb
  until it rests a few millimetres off the cloth (3 mm [mine]; 1.5 crossed the dress in six test poses). Where it
  spans two differently weighted zones (a strap that follows the spine, a skirt under it that follows the pelvis) it
  enters the cloth in deep bends however it is weighted: on the strap's weights 6 of 22 test poses, clean in the walk
  and stride; with a share of the cloth's weights under it the chain went through its ring in 15; a blend stepping
  down the chain crossed links in the walk [measured, `tools/check_dragon_officer_tunic_poses.py`]. Keep the first.
  The game's cloth is not the way out: `cloth.md` §1.
- **A filled flask reads as glass without the glass material:** opaque, roughness 0.15, deep under the cap and
  brightest low on the bulb, on a dye channel of its own (`Custom_1`) [mine; passed in game on the Dragon Officer
  vial]. A bulb widest at its middle reads as a bauble; widest low, as a flask.

- **A low-poly game ornament is an outline to follow, not a mesh to cut.** Larian's trumpet finial is 149 vertices
  with a pyramid for its far end: cut through its widest ring it gave a jagged rim 6-17 mm from its axis, and a cavity
  built from its outline collapsed. Turned on its outline instead (a flare to a 28 mm mouth, a rolled rim, a 1.2 mm
  wall, a clapper): a clean cup, 0 crossings (`tools/create_santa_enchantress_skirt_bow.py`).
- **A belt laid on a garment is not a belt laid on the body.** Three smoothings of the belt recipe misbehave on a
  garment's surface: the section's convex hull bridged a flat front 7-10 mm off the cloth (read the garment's outer
  face by rays instead); smoothing radius by angle pushed the band 7 mm out where the radius climbs fast (clip it to
  the surface + 0.5 mm); "never in" row smoothing held it off a waist that turns in (drop it). Build the buckle
  straight, not through the band's map; cast belt loops level from one vertical line, and refit them over the built
  belt's outer face [measured, Santa's Enchantress].

## 11. Long and fingerless gloves

A fork of the Mosh Pit glove (the arm's own triangles as smooth patches, faired, 1 mm out; it moves on the arm's own
weights), which passed in game twice (`tools/create_mosh_pit_glove.py`, `tools/create_harlequin_glove.py`).
- The cuts are one field, the least of several planes: square to the upper arm at the top; across the four fingers
  through the index and little knuckles, 9 mm past them; across the thumb 5 mm past its middle joint, for thumb-weighted
  points only [mine]. Each finger then has its own opening, with the webs between.
- A turned edge that works at any opening: move each rim point in along the skin's normal to 0.15 mm off the skin, and
  wind the new face away from the face its edge belongs to. Where two rims meet at a sharp angle (the thumb's web) the
  turned faces cross: leave out the few that do (5 of 351).
- Its trim is drawn by place and its relief is in the normal map (`garment-details.md` §2).
- On a race with its own hands (tieflings) check the glove on that body at rest too (`other-bodies.md` §1).
