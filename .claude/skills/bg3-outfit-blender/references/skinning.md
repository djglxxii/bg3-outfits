# Stage 4: skin weights

How this repo weights generated garments: by script, from the vanilla body and from the pieces
underneath, then tested by posing the rig and counting crossings. Measured facts per body part (where
HUM_F's Knee/Ankle blend runs, where the body crosses itself) are in `docs/outfit-art-workflow.md`
§5 ("Skin weights and export", "Skinning closed boots", "Skinning layered clothes"); this file is the
method. The bpy recipes for interactive work (Data Transfer, smoothing, rigid parts) stay in
`blender-recipes.md` §1–3.

Library: `scripts/skinlib.py` (`import skinlib as sl`). Worked examples:
- `tools/skin_dorothy_outfit.py`: fourteen layered clothes pieces: body copies limited per piece,
  pieces that follow other pieces, distance blends for frills and garters.
- `tools/skin_dorothy_boots.py`: closed boots: copies from the visible leg, a position function for
  the foot, the fit to a bending surface for facings, eyelets and laces, smoothing for laces.

## Before you start

- Rest pose, rig in Pose Position, pieces built (stage 3 approved). Rebuilding a piece drops its
  weights, so the skin script always runs after the create scripts.
- Measure before designing. Read the body's weights where the garment sits (`sl.vertex_weights(body)`
  and positions), and a vanilla item of the same kind (`python outfit.py reference --package Models
  --search HUM_F_ARM_<Kind>`). Write what you measured in the script's docstring: Dorothy's boots
  copied the body's and `Leather_A`'s Knee/Ankle/Toes layout.

## Sort every piece into one kind

| Kind | Examples | Weights |
| --- | --- | --- |
| On the skin | stockings, shorts, corset, a vest, a shaft over visible leg | The body's, at the nearest *allowed* skin point (`sl.SkinSource(body, keep)`) |
| On another piece | lace, bows, belts, loops, buttons, studs, trims | That piece's, at the nearest point (`sl.SkinSource(piece)`) |
| On a bending surface, touching it | lace facings, straps, eyelets, appliqués | That surface's, then fitted (`sl.fit_to_surface`) |
| Strands that touch | laces, fringe, tassels | Fitted or copied, then `sl.spatial_smooth` |
| Hanging | skirts, flaps, coat tails | The body's, then smoothed across the panel (recipes §2) |
| Rigid | soles, heels, hat brims, buckles, plates | One bone, one influence (recipes §2a), or a position function that comes out single-bone there |
| Over a masked region | a boot's foot, a glove's hand | A position function by bone heads and measured blends; nearest-face copies hit the wrong part |

**Limit the source.** `keep(tri, centre)` decides which body triangles a piece may read: each leg
piece its own leg (by side), nothing below the neck the arms or hands, nothing the skin a mask hides
(`sl.hidden_by_code(body.data, codes)`). Without limits the nearest skin can be the other thigh or a
hand.

**Blend between kinds by distance.** A frill hanging off shorts takes the shorts' weights within
2 mm and the thigh's from 12 mm, smoothstep between (`sl.add` and `sl.finish` on the dicts).

**Give one weight function to parts that meet.** Dorothy's sole and upper share one function of
position, so the welt seam moves as one and the heel block comes out Ankle-only (rigid) without a
special case.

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
3. Compare every pose with rest. Count the body's own self-crossings in the same poses: HUM_F crosses
   itself behind the knee, at the front hip crease and arm into chest, and a garment on the skin there
   follows it. That residue isn't fixable by weights; name it to the user.
4. Render the worst poses (pose the rig with `_rotate`, render the review panels, restore the pose)
   and close-ups of any crossing.

Typical fixes: a jump in one pose means weights from the wrong bone (a skirt on the spine let the
seat through); a fold at a joint means a blend that's too narrow (widen it to the body's own width);
a part crossing the surface it lies on means it needs the fit, or the surface needs an edge loop; two
strands crossing mean they need one smoothed weight field.

## Gate and what to show

Gate: no new crossings with the visible body or under-layers compared with rest, none between pieces
apart from what's named as residue, and weights within 4 influences, normalised, with the bone shares
you expected. Show the user the worst pose's render and the per-pose table, and say which crossings
are residue and why. Save the workbench after approval.
