# Trousers and wide legs

**Openings are flat cuts.** A waist and each leg opening are a tube cut by one plane (three numbers each),
read by the point's own place in space, never as front and back outlines joined at the side seam: that join is
where every kink came from on the Mosh Pit cut-offs (`modelling.md`, "First: what object is it?"). A belt is
made flat as a strap and worn; pocket bags are pouches hung inside from the pocket opening, and a rip over one is
a real opening onto it.

For garments with two legs that stand off the skin: jeans, cargo and wide trousers, loose overalls. Tights,
leggings and shorts that lie on the skin follow `close-fitting.md` instead. This guide goes stage by stage and
adds to the stage guides (`modelling.md`, `skinning.md`, `uv-layout.md`, `texturing.md`).

The worked example is the Y2K cargo jeans (2026-11-24 and 25): `tools/create_y2k_jeans.py`, `create_y2k_trims.py`,
`drop_y2k_jeans.py`, `skin_y2k_jeans.py`, `uv_y2k_jeans.py`, `texture_y2k_jeans.py` and `slim_y2k_jeans.py`. "§" means
a section of `projects/y2k/review/stage1-plan.md`. In game the user called 1.0.0.2 "absolutely perfect", and the
slimmer 1.0.0.13 "yes that looks perfect, the jean revision too". Numbers are HUM_F's; on another body measure
them again. Heights are z in metres from the ground, x from the middle.

Contents: 1. Before planning: a block-out · 2. Slot and masks · 3. Hips, seat and crotch · 4. Legs and girth ·
5. Stacked hems · 6. Pockets, fly and gathers · 7. Weights · 8. UVs and textures · 9. Check and show

## 1. Before planning: a block-out in the game's loops

**Skin a crude block-out and pose it in the game's idle, walk, run and sprint before any plan.** A wide leg's
limits come from motion that a T-pose sheet can't show (`tools/create_y2k_jeans_test.py`: boxes scaled from the
sheet, weighted by height along the leg; §5, §11). What it found on HUM_F [measured]:

- **The hands set the outer thigh.** In idle and walk they hang at z 0.83–0.86, against the thigh. An outer line
  at x 0.222 put them up to 27 mm (idle) and 30 mm (walk) inside the cloth, in 23 and 8 of 48 hand-frames. Slim
  only that band, not the whole leg: z 0.75–0.92 in to x 0.200 left 3 of 48 (4 mm) and 5 of 48 (20 mm). Keep
  pockets flat at hand height. The finished jeans' hands sink 1.6 mm in idle and 7.1 mm at most in 3 walk
  frames.
- **The inseam sets the overlap when the legs pass:** 21 mm in the walk and 37 mm in the run on the block-out,
  and slimming the outside didn't change it. Keep about 10 mm a side off the midline at rest [mine]; the jeans
  have 13.5–15. The idle stands wider than the bind pose (knees 224–235 mm apart against 198), and the walk's
  ankles come to 81 mm.
- **Any boot fits under a wide leg.** Nine vanilla and own boots and shoes stay within x 19–178 and y −154 to 26
  mm from z 0.13 up, and x 37–159, y back to −125 below. Toe boxes reach y 180 at the ground and 159 at z
  0.05–0.09, so the hem's front edge has to rise over the instep.

**Scale the drawn garment by the body under it** before reading it as baggy: the sheet's own hips were 1.13–1.19 times
HUM_F's, so what looked like a loose seat was a close one (`reference-matching.md` §3).

## 2. Slot and masks

- **Trousers with their shoes can take the shoes slot.** Vanilla does it (`HUM_F_ARM_Druid_A_1_Pants_Footwear`),
  and the builder needs no change; proven in game (Y2K 1.0.0.1, 1.0.0.2). Worn there, they leave the body slot
  for a top. The other way round doesn't work: none of vanilla's 20 hide codes covers footwear, so a body item
  can't hide the shoes slot.
- **Cover the top of the `Thighs` region with the waistband.** It ends at z 1.089 in front, 1.135 at the sides
  and 1.129 behind. A low-rise band drawn on that edge is raised 10–15 mm above it [mine], and then `Thighs` can
  be masked.
- **Don't mask `shins` under an open hem.** The foot region ends at z 0.095–0.099, so a lifted hem would show a
  hollow ankle.
- The jeans ship `Thighs`, `knees`, `feet`, `Underwear_Panties`, `Underwear_Panties_Tail`, `Private_Parts` and
  `ModestyLeaf`.

## 3. Hips, seat and crotch

The user looks here first: "don't make that area super baggy".

- **Build the hip from the body's hull, not from width and depth keys.** Take the hull's radius by angle, add
  the ease (7 mm in front and at the sides, 9 at the seat [mine]), let it fall nearly plumb under each bulge,
  and smooth the whole (z, angle) grid. Sections set by half width, front and back left a ridge across the hip
  where the body's hull changes shape while its extents hardly do. The hull grid lies 4.7–39 mm off the skin,
  median 6.8, and gives the seat for free (`hip_grid`).
- Cut the centre valleys (the seat's cleft, the crotch's front) in after the smoothing. Left in, they are
  smoothed away.
- Cast the hull's rays at the faces joined to the trunk only: the hands hang in the same z range (`TRUNK_F`).
- **A U-shaped crotch seam on x = 0, front to back, makes a real crotch.** A flat box end is what reads as
  baggy. The jeans' seam is lowest at z 0.858 [mine]; HUM_F's crotch is at 0.953, the sheet's at 0.827, and the
  block-out's flat box at 0.815 read "super baggy" (`CROTCH`).

**Shorts in stiff cloth** (denim cut-offs). The worked example is the Mosh Pit shorts' shell,
`tools/create_mosh_pit_cutoffs.py`: a pelvis tube and two leg rings relaxed as a membrane along fixed rays
(`modelling.md`, "Shells relaxed along fixed rays"), with the waist and leg openings as flat cuts. The user approved
the shell on 2026-11-29 and the outfit passed in game as 1.0.0.7. The rules below were worked out on the first
build's variants of the same script, in Blender; the rates and offsets are [mine] unless marked.
- **Stiff cloth falls below a bulge.** A membrane held 5–9 mm off the skin follows it in under the seat and hugs the
  thigh: "they look like a bikini ... jeans aren't that type of material" (the user). `ml.fall_floor` (with
  `ml.column_pairs`) gives each vertex a least radius along its own level ray: the cloth may draw in no faster than
  a rate per metre of drop below whatever is above it in its column. Run it every third relaxation step and after
  each fairing round. Rates tried: front 0.25, sides 0.20, back 0.15, inner thigh free; the Y2K jeans' grid used
  0.10 / 0 / 0.075 for a leg that hangs to the shoe. The saved shell lets the back draw in freely, so its hem tucks
  under the seat (`FALL`, `--fit=sugewa`).
- **A seam held fixed through the relaxation needs the same fall,** or a groove forms beside it: the crotch seam
  stayed 7 mm off the mons while the cloth beside it stood out, and a raised fly then crossed the shell. Bring each
  seam point out to the hull of the body's profile within the seam's slab (`midline_fall`). Move it level, at its
  own height, and only on the seam's steep runs: moved along the seam's own rays it sagged below the hem, and under
  the crotch, where the seam runs nearly level, the slab took the inner thighs for the front and moved it 56 mm.
- **A wide slab at the back seam makes the seat one flat panel.** The seam's slab of rays bridges the cleft between
  the cheeks; at 35 mm the shell crossed a 32–41 mm deep cleft with a dip of 4–6 mm, and the user saw no curve per
  cheek. At 15 mm it dips 9–11 mm, at 8 mm 13–15 [measured]; the saved shell uses 12 (`--seam-slab-back`). Use one
  slab width in every function that profiles the seam, and widen it again at the seam's top, or the seam dents the
  cloth where it meets the bridged centre column.
- **Fair the shell after the relax.** Held at its target off the nearest skin face, the shell copies the body's
  facets vertex by vertex, and stiff cloth shows them. Taubin rounds (0.5, −0.53) over the free vertices, edges and
  seam pinned, a vertex that sinks more than 1 mm under its target brought back: 20 rounds took ripple p95 from
  0.78 to 0.44 mm and normal noise p95 from 4.8° to 2.6°, and the fit barely moved (median 6.3 to 6.6 mm)
  [measured]; 60 rounds added little (`FAIR_ROUNDS`). Read the result with reflection stripes (`modelling.md`,
  "Review and gate"). Lumps on an earlier outfit's shorts were more likely its NM's folds than its mesh, whose rest
  shape was no lumpier [mine, not checked in game]: keep broad folds out of close denim's NM.
- **A hip ring can rise at the sides.** A leg opening that rises above a level hip ring would cut above it:
  z = 1.00 + 0.04 sin²(angle) keeps the ring at the crotch seam's ends and clears a high outer hem (`z_ring`). Keep
  the hem 10 mm under each column's top where it nears the crotch seam, spread over neighbouring columns
  (`soften_clamp`), so the leg keeps rows there.
- **Take a mod's cut as numbers, measured on the same body** (`reference-matching.md` §8, step 2). The saved
  shell's offsets are Sugewa's ease, not its mesh.
- Dead ends: a closing fit body (a 20 mm ball rolled over the skin) for close shorts filled the gap between the
  thighs and broke the mirror; plain offsets by zone did the job. A search for a height on the skin that starts
  above the crotch can run through the pelvis and lock onto the other hip: start it under the crotch.

## 4. Legs and girth

**Print the girth of one leg every 100 mm, beside the body's, at the model stage.** "Inflated" was a number: the
leg grew on its way down and closed at the hem. A leg that keeps one width down to the stack reads as wide; one
that grows reads as a balloon.

| z | 0.80 | 0.70 | 0.60 | 0.50 | 0.40 | 0.30 | 0.20 | 0.10 |
|---|---|---|---|---|---|---|---|---|
| "they sort of look inflated" (mm) | 694 | 739 | 784 | 817 | 826 | 815 | 754 | 613 |
| as shipped (mm) | 694 | 674 | 648 | 639 | 644 | 640 | 636 | 613 |

**A finished garment can be slimmed by a warp, with nothing after the mesh redone** (`tools/slim_y2k_jeans.py`,
§38–39). Every point moves toward the leg by a distance that depends only on its height, less where it is
already near the leg or the shoe. Heights and the order outward stay, so layers can't pass each other, and UVs,
weights and textures stay.
- Solve the distance from a target girth every 20 mm, smooth it (30 mm) and draw it as a curve on a 1 mm grid.
  Straight segments of 20 mm show in the outline.
- Fade it out where the cloth meets something else: the jeans' dies out from z 0.825 to 0.885 and from 0.165 to
  0.095. Without the lower fade the hem met the laces as the toes lift.
- Show two or three mock-ups of the warped mesh and let the user pick. Then rerun the pose gate, export, build
  and look at the weave and the old AO close up (22% narrower on the calf, and neither showed). Backup to built
  pak took about ten minutes.

**Trousers that hang, from a slim game pair.** Larian's slim trousers follow the knee's hollows and the calf like
leggings. Round each leg's own straight axis, in 48 angle bins, take the upper envelope of radius over height from the
hem to mid-thigh, add ease (4 mm at the knee, 7 at the hem [mine]), move vertices only outward and fade back to the
original over the top of the thigh. The leg reads as a tapering column. At full push the bridged cloth behind the knee
folded into itself when the knee bent and the inner calves met in the run (76 to 183 crossings). Keep 80% of the push
off behind the knee and 50% off the inner side [mine]: totals came back near the game pair's own (1,387 against
1,215). The whole-pelvis hull above the fork can go only 5 mm before the crotch folds
(`layerlib.column_envelopes` and `layerlib.column_radius`; worked example `tools/create_harlequin_m_trousers.py`).

**Tucked into boots.** A shaft standing 6 mm over the eased column read as a bucket on a narrow ankle. Below the boot
top, draw the leg in to 4 mm off the shin and blend back to the column over 10 cm above it; the shaft then stands
6-13 mm off it. The weights for the tucked part are in §7.

## 5. Stacked hems: a cloth drop

A long leg tube with its top pinned and its last row pinned too folds into stacked rolls on the shoe by itself
(`tools/drop_y2k_jeans.py`, result frozen in `projects/y2k-jeans/art/source/leg-drop.npz`; §12.2).

- Cut the leg 13–18 cm too long, start it raised (0.22 m), lower its top over 100 frames, and settle.
- **Pin the hem where the sheet draws it,** led there by a shape key. A free hem slides off the sole.
- **Fold size is bending against weight.** Angular bending 22 with mass 0.3 and gravity 4 gave 3–5 cm rolls;
  bending 2 crumpled at 2 cm, and 80 or more shook. Print the movement between frames: under 8 mm is settled
  [mine, tuned by eye against the sheet].
- **The collider must be solid.** A shoe remeshed as a shell let the hem inside it. A height field with the
  collar closed (a max then a min filter) is solid and quick. A wall at the middle plane keeps the rolls off the
  other leg; its thickness adds 3 mm, so keep the pinned leg outside it.
- Stiffen the turned hem (bending on its last 34 mm, 8 times).
- A run takes 40–90 s: try four settings at once, choose by eye against the sheet, and freeze the positions as
  data. A small change of the shape gives other folds, so rerun it only when the shell changes.
- **Refine the result by subdivision, not by simulating it again.** Settled again at half the cell size, the
  cloth crumpled at a finer scale and lost the approved shape. 4-point subdivision both ways passes through the
  drop's own points; six Taubin passes (0.5 / −0.53), fading in from the plain leg, take off the corners
  (`finer()` in `create_y2k_jeans.py`).
- Check crossings on the mirrored mesh.

## 6. Pockets, fly and gathers

Method for sewn-on panels, pocket mouths and raised edges: `modelling.md`, "Panels cut from the shell". For trousers:
- **Drawn folds must be wider than the grid that carries them.** Gathers 2.8–3.6 mm wide (Gaussian width) on a
  4.5 mm grid came out as saw-teeth on the outline. At 4.6–5.6 mm on a 2.7–3.4 mm grid they read as cloth.
- Equal, long, parallel gathers read as knitted ribbing. Short ones of uneven length, leaning outward at the
  corners, read as a gathered pocket.
- A step in the layer below (a pleat's edge) prints through a flap as a dent. Stop it before it goes under, and
  take the highest point over a few mm.
- Keep one-sided parts (fly, tab, a patch) on their own: they matter again in the UVs, the AO (`texturing.md`
  §1) and the review (§9).

## 7. Weights

A wide leg isn't on the skin, so a nearest-skin copy splits its rings between bones. Give each leg **one
function of place** (`tools/skin_y2k_jeans.py`, §15):

- **Thigh:** the body's mean weights per 10 mm of height, one leg at a time, smoothed along it (Gaussian 40 mm).
  Each ring bends as one and picks up the body's own twist bones. Over the hip (z 0.92–1.03) blend to the
  nearest-skin copy.
- **Knee:** the shin's share by the side-view angle round the joint, from the thigh's axis: 15–165° behind and
  50–130° in front, eased to a half at the axis [mine, tuned on the poses]. A leg 270 mm deep folds over itself
  behind the knee on the body's own blend, which is 80 mm tall. This bends cleanly to the sprint's 120°. Cargo
  pockets take the same function at their own place.
- **Hem and shoe** share one ankle fan, so they move together (the footwear rule, `skinning.md`, "Closed footwear").
- **Hip crease: a ramp must be wider than the bend.** Cloth turns inside out where a weight goes from 0 to 1
  over fewer degrees round a joint than the joint bends. In front of the hip the body's own share goes from 0.2
  to 0.8 in 30°, and the run bends 50–70°: use a straight ramp over 85° (30–115°) where the cloth stands off the
  body.
- **Noise counts too.** ±0.05 of share 85 mm from the joint is 4 mm of travel, more than the 2 mm between rows.
  Averaging on the mesh (16 passes) kept the body's facets, because dense rows get less smoothing; a 12 mm
  Gaussian in space removed them. Folds at the pocket mouths in the run: 117 pairs, then 1.
- Trims follow the shell, fitted as it bends; the button and rivets take the weights right under each vertex
  (`skinning.md`, "Give one weight function").

**Inside a boot the legs move with the boot.** Give the tucked part the boot's weights, blended back above its top:
on their own the hem followed the shin and the heel counter the foot, and the hem came 5.8 mm through the shaft's back
in the run. Read the boot's weights from 10 nearest points (`skinlib.PointWeights.at(p, 10)`), not 4: with 4, the hem's turned facing and the wall read
different weights where the game's change fast, and crossed each other (+94 in the elf run).

**A belt, its buckle, keeper and loops, and the waistband under them move as one** (`skinning.md`, "Stacked layers
at one place").

**A shirt tucked into trousers** is held inside their facing at its own height and up to 2 cm above (the wall slopes
in toward the top); probes lower down let it out through the rim (313 crossings to 0). Read the trousers' top per bin
as the highest of three neighbouring bins, not their mean (1.4 cm low). Cap the blended weights at four bones
(`skinning.md`, same section).

## 8. UVs and textures

- **A leg panel's length sets the map's scale.** It is 1.24 m long and can't turn or be cut without a seam the
  reference lacks, so it fills a 4096 map's height at about 3,280 texels/m whatever else is packed. The rest is
  free up to the width: raise the shoes' and small parts' densities until the scale starts to drop. Cut off the
  strip under the waistband (hidden, low density), which also shortens the panel (§16).
- **Leave one-sided parts and the other leg out of a shared AO bake** (`texturing.md` §1): a black rectangle
  beside the fly, and the other leg's shadow left on the inner thigh when the legs part.
- Denim, seams and wash: `texturing.md` §2, "Denim that reads as worn".

## 9. Check and show

- 95 poses: rest, the check's eight, foot, leg and spine poses, and idle, walk, run and sprint every 0.1 s
  (`tools/check_y2k_jeans_poses.py`). Hands against cloth, leg against leg, cloth against itself, pieces against
  each other.
- Test inside and outside by ray parity, not by the nearest normal: near an open waistband a nearest-normal test
  read hands 55 mm inside (`skinning.md`, "Test in poses").
- **Residue that is cloth on cloth** (the body's own skin does the same there): behind the knee, the hip crease,
  thigh on calf up to 12 mm past 110° of knee. Name it and leave it.
- Show the seat, the crotch from below and the girth table beside the sheet, and the legs passing in the walk and run.
- **Pick the garment to measure against by fit, not by kind.** Shorts the user called "rather skin tight" measure
  against a skin-tight garment that passed (`close-fitting.md`), not against looser shorts of the same cut: the
  user said the looser pair "don't make for a good reference".
- Compare asymmetric pieces with the render mirrored, and judge relief in a lit clay (`reference-matching.md` §6).
