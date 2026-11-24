# Stage 3: modelling garments with generator scripts

How this repo builds garment meshes: as Python generator scripts that rebuild each piece from named
constants, on the vanilla body, in the workbench. It is how the Dorothy boots reached a photo match and
40,801 triangles with no crossings, and how the Dorothy clothes were built. Facts learned per garment
(offsets that worked, what folded and why) are in `docs/outfit-art-workflow.md` §2; this file is the
method. When the user gives a reference image, `reference-matching.md` runs alongside it. Skin-tight
garments (leotards, leggings, swimwear, tight tops) have a guide of their own, `close-fitting.md`.

Library: `scripts/meshlib.py` (`import meshlib as ml`). Worked examples:
- `tools/create_dorothy_boots.py`: an SDF solid sampled in rings, a clipped shell, a swept sole with
  tagged bands, straps and hardware settled onto it, laces laid over everything, landmarks for the
  photo solve.
- `tools/create_dorothy_stockings.py`: leg rings cast off body sections, a cuff with chord checks.
- `tools/create_dorothy_shorts.py`, `create_dorothy_corset.py`: rings round the pelvis and torso
  from section hulls, turned edges with facings, tacks into body folds.
- `tools/create_dorothy_vest.py`: a panel laid out on a skin chart and filled with Coons patches.
- `tools/create_dorothy_hardware.py`, `create_dorothy_stocking_bows.py`: belts, loops, domes and
  ribbon bows on cloth.
- `tools/create_aerobics_leotard.py`: skin-tight cloth on two charts, rested on smooth envelopes.
- `tools/create_aerobics_sneakers.py`, `create_aerobics_legwarmers.py`, `create_aerobics_sweatbands.py`:
  raised overlay panels and a swept cupsole, scrunched knit rolls, headwear fitted to many heads.

## Why generators

- **Iteration is a constant change.** "The collar is too low", "the strap sits too far back": each
  becomes a number, a rebuild, the checks and a render, in a minute or two. Hand edits don't survive a
  change underneath them.
- **Every later stage reruns.** Skinning, UVs and textures are scripts that read the pieces, so a
  rebuilt mesh flows through without hand work. Keep face order stable for a given set of constants:
  later stages rely on it (left faces first, sole bands by station).
- **Numbers carry their source.** Write where each constant came from next to it: a body measurement,
  a photo ratio with its pixels, an example mod's mesh, or "my choice". When you show the user, say
  which numbers are yours, and treat them as yours until the user confirms them.

Hand modelling in the user's Blender is still fine for one-off shapes. Name it, keep its faces facing
out, and run the same checks.

## Script conventions

One script per piece or per group of pieces that are built together: `tools/create_<outfit>_<piece>.py`.
- Run headless: `tools\bin\blender.cmd --background reference\game\workbench\<outfit>.blend
  --python-exit-code 1 --python tools\create_<outfit>_<piece>.py -- [--save]`. Read arguments after
  `--` with `sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []`.
- Replace the piece's objects (`ml.make_object`) and change nothing else. Save only with `--save`, so
  a dry run is free.
- Print results as `OUT ...` lines (triangle counts, offsets, crossings, clearances), so a run can be
  filtered with `Select-String OUT`.
- Rebuilding drops the piece's weights and UVs: rerun the skin and UV scripts after it.
- Layers go inside out: legwear, then briefs or shorts, then the torso, then what goes over it, then
  hardware and trims. Each script reads the layers already built under it.

## Building blocks

All coordinates are world space in metres. In the workbench HUM_F faces +y (the toes point to +y),
+x is the body's left and +z is up.

**Rings round a body part** (stockings, shorts, corset, boot shafts). Take horizontal sections of the
body (`ml.BodySections(body).section(z, xlim)`), find an axis (`axis(z)`: the centroid of the convex
section), and cast rays from it at angles `ml.pdir(psi)` (0 back, 90° left, 180° front). End each ray
at the section's convex hull (`hull(z)` with `ml.ray_poly`) for taut cloth that bridges grooves, or at
the section itself for fitted cloth, then add the offset. Join rings into quads, columns at equal arc
length round the outline rather than equal angles (equal angles bunch on a flat side). A hull's long
straight edges show as facets on a snug cuff. Averaging the radius round the limb (±8°) removes them but
dips under the bulges (lining 2.4 → 1.1 mm off the skin): raise it back to the hull wherever it fell short,
then smooth lightly (±4°; 1.8 mm).

**Scrunched rolls** (leg warmers, slouch socks, pushed-up sleeves). Even, round rolls read as stacked tyres.
Three changes make them read as scrunched knit (`tools/create_aerobics_legwarmers.py`, `creases`, `floor`,
`bump`):
- each crest sits low, a third of the way up, with a long gentle upper slope and a round turn-under, so it
  hangs over the crease below;
- the creases wave round the limb (once, twice and three times round, keeping 40% of a roll between
  neighbours);
- each crease's floor rises over part of the limb, to 0.72 of the shallower roll beside it, so rolls merge
  and part.

Put a row of vertices on every crease (rows in each roll's own 0–1 coordinate), or creases alias between
rows. A tube built as a radial field over (angle, height) can't cross itself.

**Shells relaxed along fixed rays** (shorts with legs, anything that must bridge a cleft and a crotch).
Keep each vertex on its own ray and relax only its distance along it (an umbrella step on the
height field, then push out of the body). This is how `create_dorothy_shorts.py` v2 fits. Lessons
from it (2026-11-18):
- Cap the step per iteration (3 mm). Where a ray runs nearly tangent to the skin (under the crotch,
  the inner thigh), a small change in offset moves the vertex a long way, and an uncapped 20 mm step
  crumpled the faces there.
- Rows where the rays stay near tangent need a second pass that relaxes in 3D, with collision. Push
  any vertex still inside out along the skin normal, then untangle: a face whose normal disagrees
  with its vertices' mean normal (dot < 0.3) is folded, so move its vertices to their neighbours'
  centroid. Folds collect in the gluteal cleft.
- Where a leg opening meets the body ring, the hem's column angles bunch at the seam corners and
  cross. Space the columns at equal arc length on the hull, blend the hem angles toward the top
  ring's arc length, then smooth the angle steps round the ring.
- Next to a turned edge, set the target offset by distance up the column from the hem (the facing
  depth plus 2 mm), then blend to the body offset. A layer worn outside the hem (a frill) otherwise
  ends up within a millimetre of the facing.

**Panels on a skin chart** (open garments: a vest, a bolero, a skirt panel). Key the outline on 3D
body points where the edges must land, not on guessed angles. Map them to a chart (angle round an
axis, height; above the shoulder, fan the rays up from a point on the axis instead), run a spline
through the keys, `ml.resample` each edge to its count at equal arc length, and fill with
`ml.coons(bottom, top, left, right)`. Cast each grid point back onto the skin and offset it. Even out
rows, then columns, at equal arc length, skipping any pass that would fold a quad.

**Solids sampled in rings** (boots, gloves, anything closed and sculpted). Describe the solid as a
signed distance (blended profiles, a toe box, a heel) with bounds on every axis, march rays from a
spine to its surface, and clip the shell exactly at a cut line (vertices within a snap distance moved
onto it). Close ends by fanning ring planes about a hinge, not with a pole.

**Profile sweeps** (soles, welts, waistbands, belts, piping). Sweep a 2D profile along an outline
offset with mitred corners. Tag each span of the profile (`Part.add(..., tags=...)`, written as an INT
face attribute) so the UV and texture stages can find a band: Dorothy's sole has welt, rope, stripe
and outsole tags. Evaluate every profile height at the point's own (x, y), not its station's: where the
top line rises fast (toe spring, 0.3 mm per mm), a footbed edge 2.5 mm under the upper stood 0.4 mm over
the line and crossed it. Offsets that vary slowly (a sidewall's flare) can stay per station.

**Overlay panels with a real step** (leather laid on leather: a toe cap, mudguard, quarter, yoke or patch).
Model them on the shell itself. Define the panel as a scalar field on the surface, negative inside; a smooth
minimum joins several shapes into one panel with rounded corners. Cut every face along its zero line, moving
a crossing within 12% of an edge's end onto that vertex so no slivers form. Offset the inside faces along
the vertex normals, and add a wall of its own vertices along the edge, so both sides render hard. Only the
walls cost triangles (146 quads a shoe), and the panel can't cross its shell. Keep raised vertices on an
open bottom edge on that edge's line (`split_field`, `raise_panel` in `tools/create_aerobics_sneakers.py`).

**Turned edges.** A hem, collar or armhole turns inward: a rounded edge ring, then an inset facing a
little way back inside. Build the facing as an inset copy of the shell faces along the edge, winding
reversed, split on the same diagonal as the shell quad above it. Offset it along the garment's own
normal, not the body's.

**Straps on a surface** (facings, belts over cloth, boot straps). Give each section three points across
(an 11 mm chord across a curved vamp dips 0.4 mm into it), then `ml.lay_strap(secs, trees, thick)`:
stations whose faces still cut something are lifted and the strap rebuilt. A large settle lift means
the path is wrong, not the strap. Free straps (a pull tab, a buckle prong) use `ml.box_strap`.

**Rigid hardware** (buttons, studs, eyelets, rivets, hooks, plates). `ml.dome`, `ml.lathe` and
`ml.slab` stand `LIFT` (0.25 mm) above the highest surface under them, found against `ml.tree_any` of
what they sit on. `dome(settle_axis=True)` takes its axis from the surface's mean normal under it, so
it stands upright on a curved panel. Never sink hardware into cloth: the export joins everything into
one mesh and sunk parts count as self-intersections.

**Cords** (laces, drawstrings, piping, ribbon edges). `ml.tube` along stations on a path over the
surface: sample the surface densely, put each station on the highest surface under it plus clearance,
then settle segments that still cut something. Lay cords in the order they cross (lower strands
first) and test each against everything laid before it.

**Bows and ribbons.** Lay the ribbon's width along the loop's sides so it reads as a flat band; stack
layers along the strap; start tails inside the knot (docs §2, "Ribbon bows").

**A thin part that shows in front of a bulkier one: move the thin part out.** A shoe's tongue had to stand in
front of a leg warmer's bottom. Squeezing the warmer behind the tongue read as a pinch in five trials,
whatever the ramps or the lean. A padded top of the tongue's own, standing on the collar and flaring
12 mm forward, needed no squeeze: the warmer gets an allowed radius from rays out to the top's back face,
widened as a cone, with a smooth minimum on it, and its rolls stay whole (0 crossings;
`tools/create_aerobics_sneakers.py` `build_flap`).

**Headwear** (headbands, circlets, hats). A rigid piece on `Head_M` is worn by every head of the races its
fit reaches: for HUM_F, 31 female heads (human, elf, half-elf, tiefling), whose skulls match from the
temples back and differ by a few mm over the brow. Larian's own circlet and headband sink into every one of
them, so the inner face may sit inside the skull; what must not happen is skin coming out through the outer
face. Fit the inner face a little off the median head, push it out only where the largest head comes near
the outer face, and accept a few mm of gap on the smallest. Sample heads by ray casts against their
surface: the largest vertex in a window is noisy where vertices are sparse. Smooth with the floor
re-applied each pass, or the smoothing pulls the band into bulges (`tools/measure_aerobics_heads.py`,
`create_aerobics_sweatbands.py`; aerobics plan §14). Some hair clips through it; the user accepts that on
an optional piece.

**Panels that hang off the body** (open vest or jacket fronts falling off the bust, a skirt over the
hips). A membrane relaxed onto the body follows its contour; real cloth bridges from the high point
and hangs. `tools/create_dorothy_vest.py` (`OPEN`, 2026-11-19) does it in two steps:
1. Recut the panel's free part to the hung shape: below each column's high point, move it part of the
   way to plumb and out a little at the hem, fading toward the seam it joins. This is the cloth's new
   rest shape.
2. Settle that in Blender cloth (pinned above the free part) against one collider: an envelope of the
   outermost skin or under-layer along the generator's own rays, a few tenths of a mm out. Then push
   anything still too close out and mirror the half.

Why both steps: the cloth keeps its edge lengths. A narrow panel joined by a short seam (the vest's
50 mm hem) can only swing out when dropped, not hang forward, so the hang must be in the rest shape.
Blender 4.5 ignored `rest_shape_key` for this, so the recut is the mesh itself. Two collider traps
(failure-modes.md): thin garments as colliders let the cloth through them, and an envelope whose faces
point inward throws the cloth through. Check each envelope face against the outward direction from
the body axis and flip it if most face in. Afterwards check: determinism (two runs agree), no folded
faces, no crossings, and that the switch off rebuilds the old mesh exactly.

## Symmetry: left first

Build the left half (x > 0), then `ml.pair(left)`: all left faces, then the same faces mirrored with
their order kept and their winding reversed. Stage 5 copies UVs face by face from left to right
(`uvlib.mirror_uvs`), and stage 6 bakes the left half only. When the two sides of the body differ
(legs aren't exactly mirrored), build each side in a side-local frame (x mirrored for the right) and
mirror the result back, keeping the face order, as `create_dorothy_boots.py` does.

The right side splits its quads along the other diagonal: always place and test against
`ml.tree_any` (every fan of every face), never one split.

A ring-built piece (`ml.dome`, `ml.lathe`) takes its ring's start and direction from a frame of its
axis, and that frame doesn't mirror. On the right side pass `handed=-1` to `dome`: its ring then runs
the mirror way, so face k mirrors the left's face k. Without it the right buttons of the Dorothy
garters failed the mirror check (2026-11-18). Check every pair: each right face's normal, mirrored in
x, must agree with its left face's.

## Checks after every rebuild

Print these from the generator itself, and fix them before showing anything:
- **Crossings:** `ml.crossings({name: ml.world_mesh(obj, triangles=True)})` returns self crossings
  per piece and crossing pairs between pieces, on the exporter's triangles. Gate: zero, apart from
  documented contact.
- **Clearance:** `ml.clearance(verts, tree)` to each layer underneath and to the visible body
  (minimum mm and where). Layers 1–2 mm or more apart; hardware 0.25 mm off its surface.
- **Offset from the skin:** `ml.skin_offsets(verts, body_tree)`: 4–7 mm for cloth, negative only
  under a masked region.
- **Coverage:** assert that the garment covers what it must, with a ray from in front of the body
  feature. The Dorothy corset checks HUM_F's nipple (docs §1 body landmarks), which a review once
  showed above a neckline keyed to the breast's most forward point.
- **Footwear:** the lowest point at z 0 (the ground).
- **Triangles:** report per piece and in total. No self-imposed limit: match the reference, and cap at
  the largest comparable item in `docs/third-party-mod-study.md` (Phantom's camp-body item 68,968;
  Phantom's boots 61,544; the qmdrss dress about 43,600 for all its HUM_F pieces). Say which example
  you capped at. Watch the exported vertex count too: the item is one mesh, and above 65,535 vertices it
  needs 32-bit indices, which this pipeline hasn't tested.
- **Landmarks** when matching a photo: `--landmarks=<json>` writes named model points for
  `photo_match.py solve` (reference-matching.md §5).

Then run `scripts/check_garment.py` on each piece for faces turned toward the body (deliberate inner
rims excepted) and degenerate faces.

## Review and gate

Render a review sheet: a per-outfit `tools/render_<outfit>_review.py` (Dorothy's takes `--pieces`,
`--tint`, `--heat` for an offset heat map, and `--panels` for front, back, side, three-quarter and
close-ups). For a reference image, add the overlay and side by side from the solved camera.

Gate: zero crossings, clearances and offsets in range, the check script clean apart from explained
warnings, and the user has seen the sheet and approved it. Save the workbench (`--save`) only then,
and before skinning.

## Pitfalls

`docs/outfit-art-workflow.md` §2 lists them by garment. The ones that recur:
- Projecting every vertex to its nearest skin point folds fabric into hollows. Bridge them.
- Measure clearance from an under-layer along the vertex's own ray (outermost hit plus the gap), not
  to the nearest point: that misses a layer seen edge-on.
- Don't Laplacian-smooth a grid inside a concave outline; respace at equal arc length instead.
- Mesh chords cross where curves don't: check at the mesh's own vertices and chords, against every
  split, and ray-cast the body's section where a ring passes a long body edge.
- Raising resolution can expose sampling faults a coarse mesh stepped over (failure-modes.md).
- Don't cap a strap or slab end with one n-gon across several points: Blender triangulates it into
  zero-area slivers along the straight edge (`check_garment` FAIL, and folded provisional UVs). Use a
  row of quads, one per gap, as `ml.strap_n` now does.
- To lift hardware off a surface, lift along the normal of the nearest surface under it, turned to
  the part's side, with the part as one solid. The mean of a closed part's own normals is close to
  zero: lifted along it, a garter clip plate went 1 mm into its own button. Take a floor only from
  vertices above the surface; one beside a strap's edge reads as "under" it.
- To lift one layer off another, taper the lift by distance in space (about 8 mm [mine]), so stacked
  layers and separate keeper loops lift together. Lifting only crossing faces, or tapering over mesh
  neighbours, folded facings into themselves (`other-bodies.md` §4).
- A piece that bridges between two body parts (shorts at the crotch) can pinch its own halves
  together. Check its gap to its own other half, not only to the skin.
- A generator that reads another piece's live mesh couples the two. `create_dorothy_boots.py` shapes
  its shaft from `DOR_Stockings`. Rebuild the stocking and the next boot run gives different boots, with
  new face order, weights, UVs and textures. Once the reading piece is finished, save the input it
  reads to a data file. Point its generator at that file, and prove it rebuilds the same mesh.
