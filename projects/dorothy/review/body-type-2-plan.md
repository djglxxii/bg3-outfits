# Derethee for Body Type 3: stage 1 plan

2026-11-20. Nothing is modelled until you confirm this plan. The questions are in §8, each with
the default I'd use.

Labels on numbers:
- **[measured]**: read today from the local extracts (`reference/game/`) or the repo.
- **[agreed]**: your earlier decisions on Derethee.
- **[doc]**: from `docs/` or the skill.
- **[mine]**: my proposal, until you confirm it.

## 1. Goal

All three Derethee items get a second fitted body, Body Type 3 (the game's Human Strong Female,
prefix `HUM_FS`):
- the Derethee Corset Ensemble
- Derethee Lace-Up Boots
- Derethee's Red Boots

The Body Type 1 version stays exactly as it is.

**What stays [agreed]:**
- The modules, item UUIDs, templates, localization handles, the bag and the Toolkit identity
  (`DeretheeOutfit_ffa3237f-…`).
- Camp body and camp shoes, no AC.
- The design and the piece counts (six buttons, 13 studs a front, the bows).
- The materials, dyes and masks.
- Ribbon tails: shoulder tails as cloth, thigh tails skinned.

## 2. Who Body Type 3 reaches

Each item's race map lists Human Strong Female by name. It's one of the races the camp maps
carry [measured: the generated root templates]. Fitting `HUM_FS` replaces that entry.

| Characters | How they reach the Body Type 3 mesh | Status |
| --- | --- | --- |
| Body Type 3 humans, elves, drow and half-elves | Their player templates name Human Strong Female directly (for example `Elves_Female_High_Player_Strong`) [measured: RootTemplates.lsx] | Expected |
| Body Type 3 tieflings | Tiefling Female Strong, whose default parent is Human Strong Female [measured: EquipmentRaces.lsx] | Inferred. The same mechanism put Derethee on elves and tieflings, verified in game |
| Karlach | Tiefling Karlach → Tiefling Female Strong → Human Strong Female [measured] | Inferred, two steps. A good test character, since she's a companion |
| Half-orc women | Half-Orc Female → Human Strong Female [measured] | Inferred |
| Dragonborn women | Their default parent is Human Strong Female, but the camp maps give Dragonborn Female its own vanilla visual and switch its fallback off [measured] | They keep the vanilla look. They'd need their own mesh (out of scope) |

Every other body is unchanged. Body Type 1 keeps Derethee; males, githyanki, dwarves, halflings,
gnomes and dragonborn keep the vanilla camp clothes.

## 3. What Body Type 3 is, compared with Body Type 1

From the vanilla bodies and skeletons [measured]:

| | Body Type 1 | Body Type 3 | Change |
| --- | --- | --- | --- |
| Mesh height | 1.580 m | 1.771 m | +12% |
| Neck joint height | 1.561 | 1.741 | +12% |
| Hip joint height | 1.015 | 1.095 | +8% |
| Knee joint height | 0.563 | 0.597 | +6% |
| Ankle joint height | 0.073 | 0.086 | +18% |
| Foot, ankle joint to toe tip | 18.8 cm | 24.4 cm | +30% |
| Shoulder joint, out from centre | 15.2 cm | 21.4 cm | +41% |
| Hip joint, out from centre | 9.9 cm | 11.0 cm | +11% |
| Top of the `feet` hide region | 0.099 | 0.108 | |

What this means for the work:
- **The two bodies are probably one base mesh.**
  - They have the same 9,359 vertices and 16,068 triangles.
  - They have the same 12 hide regions with the same vertex counts, except two that trade 36
    vertices along their shared border.
  - The vertex order differs, though: matching by UV alone lines up 59% of triangles.
  - So I expect to recover a vertex-for-vertex map between them. That would make the fit
    transfer precise.
- **The masks behave the same.** The corset's and boots' mask names hide the same body regions.
- **The skeleton has the same bone names, minus `Shoulder_Twist_L/R`.** Body Type 3 has no such
  bones; Derethee's Body Type 1 mesh lists them. So the weights have to come from Body Type 3's
  own body, and the export uses its own armature, as the skill says [doc].
- **The shoulders and feet change most.** The vest's straps, armholes and shoulder bows will need
  the most hand fixing. The boots' feet get 30% longer.

## 4. Method

**Refit the finished pieces, don't rebuild them [mine].** Each Body Type 1 piece is carried onto
Body Type 3 through the body map, keeping its topology and UVs. Derethee's textures (4096 boots,
the clothes atlas, dye masks, fold normals) then serve both bodies unchanged. That's how the
Eternal Queen Set covers 14 bodies with one texture set [doc: third-party-mod-study.md]. The
other route is to rerun the create scripts with Body Type 3's landmarks: new UVs, and new
textures per body. §8 Q2 asks which you want.

How a piece moves:
- **Cloth panels, ribbons and laces:** vertex by vertex. Each vertex keeps its place on the body
  and its distance off the skin in millimetres (cups 5 mm, shorts 5 mm, vest 4 mm outside the
  corset [doc: the create scripts]).
- **Hardware:** buttons, studs, buckle, eyelets, speed hooks, rivets, garter clips and bow knots
  are moved and turned as whole parts. They keep their exact size [mine].
- **Soles:** they follow the foot, so they get longer. §8 Q3 covers the platform height.

After the move, a check pass keeps each layer's clearance over the one below it, with the same
rules the create scripts use: no crossing, and the minimum gaps of Body Type 1. Where it fails, I
fix it by hand.

The refit becomes a body-independent tool (`tools/refit_to_body.py`, built on the skill's
libraries) and a recipe in the skill. Later bodies and later outfits can reuse it.

## 5. Stages and review points

Each stage ends with something for you to look at. I don't start the next until you say so.

**A. Body map and first look** (no art changes)
1. Build `reference/game/workbench/dorothy-fs.blend`: the Body Type 3 body and armature from
   the extracted reference scene, plus the finished Body Type 1 pieces.
2. Build the body-to-body map, and measure it: what share of vertices it pairs, and how far the
   mapped Body Type 1 body lands from the real Body Type 3 body, in mm.
3. Measure the landmarks the create and skin scripts use on Body Type 3: the waist, underbust,
   crotch, knee, the top of the visible leg in the boots, and the leg capsules of its cloth
   collider. Record them in `docs/outfit-art-workflow.md`.
4. **Review:** the map's numbers, and renders of every piece moved onto Body Type 3 before any
   fixes, beside Body Type 1.

**B. Boots** (black, then red). The test of the refit method on smaller pieces with no cloth.
- Refit, clearance pass, weights from Body Type 3's leg, the 18 foot poses.
- **Review:** front, back, three-quarter and sole renders, plus the pose table.

**C1. Lower clothes:** stockings and welt, garters and their hardware, thigh ribbons and bows,
shorts with placket, buttons, belt, loops and buckle, and the leg frill.
- **Review:** renders, the rest-offset check, and crossings against the body and each other.

**C2. Upper clothes:** corset and its side lace, vest and studs, shoulder bows.
- **Review:** the same, with close-ups of the shoulders and armholes.

**D. Weights and poses.** Rerun the skin scripts against Body Type 3; their landmark heights
become per-body values. Run the standard, body and foot poses, and count Body Type 3's own
self-crossings to name the residue.
- **Review:** the worst pose and the per-pose table.

**E. Cloth.**
- A snug arm collider set fitted to Body Type 3 (`fit_dorothy_colliders.py`), as Body Type 1
  has since 1.0.0.10.
- The thigh tails' cloth drop baked again on Body Type 3 and shipped skinned, as on Body Type 1.
- The shoulder tails' drop previewed from their pin end.
- **Review:** the preview renders.

**F. Export and build.**
- Each project gains `art/mesh/HUM_FS.glb`, and `"bodies": ["HUM_F", "HUM_FS"]`.
- `art/cloth_collider.json` gains a `HUM_FS` set.
- Check that no UV moved, and the texel density, which drops about 10% on clothes and more on
  the boots' feet.
- `check_garment.py` must show no FAIL in each export scene.
- Run the build, the unit tests, and the smoke test if packaging changes.

**G. In game.**
- Raise the version (§8 Q5), then the Toolkit dry run and `--apply` with BG3 and the Toolkit
  closed.
- You run Publish Local. I audit the pak and raise the profile entry.
- You test with the characters in §8 Q7: visible when worn, walking, running, sitting, combat,
  body hiding, every dye channel, a dialogue close-up, the shoulder tails swinging, and the boots
  with and without the clothes.
- One Body Type 1 character checks that nothing changed for her.

**H. Text and record.**
- Tooltips: the three items and the bag, changed under their existing handles.
- The bundle's Mod Manager description, kept as the mod.io summary, at most 250 characters.
- The listing's body list, and tags only for races seen in game.
- `docs/validation.md`, and the skill's refit recipe.
- Commit when you ask.

## 6. Effort

This is my estimate, not a measurement: roughly a quarter to a third of what Derethee took.
Most of Derethee's sessions went on work that doesn't repeat: the design and reference reading,
the textures and dyes, five cloth test builds (1.0.0.8 to 1.0.0.12), builder features and the
release. Expect one or two in-game rounds at stage G.

## 7. Risks

- **No project here has shipped a second fitted body yet.** The builder's unit tests cover
  several bodies per item, but nothing has been seen in game. Stage G is the first time.
- **The map may pair less than all of the body.** If so, unpaired regions fall back to a
  bone-driven warp plus projection onto the Body Type 3 surface, and I'll show where.
- **The vest's shoulders and the boots' feet** change most (§3). They may need a piece rebuilt
  rather than refitted. I'll say so at stage A or B with renders, before doing it.
- **Karlach and half-orc women are inferred** from the race data, not yet seen.

## 8. Questions

1. **Scope.** All three items and the bag text, Body Type 3 only? *Default: yes.* Males,
   githyanki, dragonborn, dwarves, halflings and gnomes are out of scope.
2. **Method.** Refit the finished pieces, keeping one texture set, or rebuild them from the
   scripts with new textures per body? *Default: refit. A piece is rebuilt only where the refit
   visibly stretches, and I'd show you first.*
3. **Sizes.**
   - Panels follow the body, so the hems, waistband and welt sit at the same places on it.
   - Hardware and ribbon widths keep their exact size; ribbon lengths follow the body.
   - The boots' platform keeps its 6.6 cm height.

   *Default: all three [mine].* The alternative for the platform is to scale it with the
   ankle, +18%.
4. **Boots first?** *Default: yes. They're the cheaper test of the method.*
5. **Version.** *Default: 1.1.0.0 [mine]*, so the Mod Manager shows the new body as a feature
   release. The Toolkit raises the build number from there.
6. **Publishing order.** You can still publish today's Body Type 1 release on mod.io first. I
   won't sync Body Type 3 into the Toolkit until stage G, so anything you publish before then is
   the tested 1.0.0.30. *Default: your call. Nothing here blocks publishing now.*
7. **Test characters.**
   - a Body Type 3 player character (human, elf, half-elf or drow)
   - Karlach
   - a half-orc woman, if you have one
   - Shadowheart, for Body Type 1

   *Default: those.*
8. **Thumbnail.** The format rule shows one example character, so the current image still
   fits. *Default: unchanged.*

## 9. Stage A results (2026-11-20)

You said "and proceed to the next step for body type 2". I took that as approval of the plan with
every default in §8. Correct me on any of them.

**The body map works** (`tools/body_map.py`, [measured]):
- 98% of Body Type 1's 8,044 vertices pair with a Body Type 3 vertex.
- The rest of the mismatches are quads split along the other diagonal (about 2,100), so the two
  bodies are one base mesh.
- 92% of vertices are anchors. The other 8% (foot soles, nipples, a few at the crotch and knees) are
  filled smoothly onto Body Type 3's surface.
- One triangle turns over. Faces lie within 1.3 mm of the real surface (99%), 5.6 mm at worst.
- Landmarks and the cloth collider are in `docs/outfit-art-workflow.md`, "Body Type 3 (HUM_FS)
  against HUM_F".

**First look:** `review/body-type-2/stageA-first-look.png`.
- Every piece is carried across by `tools/refit_to_body.py` and saved in
  `reference/game/workbench/dorothy-fs.blend`.
- Body Type 1 is on the left of each pair, Body Type 3 on the right, at one scale.
- Nothing is fixed yet. The textures are the Body Type 1 set, unchanged.

| Piece | Edge stretch (median) | Clearance change, mm (median / 95%) |
| --- | --- | --- |
| Stockings | 1.12 | 0.02 / 0.57 |
| Garters | 1.12 | 0.02 / 0.11 |
| Garter hardware | 1.00 (rigid) | 0.06 / 0.44 |
| Shorts | 1.20 | 0.03 / 1.40 |
| Shorts lace | 1.18 | 0.02 / 0.41 |
| Belt | 1.18 | 0.12 / 0.94 |
| Belt loops | 1.03 | 0.23 / 0.85 |
| Buckle | 1.00 (rigid) | 0.15 / 0.44 |
| Buttons | 1.00 (rigid) | 0.13 / 0.29 |
| Corset | 1.23 | 0.03 / 1.14 |
| Corset lace | 1.22 | 0.06 / 0.49 |
| Stocking bows | 1.04 | 0.14 / 1.43 |
| Vest | 1.26 | 0.21 / 2.08 |
| Studs | 1.00 (rigid) | 0.15 / 0.69 |
| Vest bows | 1.11 | 0.43 / 1.75 |
| Boot upper | 1.11 | 0.29 / 1.18 |
| Boot sole | 1.11 | 0.14 / 2.99 |
| Boot facings | 1.02 | 0.27 / 1.66 |
| Boot eyelets | 1.00 (rigid) | 0.11 / 0.46 |
| Boot laces | 1.01 | 0.06 / 0.28 |
| Red boot upper | 1.09 | 0.31 / 1.22 |
| Red boot sole | 1.14 | 0.11 / 4.26 |

No piece has a vertex newly inside the body (the boot footbeds were inside the hidden feet before
too).

**What the refit already gets right:**
- Hems, waistband, welt and neckline sit at the same places on the body.
- Clearance off the skin is kept to a fraction of a millimetre.
- The textures follow without seams or swimming.

**What stages B and C have to fix:**
1. **Hardware sinks** (all [measured]).
   - 15 of 26 studs sink into the vest, up to 7.7 mm; on Body Type 1, none do.
   - 26 of 52 boot eyelets sink into the facings, up to 7.2 mm.
   - The cause: hardware moved with the body, but the fabric under it, standing off the body, was
     smoothed along its own panel.
   - Fix [mine]: move hardware, bows and trims with the piece they sit on, the same rule the
     weights follow.
2. **The soles no longer stand on the ground.**
   - Both pairs end 7 mm below the floor, with only part of the outsole touching.
   - The sole grew from 66 to 86 mm tall and from 287 to 325 mm long.
   - Fix [mine]: the sole gets its own rule: the outsole is flat at z 0 and the platform keeps its
     6.6 cm (§8 Q3). Its length and width follow the new upper.
3. **The vest's back tab** (the half-belt at the centre back) is pinched into a bow-tie shape. It
   needs the carrier rule too.
4. **The bows grew 4–11% along with the body.** §8 Q3's default keeps ribbon widths and hardware at
   their exact size.
5. **Red boots:** the ledge where the upper meets the heel block shows more than on Body Type 1.
   Recheck it after the sole rule.

**Next: stage B (boots)**, with the carrier and sole rules added to the refit tool, then the review
renders, the foot pose checks and Body Type 3's leg weights.

## 10. Stage B results: boots (2026-11-20)

You said "yes, go ahead with stage B". Both pairs are refitted to Body Type 3, weighted from its own
leg, and checked in the 18 foot poses. Nothing is exported or built yet.

**Review images** (`review/body-type-2/`):
- `stageB-boots-refit.png`: textured, Body Type 1 then Body Type 3 in each pair, one camera scale.
  Outer side, inner side, front, back and sole; lace-ups on top, red boots below.
- `stageB-laceboot-poses.png`, `stageB-redboot-poses.png`: the left boot in ten poses, plus the
  instep and the back of the collar. Body Type 1 is above Body Type 3. Body Type 3 is framed 15%
  wider, so the boots look the same size.

**How the boots were carried** (`tools/refit_to_body.py`, new `--foot` and `--carriers` rules):
- Length and width follow a straight-line fit of the two bodies' feet, [measured]:
  - length ×1.161, with the heel staying put (the toe moves 42 mm forward)
  - width ×1.188
  - residual 1.5 mm median, 4.4 mm at 95%
- Heights at or below the sole's top don't change. Above it, the upper's height over the sole
  grows ×1.174, the feet's own height ratio. From the ankle up (0.10 to 0.17 m) the shaft hands
  over to the leg, as the clothes do.
- The facings and laces follow the upper, and the eyelets follow the facings.
- Where a strap or panel tip then touched the upper, it is lifted off it: by up to 0.4 mm, over
  203 vertices, tapering over 8 mm.
- Hardware closer than 0.6 mm to its neighbour turns with it [mine]. Without this, the top eyelet
  and hook (0.43 mm apart) touched.

**Results** [measured]:

| | Body Type 1 | Body Type 3 |
| --- | --- | --- |
| Lace-up sole: length × width | 287 × 121 mm | 333 × 145 mm |
| Lace-up platform at the heel | 65.6 mm | 65.6 mm |
| Red boot sole: length × width | 271 × 100 mm | 315 × 120 mm |
| Red boot heel | 65.4 mm | 65.4 mm |
| Outsole points on the ground (each boot) | 246 / 245 | 246 / 245 |
| Eyelets sunk into the facings (> 0.5 mm) | 1 | 0 |
| Boot inside the visible leg | none (6.2 mm clear) | none (6.2 mm clear) |
| Stocking end below the visible leg | 8.5 mm | 13.4 mm |
| Garment check, joined boots | 1 FAIL: a mirrored UV triangle | the same, nothing new |
| Texel density at 2048 | 3,560 /m | 3,123 /m (minimum 1,300) |

**Weights** (`tools/skin_dorothy_boots.py` and `skin_dorothy_red_boots.py`, `--body=HUM_FS`):
- Leg weights come from Body Type 3's own body.
- The foot-to-leg blends sit at the same places on the boot. Their heights and lengths were read
  off the refitted upper.
- The toe blend is centred on Body Type 3's own toe joint, which sits 14 mm further forward than
  the foot fit predicts. Its width is ×1.16.
- The lace weights are averaged over 7 mm instead of 6 [mine].
- The stockings were also re-weighted from Body Type 3's leg (`skin_dorothy_outfit.py
  --only=DOR_Stockings`) for the boot checks. The rest of the clothes still carry Body Type 1's
  weights; they come in stage D.

**Pose check, 18 poses** (`stageB-boot-poses.json`, `stageB-red-boot-poses.json`):
- Leg and stocking: no boot crossing in any pose, for either pair. This is the gate the Body Type
  1 boots passed.
- Red boots: no crossing between their own pieces in any pose, as on Body Type 1.
- Lace-ups, upper against facings in the ankle bends: 6–32 face pairs, against 2–34 on Body
  Type 1, which is released and looks right in game.
- Lace-ups, new on Body Type 3, all small and all at the top of the lacing by the collar:
  - ankle down 30°: an eyelet against a facing (4 pairs, right boot), a lace against a facing
    (10 pairs, 0.3 mm deep, right boot), a lace against the upper (10 pairs, 0.06 mm)
  - ankle up 25°: the top hook against its facing (4 pairs, left boot)
  - kneel: a lace against the upper (5 pairs, 0.01 mm)
  - I'd leave these for the in-game check [mine].

**Red boots' heel ledge** (stage A item 5): the sole rule carries the upper and the heel block
together, so the ledge is the same as on Body Type 1 (`stageB-boots-refit.png`, back views).

**Found for stage C**: the refit now counts crossings within each piece, and between pieces of one
item. The clothes fold into themselves in places that Body Type 1 doesn't:
- within a piece: shorts 119 face pairs, corset 203, vest 138, shorts lace 25, belt 14
- between pieces: vest × studs 363, belt × loops 28, shorts × loops 15, shorts × buttons 8

The carrier rule and a smoother field for layered panels should clear most of them. The
collar shots in the pose sheets show the shorts with Body Type 1's weights. Ignore them until
stage D.

**Next: stage C1, the lower clothes**, after your review.

## 11. Stage C1 results: lower clothes (2026-11-20)

You said "go ahead, these look fine". The lower clothes are refitted to Body Type 3: the stockings,
garters and their clips, the thigh bows, the shorts with the placket and buttons, the leg frill,
and the belt with its loops and buckle. The refit runs on the whole outfit at once, so the corset
and vest are carried too, but they are stage C2's to review. Nothing is weighted (except the
stockings, since stage B), exported or built yet.

**Review image** (`review/body-type-2/stageC1-lower-refit.png`): textured, Body Type 1 then Body
Type 2 in each pair.
- Top row: the whole figure, from the front, three-quarter, side and back.
- Middle row: the shorts from the front, back and side, and the inseam from below.
- Bottom row: the thigh bow, a garter clip, the buckle and the belt at the back.

**How the clothes are carried** (`tools/refit_to_body.py`; the handbook has the dead ends):
- **One field for the whole outfit.** Each vertex moves by the Gaussian mean of the exact carry of
  every cloth vertex within 24 mm (σ 8 mm [mine]). The field is mirror-symmetric, so the centre
  seams stay on the centre line. Exact per-vertex offsets folded the layered panels wherever the
  body's nearest point jumps: the crotch, under the bust and behind the knee. That was stage B's
  499 crossings within pieces and 414 between pieces.
- **Layers inside a piece** ride on the rest of the piece and are lifted clear of it. These are
  the shorts' inner facing, the corset's and vest's linings, and the belt tip.
- **Straps and ribbons** keep their width, and their lengths follow the body (§8). This covers
  the garters, belt, loops, and the bows' bands and tails. The bow knots keep their exact size.
- **Hardware** rides on its carrier as a solid: the buttons on the shorts, the buckle on the belt,
  the clips on the garters. Parts that touch move as one.
- **Body clearance.** Where a piece crosses Body Type 3's skin and didn't cross Body Type 1's, it
  is lifted off.
- **Gap floors.** Every layer then keeps Body Type 1's smallest gap over the layer below it
  (§8's rule), counting at most 1 mm of that gap [mine]. A vertex or part moves out by at most
  1.5 mm [mine].

**Results** [measured]:

| | Body Type 1 | Body Type 3 |
| --- | --- | --- |
| Face crossings within a piece, new on this body | – | 0 (stage B: 499) |
| Face crossings between pieces, new on this body | – | 0 (stage B: 414) |
| Rest check, whole outfit | 0 FAIL, 5 WARN | 0 FAIL, the same 5 WARN |
| Stockings against the skin | none | 4 triangle pairs, hidden (below) |
| Stocking end below the visible leg | 8.5 mm | 9.4 mm (stage B 13.4) |
| Strap and ribbon widths (across edges) | – | ×1.000 median, ×0.97–1.03 |
| Bow knots | – | unchanged (≤ 0.0001 mm) |
| Texel density at 2048 | – | 1,685 /m (minimum 1,300) |

**Smallest gap between layers, in mm** (`stageC1-measures.json`):

| Layer over | Body Type 1 | Body Type 3 |
| --- | --- | --- |
| Stockings over the skin | 0.72 | 0.72 |
| Garters over the skin | 1.37 | 1.00 |
| Garter clips over the stockings | 0.34 | 0.15 |
| Thigh bows over the stockings | 0.61 | 0.66 |
| Leg frill over the skin | 2.49 | 1.00 |
| Shorts over the skin | 2.16 | 1.53 |
| Shorts over the leg frill | 1.55 | 1.31 |
| Belt over the shorts | 1.03 | 1.09 |
| Loops over the belt | 0.35 | 0.57 |
| Loops over the shorts | 0.30 | 0.31 |
| Buckle over the belt | 0.29 | 0.31 |
| Buttons over the shorts | 0.25 | 0.25 |

The garter clip is 0.15 mm over the stocking welt where Body Type 1 has 0.34. Its floor was
skipped where moving the clip out would cross its own strap. Nothing crosses.

**Notes:**
- **Stockings against the skin.** There are 4 triangle pairs at 0.0 mm, at the back of each
  ankle, 100 mm up. They belong to the inner layer of the tucked hem, which faces the skin. The
  outer layer covers them, and they are below the visible leg (104.8 mm), so the boots hide that
  skin.
- **Behind the knee.** Body Type 3's knee is 33.6 mm higher, its ankle 13.1 mm. Its own skin
  takes up the difference in two rows of vertices behind the knee: those body edges stretch to
  ×3.5 and squash to ×0.36. The exact carry (stage B's stockings) copied that. The stocking's
  vertical edges there ran from ×0.35 to ×3.5, and three rows rose by 18, 6 and 31 mm in turn.
  The smoothed field spreads it over four rows: ×0.89 to ×1.9, rising by 15, 16, 19, 25 and 31 mm.
  The knit will look a little longer there. I'd leave it [mine].
- **Bows.** Band and tail lengths follow the body, so the thigh bows are ×1.16 larger across and
  the vest bows ×1.23. The thigh band is ×1.35 longer, following Body Type 3's thicker thigh. The
  knots keep Body Type 1's size.
- **Boots.** Unchanged from stage B: positions and weights are identical, and so are the pose
  checks.
- **Rest check.** The five warnings are Body Type 1's own:
  - the check object's name
  - mirrored UV halves
  - UV winding (2,048 triangles, against 2,028: centre triangles that crossed x = 0)
  - edge length
  - the stocking hem's inner rim facing the skin
- `tools/check_dorothy_outfit_poses.py` takes `body=HUM_FS`. Body Type 3's seam and fold heights
  are 9.4 mm higher.

**Left for C2:** the corset and its lacing, the vest and its studs, the vest's back tab (stage A's
pinched tab), and the shoulder bows. They are already carried and cross nothing, but they need
their own renders and gap table.

**Left for D:** every piece but the stockings still carries Body Type 1's weights.

**Next: stage C2, the upper clothes**, after your review.

## 12. Stage C2 results: upper clothes (2026-11-20)

You said "this looks good so far. proceed". The corset and its side lace, the vest with its studs and
back tab, and the shoulder bows are refitted to Body Type 3. Only the stockings are weighted, and
nothing is exported or built.

**Review image** (`review/body-type-2/stageC2-upper-refit.png`): textured, Body Type 1 then Body
Type 2 in each pair.
- Top row: the whole figure.
- Middle row: the corset from the front and the side; the vest's open front and the studs from two
  angles. The side lace sits under the vest in those views, and shows at the corset hem in the first.
- Bottom row: the vest back, the back tab, a shoulder bow, and the shoulder from behind.

**What C2 found: smoothing undershoots bulges.** A Gaussian mean undershoots a peak. Body Type 3's
trapezius, deltoids and the sides of the breasts are fuller, so the smoothed field left the cloth too
close to the skin there [measured]:
- the outer side of the cups: 1.0 mm off the skin, against 5.0 on Body Type 1
- the vest over the trapezius: 1.0 mm, against 5.0
- the vest's shoulder binding: 1.8 mm, against 5.3
- the shoulder bow tails: 1.0 mm, against 2.3

These are exactly where the shoulder moves most.

**The fix: a clearance push** (`keep_clearance` in `tools/refit_to_body.py`):
- Where a cloth vertex ends up closer to the skin than its own Body Type 1 gap, that shortfall
  becomes a push out along the body's normal.
- The pushes are averaged onto Body Type 3's skin. Every point of every piece then moves by the
  value at its nearest skin point, so stacked layers move together.
- It runs in passes, never pulls anything in, and stays mirror-symmetric.
- Two versions failed first (handbook entry). Pushing each point along its own normal folded the
  shorts and frill in the crotch. Averaging at each point let close layers drift apart.

**Hardware fixes found along the way** (handbook entry):
- Rigid parts lift and floor as whole groups, so a clip stays with its button. They move along the
  surface under them, not along their own mean normal, which is noise for a closed part.
- Floors count only vertices that are above the surface. A vertex beside the belt's edge read as a
  7.4 mm deficit.
- Where a part can't move out, the cloth under it is pressed in. The garter clip's bar is inside the
  strap's fold, so the stocking under the clip gives 0.31 mm, over 19 vertices.
- The back tab keeps its 12 mm height as a strap, as the belt does. Its length follows the body:
  54 → 69 mm.

**Upper clothes, smallest gap in mm** (`stageC2-measures.json`; "smoothed" is before the push):

| Layer over | Body Type 1 | Smoothed | Body Type 3 |
| --- | --- | --- | --- |
| Corset cups over the skin | 5.00 | 1.00 | 4.82 |
| Corset sides and back over the skin | 4.00 | 2.77 | 3.49 |
| Corset piping over the skin | 3.16 | 2.46 | 3.63 |
| Side lace over the skin | 1.80 | 1.00 | 1.89 |
| Side lace over the corset | 1.20 | 1.15 | 1.12 |
| Vest back over the skin | 4.45 | 1.02 | 4.64 |
| Vest front over the skin | 4.84 | 3.55 | 4.77 |
| Vest binding over the skin | 4.91 | 1.83 | 5.07 |
| Vest facings over the skin | 3.11 | 1.09 | 3.28 |
| Vest back over the corset | 3.45 | 3.00 | 2.93 |
| Vest front over the corset | 4.00 | 3.80 | 3.80 |
| Studs over the vest | 0.24 | 0.23 | 0.23 |
| Back tab over the vest | 0.25 | 0.19 | 0.16 |
| Shoulder bows over the vest | 2.81 | 3.02 | 2.98 |
| Shoulder bow tails over the skin | 1.93 | 1.00 | 1.71 |

- One vest facing vertex reads −2.38 mm against the corset. It sits just past the corset's top edge,
  where the sign flips; nothing crosses.
- No stud sits deeper in the vest than on Body Type 1, and no upper piece crosses the skin.

**The push also improved C1's lower clothes** (`stageC1-measures.json`, updated):

| Layer over | Body Type 1 | C1 | Now |
| --- | --- | --- | --- |
| Garters over the skin | 1.37 | 1.00 | 1.26 |
| Garter clips over the stockings | 0.34 | 0.15 | 0.30 |
| Leg frill over the skin | 2.49 | 1.00 | 2.57 |
| Shorts over the skin | 2.16 | 1.53 | 2.15 |
| Shorts over the leg frill | 1.55 | 1.31 | 1.32 |
| Stockings against the skin | none | 4 hidden pairs at the ankle | none |

The other lower layers are as in C1.

**Whole outfit** [measured]:
- face crossings within any piece or between pieces, new on this body: 0
- rest check: 0 FAIL, the same 5 WARN as Body Type 1; nothing inside or against the skin
- boots: positions and weights identical to stage B, and the same 18-pose results
- the stocking still ends 9.4 mm below the visible leg

**Sizes:**
- Bows and tails: lengths follow the body (§8). The shoulder bows are ×1.23 across; their knots are
  unchanged.
- Corset: it grows ×1.35 in height and ×1.33 across the cups with Body Type 3's torso.
- Cords and piping: they thicken slightly, ×1.11 and ×1.04 round their ring edges. The vest binding
  is ×1.01.
- **The busk** (the flat strip down the corset's centre front) is part of the corset shell, so it
  follows the panels: 20 mm wide on Body Type 1, 27–31 mm on Body Type 3. A real busk is a fixed
  steel width. Holding it at 20 mm [mine] means moving the centre panel's seams in, and it is your
  call.

**Left for D:** every piece but the stockings still carries Body Type 1's weights. Stage D weights the
clothes from Body Type 3's body and runs the outfit pose checks. The skin script's heights become
per-body.

**Next: stage D, weights and poses for the clothes**, after your review.

## 13. C2 rework: the corset laid out again on Body Type 3 (2026-11-20)

Your review: the centre front looked concave beside the busk, "where the breasts are, so that area needs to
show that form".

**Cause** [measured]. The body map pairs the two bodies vertex for vertex, and in the chest it moves Body
Type 1's inner breast outward:
- a vertical line 60 mm out on Body Type 1 lands 71 mm out at the hem and 101 mm out at the bust
- the nipple goes from (89, 1390) to (123, 1526) mm

Carried along, the cups' U seam turned from a diagonal into an arch: out from the notch, then down round
the inner half of each breast. The panel beside the busk then covered that inner half. On Body Type 1 that
panel is a strip bridging the cleavage. On Body Type 3 it ran straight, 7–17 mm off the breast, so the breast's
form didn't show. Slices across and down found no hollow in the panel itself. What read as concave was the
missing form, the seam's corner, and deeper creases along the busk edges. Stage B's plain carry already had
it; the smoothing, the push and the busk width didn't cause it.

**Fix.** The corset is laid out again on Body Type 3 by its own design rules rather than carried
(`tools/create_dorothy_corset.py --body=HUM_FS --map=... --keep-mesh`):
- **Heights:** every HUM_F height goes through a height map read off the vertex map down the front midline
  (1.24 → 1.323, 1.32 → 1.424, 1.40 → 1.532 m). The nipple, the side under the arm and the back go through
  the map directly.
- **Widths:** fractions of Body Type 3's own section, as the photo gives them.
- **Sizes kept:** the busk stays 20 mm, which answers §12's question: a steel busk keeps its width, by §8's
  hardware rule. Also kept: the offsets (cups 5 mm, band 4), piping, cords and lace lengths.
- **Arm cut** for the torso sections: 20.5 cm. Body Type 3's torso reaches 189 mm and its arm starts at
  228 mm at z 1.53 (Body Type 1: 16 cm).
- **Same mesh:** `--keep-mesh` refuses unless the faces match, and keeps the UVs and region tags. The seam
  cord sits where Body Type 1 has it on the shell (same triangle, same barycentric), so it stays on the
  painted seam. The body's own chart would retag 74 faces, only 8 of them at the cup seam.
- **Back facing:** the facing crossed the shell where the back neckline dips into the spine (4.7 mm over
  4 mm). Its inner ring now moves in 0.5 mm a round until clear: 2 mm here, nothing on Body Type 1.
- **Body Type 1** rebuilds identically from the changed script (0.0000 mm), with and without `--keep-mesh`.

Then the vest is pushed clear of the new corset with `tools/keep_layer_clear.py`. It is the refit's
clearance push with the corset as the surface below, and the studs and bows ride with the vest.

**Results** [measured]:

| | Body Type 1 | C2 carried | Rebuilt |
| --- | --- | --- | --- |
| Cups over the skin | 5.00 | 4.82 | 5.00 |
| Corset sides and back over the skin | 4.00 | 3.49 | 4.00 |
| Lace hidden top over the corset | 1.20 | 1.12 | 1.36 |
| Vest back over the corset | 3.45 | 2.93 | 3.52 |
| Vest front over the corset | 4.00 | 3.80 | 4.21 |
| Vest hem band over the corset | 4.98 | 5.05 | 4.97 |
| Vest facings over the corset | 2.22 | −2.38 (an edge artefact; nothing crossed) | 2.83 |
| Studs over the vest | 0.24 | 0.23 | 0.19 |

- **Shape:** the cups bulge across the whole breast, inner half included. Over the lower breast the cloth
  stands 4–9 mm off the skin, where it bridged at 7–17 mm.
- **Coverage:** the nipple is covered, with the top edge 11.9 mm above it (Body Type 1: 14.9).
- **Crossings:** none, within pieces or between them.
- **Rest check:** 0 FAIL and the same 5 WARN.
- **Sheet:** `body-type-2/stageC2-cup-rebuild.png`.

This is in the test workbench `dorothy-fs-remould-test.blend`. Adopting it means copying it over
`dorothy-fs.blend`, after a backup.

You said "that looks right, adopt it and go to stage D". It is now `dorothy-fs.blend`; the C2 state is backed
up as `dorothy-fs-20261120-205343-pre-remould.blend`.

## 14. Stage D results: weights and poses for the clothes (2026-11-20)

All fifteen clothing pieces are weighted from Body Type 3's own body. They are checked in the 26 outfit poses
against Body Type 1's results from today's workbench, and the boots are checked again. Nothing is exported or
built.

**Review images** (`review/body-type-2/`, Body Type 1 left and Body Type 3 right in each pair):
- `stageD-poses-worst.png`: the crotch in contrapposto and pelvis-twist, the cleavage in bend-forward, the
  back of the knee in stride, the hip crease in sit and crouch, kneel, the armpit with the arms forward, and
  the seat in stride.
- `stageD-poses-moving.png`: the shoulder bows (arms up, arms forward), the thigh bow (stride, sit), the vest
  front (walk, bend, twist), the seat in walk, and the whole figure in walk.

**How the weights follow Body Type 3** (`tools/skin_dorothy_outfit.py --body=HUM_FS`):
- **Same places, not same heights.** Every rule keeps Body Type 1's numbers.
  - Garment rules use the Body Type 1 rest position of the same vertex, from `dorothy.blend`, since the refit
    keeps every mesh. These are the smoothing zones, the bow tails' blend from the knot and their smoothing
    along the tail, and the frill's blend off the shorts.
  - Body rules use the Body Type 1 point of the same skin spot, through the body map: each leg below the
    hips, and the upper arm for the shoulder-bow tails.
  - The weights themselves are copied from Body Type 3's skin at its own positions.
- Body Type 1 weights exactly as before (largest difference 0.000000 on all fifteen pieces).
- I also tried reading the zones at Body Type 1's heights. It did worse: stride 88 shorts crossings
  against 9, kneel 454 against 277, and 4 vest crossings in the arm poses. Only walk's stocking contact was
  better (18 pairs against 72).

**Three fixes on Body Type 3 only** (Body Type 1's released weights and meshes are unchanged):
1. **Corset cord.** The cup-seam cord now takes the weights of the shell under it, as the shorts' and vest's
   trims do. Copied from the skin, it crossed the shell under the bust in bend-forward-36 (76 pairs) and
   side-bend-24 (4). Now: 4 pairs, 0.48 mm deep, in bend-forward only.
2. **Shorts crotch** (`tools/keep_layer_clear.py --halves`). The refit had squeezed the leg panels beside the
   crotch seam toward the midline on Body Type 3's fuller thighs [measured]:
   - the halves' tightest gap was 0.30 mm, against 4.17 on Body Type 1; 34 vertices were under 2 mm, against 0
   - the skin stayed 5 mm or more away
   - the panels crossed each other in pelvis-twist (86 pairs, up to 1.2 mm) and contrapposto (58, 0.83 mm)

   The pass pushes the halves apart to their Body Type 1 gap, up to 4 mm [mine]. After it:
   - the tightest gap is 3.01 mm, and none are under 2 mm
   - the lace moved with the shorts; the buttons didn't move
   - crossings: pelvis-twist 51 pairs (median 0.23 mm, at most 0.67); contrapposto 27 (at most 0.33), plus the
     lace against the shorts 11 (0.4 mm)

   What's left comes from Body Type 3's skin, which carries less Root_M under the crotch (0.16–0.43 at the
   seam, against 0.39–0.63). Two things didn't help:
   - Smoothing harder: 20 or 40 passes changed almost nothing.
   - Body Type 1's tested weights in the crotch zone: they cleared these poses, but walk, stride and sit then
     pushed the body 2–17 mm through the shorts and lace.

   The thighs meet under the crotch on this body (the crotch renders), so I'd leave the rest [mine].
3. **Seat.** The shorts' smoothing also covers the centre back seam up the seat, within 4 cm of it [mine].
   With Body Type 1's zones the seat pinched into a vertical groove beside the seam in walk and stride, and the
   seam crossed itself in stride (9 pairs). Now there's no groove, and 5 pairs. A 6 cm zone looked the same.

**Per pose, Body Type 1 / Body Type 3** (`stageD-poses-bt1.json`, `stageD-poses.json`). Columns:
- "inside": vertices more than 1.5 mm inside the visible body, and how deep
- "body x": surface crossings with it
- "pieces x" and "self x": crossings between pieces and within one
- "body self": the body's own crossings

Poses not listed are clean on both bodies, apart from Body Type 3's toes.

| Pose | Inside (deepest mm) | Body x (deepest mm) | Pieces x | Self x | Body self |
| --- | --- | --- | --- | --- | --- |
| rest | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 54 |
| walk | 0 / 0 | 28 (0.0) / 72 (0.8) | 0 / 0 | 0 / 0 | 14 / 54 |
| stride | 23 (3.3) / 15 (5.1) | 175 (2.7) / 194 (5.1) | 0 / 0 | 57 / 22 | 15 / 71 |
| sit | 116 (14.7) / 140 (11.4) | 1114 / 975 | 78 / 3 | 453 / 454 | 96 / 158 |
| pelvis-tilt | 0 / 0 | 0 / 0 | 0 / 0 | 3 / 3 | 0 / 54 |
| pelvis-twist | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 51 | 0 / 54 |
| contrapposto | 0 / 0 | 0 / 0 | 0 / 11 | 0 / 27 | 0 / 55 |
| arms-forward-90 | 31 (6.7) / 39 (7.1) | 124 (4.6) / 170 (5.9) | 0 / 0 | 0 / 0 | 88 / 307 |
| bend-forward-36 | 0 / 0 | 0 / 0 | 0 / 0 | 2 / 7 | 0 / 54 |
| crouch | 206 (35.5) / 256 (34.1) | 1153 / 954 | 0 / 15 | 577 / 545 | 64 / 138 |
| kneel | 280 (48.6) / 305 (49.8) | 1189 / 1115 | 191 / 203 | 423 / 580 | 92 / 136 |
| leg-side-35 | 0 / 0 | 0 / 0 | 0 / 0 | 3 / 0 | 0 / 54 |
| leg-back-25 | 0 / 0 | 0 (0.0) / 18 (0.0) | 0 / 0 | 0 / 0 | 3 / 54 |
| ankle bends and rolls | 0 / 0 | 2–40 / 0–10 | 0 / 0 | 0 / 0 | 0 / 54 |

**Notes on the table:**
- **The body's own crossings.**
  - Body Type 3's toes cross themselves at rest (54 pairs), so 54 is its floor in every pose. The feet show
    under the footless stockings, and that's vanilla.
  - Its fingers cross in arms-forward-90 (most of the 307).
  - Its front hip crease folds more than Body Type 1's in sit, crouch and kneel (158 against 96 in sit).
- **Walk, stride, leg-back: the back of the knee.** The stocking touches the skin above the knee mask. In
  stride a small patch of skin shows through it (`stride: back of left knee`), 5.1 mm deep against 3.3 on
  Body Type 1, where it's released and accepted. Body Type 3's skin there stretches ×3.5 (§11). Stronger
  smoothing made it worse (24 passes: 7.5 mm), and a taller zone changed nothing. I'd leave it [mine].
- **Sit, crouch, kneel: the front hip crease.** This is Body Type 1's accepted residue, and the body itself
  folds there. The shorts are 11.4 mm inside in sit (Body Type 1: 14.7); kneel's stocking value (49.8) is the
  knee folding, as on Body Type 1. The new crossings between pieces:
  - crouch: shorts against lace, and stocking against bow, 0.2 mm
  - kneel: the lowest fly button against the shorts where the crotch folds, 29 pairs, 1.5 mm

  The garter and lace crossings in sit are gone (78 → 3).
- **Arms forward 90°.** The arm presses into the vest at the chest, as on Body Type 1 (7.1 mm against 6.7).
- **Rest:** 0 FAIL and the same 5 WARN as Body Type 1. Nothing is inside or crossing.
- **Boots:** both pairs give exactly stage B's results in all 18 poses with the stockings' new weights.

**Layer gaps after the crotch pass** (`measure_c1` vs Body Type 1, mm):

| Layer over | Body Type 1 | §12 | Now |
| --- | --- | --- | --- |
| Shorts over the skin | 2.16 | 2.15 | 2.15 |
| Shorts over the leg frill | 1.55 | 1.32 | 1.30 |
| Leg frill over the skin | 2.49 | 2.57 | 1.66 |
| Buttons over the shorts | 0.25 | 0.25 | 0.25 |

The frill moved 0.9 mm toward the inner thigh beside the crotch. It still clears the skin, and no pose crosses
it with the body more than before.

**Tools changed:**
- `skin_dorothy_outfit.py`: `--body`, `--source`, `--map`; the three Body Type 3 rules
- `check_dorothy_outfit_poses.py`: the body's own crossings
- `keep_layer_clear.py`: `--halves`
- `render_dorothy_poses.py`: Body Type 3's clothes shots aim at the same places and frame ×1.25; new crotch,
  cleavage and seat shots

The unit tests pass (69).

**Backups:**
- `dorothy-fs-20261120-205650-pre-skin.blend`: before stage D
- `dorothy-fs-20261120-210416-pre-halves.blend`: before the crotch pass
- `dorothy-fs-20261120-211307-pre-seat.blend`: before the seat zone

**Next: stage E, cloth**, after your review:
- an arm collider set fitted to Body Type 3
- the thigh tails' drop baked again on Body Type 3
- the shoulder tails previewed from their pin end

## 15. Stage E results: cloth (2026-11-20)

You said "go ahead with stage E". Body Type 3 now has its own arm colliders, and its thigh tails are dropped
again on its own legs and saved in `dorothy-fs.blend`. The shoulder tails were previewed as cloth from their
pins. Nothing is exported or built. `art/cloth_collider.json` gains the Body Type 3 set at stage F, because the
builder refuses spheres for a body that has no mesh yet.

**Review images** (`review/body-type-2/`):
- `stageE-shoulder-tails.png`: the shoulder tails as cloth, Body Type 1 beside Body Type 3. Rest, idle from three
  sides, then the move sequence: walking, arms raised to the side, coming down, arms forward with the elbows
  bent, settled again.
- `stageE-shoulder-sizes.png`: Body Type 3's shoulder sphere at four sizes (below).
- `stageE-thigh-tails.png`: the thigh tails, Body Type 1 as shipped, and Body Type 3 as carried (A) and dropped
  again (B, saved).
- `stageE-colliders.png`: both collider sets at rest: each body's own set plus Dorothy's arms.

**Arm colliders** (`tools/fit_dorothy_colliders.py body=HUM_FS pad=3 limbs=arms bulge_mm=8`, written to
`reference/game/workbench/build-dorothy-fs-arms-colliders.json`). Radii in mm, pad included:

| Sphere | Body Type 1 (shipped) | Body Type 3 |
| --- | --- | --- |
| Shoulder | 53.9 | 74.7 (71.0 as fitted, +3.6 for the deltoid) |
| Elbow | 39.6 | 59.1 |
| Wrist | 23.7 | 33.1 |

- **Outlier slices.** A slice that holds only part of the arm's ring fits too wide a circle (Body Type 3's
  forearm: one slice of 67 mm among 49–53). The fitter now drops slices more than 4 mm and 3× the median off
  the radius line [mine].
- **The deltoid.** Body Type 3's deltoid stands up to 11.6 mm out of the fitted shoulder sphere; Body Type 1's
  stands 5.5 mm out. With the sphere as fitted, the arms raised to the side took the shoulder tails into the
  top of the arm: 24 vertices, up to 4.7 mm, for about 8 frames. Body Type 1 had 1 vertex at 1.4 mm. The new
  `bulge_mm` grows a joint sphere until no skin near it stands further out than the limit. Body Type 1's arm set
  meets 6 mm as fitted, so both bodies' sets come out of the same rule and Body Type 1's is unchanged. The
  sizes I tried on Body Type 3:

  | Shoulder sphere | Tails off the skin in idle, p5/median/p95 mm | Arms raised to the side |
  | --- | --- | --- |
  | Body Type 1 (as fitted) | 2.0 / 6.0 / 7.7 | 1 vertex, 1.4 mm |
  | as fitted | 1.9 / 7.4 / 11.1 | 24 vertices, 4.7 mm |
  | +1.5 mm (bulge 10) | 3.6 / 8.9 / 19.8 | 10 vertices, 3.0 mm |
  | **+3.6 mm (bulge 8)** | **6.4 / 11.0 / 21.5** | **none over 1 mm; deepest 0.9** |
  | +5.7 mm (bulge 6) | 8.6 / 12.8 / 25.1 | none; deepest 0.6 |

  I'd take +3.6 mm [mine]. It's the smallest size I tried that clears the raised arm. The tails rest about
  4 mm further off the arm than with no growth, and still lie along it. At +5.7 mm their ends flare.
- **The elbow** stands 5–7 mm further off its skin than Body Type 1's does: the forearm's line widens toward the
  joint. It can only hold a tail out, never let one in, so I left it.

**Shoulder tails, final** (`stageE-cloth.json`, `stageE-cloth-bt1.json`; free vertices more than 1 mm inside
the body):
- No vertex goes more than 1 mm inside the body in rest, idle, walk or any phase of the moves. The deepest is
  0.9 mm, with the arms raised to the side (Body Type 1: 1 vertex at 1.4 mm in that phase).
- **The body's own collider makes no difference.** Body Type 3's vanilla set is larger at the chest (0.20 m
  radius, against 0.15), hips and root. With it added to Dorothy's arms ("game"), as the game is believed to
  apply them, every number is the same as with Dorothy's arms alone.
- In idle, 21 of the 140 free vertices start inside the grown shoulder capsule, up to 1.5 mm (3.0 in the rest
  pose), and the cloth pushes them out in the first frames. That's the 4 mm lift above.

**Thigh tails** (`tools/bake_dorothy_thigh_tails.py body=HUM_FS`, against leg capsules fitted to Body Type 3
with pad 3; skinned, as on Body Type 1). How far the hanging part stands off the stocking, in mm (median by
distance below the knot, then all):

| | 0–4 cm | 4–8 cm | 8–12 cm | 12–20 cm | All: median / p95 / max |
| --- | --- | --- | --- | --- | --- |
| Body Type 1, shipped | 3.1 | 8.6 | 14.4 | 21.4 | 16.8 / 31.3 / 39.7 |
| Body Type 3, A: carried, not dropped | 3.0 | 9.3 | 16.3 | 25.2 | 17.5 / 33.8 / 42.1 |
| **Body Type 3, B: dropped again (saved)** | 4.1 | 12.0 | 22.7 | 36.4 | **25.7 / 52.5 / 62.1** |

- A is Body Type 1's dropped shape carried over by the refit: the same distances, but on Body Type 3 it isn't
  where cloth settles. Dropped, it moves up to 24 mm and hangs straighter, as Body Type 1's do. The renders
  show A curving in to hug the leg and B hanging like Body Type 1's tails. I saved B, the plan's rule, and
  kept A in a backup.
- **Why B stands further off:** the capsules don't touch the hanging tails. Under the tails they sit 4–17 mm
  inside the stocking, and no tail vertex comes within 4 mm of one, on either body. The shape comes from the
  pin and gravity, and Body Type 3's thigh tapers more below the bow (fitted radius 113 → 69 mm, against
  80 → 54).
- **Checked:**
  - The drop is settled. 300 frames gives the same as 150. Dropping Body Type 1's shipped tails again moves
    them at most 5 mm. Rerunning Body Type 1's drop on `dorothy-pre-thighskin.blend` gives 1.0.0.12's numbers
    exactly.
  - Dropping against the stocking mesh instead held the tails 6–9 mm off even beside the pin, a solver
    artefact. It's kept as `collide=stocking`, not used.
  - **Poses:** all 26 match stage D exactly. The rest-offset 95th percentile goes from 24.9 to 26.4 mm (Body
    Type 1's drop: 15.2 to 15.6).
  - **UVs:** the drop keeps every tail edge within 0.2% of its length, so the UVs stay as they are (no
    `retarget_dorothy_tail_uvs.py`). The tails' density is 1.05–1.12 of the piece's median.

**Tools changed:**
- `fit_dorothy_colliders.py`: `body=`; merges into an existing file's other bodies; drops outlier slices; `bulge_mm=`
- `bake_dorothy_thigh_tails.py`: `body=`, `collide=capsules|stocking`
- `preview_dorothy_cloth.py`: `body=`, `source=`; `cloth=` (which bows are cloth: `cloth=DOR_VestBows` previews what
  ships); `colliders=game` (the body's set plus Dorothy's); where each sunk vertex is; the aim point printed

Body Type 1's sets refit identically: its arm set matches `art/cloth_collider.json`, and its leg set matches the
1.0.0.12 bake's. The unit tests pass (69).

**Backup:** `dorothy-fs-20261120-213348-pre-thightails.blend` is the workbench before the drop (option A).

**Next: stage F, export and build**, after your review:
- the thigh shape (B as saved, or A) and the shoulder sphere size (+3.6 mm, or another from the sweep)
- `art/mesh/HUM_FS.glb` for each item; `"bodies": ["HUM_F", "HUM_FS"]`; the Body Type 3 arm set in
  `art/cloth_collider.json`
- UVs checked as unmoved, texel density, `check_garment.py` with no FAIL in each export scene, the build, the
  unit tests, and the smoke test if packaging changes

## 16. Stage F results: export and build (2026-11-20)

You said "go with B and +3.6, proceed to stage F". Each item now has a Body Type 3 mesh, and the bundle builds
with both bodies. Nothing is deployed, synced to the Toolkit or committed.

**Export** (`tools/export_dorothy.py --body HUM_FS`, from `dorothy-fs.blend`):

| Mesh | Vertices / triangles | Bones, BT1 → BT3 | Texels per metre at 2048, BT1 → BT3 |
| --- | --- | --- | --- |
| Clothes | 29,560 / 53,748 | 82 → 80 | 1959 → 1678 (−14%) |
| Shoulder tails (cloth, 140 free) | 420 / 640 | 82 → 80 | 2272 → 2006 (−12%) |
| Lace-up boots | 21,831 / 40,801 | 82 → 80 | 3560 → 3123 (−12%) |
| Red boots | 10,643 / 20,903 | 82 → 80 | 3601 → 3201 (−11%) |

- The counts match Body Type 1's. The two fewer bones are the `Shoulder_Twist` pair Body Type 3 lacks (§3).
- Every density stays above the 1,300 floor. The plan expected about 10% less on the clothes; it's 11–14% on
  every piece, because Body Type 3 is bigger everywhere and the UVs stay as they are.
- **`check_garment.py`, each export scene: no FAIL**, and the same warnings as Body Type 1
  (`review/export-check*-HUM_FS.json`):
  - UV overlaps: the mirrored halves share texels, as on Body Type 1.
  - Edge length: 95% of edges under 15.0 mm on the clothes (13.1 on Body Type 1); the body is bigger.
  - Faces toward the body: 2,576 on the clothes (2,590), the rolled rims and inner layers.
  - UV winding by side, on the clothes: 2,048 (2,028). It's a side-of-body count; no UV is folded.
  - Boots, vertices more than 1.5 mm inside the body at rest: 1,215 (1,026) on the lace-ups, 1,664 (1,437) on
    the red boots. They're the footbeds inside the hidden feet (§9); no boot vertex is inside the visible leg
    (§10).
  - The cloth mesh's name ends in `_Ribbons`, not `_Body`, as on Body Type 1.
- **No UV moved.** The exporter orders vertices differently for each body, so I compared each triangle's three
  UV corners as a set. All match except 6 triangles per mesh: n-gons split along the other diagonal, with the
  same corners and the same area. The shoulder tails match exactly. One texture set serves both bodies.
- **Body Type 1 is untouched.** Re-exporting it with the changed script gives the same files except tangents,
  within 1e-4 (solver noise). I kept the committed `HUM_F.glb` files byte for byte.

**Manifests and colliders:**
- The three items' `outfit.json` have `"bodies": ["HUM_F", "HUM_FS"]`. Their descriptions wait for stage H.
- `art/cloth_collider.json` holds both bodies' arm sets. Body Type 1's is exactly as shipped. Body Type 3's is
  stage E's, with the shoulder grown 3.6 mm (`bulge_mm` 8). The thigh tails are B, as saved at stage E.

**Builder fix: one texture set for both bodies.**
- The first build was 110 MB, because the builder converted and shipped each body's textures separately, even
  from the same file.
- Bodies that read the same texture file now share one DDS and one TextureBank entry, named after the first body
  (HUM_F). Body Type 1's texture names and IDs are unchanged (`bg3outfits/assets.py`, `add_texture_parameter`).
- The pak is now 59.2 MB with 64 files, against 56.6 MB before. Body Type 3 adds only its three GR2s.
- A new unit test covers it (70 pass). The smoke test's fixture also shares one texture set between two bodies,
  so its expected file count went from 19 to 15, and it now checks that both materials use the same four
  textures. It passes.

**Generated banks** (`src/`):
- Each item has a HUM_F and a HUM_FS visual. The corset's HUM_FS visual has its own collider
  (`HUM_FS_ARM_DeretheeCorset_Body_ClothCollider`, radii 74.7 / 59.1 / 33.1 mm) and the Ribbons cloth mapping.
- Every HUM_FS material points at the HUM_F textures.
- **Race map:** each root template is its parent's map (`ARM_Camp_Body` or `ARM_Camp_Shoes`, 14 races) with
  Human Female and Human Strong Female sent to our visuals, and the parent's 4 `ParentRace` entries kept.

**Not yet:**
- `dist/` now holds this build under version 1.0.0.29. `dist/` is ignored, and the released 1.0.0.29 rebuilds
  from c6dc355. Stage G raises the version before anything leaves the repo.
- Nothing has been seen in game. These checks are not evidence of fit there.

**Next: stage G, in game**, after your go-ahead:
- Raise the version to 1.1.0.0 (§8 Q5, [mine]).
- Toolkit dry run, then `--apply` with BG3 and the Toolkit closed.
- You run Publish Local. I audit the pak and raise the profile entry.
- You test with the §8 Q7 characters: a Body Type 3 player character, Karlach, a half-orc woman if you have
  one, and Shadowheart for Body Type 1.

## 17. Stage G: the back of the knee when running (2026-11-20)

The user tested 1.1.0.1 in game: "That's almost perfect. The only problem I'm seeing is, when the character runs, the
stockings are clipping inside the popliteal region", and "it's very slight clipping. I almost didn't notice it."

**Why the checks missed it.** Stage D's residue at the back of the knee was stride's 5.1 mm (§14). The game's run
bends the knee much further than any gait pose in the check:

| Animation (Models.pak) | Knee bend, max |
| --- | --- |
| check's walk / stride | 35° / 60° |
| `HUM_FS_Rig_DFLT_LOCO_Walk_F_Peace_01` | 66° |
| `HUM_FS_Rig_DFLT_LOCO_Run_F_Peace_01` | 95° |
| `HUM_F_Rig_DFLT_LOCO_Run_F_Peace_01` | 101° |
| `HUM_FS_Rig_DFLT_LOCO_Sprint_F_Combat_01` | 117° |

`tools/anim_poses.py` (new) samples an animation and poses the workbench with it. The outfit pose check and the
pose renders now take `anim=` and `times=`.

**Why Body Type 3.** Its `knees` mask ends 36 mm below the knee joint (0.561 m against 0.597); Body Type 1's
ends 21 mm below (0.542, 0.563). More visible thigh skin lies in the band that folds.

**What showed** (`stageG-knee-run.png`): in the run's swing frames, thigh skin came through along the inner back
of the crease on Body Type 3. Body Type 1's crease stayed covered in the same views.

**Exposed skin**: visible body triangles the stocking covers at rest whose posed normal no longer meets the
stocking within 30 mm, swing leg, run frames:

| Stocking weights behind the knee | Exposed, mm² | Triangles | Stocking folds in walk |
| --- | --- | --- | --- |
| Body Type 1, as shipped (12 smoothing passes) | 2,700–6,200 | 19–27 | 0 |
| Body Type 3, 1.1.0.1 (12 passes) | 7,400–9,500 | 30–33 | 0 |
| Body Type 3, no back extension | 2,800–3,400 | 10–14 | 17 |
| **Body Type 3, 4 passes (saved)** | **3,700–5,100** | **16–22** | **0** |

The back extension of the stockings' smoothing zone (up to Body Type 1's z 0.62 behind the knee) was added on
Body Type 1 to stop the stocking folding on itself in walk and leg-back. On Body Type 3, 12 passes there pull the
stocking away from the skin it should follow. Four passes keep walk and leg-back clean and halve the skin coming
through [mine].

**Full pose check after the change** (`stageG-knee-poses.json`, against `stageD-poses.json`):
- Every arm, torso and ankle pose is identical.
- walk: body crossings 72 (0.8 mm) → 6 (0.0 mm)
- stride: inside 15 (5.1 mm) → 6 (2.4 mm); stocking self-crossings 17 → 49, in the crease
- sit 86 → 48 inside; crouch 203 → 163; kneel 229 → 193 (depths unchanged: the knee folding)
- leg-back-25: 18 body crossings → 0
- run frames: inside 26–63 → 11–34; self-crossings in the fold up a little (65–126 against 55–109)

**Changed:** only `DOR_Stockings`' weights on Body Type 3 (596 vertices, at most 0.09), via
`skin_dorothy_outfit.py` (Body Type 3: 4 passes). Every other piece and every position is identical. The export has
the same checks and UVs; only the joints and weights differ. Body Type 1 is unchanged.

**Backup:** `dorothy-fs-20261120-221729-pre-knee.blend`.

**Build:** 1.1.0.2, synced to the Toolkit; only `HUM_FS_ARM_DeretheeCorset_Body.GR2` changed.

**Open:** Body Type 1's run shows the same kind of exposure in these numbers (2,700–6,200 mm²); in game it hasn't
been reported. Leaving it as released.

**In game, 1.1.0.3:** the user: "I don't see anything wrong with it now. Even body type 1, I checked it and if
there's any clipping it's not noticeable." Stage G is done.

**Races in game (the user):** Karlach and a Body Type 3 drow look fine. Lae'zel shows the standard camp clothes
(githyanki are out of scope). A female half-orc shows severe clipping: she inherits the Human Strong Female mesh
but her body differs. "Not concerned with that"; half-orcs stay out of the listing.

**Next: stage H, text and record** (§5), after your go-ahead.

## 18. Stage H: text and record (2026-11-20)

**Text**, under the existing handles:
- The three tooltips and the bag now say "fitted for Body Types 1 and 3: humans, elves, half-elves, drow and
  tieflings".
- The Mod Manager description and mod.io summary (247 characters) say "For Body Types 1 and 3: humans, elves,
  half-elves, drow and tieflings".
- The listing adds the Body Type 3 tag and a 1.1 update note. It warns that half-orc women get the Body Type 3
  fit but clip, and records the mod.io ID.
- Body Type 3 humans, elves and half-elves are inferred: they name Human Strong Female directly, as the drow
  you tested does. The listing's review question 8 asks which race your Body Type 3 test character was.

**Skill:** the refit method is in the skill's `references/other-bodies.md`, and release.md §2 has who wears a
Body Type 3 mesh. Both came from the "Skills" session's fold of the handbook, still uncommitted there.

**Build:** 1.1.0.4, text only, synced to the Toolkit with BG3 and the Toolkit closed (`docs/validation.md`,
"Derethee Body Type 3 text, 1.1.0.4").

**Next:** you run Publish Local, then I audit the pak and raise the profile entry. Check one tooltip in game.
Commit and the mod.io update when you ask.
