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
- `tools/skin_sock_hop_dress.py`, `skin_sock_hop_scarf.py`, `skin_sock_hop_shoes.py`: a trim that runs past its
  garment onto skin, a rigid buckle with a wide hand-over, ribbons hanging from a knot, shoes on a leg piece. The
  skirt's held part is in `cloth.md` §3.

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
| Cloth | ribbon tails, loose parts and full skirts that should swing | Skinned like what they hang from (a skirt's held part: the skin's, by distance; the thighs' share kept where the held part lies close over the seat, `cloth.md` §3), in their own mesh flagged Cloth, with pin paint (`cloth.md`) |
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

**A stiff band near a joint sits on skin that changes shape.** On HUM_F's forearm, with elbow bends of 60–140°
and the body's own weights, skin 0–5 mm below the joint strays 4–7 mm (median; up to 21) from the forearm's
rigid move, the vertex ring about 17 mm below it 10–19 mm, and from 30 mm down the skin moves rigidly (under
0.6 mm). Skin edges under a 29 mm strap centred on the joint squash to 0.26–0.55 of rest [measured]. So a
stiff band there keeps 30 mm from the joint, bends with the skin, or lets the skin through: decide it at
stage 4 and look in game.

**Blend between kinds by distance.** A frill hanging off shorts takes the shorts' weights within
2 mm and the thigh's from 12 mm, smoothstep between (`sl.add` and `sl.finish` on the dicts).
- **A trim that drapes over another piece takes that piece's weights where it touches.** The
  corset's side lace hangs from the corset (Chest and Spine2) and comes down over the belt (Spine2 and
  Spine1). On its own weights it crossed the belt in every bend. Blended to the belt's within 2 mm and
  its own from 12 mm [mine], the gnome's lace × belt in bends went from up to 156 pairs (5.2 mm) to 0–3
  (`DRAPE_BLEND` in `tools/skin_dorothy_outfit.py`). Measure the distance at the body's own positions,
  so a body where the two never come close keeps its weights exactly. The reach depends on the body's
  deepest fold (`other-bodies.md` §6).
- **A trim that runs past its garment's edge follows the skin there.** Each part of a trim follows what that part
  lies on. The Sock Hop collar copied the top's weights at the nearest point, but 2,187 of its 5,280 vertices lie
  past the off-shoulder neckline, 3–9 mm off bare skin, and carried the neckline edge's weights there: with the
  arms raised her shoulder came up through it. Each vertex now takes the skin's weights where the skin is nearer
  than the top, and the top's elsewhere, with the share averaged over the weights' own 8 mm so the 12 mm roll stays
  whole [mine] (`COLLAR_SIGMA`, the collar block in `tools/skin_sock_hop_dress.py`). Arms up 100°: 294 crossing
  pairs to 0; to the side 80°: 88 to 0; the worst stretch 1.63 to 1.29 [measured].
  - **Measure "past the edge" along the piece, not straight off it.** Fringe cards and pocket bags that hang
    past a hem onto the thigh, 2–4 mm off the skin, let the thigh through in the walk and run on the hem's
    weights (fringe 15.8 and 18.9 mm); blended to the skin of their own leg they came to 0.0 and 2.0, the bags
    from 6.5 and 11.8 to 1.8 and 6.6 [measured, first Mosh Pit shorts, Blender only]. Run the blend on the
    distance past the piece's edge with its normal part removed: measured straight, belt loops standing 5 mm off
    the band took the skin's weights too. Read only that leg's skin, or an inseam fringe reads the other thigh.
    The rebuilt shorts blend what hangs below them from the shorts at 6 mm to that leg's skin at 18 mm
    (`tools/skin_mosh_pit.py`).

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
  0.95 while the vest under each is Scapula 0.67. That passed in game on Body Types 1 and 3, but the
  gnome's walk and run move the shoulder blades enough to sink the knots up to 30 mm into her
  shoulders, and the half-orc's sprint 20.7 mm (628 vertices; per side, 7 vertices, 4.0 mm, and no knot
  or loop). Per-side knots (`KNOT_PER_SIDE`, `--knot-per-side`, as the thigh bows already had) fixed it.
  Start a new body per side; measure the shared centre only if per side fails. The rule is off for Body
  Types 1 and 2, so they keep their weights: Body Type 3's shipped knots sink 19.6 mm in its own run and
  passed in game (half-orc plan §15).
- **One weight set for a rigid part that can meet itself.** A buckle's frame and bar, weighted vertex by
  vertex from a panel that folds, crossed each other in every loop on the dwarf (walk 13 pairs, sprint
  30), and the buckle flattened into a parallelogram. One copy of the panel's weights under its centre
  (`ONE_WEIGHT` in `tools/skin_dorothy_outfit.py`) took all of them to 0. Aerobics' belt buckle did the
  same (frame and panel 0.38 mm apart); there the belt under it is blended to the buckle's weights over
  12–22 mm. It suits a part with pieces of its own that can meet, or one that spans a fold. That ramp is one data
  point, not the rule: on a larger buckle it put the strain beside the frame (next bullet).
- **Hand a rigid part over to the surface's own weights over a wide band.** A short hand-over puts all the
  bending beside the part into it. The Sock Hop buckle (48 mm frame) with the Aerobics proportions, rigid to
  26 mm from its centre and the waist's own from 40 mm, stretched a few belt edges beside the frame 1.87 times in
  the sprint, while p99 was 1.2. Ending the hand-over at 60 mm gave 1.41 and at 80 mm 1.24, with no new crossings
  among belt, buckle, top, skirt and body in the sprint, run, crouch and spine poses [measured]; 80 mm is [mine]
  (`BUCKLE_BLEND` in `tools/skin_sock_hop_dress.py`). Sweep the end and read the largest stretch and where it is.
- **Small parts and keepers on a bending surface keep the surface's weights.** A stud riveted to a panel
  can't bend along if it is rigid: one set per stud crossed the vest in every walk and run frame (up to
  37 and 59 pairs, against 2; `--one-weight-each`). A belt slider whose ends rest on the garment, made
  rigid, crossed it (58 pairs, 0.8 mm); following the nearer of belt and garment, only touches remain.
  Two other levers moved the problem instead: a wider drape blend moved a lace off the belt and into the
  body, and more smoothing moved the fold (dwarf plan §15).
- **A loop is sewn to the garment, so it follows the garment,** even where it lies over a belt that stands
  off. Given the belt's weights over the belt and the shorts' at their sewn ends, belt loops let the shorts
  13.7 mm through in the sneak, against 5.0 mm on the shorts' weights alone, and the skin 24.1 against 6.4
  [measured, first Mosh Pit shorts, Blender only].
- **A rigid part on a joint: stiffen the surface under it, not only the part.** A boot's lowest buckle sat on
  the outer ankle bone, where the upper's leg share runs from 0.1 to 0.75 across its 31 × 42 mm footprint.
  Rigid on one weight set it crossed its strap in every pose, idle included; fitted vertex by vertex it bent and
  its frame crossed its prong. `sl.stiff_patch` blends the shell's weights to the buckle's set within 28 mm of
  its centre and back to its own by 50 mm [mine]; the straps are fitted to that shell and the buckle takes the
  set. Every buckle crossing went to 0 [measured, first Mosh Pit boots, Blender only]. Patch only where the
  weights under the part vary (over 0.02 there): a patch under every buckle, or stiffened straps, put new
  crossings at the patches' edges (walk 65 to 216). It is the hand-over above with the surface doing the
  handing over.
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

**When a piece leaves a joined item, check its bones again.** Joined to wristbands, a headband on `Head_M`
was safe; sold on its own it was a one-bone mesh and the builder refused it. One inner-face vertex at the
back of the head now carries 2/255 of `Neck_M` and strays at most 0.9 mm in a 60° head turn (`SECOND_BONE`
in `tools/export_aerobics.py`; Aerobics 1.0.0.26, the GR2 skinned with flags 16, passed in game).

**Read the GR2's own weights.** The trip back through glTF fills in weights the GR2 doesn't have, so a
vertex-by-vertex comparison passed the broken meshes. Read the GR2 with LSLib: `BoneBindings`, `HasBoneWeights`
and `UserMeshProperties.Flags` (16 is skinned, 40 is Larian's rigid monocle, 0 is neither). How to read it:
`tools/dump_gr2.ps1` and `docs/windows-workflow.md`, "Build, inspect and deploy" ("Read a GR2 as stored").

**A rigid band beside a joint takes the bone above the joint only, and real clearance.** A wrist cuff with a quarter of
`Wrist_*` cut 4–5 mm into the wrist at any 40° bend; on the forearm's bone alone, 0 in every pose. 0.5 mm off the
wrist's outline cut in in the idle; 3.5 mm, 18 mm above the joint, passed in game (Mulhorandi 1.0.0.3). Ankle bands
the same.

**A broad collar takes the skin's own weights, shoulders and neck included.** Weighted to the chest and shoulder blades
alone, or half to one shared set, the body came 27 mm through it with the arms raised (2,448 of 6,024 vertices in
`CMBT_Skill_JumpFlight_01_Ascend`); on the skin's weights, 4 mm off, the worst is 3.5 mm on 96 vertices and it passed
in game. Turning `Shoulder_*` 90° by hand showed 0 on the failing collar: the shoulder blades lift with the arms only in
the game's own moves (`tools/check_mulhorandi_jewels_poses.py`; `accessories.md` §10).

**What hangs takes its support's weights; what joins takes its neighbour's.**
- A pendant, link or charm takes the weights of the thing it hangs from at the point it hangs from (the choker's front),
  not of the body it rests against (SKILL.md, "Lessons").
- A strap's end that grows out of a piping takes the piping's weights, blended out over 12 mm [mine]: the join's slide in
  a 36 degree twist went from 1.4 mm to 0.1 (`tools/skin_harlequin_motley.py`, `JOIN_R`;
  `projects/harlequin/review/stage4-poses-1003.json`).
- A neck band follows the neck's skin per vertex, averaged over about 6 mm. Rigid on the neck's average it went 3.4 to
  4.5 mm into the neck's base in every sneak frame (`accessories.md` §10).
- **The throat moves with the head: fold its face bones into `Head_M`.** At a choker's height the throat is 0.08-0.18
  `gullet` and 0.02-0.03 `jaw` on five heads [measured], and `gullet` hangs under `jaw` under `Head_M`. Dropping those
  triangles (the Harlequin method drops any over 0.05 face share) left the band's front on the neck below, and a throat
  came 4-6.6 mm through its top edge in the sneak, jump, inspect and cast. Keep every neck triangle and add the face
  share to `Head_M`: nothing through in 428 poses but 1.0 mm at one back vertex. The cost is stretch: the band's front
  grows up to 1.8x in height in the sneak and jump, 2.3x in the cast, as the throat's own skin does. Averaging each
  column over the band's height keeps its height but lets the throat through again (1.4-7 mm). The user picked the
  stretch, and it passed in game (`tools/skin_pop_princess_choker.py`, options `face=fold|drop` and `band=skin|column`;
  `projects/pop-princess-choker/review/stage4-poses/sheet-choker-A-vs-B.png`; Pop Princess 1.0.0.28). A band with a
  pendant or ring over the throat can hide the gap (the Harlequin choker passed without the fold).
- Rigid hardware near a joint sinks into the crease. A garter ring on the front of the thigh 18 mm above the hip joint
  went 17 to 20 mm into the body in the sit and the crouch; 7 cm below the joint, 4 mm [measured]. Place it there, or
  tell the user the cost before modelling it. Flat piping 0.15 mm off a shell sank into it in most poses; 0.4 mm held.
- **Shoulder plates are not rigid.** Larian weights its own shoulder pads per vertex (Scapula and Chest by the neck,
  the upper arm's twist bones over the sleeve; `HUM_F_ARM_Bandit_A_Shoulderpads`). Plates rigid on mixed shares
  crossed each other 608-1,512 times with the arms raised. Give each point the weights of the cloth under it, smoothed
  across all the plates of a shoulder so overlapping plates move as one (45 mm [mine]: at 30 the plates cross each
  other, at 60 they cross the dress more). Passed in game on the Dragon Officer tunic.
- **Hardware on a band is rigid on the band's weights under its middle,** not the garment's: on the dress's weights
  studs dug into their belt in 12 poses.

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

A boot's foot lies over a masked region, so its weights are a position function. A heel on a reshaped
lower leg follows the leg piece instead (`footwear.md` §4). Two rules came from footwear that a height blend
can't serve.

**Weight tall footwear by the angle round the joint, not by height.** The ankle is a hinge: points at
one angle from it, measured from the shin's axis in the side view, keep their places relative to each
other at any distance. A vamp 9.7 cm high, a collar under a bulky leg warmer and a padded tongue in
front of it then move as one, with no special cases; a height blend would put the tall vamp on the shin
(`tools/skin_aerobics_footwear.py`; aerobics plan §12.6, five trials). The method is a library class:
`sl.FootwearWeights(rig, front, back, core, core_t, toes, toe_reach, toe_core)`, called with a point, gives
its finished weights (`from_shin`, `leg_share` and `toes_share` are its parts; `toes=None` leaves the foot
on the ankle alone). Its defaults are the Aerobics sneakers' numbers, whose seven pieces came out identical
vertex for vertex after the move. `tools/skin_mosh_pit.py` uses it for the boots.
- **Span.** A smoothstep over s degrees is steepest at 1.5/s, so cloth in it folds once the joint turns
  past s/1.5. 45° bunched the instep's eyelets and laces at 25° up (443 and 596 pairs). 75° in front and
  90° behind cleared them, and hold past the game's 19° up and 40° pointed.
- **Core.** The angle turns full circle within millimetres of the joint's axis, which on a shoe is the
  malleoli on the side walls. A roll moves those walls about a centimetre, and an overlay panel folded
  there. Ease the field to a constant within 3 cm [mine].
- **Toes.** The same works round the `Toes` head for a tall toe box; a y-only blend folded at 40°. Fade
  the toe share out with distance from the joint (10–14 cm), or the shaft carries about 1% Toes and a tag
  0.8 mm over it slides through. A narrower fan made the upper graze the sole's lip at the ball.
- **The spans above came from the walk, run and sprint; other loops bend the foot further.** HUM_F, either
  foot, degrees [measured; `python tools/anim_poses.py <loop.dae> HUM_F` prints them]:

  | Loop | Ankle up | Pointed | Toes | Knee |
  |---|---|---|---|---|
  | sneak (`STAT_Sneak_Combat_01_Loop`) | 27 | 0 | 69 | 149 |
  | sneak walk | 45 | 39 | 30 | 101 |
  | jump (cast) | 57 | 61 | 40 | 135 |
  | landing / fall | 46 / 45 | 13 / 32 | 23 / 31 | 104 / 151 |
  | kneel beside corpse | 0 | 42 | 26 | 158 |
  | run / sprint | 24 / 16 | 38 / 40 | 34 / 32 | 101 / 135 |

  A 90° toe fan (45–135°, the class's default) folds past 60°: in the sneak a 26 mm lugged sole folded at
  the ball (6,759 sole/sole pairs over the loop). A fan of 20–160° holds to about 93° and took it to 0 with
  the floor numbers unchanged. The front ramp the same way: 10–85° folded the instep in the jump and the
  sneak walk (178 and 262 pairs); 10–100° left 0 and 27. Starting it at 5° put the shaft's front under the
  top straps partly on the foot and doubled their crossings. Behind, a ramp can't run past the welt's angle
  (about 110°): at 30–150° the upper and the sole sheared there (17,234 pairs in the kneel). All of this is
  from the first Mosh Pit boots' pose checks in Blender; it was never judged in game. The rebuilt boots use
  the class's defaults and passed in game as 1.0.0.7 (the user saw "nothing wrong"; whether they sneaked
  isn't recorded). So the wider fan is the fix to reach for when a thick sole folds; run the sneak before
  choosing.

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

- **A thong or strap on a foot takes the weights of the surface right under it.** Smoothed over the legging by a
  10 mm Gaussian, it let the instep's bend through in the jump (922 pairs). The sole keeps the Gaussian, read over
  the lifted foot as well, so it bends with the toes (`tools/skin_kunoichi.py`; Kunoichi passed in game).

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

`sl.fitted_top_weights` holds the method below with the Y2K tee's numbers (which passed in game); the tee and
the Mosh Pit crop top (no sleeves) call it. Give a deep facing the panel's weights at its nearest surface point
(`trims="surface"`), not its nearest vertex's: the crop top's 9 mm armhole facing crossed its panel under the arm in
every idle frame on the nearest vertex's (257 pairs), and came at most 1 mm out from 1 mm inside on the surface's.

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
- **A loose jacket takes the weights of a coat made for the game, not the bare body's.** The Hello Owlie jacket,
  draped in the A-pose and weighted from Larian's coat (nearest point on its surface, evened over 30 mm), halved its
  crossings with the crop top under it in the elf's and human's idle and walk (HUM idle 1,513 to 808, ELF 2,787 to
  1,161) [measured]. The synthetic poses showed no difference (0–30 either way): only the game's loops told the two
  apart. On another body those carried weights need two corrections (`other-bodies.md` §6).
- **Larian's garments carry the body's weights at the bust, armpit and neck.** The share of a vertex's weight that
  differs from the skin point nearest it, for the median vertex of a part: 0.012 at the bust, 0.027 at the armpit,
  0.031 at the neck (worst tenth of a part's vertices: 0.03, 0.09, 0.08), over 1,318 chest-covering parts, jackets
  and coats included (0.01-0.13 at the armpit). No bones of their own except cloak bones (22 parts) [measured]
  (`docs/developer-handbook.md`, 2026-12-18, "What Larian does at the bust, armhole and neck").
- **A long-sleeved garment masks `Shoulders` (30)** as well as the upper and lower arm, once a ray check shows the
  region lies wholly under it. Skin behind the armpit is a mask fault, not a weight fault (`other-bodies.md` §6).
- **Hardware that grips cloth takes that cloth's weights** at their joint centre (a garter clip and its button on a
  stocking welt): `straps-and-hardware.md` §5.

## Short skinned skirts

- **Mask the thighs and bring them back as a skin piece** below where the skirt can cover them, as under a simulated
  skirt (`cloth.md` §8). A short skinned skirt shows skin through it at the thighs in the sneak otherwise (Dragon
  Officer 1.0.0.1).
- **Share the skirt's middle between both legs, narrowly.** Each half following its own thigh right to the centre
  line parts the skirt between the legs in a crouch ("almost like she is wearing shorts"). Toward the middle a point
  takes the mean of its own weights and the same weights for the other leg, half and half at the centre line. Out to
  13 cm that let a running thigh leave the cloth; out to 5 cm passed ("The clipping issue is largely resolved and I'm
  satisfied") [agreed]. A skinned skirt cannot both span the legs and follow each one; the game's cloth is the route
  that can, when the user wants more (`MID_X` in `tools/skin_dragon_officer_tunic.py`).
- **Bring the legs back to the hem, never hide them under a short skirt.** Thighs hidden to 4 mm above a mini's hem
  showed in game as holes ("you can clearly see the missing upper legs", Pop Princess 1.0.0.3), and hiding gained
  little in motion. A skin piece made of the body's whole faces can't stop at the hem (a face spans 2-3 cm): take whole
  faces to the lowest safe height, then slice the piece's front flat a few mm above the hem with
  `bmesh.ops.bisect_plane` (weights and UVs interpolate) (`build_skin` in `tools/create_pop_princess_test.py`).
- **What is worn under a close skirt sits closer than the skirt, or is cut away** where the skirt always covers it. A
  thong string 3.4-4.6 mm off the skin under a skirt held 2 mm off showed through at rest (the user: "if they can't be
  seen then who cares"). Judge "skirt inside the drawn body" against the whole body first, then ask whether that spot is
  drawn: against the drawn faces alone it read 87 mm at rest, because the faces along a masked cut edge face sideways.
- **A short skirt's faults in the run are often the skirt crossing itself.** The leg-weighted front rides up over the
  held waist as the hip flexes about 80°, and the two legs' pleats cross at the back; the HUM_F skeleton has no hip
  helper bones. Longer blends and wider shared middles only moved the crossings. What changed how it looks was
  thickness: one sheet on the two-sided shader shows its own back at a fold; one-sided with a lining 3 mm inside, a
  fold shows cloth and an edge (the user: "the thicker version looks the best", Pop Princess 1.0.0.5; no clipping on
  elves and drow, a front-hip crease on humans and half-elves accepted). Build the lining as a smooth tube inside the
  pleats' roots, not as an offset along the pleated surface's normals (189 crossing pairs at rest), and close each
  pleat's fold under its crease with its own face (`thicken` in `tools/pop_princess_lib.py`). Cost: 12,992 triangles
  against 7,168.

- **Judge a skinned mini's depth into the thigh against Larian's own, not zero.** Larian's bandit skirt, unchanged,
  shows the thigh 22-30 mm through it in every loop, idle included
  (`projects/santa-enchantress-clothes/review/stage4-bandit-baseline.json`). The check's depth tops out at 30 mm, so
  "28-30" means 30 or more.
- **Where a skinned skirt lies close to the skin, it takes the skin's own weights** (full within 6 mm, its own beyond
  20 mm [mine]): the seat stopped showing through the back in the sprint and the human idle came clean
  (`NEAR_FULL`, `NEAR_FAR` in `tools/skin_santa_enchantress_skirt.py`; measured, not seen in game).
- **Two rolls one inside the other shear at a mini's back corners.** A hem roll and a fur roll 12 mm apart in radius
  crossed where the back of the thigh lifts the hem, whichever of three weight fields they read (about 600-1,050
  pairs a walk frame). Not solved: smoothing the hem's weights and giving it the skin's did nothing visible.

## Layered cloth from a drape

A drafted garment brought in from Marvelous Designer (`marvelous-designer.md` §8) has layers that lie on each other: a
wrap's two panels, bands sewn over panels, cords and bows on top. Each layer read from the skin under itself moves on
its own and crosses the next (`tools/skin_kunoichi.py`; poses `projects/kunoichi/review/stage4-poses.json`, sheet
`made-skin-poses-a.png`):
- **Overlapping layers share one set of weights near each other.** Within 10 mm of the other layer [mine], each vertex
  moves halfway to the other layer's weights there. The Kunoichi wrap's panels crossed in 939 of 1405 poses (3,580
  pairs) on the skin's weights; with the blend, 912 pairs. The bands that overlap at the front take the same blend.
- **A band sewn to a panel takes the panel's weights** at its nearest point, not the skin's: hem bands on the skin's
  crossed the hems 15,165 times in 780 poses; on the panel's, none.
- **Cloth held under a band takes the band's weights,** and so do the cords under it: blend from the band's lower edge
  over about 12 mm [mine]. On the thighs' weights the Mulhorandi skirt's top came 0.8–1.1 mm through a band 0.7 mm over
  it in the idle, walk and run; on the band's, 0 in every human and elf loop (`hang()` in `tools/mulhorandi_lib.py`;
  `projects/mulhorandi-regalia/review/audit.md`, 1.0.0.25).
- **Tails take the weights of what they lie on, a little below the knot:** the nape bow's tails hand over from the
  knot's weights to the back's from 5 mm below it, fully by 25 mm [mine]. With the hand-over over 15-60 mm, the back
  came 16 mm through them with the head bowed (82 pairs); after, none. Compare "Hanging spans".
- **Render a crossing count before chasing it.** The wrap bands' crossings fell only from 686 to 593 with the blend,
  and a render from below showed nothing: they sit between hidden layers.

## Stacked layers at one place

**Everything at one place moves alike.** Layers that lie on each other must take the same transform, or the small
differences in their weights carry one through the other in every frame.

- **One weight field for a stack.** A belt, its tip, buckle, keeper and loops lie 5-8 mm and more off the trousers.
  Each took its weights from the trouser vertices nearest it and read slightly different ones: the buckle crossed the
  belt in every idle frame (68 triangles). Build one field by angle round the waist (the trousers' weights under the
  band's centre line, 96 bins, smoothed round) and let every layer read it by angle. Hold it at its front value over
  the stiff part (+-25 degrees, blending back over 20 more) and give the rigid buckle that one set. Blend the
  trousers from their own weights to the field over 15 mm under the band. After it the trousers' own crossings equalled
  the untouched game pair's, pose for pose (`skinlib.RingField` with `hold`, read through `at`; `skinlib.PointWeights`
  for the weights under the band; worked example `tools/create_harlequin_m_trousers.py`).
- **One set of weights per section of a folded band.** A rolled neckband whose vertices each interpolated the collar's
  weights crossed itself at the nape in the sprint. Every vertex of one section sharing one set cleared it in every
  frame. Anchor a tail in the knot it comes out of with the knot's weights.
- **Read the weights across an edge before laying a sheet over it.** A stand collar's weights changed from chest,
  scapula and neck in thirds to neck 0.65 within its lowest 0.2 mm; a band whose hem lay on that step crossed collar
  and waistcoat by up to 2.1 mm in every loop and nothing at rest. Keep the sheet's edge off the step, or spread the
  step in both garments.
- **A thin shell wants one set of weights per height.** A collar's outer face carried the chest's thirds and its inner
  face neck 0.5 at the same height; a band folded over its top met both. Give both faces their mean. Spread every
  step (a mean over the 5 mm below each vertex), not only the one at the base. Smoothing a game collar's weights has
  a cost: its own crossings fell (228 to 20) and one new shirt crossing appeared in a sprint frame.
- **A layer between two others takes a share of each by where it lies between them,** not a fixed half.
- **When a holder moves or its weights change, hold again whatever is pinned to it,** from the pinned piece's
  original weights, not on top of an earlier hold. A jabot weighted from a collar's old front crossed it by 1.5 mm
  (138 pairs) in the walk until it took the new weights.
- **Bin a profile by rays, not by height.** A section profile binned by height mixed in the inner face where a bin
  had no outer point; rays from outside and from inside fixed it (first-try hits 668 to 42).
- **A weight change can keep a shape and still leave a collision.** Where two shapes need more room, narrow the
  piece: shortening the straight part of a rolled section gave 4.75 mm of relief where three weight schemes had not.
- **Cap at four bones after blending another garment's weights in.** A tucked shirt tail blended with the trousers'
  weights ended with 5-6 bones on 154 vertices, which Divine drops. Cap each vertex at its 4 strongest and renormalise
  as the last step of the last script that blends, not at export, and read the influence line on the joined item.
  Blended weights also drift off 1 (0.9987-0.999 on 9 vertices failed the check).
- **An under-layer takes the outer piece's weights where it lies near it.** Briefs on body weights under a skirt on its
  own weights crossed it in nearly every frame, idle included. Blending each briefs vertex to the skirt's weights at
  the nearest point (full within 8 mm, its own beyond 30 mm [mine]) cleared idle, walk and run and cut the sneak from
  130 to 88 of 134 frames [measured, `tools/check_tangerine_tide_briefs_motion.py`; `tools/skin_tangerine_tide_briefs.py`].
  A wider blend did nothing; more room put the briefs into the skin.
- **Re-fit and re-check every under-layer when an outer piece is rebuilt.** Briefs left fitted to an earlier skirt
  showed through the new one in the textured close-up, not in clay (`tools/fit_tangerine_tide_briefs_under.py`).

- **A rigid ornament reads a shared weight field once, where it is fixed.** A 45 mm pom-pom read point by point
  spanned several of the field's bins and sheared through itself in the run (763 pairs). Trims that lie flat on a
  bending torso are the opposite case: rigid, the garment came through frogs and bows in the run (93 pairs), sprint
  (130) and sneak (504); weighted vertex by vertex, 0-4 [measured, `tools/skin_santa_enchantress_skirt.py`,
  `tools/check_santa_enchantress_poses.py`].

## Cloth parts

A cloth part is still skinned, like what it hangs from. The method for tails, panels and skirts, the colliders
included, is in `cloth.md`; the facts are in `docs/windows-workflow.md`, "Fit and skin original art".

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
     | walk loops (Body Types 1 and 3, half-orc, gnome, dwarf, halfling) | 66°, 66°, 73°, 73°, 89°, 90° | 12–15° (Body Type 3, half-orc, gnome), 21° (dwarf), 27° (halfling) |
     | run loops (Body Types 3 and 1, dwarf, half-orc, halfling, gnome) | 95°, 101°, 101°, 102°, 138°, 142° | 22° (Body Type 1), 28–33° (dwarf, half-orc, Body Type 3), 40–45° (halfling, gnome) |
     | sprint loops (Body Type 3, dwarf, Body Type 1, half-orc, gnome, halfling) | 117°, 132°, 135°, 135°, 142°, 145° | 16° (Body Type 3), 33–35° (gnome, halfling), 49–51° (dwarf, half-orc) |

     `tools/anim_poses.py` samples a vanilla animation and poses the workbench rig with it; the
     outfit pose check and renders take `anim=<dae>` and `times=` (recipes §3a), and the boot check
     `anims=tag:<dae>,…`. Run each body's walk, run and sprint every 0.1 s for anything worn on the
     legs, and its walk and run for anything on the shoulders: the gnome's moved her shoulder blades
     enough to sink bow knots 30 mm into her shoulders, which no synthetic pose showed.
   - **Add the crouches for anything round the hips.** Walk, run and sprint don't fold the hip far. HUM_F's
     `STAT_Sneak_Combat_01_Loop`, `LOCO_Sneak_F_Combat_01_End`, `CMBT_Skill_JumpFlight_01_Cast`,
     `CUST_InspectingCorpse_01` and `CUST_SittingGround_01` fold it most: found by extracting every
     `HUM_F_Rig_DFLT_*` animation (1,175; 934 convert to DAE) and sorting them by hip bend. `tools/cloth_cover.py`
     lists 17 (`ANIMS`).
   - **Pose every animation set that wears the mesh, in the one run, by default.** On Body Type 1 elves have their
     own idle, walk, run and sprint (`ELF_F_Rig`); half-elves and humans use `HUM_F_Rig`'s
     (`docs/outfit-art-workflow.md`, "Game animations for pose tests"). The two differ enough that a garment clean in
     one clips in the other, and a check that ran the human loops only has let elf-only clipping through to the game
     more than once (user, 2026-12-05: "we need to automatically check both elf and human and not just human"). Take
     the loop files from `anim_poses.loop_files("HUM_F", tags)`: it returns each set's files, labelled `run` and
     `ELF_F:run`, and raises when a set's file is missing; never skip a missing loop. `anim_poses.MOTION_SETS` holds
     which rigs move each body: only HUM_F (HUM_F, ELF_F) is recorded. For another body, find its sets in the game's
     files and add them there before its gate. A `rig=` option may narrow a quick look; the gate is the default run.
     On Kunoichi 1.0.0.15 the elf's idle put 365 sash triangle pairs through the body where the human's put none
     (`tools/check_kunoichi_poses.py`).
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
   - **Count the body's own crossings inside a limb too.** An arm-against-torso baseline misses the crook of
     the elbow and the fist. Group the body's triangles by their first vertex's strongest bone (upper arm
     against forearm, fingers against the hand, calf against thigh) and count pairs that share no vertex. On
     HUM_F over 16 loops: crooks 24–55 pairs, the fist 485–727 in sneak, jump, sprint and assist, calf into
     thigh 76–194 in the crouches [measured]. A layered or denser piece crosses several times more pairs at
     the same place, so compare where, not how many.
   - **The game's fist is tighter than `sl.hand_poses`' fist, and its elbow bends less than the synthetic
     one.** Glove into body: 82 pairs and skin 1.4 mm out in the synthetic fist, 2,338 pairs and 3.1 mm in the
     sneak's. Test anything on the fingers in the sneak, jump and sprint loops. The elbow: synthetic 130°, the
     game's 109° at most [measured, first Mosh Pit wraps, Blender only].
   - **"Skin out past the nearest face" counts contact between pressed fingers.** The nearest glove face
     there is the next finger's. None of 3.4 mm showed from outside, the palm or below. Read it in renders, or
     measure against the face over each skin point.
   - **A thick layer stretches more than the skin at a joint's point.** A wrap's outer face, about 5 mm out,
     stretched up to 3.1 times at the point of the elbow where the skin under it stretched 2.1; within 6 cm
     of the joint its 99th percentile was 0.1–0.2 over the skin's [measured]. Raised steps flatten there.
   - **Give each piece a baseline at its own offset.** Compare a piece with bare skin pushed out by that
     piece's offset, on the body's own weights (5 mm under a shell, 2 mm under fringe). For a piece narrower
     than the body's triangles, take triangles with any corner under it (all corners found 2). The skin's own
     crossings at the front hip crease, 27 mm at 5 mm out in the sprint, set what any cloth there can do.
   - **Between pieces, count depth only over the outer face,** and read a big depth from a few pairs as a
     pointer. Depth along the outer triangle's normal overstates at a narrow face: past the plane of a belt
     loop's 2 mm end wall, a band's edge brushing it read 11.4 mm "through", and a shell triangle's far corner
     15 mm. A ray-parity test showed the band 0.4–0.8 mm into the 1.8 mm loop and nothing out of its face. A
     signed distance to the nearest surface spiked on pairs with few crossings, and an "out on the far side"
     test flipped at rounded edges. Keep one depth metric so stages compare, and confirm a large value in the
     posed views or with an inside-the-solid test (`through_mm`, `make_base` in the shelved
     `tools/deprecated/mosh-pit-v1/check_mosh_pit_cutoffs_loops.py`; not yet in `skinlib`).
   - **Judge a rigid piece on cloth in its own frame.** Its test is how far the cloth rises toward its face,
     against rest, not crossings at its 0.25 mm lift. A loop check put cloth 8–10 mm "through" a set of pins;
     in each pin's own frame (the inverse of its blended matrix) the cloth rose 1.95 mm at most in any pose,
     under faces standing 2.7–3.6 mm over it at rest: nothing shows [measured from a scratch script, first
     Mosh Pit top, Blender only].
   - **Measure a body copy against the region it copies.** A skin piece made of body vertices with the body's
     weights crosses where the body does. The Sock Hop thigh piece's 14–20 mm crossings behind the knee in the run
     and sprint matched the hidden Thighs region posed on its own, pair for pair to a tenth of a mm [measured].
     Pose the hidden region as the piece's baseline (`bare_thighs` in `tools/check_sock_hop_dress_poses.py`).
   - **Measure a new garment against one that passed in game,** in the same poses and sorted the same way
     ("Sleeved tops"). The Sock Hop top's idle armpit (her arm into the side panel 14.6 mm, her side into the
     sleeve 14.3 mm, 180 folds) was no worse than the Y2K tee's (14.5, 13.9, 310) [measured]; it passed in game.
   - **Measure stretch as edge length against rest:** p1, p99, the largest, and where the 20 longest are
     (`sl.edge_stretch`). One narrow band can hold the whole strain, which p99 hides (the buckle in "Sort every
     piece into one kind").
   - **Judge an animation's extreme frame against the body and Larian's own item first.** In HUM_F's
     sprint the back of the vanilla thigh passes 39–45 mm through its own calf (knee 130–135°), so anything
     on the calf near the knee is crossed there, 3–7 mm in 4 frames. In the dwarf's first sprint frame
     Larian's boots sink 13–30 mm into her leg. Frames like these aren't yours to fix.
   - Compare a new body's loops with a fitted body's own loops, sampled the same way (every 0.1 s). The
     test poses show nothing that only moves when the arms swing.
   - `skinlib` drops weights under 0.01, a step that moves a point about 0.7 mm at 30° and 11 cm from the
     joint. Layers 0.2 mm apart in a blend's tail cross by that much: name it.
4. Render the worst poses (pose the rig with `_rotate`, render the review panels, restore the pose)
   and close-ups of any crossing. `scripts/poserender.py` holds the posed shots four outfits had copied
   (`tools/render_mosh_pit_poses.py` calls it): a shot aimed at a joint follows the piece's 64 nearest
   vertices. A fixed near clip cut posed hands open; `near=None` clips 4 mm in front of the piece, which
   cuts a thigh away from a palm view. Elsewhere keep a fixed clip, or the body round the piece gets holes.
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
   - **Render a lining on the outer layer's places one-sided, as the game draws it,** and leave it out of views
     from outside: Cycles draws both sides, and the layers fight (`cloth.md` §10).
   - **Render a two-sided piece two-sided first.** Through a one-sided render material a scarf's back faces looked like
     holes from below. A closed piece's "mm out" counts skin beside it: 18 mm at a band's side in the pick-up was nothing in
     the render (`tools/check_sock_hop_scarf_poses.py`).

Typical fixes: a jump in one pose means weights from the wrong bone (a skirt on the spine let the
seat through); a fold at a joint means a blend that's too narrow (widen it to the body's own width);
a part crossing the surface it lies on means it needs the fit, or the surface needs an edge loop; two
strands crossing mean they need one smoothed weight field.

**Hanging spans.** A span that hangs from a support takes the support's weights at its top and its landing's where it
lands, blended along its length, as a cloth held at both ends moves with both. Laid on her chest, the Sock Hop scarf's
ends had to choose between sinking 4 mm into her chest when she prays and stretching 2.8 times under the knot in the
sneak. Hung, and blended by a share the model writes per vertex (`SH_Hang`), they crossed neither her nor the head in
310 poses and stretched 1.9 times at most, as her own throat skin [measured]. A rigid knot on the throat alone went
20 mm into her chest when she prays; moved 30% toward its landing's weights [mine], it crossed nothing (`KNOT_CHEST` in
`tools/skin_sock_hop_scarf.py`). The scarf passed in game (1.0.0.27).

**What hangs takes its support's weights only until it reaches what it lies on, and then that thing's, not the skin's.**
A tail lying on a garment hands over to the garment's weights a little below the knot; the skin under the garment moves
differently. The Kunoichi hip cord's knot at her back left has two short tails (4.0 and 5.5 cm) on the skirt's back.
Rigid on the knot's weights, the skirt came through them in every loop, the idle included (35–50 pairs, sprint 576),
because the skirt there follows the thighs and the knot the hips. Handed over to the skirt's weights from 5 to 25 mm
below the knot [mine], each stopper knot rigid at its centre, they crossed nothing in the idle, walk and run, human and
elf (`HIP_TAIL` in `tools/skin_kunoichi.py`; `projects/kunoichi-clothes/review/audit.md`, 1.0.0.25). The nape bow's
tails ("Layered cloth from a drape") and the sash's (`TAIL_IN`, `TAIL_OUT`) follow the same rule.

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
  - **On close shorts, smooth the crotch as well as the seat.** Neighbouring vertices at the crotch copy
    opposite thighs: in the run, sprint and sit the shell there stretched 10–14 times its rest length while
    the skin under it stretched 3–6. Smoothing the crotch zone (z < 0.99, |x| < 4 cm on HUM_F) with the seat's
    brought it to 2–5 and took the folds out of the idle and kneel. Adding the groin (front, |x| < 6 cm) put
    the skin 26 mm through in the run [measured, first Mosh Pit shorts at a skin-tight fit, Blender only].
  - **Dead end: a hem that grips the thigh.** Where a thigh lifts high it folds over a leg opening's front,
    as it does over bare skin. Blending the last 30–50 mm above the hem to skin 25–40 mm lower on the thigh
    made it worse: the walk went from no skin through to 12–14 mm, the sit from 6.5 to 19–22, and the stretch
    doubled [measured, same build]. On close shorts the hem keeps the skin's own weights.
- **Smooth legwear only where the body under it is hidden**, or the visible skin comes through
  (the inner knee sank 4 mm in stride). A wider band at the back only, behind the knee, was the
  exception that helped.
- **Trims follow what each part lies on: their own shell, not the skin under it**: facings, plackets,
  bindings and cords. Read off the skin, they slide against the shell (up to 121 crossings at a back hem
  in walk). It matters most over a steep weight change: the corset's cup-seam cord, copying the skin under
  Body Type 3's fuller bust, crossed the shell in a forward bend (76 pairs); following the shell, 4 pairs
  (`TRIM_FOLLOWS_SHELL` in `tools/skin_dorothy_outfit.py`). Where a trim runs past the shell's edge onto
  skin, that part follows the skin ("Blend between kinds by distance").
- **Smoothing tuned on one body is not tuned for another.** Twelve passes behind the knee kept Body
  Type 1's stocking from folding in walk; on Body Type 3 they pulled it off the skin it should follow,
  and skin showed when running. Re-tune per body against the run loops (`other-bodies.md` §6).
- **A standing bow moves as one.** A rigid knot and loops (one copy of the piece under the knot's
  centre). Weight tails that lie on something to it (vest, then upper arm), smoothed along the tail and
  blended from the knot's weights; a tail that hangs takes a hanging span's weights (above).
  - **Over a crease, keep the bow on the garment it is tied to.** The Kunoichi sash bow sits at the front of her left
    hip, and the thigh comes through it as the hip flexes on the channel's weights (run 168 pairs, sprint 403). Rigid on
    the skin's weights at the knot it was worse in every loop (run 314, sprint 618): one point's skin doesn't follow the
    crease round it (`tools/skin_kunoichi.py` option `bow-on`). Untested: placing the knot back toward the side seam,
    off the crease; prefer that at design time.
  - **Find a bow's parts by where they are, never by a shape statistic.** A small knot borrows a tail's weights only
    when it lies near that tail's tip. The Kunoichi side-lace knot had 86 vertices, the count the bow skinner also used
    to find tassel parts, and moved on a distant bow tail's weights in the first posed export
    (`tools/skin_kunoichi.py`, bow skinning; `reference/game/kunoichi/poses-closures.log`).
- **Frill blends get narrower when the shell is smoothed** (1 to 8 mm on Dorothy, from 2 to 12 mm).
- **Sub-millimetre layers cross on facet differences, not weights.** The placket's edge wall,
  0.25 mm off the front panel, crosses it in bends where nobody sees it. Smoothing the fly to "fix"
  it made a button cross by 1.8 mm. Name it as residue.
- **Check finished items that sit over the rebuilt pieces.** After the stockings were rebuilt, the
  boots' 18-pose check was rerun and matched exactly.

**A piece cut from a game garment is read against that garment as it ships.** Run the same poses on the untouched
original first (`modelling.md`, "Working on the game's mesh"): its own residue is the baseline, not zero.

**A tool that measures one region against each neighbour in every loop frame, and says where** (azimuth and height),
finds a fault faster than a total: the `bandposes` mode of `tools/fit_harlequin_m_vanilla_cravat.py`.

### What the counts don't tell

- **A clip measured against the body can be the body's own.** Before fixing one, ask which bone's skin the garment is
  in, and whether the limb itself is inside that skin in the same frame. The Mulhorandi left arm rings measured 4.3 mm
  under the skin in the elf idle, but the skin was the chest's, where the elf's own arm goes 24 mm into her side. More
  room round the ring made it 7.3 (`projects/mulhorandi-jewels/review/audit.md`, 1.0.0.25).

- **A total says nothing about the few that show.** 340 own crossings in the idle hid the 26 that showed at the front of
  an armpit, and 154 were invisible on the right shader. List crossings by layer pair and by place, and look first at
  pairs that put an inner layer outside (`tools/check_hello_owlie_jacket_anims.py`).
- **The baseline for a kind of garment is the game's own.** Larian's untouched `HUM_F_CLT_Jacket_C` crosses itself at 366
  triangle pairs in the idle (`Jacket_D` 230, `Jacket_E` 124, `Shirt_B` 86) [measured]: a fitted set-in sleeve folds
  through itself at the armpit. Pose the untouched source in the same loop before changing the mesh for a fault; that
  one run would have saved three builds.
- **Check every candidate garment in the game's idle, walk, run, sprint and sneak before a build.** Idle, own / under-layer
  / skin: 360 / 247 / 603 for the jacket that passed, 3,360 / 1,464 / 2,239 for the drape that failed. The rest-pose
  checks called both clean.
- **A trim made of parts takes its weights per station along its path,** every vertex of a station the same. Tape and
  teeth weighted each from its own nearest vertex touched at rest and came apart in game.
- **A cuff up to the knee meets the thigh in every bend: compare it with the bare calf's own depth.** Footwear weights
  on warmers topping out 4 cm under the knee put the back of the thigh into the cuff in 56 of 157 poses. In crouch,
  kneel and sprint the bare calf goes 29-38 mm into the thigh and the cuff to the same depth (the body's own fold); in
  walk, run and sit the bare calf barely meets the thigh but the cuff went 8-28 mm in, its back bridging the hollow
  behind the knee. Measure the bare calf with `find_nearest` from the thigh's triangles in the same frames, and report
  the cuff's share beyond it. Bulky folds on both legs press together in the sneak (42 of 89 frames) where the bare legs
  never touch: that is bulk, not weights (Pop Princess `stage4-shoes-poses.json`; the warmers passed in game).

**When a number doesn't move after a fix, the fix was aimed at the wrong part.** Split a crossing count by part before
changing anything: moving a pendant's weights changed nothing because the count was its band's (Harlequin choker).

- **Measure the gap to the skin in that frame before changing weights for skin a render shows.** A jagged patch of
  skin on a halter's upper edge in four of the game's moves survived three weight changes, because nothing was wrong:
  the top stayed 6-10 mm off the skin there, at most 5 skin vertices came through (4.5 mm, one move), and no face
  flipped. From above, as the torso leans, the shoulder hides that part of the top
  (`tools/check_kunoichi_poses.py`).
- **Count the arm apart from the torso.** A hanging arm pressed on side lacing (82 pairs in the idle) hides whether
  any torso skin comes through when both are counted as "x body".

## Gate and what to show

Gate: no new crossings with the visible body or under-layers compared with rest, none between pieces
apart from what's named as residue, and weights within 4 influences, normalised, with the bone shares
you expected. Show the user the worst pose's render and the per-pose table, and say which crossings
are residue and why. Save the workbench after approval.
