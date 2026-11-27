# Derethee for gnome women: stage 1 plan

2026-11-21. Nothing is modelled until you confirm this plan. The questions are in §7, each with
the default I'd use.

Labels on numbers:
- **[measured]**: read today from the local extracts (`reference/game/`) or the repo.
- **[agreed]**: your earlier decisions on Derethee.
- **[doc]**: from `docs/` or the skill.
- **[mine]**: my proposal or estimate, until you confirm it.

## 1. Goal

All three Derethee items get a third fitted body, the gnome female (prefix `GNO_F`):
- the Derethee Corset Ensemble
- Derethee Lace-Up Boots
- Derethee's Red Boots

Body Types 1 and 3 stay exactly as they are.

**What stays [agreed]:**
- The modules, item UUIDs, templates, localization handles, the bag and the Toolkit identity.
- Camp body and camp shoes, no AC.
- The design and the piece counts (six buttons, 13 studs a front, the bows).
- The materials, dyes, masks and textures.
- Ribbon tails: shoulder tails as cloth, thigh tails skinned.

## 2. Who the gnome mesh reaches

Both camp race maps (`ARM_Camp_Body`, `ARM_Camp_Shoes`) give Gnome Female her own vanilla visual,
with no fallback entry [measured: RootTemplates.lsx]. Fitting `GNO_F` replaces that entry, so only
gnome women get it:

| Characters | How | Status |
| --- | --- | --- |
| Forest, deep and rock gnome women | `Gnomes_Female_Forest_Player`, `_Deep_Player`, `_Regular_Player` all descend from `BASE_Gnomes_Female`, which names the Gnome Female equipment race [measured] | Expected |

The game has one gnome female body, with no Body Type 3 equivalent [measured: EquipmentRaces.lsx].
No companion is a gnome woman, so the test needs a new player character. Everyone else is
unchanged.

## 3. The gnome body against Body Type 1

From the vanilla bodies and skeletons [measured]:

| | Body Type 1 | Gnome | Change |
| --- | --- | --- | --- |
| Body mesh height | 1.573 m | 1.074 m | −32% |
| Neck joint height | 1.561 | 1.039 | −33% |
| Hip joint height | 1.015 | 0.576 | −43% |
| Knee joint height | 0.563 | 0.307 | −45% |
| Ankle joint height | 0.073 | 0.071 | same |
| Thigh, hip to knee joint | 452 mm | 269 mm | −40% |
| Shin, knee to ankle joint | 490 mm | 236 mm | −52% |
| Torso, hip to neck joint | 546 mm | 463 mm | −15% |
| Arm, shoulder to wrist joint | 502 mm | 387 mm | −23% |
| Shoulder joint, out from centre | 15.2 cm | 14.2 cm | −6% |
| Hip joint, out from centre | 9.9 cm | 9.3 cm | −6% |
| Foot, heel to toe | 24.8 cm | 21.2 cm | −15% |
| Foot width | 8.9 cm | 9.2 cm | +3% |
| Calf, 60% up the shin (width × depth) | 115 × 126 mm | 85 × 93 mm | −26% |
| Mid-thigh (width × depth) | 141 × 161 mm | 126 × 138 mm | −11%, −14% |
| Hips, waist, bust width | 371, 308, 238 mm | 317, 283, 244 mm | −15%, −8%, +3% |
| Top of the `knees` hide region, below the knee joint | 21 mm | 23 mm | |
| Top of the `feet` hide region | 0.099 m | 0.089 m | |

What this means:
- **She's Body Type 1's base mesh.** The same 8,044 welded vertices, 16,068 triangles, 82 bones
  (with the shoulder twist bones Body Type 3 lacks) and 12 hide codes, and 96% of the UV positions.
  So a vertex-for-vertex map should work, as it did for Body Type 3.
- **Larian refits its own camp clothes for her.** The vanilla gnome camp shirt and trousers keep
  the human ones' triangle counts, all of their UVs and the same material, so one texture set serves
  both. Our route is the same: one topology, one texture set, no new textures.
- **She's nearly as wide but much shorter, unevenly.** Her legs lose 40–52% of their length but only
  11–26% of their girth. Her torso loses 15%, her arms 23%. Her feet stay almost the same size, and
  her ankle stays at the same height. Anything carried as-is on the legs gets squashed to about half
  its height.
- **Larian lets small details move with the body.** On the gnome camp clothes, collars and cuffs on
  the torso keep 0.9–1.1 of their size, but 30–39 mm details on the trouser legs shrink to 0.5–0.75
  in every axis [measured: `reference/game/vanilla/gnome-compare/`]. Question 1 is whether ours
  should too.
- **The body map needs work first.** A first run of `tools/body_map.py HUM_F GNO_F` anchored 81.6% of
  vertices (Body Type 3: 92%) and turned 446 triangles over (Body Type 3: 1). It sent Body Type 1's
  shin and ankle onto the gnome's sole. The cause: the map's skeleton warp moves each vertex rigidly
  with its bone, which can't shorten a shin to half. It needs scale along each bone.

## 4. Method

Refit, as for Body Type 3 (the skill's `references/other-bodies.md`). Each piece moves by what it is:

| Piece | Rule |
| --- | --- |
| Shorts, vest, stockings, frill, belt | Carried through the map, one field smoothed in space, gaps put back [doc] |
| Corset | Rebuilt on her by its own rules (cup seams, busk, panels), mesh kept [doc] |
| Placket, cords, facings, laces | Ride their piece [doc] |
| Buttons, studs, garter clips, eyelets, bow knots | Rigid, shape kept. Size: question 1 |
| Garters and ribbons through hardware | Width: question 1. Length follows her body [doc] |
| Both boots | The foot rule: soles flat, heel and platform heights kept, feet fitted by one affine fit, shafts follow the leg [doc] |

Carried, everything keeps its place on her body. The stocking tops stay at mid-thigh and the
shorts keep their length on the thigh. The lace-up boots' tops (0.214 m on Body Type 1, 29% up the
shin) land around 0.14 m, and the red boots' (0.302 m, 47%) around 0.18 m [mine: estimated by the
share of the shin].

The garments shrink but the textures don't, so texel density rises.

## 5. Stages and review points

Each stage ends with renders beside Body Type 1 and the numbers, and waits for your go-ahead.

- **A. Body map.** Give the skeleton warp scale along each bone, rerun the map, and check it.
  Gate: at least 90% anchored, a handful of turned triangles, 99% of faces within about 1.5 mm of her
  surface [mine, from Body Type 3's 92%, 1 and 1.3 mm]. Also measure her hide regions against her
  joints, her cloth colliders and her run and walk loops (`GNO_F_Rig_DFLT_LOCO_Run_F_Peace_01`,
  `_Walk_F_Peace_01`, in Models.pak).
- **B. Boots.** Both pairs by the foot rule.
- **C. Clothes.** C1 the lower clothes (shorts, stockings, garters, frill, belt); C2 the corset
  rebuilt and the vest.
- **D. Weights and poses**, from her own body and with her own run and walk.
- **E. Cloth.** Colliders refit to her, thigh tails dropped again, shoulder tails checked.
- **F. Export and build.** `GNO_F.glb` for each item, `GNO_F` added to `bodies`, her collider set,
  the version raised.
- **G. In game**, on a gnome woman, then a Body Type 1 and a Body Type 3 character to show nothing
  changed for them.
- **H. Text.** Tooltips, the Mod Manager description and the listing name gnomes. The summary is at
  247 of 250 characters, so it needs rewording.

## 6. Risks

- **The legs.** Halving the leg length while keeping most of its girth is the biggest change any
  refit here has made. The stocking ribbons, garters and thigh tails sit there.
- **The corset.** Her bust is as wide as Body Type 1's on a torso 15% shorter, so the cups' rules
  may need retuning, as on Body Type 3.
- **Her gait.** Short legs and her own run loop may bend the knee and hip differently. Stage D tests
  them.

## 7. Questions

1. **Hardware and ribbon size.** On Body Type 3 these kept their size. On her shorter legs a thigh
   bow or garter clip at Body Type 1 size would look about one and a half to two times larger against
   the leg.
   - (a) Keep Body Type 1 sizes, as on Body Type 3.
   - (b) Scale each part evenly by how much her body shrinks around it, keeping its shape: about
     0.9 on the torso, 0.75–0.8 on the thighs [mine]. Ribbon widths the same way.
   - (c) Let them squash with the body, as Larian's gnome camp clothes do. Round studs and bows go
     oval.

   Default: (b).
2. **Release.** Body Type 3 (1.1.0.4) is built and synced but not yet on mod.io.
   - (a) Release 1.1 now and bring gnomes in 1.2.
   - (b) Hold 1.1 and release Body Type 3 and gnomes together.

   Default: (a), since Body Type 3 has passed in game.
3. **Test character.** A new forest, deep or rock gnome woman. All three wear the same body, so one
   is enough. Default: whichever you like.

**Answers (2026-11-21) [agreed]:**
1. (b): "go with b". Each rigid part scales evenly by how much her body shrinks around it, shape kept;
   ribbon widths the same way.
2. Neither: "My plan is to wait to release BT2, gnome, and then halfling together." Body Type 3,
   gnomes and halflings go out in one release. Body Type 3 stays unreleased until then.
3. Not answered yet; ask at stage G.

## 8. Stage A results: the body map (2026-11-21)

**The fix.** `tools/body_map.py` warps Body Type 1 onto the target with each bone's rest-to-rest
transform, which is rigid. With `--bone-scale` each bone's move also stretches along its segment
(its head to the head of the child that continues the limb), so that child joint lands on hers;
offsets across the bone are kept. Twist bones take their limb's segment; `Root_M` and end bones
stay rigid. The option is off by default, so the released Body Type 3 map reproduces. Unit tests:
70 pass.

**The map** (`reference/game/bodies/map_HUM_F_GNO_F.npz`, local) [measured]:

| | Rigid warp | `--bone-scale` | Body Type 3 [doc] |
| --- | --- | --- | --- |
| Vertices paired | 91.75% | 97.10% | 98% |
| Anchored | 81.55% | 93.01% | 92% |
| Triangles turned over | 446 | 24 | 1 |
| Faces within 1.3 mm of the target surface | | 99.76% (99% within 0.79 mm, max 2.54) | 99% |
| Warp residual at the pairs, median / 95% | 15.8 / 55.5 mm | 13.1 / 40.8 mm | |

The leg now lands in order. Body Type 1's knee band (0.5–0.6 m) lands at 0.302 m, against her knee
joint at 0.307; before, the shin and ankle landed on her sole.

**The 24 turned triangles:**
- 8 on the fingertips and 10 on the toes' underside. No Derethee piece reads the map there except
  the boots, which take the foot rule's affine fit over all the foot pairs.
- 6 slivers at the front of the crotch (her y 0.54 m, within 13 mm of the midline). They collapse
  from 25–51 mm² to 1–6 mm², and the map's displacement varies by about 1 mm around them. The
  shorts' field is smoothed over 8 mm, so I expect no effect [mine]. I'll check the crotch seam
  in C1.

The gate (§5: at least 90% anchored, a handful turned, 99% within about 1.5 mm) passes.

**Hide regions against her joints** [measured: COLOR_0 green on each body]: the `knees` region
ends 23 mm below her knee joint (Body Type 1: 21 mm, Body Type 3: 36 mm). The `feet` region's top is
at 0.089 m (Body Type 1: 0.099), with her ankle joint at the same height as Body Type 1's.

**Her cloth colliders** (`GNO_F_NKD_Body_ClothCollider`, `9b7be97b-9415-ba19-1bff-08dd0aa4a3fb`):
13 spheres, with no `Spine1_M` (Body Type 1 has 14) and no arms. They're smaller on the legs: ankle
0.08 m (Body Type 1: 0.10), knee 0.11 (0.125), hip twists 0.085 and 0.09 (0.12, 0.10), hip 0.12
(0.13), root 0.12 (0.14). The chest is the same (0.15) and `Spine2_M` larger (0.145, against 0.12).

**Her loops** (`reference/game/anims/GNO_F_Rig_DFLT_LOCO_*`, from Models.pak):

| Knee bend, most in the loop | Gnome | Body Type 1 |
| --- | --- | --- |
| Walk (`Walk_F_Peace_01`) | 73° | 66° [doc] |
| Run (`Run_F_Peace_01`) | 140° | 101° |
| Sprint (`Sprint_F_Combat_01`) | 142° | 117° [doc] |
| Bind pose | 10° | 2° |

She bends the knee much further. Behind the knee is where Body Type 3's stockings first showed
skin (at 95°), so stages D and G test her run and sprint.

**Next: stage B, the boots.**

## 9. Stage B: the boots (2026-11-21)

You said "go ahead with stage B". The refit tool gained option (b) (`--rigid-scale=local`) and
both boots were carried to her. Nothing is weighted yet: the first pass raised a design question.

**Option (b) in `tools/refit_to_body.py`** (`--rigid-scale=local`; off by default, so Body Type 3
reruns the same):
- Hardware: each rigid group takes the best-fit uniform scale of its carried vertices, so it
  shrinks evenly by as much as the body around it, shape kept. Touching parts scale together as one
  solid; scaled each about its own centre, a buckle's frame and prong crossed in 44 face pairs.
- Ribbons and straps: the edges across take their source length times the surface's even shrink
  there (the square root of the area ratio of the faces around them).
- First clothes numbers [measured]: garter clips ×0.81, buttons ×0.85, studs ×0.89, thigh-bow
  knots ×0.82, shoulder-bow knots ×0.97, the buckle ×1.00; garters ×0.78, thigh-bow ribbons ×0.85,
  belt ×0.96 wide. The clothes are stage C's review.

**As planned: soles kept, shafts following her leg** (`review/gnome/stageB-boots-first.png`,
Body Type 1 left of each pair):
- The foot fit: lengths ×0.851, widths ×1.018, heights over the sole's rim ×0.982; residual 2.1 mm
  median, 4.7 at 95% [measured].
- With Body Type 3's handover (0.10–0.17 m) the foot rule and her leg's motion part by up to 55 mm,
  because her shin above the ankle is half as long, and the uppers fold (1,460 crossing pairs).
  Handing over at her ankle (0.07–0.10 m) and smoothing the shafts' motion over 8 mm, as the clothes
  are, leaves both uppers and the red boots clean.
- But the lace-ups' lacing is squeezed from 90 mm tall (0.089–0.179 m) into 29 mm (0.089–0.118),
  with gaps between eyelets of 0.1–2.3 mm instead of 11–13. Laces cross themselves in 803 face pairs
  and the eyelets in 660.
- And the boots look wrong: the 66 mm platform keeps its height under an upper that ends at
  0.13 m (lace-ups) and 0.17 m (red boots). The lace-up reads as a clog.

**What Larian does** [measured: six vanilla boots, UV-matched, `reference/game/vanilla/gnome-compare/`]:
every height shrinks to about 0.6, soles included (×0.5–0.8 within 40 mm of the ground,
×0.55–0.75 up the shaft). Shaft tops keep their share of the shin (0.73–0.88 on Body Type 1,
0.79–0.89 on gnomes), and the feet are about 12% shorter.

**Larian's proportions, prototyped** (`--foot-height=0.6`, handover 0.16–0.26 m;
`review/gnome/stageB-boots-heights.png`, planned version left, ×0.6 right):
- Platform and red heel about 39 mm; tops at 0.13 m (lace-ups) and 0.17 m (red boots).
- The uppers are clean. The lacing nearly is: laces 4 crossing pairs, eyelets against facings 25,
  laces against eyelets 14. Eyelets scale ×0.74–0.97.
- To fix: the lace-up's front sits up to 10 mm inside her stocking at the ankle and instep, and up
  to 5.4 mm inside her visible leg (102 vertices), so white shows through the tongue. The red
  boots are clear.

**Why, and the fix** (2026-11-21):
- Her foot is as tall as Body Type 1's, only shorter: the body's top along the foot runs 21, 34, 40,
  49, 60 mm from the toe on her, 21, 27, 35, 45, 58 on Body Type 1 [measured]. Heights ×0.6 press
  the instep's front and the back of the ankle into it. Larian's gnome boots sit closer to the foot
  than the human ones (over the toe 34 → 20 mm, the instep 33 → 12) but never in it: 0–8 of
  300–1,000 vertices between 2 cm and the feet mask's top sit more than 1.5 mm inside [measured].
- `--foot-clear=DOR_Footwear:DOR_Stockings,DOR_RedBoots:DOR_Stockings` (new, off by default): after
  the heights, each upper is pushed out until it keeps the gaps it had on Body Type 1, over the body
  (up to 8 mm) and over the stockings. The push is smoothed on her body as the clothes' clearance push
  is, and held at the sole's rim, so the upper stays on its sole. The facings, laces and eyelets ride
  on the upper. Its largest moves are 18 mm on the lace-up's instep (0.075–0.10 m up, in front of
  the ankle) and 14 mm on the red boot's toe box; behind the ankle it moves under 0.5 mm
  [measured against the unpushed ×0.6 workbench]. 1.5 mm (lace-up) and 2.0 mm (red boot) are left
  unpushed. A dead end on the way: the stocking ends at the ankle, and points below its edge read
  as 30–40 mm inside it, so the first push threw the upper out by 21 mm. A stocking gap now counts
  only where the point lies over a stocking face.
- One scale per piece (`--rigid-scale=piece`, new; a refinement of option b, for you to confirm):
  scaled locally, the lace-up's eyelets came out ×0.73–1.24, the shorts' buttons ×0.76–1.03, and
  the buckle's frame (×0.94) and prong (×1.07) crossed. Now each piece takes the median of its
  parts' scales: eyelets ×0.93, buttons ×0.85, studs ×0.89, garter clips ×0.81, buckle ×1.00. The
  same holds for ribbon widths along a ribbon: garters ×0.78, belt ×0.96.

| Lace-up, rest pose [measured] | Body Type 1 | ×0.6 | ×0.6 + push, one scale |
|---|---|---|---|
| upper inside her visible leg (>1.5 mm) | 0 | 102, up to 5.4 mm | 0 |
| upper / facings / laces inside the stocking | 42 / 0 / 0 | 243 / 169 / 377 | 78 / 17 / 0 |
| eyelets × facings, laces × eyelets (crossing pairs) | 0, 0 | 25, 14 | 107, 100 |
| eyelets sunk into the facings | 0 | 0.15 mm | 0.86 mm at most (16 vertices) |

The stocking counts below her stocking's lower edge (0.073 m) are edge readings; Body Type 1's 42
are of that kind too. The red boots: nothing inside her visible leg either way.

**Decided (2026-11-21):** "go with b and one scale per piece": Larian's ×0.6 heights with the
push, and `--rigid-scale=piece` for all hardware and ribbons.

Review sheet: `review/gnome/stageB-boots-choice.png`: Body Type 1, (a) as planned, (b) ×0.6
with the push, from the outer side, inner side, front and back. The pose check below measures how
deep the remaining lacing crossings go: up to 1.9 mm at rest.

### Stage B results: weights and poses (2026-11-21)

Workbench `reference/game/workbench/dorothy-gno.blend` (backup before the boots:
`dorothy-gno-20261121-085317.blend`); the refit report is `review/gnome/stageB-refit.json`.

**Weights** (`tools/skin_dorothy_boots.py`, `tools/skin_dorothy_red_boots.py`, `--body=GNO_F`).
These are Body Type 1's rules, with these changes:
- The height and length blends are Body Type 1's values read off the refitted uppers at the same
  vertices [derived]:
  - lace-up front 0.045–0.061 m, back 0.043, top back 0.078
  - red boot front 0.046–0.122 m
- The lace-up's front blend now tops out below her seam ring (0.089). Between them the upper takes
  the nearest visible skin's weights, as the stocking inside it does.
- The ball blend sits on her own Toes head, its width ×0.851 with her foot's length [mine].
- The skin sources stop at 0.18 m (lace-up) and 0.228 m (red boot). Those are the same shares of
  her shin as Body Type 1's 0.30 and 0.40 [derived].
- Laces averaged over 6 mm, as on Body Type 1. 5 mm (×0.6 with the lacing) let the X's slide through
  themselves (297 crossing pairs in her run; 236 at 6 mm; 8 mm sank them into the upper) [mine].
- New: parts that touch average their weights together (`PAIR_SMOOTH`, 6 mm, within each rigid
  group). The top hooks sit 0.4 mm from their washers, and with separate weights they crossed in every
  ankle bend: 211 pairs in her sprint, 18 now [mine]. Off for Body Types 1 and 3, which rerun the
  same.

**Her ankle bends further than Body Type 1's** [measured from the loops, shin-to-foot angle change
from bind]:

| Loop | Flexed up (most) | Pointed down (most) |
| --- | --- | --- |
| Gnome run | 45° (33° in the 0.1 s frames) | 35° |
| Gnome sprint | 32° | 53° |
| Gnome walk | 15° | 35° |
| Body Type 1 run | 19° | 39° |

The synthetic check bends the ankle up only 25°. So the check now also runs her own loops, one frame
per 0.1 s (`tools/check_dorothy_boot_poses.py anims=…`): 14 run, 10 sprint and 17 walk frames, plus
the 17 synthetic poses.

**Results** (`review/gnome/stageB-boot-poses.json`, `stageB-red-boot-poses.json`) [measured]:

| | Lace-up, gnome | Lace-up, Body Type 1 (its run) | Red boot, gnome | Red boot, Body Type 1 |
| --- | --- | --- | --- | --- |
| inside her visible leg or stocking, synthetic poses | 0 | 0 | 0 | 0 |
| the same, her loops | 0 of 41 frames | 1 of 14 (1.6 mm) | 3 of 41 (up to 8.9 mm) | 0 |
| crossings at rest | facings × eyelets 107, eyelets × laces 100, laces 55 (≤ 1.9 mm) | 0 | 0 | 0 |
| crossings, worst frame | eyelets × laces 548, laces 236, facings × eyelets 208, upper 33 (≤ 3.0 mm) | upper × facings 34, facings 35 | upper 68 (one frame) | 0 |

- **The lace-up's lacing** crowds in the 7 frames where her ankle flexes 27–33°. The crossings are
  thin parts sliding into each other, at most 3 mm deep. In the renders
  (`review/gnome/stageB-boots-game-poses.png`, top row) the lacing looks bunched on the instep at
  sprint 0.3 s and tidy at run 0.7 s. Body Type 1's lacing passed in game with crossings of this
  kind, but fewer of them.
- **The red boot's collar** sinks into the back of her thigh in three deep-knee frames (run 0.0 s,
  sprint 0.1 and 0.6 s): the right boot's back collar, 0.164–0.172 m up, up to 8.9 mm. Her own thigh
  crosses her own calf in the same frames (41–43 face pairs on the right leg, thigh 0.35–0.45 m up), so
  that contact is in the animation itself. Without the boot the thigh sinks into her calf there. I
  would leave it, and look at it in game at stage G [mine].
- **The red boot's fold** (68 pairs, run 0.7 s only): the left boot's front at the ankle, 0.084–0.108 m
  up, where her ankle flexes 33°. The weights there are half Knee, half Ankle. It reads as a crease
  in the render (bottom row, third tile).
- Dead end: carrying the facings and laces on the unpushed upper and then applying the same push
  made the lacing worse (386 and 310 crossing pairs at rest, against 107 and 100).

Renders: `review/gnome/stageB-boots-game-poses.png` (run 0.0 and 0.7 s, sprint 0.3 and 0.6 s).

## 10. Stage C1: the lower clothes (2026-11-21)

Candidate workbench `reference/game/workbench/dorothy-gno-c1-test.blend`. `dorothy-gno.blend` stays at
stage B until you approve. It is built by:
1. `tools/refit_to_body.py`, with stage B's options plus `--untangle=DOR_Shorts` and
   `--carriers=…,DOR_BeltLoops:DOR_Belt+DOR_Shorts` (report: `review/gnome/stageC1-refit.json`)
2. `tools/layout_dorothy_fly.py --scale=0.852 --save` (new)
3. the boot, red boot and stocking skin scripts, `--body=GNO_F`. Their weights and positions come out
   identical to stage B's.

**What the carried shorts got wrong, and the fixes** [measured]:
- **The crotch folded.** The refit's clearance push folded it into slivers (12 new crossing pairs).
  New `--untangle` (off unless named): faces that cross where they didn't on the source, and their
  neighbours, move to their neighbours' centroid until none cross. That took 2 rounds.
- **The belt's halves crossed at the spine** (24 pairs, 0.02 mm). In the spine's groove the body's
  normals on either wall point across, so the push carries each side over. New `keep_sides` (every
  piece): a vertex beside the centre line that changed sides takes its source x. A vertex on the
  mirror plane keeps x = 0: one vest vertex 0.02 mm off it joined the mirrored UV islands across the
  plane, and the check counted 184 folded UV triangles.
- **The belt loops crossed the shorts.** Carried on the belt alone they crossed (34 pairs), because
  their lift followed the belt edge's normal. With a hard switch between belt and shorts they folded
  (17–19 pairs). A soft blend of both carriers, weighted by distance (1 mm), gives 0.
- **The waistband button didn't fit.** The map shortens her front from the navel up to ×0.55–0.59.
  The carried waistband came out 26.8 mm deep at the front (Body Type 1: 44) while the belt and
  buckle kept their height. The waistband button no longer fitted under the buckle, and the top two
  buttons overlapped (40 crossing pairs). Larian's gnome camp clothes keep bands, collars and cuffs at
  0.9–1.1 of their human size (§3).

**The waistband and fly** (`tools/layout_dorothy_fly.py`) [the rule is mine; the numbers are
measured]:
- **The band.** It keeps Body Type 1's depth at the hardware's scale: 37.6 mm at the front, 40.0 at
  the back (44 × 0.852 = 37.5).
- **Below the band seam.** Down each column the rows share the cloth at one scale (×0.66–0.79 of
  Body Type 1's length) to just below the last fly button (Body Type 1 z 1.025). From there they blend
  into the map's own scale (×0.75–1.14) by the hip ring. Every vertex stays on the refitted surface,
  so the shape and the clearances don't change.
- **The placket** rides the resampled shell.
- **The buttons.** Each goes where its Body Type 1 anchor lands on the placket, so it covers the
  shadow baked under it.
  - Gaps 19.2, 25.0, 25.2, 25.9, 26.2 mm (Body Type 1: 24.0, 33.4, 33.6, 34.6, 35.1; ×0.80, then ×0.75)
  - 0.24–0.25 mm over the placket (Body Type 1: 0.25)
  - each within 0.3 mm of its texture spot
- **Dead end: even buttons on the map's arc.** The first layout kept the map's arc below the band and
  spaced the four middle buttons evenly. The map stretches the texture unevenly, so the buttons came
  3–15 mm off their baked shadows. One shadow showed as a dark blob between buttons 2 and 3 (seen in
  the close-up). Putting the buttons on their shadows instead gave gaps of 17, 18, 20, 29 and 34 mm.
- **Dead end: one scale all the way to the hip ring.** The texture's scale then stepped ×0.69 at the
  ring's front.

**Against Body Type 1** (`review/gnome/stageC1-measures.json`) [measured]. Gap of each piece over the
one under it, in mm, Body Type 1 → gnome:

| Piece over | min | 5th percentile |
| --- | --- | --- |
| Shorts over body | 2.16 → 2.19 | 3.48 → 4.23 |
| Shorts lace over body | 2.49 → 2.51 | 3.25 → 3.55 |
| Belt over shorts | 1.03 → 0.89 | 1.33 → 1.31 |
| Belt loops over belt / shorts | 0.35 → 0.34 / 0.30 → 0.33 | 0.52 → 0.51 / 0.42 → 0.45 |
| Buckle over belt | 0.29 → 0.18 | 0.54 → 0.45 |
| Buttons over shorts | 0.25 → 0.24 | 0.25 → 0.31 |
| Stockings over body | 0.72 → 0.83 | 2.73 → 3.12 |
| Garters over body | 1.37 → 1.45 | 1.50 → 1.84 |
| Stocking bows over stockings | 0.61 → 0.52 | 1.27 → 1.17 |

No piece has newly gone under the one beneath it. Ribbon areas:
- stocking bows ×0.67–0.77
- garters ×0.50
- belt ×0.99–1.05
- belt loops ×0.84–0.91

The bows as a whole are ×0.853 (stocking bows) and ×0.912 (vest bows).

**Rest check** (`review/gnome/stageC1-rest-check.json`):
- 0 FAIL, as on Body Type 1.
- WARNs of the same kinds as Body Type 1's: mirrored UV islands, facings that face the body, the
  check mesh's name.
- No crossings with the body, between pieces, or within a piece.

Three check fixes on the way. Body Types 1 and 3 still show 0 FAIL and the same results:
- `check_garment.py` tests self-intersection on the exported triangles. As quads, a shell quad by
  the fly crossed the placket wall that touches it by design. The quad is 0.48 mm out of plane (the
  panel's 95th percentile is 0.40 mm, Body Type 1's 0.47), and Body Type 1's wall also sits only
  0.09 mm over its quad. As exported, nothing crosses.
- `check_dorothy_outfit_poses.py` counts a vertex as inside the body only if it lies behind the
  nearest visible face *and over it*. On her short shins the foot's faces come within 5 cm of the
  calf, and calf vertices 47 mm from them tested 4.5 mm "behind" them.
- On her the stocking's fold ring is found by topology. It tilts from 0.073 to 0.081 m, so no single
  height picks it out.

**The stocking hem over her bare foot** [measured]:
- **The check's number.** The seam cover (how far the hem reaches below her mask boundary, along the
  shin) is 1.0 mm at rest (Body Type 1: 8.0) and −6.3 mm in her run. Body Type 1 never drops below
  2.6 mm over its run and the synthetic poses, sampled every 1/30 s. Her boundary dips to 10–16 mm
  above the ankle at the front-inner and front-outer (24 mm at the front). The map carried Body Type
  1's hem, but each body's boundary is authored on its own.
- **Measured directly.** I looked for masked shin near the ankle that nothing covers: a ray along its
  normal that meets neither the stocking nor visible skin. That finds small holes in 6 of 135 frames
  (walk, run and sprint every 1/30 s, plus the check's poses). The largest is 20 mm². In every one of
  them, the flexed foot rises over the front of the ankle and hides the spot (renders along the
  normal, without clipping). Body Type 1: 0 of 58.
- **A trial lowering.** Lowering the hem by up to 9 mm at the front cleared 3 of the 6. It stretched
  the hem's knit by up to 27%, and the frame at the ankle crease stayed.
- **What I did.** I left the hem as stage B made it [mine]. The lowered version is kept as
  `dorothy-gno-c1-test-hem-lowered.blend`. Stage G should include running barefoot.

Renders:
- `review/gnome/stageC1-lower-refit.png`: Body Type 1 and gnome side by side. Front, three-quarter,
  side and back; shorts close-ups; garters, bows, buttons, the vest's back.
- `review/gnome/stageC1-first-look.png`: everything as carried, before these fixes.
- `review/gnome/stageC1-fly-buttons.png`: the fly close-up. Body Type 1; the first layout's even gaps with
  the shadow between buttons 2 and 3; the buttons on their texture spots.

Next, C2: the corset rebuilt on her, the vest pushed clear of it, then the studs and shoulder bows.

## 11. Stage C2: the corset rebuilt, the vest over it (2026-11-21)

You said "Start C2". C1 is adopted: `dorothy-gno.blend` is the C1 workbench (stage B backed up as
`dorothy-gno-20261121-112350-pre-c1.blend`). C2 is in the test workbench `dorothy-gno-c2-test.blend`.

**The corset, laid out again on her** (`tools/create_dorothy_corset.py --body=GNO_F
--map=reference/game/bodies/map_HUM_F_GNO_F.npz --keep-mesh --scale=0.90`), by Body Type 3's rules (§13 of
`body-type-2-plan.md`): heights through the front midline's height map, widths as fractions of her own
section, the same mesh, UVs and tags, the cup cords where Body Type 1 has them on the shell. New for her:
- **Her torso limit** for the sections: 0.145 m. Her torso reaches 0.131–0.136 m at the corset's top, and
  her arm starts at 0.152 m at H(1.41) (0.910 m), the top of the cover test [measured].
- **Option b for the trim, one scale:** ×0.90, the map's even shrink under the corset (median square root
  of the area ratio, Body Type 1 z 1.24–1.39) [measured]; the carried corset gave ×0.906. It applies to
  the busk (20 → 18 mm), the piping bead and facing, the cup cords and the lace's drop. Offsets and gaps
  stay, and so do the lace's 8 gathers along the hem, whose length didn't change (142 mm both).
- **Body Types 1 and 3 rebuild unchanged** (0.0000 mm, with and without `--keep-mesh`).

**Two crossings fixed on the way** [measured]:
- The right cup cord cut one cup face (4 pairs). It is the left cord mirrored, but the shell's right half
  is laid on her own right side. The cord's lift test now checks the mirror image too: lift 0.90 → 1.05 mm
  at most.
- The side lace crossed the belt (122 pairs). Her front from the navel up is ×0.55–0.59 of Body Type 1's
  while the belt keeps ×0.96 of its width, so the belt's top edge now falls between the lace's last two
  rows. Each row stood clear of the belt, but the strip between them didn't. Now, bottom-up, the upper row
  moves out just far enough for the strip to pass over the belt's edge. Dead end: moving it out as far as
  the belt reaches anywhere below put the lace 14–18 mm off the skin, and the vest's hem folded when pushed
  over it.

**The vest over it** (`tools/keep_layer_clear.py`, twice: over the corset, then over the lace; studs and
shoulder bows ride with it):
- over the corset: 271 vertices short of their Body Type 1 gap by up to 3.7 mm, pushed out up to 2.8 mm
- over the lace: 52 vertices short by up to 3.7 mm, pushed out up to 3.0 mm

**Against Body Type 1** (`review/gnome/stageC2-measures.json`) [measured]. Smallest gap in mm:

| Layer over | Body Type 1 | Gnome |
| --- | --- | --- |
| Cups over the skin | 5.00 | 5.00 |
| Centre panel over the skin | 4.00 | 3.74 |
| Sides and back over the skin | 4.00 | 4.00 |
| Busk over the skin | 3.83 | 3.84 |
| Piping over the skin | 3.16 | 3.29 |
| Cup cords over the skin | 4.35 | 4.17 |
| Lace's hidden top over the corset | 1.20 | 1.41 |
| Lace over the skin | 2.50 | 2.50 |
| Vest back over the corset | 3.45 | 3.64 |
| Vest front over the corset | 4.00 | 4.35 |
| Vest facings over the corset | 2.22 | 2.91 |
| Vest over the lace | 3.06 | 5.15 |
| Vest over the skin | 3.11 | 3.36 |
| Studs over the vest | 0.24 | 0.10 |
| Back tab over the vest | 0.25 | 0.17 |
| Shoulder bows over the vest | 2.81 | 2.68 |
| Shoulder bow tails over the skin | 1.93 | 2.02 |

- Nothing has newly gone under the layer beneath it. No crossings within or between the upper pieces,
  with the belt, loops and shorts, or with the body.
- Rest check (`review/gnome/stageC2-rest-check.json`): 0 FAIL, the same 4 WARN as C1.
- Sizes: studs ×0.885, shoulder bows ×0.912 overall (knots ×0.971), the back tab 54.4 → 54.1 mm long and
  12.1 → 11.5 mm high.

**What changes in the look** [measured]:
- **The hem and the belt.** The corset's hem point sits 4.6 mm over the belt (Body Type 1: 16.9). At the
  side the space from the hem to the belt is 23 mm (Body Type 1: 55), so the lace (32 mm drop) now
  reaches past the belt's top edge and drapes over it, its troughs 1 mm off the belt. Its last row stands
  10–18 mm off her skin at the side (Body Type 1: 2.5–10).
- **The neckline over the breast.** The top edge is 25.3 mm above her nipple (Body Type 1: 14.9, Body Type
  2: 11.9). Her nipple sits 10 mm lower against her sternum than the midline height map would put it
  (0.880 against 0.890 m), so the cups come up higher on her breast.

**Renders** (`review/gnome/stageC2-upper-refit.png`, textured, Body Type 1 then gnome in each pair):
- Row 1: the whole figure: front, three-quarter, side, back.
- Row 2: the corset with the vest; its side; the side lace, where on her the lace shows between the vest's
  hem and the belt and lies over the belt's top edge; the studs.
- Row 3: the corset front, the busk close-up, three-quarter.
- Row 4: the vest back, the back tab, a shoulder bow, the shoulder from behind.

Two calls are left for you, each with my default:
- **The lace over the belt.** Default: as now, the lace keeps its drop at the trim's scale and drapes over
  the belt. The other way: shorten its drop to end above the belt, as on Body Type 1. That means about
  ×0.6 of its drop, and the eyelet pattern squeezed to about 0.6 in height.
- **The neckline.** Default: as now, by the midline heights (25 mm above her nipple). The other way: key it
  to her breast, which lowers the top edge by about 10 mm.

**The two calls, rendered** (you asked to see them; `review/gnome/stageC2-option-1-lace.png` and
`stageC2-option-2-neckline.png`, as built on the left, the alternative on the right, one camera for both).
Both alternatives were built for real on copies of the test workbench (`dorothy-gno-c2-alt-lace.blend`,
`dorothy-gno-c2-alt-neck.blend`; the vest as pushed for the default), through a preview copy of the corset
tool, so the tool itself is unchanged [measured]:
- Lace at ×0.6 of its drop: its lowest point ends 5.0 mm above the belt's top edge at the side (median
  10.8). As built it reaches 7.9 mm below it. Body Type 1: 18.8 mm above (median 26.5). The shortened lace
  shows only as a sliver under the vest's hem.
- Neckline by the breast: the six front keys come down 9.6 mm (her nipple against the midline map), so the
  top edge is 15.8 mm above her nipple (Body Type 1: 14.9). No crossings in either.

Next, after your go-ahead: copy the test workbench over `dorothy-gno.blend` (after a backup), then stage D,
weights and poses from her body with her walk, run and sprint.

**Your call (2026-11-21):** "Your defaults are good": the lace keeps its drop over the belt, and the neckline
follows the midline heights. The test workbench is adopted as `dorothy-gno.blend` (C1 backed up as
`dorothy-gno-20261121-131703-pre-c2.blend`); the two preview workbenches are deleted.

## 12. Stage D: weights and poses (2026-11-21)

All fifteen clothing pieces are weighted from her own body (`tools/skin_dorothy_outfit.py --body=GNO_F`), by
Body Type 3's method: garment rules at Body Type 1's places, body rules through the map, weights copied from
her skin. They are checked in the 26 test poses and in her own loops every 0.1 s (`GNO_F_Rig_DFLT_LOCO_*`:
walk 16 frames, run 14, sprint 10), against Body Type 1's test poses and its run. Nothing is exported.

**Four rules for her** (Body Types 1 and 3 weigh exactly as before: 30 pieces, largest difference 0.000000):
1. **Shoulder bow knots, each on its own shoulder.** The tool read the vest at the centre of both knots
   together, at the back of the neck (Chest_M 0.95 on Body Type 1, 0.92 on her), where the vest under each
   knot is Scapula about 0.6. Body Types 1 and 3 shipped so and passed in game. Her walk and run move the
   shoulder blades, and the knots and loops sank into her shoulders: up to 957 vertices, 30.4 mm, in walk
   [measured]. Now each knot reads the vest under its own centre (Scapula 0.59, Chest 0.33): at most 28
   vertices, 5.1 mm. This also cleared the tails against the vest's binding with the arms down 20 degrees
   (22 pairs to 0) and forward 90 (24 to 0).
2. **The side lace over the belt** (a general rule, inert on Body Types 1 and 3): within 2 mm of the belt or
   shorts it takes their weights, from 12 mm the corset's [mine], measured at her own positions. Their lace
   stays 16 and 20 mm clear. Lace against the belt in the bends: up to 156 pairs, 5.2 mm, now 0-3.
3. **The vest's lower front smoothed** (Body Type 1's places: y > 0.04, z < 1.33 m, 8 passes) [mine]. On her
   short torso the skin's weights change fast there; the vest folded on itself in bend-forward (92 pairs)
   and side-bend (39), its studs with it. Now 0.
4. **The cup cord follows the corset under it**, as on Body Type 3: it crossed the cups in bend-back (150),
   side-bend (86) and bend-forward (43). Now 4 pairs in bend-forward only (Body Type 3: 4).

**Test poses, Body Type 1 / gnome** (`review/gnome/stageD-poses-bt1.json`, `stageD-poses.json`). Inside:
vertices more than 1.5 mm inside the visible body (deepest mm); crossings with the body, between pieces and
within one; the body's own crossings. Poses not listed are clean on both.

| Pose | Inside | Body x | Pieces x | Self x | Body self |
| --- | --- | --- | --- | --- | --- |
| stride | 23 (3.3) / 62 (6.1) | 175 / 335 | 0 / 162 | 57 / 127 | 15 / 41 |
| sit | 116 (14.7) / 359 (8.6) | 1114 / 1863 | 78 / 522 | 453 / 502 | 96 / 191 |
| contrapposto | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 28 | 0 / 0 |
| arms-up-100 | 0 / 45 (4.2) | 0 / 192 | 0 / 8 | 0 / 0 | 0 / 59 |
| arms-forward-90 | 31 (6.7) / 46 (6.1) | 124 / 144 | 0 / 0 | 0 / 0 | 88 / 353 |
| arms-back-35 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 16 | 0 / 0 |
| bend-forward-36 | 0 / 0 | 0 / 0 | 0 / 0 | 2 / 4 | 0 / 0 |
| side-bend-24 | 0 / 0 | 0 / 0 | 0 / 3 | 0 / 0 | 0 / 0 |
| crouch | 204 (35.5) / 396 (23.5) | 1153 / 1633 | 0 / 695 | 577 / 642 | 64 / 129 |
| kneel | 280 (48.6) / 383 (35.1) | 1189 / 1248 | 191 / 365 | 423 / 516 | 92 / 108 |
| leg-back-25 | 0 / 0 | 0 / 0 | 0 / 3 | 0 / 6 | 3 / 0 |

**What is left, and why I'd leave it** [mine]:
- **Arms up 100 degrees: the shoulder.** Her own skin crosses itself on the shoulder cap there (59 pairs at
  (+-0.15, 0, 1.0); Body Type 1: 0), where the bow tails lie. A ribbon 2 mm over a fold that passes through
  itself can't stay out. Past the pin the tails are cloth in game.
- **Arms down 45 degrees and more: tail against the binding beside the knot.** Body Types 1 and 3 do the
  same (16 and 52 triangles at 45, released and passed in game); on her it is 45.
- **Her walk, run and sprint: the side under the arm.** The vest and corset go up to 15.5 mm in where her
  upper arm passes through her own torso (her body crosses itself at (+-0.15 to 0.2, 0, 0.9) in those
  frames): the arm into the torso, as Body Type 1's arm into the chest at 90 degrees forward.
- **The crotch and front hip crease** (stride, sit, crouch, kneel, and 7-8 mm at the crotch in her loops).
  Her thighs are short and full, and her own body crosses itself at the crotch in her walk (16-18 pairs).
  The shorts' halves aren't squeezed (tightest gap 3.1 mm, Body Type 1 4.2; Body Type 3's fix was for 0.3).
  Body Type 1's sit, crouch and kneel residue is accepted for the same crease. Most of it is between the
  legs or under the frill.
- **arms-back-35** (vest back against its armhole facing, 16 pairs) and **leg-back-25** (the lowest fly
  button, 3) are small.

**Bare skin** (new in the pose check):
- Skin through the stockings, behind the knee: her run 0-3,780 mm2, sprint 530-3,178, walk 0-2,015. Body
  Type 1's released run: 0-8,428. Up to 603 mm2 more lies just outside her back-of-knee band (0.049 m
  either side of the knee; Body Type 1's 0.09 m scaled to her knee height).
- Holes above the ankle: 5 mm2 in one frame (sprint 0.5 s), none elsewhere; stage C1 found the flexed foot
  hides that spot.

**Boots:** both pairs give exactly stage B's results in all 58 poses and frames with the stockings' weights.

**Rest check:** 0 FAIL, the same 4 WARN as C1 and C2.

**Renders** (`review/gnome/`):
- `stageD-poses-worst.png`: Body Type 1 | gnome in the test poses: the shoulder with the arms up, the
  armpit, the cleavage and vest front in the bends, the hip crease and the back of the knee in stride, the
  crotch in contrapposto, sit and kneel.
- `stageD-gait-knots.png`: her own loops, before | after these rules: the knots in walk and run, the side
  under the arm, the crotch, the back of the knee and the whole leg in the run.

**Tools changed** (unit tests pass, 70):
- `skin_dorothy_outfit.py`: the four rules above (`KNOT_PER_SIDE`, `DRAPE_BLEND`, the gnome's vest zone and
  cord)
- `check_dorothy_outfit_poses.py`: `shin_holes_mm2` and `skin_exposed_mm2` per pose
- `render_dorothy_poses.py`: shots of the bows, vest front, side and crotch in animation frames; her frame

**Backups:** `dorothy-gno-20261121-131703-pre-c2.blend` (C1), `dorothy-gno-c2-test.blend` (C2 before any
weights), `dorothy-gno-20261121-133035-pre-skin-rules.blend` (weights before the four rules).

Next, after your go-ahead: **stage E, cloth**: her collider set (13 spheres, no arms), the thigh tails'
drop baked again on her, the shoulder tails from their pin.

## 13. Stage E: cloth (2026-11-21)

You said "Proceed". She now has her own arm colliders, and her thigh tails are dropped again on her own
legs and saved in `dorothy-gno.blend`. Her shoulder tails were previewed as cloth from their pins, with Body
Type 1 run the same way beside her. Nothing is exported or built. Her arm set goes into
`art/cloth_collider.json` at stage F, because the builder refuses spheres for a body that has no mesh yet.

**Review images** (`review/gnome/`):
- `stageE-shoulder-tails.png`: the shoulder tails as cloth, Body Type 1 | gnome. It shows rest, idle from
  three sides, her own still idle, and the move sequence: walking, arms raised to the side, coming down,
  arms forward with the elbows bent, settled again.
- `stageE-thigh-tails.png`: the thigh tails: Body Type 1 as shipped, hers as carried (A), and hers dropped
  again (B, saved).
- `stageE-colliders.png`: both bodies at rest, each with its own vanilla set and Dorothy's arms.
- `stageE-cloth.json`, `stageE-cloth-bt1.json`: the preview's numbers, per pose and per frame of the moves.

**Arm colliders** (`tools/fit_dorothy_colliders.py body=GNO_F pad=3 limbs=arms bulge_mm=8`, the shipped
settings, written to `reference/game/workbench/build-dorothy-gno-arms-colliders.json`). Radii in mm, pad
included:

| Sphere | Body Type 1 (shipped) | Body Type 3 (shipped) | Gnome |
| --- | --- | --- | --- |
| Shoulder | 53.9 | 74.7 | 50.5 |
| Elbow | 39.6 | 59.1 | 41.8 |
| Wrist | 23.7 | 33.1 | 26.9 |

- Her arms are about as thick as Body Type 1's, on an upper arm 0.74 as long (0.201 m against 0.273).
- **The deltoid.** Hers stands 4.2 mm out of the fitted shoulder sphere (Body Type 1: 5.5, Body Type 3:
  11.6), so the bulge rule grows nothing. Her set comes out as fitted, as Body Type 1's does.

**Her vanilla set** (`GNO_F_NKD_Body_ClothCollider`, the one her body's visual names): 13 spheres on the
torso and legs, none on the arms. Chest 0.15 m, spine 0.145, root and hips 0.12, knees 0.11, ankles
0.08. The chest sphere is the same size as Body Type 1's on a body 0.68 as tall. Its top stands 0.11 m above
her shoulder joints; Body Type 1's stands 0.06 m above.

**Thigh tails** (`tools/bake_dorothy_thigh_tails.py body=GNO_F`, against leg capsules fitted to her with
pad 3: 72.1, 47.4 and 32.3 mm at mid-thigh, knee and ankle; Body Type 1: 83.8, 58.4, 38.4). How far the
hanging part stands off the stocking, in mm (median by distance below the knot, then all):

| | 0-4 cm | 4-8 cm | 8-12 cm | 12-20 cm | All: median / p95 / max |
| --- | --- | --- | --- | --- | --- |
| Body Type 1, shipped | 3.1 | 8.6 | 14.4 | 21.4 | 16.8 / 31.3 / 39.7 |
| Gnome, A: carried, not dropped | 5.5 | 14.0 | 18.0 | 28.7 | 16.2 / 32.9 / 41.7 |
| **Gnome, B: dropped again (saved)** | 5.2 | 12.6 | 18.3 | 27.2 | **15.9 / 29.8 / 39.3** |

- **The drop barely moves them.** It moves them at most 10.9 mm (Body Type 3: 24), and B hangs a little
  straighter than A. In the renders the two are hard to tell apart. I saved B, by the plan's rule, and kept
  A in a backup.
- **Her tails are shorter.** They reach 156 mm below the knot (Body Type 1: 195), with a median of 78
  (110). So her 12-20 cm band holds only the last 4 cm of each tail.
- **Why each band stands further off than Body Type 1's.** Her thigh is short and tapers fast below the
  bow: the fitted radius falls from 70 to 47 mm over 0.16 m of thigh, where Body Type 1's falls from 80 to
  54 over 0.27 m. A tail hanging straight from the bow therefore stands off further at each depth. Over the whole
  tail the median matches (15.9 against 16.8).
- **The capsules don't touch the hanging tails.** The nearest tail vertex is 5.8 mm off her fitted leg
  capsules (Body Type 1: 8.5).
- **Her vanilla leg capsules swallow the tails.** Every free tail vertex sits 17-24 mm inside them (Body
  Type 1: 34-44), so the reason the thigh tails ship skinned (1.0.0.11, the upside-down L) holds for her.
- **UVs.** 725 of the 736 tail edges keep their length within 0.2%. The other 11 lie on the pin line and
  stretch 0.23-0.91%, at most 0.05 mm on a 5 mm edge. I'd keep the UVs as they are [mine]: no
  `retarget_dorothy_tail_uvs.py`. Tail texel density is 1.05 of the piece's median, the same as before
  the drop.
- **Poses.** All 26 test poses and every sampled frame of her walk, run and sprint give exactly stage
  D's numbers. The rest check gives 0 FAIL and the same 4 WARN. Its rest-offset 95th percentile goes from
  23.0 to 23.2 mm.

**Shoulder tails** (`tools/preview_dorothy_cloth.py body=GNO_F cloth=DOR_VestBows colliders=fitted,game`,
her arm set. Body Type 1 ran with its shipped set. The table counts free vertices more than 1 mm inside the
body):

| | Body Type 1 | Gnome |
| --- | --- | --- |
| Rest | none; deepest 0.8 mm | none; deepest 0.3 |
| Idle and walk | none | none |
| Off the skin in idle, p5 / median / p95 mm | 2.0 / 5.9 / 7.7 | 1.6 / 6.5 / 9.5 |
| Her own still idle (below) | none | none; deepest 0.5 |
| Worst moment of the moves | arms raised to the side: 2 vertices, 1.4 mm, 4 frames | arms forward, coming down: 2 vertices, 1.4 mm, 2 frames |

- Her worst moment is on the top of the upper arm (`Shoulder_L_Twist_01`), where Body Type 1's is too.
  It's the same size as Body Type 1's, which shipped and passed in game.
- **Her own idles.** I measured both bodies' idle arms from the game's animations. Body Type 1's standing
  idle holds the upper arm 76-78 degrees below level, and the preview's idle gives 76. Her neutral idle
  (`GNO_F_Rig_DFLT_IDLE_Neutral_Peace_01_Loop`) is 65-71, and the preview gives her 67. Her still idle
  (`GNO_F_Rig_DFLT_IDLE_Still_Peace_01`) holds the right hand on the hip, with the upper arm 15-18 degrees
  below level. The preview now holds that pose too (`anim_idle=`). There, the right tails lie along the top
  of the arm and the front one bunches at its end, because a level arm leaves it nowhere to hang. None goes
  in. Blender's solver only stands in for the game's, so I'd look at this in game at stage G.
- **Her vanilla set makes no difference.** With it added to Dorothy's arms ("game"), every number is the
  same as with Dorothy's arms alone. The free tail vertices stay at least 46 mm clear of it (Body Type 1:
  79).
- In idle, every free tail vertex starts outside her arm capsules (nearest 1.6 mm; Body Type 1: 2.9). In her
  still idle, 5 start up to 2.5 mm inside the raised arm's capsule, and the cloth pushes them out.

**Tools changed** (unit tests pass, 70):
- `preview_dorothy_cloth.py`:
  - the gnome: her vanilla set, shots framed x1.0 as in `render_dorothy_poses.py`, and the collider
    overview framed to her height
  - `anim_idle=<dae>[@seconds]`: a static pose from a game animation, with shots of both shoulders
  - each pose now clears bone locations, and the rig is restored whole
- `fit_dorothy_colliders.py`, `bake_dorothy_thigh_tails.py`: docstrings only. The gnome is noted, and the
  bulge setting the sets use is corrected to the shipped 8 mm.
- New extracts (ignored, `reference/game/anims/`): `GNO_F_Rig_DFLT_IDLE_Still_Peace_01`,
  `GNO_F_Rig_DFLT_IDLE_Neutral_Peace_01_Loop`, `HUM_F_Rig_DFLT_IDLE_Still_Peace_01`.

**Workbench:**
- `build-dorothy-gno-arms-colliders.json`: her arm set, which goes into `art/cloth_collider.json` at stage F
- `build-dorothy-gno-legs-colliders.json`: her leg set, used only for the drop
- Backup: `dorothy-gno-20261121-135759-pre-thightails.blend`, the workbench before the drop (A)

**Next: stage F, export and build**, after your review:
- decide the thigh shape (B as saved, or A) and her arm set (as fitted)
- `art/mesh/GNO_F.glb` for each item, `GNO_F` in `bodies`, her arm set in `art/cloth_collider.json`, the
  version raised
- UVs checked as unmoved, texel density, `check_garment.py` with no FAIL in each export scene, the build, the
  unit tests, and the smoke test if packaging changes

## 14. Stage F: export and build (2026-11-21)

You said "Go ahead", which kept the thigh tails dropped again (B) and her arm set as fitted. Each item now has
a gnome mesh, and the bundle builds with all three bodies under version 1.1.0.5. Nothing is deployed, synced
to the Toolkit or committed.

**One fix first: the lace-up's lacing at rest.**
- The first export stopped on the lace-up boots: `check_garment` failed them, with 149 faces crossing other
  faces at rest. Stage B had counted these crossings and left them in, up to 1.9 mm deep. The export gate
  allows none, and Body Types 1 and 3 have none.
- There were three places on each boot (`review/gnome/stageF-lacing.png`, before | after, crossing faces red):
  - the top hook and its washer, 0.4-0.9 mm into the facing (107 triangle pairs)
  - two hooks against the lace round them (100)
  - the lowest lace folded on itself in a tight bend (55). The crossing faces lie 1-13 mm apart along the
    same lace, so it is one tube collapsing, not two strands crossing.
- The new `tools/clear_dorothy_lacing.py` moves as little as it can [mine], in this order:
  1. The two top hook-and-washer pairs move out whole, 1.0 and 0.55 mm.
  2. The laces round them move with them, tapering over 3 mm.
  3. Laces still crossing lift outward along the upper's normal, 2.5 mm at most, tapering over 3 mm along
     the lace.
  4. The folded bend is relaxed: its vertices move toward their neighbours' mean, which opens the bend and
     thins the tube a little.
  5. One hook, the right boot's inner top hook, still pierced the lace crossing it on the slant. It slides
     0.35 mm along the facing.
- Afterwards, no face of either boot crosses another. 400 lace vertices moved, up to 3.2 mm; 227 eyelet
  vertices moved, up to 1.0 mm. Weights, UVs and topology are unchanged. In the renders, before and after
  look the same apart from the red.
- **Dead ends**, kept in the tool's docstring:
  - Pushing the laces off each part along that part's own surface sent them into the next one (hooks against
    laces 100 -> 110, then 16 -> 51).
  - A taper measured in space lifted the strand underneath too.
  - Lifting the folded tube moved the fold instead of opening it (55 -> 119).
- **The boots in motion got better, not worse** (`review/gnome/stageF-boot-poses.json`, the same 58 poses and
  frames as stage D):
  - Every one of the 58 has fewer crossings, and none goes into the leg.
  - In all, crossing pairs fell from 20,744 to 8,015: walk 4,657 to 1,216, run 5,759 to 2,856, sprint
    4,772 to 2,675.
  - 9 of the 18 synthetic poses are now clean (before: none).
  - Only three pairs changed: facings against eyelets, eyelets against laces, and laces against
    themselves. Every other pair is exactly as before.
- Backup: `dorothy-gno-20261121-142941-pre-lacing.blend`, the workbench before the fix.

**Export** (`tools/export_dorothy.py --body GNO_F`, from `dorothy-gno.blend`):

| Mesh | Vertices / triangles | Bones | Texels per metre at 2048: BT1 / BT3 / gnome |
| --- | --- | --- | --- |
| Clothes | 29,560 / 53,748 | 82 | 1959 / 1678 / 2429 (+24%) |
| Shoulder tails (cloth, 140 free) | 420 / 640 | 82 | 2272 / 2006 / 2488 (+10%) |
| Lace-up boots | 21,831 / 40,801 | 82 | 3560 / 3123 / 4231 (+19%) |
| Red boots | 10,643 / 20,903 | 82 | 3601 / 3201 / 4535 (+26%) |

- The counts match Body Type 1's, with all 82 bones (she has the shoulder twist bones Body Type 3 lacks).
- The garments shrink but the textures don't, so density rises, as §4 expected.
- **`check_garment.py`, each export scene: no FAIL**, and the same kinds of warning as Body Type 1
  (`review/export-check*-GNO_F.json` in each item):
  - UV overlaps: the mirrored halves share texels.
  - UV winding by side, on the clothes: 2,032 (Body Type 1: 2,028). No UV is folded.
  - Faces toward the body: clothes 2,653 (2,590), lace-ups 2,531 (1,967), red boots 1,267 (905). These are the
    rolled rims and inner layers, as on Body Type 1.
  - Boots, vertices more than 1.5 mm inside the body at rest: lace-ups 1,196 (1,026), red boots 1,279 (1,437).
    These are the footbeds inside her hidden feet; stage B found no boot vertex inside her visible leg.
  - The cloth mesh's name ends in `_Ribbons`, as on Body Type 1.
  - Her edges are short enough that the edge-length warning is gone (95% under 10.4 mm on the clothes).
- **No UV moved.** I compared each triangle's three UV corners as a set against Body Type 1's files. Everything
  matches except n-gons split along the other diagonal: 12 triangles on the clothes, 60 on the lace-ups and
  8 on the red boots. They have the same corners and the same UV area. The shoulder tails match exactly. One
  texture set serves all three bodies.
- **Body Types 1 and 3 are untouched.** Their `HUM_F.glb` and `HUM_FS.glb` files are unchanged, and their
  workbenches weren't opened for writing. Run on Body Type 1, the lacing tool finds nothing to do.

**Manifests and colliders:**
- The three items' `outfit.json` have `"bodies": ["HUM_F", "HUM_FS", "GNO_F"]`. Their descriptions wait for
  stage H.
- `art/cloth_collider.json` gains her arm set (stage E's, exactly). Body Types 1 and 3's sets are unchanged.
- `bundle.json`: version 1.1.0.4 -> 1.1.0.5 [mine], so the Mod Manager shows the gnome build.

**Build** (`python outfit.py build dorothy`): 61.8 MB, 67 files (Body Type 3's build: 59.2 MB, 64). The gnome
adds only its three GR2s.

**Generated banks** (`src/`):
- Each item has a GNO_F visual beside the HUM_F and HUM_FS ones.
- The corset's GNO_F visual has its own collider (`GNO_F_ARM_DeretheeCorset_Body_ClothCollider`, radii
  50.5 / 41.8 / 26.9 mm) and the Ribbons cloth mapping.
- Every GNO_F material uses the same four textures as Body Type 1's.
- **Race map:** each root template matches its parent's map (`ARM_Camp_Body` or `ARM_Camp_Shoes`, 14 races)
  except at Human Female, Human Strong Female and Gnome Female, which go to our visuals. The parent's 4
  `ParentRace` entries are kept. The Gnome Female key is `c491d027-...` [measured: EquipmentRaces.lsx].

**Tools changed** (unit tests pass, 70; no builder or packaging code changed, so no smoke test):
- new `tools/clear_dorothy_lacing.py` (above)
- `tools/export_dorothy.py`: docstring only

**Not yet:**
- Nothing has been seen in game. These checks are not evidence of fit there.
- `dist/` holds this build. Stage G syncs it to the Toolkit and you run Publish Local.

**Next: stage G, in game**, after your go-ahead:
- Toolkit dry run, then `--apply`, with BG3 and the Toolkit closed.
- You run Publish Local. I audit the pak and raise the profile entry.
- You test on a gnome woman (question 3: which one), including running barefoot. Then a Body Type 1 and a Body
  Type 2 character, to show nothing changed for them.
- Things to watch on her: the lacing in her run, the red boot's collar in deep-knee frames (stage B), and the
  right shoulder tails in her still idle with the hand on the hip (stage E).

## 15. Stage G: in game (2026-11-22)

You said "I am home now. go ahead". Details are in `docs/validation.md`, "Derethee gnome female, 1.1.0.5".

- Toolkit sync of 1.1.0.5, applied once with BG3 and the Toolkit closed: the three gnome GR2s new, the usual 17
  LSF files changed, 46 files matching. Backup: `projects/dorothy/toolkit-backup/20261122-112534/`.
- Your Publish Local, 1.1.0.6: the pak matches our build except the Toolkit's own `GUI/metadata.lsf` and
  `meta.lsx`, and it has no top-level `.loca`. The profile entry was raised to 1.1.0.6.
- In game, on a new gnome character, you said: "I can't find anything wrong with what you've created."
- Body Types 1 and 3 weren't reported this time. Their meshes are byte-identical to 1.1.0.3's, which passed on
  both.

**Next: stage H, text**, on request: gnomes in the tooltips, the Mod Manager description (247 of 250 characters
now, so it needs rewording) and the listing. Halflings come after (plan §1: BT3, gnome and halfling release
together).

## 16. Stage H: text (2026-11-22)

You said "go ahead with stage H", then "Instead of 'women' just say 'female'". Details are in `docs/validation.md`,
"Derethee gnome text, 1.1.0.7".

- Tooltips (corset, both boots, bag): "…fitted for Body Types 1 and 3 (humans, elves, half-elves, drow and tieflings)
  and for female gnomes."
- Mod Manager description and mod.io summary, 247 of 250 characters: "Derethee's camp outfit from The Wizard of
  Odd's YouTube shorts: a satin corset, studded denim, ribboned stockings and two pairs of boots. For Body Types 1
  and 2 (humans, elves, half-elves, drow, tieflings) and female gnomes. In the Tutorial Chest." [mine: "studded
  denim" replaces "studded denim vest and shorts" to make room].
- Listing: the Gnome tag, "female gnomes" on the page and in the 1.1 update note, "female half-orcs". Review
  question 11 has a 247-character summary for when halflings join.
- Build 1.1.0.7, synced to the Toolkit. Your Publish Local, 1.1.0.8, audited: only the Toolkit's own two files differ,
  and the tooltips and description are the new text. Profile entry raised to 1.1.0.8.
- In game on 1.1.0.8 you re-checked the other female body types: "they all look correct."
- Next: a look at a tooltip in game; then halflings (plan §1), and the release with Body Type 3 and gnomes together.

