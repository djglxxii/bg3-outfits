# Stage 6: textures by bake and compose

How this repo makes BM, NM, PM and MSK for a garment: bake per-texel 3D data once, then compose every
map in numpy from the 3D position, real-world sizes and the garment's own construction lines, and
encode them in the game's formats. Nothing is painted in UV space, so detail runs across islands and
onto a mirrored half. The map conventions and the dye decode (read from the game's shader) are in
`docs/outfit-art-workflow.md` §4; what makes cloth read in game is in its "What makes fabric read in
game" section. This file is the method.

Library: `scripts/texlib.py` (`import texlib as tl`). Worked examples:
- `tools/texture_dorothy_boots.py`: leather, rubber, rope, braid and metal on one 4096 atlas, about
  30 s to bake and 20 s to compose.
- `tools/texture_dorothy_outfit.py`: layered clothes (denim, satin, lace, embroidery, knit, leather,
  metal) with cut-outs and unique parts beside mirrored halves, about 60 s to bake and 20 s to
  compose. Its line labels (`piece_lines`), fields (`measure`) and chart drawing (`Canvas`, `scallop`,
  `hex_holes`) live in the script; move them into texlib when a third outfit needs them.

## Before you start

- Stage 5 approved: the UV report in `projects/<slug>/review/uv-report.json` (its per-group
  `texels_per_m` sets real-world sizes) and a group attribute on every face.
- Construction is tagged on the mesh: region tags from stage 3 (bands, roles), labelled seam lines,
  cord stations. Whatever the texture needs to know about the garment should come from the mesh, not
  from guessing in UV space.
- **Sources.** CC0 material scans (Poly Haven, ambientCG) give grain, weave and roughness that read
  as real. Ask the user before downloading: name each file, its source and size. Keep them in
  `reference/cc0/<source>_<name>/` (git-ignored), treat them as untrusted data (load them as images,
  never run anything from them), and record each one's licence and physical tile size (in mm) next to
  the constant that uses it. A missing size is an assumption; say so.
- **Targets.** The colour of each part (from the reference image or the user), the dye channel of
  each part (stage-1 plan), its roughness and metalness. Read colours with `photo_match.py sample
  <image> --at="name:x,y;..."` (median sRGB and linear): a turnaround's palette swatches if it has
  them, checked against lit patches of the part in the photo. Dorothy's cream and denim are the
  sheet's swatches. The targets are yours until the user confirms them.
  - **Check each swatch against the part itself.** Mask the part's pixels in every turnaround view
    (alpha, a hue band, a value range) and take the median. Dorothy's "brown" swatch (0.463, 0.306,
    0.239) was not the belt (0.28, 0.20, 0.18 over 8 views), and a target taken from placeholder
    tiles left the boots twice as bright as the sheet's boots (0.27, 0.165, 0.13). The user found
    both too light in game (1.0.0.15).
  - **Items that share a material share its targets.** The belt (clothes item) and the boots carry
    their own `Leather_Primary` default and roughness. Give them the same target, roughness and
    finish in both texture scripts.
  - **Roughness from the material, not the scan.** A glossy scan's own roughness map
    (leather_red_03, about 0.32) reads as patent leather under the game's lights. Measured PM G:
    vanilla leather 0.885 (torn leather) and 0.93–0.95 (ChainShirt trousers); the studied Char mods'
    cloth about 0.5; Phantom's black boots 0.35. Dorothy's brown leather is satin at 0.60. 0.80
    read as suede or rubber in the preview. Keep the scan's variation, and set its mean.
  - **Preview colour and shine as options.** Both Dorothy texture scripts take `--leather-srgb`,
    `--leather-rough` and `--out=<dir>`. Run them with no options into a scratch folder first: the
    maps must equal the committed ones byte for byte. Then render the options side by side
    (`render_dorothy_review.py --panels=leather`, `compare_sheet.py`). A dye default lives in
    `material.json` alone, and roughness in the PM alone, so BM, NM and MSK stay byte-identical.

## 1. Bake (cached)

```python
meshes = [tl.mesh_arrays(obj, face_attrs={"group": "<PREFIX>_UVGroup", "region": "<PREFIX>_Region"}, mirrored=True)
          for obj in pieces]
bake = tl.bake_texels(meshes, SIZE)       # idx, piece, tri, bary, face, P (world m), N (corner normal)
ao = tl.bake_ao(meshes, 2048, distance=0.03, samples=64)
```

- `mirrored=True` bakes the left half only and checks the left-first face order.
- Interpolate your own per-corner values with the barycentrics, as `bake_texels`' docstring shows.
- **Construction lines become distance fields in 3D.** Collect edges (seam edges with a label, sharp
  edges, outlines), link them with `tl.chains`, sample them with `tl.sample_chains(polys, co, label)`,
  merge labels with `tl.merge_samples`, and `tl.kd_query(samples, P)` gives every texel its distance to
  the nearest line, arc length along it, and its label. Stitch rows and welts then run continuously
  across UV seams.
- **Parts with their own coordinates.** A swept band (station × profile) or a cord (station × side)
  can give each texel coordinates round and along it from its corners; the boots do this for the sole
  and the laces.
- **Label lines by what they are**, over the whole piece: a boundary between region tags a and b
  (`10a + b`), the mirror line, a same-region UV seam, a sharp edge, a free edge (`100 + region`,
  split top and bottom by which side the face lies). A "field" then measures, for chosen regions,
  the distance to the nearest of a chosen set of labels and the arc length along it. Set each chain's
  direction from its geometry (the |x| of its ends), so both halves and every run go the same way.
- **Pieces with unique parts** (a placket, a buckle) are laid as left half, mirror, unique tail:
  pass the split (`mesh_arrays(split=)`); `bake_texels` bakes the left half and the tail.
- AO distance: a few cm for footwear, more for loose clothes. AO at 2048 is enough for a 4096 atlas
  (`tl.sample_ao` resamples it). With mirrored halves, pass `occlude_mirrored=True`: the mirrored
  faces join as an occluder that rays hit but that isn't baked. Baking both halves into shared UVs
  prints a one-sided shadow (a belt tip's) onto both halves.
- Cache everything in `reference/game/workbench/build-<outfit>-tex/bake.npz` and redo it when the
  workbench is newer or on `--rebake`. Compose runs many times; the bake shouldn't.

## 2. Compose, per texel

Build five arrays over the covered texels: height `H` (mm), `tone` (greyscale sRGB BM value),
`rough`, `metal`, and `dye` (the dye parameter name per texel, `tl.CONES` keys). Then, per material:
- **Real-world scale.** Texel coordinates in mm (`col / texels_per_mm`, `row / texels_per_mm` of the
  texel's group) drive `tl.bilinear` over a scan at its physical tile size; position in 3D (mm) drives
  `tl.fbm` for mottling, wear and creases. Never use UV pixels alone: densities differ per group.
- **Normal strength from the scan.** `tl.tile_slope_amplitude(src, tile_mm, tilt_deg)` scales a
  height scan to a chosen mean tilt (leather grain about 2–4°).
- **Construction:** `tl.stitch(dist_mm, arc_mm, offset, pitch, width)` gives thread and needle holes
  for a running stitch at `offset` mm from a seam line; welts, edge burnishing and folds are functions
  of the same distance; creases and wear are placed by 3D position (the ball of the foot, a knee).
- **Patterns in line charts.** Lace, scallops, welt motifs and embroidery are signed-distance shapes
  in (arc length, distance) coordinates of a field, unioned on a canvas. On a closed line fit the
  repeat to its length (`L / round(L / P)`), or the pattern jumps where it meets itself. Check the
  size convention of each shape: Dorothy's flowers came out twice as large when diameters were
  passed as radii.
- **Cut-outs** (alpha-tested shaders): compose an alpha per texel (lace eyelets, scallop edges, a net)
  and pass it to `encode_maps`/`preview_maps` (`alpha=`). Report the clear share per piece.
- **Tone stays greyscale where dye applies.** The dye supplies the colour, so BM carries shading and
  detail only (the studied mods' BMs have saturation ≤ 0.02). Bake AO into the tone at the end
  (`tone * (1 - k * (1 - ao))`).
- Every texel gets a dye region. Black MSK renders black. Two looks on one channel (Dorothy's ribbons
  and darker embroidery on Accent_Color) differ by tone; solve the channel on the larger part.

### Denim that reads as worn

At game distance a cloth's look comes from its construction more than its weave. Dorothy's 1.0.0.13 denim
had strong per-texel grain: 2–3% luminance spread at 0.5–2.5 mm, against 0.8% on the model mod's
(`scripts/bm_bands.py`). It read as felt. Its 0.6 mm thread at a 3 mm pitch didn't show even in close-ups.
1.0.0.14 (`DENIM` in `tools/texture_dorothy_outfit.py`, after the jean shorts in the Sugewa mod;
`docs/third-party-mod-study.md`) has these, all values [mine]:
- **Quieter cloth.** The scan's slub is cut to a third. The weave stays.
- **Topstitching that shows.** The thread is 1.2 mm thick at a 4 mm stitch, +0.15 lighter and 0.22 mm high,
  and doubled 3.6 mm apart on the waistband, fly and bound edges. Keep a separate thread strength for the
  denim (a mask), so the corset's fine stitching stays fine.
- **Seam relief.** A 0.35 mm groove on each seam line, and a 0.45 mm welt 3.5 mm off it over the
  allowances, a little lighter. The panels sink 0.7 mm toward each seam over 14 mm, so they puff between
  them (`tl.smooth3d`-smoothed, sigma 4 mm).
- **Wear.** A roped hem: ridges every 7 mm slanted 35° across the band under the fold, lighter on top.
  Edges pale in patches. The thighs and seat faded, and the fold crests lifted a little (whiskers).
- **One wear scale** multiplies the tone effects: wash, fade, welts, roping and edges. Render previews at
  two levels and let the user pick: they chose 1.8 over 1.0.

**Fade by zone where the nearest line changes kind.** A welt drawn from the distance to a seam steps where
the nearest line becomes a hem fold (on the bisector between them). Smooth the indicator "the nearest line
is a seam" in 3D (`tl.smooth3d`, sigma about 3 mm) to f. Scale seam features by clip(2f − 1) and fold-edge
features by clip(1 − 2f); both reach 0 on the bisector. Check `height_steps_without_stitching` in the
report. Dorothy's shorts had 1 step, the vest none. Thicker threads add steps along their own edges; those
are meant to be steep.

## 3. Encode and solve the dye defaults

```python
tl.check_finite(height=H, tone=tone, roughness=rough)
nrm = tl.height_to_normal(SIZE, bake["idx"], H, bake["P"], texel_m)   # 3D run between texels
colours, stats = tl.solve_dye_colours(tone, dye, seen, TARGETS)     # default dye per region
atlas = tl.Atlas(SIZE, bake["idx"], 24)                             # gutter fill
clear = atlas.clear_block(160)                                      # alpha-tested shaders only
maps = tl.encode_maps(atlas, tone, nrm, rough, metal, dye, clear, "<fallback dye>", 160)
preview = tl.preview_maps(atlas, tone, nrm, dye, colours)
```

- `height_to_normal` uses the 3D distance between neighbouring texels as the run, so island borders
  and density changes don't create false slopes. Report `tl.tilt_degrees(nrm)` per material: 2–4°
  reads as fine leather, 6–8° as rubber or braid, much more looks noisy in game.
- `solve_dye_colours` sets each region's default dye so that tone × dye matches its target colour on
  average over the texels that show (`seen`: leave out insoles, undersides, linings). It uses the
  shader's cone weight after BC1 rounding. A colour that clips at 1 needs a lighter tone there.
  For layered clothes, also leave out texels with AO at or below about 0.3: the back of a closed
  tube against the body or a lace under another layer otherwise pulls the mean down (Dorothy's belt
  default clipped at 1.17 before this).
- `CHAR_BASE_AlphaTest_2S` and other cut-out shaders need some fully clear texels with colour under
  them: `clear_block` finds an empty corner. Opaque shaders don't.
- Write `art/textures/{BM,NM,PM,MSK}.png` with `tl.write_png`, the colours into `art/material.json`'s
  `colors` (keep its `shader`, `normal_encoding` and `mask_slots`), the previews into the cache folder
  and a `review/texture-report.json` (region stats, tilt per material, the clear block, the sources).

Script convention: `tools/texture_<outfit>_<item>.py -- [--rebake]`. It never saves the workbench.

## 4. Review and gate

- Render the textured pieces in Cycles with the preview albedo (the shader's dye mix), the OpenGL
  preview normal and PM's roughness and metalness: front, back, three-quarter and close-ups, Standard
  view transform (AgX washes colours out). Dorothy's `render_dorothy_review.py --textured=<cache>
  --pm=<PM.png>` does this (`--panels=outfit` for clothes; `--textured2/--pm2/--pieces2` adds a
  second item, such as the boots). Drop section views: Cycles renders a near-clip section black.
- Pass **absolute paths** to the review render. In background mode Blender resolves a relative image
  path against the drive root and fails with "Cannot read ...".
- With cut-outs, the preview material reads the albedo's alpha as channel-packed and cuts at 0.5.
  The game's threshold is unmeasured.
- Compare with the reference side by side at the same scale: `scripts/compare_sheet.py <layout.json>`
  puts reference crops beside the matching render panels, row by row
  (`projects/dorothy-outfit/review/outfit-v2-stage6-vs-reference.json`). Check seams across islands,
  the right half (it shares the left's maps), stitch scale against the reference, and no texel without
  a dye. Tell the user what still differs. On Dorothy: studio light made denim and leather look lighter
  than the photo, the embroidery was finer than the sheet's, and the frill was crisp eyelet rather
  than soft ruffled lace.
- A full textured review (12 panels, 64 samples) takes about 6 minutes: run it in the background.
- Gate: the report clean (finite, every region seen and solved without clipping, tilt in range), and
  the user has approved the renders. Then export (stage 7) and build; the game is the real check of
  colour, gloss and dye. Both Dorothy items (4096, one set each, cut-outs on the clothes) were judged
  good in game on HUM_F (1.0.0.4 and 1.0.0.5); single dye channels haven't been checked one by one.

## Pitfalls

- A 0.5 MSK component becomes 16/31 after BC1 compression, a 0.963 weight; `cone_weight` includes it.
- A large map turns small mistakes into big costs: rebake only when geometry or UVs change.
- Scans at their listed physical size can alias at a lower density: box-blur the source first.
- The scans stay in `reference/cc0/`. The composed maps are derived from CC0 sources and ship with
  the mod; name the sources in the project README.
