# Garment review: Harlequin Riding Boots (Body Type 2)

**Merged 2026-12-10 (build 1.0.0.33):** this was `projects/harlequin-riding-boots/review/audit.md`, the review of a separate item. The item is now the Harlequin Boots's Body Type 2 version: its mesh is `projects/harlequin-boots/art/mesh/HUM_M.glb`, its maps `art/textures/HUM_M_*.png`, and this file reviews that mesh (`outfit.py audit harlequin-boots --body HUM_M`). Paths below that name `projects/harlequin-riding-boots/` now mean `projects/harlequin-boots/`; its export checks are `review/export-check*-HUM_M.json` and its LOD report `review/lods-HUM_M.json`.

The questions and rules: docs/garment-review.md.

Build 1.0.0.1, 2026-12-08: the first look in game, without the greatcoat (the user: "Can we hold off on that so I
can see what you have now in a somewhat completed form?", then "Go ahead"). Placeholder maps
(`tools/texture_harlequin_m.py`: one tone a material, a flat normal map, the trousers' diamonds in the dye mask only);
the painted textures come later. The only change since the stage 3 review below is the UVs, laid out anew
(`tools/uv_harlequin_m.py`), nothing mirrored. Export: crossings at rest 0, every garment check passed
(`tools/export_harlequin_m.py`); distance versions `review/lods.json`.

Stage 3, shell, sole and heel, ankle strap, buckle: Workbench `reference/game/workbench/harlequin-m.blend`, built by `tools/create_harlequin_m_boots.py` (2026-12-08), after
`tools/create_harlequin_m_trousers.py` (r9: the legs tucked into the boots). It moves into
`projects/harlequin-riding-boots/review/audit.md` when that project is created. Renders:
`projects/harlequin/review/bt2/boots-r10/review` (clay, alone, pieces, close-ups, cut-aways) and `boots-r10/poses` (his
left boot in the run, sprint, walk and idle). Measurements: `stage3-boots.json`, `boots-r10/construction-check.json`,
`boots-r10/audit-poses-{HUM_M,ELF_M}.json` (the trousers' own, after the tuck: `boots-r4/trousers-poses/`); Larian's
Leather_C as it ships through the same poses: `baseline-leather-c/`.

## Design

- **Which part of the costume:** the camp shoes item "Harlequin Riding Boots", the bottom half of the costume with
  what goes into it: the suit's trouser legs are tucked into the shafts.
- **Could it exist:** a leather ankle riding boot: a one-piece upper (vamp and quarters, seams and toe cap painted),
  a turned top edge, a leather sole with a 3 mm welt and a 35 mm stacked block heel [pack], a 25 mm strap stitched to
  the inner side and buckled on the outer side on a short tab, a keeper on the tab. Every piece has a job: the upper
  holds the foot and the trouser leg, the sole and heel carry it, the strap closes the shaft round the ankle (over the
  inner zip, painted), the tab carries the buckle, the keeper holds the tip.
- **Started from** Larian's `HUM_M_ARM_Footwear_Leather_C` (the user's "Proceed", 2026-12-08). Kept: its foot below
  7.5 cm, with its weights. Its upper above that folds over itself at the instep where its own strap sat (section,
  13-14.5 cm) and its shaft front lay behind the trouser leg, so above 7.5 cm the shaft is new: a ring grid round the
  leg's axis (18 rings of 40 points), on or outside Larian's outer surface, 6 mm [pack] over the trousers and 5 mm
  [mine] over the body, smoothed (4 passes). Larian's foot is smoothed too (Taubin, 12 passes): its vamp overlay stood
  1-2 mm proud from the instep to a lip over the toe. Its instep strap, buckle and stray parts are dropped.
- **Reads as:** an ankle riding boot (clay three-quarter view). Toe shape: Larian's round toe, not reshaped to the
  almond I proposed at intake; the toe-cap seam is painted.
- **Ends:** the shaft top at 22 cm [pack], level. The strap's inner end is stitched to the shaft 20 mm forward of the
  zip line (zip line at the inner side, phi -90 deg); its tip runs through the buckle and the keeper and ends 24 mm
  past the buckle's back bar, pointing back, on the tab.
- **Putting it on:** unbuckle the strap, unzip the inner zip (painted), pull the boot on over the tucked trouser leg,
  zip, buckle.
- **Moving:** nothing only rests: the strap is stitched at one end and buckled; the tab and keeper are stitched. Pose
  check on the human's and the elf's idle, walk, run and sprint; results under Fit.
- **Changed in the trousers for this stage (r9):** below the boot top the legs taper in to 4 mm [mine] off the shin,
  blended back to the column (the user's B) by 32 cm, as in the source, where the legs taper into the shafts. Without
  it the shaft had to stand over the eased column and read as a bucket on a narrow ankle (r3). Inside the boot the legs
  take the boot's weights (the pieces file: the trousers are held by the shaft), blended back over 6 cm above it.

## Fit

- **Rigid (leather and sole), the shaft standing off what it holds.** Shaft over the trousers (r9): smallest 3.4 mm,
  p10 5.2 mm (target 3.5 [mine], after the user's "whatever looks natural"); more at the front over the instep, which is
  Larian's own room for the ankle's flex.
- **Heel:** the body's foot stays flat on the floor in game, so the 35 mm heel comes out of the heel cup: the shell's
  bottom edge is lifted onto the sole's top, faded out over 9 cm (the feet are masked, region 150).
- **Own smooth shape:** the shaft is a smooth ring grid (the r2 grid at Larian's uneven points showed vertical creases;
  since r3 the rings are at even angles, zipped to Larian's cut edge).
- **Joints:** the ankle. In the run and sprint the upper creases over the instep and at the outer ankle (posed renders);
  the texture adds the creases there at the texture stage.
- **Pose check, r10** (`boots-r10/audit-poses-*.json`; rest crossings all zero, trousers included; poses, 33 per rig):
  - Shell's own: none (r4 before the weights were smoothed: 36 human, 71 elf, at the instep). Larian's Leather_C in the
    same poses: 5,726 (human) and 6,435 (elf) of its own, 3,105 against the body, up to 5.9 mm.
  - Shell x trousers: none (before the trousers took the boot's weights inside it: up to 5.8 mm at the back of the hem
    in the run).
  - Shell x sole: r10 6 (human), 0.1 mm; none (elf). (r4: 54, worst 0.9 mm, and 14, before the sole took the bottom
    edge's weights point by point.)
  - Shell x strap (r10): none (human); 6 (elf, run), 0 mm. Strap x buckle: none. Accepted.
  - The trousers' own after the tuck: human 910 (r7 1,416), elf 1,050 (r7 1,042); trousers x body, belt, waistband and
    buckle unchanged from r7.

## Construction

| Piece | Hangs or tight | Held by | Over / under at each overlap, and what holds the two there | Thickness | Edge finish | Ends at |
| --- | --- | --- | --- | --- | --- | --- |
| Shell (upper) | rigid, stands off the leg | the foot inside it; the strap round the ankle; the zip (painted) | over the trouser legs (6 mm, held by the shaft's tension); on the sole (bottom edge 0.4 mm over its top, glued/stitched: the welt seam) | single leather wall as Larian's (11% back layer: the turned top); its inside is only seen at the top edge, which is turned | top: turned in 2.5 mm and down 15 mm (a facing); bottom: on the sole | top at 22 cm, level |
| Sole and heel | rigid | glued to the upper | under the shell | closed solid, 10 mm forefoot, 35 mm at the heel, breast 25 mm (the construction check's back-layer probe reads 0% on a solid this thick) | rounded edge (1.5 mm) | the whole outline plus a welt: 0.6 mm round the heel block (flush with the counter), 3 mm from 25 mm in front of it; toe sprung 4 mm |
| Strap | tight round the shaft | stitched to the inner side (its end flat on the shaft, stitches painted); buckled | over the shaft (1.0 mm); under the frame's front bar, up through the frame, over the back bar (0.4 mm) and the tab (0.5 mm), through the keeper | 3 mm slab, skived to 1 mm over its stitched end's last 15 mm | closed | the stitched end 8 mm forward of the zip line; the tip 20 mm past the back bar |
| Tab (chape) | stitched flat | stitched to the outer side, behind the buckle; folded round the buckle's back bar (r7) | over the shaft; under the back bar, the strap and the keeper | 2.5 mm slab | closed | 24 mm past the back bar; its fold round the back bar, under the strap |
| Keeper | wraps strap and tab | a closed loop round them (r6), held where it is by the strap's tip | round the strap's tip (0.3 mm over) and under the tab (0.25 mm), its underside in the gap between tab and shaft | 1.6 mm loop (0.55 mm under the tab) | closed, rounded corners | a loop: no ends |
| Buckle frame | rigid metal (moves with the shaft under it: bends under 1 mm over 30 mm) | the tab (folded round the back bar), the prong | over the strap at the front bar (0.4 mm); under it at the back bar (0.4 mm) | 2.5 mm deep, 7 mm bars [pack: 28 inside, 42 outside], chamfered | cast, corners 9 mm | closed frame |
| Prong | rigid | hinged on the back bar (the tab's) | up through the strap's hole (painted; the hinge end hidden under the strap), pointing forward, its tip on the front bar | 2.6 mm round, straight | pointed tip; flat where it leaves the hole | its tip on the front bar |

**Construction check** (`boots-r10/construction-check.json`): fail 0, warn 3. Shell thickness: 10% back layer, the turned top's
facing, the rest a single leather wall as Larian's (at r6 10.5% passed the probe's line). Strap "cord end reaches
nothing" at his right boot's keeper and tip (r7; at r8 the check finds none): the strap object holds strap, tab and keeper, and the tip lies 0.5 mm on
the tab and through the keeper (pieces views); the strap's ends are the stitched end and the tip, both held. The other
two as at r4: Shell open edges (2,170 mm in 4 loops): the turned top's
inner edge at 20.5 cm (333 mm a boot), hidden inside the shaft against the trouser leg; and the bottom edge (752 mm a
boot) lies on the sole (the welt seam: the shell is on top). Sole "paper-thin": a closed solid 10-35 mm thick, too thick for the back-layer
probe.

## Opening

The boot opens at the inner zip (painted, from the top edge to the ankle) and the strap's buckle (prong out of the
hole, tip out of the keeper and buckle). With both open the foot goes down the shaft.

## Independent review

**Pass 1 (r4), garment-reviewer, 2026-12-08** (renders `boots-r4/`, the source; no table or opinion). Found, and what
was done (r5-r6):

1. Dents over both ankle bones and above the heel, in the unposed views: Larian's foot kept the body's hollows. Fixed:
   the counter and ankle are pushed out onto a smooth field on or above the surface (fit_above on a grid round the
   shaft axis, sides and back), before the new shaft and again after it (the instep left to flex); 5-17 mm at most.
   Left: lumps of 1-2 mm on the inner side at the join with Larian's foot (7.5 cm), measured on vertical profiles.
2. A line of background between the upper and the sole over the forefoot in the sprint and the elf's run. The sole
   took its weights from the 3 nearest bottom-edge points; the long edges' middles parted from it. Fixed: each sole
   point takes the weights of the nearest point on the bottom edge (its two ends blended).
3. The heel block stood out round the back of the boot. Fixed: the welt is 0.6 mm round the heel, growing to 3 mm by
   25 mm in front of it.
4. No visible opening. Answered, not changed: the inner zip is painted at the texture stage (Opening, below); until
   then the clay shows none.
5. The strap's stitched end stood 3 mm proud, square. Fixed: skived to 35% over its last 15 mm; the stitch box is
   painted.
6. The keeper read as a folded sheet with flared wings. Fixed: a closed loop of strap leather round strap and tab,
   its underside in the gap between the tab and the shaft.
7. The prong bent up off the strap. Fixed: a straight rod in space (laid on the band, it bowed with the shaft), its
   tip on the front bar. The tab lifting off the shaft in the sprint is the shaft's weights; residue under Fit.

Not changed, with the reason: the strap level at mid-shaft (the source's slant is below what its pixels show; [mine]);
the shaft 1 cm off the trousers at the front (Larian's room for the ankle's flex); the toe longer than the source's
(Larian's last; to be painted with its cap); the "inner" close-up showed his right boot: the render now cuts it away
(`close-boot-alone-his-left-inner`).

**Pass 2 (r6), garment-reviewer, 2026-12-08** (renders `boots-r6/`). Found, and what was done (r7):

1. The counter and inner quarter still lumpy over the heel tendon and ankle bones. Measured: Larian's foot had 1-3
   points per 45 deg x 1 cm there and the back flared out ~10 mm at the bottom (profiles round the shaft axis).
   Splitting its edges crumpled it (tried, dropped). Fixed: the join with Larian's foot is a plane tilted from 7.5 cm
   at the instep down to 2 cm at the heel, so the whole counter is the new ring grid (smooth, on or outside Larian's
   surface, the trousers and the body).
2. The buckle did not fasten: the frame lay on an unbroken strap. Fixed: the tab (chape) folds round the back bar; the
   strap comes in under the front bar, rises through the frame, over the back bar and the tab, into the keeper; the
   prong shows from the strap's hole (painted) to its one tip on the front bar.
3. The heel stood out behind the counter: with item 1 the counter comes down to the heel's outline.
4. A facet in the welt at the toe tip: the sole's rings are 32 along its length; the toe's is cosine-spaced. Not
   changed in r7 (judged at pass 3).

Not changed: the strap above the ankle bones (the source's strap is lower and slanted; [mine], to be asked); the
almond toe; the plain shaft (its side seam is painted).

**Pass 3 (r7), garment-reviewer, 2026-12-08** (renders `boots-r7/`). Found, and what was done (r8):

1. The tab end and keeper stood off the back of the shaft like a fin in the sprint and walk. Fixed: the strap, tab,
   keeper and buckle take the shell's weights at the nearest point of its surface (barycentric), not from its 4
   nearest points; the tab is 24 mm past the back bar (was 32), the tip 20 (24), the keeper at 12 (12), clear of the
   shaft's back, which creases as the heel lifts.
2. The heel cup still lumpy just above the sole. Fixed: the join's plane comes down to 1.3 cm at the back (2 cm).
3. Lumps over the instep and inner ankle: gone with item 2 in the inner and back views (close-boot-alone-his-left-inner).

The buckle's threading was found sound ("threaded the way a real one is").

**Pass 4 (r8), garment-reviewer, 2026-12-08** (renders `boots-r8/`). Found, and where it stands:

1. The shaft stands off the leg like a stovepipe; the source's hugs it. The shaft is 6 mm [pack] over the tucked
   trousers (4.8 mm at least); a design question for the user (less ease, or as it is).
2. Lumps over the vamp and instep in the front views: Larian's foot in front of the join (7.5 cm at the instep),
   Taubin-smoothed. Open.
3. The strap's stitched end square and proud: skived to 1 mm over 15 mm since r5; the stitch box is painted. Its place
   (20 mm forward of the zip line, where the shaft turns to the instep) goes with the strap's height, a design
   question (the source's strap is higher on the shaft and the buckle further back, per this pass; pass 3 read it
   lower).
4. A small pucker where the counter meets the heel (close-heel-from-behind): much reduced from r4-r7. Open.
5. A facet on the welt at the toe tip; the sole's toe a small ledge past the toe from the side. Open.

Sound per this pass: the buckle's threading, keeper, sole and heel block, the rolled top edge, wall thickness, no
hanging tails. Shown to the user at r8 with items 1-5.

**The user on r8** (2026-12-08), on the shaft's ease and the strap's height: "go with whatever looks natural and makes
sense with the BG3 model. again, you don't have to match the source image exactly." r9, my picks:
- the shaft 3.5 mm over the tucked trousers [mine] (was 6 [pack]): smallest 3.4 mm, p10 5.2 mm; no shaft x trousers
  crossings in any pose;
- the strap kept at 15.5 cm, level: above the ankle bones and clear of the crease at the front of the ankle;
- the join comes down to 6 cm at the instep (7.5): less of Larian's vamp, its lumps gone from the front views;
- the heel cup's last rows smoothed 10 passes (6);
- the flat at the toe's welt follows Larian's toe edge (one 28 mm chord); 56 sole sections instead of 32 did not
  round it and cost 1,100 triangles: left, the toe cap is painted over it.

**Pass 5 (r9), garment-reviewer, 2026-12-08** (renders `boots-r9/`). Found, and what was done (r10):

1. A ledge just above the heel block and dents over the vamp: much smaller than at r4-r8; left for the in-game look
   (render light and Blender's normals show these more than the game: the standing rule, change a model only for what
   shows in game).
2. The strap's stitched end: its lower front corner stood off where the shaft turns to the instep. Fixed: the end is
   8 mm forward of the zip line [mine] (was 20 [pack]); it lies on the shaft (close-boot-alone-his-left-inner).
3. The keeper and tail crush and twist in the sprint and walk. Tried (r10 trial): moving them and the buckle's back
   half as one block made them sink up to 0.9 mm into the shaft in ~800 poses, the shaft bending under them; reverted.
   They follow the shell under them; left for the in-game look.

Sound per this pass: the boot reads as intended, every piece has a job, the shaft's wall and turned top, the welt,
the buckle's threading, room for the tucked trousers, nothing loose; the shaft and strap hold shape in all four poses.

r10 checks: rest crossings 0 (trousers included); poses: shell x sole 6 (human), 0.1 mm; shell x strap 6 (elf), 0 mm;
construction check fail 0, warn 4 (answered above: turned top, open edges, solid sole, the strap's tip in the keeper).

## Painted textures, 2026-12-09 (build 1.0.0.27)

**Status: maps written to `art/textures` and `material.json`; not exported, built or deployed. No mesh, UV or weight
change.** Script `tools/texture_harlequin_m_painted.py -- --item=boots`; renders `projects/harlequin/review/bt2/tex-r1/`
(`boots`, `boot_outer`, `boot_inner`, `boot_back`, `strap_buckle`); report `tex-r1/texture-boots.json`. Numbers [mine]
unless marked.

| Piece | Material | Dye | Roughness / metal | Painted details |
| --- | --- | --- | --- | --- |
| Shell | black leather | Leather_Secondary [0.025, 0.025, 0.027] (new) | 0.42 / 0 | inner zip from the top to 75 mm (Body Type 1's zip profile) with a gold pull 5 x 13 mm; outer side seam; toe cap seam 45 mm from the tip with a stitch row behind it; top edge stitched 6 mm in; welt stitch 3.5 mm above the sole; creases over the instep and the outer ankle |
| Sole and heel | brown leather | Leather_Tertiary [0.09, 0.045, 0.027] (new) | 0.62 | stacked heel, a lift every 5 mm |
| Strap | black leather | Leather_Secondary | 0.42 | two holes beyond the frame toward the keeper (12 and 24 mm), a stitched box at its fixed end; width measured round the shaft, 24.4 mm |
| Buckle | gold metal | Metal_Primary (Body Type 1 boots' value) | 0.28 / 1 | as modelled |

The zip and the side seam follow a straight axis fitted to the shaft (r1 followed the ring centres and zigzagged).
Texel density on the shell is about 2,700 a metre at 4096, the strap 2,170: enough for the holes and stitches.

**Garment review.** 1-3: unchanged; the textures show how it opens (the inner zip) and how the strap is made.
Fresh eyes (the same reviewer pass as the suit):
- **No stitching anywhere.** The rows were there at +35% on black and did not show; r2 lightens the thread (+110%).
- **The prong lies flat on the strap and stops short of the frame's far bar.** A mesh matter (the buckle piece); not
  changed here.
- Sound: the zip with teeth and pull under the strap, the outer seam, the stacked heel, the creases over the foot.

**For the user's eye in game:** the new Leather_Secondary and Leather_Tertiary channels and their defaults; whether
the stitch rows show at game distance; the prong.


**1.0.0.37:** the boots' GLB was written again by the suit's export (one script exports both); the boots' mesh did not change (4,604 vertices, 9,036 triangles, as before).


**1.0.0.43:** the boots' GLB was written again by the suit's export; the mesh did not change.


**1.0.0.46:** the boots' GLB was written again by the suit's export; the mesh did not change.


**1.0.0.47:** GLB written again by the suit's export; the mesh did not change.

<!-- audited-meshes
HUM_M.glb f7eb01e3e926c1ee817a29db5e7610b51152fc4549cdabd8969f713aed647b2c
-->
