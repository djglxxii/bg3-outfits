# Stage 5: UV layout (and keeping it through export)

How this repo lays out UVs for a garment whose textures are baked from 3D (stage 6): seams on real
seams, a relative texel density per group, every piece of an item packed into one atlas, mirrored
halves sharing UVs, and a gate measured on the exporter's own triangles. Measured facts (vanilla
footwear's mirrored UVs, the boots' densities and seams) are in `docs/outfit-art-workflow.md` §3;
this file is the method.

Library: `scripts/uvlib.py` (`import uvlib as ul`). Worked examples: `tools/uv_dorothy_boots.py`
(five pieces, one 4096 atlas, the right boot sharing the left's UVs) and `tools/uv_dorothy_outfit.py`
(fifteen layered clothes pieces: welded mirror halves, unique tails, tubes, coverage-hidden faces).

## Decide first (in the stage-1 plan)

- **Map size.** 2048 for body pieces is the repo default; the user chose 4096 for Dorothy's boots
  (2026-11-18). The builder takes either. Decide per item: one item is one material is one atlas.
- **Mirrored halves share UVs or not.** Sharing (vanilla footwear does: 63–100 % of mirrored vertices
  share UVs) doubles density and halves the bake, but every baked mark shows on both sides. Unique
  halves cost half the density. For clothes with asymmetric detail (a fly, a buckle on one side), lay
  out the asymmetric parts on their own.
- **Groups and relative density.** Split faces into groups by what shows and how close the camera
  gets, and give each a density relative to the visible cloth: Dorothy's boots used 1.0 for visible
  leather, band and facings; 0.5 for lining and tread; 0.6 for metal and laces; 0.25 for strap
  undersides; 0.2 for the footbed. These are choices: label them as yours.

## Method

Script convention: `tools/uv_<outfit>_<item>.py -- [--save] [--report=<json>] [--layout=<json>]`, run
after the create (and skin) scripts. It changes the UV map, seams and one INT face attribute holding
each face's group (Dorothy: `DOR_UVGroup`), nothing else.

1. **Left faces only.** With the left-first convention (modelling.md), the left half is faces
   `0..nl-1`. Assert it (`all(p.center.x > 0 for p in polygons[:nl]) and 2 * nl == len(polygons)`):
   a create script that broke face order would otherwise scramble the mirror. A piece with one-off
   parts (a placket, a belt tip) puts them after the mirror as a unique tail: the split spec is
   `(nl, 2 * nl)`, and `(0, 0)` lays out a fully unique piece (`ul.split_faces`; `unflip`,
   `mirror_uvs` and `uv_report` take the spec). Derive it from the face centres, as
   `uv_dorothy_outfit.split_spec` does.
2. **Seams on real seams.** Find them as edge paths, not by hand-picking edges:
   `ul.dijkstra(ul.edge_graph(faces), sources, targets, cost)` with a cost that grows with distance
   from the seam's line (the back of a heel: `x` near the back point's `x` at that height). On a quad
   grid, walk one column instead (the shorts' side seam: through the hip's widest point, up and down
   to the folds): a path that tracks a drifting line crosses columns in steps, and a stepped seam shows
   as a jagged break in a weave. Other seams come from the model: region tags between bands, sharp
   edges on straps and plates, the boundary of a turned-in lining (grow it from the open edge across
   faces facing the axis). But a region boundary that is only a construction line (where a pelvis tube
   meets a leg annulus) is no seam: join those regions. Hide seams under trims where you can (Dorothy's
   tongue seams run under the lace facings, median gap 1.5–1.9 mm).
3. **Discs.** `ul.disc_cuts(faces, seams, cost)` opens every component that still isn't a disc (a tube,
   a ring, a closed cord) along the cheapest path between its boundary loops, or between its two
   farthest points when it has none; give it the cost of where a cut hides (the back of a stocking, an
   inseam, under a knot). What it can't open comes back as `odd`: smart-project those.
4. **Unwrap.** `bpy.ops.uv.unwrap(method="MINIMUM_STRETCH", fill_holes=False, correct_aspect=True,
   margin=0, iterations=20, no_flip=True)` for panels; `smart_project` (45°) for parts a few texels
   across (eyelets, rivets, studs). Then `ul.islands(bm, faces, uvl)` and `ul.folded_islands(islands,
   uvl)`: re-unwrap islands that fold over themselves, angle-based first, then smart. Don't re-project
   on uneven density alone (`stretch_outliers`): a ribbon tail gathered into a knot has tiny faces at
   its start, and re-projecting it broke the tail into slivers.
5. **Hidden faces.** Re-group islands nobody sees (undersides lying on a surface: an island whose
   mean normal faces the surface it sits on) to the low-density group. A layer under another (a corset
   under a vest) is hidden face by face: a ray outward from the body hits the outer layer within a few
   cm. Give back one ring of faces along the outer layer's edge, where the inner one peeks out.
6. **Orient, density, then pack.** For weave, knit or anything with a grain, `ul.orient_islands(islands,
   uvl)` turns each island so the garment's vertical runs up the map (skip metal). `ul.scale_islands
   (islands, uvl, groups, density)` scales each island to its group's density; then select every
   piece's left faces and pack them in one call: `bpy.ops.uv.pack_islands(rotate=False, scale=True,
   margin_method="FRACTION", margin=MARGIN_PX / SIZE, shape_method="CONCAVE")` (12 px at 4096). Free
   rotation (`rotate=True, rotate_method="ANY"` or `"AXIS_ALIGNED"`) fills a few % more and is fine for
   grainless leather (the boots).
7. **Unflip.** `ul.unflip(obj, nl)`: the exporter splits quads along `loop_triangles`; a concave UV
   quad split on the other diagonal folds a triangle over. It moves the off-diagonal corner until no
   exported triangle flips.
8. **Mirror.** `ul.mirror_uvs(obj, nl, face_group)` copies left face i's UVs to right face nl + i.
   Where the two sides' faces differ (a clip that cut one face differently), corners take the UV of the
   nearest point on the left faces around the match, inside its island. Then write the group attribute
   for both halves. Halves welded at x = 0 meet there as a mirror seam.
9. **Report.** `report, layout = ul.uv_report(objs, left, face_group, SIZE, MARGIN_PX, DENSITY,
   info, label)`; write it to `projects/<slug>/review/uv-report.json`. Stage 6 reads its per-group
   `texels_per_m` to put detail at real-world size.

## Gate

From the report:
- `left_overlap_cells`, `zero_area_faces`, `flipped_faces_left`, `flipped_triangles_left`,
  `flipped_right` and `loops_outside_0_1`: all 0
- `stretched_islands`: empty, or each one explained
- `texels_per_m` per group: visible cloth at or above 1,300 at 2048; `face_density_p5`/`p95` near 1
  (the boots: 0.97–1.03 on the upper)

From `check_garment.py` on the joined item: `no folded UV triangles` OK. A mirrored item shows about
100 % `uv_overlap_percent` there, since the halves share texels; that's expected, and the left-only
overlap above is the real gate. Its islands don't join across mirror-plane edges, so welded halves
pass. Its "UV winding by side" warning counts unique parts on the right side (x < 0); check the count
equals those parts' triangles there (Dorothy's clothes: 2,032, exactly).

Show the user `review/uv-layout-*.png` (the islands coloured by group) and a checker render
(`render_<outfit>_review.py --checker=64`: same-size squares everywhere mean even density; squares that
don't line up mark a seam), plus the density per group. Look at the checker for steps along seams and
for seams where the real garment has none. Save the workbench after approval; Blender's pack varies a
little between runs, so re-run the gate on the saved file.
To save exactly what the user approved, keep the laid-out scene as a preview copy
(`reference/game/workbench/build-<outfit>-uv-preview.blend`) and copy it over the workbench on approval.
Save the copy before any check that adds objects: Dorothy's caught the joined `DOR_Outfit_UVCheck` object
from the gate (2026-11-19).

## Keeping the UVs through export

The exporter (stage 7) triangulates n-gons, and Blender's own splits work in 3D, so a mirrored n-gon
can split differently from its twin and fold a UV triangle. For textured items:
- triangulate n-gons with `ul.uv_ear_clip(bm, faces)`, which clips ears valid in UV space, choosing the
  shortest 3D diagonal;
- refuse the export on any triangle folded within its UV island: `check_garment._uv_winding(mesh,
  uv_layer.data, matrix_world)` after `calc_loop_triangles()` returns (folded, against_side), and its
  islands don't join across the mirror plane. Refuse on `against_side` too only when every part is a
  mirrored pair (the boots); an item with unique parts at x < 0 laid unmirrored (Dorothy's placket,
  belt tip, buckle, buttons) has those wound against their side on purpose. `ul.uv_winding` is the
  side-only test;
- `check_garment.py`'s `no folded UV triangles` must be OK in the export scene.

`tools/export_dorothy.py` does all three (`TEXTURED`). Placeholder items squeeze each piece into a flat
tile and skip this, but they still fail the folded-triangle check if their UVs fold.

**Comparing UVs between exports** (another body, a re-export): the glTF exporter orders vertices
differently for each body, so comparing UV arrays index by index reports moves that aren't there.
Compare each triangle's three UV corners as a set. Derethee's Body Type 2 meshes matched Body Type
1's except 6 triangles per mesh: n-gons split along the other diagonal, with the same corners and
area (`other-bodies.md` §8).

## Pitfalls

- Extrapolating a single left face's UVs to a right face of a different shape sent one quad across
  the atlas; the left-only gate missed it (failure-modes.md). Always gate `flipped_right` too.
- A diagnostic on bmesh after `from_mesh` needs `index_update()`, or indices are stale and crossings
  show up that don't exist.
- Smart UV Project on whole cloth panels breaks them into hundreds of islands and fills 25 % of the
  map; use it for small parts only. On closed tubes (cords) it makes slivers: cut them with `disc_cuts`.
- `overlap_raster` once counted a texel centre lying exactly on an edge two faces share as an overlap
  (0 or 1 cell from run to run on an unrotated pack); it now ignores centres within 0.001 px of an edge.
- `render_dorothy_review.py` writes its panels next to the sheet; they are now named after the sheet,
  because parallel runs into one folder overwrote each other's "front" panels.
