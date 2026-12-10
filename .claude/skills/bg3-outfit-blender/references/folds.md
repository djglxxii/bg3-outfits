# Folds: creases where the body bunches the cloth

A garment fitted as a smooth shell reads as plastic. Real cloth creases where the body bends under it: the
front hip crease, under the seat, behind the knee, round the armholes. This guide covers three things:
- where creases go: their physical source is how the skinned body compresses as it moves;
- what they should look like: measured from a mod the user likes;
- where each kind belongs: mostly the normal map at stage 6, the mesh only for what changes the outline,
  with stages 4 and 5 re-checked in between.

**Read this first: what went wrong once.** Dorothy 1.0.0.6 had creases traced 12 mm apart with sharp
valleys, plus 30 mm folds modelled into the shorts. That reached a vanilla-like 14.5° of NM tilt inside
the fold band, and in game the user still found the shorts odd. The creases read as contour lines banked
at the hip crease, and the cloth above them was untouched. The user's model, Skirbie's Dolphin Shorts,
works the other way:
- a plain low-poly shell;
- a few broad, soft, irregular drag folds;
- faint wrinkles over every panel.

Dorothy v4 (1.0.0.7) follows it, and in game the user found the shorts "far more natural than before"
(2026-11-19). Place folds with the body field, but take their spacing, depth, profile and coverage from
a reference (§5). `garment-details.md` has the rest of the small details.

**The recipe**, as it worked on Dorothy v4's shorts:
1. **Get a model mod from the user** for the cloth's look, of the same kind of garment (fitted shorts for
   fitted shorts), and study it (`reference-matching.md` §8): its triangle count and edge length, and
   `scripts/nm_bands.py` on its NM per panel, or `scripts/nm_region.py` per body region. A photo or turnaround shows where folds fall, not how deep
   they are at game scale.
2. **Keep a fitted garment's mesh plain** (§2). Model only what changes the outline: gathers, pulled
   edges, loose drape.
3. **Build the NM in three layers** (§5):
   - compression folds where the body bends, traced from its field at the reference's spacing, soft,
     and drawn from the two nearest curves;
   - drag folds fanning from where the cloth is pulled;
   - faint wrinkles over every panel.

   Tone the ridges a little lighter and the valleys darker.
4. **Tune one parameter at a time** against the reference, front and back apart, to within about 20% of
   its fold tilt, share over 8°, heights and wavelength (§5 step 5).
5. **Check before showing** (§5 step 6):
   - no height steps;
   - a neutral-grey render beside the reference, from the same cameras;
   - the heights shown as grey.

   Then the in-game check.

Starting numbers for fitted cloth, from the Dolphin study and Dorothy v4: folds 48 mm apart, 7 mm ridge
to valley at full compression, a 5.5 mm fan, the back at 0.3×, wrinkles ±0.7 mm. The spacing is the
Dolphin's; the depths are mine, tuned to it. Re-measure against the user's own model before reusing them.
Dorothy's stockings (7 mm at the knee) and vest armholes (12 mm) keep sharp creases (`soft=False`). They
haven't been compared with a model mod.

Library: `scripts/foldlib.py` (`import foldlib as fl`). Worked examples, from the Dorothy fold pass
(2026-11-19, built as 1.0.0.6):
- `tools/create_dorothy_shorts.py` (FOLD, the "folds" block): traced folds in the mesh, rings refined
  under them, and a gathered frill.
- `tools/create_dorothy_vest.py` (VFOLD): armhole drag folds that keep their clearances.
- `tools/create_dorothy_stockings.py` (`welt_pull`): an edge pulled up by a clip, and a ribbon's cinch.
- `tools/create_dorothy_corset.py` (LACE_FLUTE): gathered lace.
- `tools/texture_dorothy_outfit.py` (TEX_FOLDS, SHORTS_DRAG, SHORTS_WRINKLES, PULL): fold curves traced at
  bake time and drawn into the NM, drag folds fanning from the crotch, wrinkles over the whole shorts, and
  the clip's pull lines. The shorts' entries are v4 (§5). The stockings and vest keep v3's spacing and
  depth, drawn from two curves since 1.0.0.7.

## 1. Where the cloth bunches

`fl.body_field(body, rig)` poses the vanilla body through a weighted pose set (`fl.POSE_WEIGHTS`: walk,
stride, sit, crouch, kneel, leg-back, leg-side, the arm poses, spine bends and twists, pelvis tilt). Each
pose also runs mirrored. Per body triangle it measures the principal stretches. Compression is
`1 - smallest stretch`, capped at 0.6 and averaged with the pose weights. The ridge direction is the largest
stretch's direction, weighted by compression. Fold ridges run across the compression, along that direction.

- **Use the body, not the garment.** The body's field stands in for the garment's. On the Dorothy shorts,
  stockings and vest the two agree (correlation 0.95, 0.97 and 0.90; median ridge-direction |cos| 0.98,
  0.97 and 0.90). The body's field doesn't depend on the garment's weights, so a create script can use it
  before the garment is skinned.
- **Sample on the right side.** `field.sample(p, n, side=1)` reads a Gaussian (8 mm) over the body
  triangles under a garment point, on one side of the midline. With `side` set, a leg doesn't read the
  other thigh.
- **Look before folding.** Render the field on the body, coloured by compression, with the pose set named.
  Put it beside the reference, and beside a vanilla garment of the same kind if one exists. Show this to
  the user. Dorothy's field (`review/crease-field-v2.png`) showed the front hip crease fanning to the
  crotch, under the seat, behind the knees and round the vest's armholes. The corset was about 0: it is
  boned and doesn't bend. The vanilla `HUM_F_ARM_ChainShirt_A_Pants` NM had a mean tilt of about 15°
  against Dorothy's 3° denim. That gap is what "far too smooth" looked like in numbers.
- **Set thresholds per piece**, from that piece's own compression distribution. Absolute numbers don't
  carry over:
  - Shorts: median 0.008, p90 0.147, p99 0.197. Folds seed at 0.10.
  - Vest: p95 0.013, p99 0.019, about 10 times weaker. Folds seed at 0.008.
- **Bring in the poses the piece bends in.** `fl.POSE_WEIGHTS` has no foot bends, so the front of the ankle read
  0.017 at most. With `skinlib.foot_poses` weighted in by name (`fl.body_field(..., weights=)`: ankle-up-20 2.0,
  toe-off 1.0, ankle-down-30 0.5 [mine]) it read 0.039-0.046 (Kunoichi leggings, `tools/texture_kunoichi.py`,
  "knit creases").
- **The knee's settings carry from one outfit to the next unchanged.** The Kunoichi leggings' knee creases (bend
  field, back-facing faces, z 0.48–0.64, 8 mm spacing, 0.9 mm deep) went onto the Harlequin stockings with only the
  piece and the face filter changed, and came out at the same depth (±0.14 mm against ±0.13–0.14) and texel density
  (26 a spacing) [measured]; a smoother tube gave 6 longer creases a leg against 12. Same body, same field: start any
  close legwear on HUM_F from these (`tools/texture_harlequin_boots.py`, "knit creases";
  `projects/harlequin/review/stage6-texture-boots.json`). The user picked this depth over 1.8× on the leggings.
- **A window per crease group,** each with thresholds from its own distribution, and only the faces that face the
  bend. Behind the knee the field is strong (p90 0.138) with ridges across the leg; the knee's front and sides
  (0.03-0.08) have ridges running up the leg, which would draw lines over the kneecap: trace only the faces facing
  back.
- **Bunching the body doesn't bend is slack, not compression.** A stocking's wrinkles just above the ankle (in the
  Kunoichi source) read 0 in the field; the field won't draw them.
- **Painted creases don't move with the limb, so start them shallow.** In game the user picked the shallower of two
  (0.9 mm behind the knee, 0.6 mm at the ankle, p95 about 0.13 mm; the other was 1.8 times deeper; `docs/validation.md`,
  Kunoichi 1.0.0.19-1.0.0.21, `projects/kunoichi/review/leg-creases-ab.png`).
- **Don't invent folds where the field has none.** Waistband buckling and boot-collar bunching were left
  out of Dorothy for that reason, and the user was told why. If the user wants them as a style choice,
  that is their call. A high-cut leotard sits where the body barely bends: everything from the waist up is
  under 0.02, and only the groin, seat and crotch compress, so the plan's underbust and waist folds had no
  source.
- **Match folds where they are, not over the whole garment.** Compare like with like: a reference's leg
  folds set a target for legs. Tuned to Shadowheart's leggings (3.9°) over the whole torso, the leotard
  read as "extreme lumpiness in the abdominal area" in game (next: §5, "Close-fitting cloth").

**Folds in a reference picture.** Sort them before using any (`reference-matching.md` §1). Folds the garment is
made with (pleats, a lapel's roll, a turned cuff, gathers at a seam) are construction: build them. Folds the pose,
gravity or a pull make (an elbow's zigzag, a sleeve's spiral round a bent arm, compression at the hip crease, drag
lines fanning toward a button or a held point, plumb pipe folds under a support, a hem's drop) belong to that
moment: leave them out of the rest-pose mesh and give them back with this guide's body field and the NM. They
still say something: drag lines point at what holds the cloth, many deep pipe folds mean much more cloth than the
body's width, and a sleeve that crumples at the elbow is longer or stiffer than one that stays smooth.

## 2. Mesh or normal map

Put a fold in the mesh only when it changes the outline: gathers, flounces, drape on a loose skirt or
sleeve, an edge pulled up by a clip. On close-fitting cloth every crease goes in the NM, as in the
Dolphin Shorts (a 2,766-triangle shell with no folds modelled). Modelled folds on fitted shorts read as
ridged contour lines in game, and they made the skinning harder (§4). Dorothy's split since v4:

| In the mesh (stage 3) | In the NM (stage 6) |
|---|---|
| Shorts frill and corset lace gathered in flutes | Shorts drag folds, 48 mm apart, soft, varied per fold; drape wrinkles over the whole shorts, ±0.7 mm |
| Stocking welt pulled up 10 mm at the garter clip, and cinched 1 mm under the ribbon | Pull lines fanning from the clip, and the welt's net stretched toward it |
| Vest armhole drag folds, 30 mm apart, 3 mm (v3) | Vest creases, 12 mm, 2.2 mm (v3's numbers, sharp; from two curves since 1.0.0.7) |
| | Stocking knit creases at the knee, 7 mm, 1.4 mm (v3's numbers, sharp; from two curves since 1.0.0.7) |

The shorts' modelled folds (v3: 30 mm apart, 5 mm deep, 8,168 → 12,904 triangles) are switched off with
`MESH_FOLDS = False` in `create_dorothy_shorts.py`. The shell is the 1.0.0.5 one again, vertex for vertex.
The v3 spacings were mine, from the crease pitch in the photo; the v4 shorts numbers come from the Dolphin
Shorts (§5).

## 3. Folds in the mesh (stage 3)

1. **Trace the curves on the left half.**
   ```python
   fl.trace(bvh, lambda p, n: field.sample(p, n, side=1), seeds, spacing, seed_min, stop_min,
            allowed=..., min_len=..., max_len=...)
   ```
   `trace` uses evenly spaced streamlines (Jobard and Lefer 1997). It seeds at the highest compression
   first and spawns new seeds a spacing to either side of each finished curve. A curve stops below
   `stop_min`, outside `allowed`, near another curve or on a sharp turn. Then mirror the curves with
   `fl.mirror_curves`.
   - Use `allowed` to keep folds a margin from stiff or doubled cloth: 12 mm from the shorts' waistband
     seam, hems and placket, and 6 mm from the vest's bound edges.
   - A short compressed zone needs a `min_len` and `max_len` of its own: 25–90 mm round the vest's
     armholes.
2. **Give the folds vertices to bend on.** Refine rings or columns near the curves before the relief.
   The shorts insert one ring between each pair within 0.75 × spacing + 6 mm of a curve, by Catmull–Rom
   along the columns, then push it back off the skin: 12 pelvis rings and 8 leg rings. Without them the
   folds facet.
3. **Apply the relief.** `fl.relief(points, curves, spacing, depth, env, bias=...)` turns the curves into a
   height for each vertex:
   - Soft ridges sit on the curves, with sharp valleys midway between them: a parabola per cell,
     `A((1 - s²) - bias)`.
   - The relief falls to zero at the edge of the fold zone.
   - It tapers over 30% of each curve's length at both ends.
   - `env = smoothstep(stop, full, compression)` scales the depth.
   - With `bias` 0.3, ridges rise 0.7 A and valleys sink 0.3 A, so the cloth's mean barely moves.

   Move each left vertex along the shell normal by its height, faded to zero over the margin, and copy the
   heights to the mirror vertices.
4. **Keep the clearances.** Valleys move toward the body and the layers under it. The vest clamps each
   valley to stay 3 mm off the skin and 1.5 mm off the corset and lace. Re-run the piece's clearance passes
   after the relief, and then the usual checks (`modelling.md` "Checks after every rebuild"). Assert that
   no face folds over: a face normal against its vertex normals, dot product under 0.3.
5. **Rebuild what depends on the piece.** Dry-run every generator that fits to it. Dorothy's hardware sits
   on the shorts. The garters ride the welt, so `create_dorothy_garters.py` measures the welt's new peak
   (`welt_lift`) rather than copying the stocking script's constant.

**Gathered edges** (frills, lace). A strip gathered to `r` times the length it is sewn to, in flutes `P`
apart, has an amplitude of about `A = P/π · √(r − 1)`. That comes from the arc length of a sine,
`≈ 1 + (πA/P)²`. The shorts' frill (P 25 mm, r 1.3) gives 4.4 mm and the corset lace (P 18 mm) gives
3.1 mm. Flute in and out of the mean surface, tight under the seam and opening toward the free edge (0.5
→ 4.4 mm). Until 1.0.0.5 both bulged outward only, which reads as a puffed tube rather than a gather. Hold
the troughs at the layer clearance: 2.5 mm off the skin, 3.4 mm over the garter strap, and 1 mm over the
shorts and belt.

**Pulled edges.** Where a clip, tie or strap holds an edge, the edge follows it. Measure the lift on the
reference: the welt rises about 10 mm at the clip in the photo. The lift stays flat under the clip's plate
and falls off as `exp(-arc / 28 mm)`. Fade it down the welt to nothing at the ribbon, and do it after the
smoothing passes, since Taubin smoothing softens a peak.

## 4. Skin and UV again (stages 4 and 5)

The folds change the topology, so re-run the skin and UV scripts and compare them with the last build, not
with zero.
- **Skin.** The refined rows under the seat took less of the shorts' weight smoothing, and stride crossed
  the shell 51 times there. Twenty smoothing iterations (was 10) cleared that, and widening the groin zone
  to |x| 0.10 cleared 5 more where the hip-crease folds meet. Expect the poses that already self-cross in
  the vanilla body to get a little worse. Folds add depth exactly there:
  - Sit self-crossings at the hip crease went from 260 to 442, and the deepest point inside from 3.7 to
    4.6 mm.
  - Garter-strap points within 0.4 mm of the body in sit went from 29 to 65. The clip rides 9.9 mm
    higher.

  Show the user these, and the poses that stayed clean.
- **UV.** A fold pass doesn't change the seams, but the pack varies from run to run. Save the laid-out
  scene as a preview copy, and save it before any check that adds objects. Dorothy's copy caught the joined
  `DOR_Outfit_UVCheck` object (`uv-layout.md`).

## 5. Folds in the normal map (stage 6)

Dorothy v4's shorts carry three layers, all in the NM, measured against the Dolphin Shorts:
- compression folds where the body bends (this section's steps 1–2);
- drag folds fanning from where the cloth is pulled (step 3);
- faint wrinkles everywhere (step 4).

1. **Trace on the piece itself at bake time.** Take the piece's left faces in its fold regions as a BVH.
   Stop each curve a margin from a free edge (`edge`, 12 mm on the shorts); the mirror line is not an
   edge. Seed at the left vertices, trace with `side=1`, then mirror. Sample the curves every 0.25 mm.
   - Pre-filter the texels with a voxel grid of 2 × spacing, dilated by one cell, before `tl.kd_query`.
     That keeps the query to the texels near a fold.
   - Per texel (`pair_fields` in the texture script), keep:
     - the distance to the nearest curve;
     - that curve's compression and end taper, **averaged along the curve** (Gaussian, 10 mm round the
       nearest point);
     - the distance to the nearest *other* curve, never the curve's own mirror. A fold on or near the
       centre seam continues as its mirror: Dorothy's crotch fold lies on it, and four more end within
       6 mm of it.
   - Cache the result (`folds.npz`), keyed by the trace settings (`FOLD_TRACE_KEYS`: regions, spacing,
     seed, stop, edge, taper, profile) and the bake's mtime. The field and tracing are slow, and the
     compose step runs often. Pass `--refold` after changing the trace code itself; the key can't see that.
2. **Compose: folds from two curves** (`fl.fold_heights`):
   - The ridge stands on the nearest curve, `(1 - bias) × depth` high: a raised cosine for soft folds
     (`soft=True`, the shorts), a parabola for creases with sharp valleys (`soft=False`, the stockings
     and vest).
   - The valley sits midway to the other curve, or half a spacing out where that is further. It sinks by
     `bias` times a smooth depth: `tl.smooth3d` of the per-texel depths (sigma spacing/4 and at least
     3 mm, voxels half that).
     It fades out by 1.5 spacings where no other curve follows.
   - Depth is `depth × smoothstep(stop, full, compression) × taper`, ±30% along the fold by low-frequency
     noise, and per fold by `jitter` (0.55–1.15; a curve and its mirror share it). `wobble` (4 mm of noise
     on the distance) keeps neighbours from running parallel. `back` (0.3) fades the folds on the back,
     where the Dolphin's are about a third of the front's.
   - Tone: ridges +3%, valleys −8% on the shorts, scaled by height.

   This is the third version, and each earlier one drew thin hard lines, invisible in every number:
   - From the nearest curve alone (v3's `fl.fold_profile` cell), the height steps at every valley when
     neighbouring folds' depths differ (per-fold jitter, the compression at each curve). The lines are
     Y-shaped polygons: the Voronoi edges between curves.
   - With the second curve's own depth for the valley, it steps where the second-nearest curve changes.
   - Taking compression and taper at the nearest point alone, it steps on the inside of a bend, where
     that point jumps along the curve.
   - With a curve on the centre seam and its mirror as the "two curves", the valley has no width, and the
     height flips from ridge to valley in one texel.

   v3's creases on the stockings (7 mm apart) and vest (12 mm) had the first trap too, plus one more:
   where two curves run closer than a spacing, the nearest-curve cell's valley lies past the Voronoi edge.
   148 and 788 stepped texels (`rep["height_steps_fold_regions"]`). Drawn from two curves with
   `soft=False`, same spacing, depth, bias and tone, they keep their look: 1 stray texel on the
   stockings, none from the vest's creases (1.0.0.7).
3. **Drag folds** (`tl.fan_folds`, `SHORTS_DRAG`). The compression field puts folds only where the body
   bends: the hip crease. The Dolphin front also has folds fanning from the crotch up and out over the
   whole panel. A fan is set by:
   - an anchor at the pull (the crotch, at z 950 mm) and an axis across the panel (y);
   - cosine ridges 48 mm apart at r0 100 mm, each 5.5 mm ridge to valley;
   - `bend` 0.3 (0 runs straight out from the anchor; 1 curls round toward the side);
   - a fade in and out along each fold over 120 mm of noise, so neighbours end at different places;
   - a start 40–80 mm from the anchor, so nothing pinches there;
   - `side_mm` to fade it out toward the back.

   Noise stretched along the fan instead of cosine ridges came out as broad blobs, not folds.

   **A fan steps in two places** (Kunoichi satin, 1,157 then 2,530 stepped texels): where its angle wraps (the
   ridge and its fade noise both jump), and near the anchor, where straight folds crowd (slope about
   π × depth / spacing × r0 / r, past 45° inside about 0.8 r0). Fix: a whole number of folds round the anchor, the
   start fade at 0.5-1.0 r0, and the points turned so the wrap points off the cloth (`turn_to` and `FANS` in
   `tools/texture_kunoichi.py`). 0 steps after. Satin folds fan from what pulls: a belt knot, the hips, the back
   centre, a wrap's corner, a halter neck; depth 0.078 of their spacing, as the Sock Hop scarf's 0.7 mm over 9 mm
   (`projects/kunoichi/review/stage6-satin-folds.png`). Painted wrinkles over the fans: `painted-textures.md` §6.

   **From curves to texels** (curve samples, the two nearest curves' distances, compression and taper) is in
   `fl.piece_curves` and `fl.texel_folds`. `tools/texture_dorothy_outfit.py` keeps its own copy; moving it is separate
   work, since its output must stay identical.
4. **Wrinkles everywhere** (`tl.drape_wrinkles`, `SHORTS_WRINKLES`): ±0.7 mm (95% under), 90 mm round the
   body by 28 mm up, warped so they wander into diagonals. Half that on the waistband and placket. Close
   cloth on a torso takes far less (below).
5. **Tune against the reference, not by eye or tilt alone.** Run `scripts/nm_bands.py` on the reference's
   NM and yours, per panel (masks of the front and back from the bake: piece, region, side). Compare:
   - fold tilt (mean, p90, share over 8°);
   - heights (p5, p95);
   - the fold wavelength.

   Change one thing at a time. Each change on the Dorothy shorts, front fold tilt (mean / p90 / share over
   8°), against the Dolphin's 8.3° / 15.9° / 44%:

   | Change | Front fold tilt |
   |---|---|
   | depth 4 mm, taper over 30% of each fold | 3.4° / 8.8° / 12%, half the reference |
   | depth 8 mm | 5.6° / 16.0° / 26%: the peaks matched, but the folds covered too little |
   | taper over 15% of each fold | 6.3° / 16.1° / 31% |
   | drag fan added | 7.5° / 14.0° / 42% |
   | final: compression folds 7 mm, fan 5.5 mm, back 0.3 | 8.6° / 15.2° / 51%; heights −2.3..+2.6 mm (Dolphin −2.4..+2.1) |

   The back ended at 2.9° / 5.9° and −0.8..+0.9 mm, against the Dolphin's 3.2° / 6.5° and −0.65..+0.76.
   Lowering the seed threshold added curves on the back, not the front: coverage came from the taper and
   the fan.
6. **Check for steps, then look.**
   - `tl.height_steps` counts texels whose 3D neighbour (under 0.5 mm away) differs in height by more than
     45°. The texture report gives it per piece and per fold region. A fold or wrinkle field should score
     0, or a stray texel: a line is hundreds in a row. Stitch rows and cut-outs are steep on purpose.
   - To find which layer steps, compose with each one off in turn. Dorothy 1.0.0.7 has 1 texel in each
     fold region: the shorts' from the drag fan or wrinkles, the stockings' from a crease, and the vest's
     from a seam, there with every fold layer off.
   - Render the piece in neutral grey beside the reference, from the same cameras, with the NM only.
   - To compare fold patterns flat, show the heights (nm_bands' Frankot–Chellappa height, ±3 mm as grey).
     A single-light hillshade hides every fold that runs parallel to the light, and Dorothy's fan nearly
     went unseen that way.
   - To find what draws a line, render each layer's NM alone (folds, fan, wrinkles), then look at the
     texels on either side of the jump: which curve is nearest, which is second, and their depths.

**Pull lines** (a clip or tie dragging the knit):
- Frame them on the clip: the welt's highest texel is the clip, `out` points away from the leg's axis there,
  and `around` = z × `out`.
- Draw Gaussian ridges along rays from the clip every 10°, fanning ±35–50° down the leg. Each is 0.45 mm
  high and 1 mm wide. They start 2–6 mm below the clip and are gone by 40–65 mm, with tone −7% on the ridges
  (`PULL`, mine).
- On open net, ridges barely show. Stretch the net's holes instead, along the rays: `1 + strain` long and
  `1 - strain / 2` wide, with strain 0.8 at the clip fading over 8–50 mm and 40–65°.

**Close-fitting cloth over a torso is nearly flat.** Stretch cloth pulled over a body that barely bends
stays smooth, and gloss shows every undulation. In the studied mods plain torso cloth has 1.4–2.1° of fold
tilt and ±0.3 mm of height; the bigger numbers (a bustier's 13.6°) are seams, boning and trims
(`docs/third-party-mod-study.md`, "Torso wrinkles").
- The leotard's 2.6 mm wrinkles at roughness 0.45 read as horizontal lumps. At 0.5 mm (100 × 70 mm), with
  shell tilt 0.7° and heights ±0.25 mm, they didn't. Shiny cloth needs less relief than matte.
- **The shape matters more than the tilt.** Bands spaced like the body's own contours (55–60 mm) read as abs
  or rolls even at 2°.
- Show the cause with a three-way split before changing anything: the mesh alone, the maps, and the maps
  minus one layer, under a game-like key light (`render_aerobics_review.py --panels=shading`).
- A cinch or a tie is a pull, so it gets its own small gathers.
- On taut cloth over the groin, no drag fan: on mirrored texels it drew a centre line (`texturing.md` §2,
  "level across x = 0"), and the sheet shows it smooth.

**Folds read off the reference's own pictures.** When the sheet draws the folds that matter (a loose top),
recover their relief from the shading instead of drawing fans (`tools/relief_y2k_tee.py`, Y2K plan §23; in game
the tee's folds read right once its knit was fixed):
1. Lay each view on the model by landmarks: a linear map, bent by a thin plate where the sheet's pose or body differs.
2. Fit the picture's light as a smooth function of the model's normals and divide it out. What the body's own
   form explains drops out.
3. Integrate what remains along the light's vertical direction to a height (gain 0.41–0.44, fitted from the
   pictures' own contrast). Project the heights back to the texels, each view weighted by how squarely they face
   it.

What made it work:
- Smooth the normals 7 mm before weighting the views: a seam's one-millimetre turn switches a view off and steps
  the height.
- Fill hair, seams and highlights from the cloth beside them. A mask zeroed at its edge draws a line along the light.
- High-pass and soft-limit the heights (tanh), and fade the folds to nothing at stitched lines.
- **Blur the height by about the narrowest real fold** (1.6 mm sigma [mine]). The picture's own grain came out
  as 3–8 mm bumps, half of that band's tilt.
- Read the background's brightness for a pale garment on a pale ground, not a fixed "white".
- Add nothing of your own: a fine crinkle invented on top was taken out again (off from Y2K 1.0.0.8).
- The check is the height-step count without stitching: 0 at 4096 and 2048.

**Views painted on our own body need no warping** (the reference pack, `docs/reference-pack-workflow.md`). They were
painted over orthographic renders of the workbench body and the garment was built to them, so each texel goes to its
pixel by the render's own scale: no landmarks, no thin plate. On the Pop Princess tee the outline fell within about
1 cm of the painted one, close enough for soft folds (`tools/relief_pop_princess_top.py`; folds ±0.32 mm p1/p99, 64.5%
of the shell seen; passed in game). Three cares:
- **Leave out a view painted on another body.** The side views had been painted on a body without arms: a capped
  armhole for a sleeve, 1-2 cm off the model, only the painter's mottle.
- **The views paint the nipples through the cloth.** Fade the relief out within 14-30 mm of the body's bust points.
- **A view's coverage stops abruptly** (an arm in front, a depth test). Blur any weight taken from it in texel space
  before it scales a layer: a crinkle scaled by (1 − seen) drew 15,581 height steps, blurred over 2.5 mm 0.

**Folds read from another garment's views belong to that garment.** A second item textured from the first one's views
(the Pop Princess Modest Tee from the crop tee's, `tools/texture_pop_princess_clothes.py --tee=PP_TeeCovered`) shows
every edge the first garment has: its hem band and its scoop neckband each came out as a fold in game ("an arc-shaped
wrinkle", 1.0.0.14). Fade the views' folds within 10-25 mm [mine] of every edge the views' garment has and this one
doesn't, not only the one noticed first; past them, the views show skin.

**Invent wrinkles only where cloth is slack.** A generated crinkle for the places the views can't see (under the arms,
the side) spread over new taut cloth and read as "rib-like marks" under the bust, then as "clothing that has been
crumpled" down the side (1.0.0.13, 1.0.0.15). Keep it to the slack places where cloth gathers (armpit, elbow, waist),
faded out within 15-28 mm [mine] of them, never as a blanket over everything unseen. Each layer taken away shows what
it was hiding: check the neighbours' relief after removing one. And after two rounds of fixes on one patch, compare
it with a garment that passed in game before a third: the Modest Tee's side splotch didn't show on the Y2K tee, and
1.0.0.18 went back to 1.0.0.15's maps at the user's word ("leave it alone. It's fine"; handbook 2026-12-03, "Reusing a
passed garment").

Match folds **by width** against an outfit the user likes before touching the weave. The white tee that read
"rough" had a knit no coarser than the leotard's, and its 3–8 mm and 8–20 mm crumple was 1.6 and 4.7 times as
strong (`projects/y2k/review/tee-smoothness.png`). Turn fold gain, fine crinkle and knit tilt together on one
sheet of options. That settled only part of it: the scan's yarn was the rest (`texturing.md` §2).

## 6. What to show and the gate

- **Stage 3:** a before/after sheet per piece against the reference crops (`compare_sheet.py`), for
  example `review/shorts-v3-folds-stage3-vs-before.png`. Add the fold count, the height range and the
  triangle cost. The usual stage-3 gate applies: zero crossings, clearances in range.
- **Stage 4:** the pose sheet and the per-pose comparison with the last build. Name the poses that got
  worse and why.
- **Stage 5:** the usual gate, unchanged.
- **Stage 6:** a fold close-up sheet (`render_dorothy_review.py --panels=folds`: hip crease, crotch, under
  the seat, waistband, back and front of the knee, the armholes). Add:
  - the neutral render beside the reference;
  - nm_bands per panel against the reference, within about 20%;
  - zero height steps in the fold regions.
- Then the in-game check, as always: creases read at camera distance, don't swim in motion, and the
  valleys don't show the body through them.

## Pitfalls

- **Evenly spaced creases with sharp valleys look like contour lines.** Dorothy 1.0.0.6 had them at
  12 mm on the shorts, banked in one zone. The in-band tilt matched vanilla, but the shorts looked odd
  in game. Measure coverage (share over 8°) and wavelength as well as tilt, against a model the user
  chose.
- **Smooth cloth beside folded cloth.** Where the field is zero the cloth isn't pressed flat. Give the
  whole garment faint wrinkles (`tl.drape_wrinkles`), at a depth measured for that kind of cloth and place
  (§5, "Close-fitting cloth").
- **Mirrored UVs.** Only the left half's texels exist. Anything per side, such as the right leg's clip
  frame, finds no texels. Skip an empty side rather than taking `argmax` of nothing.
- **Changing the trace settings without re-tracing.** The texture cache must key on them. Spacing, seed,
  stop, edge, taper, profile and regions change the cache; depth, bias, jitter and tone don't.
- **Thin hard lines across the cloth** (Y-shaped polygons in a neutral render). A per-texel lookup changes
  its source and the height steps: nearest curve, second curve, nearest point along a bend, a curve and
  its own mirror (§5 step 2). Every number, from tilt to nm_bands, looked right while they were there.
  Run `tl.height_steps`.
- **Folds at stiff construction.** Waistbands, plackets, bound edges and hems are doubled cloth. Keep a
  margin and fade the relief to zero there.
- **Thresholds borrowed from another piece.** The vest's compression is a tenth of the shorts'. With the
  shorts' thresholds the vest would get no folds.
- **Stale comments.** The tuning moves depths several times. Keep the constant's comment in step (the
  shorts' FOLD comment said 2.5 mm after the depth became 5 mm).
