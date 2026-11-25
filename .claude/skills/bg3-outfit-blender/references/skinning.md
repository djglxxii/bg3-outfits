# Stage 4: skin weights

How this repo weights generated garments: by script, from the vanilla body and from the pieces
underneath, then tested by posing the rig and counting crossings. Measured facts per body part (where
HUM_F's Knee/Ankle blend runs, where the body crosses itself) are in `docs/outfit-art-workflow.md`
§5 ("Skin weights and export", "Skinning closed boots", "Skinning layered clothes"); this file is the
method. The bpy recipes for interactive work (Data Transfer, smoothing, rigid parts) stay in
`blender-recipes.md` §1–3.

Library: `scripts/skinlib.py` (`import skinlib as sl`). Worked examples:
- `tools/skin_dorothy_outfit.py`: fifteen layered clothes pieces: body copies limited per piece,
  pieces that follow other pieces, distance blends for frills and garters, crease-confined smoothing,
  rigid bows with weighted tails. Pose checks: `tools/check_dorothy_outfit_poses.py`; renders:
  `tools/render_dorothy_poses.py`.
- `tools/skin_dorothy_boots.py`: closed boots: copies from the visible leg, a position function for
  the foot, the fit to a bending surface for facings, eyelets and laces, smoothing for laces.
- `tools/skin_aerobics_leotard.py`, `skin_aerobics_footwear.py`, `skin_aerobics_sweatbands.py`: a
  skin-tight one-piece, tall shoes by the angle round the joint, bands round a limb.
- `tools/skin_y2k_jeans.py`, `skin_y2k_tee.py`, `skin_y2k_accessories.py`: wide legs as one function of place
  (`trousers.md` §7), a close tee with sleeves, a chain and rigid glasses (`accessories.md`).

## Before you start

- Rest pose, rig in Pose Position, pieces built (stage 3 approved). Rebuilding a piece drops its
  weights, so the skin script always runs after the create scripts.
- Measure before designing. Read the body's weights where the garment sits (`sl.vertex_weights(body)`
  and positions), and a vanilla item of the same kind (`python outfit.py reference --package Models
  --search HUM_F_ARM_<Kind>`). Write what you measured in the script's docstring: Dorothy's boots
  copied the body's and `Leather_A`'s Knee/Ankle/Toes layout.
- Skinning a piece refitted to another body has its own rules: weights from the body wearing it,
  every rule read at the same place rather than the same height, joint blends on the new joint
  (`other-bodies.md` §6).

## Sort every piece into one kind

| Kind | Examples | Weights |
| --- | --- | --- |
| On the skin | stockings, shorts, corset, a vest, a shaft over visible leg | The body's, at the nearest *allowed* skin point (`sl.SkinSource(body, keep)`) |
| On another piece | lace, bows, belts, loops, buttons, studs, trims | That piece's, at the nearest point (`sl.SkinSource(piece)`) |
| On a bending surface, touching it | lace facings, straps, eyelets, appliqués | That surface's, then fitted (`sl.fit_to_surface`) |
| Strands that touch | laces, fringe, tassels | Fitted or copied, then `sl.spatial_smooth` |
| Hanging | skirts, flaps, coat tails | The body's, then smoothed across the panel (recipes §2) |
| Cloth | ribbon tails and loose parts that should swing | Skinned like what they hang from, in their own mesh flagged Cloth, with pin paint (below) |
| Rigid | soles, heels, hat brims, buckles, plates | One bone, one influence per vertex (recipes §2a), or a position function that comes out single-bone there. Never a whole mesh on one bone ("Rigid items", below) |
| Over a masked region | a boot's foot, a glove's hand | A position function by bone heads and measured blends; nearest-face copies hit the wrong part |

**Limit the source.** `keep(tri, centre)` decides which body triangles a piece may read: each leg
piece its own leg (by side), nothing below the neck the arms or hands, nothing the skin a mask hides
(`sl.hidden_by_code(body.data, codes)`). Without limits the nearest skin can be the other thigh or a
hand. `hidden_by_code` matches each code within ±2.5: Blender reads the feet and thighs codes as 151
and 184 (the docs give 150.5 and 185), so an exact match misses them. Reuse it in one-off scripts too.

**A band round a limb moves as one ring** (a wristband, armband or cuff). Copying the nearest skin to
each vertex gives the inner and outer faces of one cross-section different weights, so its thickness
shears in bends. Cast the ray the band was built on, from the limb's axis out through the vertex, and
copy the skin's weights where it lands. Limit the bones to the limb's own (a wristband's hand edge
touches the thumb's skin), and mirror the other side by vertex. Aerobics' wristbands came out clean in
all 190 poses, flexion to 80° included. Test the wrist in its own poses (`sl.wrist_poses`: flexion,
deviation, forearm twist and elbow, with axes from `sl.hand_frame`). The game asks less: HUM_F's loops
flex the wrist −28° to +10°, deviate it −22° to +9°, twist it 10° at most and bend the elbow to 109°
[measured]. Headwear is rigid: Larian's HUM_F circlet and headband are `Head_M` only, one influence per
vertex. The brow bones (up to 0.93) still move the forehead under a headband's front edge in
expressions (`projects/aerobics/review/stage1-plan.md` §15).

**Blend between kinds by distance.** A frill hanging off shorts takes the shorts' weights within
2 mm and the thigh's from 12 mm, smoothstep between (`sl.add` and `sl.finish` on the dicts).
- **A trim that drapes over another piece takes that piece's weights where it touches.** The
  corset's side lace hangs from the corset (Chest and Spine2) and comes down over the belt (Spine2 and
  Spine1). On its own weights it crossed the belt in every bend. Blended to the belt's within 2 mm and
  its own from 12 mm [mine], the gnome's lace × belt in bends went from up to 156 pairs (5.2 mm) to 0–3
  (`DRAPE_BLEND` in `tools/skin_dorothy_outfit.py`). Measure the distance at the body's own positions,
  so a body where the two never come close keeps its weights exactly. The reach depends on the body's
  deepest fold (`other-bodies.md` §6).

**Give one weight function to parts that meet.** Dorothy's sole and upper share one function of
position, so the welt seam moves as one and the heel block comes out Ankle-only (rigid) without a
special case.
- **Rigid parts that touch need the same weights too.** The lace-up's top hooks sit 0.4 mm from their
  washers. The refit moves them as one solid, but weighted each on its own they crossed in every
  ankle bend (211 pairs in the gnome's sprint). Averaging the weights within each rigid group over
  6 mm (`PAIR_SMOOTH` in `tools/skin_dorothy_boots.py`) brought that to 18. Smoothing every eyelet
  instead traded those crossings for crossings with the facings.
- **Read a rigid part's weights where it sits.** One copy point for several parts can lie somewhere
  else. Both shoulder bows' knots took one centre, at the back of the neck, so every knot was Chest_M
  0.95 while the vest under each is Scapula 0.67. That passed in game on Body Types 1 and 2, but the
  gnome's walk and run move the shoulder blades enough to sink the knots up to 30 mm into her
  shoulders, and the half-orc's sprint 20.7 mm (628 vertices; per side, 7 vertices, 4.0 mm, and no knot
  or loop). Per-side knots (`KNOT_PER_SIDE`, `--knot-per-side`, as the thigh bows already had) fixed it.
  Start a new body per side; measure the shared centre only if per side fails. The rule is off for Body
  Types 1 and 2, so they keep their weights: Body Type 2's shipped knots sink 19.6 mm in its own run and
  passed in game (half-orc plan §15).
- **One weight set for a rigid part that can meet itself.** A buckle's frame and bar, weighted vertex by
  vertex from a panel that folds, crossed each other in every loop on the dwarf (walk 13 pairs, sprint
  30), and the buckle flattened into a parallelogram. One copy of the panel's weights under its centre
  (`ONE_WEIGHT` in `tools/skin_dorothy_outfit.py`) took all of them to 0. Aerobics' belt buckle did the
  same (frame and panel 0.38 mm apart); there the belt under it is blended to the buckle's weights over
  12–22 mm. It suits a part with pieces of its own that can meet, or one that spans a fold.
- **Small parts and keepers on a bending surface keep the surface's weights.** A stud riveted to a panel
  can't bend along if it is rigid: one set per stud crossed the vest in every walk and run frame (up to
  37 and 59 pairs, against 2; `--one-weight-each`). A belt slider whose ends rest on the garment, made
  rigid, crossed it (58 pairs, 0.8 mm); following the nearer of belt and garment, only touches remain.
  Two other levers moved the problem instead: a wider drape blend moved a lace off the belt and into the
  body, and more smoothing moved the fold (dwarf plan §15).
- **Fit small hardware to the piece it sits on.** Eyelets fitted to a shoe's upper touched the eyestays
  in 9 poses; fitted to the eyestays, in none.
- **Small hardware takes its weights vertex by vertex from the surface right under.** One rigid set per rivet (8
  mm) and button (17 mm) left them 1–2 mm in or off the bending cloth in 40–50 of 66 poses. Per vertex they were
  clear, and no bending shows at that size.
- **Leave a lace's fit alone when it lies on the upper.** Averaging the fitted weights over 3–6 mm sank the
  sneakers' strands up to 1.1 mm into the upper; unaveraged, the crossings went from 791 pairs to 11. Smoothing
  suits strands that touch each other across a gap (Dorothy's hook lacing). Measure both.

## Rigid items

**A mesh must follow at least two bones.** Divine writes a mesh whose vertices all follow one bone without
weights and with flags 0, and the game leaves it at its rest pose: glasses on `Head_M` hung in the air while the
head moved (Y2K 1.0.0.6 and 1.0.0.7). The builder refuses such a mesh now. Join it to a mesh that follows other
bones, or give one hidden vertex 2/255 of a second bone. Worked example and dead end: `accessories.md` §5;
facts: `docs/windows-workflow.md`, "A mesh must follow at least two bones".

**Read the GR2's own weights.** The trip back through glTF fills in weights the GR2 doesn't have, so a
vertex-by-vertex comparison passed the broken meshes. Read the GR2 with LSLib: `BoneBindings`, `HasBoneWeights`
and `UserMeshProperties.Flags` (16 is skinned, 40 is Larian's rigid monocle, 0 is neither).

## The fit to a bending surface

Copying a surface's weights at the nearest point is not enough for a part that lies on it: linear
blend skinning moves a point between the surface's vertices off the bent surface when their weights
differ. `sl.fit_to_surface` solves, per vertex, the weights over the same bones that best keep it at
its place on the bent surface over a set of test poses:

```python
samples = sl.posed_samples(rig, surface_obj, list(sl.foot_poses(rig).values()))
weights, before_mm, after_mm = sl.fit_to_surface(sl.world_verts(part), surf_verts, surf_tris,
                                                 surf_weights, samples, mu=0.0003 ** 2)
```

Report `before_mm` and `after_mm` (largest misfit with copied weights, then fitted). It can't fix a
surface that bulges between its own vertices: put an edge loop on the surface where the part ends,
so the steep part of a weight ramp lies off it (a stage-3 change; Dorothy's `LACE_RING_AHEAD`).

## Closed footwear

A boot's foot lies over a masked region, so its weights are a position function. Two rules came from
footwear that a height blend can't serve.

**Weight tall footwear by the angle round the joint, not by height.** The ankle is a hinge: points at
one angle from it, measured from the shin's axis in the side view, keep their places relative to each
other at any distance. A vamp 9.7 cm high, a collar under a bulky leg warmer and a padded tongue in
front of it then move as one, with no special cases; a height blend would put the tall vamp on the shin
(`tools/skin_aerobics_footwear.py`; aerobics plan §12.6, five trials).
- **Span.** A smoothstep over s degrees is steepest at 1.5/s, so cloth in it folds once the joint turns
  past s/1.5. 45° bunched the instep's eyelets and laces at 25° up (443 and 596 pairs). 75° in front and
  90° behind cleared them, and hold past the game's 19° up and 40° pointed.
- **Core.** The angle turns full circle within millimetres of the joint's axis, which on a shoe is the
  malleoli on the side walls. A roll moves those walls about a centimetre, and an overlay panel folded
  there. Ease the field to a constant within 3 cm [mine].
- **Toes.** The same works round the `Toes` head for a tall toe box; a y-only blend folded at 40°. Fade
  the toe share out with distance from the joint (10–14 cm), or the shaft carries about 1% Toes and a tag
  0.8 mm over it slides through. A narrower fan made the upper graze the sole's lip at the ball.

**Average copied weights where the leg's turn steeply under a boot's lacing.** Above its foot blend an
upper copies the nearest visible leg skin. On the dwarf that skin's Knee share climbs from 0.48 to 0.96
within 17 mm, in the band where her squeezed lacing sits, and every ankle flex of 25° or more folded the
lacing there (10,902 crossing pairs over 54 poses). Averaging the upper's copied weights over 10 mm in
that band and the laces' over 8 mm cut it to 3,961, most of them in one 49° sprint frame, and no new
frame lets the leg through (`--upper-smooth=sigma,z0,z1` in both `skin_dorothy_boots.py` and
`skin_dorothy_red_boots.py`; dwarf plan §12). The red boot, with no lacing, went from 913 to 265.
- To find it, read the crossing faces' rest heights and Knee share in the worst frame: one band with a
  steep step is the cause.
- Dead ends: wider averaging (12–16 mm) moves crossings into every other frame; averaging only the upper
  leaves 1,006 in one frame.

## Weight ramps at a joint

**A ramp must be wider than the bend.** Cloth turns inside out where a weight goes from 0 to 1 over fewer
degrees round a joint than the joint bends. In front of the hip the body's own share goes from 0.2 to 0.8 in
30°, and the run bends 50–70°: where cloth stands off the body, use a straight ramp over 85° (30–115° round the
joint). It is the footwear rule above ("Span") for any joint, and it was the cause of a torn patch at the jeans'
pocket mouths.

**Noise counts as a ramp.** ±0.05 of share 85 mm from a joint is 4 mm of travel, more than the gap between two
rows. Averaging over mesh neighbours (16 passes) kept the body's facets, because dense rows get less smoothing;
a 12 mm Gaussian in space (`sl.spatial_smooth`) removed them. Folds in the run: 117 pairs, then 1.

## Sleeved tops

- **Close cloth wants the body's weights almost unsmoothed.** 4 mm off the skin there's no room for cloth that
  moves unlike it. Averaged 6 times, and 60 in the armpits, her torso came through the tee's panels (1,997
  crossings over 96 poses, up to 5.7 mm) and showed at the shoulder tips with the arms overhead. With 2 passes
  and 4 in the armpit: 42, only with the arms straight forward (`SMOOTH_N`, `PIT_N` in `tools/skin_y2k_tee.py`).
  Limit which skin each panel may read only near the armpit (below z 1.43); let both read any skin above it.
- **Sort the pose crossings by which part meets which cloth.** The idle's 600 pairs, up to "14 mm of skin", were
  the arm hanging against the side. Split them into her torso through the panels and her arm through the sleeve
  (faults), against the arm into the panel and her side into the sleeve (the pose: the body crosses itself 78
  times there). The total moved by a tenth between settings; the sorted torso count moved 47 times, and that
  found the smoothing (`tools/check_y2k_tee_poses.py`).
- Pose the arms and neck too: `sl.upper_poses` (raised forward and to the side, a T pose through the shoulder
  blades, the neck turned and bowed), beside `sl.standard_poses`.

## Cloth parts

The facts are in `docs/windows-workflow.md`, "Fit and skin original art": the Cloth flag, the
`COLOR_0` pin paint, `ClothProxyMapping` and the cloth colliders. Dorothy's bow tails are the worked
example. They were tried in game from 1.0.0.8 to 1.0.0.12, and `docs/validation.md` has each step.

- **A cloth part is still skinned.** Give it the weights of what it hangs from, and put it in its
  own mesh with `ls_properties.cloth` set.
- **Paint `COLOR_0` red 0 where the part is pinned and 1 where it is free**, with nothing in
  between, as the Deathstalker does. Pin every connected part somewhere.
  `check_garment.py --cloth` checks both.
- **Pin what should rest on the body.** End the pin where a plumb drop clears the body, lifted a few
  mm there, and leave no outward kick where the pin ends. In game, the free part drops from where
  the pin ends: a tail pinned on top of the shoulder fell into the arm, and one kicked out of its
  knot hung like an upside-down L. Preview the drop with `tools/preview_dorothy_cloth.py` before a
  build.
- **Arms need the garment's own colliders.** HUM_F's body set has no arm capsules, so the cloth
  passes into a moving arm. Fit a snug set into `art/cloth_collider.json` with
  `tools/fit_dorothy_colliders.py`. It works in game from 1.0.0.10.
- **Size a collider from the moving limb, not the resting one.** A capsule is round. Where a muscle
  bulges out of the fitted circle, it moves through cloth resting on it as the limb moves. Body
  Type 2's deltoid stood 11.6 mm out of its fitted shoulder sphere (Body Type 1's: 5.5), and with the
  arms raised to the side the shoulder tails went 4.7 mm into the arm. Growing the sphere fixes the
  move but lifts the resting tails off the arm, so sweep the size and look at both. `bulge_mm=` grows
  a joint sphere until no skin in its capsule's end tenth stands out more than that. Body Type 1's
  set already meets 6 mm as fitted. On Body Type 2, 8 mm grew the shoulder sphere 3.6 mm and brought
  the raise to 0.9 mm, with the idle tails 11 mm off the skin (median) against 7.4 before. Meeting the
  rule isn't proof, and a sweep isn't smooth: the halfling met 8 mm as fitted and still dipped 3 mm,
  and some larger sizes made it worse. Compare the sweep's clean ends and the resting tails
  (`other-bodies.md` §7).
- **Fit circles robustly.** A slice that holds only part of a limb's ring fits a wider circle (one
  forearm slice of 67 mm among 49–53). The fitter drops slices more than 4 mm and 3× the median off
  the radius line [mine].
- **Near the thigh, ship the part skinned.** The body's leg capsules stand 4–6 cm off the thigh and
  act on a mod's cloth whatever its own set holds. They push the tail out into an L. Shape such
  parts with a Blender cloth drop (`tools/bake_dorothy_thigh_tails.py`) and ship them skinned in the
  settled shape. They look right in game from 1.0.0.12.
- **A dropped tail's shape is its pin and gravity.** Under Dorothy's hanging thigh tails the fitted
  leg capsules sit 4–17 mm inside the stocking, and no tail vertex comes within 4 mm of one. So the
  drop's shape is set by where the pin ends, and a leg that tapers more below it hangs the tail
  further off. Settle against capsules: dropped against the stocking mesh itself, the tails were held
  6–9 mm off it even beside the pin, a solver artefact (`collide=stocking` keeps the option; don't
  ship it). Compare edge lengths before and after every drop: Body Types 1 and 2 kept them within
  0.2%, but a fast-tapering thigh stretched the halfling's pin row up to 6.8% (`other-bodies.md` §7).
- **Preview the drop in the body's own idle,** not only a stand-in pose (`preview_dorothy_cloth.py
  anim_idle=<dae>`): the gnome's still idle holds a hand on the hip.

## Bind

`sl.finish(w)` keeps the top four influences, drops weights under 0.01 and normalises. `sl.bind(obj,
rig, weights)` replaces the vertex groups, adds one Armature modifier, parents to the rig keeping
the world transform and sets `ls_properties` for export. `sl.summary` prints the influence histogram
and bone shares: check them against the vanilla item you measured.

Script convention: `tools/skin_<outfit>_<item>.py -- [--save]`, after the create scripts. Print the
summaries and fit misfits as `OUT` lines.

## Test in poses

1. `check_garment.py` on each piece (or the joined item): vertices inside the body per pose.
2. `sl.pose_crossings(rig, pieces, poses, against=[body, under-layers], keep={body.name: visible})`
   on the exporter's triangles: self crossings, crossings between pieces and with what shows.
   - Poses: `sl.standard_poses` (walk, stride, sit, arms, pelvis tilt, twist, contrapposto), plus
     `sl.foot_poses` for footwear (ankle up and down, rolls, toe bends, toe-off) and `sl.body_poses`
     for clothes (arms to 90° forward and 100° up, spine bends and twist, leg out and back, crouch,
     kneel).
   - Remove hidden regions from the body before counting (keep only triangles not in the mask's
     codes). The remaining body has open ends: limit any inside test to about 1 cm, or a sole below a
     shin's open end counts as "inside".
   - **On an open garment, test inside by ray parity,** in two or three horizontal directions. The nearest
     face's normal lies near open edges: a hand in the run loop read 55 mm inside an open-topped pair of jeans,
     and 0 by parity.
   - **Pose dense items in numpy.** Through Blender's modifiers a 200,000-triangle item takes seconds per move.
     `sl.weight_matrix`, `sl.bone_mats` or `sl.game_mats`, `sl.deform` and `sl.deform_normals` do the game's
     blending on arrays: 95 poses with every crossing check in about 80 s (`tools/check_y2k_jeans_poses.py`).
   - **Add the body's own motion.** The synthetic poses bend the joints far less than the game
     does, so a garment that passes them can still clip in game. Derethee passed stride on Body Type
     2, and the user then saw skin through the stockings behind the knee when running. Each body has
     its own loops, and they differ more between bodies than any synthetic pose covers. Measure the
     new body's first (`other-bodies.md` §1); the numbers per body are in `docs/outfit-art-workflow.md`
     §1, "Bodies fitted so far".

     | Pose or loop | Knee bend, max | Ankle flexed up, max |
     | --- | --- | --- |
     | `standard_poses` walk / stride; `foot_poses` | 35° / 60° | 25° |
     | walk loops (Body Types 1 and 2, half-orc, gnome, dwarf, halfling) | 66°, 66°, 73°, 73°, 89°, 90° | 12–15° (Body Type 2, half-orc, gnome), 21° (dwarf), 27° (halfling) |
     | run loops (Body Types 2 and 1, dwarf, half-orc, halfling, gnome) | 95°, 101°, 101°, 102°, 138°, 142° | 22° (Body Type 1), 28–33° (dwarf, half-orc, Body Type 2), 40–45° (halfling, gnome) |
     | sprint loops (Body Type 2, dwarf, Body Type 1, half-orc, gnome, halfling) | 117°, 132°, 135°, 135°, 142°, 145° | 16° (Body Type 2), 33–35° (gnome, halfling), 49–51° (dwarf, half-orc) |

     `tools/anim_poses.py` samples a vanilla animation and poses the workbench rig with it; the
     outfit pose check and renders take `anim=<dae>` and `times=` (recipes §3a), and the boot check
     `anims=tag:<dae>,…`. Run each body's walk, run and sprint every 0.1 s for anything worn on the
     legs, and its walk and run for anything on the shoulders: the gnome's moved her shoulder blades
     enough to sink bow knots 30 mm into her shoulders, which no synthetic pose showed.
   - **For tight legwear, measure the skin that shows, not just crossings.** Count the visible body
     triangles the garment covers at rest whose posed normal no longer meets it within 30 mm, per
     frame, in mm² (Derethee's stage G, `body-type-2-plan.md` §17; `skin_exposed_mm2`, with the back of
     the knee split out). Crossing counts in the knee fold grew while the exposed area halved. Over a
     hem that should cover a masked region, count the holes the same way (`shin_holes_mm2`,
     `other-bodies.md` §3).
3. Compare every pose with rest. Count the body's own self-crossings in the same poses
   (`check_dorothy_outfit_poses.py` reports them as `body self`): HUM_F crosses itself behind the
   knee, at the front hip crease and arm into chest, and a garment on the skin there follows it. That
   residue isn't fixable by weights; name it to the user. It also separates "the clothes got worse"
   from "this body folds more" when comparing bodies.
   - Read *where* the body crosses itself before calling anything residue. HUM_F's 400–460 pairs per run
     frame are its fists; the hip crease's are in sit, crouch and kneel (146–190).
   - **Judge an animation's extreme frame against the body and Larian's own item first.** In HUM_F's
     sprint the back of the vanilla thigh passes 39–45 mm through its own calf (knee 130–135°), so anything
     on the calf near the knee is crossed there, 3–7 mm in 4 frames. In the dwarf's first sprint frame
     Larian's boots sink 13–30 mm into her leg. Frames like these aren't yours to fix.
   - Compare a new body's loops with a fitted body's own loops, sampled the same way (every 0.1 s). The
     test poses show nothing that only moves when the arms swing.
   - `skinlib` drops weights under 0.01, a step that moves a point about 0.7 mm at 30° and 11 cm from the
     joint. Layers 0.2 mm apart in a blend's tail cross by that much: name it.
4. Render the worst poses (pose the rig with `_rotate`, render the review panels, restore the pose)
   and close-ups of any crossing.
   - **Draw posed shots with the game's skinned normals, not Blender's.** Blender recomputes a posed mesh's
     normals from the bent faces, so every change in the weights' slope shows as a facet, and Workbench cavity
     makes it louder. The game turns the exported rest normal by the vertex's blended bone rotations. Over a
     leotard's front panel in one run frame the two differ by 10° (p95), 33° at most, and the geometry itself
     had moved less than 1 mm. The user saw lumps on the abdomen in that render that would never show in game.
     `tools/render_aerobics_poses.py` (`normals=game`, its default) draws each mesh as a posed copy with its
     rest corner normals turned that way. `sl.GameNormals` does it for any scene and `sl.deform_normals` on
     arrays (`tools/render_y2k_poses.py`); `render_dorothy_poses.py` needs `normals=game`.
   - **Draw the covered skin as a red light to see whether a crossing shows.** Counts and depths can't say.
     `tools/render_y2k_poses.py leak=1` paints the skin the garment covers at rest with a red emission and
     counts red pixels: 133 pictures (19 poses, 7 sides) in 2.5 minutes answered it for the whole tee, and found
     the one spot that showed, where the counts gave no hint. Leave out skin within 25 mm of an opening. It
     serves the rule to change only what shows.
   - **Head B's face bones aren't in the body's rig.** Drawn in a pose, its face goes to the origin as long
     streaks, and neck crossings are read off a torn mesh. Give vertices whose weights all miss the rig to
     `Head_M` (`prepare()` in `render_y2k_poses.py`).
   - **Each mesh of an LSLib glTF has its own bone list.** Posing the body's LOD 1 by another mesh's joint names
     exploded it and counted 2,300 skin crossings that were 81. Read the joints of the node's own skin
     (`lodlib.joint_names`), and look at one posed picture before believing a posed count.
   - **If the naked body looks lumpy in the same render, the render is wrong, not the weights.** Look at
     rest too before blaming weights: two faint dimples under the belt were in the rest shell, which
     followed the body's own midline groove. Dead end: smoothing the front panel's weights (12–30 mm) cut
     the "lumps" by 12% at best.
   - **In a loop that leans, turn the camera with the spine.** A fixed world direction works for walk and
     run. The dwarf's sprint pitches her torso far forward, so a front view of the buckle looked down onto
     her chest. `render_dorothy_poses.py turn=<bone>` turns the view with a bone from rest to the pose
     (Spine1_M). Check a sprint close-up for this before reading a fold off it.

Typical fixes: a jump in one pose means weights from the wrong bone (a skirt on the spine let the
seat through); a fold at a joint means a blend that's too narrow (widen it to the body's own width);
a part crossing the surface it lies on means it needs the fit, or the surface needs an edge loop; two
strands crossing mean they need one smoothed weight field.

From the Dorothy clothes' v2 redo (54.4k triangles, 15 pieces; numbers in docs §5, "The v2 redo"):
- **Compare depths, not counts, across rebuilds.** Crossing counts grow with triangle density; the
  deepest crossing per pose is what tells you whether a rebuild got better.
- **Smooth a fitted shell only where it bridges a crease.** Shorts spanning the hollow under the
  buttock, the crotch and the groin folded on themselves with the body's narrow blend there.
  Laplacian smoothing confined to those spans cleared them; the outer hip crease keeps the body's
  weights. On a high-cut one-piece the seat's zone has to reach forward over the back gusset to where its
  edges leave the thigh crease (y −0.012 on HUM_F); ended at y −0.03, the gusset folded where the zone
  stopped (35 pairs). Never smooth the gusset's own thigh edges at the groin: pulled off the inner thigh,
  they let it through in stride and the run (60 and 72 pairs, 1.3 mm); unsmoothed, they touch it by 0.5 mm
  at most (`tools/skin_aerobics_leotard.py`).
- **Smooth legwear only where the body under it is hidden**, or the visible skin comes through
  (the inner knee sank 4 mm in stride). A wider band at the back only, behind the knee, was the
  exception that helped.
- **Trims copy their own shell, not the skin**: facings, plackets, bindings and cords. Read off the
  skin, they slide against the shell (up to 121 crossings at a back hem in walk). It matters most over
  a steep weight change: the corset's cup-seam cord, copying the skin under Body Type 2's fuller bust,
  crossed the shell in a forward bend (76 pairs); following the shell, 4 pairs (`TRIM_FOLLOWS_SHELL`
  in `tools/skin_dorothy_outfit.py`).
- **Smoothing tuned on one body is not tuned for another.** Twelve passes behind the knee kept Body
  Type 1's stocking from folding in walk; on Body Type 2 they pulled it off the skin it should follow,
  and skin showed when running. Re-tune per body against the run loops (`other-bodies.md` §6).
- **A standing bow moves as one.** A rigid knot and loops (one copy of the piece under the knot's
  centre). Weight tails to what they lie on (vest, then upper arm), smoothed along the tail and
  blended from the knot's weights.
- **Frill blends get narrower when the shell is smoothed** (1 to 8 mm on Dorothy, from 2 to 12 mm).
- **Sub-millimetre layers cross on facet differences, not weights.** The placket's edge wall,
  0.25 mm off the front panel, crosses it in bends where nobody sees it. Smoothing the fly to "fix"
  it made a button cross by 1.8 mm. Name it as residue.
- **Check finished items that sit over the rebuilt pieces.** After the stockings were rebuilt, the
  boots' 18-pose check was rerun and matched exactly.

## Gate and what to show

Gate: no new crossings with the visible body or under-layers compared with rest, none between pieces
apart from what's named as residue, and weights within 4 influences, normalised, with the bone shares
you expected. Show the user the worst pose's render and the per-pose table, and say which crossings
are residue and why. Save the workbench after approval.
