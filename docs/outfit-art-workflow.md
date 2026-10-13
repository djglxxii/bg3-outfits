# Outfit art workflow

This is the checklist for authoring a new outfit's meshes and textures. It
complements [the Windows workflow](windows-workflow.md), which covers tools,
projects, building and deployment. Every rule here comes from a problem found in
the [Neon campwear](../projects/neon-campwear/README.md) game test, recorded in
[the validation log](validation.md#neon-campwear-appearance-pass-2026-10-11-paused).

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

`relax_folds` and `cloth_defects` in
[texture_neon_campwear.py](../tools/texture_neon_campwear.py) count and smooth
out folds and bridge hollows. It is better to model the garment cleanly and use
them only as a check: both garments should report zero.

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
- Island orientation is free when detail is baked from 3D. When hand-painting,
  keep the fabric grain running the same way on every island.

## 4. Texture maps

These conventions were checked against vanilla `HUM_F_ARM_ChainShirt_A_Pants`
maps from `Textures.pak`, and against tangent frames read back from vanilla and
garment GR2s.

| Map | Channels | Notes |
| --- | --- | --- |
| BM | RGB base colour (sRGB) | Dyed areas need a neutral, light base: dye supplies the colour. Bake ambient occlusion into it. Vanilla cloth has mean luminance about 0.65 with a spread of about 0.2; the original Neon BM was a flat 0.88. |
| NM (`bg3-ag`) | R = 0, G = Y, B = Z, A = X | Green is DirectX-style: **invert Blender's green**. Blue holds the normal's Z (about 1.0 on flat cloth). The original Neon maps wrote 0 there. |
| PM | R metalness, G roughness, B white | Vanilla blue averages 0.99; its purpose is unverified, so keep it at 1.0. |
| MSK | Dye region per texel | Neon uses (1, 0, 0) for `Cloth_Secondary`, (1, 0.5, 0) for `Cloth_Primary`, (0, 0, 1) for `Leather_Secondary` and black for undyed parts. The pink and teal show in game; the other channels and actual dye swaps are untested. |

Use 2048×2048 for body pieces. Dyed garments still need texture detail; only the
colour comes from the dye.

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
   above footwear, from hip to crotch. Keep them low (0.7 mm or less in height),
   irregular and broken up. Evenly spaced rings look like an accordion.
5. **Roughness by material:** about 0.73 for rib knit, 0.62 for stretch jersey,
   0.55 for leather, 0.86 for rubber, and 0.32 for metal (with metalness 1).
   Spandex at 0.44 looked wet.

## 5. Review in Blender before building

- Preview the maps through a material that decodes BG3's conventions. The
  `preview_material` function in `texture_neon_campwear.py` flips green and
  emulates the dye mask.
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

## 6. Build, deploy and test

- `python outfit.py build <slug>` writes resource banks to
  `Public/<Module>/Content/[PAK]_<Module>/`. BG3 ignores loose `Content/*.lsf`
  files: items load with names and stats, but are invisible when worn.
- Bump the version before each test deployment, so the Mod Manager shows which
  build is loaded.
- Close BG3, then run `python outfit.py deploy <slug>`.
- In game, check on every supported body:
  - visible when worn
  - fit and clipping while walking, running, sitting and in combat
  - hiding of the body underneath (mask slots)
  - each dye channel
  - close-up detail in a dialogue camera

## Tooling status

[`tools/texture_neon_campwear.py`](../tools/texture_neon_campwear.py) is an
experimental, Neon-specific bake pipeline. Each step can be reused:

1. body BVH
2. fold and self-intersection checks
3. hollow bridging
4. non-overlapping unwrap
5. Cycles bakes of position, normal, part, hem distance and AO
6. numpy detail written out in BG3 map conventions
7. margin dilation
8. preview material and review renders

Before it can serve other outfits, these need generalising:

- **Part classification** reads the Neon generator's original UV layout. A new
  outfit should tag parts with a face attribute or material when it is modelled.
- **Garment constants:** the detail functions hard-code Neon positions, such as
  sneaker coordinates and seam heights.
- **Hand-placed UVs:** Smart UV Project wastes texture space. It should be
  replaced by the hand-placed seams described in step 3.
