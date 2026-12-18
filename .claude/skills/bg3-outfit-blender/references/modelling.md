# Stage 3: modelling garments with generator scripts

How this repo builds garment meshes: as Python generator scripts that rebuild each piece from named
constants, on the vanilla body, in the workbench. It is how the Dorothy boots reached a photo match and
40,801 triangles with no crossings, and how the Dorothy clothes were built. Facts learned per garment
(offsets that worked, what folded and why) are in `docs/outfit-art-workflow.md` §2; this file is the
method. When the user gives a reference image, `reference-matching.md` runs alongside it. Skin-tight
garments (leotards, leggings, swimwear, tight tops) have a guide of their own, `close-fitting.md`; so do
trousers and wide legs (`trousers.md`), shoes, boots and heels (`footwear.md`), and glasses, chains and other
accessories (`accessories.md`).

## First: what object is it?

Before any generator is written, answer this for every piece. It is the method since 2026-11-29; the evidence
is the Mosh Pit Outfit, restarted from nothing that day, and every number is in
`docs/reference-pack-workflow.md` (trial log).

**1. Name the object and its numbers.** Look at the body in 3D where the piece goes. A piece is one of a few
things: a tube cut by flat cuts (shorts, a top, a boot's shaft), a band of one width (a belt, a strap, a
bracelet), a strip wound round a limb, a flat patch sewn down, a pouch hung from an edge, a frame, a disc, a
shell over a form. Write down the few numbers that define it. The pictures choose the object and size it; they
are not surfaces to read heights from.
- A leg opening is the leg's tube cut by one plane: height = a + b x + c y, three numbers. From the front it is
  a straight slope with a slight arch, from the back the same slope with a slight sag, from the side a
  diagonal, all from one object. The Mosh Pit cut: 91.6 cm at the centre line, +3.4 cm per 10 cm outward,
  +1.8 cm per 10 cm forward, 0.94 cm rms from the painted hem (`tools/refpack_hem_keys.py`, order -2).
- A waist is the same: the pelvis tube cut by a plane. A belt's top read 112.2 / 114.1 / 115.7 cm front, side,
  back: one plane within 2 mm. Test readings against a plane before fitting anything richer.
- An armhole is one leaning plane through a whole tube; that is an oval by itself. A hem and a back neck are
  planes; a V is two.
- What does not work, in the order it was tried on one hem: front and back outlines by x blended at the side
  (many angles share one x there: a 4 cm drop in a few centimetres of arc); a curve by angle fitted across a
  stretch no view sees squarely (a 1 cm bump, seen as a lobe under each cheek); a trace smoothed (short straight
  runs). The user drew what they wanted as one path with a few handles.

- **The object includes how it is cut.** A collar that rolls open, a lapel, a facing, a turned-back cuff, a hood
  is usually the panel itself carried on and folded, not a part added to it. Build it as one cloth with the panel,
  folded where the garment folds, so the outer cloth runs over the fold into the inside. The picture shows such a
  piece already folded and posed; read where its fold line and edge sit, not its surface (SKILL.md Lessons, "The
  picture shows the garment worn"). The Hello Owlie jacket's collar, built as a band added at the neck, was
  corrected by the user: "it's simply part of the structure / cut of the jacket and it's folded open" (2026-11-30).

**2. A separate thing is made separately, then put on.** Build a belt, a strap, a buckle, a badge, a bracelet in
its own flat space at its real size; the path it must go round gives its length. Wearing it is one mapping:
along the path, across the band, outward. Past one full turn a strap lies over its own start, which is its tail.
Render the piece as made, with a ruler (`tools/render_flat_pieces.py`), beside the worn view.
- Helpers: `tools/mp_objlib.py` (to move into `scripts/` at the next code pass): `flat_strap`, `flat_frame`,
  `Limb` (a limb, or a boot's shaft, as a tube read taut on rays square to its axis), `Path` (a flat ring, a
  leaning ring, a wound strip), `worn`.
- A piece with a shape of its own is built in its own frame. The garment's surface coordinates (distance round
  an edge, distance down the cloth) are for things that are part of its cloth: patches, seams, openings. A belt
  laid in the shorts' surface grid was 36.8-43.5 mm wide, because the grid's columns lean; made as a 917 mm strap
  and worn, 41.99-42.00 mm.
- A strap lies along the limb's skin, not along its axis: laid square to the axis its edges dug 3 mm into a
  tapering thigh. For a boot the axis is plumb: on an axis that leaned into the foot, the lowest strap dived to
  the heel.
- Stripes from a wound wrap are two strips wound side by side, the second riding over the first's edges.
- A rigid thing stays rigid: a pinned badge sits square to the cloth under it and is lifted clear of the cloth's
  curve; a bangle is a true circle and does not follow the wrist.
- A boot is its own object: it has a boot's shape, stands on the ground, and is then let out, smoothly, wherever
  it would come within 6 mm [mine] of the leg inside.

**3. Cloth hangs.** Unless the garment is skin tight (`close-fitting.md`), it is held by what it rests on and is
taut between: across the cleavage, under the arm, across the small of the back.
- Build the whole tube first, closed even where a limb leaves the body (fill the gap from its rim and smooth
  it, as a sleeve's cap would close it), then cut the openings. A cut through a gap in the tube comes out ragged.
- Thick cloth shows no nipple outline: measure the bump (6.6 mm tall, under 14 mm across on HUM_F), remove only
  that from the surface the cloth lies on, and let the cloth stand off by its height and 1 mm over the bust. A
  wider smoothing took 10.6 mm off the breast and let the skin through.
- Snug pieces (bands, wraps) sit 1.5 mm [mine] off the skin: at 0.5 mm the piece's flat facets and the skin's
  roundness let the skin through in hundreds of places.

**4. The piece's shape is its own.** Anything fitted to the body by rays or nearest points copies the body's
flat faces. Keep the piece's own curve smooth (round a limb: the taut outline's 8 lowest harmonics, moved out by
its worst shortfall, under 2 mm), then check it against the true skin. The same when letting a piece out to
clear the body: even the change right out, then give back the shortfall smoothly; a running maximum of 1 mm
steps showed as blocks.

**5. Measure before saying it is right.** On the built mesh: a strap's width all round and how flat each edge
is; an edge's turns of 3 mm [mine] or more as each view shows it (`tools/refpack_hem_check.py`: from behind a
cut-off's hem only rises from the inseam to the side) and its bend along its length; clearance to the true
skin; crossings. A T-junction (an edge passing a neighbour's corner without a vertex) counts as a crossing:
give the face the extra corner.

Worked examples: `tools/create_mosh_pit_cutoffs.py` (`--hem=pack`, `--waist=plane`),
`create_mosh_pit_shorts_details.py` (the shell's own coordinates, belt made flat, rips as real openings built
into the shell's mesh), `create_mosh_pit_crop_top.py` (a tube cut by planes, thread pieces on every cut, discs
pinned), `create_mosh_pit_wraps.py` and `create_mosh_pit_glove.py`, `create_mosh_pit_boots.py`.

Libraries: `scripts/meshlib.py` (`import meshlib as ml`), and for shoes and panels `scripts/shoelib.py`
(`import shoelib as sl`). Worked examples:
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
- `tools/create_y2k_sneakers.py`, `create_y2k_trims.py`, `create_y2k_tee.py`: stepped overlays and drawn sole ridges
  on `shoelib`, patch pockets and a fly cut from the shell, a tee relaxed over the body.

**A deep neckline is a cut through a relaxed shell, not a panel's top edge.** With an 86 mm scoop as the panels' top
edge, the rows crowded to 0.7 mm where it climbs and the binding folded over them (1,142 self-crossings). Relax the
shell with a plain crew neck, cut the scoop with an upright elliptic cylinder, and grow the binding from the cut edge:
0 crossings, bends ≤ 29°, the binding within 1.2 mm of the approved views (`tools/create_pop_princess_top.py`). Four
details: move grid corners within a third of an edge of the cut onto it before clipping (32 of 123 cells along the cut
were under 1 mm, after 3); start the binding's raised step half a millimetre up it, on a flat strip; walk the binding
up from the cut pushing out only where too close; fewer columns where the cut takes most of a region (10 on the crew's
shoulder, not 24). A crop hem clears the bust's overhang when set off the widest section in the 12 mm above it.

**A waistband over pleats is a smooth tube.** Knife pleats run to the top edge draw their walls through the band. Build
the band as one column per angle above the seam (31 mm deep, 1 mm proud, eased in over 4 mm, all from the approved
view or [mine]); at the seam the pleats are flat, so a crease and the next root weld into one point and the wall
between them starts as a triangle, opening to full depth within 12 mm. A lining as the same smooth tube 3 mm inside
closes the top with plain quads (`tools/create_pop_princess_skirt.py`; 0 crossings; passed in game).

### Traps when placing on a surface grid

Found building real holes through a patch pocket on a seat (Mosh Pit, 2026-11-29; `tools/create_mosh_pit_shorts_details.py`).
- **Step in the surface's own units.** A shell addressed by (u, v) with u in millimetres round one edge has units that
  are more or less than a millimetre elsewhere: across the seat 14 units of u spanned 108 mm. A nearest-point search
  that took a unit for a millimetre put an outline 44 mm off and its frame folded (388 crossings). Scale each step by
  the surface's length per unit (`uv_near(..., true=True)`): 3 mm off, no crossings. Pieces already approved with the
  old search keep it; say so in the docstring.
- **A block of cells cut out for a hole must clear it in every column it spans.** Rows sit at different depths from
  column to column over a bulge; read from the middle column alone, the block missed the hole.
- **A hole through a patch laid on the cloth is cut in both:** the patch's cells out, a frame to a slightly larger hole,
  its edge turned in to the cloth. Check how much room lies behind (the seat is close to the skin) before setting how
  deep a backing sits. In the texture such a rim is not an outline: no stitching round it, frayed pale.
- **A face with a corner on the straight edge between two others must be triangles in the model.** As one five-sided
  face its split is the exporter's, which made zero-area triangles and crossings on a boot's tread while every model
  check passed. Fan it from that corner. Run the export once at stage 3 on any piece with faces of more than four
  corners.
- **Cast hardware is a swept bar, not a frame of flat bars.** A buckle of exact flat bars with sharp edges read as
  "too perfect" (the user). A bar of oval section swept round a rectangle with round corners, dented under half a
  millimetre and not quite flat, with a round prong that tapers and clears both bars by twice the dent, read right;
  the user asked for it on every buckle (`cast_buckle` in `tools/mp_objlib.py`).

## Start from a garment the game already wears

For a kind of garment not built here before, find an example first (SKILL.md, Lessons). For a fitted garment with set-in
sleeves or a collar close to one of Larian's, start from it (drafting, stage 2b, is only for a garment with no such example): its cut, walls, weights and UVs already
work in the game's motion. Hello Owlie's jacket went generated tubes, a pattern drape (failed in game), then Larian's
`HUM_F_CLT_Jacket_C`, which passed once nothing more was added to it (`tools/create_hello_owlie_jacket_base.py`;
`docs/validation.md`, "Hello Owlie jacket built on Larian's coat" and "Hello Owlie Outfit 1.0.0.21"). Every round after
the first came from an addition: padding, a two-sided shader, a separate zip, faces removed as hidden.

- **Finding one.** A clothes mod with templates and no meshes lists Larian's garments by look: each template's
  Equipment visuals resolve in `Shared.pak`'s clothing banks to a GR2 in `Models.pak`
  (`python outfit.py reference --package Models --search HUM_F_CLT`). Larian's women's jackets run 6,851 to 10,082
  triangles and are smooth: the folds are in the normal map [measured]. Extracts stay in `reference/game/`.
  - **Search the parts catalogue first, and name the entries considered** before choosing a piece's route (cut from a
    garment, or Marvelous Designer). `python tools/catalog/find.py "<word>"` makes a contact sheet of named parts from
    nine studied mods; `--mod vanilla` searches Larian's own garments. The catalogue is rest-pose renders and measured
    mesh data, not in-game evidence. Each mod's entry carries its permission: Larian's own meshes may be cut from;
    a mod is for study or for reuse with credit, as its entry records. All 638 of Larian's Body Type 1 garments are
    catalogued (2026-12-13). A `?` after a part's type means it was named from measurements, not from its picture.
  - **Pull a part into Blender with `python tools/catalog/pull.py "<visual>#<n>"`** (the id the search prints;
    several ids make one file, `--whole` takes the garment unsplit). It writes a `.blend` under the ignored
    `reference/game/catalog/_pulled/<mod>/` with the part's triangles, every UV set, the colour map, the stored
    normals and all its weights, on the HUM_F body and rig in the workbench's frame, plus a check picture and a
    `.json` that says where it came from and whether it may be reused. Append the `PULL_...` object into the
    outfit's workbench and point its Armature modifier at the workbench rig. A pulled mesh matches Divine's own
    glTF import of the garment vertex for vertex [measured, handbook 2026-12-14]. It is a starting mesh, not a
    fitted piece: the garment review and the pose checks still apply to what is made from it. What
    the searches found while naming is in `mod-patterns.md` (handbook 2026-12-11, "The parts catalogue covers all
    nine studied mods"; 2026-12-12, "Larian's own clothes in the parts catalogue").
  - **A mod's mesh names can lead to the Larian garment it was cut from.** Queen's Garments' Nightsong Dress meshes are
    called `OLD_HUM_F_ARM_Nightsong_A_*`; the base game ships `HUM_F_ARM_Nightsong_A_Body_OLD.GR2`, a 55,826-triangle
    garment with a hip belt, pointed loincloth panels and side drapes. `_OLD` and `SharedDev` names do not come up in
    a search by the item's name. Give `bg3outfits.reference.extract` the destination file path, and Divine absolute
    paths: a relative path in a headless Blender script resolves against `C:\` (handbook 2026-12-10, "A mod's mesh
    names").
- **Read it before cutting.** Count its walls (outside and lining), its open edges and its own crossings, at rest and
  in the game's idle. It was cut for another under-layer: that coat ran 2-3 cm inside a crop top's bust.
- **Tell the walls apart by the skin's normal at the nearest point,** not by the line from the skin to the face. Inside
  a bulge that line points inward and the walls come out swapped (235 crossings until fixed).
- **Move a panel as one smooth field,** the same for every layer on that line (the fronts forward by a field over x and
  z). A per-vertex lift tore the front edges. Judge a lift on face and edge middles too: triangles 2 cm across cut a
  bust their vertices cleared (490 crossings).
- **New ends grow from the cut edge.** Cuffs and bands are rings carried on from the cut loop; they take the source's
  weights at the nearest place of the source, or the cut edge's.
- **Mirror the good side when the source isn't symmetric** (a coat that buttons one way). Cut at the middle, copy the
  half the user passed, swap its weights to the opposite bones, and snap vertices within 0.5 mm of the middle first or
  the export refuses slivers. Name the side by the rig's bone names (`_L`, `_R`), not by the picture.
- **Nothing is "hidden" until seen in the pose that opens it.** Before deleting faces as an unseen inner layer, render
  them with arms raised for an armpit, a deep bend for a crotch or elbow. 333 faces removed round each armhole were the
  underarm itself, and in game the armpit opened when she raised her arms.
- **Padding a fitted garment** makes faults wherever two padded surfaces fold onto each other (armpit, elbow crease),
  and none can go where a collar or lapel lies on the wall. The user dropped it for the source's own thickness. If a
  design needs it, thin it to nothing toward those folds before the first build.
- **Keep new faces to quads and triangles,** and dissolve slivers in anything cut by a grid: the exporter splits larger
  faces its own way and stops on faces that collapse in UV space, after the UV gate has passed.
- **The game hides the limb under such a garment.** Unpadded, the sleeves crossed the arm's skin at rest (182 pairs);
  the item's `mask_slots` took `upperarm` and `lowerarm` (`docs/outfit-art-workflow.md`).
- **Keep its shader.** `texturing.md`, Pitfalls.
- **Judge it in the game's loops beside the untouched source** (`skinning.md`, "What the counts don't tell").
- **Larian's terms, as read on 2026-11-30** (BG3 Fan Content Terms, last updated 31 July 2025; a reading, not legal
  advice). Section 3 licenses "the in-game modding tools, any graphical assets and/or other related tools provided by
  LARIAN STUDIOS ... solely for the purpose of creating Mods for the Game", and the terms count "models, textures"
  among what a Mod may be. Nothing in them forbids a mod that carries an edited game mesh. The licence is limited and
  revocable, covers BG3 mods only, and comes with Wizards' Fan Content Policy (no payment). So an edited Larian mesh
  ships inside the mod and nowhere else: its GLB stays out of Git (`AGENTS.md`), and it is never reused outside a BG3
  mod. Not read: the game's EULA and mod.io's Acceptable Use Policy. mod.io's terms (6.3) ask only that the content
  "is yours or you have the right to use it".

**Fork the nearest item that passed in game.** A new item of a kind made before starts as a copy of that item's scripts
with named changes, not from an empty file. `made-before.md` lists the pieces of our publicly released outfits by kind, with script
and result: look there first. Which of the two reuse rules applies: a **new design** of a kind made before (another
length, neckline or sleeve) reruns the recipe with new numbers, as here; a **variant of the same garment** lifts the
shipped mesh, as in the next bullet. Recutting a lifted mesh into a new design by hand failed (Tangerine Tide's tee from
the shipped Y2K tee, 2026-12-12: a stepped V along the grid rows and bust nubs after 3 passes, both already solved by
the recipe: a closed neck cut flat afterwards, `toplib.FitBody`). Three Harlequin items reached clay in one to three runs this way: the
bodysuit from the Aerobics leotard's generator (a new outline only), the heels from the Sock Hop heels (a collar instead
of the cut opening, the block heel drawn in to a stiletto), the glove from the Mosh Pit glove (longer, the fingers cut
off). Say in the new script's docstring what is kept and what differs. Two traps from the bodysuit: outline keys by
depth fraction are not ordered against back-view keys (key the back and side by angle round the torso), and an edge
read row by row from painted views comes out wavy (draw one smooth line).
- **Reusing a garment that passed in game: lift the shipped mesh, don't regenerate it.** The libraries change after an
  outfit ships: rerunning the Y2K tee's generator gave a shell up to 11.2 mm off the one that passed under the bust.
  Load the shipped piece from its outfit's workbench and change only what the new design needs. Give the generator an
  option for the variant (`--hem=lettuce|plain`) rather than forking it: with the same vertex order, the difference
  between two runs is a clean delta to apply to the shipped mesh (`tools/create_pop_princess_covered_tee.py`: 831
  vertices, at most 4.6 mm; 0 crossings). Check the weights the same way: `skinlib.fitted_top_weights` gave the shipped
  weights back.
- **A shorter or longer variant changes only the length.** Anything shaped along a piece (spread, widening, curl)
  reads its position in absolute terms, height or arc length from the support, not as a fraction of the variant's own
  length. The Kunoichi headband's short tails reused the long tails' builder over t = 0..1 of their own length, so the
  whole spread and flare were crowded into the last few centimetres: the fresh-eyes reviewer saw a sharp crease and
  the ends forking in mid-air. Taken from the long tails' curve by height, the short tails are the long ribbon cut
  shorter (`TAIL_END_A` in `tools/create_kunoichi_accessories.py`; `docs/validation.md`, "Kunoichi 1.0.0.27: headband tails A/B").
- **A new hem on a garment that passed: move its rows, don't rebuild it.** A hem that rises toward the back is one tilted
  plane through the level hem; below the last fixed row each column's rows are stretched to that column's new hem, so
  the pleat count, depth and face list stay as passed and the variant takes the passed UVs and maps loop for loop
  (`meshlib.tilted_hem` and `meshlib.stretch_to_hem`; Pop Princess's `--hem-back` in
  `tools/create_pop_princess_skirt.py` calls them; `tools/uv_pop_princess_skirt_hike.py`). Name the costs before
  the user picks: the paint squeezes where the rows do (to 0.67-0.55 of its length at the back), and a hem raised above
  where the weights turn into the legs loses its leg share (81% and 50% at the two heights [measured]). **Raising a hem
  uncovers what it hid:** check every layer under it again (the thong's back strip, trimmed for the level skirt, had to
  go back up to z 1.08). For a seat that should just show, the hem at the buttock crease plus 2-3 cm read right in game
  (the user picked 0.96 over 0.99 with the crease at 0.93-0.94: "A is just right. B is too overt"; `docs/validation.md`,
  "Pop Princess Peekaboo skirt test 1.0.0.6").
- **A second item from pieces an item already has** (Pop Princess Mary Janes beside the warmers item that wears the
  same shoes): a new collection that links the first item's objects, not copies, so a fix reaches both, plus the piece
  that differs, appended again from its source workbench (`tools/pop_princess_maryjanes_item.py`). Copy instead when
  the second item needs its own UV map (`uv-layout.md`, "Adding a part to a finished item"). Prove the copy against
  the source: its Body exported with the same 32,998 vertices in the same order, 0.0 mm off.
- **A source garment's own structure comes along with it.** Read its surface before building on it: steps, vents,
  the places the body already pokes through, and its self-crossings. Larian's rich doublet brought a 9 mm step beside
  the neck (seen in game as "an unusual vertical ridge below the collar"; the untouched doublet has the same step), a
  back vent, a bust that pokes through as shipped, and 485 self-crossings where its sleeve islands run through the
  body wall [measured]. Relax a step on rays from the front, forward and back only; count the source's own crossings
  once and pass that number to the export as by design (`joints` in `exportlib.export_item`).
- **Cut the source above a vent or split and grow the new part from a level edge.** A skirt grown from the vented hem
  puckered the seat; cut level at z 1.09, above the vent, it did not (`tools/create_dragon_officer_dress.py`).
- **A hanging skirt is taut down its length as well as round it.** Rings that each follow the body's outline at their
  own height give a jut under the waist, a hollow and a corner at the hip (the user circled the dip). The profile down
  each column is the upper hull of (drop, radius) from the waist, so the cloth runs straight from the waist over the
  hip to the hem; ease the source garment above the join onto the same profile, or a crease stays at the join.
- **A bust under a hanging dress is one shelf.** The full hull across the slice reads as cloth; 45% of the way from the
  skin to the hull read as two breasts with a valley. Give the front of the chest its own clearance pass (4.5 mm
  [mine]): a skin point through the cloth showed in game as a pink dot. Over the whole torso the same pass pushed
  the side off the arm and made 1,949 crossings.
- **Build a slit into the grid from the start.** Double its column when the rings are made and spread the opening over
  many columns each side (12 here). Splitting vertices afterwards left spikes, and moving only the slit's own column
  folded the strip beside it.

### Finding a game garment by the item's name

Cutting from a game garment is the first route for every piece, and the search is by item, not by file name. Larian
names its files by mesh type: a Models search for Cravat, Ascot, Jabot, Neckcloth and Necktie found nothing, though the
game has two cravats.

- **Use FearTaylor's Camp Clothes as the catalogue.** It names vanilla NPC outfits after their wearers ("Magpie
  Davys", "Lady Whitburn"). Read its names (`english.xml`), find the template by its DisplayName handle, take the
  race's visual ID from Equipment/Visuals, resolve it in the male or female clothing visual bank to its GR2, extract
  it and render a contact sheet. A sweep of every HUM_M coat took one job: 60 units on one sheet
  (`projects/harlequin/review/bt2/vanilla-coats/`; the converted templates are in `reference/game/mods-lsx/ftcc/`,
  ignored).
- **Why cutting wins.** The sculpted detail is in the mesh. The hard places (collar, armhole, sleeve) already deform
  in the game's animations with Larian's weights. Most vanilla visuals exist for every race and body, so a refit
  starts from Larian's version for that body. The meshes are budgeted and come with LODs.
- **What it costs.** Joins where two sources meet: bridge them, or let one piece lap over the join (a jabot covers a
  band's front join). Only what exists: no vanilla long coat has lapels. Detail and texel density differ between
  sources; repainting hides most of it.
- **The order, per piece, at intake:** a game garment that has the piece or its hard part; then Marvelous Designer for
  the missing pieces that are plain panels; never cloth generated in code (AGENTS.md). Small, tight forms made by
  tying or gathering (a knot, a bow, a ruffle) don't come out of a drape: find them on a game mesh
  (`marvelous-designer.md` §1).
- **Offer the vanilla piece unchanged first.** When a vanilla piece is wanted as it is, a body can wear the game's own
  visual by reference (`vanilla_visuals` in `outfit.json`, `docs/windows-workflow.md`): nothing of Larian's is packed
  and there is no mesh to review. Change the mesh only for what shows in game. The Harlequin monocle went this way
  after a full refit had been briefed (the user: "is all that necessary?"), then got small touches of its own.

- **A game garment is a cut source for a change of length or hem, not for a new shape.** Moving every vertex of a
  coarse two-walled skirt (873 vertices, rows uneven, hem not level) onto another profile failed three times: 736, 411
  and 128 faces through the body, the inner wall through the outer, a ragged hem. Its triangles sag between vertices
  that clear, and a vertex's wall can't be told reliably on rolls and creases [measured,
  `tools/create_santa_enchantress_skirt.py`]. Use `meshlib.stretch_to_hem` for length; anything more is a new garment.
- **Pull and measure a cut source before it is shown to the user as a choice.** A "skirt" picked from its picture
  turned out to be a waist peplum, 100-123 cm from the floor.

### Working on the game's mesh

A game garment is not a clean mesh. Read these before the first pass over one.

- **Pose-check the untouched original first, and keep it as the baseline.** Larian's trousers cross themselves in hip
  flexion (sit 126, run 76 pairs [measured, HUM_M Pants_D]); ours read 138 and 76, which is Larian's residue and not
  a fault of ours. Run the baseline whenever a piece starts from a game mesh
  (`tools/check_harlequin_m_poses.py item=baseline`).
- **Its loose parts lie through each other at rest.** Larian's Shirt_B crosses itself in 229 pairs, 173 of them its
  placket strips sunk through the front. Stepping the whole mesh back made it worse (318 to 2,669). What works:
  `ml.order_layers` puts each loose part wholly on one side of the part under it, `ml.untangle_parts` steps apart
  folds inside one part, `ml.smooth_crossings` relaxes the rest; alternated, 270 to 0.
- **Its vertices are split along UV seams, and the copies drift apart.** Any per-vertex pass (layer ordering,
  untangling, smoothing, shrink-wrap) moves each copy on its own: a sleeve-to-cuff join opened 4.35 mm and showed as a
  slit at the wrist in game. After every such pass, count the open edges away from hems and openings and compare them
  with the game mesh's own seam chains; sew them back with `ml.split_seams` and `ml.sew_seams` (each pair welded at its
  midpoint with the mean of the weights; faces and UVs kept). A mirror check can't show this on an asymmetric mesh.
  Rule and method [mine], gap 4.35 to 0.0 mm in every loop frame [measured, `tools/fix_harlequin_m_cuffs.py`].
- **Quads with three corners in a line export as zero-area triangles.** An earlier edge split leaves its midpoint as
  a corner. Split each such quad from its middle corner before export. Test triangles, not faces: a quad with one
  zero-length edge passes a face-area test and fails `check_garment` (10 triangles on five button shanks). Weld exact
  duplicates at the stage that makes them.
- **Measure the point density of a region before trying to smooth it.** A boot's heel counter at 1-3 points per
  45 degrees x 1 cm stayed lumpy through two reviews; pushing it onto a smooth field fixed the shape, not the shading,
  and splitting its long edges then smoothing crumpled it. Sparse regions are rebuilt (`footwear.md` §3).
- **Thickening a frilled mesh: taper to zero at its folds.** Frills fold back on themselves almost flat, and an
  offset of any thickness passes through the fold (`ml.thick_sheet`: 330 self-crossings at 0.3 mm, 315 at 0.8 mm).
  Taper the thickness to 0 where the fold is sharp (the least of N · face normal under 0.3 [mine]). `ml.tidy` then
  welds the zero-thickness vertices, so remap the weights by position afterwards. Where every corner of a face is at
  0, keep one face: a doubled face folds the UV layout. Build a two-sided sheet from triangles: on a twisted quad the
  two faces split along different diagonals and cross (`tools/fit_harlequin_m_vanilla_cravat.py`).
- **Tell hardware from cloth by its size in mm, not its vertex count.** A 90-vertex cuff lining read as "rigid" under
  a 100-vertex rule and the shirt came through it by 37 mm. Rigid only under 25 mm across [mine].
- **Blender 4.5 custom normals follow vertex moves:** corner-to-face angles were unchanged after moves of up to
  107 mm [measured]. There is no need to turn them.
- **Before touching the mesh for a line the user dislikes, check whether the texture script draws it** (a groove
  painted wherever two pattern pieces meet was removed from the waistcoat's back with no mesh change).

### One garment over another, inside one item

**The rule (the user, 2026-12-10): an outer garment is never an item of its own fitted over another slot's item.**
A coat, greatcoat or jacket is built into the same item as what it is worn over, as one integrated garment, with the
layer under it cut away or thinned where it is hidden. Evidence: the Harlequin Body Type 2 coat, Larian's
`HUM_M_CLT_Jacket_C` in the Underwear slot over the camp-clothes suit, had to clear every layer under it, needed its
sleeves let out 15-38 mm [measured] and read "far too bulky"; it was dropped (`projects/harlequin/retired/coat-1.0.0.37/`).
The game cannot hide another item's under-layer. The techniques below are for layers inside one item (a waistcoat over
a shirt, a coat built into a suit). They were learned on that coat and on the suit under it.

- **Larian builds a layered look as one layer, with the under-layers only where they show.** Share of the torso area
  that has another part beneath it: coats 0.30, jackets 0.18, tunics 0.13 (medians). Its frock coat
  (`HUM_F_CLT_MiddleClass_Body_A_0`) has a waistcoat of two front pieces (the right one 675 triangles), a shirt that is a
  collar and a panel in the V, and sleeves that are one plain tube welded to the coat (714 triangles the pair) with
  their folds in the normal map. Coat bodies are single sheets, doubled only at lapel, collar and cuff [measured]
  (`docs/developer-handbook.md`, 2026-12-18, "What Larian does at the bust, armhole and neck"). Model an under-layer as the pieces seen in the opening, not as a whole garment to be cleared.
- **Check the under-layer's bulk against the outer piece before choosing it.** A full shirt sleeve stood 36-39 mm
  outside the coat's fitted sleeve; the torso needed 12-18 mm and the collar 26 mm. Change the under-layer (a plain
  sleeve under a coat) before letting the outer one out.
- **Finding what comes through.** Count every outer face between an under-layer vertex and the skin, whichever way it
  faces: looking only for the back of an inner face missed single-walled sleeves. In a pose, aim each ray at the
  vertex's own skin from rest (nearest body triangle at rest, carried with
  `mathutils.geometry.barycentric_transform`); with the arm at the side the nearest skin is the arm and the ray runs
  through the sleeve (30-36 mm "through" against 16-17 anchored). Let the reach grow until the depths stop changing
  (`layerlib.anchors`, `layerlib.poke`, `layerlib.summarize`; `tools/check_harlequin_m_coat_poses.py` is the worked
  example).
- **A move field: blur each round's envelope over space and let rounds add up.** Scaling one round up to meet the
  peak overshot (26 mm for a 17 mm need). A 45 mm spread [mine] kept the walls' spacing better than 30 mm.
- **Let a sleeve out by an offset from the arm's axis, not by a scale.** A scale sized to each station's need read as
  a forearm tube telescoped into the upper sleeve, and doubled the cuff's flare. Choose the offset on the result: the
  game sleeve's median radius plus the need, never rising toward the wrist, no steeper than the sleeve's own taper,
  smoothed. One offset across a whole turned-back cuff, or its layers shear through each other (cuff crossings
  115 + 132 varying, 84 + 65 flat; Larian's own 78 + 78). Leave out the small disc that closes a game sleeve inside
  the cuff when measuring the need. Move buttons by the offset at their own centre.
- **Don't divide a need by a small blend weight.** Inside a fade, need / weight took an upper arm to 1.5 times. Count
  only stations where the fade is nearly full and report the rest.
- **Tucking one layer's edge under another.** Measure the strip as it is seen (parallel rays from the viewing side,
  first hit per ray, per column, in every loop; drop the body regions the item hides). Measure the slot before
  promising a tuck: a 3.6-5.7 mm waistcoat can't go into a 2.5-4.7 mm gap without thinning. Slide the edge along the
  surface it lies on, keeping its offset, not up in z (a straight guide crossed the shirt 183 times). Back off per
  bin next to a crossing, limit the step between neighbouring bins (1.5 mm [mine]) and smooth only where the back-off
  cut the edge (the measure: `layerlib.owned_tree` and `layerlib.seen_strip`, as `tools/measure_harlequin_m_back_neck.py`
  uses them; the slide: `tools/raise_harlequin_m_waistcoat_neck.py`).
- **Slide a front edge along a smoothed tangent field.** Per-vertex tangents parted a collar point's layers by 50 mm.
  Leave the rim faces out and average the direction over 25 mm [mine], so every layer at one place slides alike.
- **A following layer needs its own pass.** After one layer moves, run the outward pass again on what follows it (483
  vertices came through a front that had slid out).
- **When a piece is replaced, refit every neighbour to it.** A waistcoat draped clear of the shirt met the cravat in
  748 triangle pairs, because the drape's avatar had no cravat. The old piece's fit is not evidence for the new one.
- **Don't delete a layer hidden under another unless the top one covers it to its edges everywhere.** A partial
  delete leaves thin open pieces in the sandwich: they crossed the band in 32 of 65 frames and their cut edges let
  rays see inside.
- **A band laid over a low-poly garment is cut by its facet ridges.** A 0.4 mm gap over columns of facets 13 degrees
  apart left 245 crossings at rest; a 1.0 mm gap, and drawing in the few garment vertices still within 0.5 mm of the
  band (hidden under it), cleared them. Pick a cut's edges by where they are: "all boundary edges" caught the ankle
  hems as well as the waist.
- **Read a floor off the under-layer without its sleeves, and look at a section before guessing.** A sleeve's inner
  side is within 3 cm of the body's side, and a panel read off the whole shirt stood 2-3 cm out there. A plane through
  the armpit, plotted, showed in one picture what two rounds of guesses had missed. (The panel this was learned on was
  generated in code, a route no longer used.)

### Draped from a pattern

Choose the route by what makes the garment's look (`marvelous-designer.md` §1):
- **Folds that are the look, on a loose tube held at one end** (leg warmers, slouch socks, pushed-up sleeves,
  scrunched cuffs): drape it in Marvelous Designer. The Pop Princess warmers passed in game on their first drape
  (1.0.0.8: "They look absoltuely perfect. Don't change a thing.").
- **A cloth garment with real reference clothing** (Larian's or a well-made mod's garment of a similar shape): cut it
  from that mesh (next section). Marvelous Designer is not required.
- **A cloth garment with no real reference clothing** (tops, dresses, skirts, jackets, a collar sewn to a neckline): draft
  it (stage 2b, `pattern-drafting.md`), then sew and drape it in Marvelous Designer in the game's rest pose. The
  Kunoichi top, drafted by moulage, read in game as "resting on the body" (1.0.0.3). The Hello
  Owlie jacket, traced rather than drafted and draped in A pose but skinned arms-down, was "a complete total mess" in
  game (1.0.0.7); the user, 2026-12-04, put that down to not using MD properly (`marvelous-designer.md` §1).
- **Blender's own cloth** settles tails and stacked hems resting on a shoe (`trousers.md`), but didn't bunch a knit
  tube on a limb.

**A draped piece keeps the drape's surface.** Seams, darts, topstitch and bar tacks are painted, not pressed into it;
keep edge loops and a seam-distance attribute for the texture code. Four clay passes of modelled grooves (0.3-0.45 mm),
dart fills and bar tacks on the Tangerine Tide skirt each disturbed the cloth beside them, and the surface drifted up to
4.8 mm from the approved drape [measured, `projects/tangerine-tide-clothes/review/skirt-clay.json`]; the user: "paint
the seams on the skirt". A neck or hem on a diagonal belongs in the pattern or the generator's rings: cut across a
finished grid it leaves a stepped edge.

The method, the checks a drape needs before it is a game mesh, and its maps are in `marvelous-designer.md`; the tools'
quirks in `docs/drape-tools.md`. Bringing a sewn drape in (one welded sheet thickened per vertex; laps cut beneath and
laid where they were; points shared without a seam split; the upper binding at an overlap with its own turned edge)
is in `marvelous-designer.md` §8, "Bring it in". What the jacket trial taught about construction is in "First: what object is it?".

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
- **When create scripts run each other, save from the outermost one.** If a later script rebuilds pieces an
  earlier one made (belt loops rebuilt over the belt), a save from the inner script puts those pieces back as
  the inner script makes them. The first Mosh Pit shorts, saved from their details script, left a loop crossing
  the belt 941 times and the export refused [measured]. Say in each inner script's docstring which script to
  save from.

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

**For hull rings from the hips to the bust, drop the arms and use a smoothed radius table.** Slices of the workbench
body at one height tore a skirt block-out into shreds: the A-pose arms reach the hip and bust slices, and a 9k-vertex
body is too sparse for one thin slice to give a smooth ring. Drop the vertices weighted over half to the arm groups,
then build one radius table by (height, angle) from a fixed centre, in 1 cm slabs, smoothed over 3 cm and 15 degrees
[mine] (`tools/create_gladiatrix_blockout.py`; handbook 2026-12-10, "Hull rings need the arms dropped"). A block-out
only: it was not built further or seen in game.

**Take a hull from rays, not from a thin band of vertices.** A hull of the body's vertices within 4 mm of a height
holds too few points: a channel's edge built on it went wavy (its cut 33 → 51 mm tall) and dipped 5 mm under the skin.
Ray-cast the outer surface every half degree at a few heights and take the hull of those points (`hull_of` in
`tools/kunoichi_md_skirt.py`). **Take an edge's hull at its own height.** The same channel's top edge, on the hull of
a band reaching 10 mm under it plus 4 mm, stood 13-15 mm off the hip at the sides and curled out like a cuff (the
fresh-eyes reviewer: "a stiff cuff"). On the hull from 4 mm under to 3 mm over its own height, plus 2 mm [mine]
(`OFF_TOP`, `TOP_BAND`), the band leans in as a contoured waistband does.

**Smooth any per-height measurement in height before placing geometry with it.** A section centre taken from the
vertices within 6 mm of each height jumped by centimetres where the breasts entered and left the band, and every point
placed by angle about it jumped too: a back lacing run went 7 mm backwards and kinked, in every earlier render.
Smoothed along z (a Gaussian of 1 cm on a 2 mm grid) the run is monotonic (`_cy_raw` / `cy` in
`tools/create_kunoichi_top_cords.py`).

A band laid on a hull keeps the hull's corners the same way. HUM_F's waist hull has a corner of 10–15° every 10–18 mm,
and one 78 mm edge bridges the spine [measured]. Smooth the band's radius along the ring (a Gaussian over about 10 mm,
mirrored at the middles), held to at most 0.5 mm inside the hull each pass: the corners are cut by 1.4 mm at most and the
band reads as leather (`gauss_ring` in `tools/create_sock_hop_belt.py`). A true offset rounds the corners and leaves the
facets between them flat.

Smooth a ring as points, not as a radius over angle that may only grow. The average of a convex r(θ) is larger than
r, so a Gaussian over the angle that never moved inward swelled a belt row 5 mm at the front in 12 passes, where the
waist curves most. Smoothing the row's (x, y) points and keeping the larger of the result and the requirement moved
only the bumps: 2 mm at most [measured on the first Mosh Pit belt, in Blender only].

**Bands, wraps and cuffs round a limb** (sweatbands, thigh tapes, a wound wrap, a bracer). Two sets of helpers, both
in use. `tools/mp_objlib.py` (`Limb`, `Path`, `flat_strap`, `worn`) makes the strap flat and wears it, the method
since 2026-11-29 ("First: what object is it?", part 2); the rebuilt Mosh Pit wraps use it. `meshlib` builds the band
in place from a ray-cast skin field, as the Aerobics sweatbands do; the first Mosh Pit wraps used it too (Blender
only, shelved). What the `meshlib` set does, and the faults it fixed [all measured there]:
- `ml.limb_band` builds a band round a limb (with `fill_periodic`, `smooth2d`, `fit_above`, `ring_part`, `outward`,
  `loop_lengths`, moved from the Aerobics sweatbands, whose report came out identical). Its centre line is any
  function of the angle, so tilted and saddle rings come free. `limb_wrap` and `limb_band` take the gap as a function
  of the place along the limb; `ml.ball_end` closes a wire in a ball and `ml.torus` makes a ring.
- `ml.limb_axis` gives a frame along a bent limb's centre curve (section centroids, smoothed, carried without
  twisting), and `ml.limb_wrap` winds interleaved strips in it at their true width on the surface. Through HUM_F's
  elbow (19° at rest) widths taken along the axis would narrow the strips by a third on the bend's inner side.
- **Three ways laps go wrong on a wound strip.** Over a bend's outer side the surface runs longer than the centre
  line, so 24 mm strips at a 20 mm spacing stopped lapping and touched (64 crossings; `min_lap` keeps 2 mm under the
  next crossing). Where strips slant, the crossings bunch, and a lift ramp of fixed length runs into the next lap
  and stacks turn on turn (6–11 mm, and the strips folded): end each ramp before the crossing above starts. And the
  mesh draws a lift straight between rows, above the smooth curve it was checked against (248 crossings): check laps
  against the lift as meshed. 48 sections a turn looked the same as 64; 4 rows across a strip crossed.
- **Laying one band over another** took three fixes before 0 crossings: lift over the lower band's span at the
  neighbouring angles too (a sloping edge moves 2–3 mm between angles: 248 crossings), widen the lift by one of the
  upper band's rows (a face across the step cut the corner: 131), and part the two by 0.3 mm, not 0.1 (opposite
  shears put their diagonals up to 0.15 mm apart: 20).
- **A cuff over another layer's end.** `ml.limb_outer` reads the layer's outer face by rays from outside toward the
  axis; a ray from the skin outward meets the layer's lining first. `ml.ramp_under` turns the step at the layer's
  end into a cone no steeper than 1 in 4: followed as a step (6 mm over 1 cm), a wound cuff crossed itself 176
  times, because two lapped layers took different corners of the curve. Leather bridges such a step anyway.
- A frame along a limb must span the joint it measures from: `limb_axis` once measured from where its sampled
  range began, every place on a bracer was 55 mm off, and the wrist's girth read 228 mm for 141. Fixed in the
  library: the range now always spans the joint.

**Scrunched rolls** (leg warmers, slouch socks, pushed-up sleeves). Drape them in Marvelous Designer first
(`marvelous-designer.md`): the Pop Princess warmers' drape replaced three rounds of hand-built rolls and passed in game
as built. Build them by hand only where a drape isn't possible; the Aerobics warmers passed in game that way. Before
building a kind of piece made here before, read the earlier outfit's script and this entry: the Pop Princess rolls
went round-crested ("stacked inflatable rings") before the cure below was read. Even, round rolls read as stacked tyres.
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
- **A slouched hem rests on what is under it.** Tucked back under its own folds over a shoe's collar, the front read as
  "a shelf" (the user); folds 73-79 mm out with the hem at 59 mm overhung nothing. Set the hem where the laces' slope
  reaches the folds' line, and never more than the knit's thickness + 2 mm + a slack [mine: 4 mm in front, 20 behind]
  off what is under it, so the band lies on the laces and flares over the heel. Take the outermost surface from 4 mm
  under to 14 mm over the hem's height (a ray at its own height misses sloping laces), and smooth max(radius, needed)
  rather than low-passing the radius (`tools/create_pop_princess_warmers.py`; `warmers-v1-v2-compare.png`).
- **Refit a finished tube onto a changed under-layer by pushing out from its axis.** Swapped onto heeled shoes, the
  warmer crossed the new leg, sock and heel in all 238 poses. Pushing each point off the nearest shoe face nicked the
  tube at a buckle's corners (V-shaped, 9.8 mm); blurring that push with each point's push as a floor compounded to
  27 mm and 12 self-crossings. What worked: re-measure the leg table on the new leg, push radially to the outermost
  surface (a ray from outside), blur the displacement six times, push once more: 0 self-crossings, 8.4 mm at most
  (`create_pop_princess_warmers.py --shoe=maryjane`; `stage3-warmers-maryjanes.json`).

**A roll along a curved edge** (a collar on a neckline, piping on a curve). Three cures from the Sock Hop collar
(`tools/create_sock_hop_top.py`):
- **Smooth the edges first.** Walk out once to find the roll's two edges, smooth each along the curve and lay it back on
  the body, then build every section between the middle and the two edges. Sections walked out square to the curve
  crossed on the inside of a bend (129 crossings where the neckline turns from the chest onto the shoulder; 0 after).
- **Lift it over a groove.** Lift each row toward its neighbours' middle along the curve, never in (a hull along the row).
  Laid on the skin, the roll dipped into the spine's groove and looked pointed at the back.
- **Mirror the control points past both ends.** A monotone cubic (`ml.pchip`) ends with a slope, so a curve from the front
  middle to the back middle, mirrored, meets the middle at an angle. Mirrored keys make the slope there 0 (the corset's
  neckline had the same V: `docs/outfit-art-workflow.md` §2, "Corsets").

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
- Stiff cloth on this shell (denim shorts) needs a fall below each bulge, a seam that falls with it and a
  fairing pass: `trousers.md` §3, "Shorts in stiff cloth".

**Bridging hollows on a finished shell** (a stiff boot shaft over the Achilles dip and the ankle bones, a drape sunk
between the muscles of a broad back). Smooth the shell on its own mesh, outward only: each vertex may move along its
normal toward its neighbours' average where that is outward, never in. The number of passes sets the widest hollow
bridged; add a cap, a start height and the places to leave alone (open edges, seams, a boot's instep).
- **Find the hollows before choosing the start.** Run it once uncapped and read where it wants to move. On the
  Harlequin boot the outer side wanted 4–10 mm at z 0.09–0.18; a start at 0.115 left the ankle bone's bump, and a start
  at 0.04 crossed the sole (39 pairs). It shipped 150 passes, a 7 mm cap, from z 0.09: outer 4–7 mm, back 4.6, no
  crossings [measured] (`tools/create_harlequin_boots.py`, "The shaft as stiff patent").
- **On a draped jacket:** 40 rounds, on the body pieces above the bust, edges and seams held, lifted it out of the V
  between the trapezius ridges and the hollow before the armpit (`create_hello_owlie_jacket_mdtest.py --span`).
- **Why not the hull.** These hollows run up and down the body, so no horizontal section shows them. A push to the
  hull at each height took the jacket's hull depth from 12.2 to 2.6 mm and changed nothing in the renders. A straight
  tape line up the leg would have lifted the boot's back 11–20 mm and its instep 30–60: a stovepipe.
- Dead ends: smoothing a radius round an axis instead of the surface. The boot's spine sits near the front, so every
  oval section read as hollow at its sides. A hull pushed slab by slab leaves bumps; a one-sided Laplacian fill barely
  moves (2 mm). The crotch notch of tight shorts is a hollow across the body and takes the hull, row by row:
  `close-fitting.md` §3.

**A fitted top that bridges** (a tee, a blouse, a jersey dress). Cut one connected shell like the garment, front,
back and sleeve grids sharing their seam vertices. Start it on the body, then relax it in numpy as a membrane with
the body as an obstacle and a weak pull toward it (`tools/create_y2k_tee.py`: 8,340 vertices and 900 passes in 40 s, 0
crossings on the first full run; the approved tee). The fit body and the membrane are in `toplib.py` (`FitBody`, `relax`),
which the tee and the Sock Hop top call; start the next top from it.
- **One number sets the fit: the bridging length L** (pull = step/4 × (edge/L)², for a grid of quads). 30 mm
  follows the body, 75 mm spans the cleavage and armpits like a tee, 90 mm hangs straight from bust to hem
  [mine].
- Seam vertices keep to planes (armhole, side, shoulder), so the cuts stay where the pattern put them.
- Heavier edge weights near a spot draw the grid closer there without new topology.
- **Smooth the body first** with PN triangles (normals shared across the region splits), or its facets show in
  pale cloth.
- **Spanning the cleavage.** The bridging length can't span it when the neckline is fixed far behind the bust: the pull
  down the front wins. At L = 200 mm, and with edges across weighted six times, the Sock Hop top still sank 21–22 mm
  between the breasts [measured]. A stretched knit lies on the hull of each horizontal section: push every vertex in front
  between the breasts out to the fit body's section hull plus the offset, faded at the edges (`hull_push` in
  `tools/create_sock_hop_top.py`; valley 0–1.4 mm). Ask which the design wants: the approved tee shows the valley; a 1950s
  knit top spans it.
- **Hold what the membrane would slide.** Three faults on a relaxed V-neck top (the first Mosh Pit crop top, Blender
  only; 162 self crossings to 0 [measured]), each found by plotting the half shell. The rebuilt top is a tube cut by
  planes ("First: what object is it?"), which has none of them; they matter wherever `relax` meets a cut.
  - A cut with a reflex corner (a V's tip, 260° of cloth round it) lets the averaging pull the free boundary through
    it: the middle column slid up past the tip and folded into the opening. Hold the middle columns' heights and
    leave their depth free. A crew neck has no such corner.
  - Seam vertices free to slide in their planes drift to the corners (a shoulder seam's last vertex ended 0.4 mm
    from the strap's corner, a 37° tuck). Hold each seam vertex's place along its seam.
  - A point offset along the body's normal and then reset in x lands too close where the body is steep. Step along
    the held line until it is the offset away. Print each edge's tuck and tightest bend radius beside the crossings.
- The bust's corner and the nipple: `close-fitting.md` §2. Weights: `skinning.md`, "Sleeved tops".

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

A smooth union of radius k swells two walls that run side by side within k of each other by up to k/4. On a heel the
leg's tube ran down the waist 1.5 mm inside the foot box's wall, and the 20 mm fillet bumped the footprint out about 1 cm
at the inner arch [measured]. End one shape before they run together (`TUBE_LOW` in `shoelib`; `footwear.md` §3).

**A shell over a hand** (a glove whose fingers stay drawn; no mask covers one hand only, SKILL.md stage 1). The
rebuilt Mosh Pit glove is the body's own triangles below the elbow, split as smooth patches, faired and set a
leather's thickness out (`tools/create_mosh_pit_glove.py`). The first build made it as a level set of the skin's
distance, remeshed (`ml.distance_grid`, `ml.surface_nets`, QuadriFlow; Blender only, shelved). What that route
taught holds for any shell over fingers [all measured there]:
- **One shell, not five tubes.** At the webs the fingers come within 1.9–3.4 mm of each other, so tubes 1.5 mm off
  each would cross. A level set joins them at the webs as leather does. `ml.surface_nets` needs its `SHEETS` table,
  or the webs come out non-manifold.
- **Measure clearance along the skin's normals, from under the skin.** Between two fingers the nearest shell face
  can be the next finger's, facing away; pushed by that reading, the shell ran away to 29 mm.
- **One face size is too coarse for a finger.** 7–9 mm faces put six or seven round a finger, each chord 0.8 mm
  inside: 729 of 1,813 skin vertices came within 1 mm. Cut only the sides whose middle comes within 1.2 mm of the
  skin, round the finger and not along it, three rounds, then push at most 0.5 mm (9.0k triangles). Doubling the
  remesh target cost 14.6k and left 270; cutting by sag cut every valley chord too (28k).
- **An offset of a hollow is sharper than the hollow.** The wrist's crease came out as pinched dimples over smooth
  skin. Relax one way only across it: vertices may move out, never nearer than the offset.
- **An exact offset copies the body's facets** (part 4 above): the forearm's 20 flat faces made a 19-sided cuff.
  Low-pass the edge loop (`ml.smooth_loop`, 8 harmonics); blurring the distance field instead pulled the tube
  1.4 mm in and left it uneven.
- Faces with two sides on a cut edge go flat once the edge is laid on its plane (folded 100–154°): take the lone
  corner out of a quad, drop such a triangle, and hold inner vertices a few millimetres under the plane.
- QuadriFlow refuses edges under 0.1 mm with "needs to be manifold": scale the mesh ×100, remesh, scale back.

**Profile sweeps** (soles, welts, waistbands, belts, piping). Sweep a 2D profile along an outline
offset with mitred corners. Tag each span of the profile (`Part.add(..., tags=...)`, written as an INT
face attribute) so the UV and texture stages can find a band: Dorothy's sole has welt, rope, stripe
and outsole tags. Evaluate every profile height at the point's own (x, y), not its station's: where the
top line rises fast (toe spring, 0.3 mm per mm), a footbed edge 2.5 mm under the upper stood 0.4 mm over
the line and crossed it. Offsets that vary slowly (a sidewall's flare) can stay per station.
- **Change a profile's points by their index, not by a test of side.** A rule meant for the ledge's inner point, keyed
  on "inside the outline", also caught the last point of a bottom round wider than the ledge and lifted the underside's
  edge to the top (1,600–1,900 crossings; `sl.platform_profile`).
- **Seat a part on its support as built.** Take each point's height from a ray to the support's mesh straight above or
  below it, not from the curve that built the support: a block heel keyed on the sole's curve crossed it at the back
  corners (158 crossings). Keep its edge inside the support's rounds by more than the chord between two of its points
  sags (0.3 mm in from a 3 mm round still crossed 68 times, 1.5 mm in 20), and give a hidden cap rings close enough to
  follow a curved seat [mine] (0 left; `sl.build_heel`).
- **Wind every quad from one quad whose outward side is known.** Facing each quad away from its section's middle
  (`ml.orient` against the centre) flips quads near the edges of a wide, thin section wherever it curves up and down: a
  57 × 3 mm belt showed notches and ledges on its back. Sweep every section in the same order and set one winding for all.

**Overlay panels with a real step** (leather laid on leather: a toe cap, mudguard, quarter, yoke or patch).
Model them on the shell itself. Define the panel as a scalar field on the surface, negative inside; a smooth
minimum joins several shapes into one panel with rounded corners. Cut every face along its zero line, moving
a crossing within 12% of an edge's end onto that vertex so no slivers form. Offset the inside faces along
the vertex normals, and add a wall of its own vertices along the edge, so both sides render hard. Only the
walls cost triangles (146 quads a shoe), and the panel can't cross its shell. Keep raised vertices on an
open bottom edge on that edge's line (`sl.split_field`, `sl.raise_panel`; several heights with rounded edges,
`sl.terrace`). They came from `tools/create_aerobics_sneakers.py`; a new shoe imports the library.
- **Pull the outline straight before cutting.** The 12% snap moves the cut, not the vertex, so an edge jogs by
  up to 0.8 mm. Call `sl.pull_to_line` first, and cut two outlines that meet in a corner one at a time, before
  anything is raised: the corner then has a vertex.
- **Lay a panel with two parallel thin edges on the shell as a strip** (a shoe strap, piping): cut in, it comes
  out ragged. Let each edge run to the sole line on its own, so the cut end hides behind the sole's lip
  (`lay_strip` in `create_y2k_sneakers.py`).
- What a lip must clear is a smoothed function round the outline. Read station by station it steps, and the lip
  shows it.
- A notch's inset goes along one axis: along the outline's normals, narrow stations cross where it turns. Fade
  in a fillet that starts at a plane (`FILLET_FADE`), or it bumps the corners there.

**Panels cut from the shell** (patch pockets, a fly, flaps, badges on a curved garment). They are easiest as
copies of the shell's own faces (`panel`, `onto` in `tools/create_y2k_trims.py`):
- Copy the faces, subdivided once; cut with `sl.split_field` along signed-distance fields in an (arc, height)
  chart; lift along the shell's smooth normals by 0.25 mm plus the thickness; close with walls that have their
  own vertices.
- **Cut one field after another, not one combined polygon.** Where two fields meet, the corner stays sharp; one
  polygon's corner is chamfered by a grid cell. Let the polygon run past the edge the other field makes.
- **Put the cut's vertices back on the line afterwards,** a step along the field's gradient on the surface: the
  snap wobbles the outline by up to 12% of a cell.
- Draw curves through Chaikin corner cutting. A resampled polyline keeps its control points as kinks, and a clay
  render shows them.
- **A raised edge** (a pocket mouth) is the same cut left in the shell: raise the outer side along it, fading
  away over 15–20 mm, and to nothing before it goes under another piece or ends. Run the curve past its visible
  end (`bag_g`, `mouth_h` in `create_y2k_jeans.py`).
- Split what the cut leaves with more than four corners, so the mirrored copy triangulates the same way.
- **On a coarse shell use `sl.ShellPanels.panel`,** which holds what a 1 cm shell needed (the first Mosh Pit
  shorts' details, Blender only; numbers [measured] there):
  - Subdividing the shell's faces linearly keeps the new points on the flat faces, and a lit back pocket showed
    each 1 cm face as a diamond. `panel(phong=0.75)`, the default, moves the finished panel onto the shell's Phong
    surface (normal noise p95 2.47° flat, 1.21° at 0.75, 2.41° at 1.0, which overshoots). Move the whole cut panel
    at once: placing points during each subdivision folded a yoke where two cuts meet (17 crossings).
  - Two cuts that cross a face close together leave slivers whose walls cross. `panel(min_edge=0.2 mm)`, the
    default, closes outline edges shorter than that before the walls go up.
  - `sl.rounded` (Chaikin) cuts a quarter of every edge off each corner a pass: two passes took up to 2.5 cm off a
    five-corner pocket and it read as an oval. `sl.filleted(poly, r)` rounds each corner to a radius and keeps the
    outline.
  - Cut each side's details from its own faces when the shell isn't mirror-exact (0.14 mm median, 2.2 mm at most
    there).
  - The Y2K trims pin `phong=0, min_edge=0`, so their panels stay as released.
- **Cards laid over a hanging panel** (fringe over a pocket bag): a ray per vertex misses a card face that spans the
  panel's edge. Test with the panel's nearest point within the card spacing, then lift any face still crossing by
  0.3 mm steps along the panel's normal.

**Drawn ridges** (a sole's wall, ribs, piping lines). Triangulate round them (`sl.mesh_strip`): a constrained
Delaunay of the unrolled wall, with each ridge's foot and crest as edges. A height field on the grid
stair-steps, and split grid faces leave nicks.
- Add a third and fourth line 1.5 mm outside the foot and the crest (left out where another ridge's edges run).
  Smooth normals fade over the first triangle beside the crest, and without the band its width follows the
  grid's stagger and the shading comes out toothed.
- Thin the columns where stations crowd (`col_gap`), keep grid points out of the ramp (`clear`), and don't mark
  edges on the wall sharp: an angle threshold near the ramp's own (50°) marks them here and there.

**Turned edges.** A hem, collar or armhole turns inward: a rounded edge ring, then an inset facing a
little way back inside. Build the facing as an inset copy of the shell faces along the edge, winding
reversed, split on the same diagonal as the shell quad above it. Offset it along the garment's own
normal, not the body's.
- **Stop a turned-in facing short of where the shell turns in.** Laid along a straight line, a bound edge's facing came
  out through a Mary Jane's waist, where the upper turns in under the top line (19 crossings). Cast a ray from each
  facing point along its line and stop 1.5 mm short of the shell, the lengths kept smooth without growing
  (`sl.rolled_edge`).
- **A fold-back is a hairpin.** A fold-down cuff or a rolled hem needs its own vertices on each layer: one shared at the
  fold can't face out on both.
- **Round a turn in a turned edge to a radius well over the facing's depth.** Where the edge turns with the cloth
  outside the turn, the facing runs into itself: a back scoop's end rising into a strap turned about 60° in a few
  millimetres and crossed. 21.7 mm of radius for a 6 mm facing cleared it and moved the line about 2 mm [measured,
  first Mosh Pit crop top, Blender only].
- **Split the normals where a bound edge folds over the cut.** Shared rim vertices bleed the bead's normals into the row of
  faces under the cut, and where the cut slopes across the rings that row shows as a light sawtooth band (8 mm deep on a
  shoe). `ml.make_object(sharp_tags=[(upper, collar)])` marks the edges between two tagged regions sharp.
- **Flat-shade a turn made by extruding a cut edge inward.** Smooth-shaded, the turn's normals bleed into the outer
  face's top row and it shades into scallops; flat turn faces leave the outer face its own normals (Mulhorandi collar,
  1.0.0.25, `projects/mulhorandi-jewels/review/audit.md`).
- **A smooth backing needs few rows.** Copying a relief face's rows for its underside copies its cost: a collar's
  underside with all 21 relief rows added 10k triangles; five rows gave the same shape for 1.7k [measured, Mulhorandi
  1.0.0.25].

**Edges round an opening** (a glove's knuckle hem, a boot's collar, a stocking welt, a thumb hole). Cloth round an
opening is pulled taut round it, so its edge is one smooth line and not the skin's.
- **Lift the edge to its section's smoothed envelope.** Take the section's convex hull as a radius round the hull's
  centre and smooth it to about 10 waves. A smoothed line undershoots the bumps (the knuckles' tops), and there the
  edge keeps the skin's wobble. So lift the line to the raw one wherever it dips under, smooth again, and repeat about
  60 times (`envelope()` in `tools/create_harlequin_boots.py`, `taut` in `create_harlequin_glove.py`). Move the cloth
  out to it radially, capped at 3 mm and eased in over 10 mm. Lifting each point to its neighbours' average does
  nothing in hollows that also curve down along the limb. The hull taken slab by slab gave a "lettuce edge"; a 6 mm
  cap crossed the cloth 49 times.
- **A band round a coarse limb takes the envelope too,** or it copies the facets and reads as a polygon from above.
  At 16 waves a stocking welt touched the thigh's corners and bridged its flats (median 1.4 mm off); at 8 it bridged
  too much (4.2 mm).
- **Before choosing a cut, check its section is one clean loop.** A thumb's plane took in the web at 5 and 8 mm past
  the joint and gave a clean 62 mm ring from 11.
- **Tidy a cut before building the edge on it.** A plane field cut through a triangulated surface leaves slivers (323
  edges under 0.4 mm on the glove), and they show as puckers. Weld them (`ml.tidy(part, weld=...)`, 0.35 mm), then take
  each cut face's normal by Newell's sum, since its first three points can lie in a line. The cut still wavers, as it
  averages each edge point between a vertex on the line and one behind it: move the edge's points onto the line in the
  cut's plane, at most 1 mm (more crossed the cloth behind it in the palm's hollows, 120 crossings).
- **An even hem is a profile** (lip, inner face) at each edge point, plus a flap that follows the cloth's own surface
  back under it, thinned only where the skin leaves no room.
- **Ramp a step in thickness** between a binding and the body over 3 mm, on three cut lines (at 1.5 and 3 mm). One
  face wide, it shades as a sawtooth; four lines opened a hole.

**Straps looped on hardware** (garters, harness straps, D-rings, chains of eye pins): `straps-and-hardware.md`.

**Straps on a surface** (facings, belts over cloth, boot straps). Give each section three points across
(an 11 mm chord across a curved vamp dips 0.4 mm into it), then `ml.lay_strap(secs, trees, thick)`:
stations whose faces still cut something are lifted and the strap rebuilt. A large settle lift means
the path is wrong, not the strap. Free straps (a pull tab, a buckle prong) use `ml.box_strap`.

**A strap that meets a garment's edge grows out of its piping** (SKILL.md, "Lessons"). The method that passed in game
(`tools/create_harlequin_straps.py`, `Worn.join` and `strap_on`; `projects/harlequin/review/stage3c-straps-v3-joined.png`):
- Find, for each lane across the strap, where it reaches the piping's outer wall: the piping, not the cloth, whose rim
  shows 1 mm outside the piping and parts the two golds with a line of cloth. Cut the strap's end to that line 0.15 mm
  off it, put its top level with the piping's top, and widen it by a third over its last 9 mm [numbers mine].
- Round a corner of the edge (a cup's top, a back's corner) a lane runs on beside the corner and the end crosses the
  piping. Three limits cleared 51 crossings to 0: no lane more than 6 mm past the middle one, no steeper than 1.3 across
  the strap, and three times the piping's bulge as standoff where it is convex [mine].
- Lay the strap flat to the skin: outward is the skin's own normal averaged along the path. With a section plane's
  normal as "across", a strap stood on edge wherever the plane cut the body at a slant and needed 13 to 15 mm of lift.
- Lift each station to clear the skin at five points across: a strap flat across its width cut a curved body 290 times.
- Check a join from the side and from below before showing it. From the front a strap 3 mm under the rim looked tucked in.

A strap across a rim, where the surface steps (a shoe's edge onto the sock): lay it by ray casts in a tilted plane onto
the outermost surface, then limit its slope along the strap, dist'_i = min_j(dist_j + 0.5 |s_i − s_j|), and settle it
with `ml.lay_strap` (the strap in `tools/create_sock_hop_shoes.py`).

**A leather strap reads by its edge.** At the leather's own thickness (2.4 mm) with square edges, boot straps looked
"rather thin, almost tape-like" to the user, and 3 mm deep buckle frames too thin. Shown three, the user picked the
thickest: 5.5 mm with bevelled edges and 6 mm deep frames ("go with C", a Blender sheet of the first Mosh Pit boots;
that build's approvals no longer stand). `ml.strap_n` and `ml.lay_strap` take a thickness per row across, so the edge
rows can be thinner and bevel the edge. Read a reference's ease for a strap as where its outer face is, and bevel
every leather strap's edges.

**Belt loops over a belt that stands off the garment.** Laid station by station along the garment's normal, with a
ramp off each end, loops cut the band's lower edge where it rests on the hip's shelf (the normal tilts about 25° up
into the band there), lifted 3–5 mm off the shorts or zig-zagged through themselves (150 crossings). Build each loop
in an upright plane square to the waist instead: its centreline is the outer envelope of the garment's profile and
the belt's profile, each offset as a circle (the strip's half thickness, the belt's room), inside corners rounded
1.5 mm. Every loop then sat 0.5–0.7 mm off what it lies on along its whole length [measured, first Mosh Pit shorts,
Blender only]. Two traps: a belt whose top comes within a few millimetres of the garment's top leaves the loop no
room to come down, so end it flush at the belt's top; and take the belt's edges across the loop's width where the
belt slopes. Check where the loops sit before placing anything else on the belt (a badge planned at the centre back
sat under the centre-back loop). The rebuilt shorts make each loop a short strap over the belt, sewn above and below
it (`tools/create_mosh_pit_shorts_details.py`). `ml.settle_box_strap` and `ml.round_strap` settle a strap behind
loops; they lift a touching end cap's own two stations, where the Y2K copy lifted the wrong end.

**Rigid hardware** (buttons, studs, eyelets, rivets, hooks, plates). `ml.dome`, `ml.lathe` and
`ml.slab` stand `LIFT` (0.25 mm) above the highest surface under them, found against `ml.tree_any` of
what they sit on. `dome(settle_axis=True)` takes its axis from the surface's mean normal under it, so
it stands upright on a curved panel. Never sink hardware into cloth: the export joins everything into
one mesh and sunk parts count as self-intersections. A disc wider than the cloth under it is flat (a badge over a
breast: the cloth fell 12.9 mm away under a 7.1 cm badge's sides) takes `ml.badge`: its back is a quadratic fitted to
the cloth under the whole disc, its curvature scaled by `bend`, with a wall from the cloth to its rim. The user picked
bend 1 (follow the cloth) over half and flat for the first Mosh Pit badge
(`tools/deprecated/mosh-pit-v1/create_mosh_pit_pins.py`).

**A swept bar's corners must be rounder than the bar is wide.** `ml.buckle_frame` (with `ml.bent_frame` and
`ml.bend_radius`, moved from the belt script with an identical mesh) sweeps each bar round a corner of radius
corner − bar / 2, so the inner edge runs at corner − bar: 4 mm corners on 4.5 mm rims folded into themselves (108
crossings); 5 mm cleared them, and the library now refuses such a frame. It makes a frame of flat bars; since
2026-11-29 metal buckles are cast (`cast_buckle`, "Traps when placing on a surface grid"). What a buckle costs: at
3 mm sections a 31 × 42 mm frame with its prong took 1,172 triangles; sections every 8 mm on the straight bars, 4
round each corner and an 8-sided prong take 560 [measured].

**Cords** (laces, drawstrings, piping, ribbon edges). `ml.tube` along stations on a path over the surface:
sample the surface densely, put each station on the highest surface under it plus clearance, then settle
segments that still cut something. Lay cords in the order they cross (lower strands first) and test each against
everything laid before it. A shoe's laces run one strand from eyelet to eyelet, narrowing to rounded tips
(`add_lace` in `create_y2k_sneakers.py`): blunt ends on the eyestay read as stumps.

**Cords and bows on a garment** (side lacing, a back bow, a halter's nape bow: `tools/create_kunoichi_top_cords.py`,
sheet `projects/kunoichi/review/made-cords-a.png`):
- **Find the garment's surface from inside out.** From the section's centre, find where the ray leaves the body's skin,
  then take the farthest garment hit within a few cm beyond it (3 cm there). A ray cast from outside inward hits
  whatever is nearer, an arm in A pose, and the lacing shot sideways (cords 10.2 mm in the skin).
- **Lay a bow's loops over everything under the whole loop:** the outermost surface within a band of heights round each
  point (-1.6/+0.6 cm there [mine]), pushed out along the horizontal ray. Pushed out along each point's own face
  normal, the loops zigzagged over a band's lip; contacts between the cords and the bands fell from 178 to 53.
- **Tails hang** (`hang()` there): going down, each point stays at least as far out as the one above it. A tail laid
  on the surface ran into a band's lower lip where it dropped off the band.
- **A loop pulled tighter than the cord collapses inside its knot,** and the collapsed point has no tangent, which
  Divine refuses (`failure-modes.md`, "Invalid TangentModel"). Drop the loop faces wholly inside the knot
  (`kunoichi_lib.inside_dropped`, `bow(open_in_knot=True)` in `tools/kunoichi_lib.py`).
- **A drape isn't symmetric.** Lay each side's cords on its own panel; cords mirrored from her left ended 2.7-4.8 mm
  off her right panel. Hold eyelets level with their height: picked as "most forward on a ring round the edge point",
  one side slid 1.1 cm down. Chains and ropes, and which
way to split a twisted tube's quads: `accessories.md` §4.

**Bows and ribbons.** Lay the ribbon's width along the loop's sides so it reads as a flat band; stack
layers along the strap; start tails inside the knot (docs §2, "Ribbon bows").

**Scarves, sashes and ribbons with bulk.** Silk and satin have bulk where they fold, roll and knot, and a single sheet
reads as paper from the side whatever the shader. The Sock Hop scarf's ends, one sheet each, were "a thin piece of paper"
in game (1.0.0.25); closed, 7 mm across their middle and 3 at their edges [mine], "the scarf thickness looks good now"
(1.0.0.26). How to build it without folds (`tools/create_sock_hop_scarf.py`):
- **Hang it first.** An end leaves its knot as cloth does: a straight span with a slight sag to where the line that
  clears everything below first touches, then it lies on what it reaches (`end_part`). Read the sheet's side view for
  anything that hangs.
- **Grow the thickness outward from the fitted back face.** Offset both ways from a mid-surface, the inside of each
  convex bend folded (84 crossings where an end wraps the fur collar's top).
- **Ease out of sharp concave turns, and spread thickness changes over 14–16 mm**, not 8: a thick piece turning tightly
  crosses itself (89 crossings).
- **At a pointed tip, copy the normals and edge directions from the row above** and give the point row one depth
  (23 crossings to 0).
- A flat band with rounded edges is `ml.stadium`. Mark the line the UV stage opens a closed piece along (a point
  attribute down its back, the tip included; `uv-layout.md`).
- The cost: thick ends touch what is under them more in bending poses (7.5 mm into the fur in the corpse pose). Look in
  game.

**Cloth has two faces.** Every cloth piece is an outer and an inner layer with closed, rounded edges, never one sheet:
a single sheet reads as "thin plastic" in game whatever the shader (the Kunoichi 1.0.0.2 top). Well-made mods do it
with an inner mesh under 1 mm behind, lined cups or edges turned over about 1 mm, and draw the bound edge as a light
rim in the colour map (`docs/third-party-mod-study.md`, "Thickness, bust and neck"). `meshlib.thick_sheet(part,
thick)` gives a sheet its inner face and a rounded lip on its open edges; `thick` may be one value per vertex (cloth
1.5 mm, bands 3 mm on the Kunoichi top [mine]), and `part.src` records each face's sheet face so a script can tag
outer, inner and lip. A drape from Marvelous Designer is welded first (`marvelous-designer.md` §8). The thickness costs
texels: the inner faces take about 15% more atlas area (`uv-layout.md`, "A thick drape").
- Over the bust, cloth lies close on the upper slope (3-7 mm), passes over the apex and drops straight from it to the
  band under it; it doesn't tuck back under the breast. At the neck, panels narrow to a strap or end in a collar;
  none of the five studied dresses takes a wide panel round the back of the neck.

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

**Skin pieces** (a reshaped lower leg above a heel, a thigh under a skirt). Bare body an item draws in place of a masked
region, on the body's own material (`skin_suffix`; `docs/windows-workflow.md`, "skin_suffix"). It is Larian's geometry:
build it from the local extract and keep its GLB out of Git.
- **Cut it from the body's own triangles by hide region.** On HUM_F every triangle is in one region (`feet` 150, `shins`
  36, `knees` 15, `thighs` 185 in COLOR_0's green [doc]); match the code within ±2.5 (`skinlib.hidden_by_code`).
- **Leave its outer edges whole.** A midpoint on an edge the neighbouring region doesn't have leaves that region's edge
  once the joint bends, because its skinned place isn't the middle of its ends' when their weights differ. Keep the
  body's stored normals on the edge and turn the rest by what the reshaping turned. The Sock Hop leg piece's join stayed
  within 0.002 mm over the run, sprint and idle [measured on the built GR2] (`ml.skin_piece`, which reports the
  join).
- **Carry the body's UVs face by face, and compare them with the body's in the built GR2** before a build goes in game.
  A thigh piece cut as positions and faces got a provisional smart projection and drew random pieces of the body's maps:
  hard-edged patches down to the knee (Sock Hop 1.0.0.11, a median 0.65 UV units off the body's). Copied corner by
  corner (`body_uvs` in `tools/export_sock_hop.py`): "leg texture is fixed" (1.0.0.13).
- **The body's marks aren't the piece's.** The crease behind a bent knee and the kneecap's notch in the sprint are the
  body's own: render the bare body in the same poses before blaming the piece.
- **A race that reaches the fit with a skin of its own needs its own visual.** Tiefling Female wears HUM_F's fit through
  `DefaultParent` but has her own skin material, and her legs drew human skin until the builder gave her a skin twin
  (`SKIN_TWINS`, Sock Hop 1.0.0.34). It is automatic for HUM_F; for another body, check `SKIN_MATERIALS` in
  `bg3outfits/material.py` lists it.
- **An origin with her own body skin shows a tone step at the piece's edge.** A `_Skin` piece draws on the body's
  generic material; Shadowheart (`HUM_F_NKD_Body_Shadowheart`) and Karlach have their own material and skin texture
  [doc, `reference/game/banks/HumanFemaleBody.lsx`]. The user saw a straight line behind Shadowheart's knee above the
  Tangerine Tide boots; the join itself measured 0.002 mm at rest and 0.02 mm in the loops. It is not a mesh fault and
  the builder can't pick a material per character. A custom character should show none [not tested in game].

**Fur cards** (a fuzzy outline: a plush collar, a pompom). Alpha-cut tuft cards, built so they never cross: the export
gate refuses crossings (`tools/create_sock_hop_collar_fur.py`; Sock Hop 1.0.0.16 in game: "yes that looks perfect now").
- Each tuft is a tent: two one-sided faces meeting at a ridge, both facing away from the surface, lying along the pile,
  lifted 0.5 mm and rising toward the tip.
- Tufts go in rows round the roll, each tuft's half width at most `CAP` of the rows' spacing; along a row each lies over
  the next, higher by `ALONG` times the row's rise, more than the next tuft's ridge can rise. Drop any tuft that still
  crosses anything (616 of 3,156, most where the roll meets the top).
- Each vertex takes the surface's normal and weights at the point under it, so the cards shade and move as the pile.
- Full rows read as a brush. About a third left out at random (30% in the set the user picked), a rise per row and
  7–15 mm lengths [mine] read as fur.
- The cards map a sprite block no island uses; the texture stage draws the strands there and adds it as one more island.
- Cost: 14,400 triangles (25,400 for full fur) on a dress drawing 43,900, at every distance, since an item with a cloth
  mesh has no distance versions. Tell the user ("Which triangles show"). Anything laid over the cards must see them
  (Pitfalls: rays miss parts seen edge-on).

**A fur trim on a garment** (band, roll and cards; Santa's Enchantress, measured in Blender, not released):
- **Cut the band from the garment's own outer face**, along one line of a field: f = min(height / W_hem, distance to
  the slit / W_slit), cut at f = 1. Offset it 0.4 mm, round its thickness to nothing at the top line and give the hem a
  lip (`tools/create_santa_enchantress_skirt_fur.py`: 7,194 triangles, 0 crossings). A patch cut at a height has a
  boundary there that a hem finder reads as hem; and where a top line closes flat, remove the lip faces by the vertex
  each roll vertex was made round, not by which corner they touch.
- **Lay a fur roll's sections in radial planes where its edge turns sharply** (a sweetheart V, a cup corner). Built
  square to the edge it folded over itself, 486 self crossings; each section in its own plane round the torso's axis,
  0 (`tools/create_santa_enchantress_bustier_fur.py`).
- **A card's sprite UVs follow its winding.** A face wound against its sprite cell is mapped mirrored (u to 1 - u), or
  the export counts a folded UV triangle. Keep the sprite's place in a 3D corner attribute: a FLOAT2 corner attribute
  is a UV layer to Blender, and the export reads the first one (`tools/uv_santa_enchantress.py`).
- **Fur cards raise two Divine errors of their own** (`failure-modes.md`, "Divine and the builder"), and their
  vertices can pass 65,535: put the fur and what lies on it in a second mesh of the item.
- A four-tuft sprite sheet from the image model, on a transparent ground, replaced the code-drawn strands [not seen
  in game].

## Symmetry: left first

Build the left half (x > 0), then `ml.pair(left)`: all left faces, then the same faces mirrored with
their order kept and their winding reversed. So the same face of the two halves lists its corners in
opposite orders: code that reads a built grid back finds each half's order (`ml.tube_grid`). Stage 5
copies UVs face by face from left to right (`uvlib.mirror_uvs`), and stage 6 bakes the left half only.
When the two sides of the body differ (legs aren't exactly mirrored), build each side in a side-local
frame (x mirrored for the right) and mirror the result back, keeping the face order, as
`create_dorothy_boots.py` does.

**Test the mirrored copy against the body too.** The body is not symmetric: a stocking welt lifted clear of her left
thigh still crossed her right 30 times.

**A part placed in a mirrored frame comes out inside out** (`placed(part, o, r, u, n)` with r × u pointing against
n). Run `orient_closed` on every closed part after building, not a fix to one part's normals at a time.

**Weld a mirrored piece at the middle by vertex pairs, not by distance** (index and index + half): `ml.pair_welded` does
it. `ml.pair` leaves each half its own middle vertices and `ml.tidy` welds only along an edge, so each half shades on its
own and a line shows down the middle (the Sock Hop top's front and collar's back). Merging by distance at x = 0 also merges
the copies a wall keeps for its hard corner, and the shared normal shows as a dark spot. Earlier outfits built with `pair`
may have the line: check their middles.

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
- **Two legs:** the girth of one leg every 100 mm beside the body's (`trousers.md` §4).
- **Loose vertices and zero-area faces:** keep only vertices a face uses (replacing a part's faces leaves its
  old vertices behind: 672 weighted, saved ones on the tee), and run `ml.tidy(part)` before `ml.make_object`
  (the sneakers had 9,266 unused vertices and 12 zero-area triangles, which the exporter refuses). The crossing
  gates don't see either, so run `check_garment.py` on the joined item at the end of stage 3, not at stage 7.
- **Connected parts:** weld a piece built face by face, then count its parts and print the count beside its
  crossings. Helpers that give every face its own corners (`quad` and `slab` in `tools/mp_objlib.py`) leave a
  piece unjoined: the Mosh Pit belt unwrapped as 1,130 islands, and straps, pockets and boots shaded face by face
  in every clay render, which read as "faceted" before anyone knew why. Welded by position (1 micrometre; `weld`
  in `tools/mp_objlib.py`) with the hard edges marked by angle (`ml.make_object(sharp_angle=)`): 3 islands and
  smooth pieces [measured]. The crossing checks hide the fault, because they treat faces at one place as
  neighbours.
- **Sharp-edge angle:** print the histogram of the part's dihedral angles and put the threshold in its gap. On a
  curved, chamfered part the rim's angle sweeps a range: a chamfered metal band (a cone) ran 25-64 degrees round its
  ring, so `sharp_angle=40` split only stretches of it, and every switch showed in game as a light/dark step the full
  height of the one-quad band. Splitting every edge over 18 degrees (the gap was 10-25) fixed it with no vertex moved
  (Harlequin choker 1.0.0.53, `tools/fix_harlequin_choker_normals.py`; handbook 2026-12-11, "A crease in a metal
  band"). A step the full height of a one-quad strip is a normal switch, not a texture or a kink.
- **Triangles:** report per piece and in total, as information. There is no cap, not even the example
  mods' counts (SKILL.md stage 1): match the reference. If a detail comes out faceted or flat, give it
  more triangles where it is modelled. The other way round, a part needs only the rows its shape needs: before the
  export, list triangles per part (by its region tag) and ask of each big one whether its rows follow a curve.
  Straight runs, flat panels and even tapers need only their ends. The Kunoichi fan's sticks, built with a row every
  6 mm out of habit from curved bands, gave the same shape with a row every 30 mm: the fan 11,720 → 6,280 triangles,
  nothing visible changed (`STICK_ROW` in `tools/create_kunoichi_accessories.py`). Y2K's first cargo pockets and hem were drawn flat and saw-toothed
  to stay under a cap (2,552 triangles; 26,432 once the cap was lifted).
- **Landmarks** when matching a photo: `--landmarks=<json>` writes named model points for
  `photo_match.py solve` (reference-matching.md §5).

Then run `scripts/check_garment.py` on each piece for faces turned toward the body (deliberate inner
rims excepted) and degenerate faces.

### Which triangles show

There is no cap, and evenly subdivided generators still spend triangles where nothing shows: flat cloth, hidden
walls, rivets at 408 each. Once a model is approved, measure each piece against simplified copies of itself and
tell the user what it costs other players while the stage is being reviewed, not at the export (the user asked
what 198,484 triangles would do to other players, a stage late).
- **Distance alone misleads.** Collapsed until 99.5% of its surface had moved 0.2 mm, that item kept 62,072
  triangles, which read as "two thirds do nothing". Rendered with its textures, the same copy had torn stitch
  lines at the UV seams and wrong highlights where hard edges were merged: Blender's collapse keeps neither
  (`projects/y2k/review/triangles-compare.png`).
- Judge a reduced mesh textured and close up before quoting its count. To cut the close-up mesh, generate it
  coarser from the same curves.
- For the distance, make distance versions: `tools/make_lods.py` keeps seams, normals and weights (SKILL.md stage 7).
- **An item with a cloth mesh has no distance versions** (the builder refuses cloth with LODs), so everything in it draws
  its full count at every distance. Quote the cost of detail added to it that way (the fur cards in "Fur cards").

## Review and gate

Render a review sheet: a per-outfit `tools/render_<outfit>_review.py` (Dorothy's takes `--pieces`,
`--tint`, `--heat` for an offset heat map, and `--panels` for front, back, side, three-quarter and
close-ups). For a reference image, add the overlay and side by side from the solved camera.

What a review sheet must not hide, and what to look at before changing a shape:
- **Hide alpha cards in a clay render, and say so.** Workbench draws them solid: fringe cards that are cut out in
  game drew as a 2 cm grey band round each hem, read as a turned-up cuff, and hid where the hem was. Or draw them
  with their cut-out texture.
- **Hide the body regions the item masks.** HUM_F's bare sole sits 6.8 mm under z 0, so under a boot built on the
  floor the hidden foot showed pink through every lug groove in a view from below. Drop the masked faces as the
  game does (`mask=<codes>` in `tools/render_sock_hop_poses.py`, which draws other outfits' collections too).
- **A plan view needs a tilt and a cut.** Seen from straight above, a boot is hidden by the thigh, and the
  picture's turn is undefined because the camera's up axis is parallel to the view. Tilt the view 1° (direction
  (0, −0.02, 1)), clip above the ankle and leave the body out.
- **Set the finished item beside the reference at the body's scale, from all four sides, when stage 3 is first
  shown.** Stage-by-stage checks against one drawing passed a pair of shorts that failed the user's eye in the
  first whole-outfit render ("everything looks great except for those shorts"): 2–2.5 cm low at the waist, 2.5–3 cm
  high at the side hem, the back pockets 9.5 × 5.6 cm for 11 × 8.5 [measured at 0.5 mm a pixel, with height lines
  every 2 cm]. With a measured reference pack, the sheet is the built piece over the approved views
  (`docs/reference-pack-workflow.md`).
- **When the user talks about a body part's form, render the bare body there in clay with a raking light.** One
  picture of the seat settled what two rounds of reference overlays had not (the user: "look at the model of the
  naked butt"). `ml.crease_line` finds the crease under a bulge per column, from level rays.
- **For "flat" or "boxy", slice before changing a setting.** Level slices of the body and the garment show which
  way the cloth is wrong; a render does not. A seat that read as "more flat" had the right hem heights: the shell
  crossed a 32–41 mm deep cleft with a dip of 4–6 mm, so two cheeks were one panel [measured].
- **Before an A/B on a shape setting, print which limit each vertex ends on** (target, cap, floor, midline gap).
  Three fall rates rendered nearly alike because a hem cap held the cloth out, not the fall; and a 6 mm cap
  equalled a 10 mm one because the edge's own 7 mm ease set the floor.
- **Read a stiff shell with reflection stripes.** Blender's `reflection_check` matcaps show lumps that clay hides.
  On a 1 cm mesh the stripes kink at every edge however smooth the surface is: render a subdivided copy (for the
  test only) to tell spacing from lumps, and a shipped garment in the same views beside it. No current renderer
  has the option; the shelved one did (`--panels=zebra` in
  `tools/deprecated/mosh-pit-v1/render_mosh_pit_review.py`).

Gate: zero crossings, clearances and offsets in range, the check script clean apart from explained
warnings, and the user has seen the sheet and approved it. Save the workbench (`--save`) only then,
and before skinning.

## Pitfalls

`docs/outfit-art-workflow.md` §2 lists them by garment. The ones that recur:
- Projecting every vertex to its nearest skin point folds fabric into hollows. Bridge them.
- **Pushing folded cloth off the skin irons the folds flat.** A per-column push to a minimum offset, or onto the
  tape-measure line, lifts the valleys more than the crests, and the gathers vanish wherever the push is large. Move
  each fold out whole, by the largest push across its width (`fold_max` over 11 columns in
  `tools/create_gladiatrix_mini.py`). That generated mini was stopped after three review rounds (a waistband that did
  not read, a placket too flush, kinks under the band) and made in Marvelous Designer instead, as the standing rule
  says: cloth is not generated round the body in code (AGENTS.md; handbook 2026-12-10, "Pushing generated gathers").
- Measure clearance from an under-layer along the vertex's own ray (outermost hit plus the gap), not
  to the nearest point: that misses a layer seen edge-on.
- **A field sampled by rays misses thin parts seen edge-on.** A scarf laid on a front ray field (rays every millimetre)
  still crossed a fur collar's cards 107 times. Add the thin parts' vertices to the field, spread over neighbouring
  cells: 0 crossings, 0.9–1.3 mm to the nearest card (`front_field` in `tools/create_sock_hop_scarf.py`).
- Don't Laplacian-smooth a grid inside a concave outline; respace at equal arc length instead.
- Mesh chords cross where curves don't: check at the mesh's own vertices and chords, against every
  split, and ray-cast the body's section where a ring passes a long body edge.
- Raising resolution can expose sampling faults a coarse mesh stepped over (failure-modes.md).
- Detail drawn narrower than the grid comes out saw-toothed, and a step in the layer below prints through the
  one above (`trousers.md` §6).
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
- Check what hangs over an edge you move. Raising a shoe's edge at the back put it under the sock's ruffle (39 crossings).
