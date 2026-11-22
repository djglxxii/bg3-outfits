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
| Rigid | soles, heels, hat brims, buckles, plates | One bone, one influence (recipes §2a), or a position function that comes out single-bone there |
| Over a masked region | a boot's foot, a glove's hand | A position function by bone heads and measured blends; nearest-face copies hit the wrong part |

**Limit the source.** `keep(tri, centre)` decides which body triangles a piece may read: each leg
piece its own leg (by side), nothing below the neck the arms or hands, nothing the skin a mask hides
(`sl.hidden_by_code(body.data, codes)`). Without limits the nearest skin can be the other thigh or a
hand. `hidden_by_code` matches each code within ±2.5: Blender reads the feet and thighs codes as 151
and 184 (the docs give 150.5 and 185), so an exact match misses them. Reuse it in one-off scripts too.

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
  shoulders. Per-side knots (`KNOT_PER_SIDE`, as the thigh bows already had) fixed it; the rule is on
  for the new bodies only, so the released ones keep their weights.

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
   - **Add the body's own motion.** The synthetic poses bend the joints far less than the game
     does, so a garment that passes them can still clip in game. Derethee passed stride on Body Type
     2, and the user then saw skin through the stockings behind the knee when running. Each body has
     its own loops, and they differ more between bodies than any synthetic pose covers. Measure the
     new body's first (`other-bodies.md` §1); the numbers per body are in `docs/outfit-art-workflow.md`
     §1, "Bodies fitted so far".

     | Pose or loop | Knee bend, max | Ankle flexed up, max |
     | --- | --- | --- |
     | `standard_poses` walk / stride; `foot_poses` | 35° / 60° | 25° |
     | walk loops (Body Type 2, gnome, halfling) | 66°, 73°, 90° | 15° (gnome), 27° (halfling) |
     | run loops (Body Types 2 and 1, halfling, gnome) | 95°, 101°, 138°, 142° | 22° (Body Type 1), 40–45° (halfling, gnome) |
     | sprint loops (Body Type 2, gnome, halfling) | 117°, 142°, 145° | 32–35° |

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
4. Render the worst poses (pose the rig with `_rotate`, render the review panels, restore the pose)
   and close-ups of any crossing.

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
  weights.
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
