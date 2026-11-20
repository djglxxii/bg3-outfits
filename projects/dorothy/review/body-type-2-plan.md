# Derethee for Body Type 2: stage 1 plan

2026-11-20. Nothing is modelled until you confirm this plan. The questions are in §8, each with
the default I'd use.

Labels on numbers:
- **[measured]**: read today from the local extracts (`reference/game/`) or the repo.
- **[agreed]**: your earlier decisions on Derethee.
- **[doc]**: from `docs/` or the skill.
- **[mine]**: my proposal, until you confirm it.

## 1. Goal

All three Derethee items get a second fitted body, Body Type 2 (the game's Human Strong Female,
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

## 2. Who Body Type 2 reaches

Each item's race map lists Human Strong Female by name. It's one of the races the camp maps
carry [measured: the generated root templates]. Fitting `HUM_FS` replaces that entry.

| Characters | How they reach the Body Type 2 mesh | Status |
| --- | --- | --- |
| Body Type 2 humans, elves, drow and half-elves | Their player templates name Human Strong Female directly (for example `Elves_Female_High_Player_Strong`) [measured: RootTemplates.lsx] | Expected |
| Body Type 2 tieflings | Tiefling Female Strong, whose default parent is Human Strong Female [measured: EquipmentRaces.lsx] | Inferred. The same mechanism put Derethee on elves and tieflings, verified in game |
| Karlach | Tiefling Karlach → Tiefling Female Strong → Human Strong Female [measured] | Inferred, two steps. A good test character, since she's a companion |
| Half-orc women | Half-Orc Female → Human Strong Female [measured] | Inferred |
| Dragonborn women | Their default parent is Human Strong Female, but the camp maps give Dragonborn Female its own vanilla visual and switch its fallback off [measured] | They keep the vanilla look. They'd need their own mesh (out of scope) |

Every other body is unchanged. Body Type 1 keeps Derethee; males, githyanki, dwarves, halflings,
gnomes and dragonborn keep the vanilla camp clothes.

## 3. What Body Type 2 is, compared with Body Type 1

From the vanilla bodies and skeletons [measured]:

| | Body Type 1 | Body Type 2 | Change |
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
- **The skeleton has the same bone names, minus `Shoulder_Twist_L/R`.** Body Type 2 has no such
  bones; Derethee's Body Type 1 mesh lists them. So the weights have to come from Body Type 2's
  own body, and the export uses its own armature, as the skill says [doc].
- **The shoulders and feet change most.** The vest's straps, armholes and shoulder bows will need
  the most hand fixing. The boots' feet get 30% longer.

## 4. Method

**Refit the finished pieces, don't rebuild them [mine].** Each Body Type 1 piece is carried onto
Body Type 2 through the body map, keeping its topology and UVs. Derethee's textures (4096 boots,
the clothes atlas, dye masks, fold normals) then serve both bodies unchanged. That's how the
Eternal Queen Set covers 14 bodies with one texture set [doc: third-party-mod-study.md]. The
other route is to rerun the create scripts with Body Type 2's landmarks: new UVs, and new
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
1. Build `reference/game/workbench/dorothy-fs.blend`: the Body Type 2 body and armature from
   the extracted reference scene, plus the finished Body Type 1 pieces.
2. Build the body-to-body map, and measure it: what share of vertices it pairs, and how far the
   mapped Body Type 1 body lands from the real Body Type 2 body, in mm.
3. Measure the landmarks the create and skin scripts use on Body Type 2: the waist, underbust,
   crotch, knee, the top of the visible leg in the boots, and the leg capsules of its cloth
   collider. Record them in `docs/outfit-art-workflow.md`.
4. **Review:** the map's numbers, and renders of every piece moved onto Body Type 2 before any
   fixes, beside Body Type 1.

**B. Boots** (black, then red). The test of the refit method on smaller pieces with no cloth.
- Refit, clearance pass, weights from Body Type 2's leg, the 18 foot poses.
- **Review:** front, back, three-quarter and sole renders, plus the pose table.

**C1. Lower clothes:** stockings and welt, garters and their hardware, thigh ribbons and bows,
shorts with placket, buttons, belt, loops and buckle, and the leg frill.
- **Review:** renders, the rest-offset check, and crossings against the body and each other.

**C2. Upper clothes:** corset and its side lace, vest and studs, shoulder bows.
- **Review:** the same, with close-ups of the shoulders and armholes.

**D. Weights and poses.** Rerun the skin scripts against Body Type 2; their landmark heights
become per-body values. Run the standard, body and foot poses, and count Body Type 2's own
self-crossings to name the residue.
- **Review:** the worst pose and the per-pose table.

**E. Cloth.**
- A snug arm collider set fitted to Body Type 2 (`fit_dorothy_colliders.py`), as Body Type 1
  has since 1.0.0.10.
- The thigh tails' cloth drop baked again on Body Type 2 and shipped skinned, as on Body Type 1.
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
  bone-driven warp plus projection onto the Body Type 2 surface, and I'll show where.
- **The vest's shoulders and the boots' feet** change most (§3). They may need a piece rebuilt
  rather than refitted. I'll say so at stage A or B with renders, before doing it.
- **Karlach and half-orc women are inferred** from the race data, not yet seen.

## 8. Questions

1. **Scope.** All three items and the bag text, Body Type 2 only? *Default: yes.* Males,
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
   won't sync Body Type 2 into the Toolkit until stage G, so anything you publish before then is
   the tested 1.0.0.30. *Default: your call. Nothing here blocks publishing now.*
7. **Test characters.**
   - a Body Type 2 player character (human, elf, half-elf or drow)
   - Karlach
   - a half-orc woman, if you have one
   - Shadowheart, for Body Type 1

   *Default: those.*
8. **Thumbnail.** The format rule shows one example character, so the current image still
   fits. *Default: unchanged.*
