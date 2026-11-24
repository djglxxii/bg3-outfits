# Derethee for female dwarves: stage 1 plan

2026-11-23. Nothing is modelled until you confirm this plan. The questions are in §9, each with
the default I'd use. The method is the skill's `references/other-bodies.md`; the halfling plan
(`halfling-plan.md`) is the nearest worked example of the stages.

Labels on numbers:
- **[measured]**: read today from the local extracts (`reference/game/`) or the repo.
- **[agreed]**: your earlier decisions on Derethee.
- **[doc]**: from `docs/`, the skill or an earlier plan.
- **[mine]**: my proposal or estimate, until you confirm it.

The bodies side by side: `review/dwarf/plan-bodies.png`.

## 1. Goal

All three Derethee items get a fifth fitted body, the dwarf female (prefix `DWR_F`):
- the Derethee Corset Ensemble
- Derethee Lace-Up Boots
- Derethee's Red Boots

Body Types 1 and 2, the gnome and the halfling stay exactly as they are.

**What stays [agreed]:**
- The modules, item UUIDs, templates, localization handles, the bag and the Toolkit identity.
- Camp body and camp shoes, no AC.
- The design and the piece counts (six buttons, 13 studs a front, the bows).
- The materials, dyes, masks and textures: one texture set for every body.
- Ribbon tails: shoulder tails as cloth, thigh tails skinned in their dropped shape.

## 2. Who the dwarf mesh reaches

The game has one Dwarf Female equipment race (`b4a34ce7-41be-44d9-8486-938fe1472149`, already in the
builder's race table) [measured: EquipmentRaces.lsx, `bg3outfits/model.py`]. Both camp race maps
(`ARM_Camp_Body`, `ARM_Camp_Shoes`) give her her own vanilla visuals [measured: RootTemplates.lsx].
Fitting `DWR_F` replaces those entries, so only female dwarves get it:

| Characters | How | Status |
| --- | --- | --- |
| Female hill (gold), mountain (shield) and duergar dwarves | `Dwarves_Female_Hill_Player`, `_Mountain_Player` and `_Duergar_Player` (in SharedDev) all descend from `BASE_Dwarves_Female`, which names the Dwarf Female race [measured] | Expected |

All three subraces wear the same fit, so one test character is enough. No companion is a female
dwarf, so the test needs a new player character. Male dwarves keep the standard camp clothes.

## 3. Her body against the finished bodies

Measured the same way as the halfling plan's §3, on all five bodies [measured]:

| | Body Type 1 | Body Type 2 | Halfling | Dwarf |
| --- | --- | --- | --- | --- |
| Welded vertices, triangles | 8,044, 16,068 | 8,044, 16,068 | 8,075, 16,130 | 8,044, 16,068 |
| UV positions shared with Body Type 1 | | 87% | 71% | 70% (the gnome's: 73%) |
| Bones | 82 | 80 | 82 | 82, her own skeleton |
| Body mesh height | 1.573 m | 1.763 | 1.064 | 1.225 (×0.78) |
| Hip, knee, ankle joint heights | 1.015, 0.563, 0.073 | 1.095, 0.597, 0.086 | 0.576, 0.307, 0.071 | 0.673, 0.372, 0.071 |
| Thigh, shin (joint to joint) | 453, 492 mm | 498, 512 | 269, 238 | 301, 304 (×0.66, ×0.62) |
| Torso, hip to neck joint | 546 mm | 646 | 463 | 531 (×0.97) |
| Arm, shoulder to wrist joint | 509 mm | 589 | 392 | 429 (×0.84) |
| Shoulder joint, out from the centre | 152 mm | 214 | 142 | 182 |
| Foot, heel to toe × width | 248 × 89 mm | 291 × 108 | 220 × 88 | 274 × 114 |
| Calf, 60% up the shin | 115 × 126 mm | 133 × 138 | 96 × 99 | 124 × 129 |
| Mid-thigh | 143 × 163 mm | 193 × 235 | 153 × 142 | 173 × 186 |
| Gap between the thighs at the stocking bows | 62 mm | 37 | 48 | 64 |
| Hips, widest (width × depth) | 373 × 193 mm | 438 × 270 | 383 × 189 | 428 × 258 |
| Waist, narrowest | 208 × 169 mm | 276 × 209 | 242 × 188 | 281 × 223 |
| Bust point: out from the centre | 65 mm | 92 | 87 | 119 |
| Torso at the bust (width × depth) | 262 × 251 mm | 358 × 287 | 270 × 267 | 346 × 308 |
| `knees` mask ends below the knee joint | 21 mm | 36 | 7 | 29 |
| Top of the `feet` mask | 0.099 m | 0.108 | 0.085 | 0.108 |
| Knee bend, most: walk / run / sprint | — / 101° / — | 66° / 95° / 117° | 90° / 138° / 145° | 89° / 101° / 132° |
| Ankle flexed up in the run, most | 22° | 33° | 40° | 28° |
| Idle, upper arm below level | 76–78° | — | 53–72° | 61–73° |
| Vanilla cloth collider | 14 spheres, no arms | 14, larger | 13, knee 0.072 m | 13, chest 0.20 m, hip 0.158, knee 0.10 |

What this means:
- **She is a new kind of body for this outfit.** Her torso is Body Type 1's length (×0.97) with Body
  Type 2's girth: her waist is as wide as Body Type 2's, her hips nearly so, and her bust stands
  further out than on any finished body (119 mm from the centre). Her legs are about two-thirds of
  Body Type 1's (thigh ×0.66, shin ×0.62): shorter than Body Type 1's, longer than the gnome's and
  halfling's. Her feet are larger than Body Type 1's (×1.10 long, ×1.28 wide).
- **No finished body shares her skeleton.** Her joints lie a median 139 mm from the gnome's and
  halfling's, which share one skeleton with each other. She has all 82 of Body Type 1's bones,
  including the shoulder twist bones Body Type 2 lacks.
- **Her gait is ordinary.** Her walk bends the knee 89°, like the halfling's 90°; her run 101°, like
  Body Type 1's. Her sprint, 132°, is below the gnome's and halfling's.
- **More of her skin shows behind the knee** than on Body Type 1: the `knees` mask ends 29 mm below
  her knee joint (Body Type 1: 21; Body Type 2: 36). Body Type 2's stocking fix (4 smoothing passes
  behind the knee) was for exactly this.
- **Her mesh is only partly the shared base.** Her counts are Body Type 1's, but only 70% of her UV
  positions match; 2,904 of her vertices have UVs Body Type 1 lacks, most on the feet (764) and
  thighs (721).

## 4. What Larian does on her

Her vanilla camp shirt and trousers and six vanilla boots, matched by UV against Body Type 1's
[measured: `reference/game/vanilla/dwarf-compare/`]:
- **The torso keeps its length and widens.** The shirt's heights above the hip joint are ×0.94–0.99
  of Body Type 1's; widths ×1.0–1.2 and depths ×1.2–1.3. The trousers' drop below the hip is ×0.65,
  as her legs are.
- **Small parts keep about their size.** The trousers' 20–28 mm leg details come out ×0.7–1.06 tall
  and ×0.85–1.3 across, not the gnome's ×0.5–0.75.
- **Boots come out about 0.72 as tall** (×0.68–0.81 up the shaft; the soles vary, ×0.4–0.9 within
  40 mm of the ground). Their tops sit a little higher up her shin (0.81–0.90 of it, against
  0.73–0.84 on Body Type 1). Her feet make them about 10% longer and 10–30% wider.

## 5. The body map, and the route

**Body Type 1's map to her** (`tools/body_map.py HUM_F DWR_F --bone-scale`, written to the local
`reference/game/bodies/map_HUM_F_DWR_F.npz`, no tool changes) [measured]:

| Map | Anchored | Turned over | Faces within 1.3 mm | Worst face |
| --- | --- | --- | --- | --- |
| HUM_F → DWR_F | 88.7% | 16 | 98.55% (off the feet 98.99%) | 6.7 mm, on the feet (off the feet 4.1) |
| HUM_F → HFL_F [doc] | 93.5% | 6 | 99.79% | 1.7 mm |
| HUM_F → GNO_F [doc] | 93.0% | 24 | 99.76% | — |
| GNO_F → DWR_F | 94.2% | 0 | 99.35% | 3.5 mm |
| HUM_FS → DWR_F | 84.5% | 31 | 98.07% | 10.1 mm |

- It just misses the gnome's gate (at least 90% anchored [mine]), and its worst faces are on the
  feet, where the boots use the foot rule instead of the map. Off the feet, 99% of faces lie within
  1.31 mm of her surface. The 16 turned triangles are the gnome's kinds: 10 under the toes and 6
  slivers at the front of the crotch, which C1 untangles as on the gnome.
- Her mesh pairs best with the gnome's (94.2% anchored), not with the bodies nearest her size. I
  also chained Body Type 1's gnome map with the gnome-to-dwarf map. It fits her surface better (99.25%
  within 1.3 mm, worst 3.5 mm), but it turns 4 triangles on her breasts. On the shins it shifts
  vertices along the bone nearly twice as much (a median 3.7% of the shin's length, against 2.1%). No UV
  pins the legs, so that place along the bone is the only check there.

**The route** (question 1): from Body Type 1, as for every body so far, with Body Type 1's direct map.
Every check then compares her with Body Type 1's tested numbers. The chained map stays a fallback if
the thighs or knees show trouble in C1.

## 6. A rule for each piece

She takes options from three finished fits: Body Type 2's for her girth, the gnome's and halfling's
for her shorter legs, and Body Type 1's sizes for her torso [mine, as the method's §3]:

| Piece | Rule | From |
| --- | --- | --- |
| Shorts, vest, stockings, frill, belt | Carried through the map, one field smoothed in space, gaps put back (`--body-clear`), halves kept apart, crotch untangled | Body Type 2, gnome |
| Waistband and fly | Carried. Her torso keeps its length, so they should keep their room under the belt; `layout_dorothy_fly.py` only if C1 shows them squeezed | gnome, if needed |
| Corset | Rebuilt on her by its own rules (cup seams, busk, panels), mesh kept; the cups checked against her breast form; neckline keyed to her breast (`--neck-by-breast`) | Body Type 2, halfling |
| Placket, cords, facings, laces | Ride their piece | all |
| Buttons, studs, buckle, garter clips, bow knots | Rigid, shape kept, size per question 2 | |
| Garters and ribbons through hardware | Width per question 2; length follows her body | |
| Both boots | The foot rule, heights per question 3, uppers pushed clear of her feet and stockings | gnome |

## 7. Stages and review points

Each stage ends with renders beside Body Type 1 and the numbers, and waits for your go-ahead. The
workbench will be `reference/game/workbench/dorothy-dwr.blend`.

- **A. Body map.** The map is built (§5). Left to do: her cloth colliders and her loops in the
  check scripts; a stage A sheet.
- **B. Boots.** Both pairs by the foot rule. Gate: soles flat, nothing inside her visible leg, zero
  lacing crossings at rest (cleared with `tools/clear_dorothy_lacing.py`, as on the gnome and halfling).
- **C. Clothes.** C1 the lower clothes (shorts, stockings, garters, frill, belt, fly); C2 the corset
  rebuilt and the vest.
- **D. Weights and poses**, from her own body and her own walk, run and sprint, starting from the
  halfling's tunings (her walk bends the knee like the halfling's): Body Type 2's 4 stocking passes
  behind the knee, the gnome's four rules, and a drape reach tried against her loops.
- **E. Cloth.** Arm colliders fitted to her, thigh tails dropped again (her vanilla leg capsules are
  the largest yet, so they stay skinned), shoulder tails checked in her idle.
- **F. Export and build.** `DWR_F.glb` for each item, `DWR_F` added to `bodies`, her collider set,
  the version raised to 1.1.0.13 or later (the last Publish Local was 1.1.0.12).
- **G. In game**, on a new female dwarf, then a quick look at a Body Type 1, Body Type 2, gnome and
  halfling character to show nothing changed for them.
- **H. Text.** Tooltips, the Mod Manager summary and the listing name dwarves. The summary has 3
  characters to spare and "female gnomes, halflings and dwarves" needs about 10 more, so it needs
  another cut. I'll propose one at H.

## 8. Risks

- **The bust.** It stands further out than on any finished body (119 mm from the centre) and is as
  wide as Body Type 2's. The cups need Body Type 2's form check (follow the breast at their 5 mm, not
  bridge it), and the vest goes over them.
- **The thighs.** 721 of her thigh vertices have UVs Body Type 1 lacks, so the map fills there
  rather than anchoring. Most of its faces over 1.3 mm off the feet are on the thighs (84). The
  stocking tops, garters and thigh bows sit there.
- **Behind the knee.** Her `knees` mask ends 29 mm below the joint, so more skin can show when she
  runs, as on Body Type 2.
- **The lacing.** At about ×0.72 heights the lace-up's lacing shortens while the hooks keep more of
  their size; on the halfling that crowding gave 350 hook-against-lace pairs at rest (halfling plan
  §15).
- **Texel density.** Her girth adds cloth area, as on Body Type 2 (−11 to −14% there), and her shorter
  legs take some back. I expect it to stay above the 1,300 floor; measured at F.

## 9. Questions

1. **Route.** From Body Type 1 with its direct map, the chained gnome map kept as a fallback (§5).
   Default: yes.
2. **Hardware and ribbon size.**
   - (a) Keep Body Type 1's sizes, as on Body Type 2. Her torso is Body Type 1's length, and Larian
     keeps small parts about their size on her (§4).
   - (b) One scale per piece, as on the gnome and halfling. The refit takes the body's change around
     each part, so on her wider torso some parts could come out larger than Body Type 1's.

   Default: (a) [mine].
3. **Boots.**
   - (a) Larian's dwarf heights, about ×0.72, soles included (the platform about 48 mm instead of
     66), pushed clear of her feet, which are as tall as Body Type 1's. Eyelets and hooks take one
     scale per piece, so they shrink with the lacing beside them.
   - (b) Keep Body Type 1's heights; the foot rule fits the length and width to her feet, and the
     shaft follows her shin.

   Default: (a) [mine], as you chose for the gnome. I'll show both at B before adopting.
4. **The corset.** Rebuilt by its rules, the cups checked against her breast, the neckline keyed to
   her breast, the trim at Body Type 1's size (her torso is Body Type 1's length). The lace over the
   belt gets measured at C2. Default: yes.
5. **Release.** Body Type 2, gnomes and halflings are finished and tested (Publish Local 1.1.0.12).
   - (a) Release those three now and bring dwarves in a later update. The Toolkit project holds
     1.1.0.12 until I sync the dwarf at stage G, so release before then.
   - (b) Hold the release until dwarves pass in game too.

   Default: (a) [mine]. You publish either way, only when you ask.
6. **Test character.** A new female hill, mountain or duergar dwarf; all three wear the same body.
   Default: whichever you like.

**Answers (2026-11-23) [agreed]:** "Your defaults are good, go ahead with stage A".
1. From Body Type 1 with the direct map (`map_HUM_F_DWR_F.npz`); the gnome-chained map is the fallback.
2. (a): hardware and ribbons keep Body Type 1's sizes.
3. (a): Larian's dwarf heights, about ×0.72, pushed clear; eyelets and hooks one scale per piece. Both
   versions shown at B before adopting.
4. The corset rebuilt by its rules, cups checked against her breast, neckline keyed to her breast, trim
   at Body Type 1's size; the lace over the belt measured at C2.
5. (a): Body Type 2, gnomes and halflings go out first, and dwarves in a later update. You publish when
   you choose, before the dwarf's stage G sync; nothing here touches the Toolkit before then.
6. Any female hill, mountain or duergar dwarf; ask at stage G.

## 10. Notes from preparing this plan

- Extracted locally: her body and Blender scene (`reference/game/bodies/DWR_F/`); her walk, run,
  sprint and two idles (`reference/game/anims/DWR_F_Rig_DFLT_*`); her vanilla camp shirt, trousers
  and six boots (`reference/game/vanilla/dwarf-compare/`); and three maps (`map_HUM_F_DWR_F.npz`,
  `map_GNO_F_DWR_F.npz`, `map_HUM_FS_DWR_F.npz`).
- `outfit.py reference --bodies DWR_F` now keeps the other bodies in the local manifest (fixed in
  1a07617); all seven are still listed.

## 11. Stage A results (2026-11-23)

You said "Your defaults are good, go ahead with stage A".

**The map** is the one in §5: `tools/body_map.py HUM_F DWR_F --bone-scale`, 88.7% anchored, 16 triangles
turned over, 98.55% of faces within 1.3 mm of her surface (off the feet 98.99%, 99% within 1.31 mm, worst
4.1 mm). It misses the 90% anchoring bar I set for the gnome [mine], but the surface fit passes where the
clothes sit, so I accept it [mine]. The turned triangles [measured]:
- Six slivers at the front of the crotch, 11–12 mm from the midline at her y 0.62 m. They collapse from
  19–50 mm² to 0–1.8 mm², like the gnome's six (25–51 to 1–6 mm²). C1 untangles the shorts there
  (`--untangle=DOR_Shorts`), as on the gnome.
- Ten under the toes (3–21 mm² to 0.2–4.6), inside the boots, which take the foot rule's straight-line fit
  rather than the map.
- None on her fingertips or breasts.

**Her shape, rendered** (`review/dwarf/stageA-bodies.png`): Body Type 1 and her at one scale, her hip
joint raised to Body Type 1's, front, side and back.
- Her torso is the same length, but it runs nearly straight from the ribs to the hips: her waist is
  281 mm wide against hips of 428 (Body Type 1: 208 against 373). The corset's waist shaping and the
  shorts' waistband will sit on a much straighter line.
- Her bust sits 30 mm lower against her hip joint (323 mm over it; Body Type 1: 353), wider apart, and
  with a deeper fold under it: the front falls back about 100 mm below the breast, against 50 on Body
  Type 1 and 67 on Body Type 2 [measured roughly: one vertical slice through each bust point]. That is
  where the cups' lower seam and the panel under them go (C2's form check).
- Her shoulders and upper arms are heavier (shoulder joints 182 mm out; Body Type 1: 152), which the
  vest's armholes and the shoulder tails' colliders (E) will meet.
- Her seat is fuller and sits lower on shorter thighs.

**Hide regions against her joints** [measured; §3]: the `knees` region ends 29 mm below her knee joint
(Body Type 1: 21 mm, Body Type 2: 36). The `feet` region's top is 0.108 m (Body Type 1: 0.099).

**Her cloth colliders** (`DWR_F_NKD_Body_ClothCollider`, `11e45752-2461-7620-717d-75c527e448f0`)
[measured: the Shared character banks]. 13 spheres, like the gnome's and halfling's: no `Spine1_M` and
no arms. Radii in metres:

| Sphere | Body Type 1 | Gnome | Halfling | Dwarf |
| --- | --- | --- | --- | --- |
| Ankle | 0.100 | 0.080 | 0.070 | 0.080 |
| Knee | 0.125 | 0.110 | 0.072 | 0.100 |
| Hip twist 2 (lower thigh) | 0.120 | 0.085 | 0.080 | 0.110 |
| Hip twist 1 (upper thigh) | 0.100 | 0.090 | 0.110 | 0.122 |
| Hip | 0.130 | 0.120 | 0.130 | 0.158 |
| Root | 0.140 | 0.120 | 0.150 | 0.160 |
| Spine 2 | 0.120 | 0.145 | 0.140 | 0.180 |
| Chest | 0.150 | 0.150 | 0.150 | 0.200 |

- **Her thigh and hip spheres are the largest yet** (0.122 and 0.158 m) on thighs 0.66 as long as Body
  Type 1's. Her vanilla leg capsules will reach further around the thigh tails than on any body so far,
  so the tails stay skinned in their dropped shape (stage E), as on every body.
- Her chest sphere (0.20 m) is Body Type 2's.

**Her loops** (`reference/game/anims/DWR_F_Rig_DFLT_*`, from Models.pak: walk, run, sprint, still and
neutral idle), sampled every 1/30 s [measured]:

| Loop | Knee bend, most | Ankle flexed up, most | Ankle pointed down, most | Thigh swing off the pelvis axis, most |
| --- | --- | --- | --- | --- |
| Dwarf walk | 89° | 21° | 10° | 41° |
| Halfling walk | 90° | 27° | 24° | 44° |
| Dwarf run | 101° | 28° | 22° | 52° |
| Body Type 1 run | 101° | 22° | 39° | 49° |
| Halfling run | 138° | 40° | 39° | 55° |
| Dwarf sprint | 132° | 49° | 37° | 88° |
| Halfling sprint | 145° | 35° | 47° | 88° |
| Body Type 2 sprint | 117° | 16° | 60° | 77° |

Her bind pose bends the knee 10.9° (the halfling's 10.0°; Body Type 1's 2.1°).
- **Her walk and run are mild**: the walk like the halfling's, the run like Body Type 1's, with the
  least ankle pointing of any body.
- **Her sprint flexes the ankle up furthest of any body (49°)**, which presses the boots' fronts and the
  lacing hardest. Stage B checks it closely.
- Her still idle stands with the knees at 6–17° and 19–27°, and holds the upper arms 61–73° below level
  (Body Type 1: 76–78°), further out from her body.

**Extracted locally** (ignored): her five loops as GR2 and DAE in `reference/game/anims/`; her vanilla
camp clothes and boots in `reference/game/vanilla/dwarf-compare/`.

Next, after your go-ahead: **stage B, the boots**, both pairs by the foot rule at Larian's ×0.72 heights,
pushed clear, shown beside a version at Body Type 1's heights before adopting.

## 12. Stage B: the boots, two heights to choose from (2026-11-23)

You said "go ahead with stage B". The boots are refitted at rest. They aren't weighted yet: that comes after
your choice below, as on the gnome.

**The plan's (a) didn't work as planned.** §9 said her feet are as tall as Body Type 1's. They aren't: the
foot fit makes her heights over the sole's rim ×1.11 [measured]. Three things went wrong:
- **Every height ×0.72 sank the lace-up's instep up to 29 mm into her foot.** The push out spread the
  lacing's two eyelet columns from 23 mm apart to 58. Piece-scaled on that spread, the eyelets came out
  ×1.11, larger than Body Type 1's. Crossing pairs: laces against themselves 474, eyelets against facings
  444.
- **At Body Type 1's heights, the handover from the foot fit to her leg (0.10–0.17 m) went wrong.** The
  two disagree in height by up to 44 mm there, and the laces crossed themselves in 1,238 pairs.
- **Her own body squeezes the ankle.** Body Type 1's 0.10–0.12 m goes into 6 mm on her (×0.3): her foot
  reaches higher (feet region top 0.108 m) and her shin is short. A boot that follows her body there, or
  follows the field just off it, crushes its lacing: 268–731 pairs. The lace-up's front bridges the ankle's
  crease 20–30 mm out.

**The fix: three new refit options** (`tools/refit_to_body.py`, all off by default, so Body Types 1 and 2,
gnomes and halflings are unchanged):
- **`--shaft-heights=leg:0.05`.** Above the foot, the boot takes one height map: her body's own, ring by
  ring, smoothed over 50 mm. A boot is stiff, so the shaft now squeezes about evenly, ×0.57–0.70 above her
  foot [measured]. The laces crossing themselves: 32 pairs smoothed over 20 mm, 22 over 30, 10 over 50.
- **The handover moves down to her foot's top (`--foot-blend=0.06,0.11`).** That is where the foot fit and
  her leg agree. The boots' field is smoothed over 16 mm, and the soles stay on the foot fit alone. The tool
  now warns when a handover turns the boot over on itself.
- **`--foot-height=0.72:sole` for (a).** Only the sole and heel go to ×0.72. The upper comes down with them
  over the 50 mm above the rim, so it stretches and never folds.

Boot hardware: one scale per piece, as agreed. The eyelets now come out ×0.95, so they shrink with the
lacing. The clothes' hardware keeps Body Type 1's size (§9, answer 2).

| Rest pose [measured] | Body Type 1 | (a) Larian's sole ×0.72 | (b) Body Type 1's heights |
| --- | --- | --- | --- |
| Lace-up platform at the heel / toe | 66 / 60 mm | 48 / 43 mm | 66 / 60 mm |
| Red boot heel | 65 mm | 47 mm | 65 mm |
| Lace-up top (share of the shin) | 214 mm (0.29) | 162 mm (0.30) | 162 mm (0.30) |
| Red boot top (share of the shin) | 302 mm (0.47) | 214 mm (0.48) | 214 mm (0.48) |
| Sole length × width | 287 × 121 mm | 314 × 149 mm | 314 × 149 mm |
| Lacing (laces' heights) | 89–197 mm | 88–153 mm | 89–153 mm |
| Eyelets | ×1 | ×0.95 | ×0.95 |
| Upper pushed off her foot and stocking (lace-up / red) | — | 4.8 / 6.9 mm | 4.9 / 6.6 mm |
| Upper inside her visible leg (>1.5 mm) | 0 | 0 | 0 |
| Lacing crossings: laces, facings, eyelets × facings, laces × eyelets | 0 | 14, 9, 7, 20 | 14, 10, 0, 0 |
| After `clear_dorothy_lacing.py` (dry run) | — | 0; laces moved up to 1.45 mm | 0; up to 1.45 mm |

- **The two differ only below the ankle:** the platform and the red heel. The shafts, the lacing and the
  tops are the same.
- **The tops come out ×0.76 (lace-up) and ×0.71 (red) of Body Type 1's,** at Body Type 1's share of her
  shin. Larian's dwarf boots come out ×0.71–0.75 (§4).
- **On the gnome the lacing had 4, 107 and 100 crossings at this stage,** cleared the same way at stage F.

Sheets, phone-sized: `review/dwarf/stageB-boots-choice-lace.png` and `stageB-boots-choice-red.png`. Each
shows Body Type 1, (a) and (b) from the outer side, inner side, front, back and below. Refit reports:
`review/dwarf/stageB-refit.json` (a) and `stageB-refit-b.json` (b). Workbenches: (a) is
`reference/game/workbench/dorothy-dwr.blend`, (b) is `dorothy-dwr-stageB-b.blend`. The first ×0.72
refit is kept as `dorothy-dwr-20261123-stageB-x072-all.blend`.

**Your choice:** (a) Larian's lower sole (48 mm platform, 47 mm red heel), or (b) Body Type 1's sole
(66 and 65 mm). Default: (a) [mine], as you chose in §9. It keeps Larian's proportions without sinking into
her foot.

**Decided (2026-11-23) [agreed]:** "go with a": Larian's sole ×0.72 (48 mm platform, 47 mm red heel),
the shaft on her smoothed leg heights.

**After your choice:** clear the lacing (`clear_dorothy_lacing.py --save`), then weight both boots and the
stockings on her body. Her blend heights read off the refit at Body Type 1's places [derived]:
- (a): lace-up front 0.068–0.093 m, back 0.055, top back 0.113; red boot front 0.079–0.154 m, back 0.055
- (b): lace-up front 0.077–0.093 m, back 0.073, top back 0.113; red boot front 0.079–0.154 m, back 0.073

Then pose-check both on her walk, run and sprint. Her sprint flexes the ankle furthest of any body (49°).

### Stage B results: weights and poses (2026-11-23)

**Lacing.** `clear_dorothy_lacing.py --save` cleared the 43 crossing faces at rest to 0. The laces moved up to
1.45 mm, the facings up to 0.69 mm and the eyelets up to 0.20 mm [measured]. The refit before the clearing is
kept as `dorothy-dwr-20261123-stageB-a-refit.blend`.

**Weights.** These are the rules of the other bodies, using the (a) values above:
- The ball blend sits on her Toes head (y 0.089 m). Its widths are ×1.09, her foot fit's length [mine].
- The leg's skin sources stop at 0.21 m (lace-up) and 0.272 m (red). These are Body Type 1's 0.30 and 0.40 at the
  same share of her shin [derived].
- Her toe box copies Knee 0.07 on average (gnome 0.18, halfling 0.15), so it needs no leg-share scale like the
  halfling's [measured].
- The stockings were re-skinned on her body (`skin_dorothy_outfit.py --only=DOR_Stockings
  --stocking-passes=4`), as on Body Type 2.

**Pose check.** I ran `check_dorothy_boot_poses.py` over 54 poses: the 18 test poses, plus her own walk,
run and sprint every 0.1 s.

- **Her leg comes through the boot in one frame only: the sprint at 0.0 s.** Her left ankle is flexed 49°
  there, and her shin swings into the boot front at the instep:
  - lace-up: 80 vertices, up to 3.8 mm (as first weighted: 130, up to 8.9 mm)
  - red boot: 190 vertices, up to 9.9 mm (first: 141, up to 10.0 mm)

  Larian's own dwarf boots, bound to her rig and checked the same way in that frame:
  - Leather_B and Leather_C, both clean at rest: 120 vertices up to 29.3 mm, and 65 up to 12.7 mm.
  - The other seven: 24–191 vertices, up to 17.6–29.8 mm.

  So this frame comes from her animation, not from our fit [measured]. For comparison, the halfling's red
  boots had 26 vertices up to 10 mm in her sprint at 0.5 s, and they passed in game.
- **The lacing folded on itself whenever her ankle flexed 25° or more**, with the weights as first copied:
  - 1,748 crossing pairs at ankle-up-25 and 1,995 in her sprint at 0.2 s; 10,902 over all 54 poses.
  - All of them sit at rest heights of 104–126 mm. Above the front blend the upper copies her leg, and her
    leg's Knee share climbs there from 0.48 at her seam ring (108 mm) to 0.96 by 125 mm. Her lacing, squeezed
    ×0.59, sits in that band [measured].

  Fix: the upper's weights are averaged over 10 mm between 95 and 140 mm, and the laces' over 8 mm (was 6).
  That leaves 163 pairs at ankle-up-25, 185 at sprint 0.2 s and 3,961 over all poses. Of those, 1,819 fall
  in the sprint's first frame [measured].

  Tried and dropped [measured], as totals over the poses:

  | Upper averaged over | Laces | Crossing pairs | Notes |
  | --- | --- | --- | --- |
  | 8 mm | 6 mm | 4,327 | 1,006 at sprint 0.5 s |
  | 12 mm | 6 mm | 4,207 | adds crossings in every other frame |
  | 16 mm | 6 mm | 4,304 | adds crossings in every other frame |
  | 8 mm | 8 mm | 3,988 | |
  | 12 mm | 9 mm | 4,133 | |
- **The red boot's upper folded at the instep the same way:** 913 self-crossings over the poses, at rest heights
  85–174 mm. Averaged over 14 mm between 85 and 160 mm, 265 remain. They fall only in the sprint at 0.0 s
  (208) and 0.5 s (57). 10 mm left 307 [measured].
- The check looks for crossing depth only within 3 mm, and many crossings reach that limit, so these numbers
  count crossings; they don't say how deep they go. Rest, walk, stride, sit and the arm and pelvis poses
  have none.

Both skin scripts take a new `--upper-smooth=sigma,z0,z1` option for trials. The dwarf's values are written in
as her body values: lace-up (0.010, 0.095, 0.140) with LACE_SMOOTH 0.008, and red (0.014, 0.085, 0.160).

Sheet: `review/dwarf/stageB-boots-frames.png` shows six frames of her sprint. On the left are the weights as
first copied; on the right are the adopted ones. The red boot's instep crease is visibly softer.
Pose reports: `review/dwarf/stageB-boot-poses.json` and `stageB-red-boot-poses.json`. The workbench before
the averaging is kept as `dorothy-dwr-20261123-stageB-weights-copied.blend`.

**For stage G:** watch her sprint in game, at the instep and the lacing.

**Next:** stage C1, the lower clothes, on your go-ahead.

## 13. Stage C1: the lower clothes (2026-11-23)

You said "go ahead with stage C1". The candidate workbench is `reference/game/workbench/dorothy-dwr-c1-test.blend`.
`dorothy-dwr.blend` stays at stage B until you approve. The candidate is stage B's file with three steps added:
1. `tools/layout_dorothy_fly.py --scale=1.0 --buckle-to-belt --loop-widths --save`. The scale is 1.0 because her
   hardware keeps Body Type 1's size (§9). `--loop-widths` is new (below).
2. `tools/seat_rigid_parts.py --parts=DOR_GarterHardware --on=DOR_Stockings --ride=DOR_Garters:0.003,0.030 --save`.
   This is a new tool (below).
3. Each tool backs the candidate up before saving. `dorothy-dwr-c1-test-20261123-182325.blend` is the state as
   carried, before both.

**The waistband and fly** [measured]:
- The carried band came out 33.2 mm deep at the front and 37.2 at the back (Body Type 1: 44). The buttons crossed
  each other (21 crossing pairs) and the shorts (46).
- After the layout:
  - the band is 44.1 mm at the front and 46.9 at the back
  - crossings: 0
  - the gaps between buttons are 20.8, 23.9, 24.2, 25.0 and 25.2 mm (Body Type 1: 24.0, 33.4, 33.6, 34.6, 35.1)
  - the buttons sit 0.25–0.58 mm over the placket (Body Type 1: 0.25)
- Her fly from the belt to the crotch is shorter than Body Type 1's, so six buttons at full size sit closer
  together. The rows below the band pack to ×0.58 of the refit's spacing at the tightest. In the close-ups the denim
  there reads normally.
- The buckle takes her belt's height: ×0.995, 20.9 × 18.8 mm (Body Type 1: 21.0 × 19.0). It sits 0.29 mm over the
  belt, as on Body Type 1.

**The belt loops: new on her.**
- **What went wrong.** The refit carries each loop on the belt and the shorts. Her waist is about a third wider
  than Body Type 1's, so the loops widened with it: 12.0–15.5 mm across the belt, against Body Type 1's 9.2–12.1.
- **The fix: a loop is a strip of the shorts' denim, sewn at its own width, so it keeps Body Type 1's width** [mine].
  `layout_dorothy_fly.py --loop-widths` narrows each loop about its centre, across the belt (along the waist), back
  to Body Type 1's width. Their height and their gap over the belt stay as carried.
- **Result:**
  - widths 10.1–12.1 mm
  - loop area ×0.96–0.97 of Body Type 1's
  - 0.35 mm over the belt (Body Type 1: 0.35)
  - no crossings
- The option is off unless named. A dry run on the halfling's file without it gives her C1 numbers unchanged.

**The garter clips: new on her.**
- **What went wrong.**
  - The clip plates sank 1.3 mm into the stocking's lace welt (24 crossing pairs).
  - The garter strap is folded over each plate's top bar, and it crossed the plate (32 pairs).
  - The refit moves a rigid part by its vertices' average motion and a ribbon by the body's field, separately. Here
    the two drifted apart.
  - Lifting the plates off the welt (`keep_layer_clear.py --rigid`) drove them into the strap: 75 pairs.
- **The fix: seat the part on the piece it sits on, then bring the ribbon's end along** [mine]. New
  `tools/seat_rigid_parts.py`:
  - It places Body Type 1's plate on her stocking at the same point of the same triangle, turned with the
    stocking's surface there.
  - It lifts the plate in 0.05 mm steps until no face crosses the stocking.
  - The strap within 3 mm of the plate on Body Type 1 moves with it, fading out by 30 mm, so the strap still wraps
    the bar as on Body Type 1.
- **Result:**
  - The plates moved 0.21 and 0.30 mm from the refit and lifted 0.15 and 0.25 mm. They sit 0.29 and 0.39 mm over the
    stocking (5th percentile; Body Type 1: 0.35).
  - 100 strap vertices on each side ride along, by up to 6.2 mm.
  - All crossings: 24 → 0 and 32 → 0, and the strap doesn't cross itself.
- The tool finds the gap by real face crossings, not by signed distance. A clip's top bar stands above the welt's
  edge, and its nearest face there is the welt's top. Signed distance read it as under the stocking, which it isn't.

**Against Body Type 1** (`review/dwarf/stageC1-measures.json`, the gnome's measuring scripts) [measured]. This is the
gap of each piece over the one under it, in mm, Body Type 1 → dwarf (halfling in brackets):

| Piece over | min | 5th percentile |
| --- | --- | --- |
| Shorts over body | 2.16 → 2.24 (2.30) | 3.48 → 4.05 (4.01) |
| Shorts lace over body | 2.49 → 2.54 (2.61) | 3.25 → 3.54 (3.53) |
| Belt over shorts | 1.03 → 0.71 (0.97) | 1.33 → 1.31 (1.29) |
| Belt loops over belt / shorts | 0.35 → 0.35 / 0.30 → 0.23 | 0.52 → 0.50 / 0.42 → 0.42 |
| Buckle over belt | 0.29 → 0.30 (0.29) | 0.54 → 0.64 (0.74) |
| Buttons over shorts | 0.25 → 0.25 (0.25) | 0.25 → 0.50 (0.36) |
| Stockings over body | 0.72 → 0.97 (0.79) | 2.73 → 3.03 (3.13) |
| Garters over body | 1.37 → 1.23 (1.57) | 1.50 → 1.71 (1.73) |
| Garter clips over stockings | 0.34 → 0.03 (0.14) | 0.35 → 0.31 (0.30) |
| Stocking bows over stockings | 0.61 → 0.42 (0.58) | 1.27 → 1.14 (1.18) |

- **Nothing has gone under the piece beneath it, and no faces cross.**
  - The clips read −1.86 mm under their strap, exactly as on Body Type 1. The part wraps around the strap, so the
    reading depends on which face is nearest.
  - Three garter vertices read as newly under the stocking. They are the strap's end, 7–10 mm above the welt's top,
    where the nearest face is the welt's edge.
- **The clips come closest to the stocking:** 0.03 mm at one vertex, against Body Type 1's 0.34. No face crosses.
  Stage D checks them in poses.
- **The belt comes to 0.71 mm over the shorts** (Body Type 1: 1.03) at its closest. Its 5th percentile is Body Type
  1's.
- **Ribbon areas:**
  - stocking bows ×0.78–1.21
  - garters ×0.75
  - belt ×1.30–1.34 (her girth)
  - belt loops ×0.96–0.97

  The bows as a whole keep Body Type 1's size: 308 × 310 mm on the stockings, 219 × 239 on the vest.

**Rest check** (`review/dwarf/stageC1-rest-check.json`; `check_dorothy_outfit_poses.py` now knows her body, with
the halfling's settings and her seam height):
- **1 FAIL:** the vest's studs cross the vest in 50 face pairs, up to 1.8 mm (halfling: 6 pairs at 0.0 mm). That is
  C2's: there the vest is pushed clear of the rebuilt corset and the studs re-seated, as on the gnome and halfling.
- Otherwise as on Body Type 1: no crossings with the body, between the lower pieces, or within a piece.
- The WARNs are Body Type 1's kinds (mirrored UV islands, faces toward the body, the check mesh's name), plus one
  new on her: 95% of edges are under 12.9 mm. The repo's guideline is about 10 mm at the joints. Her girth stretches
  the same topology. Body Type 2's released fit runs 15.4 mm and passed in game, so I would leave it [mine].

**The stocking hem over her bare foot** [measured]:
- **At rest**, the hem reaches 5.5 mm below her shin mask's lower edge (Body Type 1: 8.0; halfling: 4.8; gnome: 1.0).
- **In her loops** (walk, run and sprint every 1/30 s, plus the check's poses), uncovered masked shin near the ankle
  shows in one pose: the sprint's first frame. It is listed twice, at 0.0 s and 1.0 s, because the loop ends where
  it starts. It covers 63 mm², at the inner and outer side of the ankle, at 107–110 mm: the bottom of her shin mask.
  - This is the frame where her ankle flexes 49°, where Larian's own dwarf boots clip (stage B).
  - It shows only without boots: both pairs of boots cover the ankle.
  - The halfling had 1 of 125 frames (2.2 mm²); the gnome 6 of 135 (up to 20 mm²).
- These are still Body Type 1's stocking weights as carried. I would look again after stage D weights the stockings
  on her, rather than lengthen the hem now [mine].

Renders:
- `review/dwarf/stageC1-lower-refit-phone.png` (phone layout) and `stageC1-lower-refit.png` show Body Type 1 and the
  dwarf in pairs:
  - front, three-quarter, side and back
  - shorts close-ups
  - thigh bow, garter clip, buckle, belt back
- The last rows of the phone sheet show her shorts front, garter clip, buckle and belt back, as carried and after
  the three steps above.

Backups: `dorothy-dwr-c1-test-20261123-182326.blend` (before the seating) and
`dorothy-dwr-c1-test-20261123-noloops.blend` (the candidate before `--loop-widths`).

Next, after your go-ahead: **C2**. The corset is rebuilt on her by its own rules (§9: cups against her breast, the
neckline keyed to her breast, the trim at Body Type 1's size). Then the vest is pushed clear of it, and the studs
and shoulder bows are re-seated. The lace drop and neckline get re-measured there.

## 14. Stage C2: the upper clothes (2026-11-23)

You said "go ahead with stage C2". The candidate workbench is `reference/game/workbench/dorothy-dwr-c2-test.blend`,
made from C1's candidate. `dorothy-dwr.blend` stays at stage B until you approve. Nothing is weighted or exported.
It is built by:
1. The corset rebuilt on her by its own rules: `tools/create_dorothy_corset.py --body=DWR_F
   --map=reference/game/bodies/map_HUM_F_DWR_F.npz --keep-mesh --neck-by-breast`. There's no `--scale`, so the trim
   keeps Body Type 1's size (§9, answer 4).
2. The vest pushed clear of the new corset, then of its lace (`tools/keep_layer_clear.py`, as on the halfling).
   The studs and shoulder bows ride with the vest.
3. The studs seated on the vest (`tools/seat_rigid_parts.py`, C1's new tool), then topped up to their Body Type 1
   gap (`keep_layer_clear.py --rigid=DOR_Studs`).

Backups: `dorothy-dwr-c2-test-20261123-c1state.blend` (C1's candidate, before all this) and
`dorothy-dwr-c2-test-20261123-studs-seated.blend` (before the top-up).

**Her inputs** [measured]:
- **The trim stays ×1.00**, as agreed. For the record, the map's even shrink under the corset is ×0.930 (the median
  square root of its faces' area ratio, `HUM_F` z 1.24–1.39). The busk stays 20 mm wide; the piping, cords, lace drop
  and gathers keep their sizes.
- **Torso limit (XLIM) 0.186 m.** Her torso reaches 0.155–0.182 at z 0.950–1.007. Her arm starts at 0.289, closing
  to 0.191, over those heights. From 1.009 her armpit joins the section, under `H(1.40)` = 1.018. The limit is the
  middle of the last gap, as on the halfling.
- **Heights:** the corset runs from the hem point at 0.879 m to the neckline's centre at 0.976 (97 mm; Body Type 1
  126). Her front is shorter from the belly to the sternum than Body Type 1's, so the corset is shorter too, by the
  same rules.

**The neckline follows her breast** [agreed, §9]:
- With `--neck-by-breast` the top edge sits 16.7 mm above her nipple (Body Type 1: 14.9, Body Type 2: 11.9,
  halfling: 13.9, gnome: 25.3).
- Her nipple sits 7.3 mm lower against her sternum than the midline map puts it, so the front keys move down 7.3 mm.
  By the midline heights the edge would end 24.0 mm above it, about the gnome's 25.3.

**The cups follow her breast** [measured]:
- Over the lower breast (the cup faces below its most forward point, one side), the cloth stands 4.0 mm off at the
  5th percentile, 5.0 at the median and 9.3 at the 95th (Body Type 1: 4.7, 5.0, 8.3; halfling: 4.1, 5.0, 7.1). It
  follows the breast at the cups' 5 mm rather than bridging it, which was Body Type 2's problem (7–17 mm there before
  the rebuild).
- Her chart would retag 102 faces (Body Type 2: 74, halfling: 58), 46 of them from cup to side-front. The file keeps
  Body Type 1's painted tags, so the texture is unchanged. The cups' painted edge reaches a little further round her
  side than her own chart would put it.

**The lace over the belt behaves as on the gnome and halfling** [measured]:
- The lace keeps its drop: 33.9 mm below the hem at the side (Body Type 1: 34.3, halfling: 33.7).
- The hem point sits 9.0 mm above the belt (Body Type 1: 16.9, halfling: 7.0, gnome: 4.6). At the side, the hem is
  31.1 mm above the belt's top (Body Type 1: 53.6, halfling: 29.5, gnome: 25.5).
- So the lace reaches past the belt's top edge at 24 of 51 azimuths, by up to 2.8 mm (halfling: 4.7 at 19 of 48;
  gnome: 7.9 at 24 of 46).
- Its last row stands 10.7–17.2 mm off her skin at the side (Body Type 1: 3.5–9; halfling: 11–16; gnome: 12–17).
- The tool's fix from the halfling (the lace's front ends pushed off the belt) took 1 round of 0.5 mm here. The lace
  sits 0.9 mm off the belt, with no crossings.

**The vest over the corset** (`keep_layer_clear.py`, run twice):
- Over the corset: 268 vertices were short of their Body Type 1 gap, by up to 4.4 mm. They were pushed out by up
  to 3.7 mm (halfling: 156, 4.0 and 2.7).
- Over the lace: 44 vertices were short, by up to 4.9 mm. They were pushed out by up to 3.5 mm.

**The studs: seated, then topped up** [measured]:
- At C1 the studs crossed the vest in 50 face pairs, up to 1.8 mm deep (halfling: 6 pairs at 0.0 mm).
- The halfling's fix (`keep_layer_clear.py --rigid=DOR_Studs`, each stud moved out by its vertices' mean push)
  left 4 pairs here, because a stud sat tilted to the refitted vest.
- So each stud is first seated on the vest as C1 seated the garter clips: Body Type 1's stud at the same point of the
  same vest triangle, turned with the vest there, lifted only until no face crosses. All 26 moved 0.44 mm at most;
  50 crossing pairs → 0.
- Then the halfling's push tops their gap up: the closest stud vertex goes from 0.02 to 0.14 mm
  (Body Type 1: 0.24, halfling: 0.15), with nothing crossing.

**Against Body Type 1 and the halfling** (`review/dwarf/stageC2-measures.json`) [measured]. Smallest gap in mm:

| Layer over | Body Type 1 | Halfling | Dwarf |
| --- | --- | --- | --- |
| Cups over the skin | 5.00 | 4.00 | 4.00 |
| Centre panel over the skin | 4.00 | 2.94 | 1.87 |
| Sides and back over the skin | 4.00 | 4.00 | 4.00 |
| Busk over the skin | 3.83 | 3.95 | 3.89 |
| Piping over the skin | 3.16 | 3.28 | 3.20 |
| Cup cords over the skin | 4.35 | 3.73 | 2.47 |
| Lace's hidden top over the corset | 1.20 | 1.31 | 1.11 |
| Lace over the skin | 2.50 | 2.50 | 2.50 |
| Vest back over the corset | 3.45 | 3.76 | 3.82 |
| Vest front over the corset | 4.00 | 4.22 | 4.28 |
| Vest facings over the corset | 2.22 | 2.45 | 2.54 |
| Vest over the lace | 3.06 | 5.55 | 5.79 |
| Vest over the skin | 3.11 | 3.43 | 3.33 |
| Studs over the vest | 0.24 | 0.15 | 0.14 |
| Back tab over the vest | 0.25 | 0.19 | 0.20 |
| Shoulder bows over the vest | 2.81 | 2.46 | 2.94 |
| Shoulder bow tails over the skin | 1.93 | 1.95 | 1.90 |

Two readings need a word:
- **Centre panel 1.87 mm and cup cords 2.47 mm.** Both are at the cups' lower seam where it bends in under her inner
  breast (x ±0.052–0.068, z 0.932–0.940), the same place as the halfling's 2.94 and 3.73. The seam is held in the fold
  under the breast, and her breast overhangs that fold the most of any body so far (its front 119 mm out from her
  midline). Both are still outside her skin, and the tool's own check (skin within 1.5 mm) finds nothing. Her breast
  skin isn't hidden under the corset, so stage D's poses will show whether the gap closes there [mine: leave it to D,
  as on the halfling].
- **Cups 4.00 mm.** As on the halfling: the cup-tagged strip along the lower edge stands at the band's 4 mm, because
  the painted tags are Body Type 1's.

**Checks** [measured]:
- Nothing has newly gone under the layer beneath it. Nothing crosses within or between the upper pieces, with the
  belt, loops and shorts, or with the body.
- The rest check (`review/dwarf/stageC2-rest-check.json`) gives 0 FAIL; C1's stud FAIL is cleared. The WARNs are C1's
  five, the 12.9 mm edge length included.
- Sizes:
  - corset trim ×1.00; busk 20 mm
  - studs ×1.00; shoulder-bow knots ×1.00, loops and tails as carried (edges ×1.01); each bow's spread ×1.09 across
    her shoulder (219 → 239 mm diagonal)
  - back tab: 54.4 → 72.0 mm long and 12.1 → 11.6 mm high (halfling: 58.8 × 10.8). It is part of the vest and, like
    a strap, its length follows her wider back while its height stays.

**Renders**:
- `review/dwarf/stageC2-upper-refit-phone.png` (phone layout) and `stageC2-upper-refit.png`: Body Type 1 then the
  dwarf in each pair.
- The views: the whole figure; the corset, its side, the side lace over the belt and the studs; the vest back, the
  back tab and the shoulder bow; the corset front, the busk close-up and three-quarter.

One call, with my default:
- **The lace over the belt.** Default: as on the gnome and halfling, the lace keeps its drop and drapes over the belt,
  here by 2.8 mm at most [mine]. The other way is to shorten it to end above the belt, as on Body Type 1: about ×0.9 of
  its drop at the side, with the eyelet pattern squeezed to match.

Next, after your go-ahead: copy the test workbench over `dorothy-dwr.blend` (after a backup), then stage D: weights
and poses from her body, with her walk, run and sprint. Stage D also re-checks the stocking hem at her ankle in the
sprint's first frame (§13) and the cups' inner seam.

## 15. Stage D: weights and poses (2026-11-23)

You said "go ahead with stage D". C1 and C2 are adopted: the C2 test workbench is copied over `dorothy-dwr.blend`,
after a backup. All fifteen clothing pieces are weighted from her own body (`tools/skin_dorothy_outfit.py
--body=DWR_F`), by the gnome's method: garment rules at Body Type 1's places, body rules through the map, weights
copied from her skin. They are checked in the test poses and in her own loops every 0.1 s
(`DWR_F_Rig_DFLT_LOCO_*`: walk 14 frames, run 12, sprint 11), with both pairs of boots. The comparisons are Body
Type 1's test poses and the halfling's poses and loops from her stage D. The lace drapes over the belt, the C2
default. Nothing is exported.

**The halfling's settings, unchanged** (her skeleton is the gnome's and halfling's kind, and her corset is ×0.77 of
Body Type 1's height):
1. Each shoulder bow knot takes the vest's weights under its own centre: Scapula 0.58, Chest 0.32 (halfling 0.62
   and 0.33).
2. The side lace takes the belt's and shorts' weights within 25 mm of them: 304 of its 430 vertices (halfling 271).
3. The vest's lower front is smoothed at Body Type 1's places, 8 passes.
4. The cup cord follows the corset under it (568 trim vertices).
5. The stockings' knee is smoothed 4 passes, as on Body Type 2 and the halfling.

**One change for her: the buckle moves as one piece** [measured; mine]. The buckle follows the shorts, and took
their weights vertex by vertex. Where her waist folds, its frame and bar crossed each other: walk 13 pairs, run 15,
sprint 30, twist-36 21. In the sprint it showed: the buckle flattened into a parallelogram
(`stageD-changes.png`). Now every buckle vertex takes the shorts' weights under its centre (Spine1 0.41, Spine2
0.40, Chest 0.16, Root 0.03). That is the skill's rule for stiff parts. Its self-crossings are 0 in every loop
frame and pose, and it stays square. It still touches the belt by 0.0–0.1 mm in the sprint and the bends, as
before.

**Trials that I didn't keep** [measured]. Each ran on a copy of the workbench, with the test poses and all three
loops. In her sprint the vest's lower front corner folds, and its studs press into it. The side lace meets the
belt in some frames.

The side lace, sprint:

| Blend reaches | Lace into the belt, loops and shorts | Lace into her body | Lace vertices > 1.5 mm inside her |
| --- | --- | --- | --- |
| 25 mm (kept) | 4–5 of 11 frames, up to 151 pairs, 2.8 mm | 5 frames, up to 57 pairs, 1.5 mm | 2 (1.9 mm) |
| 30 mm | loops only: 1 frame, 14 pairs, 3.2 mm | 9 frames, up to 81 pairs, 2.9 mm | 10 (3.4 mm) |
| 35 mm | none | 10 frames, up to 200 pairs, 3.4 mm | 56 (4.8 mm) |
| 40 mm | none | 11 frames, up to 224 pairs, 4.6 mm; bend-forward-36: 53 | 86 (5.9 mm) |

A wider blend moves the lace off the belt and into her body, as 40 mm did on the halfling. I kept 25 mm, the
halfling's.

The vest's lower front corner, sprint:

| Vest smoothing | Studs into the vest | Stud on stud | Elsewhere |
| --- | --- | --- | --- |
| 8 passes (kept) | 8 frames, up to 92 pairs, 5.4 mm | 39 | — |
| 16 passes | 8 frames, up to 90 pairs, 4.6 mm | 56 | — |
| 24 passes | 9 frames, up to 86 pairs, 5.9 mm | 42 | — |
| 32 passes | 8 frames, up to 81 pairs, 3.3 mm | 84 | the vest into her body in walk (22 pairs) and sprint (34, 3.1 mm); into the corset (5, 2.3 mm) |
| 8 passes, each stud on one weight set | 11 frames, up to 120 pairs, 2.3 mm | 0 | studs into the vest in every walk and run frame (up to 37 and 59 pairs), twist-36 57, side-bend-24 31, bend-forward-36 86 |

More smoothing moves the fold rather than removing it. Rigid studs can't bend with the vest under them, so they
cross it everywhere else. I kept 8 passes and the studs on the vest's weights, vertex by vertex.

Body Types 1 and 2, the gnome and the halfling weigh exactly as before: each re-skinned with today's script, 22
pieces each, largest difference 0.000000.

**Test poses, Body Type 1 / halfling / dwarf** (`review/gnome/stageD-poses-bt1.json`,
`review/halfling/stageD-poses.json`, `review/dwarf/stageD-poses.json`). Inside: vertices more than 1.5 mm inside the
visible body (deepest mm). Then crossings with the body, between pieces and within one piece, and the body's own
crossings. Poses not listed are clean on all three.

| Pose | Inside | Body x | Pieces x | Self x | Body self |
| --- | --- | --- | --- | --- | --- |
| walk | 0 / 7 (31.5) / 0 | 28 / 26 / 0 | 0 / 2 / 0 | 0 / 71 / 34 | 14 / 5 / 0 |
| stride | 23 (3.3) / 56 (5.9) / 8 (4.0) | 175 / 242 / 230 | 0 / 118 / 34 | 57 / 178 / 131 | 15 / 28 / 27 |
| sit | 116 (14.7) / 295 (16.3) / 252 (9.9) | 1114 / 1376 / 1669 | 78 / 475 / 343 | 453 / 584 / 513 | 96 / 136 / 166 |
| arms-raised | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 62 | 0 / 0 / 0 | 0 / 0 / 0 |
| arms-forward | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 24 / 0 |
| pelvis-tilt | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 8 | 3 / 11 / 3 | 0 / 0 / 0 |
| pelvis-twist | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 5 / 5 | 0 / 0 / 0 |
| contrapposto | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 48 / 0 | 0 / 0 / 0 |
| arms-up-100 | 0 / 22 (6.0) / 55 (7.9) | 0 / 203 / 170 | 0 / 0 / 157 | 0 / 0 / 0 | 0 / 71 / 66 |
| arms-forward-90 | 31 (6.7) / 178 (11.4) / 66 (8.8) | 124 / 288 / 182 | 0 / 0 / 0 | 0 / 0 / 4 | 88 / 421 / 118 |
| arms-back-35 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 22 | 0 / 0 / 0 |
| arms-down-20 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 12 | 0 / 0 / 0 |
| bend-forward-36 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 16 | 2 / 0 / 41 | 0 / 0 / 0 |
| bend-back-24 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 4 | 0 / 0 / 0 |
| twist-36 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 5 | 0 / 0 / 0 |
| side-bend-24 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 5 | 0 / 0 / 0 |
| crouch | 204 (35.5) / 508 (34.6) / 286 (34.9) | 1153 / 1563 / 1677 | 0 / 552 / 348 | 577 / 671 / 604 | 64 / 136 / 136 |
| kneel | 280 (48.6) / 412 (47.2) / 367 (49.2) | 1189 / 1130 / 1365 | 191 / 287 / 322 | 423 / 542 / 531 | 92 / 88 / 126 |
| leg-side-35 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 3 / 3 / 0 | 0 / 0 / 0 |
| leg-back-25 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 10 / 0 | 3 / 0 / 0 |
| ankle-up-25 | 0 / 0 / 0 | 26 / 0 / 12 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| ankle-down-30 | 0 / 0 / 0 | 40 / 6 / 19 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| ankle-roll-15 | 0 / 0 / 0 | 2 / 4 / 8 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| ankle-roll-out-12 | 0 / 0 / 0 | 4 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |

**Her loops against the halfling's** (`review/dwarf/stageD-walk.json`, `-run.json`, `-sprint.json`) [measured]:
- **Behind the knee she does better than the halfling.** Bare skin there, left and right together per frame: walk
  0–1,671 mm², run 0–2,140, sprint 638–2,308. The halfling: walk 0–3,391, run 280–3,696, sprint 1,940–5,628.
- **The vest against her body:** nothing in walk and run; one sprint frame, 24 pairs, 1.1 mm (halfling: walk 50,
  run 89, sprint 94).
- **The shorts and their frill:** walk 73 pairs in one frame (halfling 132 in 12); sprint 192 at most, 5.9 mm
  (halfling 151, 6.0).
- **The corset and its lace:** nothing in walk and run. The corset never goes into her body, in any pose or frame:
  the cups' inner seam (C2's 1.87 mm) holds.

**What is left, and why I'd leave it** [mine]:
- **The vest's lower front corner in the sprint.** The studs press into the folding corner, up to 92 pairs and
  5.4 mm, and touch each other (39 pairs). The halfling's were 35 pairs, 2.5 mm, and passed in game. In those
  frames her forearm swings across the corner (the side views on `stageD-gait.png`), so it happens behind her arm.
  In bend-forward-36 the corner folds on itself (vest 15 pairs, studs 12); it renders as a crease in the leather.
- **The back of the armhole.** The vest folds on itself at the lower back edge of each armhole (x ±0.18, z 0.99),
  where her arm presses it. This happens in every loop frame (walk 48–64 pairs, run 50–70, sprint 65–103), in
  arms-back-35 (22) and in arms-down-20 (12). Nothing crosses her body there, and it renders as a fold under the arm.
- **The shoulder bows' tails.** They lie on her vest and upper arm: walk up to 52 pairs, 2.4 mm into the arm;
  arms-raised 62 pairs with the vest; arms-up-100 55 vertices up to 7.9 mm in. Past the pin the tails are cloth in
  game, as on every body so far, and stage E sets her colliders.
- **The side lace at the belt in the sprint.** In 4–5 of 11 frames the lace's front ends meet the belt and loops,
  up to 2.6 mm, and once the shorts (151 pairs, 2.8 mm). As on the halfling, her lean brings the corset's hem down
  onto the belt (76 pairs, 0.7 mm, in that frame), and the lace comes down with it. The trials above show the cost
  of moving it.
- **The belt under the buckle** crosses itself in the sprint, up to 24 pairs at the buckle (x −0.07 to 0.02).
  It is under the buckle.
- **The garter straps under the frill** in the sprint: up to 58 pairs, 4.7 mm (the halfling 37, 2.3), the same
  place as hers.
- **The stocking behind the knee** goes into the crease, as on every body: sprint 167 vertices up to 45.2 mm (the
  halfling 249, 49.9).
- **Her body crosses itself** in walk about 1,160 times (the halfling 92). That is her own hands, at x ±0.65–0.70,
  not the clothes.

**The stocking hem at her ankle** (C1's open item) [measured]:
- With her weights the sprint's first frame is unchanged: 63 mm² of masked shin uncovered at the inside and outside
  of the left ankle. You can see into the stocking where the hem lifts (`stageD-gait.png`, last row). No other frame
  of any loop has a hole.
- It shows only barefoot: both pairs of boots cover the ankle. It lasts under 1/30 s in each 1 s stride.
- The other bare skin her sprint reports outside the knee (up to 292 mm²) is her visible ankle skin, at z 0.10,
  showing below the lifted hem. It isn't a hole.
- I'd watch it in game at stage G [mine]. If it shows, the fix is C1's: lower the hem at the inner and outer ankle.

**Boots:** with the stockings' new weights, both pairs give exactly stage B's results in all their poses and frames
(`review/dwarf/stageD-boot-poses.json`, `stageD-red-boot-poses.json`).

**Rest check:** 0 FAIL, C2's 5 WARN (in `stageD-poses.json`).

**Renders** (`review/dwarf/`, each with a `-phone` layout):
- `stageD-poses-worst.png`: Body Type 1 | dwarf in the test poses. The views are the armpit, the cleavage, the
  shoulder bow with the arms raised and up, the armhole from behind, the vest corner and the buckle in the bends,
  the hip crease and the back of the knee in stride, sit, kneel, and the crotch in contrapposto.
- `stageD-gait.png`: halfling | dwarf at the same point in each loop (her loops are shorter, so the times are
  scaled). The views are the armhole from behind and the shoulder bow in walk, the back of the knee in the run,
  and the vest corner from the side, the buckle, the waist, the side lace and both sides of the ankle in the
  sprint. Her sprint pitches her torso forward, so the sprint's torso views turn with her spine.
- `stageD-changes.png`: the buckle before | after, in twist-36 and the sprint.

**Tools changed** (unit tests pass, 78):
- `skin_dorothy_outfit.py`:
  - `--body=DWR_F` takes the halfling's settings, her cord, and the buckle on one weight set.
  - New trial options: `--vest-passes=`, `--one-weight=` and `--one-weight-each=` (each loose part on the weights
    under its own centre; tried on the studs, not used).
  - The other bodies' weights are unchanged.
- `render_dorothy_poses.py`:
  - her boot targets and frames
  - shots of the vest corner, the armhole from behind and the buckle
  - `turn=<bone>`: the view turns with a bone, for her sprint
- `check_dorothy_outfit_poses.py`: records where the bare skin outside the knee band lies
  (`skin_exposed_other_at`).

**Backups:**
- `dorothy-dwr-20261123-pre-c2.blend`: stage B
- `dorothy-dwr-20261123-pre-skin.blend`: C2 adopted, before any weights
- `dorothy-dwr-20261123-d1.blend`: the first weights, the buckle vertex by vertex

The trial workbenches are deleted.

Next, after your go-ahead: **stage E, cloth** (§7):
- arm colliders fitted to her
- the thigh tails dropped again and kept skinned (her vanilla leg capsules are the largest yet)
- the shoulder tails checked in her idle

## 16. Stage E: cloth (2026-11-23)

You said "go ahead with stage E". This stage did four things, by the halfling's method:
- fitted her arm colliders. The bulge rule grows her shoulder spheres, as it grew Body Type 2's;
- dropped the thigh tails again on her own legs, saved in `dorothy-dwr.blend`;
- previewed her shoulder tails as cloth from their pins, beside Body Type 1, with her shoulder grown and as
  fitted;
- checked every pose again after the drop.

Nothing is exported or built. Her arm set goes into `art/cloth_collider.json` at stage F.

**Review images** (`review/dwarf/`, each with a `-phone` layout):
- `stageE-shoulder-tails.png`: the shoulder tails as cloth. The columns are Body Type 1, her shoulder grown by
  the rule, and her shoulder as fitted. The rows are rest, the stand-in idle from three sides, her still idle
  (left shoulder from the front, right shoulder from the front and side), and the moves: walking, arms raised to
  the side, coming down, arms forward with the elbows bent, settled again.
- `stageE-thigh-tails.png`: the thigh tails. The columns are Body Type 1 as shipped, hers as carried (A), and
  hers dropped again (B, saved).
- `stageE-colliders.png`: Body Type 1 and the dwarf at rest, each with its own vanilla set and Dorothy's arms.
- `stageE-cloth.json` (grown) and `stageE-cloth-asfitted.json`: the preview's numbers, per pose and per frame
  of the moves.

**Arm colliders** (`tools/fit_dorothy_colliders.py body=DWR_F pad=3 limbs=arms bulge_mm=8`, the shipped
settings, written to `reference/game/workbench/build-dorothy-dwr-arms-colliders.json`). Radii in mm, pad
included, left / right:

| Sphere | Body Type 1 (shipped) | Body Type 2 (shipped) | Gnome | Halfling | Dwarf |
| --- | --- | --- | --- | --- | --- |
| Shoulder | 53.9 | 74.7 | 50.5 | 56.3 / 56.6 | **75.0 / 75.2** (as fitted 71.4 / 71.3) |
| Elbow | 39.6 | 59.1 | 41.8 | 43.4 / 42.6 | 58.2 / 58.1 |
| Wrist | 23.7 | 33.1 | 26.9 | 28.2 / 29.3 | 37.1 / 37.2 |

- Her upper arm is 0.25 m long (halfling and gnome: 0.20; Body Type 1: 0.27) [measured, shoulder to elbow
  joint], and as thick as Body Type 2's: her elbow sphere is 58.2 mm against its 59.1.
- **The deltoid.** Hers stands about 11.6 / 11.9 mm out of the fitted shoulder sphere [derived: the rule's
  8 mm plus what it grew], as Body Type 2's did (11.6; Body Type 1: 5.5, halfling: 6.6). So the 8 mm rule
  grows her shoulder spheres 3.6 / 3.9 mm, as it grew Body Type 2's 3.6. She is the first body since Body
  Type 2 that the rule changes.

**Her vanilla set** (`DWR_F_NKD_Body_ClothCollider`, §11): 13 spheres on the torso and legs, none on the arms.
The shoulder tails stay at least 73.9 mm clear of it (halfling: 58.9). With it added to Dorothy's arms
("game"), every number is the same as with Dorothy's arms alone.

**Thigh tails** (`tools/bake_dorothy_thigh_tails.py body=DWR_F`). They drop against leg capsules fitted to her
with pad 3: 99.0, 67.2 and 41.8 mm at mid-thigh, knee and ankle (Body Type 1: 83.8, 58.4, 38.4; halfling:
84.3, 51.1, 33.0). The table gives how far the hanging part stands off the stocking, in mm: the median in each
band below the knot, then over the whole tail.

| | 0-4 cm | 4-8 cm | 8-12 cm | 12-20 cm | All: median / p95 / max |
| --- | --- | --- | --- | --- | --- |
| Body Type 1, shipped | 3.1 | 8.6 | 14.4 | 21.4 | 16.8 / 31.3 / 39.7 |
| Gnome, shipped (dropped) | 5.2 | 12.6 | 18.3 | 27.2 | 15.9 / 29.8 / 39.3 |
| Halfling, shipped (dropped) | 7.8 | 18.8 | 28.1 | 39.3 | 22.6 / 40.5 / 47.9 |
| Body Type 2, shipped (dropped) | 4.1 | 12.0 | 22.7 | 36.4 | 25.7 / 52.5 / 62.1 |
| Dwarf, A: carried, not dropped | 5.0 | 13.9 | 20.9 | 28.9 | 17.3 / 31.8 / 39.7 |
| **Dwarf, B: dropped again (saved)** | 5.0 | 14.7 | 23.5 | 30.0 | **18.7 / 33.4 / 42.8** |

- **The drop changes them little.** The medians move out 0 to 2.6 mm per band, 1.4 mm overall, and no vertex
  moves more than 14.8 mm. B lies between Body Type 1 and the halfling, both of which passed in game. In the
  renders, A and B are hard to tell apart. I saved B, by the plan's rule, and kept A in a backup.
- **Why.** The fitted capsules don't touch the hanging tails: the nearest tail vertex is 5.9 mm off them (A
  6.0). The shape comes from the pin and gravity.
- **It is settled.** 300 frames gives the same numbers as 150.
- **Her tails reach 152 mm below the knot** (Body Type 1: 195; gnome: 156; halfling: 146), with a median of 79.
- **Her vanilla leg capsules swallow the tails, the most of any body.** After the drop, 176 of 240 free tail
  vertices are inside them, by up to 15.2 mm (A: 213, up to 18.9; the halfling's B: 165, up to 10.1). The
  thigh tails ship skinned (1.0.0.11, the upside-down L), and that reason holds for her most of all.
- **UVs.** 726 of 736 tail edges keep their length within 0.2%, and none changes by more than 1%: the most is
  0.77%, 0.05 mm, at the pin line (the halfling's drop: up to 6.8%, 0.44 mm). I'd keep the UVs as they are,
  with no `retarget_dorothy_tail_uvs.py` [mine]. Tail texel density is 1.13 of the piece's median, unchanged.
- **Poses.** All test poses, every sampled frame of her walk, run and sprint, and both boot pairs give exactly
  stage D's numbers. The rest check gives 0 FAIL and the same 5 WARN. Two of its numbers move with the
  dropped tails: faces toward the body 2,554 → 2,573, and the rest-offset 95th percentile 22.9 → 23.2 mm.

**Her idles** [§11, measured from the game's animations]: her still idle holds the upper arms 61-73° below
level (Body Type 1: 76-78°). The preview's stand-in idle lowers her arms 42° from her rest pose's 30°, to about
72° [derived], near the low end of that range; her still idle holds them up to 11° further out. In the thigh
shots her hand rests on the bow; that is the stand-in idle. The preview also holds her still idle (`DWR_F_Rig_DFLT_IDLE_Still_Peace_01`), as
"still idle (game)".

**Shoulder tails** (`tools/preview_dorothy_cloth.py body=DWR_F cloth=DOR_VestBows colliders=fitted,game`, her
arm set). Body Type 1 is run again here, with its shipped set; the halfling is from her stage E. Free vertices
more than 1 mm inside the body; "none; 0.5" means none, the deepest 0.5 mm:

| | Body Type 1 | Halfling, as fitted (shipped) | Dwarf, as fitted | **Dwarf, grown by the rule** |
| --- | --- | --- | --- | --- |
| Rest | none; 0.8 | none; 0.0 | 4 vertices, 2.3 mm | **none; 0.0** |
| Stand-in idle | none | none | none; 0.5 | **none** |
| Walking (the moves) | none; 0.9 | none | 1 vertex, 1.0 mm, 1 frame | **none; 0.0** |
| Off the skin in the stand-in idle, p5 / median / p95 mm | 2.0 / 5.9 / 7.7 | 5.4 / 7.1 / 11.5 | 1.1 / 5.0 / 19.3 | **4.5 / 8.3 / 19.9** |
| Still idle | none; 0.0 | none; 0.0 | none; 0.0 | **none; 0.0** |
| Off the skin in the still idle, p5 / median / p95 mm | 3.4 / 6.5 / 9.6 | - | 3.3 / 6.1 / 17.1 | **7.7 / 10.0 / 20.8** |
| Arms raised to the side | 2 vertices, 1.4 mm, 4 frames | 4 vertices, 3.0 mm, 5 frames | 25 vertices, 3.8 mm, 10 frames | **none; 0.3** |
| Arms forward, elbows bent | none; 1.0 | none; 0.0 | 10 vertices, 3.8 mm, 13 frames | **1 vertex, 1.4 mm, 2 frames** |

Body Type 2 for comparison: as fitted, 24 vertices 4.7 mm with the arms raised to the side; grown 3.6 mm
(shipped), none.

- **As fitted, her arm takes the tails in wherever it rises**: at rest, raised to the side and raised forward,
  by up to 3.8 mm and in up to 13 of 26 frames. That is Body Type 2's problem before its fix, not the
  halfling's small dip.
- **Grown by the rule, it clears.** One vertex goes 1.4 mm in for 2 frames with the arms forward. Body Type 1
  (2 vertices, 1.4 mm, to the side) and the gnome (2 vertices, 1.4 mm, forward) shipped with as much and passed
  in game.
- **The cost.** The grown sphere holds the tails further off the arm: the median in the stand-in idle is 8.3 mm
  against 5.0, and 10.0 against 6.1 in her still idle. In idle, 17 tail vertices start up to 2.5 mm inside the
  grown sphere, and the cloth moves them out in the first frames. In the sheet, grown and as fitted look alike
  in both idles. The 95th percentile is about 20 mm either way: her arms hang further out than Body Type 1's,
  and the tails' ends hang straight down, away from the arm. Body Type 2 shipped grown with 6.4 / 11.0 / 21.5 mm
  and passed in game.

**Tools changed** (unit tests pass, 78):
- `preview_dorothy_cloth.py`: her vanilla set, her shots framed ×1.25 as Body Type 2's, and the collider
  overview framed to her height.
- `fit_dorothy_colliders.py`, `bake_dorothy_thigh_tails.py`: docstrings only (the dwarf).

**Workbench:**
- `build-dorothy-dwr-arms-colliders.json`: her arm set grown by the rule, for `art/cloth_collider.json` at
  stage F.
- `build-dorothy-dwr-arms-colliders-asfitted.json`: the set as fitted, if you prefer it.
- `build-dorothy-dwr-legs-colliders.json`: her leg set, used only for the drop.
- Backup: `dorothy-dwr-20261123-pre-thightails.blend`, the workbench before the drop (A).

**Two calls, each with my default** [mine]:
- **Shoulder sphere:** grown by the rule (`bulge_mm=8`, the setting every body ships with), which clears her
  raised arms as it cleared Body Type 2's. The alternative is the set as fitted: the tails lie a little closer
  to the arm in idle, but go 3.8 mm into it whenever the arm rises. Only the collider file differs.
- **Thigh tails:** B, dropped again (saved). The alternative is A, carried, which is almost the same (median
  17.3 against 18.7 mm).

Next, after your go-ahead: **stage F, export and build**. That means `art/mesh/DWR_F.glb` for each item,
`DWR_F` in `bodies`, her arm set in `art/cloth_collider.json`, and the version raised. Then the checks: UVs
checked as unmoved, texel density, `check_garment.py` with no FAIL in each export scene (the lace-ups were
cleared at rest in stage B), the build, the unit tests, and the smoke test if packaging changes. Nothing goes to
the Toolkit until you have published the Body Type 2, gnome and halfling release (§9).

## 17. Stage F: export and build (2026-11-23)

You said "go ahead with stage F", which kept my two stage E defaults: her shoulder spheres grown by the rule,
and thigh tails B. Each item now has a dwarf mesh, and the bundle builds with all five bodies under version
1.1.0.13. Nothing is synced to the Toolkit, deployed or committed.

**The lace-ups needed nothing first.** `tools/clear_dorothy_lacing.py` finds 0 crossing faces at rest: her
lacing was cleared at stage B (§12), unlike the gnome's and the halfling's, which were cleared here.

**Export** (`tools/export_dorothy.py --body DWR_F`, from `dorothy-dwr.blend`):

| Mesh | Vertices / triangles | Bones | Texels per metre at 2048: BT1 / BT2 / gnome / halfling / dwarf |
| --- | --- | --- | --- |
| Clothes | 29,560 / 53,748 | 82 | 1959 / 1678 / 2429 / 2313 / 2005 (+2%) |
| Shoulder tails (cloth, 140 free) | 420 / 640 | 82 | 2272 / 2006 / 2488 / 2395 / 2216 (-2%) |
| Lace-up boots | 21,831 / 40,801 | 82 | 3560 / 3123 / 4231 / 4261 / 3408 (-4%) |
| Red boots | 10,643 / 20,903 | 82 | 3601 / 3201 / 4535 / 4468 / 3593 (0%) |

- The counts match Body Type 1's, with all 82 bones. Her texel densities are close to Body Type 1's: her
  clothes and boots are near its size, unlike the gnome's and halfling's.
- **`check_garment.py`, each export scene: no FAIL**, and the same kinds of warning as the other bodies
  (`review/export-check*-DWR_F.json` in each item):
  - UV overlaps: the mirrored halves share texels.
  - UV winding by side, on the clothes: 2,052 (Body Type 1: 2,028; halfling: 2,056). No UV is folded.
  - Faces toward the body: clothes 2,567 (Body Type 1: 2,590), lace-ups 2,265 (1,967), red boots 1,244 (905).
    These are the rolled rims and inner layers.
  - Boots, vertices more than 1.5 mm inside the body at rest: lace-ups 1,146 (Body Type 1: 1,026), red boots
    1,268 (1,437). These are the footbeds inside her hidden feet. Her boot pose check finds no boot vertex
    inside her visible leg at rest (stage E's re-check).
  - Edge length: 95% of edges are under 12.8 mm on the clothes and 13.1 mm on the shoulder tails (Body Type 1:
    13.1 and 12.7, with the same warning). On the gnome and halfling the clothes' warning went away with their
    smaller size; hers keeps it.
  - The cloth mesh's name ends in `_Ribbons`, as on Body Type 1.
- **No UV moved.** Each triangle's three UV corners, compared as a set with Body Type 1's files, match except
  n-gons split along the other diagonal: 25 triangles on the clothes, 26 on the lace-ups and 8 on the red boots
  (halfling: 14, 38, 10; gnome: 12, 60, 8). They have the same corners and the same UV area. The shoulder tails
  match exactly. One texture set serves all five bodies.
- **The other bodies are untouched.** All twelve `HUM_F.glb`, `HUM_FS.glb`, `GNO_F.glb` and `HFL_F.glb` files
  are byte-for-byte unchanged.

**Manifests and colliders:**
- The three items' `outfit.json` have `"bodies": ["HUM_F", "HUM_FS", "GNO_F", "HFL_F", "DWR_F"]`. Their
  descriptions wait for stage H.
- `art/cloth_collider.json` gains her arm set (stage E's grown set, exactly), and its note now says the rule grew
  her shoulders. The other four bodies' sets are unchanged.
- `bundle.json`: version 1.1.0.11 -> 1.1.0.13 [mine]. The Toolkit's Publish Local made 1.1.0.12 from the
  halfling's text, so the Mod Manager will show this build as new.

**Build** (`python outfit.py build dorothy`): 67.1 MB, 73 files (the halfling's build: 64.5 MB, 70). The dwarf
adds only her three GR2s.

**Generated banks** (`src/`):
- Each item has a DWR_F visual beside the other four.
- The corset's DWR_F visual has its own collider (`DWR_F_ARM_DeretheeCorset_Body_ClothCollider`, radii 75.0 /
  58.2 / 37.1 mm left, 75.2 / 58.1 / 37.2 right) and the Ribbons cloth mapping.
- Every DWR_F material uses the same four textures as Body Type 1's.
- **Race map:** each root template matches its parent's map (`ARM_Camp_Body` or `ARM_Camp_Shoes`, 14 races)
  except at Human Female, Human Strong Female, Gnome Female, Halfling Female and Dwarf Female, which go to our
  visuals. The parent's 4 `ParentRace` entries are kept. The Dwarf Female key is `b4a34ce7-...` [measured:
  EquipmentRaces.lsx]. `ARM_Camp_Body` gives her two vanilla visuals; ours replaces both with one, as for the
  other fitted races.

**Tools changed** (unit tests pass, 78; no builder or packaging code changed, so no smoke test):
- `tools/export_dorothy.py`: docstring only.

**Not yet:**
- Nothing has been seen in game. These checks are not evidence of fit there.
- `dist/` holds this build. Stage G syncs it to the Toolkit and you run Publish Local.

**Next: stage G, in game**, after your go-ahead. Two things first (§9):
- **The release.** The Toolkit sync waits until you have published the Body Type 2, gnome and halfling release
  (1.1.0.12) on mod.io, so the published version can't pick up the dwarf by accident.
- **The test character:** any female dwarf, a new one or one you have.

Then:
- Toolkit dry run, then `--apply`, with BG3 and the Toolkit closed.
- You run Publish Local. I audit the pak and raise the profile entry.
- You test on a female dwarf, then Body Type 1, Body Type 2, a gnome and a halfling, to show nothing changed for
  them.
- Things to watch on her:
  - the shoulder tails in idle, held a little further off the arm by the grown sphere, and with her arms raised
    (stage E)
  - the buckle and the studs at the vest's corner in her sprint (stage D)
  - the lacing at the instep in her sprint, where Larian's own boots clip too (stage B)
  - the stocking's ankle hem with no boots on, in the sprint's first frame (63 mm² of skin in the check, §15)

## 18. Stage G: in game (2026-11-23)

You said "go ahead with stage G". Only Body Type 1 (1.0.0.31) is on mod.io, so the agreed order (§9: the Body
Type 2, gnome and halfling release first) didn't hold. You chose to skip that release: Body Type 2, gnomes,
halflings and dwarves go out in one mod.io update after her in-game test and stage H text. Details are in
`docs/validation.md`, "Derethee dwarf female, 1.1.0.14".

- **Version 1.1.0.14, not 1.1.0.13.** The Toolkit's `meta.lsx` already read 1.1.0.13 when I synced: a Publish
  Local at 20:28 had built it from 1.1.0.12's content. So the build was raised to 1.1.0.14 and synced again,
  and no two builds share a number. Your Publish Local will make 1.1.0.15.
- **Toolkit sync**, with BG3 and the Toolkit closed: the three dwarf GR2s new, `GUI/metadata.lsf` and the usual
  17 LSF files changed. A second dry run: 72 files match. Backups: `projects/dorothy/toolkit-backup/
  20261123-203033/` (first apply) and `20261123-203144/` (1.1.0.14).
- **Your Publish Local, 1.1.0.15:** the pak matches our build except the Toolkit's own `GUI/metadata.lsf` and
  `meta.lsx`, and it has no top-level `.loca`. Her three meshes are in it, and the logo is byte-identical. The
  profile entry was raised from 1.1.0.12 to 1.1.0.15, with BG3 and the Toolkit closed.
- **In game, 1.1.0.15:** you said "Dwarf looks great and I checked all other races to make sure nothing was
  broken and they are fine." Stage G is done.

**Next: stage H, text**, after your go-ahead: dwarves in the tooltips and the Mod Manager description (247 of 250
characters now, so it needs another cut), then the listing and the mod.io update for Body Type 2, gnomes,
halflings and dwarves together, which you publish.

## 19. Stage H: text (2026-11-23)

You said "commit and go ahead with stage H" (stages F and G are a0abaab). Details are in `docs/validation.md`,
"Derethee dwarf text, 1.1.0.16".

- **Tooltips** (corset, both boots, bag): "…fitted for Body Types 1 and 2 (humans, elves, half-elves, drow and
  tieflings) and for female gnomes, halflings and dwarves."
- **Mod Manager description and mod.io summary**, 248 of 250 characters: "Derethee's camp outfit from The Wizard of
  Odd's YouTube shorts: satin corset, denim, stockings and two pairs of boots. For Body Types 1 and 2 (humans,
  elves, half-elves, drow, tieflings), female gnomes, halflings and dwarves. In the Tutorial Chest." [mine: it
  drops "studded", as the earlier cuts dropped detail words and kept the credit whole. The other cut keeps
  "studded" and drops "YouTube", also 248; listing review question 12.]
- **Listing:** the Dwarf tag (read on mod.io's BG3 race filter, 2026-11-23), "female gnomes, halflings and
  dwarves" on the page ("gold, shield and duergar dwarves alike") and in the 1.1 update note, and your in-game
  pass under review question 1. `EquipmentRaces.lsx` has one Dwarf Female race and no duergar one [measured],
  so every dwarf subrace wears the same fit; each is inferred until seen.
- **README:** names DWR_F; five fits share one topology and one texture set.
- **Build 1.1.0.16**, synced to the Toolkit: `english.xml`, the metadata and the usual LSF files changed; every
  mesh and texture already matched. Backup: `projects/dorothy/toolkit-backup/20261123-204735/`.

- **Your Publish Local, 1.1.0.17:** the pak matches our build except the Toolkit's own `GUI/metadata.lsf` and
  `meta.lsx`, and it has no top-level `.loca`. Its description and tooltips are the new text, and the logo is
  byte-identical. The profile entry was raised from 1.1.0.15 to 1.1.0.17, with BG3 and the Toolkit closed.

**Next:** not the release yet. You said "I will not publish public yet. I forgot we still need to do githyanki
and also look at half-orc". The mod.io update waits for a githyanki female fit and a look at female half-orcs;
1.1.0.17 stays the local build until then.
