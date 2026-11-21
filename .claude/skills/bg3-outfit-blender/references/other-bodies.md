# Adding a body: carry a finished outfit to another body

How this repo fits a finished outfit to a second vanilla body, keeping its topology and UVs so one
texture set serves both. Derethee's Body Type 2 fit (HUM_F to HUM_FS, 2026-11-20) is the worked
example: `projects/dorothy/review/body-type-2-plan.md` records every stage, from plan to in game
(§9–§17). The measured differences between the two bodies are in `docs/outfit-art-workflow.md`,
"Body Type 2 (HUM_FS) against HUM_F". This file is the method.

Tools (body-independent unless named after an outfit):
- `tools/body_map.py`: a vertex-for-vertex map between two bodies that share a base mesh.
- `tools/refit_to_body.py`: carries an item's pieces through the map and saves a workbench for the
  target body. Its docstring explains each option.
- `tools/keep_layer_clear.py`: keeps a layer's gap over a piece rebuilt after the refit, or a
  piece's two halves apart.
- `tools/anim_poses.py`: poses the rig from a vanilla animation (`skinning.md`, "Test in poses").
- Per outfit: the create, skin and export scripts take `--body=<BODY>`. So do `fit_<outfit>_colliders.py`
  and `bake_<outfit>_thigh_tails.py`, as `body=`.

## The principles

These held at every stage of the Body Type 2 fit. Read them before choosing how to move a piece.

- **Move a piece by what it is.** Fitted cloth follows the body. Things with their own size keep it:
  hardware, strap widths, soles, platform heights, cords and lace lengths. A piece built by rules is
  rebuilt by those rules.
- **Everything follows what it sits on.** Hardware, trims and facings follow their carrier piece,
  not the body. Skinning has the same rule ("on another piece").
- **Measure against the source body, not against zero.** Each gap, crossing count and weight zone
  is compared with the same place on the source body. The target body's own folds and stretch are
  its residue, and they get named, not fixed.
- **Count crossings after every geometric step**, per piece and between the pieces of an item, and
  on every triangulation of each face. Clearance and stretch checks don't see folds.
- **Smoothing has biases.** A smoothed field undershoots bulges, and smoothing along each piece
  separately moves stacked layers by different amounts. Correct the first; avoid the second.

## 1. Plan

Agree on these with the user, as for a new outfit (SKILL.md, stage 1):
- **Who wears the new body's mesh.** Read the equipment races and the parent's race map
  (`docs/windows-workflow.md`, "Race map"). A body reached through `DefaultParent` isn't always that
  body: a female half-orc wears the Human Strong Female mesh and clips badly, because her own body
  differs (Derethee 1.1.0.3, `docs/validation.md`). List the characters the user will test with.
- **What changes between the bodies.** Measure before planning:
  - the bone set (HUM_FS has no `Shoulder_Twist_L/R`)
  - the joints and landmarks the create and skin scripts use
  - the hide regions. Body Type 2's `knees` mask ends 36 mm below the knee joint, against 21 mm on
    Body Type 1, so more visible thigh skin lies in the band that folds.
  - the body's cloth collider set
  - where proportions change unevenly. Body Type 2's shoulder joints sit 41% further out, its feet
    are 30% longer, and the body is 12% taller.
- **The route.** Refit (one topology, one texture set) or rebuild per body (new UVs and textures).
  The refit costs texel density: Derethee's dropped 11–14% on every piece, still above the 1,300
  floor.

## 2. Map the bodies

Two bodies that share a base mesh can be paired vertex for vertex. HUM_F and HUM_FS do: the same
vertex and triangle counts and the same 12 hide codes, but a different vertex order and about 2,100
quads split along the other diagonal. HUM_M and HUM_MS share 95% of their UV positions, so they
probably map too. HUM_F and HUM_M share 34%; a map between them would need another method.

Connectivity alone can't pair them: growing across shared edges paired 40% with 4,400 conflicts.
`tools/body_map.py HUM_F HUM_FS` seeds with UV-unique vertices checked against a skeleton warp,
grows best first, anchors only pairs whose neighbours land within the partner's two-ring, and fills
the rest harmonically onto the target surface.

Gate: report the share paired and anchored, and how far the mapped faces lie from the target
surface. HUM_F to HUM_FS: 92% anchored, one turned triangle, 99% of faces within 1.3 mm.

## 3. Choose a rule for each piece

| Piece | Rule | Option |
| --- | --- | --- |
| Fitted cloth on the skin | Carried through the map, then one field smoothed in space across the whole item (§4) | `--spatial=<collection>:<sigma>`, `--body-clear` |
| A piece laid out by design rules (a corset's cup seams, panel lines) | Rebuilt on the new body by its own rules, with the mesh kept | the create script's `--body= --keep-mesh` |
| A layer lying on its own piece (placket, cords, facings) | Rides the rest of its piece | `--layers=<piece>:<regions>` |
| A piece on another piece (facings, laces, eyelets on facings) | Carried by its carrier's motion | `--carriers=<child>:<carrier>` |
| Hardware (buttons, studs, clips, eyelets, bow knots) | Rigid islands with their size kept. Islands that touch move as one solid | `--rigid=<collection>[:<regions>]` |
| Straps and ribbons threaded through hardware | Keep their width; their length follows the body | `--ribbons=<piece>[:<regions>]` |
| Footwear | The foot rule: a straight-line fit for the foot, the sole kept | `--foot=<collection>:<sole>` |

**Rebuilding a designed piece.** Carried, a piece laid out by rules is bent by the body's
reshaping. Larian's Body Type 2 moves the inner breast outward: a line 60 mm out on Body Type 1 lands
101 mm out. Carried, the corset's cup seam bent into an arch and the cleavage panel lay over the
breast. Rebuild it instead:
- heights through a height map read off the body map down the midline
- widths as fractions of the new body's own section
- the garment's own sizes kept (piping, cord and lace lengths)
- the mesh kept identical (`--keep-mesh`), so the textures still fit

First prove the source piece still rebuilds exactly from its script (Dorothy's corset: 0.0000 mm).
After the rebuild, push the layers above clear of it with `keep_layer_clear.py --under= --over=`.

**Hardware.** Lift it off what's under it *after* the rigid fit, each part as a solid; lifted
before, a garter clip went back into the stocking. Lift along the normal of the nearest surface
under the part, turned to the part's side. The mean of a closed part's own normals is close to
zero, so it is noise: a clip plate went 1 mm into its own button. Take floors only from vertices
above that surface: a vertex beside a strap's edge reads as "under" it. Islands closer than 0.6 mm
[mine] share one rotation but keep their own centre. Fitted as one solid, a top eyelet and hook
0.43 mm apart touched in ankle bends; fitted separately, they touched at rest.

**Straps.** `--ribbons` finds the edges across a strap from its quad grid: walk across a quad's
opposite edges again and again, and the pair whose walk is longer in metres lies across. Those
edges keep their source length; every other edge keeps the field's vector, by least squares. Weld
coincident vertices for the solve: end caps built as their own island share positions with the
strap end but not vertices, and narrowing the strap left them behind (garters 40 crossing pairs).

**Footwear.** The body's field can't carry a sole: carried, both of Derethee's soles ended 7 mm
below the ground and grew 30% longer. The foot rule:
- lengths and widths from one 2×3 affine fit of the map's foot pairs, the right foot mirrored onto
  the left so the pair stays mirror images, dropping pairs over 3× the median residual
- everything at or below the sole's rim keeps its height, so the outsole stays flat and the
  platform keeps its height
- above the rim, height over the rim grows by the feet's own height ratio
- a smoothstep by height (0.10 to 0.17 m [mine]) hands over to the body's field for the shaft

Gate for footwear: lowest point at z 0, the same contact points as the source, the same platform and
heel heights, and no boot point inside the visible leg.

## 4. The field and its corrections

**Smooth the displacement in space, across every piece of the item at once.** Each vertex takes the
Gaussian mean of the displacements within 3σ; rigid pieces read the field without adding to it.
Where the body's closest point jumps (the crotch, under the bust), a shell and its facing 1.5 mm
inside can't both keep an exact offset, so exact per-vertex offsets fold layers through each other.
So did Blender's Surface Deform (137 pairs on the shorts). At σ 8 mm [mine] Derethee's self-crossings
fell from 119 / 203 / 138 / 25 / 14 (shorts, corset, vest, frill, belt) to 8 / 14 / 4 / 0 / 0, and
clearance moved 1–2 mm at most. 6 mm left the corset at 40; 10 mm moved the frill 2 mm.

**Keep mirrored halves mirrored.** Make the field mirror-symmetric (average each point with its
mirror point's value, mirrored). Otherwise seam vertices drift off x = 0, the checker joins the
halves into one UV island and reports thousands of folded triangles (8,024 on Derethee). Weld within
1 µm, not 0.1 µm: the belt's halves meet at copies 0.26 µm apart.

**Push back out where smoothing pulled in.** A mean undershoots a peak. On Body Type 2's trapezius,
deltoid and breast side, the cups, vest shoulder and shoulder tails came to 1 mm off the skin, where
Body Type 1 has 5, and that is where the shoulder moves most. The fix (`--body-clear`): every cloth
vertex that lost gap against its own source gap marks the deficit along the body normal; average
those vectors on the target body's vertices; move every point of every piece by the value at its
own nearest body point, over a few passes, outward only. Layers over one spot then move together.
Two dead ends: pushing each point along its own nearest normal (the normals part in the crotch, and
the shorts folded, 92 pairs), and a mean taken at each point itself (close layers drifted apart).

**Put back the smallest gaps.** Each piece keeps at least its smallest source gap off the body, and
each rigid part over its piece (1 mm at most [mine]). Smoothing had brought a stocking to 0.08 mm
off the ankle (0.72 on the source). A part threaded through or wrapped by a piece takes no floor
from it: measured against the strap folded over its bar, a garter clip asked for 7.6 mm. Where a part
can't move out, press the cloth in under it, as cloth gives under a clip.

**Lift a layer off another with a taper in space**, about 8 mm [mine]. Lifting only the crossing
faces' vertices folded the facings into themselves (32 pairs). Tapering over mesh neighbours was
worse (285 pairs): a separate keeper loop over the strap stayed put.

**Keep a piece's halves apart.** Where the new body is fuller between them, the refit squeezes a
bridging seam. Body Type 2's thighs pinched the shorts' leg panels beside the crotch seam from a
4.17 mm gap to 0.30, and they crossed in pelvis twists. `keep_layer_clear.py --halves=<piece>` pushes
the halves back to their source gap, along x, up to 4 mm [mine].

## 5. Check and review

After every refit run, print and compare with the source body:
- self-crossings per piece and crossing pairs between pieces, before and after, on every
  triangulation (a non-planar quad crossed only when split the other way)
- clearance off the body and between layers, against each piece's source gaps
- edge stretch. Before blaming a method for odd stretch in one spot, compare the body map's own
  edges there: Body Type 2's skin takes most of its higher knee in two rows behind the knee (edges
  ×0.36 to ×3.5), and an exact carry copies that.
- seam vertices on x = 0, rigid parts at their size, hardware not sunk into its carrier (count per
  part: in the first refit, before hardware followed its carrier, 15 of 26 studs sank into the vest)
- soles flat on the ground

Review against the form the garment should show, not only against defects. The user judges a
garment by the body under it ("this is where the breasts are, so that area needs to show that
form"). Slices and a dip map found no hollow in the first Body Type 2 cups, yet they bridged the
breast at 7–17 mm instead of following it at the cups' 5 mm. Measure what the cloth does over the
body part beneath it, at its design offset. Render each stage beside the source body.

## 6. Skin on the new body

Rerun the skin scripts with `--body=<BODY>` against the new body and its own armature. Then:
- **Weights come from the body wearing the piece.** Copying Body Type 1's tested weights into the
  crotch zone cleared the pelvis poses, but walk, stride and sit then pushed the body 2–17 mm
  through the shorts. Smoothing harder changed nothing.
- **Read every rule at the same place, not the same height.** Test a garment rule (smoothing zones,
  tail blends, a frill's blend) at the source rest position of the same vertex; the refit keeps the
  mesh, so the vertex is the same. Test a body rule at the source point of the same skin spot,
  through the map. Read at the source body's heights, the rules did worse: stride 88 shorts
  crossings against 9, kneel 454 against 277.
- **Centre joint blends on the new body's joint.** A refit carries the garment's shape, not the
  rig: Body Type 2's `Toes` head sits 14 mm ahead of where the foot fit puts Body Type 1's. Rules tied
  to the garment (heights over the sole) read off the refitted mesh; rules tied to a joint are
  centred on the new bone.
- **A cord or trim over a steep weight change follows its shell.** Under Body Type 2's fuller bust,
  the cup-seam cord's nearest skin points and the shell's carry different weights. Copying the skin,
  it crossed the shell in a forward bend (76 pairs); following the shell, 4 pairs, 0.48 mm deep.
- **Re-tune smoothing per body.** Twelve smoothing passes behind the knee kept Body Type 1's stocking
  clean in walk; on Body Type 2 they pulled the stocking off the skin it should follow, and thigh
  skin showed through when running. Four passes kept walk clean and halved the skin showing (the
  plan's §17).
- **Count the new body's own self-crossings** in each pose, to separate "the clothes got worse" from
  "this body folds more". Body Type 2's toes cross at rest, its fingers in arms-forward-90, and its
  hip crease in sit (158 pairs against Body Type 1's 96).

Gate: as stage 4, plus the game's run and sprint loops (`skinning.md`, "Test in poses"), with every
pose compared with the source body's numbers.

## 7. Cloth on the new body

- **Refit the colliders to the new body** (`fit_<outfit>_colliders.py body=<BODY>`) and size them from
  the moving limb (`skinning.md`, "Cloth parts").
- **Drop baked shapes again on the new body.** A free tail near the leg hangs by its pin and gravity;
  the leg capsules sat 4–17 mm inside the stocking, and no tail vertex came within 4 mm of one. A
  body that tapers more below the pin hangs the tails further off the leg (Body Type 2: 25.7 mm
  median off the stocking, against 16.8). The drop keeps edge lengths within 0.2%, so the UVs need no
  re-spacing.
- **Check the drop reproduces.** Rerunning it on the source body's pre-drop file gave the released
  numbers exactly, and 300 frames settled the same as 150.

## 8. Export and build

- Export with `--body=<BODY>` from the new body's workbench. The bone count drops by any bones the
  body lacks (82 → 80 on Body Type 2).
- **Check no UV moved, per triangle.** The exporter orders vertices differently for each body, so
  compare each triangle's three UV corners as a set, not arrays index by index. Expect only n-gons
  split along the other diagonal, with the same corners and area (6 triangles per mesh on Derethee).
- **Leave the source body's files alone.** A re-export of an unchanged mesh differs only in tangents
  (1e-4, solver noise). Keep the committed GLB, so the release stays what was tested.
- Add the body to `bodies` in each `outfit.json`, and its collider set to `art/cloth_collider.json`.
  Bodies that read one texture file share one DDS and one TextureBank entry, so the second body costs
  only its GR2s (Derethee: 110 MB before the builder fix, 59.2 MB after).
- Raise the version before any sync or deploy (SKILL.md, stage 8).

## 9. In game

Test each body with the characters named in the plan, plus one source-body character, to show
nothing changed for her. Ask about running as well as walking: the back of the knee is where a
second body shows what the gait poses miss.
