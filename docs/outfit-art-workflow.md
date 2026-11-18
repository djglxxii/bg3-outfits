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

The other seven values cover the shoulders, arms, hands and neckline bands. The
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

### Body landmarks (HUM_F)

Measured on the rest-pose reference body on 2026-11-15, while fitting Dorothy's
shorts. Metres, z above the soles, +x the body's left, +y its front:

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
| Bust apex | (±0.065, 0.159, 1.37) |
| Underbust fold | z 1.32 under the apex, curving up to 1.335 at the breast's inner and outer edges |
| Cleavage | 3.6 cm deep at the apex height (sternum y 0.123) |
| Armpit | z 1.405; below 1.40 the A-pose arm is at least 3 cm from the torso side |
| `Chest_M`, `Neck_M`, `Shoulder_L` | z 1.286, 1.561; (0.152, −0.033, 1.476) |

Fit to these rather than to a reference image. The Dorothy turnaround's
proportions differ from HUM_F's. To replicate an image closely, take its
proportions and the body's sizes. The method, from Dorothy's boots, is in
`.claude/skills/bg3-outfit-blender/references/reference-matching.md`: a camera
solved from matching landmarks, then renders from that camera compared with the
photo.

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
- **Ribbon bows:** lay the ribbon's width along the loop's sides, so the loop
  reads as a flat band. Stack the layers along the strap. With the width across
  the loop instead, it renders as wire. Run the tails out of slits in the knot's
  corners, so the knot covers where they start.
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

## 4. Texture maps

These conventions were checked against vanilla `HUM_F_ARM_ChainShirt_A_Pants`
maps from `Textures.pak`, and against tangent frames read back from vanilla and
garment GR2s.

| Map | Channels | Notes |
| --- | --- | --- |
| BM | RGB base colour (sRGB) | Dyed areas need a neutral, light base: dye supplies the colour. Bake ambient occlusion into it. Vanilla cloth has mean luminance about 0.65 with a spread of about 0.2; the original Neon BM was a flat 0.88. |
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
