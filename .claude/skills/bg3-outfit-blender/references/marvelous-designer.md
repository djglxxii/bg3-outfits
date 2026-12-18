# Sewing and draping in Marvelous Designer: when, how to drape, how to bring the drape in

Marvelous Designer (MD) is the tool built for making a garment as a real one is made: flat pieces drafted from
measurements, sewn, put on a body and settled by the fabric. It is not required: use it only for a garment with no real
reference clothing to start from (drafted at stage 2b, `pattern-drafting.md`) and for a tube whose folds are the look.
The user, 2026-12-04: "MD isn't required, I think it should only be used when we have no real reference clothing." Its
folds read as cloth: uneven, stacked, each one different. A bunched tube has passed in game this way; a jacket failed,
by how it was made, not by the tool (§1); the same jacket made from an example's pattern passed on Body Types 1 and 2
(§9). This guide says how to drape, and the checks a drape needs before it is a game
mesh. The tool's quirks (the md-mcp bridge, API calls, what blocks) are in `docs/drape-tools.md`. The full record:
`docs/developer-handbook.md`, 2026-12-03 "Bunched tubes" and "Bunching a tube in Marvelous Designer", 2026-12-04 the
Kunoichi top entries and "No drafting layer"; `docs/validation.md`, "Pop Princess Marvelous Designer warmers 1.0.0.8"
and "Hello Owlie jacket from Marvelous Designer, 1.0.0.7".

**When something goes wrong in MD, look it up before trying again:** `failure-modes.md`, "Marvelous Designer", lists
each problem already met by what you see (the bridge and solver, sewing, placing, draping, measuring, bringing in),
with its fix and the rows still open. Add a row there when a new one is solved. A drape that doesn't fit: §10
first, before any setting is changed.

## 1. Choose the route by what the garment is

- **First, real reference clothing.** When Larian's or a well-made mod's garment has a similar shape, cut it and
  change as little as the design needs (`modelling.md`, "Start from a garment the game already wears"); MD is not
  used. Dragon Officer's dress (Larian's doublet) and Hello Owlie's jacket (Larian's coat) passed in game that way.
- **No real reference clothing: draft it, then sew and drape it here** (tops, dresses, skirts, trousers, jackets,
  a collar sewn to a neckline). Draft the pieces first (`pattern-drafting.md`), build and sew them by API (§8), drape on
  the body in the game's rest pose, look at it alone, then on the body. Changes go into the pattern, then drape again.
- **Folds that are the look, on a loose tube held at one end:** the same tool, with folds made by length between two
  stops (§3). Leg warmers, slouch socks, pushed-up sleeves, scrunched cuffs. The Pop Princess warmers passed in game on
  their first drape (1.0.0.8, the user: "They look absoltuely perfect. Don't change a thing."), where three hand-built
  versions had each needed rounds of review.
- **Why the Hello Owlie jacket failed, and what not to repeat.** Cut as panels and draped in A pose, it passed every
  check at rest and was "a complete total mess" in game (1.0.0.7): 39,005 triangles of real wrinkles made with the arms
  out, skinned to arms-down, crossed themselves 3,360 times in the idle against 360 for the jacket cut from Larian's.
  The user, 2026-12-04: moving away from MD after it "was due to not understanding how to use it properly". The faults
  were the method: panels traced from a shape, not drafted; draped in one pose and skinned in another; unlined
  sleeves on a one-sided shader. Drape in the pose you skin, give the cloth its thickness, and keep the wrinkles that
  only an arm pose makes out of the mesh (the normal map carries fine wrinkles, `folds.md`).
- **Larian's mesh stays a route** when an existing garment fits the design closely: it brings a cut, walls, weights
  and UVs that already work in the game's motion (`modelling.md`, "Start from a garment the game already wears"). Its
  shape is also a good source of numbers for a drafted block.
- **MD is also a construction check:** a collar cut in one with the front stands until its roll line is pressed;
  fabric decides the hang (`modelling.md`, "First: what object is it?"). Judge a drape by how it hangs, not by its
  distance from the picture.
- **What a drape won't make: small, tight forms made by tying or gathering** (a knot, a bow, a ruffle). A cravat's
  knot took nine drapes over four constructions and none read as a knot: a flat cover hung as a flap, a tube read
  as a sausage, a ring drawn tight made a smooth sleeve, a padded form gathered but pulled the band up the collar
  by 7-26 mm. Larian's jabot already had the folds. Look for such a piece on a game mesh
  (`modelling.md`, "Finding a game garment by the item's name"); MD makes the plain panels round it.
- **Not Blender's own cloth for bunched knit.** A tube dropped onto the shoe with the Y2K jeans' settings crumpled into
  1-2 cm wrinkles clinging to the shin; a stiffer second round was still moving 18-46 mm a frame after 20 minutes
  (handbook 2026-12-02, "Slouched knit rolls are an object, not a cloth drop"). The jeans' stacked hem worked because it
  was a wide tube resting on the shoe, not a thick tube buckling under its own length.
- Hand-built rolls stay the fallback where MD is not available (`modelling.md`, "Scrunched rolls"; the Aerobics warmers
  passed in game that way).

## 2. Fit what is under it first

The drape is made over the limb as it is worn: the skin piece, the sock, the shoe and their weights. Finish those before
draping. A later change to any of them means a new drape. `tools/md_tube_drape.py avatar` exports one side of the worn
limb and the body above it from the workbench, and prints the room round the limb's axis at each height.

- **For a jacket or coat, the target is Larian's, and the bare body is the wrong form to drape on.** Its fronts
  run straight across the bust (21 mm off the skin at the centre, on or inside the bust points), stand 8-10 mm off
  6 cm under the bust instead of turning in, stay 4 cm clear under the armpit, and carry sleeves that are plain
  tubes with painted folds, on edges of about 18 mm [measured on Larian's garments, rest pose] (`docs/developer-handbook.md`, 2026-12-18, "What Larian does at the bust, armhole and neck";
  `close-fitting.md` §2 and §4, `modelling.md`, "One garment over another"). Untested by us: drape the body of the
  jacket over a form with the bust bridged and the under-bust filled to those numbers, with the torso masked;
  build sleeves, collar and lapels by construction; bring the drape in at the body's density, not the solver's.
- **A drape copies the layer under it.** At 3 mm collision distance a waistcoat took its shirt's asymmetry (armholes
  2.1 mm apart at the median, 6.8 at worst, where the game shirt was 7.2 mm off its own mirror) and the flat strips of
  its back. Before draping over a generated or game layer, check that layer's symmetry and smoothness where the new
  garment will rest.
- **Judge left against right by mirroring one onto the other,** not by fitting a target shape. An armhole need not be
  a true oval (the user, 2026-12-09); two holes that differ are suspect.
- **Put everything the garment will touch in the avatar, and check each layer before choosing the spacing.** A
  drape that cleared the shirt crossed the belt in 92 pairs at the hem. Lower spacing (avatar 3.00 to 0.55 mm, cloth
  0.75 to 0.50) brought the chest in and added crossings with every layer (shirt 98, collar 231, belt 563): fix the
  fit in the pattern, not in the spacing.
- **Pad a hard edge in the collider, and measure against the real piece.** Cloth faces crossed a belt's edge with
  their vertices still outside. The upper 12 mm of the belt's collision copy, padded up to 1.7 mm up and 2.1 mm out,
  cut the crossings from 97 pairs to 26. Finer particles did not (8 to 5 mm: 25,317 to 64,707 triangles, 70 pairs).

## 3. Make the folds by constraint, not by gravity

A bunched tube's folds come from length held between two stops, not from weight.
- **The tube:** straight, round the limb, cut open down the back, in three stacked pieces: a band (frozen in MD, the
  elastic grip), an upper piece and a lower piece (`md_tube_drape.py tube`). Place it by import, not by MD's
  arrangement points (a single-limb avatar has none).
- **The drape:** sew the back seams and the two cross seams, freeze the band, put the fabric on and settle, then
  lengthen the lower piece past 100% (`md_tube_drape.py drape`), so it must fold between the band and what stops it.
- **The path decides the folds.** Step up to the final length (100 → 160 → 220 → 280%), settling at each step. Going
  straight to 280% gave other folds (12 mm apart on average, the same envelope). Runs are not repeatable: keep the OBJ the
  user picks; a rerun is a new drape.
- **Collision thickness sets how chunky it is.** 2.5 mm gave a thin scrunch in the bottom 8-10 cm that read as a sock;
  10-15 mm stacked fat rolls over the lower half. The length factor sets how much it bunches.
- **Starting values** (the warmers' pick, C) [agreed]: low-gauge knit, width 85% (it grips the calf), particle distance
  8 mm (MD's 20 mm lets the limb show through and forms no small folds), collision thickness 15 mm, lower piece 280%,
  the CPU solver. The rib preset behaved like jersey and slumped.
- **Let the user pick from a sheet.** Factors across, thicknesses down, each textured with the garment's own maps
  (`projects/pop-princess/review/md-warmer-trial-textured-v1.png`). Two rounds were enough here.

## 4. A pair that isn't a mirror copy

The user liked the warmers but didn't want one copied from the other. Drape the second side again by another lengthening
path and mirror only that drape (`tools/pop_princess_md_warmer.py --drape-right=`); the first side and its weights stay
byte for byte. Each drape takes about 20 s. Of four paths to 280%, 100 → 130 → 200 → 280 kept the stacked rolls with the
big roll moved; 190 → 280 bunched lower and flared; two crossed themselves too much to clear and were dropped. The band
and upper piece hold the top the same (17 cm), so the pair still match where they should. Render the candidates beside
the installed pair from the front, back and side before picking: one looked different only from behind
(`projects/pop-princess/review/warmer-right-drape-candidates.png`). Passed in game, 1.0.0.19: "The warmers look good in
game."

## 5. Bring the drape in

An item script reads the picked OBJ with `scripts/mdlib.py` and calls its steps in this order: `read_obj`,
`pattern_uv`, `drape_object`, `thicken`, `fix_thick_uvs`, `snap_uvs`, then `mirror_x` and `join_meshes` for the other
side, `keep_off`, `lift_over` and `step_back`. `tools/pop_princess_md_warmer.py` is the worked example: it keeps only
the warmer's own numbers (pattern sizes, the rib repeat, clearances), its paths and its hand-off into the item; its output was the same byte for byte before and after the steps moved
into the library (2026-12-03).
- **UVs from the pattern** (`pattern_uv`). MD's OBJ UVs run round each piece and along it, at unequal scales (about 0.0135/mm across,
  0.044/mm along on the warmer). Map each piece's UV box onto its pattern size in mm (width times its width shrinkage,
  height times its height shrinkage); never guess the axes from the box's aspect. Stack the pieces as one island and make
  the circumference a whole number of the material's repeat, so a rib meets itself at the back seam.
- **Weld, smooth, thicken** (`drape_object`, `thicken`). Weld at MD's seams (sewn vertices sit exactly on their partners), smooth (0.5 × 3 rounds
  here, as in the approved render), and give it thickness with Solidify (10 mm here).
- **Dent check on every import** (`mdlib.check_dents`, rule in `dentlib.py`). `thicken` runs it, so an import that uses
  `thicken` prints `DENTS` lines for any spot on the dense drape that stands 2.5 mm or more [mine] out of line with the
  cloth round it. Imports that thicken with `meshlib.thick_sheet` (the made top, the skirt: there is no one shared
  import entry, each item script builds its own object) must call `mdlib.check_dents(obj)` on the finished object, and
  again after any step that moves vertices. Why: MD left a 5.5 mm dimple at a dart's foot in the Harlequin BT2
  waistcoat that only the game's moving highlight on glossy cloth showed (2026-12-10). Fix a real one with
  `tools/smooth_harlequin_m_waistcoat_dimple.py`'s method (a normal-only Laplacian step, fading to nothing at its
  rim). Also look at `tools/render_raking.py` close-ups of the piece before the first in-game look.
- **Mirror before clearing** (`mirror_x`, then `keep_off`). Clear both sides off what is under them afterwards (2.5 mm [mine]): cleared on one leg and
  then mirrored, the other warmer crossed its sole and upper by 5.4 mm, because the shoes aren't exact mirrors.
- **Lift over small hardware by its height** (`lift_over`). A buckle's corners reach between the drape's vertices: a 6 mm margin off
  its faces still left 24 crossing pairs; lifting over its footprint to its own height + 2.5 mm cleared it.
- **Weights from what it sits on:** the limb piece's weights, rigid with the shoe where the shoe is rigid
  (`skinning.md`).
- **A garment of several sewn pieces is thickened differently** from a tube (§8, "Bring it in"): weld it into one
  sheet and give it thickness per vertex with `meshlib.thick_sheet`, not a Solidify per piece.
- **Once approved, the drape's surface is not remodelled.** Seams, darts and bar tacks are painted (`modelling.md`,
  "Draped from a pattern").

## 6. Six checks a render never shows

Each of these stopped the warmer at a gate, not in a picture:
1. **Solidify's inner wall is UV-folded** (`fix_thick_uvs`): it copies the outside's UVs onto reversed faces (17,610 folded). Tag it with
   `material_offset` (material slots must exist first, or every index clamps to 0) and mirror its u across the island.
   The rims get no UV area: step each rim's outer corners into the island by the thickness (stepping the inner ones
   folded all 420).
2. **Stacked rolls cross at rest** (`step_back`) after smoothing and thickness (8 pairs): step each crossing triangle's corners back
   along their own normal, 0.3 mm a round, until none cross (11 rounds here). A drape that needs more than about 30 rounds
   has crossed too far; drape again by another path.
3. **Snap UVs to a 1/2^20 grid** (`snap_uvs`). Two corners at an MD seam had u one float step apart; LSLib merged them in its packed
   format and left the indices pointing past the end (`failure-modes.md`, "Divine and the builder").
4. **Leave unused texels see-through** on an alpha-tested shader: a new map filled solid fails the builder's gate.
5. **Count the cost and pose it beside what it replaces.** The warmer pair cost 35,640 triangles (the item 76,584 →
   89,824; distance versions 25,358 / 16,783 / 12,176). Offline, the drape crossed itself in about as many frames as the
   rolled warmer but in more pairs (run 611 against 142), and the bulkier left warmer brushed the right shoe in four
   frames. None of it showed in game. Report such counts, then judge the drape in game: don't rank drapes by them.

6. **Loose cloth inside the body's tape line** (`hull_depth`, reported by `measure_drape`): a hanging piece, or the
   channel or waistband it hangs from, more than 5 mm [mine] inside the body section's convex hull follows a contour it
   should bridge. Build supports on the hull, not a distance off the skin (the Kunoichi skirt's channel, drapes c and
   d: 17.6 mm inside, then 0). Use an avatar without the arms for this check.

## 7. Maps for a drape

A straight tile of the material along the pattern's own UVs (`tools/pop_princess_md_warmer_maps.py`): the rib's rows
aligned by their phase and averaged, each row levelled, mirror-tiled with the normal's Y negated in the mirrored rows.
Averaging the rolled warmer's curved island without aligning blurred the rib away. A knit's own rules are in
`texturing.md` §2, "A pattern round a ring closes on its seam".

## 8. A drafted garment: build, sew, drape (MD 2025.2)

What the Kunoichi top (2026-12-04) and the warmers taught about putting a drafted pattern into MD. The Kunoichi top
1.0.0.3, drafted by moulage and draped this way, was seen in game on Body Type 1 with placeholder maps: "resting on the
body rather than being ... "painted" on" (`docs/validation.md`, "Kunoichi Outfit: the top made to measure, 1.0.0.3 seen
in game"). The steps are in `scripts/mdsew.py` (plain Python, through the md-mcp listener: `build_plan` and `BUILD`,
`PLACE`, `sew_by_position`, `SIMULATE`, `measure_drape`); `tools/kunoichi_md_made.py` is the worked example, with only
the top's pieces, seams and settings. Add each result here.
- **Build the pieces from the pattern, not from a mesh.** `patternlib` writes each piece's outline in mm with its
  edges named (`pattern-drafting.md` §4); the MD script makes each piece from those points with
  `CreatePatternWithPoints` (`patternlib.md_outline`, `mdsew.BUILD`): type 0 at the corners and type 2 (spline) every 4 mm
  between gives exactly one line per edge, numbered from the first point, so the seams can be named by their corners.
  Don't build a piece by importing its pattern and tracing its UVs: the tracer splits edges at points of its own,
  differently on a piece and its mirror (a 507 mm edge as 488 + 18.5), and a shell flattened from a surface traced to
  the picture is not a draft: that was 1.0.0.2's fault.
- **Putting it on: import for the place, sew by position.** A created piece has no 3D place until the avatar's
  arrangement points or a simulation give it one, MD 2025.2 has no call that sets it, and an avatar cut above the hips
  gets no arrangement points. So import each piece where it was drafted (`ImportObjectType = 2`,
  `bTrace2DPatternsUVMap`): MD keeps the draft's own 2D frame (mm, same origin) but makes the piece 0.7% smaller and
  splits edges at points of its own. Sew each drafted seam as the runs of traced lines along it, paired by where they
  lie (0..1 along the seam); the 2-5 mm bits left at corners stay unsewn. Where the tracer split one side badly, make
  that piece `SymmetryPatternPiece` of the other: the mirror lands in the mirrored 3D place, with the same splits.
- **Place each piece at its cut size, clear of the body.** The traced import scales a piece to the size it is placed
  at in 3D. A piece cut wider than its seam (to gather) but placed with its edge on that seam comes in shrunk to fit,
  the gather is gone and no traced run matches the seam's length, so nothing sews: the Kunoichi skirt's panels came in
  5.4% and 9.9% small and fell to the floor (drape b). Placed full size, the gathered edge standing out from the seam
  about the body's axis, the import was within 0.6% and the seam gathered it (drape c). A piece placed through the
  body comes out drawn into its hollows: keep every point at least 12 mm [mine] off the body, so the piece starts
  where it will hang, across the hollow. Clear means clear of all the body between the point and its seam, not
  only the body at the point's own height: a gathered back panel placed clear at each height still sank 17-25 mm
  into the seat cleft on its way to the seam (Gladiatrix mini, drape a). The importer can still rescale a piece (+6.15% on the ungathered back):
  `mdsew.shrinkage` reads each piece's scale, the drape sets it back, and `sew_by_position` matches the traced lengths
  at that scale. Evidence: `tools/kunoichi_md_skirt.py`, `projects/kunoichi/review/skirt-md-c.png`.
- **Sewing joins whole lines only** (no `AddSeamlinePairGroupPartial` in 2025.2, so no one-line-to-three sewing
  either), and an outline splits into lines only at corners. Put a corner wherever a seam starts or stops; a side edge
  that runs smoothly into the armhole is one line, and a 6 mm step made it two. Where a seam sews only part of a
  straight edge, mark its end with a notch in the draft: the tracer splits a line at a notch (`true_outline(...,
  notches=)` in `scripts/patternlib.py`). The other way round, a corner you didn't mean splits a line you need whole.
  A channel built on the body's convex hull got corners where the hull leaves the seat to bridge the cleft; its seam
  traced as three lines and the half-skirt's one top line could not sew to them. Smooth such an edge along the angle
  (a running maximum over half the width first, so it stays outside the hull, then a Gaussian of 6 degrees [mine]),
  give any rise a smooth profile (`RISE*max(0,-sin a)**2`; plain `max(0,-sin a)` kinks at the sides), and unroll a
  leaning band triangle by triangle so its cut is its placed size (area 0.996-0.998; a straight strip was 0.92-1.22).
  Evidence: `tools/kunoichi_md_skirt.py` (`smooth_deg`, `lift`, the channels' unroll); drapes g12 and h sewed
  99% and 100%.
- **A wrap's overlap runs over the hem and is caught in it.** The outer band of a wrap runs down over the other side's
  hem band to the garment's bottom edge and is sewn along that hem band's bottom edge, as a maker catches it in the
  hem binding. Stopped on the hem band's top edge it read as two halves (the user: "the top half needs to completely
  overlap the bottom"); left free at the bottom, its end curled out at the side (Kunoichi drapes b, c, d). Check each
  drafted band by its flat length: a band trimmed along a hem that falls toward the back ran on round the side (+25%);
  a pchip curve held constant past its last key and the band went vertical (+12.5%); a line drawn past the form's side
  edge where the body narrows jumped round the side. Cut a band's end level, and clamp a drawn line inside the form's
  side edge. Evidence: `tools/kunoichi_md_pattern.py` (`band_on_form`, `lap_on_hem`), `tools/kunoichi_md_made.py`
  (`seam_spec`), `projects/kunoichi/review/wrap-d-clay.png`.
- **A skirt hung from a channel.** Gather a full skirt; flare a half-skirt that hangs off the seat instead, because a
  gather puts its folds just under the channel, where the seat pushes them inside the tape line (§6). Ungathered, an
  annular sector needs a flare (hem over top) of about 1.32 or more for its hem to clear the hips [measured]; at 1.35
  the dip under the channel fell from 10.4 to 8.7 mm. A deeper channel holds the top edge flat over a deeper band:
  30 mm instead of 20 [mine] left 6.0 mm over 4 points (drape f). When the waistline rises at the back, cut the back
  longer by the rise at each angle so the hem stays level (`docs/garment-review.md`). Evidence:
  `tools/kunoichi_md_skirt.py` (`back_gather`, `back_flare`, `channel_mm`), `projects/kunoichi/review/skirt-md-f.png`.
- **Find the lines by where they are, not by number.** `GetPatternInputInformation` gives each line's ends in 2D; match
  them to `patternlib`'s named edges by position. Never try mirrors to match: a near-symmetric piece matches a mirror as
  well, and the Kunoichi panels were sewn to the far end of the back piece (stretched 30-40%, slumped).
- **What is held must be held.** Panels hung from the neck alone slid off the bust; freeze what holds the garment in
  place (a laced band, a waistband on the hips) or sew the panels to something that is held.
- **Tension is in the pattern.** A panel meant to be pulled taut is cut shorter than the body (negative ease) in
  `patternlib`; as a quick test, `SetHeightShrinkagePercentage` / width shrinkage below 100% does the same. On the
  Kunoichi panels 4% left folds, 8% none above the band, 12% stretched the armholes. Carry the picked value back
  into the pattern's numbers.
- **The avatar needs what stops a strap:** HUM_F's mesh ends at the neck's base; give it an outward-facing neck and a
  closed head, or a strap rides off or is pushed inside.
- **The pose.** The avatar is the body in the game's rest pose. Sleeves that need arm room are draped with the arms
  where the game's rest pose has them; a garment draped with the arms raised and then lowered keeps folds the
  skinning can't undo (§1).
- **Cost:** two bodice panels at 6 mm particles came to about 9,900 triangles; a 600-frame settle takes about 6 s on
  the CPU solver. The made top (satin, 5 mm particles, hem and back bands frozen as laced, her left panel over her
  right) settled by frame 100.
- **Look at it alone, then on the body,** and measure it as `pattern-drafting.md` §7 says. MD's render styles 0-2
  colour each piece its own way and ignore the fabric's colour; style 3 is see-through.
- **Give each fabric its real collision thickness** [mine, untried]: about 1.5 mm for panels and 3 mm for bands, so
  layers come out of MD already stacked and the import needs less lifting and cutting. Why: the garments that hang
  off the body read as "off" in game while skin-tight ones came out right (the user, 2026-12-04), and the Kunoichi
  faults after the drape passed were all in the import, where layers are thickened, lifted and cut apart.
- **Bring it in: one welded sheet, thickened per vertex** (`tools/import_kunoichi_made_top.py`, `mdlib.read_obj` and
  `mdlib.garment`, then `meshlib.thick_sheet`). Weld the drape where MD sewed it and give each vertex its piece's
  thickness (panels 1.5 mm, bands 3 mm on the Kunoichi top), so a lip forms only on the true open edges. Each piece
  thickened with its own lip crossed its neighbour along every seam (1,738 crossings).
  - Push the thickness out along normals averaged over 4 rounds of neighbours: raw normals swing where the cloth
    crumples a little against a frozen band, and the step from 1.5 to 3 mm showed as a ridge of spikes. Smoothing the
    seam line itself (3.4 mm moves) made it worse.
  - **Laps: cut what lies beneath, and lay what covers it where it was.** A lap sewn edge to edge welds into one
    edge, and both pieces thickened out from it crossed 160 times; lifted apart, the band's end stood 13 mm off and
    hung below the hem. Game meshes drop hidden faces, so do the same:
    - Cut the hidden layer's faces from under every piece that covers it, not only the one you meant (`cut_laps`, 6 mm
      reach). Cut from under the band alone, the Kunoichi hem band lifted the panel's corner and the other hem band
      3.5-6.5 mm, and the corner stood out through the band as a fin.
    - Lay the covering piece onto the hidden layer's surface, fading over 8 rings (`lay_lap`). Left where MD put it,
      3 mm over, the band's end bridged the waist 7-9 mm off the skin once the layer under it was cut.
    - Keep every real part of the cut piece: a tidy step that keeps only the largest part dropped the hem band's tail
      and left skin showing between panel and band.
    - Smooth every piece within 12 mm of a corner where three pieces meet, together.
    - Elsewhere in a wrap, lift the outer side's pieces off the inner side's outer face (thickness + 0.5 mm, fading
      over 6 rings), but not off a piece beside it across a shared seam: the nearest point there is sideways, not under.
    Result on the Kunoichi top: lap crossings 160 -> 4, the bands' self-crossings 83 -> 23 (`docs/validation.md`,
    Kunoichi 1.0.0.7 to 1.0.0.9). Find such faults by colouring the built mesh by pattern piece and hiding one piece
    at a time.
  - **Split a point two pieces share without a seam.** Two hem bands sewn to nothing came to share one vertex at the
    corner where the lap seam starts; the weld by position kept it, and the UV stage read both as one island that was
    not a disc (65 islands where 10 were).
  - **The upper binding at an overlap gets its own turned edge.** Welded and thickened together, the diagonal binding
    and the hem band under it left no edge between them, and in game the white trim ran into the white hem (1.0.0.8).
    End the upper binding in its own rounded edge with the lower piece tucked under it (`turn_lap_edge`; 1.0.0.9,
    judged "good enough"). Evidence for this group: `tools/import_kunoichi_made_top.py` (`cut_laps`, `lay_lap`,
    `turn_lap_edge`).
  - Tag each face with its pattern piece and its side (outer, inner, lip) as it is made (`part.src` gives each face's
    sheet face): the UVs, the texture and the skinning all read them.
  - MD crumples a corner where two seams meet (a side edge and a hem band): 8 faces folded back on the 1.0.0.2 drape; a
    few rounds of smoothing within 8 mm of each fold left 1. About 9 faces still cross at each inner hem corner of the
    made top where panel, band and hem band meet, not visible at 6 cm across.
  - Take from the drape only the pieces it simulated: a frozen piece can come in crumpled (the 1.0.0.2 back piece, 2-4
    mm tall from the first frame); use the piece that was frozen.
- **UVs:** cut by piece and by side and unwrap each (`uv-layout.md`, "A thick drape"). The drape stretches its pattern
  under 3%, so each unwrap is the pattern. A single-sheet drape can instead take MD's own pattern UVs, stored per corner
  as a 3D attribute and laid out with `uvlib.lay_out(..., given=)` (the 1.0.0.2 drape: 2 islands, density 0.98-1.02).
- **Weights:** a band sewn to a panel takes the panel's weights; overlapping layers share one set of weights near each
  other (`skinning.md`, "Layered cloth from a drape").

### Layers, colliders and the solver (MD 2025.2, learned on a cravat)

- **Collide against outer faces only.** A thin closed shell in the avatar (a 2 mm collar) lets cloth through: points
  that sank a millimetre lay behind both faces and were pushed out through the inner one (399 crossings, then 0 with
  the inward faces left out). Measure against the full piece.
- **Cloth can't lie between two avatar layers.** Placed between a shirt and a waistcoat that were both avatar, it was
  pushed out through the outer one by frame 100, at two spacings, and never settled.
- **To tuck cloth under a garment, append that garment as frozen cloth on an outer layer.** `ImportZprj` with
  `ImportZPRJOption` (`bAppend` and `bLoadGarment` True, `bLoadAvatar` False), `SetPatternFreeze`, layer 1 for the
  outer garment and 0 for the new one, `SetAddlThicknessCollision` 1.0 mm. The appended pieces came in where the
  approved drape had them (0.001 mm at worst), the hidden parts cleared by 1.11 mm and the drape settled to 0.0005 mm
  per 300 frames (`tools/harlequin_m_md_cravat.py`, `MD_FINISH_PLACEMENT`).
- **Cloth placed compressed springs open; it doesn't gather.** A band placed 13% shorter than its cut, and ends
  squeezed from 46 to 18-20 mm, were back at flat size within 100 frames. Gathers need a longer edge sewn or tacked to
  a shorter one, an elastic, or shrinkage. A ring looser than what it holds slides down it.
- **Elastic draws in a free edge.** `SetPatternPieceElastic` with `SetPatternPieceElasticTotalLength` took a 120 mm
  edge to about 60 in 60 frames; on a sewn cuff line it gathered nothing. There are no getters: record what you set.
  Probe on a scratch rectangle, then reload the saved project.
- **Small curved pieces trace into many short lines.** A 34 x 21 mm oval traced into 20 lines of 3-6 mm that
  `sew_by_position` could not pair. Close a small opening with an elastic line, or sew to an internal line.
- **A bias-cut band on a cone stretches down it.** Straight grain with `SetPatternStrengthen` held.
- **MD can't tack cloth to an OBJ avatar.** Sew to a small frozen pattern standing in for the place instead.
- **A reloaded project is on the GPU solver.** After `ImportZprj`, `GetSimulationQuality()` read (0, 1), and
  `Simulate` raised the NVIDIA dialog and moved nothing. Set the CPU solver after every load, and settle in the
  session that drapes, before saving: further `Simulate` calls on a reloaded drape left every vertex where it was.
- **`AddFabric` doesn't add at the end.** With a fabric already in the scene the old count named the wrong one, and a
  satin piece was draped in brocade. Compare the names before and after, and check `GetFabricIndexForPattern`.
- **MD can split a sewing line on import.** Mirroring the intact half in MD gave the full centre-back join. Short
  internal tacks hold button positions through a simulation.
- **With the dialog watcher already running, call `mdsew.md(code, timeout, watch=False)`** and read the watcher's log
  before and after for the dialogs closed. Refuse to call MD when no watcher is found. Settle inside the draping
  call: export every 300 frames, compare, and stop under the limit or at a cap. A drape still moving 0.2-0.8 mm per
  300 frames at frame 4500 is fighting its collider.

### Collars, sleeves, a bodice's join, gathered and cascade skirts (MD 2025.2, 2026-12-10)

From the Might Maiden bodysuit drapes (`tools/drape_might_maiden.py`) and the Gladiatrix mini and drapes
(`tools/gladiatrix_md_mini.py`, `tools/import_gladiatrix_md_mini.py`, `tools/gladiatrix_md_drapes.py`,
`tools/import_gladiatrix_md_drapes.py`). All measured in MD and Blender; none of it seen in game.

Draping:
- **One continuous stand for a neckline of several panels.** Draft it flat as one shallow annular sector
  (`pattern-drafting.md` §4), leave a gap at the centre back so it can be arranged, and trace the single placed piece.
  The tracer keeps the neckline's match points but adds corners on each side of their shallow notches: delete only
  those, then sew each panel's whole lower edge. The one stand removed the side seams that puckered on both earlier
  fits (handbook 2026-12-10, "One continuous tapered stand").
- **Place a collar's cut length in sections, each arranged on its own.** The stock arrangement wrapped the front round
  the back; four individually arranged sections cleared the deep neck intersections on both fits [measured].
- **Put each half of a sleeve on its own side of the arm.** A one-piece long sleeve on a curved outer-arm arrangement
  started 6-10 mm inside the forearm and sewed through it; moving its offsets and settling at 5 mm particles left the
  fault. Split the flat sleeve on its grainline for placement, put the front and back halves on their own arrangement
  points, and sew the grainline as well as the underarm: zero cloth and avatar intersections at 7 mm on both fits
  [measured]. The fuller fit still had extra cloth under the arm, seen only in the worn drape.
- **Check the native sewing direction.** The default joined the shoulder and the underarm at the same vertex. Match the
  start and end of each sewing pair on its own laid-out piece. A full avatar with its head gave 109 arrangement points.
- **Anchor a free bodice at its join.** A free upper bodice rode up over 70 mm. Sewing its four waist edges to frozen
  fitting strips held the waist at the measured 1,200 mm join ("What is held must be held", §8).
- **Fill only the cleft in the collider.** A gathered panel over the seat sank into the cleft on the bare body. Filling
  the collider to each slice's convex hull fixed it only when the fill was limited to the cleft (above the seat crease,
  within 7 cm of the midline): filled down to the thighs it webbed their backs together, and the hem caught under the
  seat like a bubble skirt, at 1.3x and 1.5x gathering alike. A 4 cm strip of fill between the thighs under the seat
  then kept the back hem level.
- **The fabric decides the hang.** Satin stood out as a stiff bell and folded the back hem to a point between the
  thighs; crepe de chine fell in fine straight gathers. On a cascade the other way round: crepe hung flat and clung to
  the leg, satin stood out to the reference's flare. Try two fabrics before changing the pattern.
- **A V hem needs a sharp profile.** A front drop shaped as sin^2 of the angle hung as a flat U; sin^6 gave a V.
- **Particles set the budget:** a gathered mini at 9 mm kept the look at 25k triangles thickened (6 mm: 59k).
- **A cascade drape is a ring sector.** Its inner arc is the casing's length and the outer/inner ratio sets the
  flare: at 3.5 (32 degrees) crepe hung as a flat sheet; at 7 (77 degrees) satin matched the reference's flare
  within 3 cm down its length. Cut each column to its own drop for a handkerchief point (rounded over 10% of the
  span; the hem is not sewn). Sew it with `sew_by_position(..., by="arc")`: the default box fit put it 122 mm out
  and sewed nothing.
- **Build one side of a symmetric pair and mirror it.** MD's right cascade, placed as the left's mirror, wound against
  its casing and folded back on itself (183 crossings at the seam). The import keeps the left, reduces it to half the
  budget, then mirrors it (x to -x, faces reversed), so both sides share one mesh. A mirrored piece then meets an
  asymmetric layer under it (519 crossings on the mini's fuller side): ease each vertex out along its radius to 4 mm
  off that layer, sampled 8 mm above and below so a face spanning a hem lip clears it, and spread the push to its
  neighbours.

Bringing it in (adds to "Bring it in", §8):
- **Smooth under a gathered seam with the seam row held.** MD crushes a 1.5x gather into the seam as spikes; smooth
  20 mm under it. The gather line still drew pits and slits in five reviews (three code, two MD routes); the user chose
  to smooth the top 30 mm radially (ring-average radius, seam held) and paint the small gathers there, real folds
  below.
- **Clear crossings by thinning and thickening again.** `mdlib.step_back` and `untangle` on the thickened mesh ran
  away (65 to 1,788 pairs). Thin the cloth round each crossing, thicken again, then smooth what thinning cannot clear
  (pleats MD folded flat, the corner where band, panel and side seam meet): 0. Taubin smoothing (0.5/-0.53, 12
  rounds, open edges only along themselves) cleared MD's crease slits and cut the thickness crossings from 125 to 13.
- **A placket meets edge to edge, with a hidden underlap.** A lapped placket made by moving the back edge out 2.3 mm
  crossed the front's gathers about 200 times; edge to edge with bound lips was clean. Split it only from a seam row
  clear of its foot (a vertex 1 mm over it could not part: 6 crossings). Put the underlap 1 mm inside the inner face
  (thickness + 1 mm), not 1 mm inside the middle sheet, or it crosses the garment's own inner layer; join each split
  pair into one underlap vertex, or it comes out as two strips with the gap open behind; keep it 2 mm behind the bound
  edges' rims.
- **Stitch remeshed band ends with a strip of faces,** zipped across, not left with a gap: the reviewer saw a slit.
- **Seat a band on the body's own horizontal slice hull,** not on the drape's collider: a cleft-filled collider
  overshot at the band's height (3.8 cm off the centre back, where a real tape gives 2.0-2.8).

### A fitted knit tee on the game body (study, 14 drapes, 2026-12-12)

One change per drape; folds under the arm, deepest, in mm [measured, `projects/tangerine-tide/pattern/md-tee-study.md`].
Not seen in game: the tee that shipped is the generator's (`made-before.md`).
- **What helped:** a high sleeve cap (0.29 x the armhole) with a narrow sleeve (5.1/5.4 to 4.4/4.2); then the bust's
  width shared between front and back by the body's arcs, with the back armhole 5-15 mm longer than the front (3.1/3.3).
  MD's own women's V-neck tee block has these proportions and loads through `ImportFile`.
- **A V edge bows 6-7 mm.** Curve the flat edge toward the opening by the measured bow plus 1 mm: under 2 mm.
- **A bar across the bust is the draping form's filled centre.** Drape over cups with no bridge between them.
- **Did nothing or made it worse:** finer particles (7 to 4 mm), Fitting quality, a gravity tug, symmetry, MD's +4%
  ease (side seam puckers), a low wide cap.
- **Left:** a 3 mm crease at the underarm seam and 18% front stretch over a dartless bust.

## 9. A garment taken from an example's pattern, and what MD does with it

From the Hello Owlie jacket (2026-12-07), whose pieces came off Larian's coat (`pattern-drafting.md` §4, "From an
example garment") and which the user chose over the hand-built one (1.0.0.29). These add to §8.
- **Run the pop-up watcher whenever nobody is at the screen.** MD's tracer refuses a piece with even one folded-over
  triangle ("Could not recognize UV borderline correctly"), in a modal box that holds the md-mcp bridge until someone
  clicks OK. `scripts/md_dialog_watch.py` closes such boxes and saves a picture of each; `mdsew` reports them in
  `reply["dialogs"]` (`docs/drape-tools.md`). The box is a Qt window owned by MD's main window and titled like it, so
  the watcher looks for ownership, not a title, and leaves progress bars alone.
- **One line a side for every seam.** The tracer starts a new line wherever an outline turns sharply, and there is no
  partial sewing (§8), so a zigzag outline can't be sewn. Re-cut and notch the pieces first (`pattern-drafting.md`
  §4). Match MD's lines to the draft by distance round the outline (`mdsew.sew_by_position(..., by="arc")`), not by a
  2D box fit, which put the fronts' corners 200 mm off.
- **Look at an unsewn seam end before moving cloth near it.** A collar end 3.7 mm proud of the front was one vertex
  beside an 8 mm seam end MD had left unsewn. Shifting the whole collar end opened that into a 21.5 mm slit. Lay the
  one vertex back by the edge, 1.5 mm off the line: on the line it makes a zero-area face the export refuses.
- **Placing two meeting edges:** put a zip's two edges 12 mm apart. Placed touching, a collar's two ends coincided and
  MD welded them into a ring.
- **Strengthen stands a single-layer rib collar** as a folded-double one stands (`SetPatternStrengthen`); without it
  the back slumped. A neoprene preset barely helped. With width shrinkage it also makes a cuff grip: MD's tracer
  refuses a piece placed far bigger round than its pattern, so place the cuff at the sleeve's size and shrink its
  width to the wrist's.
- **Dead ends for a gathered sleeve end:** MD's elastic on the cuff line (`SetPatternPieceElastic`) gathered nothing,
  and a sleeve drafted narrow at its end made a plain tapered tube with no blouse.
- **Check shrinkage against the draft, by area.** `mdsew.measure_lines`' stretch column compares each piece with
  itself as placed. Compare each draped piece's 3D area with its drafted outline's: the jacket came out at the draft's
  size (+0–1%) with `mdsew.shrinkage` and 5–17% big without it. Measure a draped band the same way; oblique slices
  read 170 mm round on a cuff whose area says 156.
- **The particle distance is the triangle budget when the drape is the mesh.** At 6 mm everywhere the jacket came to
  122k triangles. Set it per piece (`SetParticleDistanceOfPattern`): 18 mm for the body and 8 for narrow rib pieces
  gave 13k, 22.7k thickened. A coarse drape then needs paint by pattern piece, not by place, and any angle round a limb
  read on the cloth smoothed first (40 passes), or a stripe's edge comes out jagged at every fold.
- **MD writes each piece with either winding.** In the jacket's OBJ the fronts, collar and cuffs came opposite to the
  back, band and sleeves. Turned by the sheet's majority, those pieces were inside out: the thickness went outward and
  the lining was painted on the outside (dark patches in game). `mdlib.garment` turns each piece on its own and drops
  faces whose corners all weld onto another face. Check per piece: the outer layer's mean normal against the outward
  direction.
- **A drape on a muscled body, or between any two ridges, sinks into hollows that run up and down.** Lift it with
  outward-only smoothing (`modelling.md`, "Bridging hollows on a finished shell").
- **Weights for a draped jacket come from a coat made for the game,** not from the bare body (`skinning.md`).
- **A test garment runs through the outfit's own stages.** Make a copy of the workbench in which the new garment takes
  the old one's object names (the old kept hidden as `live_*`), and send the stages' output to a test project with an
  environment variable. Nothing in the stages forks (`tools/make_hello_owlie_mdtest_workbench.py`,
  `HO_JACKET_PROJECT`).
- **On another body, grade the pattern and drape again** (`other-bodies.md` §3).

Evidence: `tools/hello_owlie_md_jacket_prep.py`, `tools/create_hello_owlie_jacket_mdtest.py`, the drapes under
`reference/game/hello-owlie/md-jacket/`, `projects/hello-owlie-jacket/review/audit.md`.

## 10. When the drape doesn't fit: find the pull before changing the simulation

From the Dojo dress and the Crosswind jacket (2026-12-16 and 17). All measured in MD; the Dojo dress was accepted in
MD by the user and the jacket is not finished. Evidence: `docs/pattern-from-description/dojo-dress-bench-test-1.md`,
`docs/pattern-from-description/crosswind-jacket-md-report-2b.md`.
- **A drape that rides up, clings or moulds the body is cut wrong; the simulation is not the fault.** Three times the
  settings were blamed and three times it was the pattern:
  - A close-fitting bodice rode up: gravity at 0, 1 and 3 g gave the same drape, and lower friction (0.6 to 0.05) let
    it climb further. Friction holds a tight garment down and hides the pull. A stretched piece on a curved body
    slides onto the shortest path: the front waist climbs the bust, a V opens, the back neck drops.
  - A bodice read as "a plastic Halloween costume": a fabric about 5x softer in bending and 5-10x in stretch, low
    friction and finer particles kept the moulded cups. The shape came from 8-12 mm of ease.
  - Leather "stretched 20 to 30 per cent under its own weight": the back armhole was drafted 13.5 cm from the centre
    back where the arm needs 17.5, and the pull dragged the fronts open and up. Recut, the back stretched 6%.
- **Find the pull by stretch, by piece and by height.** `scripts/md_strain.py` reads an MD OBJ export and reports each
  piece's stretch against its flat pattern, across and along, per 2 cm of height (`--by-height`). Slack pieces beside
  a stretched one say where the cloth is short. Do this before raising stiffness or friction.
- **On stiff cloth, drape the garment closed and compare the ease at each girth.** An open leather jacket hung smooth,
  with no folds, and stood 77 mm off under the bust: stiff cloth holds its spare width as a cone, so only soft cloth
  shows excess as folds. Sewn front to front, the girths showed 13 cm of ease at the bust and 17 at the under-bust,
  where a fitted jacket's would shrink: too much width under the bust.
- **Reopen a closed drape by placing the open pattern on its last frame.** No call deletes a seam. The open pattern
  is placed on the closed drape (each vertex found on the old start frame and moved to the same triangle point in the
  last frame, the two front edges set 2 mm apart so MD doesn't weld them) and draped 300 steps
  (`tools/crosswind_md_jacket_restart.py`). Stretch fell to about 0% on every piece.
- **Strengthen does not make a front bridge the bust.** It changed nothing closed, and opened it pushed the hem
  corners further out (86 to 109 mm off the body).
- **Test one suspect at a time on a copy.** From the settled drape: friction, gravity, a piece removed, or
  `SetHeightShrinkagePercentage` / `SetWidthShrinkagePercentage` for "more cloth here". These tests are blunt,
  because friction holds the drape where it sits: to test a seam or a piece properly, rebuild and drape from flat.
- **How MD is stepped changes a tight drape.** One 1,800 + 4,200-step run sat lower and closed better than 400-step
  chunks with an export after each. One comparison: prefer long blocks, export at the end, and say which was used.

## 11. A jacket worn open over a bust, in leather

From the Crosswind jacket (2026-12-17; drapes a to r from Larian's coat pattern, then a redraft). Measured in MD and
Blender, not seen in game. Evidence: `tools/crosswind_md_jacket_prep.py`, `tools/create_crosswind_jacket_cuffs.py`,
`projects/crosswind-clothes/review/jacket-drape-a/` to `jacket-drape-e/`.
- **The front neck's place is set by how the fronts hang, not by the cut.** A neckline cut as an oval before the
  drape did not stay one: the back and sides rose 5-22 mm, and the open fronts fell 2-8 cm forward and down, pushed
  off by the bust. A collar sewn to the fallen fronts read as lapels. Settle what holds the fronts at the neck (a hook
  or a 6 mm tack at the throat held them) before drafting the neckline's shape.
- **A band whose foot follows a draped edge inherits every wave in it.** Four routes to a smooth collar foot failed:
  the oval alone, a throat hook (the back neck rose and fell 17 mm along the seam), trimming the cloth to a smooth
  height line (the edge wandered in and out and the band rolled out as a fin), and stiffened 30 mm facings (the back
  waved 21 mm, the facings stretched 5-20%). Set the collar's foot by its own numbers and hide the cloth's edge
  inside it: the collar is built in Blender as a stiff band.
- **Put full-bust shaping in a seam, not a dart, on leather.** A dart ending near the bust point brought the
  under-bust stand-off from 38 to about 20 mm, but MD's leather then cupped each bust point, where a real leather
  front bridges them, and the hem band was squeezed 13-15%. The redraft carries the shaping in a curved seam over the
  outer bust (a front strip and a side-front) with no darts (`pattern-drafting.md` §4). Still open on that redraft:
  the hem lies on the body where 13 mm was drafted.
- **A stiff cuff below the elbow has nothing to hold it.** Leather cuffs on a sleeve end gathered 17% crumpled into
  the sleeve in three drapes and the sleeves slid 5-9 cm down the arm; a rib cuff grips a wrist, a leather one
  doesn't. Drape the sleeve without cuffs, cut it shorter by what it drops (50 mm here), and build each cuff in
  Blender as an oval band of its own numbers with the sleeve's end gathered onto its top. A stiff band needs about
  40 mm of ease where a knit one needs none: a 250 mm oval cut 4.6 mm into the forearm.
- **Collar top shorter than its neck edge:** the collar stood at 0.88 of its neck edge; 0.95 waved.
- **A fault always on one side is a seam, not the cloth.** The collar crumpled at her left back through pressing, a
  smoothed top edge and a recut; the first drape's log had that side's seam sewn 94% with an 8.4 mm end unsewn.

## 12. Wraps, lapped edges and bindings

From the Dojo dress (2026-12-16; `tools/dojo_md_dress.py`, `tools/dojo_collar_band.py`,
`tools/dojo_armhole_bands.py`). Measured in MD and Blender. Adds to "A wrap's overlap" in §8.
- **Place a wrap's over front off the under front.** On one surface they crumpled where they cross (453
  self-crossings); 4 mm out, 251, and the twist under the bust mostly went.
- **Bunching at a wrap's crossing can be the band, not the fronts.** The same drape without its collar band had no
  self-crossings. A narrow band sewn round a V laps itself at the cross, and the importer's rescale leaves it short,
  so it gathers the fronts. Leave such a band out of the drape.
- **A binding over a lapped edge needs the lap draped with room for it, and MD won't give that.** The fronts settle
  1-4 mm apart; extra collision thickness and avatar shapes standing in for the band each made it worse (four tries).
- **A mock wrap drapes clean.** One layer: the under front cut only where the over front doesn't cover it, mirrored,
  and sewn to the over front's V below the crossing (0 crossings, nothing inside the body). Stitching the band edge
  to an internal line holds it closed and down: without it the front rode 1 cm higher and fell open.
- **Lay a band or binding on afterwards, as tape on top of the cloth.** Each row sits on the plane of its 8 nearest
  cloth points, raised to the highest of them; through the single nearest point it dipped where the shoulder turns
  (24 crossings). Smooth its height along the band only, as an upper envelope, all rows together: smoothing across
  raised it 4-6 mm, and letting stray heights down crossed the dress. Build a slanted end full width and cut it, as
  tape is cut with scissors; built row by row it folded.
- **Bind a tight curve on top only.** A U of tape folded under an armhole's edge crossed the dress in three tries
  (693, 179, 346 pairs); a flat tape reaching 1 mm past the edge had none on its first.
- **A frozen stand-in for what holds the garment** (a wide belt: the tape line + 7 mm) keeps the fronts at the waist
  in MD; the real piece is built later. When it is laid over the drape, sample what it covers every 2 mm, not at
  the band's own rows, and measure both sides when what it covers is not symmetric.

## 13. More import and bring-in traps

- **A dart that barely opens in the flat makes MD drop the piece.** Its cut sides nearly touch; the traced import
  refuses it ("Pattern Boundary is intersected while meshing"), the rest import without it, and the names shift.
  Drop a dart the flat doesn't open.
- **A seam that changes partner on a straight edge needs a 0.8 mm notch** in the OBJ's UVs there, or the tracer keeps
  one line and nothing sews (a collar band round four edges, a crossing point on a V).
- **Read the seam report after every drape.** A small recut made the tracer split a back's outline into 15 lines; the
  shoulder and side seams found "0 line pairs" and the fronts hung loose.
- **Measure a taper along the flat piece,** not on the form: measured on the form it bent the seam's edge round the
  side and MD traced no line to sew.
- **A toothed cut edge can be shading.** A thickened shell smooth-shaded across the turn from face to rim draws a
  highlight tooth at every triangle; the edges were straight to 0.1 mm. Mark edges turning more than 60 degrees
  sharp (`tools/create_dojo_dress_blind.py`; `true_edges` in `tools/dojo_bring_in.py` reports the real wobble).
- **Even-offset thickening can spike a corner** (one vertex 24 mm below a hem where two panels' corners meet); plain
  offset did not. Look for the lowest vertex after thickening.
- **Close a frozen band's split as a butted zip.** Stitched with a strip of faces and filled, an 8 mm split left a
  pit, then a crumple. Drawn to 2 mm short of the line and left open, each end rolls into a bound edge and the two
  meet as a concealed zip's edges do, with a bar tack at the band's foot; the same tack closes a slit's apex
  (`tools/import_santa_enchantress_md_skirt.py`). A strip of faces is still right where the gap is a remesh artefact
  with nothing to pit (§8, "Stitch remeshed band ends").
- **A fabric file holds its physical values twice.** A stiffness raised in the block the drape doesn't use changed
  nothing. Check an edited `.zfab` by its effect on a drape, not by reading the file back.
