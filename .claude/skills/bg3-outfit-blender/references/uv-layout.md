# Stage 5: UV layout (and keeping it through export)

How this repo lays out UVs for a garment whose textures are baked from 3D (stage 6): seams on real
seams, a relative texel density per group, every piece of an item packed into one atlas, mirrored
halves sharing UVs, and a gate measured on the exporter's own triangles. Measured facts (vanilla
footwear's mirrored UVs, the boots' densities and seams) are in `docs/outfit-art-workflow.md` §3;
this file is the method.

Libraries: `scripts/uvlib.py` (`import uvlib as ul`) and `scripts/uvdraw.py` (`draw(layout, out, colours)`, the
atlas picture, outside Blender); `ul.checker_material(name, cells)` is the review checker. A new outfit's UV
script needs only its own group colours. Worked examples: `tools/uv_dorothy_boots.py` (five pieces, one 4096
atlas, the right boot sharing the left's UVs), `tools/uv_dorothy_outfit.py` (fifteen layered clothes pieces:
welded mirror halves, unique tails, tubes, coverage-hidden faces), `tools/uv_aerobics_leotard.py` (a one-piece
on a 2048) and `tools/uv_aerobics_footwear.py` (shoes with wrap-around overlays and rolled tubes),
`tools/uv_y2k_jeans.py` (a dense item packed by outlines), `uv_y2k_tee.py` (a plain garment laid out whole),
`uv_y2k_accessories.py` (pipes and a repeating rope, straight from their grids), `tools/uv_sock_hop_dress.py` (a
circle skirt on a 4096 with the rest of a dress, closed rings cut lengthwise, a patch and a late part added to an
approved atlas) and `uv_sock_hop_shoes.py` (a gathered ruffle, a climbing facing).

## Decide first (in the stage-1 plan)

- **Map size.** 2048 for body pieces is the repo default; the user chose 4096 for Dorothy's boots
  (2026-11-18). The builder takes either. Decide per item: one item is one material is one atlas.
  A full skirt decides it: its unwrap sets the scale (step 6, "The longest panel sets the map's scale").
- **Mirrored halves share UVs or not.** Sharing (vanilla footwear does: 63–100 % of mirrored vertices
  share UVs) doubles density and halves the bake, but every baked mark shows on both sides. Unique
  halves cost half the density. For clothes with asymmetric detail (a fly, a buckle on one side), lay
  out the asymmetric parts on their own.
  - **Lay out a plain, pale garment whole.** Halves suit denim and leather, where weave and wear carry the
    surface. A white tee is nearly all folds, its folds differ left to right, and the mirror line would run down
    the chest. Whole, it cost about 30% of the density (5,243 texels/m at 4096 against about 7,400 [estimate]).
    Settle it in the plan by asking what the eye has to look at.
- **Groups and relative density.** Split faces into groups by what shows and how close the camera
  gets, and give each a density relative to the visible cloth: Dorothy's boots used 1.0 for visible
  leather, band and facings; 0.5 for lining and tread; 0.6 for metal and laces; 0.25 for strap
  undersides; 0.2 for the footbed. These are choices: label them as yours.

## Method

Script convention: `tools/uv_<outfit>_<item>.py -- [--save] [--report=<json>] [--layout=<json>]`, run
after the create (and skin) scripts. It changes the UV map, seams and one INT face attribute holding
each face's group (Dorothy: `DOR_UVGroup`), nothing else.

The run itself is in `uvlib`, moved from the shoe scripts, which each had a copy: `ul.lay_out` (unwrap, refold,
straighten, scale, report uneven islands), `ul.pack_item` and `ul.mirror_item` (unflip, mirror, the group attribute),
with the seam helpers `split_spec`, `seam_cost`, `line_pen`, `point_pen`, `group_seams`, `cut_each`, `cut_x_mm` and
`sole_ring_cuts` (a `shoelib.build_sole` side cut at the heel and toe stations). `tools/uv_sock_hop_shoes.py` uses
all of them and reproduces its hash and seams; `tools/uv_mosh_pit.py` is the shortest script on them. The steps
below say what each does.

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
   - **A region tagged per face by a chart coordinate is a stepped seam.** A pocket bag's edge, tagged where the
     coordinate passed a value, crossed the mesh in 13 mm steps, and a UV seam on it would break the weave. Walk
     one grid column from the pocket's end instead, give the faces behind it to the back panel, and draw the
     seam itself on its own straight line in stage 6. When faces change UV group, make their region tags agree,
     or the seam's field stops short (`shell_layout` in `tools/uv_y2k_jeans.py`).
   - **Cut a tube or ring along the grid column that starts where the regions meet:** one vertex in, the edge
     across at each vertex, out at the facing's free edge (`ul.grid_column`, used by `tools/uv_y2k_tee.py`).
   - **Before cutting an extra seam, look for a trim that covers one.** A one-piece cut only where it's sewn
     leaves panels 0.6 m long, strap to crotch. Unrotated, they filled 22% of the map (2,588 texels/m). A
     waist seam under the belt's middle split them into four: 43% and 3,640 texels/m.
     Cut one only where the density needs it: the Sock Hop shoes' upper, cut at its back seam alone, unrolls into
     one S-shaped band, and the shoes still get 3,424 texels/m at 2048 (39.7 % fill) [measured]
     (`projects/sock-hop-shoes/review/stage5-uv.json`), so it has no side seam.
     A tall boot the same way: a straight shaft and its foot, 4,035 faces a side, unwrapped as one island after a
     single cut down the centre back, with no folds and face density p5 0.92, p95 1.13; no split at the ankle was
     needed, and the item reached 6,963 texels/m at 63 % fill at 4096 [measured, first Mosh Pit boots, Blender
     only]. The rebuilt boots split shaft, vamp and counter instead (`tools/uv_mosh_pit.py`); neither layout has
     been compared with the other.
   - **Cut a wrap-around overlay where the real thing joins.** A sneaker's toe cap, mudguard and heel counter
     as one ring, cut only at the back, unrolled into a bow tie: 49% fill, 3,044 texels/m. Cut across the
     mudguard on each side, where a toe overlay meets its heel counter, it packed to 69% and 3,625.
   - **Look at the layout picture before tuning densities.** One badly shaped island costs more than every
     density choice.
   - **Through a turned edge, run each seam from facing free edge to facing free edge**, so the facings come
     out as strips. Keep shell, band and rim as one surface, and cut the facing off along the rim.
   - **A seam on a triangle mesh zigzags** by up to half a triangle, since its path follows the edges. The
     break doesn't show when stage 6 bakes from 3D, but draw the seam's groove and stitches along a smoothed
     curve (`texturing.md` §2).
   - **A path follows the mesh's own rings**, which may cross a foot at a slant: "the same y on both sides"
     may not exist (21 mm outside, 53 mm inside), and a hard pull toward one caps out.
   - **A strip that climbs as it goes round has no back at each height.** The facing under a shoe's bound edge
     runs from the counter's top down to the throat, so at most heights its own side is the rearmost vertex, and a
     cut by that cost landed on the inner side (x 58 mm). Penalise distance from the component's own rearmost
     point instead: x 95–100 mm, the back [measured] (`point_pen` in `tools/uv_sock_hop_shoes.py`).
   - **Linings grown by normals leave pockets.** Three faces tilted just past the threshold became a knit
     island inside the lining. Join every non-lining patch but the largest to the lining.
   - **On a remeshed surface, route a seam as a path, not by classing faces.** A glove's faces classed back or
     palm by their side of a plane gave a seam that stepped face by face, since a remesher's quads don't line up
     with the side, and island outlines that crossed themselves. One cheapest edge path, cuff to each fingertip in
     turn and back, each edge paying 1 + 30 × min(1, its distance off the target plane / 3 mm) [mine], fixed it;
     then clear teeth (a face cut on three sides).
   - **A finger web is a saddle, and no unwrap flattens a seam that turns back on it** (390° round the lowest
     point of one web [measured]). Angle-based, conformal and minimum-stretch unwraps all folded the lobes at the
     slot's end; a local re-solve with the rest pinned (`ul.unfold_islands`) cut 86 folded cells to 21, not 0.
     What worked: move the seam's target line toward the palm near each web, so the seam crosses below the
     saddle in a broad U and the back half keeps the web whole. It is sensitive: a shift of 2–4 mm faded over
     6–15 mm gave 0–21 cells, and 4 mm over 15 mm gave 0 [measured, mine]. Dead ends: darts from the edge into
     the island, and moving one-face spikes across. All from the first Mosh Pit glove, in Blender only; the
     rebuilt glove's hand is still laid in pieces by angle.
3. **Discs.** `ul.disc_cuts(faces, seams, cost)` opens every component that still isn't a disc (a tube,
   a ring, a closed cord) along the cheapest path between its boundary loops, or between its two
   farthest points when it has none; give it the cost of where a cut hides (the back of a stocking, an
   inseam, under a knot). What it can't open comes back as `odd`. A closed ring (a rolled collar, a belt) cut
   across is one: both sides of the cross cut are the same vertices, so `disc_cuts` can't open it. Cut it
   lengthwise along one grid loop: `ul.ring_cut(ring, dist)` tries the loop (`ul.grid_loop`) through each vertex of
   the cross cut and keeps the one nearest what the ring lies on. It is a straight row of the grid, not a path that
   steps across columns. The Sock Hop collar's loop runs 1.4 mm from the top on average (2.1 at most), the belt's
   1.6 mm from the skirt [measured] (`tools/uv_sock_hop_dress.py`). Smart-project only what is still odd after that.
4. **Unwrap.** `bpy.ops.uv.unwrap(method="MINIMUM_STRETCH", fill_holes=False, correct_aspect=True,
   margin=0, iterations=20, no_flip=True)` for panels; `smart_project` (45°) for parts a few texels
   across (eyelets, rivets, studs). On small rounded hardware smart projection can fragment (eyelets: 86
   pieces, two folded faces); a plain unwrap gave one island each. Then `ul.islands(bm, faces, uvl)` and `ul.folded_islands(islands,
   uvl)`: re-unwrap islands that fold over themselves, angle-based first, then smart. Don't re-project
   on uneven density alone (`stretch_outliers`): a ribbon tail gathered into a knot has tiny faces at
   its start, and re-projecting it broke the tail into slivers.
   A closed piece opened down its back (a thick scarf end, cut along a point attribute its create script writes,
   `SH_Cut`) unwraps cleanly angle-based; minimum stretch flipped 4 triangles beside the cut (`--scarf` in
   `tools/uv_sock_hop_dress.py`; `projects/sock-hop-dress/review/stage5-uv.json`, "scarf").
5. **Hidden faces.** Re-group islands nobody sees (undersides lying on a surface: an island whose
   mean normal faces the surface it sits on) to the low-density group. A layer under another (a corset
   under a vest) is hidden face by face: a ray outward from the body hits the outer layer within a few
   cm. Give back one ring of faces along the outer layer's edge, where the inner one peeks out.
   - **Under a loose layer, test "hidden" with camera rays in the game's loops,** not along the normal at rest. Cast
     from each face toward cameras level with it to 45° above, all round, with every piece and the drawn body posed
     by their weights in the game's walk, run, sprint and sneak. Under the Pop Princess warmers the normal test called
     30 cm² hidden that a level camera sees at rest; of the canvas no camera saw at rest (181 cm²), 122 showed in some
     frame, because the warmer follows the shin and the shoe the foot. Only the insole stayed low; the rest went to full
     density (3,015 to 2,563 texels/m). Pose the body parts the item leaves drawn, and only those: masking the knees too
     inflated the count (`tools/uv_pop_princess_shoes.py`; `stage5-shoes-uv.json`).
6. **Orient, density, then pack.** For weave, knit or anything with a grain, `ul.orient_islands(islands, uvl)`
   turns each island so the garment's vertical runs up the map (skip metal; a sleeve takes the shoulder-to-elbow
   direction, or it turns 45° off its own wales, since HUM_F's rest pose holds the upper arm 33.8° and the
   forearm 33.6° below horizontal [measured]: `docs/outfit-reference-brief.md`, "The body's numbers").
   `ul.scale_islands(islands, uvl, groups, density)` scales each island to its group's density; then select
   every piece's left faces and pack them in one call:
   `bpy.ops.uv.pack_islands(rotate=False, scale=True, margin_method="FRACTION", margin=MARGIN_PX / SIZE, shape_method="CONCAVE")`
   (12 px at 4096). Free rotation (`rotate=True, rotate_method="ANY"` or `"AXIS_ALIGNED"`) fills a few % more
   and is fine for grainless leather (the boots).
   - **Pack dense islands by their outlines** (`ul.pack_outlines`). Blender's concave packer takes every face:
     34,000 faces, two of the islands 8,000, weren't done after four minutes. Packing each island's triangulated
     outline takes 6 s and gives the same kind of layout, so densities and seams can be tuned by looking at the
     picture. Its callback pins the angle of islands with a grain and lets thin strips turn.
     An outline that crosses itself mis-packs every island near it: tessellated, it fell into pieces packed apart,
     and a glove's halves landed over each other. `pack_outlines` now packs such an island (tessellation area off
     by over 1 %) by its own faces.
   - **A raised panel's walls lay out as strips along its outline.** Walls that stand one quad on each outline
     edge, with their own vertices so the edge renders hard, unwrap as one island a quad: 1,268 on one pair of
     shorts. `ul.wall_strips(walls, tops, uvl, density, seg_len)` chains them by their shared top corners and lays
     each chain as trapezoids side by side, cut every 0.12 m [mine] and mirrored to wind as its panel;
     `pack_outlines(..., units=)` then packs each unit as one rigid rectangle: 21 units for 1,268 specks, all at
     density 1.0. It reports walls still wound against their panel (`wound_wrong`). Two were slivers 0.15 mm tall,
     folded in the model itself; anything larger there is a modelling fault, and the export passes such slivers
     only by their exact count (`blender-recipes.md` §4).
   - **Give high density only to the face that carries the art.** A badge piece cut from a closed band took
     418 cm² of map when the whole band had the badge's density; two more lengthwise cuts (`ul.ring_cut`'s grid
     loops) along the outer face's top and bottom left only that face at 2.7 times the base. Pick the cut rows by
     height, not by flatness: a band bulges across its width, so the rows within 0.6 mm of its farthest point
     were 16 mm of a 43 mm face. And let straight bands without a visible grain turn: an 874 mm waistband pinned
     upright set the scale; free to turn, it lay along the map's edge. Together 54 to 55.7 % fill with the art's
     density raised from 2.5 to 2.7 [measured, first Mosh Pit top, Blender only]; Y2K filled 67 %, Sock Hop 62 %.
   - **The longest panel sets the map's scale.** One that can't turn or be cut (a trouser leg, 1.2 m) fills the
     map's height whatever else is packed. Raise the smaller parts' densities until the scale starts to drop
     (`trousers.md` §8).
     A circle skirt is the extreme. Cut once at the centre back, the Sock Hop skirt opens to a 198° sector 1.36 m
     across; on one 4096 with the rest of the dress, visible cloth gets 2,499 texels/m at 59 % fill as laid out
     [measured] (the Y2K jeans 3,277, Dorothy's clothes 4,544). At 2048 it would be 1,249, under the gate's
     1,300, so a dress with a full skirt needs 4096. It passed in game (1.0.0.15).
   - **Straighten long trims.** A neckband or rolled hem is a grid: walk its quads and lay it as a rectangle
     from the rows' and columns' mean lengths (`ul.straighten`; `spread=True` measures how far its long edges are off). Stitches and ribs stay
     square, and it packs as a thin strip.
     Straighten a band only when its two edges are nearly the same length (`spread=True` reports each row's
     length over the laid one): the Sock Hop belt ran −3 % to +4 % and straightened well. Its collar roll, which
     curves round the neck, ran −11 % to +9 %; laid straight, its face density p95 was 1.21 against the curved
     unwrap's 1.08, for 2 % more density [measured] (`--collar_strip` in `tools/uv_sock_hop_dress.py`). Unwrap a
     band that curves.
     - **Don't lay a wound strip's tapered end turns straight.** A strip clipped to a level line tapers from a
       sliver to full width over its first and last turn; straightened at the mean width those turns stretched
       0.7–2.7 times. Lay only the turns between straight and let the ends unwrap free [measured, first Mosh Pit
       wraps, Blender only].
     - **Lay a gathered strip at its open size.** A ruffle or a gathered band is straight cloth drawn in along one
       edge or into a knot. At the mean, its open part stretches the pattern and its gathered part squeezes it.
       `fit="longest"` lays it at its longest line, so the free edge's scallops stay round (the Sock Hop ruffle's
       hem is 1.36 × the mean); `across="widest"` lays it at its widest cross line, so printed dots stay round
       where it lies open and crowd where it gathers (the scarf's band, 1.28 × the mean). `ul.scale_islands`
       then sets the island's mean density, so the open line comes out under the group's; to keep the group's
       density there, scale the island by one factor yourself, as the scarf's band does
       (`tools/uv_sock_hop_dress.py`). Its `stretched_islands` entry is then by design; say so in the report. The
       ruffle cost 5 % of fill (46 to 41 %) [measured].
   - **Pipes, wires and ropes need no unwrapping:** lay their strips from the grid (`accessories.md` §6).
7. **Unflip.** `ul.unflip(obj, nl)`: the exporter splits quads along `loop_triangles`; a concave UV
   quad split on the other diagonal folds a triangle over. It moves the off-diagonal corner until no
   exported triangle flips. On mirrored pieces pass `both_diagonals=True`: the right twin's reversed vertex
   order can split a slightly concave quad the other way, so a piece that exports clean on the left flips
   on the right (Aerobics' footwear: 1 face, then 0). The default is off only so Dorothy's scripts
   reproduce.
8. **Mirror.** `ul.mirror_uvs(obj, nl, face_group)` copies left face i's UVs to right face nl + i.
   Where the two sides' faces differ (a clip that cut one face differently), corners take the UV of the
   nearest point on the left faces around the match, inside its island. Then write the group attribute
   for both halves. Halves welded at x = 0 meet there as a mirror seam.
9. **Report.** `report, layout = ul.uv_report(objs, left, face_group, SIZE, MARGIN_PX, DENSITY,
   info, label)`; write it to `projects/<slug>/review/uv-report.json`. Stage 6 reads its per-group
   `texels_per_m` to put detail at real-world size.
- **A mesh that came from a glTF import needs UV selection synced before the pack.** Its UV loops are not selected,
  Blender's pack takes selected UVs, and `uvlib.pack_item` left Larian's dress where it lay: 2.25 million overlapping
  cells. Set `scene.tool_settings.use_uv_select_sync = True` first (`tools/uv_dragon_officer.py`; to move into
  `pack_item`). `uvlib.lay_out` also needs the tag attribute on every object: give untagged pieces an empty one.
- **Cut a fitted dress where it would be sewn:** front and back each into a centre panel and two sides along the
  princess seams (through the slits, in at the waist, over the bust's point, out to the armhole), the stand collar
  off at the neck seam. One island for the whole front stretched 0.63-3.1.
- **The badge's patch takes what the atlas has room for.** Moved to free room after the pack, 10 and 9 texels a mm
  found no free rectangle in a 50%-full atlas; 8 did and reads (`--badge-texels`). If the badge sits where a long
  strap is cut for packing, move the cuts so it lies inside one length.
- **When the badge finds no free room in a full atlas, reserve it in the pack.** Add a placeholder quad the badge's
  size to the pack, then delete it and put the badge there. Make it square: the packer may turn it, and the patch never
  turns. On Hello Owlie that cost about 8% of the main density (3,936 to 3,608 texels a metre).
- **Collapse tiny faces before UV on a low-density group.** At 0.2 density (an inside layer) tiny faces come to zero
  UV area and the export gate fails them. Collapse faces under 0.05 mm² by their shortest edge, skipping any edge
  that touches the rim.
- **Give each lip of a bound edge its own region tag,** so UV cuts the outer face, the lip and the inside apart.
  Without it the lip folds over the shoulder and overlaps itself.
- **A thick drape** (a drafted garment thickened with `meshlib.thick_sheet`, `marvelous-designer.md` §8): cut between
  pattern pieces and between the outer and inner faces, by the face tags written at the import (piece, and side: outer,
  inner, lip). A lip stays on its outer face as a fringe; cut off into its own cells it made 98 islands. The drape
  stretches its pattern under 3%, so an unwrap of each piece is the pattern and the checker shows even squares
  (`tools/uv_kunoichi.py`, sheet `projects/kunoichi/review/made-uv-a.png`). Put the inner faces in their own group at a
  lower density (0.5 there [mine]). The thickness costs texels: the Kunoichi clothes atlas covered 15% more weighted
  area, and the main cloth fell from 4,199 to 3,627 texels/m at 4096.
- **Cords that turn tighter than their radius fold in UV** (where they run into an eyelet, under a knot). Cut long cords
  into short cells (4 cm there) before the unwrap: 6,205 of 8,544 faces were re-unwrapped as whole strands, 2,296 in
  cells. Rounding the joins didn't help (the tightest bends are at the ends) and cost 4,200 triangles. What overlap
  remains is accepted on plain dyed cord.
- **A face still folded after `unflip`** gets `uvlib.detach_folds` as the last step: its own small regular polygon at
  the same spot, wound as its island is, so either diagonal agrees after triangulation. Giving it its own 3D shape
  instead still folded a bent quad. Plain parts only (no print or lettering on it). Blender's pack isn't repeatable:
  reruns gave 0 to 7 such faces, so run it after every pack.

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
equals those parts' triangles there (Dorothy's clothes: 2,032, exactly). It sorts triangles by their
polygon's centre, not their own: the leotard's count is 306 by polygon, 348 by triangle.

Show the user `review/uv-layout-*.png` (the islands coloured by group) and a checker render
(`render_<outfit>_review.py --checker=64`: same-size squares everywhere mean even density; squares that
don't line up mark a seam), plus the density per group. Look at the checker for steps along seams and
for seams where the real garment has none. Save the workbench after approval; Blender's pack varies a
little between runs, so re-run the gate on the saved file.

**A rerun proves a change only if the layout is reproducible.** `ul.cut_topology` and `ul.disc_cuts` once walked
Python sets of BMesh elements, whose order follows memory addresses: three runs of one shoe script gave three UV
hashes, and a dress's bloomers were cut along 45 or 46 edges, which changed the whole pack. They now walk in index
order, and two runs give the same seams and the same `ul.uv_hash`, so a relayout is a fair test of a refactor.
Compare the hash with the committed layout's before and after any change to `uvlib`. A layout saved before the fix
may be the other of its two results: rerun with `--save` and it changes, so rebake after it (the Sock Hop shoes'
sock cut is one; the dress has not been checked). Place late parts in the same session as the full layout
(`--badge` finds no free room on a saved workbench where the badge already sits).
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

**A one-sheet part on a one-sided shader needs a back.** The whole item takes one shader, so check every part that
joins an item against it. Give such faces a back at the export: duplicated, wound the other way, on the same places,
with the same weights and UVs, after the UV winding gate (which would count them as wound against their side). Don't
move it behind: 0.2 mm behind crossed the front at a crease (12 triangle pairs) [measured], while faces on the same
places wound apart draw cleanly in game (the Sock Hop petticoat's rows under the belt; on swinging cloth keep a lining
inset, `cloth.md` §5). A thin part may read as paper with or without a back; then model it closed and drop the back
(the scarf's ends since 1.0.0.26; `add_back` and `BACK`, now empty, in `tools/export_sock_hop.py`; `modelling.md`,
"Scarves, sashes and ribbons with bulk").

**Comparing UVs between exports** (another body, a re-export): the glTF exporter orders vertices
differently for each body, so comparing UV arrays index by index reports moves that aren't there.
Compare each triangle's three UV corners as a set. Derethee's Body Type 3 meshes matched Body Type
1's except 6 triangles per mesh: n-gons split along the other diagonal, with the same corners and
area (`other-bodies.md` §8).

**The GR2 stores UVs as half floats.** Between 0.5 and 1 the step is 1/2048: at 4096 a vertex can sit 1 texel
off, below 0.25 it is within a quarter. A dense mesh (4–5 mm cells, 15 texels) gets about 5% local jitter, and
renders with rounded UVs (`tools/render_y2k_poses.py halfuv=1`) showed no difference at the stitching. Don't
rely on sub-texel alignment across seams; an 8192 map would be 2 texels off. LSLib also reads tangents back
turned by 90°, on every one of our items, so that isn't a fault of a new export: compare the numbers with a
shipped item's.

## Adding a part to a finished item

Lettering or a badge on an item whose maps are approved can go in without touching the rest
(`uv_y2k_jeans.py --badge`):
- Move one island to free room at its own density, after the pack: turn and scale it only, and give it its own
  UV group, appended at the end of both scripts' lists so old numbers hold. Find the room by rasterising the
  other islands at a quarter size (`ul.free_room`).
- Re-run the gate. Prove the rest by hashing each piece's UVs and vertices before and after (`ul.uv_hash`).
- Compare the maps on covered texels only: gutters change where an island leaves or arrives.
- **A patch cut out of a band** (a badge on a belt): take the band's faces round the place, scale their UVs about
  their middle, move them to free room without turning them, and record the move (scale, from and to centres) in
  the UV report. The texture maps each patch texel back through the move onto the band, so the band's grain and
  the letters' frame run on unbroken; only the patch's texels and their gutters change. Sock Hop's belt: 64 faces,
  38 × 69 mm, scaled ×4 to the badge's 10 texels a mm (`--badge` in `tools/uv_sock_hop_dress.py`; the belt's
  `patch` in `tools/texture_sock_hop_dress.py`; `projects/sock-hop-dress/review/stage5-uv.json`, "badge").
  - **On an item whose materials are read by place in the world** (`painted-textures.md` §1), the leather, stitching and
    wear run on across the moved patch by themselves; only the lettering's coordinates go back through the move.
  - **Pick the patch by whole rows of the band's own grid,** not by a window in x: where the band is a cone a window
    cuts the rows raggedly (50 faces, not a multiple of 4, on Mosh Pit's belt).
  - **Look for what covers the place first.** A belt loop 18 mm wide sat over the back middle, so that badge went beside
    it, 2 cm clear of that loop and the next (`--badge` in `tools/uv_mosh_pit.py`, "the maker's badge" in
    `tools/texture_mosh_pit.py`; 48 faces, 80 x 42 mm; passed in game, 1.0.0.12: "I checked the badge -- looks good").
- **A part added late** (a piece joining an approved item): lay each of its islands at the item's absolute
  density, largest first, into the lowest free box, turned 90° if that box is lower, and keep reserved blocks
  clear (a fur-card sprite block). The Sock Hop scarf took the fill from 60.3 to 61.7 % (`ul.place_islands`;
  `--scarf` in `tools/uv_sock_hop_dress.py`; the same report, "scarf"). Both report `rest_unchanged` from the
  hashes.
- **A whole reshaped piece** goes in the same way: rasterise every other piece's UV triangles into a 2048 grid,
  dilate it by the margin, and place the new piece's islands first-fit, with a quarter turn when the box won't
  fit, at their groups' absolute densities (`tools/uv_aerobics_keeper.py`). Every other island kept its UVs, so
  the re-texture left NM, PM and MSK identical on their texels; fill went from 41.3 to 45.2 %
  (`projects/aerobics/review/stage5-uv.json`; Aerobics 1.0.0.27, passed in game). Blender's Python has no PIL:
  rasterise with numpy (a barycentric test per triangle, dilation by an integral image).
- **Reshaping a piece moves the BM's AO round it.** Check a re-texture's changed texels by 3D position before
  calling the rest unchanged.
- **A second item that shares pieces with the first gets its own atlas when its pieces won't fit the first's.** The
  Modest Tee, bigger than the crop tee, overflowed the clothes atlas by 12% placed into its gaps, and couldn't turn
  (the knit runs along v). It got its own atlas: the tee packed with copies of the skirt and briefs, the originals
  untouched (`tools/uv_pop_princess_clothes.py --tee=PP_TeeCovered`; 3,672 texels/m against 3,837). Copy the shared
  pieces then; one object can't hold two UV layouts. Where both items read the same maps, link the objects instead
  (`modelling.md`, "Fork the nearest item that passed in game").
- **A piece moved out of an item into its own item gets its own maps without resampling.** Move its UV islands by
  whole texels from the source atlas into a smaller one; islands whose boxes overlap move together as one box; keep a
  gutter of the source's own texels round each (8 px). Nothing turns or scales, so tangents and normal maps hold and
  the check is exact: every triangle centre reads the same texel in all four maps. Compare integer texel indices, not
  re-floored UVs (a centre at x = 161.99983 floors differently). Harlequin Choker: 131 islands in 22 boxes from the
  4096 atlas into a 1024 one, skyline packing 60% full, where a shelf packer did not fit (`tools/split_harlequin_choker.py`;
  `projects/harlequin/review/bt1-1057/split-checks.json`; handbook 2026-12-11, "Moving a piece out of an item into its
  own Underwear item"). The packaging side is in `release.md`.

**A badge or patch added late.** Scale only its own faces up in free room, with no repack, and hash-check every other
UV (26 belt faces from 1.4 to 8 texels a mm, `tools/uv_harlequin_m_badge.py`). Lay the art by 3D position (arc length
round the body and height off the piece's own middle line), so it reads the right way round in a mirrored render.
Before choosing the place, check what covers it: a belt loop sat exactly at the side, and a hem covered the belt's top
in front of it. Not every body needs the badge; the user decides per garment.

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
- **UVs can come from the way a piece was built.** When a script builds every piece from numbers, it can write one
  (island, u, v) per vertex as it goes and lay each island in its rectangle; the maps are then painted per island in
  metres, with no unwrap and no bake (`set_uv` and `ISL` in `tools/mulhorandi_lib.py`, `tools/texture_mulhorandi.py`;
  passed in game). Three traps:
  - A face laid as a line in UV (a plate's edge, a box's side) has no tangent, and for an item with cloth Divine
    refuses to read the GR2 back. Give it a sliver of area. UVs are stored as half floats: a 3e-4 nudge vanished, 6e-4
    passed.
  - A ring of vertices at radius 0 makes zero-area faces with the same result; use one middle vertex and a fan.
  - A closed ring's last face runs past u 1.
- Leave a free block for the maker's badge (700 × 300 texels at 10 a mm). Making room later moved a skirt's strip and
  cost it 13% of its texels down its height. Reserve it in the first pack, not after: at 64% fill the Kunoichi clothes
  atlas had no room even at 8 texels a mm (593 × 337 px), and scaling the packed atlas to 0.9 to open two edge strips
  cost 10% of the density (4,693 to 4,224 texels/m [measured], `tools/uv_kunoichi.py`, 2026-12-04).
- **A thin cord unwraps to a point.** One Kunoichi sash tail came out of the unwrap as 600 zero-area faces. Cut every
  cord into short cells first (4 cm, `CORD_CELL` and `STRIPS` in `tools/uv_kunoichi.py`) and it unwraps cleanly.
- **Cut a legging into front and back down each leg's own sides.** A fixed y (the Harlequin stockings' -0.040) crossed
  the Achilles at a slant on a leg made of the body's faces and folded there (18 cells at 2048). The centre of each
  leg's section at every 1 cm, front and back of it, gave 0 (`tools/uv_kunoichi.py`, `projects/kunoichi/review/
  stage5-uv-*.json`). A thigh-high legging needs 4096: 5,334 cm² got 1,881 texels/m at 2048 and 4,251 at 4096
  [measured].
- **`uvlib.pack_item` can leave each piece packed on its own** (79,805 overlapping cells, fill 23%, on the Harlequin
  workbench; the same call packed Mosh Pit and Hello Owlie). Selecting every UV loop (`select`, `select_edge`) as well as
  every face before `bpy.ops.uv.pack_islands` packed them as one (`pack_all` in `tools/uv_harlequin.py`). Gate on
  `left_overlap_cells` before looking at a layout; move the selection into `uvlib` when it is next touched.
- **Slabs come with a vertex per face corner** (`mp_objlib.slab`): unwelded, a strap was 1,728 islands, one a face. Weld
  the part before making the object (`ob.weld`).
- **Cut a legging into front and back down each leg's own sides.** A fixed y ran across the Achilles at a slant on a
  leg made of the body's faces and folded there (18 cells at 2048). The centre of each leg's section every 1 cm, y
  above or below it, gave 0 (`tools/uv_kunoichi.py`). A thigh-high legging needs 4096: 5,334 cm² got 1,881 texels/m
  at 2048 and 4,251 at 4096.
