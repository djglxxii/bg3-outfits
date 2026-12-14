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
- `tools/texture_aerobics_leotard.py`, `texture_aerobics_footwear.py`, `texture_aerobics_sweatbands.py`:
  jersey, rib knit on a rolled tube, leather and rubber, terry round a ring, on 2048 atlases.
- `tools/texture_y2k_jeans.py`, `texture_y2k_tee.py`, `texture_y2k_accessories.py`: washed denim and suede with
  separate AO bakes and burned-in lettering, a drawn jersey with folds read off the reference, metal and glass
  (`accessories.md` §7).
- `tools/texture_sock_hop_dress.py`, `texture_sock_hop_shoes.py`: felt with a print that closes round a circle
  skirt, an appliqué, angora, long-pile fur, crepe satin at twice its size and a lining baked apart; patent
  leather, lace with a relief from several features, and a metal's colour from its highlights.

## Before you start

- Stage 5 approved: the UV report in `projects/<slug>/review/uv-report.json` (its per-group
  `texels_per_m` sets real-world sizes) and a group attribute on every face.
- **A placeholder build can come first.** To judge a new garment's shape in game before its texture is agreed, give
  each material one tone with flat normal and no AO, scans or folds, keeping the dye channels and colours (matte cloth
  at roughness 0.80 [mine]; `tools/texture_kunoichi.py --flat`). The Kunoichi made top was judged this way (1.0.0.3).
  Keep the previous maps aside to go back to.
- Construction is tagged on the mesh: region tags from stage 3 (bands, roles), labelled seam lines,
  cord stations. Whatever the texture needs to know about the garment should come from the mesh, not
  from guessing in UV space.
- **Sources.** CC0 material scans (Poly Haven, ambientCG) give grain, weave and roughness that read
  as real. Ask the user before downloading: name each file, its source and size. Keep them in
  `reference/cc0/<source>_<name>/` (git-ignored), treat them as untrusted data (load them as images,
  never run anything from them), and record each one's licence and physical tile size (in mm) next to
  the constant that uses it. A missing size is an assumption; say so.
  - **Or the user's image model**, when they ask for it: swatches, painted wear, artwork and frayed edges painted from the
    source picture (`painted-textures.md`). The user's pictures are theirs to ship; the rules below are for scans.
  - **CC0 only for anything that ends up in a pak.** Poliigon has close matches, but its licence answers
    "game mods, game maps or game add-ons" with not allowed, baked textures and the free tier included
    (Poliigon Help Center, "Asset Use & Licensing", read 2026-11-22). Its previews are fine to look at.
  - **What CC0 has.** No nylon, lycra or spandex scan on Poly Haven or ambientCG (searched 2026-11-22):
    the leotard uses `cotton_jersey`. Poly Haven's `terry_cloth` (367 mm tile, loops 0.7–1.4 mm) is the
    towel and sweatband material; its AO follows its height (r 0.79), so it can darken the BM between
    the loops.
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
  - **Take a metal's colour from its highlights.** A metal's lit pixels are mostly reflected surroundings, so
    their median renders dark. The Sock Hop buckle's median gold (0.62, 0.54, 0.47) rendered as dark bronze; the
    brightest quarter of its 7,585 pixels (0.80, 0.72, 0.64) [measured] renders as the photo's pale gold (`gold`
    in `tools/texture_sock_hop_shoes.py`). Cloth and leather still take the median.
  - **Items that share a material share its targets.** The belt (clothes item) and the boots carry
    their own `Leather_Primary` default and roughness. Give them the same target, roughness and
    finish in both texture scripts.
  - **Key matching parts of different items to one channel.** A dye colours each item on its own, by
    channel, so parts meant to look alike stay alike under every dye only if they share the channel, the
    default colour and the BM tone. The same colour alone isn't enough: a white belt in
    `Cloth_Secondary` beside white shoes in `Leather_Primary` follows the laces under a dye. Aerobics
    1.0.0.12 pairs leotard with warmers, belt with uppers and buckle with soles, and the leotard script
    reads the soles' default from the footwear's `material.json`. Check across the items: the same MSK
    colour per channel, and equal defaults wherever two share one. In game, undyed and with one dye on
    both: "everything looks great".
  - **To ship a dye the user likes in game, copy its preset's values.** A dye's MaterialPreset and the
    item's default preset (`bg3outfits/material.py`, `default_preset`) hold the same Vector3Parameters.
    Set as the item's default colours, the dye's own values make the undyed item look as it did dyed:
    no re-solve, and the maps stay byte-identical (`DYE_FIXED` in `tools/texture_aerobics_leotard.py`).
    Find it from the display name: the English LOCA handle, the root template with that DisplayName, its
    `ColorPreset` GUID, then that preset's resource under `Content/[PAK]_*`.
  - **Roughness from the material, not the scan.** A glossy scan's own roughness map
    (leather_red_03, about 0.32) reads as patent leather under the game's lights. Measured PM G:
    vanilla leather 0.885 (torn leather) and 0.93–0.95 (ChainShirt trousers); the studied Char mods'
    cloth about 0.5; Phantom's black boots 0.35. Dorothy's brown leather is satin at 0.60. 0.80
    read as suede or rubber in the preview. Keep the scan's variation, and set its mean.
  - **Start shiny cloth near 0.6, and show a gloss row before the first build.** The leotard shipped at
    0.45 from an offline test and was too shiny in game, as Neon's 0.44 had looked wet. Side by side at
    0.45, 0.57, 0.65 and 0.75 the user picked 0.65 ("That looks better", 1.0.0.5). It is a PM-only change
    (`render_aerobics_review.py --panels=gloss`, `--cloth-rough=<v> --out=<dir>`). To test gloss before a
    mesh exists, use a vanilla garment as a stand-in, with its NM low-passed at 5 mm so its own grain
    doesn't hide yours. It still looks more plastic than a finished BM and NM would.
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
- **Crossing lines need `tl.chains(edges, split_junctions=True)`.** Without it a chain walks on through a
  vertex where three or more edges meet: an undrawn waist cut was chained onto the side seam it crosses,
  and a groove would have run round the waist. Check the seam table (lengths, z ranges) after every
  remesh.
- **Smooth a line traced from mesh edges over the zigzag's period.** A UV seam on triangles follows their
  edges, so its corners sit off a smooth line (up to 4 mm on 8 mm edges, a period of about 16 mm). A
  Gaussian of sigma s keeps exp(−2π²s²/λ²) of a wobble of wavelength λ: 3 mm keeps about half, 10 mm
  under 1%. Then press the line back onto the outer cloth (not the facing 1 mm under it), or the groove
  fades where the line cuts inside a curve. At 3 mm the user saw a zigzag seam in game; at 10 mm, "clean"
  (Aerobics 1.0.0.8). Judge it in a grey close-up.
- **A grid-built tube keeps its stitch count.** An unwrap of rolled cloth stretches one way or the other,
  so read the knit's wales from the mesh's column index, interpolated across each face, and its rows from
  arc length down the column. The ribs run straight through every roll, and the UV seam is the knit's
  own (`warmer_corners`, `knit_relief` in `tools/texture_aerobics_footwear.py`). Record the generator's
  vertex layout and spot-check it in the bake.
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
- **Leave one-sided parts out of the shared pieces' AO.** A fly and a tab lie on the left only. Baked with them,
  the shell under them is black, and the right half reuses those texels: a black rectangle beside the fly. Bake
  the shared pieces without the one-sided ones, and the one-sided ones with everything. **Trousers have it in
  motion too:** the other leg's shadow stays on the inner thigh when the legs part. Below the crotch leave the
  other half out, blended over 60 mm (`ONE_SIDED`, `bake_shadow` in `texture_y2k_jeans.py`).
- **Bake faces that share their places apart.** Baked together, two layers on the same places shade each other at
  random: lighter and darker rectangles with straight edges (Cycles' bake tiles). A lining made of the outside's
  faces wound inward is the usual case. Bake the outside without the lining and the lining without the outside
  (set the piece's `laid` faces in its `mesh_arrays` dict for each bake), and take each side's texels from its own
  bake. On the Sock Hop skirt the blocks went, 5 s for both bakes (`bake_extra` in
  `tools/texture_sock_hop_dress.py`).
- **Lines from a panel with loose walls:** pocket, fly and patch panels carry wall quads whose free edges give
  dozens of tiny chains. Take edges from the panel's largest connected part only (`largest_part`). `tl.kd_sided`
  gives a signed distance (positive to the left of the line, seen from outside), so a seam can have its welt and
  rows on one side.
- **Lines from the mesh's own edges are library calls** (moved from the second garment to draw seams that way; the
  Y2K jeans keep their own copy, since they passed in game). `tl.edge_seams(obj)` and `tl.edge_kinds(m, faces,
  seams)` sort edges into UV seams, region borders and free edges, with their two regions sorted; `tl.lines_of(m,
  edges, pick)` gives the chains whose edges pass `pick(kind, r1, r2, midpoint, direction)`; `tl.smooth_line` and
  `tl.line_samples` smooth a chain and sample it (press the smoothed line back onto the surface). Pass a panel's own
  faces to `edge_kinds` to get its outline without its walls.
- **A line that follows no edge is a level set.** `tl.level_chains(m, value, faces)` returns where a per-vertex
  field crosses zero, as polylines ready for `sample_chains`: a toe cap seam is a plane through the toe box, a heel
  counter a circle in side view. Such a seam moves by editing two points, with no remesh and no rebake.
- **Query only near the line.** `tl.kd_near(samples, pts, radius)` is `kd_query` with a voxel test first, so a
  short seam over a large piece costs only the texels near it; `tl.kd_sided_near` does the same for `kd_sided`.
- `tl.sole_grid(m, tris, K, stations, ref_k)` gives a `shoelib.build_sole` sole's station and profile place per
  corner, with each station's arc length (moved from Derethee's boots: the same values at all 19,350 corners).
- **Speed.** Call `tl.cycles_device(scene)` before any Cycles bake or render: a 2048 AO bake went from 26 s to 4
  s on the graphics card with the same values. Run noise through `tl.by_chunks` on all cores (a wash step, 121 s
  to 30; same result). AO depends only on the mesh, so give it its own cache (`--reshadow`) beside the lines'
  (`--rebake`).
- Cache everything in `reference/game/workbench/build-<outfit>-tex/bake.npz` and redo it when the
  workbench is newer or on `--rebake`. Compose runs many times; the bake shouldn't.
- **Saving the workbench for something else makes the cache stale.** A re-bake can shift maps that passed in game.
  When the meshes it bakes didn't change, touch the cache, recompose, and diff the maps against the last build: moving
  the Pop Princess maker's badge changed only the waistband strip (handbook 2026-12-03, "A second item from pieces").

## 2. Compose, per texel

Build five arrays over the covered texels: height `H` (mm), `tone` (greyscale BM value, which the game reads as
linear: §3), `rough`, `metal`, and `dye` (the dye parameter name per texel, `tl.CONES` keys). Then, per
material:
- **Real-world scale.** Texel coordinates in mm (`col / texels_per_mm`, `row / texels_per_mm` of the
  texel's group) drive `tl.bilinear` over a scan at its physical tile size; position in 3D (mm) drives
  `tl.fbm` for mottling, wear and creases. Never use UV pixels alone: densities differ per group.
- **Normal strength from the scan.** `tl.tile_slope_amplitude(src, tile_mm, tilt_deg)` scales a
  height scan to a chosen mean tilt (leather grain about 2–4°).
- **Bring a fine fabric to a model mod's tilt, larger than life.** At game density a fine knit's loops are
  about a texel, and box-filtering leaves 0.19° of weave: in game the leotard read as plastic. Mods scale
  their fabric so it reads (the Dolphin Shorts' knit 5.8°, a camisole's satin weave 26°). The far view barely changes;
  the knit shows from the mid view in. Two ways:
  - **Draw it, every stitch alike** (`tl.v_stitches`). It is the safe way on smooth, plain, pale cloth. The Y2K
    tee: wale 1.6 mm at 5.0° tilt, roughness 0.92 ("keep A++", 1.0.0.11), shown to the user as steps on one
    sheet.
  - **Enlarge a scan,** when its own unevenness belongs to the cloth. Cotton jersey at ×2, ×3 and ×4 (loops 1.4,
    2.1, 2.8 mm) measured 5.5–6.4° on the pink leotard, and the user picked ×3 ("pretty darn good" with the
    footwear, Aerobics 1.0.0.11). **The same scan failed on the white tee at every size:** "a little on the
    rough side" (×2), "leathery" (×1.5), "too rough" (×3). Its yarn's slubs, 1.3–2.6 mm long at real size, stood
    out along a shadow's edge as worm-like pebbles, and enlarging the scan enlarged them. Why one garment took
    it and the other didn't wasn't measured. Dense cloth with a texture of its own (denim, terry, worsted rib)
    doesn't have the problem.
  - **Choose the scale by what survives the texel.** Measure the scan's grain first: the peak of its height
    map's radial power spectrum is its dominant wavelength, and box-filtering it to the item's texel shows how
    much slope is left. Crepe satin's pebble is 0.47 mm and the Sock Hop scarf's texel 0.37 mm: at real size it
    kept 25 % of its slope, at ×1.5 44 %, ×2 70 %, ×3 all [measured]. The user found the scarf "too smooth" in
    game (1.0.0.26); at ×2 and 2.5° [mine], with soft creases along its band (`tl.drape_wrinkles`), they
    approved it (1.0.0.27; `SATIN` in `tools/texture_sock_hop_dress.py`; `docs/validation.md`, "Sock Hop dress:
    the neck scarf"). A ×2 pebble is still under the 6–8 texels that survive the mips
    (`docs/outfit-art-workflow.md`, "What makes fabric read in game"), so it shows from the mid view in. Set the
    gloss apart from the scan: too shiny to the user at 0.55, the scarf ships at roughness 0.85 [mine], "perfect"
    in game (`SCARF`; `docs/validation.md`, test dress K).
  - A scan has a direction. The jersey's wales run along x: turn it a quarter so they run up the garment.
- **A knit needs its large structure in the outline.** The same rib maps read as knit on warmers with
  irregular 8–12 mm rolls and "like rubber" on an even 5 mm band. A rib only in the NM, 0.4 mm deep on
  5 mm wales, likely fades in the coarse mips and leaves the shape's even sheen [my reading]. On a small or
  smooth item, model the ribs or ridges, or choose a matte, lofty material: terry at roughness 0.85 and
  14° tilt on the same band was "better... probably good enough" (1.0.0.15).
- **Pile, fur and fuzz need a direction.** Lumps with no direction read as a cast surface: a scanned curly pile
  at its own size read as plaster in game (Sock Hop 1.0.0.15). Draw long pile as tufts lying along the pile
  (`tl.fur_tufts`): rooted on a staggered lattice, tapering to a point, each lying over the next like shingles,
  leaning together over a smooth field. Straight tufts read as a brush; a 30° lean over 12 mm read as pelt
  [mine]. Ease each tuft's root and sides: starting at full height with steep sides they gave a 41° mean tilt,
  eased and with a 0.04 mm/mm rise 17° [measured]. A fuzzy knit is a looser stitch shaded per stitch under a
  haze of stray fibres (`tl.fibre_haze`; the Sock Hop top: a 2.3 mm stitch shaded 8 %, hairs 1.5–4.5 mm, two
  per 2.5 mm square, all [mine]). Keep a fibre at least half a texel wide, or it breaks into dots. Both passed
  in game ("yes that looks perfect now", 1.0.0.16; `FUR` and `ANGORA` in `tools/texture_sock_hop_dress.py`).
  - Judge pile by its tilt and in game, not by the step count: the collar still counts thousands of height
    steps (`height_steps` in `projects/sock-hop-dress/review/stage6-texture-report.json`), not explained.
  - Pile round a roll needs coordinates along and round it: `meshlib.tube_grid` reads the create script's grid
    back, and `meshlib.roll_frame` gives mm along the ring and round the section (`collar_coords` in
    `tools/texture_sock_hop_dress.py`).
  - Tune a drawn surface on a flat patch first: an 80 × 60 mm patch in numpy answers a change in about a
    second, the whole dress in 110 s [measured].
- **A pattern round a ring closes on its seam.** A 1×1 rib repeats every two wales, so it needs an even
  count, round(circumference ÷ wale ÷ 2) × 2; rows round a cross-section need a whole number.
  `tl.rib_knit(w, r, wale_mm, row_mm, rib_share)` returns a rib's height and stitch shade. A scan's tile
  rarely divides a ring: over the last 20 mm before the seam, fade the sample into the one a whole ring
  round (u − circumference), the same round the cross-section, and divide by √((1−s)² + s²) so the fade
  keeps the scan's contrast (`terry_sample` in `tools/texture_aerobics_sweatbands.py`).
  - **A painted swatch closes without a fade** when the tile holds whole ribs and rows and the ring holds a whole
    number of tiles. Resample the swatch to whole counts (13 ribs, 66 rows), blending near each end toward the
    picture one span further in, which is in phase (`wrap_resample`); a cross-fade shortens the tile and breaks the
    count. Then choose a rib count round the limb that the tile divides (52 = 4 × 13 at a 427 mm calf), and the UV
    seam's column stops mattering. Read the swatch along the piece's own grid (column round, arc length down), not in
    world space, so it follows the folds (`tools/texture_pop_princess_shoes.py`, "knit").
  - **Take the relief from a rounded rib, not the painted section.** A painted rib's groove is about a texel wide and
    steps (6,025 step texels); a cosine rib with a softer groove (sigma 0.09 of the pitch) at the swatch's own phase,
    with the rib's section taken out of the stitch layer, stepped on 205. The painted groove stays in the tone.
  - A draped tube takes its rib from the pattern's own UVs (`marvelous-designer.md` §7).
  - **Rib on a curved band (a stand collar) is painted along the band,** not from world space, where it fans and
    crosses. Across: the angle round the neck's axis times the band's radius. The wales run straight up from the seam,
    inside as well as out (rib is folded double), with a stitched seam where the band is sewn on
    (`tools/texture_hello_owlie.py`).
- **A print on a piece cut once round closes only at a multiple of its symmetry.** Laid flat, a circle skirt
  (or a flared sleeve, a cone hat) is a slice of a ring, and one straight lattice meets itself across the seam
  turned by the slice's angle: the dots there come out cut or doubled. Cutting them at the seam was rejected
  ("make the dots uniform across the entire dress", the user). `tl.closing_dots` stretches the angle round the
  slice's centre by one factor until the slice is a multiple of the lattice's symmetry (90° square, 60° hex), so
  the turn that carries one edge onto the other carries the lattice onto itself. Sock Hop's skirt: 166° to
  180°, 8.5 % closer round than down [measured], which doesn't show. Take the centre from the best turn between
  the edges (Kabsch), not where their lines cross: at 17° apart their few-mm bows put that point 32 px off. In
  game since 1.0.0.11; the dress passed (1.0.0.15).
- **Stand a motif upright in the view it was drawn in.** Placed in the cloth's own frame, up along the cloth,
  the Sock Hop poodle leaned with the flare. Taking up as the cloth's normal crossed with x stands it upright in
  the front view, as the sheet draws it (`Skirt.frame(front_upright=True)` in `tools/texture_sock_hop_dress.py`).
  A cord drawn under an appliqué stops at its outline, so one that crosses the outline seems to go into it.
  Route it round: the leash leaves the collar sideways toward its far end first, and clears the snout by 18 mm
  or more [measured on the drawing].
- **Give bumps a profile that eases out at the rim.** A dome √(1 − q) rises vertically at its edge (196
  stepped texels on a knit); (1 − q)² eases out (0). A random factor per stitch goes with that stitch's
  own legs, not the texel's cell.
- **Fade every raised field before the region that doesn't carry it, and never scale a relief by a face
  tag.** A tag boundary follows the triangles, so a 2.6 mm wrinkle cut to a third at one stepped on 5,321
  texels; a share eased by the distance to the edge's fold line steps nowhere. Tags are fine for material
  (tone, roughness, dye). A field that stops dead can pass the step check and fail once a later layer adds
  slope (a binding's 0.18 mm rise at the rim, 9 texels). Fade over 1.5 mm even when the check passes, and
  debug a step by its neighbours' heights and regions (`--debug-steps`), not by guessing.
- **Patterns from position must be level across x = 0.** Halves share texels, so a field that slopes across
  the middle meets its own mirror in a crease: a drag fan drew a vertical line down the seat in game and
  patterns at the groin, with creases of 7–9° that no mesh or normal had. Feed `tl.mirror_safe(p, band)`
  (|x| eased to zero slope) to wrinkles, fans and gathers. A grey dye shows it where hot pink hides it
  (`--grey=0.5`).
- **One field per soft line, added up.** Fold lines kept in one nearest-line field step where the nearest line
  changes: 530 height steps and a thin curved crease on a shin. Give each soft line its own field with its own
  fade at the reach, and add the reliefs. Fade seams out at their ends too, and smooth a line laid by rays by 6
  mm, because the mesh's facets kink it (68 steps left).
  The same holds for any relief built from several features: give each its own distance, valid everywhere, and
  take the max of their reliefs. A relief from `min` over features, or from a distance valid only inside a band,
  steps where the winner changes. The Sock Hop lace drew 1,522 steps where its mesh holes switched on inside a
  band and at the scallops' cusps (a distance measured straight up to a near-vertical curve); with an arc for
  each scallop and the nearest of three staggered hole rows, 0 [measured] (`tools/texture_sock_hop_shoes.py`,
  `projects/sock-hop-shoes/review/stage6-texture-report.json`).
- **Chase the last steps.** Fifty in one spot were a real fault: a yoke seam that stopped 9 mm short, because
  some faces had changed UV group without their region tag. Print where the steps are (a position range, 25 mm
  cells) and crop the NM there.
- **Three more causes of steps,** each found by counting `height_steps` after each recipe step and printing a
  stepped texel's field values beside its neighbours' [measured, first Mosh Pit top, Blender only]:
  - *A turned edge raised on one face only.* Fold relief added to the outer face and not the facing, which meet
    in one island at the fold: 7,865 steps. Raise both faces as a function of the distance from the fold: 0.
  - *A traced seam that jogs.* A UV cut that follows mesh edges moved 8 mm sideways within 10 mm of height; after
    smoothing over 5 mm the nearest-sample arc length still jumped 4–7 mm between texels 0.26 mm apart, and ridges
    phased by that length stepped 0.3 mm. Draw a seam that should run straight as a straight line. A line's bends
    need a radius above its field's reach.
  - *Past a line's end, the side is noise.* `kd_sided`'s sign flips at random beyond the line's ends, so
    one-sided welts and rows jumped where two seams met a raw cut. Fade one-sided features over ±1 mm of the arc
    length's ends, and decide the side by sign, one side per line, not by height.
- **Finishes in the library:** `tl.crackle(p, cell, seed, warp)` (the distance to the walls of a warped Voronoi
  tiling in 3D; cut by the surface the walls close into polygons, as a dried finish cracks),
  `tl.leather_wear` (scuffs, flecks, two crackle networks), `tl.aged_metal` (grime, pits, gloss; the Mosh Pit
  hardware uses it), `tl.plain_weave` and `tl.herringbone` (drawn, 2 × 2 supersampled), and
  `tl.drape_wrinkles(axis=...)` for folds along a limb.
- **Wear on a dyed part has to be overdone offline.** The dye solve scales a channel's colour to its mean tone, so
  wear that lightens leather darkens its dye, and only the contrast is left. Scripted wear (tone, roughness, a little
  height, nothing that moves the dye solve or the drawn borders) at strengths that showed in close-up renders (scuff
  0.80, cloth 0.35 within 35 mm) was invisible in game ("I can see no difference", Dragon Officer 1.0.0.16). Test it
  deliberately overdone and dial back: scuff 2.2, crack 1.2, cloth 1.1 within 70 mm passed (1.0.0.17, "this is good";
  `tools/texture_dragon_officer.py`, "wear (option A)", `--wear=0` off). Place it by where things rub: a piece's own
  edges, the toe and heel counter, the ankle's crease, free cloth edges, below a belt. A per-item script must guard
  every piece lookup: a clause for one item's piece broke another item's run.
- **A zone across a joint is a band, not a falloff from the joint's point.** A distance falloff from a knuckle's
  point peaked near 0.3 at the surface and zoned no texel; a band across the joint, eased along the finger and
  limited to the back of the hand, zoned 2,965 [measured, first Mosh Pit glove, Blender only].
- **Place a strap's holes from the extent of its frame and keeper along the strap,** not from the nearest
  uncovered texel: that texel was on the keeper's side, and the second hole fell off the island.
- **A strip laid straight at stage 5 gives its texture frame for free:** along is the island's longer UV axis,
  across the other. A ragged edge on a strip that has its own inner face can't go in alpha, because a cut in the
  outer face only shows the inner face's straight edge. Draw the fray, uneven first (regular ends read as a comb),
  or use painted thread cards (`painted-textures.md` §4).
- **Measure a reference's colours before trusting its words:** a plan's "tapes a shade darker" measured #D0C4B9
  against the wrap's #D5C3B6.
- **Construction:** `tl.stitch(dist_mm, arc_mm, offset, pitch, width)` gives thread and needle holes
  for a running stitch at `offset` mm from a seam line; welts, edge burnishing and folds are functions
  of the same distance; creases and wear are placed by 3D position (the ball of the foot, a knee).
- **Patterns in line charts.** Lace, scallops, welt motifs and embroidery are signed-distance shapes
  in (arc length, distance) coordinates of a field, unioned on a canvas. On a closed line fit the
  repeat to its length (`L / round(L / P)`), or the pattern jumps where it meets itself. Check the
  size convention of each shape: Dorothy's flowers came out twice as large when diameters were
  passed as radii.
- **Lettering and badges follow the part's middle line, not the map's axes.** A straight strip round a curved
  hip unwraps bowed (1.5 mm of sag over 57). Bake two numbers per texel that grow along the reading direction
  and upwards (a grid's column and row), and `tl.arc_frame` gives millimetres along and off the middle line,
  with the signs and the mirror-handed workbench settled by the data. `tl.decal` draws the mask crisp, soft and
  wide. The part needs unshared UVs at about 10 texels per mm.
- **The maker's badge goes on every outfit with room for it** (the user, 2026-11-24: waistband patch, belt end,
  boot tongue, hem label). Plan the place at stage 1; the masks, sizes and finish are in
  `shared/badge/README.md`. Offer it, and the user can say no (the tee: "no badge on the tee"). Check the
  reading direction in game.
  - **Don't break a row of hardware for the badge: it goes under it.** With the belt's studs left out over the
    lettering the user said "I would put the studs on top of the badge. That's fine" (Dragon Officer 1.0.0.11).
  - **On a light part, choose a pressed badge's darkening as built.** The game reads the BM as linear (§3), so
    a darkening tuned on black fades on white: letters 0.20 darker drew at 0.90 of a white face and all but
    vanished, where the approved preview had shown 0.79. Darker 0.40 gives 0.79 as built (1 − 0.79^2.2)
    [measured]. Measure the letters-to-face ratio on the `--as-built` preview against the look the user
    approved, not on the BM (Aerobics' belt keeper, 1.0.0.27, passed in game: "That all looks great").
- **Cut-outs** (alpha-tested shaders): compose an alpha per texel (lace eyelets, scallop edges, a net)
  and pass it to `encode_maps`/`preview_maps` (`alpha=`). Report the clear share per piece.
- **Tone stays greyscale where dye applies.** The dye supplies the colour, so BM carries shading and
  detail only (the studied mods' BMs have saturation ≤ 0.02). Bake AO into the tone at the end
  (`tone * (1 - k * (1 - ao))`).
- Every texel gets a dye region. Black MSK renders black. Two looks on one channel (Dorothy's ribbons
  and darker embroidery on Accent_Color) differ by tone; solve the channel on the larger part.
- **Tone can only darken a dye: pale marks on a dark part need a channel of their own.** The game multiplies BM by
  the dye, so under a near-black default no texel is paler than that dye. Pale crackle on soot-black leather came
  out as faint dark grey lines at tone 0.90 on a 0.40 leather. On another channel, solved so a crack's core is the
  reference's colour, it read as drawn; ramp a wear texel's tone up from near black (0.04) where it joins the
  leather, so the switch leaves no edge. The cost: the wear is its own dye. All 108 dyes in the game's bank
  (Shared.pak, `[PAK]_DYE_Colors/_merged.lsf`) set `Leather_Tertiary`; on most it is a dark brown or grey near
  the dye's main leather, on a few it stands out (near white on PurpleRed_01 and the White dyes, peach on
  IceCream_04, red on grey on YellowRed_01) [measured]. The user chose the separate channel with a way back; that
  was a Blender preview of the first Mosh Pit boots and was never judged in game. The rebuilt outfit puts
  threads far paler than their cloth on the cream channel (`painted-textures.md` §4; passed in game, 1.0.0.7).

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

The Y2K jeans (2026-11-24, "absolutely perfect" in game) added:
- **The wash isn't one hue.** A washed denim's red over blue runs from 0.93 in the dark cloth to 1.04 in the
  fade, and a single dye over a grey BM read grey-green beside it. `encode_maps(cast=)` tints the BM by the
  wash, 4.5% here [mine]; keep it within a few percent so any dye still reads as itself.
- **Measure contrast by band.** Scale the render to the reference's pixels and compare the standard deviation of
  difference-of-Gaussian bands per body region. The eye read "flat": the 4–8 mm band was a third too weak on
  hip, knee and seat, while the weave was too sharp.
- **Stitching larger than life:** 1.4 mm wide at a 4.6 mm pitch (real topstitching is about 3 mm) shows at the
  game's camera [mine].

**Fade by zone where the nearest line changes kind.** A welt drawn from the distance to a seam steps where
the nearest line becomes a hem fold (on the bisector between them). Smooth the indicator "the nearest line
is a seam" in 3D (`tl.smooth3d`, sigma about 3 mm) to f. Scale seam features by clip(2f − 1) and fold-edge
features by clip(1 − 2f); both reach 0 on the bisector. Check `height_steps_without_stitching` in the
report. Dorothy's shorts had 1 step, the vest none. Thicker threads add steps along their own edges; those
are meant to be steep.

### Patterns, lines and panels by place

**Place a pattern by where it is on the body, not by UVs.** A table of distance along the skin's horizontal section from
the front midline (rays from the torso axis every 0.5 degrees, rows every 2.5 mm) gives every texel a place (a, z).
Pinstripes are lines of equal a; polka dots are discs round lattice points set on the cloth itself, so they stay round
over the bust and carry on across UV seams (`tools/texture_harlequin.py`; about 40 s at 4096).

**Painted lines and panels** (the Harlequin bodysuit's band, its edging, a line across a panel and the centre seams):
- Draw them all in that one frame, so every line meets the next exactly.
- A line that leaves a shape's corner starts on the edging's middle line, as the edging carried on. Centred on the
  corner's point it sat half its width outside and read as a separate strand (1.0.0.6).
- Draw the depth: a rounded ridge in the normal map (0.45 mm; a band's own thickness 0.30), a soft shadow on the cloth
  beside a line and outside a panel's edges (38% at the line, gone in about 5 mm), a crest 10% lighter [mine].
- Keep the shadow off the line's own colour: a panel's shadow over the first millimetres of a line read as the line
  "not quite connecting" (1.0.0.5).
- Run a line on to where it is hidden. Seams and edge gold that stopped at the top of the thigh "just terminate" from
  behind; they now run under the crotch, the edge's gold painted on from where its built piping ends.
- A trim drawn from tagged faces is as ragged as the mesh: a glove's band came out a sliver. Draw it by place.
- Look at each join in a close-up crop at the game's zoom before the build, not only the whole item.

**Painted hardware found from the mesh.** Painted eyelets go where the lacing cords end on the panel; measure that gap
before searching for them. The Kunoichi cords stopped 3.8 mm off the panel, so a 2.5 mm search found none; at 4.5 mm it
found six at the three planned heights a side (`tools/texture_kunoichi.py`, 2026-12-04).

**Small hardware set into a surface is painted from a line the model saved** (a flush zip, a row of eyelets, a
stitched slit; the user's rule of 2026-12-03: paint small hardware, build what is large and comes off).
- **A flush zip:** the create script saves the zip's centre line to a workbench JSON (rays to the surface at 0.5 mm
  steps, each with its across direction, in the item's frame). The texture script paints the surface's texels by
  their distance across that line: teeth, a dark groove, the leather rounding down into it, a stop at the low end,
  every change eased over 0.45 mm (0 height steps). Only the pull is modelled. A tape 0.35 mm proud, with the slit
  drawn on its maps, still read as laid on to fresh eyes, and cost 1,072 triangles more
  (`ZIP_FILE` in `tools/create_harlequin_boots.py`; `tools/texture_harlequin_boots.py`, "The zip set into its slit").
- **A zip along an open edge is found on the mesh's real edge,** not the nearest point of a line guessed from the
  pattern. On a draped jacket the guessed line left the edge over the bust and the zip vanished there in game ("The
  zip disappears around the bust area and then resume"). Take the shortest path along the boundary edges from the hem
  band's foot to the collar's top, and measure along it in 3D (`tools/texture_hello_owlie.py`).

**Parts of one colour need a tone step to read apart.** The leaves and ribs of a closed fan on the same dark red read as
one striped stick; with the leaves at the satin's red and the ribs a darker stripe taking 30% of each pitch, they did (Kunoichi stage 6).

**A lattice that narrows with a limb.** For diamonds that run round a leg and narrow toward the ankle, build the
lattice in each leg's own cylinder: the angle round the leg's axis (8 diamonds round) and a height v = the integral of
dz / h(z), where h is the diamond's height at that level (10:6 tall to wide x girth / 8). Draw lines where u +- v is a
whole number, by distance (frac / |gradient|), so they keep one width. Mirror the legs and the lattice meets itself at
the centre front and back, and runs across the seams with no UV-space join. Fit the leg's axis as a parabola through
ankle, knee and hip: straight lines between the bones kinked the lattice at the knee (widths 7.1 cm at the thigh,
3.3 at the ankle [measured]).

**A seam or zip down a tube follows one straight axis.** Placed at a fixed angle round each ring's centre it
zigzagged, because the centres wander; a straight axis from a polyfit of the centres fixed it. Measure a strap along
its arc length round the tube: a PCA of its texels gave 704 x 403 mm for a 24.4 mm strap.

**Small bright hardware shows its texels.** Two gold hooks 10 x 3.4 mm at 1.4 texels a mm came out stair-stepped and
read as "stickers". Painted dark and glossy (relief, metal 0.85, lower roughness, no dye) with rounded ends, they read
as hooks: dark hardware shows its shape by its gloss.

**Before changing a mesh for a line, check whether the texture script draws it** (`modelling.md`, "Working on the
game's mesh").

## 3. Encode and solve the dye defaults

```python
tl.check_finite(height=H, tone=tone, roughness=rough)
nrm = tl.height_to_normal(SIZE, bake["idx"], H, bake["P"], texel_m)   # 3D run between texels
colours, stats = tl.solve_dye_colours(tone, dye, seen, TARGETS)     # default dye per region (reads tone as sRGB, below)
atlas = tl.Atlas(SIZE, bake["idx"], 24)                             # gutter fill
clear = atlas.clear_block(160)                                      # alpha-tested shaders only
maps = tl.encode_maps(atlas, tone, nrm, rough, metal, dye, clear, "<fallback dye>", 160)
preview = tl.preview_maps(atlas, tone, nrm, dye, colours, as_built=True)      # as the game draws it
```

- **BM.png's values reach the game as linear, not sRGB** (`docs/windows-workflow.md`, "Paint textures"): PNG 100
  is stored as 167 and drawn as a linear 100/255. A preview that decodes the tone as sRGB (`preview_maps`
  without `as_built=True`) is darker and has more contrast than the game: one reason a look "read flat" or pale
  in game. For new work preview `as_built=True` (the Dorothy and Aerobics scripts take
  `--as-built`), and choose tones as linear ratios (0.155 of the leather for
  burned letters). **Don't change the builder without the user:** every approved outfit was judged as built, and
  a fix would darken them all. Their comparison of both previews with the game is still open.
- `solve_dye_colours` decodes the tone as sRGB, so a default solved with it comes out lighter in game than its
  target [follows from the two lines above]. The Y2K scripts solve from the linear mean instead
  (`colours_linear` in their reports). Derethee's and the Aerobics defaults were approved in game as they are.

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
  them: `clear_block` finds an empty corner. Opaque shaders don't. On a densely packed atlas (69% fill, 8 px
  margins) it can find none, since the gutter fill reaches much further than its 24 steps. Fall back to
  `tl.free_block`, which searches by true distance, so earlier maps don't change.
- `tl.write_png` strips the PNG's metadata after saving and retries the rewrite six times with growing pauses:
  Windows can hold a file Blender has just saved (OSError 22 on a 21 MB NM; a rerun went through).
- Write `art/textures/{BM,NM,PM,MSK}.png` with `tl.write_png`, the colours into `art/material.json`'s
  `colors` (keep its `shader`, `normal_encoding` and `mask_slots`), the previews into the cache folder
  and a `review/texture-report.json` (region stats, tilt per material, the clear block, the sources).

Script convention: `tools/texture_<outfit>_<item>.py -- [--rebake]`. It never saves the workbench.

**A worn accessory that is a garment of its own gets its own dye channel** (a cravat, scarf or sash), with the same
default colour when the design wants them alike [mine, from the user's request for the Harlequin cravat: "I want
players to have the options of having it a different color from the shirt"]. When two bodies' garments share one
item, it has one set of defaults: choose a channel neither body uses for something else, and keep the shared
channels' defaults identical (the builder refuses a channel two bodies give different defaults). All 108 vanilla dyes
set Custom_1, Custom_2 and the Metal channels, so those dye like any other.

## 4. Review and gate

- **Read each drawn feature's texel count in the texture report.** A tee's stitch rows were drawn 15.5 and 18.5 mm from
  the neck edge but picked within 14 mm: 0 texels on every build, unnoticed until the user asked for stitching.
- **After re-texturing an approved item, diff the maps against the last commit** and expect only the patch you meant. A
  rerun without the script's wear options wrote maps with no painted wear (73,000 roughness pixels changed, not one
  patch). Name such options in the script's docstring.
- **Judge cloth at the edge of a shadow, at the game's pixel size.** Soft, even light and the denoiser hid what
  the game showed at once: grain shows where light grazes. Render the piece under one hard light whose shadow
  edge crosses it, at about 0.45 mm a pixel (the user's inventory view on a 4K screen), with no denoiser, and
  turn the layers off one by one until the fault goes. **Do it on the user's own screenshot's view before
  changing anything.** Three rounds went on guesses that this would have settled
  (`projects/y2k/review/stage1-plan.md` §25, §33, §34).
- Render the textured pieces in Cycles with the preview albedo (the shader's dye mix), the OpenGL
  preview normal and PM's roughness and metalness: front, back, three-quarter and close-ups, Standard
  view transform (AgX washes colours out). Dorothy's `render_dorothy_review.py --textured=<cache>
  --pm=<PM.png>` does this (`--panels=outfit` for clothes; `--textured2/--pm2/--pieces2` adds a
  second item, such as the boots). Drop section views: Cycles renders a near-clip section black.
- **The denoiser misleads both ways.** It smudges white into grey blotches (below), and it smooths a fine knit,
  pile or haze away: at 64 samples, denoised, the Sock Hop angora looked as smooth as the jersey it replaced; at
  256 without the denoiser its stitches and haze showed (`denoise=0` in `tools/render_sock_hop_poses.py`). Judge
  any change to fine texture with the denoiser off.
- **Review white and pale materials at 128 samples or more.** At 48 the denoiser smudged white leather
  into grey blotches that read as a map fault; part of it was a 1.5% tone mottling, which reads as
  smudging on white (cut to 0.6% [mine]). Check a suspect patch at 512 samples with the denoiser off before
  changing a map (`render_aerobics_review.py --select=<panel> --samples=512 --denoise=0`).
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
- **Draw a garment taken from the game on the shader the game draws it with.** A one-sided jacket set two-sided
  "because the lining is partial" showed shards at the armpit: the backs of triangles that come through the fold. Its
  partial lining (collar, front edges, hem) is what a one-sided garment needs and no more. A loose single wall can be
  two-sided; a fitted set-in sleeve can't. In one item, `two_sided_suffix` keeps the other meshes two-sided. In Cycles
  reviews, cull the back faces of a one-sided piece (`tools/render_hello_owlie_textured.py --one-sided=`).
- **Painting by distance on a layered part: pick the faces first, then measure on them.** By distance in a view, a
  painted zip and then a stitch row landed on the chest under a lapel as well, three times on one jacket. Bound the
  depth to the layer (3.5 mm behind the flap's face there) and stop where the next layer starts. Check from the angles
  a player reaches, from below too.
- **A stitched line needs one continuous path per edge and a layout that mirrors.** On about 290 projected islands a
  collar's stitching came out as 27 lines, each with its own phase, and differed side to side; dropped.
- **A region split by weights follows the rig, not the garment.** A sleeve told from the body by arm weights ended a
  colour at a vertical edge down the side. Use a level, a seam or the pattern piece; check it against the armhole.
- **A dye's map tone must be at least as bright as its target colour,** or the solved default clips at 1 (a linen at
  .62 had to go to .85).
- **Sheer cloth is `CHAR_BASE_AlphaTest_2S_Dither`, graded by the BM's alpha.** It reads as see-through in game (the
  underwear "slightly visible" through it), and blended glass can't be cloth. Put several alphas on one test skirt as
  bands and let the user pick: of 0.30–0.90 in five bands, 0.75 (`docs/windows-workflow.md`, "Paint textures"). In a
  Blender preview link the albedo's alpha straight to the shader, not the 0.5 cut.
- `check_cutout` wants a visible share of clear texels: a 32 px clear block at 2048 reads as 0.0% and is refused; 140 px
  passes.
- **A patch chosen by a depth test loses the faces where the surface curves away.** A label's patch picked by "y < -0.05"
  came out cut off at 60% of its width, twice. Choose a patch's faces by which side of the body they are on, and check
  the report's span against the label's size before rendering (Harlequin Motley, stage 6).
