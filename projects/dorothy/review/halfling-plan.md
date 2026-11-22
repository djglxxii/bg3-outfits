# Derethee for female halflings: stage 1 plan

2026-11-22. Nothing is modelled until you confirm this plan. The questions are in §7, each with
the default I'd use. The gnome plan (`gnome-plan.md`) is the worked example this one follows.

Labels on numbers:
- **[measured]**: read today from the local extracts (`reference/game/`) or the repo.
- **[agreed]**: your earlier decisions on Derethee.
- **[doc]**: from `docs/`, the skill or the gnome plan.
- **[mine]**: my proposal or estimate, until you confirm it.

## 1. Goal

All three Derethee items get a fourth fitted body, the halfling female (prefix `HFL_F`):
- the Derethee Corset Ensemble
- Derethee Lace-Up Boots
- Derethee's Red Boots

Body Types 1 and 2 and the gnome fit stay exactly as they are.

**What stays [agreed]:**
- The modules, item UUIDs, templates, localization handles, the bag and the Toolkit identity.
- Camp body and camp shoes, no AC.
- The design and the piece counts (six buttons, 13 studs a front, the bows).
- The materials, dyes, masks and textures.
- Ribbon tails: shoulder tails as cloth, thigh tails skinned.
- The release: Body Type 2, gnomes and halflings go out together ("My plan is to wait to release
  BT2, gnome, and then halfling together", 2026-11-21).

## 2. Who the halfling mesh reaches

Both camp race maps (`ARM_Camp_Body`, `ARM_Camp_Shoes`) give Halfling Female her own vanilla
visual, with no fallback entry [measured: RootTemplates.lsx]. Fitting `HFL_F` replaces that entry,
so only female halflings get it:

| Characters | How | Status |
| --- | --- | --- |
| Female lightfoot and strongheart halflings | `Halflings_Female_Lightfoot_Player` and `Halflings_Female_Stout_Player` descend from `BASE_Halflings_Female`, which names the Halfling Female equipment race (`8f00cf38-…`) [measured] | Expected |

The game has one halfling female equipment race, so both subraces wear the same fit [measured:
EquipmentRaces.lsx]. No companion is a female halfling, so the test needs a new player character.
Everyone else is unchanged.

## 3. Her body against Body Type 1 and the gnome

From the vanilla bodies and skeletons, measured the same way on all three [measured]:

| | Body Type 1 | Gnome | Halfling |
| --- | --- | --- | --- |
| Welded vertices, triangles | 8,044, 16,068 | 8,044, 16,068 | 8,075, 16,130 |
| Bones, hide codes | 82, 12 | 82, 12 | 82, 12 |
| UV positions shared with Body Type 1 | | 96% | 71% |
| Body mesh height | 1.573 m | 1.074 m | 1.064 m |
| Neck, hip, knee, ankle joint heights | 1.561, 1.015, 0.563, 0.073 | 1.039, 0.576, 0.307, 0.071 | the gnome's |
| Thigh, shin, upper arm (joint to joint) | 453, 492, 273 mm | 269, 238, 201 | the gnome's |
| Foot, heel to toe × width | 248 × 89 mm | 212 × 92 | 220 × 88 |
| Calf, 60% up the shin (width × depth) | 115 × 126 mm | 84 × 92 | 96 × 99 |
| Mid-thigh (width × depth) | 143 × 163 mm | 122 × 136 | 153 × 142 |
| One thigh at the stocking-bow height (0.39 up from the knee) | 129 × 148 mm | 109 × 126 | 137 × 133 |
| Gap between the thighs there | 62 mm | 62 | 48 |
| Hips, widest (width × depth) | 373 × 193 mm | 318 × 173 | 383 × 189 |
| Waist, narrowest (width × depth) | 208 × 169 mm | 222 × 166 | 242 × 188 |
| Bust point: height, out from the centre | 1.369 m, 65 mm | 0.867, 69 | 0.886, 87 |
| Torso depth at the bust point | 251 mm | 227 | 267 |
| Top of the `knees` hide region, below the knee joint | 21 mm | 24 | 7 |
| Top of the `feet` hide region | 0.099 m | 0.089 | 0.085 |

A few gnome rows differ from the gnome plan's §3 by a millimetre or two. The waist and bust rows
here are defined differently from that table's (narrowest section; the most forward point of the
chest), so compare only within this table.

What this means:
- **She has the gnome's skeleton.** Every joint is within 0.24 mm of the gnome's. So everything that
  was hard about the gnome's short legs carries over in the tools as options: the stretched body map,
  Larian's ×0.6 boot heights, the waistband and fly layout, one hardware scale per piece.
- **Her body is the gnome's height with more girth.** Her hips are wider than Body Type 1's, on half
  the leg. Her thighs are 25% wider than the gnome's and sit closer together, and her waist is 9%
  wider. Her bust stands further out (87 mm from the centre, against 65 and 69) and deeper.
- **Larian dresses her as a fuller gnome.** Her vanilla camp shirt and trousers have the gnome's and
  the human's triangle counts and all of their UVs [measured: `reference/game/vanilla/halfling-compare/`].
  Matched by UV, they sit a median 13 mm (trousers) and 23 mm (shirt) from the gnome's, at almost the
  same heights. They are wider and deeper: the trousers 13–17% wider over her hips and thighs, the shirt
  11% deeper over the bust. Our route is the same as theirs: one topology, one texture set, no new
  textures.
- **Her mesh is only partly the same base.** She has 31 more vertices than Body Type 1, and only 71% of
  her UV positions match. Her feet differ most: 742 of her foot vertices have UVs that neither Body
  Type 1 nor the gnome has. The boots use the foot rule's straight-line fit there, not the map.
- **Her `knees` hide region reaches almost to her knee joint** (7 mm below it, against 21 and 24).
  Behind the knee is where stocking clipping has shown before. More of her skin there is hidden, which
  should help.

## 4. The body map, and the route

**The map already passes the gnome's gate** (`tools/body_map.py HUM_F HFL_F --bone-scale`, written to
the local `reference/game/bodies/map_HUM_F_HFL_F.npz`, no tool changes) [measured]:

| | Halfling | Gnome, final [doc] | Body Type 2 [doc] |
| --- | --- | --- | --- |
| Vertices paired | 96.82% | 97.10% | 98% |
| Anchored | 93.49% | 93.01% | 92% |
| Triangles turned over | 6 | 24 | 1 |
| Faces within 1.3 mm of her surface | 99.79% (99% within 0.70 mm, max 1.66) | 99.76% | 99% |

The 6 turned triangles are of the gnome's kinds: two slivers at the front of the crotch, near the
midline (her y 0.53 m), two on the toes' underside and two on the fingertips. I'll check the crotch
seam in C1, as on the gnome.

**Two routes** (question 1):
- **(a) From Body Type 1, with the gnome's options.** Every stage reruns the gnome's tools and options
  with `--body=HFL_F` and this map. Every check compares her against Body Type 1, whose numbers passed
  in game.
- **(b) From the finished gnome fit**, through a gnome-to-halfling map (`map_GNO_F_HFL_F.npz`: 91.37%
  anchored, 2 turned, 99.88% within 1.3 mm [measured]). With the same skeleton, only her girth moves
  the clothes. But each stage would add her residue to the gnome's, and the corset is rebuilt from
  Body Type 1's rules either way.

Each piece then moves by the gnome's rules [doc: `gnome-plan.md` §4, §9–§11]:

| Piece | Rule |
| --- | --- |
| Shorts, vest, stockings, frill, belt | Carried through the map, one field smoothed in space, gaps put back |
| Waistband and fly | Laid out at the hardware's scale (`tools/layout_dorothy_fly.py`) |
| Corset | Rebuilt on her by its own rules (cup seams, busk, panels), mesh kept, trim at the map's shrink under it |
| Placket, cords, facings, laces | Ride their piece |
| Buttons, studs, garter clips, eyelets, bow knots | Rigid, shape kept, one scale per piece (option b) |
| Garters and ribbons through hardware | Width at the piece's scale; length follows her body |
| Both boots | The foot rule with Larian's ×0.6 heights, uppers pushed clear of her feet and stockings |

## 5. Stages and review points

Each stage ends with renders beside Body Type 1 (and the gnome where it helps) and the numbers, and
waits for your go-ahead. The workbench will be `reference/game/workbench/dorothy-hfl.blend`.

- **A. Body map.** The map is built (§4). Left to do: her cloth colliders, and her own walk, run and
  sprint (`HFL_F_Rig_DFLT_LOCO_*`, in Models.pak): how far she bends the knee and ankle against the
  gnome's 140° knee in the run.
- **B. Boots.** Both pairs by the foot rule with the gnome's options. Gate: soles flat, nothing inside
  her visible leg, the lacing's crossings no worse than the gnome's.
- **C. Clothes.** C1 the lower clothes (shorts, stockings, garters, frill, belt, fly); C2 the corset
  rebuilt and the vest.
- **D. Weights and poses**, from her own body, with the gnome's four rules and her own loops.
- **E. Cloth.** Arm colliders fitted to her, thigh tails dropped again, shoulder tails checked.
- **F. Export and build.** `HFL_F.glb` for each item, `HFL_F` added to `bodies`, her collider set,
  the version raised above the workspace's 1.1.0.8.
- **G. In game**, on a female halfling, then a quick look at a Body Type 1, a Body Type 2 and a gnome
  character to show nothing changed for them.
- **H. Text.** Tooltips, the Mod Manager description and the listing name halflings. A 247-character
  summary is ready in the listing's question 11.

## 6. Risks

- **The thighs.** They're the widest any fit here has had on half the leg, and closer together (48 mm
  apart, against 62). The shorts' leg panels may squeeze beside the crotch seam, as on Body Type 2
  (`keep_layer_clear.py --halves`). The stocking tops, garters and thigh bows sit there.
- **The bust.** It stands further out and deeper than on either earlier body, so the corset's cups
  need the form check from Body Type 2: they should follow the breast at their 5 mm, not bridge it.
  The vest goes over it.
- **The hips and waist.** These are wider than Body Type 1's on the gnome's height. On the gnome, the
  corset's hem already came down to the belt and the lace draped over it. On her it may sit differently.
- **Her mesh.** Where her UVs differ (feet, parts of the torso), the map is filled rather than
  anchored: 524 of Body Type 1's 8,044 vertices, 179 of them on the feet.
- **Her gait.** Not measured yet (stage A).

## 7. Questions

1. **Route.** (a) From Body Type 1 with the gnome's options, or (b) from the finished gnome fit (§4).
   Default: (a). Its map is better (93.5% anchored against 91.4%), every check compares against Body
   Type 1's tested numbers, and the corset is rebuilt from Body Type 1's rules either way.
2. **The gnome's design calls, kept for her.**
   - Hardware and ribbons scaled by how much her body shrinks around them, one scale per piece.
   - The boots at Larian's ×0.6 heights, pushed clear.
   - The corset's lace keeping its drop over the belt.
   - The neckline by the midline heights.

   Default: all four as on the gnome. The lace and the neckline depend on her shape, so I'll measure
   them again at C2 and show both ways if her numbers change the picture.
3. **Test character.** A new female lightfoot or strongheart halfling. Both wear the same body, so one is
   enough. Default: whichever you like.

**Answers (2026-11-22) [agreed]:** "Your defaults are good, go ahead with stage A".
1. (a): from Body Type 1, with the gnome's options and the `HUM_F` to `HFL_F` map.
2. The gnome's four design calls stand: one hardware scale per piece, boots at ×0.6 heights with the
   push, the lace over the belt, the neckline by the midline heights. The lace and the neckline get
   measured again at C2.
3. Any female lightfoot or strongheart halfling; ask at stage G.

## 8. Notes from preparing this plan

- Extracted locally: her body and Blender scene (`reference/game/bodies/HFL_F/`), the two maps, and her
  vanilla camp shirt and trousers (`reference/game/vanilla/halfling-compare/`).
- `tools/body_map.py` has no `--help`: run with it, it built the default Body Type 1 to Body Type 2 map
  and overwrote the local copy. The new copy gives the released numbers (98.07% paired, 91.93% anchored,
  1 turned) [measured], and the released Body Type 2 meshes don't depend on it.

## 9. Stage A results (2026-11-22)

You said "Your defaults are good, go ahead with stage A".

**The map** is the one in §4: `tools/body_map.py HUM_F HFL_F --bone-scale`, 93.49% anchored, 6 triangles
turned over, 99.79% of faces within 1.3 mm of her surface. The gate (§5 of the gnome plan: at least 90%
anchored, a handful turned, 99% within about 1.5 mm) passes. The turned triangles [measured]:
- Two slivers at the front of the crotch, 8–14 mm from the midline at her y 0.53 m. They collapse from
  28 and 36 mm² to 1.4 and 4.8 mm², like the gnome's six (25–51 to 1–6 mm²). I'll check the shorts'
  crotch seam in C1.
- Two on the toes' underside (2.0–2.5 mm² to 0.7–1.1), under the boots, which take the foot rule's
  straight-line fit rather than the map.
- Two on the fingertips (0.4 mm² each), which no Derethee piece reads.

**Her shape, rendered** (`review/halfling/stageA-bodies.png`): Body Type 1, the gnome and her at one scale,
front and left side, then the gnome and her close up over the torso and thighs. Her hips and thighs are
the widest of the three, and she has a soft crease across the belly at the navel (her y 0.78 m), where
the corset's hem and the shorts' waistband sit. The garments bridge it, but C1 and C2 will show how the
waistband and the corset's lower edge lie over it.

**Hide regions against her joints** [measured; §3]: the `knees` region ends 7 mm below her knee joint
(Body Type 1: 21 mm, gnome 24). The `feet` region's top is 0.085 m (0.099, 0.089).

**Her cloth colliders** (`HFL_F_NKD_Body_ClothCollider`, `a432994f-aa4d-a5b6-a027-ac66ab0900ff`, the one
her body's visual names) [measured: the Shared character banks]. 13 spheres, like the gnome's: no
`Spine1_M` and no arms. Radii in metres:

| Sphere | Body Type 1 | Gnome | Halfling |
| --- | --- | --- | --- |
| Ankle | 0.100 | 0.080 | 0.070 |
| Knee | 0.125 | 0.110 | 0.072 |
| Hip twist 2 (lower thigh) | 0.120 | 0.085 | 0.080 |
| Hip twist 1 (upper thigh) | 0.100 | 0.090 | 0.110 |
| Hip | 0.130 | 0.120 | 0.130 |
| Root | 0.140 | 0.120 | 0.150 |
| Spine 2 | 0.120 | 0.145 | 0.140 |
| Chest | 0.150 | 0.150 | 0.150 |

- **Her knee spheres are much smaller** (72 mm, against 110 and 125), so the thigh-to-knee capsule tapers
  steeply. Her upper thigh's is the largest of the three (110 mm). Stage E checks whether her vanilla leg
  capsules still swallow the thigh tails, which is why they ship skinned (1.0.0.11, the upside-down L).
- Her root sphere is the largest (0.15 m), at her full hips.

**Her loops** (`reference/game/anims/HFL_F_Rig_DFLT_*`, from Models.pak: walk, run, sprint, still and
neutral idle). Measured the same way on all three bodies, sampled every 1/30 s [measured]:

| Loop | Knee bend, most | Ankle flexed up, most | Ankle pointed down, most | Thigh swing off the pelvis axis, most |
| --- | --- | --- | --- | --- |
| Halfling walk | 90° | 27° | 24° | 44° |
| Gnome walk | 73° | 15° | 35° | 55° |
| Halfling run | 138° | 40° | 39° | 55° |
| Gnome run | 142° | 45° | 41° | 78° |
| Halfling sprint | 145° | 35° | 47° | 88° |
| Gnome sprint | 142° | 33° | 53° | 108° |
| Body Type 1 run | 101° | 22° | 39° | 49° |

Ankle angles are the shin-to-foot angle's change from the bind pose (bind knee: 10° on the gnome and her, 2° on Body Type 1). Some
of the gnome's and Body Type 1's ankle figures differ by 1–6° from the gnome plan's §9, which sampled
differently.

- **Her walk bends the knee and flexes the ankle further than the gnome's** (90° against 73°, 27° against
  15°). On the gnome, the lacing crowded and the red boot's collar touched her thigh when the knee and
  ankle bent most, so stage B checks her walk as closely as her run.
- **Her run and sprint are like the gnome's**, with less thigh swing.
- Her still idle stands with the knees at 26° and 14°.

**Extracted locally** (ignored): her five loops as GR2 and DAE in `reference/game/anims/`.

Next, after your go-ahead: **stage B, the boots**, both pairs by the foot rule with the gnome's options.

## 10. Stage B: the boots (2026-11-22)

You said "go ahead with stage B". Workbench `reference/game/workbench/dorothy-hfl.blend`. Backups:
`dorothy-hfl-20261122-122400-refit.blend` (the refit, before the weights) and
`dorothy-hfl-20261122-123834-stageB-copied-share.blend` (the boots weighted as on the gnome, before the
change below). The refit report is `review/halfling/stageB-refit.json`.

**Refit.** `tools/refit_to_body.py` with the gnome's options throughout (map `map_HUM_F_HFL_F`, `--foot-height=0.6`,
the push off her leg and stocking, `--rigid-scale=piece`, `--untangle=DOR_Shorts`). No tool changes. The
push moved the lace-up's upper up to 8.4 mm and the red boot's up to 8.2 mm. Nothing ends up inside her leg or
stocking [measured]. The rest renders (`review/halfling/stageB-boots-rest-phone.png`) show both pairs in the gnome's
×0.6 style.

**Weights** (`tools/skin_dorothy_boots.py`, `tools/skin_dorothy_red_boots.py`, `--body=HFL_F`), the gnome's
rules:
- Blends are Body Type 1's values read off her refitted uppers at the same vertices [derived]. They land within
  3 mm of the gnome's:
  - lace-up front 0.045–0.059 m, back 0.043, top back 0.078
  - red boot front 0.045–0.120 m
- The ball blend sits on her Toes head, its width ×0.889 with her foot's length [mine].
- Skin sources, lace smoothing and paired-part smoothing as on the gnome.
- The stockings re-skinned on her body (`skin_dorothy_outfit.py --only=DOR_Stockings`).

**One change from the gnome: her toe box carries less shin weight.** Above the front blend, the lace-up copies
the nearest visible skin, which at the front is her seam ring. Her ring carries more shin weight than the gnome's
[measured]:

| Knee share | Gnome | Halfling |
| --- | --- | --- |
| her own instep and forefoot (hidden) | ≤ 0.13 | ≤ 0.13 |
| visible ring at the front of the ankle | 0.52–0.58 | 0.70–0.73 |
| boot's toe box, as copied | 0.50–0.53 | 0.65–0.73 |

In her sprint (0.0 s, left ankle flexed 35°), the toe box followed the shin down into the sole: upper × sole 132
pairs, 2.9 mm. The gnome's boot in the same frame has none (skeletons are identical, so each body's loops play on
the other's boots).
- The fix scales the copied shin share ×0.73 below her seam ring (0.085 m), fading out by 0.110 m, where her front
  skin is all shin (0.99). 0.73 is the gnome's 0.53 over her 0.73 [derived], so her toe box now bends at the share
  that passed in game on the gnome. It is `LEG_SCALE` in the script, set for her only.
- **Dead end:** copying the hidden foot's own skin (the "directly beneath" rule) instead. Her foot creases sharply
  under the lacing, and the laces crumpled in that flex: lace self-crossings 822 pairs, lace misfit to the bent upper
  22 mm. Smoothing the upper's weights over 8–14 mm left 784–1096 and pushed the upper into the sole in the toe
  bends.
- Not fixed: the instep folds down over the toes at the deepest flexes. The gnome's boot does the same in her own
  run (0.65 s, 40°), and passed in game. Before and after: `review/halfling/stageB-boots-frames.png`.

**Results** (`review/halfling/stageB-boot-poses.json`, `stageB-red-boot-poses.json`; 18 synthetic poses and 37 frames
of her walk, run and sprint, one per 0.1 s) [measured]:

| | Lace-up, adopted | Lace-up, as copied | Lace-up, gnome (§9 there) | Red boot | Red boot, gnome |
| --- | --- | --- | --- | --- | --- |
| inside visible leg or stocking, synthetic | 0 | 0 | 0 | 0 | 0 |
| the same, her loops | 0 of 37 | 1 of 37 (2.9 mm) | 0 of 41 | 1 of 37 (9.5 mm) | 3 of 41 (8.9 mm) |
| crossings at rest | facings × eyelets 59, eyelets × laces 350 (≤ 0.7 mm), laces 5 | same | 107, 100, 55 | 0 | 0 |
| crossings, worst frame | eyelets × laces 713, laces 343, facings × eyelets 91, upper 36, upper × facings 29, upper × sole 2 (≤ 2.7 mm) | eyelets × laces 409, upper × facings 149, upper × sole 132, upper 92, facings × eyelets 73, laces 18 (≤ 2.9 mm) | 548, 236, 208, upper 33 (≤ 3.0 mm) | upper 52, upper × sole 8 | upper 68 |

- **The lace-up.** The adopted weights clear the upper's crossings and the one frame inside the stocking. The lacing
  crowds more in her sprint's 35° flex (laces 343, eyelets × laces 713), in the gnome's range (236, 548), which
  passed in game. The rest crossings are the ones `tools/clear_dorothy_lacing.py` cleared on the gnome at stage F.
  The check's one FAIL (231 self-crossing faces at rest) is those same crossings.
- **The red boot's collar** sinks into the back of her thigh in one frame (sprint 0.5 s, right knee 140°): 23 vertices,
  up to 9.5 mm, against her thigh 0.46 m up. Her own thigh crosses her calf in the same frame (71 face pairs, thigh
  0.34–0.47 m up), so the contact is in the animation itself, as on the gnome. I would leave it and look at it in game
  at stage G [mine].

Renders: `review/halfling/stageB-boots-rest-phone.png` (textured, Body Type 1 beside her) and
`review/halfling/stageB-boots-frames.png` (her loop frames, before and after the change, and the red boot's frame).

Next, after your go-ahead: **stage C1, the lower clothes** (shorts, stockings, garters, frill, belt, fly), already
refitted in the workbench, checked and fixed on her.

## 11. Stage C1: the lower clothes (2026-11-22)

You said "go ahead with stage C1". Candidate workbench `reference/game/workbench/dorothy-hfl-c1-test.blend`;
`dorothy-hfl.blend` stays at stage B until you approve. It is built by:
1. Stage B's refit, which already used the gnome's C1 options (`--untangle=DOR_Shorts`, the belt loops carried
   on belt and shorts).
2. `tools/layout_dorothy_fly.py --scale=0.860 --buckle-to-belt --save`. 0.860 is her buttons' piece scale from the
   refit. The tool backs up the candidate before saving.

The tool moves only the shorts, the placket, the buttons and the buckle, so the boots and stockings stay as stage B
left them.

**The waistband and fly: the gnome's problem and the gnome's fix** [measured]:
- Like the gnome's, her front is short from the navel up, so the carried waistband came out 28.2 mm deep at the front
  (Body Type 1: 44; gnome: 26.8). The top two buttons overlapped (54 crossing pairs), and the buttons crossed the
  shorts (39).
- Laid out:
  - band 37.9 mm at the front and 40.3 at the back (44 × 0.86 = 37.8)
  - crossings 0
  - button gaps 20.2, 27.1, 27.4, 28.3 and 28.6 mm (Body Type 1: 24.0, 33.4, 33.6, 34.6, 35.1)
  - buttons 0.25–0.51 mm over the placket (Body Type 1: 0.25)
- To fit the deeper band, the rows below it pack to ×0.53 of the refit's spacing at the tightest (gnome ×0.68). In
  the close-ups the denim there reads normally.

**The buckle: new on her.**
- **What went wrong.** The refit's one scale per piece gave the buckle ×1.127 (gnome ×1.004). That scale follows the
  surface under the buckle, and her waist is wider: the belt came out 15–22% longer, while its height stayed Body Type
  1's (13.8 mm against 13.9). The buckle grew to 23.7 × 21.3 mm (Body Type 1: 21.0 × 19.0), larger than its belt
  allows. It sank 0.07 mm into the belt (16 crossing pairs) and stood a third larger than her buttons (×0.86).
- **The fix: a buckle threads its belt, so it takes the belt's scale** [mine]. New `--buckle-to-belt` in
  `layout_dorothy_fly.py`, off unless named. It sets Body Type 1's buckle on her belt as the tool sets the buttons:
  its anchor point carried on the belt, its shape in the belt's frame. It scales by her belt's height near the buckle
  over Body Type 1's, then keeps Body Type 1's gap.
- **Result:** ×0.965, 20.3 × 18.3 mm, 0.29 mm over the belt as on Body Type 1, no crossings.
- A dry run on the gnome's pre-layout file gives her C1 numbers unchanged.

**Against Body Type 1** (`review/halfling/stageC1-measures.json`, the gnome's measuring scripts) [measured]. Gap of
each piece over the one under it, in mm, Body Type 1 → halfling (gnome in brackets):

| Piece over | min | 5th percentile |
| --- | --- | --- |
| Shorts over body | 2.16 → 2.30 (2.19) | 3.48 → 4.01 (4.23) |
| Shorts lace over body | 2.49 → 2.61 (2.51) | 3.25 → 3.53 (3.55) |
| Belt over shorts | 1.03 → 0.97 (0.89) | 1.33 → 1.29 (1.31) |
| Belt loops over belt / shorts | 0.35 → 0.34 / 0.30 → 0.31 | 0.52 → 0.51 / 0.42 → 0.42 |
| Buckle over belt | 0.29 → 0.29 (0.18) | 0.54 → 0.74 (0.45) |
| Buttons over shorts | 0.25 → 0.25 (0.24) | 0.25 → 0.36 (0.31) |
| Stockings over body | 0.72 → 0.79 (0.83) | 2.73 → 3.13 (3.12) |
| Garters over body | 1.37 → 1.57 (1.45) | 1.50 → 1.73 (1.84) |
| Garter clips over stockings | 0.34 → 0.14 (0.27) | 0.35 → 0.30 (0.40) |
| Stocking bows over stockings | 0.61 → 0.58 (0.52) | 1.27 → 1.18 (1.17) |

- **Nothing has newly gone under the piece beneath it.** One garter-clip vertex reads as under its strap, but that
  part wraps around the strap and its reading depends on which face is nearest. Body Type 1's own mirrored pair reads
  −1.86 mm on one side and −9.48 on the other. No faces cross.
- **The clips come closest to the stocking:** 0.14 mm, against Body Type 1's 0.34. Stage D checks them in poses.
- **Ribbon areas:**
  - stocking bows ×0.68–0.90
  - garters ×0.56
  - belt ×1.15–1.22 (her girth)
  - belt loops ×1.01

  The bows as a whole are ×0.881 (stocking) and ×0.937 (vest).

**Rest check** (`review/halfling/stageC1-rest-check.json`; `check_dorothy_outfit_poses.py` now knows her body, with the
gnome's settings):
- **1 FAIL:** the vest's studs touch the vest in 6 face pairs at 0.0 mm. That is C2's: there the vest is pushed clear
  of the rebuilt corset and the studs re-seated, as on the gnome.
- Otherwise as on Body Type 1: no crossings with the body, between the lower pieces, or within a piece. The WARNs are
  of Body Type 1's kinds (mirrored UV islands, faces toward the body, the check mesh's name).

**The stocking hem over her bare foot** [measured]:
- **At rest** the hem reaches 4.8 mm below her shin mask's lower edge (Body Type 1: 8.0; gnome: 1.0).
- **In her loops**, uncovered masked shin near the ankle shows in 1 of 125 frames (walk, run and sprint every 1/30 s,
  plus the check's poses): run 0.97 s, 2.2 mm², at the right ankle's front. The gnome had 6 of 135 frames, up to
  20 mm²; Body Type 1 had none.
- I would leave the hem as carried [mine].

Renders:
- `review/halfling/stageC1-lower-refit-phone.png` (phone layout) and `stageC1-lower-refit.png`: Body Type 1 and the
  halfling in pairs. Front, three-quarter, side and back; shorts close-ups; thigh bow, garter clip, buckle, belt back.
  The last row shows her fly and buckle before and after.
- `review/halfling/stageC1-first-look.png`: everything as carried, before the layout.

Next, after your go-ahead: **C2**, the corset rebuilt on her by its own rules, the vest pushed clear of it, then the
studs and shoulder bows. The lace drop and neckline get re-measured there (§7).

## 12. Stage C2: the upper clothes (2026-11-22)

The corset is rebuilt on her by its own rules (`tools/create_dorothy_corset.py --body=HFL_F
--map=reference/game/bodies/map_HUM_F_HFL_F.npz --keep-mesh --scale=0.97 --neck-by-breast`). Then the vest is
pushed clear of it and the studs are lifted. All of this is on the test workbench `dorothy-hfl-c2-test.blend`.
Nothing is weighted or exported.

**Her inputs, measured as the gnome's were** [measured]:
- Trim scale ×0.97: the carried corset's even shrink (the median square root of its faces' area ratio, at
  `HUM_F` z 1.24–1.39). The same method gives the gnome's 0.90 (0.899).
- Torso limit (XLIM) 0.155 m. Her torso reaches 0.122–0.144 at z 0.775–0.898. Her arm starts at 0.159–0.165 at
  z 0.898–0.901, and from 0.903 her armpit joins the section.

**The neckline follows her breast, not the midline heights** [mine; a change from the gnome's call]:
- By the midline heights, the top edge would end 6.0 mm above her nipple. That is under the tool's cover test
  (8 mm), so the tool refuses. Her nipple sits 7.9 mm higher against her sternum than the midline map puts it
  (0.900 against 0.892 m). The gnome's sat 10 mm lower, which is why hers came out at 25.3 mm.
- A new option, `--neck-by-breast`, moves the six front neckline keys by that offset. This is the gnome's
  preview alternative, now in the tool. The top edge sits 13.9 mm above her nipple (Body Type 1: 14.9, Body
  Type 2: 11.9, gnome: 25.3).

**The lace over the belt behaves as on the gnome** [measured]:
- The lace keeps its drop at the trim's scale: 33.7 mm below the hem at the side (Body Type 1: 34.3, gnome:
  30.7).
- The hem point sits 7.0 mm above the belt (Body Type 1: 16.9, gnome: 4.6). At the side, the hem is 29.5 mm
  above the belt's top (Body Type 1: 53.6, gnome: 25.5).
- So the lace reaches past the belt's top edge at 19 of 48 azimuths, by up to 4.7 mm (gnome: 7.9 mm, at 24 of
  46).
- Its last row stands 11–16 mm off her skin at the side (Body Type 1: 3.5–9, gnome: 12–17).

**A tool fix: the lace's front ends at the belt's top edge** [measured]:
- At its two front ends, her lace's bottom row came down level with the belt's top edge (0.772 m).
- The tool sets the lace's distance from what lies under it with rays cast sideways from the torso axis. Those
  rays passed just over the belt. One face cut the belt's rim (9 pairs), and one vertex rested 0.1 mm on top of
  the belt.
- The fix: a vertex of a crossing face, or one nearer than the lace's 1 mm gap to a surface facing up, moves
  out from the torso axis by 0.5 mm per round.
- It took 6 rounds, at the two front ends. Then there were 0 crossings, and the lace sits 1.0 mm off the belt.
- Body Types 1 and 2 and the gnome take 0 rounds and are unchanged.

**The vest over the corset** (`tools/keep_layer_clear.py`, run twice; the studs and shoulder bows move with
the vest):
- Over the corset: 156 vertices were short of their Body Type 1 gap, by up to 4.0 mm. They were pushed out by
  up to 2.7 mm.
- Over the lace: 40 vertices were short, by up to 5.8 mm. They were pushed out by up to 3.8 mm.

**The studs** [measured]:
- At C1, the lowest stud on her left front touched the vest (6 face pairs at 0.0 mm).
- `keep_layer_clear.py` has a new option, `--rigid=`, which moves each stud as a whole, by the mean of its push.
- `--under=DOR_Vest --over=DOR_Studs --rigid=DOR_Studs` gives every stud its Body Type 1 gap. 417 vertices were
  short by up to 0.30 mm and moved out by up to 0.21 mm. The smallest gap went from −0.03 mm to 0.15 mm.

**Against Body Type 1 and the gnome** (`review/halfling/stageC2-measures.json`) [measured]. Smallest gap in mm:

| Layer over | Body Type 1 | Gnome | Halfling |
| --- | --- | --- | --- |
| Cups over the skin | 5.00 | 5.00 | 4.00 |
| Centre panel over the skin | 4.00 | 3.74 | 2.94 |
| Sides and back over the skin | 4.00 | 4.00 | 4.00 |
| Busk over the skin | 3.83 | 3.84 | 3.95 |
| Piping over the skin | 3.16 | 3.29 | 3.28 |
| Cup cords over the skin | 4.35 | 4.17 | 3.73 |
| Lace's hidden top over the corset | 1.20 | 1.41 | 1.31 |
| Lace over the skin | 2.50 | 2.50 | 2.50 |
| Vest back over the corset | 3.45 | 3.64 | 3.76 |
| Vest front over the corset | 4.00 | 4.35 | 4.22 |
| Vest facings over the corset | 2.22 | 2.91 | 2.45 |
| Vest over the lace | 3.06 | 5.15 | 5.55 |
| Vest over the skin | 3.11 | 3.36 | 3.43 |
| Studs over the vest | 0.24 | 0.10 | 0.15 |
| Back tab over the vest | 0.25 | 0.17 | 0.19 |
| Shoulder bows over the vest | 2.81 | 2.68 | 2.46 |
| Shoulder bow tails over the skin | 1.93 | 2.02 | 1.95 |

Three readings need a word:
- **Centre panel 2.94 mm and cup cords 3.73 mm.** Both are at the underbust seam's inner bend, under her inner
  breast (x ±0.053–0.058, z 0.83). The seam is held in the fold under the breast, and her breast overhangs that
  fold more than the gnome's. Both are still outside her skin. Stage D's poses will show whether the gap closes.
- **Cups 4.00 mm.** This is 16 vertices along the cups' lower edge (z 0.825–0.833). The file keeps Body Type
  1's painted tags, but her chart puts that strip in the band, so it stands at the band's 4 mm. The tool reports
  that her chart would retag 58 faces, 32 of them from cup to side-front. The 1 mm step lands one row above the
  painted seam.
- **Shoulder bows.** The comparison also reads one tail point at −4.0 mm. That point hangs 4 mm past the
  vest's shoulder edge, and the sign comes from the edge's normal. It is not under the vest; the table gives the
  next lowest point (2.46).

**Checks** [measured]:
- Nothing has newly gone under the layer beneath it. Nothing crosses within or between the upper pieces, with
  the belt, loops and shorts, or with the body.
- The rest check (`review/halfling/stageC2-rest-check.json`) gives 0 FAIL, because C1's stud FAIL is cleared.
  It gives the same 4 WARN as C1.
- Sizes:
  - corset trim ×0.97
  - studs ×1.00 (from C1)
  - shoulder bows ×0.937 overall; their knots ×0.840 (gnome: ×0.971)
  - back tab: 54.4 → 58.8 mm long and 12.1 → 10.8 mm high (gnome: 54.1 × 11.5 mm). It is part of the vest and
    follows her wider back.

**Renders**:
- `review/halfling/stageC2-upper-refit-phone.png` (phone layout) and `stageC2-upper-refit.png`: textured, Body
  Type 1 then the halfling in each pair.
- The views: the whole figure; the corset, its side, the side lace over the belt and the studs; the vest back,
  the back tab and the shoulder bow; the corset front, the busk close-up and three-quarter.

Two calls, each with my default:
- **The neckline.** Default: keyed to her breast, 13.9 mm above her nipple [mine]. The gnome's way, by the
  midline heights, can't pass the cover test here (6.0 mm). Having it would mean lowering the test, which I
  don't recommend.
- **The lace over the belt.** Default: as on the gnome, the lace keeps its drop and drapes over the belt. The
  other way is to shorten it to end above the belt, as on Body Type 1. That means about ×0.7 of its drop, with
  the eyelet pattern squeezed to match.

Next, after your go-ahead: copy the test workbench over `dorothy-hfl.blend` (after a backup), then stage D:
weights and poses from her body, with her walk, run and sprint.

## 13. Stage D: weights and poses (2026-11-22)

C2 is adopted: the test workbench is copied over `dorothy-hfl.blend`, after a backup. All fifteen clothing
pieces are weighted from her own body (`tools/skin_dorothy_outfit.py --body=HFL_F`), by the gnome's method:
garment rules at Body Type 1's places, body rules through the map, weights copied from her skin. They are
checked in the test poses and in her own loops every 0.1 s (`HFL_F_Rig_DFLT_LOCO_*`: walk 15 frames, run 12,
sprint 10). The comparisons are Body Type 1's test poses and run, and the gnome's poses and loops from her
stage D. Nothing is exported.

**The gnome's four rules, unchanged** (her skeleton and short torso are the gnome's):
1. Each shoulder bow knot takes the vest's weights under its own centre: Scapula 0.62, Chest 0.33 (gnome 0.59
   and 0.33). In her walk the bows touch her body at 5 vertices, 0.1 mm (the gnome's walk before the rule:
   957 vertices, 30.4 mm).
2. The side lace over the belt blends to the belt's and shorts' weights near them.
3. The vest's lower front is smoothed at Body Type 1's places. Bend-forward and side-bend: 0 crossings.
4. The cup cord follows the corset under it (568 trim vertices). The cord crosses nothing in the bends.

**Two changes for her** [measured; both values mine]:
- **The lace's blend reaches 25 mm off the belt** (the gnome: 12 mm). Her sprint folds the waist until the
  corset's hem comes down onto the belt. Through 12 mm, the lace's front ends went into the belt in every
  sprint frame (up to 270 pairs, 5.7 mm), into the shorts and loops, and into the belt in side-bend-24 (107).
  From 25 mm, all of these are 0. 271 of the lace's 430 vertices are now in the blend (12 mm: 94). 40 mm went
  too far: it pulled the lace into her body (77 pairs, 3.5 mm).
- **The stockings' knee smoothing is 4 passes** (the gnome: 12), as on Body Type 2. Her walk bends the knee
  90° (the gnome's 73°), near the 95° of Body Type 2's run. Skin showing behind the knee, left and right
  together, at the worst frame: walk 3,857 → 3,391 mm², run 4,286 → 3,696, sprint 6,492 → 5,628. The
  stocking's folds inside the knee rose about 10% (run 209 → 228 pairs), hidden in the crease.

Body Types 1 and 2 and the gnome weigh exactly as before (22 pieces each, largest difference 0.000000).

**Test poses, Body Type 1 / gnome / halfling** (`review/gnome/stageD-poses-bt1.json`,
`review/gnome/stageD-poses.json`, `review/halfling/stageD-poses.json`). Inside: vertices more than 1.5 mm
inside the visible body (deepest mm). Then crossings with the body, between pieces and within one piece, and
the body's own crossings. Poses not listed are clean on all three.

| Pose | Inside | Body x | Pieces x | Self x | Body self |
| --- | --- | --- | --- | --- | --- |
| walk | 0 / 0 / 7 (31.5) | 28 / 0 / 26 | 0 / 0 / 2 | 0 / 0 / 71 | 14 / 0 / 5 |
| stride | 23 (3.3) / 62 (6.1) / 56 (5.9) | 175 / 335 / 242 | 0 / 162 / 118 | 57 / 127 / 178 | 15 / 41 / 28 |
| sit | 116 (14.7) / 359 (8.6) / 295 (16.3) | 1114 / 1863 / 1376 | 78 / 522 / 475 | 453 / 502 / 584 | 96 / 191 / 136 |
| arms-forward | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 24 |
| pelvis-tilt | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 3 / 3 / 11 | 0 / 0 / 0 |
| pelvis-twist | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 3 / 5 | 0 / 0 / 0 |
| contrapposto | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 28 / 48 | 0 / 0 / 0 |
| arms-up-100 | 0 / 45 (4.2) / 22 (6.0) | 0 / 192 / 203 | 0 / 8 / 0 | 0 / 0 / 0 | 0 / 59 / 71 |
| arms-forward-90 | 31 (6.7) / 46 (6.1) / 178 (11.4) | 124 / 144 / 288 | 0 / 0 / 0 | 0 / 0 / 0 | 88 / 353 / 421 |
| arms-back-35 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 16 / 0 | 0 / 0 / 0 |
| bend-forward-36 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 2 / 4 / 0 | 0 / 0 / 0 |
| side-bend-24 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 3 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| crouch | 204 (35.5) / 396 (23.5) / 508 (34.6) | 1153 / 1633 / 1563 | 0 / 695 / 552 | 577 / 642 / 671 | 64 / 129 / 136 |
| kneel | 280 (48.6) / 383 (35.1) / 412 (47.2) | 1189 / 1248 / 1130 | 191 / 365 / 287 | 423 / 516 / 542 | 92 / 108 / 88 |
| leg-side-35 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 3 / 3 / 3 | 0 / 0 / 0 |
| leg-back-25 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 3 / 0 | 0 / 6 / 10 | 3 / 0 / 0 |
| ankle-up-25 | 0 / 0 / 0 | 26 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| ankle-down-30 | 0 / 0 / 0 | 40 / 4 / 6 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| ankle-roll-15 | 0 / 0 / 0 | 2 / 2 / 4 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| ankle-roll-out-12 | 0 / 0 / 0 | 4 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |

**Her loops against the gnome's** (`review/halfling/stageD-walk.json`, `-run.json`, `-sprint.json`)
[measured]. Most counts are at or under the gnome's:
- The bows against her body in walk: 5 vertices at most (gnome 92). The vest against her body: walk 50 (gnome
  235), run 89 (gnome 78), sprint 94 (gnome 77).
- The shorts and their frill: run 119 pairs at most, 2.1 mm (gnome 242, 5.9 mm); sprint 151 (gnome 278).
- The corset, its lace and the belt: nothing in walk and run. The gnome's corset met her body in walk (97
  pairs) and run (30), and her lace the belt (2).

**What is left, and why I'd leave it** [mine]:
- **Arms forward 90 degrees: the vest under the arm.** 178 vertices up to 11.4 mm in, at the side under her
  right armpit (x −0.14, z 0.92). Her upper arm passes through her own chest there (her body crosses itself
  421 times; the gnome's 353, Body Type 1's 88). It is the arm into the torso, as Body Type 1's arm into the
  chest at 90 degrees forward, released and passed in game.
- **Arms up 100 degrees: the shoulder.** The bow tails, 22 vertices up to 6.0 mm, lie where her skin folds
  through itself on the shoulder cap (71 pairs; the gnome 59). Past the pin the tails are cloth in game, as on
  the gnome (stage E).
- **The fly.** The shorts fold on themselves at the lowest buttons (x −0.01, y 0.15, z 0.66): 71 pairs in
  the test walk and 101 in stride. In her loops: walk 123 at most, run 98, sprint 169 (the gnome 79, 117 and
  191). The buttons cross the shorts at 5 pairs at most (the gnome 11). It is a small crease at the fly, the
  same kind as the gnome's.
- **The sprint, at the waist.** As she leans, the corset's front point folds under, as on the gnome (the
  waist pair on the loop sheet). Its lace's hidden top crosses the corset at the front hem by 0.6 mm (up to
  90 pairs in 6 of 10 frames; the gnome 0). The corset folds on itself by up to 27 pairs (the gnome 4). Both
  are under the corset's hem.
- **The sprint, at the vest's lower front corner.** The studs touch the vest there by 0.2 mm (35 pairs in one
  frame, 2 to 3 in the others), and two studs touch each other (13 pairs) as the corner folds. The gnome has
  none of these.
- **The stocking behind the knee.** It goes into the crease: 51 vertices up to 39.9 mm in her walk (the
  gnome's walk 14 at 2.6 mm), as the gnome's run (198 at 42.8 mm). Her walk bends the knee as far as the
  gnome runs.
- **The crotch and front hip crease** (stride, sit, crouch, kneel, contrapposto 48 pairs): within the gnome's
  and Body Type 1's ranges, the same crease as theirs.
- Her body crosses itself about twice as often as the gnome's in her run and sprint (1,444 and 1,728 against
  657 and 1,058): the arms into the torso and the thighs at the crotch.

**Bare skin, behind the knee** (left and right together, per frame): walk 0–3,391 mm², run 280–3,696, sprint
1,940–5,628. The gnome: walk 0–2,015, run 0–3,780, sprint 530–3,178. Body Type 1's released run: 0–8,428.
Outside her back-of-knee band: 66 mm² at most (the gnome 480). Holes above the ankle: none (the gnome: 5 mm²
in one frame).

**Boots:** with the stockings' new weights, both pairs give exactly stage B's results in all 55 poses and
frames (`review/halfling/stageD-boot-poses.json`, `stageD-red-boot-poses.json`).

**Rest check:** 0 FAIL, the same 4 WARN as C1 and C2 (in `stageD-poses.json`).

**Renders** (`review/halfling/`):
- `stageD-poses-worst.png`: Body Type 1 | halfling in the test poses. The views are the armpit, the cleavage
  and vest front in the bends, the shoulder with the arms up, the hip crease and the back of the knee in
  stride, the crotch in contrapposto, sit and kneel.
- `stageD-gait.png`: her loops beside the gnome's at the same point in each cycle (her loops are shorter, so
  the times are scaled). The views are the shoulder bows in walk and run, the side under the arm in walk and
  sprint, the crotch in walk and sprint, the back of the knee and the legs in the run, and the waist in the
  sprint.
- `stageD-changes.png`: before | after her two changes. The views are the waist and the lace's left front
  end in the sprint (12 | 25 mm), and the left knee in run, sprint and walk (12 | 4 passes).

**Tools changed** (unit tests pass, 70):
- `skin_dorothy_outfit.py`: `--body=HFL_F` takes the gnome's rules and her cord, with the 25 mm drape and 4
  stocking passes. `--drape-blend=` and `--stocking-passes=` are for trials. `--only=` now reads a source it
  doesn't skin (the shell under a trim, the vest under a bow) from its bound weights; it failed before. On
  four such pieces it gives the full run's weights exactly.
- `render_dorothy_poses.py`: her boot shots and frame sizes.

**Backups:** `dorothy-hfl-20261122-pre-c2.blend` (C1) and `dorothy-hfl-20261122-pre-skin.blend` (C2 before
any weights). The trial workbenches are deleted.

Next, after your go-ahead: **stage E, cloth**. That means her collider set (from stage A, knee spheres 72 mm),
the thigh tails' drop baked again on her and checked against her vanilla leg colliders, and the shoulder tails
from their pin.

## 14. Stage E: cloth (2026-11-22)

You said "go ahead with stage E". This stage did four things, by the gnome's method:
- fitted her arm colliders;
- dropped the thigh tails again on her own legs, saved in `dorothy-hfl.blend`;
- previewed her shoulder tails as cloth from their pins, beside Body Type 1;
- tried four sizes of the shoulder sphere, because her raised arm took the tails in.

Nothing is exported or built. Her arm set goes into `art/cloth_collider.json` at stage F.

**Review images** (`review/halfling/`):
- `stageE-shoulder-tails.png`: the shoulder tails as cloth. The columns are Body Type 1, her sphere as fitted,
  and +3.6 mm. The rows are rest, idle from three sides, her still idle (both shoulders), and the moves:
  walking, arms raised to the side, coming down, arms forward with the elbows bent, settled again.
- `stageE-thigh-tails.png`: the thigh tails. The columns are Body Type 1 as shipped, hers as carried (A), and
  hers dropped again (B, saved).
- `stageE-colliders.png`: both bodies at rest, each with its own vanilla set and Dorothy's arms.
- `stageE-cloth.json` (as fitted) and `stageE-cloth-plus3.6.json`: the preview's numbers, per pose and per
  frame of the moves.

**Arm colliders** (`tools/fit_dorothy_colliders.py body=HFL_F pad=3 limbs=arms bulge_mm=8`, the shipped
settings, written to `reference/game/workbench/build-dorothy-hfl-arms-colliders.json`). Radii in mm, pad
included, left / right:

| Sphere | Body Type 1 (shipped) | Body Type 2 (shipped) | Gnome | Halfling |
| --- | --- | --- | --- | --- |
| Shoulder | 53.9 | 74.7 | 50.5 | 56.3 / 56.6 |
| Elbow | 39.6 | 59.1 | 41.8 | 43.4 / 42.6 |
| Wrist | 23.7 | 33.1 | 26.9 | 28.2 / 29.3 |

- Her upper arm is as long as the gnome's (0.20 m; Body Type 1: 0.27) and a little thicker.
- **The deltoid.** Hers stands 6.6 / 6.3 mm out of the fitted shoulder sphere (Body Type 1: 5.5, Body Type 2:
  11.6, gnome: 4.2). That is under the 8 mm rule, so her set comes out as fitted, as Body Type 1's and the
  gnome's do. The preview below asks whether that is enough.

**Her vanilla set** (`HFL_F_NKD_Body_ClothCollider`, §9): 13 spheres on the torso and legs, none on the arms.
The shoulder tails stay at least 58.9 mm clear of it. With it added to Dorothy's arms ("game"), every number
is the same as with Dorothy's arms alone.

**Thigh tails** (`tools/bake_dorothy_thigh_tails.py body=HFL_F`). They drop against leg capsules fitted to her
with pad 3: 84.3, 51.1 and 33.0 mm at mid-thigh, knee and ankle (Body Type 1: 83.8, 58.4, 38.4; gnome: 72.1,
47.4, 32.3). The table gives how far the hanging part stands off the stocking, in mm: the median in each band
below the knot, then over the whole tail.

| | 0-4 cm | 4-8 cm | 8-12 cm | 12-20 cm | All: median / p95 / max |
| --- | --- | --- | --- | --- | --- |
| Body Type 1, shipped | 3.1 | 8.6 | 14.4 | 21.4 | 16.8 / 31.3 / 39.7 |
| Gnome, shipped (dropped) | 5.2 | 12.6 | 18.3 | 27.2 | 15.9 / 29.8 / 39.3 |
| Body Type 2, shipped (dropped) | 4.1 | 12.0 | 22.7 | 36.4 | 25.7 / 52.5 / 62.1 |
| Halfling, A: carried, not dropped | 5.1 | 14.1 | 20.6 | 30.2 | 17.0 / 32.3 / 41.2 |
| **Halfling, B: dropped again (saved)** | 7.8 | 18.8 | 28.1 | 39.3 | **22.6 / 40.5 / 47.9** |

- **The drop moves them out, as it did on Body Type 2.** It moves them at most 11.9 mm, and B hangs straighter
  from the pin. B lies between Body Type 1 and Body Type 2, both of which passed in game. In the renders, A and
  B are hard to tell apart. I saved B, by the plan's rule, and kept A in a backup.
- **Why.** The capsules don't touch the hanging tails: the nearest tail vertex is 6.6 mm off them (A 3.5, Body
  Type 1 8.5). The shape comes from the pin and gravity. Her thigh tapers fast below the bow (fitted radius 81
  → 48 mm), so a tail hanging straight stands further off at each depth.
- **It is settled.** 300 frames gives the same as 150 (median 22.7, p95 41.0).
- **Her tails are shorter.** They reach 146 mm below the knot (Body Type 1: 195; gnome: 156), with a median of
  74.
- **Her vanilla leg capsules still swallow the tails.** After the drop, 165 of 240 free tail vertices are inside
  them, by up to 10.1 mm (A: 228, up to 15.7). The thigh tails ship skinned (1.0.0.11, the upside-down L), and
  that reason holds for her.
- **UVs.** 682 of 736 tail edges keep their length within 0.2%. The other 54 lie at the pin line, where the
  free part turns away from the pinned part. 31 of them change by more than 1%, up to +6.8%, and no edge moves
  more than 0.44 mm. The gnome's drop changed 11 edges by at most 0.91%. I'd keep the UVs as they are, with no
  `retarget_dorothy_tail_uvs.py` [mine]. Tail texel density is 1.09 of the piece's median, unchanged.
- **Poses.** All test poses, every sampled frame of her walk, run and sprint, and both boot pairs give exactly
  stage D's numbers. The rest check gives 0 FAIL and the same 4 WARN. Its rest-offset 95th percentile goes from
  23.6 to 24.5 mm.

**Her idles** [measured from the game's animations; upper arm below level]:
- Her still idle (`HFL_F_Rig_DFLT_IDLE_Still_Peace_01`): left 69-72°, right 53-56°.
- Her neutral idle: 64-72°.
- The preview's stand-in idle gives her 67°.
- Unlike the gnome's still idle (right arm 14-19°, hand on hip), hers keeps both arms down. The preview holds
  her still idle as "game idle".

**Shoulder tails** (`tools/preview_dorothy_cloth.py body=HFL_F cloth=DOR_VestBows colliders=fitted,game`, her
arm set). Body Type 1 and the gnome are from the gnome's stage E. Free vertices more than 1 mm inside the body:

| | Body Type 1 | Gnome | Halfling, as fitted |
| --- | --- | --- | --- |
| Rest | none; deepest 0.8 mm | none; 0.3 | none; 0.0 |
| Idle and walk | none | none | none |
| Off the skin in idle, p5 / median / p95 mm | 2.0 / 5.9 / 7.7 | 1.6 / 6.5 / 9.5 | 5.4 / 7.1 / 11.5 |
| Still idle | none | none; 0.5 | none; 0.0 |
| Arms raised to the side | 2 vertices, 1.4 mm, 4 frames | none; 0.5 | **4 vertices, 3.0 mm, 5 frames** |
| Arms forward, elbows bent | none; 1.0 | 2 vertices, 1.4 mm, 2 frames | none; 0.0 |

With the arms raised to the side, her tails lie along the top of the arm and dip into it near the shoulder.
Body Type 2 had the same thing, worse (24 vertices, 4.7 mm), and grew its shoulder sphere 3.6 mm. The sizes I
tried on her (`bulge_mm` 8, 5, 4, 3):

| Shoulder sphere | Off the skin in idle, p5 / median / p95 mm | Arms raised to the side | Arms forward, elbows bent |
| --- | --- | --- | --- |
| **as fitted (56.3)** | **5.4 / 7.1 / 11.5** | **4 vertices, 3.0 mm, 5 frames** | **none** |
| +1.5 mm | 6.4 / 8.6 / 18.8 | 1 vertex, 1.3 mm, 2 frames | 1 vertex, 5.3 mm, 2 frames |
| +2.6 mm | 7.7 / 9.8 / 22.1 | none | 1 vertex, 5.3 mm, 2 frames |
| +3.6 mm (60.0) | 8.9 / 10.9 / 23.4 | none | none |
| Body Type 2: as fitted / +3.6 (shipped) | 1.9 / 7.4 / 11.1 → 6.4 / 11.0 / 21.5 | 24 vertices, 4.7 mm → none | none |

- +1.5 and +2.6 mm swap the side dip for one vertex 5.3 mm into the bent arm. Blender's solver jumps between
  sizes, so only the two ends of the table are clean choices.
- **+3.6 mm** clears every move. But the tails rest further off the arm, and in the sheet their ends flick out
  from it in idle and in her still idle. Idle is where she is seen most.
- **As fitted** keeps the tails lying along the arm in idle, still idle and walking. The dip is only with the
  arms raised to the side, and is between Body Type 1's (shipped, passed in game) and Body Type 2's before its
  fix.

**Tools changed** (unit tests pass, 70):
- `preview_dorothy_cloth.py`: her vanilla set, shots framed ×1.1 as in `render_dorothy_poses.py`, and the
  collider overview framed to her height.
- `fit_dorothy_colliders.py`, `bake_dorothy_thigh_tails.py`: docstrings only (the halfling).

**Workbench:**
- `build-dorothy-hfl-arms-colliders.json`: her arm set as fitted, for `art/cloth_collider.json` at stage F.
- `build-dorothy-hfl-arms-colliders-plus3.6.json`: the +3.6 mm set, if you prefer it.
- `build-dorothy-hfl-legs-colliders.json`: her leg set, used only for the drop.
- Backup: `dorothy-hfl-20261122-pre-thightails.blend`, the workbench before the drop (A).

**Two calls, each with my default** [mine]:
- **Thigh tails:** B, dropped again (saved). The alternative is A, carried, which hangs closer to the leg
  (median 17.0 against 22.6 mm), like Body Type 1.
- **Shoulder sphere:** as fitted, by the rule every body uses. The tails lie neatly in idle, and the dip with
  raised arms is small and brief. If the game shows them going into her arm at stage G, the +3.6 mm set is
  ready: only the collider file changes.

Next, after your go-ahead: **stage F, export and build**. That means `art/mesh/HFL_F.glb` for each item,
`HFL_F` in `bodies`, her arm set in `art/cloth_collider.json`, and the version raised. Then the checks: UVs
checked as unmoved, texel density, `check_garment.py` with no FAIL in each export scene, the build, the unit
tests, and the smoke test if packaging changes.

## 15. Stage F: export and build (2026-11-22)

You said "Your defaults are good, go ahead with stage F", which kept thigh tails B and her arm set as fitted.
Each item now has a halfling mesh, and the bundle builds with all four bodies under version 1.1.0.9. Nothing
is synced to the Toolkit, deployed or committed.

**One fix first: the lace-up's lacing at rest.**
- As on the gnome, the export gate allows no crossing faces, and her lace-ups had 231 at rest: her top hooks
  against the laces round them (350 triangle pairs), the hooks against the facings (59), one lace folded on
  itself (5), and one graze in the right boot's heel tab (1).
- **Why there are more on her.** Her lacing is 0.57 of Body Type 1's height (61.7 against 107.7 mm) and 0.87 of
  its depth, but her hooks are 0.90 of their size (one scale per piece; the gnome's 0.925). Her bow loops and
  lace ends sit down on the top hooks (`review/halfling/stageF-lacing.png`, left column).
- **The gnome's tool left 138 faces crossing.** Its step 3 lifted every crossing lace outward. The laces caught
  under a hook's tip, which is where they belong, went up into the tip: their centres rose from 1.6-2.6 mm above
  the facing to 4.0-5.1. Larger limits didn't help (125-142 faces), and no move of the hooks themselves within
  3 mm along the facing and 3 mm out clears them.
- **The tool now moves the laces ring by ring** (`tools/clear_dorothy_lacing.py`, step 3 rewritten). A ring is
  one cross-section of the lace's tube and moves whole, so the tube keeps its shape. A stretch of lace crossing a
  hook moves off the part it crosses (the post, the tip or the washer), square to the lace and never into the
  upper. A lace crossing the facings or the upper lifts outward, as before. One stretch ran through a hook's flat
  tip front to back while both its rings stood 2.5 mm clear, so the move is worked out from the stretch's point
  nearest the hook, not from the rings.
- **New step 0** parts the heel tab: one side-wall triangle went 0.14 mm through the tab's back face. Three
  vertices move, 0.46 mm at most. Relaxing it like a folded lace moved one vertex 1.85 mm.
- The limit on a lace's move went from 2.5 to 3.0 mm [mine]: her right outer top hook took 2.7 mm, and 2.5 left
  two stretches crossing.
- The slide step (5) now stops a hook before it goes into the facings or the upper, as its notes always said.
  It wasn't needed on her.
- **Result: 0 faces cross.** The two top hook pairs moved out 0.5 and 0.8 mm. 51 of the 432 lace rings moved,
  and no lace vertex moved more than 2.99 mm (the gnome's: 3.2). The eyelets moved 0.80 mm at most. Weights, UVs
  and topology are unchanged. In the sheet, before and after look the same apart from the red.
- **The tool still works on the others.** Run on the gnome's workbench from before its fix, it clears that to 0
  too (laces up to 3.18 mm, eyelets 1.0 mm, as the shipped fix moved them). The gnome's shipped boots come from
  the earlier version and are unchanged. On Body Types 1 and 2 and the shipped gnome it finds nothing to do.
- Backup: `dorothy-hfl-20261122-pre-lacing.blend`, the workbench before the fix.

**Her lace-ups in motion got better, not worse** (`review/halfling/stageF-boot-poses.json`, the same 55 poses and
frames as stage D):
- Every one of the 55 has fewer crossings. Crossing pairs fell from 26,563 to 7,590: walk 7,068 to 2,102, run
  5,757 to 1,914, sprint 5,974 to 2,726.
- 11 of the 18 test poses are now clean (before: none). No loop frame is clean, as on the gnome.
- Nothing goes into her leg, as at stage D.
- Only four kinds of pair changed. Hooks against laces fell from 21,481 to 4,902, hooks against facings from
  3,613 to 943, and the heel tab from 59 to 4. Laces against themselves rose from 1,027 to 1,358 (walk 149 to
  311, run 89 to 226, sprint 688 to 751): the laces now sit off the hooks and meet each other more as the ankle
  flexes. Every other kind is exactly as before.
- Her red boots, her clothes' test poses and her walk, run and sprint give exactly stage D's numbers.

**Export** (`tools/export_dorothy.py --body HFL_F`, from `dorothy-hfl.blend`):

| Mesh | Vertices / triangles | Bones | Texels per metre at 2048: BT1 / BT2 / gnome / halfling |
| --- | --- | --- | --- |
| Clothes | 29,560 / 53,748 | 82 | 1959 / 1678 / 2429 / 2313 (+18%) |
| Shoulder tails (cloth, 140 free) | 420 / 640 | 82 | 2272 / 2006 / 2488 / 2395 (+5%) |
| Lace-up boots | 21,831 / 40,801 | 82 | 3560 / 3123 / 4231 / 4261 (+20%) |
| Red boots | 10,643 / 20,903 | 82 | 3601 / 3201 / 4535 / 4468 (+24%) |

- The counts match Body Type 1's, with all 82 bones, as on the gnome.
- **`check_garment.py`, each export scene: no FAIL**, and the same kinds of warning as Body Type 1 and the gnome
  (`review/export-check*-HFL_F.json` in each item):
  - UV overlaps: the mirrored halves share texels.
  - UV winding by side, on the clothes: 2,056 (Body Type 1: 2,028; gnome: 2,032). No UV is folded.
  - Faces toward the body: clothes 2,504 (Body Type 1: 2,590), lace-ups 2,323 (1,967), red boots 1,038 (905).
    These are the rolled rims and inner layers.
  - Boots, vertices more than 1.5 mm inside the body at rest: lace-ups 1,315 (1,026), red boots 1,596 (1,437).
    These are the footbeds inside her hidden feet. Her boot pose check finds no boot vertex inside her visible
    leg at rest.
  - The cloth mesh's name ends in `_Ribbons`, as on Body Type 1.
  - Edge length: gone on the clothes, as on the gnome. On the shoulder tails 95% of edges are under 12.1 mm
    (Body Type 1: 12.7, with the same warning).
- **No UV moved.** Each triangle's three UV corners, compared as a set with Body Type 1's files, match except
  n-gons split along the other diagonal: 14 triangles on the clothes, 38 on the lace-ups and 10 on the red boots
  (gnome: 12, 60, 8). They have the same corners and the same UV area. The shoulder tails match exactly. One
  texture set serves all four bodies.
- **The other bodies are untouched.** All nine `HUM_F.glb`, `HUM_FS.glb` and `GNO_F.glb` files are
  byte-for-byte unchanged.

**Manifests and colliders:**
- The three items' `outfit.json` have `"bodies": ["HUM_F", "HUM_FS", "GNO_F", "HFL_F"]`. Their descriptions wait
  for stage H.
- `art/cloth_collider.json` gains her arm set (stage E's, exactly), and its note now names her. The other three
  bodies' sets are unchanged.
- `bundle.json`: version 1.1.0.7 -> 1.1.0.9 [mine]. The Toolkit's Publish Local made 1.1.0.8 from the gnome's
  text, so the Mod Manager will show this build as new.

**Build** (`python outfit.py build dorothy`): 64.5 MB, 70 files (the gnome's build: 61.8 MB, 67). The halfling
adds only her three GR2s.

**Generated banks** (`src/`):
- Each item has an HFL_F visual beside the other three.
- The corset's HFL_F visual has its own collider (`HFL_F_ARM_DeretheeCorset_Body_ClothCollider`, radii 56.3 /
  43.4 / 28.2 mm left, 56.6 / 42.6 / 29.3 right) and the Ribbons cloth mapping.
- Every HFL_F material uses the same four textures as Body Type 1's.
- **Race map:** each root template matches its parent's map (`ARM_Camp_Body` or `ARM_Camp_Shoes`, 14 races)
  except at Human Female, Human Strong Female, Gnome Female and Halfling Female, which go to our visuals. The
  parent's 4 `ParentRace` entries are kept. The Halfling Female key is `8f00cf38-...` [measured:
  EquipmentRaces.lsx].

**Tools changed** (unit tests pass, 70; no builder or packaging code changed, so no smoke test):
- `tools/clear_dorothy_lacing.py`: new step 0, step 3 rewritten, step 5 honours its stop list, the lace limit
  3.0 mm (above).
- `tools/export_dorothy.py`: docstring only.

**Not yet:**
- Nothing has been seen in game. These checks are not evidence of fit there.
- `dist/` holds this build. Stage G syncs it to the Toolkit and you run Publish Local.

**Next: stage G, in game**, after your go-ahead:
- Toolkit dry run, then `--apply`, with BG3 and the Toolkit closed.
- You run Publish Local. I audit the pak and raise the profile entry.
- You test on a female halfling (question 3: which one, lightfoot or strongheart). Then a Body Type 1, a Body
  Type 2 and a gnome character, to show nothing changed for them.
- Things to watch on her:
  - the shoulder tails with her arms raised to the side (stage E; the +3.6 mm set is ready)
  - the lacing in her walk and sprint, where the laces now meet each other more
  - the red boot's collar at the back of her thigh in a deep-knee sprint frame (stage B)

## 16. Stage G: in game (2026-11-22)

You said "I'll create a new one. Just get it everything in place for a publish local". Details are in
`docs/validation.md`, "Derethee halfling female, 1.1.0.9".

- Toolkit sync of 1.1.0.9, applied once with BG3 and the Toolkit closed: the three halfling GR2s new, the usual
  17 LSF files and `GUI/metadata.lsf` changed, 49 files matching. Backup:
  `projects/dorothy/toolkit-backup/20261122-143319/`.
- Your Publish Local, 1.1.0.10: the pak matches our build except the Toolkit's own `GUI/metadata.lsf` and
  `meta.lsx`, and it has no top-level `.loca`. The profile entry was raised to 1.1.0.10.
- In game, on a new female halfling, you said: "It all looks great."
- Lightfoot and strongheart share one equipment race, so one test covers both.
- Body Types 1 and 2 and the gnome keep byte-identical meshes to 1.1.0.8, which passed on all three.

**Next: stage H, text**, on request: halflings in the tooltips, the Mod Manager description (247 of 250
characters now, so it needs rewording again) and the listing. Then the release of Body Type 2, the gnome and the
halfling together on mod.io, which you publish.

## 17. Stage H: text (2026-11-22)

You said "Proceed to stage h". Details are in `docs/validation.md`, "Derethee halfling text, 1.1.0.11".

- Tooltips (corset, both boots, bag): "…fitted for Body Types 1 and 2 (humans, elves, half-elves, drow and
  tieflings) and for female gnomes and halflings."
- Mod Manager description and mod.io summary, 247 of 250 characters: "Derethee's camp outfit from The Wizard of
  Odd's YouTube shorts: satin corset, studded denim, stockings and two pairs of boots. For Body Types 1 and 2
  (humans, elves, half-elves, drow, tieflings), female gnomes and halflings. In the Tutorial Chest." [mine: the
  cut drafted in the listing's review question 11, dropping "a" and "ribboned"].
- Listing: the Halfling tag (on mod.io's BG3 race filter, read 2026-11-22), "female gnomes and halflings" on the
  page and in the 1.1 update note, and your in-game pass under review question 1. A further race would need
  another cut to the summary.
- Build 1.1.0.11, synced to the Toolkit: `english.xml`, the metadata and the usual 17 LSF files changed; every
  mesh and texture already matched.

- Your Publish Local, 1.1.0.12: the pak matches our build except the Toolkit's own `GUI/metadata.lsf` and
  `meta.lsx`, and it has no top-level `.loca`. Its description and tooltips are the new text. The profile entry
  was raised to 1.1.0.12.

**Next:** the release of Body Type 2, gnomes and halflings on mod.io, which you publish (the steps are in
`docs/windows-workflow.md#release-on-modio`).
