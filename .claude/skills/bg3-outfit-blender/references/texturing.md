# Stage 6: textures by bake and compose

How this repo makes BM, NM, PM and MSK for a garment: bake per-texel 3D data once, then compose every
map in numpy from the 3D position, real-world sizes and the garment's own construction lines, and
encode them in the game's formats. Nothing is painted in UV space, so detail runs across islands and
onto a mirrored half. The map conventions and the dye decode (read from the game's shader) are in
`docs/outfit-art-workflow.md` §4; what makes cloth read in game is in its "What makes fabric read in
game" section. This file is the method.

Library: `scripts/texlib.py` (`import texlib as tl`). Worked example: `tools/texture_dorothy_boots.py`
(leather, rubber, rope, braid and metal on one 4096 atlas, about 30 s to bake and 20 s to compose).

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
  each part (stage-1 plan), its roughness and metalness.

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
- AO distance: a few cm for footwear, more for loose clothes. AO at 2048 is enough for a 4096 atlas
  (`tl.sample_ao` resamples it).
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
- **Tone stays greyscale where dye applies.** The dye supplies the colour, so BM carries shading and
  detail only (the studied mods' BMs have saturation ≤ 0.02). Bake AO into the tone at the end
  (`tone * (1 - k * (1 - ao))`).
- Every texel gets a dye region. Black MSK renders black.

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
  --pm=<PM.png>` does this. Drop section views: Cycles renders a near-clip section black.
- Compare with the reference side by side at the same scale. Check seams across islands, the right
  half (it shares the left's maps), stitch scale against the reference, and no texel without a dye.
- Gate: the report clean (finite, every region seen and solved without clipping, tilt in range), and
  the user has approved the renders. Then export (stage 7) and build; the game is the real check of
  colour, gloss and dye.

## Pitfalls

- A 0.5 MSK component becomes 16/31 after BC1 compression, a 0.963 weight; `cone_weight` includes it.
- A large map turns small mistakes into big costs: rebake only when geometry or UVs change.
- Scans at their listed physical size can alias at a lower density: box-blur the source first.
- The scans stay in `reference/cc0/`. The composed maps are derived from CC0 sources and ship with
  the mod; name the sources in the project README.
