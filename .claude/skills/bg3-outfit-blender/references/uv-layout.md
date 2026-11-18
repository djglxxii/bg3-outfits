# Stage 5: UV layout (and keeping it through export)

How this repo lays out UVs for a garment whose textures are baked from 3D (stage 6): seams on real
seams, a relative texel density per group, every piece of an item packed into one atlas, mirrored
halves sharing UVs, and a gate measured on the exporter's own triangles. Measured facts (vanilla
footwear's mirrored UVs, the boots' densities and seams) are in `docs/outfit-art-workflow.md` §3;
this file is the method.

Library: `scripts/uvlib.py` (`import uvlib as ul`). Worked example: `tools/uv_dorothy_boots.py`
(five pieces, one 4096 atlas, the right boot sharing the left's UVs).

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
   a create script that broke face order would otherwise scramble the mirror.
2. **Seams on real seams.** Find them as edge paths, not by hand-picking edges:
   `ul.dijkstra(ul.edge_graph(faces), sources, targets, cost)` with a cost that grows with distance
   from the seam's line (the back of a heel: `x` near the back point's `x` at that height; a side seam:
   the side plane). Other seams come from the model: region tags between bands, sharp edges on straps
   and plates, the boundary of a turned-in lining (grow it from the open edge across faces facing the
   axis). Hide seams under trims where you can (Dorothy's tongue seams run under the lace facings,
   median gap 1.5–1.9 mm).
3. **Unwrap.** `bpy.ops.uv.unwrap(method="MINIMUM_STRETCH", fill_holes=False, correct_aspect=True,
   margin=0, iterations=20, no_flip=True)` for panels; `smart_project` for parts a few texels across
   (eyelets, rivets, cords). Then `ul.islands(bm, faces, uvl)` and `ul.stretch_outliers(islands, uvl)`:
   islands the unwrap folded (a loop of strap, a tab) get re-projected by angle.
4. **Hidden islands.** Re-group islands nobody sees (undersides lying on a surface: an island whose
   mean normal faces the surface it sits on) to the low-density group.
5. **Density, then pack.** `ul.scale_islands(islands, uvl, groups, density)` scales each island to its
   group's density; then select every piece's left faces and pack them in one call:
   `bpy.ops.uv.pack_islands(rotate=True, rotate_method="ANY", scale=True, margin_method="FRACTION",
   margin=MARGIN_PX / SIZE, shape_method="CONCAVE")` (12 px at 4096 on the boots).
6. **Unflip.** `ul.unflip(obj, nl)`: the exporter splits quads along `loop_triangles`; a concave UV
   quad split on the other diagonal folds a triangle over. It moves the off-diagonal corner until no
   exported triangle flips.
7. **Mirror.** `ul.mirror_uvs(obj, nl, face_group)` copies left face i's UVs to right face nl + i.
   Where the two sides' faces differ (a clip that cut one face differently), corners take the UV of the
   nearest point on the left faces around the match, inside its island. Then write the group attribute
   for both halves.
8. **Report.** `report, layout = ul.uv_report(objs, left, face_group, SIZE, MARGIN_PX, DENSITY,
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
overlap above is the real gate.

Show the user `review/uv-layout-*.png` (the islands coloured by group) and a checker render
(`render_<outfit>_review.py --checker=64`: same-size squares everywhere mean even density; squares that
don't line up mark a seam), plus the density per group. Save the workbench after approval.

## Keeping the UVs through export

The exporter (stage 7) triangulates n-gons, and Blender's own splits work in 3D, so a mirrored n-gon
can split differently from its twin and fold a UV triangle. For textured items:
- triangulate n-gons with `ul.uv_ear_clip(bm, faces)`, which clips ears valid in UV space, choosing the
  shortest 3D diagonal;
- refuse the export when `ul.uv_winding(joined)` is not 0 (triangles wound against their side);
- `check_garment.py`'s `no folded UV triangles` must be OK in the export scene.

`tools/export_dorothy.py` does all three (`TEXTURED`). Placeholder items squeeze each piece into a flat
tile and skip this, but they still fail the folded-triangle check if their UVs fold.

## Pitfalls

- Extrapolating a single left face's UVs to a right face of a different shape sent one quad across
  the atlas; the left-only gate missed it (failure-modes.md). Always gate `flipped_right` too.
- A diagnostic on bmesh after `from_mesh` needs `index_update()`, or indices are stale and crossings
  show up that don't exist.
- Smart UV Project on whole cloth panels breaks them into hundreds of islands and fills 25 % of the
  map; use it for small parts only.
