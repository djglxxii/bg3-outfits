# Outfit art workflow

This is the checklist for authoring a new outfit's meshes and textures. It
complements [the Windows workflow](windows-workflow.md), which covers tools,
projects, building and deployment. Every rule here comes from a problem found in
an outfit's game test. The first ones came from the Neon campwear prototype
(discarded 2026-11-22), recorded in
[the validation log](validation.md#neon-campwear-appearance-pass-2026-10-11-paused).
The later ones came from Derethee and Primal Furs.

A pak that builds is not evidence that an outfit looks right. Each stage below
has a check to pass before moving on.

## 1. Plan the garment

- Choose the bodies to support and the equipment slot. Every supported body needs
  its own fitted mesh (see [Fit and skin original art](windows-workflow.md#fit-and-skin-original-art)).
- List the parts and their materials: knit, stretch jersey, leather, rubber, metal,
  binding, laces. Material decides roughness, detail and whether a part takes dye.
- Decide how the garment layers with other items. A leotard worn over leggings
  needs a larger body offset than the leggings.
- Decide which dye channel each part uses before painting the mask
  (see [Texture maps](#4-texture-maps)).
- Decide which body regions to hide (`mask_slots`), and hide only regions the
  garment covers completely.

### Body hide regions (HUM_F)

The vanilla HUM_F body marks its hide regions in the green channel of `COLOR_0`
(red and blue are 0, alpha is 1). The 9,359 vertices carry 12 values, one for each
of the 12 region names in `bg3outfits/material.py` that aren't separate objects.
Measured on 2026-11-15 from `reference/game/bodies/HUM_F/HUM_F_NKD_Body_A.gltf`.
Heights are metres above the soles, with the body at rest:

| G × 255 | Height | Where | Likely slot |
| --- | --- | --- | --- |
| 185 | 0.52–1.14 | Hips, seat, belly below the navel and thighs | `Thighs` |
| 15 | 0.36–0.54 | Knees | `knees` |
| 36 | 0.10–0.37 | Shins and calves | `shins` |
| 150 | below 0.10 | Feet | `feet` |
| 50 | 1.09–1.53 | Chest, waist and back | `Torso` |

The other seven values cover the shoulders, arms, hands and neckline bands.
Measured on 2026-11-27 at rest, by matching region seams on shared positions (each
region's vertices are split, so seams share no indices): `Shoulders` 30;
`upperarm` 65, |x| 0.21–0.42 m; `lowerarm` 80, |x| 0.38–0.50; `wrists` 58,
|x| 0.47–0.58; `hands` 95, |x| 0.56–0.72 and z 1.09–1.22; `decolletage` 110 and
130. The seams between the leg regions: `shins`|`knees` at z 0.364–0.371 all
round, `feet`|`shins` at 0.095–0.099. A mask hides its region on both sides of
the body. An item with a glove on one hand only can't mask `hands`: it lies over
the drawn hand, or masks `hands` and draws the bare hand as a skin piece. A
mid-calf boot whose rim is below z 0.364 can't mask `shins` without cutting a
strip out of the leg. The
leg names are inferred from their order down the leg, and no game file has
confirmed them. `Thighs` reaches up to the belly. A garment that leaves bare thigh
or midriff (shorts, thigh-highs, a crop top) cannot hide `Thighs`. The Dorothy
review sheet `projects/dorothy-outfit/review/dorothy-stage2-regions.png` shows the
regions in colour.

### Garment hide regions: `Pants`

Masks can hide parts of other garments, not only the body. Measured on 2026-11-15
from `reference/game/HumanArmor.lsx` and meshes extracted to
`reference/game/vanilla/pants/`:

- **Footwear.** Vanilla footwear lists `feet`, `shins` and `Pants`.
- **Trousers.** `HUM_F_ARM_Druid_B_2_Pants` and `HUM_F_ARM_Barbarian_A_Pants` paint
  G × 255 = 20 on their lower legs (z 0.08–0.43) and black everywhere else. Their
  visuals set `SupportsVertexColorMask` True.
- **How common.** 199 of the 303 Body-slot visuals in `HumanArmor.lsx` set
  `SupportsVertexColorMask` True.
- **Inference.** `Pants` hides another garment's G = 20 vertices under boots, which
  is how vanilla trousers tuck in. No game file names the code, and this repo hasn't
  tested it in game.
- **Black never hides.** Skin pieces and all-black garments (the Adventurer body)
  never hide.
- **Pipeline.** Tested on 2026-11-15 on a scratch copy of a built GLB; no project
  uses it yet.
  - Blender 4.5's glTF export writes `COLOR_0` when given
    `export_vertex_color="ACTIVE"` and
    `export_active_vertex_color_when_no_material=True`.
  - Paint a `FLOAT_COLOR` attribute with the linear value 20/255.
  - Divine's GLB to GR2 conversion keeps it: the read-back shows G = 20.
  - `"vertex_color_mask": true` in `art/material.json` makes the builder write
    `SupportsVertexColorMask` True.
- **Not enough on its own.** In game, Dorothy's stocking foot (G = 20,
  `SupportsVertexColorMask` True, `CHAR_BASE_AlphaTest_2S`) still showed under boots
  that mask `Pants`. Vanilla garments that boots hide use VertCut shaders, so the
  cut is likely done in the shader. See
  [validation](validation.md#dorothy-mask-test-2026-11-16).
- **Don't re-export an imported GLB.** Re-importing a built GLB into Blender and
  exporting it again loses the bone data LSLib needs. Divine then fails in
  `ImportSkeleton`.

### What the camp view draws

With camp clothes toggled on, the game draws only the underwear, camp clothes and camp shoes slots; every other item
is switched out [the user, 2026-12-10]. Headwear for a camp costume can therefore only be an Underwear-slot item, and
a hat there leaves the wearer bald or with hair through it (`docs/windows-workflow.md`, "Race map in the generated
root template"; the skill's `references/accessories.md` §1). An outer garment does not go in the Underwear slot over
the camp clothes: it is built into the camp clothes item (`docs/garment-review.md` §1).

### Body landmarks (HUM_F)

Measured on the rest-pose reference body on 2026-11-15, while fitting Dorothy's
shorts. Metres, z in the model (the bare sole is 6.8 mm below the origin), +x the
body's left, +y its front:

| Landmark | Position |
| --- | --- |
| Hip joint (`Hip_L`) | (0.099, 0.010, 1.015) |
| Knee joint (`Knee_L`) | (0.099, −0.013, 0.563) |
| `Root_M`, `Spine1_M`, `Spine2_M` | z 1.045, 1.117, 1.202 |
| Natural waist (narrowest) | z 1.22–1.24 |
| Crotch, on the midline | z about 0.95 |
| Gluteal fold | z 0.92–0.93 |
| Buttock, furthest back | y −0.129 at z 1.0 |
| Inner thigh | x 0.010–0.016 at z 0.86–0.94: the thighs almost touch |
| Breast, most forward point | (±0.065, 0.159, 1.369); the front is nearly flat (y 0.155–0.159) from z 1.35 to 1.39 |
| Nipple | a 2.7 mm bump at (±0.089, 0.157, 1.390), found 2026-11-18. Not the most forward point: key cups and coverage to it. Over a 5 mm blur of the breast it stands 3.9 mm and is about 8 mm wide (2026-11-22) |
| Underbust fold | z 1.32 under the apex, curving up to 1.335 at the breast's inner and outer edges |
| Cleavage | 3.6 cm deep at the apex height (sternum y 0.123) |
| Crotch, flat underside | about 19 mm wide; the skin falls 6 mm below the midline at a half-width of 9.5 mm from y −0.03 to 0, 21 mm at y 0.03 and 28.5 mm at y 0.045. The thighs come within 10 mm of the midline at z 0.90 |
| Groin crease, from the midline | 12.5 mm at y −0.015, 15 at 0, 18.6 at 0.015, 23.5 at 0.03, 30 at 0.045, 39 at 0.06: the vulva reaches past the flat underside to it |
| Lower belly | faceted: flat faces 4° off the smooth normals on average, up to 10°. Two slight lobes either side of a shallow midline groove (1.1 mm at z 1.14) |
| Armpit | z 1.405; below 1.40 the A-pose arm is at least 3 cm from the torso side |
| Navel | painted, not modelled: the belly's midline has vertices only at z 1.2268, 1.2026, 1.1756 and 1.1458. Place a navel piece from the normal map; Pop Princess's pit is at z 1.1648 (2026-12-03) |
| Neck, at a choker's height (z 1.574) | the body mesh stops at the base of the neck (front z 1.518); fit to the heads' necks, the largest of 31 (`accessories.md` §10). The throat there is 0.08-0.18 `gullet` weight: it moves with the head (2026-12-03) |
| `Chest_M`, `Neck_M`, `Shoulder_L` | z 1.286, 1.561; (0.152, −0.033, 1.476) |
| Height, above the bare sole | crown 1.833; chin about 1.60; 7.9 heads (2026-11-26) |
| Rest pose (bind matrices) | upper arm 33.8° and forearm 33.6° below horizontal, the forearm 19° forward; fingertips 1.10 above the bare sole; hip, knee and ankle joints on one x (0.099), so the legs hang plumb (2026-11-26) |

The crotch, crease and belly rows were measured on 2026-11-22 for the Aerobics leotard
(`projects/aerobics/review/stage3a-leotard.json`; the method is the skill's
`references/close-fitting.md`).

The height and rest-pose rows, and HUM_F's girths, limb lengths and head, are in
`docs/outfit-reference-brief.md`, "The body's numbers" (2026-11-26). Size a girth
by tape, the section's convex outline: the cut outline runs into the hollows.

Fit to these rather than to a reference image. The Dorothy turnaround's
proportions differ from HUM_F's. To replicate an image closely, take its
proportions and the body's sizes. The method, from Dorothy's boots, is in
`.claude/skills/bg3-outfit-blender/references/reference-matching.md`: a camera
solved from matching landmarks, then renders from that camera compared with the
photo.

### Bodies fitted so far

**A race that wears a body's meshes may draw its own skin under them.** Strong tieflings (Karlach) wear the HUM_FS
fit through DefaultParent but draw `TIF_FS_NKD_Body_A` (9,429 raw vertices; HUM_FS has 9,359): HUM_FS with a tail, a
ridge up the lower spine (up to 17 mm outside the human back between z 1.30 and 1.45, 35 mm at the tail's root), arms up to
6 mm fuller and clawed hands; the rest of the torso within about 5 mm [measured 2026-12-01]. Extract it with
`bg3outfits.reference.extract` and Divine `convert-model` into `reference/game/bodies/TIF_FS/`, and keep every piece over
unmasked skin clear of it with `tools/clear_second_body.py` (Mosh Pit 1.0.0.15–1.0.0.16, `docs/validation.md`).

The bodies Derethee is fitted to, side by side, so a new body can be classified against them before
its plan (the skill's `references/other-bodies.md` §1). HUM_F, GNO_F, HFL_F and DWR_F were measured the
same way (`projects/dorothy/review/halfling-plan.md` §3, §9 and `dwarf-plan.md` §3); HUM_FS's figures come
from `dwarf-plan.md` §3, its own section below and `body-type-2-plan.md`; HRC_F's from `halforc-plan.md`
§3 and §11. "—" is not measured.

| | HUM_F (Body Type 1) | HUM_FS (Body Type 3) | GNO_F | HFL_F | DWR_F | HRC_F (half-orc) |
| --- | --- | --- | --- | --- | --- | --- |
| Welded vertices, triangles | 8,044, 16,068 | 8,044, 16,068 | 8,044, 16,068 | 8,075, 16,130 | 8,044, 16,068 | 9,359 raw (Body Type 3's), 16,068 |
| UV positions shared with HUM_F | | 87% | 96% | 71% | 70% (GNO_F's: 73%) | Body Type 3's index and UV on 86% of vertices |
| Bones | 82 | 80 (no `Shoulder_Twist_L/R`) | 82 | 82, the gnome's skeleton within 0.24 mm | 82, her own skeleton | 80, Body Type 3's skeleton (within 0.04°) |
| Body mesh height | 1.573 m | 1.763 m | 1.074 m | 1.064 m | 1.225 m | Body Type 3's joint heights |
| Knee joint height | 0.563 m | 0.597 m | 0.307 m | the gnome's | 0.372 m | Body Type 3's |
| Thigh, shin (joint to joint) | 453, 492 mm | 498, 512 mm | 269, 238 mm | the gnome's | 301, 304 mm; torso hip–neck 531 (HUM_F 546) | Body Type 3's |
| Hips, widest | 373 mm | 438 mm | 318 mm | 383 mm | 428 mm (waist 281: HUM_FS's 276) | Body Type 3's, a little slimmer (sides −3.7 mm) |
| Gap between the thighs, at the stocking bows | 62 mm | 37 mm | 62 mm | 48 mm | 64 mm | — |
| Bust point, out from the centre | 65 mm | 92 mm | 69 mm | 87 mm | 119 mm | Body Type 3's breasts, the fold under them filled in (14–19 mm) |
| `knees` mask ends below the knee joint | 21 mm | 36 mm | 24 mm | 7 mm | 29 mm | 36 mm (Body Type 3's) |
| Top of the `feet` mask | 0.099 m | 0.107 m | 0.089 m | 0.085 m | 0.108 m; feet 274 × 114 mm (HUM_F 248 × 89) | Body Type 3's |
| Knee bend, most: walk / run / sprint | 66° / 101° / 135° | 66° / 95° / 117° | 73° / 142° / 142° | 90° / 138° / 145° | 89° / 101° / 132° | 73° / 102° / 135° |
| Ankle flexed up in the run, most | 22° | 33° | 45° | 40° | 28° | 29° (sprint 51°) |
| Vanilla cloth collider | 14 spheres, no arms | 14, larger hip, root and chest | 13 (no `Spine1_M`), Body Type 1's 0.15 m chest | 13, knee 0.072 m | 13, chest 0.20 m, hip 0.158, knee 0.10 (`11e45752-2461-7620-717d-75c527e448f0`) | 13, chest 0.265, hip and root 0.20, **shoulders 0.117** (`4510b02c-e7b6-7be0-b2f3-f8552a7d7f9e`, SharedDev) |
| Body map: anchored, turned | | from HUM_F 92%, 1 | from HUM_F 93.0%, 24 (`--bone-scale`) | from HUM_F 93.5%, 6 (`--bone-scale`) | from HUM_F 88.7%, 16 (`--bone-scale`); from GNO_F 94.2%, 0 | from HUM_FS 99.6%, 0 |
| Own painted areola in the body's MSK | — | none | — | — | — | yes, 40 mm across |
| First in game on Derethee | 1.0 | 1.1.0.3 | 1.1.0.6 | 1.1.0.10 | 1.1.0.15 | 1.1.0.23 (fits from 1.1.0.21) |

Loops sampled every 1/30 s; the gnome plan's own sampling gave her run 140°. Next, the user plans
githyanki females (2026-11-24): add a column and fill every row before the plan. A body whose equipment race has
a `DefaultParent` is drawn with its own mesh only after a zero `ParentRace` entry (`docs/windows-workflow.md`,
"Race map"); check that in game.

### Body Type 3 (HUM_FS) against HUM_F

Measured 2026-11-20 for the Body Type 3 Derethee
(`projects/dorothy/review/body-type-2-plan.md`).

**One base mesh.**
- Both bodies have 8,044 welded vertices, 16,068 triangles and the same 12 hide
  codes.
- `tools/body_map.py` pairs 98% of the vertices.
- About 2,100 quads are split along the other diagonal.
- The map (`reference/game/bodies/map_HUM_F_HUM_FS.npz`, local) anchors 92% of
  HUM_F's vertices to a HUM_FS vertex. It fills the rest smoothly onto HUM_FS's
  surface, and its faces lie within 1.3 mm of that surface for 99% of triangles.

**Skeleton.** It has the same bone names, but no `Shoulder_Twist_L/R`.

**Cloth collider.** `HUM_FS_NKD_Body_ClothCollider`
(`3a2117ae-6a3b-3afb-1249-8d894e45f6b6`) has the same 14 spheres as HUM_F's,
with no arms. It's larger at the hip (0.165), root (0.18) and chest (0.20).

**Landmarks.** The same places on the body, read through the map (z in metres):

| Landmark | HUM_F | HUM_FS |
| --- | --- | --- |
| Top of the `feet` hide region | 0.099 | 0.107 |
| Top of the `knees` hide region | 0.542 | 0.561 |
| Knee joint | 0.563 | 0.597 |
| Stocking welt ribbon | 0.740 | 0.768 |
| Crotch, lowest midline point | 0.912 | 0.939 |
| Shorts' hip ring | 1.000 | 1.048 |
| Natural waist | 1.23 | 1.31 |
| Underbust, front | 1.315 | 1.426 |
| Nipple | (0.090, 0.157, 1.390) | (0.124, 0.176, 1.526) |
| Back neck at the vest | 1.515 | 1.690 |
| Shoulder joint, x | 0.152 | 0.214 |
| Foot, ankle joint to toe tip | 18.8 cm | 24.4 cm |

Half-widths and depths, HUM_F → HUM_FS:
- hips: 0.177 → 0.210 wide, 0.215 → 0.273 deep
- waist: 0.102 → 0.128 wide, 0.164 → 0.205 deep
- underbust: 0.119 → 0.160 wide, 0.196 → 0.250 deep

The `knees` hide region ends 21 mm below the knee joint on HUM_F and 36 mm below it
on HUM_FS, so more visible thigh skin lies in the band that folds when the knee
bends. A stocking that hides the fold on HUM_F can let it through on HUM_FS
(Derethee 1.1.0.1, `projects/dorothy/review/body-type-2-plan.md` §17). Measured
from COLOR_0 green 15 on each `*_NKD_Body_A.gltf` and the bind pose's `Knee_L`.

How to carry a finished outfit between these bodies: the skill's
`references/other-bodies.md`.

### Gnome and halfling females (GNO_F, HFL_F) against HUM_F

Measured 2026-11-21 and 22 for Derethee's gnome and halfling fits
(`projects/dorothy/review/gnome-plan.md` §3, §8–§9; `halfling-plan.md` §3, §9).

**The base mesh.** `GNO_F_NKD_Body_A` has Body Type 1's 8,044 welded vertices, 16,068 triangles,
82 bones (with the shoulder twist bones Body Type 3 lacks) and 12 hide codes, and 96% of its UV
positions. HFL_F has 31 more vertices and 71% of the UV positions; 742 of her foot vertices have UVs
that neither Body Type 1 nor the gnome has. Both map from HUM_F with `tools/body_map.py --bone-scale`.

**The gnome against Body Type 1, by region** (gnome plan §3; a few rows differ by a millimetre or two
from "Bodies fitted so far", which measures them as the halfling plan does):

| | HUM_F | GNO_F | Change |
| --- | --- | --- | --- |
| Hip, knee joint height | 1.015, 0.563 m | 0.576, 0.307 m | −43%, −45% |
| Ankle joint height | 0.073 m | 0.071 m | the same |
| Thigh, shin | 452, 490 mm | 269, 236 mm | −40%, −52% |
| Torso, hip to neck joint | 546 mm | 463 mm | −15% |
| Arm, shoulder to wrist joint | 502 mm | 387 mm | −23% |
| Foot, heel to toe × width | 24.8 × 8.9 cm | 21.2 × 9.2 cm | −15%, +3% |
| Calf, mid-thigh (width) | 115, 141 mm | 85, 126 mm | −26%, −11% |
| Hips, waist, bust width | 371, 308, 238 mm | 317, 283, 244 mm | −15%, −8%, +3% |

Her foot is as tall as Body Type 1's, only shorter: the body's top along the foot runs 21–60 mm on
both. The halfling has the gnome's skeleton with more girth: hips 383 mm (gnome 318), thighs 25%
wider and 48 mm apart (62), waist 9% wider, the bust 87 mm out (69) and 267 mm deep (227).

**Larian's own refits** [measured: `reference/game/vanilla/gnome-compare/`, `halfling-compare/`]:
- The gnome camp shirt and trousers keep the human ones' triangles, all their UVs and their
  material. Collars and cuffs on the torso keep 0.9–1.1 of their size; 30–39 mm details on the trouser
  legs shrink to 0.5–0.75 in every axis.
- The halfling's are the gnome's mesh and UVs, moved a median 13 mm (trousers) and 23 mm (shirt) and
  widened 11–17%.
- Six vanilla boots (`ARM_Footwear_Leather_C/D/E`, `_Cloth_A`, `_Metal_A/C`), matched by UV between
  HUM_F and GNO_F: every height shrinks to about 0.6, soles included (×0.5–0.8 within 40 mm of the
  ground, ×0.55–0.75 up the shaft). Shaft tops keep their share of the shin (0.73–0.88 on HUM_F,
  0.79–0.89 on GNO_F), and the feet get about 12% shorter. They sit closer to the foot than the human
  ones but never in it.

**Vanilla cloth colliders** (radii in metres; `GNO_F_NKD_Body_ClothCollider`
`9b7be97b-9415-ba19-1bff-08dd0aa4a3fb`, `HFL_F_NKD_Body_ClothCollider`
`a432994f-aa4d-a5b6-a027-ac66ab0900ff`). Both have 13 spheres, no `Spine1_M` and no arms:

| Sphere | HUM_F | GNO_F | HFL_F |
| --- | --- | --- | --- |
| Ankle | 0.100 | 0.080 | 0.070 |
| Knee | 0.125 | 0.110 | 0.072 |
| Hip twist 2 (lower thigh) | 0.120 | 0.085 | 0.080 |
| Hip twist 1 (upper thigh) | 0.100 | 0.090 | 0.110 |
| Hip | 0.130 | 0.120 | 0.130 |
| Root | 0.140 | 0.120 | 0.150 |
| Spine 2 | 0.120 | 0.145 | 0.140 |
| Chest | 0.150 | 0.150 | 0.150 |

The gnome's thigh tails sit 17–24 mm inside her leg capsules (Body Type 1: 34–44), so tails that hug
a leg ship skinned on her as on Body Type 1.

**Their loops** (`reference/game/anims/GNO_F_Rig_DFLT_*`, `HFL_F_Rig_DFLT_*`, from Models.pak), sampled
every 1/30 s:

| Loop | Knee bend, most | Ankle flexed up | Ankle pointed down | Thigh swing off the pelvis axis |
| --- | --- | --- | --- | --- |
| Gnome walk / run / sprint | 73° / 142° / 142° | 15° / 45° / 33° | 35° / 41° / 53° | 55° / 78° / 108° |
| Halfling walk / run / sprint | 90° / 138° / 145° | 27° / 40° / 35° | 24° / 39° / 47° | 44° / 55° / 88° |
| Body Type 1 run | 101° | 22° | 39° | 49° |

Both bodies' bind pose bends the knee 10° (Body Type 1: 2°). Idles: Body Type 1's standing idle holds
the upper arm 76–78° below level; the gnome's neutral idle 65–71°, and her still idle holds the right
hand on the hip, upper arm 15–18° below level. The halfling's still idle stands with the knees at 26°
and 14°.

**Equipment races.** One Gnome Female race covers forest, deep and rock gnomes; lightfoot and
strongheart halflings share one race (`docs/validation.md`, the gnome and halfling records).

### Dwarf and half-orc females (DWR_F, HRC_F)

Measured 2026-11-23 and 24 (`projects/dorothy/review/dwarf-plan.md` §3, §11; `halforc-plan.md` §3, §11).

**The dwarf is a new kind of body**: Body Type 1's torso length (×0.97) with Body Type 3's girth, legs about
two-thirds of Body Type 1's (thigh ×0.66, shin ×0.62), feet ×1.10 long and ×1.28 wide. Her joints lie a
median 139 mm from the gnome's and halfling's. Larian's own boots are ×0.72 tall on her, and its torso
clothes widen ×1.0–1.2 and deepen ×1.2–1.3. Her waist is nearly straight (281 mm against hips of 428; Body
Type 1: 208 against 373), and her bust sits 30 mm lower against her hip joint, with a deeper fold under it.
Her loops: walk ankle up 21°, down 10°, thigh 41°; run 28°, 22°, 52°; sprint 49°, 37°, 88°. Her vanilla cloth
collider: ankle 0.080, knee 0.100, hip twist 2 0.110, hip twist 1 0.122, hip 0.158, root 0.160, spine 2 0.180,
chest 0.200; 13 spheres, no arms.

**The half-orc is Body Type 3's mesh reshaped, on Body Type 3's skeleton.** Her map from HUM_FS pairs 99.6% of
vertices with no triangle turned over. Where she stands out of Body Type 3, in mm: ribs under the bust median
14, most 19.5; abs to 14.7; upper back 11.3; deltoids 17.1; thighs just above the knee about 7; feet 0.9. Her
hips are a little slimmer. Weights differ only in a band across the upper chest and shoulders (249 of 384
vertices by more than 0.05, at most 0.21). Her race is `eb81b1de-985e-4e3a-8573-5717dc1fa15c` (SharedDev),
`DefaultParent` Human Strong Female, and Larian gives her her own visual in 272 templates (82 camp clothes).
- **Her animations hunch**: in the still idle her head is 70 mm ahead of her pelvis (Body Type 3: 71 mm behind).
  It isn't what clipped: the clipping was shape. Her loops: ankle up 14° / 29° / 51° (walk, run, sprint), thigh
  swing 47° / 64° / 99°. Her arms swing higher in the run and sprint.
- **She is the first body whose vanilla collider has arm spheres** (shoulder 0.117 m; also ankle 0.100, knee
  0.120, hip 0.200, root 0.200, spine 2 0.220, chest 0.265, toes 0.090; no thigh twists, no `Spine1_M`). It acts
  on a mod's cloth, so a shoulder tail there ships skinned (the skill's `references/other-bodies.md` §7).
- **Her body's own MSK paints an areola disc** 40 mm across, which Body Type 3's doesn't: compare a new body's
  MSK before carrying a neckline over.

### Body Type 2 (HUM_M) against HUM_F

Measured 2026-12-07 and 08 for Hello Owlie's Body Type 2 fit (`projects/hello-owlie/review/body-type-m-plan.md` §2,
§3, §9; passed in game as 1.0.0.32 on Astarion, Wyll and a tiefling). It is not in the table above yet: that table is
Derethee's fits, measured one way, and this body was measured for another outfit.

**It is another base mesh on the same bone names.** 11,108 welded vertices and 27,934 triangles against Body Type
1's 9,562 and 24,100 (counted as the plan counts them, which is not how the table above counts), and only 29% of Body
Type 1's UV positions recur on it. `body_map.py` can't pair it vertex for vertex; `--bone-scale --surface` maps it
(the skill's `references/other-bodies.md` §2): a median 0.59 mm off the target, 3 turned triangles above the soles.

| | Body Type 1 | Body Type 2 | Change |
| --- | --- | --- | --- |
| Mesh height | 1.580 m | 1.691 m | +7% |
| Neck joint height | 1.561 m | 1.658 m | +6% |
| Shoulder joint, out from centre | 15.2 cm | 20.4 cm | +34% |
| Elbow joint, out | 37.8 cm | 45.3 cm | +20% |
| Hip joint, out / height | 9.9 cm / 1.015 m | 10.4 cm / 1.043 m | +5% / +3% |
| Knee joint height | 0.563 m | 0.568 m | +1% |
| Ankle joint height | 0.073 m | 0.082 m | +12% |
| Foot, lowest 5 cm, heel to toe | 24.9 cm | 30.7 cm | +23% |
| Navel (the front centre profile's one local minimum) | 1.176 m | 1.219 m | |

- **The torso changes most:** no bust, a broader chest and shoulders, longer arms, another crotch. The legs change
  least. A drape sinks into the V between the trapezius ridges below the collar and the hollow before the armpit.
- **The base body has no genitals** (they are a separate mesh), so tight shorts need a modelled pouch (the skill's
  `references/close-fitting.md` §3).
- **Its loops bend the knee further:** HUM_M's run up to 120°, ELF_M's sprint 128° (HUM_F: run 95–101°, sprint 117°).
  HUM_M is moved by the `HUM_M_Rig` and `ELF_M_Rig` sets, as HUM_F is by its pair (`MOTION_SETS` in
  `tools/anim_poses.py`).
- **Its shoulder skin sits half on the shoulder twist bone** and comes through behind the armpit of a long-sleeved
  garment that leaves `Shoulders` (30) drawn. Mask it, as Larian's clothing does.
- **Who reaches a fitted HUM_M:** Body Type 2 humans by name; elf and drow, half-elf and tiefling men through
  `DefaultParent` Human Male. Githyanki men have Human Male as their default parent, but the camp race maps give them
  their own vanilla visual, so they keep the vanilla look. Body Type 4, dwarf, halfling and gnome men have their own
  visuals and no parent.
- **In-game photos:** Echo Astarion on the camp spot, at Karlach's orbit (the `bg3-ingame-photos` skill).

## 2. Model

Fit the garment on the reference body from `reference/game/bodies/`. Then check:

- **Offset from the body:** 4–7 mm, with at least 2 mm between layered garments.
  The Neon leggings sit at 4 mm and the leotard at 6 mm.
- **Fabric bridges hollows.** Tight fabric spans the cleavage, the seat cleft,
  the underbust and the hollow between bust and armpit. It does not sink into
  them. Do not project every vertex to its nearest body point: that is what
  folded the Neon meshes.
- **No inward-facing or self-intersecting faces.** The Neon leotard had 94 faces
  pointing into the body and 217 that crossed other cloth faces. The leggings had
  21 and 63. They show up in game as dark crumples, slits and flicker.
- **No gaps and no floating parts.** Hems must meet the footwear. Collars, laces
  and trims must sit on the surface they belong to. The Neon sneakers show bare
  ankle between hem and shoe, and their collar ring and laces float in the air.
- **Believable silhouettes.** Footwear needs a toe box, a heel and a sole of real
  thickness. The Neon sneaker is a pointed loft with a slab sole.
- **Deforming joints.** Keep edges at about 1 cm or shorter, and check shoulders,
  elbows, hips and knees with the armature posed.
- **Turned edges and trims under a hem** (learned on Dorothy's shorts):
  - Offset a turned-in facing along the garment's own surface normal, not the
    body's. At an inner-thigh hem the nearest skin is the underside of the crotch,
    and its normal pushes the facing into the gusset.
  - Split the facing's quads along the same diagonal as the shell quads above
    them. Where neighbouring hem vertices are pulled in by different amounts, the
    quads twist by about 2 mm, and opposite diagonals bulge into each other.
  - Columns spaced evenly around the pelvis end up 2 cm apart at the outer thigh,
    and the flat faces between them sag 1.5 mm toward the skin. Give the hem some
    extra offset (6.5 mm on Dorothy) so the facing, the lace and the garter
    straps still fit under it.
  - Place a trim's hidden top off the shell, not off the skin. Off the skin it
    pokes out where the buttock bulges above the hem.
  - Shorts need an inseam. With the inner hem level with the crotch seam, the
    inner leg has no length and its turned edge folds across the gusset. Dorothy's
    shorts use about 2 cm.
- **Cups need tacks** (learned on Dorothy's corset). A taut membrane bridges from
  the bust apex straight down to the ribs. Hold the centre front (busk) a fixed
  distance off the sternum and an underbust seam row into the fold.
  - Limit the seam's distance along its own ray. Measured to the nearest skin, it
    counts the breast's underside and hangs 2 cm in front of the fold.
  - Put the seam about 6 mm below the fold, on the ribs. At the fold itself, the
    clearance from the overhanging breast pushes it back out.
- **Open garments over the shoulder** (learned on Dorothy's vest):
  - Horizontal rays from the torso axis can't reach the top of the shoulder.
    Above about z 1.40, fan the rays up from a point on the axis instead (like a
    sphere's chart). Then a single grid runs from the hem over the shoulder.
  - The torso axis sits well behind the bust. A front edge at x 0.09 over the
    bust is about 141° round from the back, not 130°. Key 3D points on the body
    where the edge must land rather than guessing angles.
  - Don't Laplacian-smooth a grid inside a concave outline such as an armhole.
    It pulls the columns across the curve and folds the quads. Space each row
    and then each column at equal arc length instead, and skip any pass that
    would fold.
  - Measure clearance from the layer underneath along the vertex's own ray. Use
    the outermost hit on the under-layers plus the gap (4 mm on Dorothy). The
    nearest-point distance misses a corset seen edge-on at the side.
  - On an irregular outline, build the turned-in facing as an inset copy of the
    shell faces along the edge, using the same quad diagonal with the winding
    reversed. Facings built from grid columns or edge perpendiculars cross each
    other at the armhole's lowest point and at the neck–shoulder corner.
  - A piped edge (the v2 vest, 2026-11-18) takes its inward direction at each
    edge vertex from the two boundary edges there: the cloth lies left of each
    edge in its face's winding, seen from outside. Don't take it from the mean of
    the face centres round the vertex. At the bottom of the side opening the
    cloth wraps more than half way round the vertex, and the taller rows above
    put that mean in the opening, which turned the bead into the cloth (63
    crossings).
  - Key the back armhole by x at each height and keep x monotonic up the
    curve. One key 15 mm further out than its neighbours (a side-view angle,
    psi 66 at z 1.40) folded 19 back quads and crossed the armhole's facing.
- **Hardware and straps** (learned on Dorothy's belt):
  - Don't sink buttons, studs or loop ends into the cloth. The export joins every
    part into one mesh, and `check_garment.py` counts sunk parts as
    self-intersecting faces. Stand each rigid part 0.25 mm off the cloth, on a
    base ring cast onto the surface under it. Give the dome its axis from that
    ring's mean normal, not from a single face's normal.
  - A belt is taut. Build each edge ring from the convex hull of the garment at
    that height, so it bridges the spine groove. Keep its width a straight line,
    pushed out wherever the cloth bulges between the edges.
  - Seat the belt about 4.5 mm below the waistband top. A loop needs that room to
    fold over the belt's top edge and still end on the waistband, below its
    rounded top edge.
  - Give straps (belt, loops, buckle prong) separate vertices on each face. The
    normals then split at the corners, and a 14 mm strap reads flat rather than
    as a tube. The split vertices sit at the same positions, so skin weights
    keep them together.
  - Where a belt end overlaps the belt, lay it over the belt and taper it into
    a thin edge. Don't let it rise out of the belt's volume: the faces would
    cross.
- **Corsets** (learned on Dorothy's v2 corset, 2026-11-18,
  `tools/create_dorothy_corset.py`):
  - Key the cups to the nipple (body landmarks above), not to the breast's most
    forward point. With the photo's heights at one scale, the neckline peaked at
    1.387, under the nipple, and it showed in the review. The generator now
    asserts coverage: the cup surface in front of the nipple and the top edge at
    least 8 mm above it (15 mm in v2).
  - Take heights from the photo region by region, anchored on body landmarks.
    The cups and the band below the underbust needed different scales
    (reference-matching.md, step 5).
  - A neckline keyed on one side and mirrored needs a mirrored key past the
    centre back. The monotone spline then has zero slope there; without it the
    two halves met in a 5 mm V at the spine.
  - Lace hanging from a turned hem: don't let its tapered ends get shorter than
    the depth of its first visible ring plus a few millimetres. Shorter than
    that, the rows climb back over the edge ring and fold (`check_garment`
    FAILed 6 folded UV triangles at the ends).
- **Ribbon bows:** lay the ribbon's width along the loop's sides, so the loop
  reads as a flat band. Stack the layers along the strap. With the width across
  the loop instead, it renders as wire. Run the tails out of slits in the knot's
  corners, so the knot covers where they start.
  - A bow lying on a garment (Dorothy's thigh bows, redone 2026-11-18,
    `tools/create_dorothy_stocking_bows.py`): sweep each loop's ribbon round a
    teardrop outline in the surface's tangent plane, and lean its width out of
    that plane by about 50°. From the front it reads as a puffy ring with its
    opening showing, as in the turnaround and the photo. A flattened tube with
    the opening facing up read as two flat wings, half the reference's height.
  - Inside the knot, keep the loop a narrow strip standing straight out. Widen
    and lean it only after it leaves the knot, so it clears the knot's walls and
    the tails starting below it.
  - Lay out parts round a leg by arc length at each point's own height. One
    radius taken at the band made the tails about 20% narrower at the knee,
    where the thigh is 60 mm across toward the bow instead of 76.
  - A bow standing on a shoulder (Dorothy's vest bows, 2026-11-18,
    `tools/create_dorothy_vest.py`): lay the loops out flat as above, then bend
    each one up about the knot's open end, like a bend deformer in the plane
    across the shoulder. Flat loops measured 19 mm tall against the
    turnaround's ~40. Put the bend's pivot at the ribbon's mid-width and keep
    the radius larger than half the width: the band bends edgewise, and points
    further from the pivot than the radius turn inside out (8 crossings). The
    surface rays fan out round the shoulder, so a 90° bend leans the loops
    apart (75 mm front to back). 105° stands them upright: 55 × 36 × 35 mm.
- **Closed boots over a masked foot** (learned on Dorothy's boots,
  `tools/create_dorothy_boots.py`):
  - Rings sampled straight off a solid with a flat cut at the insole line
    crumple where the wall meets the cut. Rays only rarely land on the corner, so
    each ring chamfers it differently. Instead, sample a solid that runs about
    12 mm below the line. Then clip the mesh exactly at the line: give each
    crossing edge one vertex on it, and snap vertices within 0.4 mm onto it. Let
    the sole's top run under the upper's open edge to close the boot.
  - Offset a welt outline with mitred corners. A plain bisector offset falls
    short at the heel and toe and leaves a notch in the welt.
  - Close the sole's and heel's end stations to a point or an edge. An end
    station sliced 0.01 mm inside the outline leaves an open slit down the heel.
  - Shrink the toe's width and height together. If the height shrinks more
    slowly, the tip becomes a blade with a crease down the front.
  - Don't close the toe with a pole. A cap of rays around the toe's axis leaves
    a fan of long triangles on the nose. Fan the ring planes forward about a
    lateral hinge under the toe, as an arc of rings turns the ankle. Stop when a
    ring lies under the insole line, halving the step near the tip. The closing
    fan then falls in the clipped part.
  - Lay facings with three points across them. An 11 mm chord across the vamp
    dips about 0.4 mm into it, more than a 0.25 mm lift.
  - Settle straps that are laid over earlier pieces. Where a strap still cuts
    something, lift those stations a little and retry. Test against every fan
    triangulation of each quad. Mirroring the right boot reverses its faces,
    which splits non-planar quads along the other diagonal. One boot passed and
    the other crossed.
  - The shaft and the pull tab are shaped from the stocking under them. Once the
    boots were finished (textured, 1.0.0.4), that input was frozen on 2026-11-18,
    before the clothes redo: the v1 stocking's triangles below z 0.40 are in
    `projects/dorothy-boots/art/source/stocking-under-boots.json`. Built from that
    file, the generator gives the saved boots with zero vertex movement. Its
    clearance report still reads the live `DOR_Stockings`: 3.08–3.16 mm at the
    collar and pull tab with v1. A new stocking must stay inside v1's surface
    below the collar to keep that.

The skill's `scripts/check_garment.py` counts inward-facing faces near the body
and self-intersecting faces. Model the garment cleanly so both read zero. The
discarded Neon bake smoothed folds and bridged hollows after the fact
(`relax_folds`, `cloth_defects`; in Git at 8aba284). That fixed the symptom,
not the model.

### Folds where the body bends (Dorothy fold pass, 2026-11-19)

Dorothy 1.0.0.5 fitted cleanly and the user called it "far too smooth". The
creases where the body bends were missing. The method is in the skill's
`references/folds.md`, with `scripts/foldlib.py`. These are the facts it rests on:

- **Where cloth bunches.** Posing the skinned HUM_F body through a weighted pose
  set (both sides) and measuring each triangle's compression shows where the
  folds go:
  - the front hip crease, fanning toward the crotch
  - under the seat
  - behind the knee
  - round the armholes, most at the back
  - the corset, about 0. It is boned and doesn't bend.

  The body's field agrees with the field measured on the skinned garment: the
  correlation is 0.95 on the shorts, 0.97 on the stockings and 0.90 on the vest.
- **How deep vanilla goes.** `HUM_F_ARM_ChainShirt_A_Pants`' NM has a mean tilt
  of about 15°, with deep folds at the crotch and knees. Dorothy's denim had 3°.
- **What went in the mesh** (1.0.0.6):
  - shorts folds 30 mm apart and 5 mm ridge to valley, at the hip crease and
    under the seat, with rings refined under them
  - vest armhole folds, 30 mm apart and 3 mm deep, held off the skin and the
    layers under them
  - the shorts' frill and the corset lace gathered in flutes, in and out of
    their mean surface. The amplitude comes from the gather: about
    `P/π · √(r − 1)`, so 4.4 mm and 3.1 mm.
  - the stocking welt pulled up 10 mm at the garter clip, as in the photo, and
    cinched 1 mm under the ribbon. The garter follows the measured peak.

  The shorts went from 8,168 to 12,904 triangles, and the clothes from 54,388
  to 59,124.
- **What went in the NM.** Creases traced from the same field:
  - shorts 12 mm apart, 2.2 mm deep
  - stocking knit 7 mm apart, 1.4 mm deep
  - vest 12 mm apart, 2.2 mm deep

  The tilt over the fold zones is 14.5°, 13.5° and 14.4°. The garter clip also
  pulls ridges into the knit below it, and stretches the welt's net holes
  toward itself.
- **Left out on purpose.** Waistband buckling and boot-collar bunching. The
  field shows no compression there.
- **Cost in poses.** See "The fold pass" under "Skinning layered clothes".

**The shorts again (v4, 2026-11-19, for 1.0.0.7).** In game 1.0.0.6's shorts
still looked odd: the 12 mm creases and modelled folds read as contour lines
banked at the hip crease, with untouched cloth above. The user pointed to
Skirbie's Dolphin Shorts as the model (`docs/third-party-mod-study.md`, "Soft
cloth folds"). So:
- **The mesh** is the 1.0.0.5 shell again (`MESH_FOLDS = False` in
  `tools/create_dorothy_shorts.py`): 8,168 triangles, vertex for vertex, and the
  1.0.0.5 skin smoothing (10 iterations, groin |x| 0.06). The pose check matches
  1.0.0.5's in every pose.
- **The NM** has three layers:
  - compression folds 48 mm apart (the Dolphin front's wavelength), soft, 7 mm
    ridge to valley at full compression, varied per fold, fading over 15% of
    each fold's length, 0.3× on the back;
  - drag folds fanning from the crotch over the whole front, 48 mm apart and
    5.5 mm deep (`texlib.fan_folds`);
  - wrinkles over the whole shorts, ±0.7 mm.
- **Measured** with `nm_bands.py` against the Dolphin's NM. Front fold tilt
  8.6° mean, 15.2° p90, 51% over 8°, heights −2.3 to +2.6 mm (Dolphin 8.3°,
  15.9°, 44%, −2.4 to +2.1). Back 2.9° and −0.8 to +0.9 mm (Dolphin 3.2°,
  −0.65 to +0.76).
- **A trap on the way.** The first passes drew thin Y-shaped lines across the
  cloth. The height stepped wherever the nearest fold curve changed and the
  neighbouring folds' depths differed. The final field takes the two nearest
  curves, a valley depth smoothed in 3D, and depth averaged along each curve.
  `texlib.height_steps` now counts steps in the texture report. The vest's and
  stockings' v3 creases had 788 and 148 stepped texels, from the same cause and
  from curves closer than a spacing. For 1.0.0.7 they're drawn from two curves
  too, keeping their sharp valleys, spacing and depth. The 1.0.0.7 maps have one
  stray texel in each fold region (shorts, stockings, vest), and the vest's is a
  seam's.
- **In game** (1.0.0.7, 2026-11-19) the user found the shorts "far more natural
  than before". The method is in the skill's `references/folds.md` (the recipe at
  the top) and `reference-matching.md` §8 (studying a model mod).

## 3. UV unwrap

- **Every face needs real UV area.** No face may share a single texel. The
  original Neon generator gave all binding piping, the waistband, the shoe collars
  and the laces one UV point each, and squeezed the leotard straps and gusset into
  2-texel slivers.
- **No overlaps.** The Neon leotard's side strips sampled a squashed copy of the
  whole back panel. Baked detail cannot work on overlapping UVs.
- **Even texel density.** At 2048×2048, aim for at least 1,300 texels per metre.
  The Neon pass reached about 1,690 on the leotard and 1,320 on the leggings.
- **Place seams by hand where possible**, at real garment seams such as side
  seams and inseams. Smart UV Project fills only about 25% of the leotard's
  texture, because the piping broke into hundreds of small islands. Thin tubes
  such as piping and laces unwrap best as straight strips.
- Island orientation is free for detail without a direction (leather grain,
  noise) baked from 3D. Weave and knit scans are sampled in real-world mm along
  the UVs, so their grain follows the island: keep the garment's vertical running
  up the map on every island (`uvlib.orient_islands`, then pack without rotation),
  as for hand-painting.

### Dorothy boots UVs (stage 5, 2026-11-18)

[`tools/uv_dorothy_boots.py`](../tools/uv_dorothy_boots.py) lays out the five boot
pieces on one shared 4096 map. Rerun it after the create or skin scripts. Review
images are in `projects/dorothy-boots/review/` (`uv-layout-stage5.png`,
`uv-checker-stage5.png`).

- **The right boot shares the left boot's UVs.** This is how vanilla footwear is
  done. Mirrored vertices of HUM_F `Leather_C` to `F` and Camp Deva share 70–97% of
  their UVs; Phantom shares 87–100% and Tifa 63%. Only `Leather_A` and `B` don't.
  The cost: a baked scuff shows on both boots. `check_garment` therefore reports
  about 100% overlap for the joined pair. The real gate is the left boot alone,
  which has zero overlap.
- **Seams follow real seams:**
  - the upper's back seam, vamp seams and collar fold
  - tongue seams hidden under the facings: median gap 1.5–1.9 mm, max 4.9 mm. With
    vamp seams alone, the quarters made a five-armed star that packed badly.
  - on the sole: footbed, band and underside; the stripe/outsole boundary; band cuts
    at the heel back and the toe tip
  - facings at their sharp edges
  - smart project for eyelets and laces
- **Relative density per part**, my choices: visible leather, band and facings 1.0;
  lining and underside 0.5; metal and laces 0.6; hidden facing undersides 0.25;
  footbed 0.2. That gives 8,612 texels/m on visible leather at 4096 (4,306 at
  2048, against the 1,300 floor). Per-face spread p5–p95 is 0.97–1.03 on the upper,
  and 0.87–1.10 on the laces.
- **Packing:** concave islands with free rotation and a 12 px margin (my choice).
  The result fills 57% of the map.
- **Gate:** zero overlap, zero-area faces and flips on the left boot, tested on the
  exporter's triangles (see `failure-modes.md`). `render_dorothy_review.py
  --checker=64` draws a 64-square checker on the pieces, for spotting stretch and
  seams on the model.
- **Check the right boot too.** It copies the left's UVs face by face. Where the two
  boots' faces differ (one face of the upper, at the insole cut), the first version
  extrapolated a single left face's UVs to corners outside it. That sent one quad
  diagonally across the atlas, and the left-only gate missed it. Each corner now
  takes the UV of the nearest point on the left faces around the match, within its
  UV island. The report's `flipped_right` must be 0 as well.

### Dorothy clothes UVs (stage 5, 2026-11-18)

[`tools/uv_dorothy_outfit.py`](../tools/uv_dorothy_outfit.py) lays out the fifteen
v2 clothes pieces on one 4096 map and writes `DOR_UVGroup`. Rerun it after any
create or skin script. Review images are in `projects/dorothy-outfit/review/`
(`outfit-v2-stage5-uv-layout.png`, `outfit-v2-stage5-checker-*.png`,
`uv-report.json`, `uv-gate-check.json`).

- **Result.** 0 overlaps, flips and zero-area faces; 58% fill. Texels/m: corset
  front 5,721; denim, lace, ribbons and belt 4,577; stockings 3,204; metal 2,746;
  hidden 1,373 (relative 1.25 / 1.0 / 0.7 / 0.6 / 0.3, the approved plan's).
  Per-face spread p5–p95 is 0.96–1.04 in every group.
- **Mirrored halves share UVs; one-off parts get their own.** Each piece is the
  left half, its mirror, then a unique tail (the shorts' placket, belt tip, centre
  back loop, cup cords, vest tab); the buckle and buttons are all unique. The
  corset, vest and shorts are welded at x = 0, so the shared UVs meet there as a
  mirror seam: a centre line in the checker, and in the texture.
- **Construction lines are not seams.** The shorts' pelvis tube and leg annulus
  meet in a ring above the crotch: a region boundary in the create script, but
  no seam on real shorts. Seamed there, it showed as a stepped break 1.5 cm above
  the cuff. Joined, and cut at the side seam and a short inseam, each half is a
  front and a back panel, as in denim.
- **A seam on a quad grid follows one column.** A shortest path along the hip's
  widest line crossed columns in steps near the hem. The side seam now walks one
  grid column through the widest point, up to the waistband fold and down to the
  hem (0 jogs).
- **Closed parts and tubes.** `uvlib.disc_cuts` opens every part that isn't a
  disc along a cost (the stocking's back line, the inseam, under a bow's knot, the
  low edge of the vest). A closed tube such as the corset's cup cords is cut
  between its two farthest points; smart projection broke them into slivers
  (corset: 105 islands down to 21).
- **Folds, not stretch.** `uvlib.folded_islands` re-unwraps an island only when
  it folds (a face against the island's winding, or a self-overlap). The old
  stretch test flagged a bow tail's gathered start, and the re-projection broke the
  tail into slivers. The tail's start still reads up to 3.1× in the report: tiny
  faces inside the knot.
- **Hidden by coverage.** Corset faces with the vest within 30 mm outward are
  hidden (754 faces at 0.3), less one ring along the vest's edge, so the corset
  keeps full detail where it peeks out.
- **Upright islands** cost little: fill 61% → 58%, denim 4,690 → 4,577 texels/m.
- **Overlap counting.** A texel centre lying exactly on an edge two faces share was
  counted as an overlap, and an unrotated pack hit that from run to run (0 or 1
  cell on the belt). `overlap_raster` now ignores centres within 0.001 px of an
  edge. The pack itself also varies slightly between runs (fill 57.7–58.4%), so
  the gate is re-run on the saved file.
- **The side-winding check counts the one-off parts.** `check_garment`'s "UV
  winding by side" warns about 2,032 triangles: exactly the unique parts' triangles
  at x < 0 (166 buckle, 780 buttons, 1,086 in the tails). Since stage 7 the export
  refuses only folds within a UV island (`check_garment._uv_winding`, which doesn't
  join islands across the mirror plane); the side test is a refusal only for items
  whose every part is a mirrored pair (`SIDED`: the boots).

### Dorothy boots textures (stage 6, 2026-11-18)

[`tools/texture_dorothy_boots.py`](../tools/texture_dorothy_boots.py) writes the
boots' BM, NM, PM and MSK at 4096, plus the dye defaults in `art/material.json` and
`review/texture-report.json`. It never saves the workbench.
- **Bake and compose.** The bake maps every texel to a left-boot triangle and its
  barycentrics, finds labelled seams, and computes Cycles AO at 2048. It takes about
  30 s, and is cached in `reference/game/workbench/build-dorothy-tex/`. Composing
  takes about 20 s. Detail is computed from 3D position, never painted in UV space,
  so it runs across islands and onto the mirrored right boot.
- **Sources.** Leather grain and roughness come from Poly Haven `leather_red_03`
  (CC0), scuffs from ambientCG `Leather014`, tread rubber from `Rubber004`. They are
  kept in `reference/cc0/` (ignored).
- **Construction** comes from the mesh: stitch rows along the labelled seams, creases
  at the ball of the foot, wear on toe and heel, rope ribs and a welt stitch along
  the sole's station × profile grid, and a three-strand braid along each lace.
- **Dye from shading.** BM is greyscale, and its mean on each region sets that
  region's dye default. The default is `linear(target) / (mean BM × BC1 cone
  weight)`, so the default dye reproduces the target colour.
- **The exporter keeps these UVs** (`TEXTURED` in `export_dorothy.py`). Blender splits
  n-gons in 3D, so a mirrored n-gon can split differently from its twin and flip a UV
  triangle. The export splits n-gons along diagonals chosen in UV space instead, and
  refuses any exported triangle wound against its boot.
- **Review:** `render_dorothy_review.py --textured=<build dir> --pm=<PM.png>`
  renders the preview albedo (the shader's dye mix) and the OpenGL normal in Cycles.
  Section views are dropped, because Cycles renders a near-clip section black.

### Dorothy clothes textures (stage 6, 2026-11-18)

[`tools/texture_dorothy_outfit.py`](../tools/texture_dorothy_outfit.py) writes the
clothes' BM, NM, PM and MSK at 4096 on the stage-5 UVs, the five dye defaults in
`art/material.json` and `review/texture-report.json`. The bake (Cycles AO at 2048,
128 samples) takes about 60 s and is cached in
`reference/game/workbench/build-dorothy-outfit-tex/`; composing takes about 20 s.
Review: `review/outfit-v2-stage6-textured.png` and `outfit-v2-stage6-vs-reference.png`.
- **Sources.** Poly Haven `denim_fabric_04`, `crepe_satin` and `cotton_jersey`, plus
  the boots' `leather_red_03` for the belt (all CC0, recorded with their physical
  sizes in `art/source/cc0-materials.md`). Lace, embroidery, stitching, the stocking
  net and the garter ribs are drawn per texel in mm.
- **Lines are labelled by what they are.** Each piece's lines are measured over the
  whole mesh and labelled: a boundary between region tags a and b (`10a + b`), the
  mirror line, a same-region UV seam, a sharp edge (dihedral over 30°), or a free
  edge (`100 + region`, split into top and bottom by which side the face lies). A
  "field" measures, for chosen regions, the distance to the nearest of a chosen set
  of lines and the arc length along it. Stitch rows, binding, boning channels,
  scallops and the busk embroidery all follow real lines, across UV seams and onto
  the mirrored half.
- **Patterns are drawn in line charts.** Lace, the welt motifs and the embroidery are
  signed-distance shapes (stems, leaves, flowers, knots, eyelets) in (arc length,
  distance) coordinates. On a closed line the repeat is fitted to the length
  (`L / round(L / P)`), so the pattern meets itself without a jump. A chain's
  direction is set by its geometry (|x| of its ends), so both halves run the same way.
- **Cut-outs.** BM alpha carries the lace eyelets and scallops and the welt net
  (`CHAR_BASE_AlphaTest_2S`): 2.8% of the map below 128, plus a 160 px clear block.
- **AO with the mirrored halves as occluders.** The bake keeps the left half and the
  unique parts, and adds the mirrored faces as a separate object that is visible to
  rays but isn't baked. Baking both halves into shared UVs would print one-sided
  shadows (the belt tip's) onto both.
- **What counts as seen for the dye solve.** Texels with AO 0.3 or less are left out
  with the hidden group. The belt is a closed tube, and its back against the shorts
  (AO about 0.05) had pulled the mean down until the leather default clipped at 1.17.
- **One dye for two tones.** Accent_Color is solved on the ribbons; the embroidery
  uses the same channel with a darker tone (0.52 against 0.86), so it reads as a
  darker blue thread without a channel of its own.
- **Result.** 0 undyed texels, no region clipped, BM saturation 0. NM tilt in
  degrees: denim 3.1, satin 1.8, embroidery 8.6, ribbons 1.2, lace 4.2, knit 4.0,
  belt 3.1, metal 0.5. Embroidery mean sRGB (0.25, 0.34, 0.41) against the target
  (0.25, 0.32, 0.43).
- **Review renders need absolute paths.** Blender resolves a relative image path
  against the drive root in background mode ("Cannot read
  reference\game\...\preview_albedo.png"). The preview material reads alpha as
  channel-packed and cuts at 0.5, which approximates the game's cut-off.
- **Export (stage 7).** The clothes keep these UVs (`TEXTURED`): 54,388 triangles;
  the GLB has 35,738 vertices with 16-bit indices. 0 folded triangles and no FAIL in
  the export scene. The WARNs are expected: shared UVs on the mirrored halves (97%
  overlap), the 2,032 one-off triangles wound against their side, edge length, and
  2,633 faces facing the body, the same faces the stage-3 piece checks reported
  (2,626 in sum: vest 690, corset 643, belt 397, bows 426). `DOR_GarterHardware`
  had been missing from the export's piece list since the redo; it is now included.

## 4. Texture maps

These conventions were checked against vanilla `HUM_F_ARM_ChainShirt_A_Pants`
maps from `Textures.pak`, and against tangent frames read back from vanilla and
garment GR2s.

| Map | Channels | Notes |
| --- | --- | --- |
| BM | RGB base colour. The game's DDS is sRGB; our PNG's values are taken as linear (windows-workflow, "Paint textures") | Dyed areas need a neutral, light base: dye supplies the colour. Bake ambient occlusion into it. Vanilla cloth has mean luminance about 0.65 with a spread of about 0.2; the original Neon BM was a flat 0.88. |
| NM (`bg3-ag`) | R = 0, G = Y, B = Z, A = X | Green is DirectX-style: **invert Blender's green**. Blue holds the normal's Z (about 1.0 on flat cloth). The original Neon maps wrote 0 there. |
| PM | R metalness, G roughness, B white | Vanilla blue averages 0.99; its purpose is unverified, so keep it at 1.0. |
| MSK | Dye region per texel | One colour per dye parameter, read from the game's shader (see [Dye masks](#dye-masks) below). Every texel needs one: black renders black. |

Use 2048×2048 for body pieces. Dyed garments still need texture detail; only the
colour comes from the dye.

### Dye masks

Read on 2026-11-18 from the compiled deferred pixel shader of
`CHAR_BASE_AlphaTest_2S` (`Materials.pak`, `..._ST_DEF_DX11.bshd`). The DXBC was
disassembled with the system `D3DCompiler_47.dll`. The parameters' constant-buffer
offsets come from `CHAR_BASE_AlphaTest_2S.lsf`.

The shader samples MSK and, for each of 12 reference colours, takes a cone weight
`max(0, 1 − 4·|msk − ref| / √3)`. That is 1 at the reference and 0 beyond 0.433
away. The base colour is multiplied by the weighted sum of the dye parameters:

| MSK colour | Parameter | MSK colour | Parameter | MSK colour | Parameter |
| --- | --- | --- | --- | --- | --- |
| (1, 0.5, 0) | `Cloth_Primary` | (0.5, 0, 1) | `Leather_Primary` | (0, 1, 0.5) | `Metal_Primary` |
| (1, 0, 0) | `Cloth_Secondary` | (0, 0, 1) | `Leather_Secondary` | (0, 1, 0) | `Metal_Secondary` |
| (1, 0.5, 0.5) | `Cloth_Tertiary` | (0.5, 0.5, 1) | `Leather_Tertiary` | (0.5, 1, 0.5) | `Metal_Tertiary` |
| (1, 0, 0.5) | `Accent_Color` | (0, 0.5, 1) | `Custom_1` | (0.5, 1, 0) | `Custom_2` |

- It matches the one channel seen in game, Neon's (1, 0, 0) as `Cloth_Secondary`. It
  also matches the vanilla masks checked: the HUM_F shirt's main cloth is
  (1, 0.5, 0), and Astarion's uses six of the colours.
- **Black (or any colour 0.433 away from all twelve) renders black.** The weights are
  not normalised. That is why the studied mods leave no texel undyed.
- **Region borders darken.** A bilinear or mip blend of two colours from different
  rows falls between cones and goes dark. Put borders on seams, edges or island
  gutters. Fill the gutters with the island's own colour, and keep at most two mask
  colours in any 4×4 block (BC1 stores two endpoints per block).
- **BC1 rounds 0.5** to 16/31 in red and blue, which costs about 4% of the weight.
  Vanilla shares this.
- Only the dye *defaults* (`colors` in `material.json`) and these mask colours are
  set by the builder. Actual dye swaps on leather and metal channels are still
  untested in game.

**4096 is available.** Read from vanilla DDS headers on 2026-11-18:
- `Textures.pak` holds 116 character textures of 11 MB or more. Five were checked, and
  all are 4096×4096 with 13 mips:
  - `HUM_F_NKD_Body_A_NM` (DXT5)
  - `HUM_F_CLT_Shirt_A_MSKcloth` (DXT1)
  - `HUM_M_CLT_Mizora_Footwear_A_Twitch_MSK` (DXT1)
  - `HUM_M_ARM_Astarion_Body_MSK` (BC7)
  - `TIF_NKD_Horns_UNI_C_BM` (DXT1)
- The builder takes the size from the texture, so a 4096 set needs no code change.
- The cost is comparable to Phantom's boots. One 4096 set, at the builder's formats
  (BM and NM BC3, PM and MSK BC1), is about 67 MB with mips. Phantom's five 2048
  sets are about 70 MB.
- None of the eight studied mods uses 4096, and no 4096 texture from this repo has
  been seen in game yet.

### See-through materials (fur, fringe, feathers)

These facts come from vanilla Shared `Materials.pak` shader definitions and the
`HUM_F_ARM_Desire_Feathers` material and textures. Most vanilla fur uses streamed
virtual textures, which this pipeline does not produce. These shaders take the same
ordinary texture slots as `CHAR_BASE`:

| Shader | Cut-out | Rasterizer state | Extras | Vanilla example |
| --- | --- | --- | --- | --- |
| `CHAR_BASE` | no | 1 | — | Neon items |
| `CHAR_BASE_AlphaTest` | yes | 1 | — | Desire Dress, Druidic Circlet leaves |
| `CHAR_BASE_AlphaTest_2S` | yes | **0** | — | none in the extracted banks; ships with all 15 compiled passes |
| `CHAR_BASE_AlphaTest_2S_Dither` | yes | 0 | dithered edges, vertex-colour mask, world-position offset, `DitherOffset` | Desire Feathers |

- **Cut-out** is the definition flag `IsDiscardingPixels`. **Rasterizer state** is
  `RasterizerStateID`. The 2S ("two-sided") variants differ from `AlphaTest` only
  in this state, which presumably means no back-face culling. That is unconfirmed.
- **Transparency comes from the base colour's alpha.** Vanilla names these maps
  `_BMA` and stores them as BC3 (DXT5). The builder already writes BM as BC3 sRGB,
  so a PNG with alpha carries through.
- **No shader exposes a cut-off value.** The threshold is fixed inside the
  compiled shader and has not been measured; test it in game with a gradient strip.
- **Vanilla painted soft alpha:** 39% of the feather texels are fully clear, 3%
  fully solid and 58% graded.
- **Fill colour under clear areas** with the neighbouring fibre colour, never
  black. Otherwise mipmaps blend black into the edges and give the fur a dark
  outline. Vanilla feathers average about 0.2 under clear texels, close to their
  visible colour.
- **One item, one material.** Opaque hide and fur cards can share a single
  alpha-tested material, with the hide fully solid in alpha. Vanilla also uses
  separate meshes with separate materials in one visual (the Desire Dress), if
  that is ever needed.

### What makes fabric read in game

In rough order of impact:

1. **Ambient occlusion** in creases, under trims, between the legs and where
   layers meet.
2. **Surface structure large enough to survive mipmaps.** Features should span at
   least 6–8 texels. A 4.8 mm rib at about 1,700 texels per metre gives about
   8 texels per rib. The original 7-pixel ribs vanished at normal camera distance.
3. **Construction:** seams with stitch rows, hems (a twin needle on leggings),
   binding stitches, toe caps, eyelets, sole tread.
4. **Tension and compression folds** where the body bends: behind the knees,
   above footwear, from hip to crotch. On tight knit (the Neon leggings) keep
   them low, 0.7 mm or less in height. Woven cloth and looser fits fold deeper
   and wider. Dorothy 1.0.0.6's 12 mm creases, 2.2 mm deep, matched the vanilla
   pants' ~15° tilt in their band and still looked like contour lines in game.
   The v4 shorts take soft folds 48 mm apart, drag folds from the crotch and
   wrinkles everywhere, measured against a mod the user chose (§2, "Folds where
   the body bends"). Skin-tight cloth over a torso is nearly flat: the Aerobics
   leotard's 2.6 mm wrinkles read as lumps in game, and ±0.25 mm passed. Either way, keep them irregular and broken up, and follow
   the body's compression rather than placing rings. Evenly spaced rings look
   like an accordion.
5. **Roughness by material:** about 0.73 for rib knit, 0.62 for stretch jersey,
   0.55 for leather, 0.86 for rubber, and 0.32 for metal (with metalness 1).
   Spandex at 0.44 looked wet. The Aerobics leotard's cloth at 0.45 was too
   shiny in game, and 0.65 looked right (1.0.0.5).

### A vanilla garment's virtual textures

To measure a vanilla garment as a model (2026-11-22, Shadowheart's camp clothes):
- A VT material's `GTexFileName` hash names its tile set
  (`Albedo_Normal_Physical_<first hex>.gts`) and its page file
  (`Albedo_Normal_Physical_<first hex>_<hash>.gtp`), both in VirtualTextures.pak.
  Extract those two.
- Layers 0–2 come out as BM, the `bg3-ag` NM, and PM (R metal, G roughness). The
  extraction is in the `bg3-character-render` skill.
- The dye mask is an ordinary DDS in Textures.pak.
- The body's hide codes read correctly through Blender's mesh API, by corner
  (loop) index and within ±2.5: three of the codes come back 1 off, as 109, 151
  and 184 for the glTF's 110, 150 and 185 (checked 2026-11-24 against the
  extracted HUM_F glTF: the same triangle counts per code). Indexed by vertex,
  or matched exactly, most faces go missing. `skinlib.hidden_by_code` does it.

## 5. Review in Blender before building

- Preview the maps through a material that decodes BG3's conventions. The
  `preview_material` function in `tools/render_dorothy_review.py` flips green and
  shows the dye mix.
- Render front, back and three-quarter views, plus close-ups of the torso, the
  back of the knees and the footwear. Check for:
  - dark crumples or jagged marks: folded geometry under the occlusion bake
  - slits at the gusset or cleft: cloth sinking into a hollow
  - torn sides: a bridging constraint grabbing side-facing cloth
  - shimmering patterns: detail finer than the texel density allows
- Re-run the defect counts. Re-check skinning after any geometry change:
  inverse-bind matrices must still match the vanilla body and every vertex must be
  fully weighted.

### Skin weights and export (Primal Furs lessons)

- **Weight garments from the body directly beneath them.** Don't weight them
  from a band higher up. The first Primal Furs skirt was weighted to the spine at
  waistband height. When the pelvis moved against the spine, as in BG3's idle
  stance, the seat came through the back panel. It cut through at 355 to 1,048
  vertices in tilt, twist and contrapposto tests.
- **Smooth weights across hanging panels.** Smoothing the body-derived weights
  across the skirt removed that clipping, and the front and back points no longer
  split between the legs.
- **Test pelvis-against-torso poses,** not just leg swings. In this skeleton,
  rotating `Root_M` moves everything, so counter-rotate `Spine1_M` and both
  `Hip_*` bones to isolate the pelvis.
- **Export from a scene containing only the garment and its skeleton.**
  - Blender's glTF exporter skips hidden objects, so a hidden skeleton gives a
    GLB with no skin, and Divine fails with a null reference.
  - Other meshes in the scene bound to the same skeleton but not parented to it
    stop the exporter writing `JOINTS_0`/`WEIGHTS_0`, and Divine then reports
    "Node has skin defined, but mesh has no joints data".
- **Gores and briefs lie on the skin.** Bridge only the specific groove a garment
  spans (cleavage, seat cleft, the centre groove of a gusset), within a narrow
  window. Bridging whole rows spans the thighs and lifts fabric 15 mm or more off
  the body.

### Skinning closed boots (Dorothy lessons)

Learned on Dorothy's boots on 2026-11-15 (`tools/skin_dorothy_boots.py`), in Blender
pose tests only; not yet seen in game.

- **HUM_F lower-leg weights.** Measured on the reference body:
  - The skin is Knee only from its 0.13 m ring up.
  - The seam ring where the feet region ends (z 0.096–0.099) is Knee 0.5 at the
    front to 0.8 at the back; the rest is Ankle.
  - Toes blends in from y 0.04 to 0.10: share 0.13 at 0.04–0.06, 0.46 at 0.06–0.08,
    0.90 at 0.08–0.10.
  - Bone heads: `Ankle_L` (0.099, −0.056, 0.073), `Toes_L` (0.099, 0.065, 0.014).
  - Vanilla `HUM_F_ARM_Footwear_Leather_A` follows the same layout. Most of its
    vertices have one or two influences.
- **Weight a boot in two zones.**
  - Where bare leg or stocking shows inside the shaft, copy the body's weights at
    the nearest visible skin point. Then leg, stocking and boot move together.
  - Below that line, give the foot Ankle, with Toes across the ball.
  - Plain nearest-face transfer is wrong for the foot. The boot's heel is raised
    above the masked foot, so the nearest face is often the wrong part of the foot.
- **Give upper and sole one weight function by position,** so the welt seam moves
  as one. The heel block then comes out Ankle-only, and so rigid, without
  special-casing.
- **Make the Toes blend as wide as the body's** (about 6 cm, centred about 5 mm
  ahead of the `Toes` head). A ±2 cm blend made the vamp fold onto itself at a 35°
  toe bend. Centred on the bone, it pushed the vamp through the bottom tips of the
  lacing facings at 30°.
- **Start the Knee/Ankle blend lower at the heel than at the front.** With the
  blend at 0.075–0.097 all round, pointing the foot 30° folded the back of the
  shaft into a ledge over the heel counter. Starting it at 0.055 behind the ankle
  turns the ledge into a soft crease.
- **Small parts on a bending surface follow it, not one bone.**
  - With eyelets bound rigidly (one weight set per eyelet), they cut into the
    facings at a 20° ankle bend: 133 triangle pairs.
  - Copying the upper's weights at the nearest point keeps them on the facing.
    The same applies to facings and laces.
  - Fitting does better than copying (2026-11-17). For each vertex, pick the
    weights over the same bones that best keep it at its place on the bent upper
    in the ankle and toe bends. Copied weights left the upper 1.8 mm through the
    facings at a 25° ankle bend. The fit removed that.
- **Weights can't follow a surface between its vertices.** Linear blend skinning
  moves a point between an upper's vertices off the bent surface when their weights
  differ.
  - At the lacing's lower end, one 11 mm quad ran from Toes 0.04 to 0.24. The bent
    vamp came up 1.8 mm through the facing tip, which lies 0.25 mm above it, at a
    35° toe bend. No choice of the facing's weights fixes this, because weights only
    slide a point along the bone's rotation.
  - Put an edge loop where an attached part ends, so the steep part of a weight ramp
    lies off it. Dorothy's upper places one foot ring across the vamp 1.5 mm ahead
    of the facings' tip (`LACE_RING_AHEAD`).
  - Evenly spaced rings move whenever the shape changes. Dorothy's moved when the
    shaft's spine shifted 2 mm, which put the ramp under the facing tip after
    stage 4 had passed.
- **Test with the hidden regions removed.**
  - Delete the body faces wholly in the feet code, and keep the body and the
    stocking skinned.
  - The remaining leg is an open tube. Count surface crossings with it: a signed
    offset calls sole points below the open end "inside". The same goes for a
    garment's open end: next to a rolled edge, the nearest face is the fold or the
    turned-in lip. Split crossings by which rows they hit.
  - Add ankle up 20–25°, ankle down 30°, toe bends up to 40°, toe-off and ankle
    rolls to check_garment's eight poses.
- **End legwear inside the shaft; don't hide it.** The skin under the boot is flat
  on the ground, and a garment's `Pants` code didn't hide a stocking foot in game
  with a non-VertCut shader (validation.md, Dorothy mask test). With a stocking foot
  under a raised heel, the open arch shows it.
  - Dorothy's stockings are footless and end in a cuff at z 0.088, inside the shaft
    and below the shins' lowest vertex, as Phantom of Ruins does. The boots mask
    only `feet`, and the block heel keeps its open arch.
  - Without boots, the cuff must cover the edge of the hidden shins in every pose.
    Measure it along the shin, comparing the fold and the edge at the same angle
    around the leg. Comparing whole rings mixes the front with the back.
  - Enclosing the foot also works. Dorothy tried a wedge sole and a fill under the
    block heel. Start any toe spring past the tip of whatever is worn under the
    boot.
- **Mesh chords cross where curves don't.** Two parts built a fraction of a
  millimetre apart from the same curve, or a ring fitted to body vertices, can
  cross between their vertices.
  - The upper's bottom edge is meshed in straight segments, one 19 mm long that sags
    0.33 mm under the insole line. The sole's top had to follow the edge as meshed,
    checked at the edge's own vertices. A minimum taken over each station's span
    lowered it 4.4 mm on the slope.
  - The stocking's cuff ring cut a corner of the heel between two of its 24 columns.
    The body has one long edge there, from z 0.067 to 0.096. The poke-through pass
    tests body vertices only and saw nothing. Ray-cast the body's section at each
    ring's height and push out any chord nearer than the margin
    (`cuff_chords` in `create_dorothy_stockings.py`).
- **Known residue.**
  - Toe bends sink the upper's bottom edge up to 2.1 mm into the welt, where the
    seam hides it (24 triangle pairs at 35°, stage 4: 48 at 2.3 mm).
  - At a 25° ankle bend, two lace strands cross at one criss-cross, as in stage 4.
    The cause is the shin's steep Knee/Ankle gradient there, which the shaft must
    copy to stay with the leg. One facing triangle pair and the eyelets also touch
    the facings by 0.14 mm.
  - Clothes alone, at ankle bends of 20° or more, the foot crosses the cuff's
    rolled underside and turned-in lip. That is where the skin comes out under the
    cuff anyway.
- **A platform boot shifts every height** (the photo-matched boot, 2026-11-17, 40,801
  triangles, 6.6 cm heel platform). Blender pose tests only, not yet seen in game.
  - Start the heel's Knee/Ankle blend above the platform's insole line (0.072, 6 mm
    above the heel seam at 0.066), so the welt seam stays Ankle-only like the sole.
    End it high at the back (0.13): squeezed to 2.5 cm, the ramp creased the back of
    the shaft under the heel strap. The front keeps 0.075–0.097.
  - A tall toe box needs a wider ball blend: ±3.5 cm, 5 mm ahead of the `Toes`
    head. At ±3 cm the vamp folded onto itself at a 40° toe bend.
- **Space rings under a strap that crosses a crease.** The heel strap crossed the
  upper at a 30° point (114–139 triangle pairs) while the rings behind the ankle
  were 16.5 mm apart. Rings every 10 mm there (`RING_STEP_ARC_OUT`) brought it to 23
  pairs with the plain weight fit. A rigid heel counter let the leg cross the
  shaft's back (48–118 pairs), and per-station weights on the strap made it worse
  (309 pairs).
- **Smooth fitted lace weights in space.** The per-vertex fit gives neighbouring
  lace vertices different weights, and the criss-cross folded through itself at a
  25° ankle bend (290 pairs). A Gaussian average within 2σ, σ 6 mm, removed it.
  Smoothing the facings the same way, at 4 or 6 mm, added crossings: they lie on
  the upper and must keep its weights.
- **Limit the inside test to 1 cm.** The photo boot's footbed lies 3 cm below the
  visible leg's open end, and a nearest-face test with no limit called those sole
  points inside the leg.
- **Residue on the photo boot** (17 poses, `projects/dorothy-boots/review/boot-pose-check.json`):
  nothing inside or crossing the visible leg or the stocking. The upper and facings
  cross by triangle pairs at the instep crease in ankle-up 20–25° (20 and 34
  pairs), at the heel strap in ankle-down 30°, toe-off and kneel (23, 10, 12), and
  2 pairs in each ankle roll. The depth measure stops near 3 mm, so it can't rank
  these thin slabs; renders show the strap riding over the back's soft roll.

### Skinning layered clothes (Dorothy lessons)

Learned on Dorothy's clothes on 2026-11-15 (`tools/skin_dorothy_outfit.py`): 14
pieces (stockings, shorts, corset, vest, and lace, bows, belt and hardware on top).
These come from Blender pose tests only and have not been seen in game.

- **Limit which skin each piece may read.**
  - Each leg piece reads only its own leg.
  - Nothing below the neck reads the arms or hands.
  - The vest and corset may read the shoulder skin under the armholes, but not
    the forearms.
  - Without these limits, the nearest skin point can be a hand or the other
    thigh.
- **Pieces sitting on another piece copy that piece's weights.** This covers
  lace, bows, the belt and its loops, the buckle, buttons and studs. Copy at the
  nearest point, interpolated over the triangle. They then keep their 0.25–1.5 mm
  gaps while it bends.
- **Frills and garters blend with distance.** Within 2 mm of the shorts they take
  the shorts' weights. From 12 mm out they take the thigh's, with a smoothstep
  between.
- **Check thin layers against both diagonals of every quad.** The GR2 exporter
  triangulates through `loop_triangles`, and mirroring flips quad diagonals.
  - Hardware placed with a BVH built from polygons sat 0.1 mm inside the
    vest and shorts on the other diagonal, so they crossed at rest.
  - `tools/create_dorothy_hardware.py` now places and checks against every fan
    of every face (`any_tris`).
- **Keep the body's own weights on fitted shorts.** Laplacian smoothing pays off
  on hanging panels (Primal Furs), not on fitted ones. Applied to all of the
  shorts or only to the front hip creases, it removed some of their own folds in
  sit but let more skin through, and the seat lagged in walk.
- **Smooth stockings only over the masked knee** (z 0.40–0.56). Smoothing up to
  0.66 let the visible thigh skin through the stocking tops.
- **Much of the pose residue is in the vanilla body itself.** Its triangles cross
  each other in the same places:
  - **Behind the knee.** 14 body self-crossings in walk and 28 in stride. `Knee_L`
    pivots at z 0.563, where the body's Knee/Hip blend runs from 0.85/0.15 at
    0.561 to 0.15/0.85 at 0.582. Skin and stocking both fold about 170° in a
    35° bend; the stocking shows it as a crease line.
  - **At the front hip crease.** 64 body self-crossings in sit, 40 in crouch,
    29 in kneel. The shorts cross the body there by up to 4.6 mm in sit, and the
    frill and garters cross the shorts.
  - **Arm against chest.** At 90° forward, the upper-arm skin crosses the torso
    (32 crossings; the gap is 2.6 mm at 75°). The vest stands 4–7 mm off the
    chest, so it meets the arm by 4.8 mm at its front armhole. The arm skin
    involved is 5 cm or more from the vest edge at rest, so blending in arm
    weights near the armhole changed nothing.
  - **Knee in deep bends.** In crouch and kneel, the calf goes into the back of
    the thigh, and the stocking with it.
- **Clean:** rest, arms raised and forward to 75°, arms up to 100° (except two stud
  triangles by 1.8 mm), arms back and down, pelvis tilt, twist and contrapposto,
  spine bend forward, back, side and twist, leg out to the side and back.

#### The v2 redo (2026-11-18)

The rebuilt clothes have 15 pieces and 54.4k triangles, against v1's 16.1k. The skinning is on
`skinlib`. The user approved it on 2026-11-18 after pose tests only; nothing has been seen in game.
The scripts are `tools/skin_dorothy_outfit.py`, `tools/check_dorothy_outfit_poses.py` and
`tools/render_dorothy_poses.py`. The results are in `projects/dorothy-outfit/review/outfit-stage4-check.json`.

- **Compare depths, not counts, across rebuilds.** Crossing counts grow with triangle density. Against
  v1 the hip-crease depths fell: sit 6.4 → 3.7 mm, kneel 13.1 → 6.8 mm. Their counts rose.
- **Smooth a fitted shell where it bridges a crease, and nowhere else.** The v2 shorts span the
  hollow under the buttock, the crotch and the groin. With the body's narrow pelvis-to-thigh blend
  they folded on themselves: 22–58 crossings in walk, stride and leg-back, and 13 at the groin in
  stride. Laplacian smoothing confined to those spans (10 passes at 0.5) cleared all of them. The
  outer front hip crease keeps the body's own weights, as v1 found.
- **Smooth a stocking only where the body hides it, with one exception at the back.** Smoothing above
  the masked knee all round sank the inner knee 4 mm into the visible thigh in stride. Going up to
  z 0.62 at the back only cleared the folds behind the knee in walk and leg-back.
- **Trims copy their own shell.** Facings, the placket and the vest binding take the shell's weights
  at the nearest shell point, rather than reading the skin. Read off the skin, they slid against the
  shell at the back hem in walk (up to 121 crossings).
- **A standing bow moves as one.** A rigid knot and loops (the vest's weights under the knot's
  centre) stopped the knot bending round the shoulder and closing on the tails in arms-up (12–44
  crossings, now 0).
  - Tails at reference length (165/150 mm) work when weighted to what they lie on. They take the
    vest, then the upper arm, smoothed along the tail (σ 6 mm). They are blended in from the knot's
    weights over 4–30 mm. In six arm poses they crossed nothing.
- **Frills follow the shorts more closely in v2: 1 mm, out to 8 mm.** That's down from 2–12 mm. With
  the smoothed seat, a wider blend let the lace trail the thigh into the leg in stride.
- **Sub-millimetre layers cross on facet differences, not on weights.** The placket's edge wall
  stands 0.25 mm off the front panel. It crosses in pelvis-tilt, leg-side and bend-forward while the
  placket's top stays at least 0.41 mm up. It is hidden; smoothing the fly didn't help, and made a
  button cross by 1.8 mm.
- **Stockings changed, boots unaffected.** With the v2 stocking skinned, the boots' 18-pose check
  matched its v1-stocking result exactly (`boot-pose-check-v2-stocking.json`).

#### The fold pass (2026-11-19)

The folds added rows and depth, so the skin was re-run and every pose compared with 1.0.0.5
(`projects/dorothy-outfit/review/outfit-v3-folds-stage4-check.json`).

- **Refined rows need more smoothing passes.** The rows refined under the folds took the seat's
  10 smoothing passes over less cloth, and stride crossed the shell 51 times under the seat. 20 passes
  cleared it. Widening the groin zone from |x| 0.06 to 0.10 cleared 5 more crossings, where the
  hip-crease folds meet in stride.
- **Folds deepen the body's own residue.** Walk, stride, the arm poses, twists and bends stay clean.
  Sit, crouch and kneel got worse at the front hip crease. In sit, self-crossings went from 260 to 442
  and the deepest point inside from 3.7 to 4.6 mm. In sit and crouch the garter straps come within
  0.4 mm of the body more often: 29 points became 65. The clip now rides 9.9 mm higher, on the pulled
  welt. The fly placket crosses 5 times in leg-back and leg-side. The user accepted these.

### Game animations for pose tests (Derethee Body Type 3, 2026-11-20)

The pose check's synthetic gait bends the knee less than the game's own loops
(measured with `python tools/anim_poses.py <dae> <BODY>`; the plan's §17):

| Pose or animation (Models.pak) | Knee bend, max |
| --- | --- |
| check's walk / stride | 35° / 60° |
| `HUM_FS_Rig_DFLT_LOCO_Walk_F_Peace_01` | 66° |
| `HUM_FS_Rig_DFLT_LOCO_Run_F_Peace_01` (SharedDev) | 95° |
| `HUM_F_Rig_DFLT_LOCO_Walk_F_Peace_01` | 66° |
| `HUM_F_Rig_DFLT_LOCO_Run_F_Peace_01` (Shared) | 101° |
| `HUM_F_Rig_DFLT_LOCO_Sprint_F_Combat_01` | 135° |
| `HUM_FS_Rig_DFLT_LOCO_Sprint_F_Combat_01` | 117° |
| `GNO_F_Rig_DFLT_LOCO_Walk_F_Peace_01`, `_Run_F_Peace_01`, `_Sprint_F_Combat_01` | 73°, 142°, 142° |
| `HFL_F_Rig_DFLT_LOCO_Walk_F_Peace_01`, `_Run_F_Peace_01`, `_Sprint_F_Combat_01` | 90°, 138°, 145° |
| `DWR_F_Rig_DFLT_LOCO_Walk_F_Peace_01`, `_Run_F_Peace_01`, `_Sprint_F_Combat_01` | 89°, 101°, 132° |
| `HRC_F_Rig_DFLT_LOCO_Walk_F_Peace_01`, `_Run_F_Peace_01`, `_Sprint_F_Combat_01` | 73°, 102°, 135° |

Body Type 1's loops are in Models.pak under `Public/Shared/Assets/Characters/_Anims/Humans/_Female/HUM_F_Rig/`
(2026-11-23): ankle up to 19° (run) and pointed to 40° (sprint), toes up to 32° and down to 8°. In the sprint's
deepest frames (130–135°) the back of the vanilla thigh passes 39–45 mm through its own calf, which crosses
anything worn on the calf near the knee. That is the body's residue; name it, don't tune the garment to it
(`.claude/skills/bg3-outfit-blender/references/skinning.md`, "Test in poses").

Each body has its own loops and idles under the same names (`<BODY>_Rig_DFLT_LOCO_…`,
`<BODY>_Rig_DFLT_IDLE_Still_Peace_01`; the gnome's neutral idle is
`GNO_F_Rig_DFLT_IDLE_Neutral_Peace_01_Loop`). Measure a new body's before its plan: the gnome's and
halfling's ankle and thigh swing are in "Gnome and halfling females" (§1).

- Extracts go in `reference/game/anims/`. Divine's `convert-model -i gr2 -o dae`
  writes only the bone tracks: row-major local matrices relative to the parent, with
  no skeleton. Take the hierarchy and bind pose from the body's reference glTF.
- Companions have their own idles under SharedDev, such as
  `HEL_F_Rig_Shadowheart_DFLT_IDLE_Still_Peace_01` and
  `TIF_FS_Rig_Karlach_DFLT_IDLE_Still_Peace_01` (`docs/companion-promotional-renders.md`).

Races that wear one body mesh don't all share its loops. On Body Type 1 elves have their own locomotion (81
`ELF_F_Rig_*_LOCO_*` files, `ELF_F_Rig_DFLT_LOCO_Run_F_Peace_01` among them); half-elves have none and move with
`HUM_F_Rig`'s, as humans do (`reference/game/Models.listing.txt`). Posed on the HUM_F body, the rear-left buttock and
upper thigh go 24 mm back of rest in the human run against 10 in the elf's, and 41 against 1 in the walk; the elf's
sprint has 29 on the left, the human's none [measured, `tools/anim_poses.py`]. In the run the thigh extends 22° (human)
against 18° (elf). Test cloth on an elf and on a human or half-elf
(`.claude/skills/bg3-outfit-blender/references/cloth.md` §11).

Walk, run and sprint don't fold the hip far. Of the 1,175 `HUM_F_Rig_DFLT_*` animations (934 convert to DAE;
extracted to `reference/game/anims-bulk/`), sorted by hip bend, these fold it most: `STAT_Sneak_Combat_01_Loop`,
`LOCO_Sneak_F_Combat_01_End`, `CMBT_Skill_JumpFlight_01_Cast`, `CUST_InspectingCorpse_01` and
`CUST_SittingGround_01`. `tools/cloth_cover.py` poses 17 of them.

## 6. Build, deploy and test

- `python outfit.py build <slug>` writes resource banks to
  `Public/<Module>/Content/[PAK]_<Module>/`. BG3 ignores loose `Content/*.lsf`
  files: items load with names and stats, but are invisible when worn.
- Bump the version before each test deployment, so the Mod Manager shows which
  build is loaded. Bump it before building new work: the build writes `dist/`'s pak
  under the manifest's version, so building first leaves a pak named like the
  release but holding untested content.
- Close BG3, then run `python outfit.py deploy <slug>`.
- In game, check on every supported body:
  - visible when worn
  - fit and clipping while walking, running, sitting and in combat
  - hiding of the body underneath (mask slots)
  - each dye channel
  - close-up detail in a dialogue camera

## Tooling status

The general pipeline (2026-11-18) is a set of libraries in the bg3-outfit-blender
skill, `.claude/skills/bg3-outfit-blender/scripts/`, each with a stage guide in
its `references/`. The per-outfit `tools/create_*`, `skin_*`, `uv_*` and
`texture_*` scripts import them:

| Stage | Library | Guide |
| --- | --- | --- |
| 3 Model | `meshlib.py` | `modelling.md` |
| 4 Skin | `skinlib.py` (with `pose_crossings`) | `skinning.md` |
| 5 UV | `uvlib.py` | `uv-layout.md` |
| 6 Texture | `texlib.py` | `texturing.md` |

They came out of the Dorothy boots. Their skin, UV and texture scripts gave the
same weights, UVs and maps after the move (the maps byte for byte). `meshlib`
was checked against the boots' and hardware generators' own helpers: same output,
or within 0.1 µm of float32 rounding. These libraries address the gaps listed
below for the Neon pipeline: parts tagged by face attributes, seams placed by
path, and no garment constants in shared code.

### The Neon bake (older)

`tools/texture_neon_campwear.py` was an experimental, Neon-specific bake
pipeline. It was discarded with the outfit on 2026-11-22 and is in Git at
8aba284. Its steps were:

1. body BVH
2. fold and self-intersection checks
3. hollow bridging
4. non-overlapping unwrap
5. Cycles bakes of position, normal, part, hem distance and AO
6. numpy detail written out in BG3 map conventions
7. margin dilation
8. preview material and review renders

Its gaps, which the skill libraries above were built to avoid:

- **Part classification** reads the Neon generator's original UV layout. A new
  outfit should tag parts with a face attribute or material when it is modelled.
- **Garment constants:** the detail functions hard-code Neon positions, such as
  sneaker coordinates and seam heights.
- **Hand-placed UVs:** Smart UV Project wastes texture space. It should be
  replaced by the hand-placed seams described in step 3.
