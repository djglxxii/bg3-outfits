# Accessories: glasses, chains, headwear, jewellery

**Each of these is a separate thing: make it on its own, then put it on** (`modelling.md`, "First: what object
is it?", part 2). A bracelet or a band is a flat strap worn along a path round the limb, snug and smooth; a bangle
or a ring is a rigid circle that keeps its roundness; a badge is a rigid disc pinned square to the cloth under it.

For small hard or stringy pieces worn on the head, neck, wrists or waist: glasses, circlets and headbands,
chains, necklaces, wristbands. It adds to the stage guides (`modelling.md`, `skinning.md`, `uv-layout.md`,
`texturing.md`).

The worked examples are the Y2K sunglasses and waist chain (`tools/create_y2k_accessories.py`,
`skin_y2k_accessories.py`, `uv_y2k_accessories.py`, `texture_y2k_accessories.py`, `measure_y2k_heads.py`; plan
`projects/y2k/review/stage1-plan.md` §26–32) and the Aerobics headband and wristbands
(`tools/*_aerobics_sweatbands.py`). In game the user called the glasses and chain "perfect" (Y2K 1.0.0.8). Bands
round a limb, headwear and the expressions under a headband are in `skinning.md`, "Sort every piece into one
kind"; a knit or terry ring's textures in `texturing.md` §2.

Contents: 1. Plan · 2. Fit something on the face · 3. Wires, rims and lenses · 4. Chains and ropes · 5. Weights:
the one-bone trap · 6. UVs · 7. Metal and tinted glass · 8. Crossings by design · 9. Test builds and the check in game

## 1. Plan

- **Slot.** An accessory worn with other clothes goes in the Underwear slot (`--kind underwear`): it draws only
  itself, and the character's underwear comes off while it's worn (SKILL.md, stage 1). Say in the plan that it
  can be worn alone.
- **One fit per body.** The game has one visual for HUM_F whatever head the player chose, so a face item is one
  rigid shape for every head. Measure the spread first (§2).
- **Real see-through glass works:** a mesh named by `glass_suffix`, on Larian's monocle shader, with its own
  small maps (`docs/windows-workflow.md`). Glass takes no dye. A lens needs a front and a back sheet, because
  the shader culls back faces.
- **Copy a vanilla resource whole,** switches that are off and group names included, when the builder gains a
  new material. The shader reads what the resource says, and nobody can see from outside which fields count.
  When a parameter doesn't explain itself, the compiled shader is the authority.
- **Measure the line before promising a length.** The chain was planned at 0.95 m from the hips' girth and came
  out at 0.69, because it lies round the waist.

## 2. Fit something on the face

**Fit one rigid pair on depth maps of every head that wears it, not on one head**
(`tools/measure_y2k_heads.py`). 31 female heads wear HUM_F's fit. Cache front and side depth maps of each (skin,
lashes, ears, eyes), then report each part's clearance as the least, 10%, 25% and median over the heads. The
numbers say what moving a part costs, and on which head.

- The 31 heads differ by up to 9 mm at the nose bridge and brow, 8 mm at the temples and 6.8 mm in eye height
  [measured]. Choose the plane the farthest feature clears, and say where the others stand off.
- **Pads press in about 1 mm, as real ones do.** They are the part that shows whether glasses sit on a face.
- A fixed offset from the eye stood the test build off: 16 mm against 13 mm for the fitted pair (median head).
- **Arms go over the ear.** Arms that end in the air before it look as wrong as the gap.
- The shipped pair (least, 10%, 25%, median clearance in mm): rims −0.8, 0.0, 1.6, 3.1; lenses 0.9, 2.2, 3.5,
  4.9; pads −3.3, −2.3, −1.5, −1.0. Parts sink up to 3 mm on the biggest noses and cheeks, and pads stand up to
  2 mm off on the smallest. Name that in the plan.

## 3. Wires, rims and lenses

- Build wires as rings by sides (a tube), joined by letting them run into each other, with solder joints and end
  pieces as their own small solids.
- **Seat a lens inside its rim.** A lens that stops 0.05 mm short, to keep the crossing count at zero, shows a
  light line of skin all round. Let its edge end inside the wire (0.30 mm past the wire's middle [mine]) and
  give the export gate that count (§8).
- A wire is 1.5–3.4 mm thick, so a 1024 map at 14 texels/mm gives 65–130 texels round it. 32% fill was enough.

## 4. Chains and ropes

- **A chain's line must be smooth before its weights are.** A line that copies the body's outline shows the
  body's facets as kinks, at rest and in poses, and no weighting fixes it: the test build's chain turned 2.81°
  per mm at rest, the fixed one 0.46°. Take the height as a few harmonics of the angle from the front (four,
  even on both sides, flat behind), make the plan view convex (a taut chain bridges the spine), and smooth it
  over about five times its thickness (16 mm on a 3.2 mm rope).
- **Weights: one set per ring,** copied from the skin under the ring's centre, averaged along the length
  (Gaussian 20 mm [mine]). Copied vertex by vertex, they bend it again. The shipped chain crosses nothing in 92
  poses and stretches 0.82–1.24 at most, which doesn't show on 1 mm segments.
- **A rope is geometry.** Two twisted strands with 12 sides a ring read as a rope; 8 sides read as beads.
  Compare a few before choosing.
- **Choose the diagonal of a twisted tube's quads.** One diagonal lies on the surface, the other cuts into it:
  0.02 mm against 0.23 on this rope. Blender's renders of the quads hide it in the normals; the silhouette and
  the baked AO show it (0.82 on a convex crown, 1.00 after). Work it out from the section (the middle of each
  diagonal against the true surface) and start each face at the corner that gives the good one. Vertices,
  weights and UVs stay.

## 5. Weights: the one-bone trap

Glasses, hats and circlets follow one bone, `Head_M`. **A whole mesh on one bone loses its weights in Divine,
and the game leaves it at its rest pose:** it hangs in the air while the head moves (Y2K 1.0.0.6 and 1.0.0.7).
The builder refuses such a mesh now. Two ways out (both in 1.0.0.8):
- join it to a mesh that follows other bones (the frame and the chain are one mesh; the headband and wristbands
  are another);
- when it must be its own mesh, as a glass lens must, give one hidden vertex 2/255 of a second bone. It sits
  inside the wire and strays at most 0.53 mm.

**"Off the face" in game is a binding question first.** The floating glasses were twice taken for a bad fit, and
refitted against 31 heads, before the user said they "do not move with animations". Ask whether the piece moves
with its bone, or read the GR2's own weights (`skinning.md`, "Rigid items"), before touching the mesh.

## 6. UVs

**A part built from rings needs no unwrapping.** Lay its strip straight from the grid: length along u,
circumference along v, one island, even density. A rope's strip is a whole number of twists that the other
twists share, and then everything on it repeats: AO averaged by place across the strand, links at a pitch that
divides the strip, gutters wrapped at its ends. The chain has 86 twists on one 16 mm strip of two, used 43
times, so it closes without a seam (`tools/uv_y2k_accessories.py`).

## 7. Metal and tinted glass

- **Metal needs something to reflect.** Chrome, gold and gunmetal look flat or black under a plain grey world.
  Judge the maps under at least two of the world lights that ship with Blender
  (`render_y2k_poses.py env=interior.exr`), and judge cloth colours under the neutral grey, since the interior
  light is warm.
- The maps that shipped: gold (0.86, 0.62, 0.30) linear at roughness 0.24–0.29; gunmetal (0.145, 0.128, 0.120)
  at 0.24–0.34, with the end knobs three times as bright at 0.16. One metal channel with a tone of 0.34 on the
  frame and 1.0 on the knobs lets one dye tint both.
- **Match a tinted lens by the ratio to the skin beside it.** Glass over skin is tint plus what shows through,
  so the picture's colour used as the tint is too light. Measure lens over neighbouring skin in the reference
  (linear), take off the share that shows through (1 − alpha), and solve the tint. The sheet's 0.28, 0.20, 0.15
  became a tint of (0.070, 0.024, 0.011) at alpha 0.80; the user had asked to try 80% after "transparent, but
  dark".
- Draw the review lens without a shadow, or the skin behind it goes black and the see-through share disappears.

## 8. Crossings by design

**Crossings by design go through the gate by exact number.** Wires that run into each other, and a lens in its
groove, cross on purpose, so "no crossings" can't be the gate and a threshold would hide a new fault among the
old joints. Let the model script count them per mesh and per pair (`stage3-model.json`: 668 in the frame, 926
between frame and lenses), and let the export refuse any other number (`JOINTS` in `tools/export_y2k.py`). A
zero count isn't a goal where one part really sits in another.

## 9. Test builds and the check in game

- **A test build first** for anything the builder or the game hasn't drawn yet (a new shader, a new slot use). A
  crude item with the pieces made different on purpose answers several questions for one look in game.
- **An A/B must be visible at play distance.** Lenses at 0.65 flat and 0.90 to 0.30 taught nothing: the user
  "could not see a difference". Make the variants extreme (0.2 against 0.9), or put one question to each part,
  and say where to stand.
- Ask in game: does it move with the head and the body, does it meet the nose and ears on another head, do the
  eyes show through, how does it look worn alone, and does each dye channel take.
- **Write down only what the user said.** "The glasses follow the head" in the record was an inference, and it
  hid the fault for a build.
