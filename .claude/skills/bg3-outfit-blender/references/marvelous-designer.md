# Sewing and draping in Marvelous Designer: when, how to drape, how to bring the drape in

Marvelous Designer (MD) is the tool built for making a garment as a real one is made: flat pieces drafted from
measurements, sewn, put on a body and settled by the fabric. It is not required: use it only for a garment with no real
reference clothing to start from (drafted at stage 2b, `pattern-drafting.md`) and for a tube whose folds are the look.
The user, 2026-12-04: "MD isn't required, I think it should only be used when we have no real reference clothing." Its
folds read as cloth: uneven, stacked, each one different. A bunched tube has passed in game this way; a jacket failed,
by how it was made, not by the tool (§1). This guide says how to drape, and the checks a drape needs before it is a game
mesh. The tool's quirks (the md-mcp bridge, API calls, what blocks) are in `docs/drape-tools.md`. The full record:
`docs/developer-handbook.md`, 2026-12-03 "Bunched tubes" and "Bunching a tube in Marvelous Designer", 2026-12-04 the
Kunoichi top entries and "No drafting layer"; `docs/validation.md`, "Pop Princess Marvelous Designer warmers 1.0.0.8"
and "Hello Owlie jacket from Marvelous Designer, 1.0.0.7".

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
- **Mirror before clearing** (`mirror_x`, then `keep_off`). Clear both sides off what is under them afterwards (2.5 mm [mine]): cleared on one leg and
  then mirrored, the other warmer crossed its sole and upper by 5.4 mm, because the shoes aren't exact mirrors.
- **Lift over small hardware by its height** (`lift_over`). A buckle's corners reach between the drape's vertices: a 6 mm margin off
  its faces still left 24 crossing pairs; lifting over its footprint to its own height + 2.5 mm cleared it.
- **Weights from what it sits on:** the limb piece's weights, rigid with the shoe where the shoe is rigid
  (`skinning.md`).

## 6. Five checks a render never shows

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

## 7. Maps for a drape

A straight tile of the material along the pattern's own UVs (`tools/pop_princess_md_warmer_maps.py`): the rib's rows
aligned by their phase and averaged, each row levelled, mirror-tiled with the normal's Y negated in the mirrored rows.
Averaging the rolled warmer's curved island without aligning blurred the rib away. A knit's own rules are in
`texturing.md` §2, "A pattern round a ring closes on its seam".

## 8. A drafted garment: build, sew, drape (MD 2025.2)

What the Kunoichi top (2026-12-04) and the warmers taught about putting a drafted pattern into MD. Not yet passed in
game as a drafted garment: add each result here.
- **Build the pieces from the pattern, not from a mesh.** `patternlib` writes each piece's outline in mm with its
  edges named (`pattern-drafting.md` §4); the MD script makes each piece from those points
  (`CreatePatternWithPoints` or md-mcp's `create_pattern`), names it, and places it at the body's arrangement points or
  by import. Importing a flattened shell (`ImportObjectType = 2`, `bTrace2DPatternsUVMap`) still works for placing a
  piece, but a shell flattened from a surface traced to the picture is not a draft: that was 1.0.0.2's fault.
- **Sewing joins whole lines only** (no `AddSeamlinePairGroupPartial` in 2025.2), and an outline splits into lines only
  at corners. Put a corner wherever a seam starts or stops; a side edge that runs smoothly into the armhole is one
  line, and a 6 mm step made it two.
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
  the CPU solver.
- **Bring it in** with `mdlib` (§5) and the pattern's own UVs: MD's OBJ texture coordinates are each piece's pattern,
  stored per corner, then laid out with `uvlib.lay_out(..., given=)` (2 islands, density 0.98-1.02, no flips on the
  Kunoichi top). Sewn pieces meet at a slant and cross along the seam: lap one over the other by under a millimetre.
  A band sewn to a panel takes the panel's weights; overlapping layers share one set of weights near each other
  (`skinning.md`).
