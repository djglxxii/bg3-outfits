# Derethee for female half-orcs: plan and stage A

2026-11-23. You said: "If half-orc is an easy addition let's take care of that". This plan follows the dwarf's
(`dwarf-plan.md`) and the method in the skill's `references/other-bodies.md`. §9 has the questions, each with
the default I'd use. Stage A, which changes no art, is done (§11). Nothing else is modelled until you answer.

Labels on numbers:
- **[measured]**: read today from the local extracts (`reference/game/`) or the repo.
- **[agreed]**: your earlier decisions on Derethee.
- **[doc]**: from `docs/`, the skill or an earlier plan.
- **[mine]**: my proposal or estimate, until you confirm it.

The look that started this: `review/halforc/look.png` (and `-phone`).

## 1. Goal

The Derethee Corset Ensemble gets a sixth fitted body, the half-orc female (prefix `HRC_F`). Body Types 1 and 3,
the gnome, the halfling and the dwarf stay exactly as they are.

**What stays [agreed]:**
- Modules, item UUIDs, templates, localization handles, the bag and the Toolkit identity.
- Camp body and camp shoes, no AC.
- The design and the piece counts.
- One texture set for every body.
- Ribbon tails: the shoulder tails are cloth, the thigh tails skinned in their dropped shape (but see §8 on her
  shoulder spheres).

## 2. Who the half-orc mesh reaches

Half-Orc Female is an equipment race of its own (`eb81b1de-985e-4e3a-8573-5717dc1fa15c`, SharedDev
`EquipmentRacesDev.lsx`), with `DefaultParent` Human Strong Female [measured]. Neither camp race map
(`ARM_Camp_Body`, `ARM_Camp_Shoes`) lists her, so today she falls back to our Body Type 3 meshes [measured].
- **The clothes:** a fitted `HRC_F` is appended to the item's race map, so every female half-orc wears it. The
  builder already appends a fitted race its parent lacks (`race_entries`); it only needed her in `RACES` (§11).
- **The boots:** with no `HRC_F` mesh she keeps wearing Body Type 3's, as now (question 2).
- Male half-orcs (`6dd3db4f…`, `DefaultParent` Human Strong Male) are not touched.
- No companion is a female half-orc, so the test needs a new player character.

## 3. Her body against Body Type 3's

**Her skeleton is Body Type 3's.** Her skeleton has the same 80 bones at the same rest positions, every bone
within 0.04°; only the end bone above the head sits 8 mm lower [measured: both bodies' glTF bind matrices,
`HRC_F_Base.GR2`]. Her joint heights, limb lengths and hide-region heights are therefore Body Type 3's.

**Her body is Body Type 3's mesh reshaped.** Both have 9,359 vertices and 16,068 triangles. 86% of the vertices
keep their index and UV, and `tools/body_map.py HUM_FS HRC_F` pairs 99.59% of them with no triangle turned over
(per-triangle stretch 0.82–1.21 at the 1st and 99th percentiles) [measured]. Only Body Type 1 to Body Type 3
came close (98% paired); the dwarf's map anchored 88.7% with 16 turned [doc].

**Where she differs**, measured along Body Type 3's skin normal at each paired vertex, in mm (+ = she stands out)
[measured]:

| Region | Median | 95% | Most |
| --- | --- | --- | --- |
| Under the bust, ribs | 14.0 | 19.2 | 19.5 |
| Bust | −0.7 | 13.8 (its lower edge) | 16.5 |
| Abs | 3.2 | 12.1 | 14.7 |
| Waist sides | 0.0 | 3.4 | 10.6 |
| Belly below the navel | −1.2 | 1.9 | 5.0 |
| Upper back | 4.1 | 10.3 | 11.3 |
| Lower back | 1.5 | 9.3 | 11.0 |
| Seat | −0.8 | 1.0 | 1.5 |
| Hips, sides | −3.7 | 0.0 | 0.3 |
| Thighs | 0.5 | 5.5 | 7.1 |
| Knees | 1.4 | 7.3 | 8.7 |
| Shins | −1.4 | 2.0 | 3.5 |
| Feet | 0.0 | 0.0 | 0.9 |
| Deltoids | 3.0 | 12.9 | 17.1 |
| Upper arms | 3.3 | 6.6 | 8.9 |

What this means:
- **She is a muscular Body Type 3.** Her breasts are Body Type 3's, but the fold under them is filled in by up to
  19.5 mm of ribcage and muscle. Her abs, upper back and deltoids stand out 11–17 mm. Her hips are a little
  slimmer, and her seat, shins and feet are Body Type 3's.
- **The worst spot is under the bust**, exactly where the corset's lower cup seam and the panel below it sit.
- **Her weights** are Body Type 3's except in the band across the upper chest and shoulders: 249 of 384 vertices
  there differ by more than 0.05, at most 0.21 of a vertex's weight [measured].

## 4. What Larian does on her

Larian gives her her own visual in 272 templates, 82 of them camp clothes (Shadowheart's, Minthara's, Karlach's,
the Patriars' and Refugee sets…) [measured: RootTemplates.lsx and RootTemplatesDev.lsx]. A few share Body Type 3's
visual for one of their parts (`ARM_Camp_Drow`, `ARM_Camp_Rich_G`), but most pieces have a half-orc mesh of their
own.

## 5. The route

**From Body Type 3**, through `map_HUM_FS_HRC_F.npz`, with `tools/refit_to_body.py` running on the finished Body
Type 2 workbench (`dorothy-fs.blend`) [mine]. Her skeleton, joint heights and hide regions are Body Type 3's, so
every check compares her with Body Type 3's tested numbers, and almost every per-body setting carries over
(stocking fold and seam heights, the knee band, Body Type 3's 4 smoothing passes behind the knee).

## 6. A rule for each piece

| Piece | Rule |
| --- | --- |
| Shorts, stockings, garters, frill, belt, belt loops, fly | Carried through the map, the field smoothed in space (8 mm as on Body Type 3), gaps put back (`--body-clear`), halves kept apart |
| Placket, cords, facings, lace | Ride their piece |
| Buttons, studs, buckle, garter clips, bow knots | Rigid, Body Type 3's size: the skeleton is the same and her torso is the same length |
| Garters, ribbons through hardware | Keep their width (`--ribbons`); length follows her body |
| Corset | Question 3: carried first; rebuilt by its own rules if the carry follows her abs or crowds the cups |
| Vest | Carried, then pushed clear of the corset and her back and deltoids |
| Both boots | Question 2 |

## 7. Stages and review points

Each stage ends with renders beside Body Type 3 and the numbers, and waits for your go-ahead. The workbench will
be `reference/game/workbench/dorothy-hrc.blend`.

- **A. Body, map, colliders, loops.** Done (§11).
- **B. Boots.** Nothing to build (answer 2 (a)); done (§12).
- **C. Clothes.** C1 the lower clothes (done, §13); C2 the corset and the vest (done, §14).
- **D. Weights and poses**, from her own body (her shoulder band differs) and her own walk, run and sprint,
  starting from Body Type 3's settings. Done (§15).
- **E. Cloth.** Arm colliders fitted to her by the bulge rule; her vanilla shoulder spheres measured against the
  shoulder tails (§8); thigh tails dropped again on her legs. Done (§16): her shoulder tails ship skinned.
- **F. Export and build.** `HRC_F.glb` for the clothes only, `HRC_F` in the clothes' `bodies`, her collider set,
  the race map checked, the version raised past 1.1.0.17 (the last Publish Local). Done (§17): with her shoulder
  tails skinned, she has no cloth and no collider set; build 1.1.0.18.
- **G. In game**, on a new female half-orc: walking, running, sprinting in combat, sitting, the camp idle, and the
  boots in her sprint. Then a quick look at the other bodies.
- **H. Text.** Tooltips, the Mod Manager summary and the listing add half-orcs. The summary is at 248 of 250
  characters and "and half-orcs" needs about 12 more, so it needs another cut; I'll propose one at H.

## 8. Risks

- **Her shoulder spheres.** Her vanilla collider has shoulder spheres of radius 117 mm (§11), which Body Type 3's
  lacks. A body's vanilla set acts on our cloth as well as our own colliders (1.0.0.11, the thigh tails), so
  her spheres may hold the shoulder tails out off her arm. If they do, the tails can ship skinned in their settled
  shape on her, as the thigh tails do on every body. Stage E measures it.
- **Under the bust.** The fold under her breasts is filled in by up to 19.5 mm, where the cups' lower seam runs.
- **Her sprint** flexes the ankle up 51° (Body Type 3: 16°) and leans the trunk 39° forward (20°) (§11). It is the
  hardest loop on the boots of any body so far, and it bends the waist the most.
- **Smoothing over her abs.** A mean pulls cloth in on a bulge (the refit's note); the clearance push puts it back.
  The shorts' waistband and the corset's lower edge sit on her abs.

## 9. Questions

1. **Route.** From Body Type 3 through `map_HUM_FS_HRC_F.npz` (§5). Default: yes.
2. **Boots.**
   - (a) No half-orc boots: she keeps Body Type 3's, as now. Her feet and shins are Body Type 3's within 0.9
     and 3.5 mm, and in her walk and run neither pair goes into her leg, with lacing crossings like Body Type 3's. Her sprint doesn't:
     the red boots fold into the stocking's front by up to 9.8 mm in 10 of 37 frames, and the lace-up's lacing
     crumples (up to 1,330 crossing pairs, none deeper than 3 mm; Body Type 3's sprint: 172) [measured, §11]. You check
     her sprint in game at G, and I fix it only if it shows.
   - (b) Half-orc boots now: Body Type 3's boots, shape unchanged, re-skinned for her sprint with the dwarf's
     instep averaging (`--upper-smooth`). That adds an `HRC_F.glb` to both boot items.

   Default: (a) [mine], by your rule to change a model only for what shows in game. A sprint lasts a moment, in
   combat, with the camera far away.
3. **The corset.** Her breasts match Body Type 3's, so carry it through the map first, with the cups kept as they
   are. If the carried corset follows her abs or crowds the cups' lower seam, rebuild it by its own rules on her
   (`create_dorothy_corset.py --body=HRC_F --keep-mesh`), as on the dwarf. Default: carry first, and I'll show you
   both if C2 needs the rebuild [mine].
4. **Shoulder tails.** Measured at E against her 117 mm shoulder spheres. If they hold the tails off her arm, ship
   the tails skinned on her in their settled shape. Default: decide at E with the renders [mine].
5. **Release.** Half-orcs join the combined update you planned (Body Type 3, gnomes, halflings, dwarves), and the
   githyanki fit comes next. Default: yes. You publish, only when you ask.
6. **Test character.** A new female half-orc. Default: any.

**Answers (2026-11-23)** [agreed]: "Your defaults are good". So: the route from Body Type 3; boots (a), no
half-orc boots, her sprint fixed only if it shows in game; the corset carried first; the shoulder tails decided at
E; half-orcs join the combined release, githyanki next, and you publish; any new female half-orc to test.

## 10. Notes from preparing this plan

- Extracted locally (ignored): her body and Blender scene (`reference/game/bodies/HRC_F/`), her skeleton and
  Body Type 3's (`reference/game/halforc-look/`), her walk, run, sprint and two idles and Body Type 3's two idles
  (`reference/game/anims/`), and the map `map_HUM_FS_HRC_F.npz`.
- The look's test workbench, `reference/game/workbench/build-dorothy-hrc-look.blend`, is Body Type 3's workbench
  with her body swapped in (named `HUM_FS_NKD_Body_A_Mesh` so the check scripts run on it). It is only for checks;
  it isn't the stage C workbench.

## 11. Stage A results (2026-11-23)

**Builder** (unit tests pass, 79): `RACES["HRC_F"] = "eb81b1de-985e-4e3a-8573-5717dc1fa15c"` in
`bg3outfits/model.py`, and a test that her fitted visual is appended to a parent without her (as
`ARM_Camp_Body`). `python outfit.py reference --bodies HRC_F --blend` extracts her body from SharedDev; the local
manifest lists all eight bodies.

**The map**: §3, rebuilt from the standard extract with the same result (99.59% anchored, 0 turned).

**Her cloth collider** (`HRC_F_NKD_Body_ClothCollider`, `4510b02c-e7b6-7be0-b2f3-f8552a7d7f9e`, in SharedDev's
half-orc female bank) against Body Type 3's (`3a2117ae…`) [measured]. 13 spheres against 14. Radii in metres:

| Sphere | Body Type 3 | Half-orc |
| --- | --- | --- |
| Ankle | 0.115 | 0.100 |
| Knee | 0.120 | 0.120, placed 183 mm away on the same bone |
| Hip twist 1 and 2 (thigh) | 0.120–0.125 | none |
| Hip | 0.165 | 0.200 |
| Root | 0.180 | 0.200 |
| Spine 1 | 0.150 | none |
| Spine 2 | 0.150 | 0.220 |
| Chest | 0.200 | 0.265 |
| Toes | none | 0.090 |
| **Shoulder** | none | **0.117** |

- **She is the first body whose vanilla set has arm spheres.** Each shoulder sphere has a radius of 117 mm,
  centred near the shoulder joint; our fitted shoulder spheres for Body Type 3 have 74.7 mm. §8 and question 4.
- Her torso spheres are larger, and her thigh is one capsule from hip to knee rather than Body Type 3's three
  spheres. The thigh tails ship skinned, so the leg capsules don't touch them in game.
- Sheet: `review/halforc/stageA-colliders.png`.

**Her loops**, sampled every 1/30 s on the shared skeleton [measured]:

| Loop | Knee bend, most | Ankle up, most | Ankle down, most | Thigh swing, most | Trunk forward, mean | Neck forward, mean | Shoulders ahead of the chest, mean |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Body Type 3 walk | 66° | 12° | 35° | 33° | −6° | 17° | −51 mm |
| Half-orc walk | 73° | 14° | 32° | 47° | 3° | 54° | 28 mm |
| Body Type 3 run | 94° | 33° | 24° | 52° | 6° | 25° | 46 mm |
| Half-orc run | 102° | 29° | 36° | 64° | 21° | 59° | 102 mm |
| Body Type 3 sprint | 116° | 16° | 60° | 86° | 20° | 41° | 74 mm |
| Half-orc sprint | 135° | 51° | 41° | 99° | 39° | 75° | 197 mm |
| Body Type 3 still idle | 23° | 6° | — | 23° | −9° | 12° | −47 mm |
| Half-orc still idle | 19° | 10° | 6° | 18° | 1° | 32° | 6 mm |

- **The hunch is real, in her animations.** Every loop holds her head and shoulders further forward than Body
  Type 2's: in the still idle her head is 70 mm in front of her pelvis (Body Type 3: 71 mm behind), and in the
  sprint her shoulders run 197 mm ahead of her chest bone.
- **It isn't what clipped.** On Body Type 3's body, her idle and walk change the outfit's clipping very little
  (the look, `review/halforc/look.png`). The pose checks at D run her own loops.
- **Her sprint is the hardest yet on the boots**: 51° of ankle flex (the dwarf's 49°, Body Type 3's 16°).
- Her arms swing higher in the run and sprint (upper arm 0–55° below level; Body Type 3: 11–76°), and her still
  idle holds them 66–77° below level (Body Type 3: 78–81°). The shoulder tails meet both at E.

**Body Type 3's boots on her body** (`tools/check_dorothy_boot_poses.py`, her loops on the look workbench, Body
Type 2's on its own, every 1/30 s) [measured]. Vertices more than 1.5 mm inside her visible leg and stocking, the
deepest, and the most crossing pairs between and within boot pieces in any frame:

| | Synthetic poses | Walk | Run | Sprint |
| --- | --- | --- | --- | --- |
| Lace-ups, Body Type 3's loops on its body (shipped) | 0; 56 pairs | 0; 37 | 0; 99 | 22 at 4.9 mm in 3 frames; 172 |
| Lace-ups, her loops on her body | 0; 56 | 0; 67 | 0; 52 | 0; 1,330 (the lacing, none deeper than 3 mm) |
| Red boots, Body Type 3's (shipped) | 0; 0 | 0; 0 | 0; 7 | 4 at 2.5 mm in 2 frames; 46 |
| Red boots, hers | 0; 0 | 0; 0 | 0; 0 | 122 at 9.8 mm in 10 of 37 frames; 236 (the upper folding on itself) |

Her walk and run are as clean as Body Type 3's own. Her sprint is not: question 2.

Next, after your answers: **stage B** (nothing to build with default (a)), then **C1, the lower clothes**.

## 12. Stage B: boots (2026-11-23)

Nothing built, by answer 2 (a). She keeps Body Type 3's lace-ups and red boots through DefaultParent, unchanged.
`dorothy-hrc.blend` carries both pairs, rebound to her armature (Body Type 3's weights), for the renders and the
pose checks. Her sprint in them (§11) is for G.

## 13. Stage C1: the lower clothes (2026-11-23)

**The carry** (`tools/refit_to_body.py`, Body Type 3's workbench through `map_HUM_FS_HRC_F.npz`, Body Type 3's
settings: field 8 mm, `--body-clear`, layers, ribbons, rigid parts, carriers; report `review/halforc/stageC-refit.json`)
into `reference/game/workbench/dorothy-hrc.blend`. The boots, which the refit doesn't carry, were rebound to her
armature.

**The buttons were the only fix.** As carried, three button vertices came 0.12 mm under the shorts, with 12 crossing
pairs. Every other layer kept its gap.
1. `tools/seat_rigid_parts.py --parts=DOR_Buttons --on=DOR_Shorts --save`: each button set from Body Type 3's at the
   same point of the same shorts triangle and lifted until no face crosses. Crossings 12 → 0.
2. `tools/keep_layer_clear.py --under=DOR_Shorts --over=DOR_Buttons --rigid=DOR_Buttons --save`: 450 vertices sat
   closer to the shorts than on Body Type 3, by up to 0.38 mm; pushed out by up to 0.35 mm. Smallest gap 0.02 → 0.17
   mm (Body Type 3: 0.25).
- Backup before the seating: `dorothy-hrc-20261123-212747.blend`.

**Against Body Type 3** (`review/halforc/stageC1-measures.json`; the gnome's measuring scripts, whose `bt1`/`bt2`
keys here mean Body Type 3 / half-orc) [measured]. The gap of each piece over the one under it, in mm, Body Type 3 →
half-orc:

| Piece over | min | 5th percentile |
| --- | --- | --- |
| Stockings over body | 0.72 → 0.75 | 2.92 → 3.04 |
| Garters over body | 1.26 → 1.27 | 1.70 → 1.80 |
| Garter clips over stockings | 0.30 → 0.13 | 0.33 → 0.32 |
| Stocking bows over stockings | 0.66 → 0.67 | 1.27 → 1.28 |
| Shorts lace over body | 1.66 → 2.15 | 3.07 → 3.41 |
| Shorts over body | 2.15 → 2.16 | 3.92 → 4.31 |
| Belt over shorts | 1.08 → 1.03 | 1.35 → 1.37 |
| Belt loops over belt / shorts | 0.56 → 0.56 / 0.30 → 0.30 | 0.69 → 0.69 / 0.42 → 0.42 |
| Buckle over belt | 0.30 → 0.19 | 0.43 → 0.44 |
| Buttons over shorts | 0.25 → 0.17 (as carried −0.12) | 0.33 → 0.37 |

- **Nothing has gone under the piece beneath it, and no faces cross.**
  - The garter clips read deeper into their strap (one part 1.9 mm more). A clip wraps its strap, so the reading
    depends on which face is nearest; the rest check finds no crossing.
  - One garter vertex reads as newly under the stocking: the strap's end above the welt, where the nearest face is
    the welt's edge, as on the dwarf.
- **Her abs don't pull the shorts in** (§8): the shorts stand 2.16 mm off her body at the closest (Body Type 3:
  2.15), and their 5th percentile moves out 0.4 mm.
- **Ribbons keep their width; the length follows her** [measured, area ratios]: belt ×1.09 and ×1.03 (her girth),
  garters ×0.995, stocking bows ×1.00–1.02, vest bows ×0.93–1.08. The bow knots don't change (0.0001 mm).
- **One small difference: the back belt loop** (the centre loop, `DOR_Region` 2) came out 7.7 mm across against Body
  Type 2's 9.1, at the same height (24.3 mm against 24.0). The other loops keep their area (×0.998).
  - The dwarf's fix, `layout_dorothy_fly.py --loop-widths`, doesn't run on her: its fly layout stops at the shorts'
    tube walk ("column from 0 breaks at 96"), and her waistband and fly need no layout.
  - I'd leave the loop as it is [mine]: 1.4 mm, on a loop at her back under the vest's hem, by your rule to change a
    model only for what shows in game. If you want it, I'd give the tool a loops-only switch.

**Rest check** (`review/halforc/stageC1-rest-check.json`; `check_dorothy_outfit_poses.py body=HRC_F`, with Body Type
2's fold and seam heights, since her legs and feet are Body Type 3's):
- **Lower clothes:** nothing inside her body, no crossings with it or between pieces, no shin holes, no skin
  exposed. The stocking's fold reaches 7.0 mm below the hidden shins' edge (Body Type 3: 7.1).
- **What's left is C2's:** the corset crosses itself in 8 pairs (the one FAIL), and the vest crosses the studs in 3
  pairs, by 1.6 mm, at her upper chest.
- **Her own body** crosses itself in 50 pairs at rest, all in her toes [measured; the vanilla mesh]. The clothes
  don't reach the feet.

**Her loops, with Body Type 3's weights still on the clothes** (`review/halforc/stageC1-loops.json`; 8 frames each of
her walk, run and sprint on her body, and of Body Type 3's on its own) [measured]. This is for D, which takes the
weights from her body; nothing here was fixed at C1.

| Body Type 3 / her | Walk | Run | Sprint |
| --- | --- | --- | --- |
| Stocking inside the body: most vertices; deepest | 8; 3.3 / 7; 3.4 mm | 38; 15.8 / 52; 23.1 | 66; 30.7 / 167; 49.9 |
| Stocking's fold below the shin mask, least | 4.9 / 4.1 mm | 0.0 / 0.9 | 3.8 / −2.6 |
| Bare shin, most | 0 / 0 mm² | 18 / 51 | 234 / 82 |
| Shorts inside the body: most vertices; deepest | 0 / 0 | 70; 8.4 / 0 | 83; 15.7 / 36; 9.0 |
| Garter straps crossing the shorts, pairs | 0 / 0 | 0 / 0 | 0 / 18 |

- **Her walk is like Body Type 3's.**
- **Her run and sprint push the stocking further into the back of her thigh.**
  - The deepest vertices are on the calf just below the back of the knee, at her sprint's 135° knee bend (Body Type
    2: 116°), where calf and thigh press together.
  - Body Type 3's own sprint does the same, to 30.7 mm, and it passed in game after the knee fix (smoothing 12 → 4
    passes, the Body Type 3 plan §17). Stage D starts from that setting.
- **The hem.** In her sprint the stocking's fold comes 2.6 mm above the shin mask's edge on one leg in two frames,
  but no skin shows in those frames. The most bare shin in any frame is 82 mm² (Body Type 3's sprint: 234).
- **The garters.** In three of her sprint frames the garter straps cross the shorts' leg hem (up to 18 pairs, up to
  4.5 mm deep). Her thigh swings 99° (Body Type 3: 86°). Stage D.

**Review images** (`review/halforc/`):
- `stageC1-lower-refit.png`, and its phone layout `stageC1-lower-refit-phone.png`. Each pair is Body Type 3 (left)
  and her (right), at one camera scale per pair.
- The views: front, three-quarter, side and back; the shorts front, back and side; the inseam from below; the thigh
  bow, garter clip, buckle and belt back.
- The corset and vest are shown as carried (C2).

**Tools changed:** `check_dorothy_outfit_poses.py` knows her body (`body=HRC_F`, Body Type 3's heights). Nothing
else.

Next, after your go-ahead: **C2, the corset and the vest.**
- The corset carried first (answer 3). I check its 8 self-crossings, her underbust (filled in by up to 19.5 mm under
  the cups' lower seam), and how it bridges her abs.
- The vest pushed clear of the corset and of her back and deltoids.
- The studs seated again.

## 14. Stage C2: the upper clothes (2026-11-23)

You said "Go ahead". The candidate workbench is `reference/game/workbench/dorothy-hrc-c2-facings.blend`.
`dorothy-hrc.blend` stays at C1 until you approve. Nothing is weighted or exported.

**The corset as carried (answer 3)** passes the plan's two tests [measured, against Body Type 3]:
- **It doesn't follow her abs.** Over the front panels it stands 4.75 mm off her skin on median (Body Type 3: 4.22),
  with the same spread (5th to 95th percentile 4.05–9.10 mm; Body Type 3: 4.00–9.09). It bridges a little further
  out over her abs rather than taking their shape.
- **It doesn't crowd the cups' lower seam.** The cup cords stand at least 4.48 mm off her skin (Body Type 3: 4.06).
  Over the lower breast the cups stand 5.0 / 6.0 / 12.5 mm at the 5th percentile / median / 95th (Body Type 3: 4.9 /
  5.6 / 12.5).

But the neckline's facing crossed the cup shell at the top of each outer cup, near her armpit (8 pairs, at x ±0.12 m,
z 1.53). The facing is the piping's turn-in, 2–3 mm behind the shell. The refit moves each vertex by the body's field,
and her upper chest changes fast there, so the two drifted through each other.

**Three fixes, each tried on its own workbench** [measured]:

| | Untangle | **Facings ride the shell (chosen)** | Rebuild by the corset's rules |
| --- | --- | --- | --- |
| How | `--untangle=DOR_Corset` in the refit | `--layers=DOR_Corset:7+8` in the refit | `create_dorothy_corset.py --body=HRC_F --keep-mesh` |
| Corset crossings | 0 | 0 | 0 |
| Corset vertices moved from C1 | 63, up to 4.9 mm | 192 (the facings), median 0.15 mm, 0.94 at most | all 3,928, median 6.9 mm, up to 26 |
| Cups over her skin, least | 2.6 mm, at the top edge | 3.93 mm (at their side), as at C1 | 4.0 mm |
| Longest edges under the cups against Body Type 3's | ×1.12 | ×1.12 | ×2.21 (centre panel), ×1.64 (cups' sides) |

- **The untangle** averages the crossing faces with their neighbours until none cross. It squashed the piped roll:
  the top of the cup sank from 5 mm to 2.6 mm over her skin.
- **The rebuild** lays Body Type 3's corset out again by its own rules on her. It needed a Body Type 1 → half-orc map
  (`map_HUM_F_HRC_F.npz`: 96.6% anchored, 1 triangle turned; Body Type 3's was 92% anchored) and her torso limit,
  0.215 m (her torso reaches 0.197 and her arm starts at 0.234 at z 1.53; from 1.54 her armpit joins). Its neckline
  sits 12.8 mm over her nipple (Body Type 3: 11.9). It is clean, but its rule holds the cups' lower seam in the fold
  under each breast, and hers is filled in (§3). So the rows under her inner cups stretch to 2.2× Body Type 3's, and
  the embroidery stretches with them: see the busk close-up in `stageC2-rebuild.png`.
- **Facings riding the shell** [mine]. The refit already carries the vest's facings on the vest. Given the corset's
  facings too, they keep their place behind the shell. Nothing else in the corset changed.

**The candidate is built by:**
1. The refit again, as at C1 but with `--layers=DOR_Shorts:6,DOR_Corset:7+8,DOR_Vest:5,DOR_Belt:2`. Every other piece
   comes out identical to C1's, vertex for vertex. Then C1's steps again: the boots rebound, the buttons seated and
   topped up.
2. The vest pushed clear of the corset, then of its lace (`tools/keep_layer_clear.py`, as on the dwarf). The studs and
   shoulder bows ride with it.
   - Over the corset, 405 vertices sat up to 0.68 mm closer than on Body Type 3. They moved out by up to 0.59 mm.
   - Over the lace, 8 vertices moved 0.10 mm.
3. The studs seated on the vest (`tools/seat_rigid_parts.py`; crossings 9 → 0), then topped up to Body Type 3's gap
   (`keep_layer_clear.py --rigid=DOR_Studs`): the closest stud vertex 0.12 → 0.20 mm (Body Type 3: 0.19).

Backups: `dorothy-hrc-c2-facings-20261123-214620.blend` (the refit, before C1's steps) and
`dorothy-hrc-c2-facings-20261123-214650.blend` (before the studs).

**Against Body Type 3** (`review/halforc/stageC2-measures.json`; its `bt1`/`bt2` keys mean Body Type 3 / half-orc)
[measured]. Smallest gap in mm:

| Layer over | Body Type 3 | Half-orc |
| --- | --- | --- |
| Cups over the skin | 5.00 | 4.98 |
| Centre panel over the skin | 4.00 | 3.89 |
| Side-front over the skin | 4.00 | 3.96 |
| Sides and back over the skin | 4.00 | 3.38 |
| Busk over the skin | 3.91 | 3.90 |
| Piping over the skin | 3.21 | 3.76 |
| Facings over the skin | 2.43 | 2.76 |
| Cup cords over the skin | 4.06 | 4.48 |
| Lace's hidden top over the corset | 1.36 | 1.18 |
| Lace over the skin | 2.50 | 2.45 |
| Vest back over the corset | 3.52 | 3.56 |
| Vest front over the corset | 4.21 | 4.25 |
| Vest facings over the corset | 2.83 | 2.92 |
| Vest facings over the lace | 3.12 | 3.21 |
| Vest over the skin | 3.28 | 3.48 |
| Studs over the vest | 0.19 | 0.20 |
| Back tab over the vest | 0.16 | 0.11 |
| Shoulder bow tails over the vest | 2.98 | 2.84 |
| Shoulder bow tails over the skin | 1.71 | 1.97 |

- **Nothing has gone under the layer beneath it, and nothing crosses**: within or between the upper pieces, with the
  belt, loops and shorts, or with her body.
- The corset's sides come to 3.38 mm off her skin under the arm at the back (Body Type 3: 4.00), where her back
  widens toward the armpit. It's the band's 4 mm less 0.6.
- **Rest check** (`review/halforc/stageC2-rest-check.json`): 0 FAIL. C1's corset FAIL and the vest-and-stud crossings
  are cleared. The 5 WARNs are C1's.
- **Sizes:** studs ×1.00; shoulder-bow knots ×1.00; each shoulder bow's spread ×1.03 across her shoulder (269 → 277 mm
  diagonal).

**The back tab narrowed, like the back belt loop (§13)** [measured]:
- It is 60.6 mm wide against Body Type 3's 69.0, at the same height (14.2 mm against 13.8).
- Her back isn't narrower there: the arc across it between x ±0.05 m is 113 mm (Body Type 3: 108). Her spine groove
  is deeper, 25 mm against 17, and the map packs the surface toward it. So the trim centred on her spine narrows:
  the tab ×0.88, the loop ×0.85.

**Renders** (`review/halforc/`):
- `stageC2-upper-refit.png` and its phone layout `stageC2-upper-refit-phone.png`: Body Type 3 (left) and her (right)
  in each pair. The whole figure; the corset, its side, the side lace and the studs; the vest back, the back tab, the
  shoulder bow and the shoulder from behind; the corset front, the busk close-up and three-quarter. The phone layout
  ends with the busk close-up and the corset front as Body Type 3, carried and rebuilt.
- `stageC2-rebuild.png`: the rebuild beside Body Type 3, for the record.

**Two calls, each with my default** [mine]:
- **The corset:** carried, with its facings riding the shell. The alternative is the rebuild, which stretches the
  embroidery under her cups.
- **The back tab and back belt loop:** leave them as carried, by your rule to change a model only for what shows in
  game: 8 mm and 1.4 mm narrower, centred on her back. The alternative is to put both back to Body Type 3's widths,
  which needs a small switch in a tool for each.

**Tools changed:** `create_dorothy_corset.py` knows her torso limit (`HRC_F` 0.215), for the rebuild. Nothing else;
the facings fix uses the refit's existing `--layers` option.

**Workbenches** (ignored): the candidate `dorothy-hrc-c2-facings.blend`; the alternatives `dorothy-hrc-c2-carry.blend`
(untangled) and `dorothy-hrc-c2-rebuild.blend`, kept until you decide. New map `reference/game/bodies/map_HUM_F_HRC_F.npz`.

Next, after your go-ahead: copy the candidate over `dorothy-hrc.blend` (after a backup), then **stage D**: weights
from her body (her shoulder band differs) and her walk, run and sprint, starting from Body Type 3's settings. D also
takes C1's loop findings: the stocking at the back of her knee in the run and sprint, and the garters against the
shorts' hem in her sprint.

## 15. Stage D: weights and poses (2026-11-23)

You said "Go ahead with stage D". C2 is adopted: `dorothy-hrc-c2-facings.blend` is copied over `dorothy-hrc.blend`,
after a backup (`dorothy-hrc-20261123-preC2.blend`). All fifteen clothing pieces are weighted from her own body
(`tools/skin_dorothy_outfit.py --body=HRC_F`), by Body Type 3's method: garment rules at Body Type 1's places, body
rules through the map (`map_HUM_F_HRC_F.npz`), and weights copied from her skin. They are checked in the test poses
and in her own loops every 0.1 s (`HRC_F_Rig_DFLT_LOCO_*`: walk 23 frames, run 17, sprint 13), with both pairs of
boots. The comparison is Body Type 3 with its shipped weights, in the same test poses and in its own loops every
0.1 s (walk 21, run 16, sprint 13). Nothing is exported.

**Body Type 3's settings, as the plan said**: the shorts' centre back seam smoothed (`_shorts_smooth_fs`), the cup
cord on the corset under it (568 trim vertices), and the default lace drape (none of her 430 lace vertices comes
within 12 mm of the belt at rest, as on Body Type 3).

**Two changes for her** [measured; mine]. Each was tried on a copy of the workbench, with the test poses and all
three loops.

1. **Each shoulder-bow knot takes the vest's weights under its own centre** (the gnome's rule, also used by the
   halfling and the dwarf). On Body Type 3's shared centre (Chest_M 0.82, Neck_M 0.18 on her), her bigger shoulders
   took the knots and loops in when her arms swung. Per side: Scapula 0.47, Chest 0.42, Neck 0.10.

   | Shoulder bows | Body Type 3 (shipped) | Her, shared knot | **Her, knot per side** |
   | --- | --- | --- | --- |
   | Inside her body, walk: most vertices; deepest | 38; 4.9 mm | 255; 11.8 | **1; 1.7** |
   | Run | 802; 26.0 | 117; 8.8 | **none** |
   | Sprint | 342; 9.3 | 628; 20.7 | **7; 4.0** |
   | Crossing the vest, most pairs: walk / run / sprint | 175 / 262 / 290 | 208 / 314 / 196 | **54 / 16 / 75** |
   | Crossing itself, sprint | 0 | 34 | **0** |

   The test poses don't change, arms-up-100 included: each knot still moves as one piece.
   - What is left is the tails: in her sprint, 7 tail vertices up to 4.0 mm in, and no knot or loop. The tails are
     cloth past the pin in game (stage E).
   - **Body Type 3 does this too, in its own run.** At 1.4 s its knot and loops go into the left shoulder: 193 knot
     and 429 loop vertices, up to 19.6 mm. Its sprint reaches 8.2 mm. It passed in game ("almost perfect"; the one
     thing you saw was the stocking behind the knee), so I'd leave Body Type 3 as shipped [mine]. The same rule would
     clear it if you ever see the knot sink in its run.
   - In `stageD-changes.png` the knot sinks into her shoulder in the sprint with the shared weights. On its own
     side's weights it rides on top.
   - Seen from behind in the sprint, her raised deltoid hides most of the knot (`stageD-gait.png`). The view from the
     front shows all of it.

2. **The stockings' knee is smoothed 1 pass instead of Body Type 3's 4.** Her sprint bends the knee 135° (Body Type
   2's: 116°). With 4 passes, more skin showed behind her knee than behind Body Type 3's in its own loops. The table
   gives the bare skin behind the knees, in mm², both knees together: the most in any frame, then the mean.

   | Passes | Walk | Run | Sprint | Stocking self-crossings in the loops (walk / run / sprint, most) | Walk test pose |
   | --- | --- | --- | --- | --- | --- |
   | Body Type 3, 4 (shipped, passed in game) | 3,428; 1,244 | 5,830; 3,062 | 5,482; 4,136 | 55 / 126 / 187 | clean |
   | Her, 4 | 4,937; 1,711 | 7,446; 4,221 | 9,228; 6,334 | 65 / 166 / 283 | clean |
   | Her, 2 | 3,987; 1,336 | 4,606; 3,002 | 6,556; 4,404 | 71 / 174 / 290 | clean |
   | **Her, 1** | **3,180; 1,158** | **4,338; 2,585** | **5,579; 3,701** | **73 / 179 / 291** | **clean** |
   | Her, 0 | 3,180; 1,124 | 4,074; 2,480 | 5,337; 3,251 | 88 / 186 / 293 | 21 pairs |

   - With 1 pass she shows about what Body Type 3 does, which passed in game after its knee fix (the Body Type 3
     plan §17). With 4 her sprint showed 1.7 times Body Type 3's worst frame, and her run 1.3 times.
   - The cost is a few more folds inside the knee crease, 3–12%, as on the halfling.
   - With 0 passes the stocking folds above the back of the knee in the walk test pose (21 pairs), the v1 lesson.
     So 1 pass is the least that keeps the walk clean. In the stride test pose the pieces cross themselves in 62
     pairs (Body Type 3: 54); leg-back stays clean.

The other bodies weigh exactly as before. Body Types 1 and 3, the gnome, the halfling and the dwarf were each
re-skinned with today's script on a copy: 22 pieces each, largest difference 0.000000.

**Test poses, Body Type 3 / half-orc** (`review/halforc/stageD-poses-bt2.json`, `stageD-poses.json`). Inside means
vertices more than 1.5 mm inside the visible body (deepest mm). Then come crossings with the body, between pieces and
within one piece, and the body's own crossings. Poses not listed are clean on both.

| Pose | Inside | Body x | Pieces x | Self x | Body self |
| --- | --- | --- | --- | --- | --- |
| walk | 0 / 0 | 6 / 4 | 0 / 0 | 0 / 0 | 54 / 50 |
| stride | 6 (2.4) / 3 (2.7) | 174 / 164 | 0 / 0 | 54 / 62 | 71 / 68 |
| sit | 102 (12.1) / 98 (10.7) | 986 / 968 | 3 / 24 | 472 / 492 | 158 / 157 |
| arms-raised | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 16 | 54 / 50 |
| pelvis-tilt | 0 / 0 | 0 / 0 | 0 / 0 | 3 / 0 | 54 / 50 |
| pelvis-twist | 0 / 0 | 0 / 0 | 0 / 0 | 51 / 45 | 54 / 50 |
| contrapposto | 0 / 0 | 0 / 0 | 11 / 11 | 27 / 33 | 55 / 50 |
| arms-up-100 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 4 | 54 / 50 |
| arms-forward-90 | 39 (7.1) / 37 (5.3) | 170 / 138 | 0 / 0 | 0 / 0 | 307 / 308 |
| bend-forward-36 | 0 / 0 | 0 / 0 | 0 / 0 | 7 / 14 | 54 / 50 |
| crouch | 214 (34.1) / 181 (32.9) | 954 / 974 | 15 / 41 | 541 / 549 | 138 / 138 |
| kneel | 266 (49.8) / 242 (48.9) | 1113 / 1080 | 203 / 238 | 578 / 541 | 136 / 129 |
| ankle-up-25 / ankle-down-30 | 0 / 0 | 10 / 10 | 0 / 0 | 0 / 0 | 54 / 50 |
| ankle-roll-15 | 0 / 0 | 4 / 2 | 0 / 0 | 0 / 0 | 54 / 50 |

- Her test poses are Body Type 3's, within a few pairs.
- In arms-raised her vest folds on itself at the back of the right armhole (16 pairs; arms-up-100: 4). It is the
  place where the dwarf's vest folds when her arm presses it. The render looks like Body Type 3's.
- In sit, crouch and kneel the extra pairs are the frill against the shorts at the front of the leg hem, up to
  0.8 mm deep.

**Her loops against Body Type 3's** (`review/halforc/stageD-walk.json`, `-run.json`, `-sprint.json`;
Body Type 3's are `stageD-bt2-*.json`) [measured]:

| Body Type 3 / her | Walk | Run | Sprint |
| --- | --- | --- | --- |
| Bare skin behind the knees, most in a frame (mm²) | 3,428 / 3,180 | 5,830 / 4,338 | 5,482 / 5,579 |
| Shoulder bows inside the body: most; deepest | 38; 4.9 / 1; 1.7 | 802; 26.0 / none | 342; 9.3 / 7; 4.0 |
| Vest inside the body under the arm: most; deepest | 101; 16.8 / 85; 17.7 | 81; 16.8 / 51; 17.2 | 87; 13.3 / 33; 12.4 |
| Corset inside the body under the arm | 25; 5.7 / 20; 5.8 | 17; 5.4 / 13; 5.3 | 11; 3.3 / none |
| Shorts inside the body | 1; 1.7 / none | 35; 7.0 / 9; 5.2 | 124; 14.5 / 60; 9.1 |
| Stocking in the knee crease: most; deepest | 8; 3.3 / 11; 4.9 | 38; 15.3 / 40; 23.7 | 99; 40.4 / 154; 49.9 |
| Garters crossing the shorts, frames; most pairs | none / none | none / none | 1; 12 / 4; 18 |
| Studs crossing the vest, frames; most pairs | none / none | 3; 2 / 5; 3 | 2; 2 / 9; 11 |
| Cup cord touching the corset, frames; most pairs | none / 12; 8 | none / 5; 8 | none / 11; 22 |

**What is left, and why I'd leave it** [mine]:
- **The vest and corset at the side under the arm.** Her hanging arm presses into the side of the vest and corset
  in every walk frame (x ±0.19, z 1.47–1.50 at rest), as Body Type 3's does: up to 85 vertices, 17.7 mm (Body Type
  2: 101, 16.8). It is under her arm, and Body Type 3 passed in game with it.
- **The cup cord at the cleavage.** It rests on the corset by design, 0.06 mm off it at rest on both bodies. In her
  loops it comes to 0.01 mm (Body Type 3: 0.04), and the check counts the touching faces as crossings: up to 22
  pairs in the sprint, at the inner top of the right cup. Nothing that thin can show.
- **The studs at the upper vest front.** In the run and sprint (up to 11 pairs, 2.5 mm), near her shoulder (x −0.13,
  z 1.56 at rest), where the vest bends as her arm swings. The halfling's were 35 pairs, 2.5 mm, and passed in
  game; the dwarf's 92, 5.4 mm.
- **The garters at the shorts' leg hem in the sprint.** 4 of 13 frames, up to 18 pairs, 6.0 mm, at the front of each
  thigh, where the strap runs up under the hem and frill (Body Type 3: 1 frame, 12 pairs, 4.1 mm; the dwarf: 58
  pairs, 4.7 mm). Her thigh swings 99° (Body Type 3: 86°). The strap goes under the frill there
  (`stageD-gait.png`, legs).
- **The stocking in the knee crease** goes into the crease as on every body: sprint 154 vertices, up to 49.9 mm
  (Body Type 3: 99, 40.4; the dwarf: 167, 45.2). The crease is closed in those frames.
- **The stocking hem at the ankle** (C1's item). In three sprint frames the hem comes up to 2.6 mm above the shin
  mask's edge on one leg, but no skin shows in those frames. The worst gap in any frame is 66 mm², at the back of
  the ankle (Body Type 3's sprint: 145). Both pairs of boots cover the ankle.
- **Her body crosses itself** 224–262 times in the loops (Body Type 3: 215–1,174), in her hands and toes.

**Boots:** her loops in both pairs give exactly stage A's picture, and the stockings' new weights change no boot
number (`review/halforc/stageD-boot-poses.json`, `stageD-red-boot-poses.json`):
- Lace-ups: nothing inside her leg or stocking in any frame. Up to 1,342 crossing pairs in the sprint: the lacing
  folding as her ankle flexes 51° (stage A: 1,330).
- Red boots: in 4 of 12 sprint frames the upper folds into the stocking's front, up to 98 vertices, 7.3 mm (stage
  A, every 1/30 s: 122 at 9.8 mm).
- Both are for stage G, by answer 2 (a).

**Rest check:** 0 FAIL, the same 5 WARN (in `stageD-poses.json`).

**Renders** (`review/halforc/`, each with a `-phone` layout):
- `stageD-poses-worst.png`: Body Type 3 | half-orc in the test poses. The views are the armhole from behind with the
  arms raised, the armpit, the shoulder bow with the arms raised and up, the knee and hip crease in stride, the hip
  crease in sit and crouch, kneel, the crotch in contrapposto, the cleavage bent forward, and the buckle twisted.
- `stageD-gait.png`: Body Type 3 | half-orc at the same point in each loop (her loops are longer, so the times are
  scaled), except the knees, which show each body's worst frame for the left knee. The views are the shoulder bow
  in the walk and sprint, the back of the knee in the walk, run and sprint, the legs in the sprint, and the waist in
  the sprint, front and side. The waist views turn with her spine.
- `stageD-changes.png`: Body Type 3's settings | hers on her: the shoulder bow in the walk and sprint, and the back of
  the knee in the walk, run and sprint.

**Tools changed** (unit tests pass, 79):
- `skin_dorothy_outfit.py`:
  - `--body=HRC_F` takes Body Type 3's settings, a knot per side and 1 stocking pass.
  - New trial option `--knot-per-side`.
  - The other bodies' weights are unchanged.
- `render_dorothy_poses.py`: her boots are Body Type 3's (targets and frame), and the right armhole from behind
  with the arms raised.

**Backups:**
- `dorothy-hrc-20261123-preC2.blend`: C1
- `dorothy-hrc-20261123-pre-skin.blend`: C2 adopted, before any weights
- `dorothy-hrc-20261123-d1.blend`: Body Type 3's settings

The trial workbenches are deleted. The C2 alternatives (`dorothy-hrc-c2-carry.blend`, `dorothy-hrc-c2-rebuild.blend`)
are kept until the half-orc ships.

Next, after your go-ahead: **stage E, cloth** (§7):
- arm colliders fitted to her by the bulge rule
- her vanilla shoulder spheres (117 mm) against the shoulder tails
- the thigh tails dropped again on her legs

## 16. Stage E: cloth (2026-11-23)

You said "Go ahead". This stage did four things:
- fitted her arm and leg colliders;
- dropped the thigh tails again on her own legs, saved in `dorothy-hrc.blend`;
- previewed her shoulder tails as cloth against her vanilla set, which decided question 4: on her they ship
  skinned;
- compared two skinned shapes for them, and checked every pose again.

Nothing is exported or built.

**Review images** (`review/halforc/`, each with a `-phone` layout):
- `stageE-shoulder-tails.png`: the shoulder tails in the cloth preview. The columns are:
  1. Body Type 3 as shipped (cloth)
  2. the half-orc as cloth, with her vanilla set
  3. hers skinned in the carried shape (my default)
  4. hers skinned in the shape baked in her idle (the alternative)

  The rows are her still idle (left shoulder from the front; right shoulder from the front, side and back), the
  stand-in idle from the side, the rest pose, and the moves: walking, arms raised to the side, coming down, and
  arms forward with the elbows bent.
- `stageE-shoulder-closeups.png`: the two skinned shapes up close: carried | baked. The views are the left bow in
  her still idle (front, back), and the right bow at rest, with the arms up 100° and forward 90°.
- `stageE-thigh-tails.png`: the thigh tails. The columns are Body Type 3 as shipped, hers as carried (A) and hers
  dropped again (B, saved).
- `stageE-colliders.png`: Body Type 3 and the half-orc at rest, each with its own vanilla set and Dorothy's arm
  colliders.
- `stageE-cloth*.json`: the preview's numbers:
  - `stageE-cloth.json`: hers as cloth, three sets
  - `stageE-cloth-bt2.json`: Body Type 3
  - `stageE-cloth-carried.json` and `stageE-cloth-baked.json`: the two skinned shapes
- `stageE-poses.json`, `-walk`, `-run`, `-sprint`, `-boot-poses`, `-red-boot-poses`: the checks after the drop
  (the carried shape).
- `stageE-baked-poses.json`: the test poses with the baked shape.

**Colliders** (`tools/fit_dorothy_colliders.py body=HRC_F pad=3 bulge_mm=8`). Radii in mm, pad included, both
sides alike:

| Sphere | Body Type 3 (shipped) | Dwarf | Half-orc |
| --- | --- | --- | --- |
| Shoulder | 74.7 | 75.0 / 75.2 | **76.5** (as fitted 76.1) |
| Elbow | 59.1 | 58.2 / 58.1 | 58.1 |
| Wrist | 33.1 | 37.1 / 37.2 | 34.5 |
| Hip / knee / ankle (legs, for the drop only) | - | - | 116.7 / 72.9 / 44.1 |

- The bulge rule grows her shoulder only 0.4 mm (76.1 to 76.5): her deltoid stands just past the rule's 8 mm
  out of the fitted sphere, where Body Type 3's and the dwarf's stand about 11.6 mm out (the tool's notes).
- With the carried default (below), her arm set isn't shipped: she has no cloth, and the builder refuses a
  collider set for a body without cloth. It served the preview and the baked alternative.

**Her vanilla set** (`HRC_F_NKD_Body_ClothCollider`, §11) is the first with arm spheres. They are 117 mm at each
shoulder, linked into one capsule across the back (`stageE-colliders.png`), with a 265 mm chest sphere.
- The game applies a body's set to a mod's cloth (1.0.0.11, the thigh tails' upside-down L). It can't be turned
  off from the mod.
- In the stand-in idle, before the cloth moves, 138 of the 140 free shoulder tail vertices lie inside it, up to
  50.6 mm deep (46.6 at rest). Body Type 3's set stays 66.8 mm clear of them.
- In the preview it throws a tail out and crumples it in every pose (column 2): off the skin at the median, 27.1 mm
  in the stand-in idle and 30.1 in her still idle (p95 up to 75 mm), against 6.9 and 6.3 with her arm set
  alone.
- So, by question 4's rule, **her shoulder tails ship skinned**, as every body's thigh tails do.

**Shoulder tails** (`tools/preview_dorothy_cloth.py body=HRC_F`; the skinned shapes with the new `skinned=`,
so they move with their skin). Free vertices more than 1 mm inside the body, and how far they stand off the skin,
p5 / median / p95 in mm:

| | Body Type 3, shipped (cloth) | Hers as cloth, her arms only | Hers as cloth, with her vanilla set | **Hers skinned, carried (default)** | Hers skinned, baked |
| --- | --- | --- | --- | --- | --- |
| Off the skin, stand-in idle | 6.4 / 11.0 / 21.5 | 3.2 / 6.9 / 24.0 | 5.8 / 27.1 / 70.4 | **7.9 / 11.7 / 24.5** | 3.1 / 6.2 / 19.8 |
| Off the skin, still idle | 6.1 / 9.2 / 20.6 | 3.1 / 6.3 / 23.6 | 4.2 / 30.1 / 75.1 | **7.9 / 11.7 / 24.4** | 3.0 / 6.2 / 20.2 |
| Inside her in the moves | none (deepest 0.7) | raised to the side: 7 vertices, 2.2 mm, 4 frames; forward: 9, 5.5 mm, 4 frames | none | **none** | none |

The two skinned shapes:
- **Carried (default).** The shape the tails have on every body's mesh, carried to her at C2, with the weights
  from stage D. It lies along the skin, so it follows the skin smoothly in every pose. In her idle it sits as far
  off the skin as Body Type 3's cloth does in the preview (median 11.7 against 11.0 mm). Nothing changes: every
  test pose, every loop frame and both boots give exactly stage D's numbers.
  - The cost: the skin over the top of her shoulder stretches about 20% from the rest pose to her idle, and the
    tails stretch with it (p95 19.5%). In game, cloth keeps the hanging ends at their own length, so on her they
    reach a little further down the arm than on the other bodies.
- **Baked (the alternative,** `reference/game/workbench/dorothy-hrc-shouldertails-baked.blend`). Here Blender's
  cloth hangs the tails in her still idle at their own length, as the game's cloth does on the other bodies.
  - In her idle they lie closer to the skin than any cloth (median 6.2 mm).
  - Away from her idle, the skin carries the hanging shape into small folds at the tail ends: at rest, and with
    the arms forward (`stageE-shoulder-closeups.png`). I tried three bending stiffnesses (Blender's 0.5, then 5 and
    20); 20 folds least, and that is the one kept.
  - Her two right tails touch each other with the arms up 100° (12 crossing pairs). Every other check matches
    stage D.
  - How: the cloth starts at rest, the rig moves into the idle over 30 frames [mine] and holds it, and the shape
    is carried back to rest through each vertex's own skin. The re-skin then shifts it, so I ran three rounds
    of bake and re-skin; after the third, the re-skin moves the idle shape at most 0.94 mm (p95 0.20).
- Why the carried shape is my default [mine]: a hanging shape is right in one pose. On the shoulder the skin
  stretches and folds as the arm moves, and a shape that lies on it follows it; a hanging one creases. The thigh
  tails don't have this problem, because the skin under them hardly changes.

**Thigh tails** (`tools/bake_dorothy_thigh_tails.py body=HRC_F`, against her leg set). They hang standing off the
stocking, in mm: the median in each band below the knot, then over the whole tail.

| | 0-4 cm | 4-8 cm | 8-12 cm | 12-20 cm | All: median / p95 / max |
| --- | --- | --- | --- | --- | --- |
| Body Type 3, shipped (dropped) | 4.1 | 12.0 | 22.7 | 36.4 | 25.7 / 52.5 / 62.1 |
| Half-orc, A: carried | 4.1 | 11.8 | 21.8 | 35.3 | 25.1 / 51.9 / 61.7 |
| **Half-orc, B: dropped again (saved)** | 4.4 | 11.3 | 20.4 | 33.1 | **23.4 / 49.0 / 57.2** |

- **The drop changes them little.** No vertex moves more than 7.2 mm, and B sits just inside Body Type 3's
  shipped tails. In the renders, A and B are hard to tell apart. I saved B, by the plan's rule, and kept A in a
  backup.
- **It is settled.** 300 frames gives the same numbers as 150, within 0.1 mm.
- **UVs.** No tail edge changes length by more than 0.45%. I'd keep the UVs as they are [mine]. Tail texel
  density is 1.08 of the piece's median, unchanged.
- **Her vanilla leg capsules** hold 98 of the 240 free tail vertices, up to 17.3 mm deep (the dwarf's: 176). The
  fitted leg capsules stay at least 19.0 mm clear.

**Poses** (the carried default): all test poses, every sampled frame of her walk, run and sprint, and both boot
pairs give exactly stage D's numbers. The rest check gives 0 FAIL and the same 5 WARN.

**Tools changed** (unit tests pass, 79):
- `preview_dorothy_cloth.py`:
  - her vanilla set, from SharedDev;
  - the vanilla sphere names are prefixed in the "game" set (hers clashed with Dorothy's `Shoulder_L/R`);
  - new `skinned=`, which previews tails that move with their skin.
- `bake_dorothy_thigh_tails.py`: new `tails=shoulder` (with self-collision), `anim_idle=` (settle in a game pose,
  carried back to rest), `start_from=` and `bending=`. The thigh tails bake as before.
- `render_dorothy_poses.py`: the right shoulder bow, mirrored (`bowR-*`, only when named).

**Workbench:**
- `dorothy-hrc.blend`: the carried shoulder tails and thigh tails B, with stage D's weights.
- `dorothy-hrc-shouldertails-baked.blend`: the baked alternative.
- `dorothy-hrc-20261123-pre-thightails.blend`: thigh tails A.
- `build-dorothy-hrc-arms-colliders.json` (grown), `-asfitted.json` and `build-dorothy-hrc-legs-colliders.json`.

**Two calls, each with my default** [mine]:
- **Shoulder tails:** skinned in the carried shape. The alternative is the shape baked in her idle: closer to her
  arm in the idle, at the cost of small folds at the tail ends as she moves. Either way they are skinned; as cloth,
  her own vanilla set throws them out.
- **Thigh tails:** B, dropped again (saved). The alternative is A, carried, which is almost the same.

Next, after your go-ahead: **stage F, export and build**:
- `art/mesh/HRC_F.glb` for the clothes only, with no cloth mesh: `tools/export_dorothy.py --body HRC_F` keeps the
  shoulder tails in the joined mesh, skinned.
- `HRC_F` in the clothes' `bodies`, and no half-orc entry in `art/cloth_collider.json`.
- the race map checked, and the version raised past 1.1.0.17.
- then the checks: UVs unmoved, `check_garment.py` with no FAIL in the export scene, the build, the unit tests,
  and the smoke test if packaging changes.

Nothing goes to the Toolkit until you say.

## 17. Stage F: export and build (2026-11-23)

You said "go ahead with stage F", which kept my two stage E defaults: the shoulder tails skinned in the carried
shape, and thigh tails B. The clothes now have a half-orc mesh, and the bundle builds under version 1.1.0.18.
Nothing is synced to the Toolkit, deployed or committed.

**Export** (`tools/export_dorothy.py --item outfit --body HRC_F`, from `dorothy-hrc.blend`). The boots have no
half-orc mesh (answer 2 (a)): she wears Body Type 3's through DefaultParent.

| Mesh | Vertices / triangles | Bones | Texels per metre at 2048 |
| --- | --- | --- | --- |
| Clothes, shoulder tails included | 29,980 / 54,388 | 80 | 1675 (Body Type 3: 1678) |
| Body Type 3: clothes + shoulder tails (cloth) | 29,560 + 420 / 53,748 + 640 | 80 | 1678 / 2006 |

- **One mesh, no cloth.** Her shoulder tails stay in the joined mesh, skinned, as the thigh tails do, so her counts
  are exactly Body Type 3's two meshes together. The mesh has no vertex colour (only a Cloth mesh carries one).
- **80 bones**, as Body Type 3's: her skeleton is Body Type 3's, which has no Shoulder_Twist bones.
- **`check_garment.py`, export scene: no FAIL**, and the same kinds of warning as Body Type 3
  (`dorothy-outfit/review/export-check-HRC_F.json`):
  - UV overlaps: the mirrored halves share texels.
  - UV winding by side: 2,058 (Body Type 3: 2,048). No UV is folded.
  - Faces toward the body: 2,613 (Body Type 3: 2,576 on its clothes, with the tails a separate mesh). These are
    the rolled rims and inner layers.
  - Edge length: 95% of edges under 15.1 mm (Body Type 3: 15.0).
- **No UV moved.** Each triangle's three UV corners, compared as a set with Body Type 1's two meshes together,
  match except n-gons split along the other diagonal: 14 triangles, with the same corners and the same UV area
  (against Body Type 3: 8). One texture set serves all six bodies.
- **The other bodies are untouched.** All fifteen other `.glb` files are byte-for-byte unchanged.

**Manifests and colliders:**
- `dorothy-outfit/outfit.json`: `"bodies"` gains `HRC_F`. The boots' manifests are unchanged. The descriptions
  wait for stage H.
- `art/cloth_collider.json`: no half-orc set; the builder refuses a collider set for a body without cloth. Its
  note now says why she has none. The other five sets are unchanged.
- `tools/export_dorothy.py`: no Cloth mesh for `HRC_F` (`CLOTH`), with a docstring paragraph.
- `bundle.json`: version 1.1.0.16 -> 1.1.0.18 [mine]. The Toolkit's Publish Local made 1.1.0.17, so the Mod
  Manager will show this build as new.

**Build** (`python outfit.py build dorothy`): 68.3 MB, 74 files (the dwarf's build, 1.1.0.13: 67.1 MB,
73). The half-orc adds only her clothes' GR2.

**Generated banks** (`src/`):
- The clothes have an HRC_F visual beside the other five: one object, no cloth mapping and no collider.
- Its material uses the same four textures as Body Type 1's.
- **Race map:** the clothes' root template keeps its parent's map (`ARM_Camp_Body`, 14 races) with our visuals
  at the five fitted races, and adds Half-Orc Female (`eb81b1de-...`), which the parent lacks, pointing to her
  visual. The parent's 4 `ParentRace` entries are kept. The two boots' maps are as before, with no half-orc entry,
  so she keeps Body Type 3's boots.
- **Toolkit dry run** (nothing written): her GR2 new; `GUI/metadata.lsf` and 16 other LSF files changed; 55 files
  match, every other mesh and texture among them. The meta's version reads 1.1.0.18.

**Tools changed** (unit tests pass, 79; no builder or packaging code changed, so no smoke test):
- `tools/export_dorothy.py`: no Cloth mesh for the half-orc.

**Not yet:**
- Nothing has been seen in game. These checks are not evidence of fit there.
- `dist/` holds this build. Stage G syncs it to the Toolkit, and you run Publish Local.

**Next: stage G, in game**, after your go-ahead:
- Toolkit dry run, then `--apply`, with BG3 and the Toolkit closed.
- You run Publish Local (it will make 1.1.0.19). I audit the pak and raise the profile entry.
- You test on a new female half-orc (answer 6), then a quick look at the other bodies.
- Things to watch on her:
  - the shoulder tails, skinned for the first time. In her idle they reach a little further down the arm than
    the cloth tails on the other bodies (stage E). Also watch them with the arms raised and in the sprint.
  - the bows' knots and loops in the sprint, now with a knot per side (stage D)
  - the back of the stocking at the thigh and the knee in the sprint (stage D: about what Body Type 3 shows)
  - both boots in her sprint: the lace-ups' lacing and the red boots' upper against the stocking (stages A and D,
    answer 2 (a): fixed only if it shows)
  - the corset over her abs, and the narrower back belt loop and tab (stages C1 and C2)

## 18. Stage G: in game (2026-11-23)

You said "Go ahead". Details are in `docs/validation.md`, "Derethee half-orc female, 1.1.0.18".

- **Toolkit sync**, with BG3 and the Toolkit closed: her clothes' GR2 new, `GUI/metadata.lsf` and 16 other LSF
  files changed. A second dry run: 73 files match. Backup: `projects/dorothy/toolkit-backup/20261123-224531/`.
- **Your Publish Local, 1.1.0.19** (2026-11-24): the pak matches our build except the Toolkit's own
  `GUI/metadata.lsf` and `meta.lsx`, and it has no top-level `.loca`. Her clothes' mesh is in it.
- **The profile:** at 05:06 it lost Derethee and six other mods (39 entries -> 32), from outside this workshop.
  The raise found no entry to raise and wrote nothing. You said "I'll do it in game": you enable Derethee in the
  game's Mod Manager, and I leave the profile alone.
- **In game, 1.1.0.19** (your screenshot, 2026-11-24): she wore Body Type 3's clothes, clipping at the abs and
  knees. The game never read her mesh. Her race falls back to Human Strong Female (`DefaultParent`) unless the
  item's `ParentRace` map lists her with no parent, and every vanilla template that dresses her does. The builder
  had added her visual but not that entry.
- **Fix, 1.1.0.20:** the builder now gives every fitted race with a default parent that entry
  (`bg3outfits/generate.py`, `race_entries`). The clothes' template lists her there; the boots are unchanged.
  Unit tests (79) and the smoke test pass. Synced to the Toolkit (backup `toolkit-backup/20261124-052710/`).
  Your Publish Local, 1.1.0.21: the pak matches our build as before, and its clothes template lists her with no
  parent. The profile entry was raised from 1.1.0.19 to 1.1.0.21. Next: the test again.

## 19. Stage G: the neckline over her areola (2026-11-24)

**In game, 1.1.0.21** (your screenshot): her clothes fit now. The corset sat too low and showed a little of each
nipple at the outer top of both cups.

**Cause [measured].** Her nipple is covered: the cup edge sits 15-33 mm above it in these poses (Body Type 3's
11.9 mm, §14). What shows is the areola painted on her body. Her body mask (`HRC_F_NKD_Body_A_MSK`, blue channel, also in
green) paints a soft disc about 40 mm across, peaking at 123/255. Body Type 3's mask has no such disc; its green
shows only a small nipple. Extracts are in `reference/game/vanilla-tex/bodies/` (ignored).

How far the cup edge would have to rise to hide it, worst of rest, both idles and the walk, at a third / half /
three quarters of the disc's peak:

| view | now | candidate |
|---|---|---|
| front | 11 / 7.5 / 3 mm | 0 / 0 / 0 |
| 20° above | 17.5 / 12 / 7 mm | 0 / 0 / 0 |
| 35° above | 23 / 14.5 / 11 mm | 3 / 0 / 0 (0.02% of the disc) |
| 30° to the side, 20° above | 24 / 21 / 12 mm | 5 / 0 / 0 (0.11%) |

**Method.** A new tool, `tools/raise_dorothy_neckline.py`, raises the top of the cups, not the whole corset. The
corset's rule rebuild was not used: under her filled underbust it stretched the embroidery 2.2x (§14).
- Lift 12 mm [mine], flat over shell columns 12-20 (the outer half of each cup), fading to nothing by columns 6 and
  27 [mine]. The busk, the centre front, the side seams and the back don't move. It is mirrored.
- Rows 0-12 (neckline to cup seam) are re-placed along each column by arc length, at the old distance from her
  skin or more. The piping, facing and cords ride the shell. Each cord keeps max(old gap, 0.3 mm) over the shell
  (0.3 = the corset creator's `CORD_GAP`).
- The vest is pushed clear of the raised cups to 2.9 mm (her vest facings sat 2.92 mm over the corset at C2), with
  the studs and vest bows riding along (studs rigid). 14 vest vertices needed it; with the smoothing 92 moved,
  up to 1.13 mm. The bows did not move.
- Then the clothes were re-skinned for her (`skin_dorothy_outfit.py --body=HRC_F`). Only the corset's weights
  change (834 vertices, at most 0.045); every other piece's weights are identical.

**Candidate** `reference/game/workbench/dorothy-hrc-neck-skin.blend` (the lift alone:
`dorothy-hrc-neck-test.blend`). `dorothy-hrc.blend` is untouched.
- Shell: 480 vertices moved, up to 17.3 mm; 625 piping, facing and cord vertices with it. Columns stretch up to
  x1.116 (the cup is taller); the most any one row stretches against its column is x1.027.
- Least distance from her skin 4.98 -> 4.99 mm (median 5.56 -> 5.72). Corset self-crossings at rest 0 -> 0.
- Neckline height at rest: column 12 1534 -> 1546 mm, 16 1535 -> 1547, 20 1539 -> 1551, 24 1537 -> 1542, 28 unchanged.
- Studs 4.4 mm from the corset (5.3 before), vest 2.7 mm at its nearest; no crossings.
- Pose check against stage E: 0 FAIL and the same 5 WARN. The corset crosses itself less in motion: test poses
  8 -> 0, walk 76 -> 0, run 28 -> 0, sprint 138 -> 8. Vest x Studs: run 15 -> 0, sprint 49 -> 9. Nothing else changes.

Sheet: `review/halforc/stageG-neckline.png` (textured idle, front / 20° above / side; her disc in magenta in the walk;
the numbers). What is left is a sliver of the disc's faint rim at the vest edge, seen only from above and to the side.

**Choice.** Default: adopt the 12 mm candidate. Alternative [mine]: raise about 5 mm more to hide the faint rim
from steep angles too; not built.

Next, on your go-ahead: adopt it over `dorothy-hrc.blend` (backup first), export `HRC_F.glb` (0 FAIL, UVs unmoved),
build 1.1.0.22, sync to the Toolkit with BG3 and the Toolkit closed, then your Publish Local (1.1.0.23) and the test
in game. The rest of stage G's checks (shoulder tails, bows, stocking backs and boots in the sprint, belt loop and tab,
other bodies) go with that test.

**Adopted (2026-11-24).** You said "Go ahead" (the 12 mm default). `dorothy-hrc.blend` is now the candidate (the old
one is `dorothy-hrc-20261124-preneck.blend`).
- Export: `HRC_F.glb` 29,980 / 54,388, 80 bones, 0 FAIL, the same warnings as stage F. Against 1.1.0.21's GLB the
  UVs and triangles are identical. Only the corset (1,128 vertices), vest (92) and studs (610) moved.
- Build 1.1.0.22 (74 files, 68.3 MB), 79 unit tests pass. Synced with BG3 and the Toolkit closed: her GR2, the
  metadata and the usual 16 LSF changed; a second dry run: 73 match. Backup `toolkit-backup/20261124-085929/`.
- Your Publish Local, 1.1.0.23: the pak matches our build except the Toolkit's own `GUI/metadata.lsf` and `meta.lsx`
  (no top-level `.loca`, as always); her clothes' mesh is byte-identical. The profile entry was raised from 1.1.0.21
  to 1.1.0.23.
- **In game, 1.1.0.23:** you said "that looks perfect now". With "this fits now" on 1.1.0.21, stage G is done.
  Next: stage H, the text.

## 20. Stage H: the text (2026-11-24)

You said "commit and go ahead with stage H" (the half-orc fit is a1d655f), then "The mod.io summary will
eventually have to fit githyanki".

- **Tooltips** (corset, both boots, bag): "…and for female gnomes, halflings, dwarves and half-orcs". The boots say
  it too: she wears the Body Type 3 boots, seen on her in game. Handles unchanged; module XML = global LOCA.
- **Summary / Mod Manager description**, 238 of 250 characters [mine]:
  > Derethee's camp outfit from The Wizard of Odd's YouTube shorts: satin corset, studded denim, stockings and two
  > pairs of boots. For female characters of every race except githyanki and dragonborn, Body Types 1 and 3. In
  > the Tutorial Chest.

  Listing each race ran out of room (with half-orcs 259; githyanki needs about 11 more). Every female race but
  githyanki and dragonborn is fitted now, so it names those two. After the githyanki fit: "except dragonborn"
  (224). "YouTube" and "studded", cut for gnomes and dwarves, come back.
- **Listing:** Half-Orc tag (mod.io's BG3 race filter, read 2026-11-24), "Good to know" and the 1.1 update note name
  female half-orcs, the warning that they clip is gone, review question 13 records the summary's new form.
- **Build 1.1.0.24**, 79 unit tests; synced with BG3 and the Toolkit closed (`english.xml`, metadata, 16 LSF;
  second dry run 73 match; backup `toolkit-backup/20261124-095030/`).
- You said: "don't worry about it for now. eventually we'll say fitted for every female race instead of naming each
  one. I will wait to publish until githyanki is done." So 1.1.0.24 stays synced, with no Publish Local for now;
  the next build (githyanki) must go above 1.1.0.24, the version in the Toolkit's `meta.lsx`.
